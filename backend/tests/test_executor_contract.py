"""The frozen executor contract: state machine, classes, registry, codes.

Tests only what exists at Wave 1 Block C — pure data and pure helpers.
Nothing here asserts `NotImplementedError`: a test that pins an unimplemented
method proves nothing today and becomes a lie at W1-E.

The legal transition set is restated by hand below rather than read out of
`TRANSITIONS`, so this file is a second, independent statement of the
contract instead of a tautology.
"""

from itertools import product

import pytest
from pydantic import BaseModel

from backend.app.executor import (
    ADD_QUEUE_COLUMN_STATEMENTS,
    DEFAULT_MAX_CONCURRENT_READ_JOBS,
    ERR_JOB_ATTEMPTS_EXHAUSTED,
    ERR_JOB_CANCELLED,
    ERR_JOB_FAILED,
    ERR_JOB_LEASE_LOST,
    ERR_JOB_NOT_FOUND,
    ERR_JOB_REEXECUTION_REFUSED,
    ERR_JOB_TERMINAL,
    ERR_JOB_UNKNOWN_TASK,
    JOB_ERROR_CODES,
    JOBS_SCHEMA_VERSION,
    MAX_ATTEMPTS,
    MAX_CONCURRENT_WRITE_JOBS,
    QUEUE_COLUMNS,
    TERMINAL_STATES,
    AttemptsExhausted,
    InvalidTransition,
    JobCancelled,
    JobClass,
    JobContext,
    JobState,
    LeaseLost,
    ReexecutionRefused,
    TaskRegistry,
    TaskSpec,
    UnknownTaskError,
    assert_transition,
    can_cancel,
    can_transition,
)
from backend.app.routes.jobs import TERMINAL_STATES as SHIPPED_TERMINAL_STATES

# The complete legal graph, hand-written from the design:
#   a worker leases a queued job; a queued job cancels immediately; a queued
#   job fails outright (unknown task, attempts exhausted); a running job
#   succeeds, fails, cancels cooperatively, or returns to the queue when
#   crash recovery reclaims its expired lease.
LEGAL_TRANSITIONS: set[tuple[JobState, JobState]] = {
    (JobState.QUEUED, JobState.RUNNING),
    (JobState.QUEUED, JobState.CANCELLED),
    (JobState.QUEUED, JobState.FAILED),
    (JobState.RUNNING, JobState.SUCCEEDED),
    (JobState.RUNNING, JobState.FAILED),
    (JobState.RUNNING, JobState.CANCELLED),
    (JobState.RUNNING, JobState.QUEUED),
}


class IngestPayload(BaseModel):
    """Payload model for the write-class fixture task."""

    repo_path: str


class QueryPayload(BaseModel):
    """Payload model for the read-class fixture task."""

    query: str


async def ingest_handler(ctx: JobContext, payload: IngestPayload) -> str | None:
    await ctx.checkpoint()
    return None


async def query_handler(ctx: JobContext, payload: QueryPayload) -> str | None:
    await ctx.checkpoint()
    return None


def registry_with_both_classes() -> TaskRegistry:
    registry = TaskRegistry()
    registry.register(
        "ingest", ingest_handler, JobClass.WRITE, IngestPayload
    )
    registry.register("graph_query", query_handler, JobClass.READ, QueryPayload)
    return registry


def test_job_states_are_exactly_the_contract_states() -> None:
    """Job.schema.json's five states, no more."""
    assert {state.value for state in JobState} == {
        "queued",
        "running",
        "succeeded",
        "failed",
        "cancelled",
    }


@pytest.mark.parametrize(
    ("current", "target"), list(product(JobState, JobState))
)
def test_transition_table_accepts_exactly_the_legal_graph(
    current: JobState, target: JobState
) -> None:
    """Every legal transition is accepted and every illegal one rejected."""
    expected = (current, target) in LEGAL_TRANSITIONS
    assert can_transition(current, target) is expected


def test_assert_transition_raises_on_an_illegal_move() -> None:
    """The guard is usable as a guard, not just as a predicate."""
    assert_transition(JobState.QUEUED, JobState.RUNNING)
    with pytest.raises(InvalidTransition):
        assert_transition(JobState.SUCCEEDED, JobState.RUNNING)
    with pytest.raises(InvalidTransition):
        assert_transition(JobState.QUEUED, JobState.SUCCEEDED)


