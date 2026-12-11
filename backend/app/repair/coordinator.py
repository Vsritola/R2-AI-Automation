"""The loop: apply, verify, repair, and the four ways it stops.

`0097`. Driven from `generate_task` and from nowhere else (`0097` decision 1):
`GET /generate/{job_id}/result` refuses a job whose type is not `generate`, and
`/diff` and `/apply` reach the stored answer through that same lookup, so an
answer stored under a *repair* job could be fetched and could **not** be
applied. Making it appliable would mean a second apply path, and the apply gate
is safety-critical under `run-block` section 5 -- which makes that a halt, not a
minimal envelope opening. So the loop lives inside the generation job, the
answer is stored at the address it has always been stored at, and `contracts/`
does not move.

**The safety property this module exists to keep** (`0097` decision 6): *the
repair loop never fails a generation that would otherwise have succeeded.* By
the time `run_repair_loop` is called, `generate_structured` has returned a valid
answer and that answer is worth storing. Every in-loop failure -- requirements
missing or unapproved, no project, the provider gone, the apply gate refusing, a
reply that will not validate inside its retry budget -- terminates the loop with
`aborted` and a reason **in the trace**, and the job still succeeds. That is why
this block coins no error code and why `backend/app/ui/app.js` is untouched: an
optional, off-by-default checking pass that could turn a good generation into
`ERR_JOB_FAILED` would be a strictly worse product than not having the loop at
all.

**The prover runs inside this loop** (`0115` decision 1). There is no other
source for a counterexample at the moment the fixer is called: the loop runs
inside the *generation* job and `/verify` runs after generation, so no
verification report exists yet, and a proof stored under a second job type is a
proof nothing can fetch (`0097` decision 1, `0108` decision 1). The engine step
is `routes/verify.engine_verdicts`, **called and not reimplemented**, and its
verdicts merge into the agent's through `routes/verify.build_report` -- one
merge rule, in one place, owned by that module (`0115` decisions 3 and 4). So
the loop now repairs a requirement the checker passed and the prover refuted,
`all_pass` means *neither producer found a failure*, and `unverifiable` joins
`unknown` on the recorded-but-never-fed-back side of the line.

**The deadline is derived, not chosen, and what it is derived FROM changed at
`P14-I`** (`0097` decision 6b as `0115` decision 1 amends it -- a change of
input, not of rule). The rule is untouched: *a deadline checked before a call
must leave room for the worst case of the call it is about to permit.* What
changed is that the permitted step is no longer one model call; it is one model
call plus `N` prover runs, each bounded by the engineer's own per-requirement
limit. `0097` decision 6b's 1800 s page ceiling is gone as an input, because
`0115` decision 2's page waits as long as the server works and gives up only on
an unreachable endpoint. So:

- With **no** formal property posed, `resolve_deadline_seconds()` returns
  exactly what it returned at 2.0.0 -- the 900 s constant, or
  `AUTOMATIONAI_REPAIR_DEADLINE_SECONDS` -- and this loop behaves byte for byte
  as it did. That is the overwhelmingly common path and it costs one `sum`.
- With properties posed, the window is the **larger** of that and
  `worst_case_seconds()` below, so an operator who deliberately set a small
  deadline is never overridden upward without having asked for the prover, and
  is never cut short by it either.

Elapsed is measured from the start of the **job**, not of the loop, which is why
`started` is a required argument: if generation alone consumed the whole window
the loop starts *zero* iterations, degrades to loop-off -- the safe direction --
and the trace records `timeout` with zero iterations so the degradation is
visible rather than silent.

**Warnings and unknowns are persisted and never fed back** (`0097` decision 2,
extended to `unverifiable` by `0115` decision 4). The loop's repair input is the
merged `fail` items and nothing else. `warnings` is the channel `verify_st.md`
tells the model to use when the code contains text addressed to it; routing it
into the agent that *writes code* would hand the writer exactly what the checker
was told to quarantine. All three channels reach the trace and reach
`build_repair_prompt` nowhere.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final, Protocol

from starlette.concurrency import run_in_threadpool

from backend.app.apply import ApplyResult
from backend.app.executor import JobCancelled, JobContext, LeaseLost
from backend.app.llm.provider import DEFAULT_TIMEOUT_SECONDS, LLMProvider
from backend.app.llm.structured import STRUCTURED_MAX_ATTEMPTS, GeneratedCode
from backend.app.repair.models import (
    RepairEdit,
    RepairFailure,
    RepairIteration,
    RepairTrace,
    TerminationReason,
)
from backend.app.repair.repair import repair_generated_code
from backend.app.requirements.models import Requirement
from backend.app.requirements.review import load_approved
from backend.app.verification.engine import EngineOutcome
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.spans import ContainerText
from backend.app.verification.verify import verify_generated_code

if TYPE_CHECKING:  # pragma: no cover - typing only
    # `routes/verify.py` is above this module in the import graph and reaching
    # it at module scope would close the cycle `_apply_answer` documents. The
    # class is needed for an annotation and for nothing else, so it is imported
    # where only a type checker looks.
    from backend.app.routes.verify import VerificationItem

# --------------------------------------------------------------------------
# The configuration surface (`0097` decision 7)
#
# Three module constants carrying the defaults and three named environment
# variables that may override them, following
# `backend/app/context/budget.py`'s `BUDGET_ENV` / `DEFAULT_TOTAL_BUDGET`
# pattern exactly. Decided in flight under `V1_SLICE_MASTER_PLAN.md` section
# 6.4 -- reversible, and adding no public contract: no HTTP path, no request
# field, no `contracts/` schema, nothing on the graph store's write surface --
# and recorded at `0097` decision 7 because a configuration surface is the kind
# of thing three later blocks build on.
#
# **Not the `/config/llm` file and not `/settings`.** `LlmConfigFile` holds the
# five provider values and mirrors two frozen contract schemas, so a sixth key
# there would move a contract; `/settings` is still `P13-B`'s echo stub. The
# environment is the only surface that costs nothing frozen. `0029` decision 1
# forbids reading a **credential** from the environment and does not reach a
# count, a boolean or a timeout, so none of these three touches that rule.
#
# Every one is read **at call time**, never at import, on `config_path()`'s and
# `report_path()`'s reasoning: `backend/tests/conftest.py` sets the environment
# at import time, so a value captured at module scope would be whatever the
# process started with.
# --------------------------------------------------------------------------

#: The switch. The loop ships **off** (`0097` decision 6a): nobody's cost or
#: latency changes until they turn it on, `P13-L` measures loop-on versus
#: loop-off by flipping it, and `P13-H` makes it visible on the page.
REPAIR_ENABLED_ENV: Final = "AUTOMATIONAI_REPAIR_ENABLED"
REPAIR_ENABLED: Final = False

#: `BLUEPRINT_V2_5.md` section 9.1's *"hard iteration cap (default 3,
#: configurable)"*. Counts **repairs**, not verifications: at 3 the loop makes
#: one verification, then up to three (repair, verification) pairs -- seven
#: agent calls, eight with the generation that preceded it.
REPAIR_MAX_ITERATIONS_ENV: Final = "AUTOMATIONAI_REPAIR_MAX_ITERATIONS"
REPAIR_MAX_ITERATIONS: Final = 3

#: The **base** window, and the whole of it on the path with no formal property
#: posed -- which is 2.0.0's behaviour, kept byte for byte (`0115` decision 1).
#: It is exactly one agent call's worst case, which is the smallest window that
#: can honestly permit a call at all; `0097` decision 6b reached the same number
#: by subtracting that worst case from a page ceiling that no longer exists.
REPAIR_DEADLINE_SECONDS_ENV: Final = "AUTOMATIONAI_REPAIR_DEADLINE_SECONDS"
REPAIR_DEADLINE_SECONDS: Final = 900.0

#: One agent call's worst case: every attempt of the structured-output retry
#: budget, each with its own provider deadline. Derived from the two constants
#: rather than written down, so that moving either moves this with it.
ONE_AGENT_CALL_SECONDS: Final = float(
    STRUCTURED_MAX_ATTEMPTS * DEFAULT_TIMEOUT_SECONDS
)

#: The values `REPAIR_ENABLED_ENV` reads as on. Anything else -- including a
#: value that is merely misspelled -- leaves the loop off, which is the safe
#: direction for a switch whose default is off.
_TRUE_VALUES: Final[frozenset[str]] = frozenset({"1", "true", "yes", "on"})


def repair_enabled() -> bool:
    """Whether the repair loop runs at all. Off unless switched on."""
    raw = os.environ.get(REPAIR_ENABLED_ENV, "").strip().lower()
    if not raw:
        return REPAIR_ENABLED
    return raw in _TRUE_VALUES


def resolve_max_iterations() -> int:
    """The repair cap. Unparseable or negative falls back to the default.

    **Zero is accepted and meaningful**: verify once and never repair. That is
    not the same as off -- the loop still runs, still produces a report and
    still writes a trace -- and it is how the `cap` termination is exercised
    without spending a repair.
    """
    raw = os.environ.get(REPAIR_MAX_ITERATIONS_ENV, "").strip()
    if not raw:
        return REPAIR_MAX_ITERATIONS
    try:
        value = int(raw)
    except ValueError:
        return REPAIR_MAX_ITERATIONS
    return value if value >= 0 else REPAIR_MAX_ITERATIONS


def resolve_deadline_seconds() -> float:
    """The wall-clock deadline. Unparseable or non-positive falls back."""
    raw = os.environ.get(REPAIR_DEADLINE_SECONDS_ENV, "").strip()
    if not raw:
        return REPAIR_DEADLINE_SECONDS
    try:
        value = float(raw)
    except ValueError:
        return REPAIR_DEADLINE_SECONDS
    return value if value > 0 else REPAIR_DEADLINE_SECONDS


def worst_case_seconds(
    *, cap: int, properties: int, timeout_seconds: float
) -> float:
    """What one whole loop can honestly take, as arithmetic (`0115` decision 1).

    With the iteration cap at `BLUEPRINT_V2_5.md` section 9.1's default of 3,
    one job runs **one** generation call, **cap + 1** verifications and **cap**
    repairs; each verification additionally poses `properties` formal
    properties at `timeout_seconds` each. At the shipped defaults that is
    `7200 + 4NT` seconds -- 2 h 40 m at one property, ten hours at twelve.

    The generation call is counted because `started` is a reading from the
    start of the **job**, so the window this bounds includes it.
    """
    verifications = cap + 1
    agent_calls = 1 + verifications + cap
    return (
        agent_calls * ONE_AGENT_CALL_SECONDS
        + verifications * properties * timeout_seconds
    )


class ProduceContainers(Protocol):
    """Drive one answer through the apply gate and take the produced text.

    The answer is **positional-only**, so an implementation may call its
    parameter whatever reads best. A protocol that pinned the name would refuse
    the eval harness's closure over a fixture's store and workspace for no
    reason a caller could act on.

    **Not widened to carry the `ApplyResult` the prover needs** (`0115`
    decision 4): its two non-test implementations are both in
    `backend/eval/repair.py`, and neither has an `ApplyResult` or a graph store
    to give -- the harness replays transcripts over a fixture store and a
    scratch workspace. Widening this would have made the harness spawn NuSMV,
    and a harness that spawns a prover is no longer replaying anything. So the
    prover is a **separate** seam, below.
    """

    def __call__(
        self, answer: GeneratedCode, /, *, project: str
    ) -> tuple[ContainerText, ...]:
        ...


class ProveProperties(Protocol):
    """Pose every approved formal property against one applied answer.

    `application` is the whole `ApplyResult`, positional-only for
    `ProduceContainers`' reason, and it is **`None` when the loop's apply step
    was injected** -- an injected `produce` returns container text and no
    result object, so there is nothing to build a model from. The product's
    implementation answers `{}` in that case, which degrades to *no prover*:
    the safe direction, and the arm the eval harness wants.

    Returns a verdict per requirement id, keyed exactly as
    `routes/verify.build_report` expects to receive them.
    """

    async def __call__(
        self,
        application: ApplyResult | None,
        /,
        *,
        project: str,
        claims: Sequence[ResolvedClaim],
        requirements: Sequence[Requirement],
    ) -> Mapping[str, EngineOutcome]:
        ...


class _NoProgress:
    """A `JobContext` that reports nothing and cancels nothing.

    Two callers keep it. `run_repair_loop` defaults to it when no `context`
    is passed -- the eval harness and direct test callers, which have no job
    row behind them -- and `_prove_properties` hands it to
    `routes/verify.engine_verdicts`, which takes a `JobContext` so a job
    checking twelve requirements against twelve models does not appear hung;
    from inside the loop there is nothing useful for it to report to.

    The gap this class once recorded -- "`run_repair_loop` has never called
    `checkpoint()`" -- was closed at `P15R-B`: `generate_task` now threads
    its real context in (`0116` decision 7 named that one-kwarg seam) and
    the loop checkpoints at every iteration boundary. What remains
    uninterruptible is the inside of one iteration -- the agent call and the
    prover runs -- because `ProveProperties` deliberately takes no context;
    a cancel that lands mid-iteration is honored at the next boundary.
    """

    job_id: Final = ""
    attempt: Final = 1

    async def checkpoint(self) -> None:
        return None

    async def report_progress(self, progress: float, phase_text: str) -> None:
        return None


def _apply_answer(answer: GeneratedCode, *, project: str) -> ApplyResult:
    """`routes/verify.produced_application`, imported at call time.

    The import is deferred because the cycle is real and not hypothetical:
    `routes/verify.py` imports `read_generated_code` and `resolve_provider`
    from `routes/generate.py`, and `routes/generate.py` imports this module for
    the loop's seam. Closing that at module scope would break whichever of the
    three is imported first.

    The alternative -- duplicating apply-and-normalise into this package --
    was refused by `0097`'s fact **F10** and refused again here on its own
    merits: the text the model is shown and the text the resolver searches must
    be the **same string**, and two copies of ten lines is exactly how they stop
    being.

    **The whole `ApplyResult` rather than the container text** (`0115`
    decision 4). `P14-F` split `produced_application` from `container_texts`
    one block earlier for exactly this reason, so the loop asks for the object
    it was already building and throwing away, and **the apply gate still runs
    once per iteration**. `backend/app/apply.py` is untouched.
    """
    from backend.app.routes.verify import produced_application

    return produced_application(answer, project=project)


def _texts(application: ApplyResult) -> tuple[ContainerText, ...]:
    """The produced text of one application, normalised exactly once."""
    from backend.app.routes.verify import container_texts

    return container_texts(application)


async def _prove_properties(
    application: ApplyResult | None,
    /,
    *,
    project: str,
    claims: Sequence[ResolvedClaim],
    requirements: Sequence[Requirement],
) -> Mapping[str, EngineOutcome]:
    """The product's prover step: `engine_verdicts`, called and not rebuilt.

    Everything that makes the engine step safe is `P14-F`'s and is inherited
    unchanged by calling it -- one run per requirement, the engineer's own
    per-requirement bound from the `P14-F2` settings panel, the minimal child
    environment, and both absorbing arms: `EngineUnavailable` stops the loop
    over properties and keeps what it has, `EngineOutputError` skips that
    property and leaves the item exactly what 2.0.0 produced. A second copy of
    that logic here would be a second thing to keep in step with it.
    """
    if application is None:
        return {}
    from backend.app.routes.verify import engine_verdicts

    return await engine_verdicts(
        _NoProgress(),
        claims=tuple(claims),
        requirements=tuple(requirements),
        applied=application,
        project=project,
    )


def _verification_timeout_seconds() -> float:
    """The engineer's own per-requirement prover bound (`0111`, `P14-F2`).

    Read here so the window derived below is derived from the number the run
    will actually use, and read at call time for `resolve_verification_settings`'
    own reason: the saved file is resolved per job, which is what lets a number
    saved from the page take effect on the next run with no restart.
    """
    from backend.app.routes.verify import resolve_verification_settings

    return float(resolve_verification_settings().verification_timeout_seconds)


@dataclass(frozen=True)
class RepairOutcome:
    """What the loop hands back: the answer to store, and what it did."""

    #: The last answer whose verification the loop **completed** -- `answer_0`
    #: if it aborted or timed out before producing anything better. This is
    #: `P13-G`'s brief fixing the rule so it is not decided in flight, and it
    #: is deliberately not *the answer with the fewest failures*: picking a
    #: winner needs a definition of better that no record supplies.
    answer: GeneratedCode

    trace: RepairTrace


def _failure_records(
    failures: Sequence[VerificationItem], requirements: Sequence[Requirement]
) -> tuple[RepairFailure, ...]:
    """The **merged** failures as the trace stores them, and as the agent gets them.

    Every field here is a field `build_repair_prompt` puts in front of the
    agent, so the trace answers *what was the agent actually told* rather than
    a reconstruction of it -- and since `P14-I` these are literally the same
    objects: the prompt renders this tuple rather than rebuilding the fields
    beside it.

    The items are `routes/verify.build_report`'s, so a failure the **prover**
    found arrives here with its `counterexample`, and `notes` carries the
    supersession sentence `_merged_notes` writes when a proof overrode a
    reading. `_merged_item` builds exactly one evidence entry per item, from
    the claim the agent quoted, which is why `evidence[0]` is indexed rather
    than searched.
    """
    text_by_id = {requirement.id: requirement.text for requirement in requirements}
    return tuple(
        RepairFailure(
            req_id=item.req_id,
            requirement=text_by_id.get(item.req_id, ""),
            file=item.evidence[0].file,
            start_line=item.evidence[0].span.start_line,
            end_line=item.evidence[0].span.end_line,
            notes=item.notes,
            snippet=item.evidence[0].snippet or "",
            counterexample=item.counterexample,
        )
        for item in failures
    )


def _edit_records(answer: GeneratedCode) -> tuple[RepairEdit, ...]:
    """One answer's edits, addressed but without their replacement code."""
    return tuple(
        RepairEdit(
            member_path=edit.member_path,
            block_kind=edit.block_kind.value,
            rationale=edit.rationale,
        )
        for edit in answer.edits
    )