def test_terminal_states_have_no_outgoing_transitions() -> None:
    """Job history is never rewritten once a job is done."""
    for state in TERMINAL_STATES:
        assert not any(can_transition(state, other) for other in JobState)


@pytest.mark.parametrize(
    ("state", "allowed"),
    [
        (JobState.QUEUED, True),
        (JobState.RUNNING, True),
        (JobState.SUCCEEDED, False),
        (JobState.FAILED, False),
        (JobState.CANCELLED, False),
    ],
)
def test_cancel_is_admissible_only_from_queued_and_running(
    state: JobState, allowed: bool
) -> None:
    """Blueprint §3: every job is cancellable — until it is finished."""
    assert can_cancel(state) is allowed


def test_terminal_state_set_matches_shipped_route_behaviour() -> None:
    """This design is a superset of what `routes/jobs.py` already enforces."""
    assert {state.value for state in TERMINAL_STATES} == set(
        SHIPPED_TERMINAL_STATES
    )


def test_error_code_set_is_complete_and_unique() -> None:
    """Stable codes are §3's error-model requirement (and DEF-12's input).

    **Amended at `P16R-G` from six to eight, not weakened** (`0168` decisions
    2 and 4). `ERR_JOB_FAILED` was the blanket arm's bare literal from W1-E
    until then and is now a declared member; `ERR_JOB_REEXECUTION_REFUSED` is
    guard one's own code, written before the handler of a one-execution task
    on any attempt after the first. Both are `ERR_JOB_`-prefixed, as the last
    line requires of every member.
    """
    codes = [
        ERR_JOB_NOT_FOUND,
        ERR_JOB_TERMINAL,
        ERR_JOB_UNKNOWN_TASK,
        ERR_JOB_CANCELLED,
        ERR_JOB_LEASE_LOST,
        ERR_JOB_ATTEMPTS_EXHAUSTED,
        ERR_JOB_FAILED,
        ERR_JOB_REEXECUTION_REFUSED,
    ]
    assert len(set(codes)) == len(codes)
    assert JOB_ERROR_CODES == set(codes)
    assert all(code.startswith("ERR_JOB_") for code in JOB_ERROR_CODES)


def test_shipped_codes_are_preserved_verbatim() -> None:
    """The two codes M1 already returns must not drift."""
    assert ERR_JOB_NOT_FOUND == "ERR_JOB_NOT_FOUND"
    assert ERR_JOB_TERMINAL == "ERR_JOB_TERMINAL"


def test_p16rg_the_two_codes_this_row_declares_are_pinned_verbatim() -> None:
    """`0168` decisions 2 and 4: the spellings the page's table is keyed by.

    `ERR_JOB_FAILED` is the literal the blanket arm wrote from W1-E on, so its
    constant must spell exactly what every stored row already carries; the
    refusal's code is pinned the same way beside it.
    """
    assert ERR_JOB_FAILED == "ERR_JOB_FAILED"
    assert ERR_JOB_REEXECUTION_REFUSED == "ERR_JOB_REEXECUTION_REFUSED"


@pytest.mark.parametrize(
    ("exception", "code"),
    [
        (UnknownTaskError, ERR_JOB_UNKNOWN_TASK),
        (JobCancelled, ERR_JOB_CANCELLED),
        (LeaseLost, ERR_JOB_LEASE_LOST),
        (AttemptsExhausted, ERR_JOB_ATTEMPTS_EXHAUSTED),
        (InvalidTransition, ERR_JOB_TERMINAL),
        (ReexecutionRefused, ERR_JOB_REEXECUTION_REFUSED),
    ],
)
def test_each_exception_carries_its_stable_code(
    exception: type[Exception], code: str
) -> None:
    """An executor failure always maps to a code the UI can act on."""
    assert getattr(exception, "code") == code


def test_registry_classifies_write_and_read_tasks() -> None:
    """§3 serializes the ingest/index class, not every job type."""
    registry = registry_with_both_classes()
    assert registry.job_class_for("ingest") is JobClass.WRITE
    assert registry.job_class_for("graph_query") is JobClass.READ
    assert registry.names() == ("ingest", "graph_query")
    assert "ingest" in registry


def test_registry_preserves_handler_and_payload_model() -> None:
    """A task's payload model is part of its registration, not a convention."""
    spec = registry_with_both_classes().get("ingest")
    assert spec.handler is ingest_handler
    assert spec.payload_model is IngestPayload
    assert spec.name == "ingest"


def test_p16rg_registry_marks_one_execution_only_when_told() -> None:
    """`0168` decision 1: the marking lives on the registration, defaulted.

    A task registered without the keyword is not marked -- the nine tasks
    that keep `0011`'s reclaim-and-retry -- and one registered with it
    carries the mark on its spec, where `run()` reads it before the handler.
    """
    registry = registry_with_both_classes()
    assert registry.get("ingest").one_execution is False
    assert registry.get("graph_query").one_execution is False

    marked = registry.register(
        "controller_run",
        query_handler,
        JobClass.READ,
        QueryPayload,
        one_execution=True,
    )
    assert marked.one_execution is True
    assert registry.get("controller_run") is marked
    assert registry.get("controller_run").one_execution is True


def test_p16rg_task_spec_one_execution_is_an_additive_defaulted_field() -> None:
    """`0168` decision 1's additive claim, pinned where `register()` cannot
    hide it.

    `register()` always passes the keyword, so a `TaskSpec` built the W1-C
    way -- four fields, no mark -- is the only path that reads the dataclass
    default, and it must read False. The first drill's M07 flipped that
    default and escaped every pin that went through `register()`; this one
    does not.
    """
    spec = TaskSpec(
        name="four_fields",
        handler=query_handler,
        job_class=JobClass.READ,
        payload_model=QueryPayload,
    )
    assert spec.one_execution is False


def test_unknown_task_is_a_named_error_not_a_keyerror() -> None:
    """An unknown task name must be reportable, not an internal crash."""
    registry = registry_with_both_classes()
    with pytest.raises(UnknownTaskError) as excinfo:
        registry.get("does_not_exist")
    assert excinfo.value.code == ERR_JOB_UNKNOWN_TASK
    with pytest.raises(UnknownTaskError):
        registry.job_class_for("does_not_exist")


def test_duplicate_registration_is_rejected() -> None:
    """Two handlers behind one name would make dispatch ambiguous."""
    registry = registry_with_both_classes()
    with pytest.raises(ValueError):
        registry.register(
            "ingest", ingest_handler, JobClass.WRITE, IngestPayload
        )


def test_concurrency_limits_match_the_blueprint() -> None:
    """One ingest/index job at a time; reads parallel up to a limit."""
    assert MAX_CONCURRENT_WRITE_JOBS == 1
    assert DEFAULT_MAX_CONCURRENT_READ_JOBS >= 1


def test_attempt_bound_is_finite() -> None:
    """A job that kills the worker must not be able to do it forever."""
    assert MAX_ATTEMPTS >= 1


def test_queue_migration_is_additive_and_safe() -> None:
    """Every added column is nullable or defaulted (§12 safe migrate)."""
    assert len(ADD_QUEUE_COLUMN_STATEMENTS) == len(QUEUE_COLUMNS)
    for statement in ADD_QUEUE_COLUMN_STATEMENTS:
        assert statement.startswith("ALTER TABLE jobs ADD COLUMN ")
    for name, definition in QUEUE_COLUMNS:
        assert name and name.islower()
        if "NOT NULL" in definition:
            assert "DEFAULT" in definition, name


def test_queue_migration_touches_nothing_existing() -> None:
    """No DROP, no RENAME, no rewrite of a column M1 already ships."""
    forbidden = ("DROP", "RENAME", "UPDATE ", "DELETE ")
    joined = " ".join(ADD_QUEUE_COLUMN_STATEMENTS).upper()
    assert not any(word in joined for word in forbidden)


def test_queue_columns_are_the_frozen_minimum() -> None:
    """No priority column, no scheduling window: §15 forbids extras."""
    assert {name for name, _ in QUEUE_COLUMNS} == {
        "task_name",
        "payload_json",
        "cancel_requested",
        "lease_owner",
        "lease_expires_at",
        "attempt",
    }


def test_jobs_schema_version_is_stamped_at_one() -> None:
    """§12: the queue database carries a version stamp of its own."""
    assert JOBS_SCHEMA_VERSION == 1