async def run_repair_loop(
    provider: LLMProvider,
    *,
    job_id: str,
    answer: GeneratedCode,
    project: str | None,
    request: str,
    started: float,
    produce: ProduceContainers | None = None,
    prove: ProveProperties | None = _prove_properties,
    requirements: Sequence[Requirement] | None = None,
    max_iterations: int | None = None,
    deadline_seconds: float | None = None,
    clock: Callable[[], float] = time.monotonic,
    context: JobContext | None = None,
) -> RepairOutcome:
    """Verify the answer, repair what failed, and stop for one of four reasons.

    **This coroutine does not raise for repair failures.** That is the whole
    of `0097` decision 6's safety property, expressed as a signature: the
    answer it was given is already worth storing, so every failure below
    terminates the loop with `aborted` and a reason instead of propagating.
    Cancellation is not a repair failure, and both of its shapes deliberately
    *do* propagate: `asyncio.CancelledError` inherits from `BaseException`
    and is not caught, and `JobCancelled` / `LeaseLost` -- the two things
    `context.checkpoint()` can raise -- are re-raised (`P15R-B`, closing
    `0116` decision 7), because they are the executor's control flow and
    `run()` is the one that must see them.

    Args:
        provider: the model to ask. Both agents are asked through this one
            seam, which is what lets the eval harness record and replay the
            whole loop with a single provider.
        job_id: the **generation** job's id. There is no repair job.
        answer: the answer `generate_structured` returned. Iteration 0.
        project: the project the edits are scoped to. `GenerateRequest.project`
            is optional, and without it there is no scope in which to work out
            which files the changes belong to -- so `None` aborts before any
            call is spent.
        request: the engineer's original request. Untrusted content.
        started: a `clock()` reading from the start of the **job**. See the
            module docstring: the deadline is measured from here, not from the
            start of the loop, because the page's patience started here too.
        produce: the apply-and-normalise step, injected for tests. Defaults to
            the product's, imported at call time. **An injected step yields no
            `ApplyResult`, and therefore no prover** -- see `ProveProperties`.
        prove: the engine step. Defaults to the product's; passing `None`
            switches the prover off outright, which is what the eval harness
            does at both of its call sites so that a replay harness never
            spawns a child process.
        requirements: the approved set, injected for tests. Defaults to
            `load_approved()`, whose three refusals abort the loop.
        max_iterations: overrides `resolve_max_iterations()`.
        deadline_seconds: overrides `resolve_deadline_seconds()`. With formal
            properties posed the window is the **larger** of this and
            `worst_case_seconds()`.
        clock: the monotonic clock, injected so the deadline is testable
            without waiting for it.
        context: the running job's context, threaded from `generate_task`
            (`0116` decision 7's one-kwarg seam). Checkpointed at every
            iteration boundary, so a mid-loop cancel lands within one
            iteration instead of after the whole `7200 + 4NT`-second window
            (`0115` decision 1). `None` -- every caller that predates the
            kwarg -- degrades to `_NoProgress`, the null context: reports
            nothing, cancels nothing, exactly the pre-`P15R-B` behaviour.

    Returns:
        The answer to store and the trace to persist.
    """
    ctx: JobContext = _NoProgress() if context is None else context
    cap = resolve_max_iterations() if max_iterations is None else max_iterations
    window = (
        resolve_deadline_seconds() if deadline_seconds is None else deadline_seconds
    )
    deadline = started + window
    # Nothing to reserve until a property is actually posed, so the check
    # below is byte for byte 2.0.0's on every run that poses none.
    prover_step = 0.0

    iterations: list[RepairIteration] = []
    termination = TerminationReason.ABORTED
    reason = ""
    agent_calls = 0
    best = answer
    current = answer
    identical = False

    try:
        if not project:
            raise ValueError(
                "the generation named no project, so there is no scope in "
                "which to work out which files its changes belong to"
            )
        approved = tuple(load_approved()) if requirements is None else tuple(
            requirements
        )

        # `0115` decision 1. The count is of properties a human drafted,
        # reviewed and approved through `P14-G`'s and `P14-H`'s screens --
        # which, with the loop shipping off, is the second of the two
        # deliberate human acts that gate the prover.
        posed = sum(1 for item in approved if item.formal_property)
        if prove is not None and posed:
            timeout_seconds = await run_in_threadpool(_verification_timeout_seconds)
            prover_step = posed * timeout_seconds
            window = max(
                window,
                worst_case_seconds(
                    cap=cap, properties=posed, timeout_seconds=timeout_seconds
                ),
            )
            deadline = started + window

        index = 0
        while True:
            # The iteration boundary is the loop's cooperative cancellation
            # point (`P15R-B`, closing `0116` decision 7). Placed first, so a
            # cancel that arrived before iteration 0 spends no agent call and
            # stores nothing, and one that arrived mid-iteration is honored
            # before the next iteration's calls rather than after the whole
            # window.
            await ctx.checkpoint()
            # Before the call, never after. `0097` decision 6b: the deadline
            # only holds if it leaves room for the worst case of the step it
            # is about to permit -- and since `P14-I` that step is one model
            # call **plus** this round's prover runs, which is what
            # `prover_step` reserves. It is `0.0` when nothing is posed, so
            # this is the identical comparison 2.0.0 made.
            if clock() >= deadline - prover_step:
                termination = TerminationReason.TIMEOUT
                reason = (
                    f"the {window:g}s repair deadline had passed before "
                    f"iteration {index}'s verification could start"
                )
                break

            iteration_started = clock()
            if produce is None:
                application = await run_in_threadpool(
                    _apply_answer, current, project=project
                )
                containers = _texts(application)
            else:
                application = None
                containers = await run_in_threadpool(
                    produce, current, project=project
                )
            outcome = await verify_generated_code(
                provider,
                request=request,
                requirements=approved,
                containers=containers,
            )
            agent_calls += 1

            verdicts: Mapping[str, EngineOutcome] = {}
            if prove is not None:
                verdicts = await prove(
                    application,
                    project=project,
                    claims=outcome.claims,
                    requirements=approved,
                )

            # One merge rule, in one place, owned by `routes/verify.py`
            # (`0115` decision 4). A proof beats an opinion here exactly as it
            # does on the report, so a requirement the checker passed and the
            # prover refuted is repaired -- which is this block's whole point.
            from backend.app.routes.verify import build_report

            report = build_report(job_id, outcome.claims, verdicts)
            counts = report.summary
            failures = tuple(item for item in report.items if item.status == "fail")
            # This answer's verification completed, so it is the best the loop
            # holds -- whatever happens next.
            best = current

            iterations.append(
                RepairIteration(
                    index=index,
                    answer_summary=current.summary,
                    edits=_edit_records(current),
                    total=counts.total,
                    passed=counts.passed,
                    failed=counts.failed,
                    unknown=counts.unknown,
                    unverifiable=counts.unverifiable,
                    failures=_failure_records(failures, approved),
                    unknown_req_ids=tuple(
                        item.req_id
                        for item in report.items
                        if item.status == "unknown"
                    ),
                    unverifiable_req_ids=tuple(
                        item.req_id
                        for item in report.items
                        if item.status == "unverifiable"
                    ),
                    warnings=outcome.warnings,
                    seconds=round(clock() - iteration_started, 3),
                    identical_to_previous=identical,
                )
            )

            # `all_pass` now means **neither producer** found a failure.
            # Terminating on the checker's opinion alone, after the prover had
            # refuted something, would be the loop reporting success for a run
            # it had proof was wrong (`0115` decision 4).
            if counts.failed == 0:
                termination = TerminationReason.ALL_PASS
                break
            if index >= cap:
                termination = TerminationReason.CAP
                reason = (
                    f"{counts.failed} requirement(s) still failed after "
                    f"{index} repair(s), which is the configured cap"
                )
                break
            if clock() >= deadline:
                termination = TerminationReason.TIMEOUT
                reason = (
                    f"the {window:g}s repair deadline had passed before "
                    f"repair {index + 1} could start"
                )
                break

            previous = current
            current = await repair_generated_code(
                provider,
                request=request,
                containers=containers,
                failures=iterations[-1].failures,
            )
            agent_calls += 1
            # `0097` decision 6 considered a fifth termination reason for this
            # and declined it: it is a terminal state `P13-H` would have to
            # display and `0081` decision 5's acceptance would have to account
            # for. Recorded as a finding on the next iteration instead.
            identical = current == previous
            index += 1

    except (JobCancelled, LeaseLost):
        # The checkpoint's own contract, not a repair failure: `run()` is
        # what turns `JobCancelled` into a `cancelled` row and a `LeaseLost`
        # into leaving the row to its new owner. Converting either into an
        # `aborted` trace here would report a stored answer for work the
        # user cancelled -- the exact lie `JobCancelled`'s docstring names.
        raise
    except Exception as exc:  # noqa: BLE001 - `0097` decision 6's safety property
        # Deliberately blanket. The named members are `RequirementsError` and
        # its three subclasses, `ProjectPathRejectedError`, `ApplyError`,
        # `SerializerError`, `ProviderError`, `ProviderNotConfiguredError`,
        # `StructuredOutputError`, `SpanMismatchError` and
        # `QuoteResolutionError` -- but enumerating them would make the
        # property *"the loop never fails a generation"* true only of the
        # failures somebody thought of, and the whole value of the property is
        # that it holds for the ones nobody did.
        termination = TerminationReason.ABORTED
        reason = f"{type(exc).__name__}: {exc}"

    return RepairOutcome(
        answer=best,
        trace=RepairTrace(
            job_id=job_id,
            termination=termination,
            reason=reason,
            max_iterations=cap,
            deadline_seconds=window,
            agent_calls=agent_calls,
            seconds=round(clock() - started, 3),
            iterations=tuple(iterations),
        ),
    )


__all__ = [
    "ONE_AGENT_CALL_SECONDS",
    "REPAIR_DEADLINE_SECONDS",
    "REPAIR_DEADLINE_SECONDS_ENV",
    "REPAIR_ENABLED",
    "REPAIR_ENABLED_ENV",
    "REPAIR_MAX_ITERATIONS",
    "REPAIR_MAX_ITERATIONS_ENV",
    "ProduceContainers",
    "ProveProperties",
    "RepairOutcome",
    "repair_enabled",
    "resolve_deadline_seconds",
    "resolve_max_iterations",
    "run_repair_loop",
    "worst_case_seconds",
]
