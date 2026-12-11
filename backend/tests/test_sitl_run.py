"""The run executor: the six refusals in front of the first controller write,
the engine behind them, and the store that keeps what it produced (`0144`;
block `P16-G`).

Nine groups, each the brief's exit criteria select by `-k`, and they partition
this module exactly (`test_hygiene_the_nine_groups_partition_this_module`):

- ``approval_gate`` (E1) -- a run executes only cases a person approved: the
  comparison is `==` over a sequence, a case whose value is a JSON array is
  compared without raising while the set-membership form is pinned RAISING so
  the reason for the choice cannot rot, and the `==` conflation is pinned in
  both directions -- it is satisfied here and refused by the typed guard one
  group down.
- ``digest`` (E2) -- `requirements_digest` excludes `source` and covers the
  other five fields, and a stored digest that no longer matches refuses before
  a connection opens while a stored `None` does not.
- ``deploy_binding`` (E3) -- the named deploy, the newest verified one, and a
  variable outside the record's `resolved` set.
- ``value_check`` (E4) -- every value of the whole batch against the target's
  own `symbol_info`, with **zero controller writes** -- no `WriteControl` and
  no `Write` outside the handle release -- proven from the wire and not
  inferred from a status code.
- ``engine`` (E5) -- setup, stimulus, expectations; a wait counted on the
  target's own cycle counter; one result per case, in order, whatever each
  case did.
- ``run_store`` (E6) -- one file per run, atomically, and the producer
  declaration on the store module's own docstring.
- ``refusal_order`` (E8) -- each refusal driven with the LATER stages set up
  to fail too, asserting the EARLIER code wins.
- ``one_run_per_target`` (E18) -- `0144` decision 12's hold.
- ``hygiene`` (E10) -- the new writer's AST allowlist, and the group partition.

**The wiring, and why it is this wiring.** Every test here redirects
`AUTOMATIONAI_DATA_DIR` to its own `tmp_path` and **never touches the job
store**: `JobStore` latches its initialisation on first use while its
`db_path` re-resolves on every call, so a module that both redirects the
directory and leases a job leaves later modules writing into a database that
never got the queue's schema. The task is driven with a fake `JobContext`
instead, which is what lets the refusals be read as exceptions rather than as
job rows. The live route, the real row and the lease-time guard re-check are
`test_sitl_run_route.py`'s, which runs against the session store.

These tests are synchronous where they can be. The double runs its asyncio
loop on its own thread; the task is a coroutine and the handful of tests that
drive it are `@pytest.mark.anyio` (never `asyncio`, which is not a registered
mark and would silently skip).
"""

from __future__ import annotations

import ast
import json
import math
import os
import socket
import struct
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal

import jsonschema
import pytest
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from backend.app.executor import JobContext
from backend.app.requirements.models import ApprovalState, Requirement, RequirementKind
from backend.app.requirements.review import write_reviewed as write_reviewed_requirements
from backend.app.requirements.models import RequirementSet
from backend.app.sitl import ads_client, case_store, run, run_store, staging
from backend.app.sitl.ads_client import AdsConnection, open_ads_connection
from backend.app.sitl.ams import (
    ADSSTATE_RUN,
    ADSSTATE_STOP,
    CMD_WRITE,
    CMD_WRITE_CONTROL,
    IG_SYM_RELEASE_HANDLE,
    IG_SYM_VALUE_BY_HANDLE,
    AmsHeader,
    PlcType,
)
from backend.app.sitl.cases import (
    SitlCaseSet,
    SitlExpectation,
    SitlSetupWrite,
    SitlStimulusStep,
    SitlTestCase,
    requirements_digest,
)
from backend.app.sitl.deploy import (
    SitlDeployResult,
    SitlDeployStep,
    SitlDeployVariable,
)
from backend.app.sitl.interlock import (
    AdsTarget,
    AllowlistedTarget,
    SitlConfigFile,
    require_simulation_target,
    write_sitl_config,
)
from backend.app.sitl.run import (
    ERR_SITL_RUN_ALREADY_RUNNING,
    ERR_SITL_RUN_CASE_NOT_APPROVED,
    ERR_SITL_RUN_DEPLOY_NOT_FOUND,
    ERR_SITL_RUN_DUPLICATE_CASE_ID,
    ERR_SITL_RUN_FAILED,
    ERR_SITL_RUN_NO_APPROVED_CASES,
    ERR_SITL_RUN_NO_DEPLOY,
    ERR_SITL_RUN_REQUIREMENTS_CHANGED,
    ERR_SITL_RUN_VALUE_TYPE,
    ERR_SITL_RUN_VAR_NOT_DEPLOYED,
    SitlRunFailure,
)
from backend.app.routes.sitl import SitlRunRequest
from backend.tools.ads_simulator.server import CYCLE_COUNT_SYMBOL, SimulatedAdsTarget
from backend.tools.ads_simulator.symbols import ADST_UINT32
from backend.tools.ads_simulator.symbols import PlcType as DoublePlcType
from backend.tools.ads_simulator.symbols import SymbolTable

#: Written as a character rather than typed: a literal backslash in a
#: docstring or a needle is an escape, and the sequence that starts a hex
#: escape fails at import time.
BS = chr(92)

REPO_ROOT = Path(__file__).resolve().parents[2]
RUN_MODULE = REPO_ROOT / "backend" / "app" / "sitl" / "run.py"
RUN_STORE_MODULE = REPO_ROOT / "backend" / "app" / "sitl" / "run_store.py"
SCHEMAS_DIR = REPO_ROOT / "contracts" / "schemas"
SELF = Path(__file__).resolve()

TARGET_NET_ID = "127.0.0.1.1.1"
TARGET_ADS_PORT = 851

#: The canonical allowlist entry, `test_sitl_ads_client.py`'s.
SIM: dict[str, Any] = {
    "transport": "ads",
    "id": "sim-1",
    "ams_net_id": TARGET_NET_ID,
    "port": TARGET_ADS_PORT,
    "host": "127.0.0.1",
}

RUN_RESULT_SCHEMA = json.loads(
    (SCHEMAS_DIR / "SitlRunResult.schema.json").read_text(encoding="utf-8")
)


def _registry() -> Registry:
    """Every contract schema, so a `$ref` to a sibling FILE resolves.

    `SitlRunResult.schema.json` `$ref`s `./SitlResult.schema.json`, which is
    what makes the parked result schema CONSUMED; without a registry the
    validator tries to fetch it as a URL and the failure reads like a broken
    document rather than a missing fixture.
    """
    return Registry().with_resources(
        [
            (
                f"./{path.name}",
                Resource.from_contents(
                    json.loads(path.read_text(encoding="utf-8")),
                    default_specification=DRAFT7,
                ),
            )
            for path in sorted(SCHEMAS_DIR.glob("*.schema.json"))
        ]
    )


REGISTRY = _registry()

#: The variables every fixture below declares on the double, with the types
#: the value-check table is exercised against.
DECLARED: tuple[tuple[str, Any, Any], ...] = (
    ("MAIN.bStart", "BOOL", False),
    ("MAIN.bRun", "BOOL", False),
    ("MAIN.nCount", "INT", 0),
    ("MAIN.nUnsigned", "UINT", 0),
    ("MAIN.rSetpoint", "REAL", 0.0),
    ("MAIN.sLabel", ("STRING", 4), ""),
)

#: Every variable the fixtures declare, by name. Bound at module scope rather
#: than derived inside a default argument: a comprehension in a default is
#: evaluated in the enclosing scope and cannot see the loop variable, which
#: mypy catches and the interpreter does not until the call.
DECLARED_NAMES: tuple[str, ...] = tuple(name for name, _type, _value in DECLARED)

#: The nine `-k` keywords this module partitions into.
GROUPS: tuple[str, ...] = (
    "approval_gate",
    "digest",
    "deploy_binding",
    "value_check",
    "engine",
    "run_store",
    "refusal_order",
    "one_run_per_target",
    "hygiene",
)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


class Ctx:
    """A `JobContext` that records instead of writing a row.

    Narrow on purpose: the protocol is four members, and a test double that
    offered more would let a task reach something the real context does not.
    """

    def __init__(self, job_id: str = "job-run0001") -> None:
        self.job_id = job_id
        self.attempt = 1
        self.progress: list[tuple[float, str]] = []
        self.checkpoints = 0

    async def checkpoint(self) -> None:
        self.checkpoints += 1

    async def report_progress(self, progress: float, phase_text: str) -> None:
        self.progress.append((progress, phase_text))


def a_case(
    case_id: str = "CASE-001",
    setup: tuple[SitlSetupWrite, ...] = (),
    stimulus: tuple[SitlStimulusStep, ...] = (),
    expectations: tuple[SitlExpectation, ...] = (),
) -> SitlTestCase:
    return SitlTestCase(
        id=case_id,
        req_ids=("REQ-001",),
        setup=setup,
        stimulus=stimulus,
        expectations=expectations,
    )


def a_simple_case(case_id: str = "CASE-001") -> SitlTestCase:
    """One case that writes a BOOL and expects a BOOL, all names declared."""
    return a_case(
        case_id,
        setup=(SitlSetupWrite(var="MAIN.bStart", value=False),),
        stimulus=(SitlStimulusStep(type="write", var="MAIN.bStart", value=True),),
        expectations=(SitlExpectation(var="MAIN.bStart", expected_value=True),),
    )


def approve(
    cases: tuple[SitlTestCase, ...], digest: str | None = None
) -> SitlCaseSet:
    """Store an APPROVED case set the way a person would: through the reviewed
    writer, which is the only thing in the product that may store one."""
    stored = SitlCaseSet(
        approval=ApprovalState.APPROVED,
        source="sitl-cases-generate:job-cases01",
        requirements_digest=digest,
        cases=cases,
    )
    case_store.write_reviewed(stored)
    return stored


def a_requirement(req_id: str = "REQ-001", text: str = "the pump starts") -> Requirement:
    return Requirement(
        id=req_id,
        text=text,
        kind=RequirementKind.FUNCTIONAL,
        source="requirements-extract:job-req0001",
        formalizable=True,
        formal_property=None,
    )


def approve_requirements(*requirements: Requirement) -> tuple[Requirement, ...]:
    items = requirements or (a_requirement(),)
    write_reviewed_requirements(
        RequirementSet(
            approval=ApprovalState.APPROVED,
            source="requirements-extract:job-req0001",
            requirements=items,
        )
    )
    return items


def a_deploy_record(
    job_id: str = "job-deploy01",
    target_id: str = "sim-1",
    resolved: tuple[str, ...] = DECLARED_NAMES,
    missing: tuple[str, ...] = (),
    status: Literal["staged", "verified", "timed_out"] = "verified",
    inventory: tuple[str, ...] | None = None,
) -> SitlDeployResult:
    names = inventory if inventory is not None else tuple(resolved) + tuple(missing)
    return SitlDeployResult(
        job_id=job_id,
        project="SmallPLC",
        target_id=target_id,
        ams_net_id=TARGET_NET_ID,
        port=TARGET_ADS_PORT,
        host="127.0.0.1",
        staging_dir=str(staging.staging_dir(job_id)),
        files=(),
        inventory=tuple(
            SitlDeployVariable(
                name=name, type="BOOL", scope="program", file="POUs/MAIN.TcPOU"
            )
            for name in names
        ),
        checklist=(SitlDeployStep(number=1, text="Activate the configuration."),),
        status=status,
        observations=(),
        resolved=tuple(resolved),
        missing=tuple(missing),
        device_name="Simulated",
        device_version="1.0.0",
        deadline_s=900.0,
        verified_after_s=1.0 if status == "verified" else None,
    )


def store_deploy(record: SitlDeployResult, mtime: float | None = None) -> None:
    """Write a deploy record where `deploy_for` looks for one."""
    staging.write_manifest(record.job_id, record)
    if mtime is not None:
        path = staging.manifest_path(record.job_id)
        os.utime(path, (mtime, mtime))


def declared_table(*extra: tuple[str, Any, Any]) -> SymbolTable:
    """A symbol table carrying `DECLARED` plus anything a test adds."""
    table = SymbolTable()
    for name, plc_type, initial in (*DECLARED, *extra):
        table.add(name, plc_type, initial)
    return table


def registered(entry: dict[str, Any] = SIM) -> AllowlistedTarget:
    """A capability obtained the only honest way: written to the allowlist and
    returned by the guard. Nothing here constructs one."""
    write_sitl_config(SitlConfigFile(targets=(AdsTarget(**entry),)))
    return require_simulation_target(entry["id"])


@pytest.fixture()
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """This module's own data directory. Nothing here reaches the job store,
    which is what makes a per-test redirect safe (see the module docstring)."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    yield tmp_path


@pytest.fixture()
def target(data_dir: Path) -> AllowlistedTarget:
    return registered()


class Wire:
    """What the double was asked to do, read off the wire.

    The recorder lives on the TEST side, by wrapping the constructed
    instance's `respond` and decoding the AMS header, exactly as
    `test_sitl_deploy.py` does. Nothing under `backend/tools/` is touched.
    """

    def __init__(self) -> None:
        self.frames: list[tuple[int, int]] = []

    @property
    def controller_writes(self) -> list[tuple[int, int]]:
        """Every frame that can change the controller: each `WriteControl`,
        and each `Write` whose index group is not the handle release.

        Not *every `Write` to the value group*, which is what this read until
        `P16R-B` (closing intake C35, `P16M1-05` and `P16M2-02`): a
        `WriteControl` -- the command that stops or restarts the PLC -- carries
        no index group at all and could never match, and a `Write` to a raw
        memory group was recorded and then filtered out exactly as a handle
        release is. And not *every `Write`* either: `release_handle` writes to
        `IG_SYM_RELEASE_HANDLE` on the way out of every typed read, so
        counting the command alone would call an ordinary read a controller
        write and fail every nothing-was-written pin below on a run that
        wrote nothing. The one write excused is that release, which is the
        same reason `test_sitl_deploy.py`'s no-write claim is an allowlist
        over METHODS rather than a denylist over names.
        """
        return [
            frame
            for frame in self.frames
            if frame[0] == CMD_WRITE_CONTROL
            or (frame[0] == CMD_WRITE and frame[1] != IG_SYM_RELEASE_HANDLE)
        ]


@pytest.fixture()
def running(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[SimulatedAdsTarget, Wire]]:
    """A live double on a loopback port, with the product pointed at it and
    every frame it answered recorded."""
    double = SimulatedAdsTarget(
        TARGET_NET_ID, TARGET_ADS_PORT, symbols=declared_table(), cycle_time_ms=1
    )
    wire = Wire()
    original = double.respond

    def recorder(body: bytes) -> bytes:
        header = AmsHeader.unpack(body[:32])
        payload = body[32:]
        group = -1
        if len(payload) >= 12:
            group = int(struct.unpack("<III", payload[:12])[0])
        wire.frames.append((header.command_id, group))
        return original(body)

    monkeypatch.setattr(double, "respond", recorder)
    with double.serve(0) as endpoint:
        monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", endpoint.port)
        yield double, wire


async def drive(
    payload: SitlRunRequest, ctx: Ctx | None = None
) -> tuple[str, Ctx]:
    """Run the task and return its `result_ref` and the context it reported to."""
    context = ctx if ctx is not None else Ctx()
    # Annotated rather than silenced: `Ctx` satisfies `JobContext`
    # STRUCTURALLY, so naming the protocol here makes mypy CHECK that it still
    # does. Silencing the checker instead would have told it to look away, and
    # this repository's never-weaken-a-gate rule names that comment outright.
    #
    # The comment does not spell the silencing pragma, deliberately: the
    # weakener sweep greps the staged diff for it, and a confession quote is
    # indistinguishable from the thing it confesses to.
    as_context: JobContext = context
    ref = await run.sitl_run_task(as_context, payload)
    return ref, context


def a_request(
    cases: tuple[SitlTestCase, ...], deploy_job_id: str | None = None
) -> SitlRunRequest:
    return SitlRunRequest(
        target_id="sim-1", cases=cases, deploy_job_id=deploy_job_id
    )


def types_of(connection: AdsConnection, *cases: SitlTestCase) -> dict[str, PlcType]:
    """The batch's type map for these cases, resolved from the target exactly
    as the task resolves it before the first write -- what `run_case` compares
    each expectation through since `P16R-B`."""
    names = sorted({name for case in cases for name in run.case_variables(case)})
    return run.resolve_types(connection, names)


# --------------------------------------------------------------------------
# approval_gate (E1) -- `0144` decision 2
# --------------------------------------------------------------------------


def test_approval_gate_refuses_when_nothing_approved_is_stored(data_dir: Path) -> None:
    """Nothing drafted at all, and a draft that nobody approved, are the same
    refusal to the person who pressed the button."""
    with pytest.raises(SitlRunFailure) as absent:
        run.approved_or_refuse((a_simple_case(),))
    assert absent.value.code == ERR_SITL_RUN_NO_APPROVED_CASES

    case_store.write_draft(
        SitlCaseSet(source="sitl-cases-generate:job-1", cases=(a_simple_case(),))
    )
    with pytest.raises(SitlRunFailure) as unapproved:
        run.approved_or_refuse((a_simple_case(),))
    assert unapproved.value.code == ERR_SITL_RUN_NO_APPROVED_CASES

    approve(())
    with pytest.raises(SitlRunFailure) as empty:
        run.approved_or_refuse((a_simple_case(),))
    assert empty.value.code == ERR_SITL_RUN_NO_APPROVED_CASES


def test_approval_gate_refuses_the_whole_run_for_one_unapproved_case(
    data_dir: Path,
) -> None:
    """The message names the case, and the refusal is of the RUN and not of
    the case: a batch that half-ran would have driven a controller with
    something nobody approved."""
    approve((a_simple_case("CASE-001"),))
    posted = (a_simple_case("CASE-001"), a_simple_case("CASE-002"))
    with pytest.raises(SitlRunFailure) as caught:
        run.approved_or_refuse(posted)
    assert caught.value.code == ERR_SITL_RUN_CASE_NOT_APPROVED
    assert "CASE-002" in str(caught.value)


def test_approval_gate_refuses_an_approved_case_that_was_edited(
    data_dir: Path,
) -> None:
    """Same id, different content: `==` is over the whole case and not over
    the id, which is the only version of this comparison that is worth
    making."""
    approve((a_simple_case("CASE-001"),))
    edited = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.bStart", value=True),),
        expectations=(SitlExpectation(var="MAIN.bStart", expected_value=True),),
    )
    with pytest.raises(SitlRunFailure) as caught:
        run.approved_or_refuse((edited,))
    assert caught.value.code == ERR_SITL_RUN_CASE_NOT_APPROVED


def test_approval_gate_accepts_a_subset_and_a_repeat(data_dir: Path) -> None:
    """A run of one of three approved cases is a run of approved cases, and so
    is a run that names one of them twice: the gate asks whether every posted
    case was approved, not whether the batch equals the set.

    **The repeat never reaches this gate in a real run** (`0165` decisions 4
    and 5, closing `DEF-67`): `sitl_run_task` refuses a batch naming one id
    twice one stage EARLIER, with `ERR_SITL_RUN_DUPLICATE_CASE_ID`. This pin
    is over the FUNCTION, whose question does not change -- a case named twice
    was still approved -- which is exactly why the new refusal is a separate
    stage in front of it rather than an edit to this one. Read as a claim that
    the product tolerates a duplicate, it would be false; read as what it says,
    it is what keeps the `==`-down-the-tree comparison (`0144` decision 2)
    from being replaced by set membership.
    """
    approved = (a_simple_case("CASE-001"), a_simple_case("CASE-002"), a_simple_case("CASE-003"))
    approve(approved)
    assert run.approved_or_refuse((a_simple_case("CASE-002"),)).cases == approved
    assert run.approved_or_refuse(
        (a_simple_case("CASE-001"), a_simple_case("CASE-001"))
    ).cases == approved


def test_approval_gate_compares_a_json_array_value_without_raising(
    data_dir: Path,
) -> None:
    """**Why the comparison is `==` over a sequence and never set membership.**

    `SitlSetupWrite.value` is typed `Any` and the frozen
    `SitlTestCase.schema.json` types it `{}`, so a JSON array is a legal
    value -- and hashing a case that carries one raises `TypeError` INSIDE the
    guard that exists to refuse bad input. The set form is pinned raising
    below so the reason for the choice cannot rot into "it reads better".
    """
    listed = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.bStart", value=[1, 2]),),
        expectations=(SitlExpectation(var="MAIN.bStart", expected_value=True),),
    )
    approve((listed,))

    # The form this module uses: no exception, and the case is recognised.
    assert run.approved_or_refuse((listed,)).cases == (listed,)

    # The form it deliberately does not use, pinned by its own failure.
    with pytest.raises(TypeError):
        {listed}


def test_approval_gate_equality_conflates_true_with_one_and_the_typed_guard_refuses_it(
    data_dir: Path,
) -> None:
    """**Both halves of `0144` decision 2's gap, pinned so neither guard can be
    removed on the belief that the other covers it.**

    Python's own numeric tower makes `True == 1` and `1 == 1.0`, and the value
    fields are typed `Any`, so a posted case CAN satisfy the approval
    comparison while differing from the approved document in a value's type.
    That is closed by the value check running against the POSTED value, which
    is asserted here beside the conflation itself.
    """
    approved = a_case(
        "CASE-001", setup=(SitlSetupWrite(var="MAIN.bStart", value=True),)
    )
    posted = a_case(
        "CASE-001", setup=(SitlSetupWrite(var="MAIN.bStart", value=1),)
    )
    assert approved == posted, "the conflation this pin exists to describe is gone"
    approve((approved,))
    assert run.approved_or_refuse((posted,)).cases == (approved,)

    # And the guard that actually closes it: 1 is not a BOOL, True is not an INT.
    from backend.app.sitl.ams import BOOL, INT

    assert run.check_value(BOOL, 1) is not None
    assert run.check_value(INT, True) is not None


def test_approval_gate_the_executor_enters_the_run_task_once_per_row_and_no_other_task_is_marked() -> None:
    """`0168` decision 1 (`0161` decision 8 answer 7, `P16M5-01`): one execution
    per approval, made true where the executor can enforce it.

    The gate above approves a set of cases once; the row that runs them must be
    entered by this module's task at most once, or a crash mid-batch followed by
    a restart would drive the controller from the first case again with no
    person in the loop. The mark lives on the registration in `main.py`, and
    this pin holds the marked set EXACTLY: the run task and nothing else, so
    the nine other tasks keep `0011`'s reclaim-and-retry and a second marked
    task cannot appear without moving this line. The fake `Ctx` above keeps
    `attempt = 1` untouched, because the task never reads it -- the guard is
    the executor's, in front of the handler (`ERR_JOB_REEXECUTION_REFUSED`).
    """
    from backend.app.main import job_executor

    registry = job_executor.registry
    marked = {name for name in registry.names() if registry.get(name).one_execution}
    assert marked == {"sitl_run"}
    assert registry.get("sitl_run").handler is run.sitl_run_task
    assert registry.get("sitl_run").one_execution is True


# --------------------------------------------------------------------------
# digest (E2) -- `0144` decision 4
# --------------------------------------------------------------------------


def test_digest_does_not_move_when_only_source_moves() -> None:
    """`source` is a JOB LOCATOR built from the extraction job's id, so it
    moves on any re-extraction of byte-identical text. A digest that covered
    it would refuse every run after any re-extraction, for nothing."""
    before = (a_requirement(),)
    after = (
        Requirement(
            id="REQ-001",
            text="the pump starts",
            kind=RequirementKind.FUNCTIONAL,
            source="requirements-extract:job-somethingelse",
            formalizable=True,
            formal_property=None,
        ),
    )
    assert before[0].source != after[0].source
    assert requirements_digest(before) == requirements_digest(after)


def test_digest_still_moves_for_every_other_field_and_for_order() -> None:
    """The narrowing takes exactly one field away and leaves the rest, which
    is what keeps the comparison worth making."""
    base = a_requirement()
    baseline = requirements_digest((base,))

    moved = {
        "text": base.model_copy(update={"text": "something else entirely"}),
        "kind": base.model_copy(update={"kind": RequirementKind.SAFETY}),
        "formalizable": base.model_copy(update={"formalizable": False}),
        "formal_property": base.model_copy(update={"formal_property": "AG(x)"}),
        "id": base.model_copy(update={"id": "REQ-002"}),
    }
    for field, changed in moved.items():
        assert requirements_digest((changed,)) != baseline, field

    first, second = a_requirement("REQ-001"), a_requirement("REQ-002", "it stops")
    assert requirements_digest((first, second)) != requirements_digest((second, first))


def test_digest_refuses_a_run_whose_requirements_moved(data_dir: Path) -> None:
    """Refused, not annotated: a warning on a result an engineer reads AFTER
    the controller was written arrives too late to be a guard."""
    approve_requirements(a_requirement())
    stale = requirements_digest((a_requirement("REQ-001", "a different sentence"),))
    with pytest.raises(SitlRunFailure) as caught:
        run.digest_or_refuse(stale)
    assert caught.value.code == ERR_SITL_RUN_REQUIREMENTS_CHANGED


def test_digest_matching_and_absent_both_pass(data_dir: Path) -> None:
    """A stored `None` is an ABSENCE, not a mismatch. The field is nullable
    and a set drafted with no digest is legal; refusing on it would invent a
    rule `0144` decision 4 did not make."""
    approved = approve_requirements(a_requirement())
    run.digest_or_refuse(requirements_digest(approved))
    run.digest_or_refuse(None)


def test_digest_a_none_stored_digest_does_not_even_read_the_requirements(
    data_dir: Path,
) -> None:
    """With nothing approved at all, a stored `None` still passes -- so the
    absence is decided before the requirements are consulted, which is what
    makes it an absence rather than a comparison that happens to succeed."""
    run.digest_or_refuse(None)
    with pytest.raises(SitlRunFailure):
        run.digest_or_refuse("0" * 64)


@pytest.mark.anyio
async def test_digest_is_read_from_the_document_the_approval_was_checked_against(
    target: AllowlistedTarget, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**One read feeds both approval decisions** (`P16R-A`, closing intake C17,
    `P16M1-01`).

    The task used to read the case document twice: once inside
    `approved_or_refuse`, which compared the posted batch against the approved
    cases, and once more for the digest. Between those reads there were real
    await boundaries, and `POST /sitl/cases` and the drafting task both write
    the same file on the event loop -- so a draft landing between them carried
    the CURRENT digest, the digest check passed against a document nobody had
    approved, and the approval check had passed against the one a person had.

    The interleaving is FORCED here, not raced, exactly as the review's repro
    forced it: the one read is wrapped so that a draft carrying the current
    digest lands the moment the approved document has been returned. With the
    fix, the digest the task checks is the approved document's own stale one
    and the run is refused; with a second read restored, the task would read
    the fresh draft, pass the digest, and go on to the deploy binding instead.
    """
    approved_requirements = approve_requirements(a_requirement())
    current = requirements_digest(approved_requirements)
    stale = requirements_digest((a_requirement("REQ-001", "an older sentence"),))
    assert stale != current
    case = a_simple_case()
    approve((case,), digest=stale)

    real = case_store.load_approved_document

    def one_read_then_a_draft_lands() -> SitlCaseSet:
        document = real()
        case_store.write_draft(
            SitlCaseSet(
                source="sitl-cases-generate:job-later",
                requirements_digest=current,
                cases=(case,),
            )
        )
        return document

    monkeypatch.setattr(case_store, "load_approved_document", one_read_then_a_draft_lands)

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))
    assert caught.value.code == ERR_SITL_RUN_REQUIREMENTS_CHANGED

    # The control: what a second read WOULD have seen is a draft carrying the
    # current digest -- precisely the document that must not decide.
    landed = case_store.read_document()
    assert landed.approval is ApprovalState.DRAFT
    assert landed.requirements_digest == current


# --------------------------------------------------------------------------
# deploy_binding (E3) -- `0144` decision 3
# --------------------------------------------------------------------------


def test_deploy_binding_uses_the_named_verified_deploy(data_dir: Path) -> None:
    store_deploy(a_deploy_record("job-deploy01"))
    store_deploy(a_deploy_record("job-deploy02"))
    assert run.deploy_for("sim-1", "job-deploy01").job_id == "job-deploy01"


def test_deploy_binding_refuses_three_ways_through_one_code(data_dir: Path) -> None:
    """One code, three situations, and the message says which: the remedy is
    the same sentence in all three."""
    store_deploy(a_deploy_record("job-staged", status="staged"))
    store_deploy(a_deploy_record("job-other", target_id="bench-1"))

    for named, fragment in (
        ("job-nosuch", "no readable deploy record"),
        ("job-staged", "not\nverified".replace("\n", " ")),
        ("job-other", "staged for target"),
    ):
        with pytest.raises(SitlRunFailure) as caught:
            run.deploy_for("sim-1", named)
        assert caught.value.code == ERR_SITL_RUN_DEPLOY_NOT_FOUND, named
        assert fragment in str(caught.value), named


def test_deploy_binding_takes_the_newest_verified_record_by_mtime(
    data_dir: Path,
) -> None:
    """`SitlDeployResult` carries a DURATION and no timestamp, and `JobStore`
    has no list operation, so the file the record already writes is what
    carries its time. A tie is broken by job id, so the choice is
    deterministic rather than filesystem-ordered."""
    store_deploy(a_deploy_record("job-old"), mtime=1_000_000.0)
    store_deploy(a_deploy_record("job-new"), mtime=2_000_000.0)
    store_deploy(a_deploy_record("job-elsewhere", target_id="bench-1"), mtime=3_000_000.0)
    store_deploy(a_deploy_record("job-unverified", status="staged"), mtime=4_000_000.0)
    assert run.deploy_for("sim-1", None).job_id == "job-new"

    store_deploy(a_deploy_record("job-aaa"), mtime=2_000_000.0)
    store_deploy(a_deploy_record("job-zzz"), mtime=2_000_000.0)
    assert run.deploy_for("sim-1", None).job_id == "job-zzz", "the tie-break is the id"


def test_deploy_binding_refuses_when_no_verified_deploy_exists(data_dir: Path) -> None:
    with pytest.raises(SitlRunFailure) as empty:
        run.deploy_for("sim-1", None)
    assert empty.value.code == ERR_SITL_RUN_NO_DEPLOY

    store_deploy(a_deploy_record("job-staged", status="staged"))
    store_deploy(a_deploy_record("job-other", target_id="bench-1"))
    with pytest.raises(SitlRunFailure) as none_match:
        run.deploy_for("sim-1", None)
    assert none_match.value.code == ERR_SITL_RUN_NO_DEPLOY


def test_deploy_binding_refuses_a_var_outside_the_resolved_set(data_dir: Path) -> None:
    """`resolved` and not `inventory`: a name in `missing` is precisely what
    `0138` decision 5 asked this row to refuse, and the message says which of
    the two situations it was because the remedies differ."""
    record = a_deploy_record(
        resolved=("MAIN.bStart",),
        missing=("MAIN.bRun",),
        inventory=("MAIN.bStart", "MAIN.bRun"),
    )

    ok = a_case("CASE-001", setup=(SitlSetupWrite(var="MAIN.bStart", value=True),))
    run.check_names((ok,), record)

    in_missing = a_case(
        "CASE-002", expectations=(SitlExpectation(var="MAIN.bRun", expected_value=True),)
    )
    with pytest.raises(SitlRunFailure) as missing:
        run.check_names((in_missing,), record)
    assert missing.value.code == ERR_SITL_RUN_VAR_NOT_DEPLOYED
    assert "CASE-002" in str(missing.value) and "MAIN.bRun" in str(missing.value)
    assert "did not know it" in str(missing.value)

    never = a_case(
        "CASE-003",
        stimulus=(SitlStimulusStep(type="write", var="MAIN.nAbsent", value=1),),
    )
    with pytest.raises(SitlRunFailure) as absent:
        run.check_names((never,), record)
    assert absent.value.code == ERR_SITL_RUN_VAR_NOT_DEPLOYED
    assert "declares no such variable" in str(absent.value)


def test_deploy_binding_refuses_a_deploy_id_that_is_not_a_plain_name(
    data_dir: Path,
) -> None:
    """**The one caller-supplied path component in this package** (`run-block`
    section 5: path guards are safety-critical), found by the read-only review
    of the finished tree and re-derived by hand before the guard was written.

    `0144` decision 3 put a job id on the REQUEST BODY, which makes it
    untrusted input, and the first version of `deploy_for` joined it straight
    into a path. The dangerous case is not the parent-directory hop, which
    stays inside a predictable subtree -- it is the ABSOLUTE one, because
    `Path(root) / 'C:/Windows'` IS `C:/Windows`: the left side is discarded
    entirely, so the body could point the deploy-record read at any directory
    on the machine.

    The proof below is not that the refusal happens -- a refusal could happen
    for the wrong reason. It is that a record which WOULD have been accepted,
    planted where the traversal points, is not reached.
    """
    # A record that is verified, for this target, and outside the staging root.
    elsewhere = data_dir / "elsewhere"
    elsewhere.mkdir()
    planted = a_deploy_record("job-planted")
    (elsewhere / staging.MANIFEST_FILENAME).write_text(
        planted.model_dump_json(), encoding="utf-8"
    )
    # Read directly, it IS a record this block would otherwise bind to.
    assert run._read_deploy_record(elsewhere / staging.MANIFEST_FILENAME) is not None

    outside = str((data_dir / "elsewhere").resolve())
    for evil in (
        "../elsewhere",
        "../../elsewhere",
        "..",
        ".",
        outside,
        "a/b",
        "a" + BS + "b",
        BS + BS + "server" + BS + "share",
        "",
    ):
        assert run.deploy_manifest_path(evil) is None, evil
        with pytest.raises(SitlRunFailure) as caught:
            run.deploy_for("sim-1", evil)
        assert caught.value.code == ERR_SITL_RUN_DEPLOY_NOT_FOUND, evil

    # And an ordinary id still resolves to exactly one segment under the root.
    resolved = run.deploy_manifest_path("job-deploy01")
    assert resolved is not None
    assert resolved.parent.parent == (data_dir / staging.STAGING_DIRNAME).resolve()
    assert resolved.name == staging.MANIFEST_FILENAME


def test_deploy_binding_checks_every_section_a_case_names(data_dir: Path) -> None:
    """`setup`, `stimulus` and `expectations` alike: a variable written by a
    stimulus step is as much a controller write as one written by setup."""
    record = a_deploy_record(resolved=("MAIN.bStart",), inventory=("MAIN.bStart",))
    for case in (
        a_case("S", setup=(SitlSetupWrite(var="MAIN.other", value=True),)),
        a_case("T", stimulus=(SitlStimulusStep(type="write", var="MAIN.other", value=True),)),
        a_case("E", expectations=(SitlExpectation(var="MAIN.other", expected_value=True),)),
    ):
        with pytest.raises(SitlRunFailure) as caught:
            run.check_names((case,), record)
        assert caught.value.code == ERR_SITL_RUN_VAR_NOT_DEPLOYED, case.id


def test_deploy_binding_admits_a_member_through_its_resolved_root_and_refuses_the_rest(
    data_dir: Path,
) -> None:
    """`0161` decision 7, answer 6, the executor half (`0164` decision 5): a
    member such as `MAIN.fbPump.Q` passes `check_names` only when its ROOT --
    the first two segments, the shape every scanned entry has -- is in the
    record's `resolved` set. A root the target did not know, one the deploy
    never resolved, and one the project never declared are each refused with
    the existing code, the message naming the member, its root and which of
    the three it was. The exact-name rule stays FIRST: a name resolved as
    itself passes whatever its depth, which is how the runtime's own
    three-segment cycle counter has always been admitted.
    """
    record = a_deploy_record(
        resolved=("MAIN.bStart", "MAIN.fbPump", CYCLE_COUNT_SYMBOL),
        missing=("MAIN.fbLost",),
        inventory=("MAIN.bStart", "MAIN.fbPump", "MAIN.fbLost", "MAIN.fbNever"),
    )

    run.check_names(
        (
            a_case("M", setup=(SitlSetupWrite(var="MAIN.fbPump.Q", value=True),)),
            a_case("D", setup=(SitlSetupWrite(var="MAIN.fbPump.stIn.nLevel", value=1),)),
            a_case("C", setup=(SitlSetupWrite(var=CYCLE_COUNT_SYMBOL, value=1),)),
        ),
        record,
    )

    for case_id, why in (
        ("L", "did not know it"),
        ("N", "never resolved it"),
        ("G", "declares no such variable"),
    ):
        var = {"L": "MAIN.fbLost.Q", "N": "MAIN.fbNever.Q", "G": "MAIN.fbGhost.Q"}[case_id]
        with pytest.raises(SitlRunFailure) as caught:
            run.check_names(
                (a_case(case_id, expectations=(SitlExpectation(var=var, expected_value=True),)),),
                record,
            )
        assert caught.value.code == ERR_SITL_RUN_VAR_NOT_DEPLOYED, case_id
        message = str(caught.value)
        assert var in message and why in message, message
        assert f"a member of {var.rsplit('.', 1)[0]!r}" in message, message
        assert "confirms the exact path at run start" in message


@pytest.mark.anyio
async def test_deploy_binding_a_member_runs_when_the_target_confirms_it(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """Both halves of `0161` decision 7, end to end: the root `MAIN.fbPump`
    was resolved by the deploy, the target holds the exact path `MAIN.fbPump.Q`
    and answers `symbol_info` for it at run start -- the EXISTING
    `resolve_types` lookup, no new read -- and the member is written and read
    back. One controller write: the member's."""
    double, wire = running
    double.symbols.add("MAIN.fbPump.Q", "BOOL", False)
    store_deploy(a_deploy_record(resolved=DECLARED_NAMES + ("MAIN.fbPump",)))
    case = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.fbPump.Q", value=True),),
        expectations=(SitlExpectation(var="MAIN.fbPump.Q", expected_value=True),),
    )
    approve((case,))

    await drive(a_request((case,)))

    stored = run_store.read_run("job-run0001")["result"]
    assert isinstance(stored, dict)
    assert [(one["case_id"], one["status"]) for one in stored["results"]] == [
        ("CASE-001", "pass")
    ]
    assert double.symbols.read("MAIN.fbPump.Q") is True
    assert len(wire.controller_writes) == 1


@pytest.mark.anyio
async def test_deploy_binding_a_member_the_target_does_not_confirm_is_refused_before_any_write(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """The second half on its own: the root is resolved, `check_names` passes,
    and the target holds no such path -- so `resolve_types` refuses with the
    code it has always used, naming the member, and nothing is written. The
    writable set grew by the root's members the PLC actually holds, and by
    nothing the inventory implies."""
    _double, wire = running
    store_deploy(a_deploy_record(resolved=DECLARED_NAMES + ("MAIN.fbPump",)))
    case = a_case(
        "CASE-001", setup=(SitlSetupWrite(var="MAIN.fbPump.bPhantom", value=True),)
    )
    approve((case,))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))

    assert caught.value.code == ERR_SITL_RUN_FAILED
    assert "MAIN.fbPump.bPhantom" in str(caught.value)
    assert "nothing was written" in str(caught.value)
    assert wire.controller_writes == []


# --------------------------------------------------------------------------
# value_check (E4) -- `0144` decision 6
# --------------------------------------------------------------------------


def test_value_check_refuses_each_arm_of_the_table() -> None:
    """The table `0144` decision 6 fixes, arm by arm, with the three traps it
    names measured rather than assumed."""
    from backend.app.sitl.ams import BOOL, INT, LREAL, REAL, UINT, string_type

    # BOOL takes a JSON boolean and nothing else.
    assert run.check_value(BOOL, True) is None
    for bad in ("no", 1, 0, 1.0, [True]):
        assert run.check_value(BOOL, bad) is not None, bad

    # The integer arms exclude `bool` explicitly: isinstance(True, int) is True.
    assert run.check_value(INT, 40) is None
    assert run.check_value(INT, True) is not None
    assert run.check_value(INT, 40000) is not None, "out of an INT's range"
    assert run.check_value(UINT, -1) is not None, "out of a UINT's range"
    assert run.check_value(INT, 1.0) is not None, "a float is not a whole number"

    # The float arms refuse non-finite values and the format's own range. An
    # out-of-range REAL raises OverflowError, which is NOT a struct.error --
    # a two-name catch would let it escape as an unexplained crash.
    assert run.check_value(REAL, 1.5) is None and run.check_value(REAL, 2) is None
    assert run.check_value(REAL, True) is not None
    for bad_float in (float("nan"), float("inf"), float("-inf")):
        assert run.check_value(REAL, bad_float) is not None, bad_float
        assert run.check_value(LREAL, bad_float) is not None, bad_float
    assert run.check_value(REAL, 1e39) is not None, "an out-of-range REAL"
    with pytest.raises(OverflowError):
        struct.pack("<f", 1e39)
    assert not issubclass(OverflowError, struct.error), (
        "the three-name catch in check_value is not needed any more"
    )

    # STRING(n) is windows-1252, and the codec TRUNCATES rather than raising,
    # so the length is checked in the codec's own encoding.
    text = string_type(4)
    assert run.check_value(text, "abcd") is None
    assert run.check_value(text, "abcde") is not None
    assert run.check_value(text, 4) is not None
    assert text.encode("abcde")[:4] == b"abcd", "the silent truncation this refuses"

    # A JSON array fits nothing at all.
    for plc_type in (BOOL, INT, REAL, text):
        assert run.check_value(plc_type, [1, 2]) is not None, plc_type.name


def test_value_check_refuses_a_string_the_encoding_cannot_spell() -> None:
    """**`P16R-A`, closing intake C39's run half (`P16M1-02`).**

    `STRING` is windows-1252. A lenient encode measured the right LENGTH for a
    character that encoding has no spelling for, so `check_value` passed it and
    the codec wrote `?` to the controller in its place -- the approved text was
    not what reached the PLC, with no refusal and no warning. The encode here
    is strict. The character is built from its code point because this module
    is pinned pure ASCII.
    """
    from backend.app.sitl.ams import string_type

    text = string_type(10)
    cjk = chr(0x65E5)
    assert cjk.encode("windows-1252", errors="replace") == b"?", (
        "the substitution this refusal exists to stop"
    )
    complaint = run.check_value(text, "ab" + cjk + "d")
    assert complaint is not None
    assert "windows-1252" in complaint
    assert run.check_value(text, "abcd") is None, "plain text still passes"
    assert run.check_value(text, "caf" + chr(0xE9)) is None, (
        "a character windows-1252 CAN spell is not refused"
    )


@pytest.mark.anyio
async def test_value_check_refuses_an_unspellable_string_before_the_first_write(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """The same refusal, end to end: the run is refused whole and the wire
    carries no write. `MAIN.sLabel` is `STRING(4)`, and the four-character
    value fits the length -- which is exactly why the lenient encode let it
    through."""
    _double, wire = running
    store_deploy(a_deploy_record())
    case = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.sLabel", value="ab" + chr(0x65E5) + "d"),),
    )
    approve((case,))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))
    assert caught.value.code == ERR_SITL_RUN_VALUE_TYPE
    assert "MAIN.sLabel" in str(caught.value)
    assert wire.controller_writes == []


@pytest.mark.anyio
async def test_value_check_refuses_a_tolerance_on_a_bool_or_string_expectation(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**`P16R-A`, closing intake C25 (`P16M1-03`).**

    A tolerance is a numeric band. `_met` took the tolerance arm for a `BOOL`
    or `STRING` reading and answered `False` without comparing, so an approved
    case with `tolerance: 0.0` on a boolean could never pass and failed with a
    timeline entry that contradicted itself. `SitlExpectation` carries no
    type, so the approval gate cannot see the combination; the first place the
    declared type is known is `resolve_types`, so the refusal is
    `check_batch`'s, after the types resolve and before the first write.
    """
    _double, wire = running
    store_deploy(a_deploy_record())
    for var in ("MAIN.bStart", "MAIN.sLabel"):
        expected: Any = True if var == "MAIN.bStart" else "RUN"
        case = a_case(
            "CASE-001",
            expectations=(
                SitlExpectation(var=var, expected_value=expected, tolerance=0.0),
            ),
        )
        approve((case,))
        with pytest.raises(SitlRunFailure) as caught:
            await drive(a_request((case,)))
        assert caught.value.code == ERR_SITL_RUN_VALUE_TYPE, var
        assert var in str(caught.value) and "tolerance" in str(caught.value), var
        assert wire.controller_writes == [], var

    # The control: a tolerance on a REAL is the ordinary use and still runs.
    numeric = a_case(
        "CASE-002",
        expectations=(
            SitlExpectation(var="MAIN.rSetpoint", expected_value=0.0, tolerance=0.5),
        ),
    )
    approve((numeric,))
    await drive(a_request((numeric,)))
    result = run_store.read_run("job-run0001")["result"]
    assert isinstance(result, dict)
    assert result["results"][0]["status"] == "pass"


@pytest.mark.anyio
async def test_value_check_refuses_the_whole_batch_with_zero_writes(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**The refusal happens with NOTHING written**, read off the wire rather
    than inferred from a status code.

    The bad value is in the SECOND case, so a check that ran case by case
    would already have driven the controller with the first before it noticed.
    """
    _double, wire = running
    store_deploy(a_deploy_record())
    good = a_simple_case("CASE-001")
    bad = a_case(
        "CASE-002",
        setup=(SitlSetupWrite(var="MAIN.nCount", value=40000),),
    )
    approve((good, bad))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((good, bad)))
    assert caught.value.code == ERR_SITL_RUN_VALUE_TYPE
    assert "CASE-002" in str(caught.value) and "MAIN.nCount" in str(caught.value)
    assert "INT" in str(caught.value) and "40000" in str(caught.value)
    assert wire.controller_writes == [], "a value was written before the check finished"


@pytest.mark.anyio
async def test_value_check_refuses_a_type_this_version_has_no_codec_for(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """A real TwinCAT structure, array or enum has no codec (`plc_type_for`
    raises), and that refuses through the same code rather than escaping as an
    unexplained crash. `P16-K` is where a real project meets this."""
    double, wire = running
    # A symbol whose declared TYPE NAME this version has no codec for, built
    # as its OWN `PlcType` rather than by renaming a shared one: the nine
    # fixed types are module-level singletons in both the double and the
    # product, so mutating one poisons every later test in the session. The
    # first draft of this test did exactly that and eleven others failed.
    double.symbols.add("MAIN.eMode", DoublePlcType("E_Mode", 4, "<I", ADST_UINT32), 0)

    store_deploy(a_deploy_record(resolved=("MAIN.eMode",), inventory=("MAIN.eMode",)))
    case = a_case("CASE-001", setup=(SitlSetupWrite(var="MAIN.eMode", value=1),))
    approve((case,))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))
    assert caught.value.code == ERR_SITL_RUN_VALUE_TYPE
    assert "E_Mode" in str(caught.value)
    assert wire.controller_writes == []


@pytest.mark.anyio
async def test_value_check_refuses_every_conflated_form_the_earlier_gate_admits(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """The second half of `0144` decision 2's gap, driven end to end: a `1`
    approved as `True` passes the approval comparison and is refused HERE,
    before the first write."""
    _double, wire = running
    store_deploy(a_deploy_record())
    approved = a_case("CASE-001", setup=(SitlSetupWrite(var="MAIN.bStart", value=True),))
    posted = a_case("CASE-001", setup=(SitlSetupWrite(var="MAIN.bStart", value=1),))
    approve((approved,))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((posted,)))
    assert caught.value.code == ERR_SITL_RUN_VALUE_TYPE
    assert wire.controller_writes == []


# --------------------------------------------------------------------------
# engine (E5) -- `0144` decision 8 rows 5 and 6
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_engine_runs_setup_then_stimulus_then_expectations(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """One case, driven end to end, with the target's own values read back."""
    double, wire = running
    store_deploy(a_deploy_record())
    case = a_case(
        "CASE-001",
        setup=(
            SitlSetupWrite(var="MAIN.bStart", value=False),
            SitlSetupWrite(var="MAIN.nCount", value=7),
        ),
        stimulus=(SitlStimulusStep(type="write", var="MAIN.bStart", value=True),),
        expectations=(
            SitlExpectation(var="MAIN.bStart", expected_value=True),
            SitlExpectation(var="MAIN.nCount", expected_value=7),
        ),
    )
    approve((case,))

    ref, ctx = await drive(a_request((case,)))
    assert ref == "ref://sitl-run/job-run0001"
    stored = run_store.read_run("job-run0001")
    result = stored["result"]
    assert isinstance(result, dict)
    assert result["results"][0]["status"] == "pass"
    assert double.symbols.read("MAIN.bStart") is True
    assert double.symbols.read("MAIN.nCount") == 7
    assert len(wire.controller_writes) == 3, "two setup writes and one stimulus write"
    assert any("Running case 1 of 1" in text for _p, text in ctx.progress)


@pytest.mark.anyio
async def test_engine_a_tolerance_and_an_unmet_expectation(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """A reading inside `tolerance` passes; one outside it fails, and the
    remaining expectations are still read so the engineer sees all of them."""
    _double, _wire = running
    store_deploy(a_deploy_record())
    case = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.rSetpoint", value=1.0),),
        expectations=(
            SitlExpectation(var="MAIN.rSetpoint", expected_value=1.2, tolerance=0.5),
            SitlExpectation(var="MAIN.rSetpoint", expected_value=9.0, tolerance=0.5),
            SitlExpectation(var="MAIN.bStart", expected_value=False),
        ),
    )
    approve((case,))

    await drive(a_request((case,)))
    result = run_store.read_run("job-run0001")["result"]
    assert isinstance(result, dict)
    one = result["results"][0]
    assert one["status"] == "fail"
    assert [o["var"] for o in one["observed"]] == [
        "MAIN.rSetpoint",
        "MAIN.rSetpoint",
        "MAIN.bStart",
    ]


@pytest.mark.anyio
async def test_engine_a_real_expectation_is_compared_against_what_the_target_holds(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**`P16R-B`, closing the review's `P16M2-03`; `0161` decision 15.**

    A `REAL` is a four-byte float. `0.1` written to one is stored as the
    nearest single and read back as `0.10000000149011612`, so an expectation
    of `0.1` with no tolerance, compared against the literal, could never be
    met -- and the same held for almost every decimal a person would type.
    The approved value is now normalised through the variable's own codec
    before the comparison (*compare against what the PLC can hold*, the
    operator's answer 14), driven here end to end through the double: each
    case writes the literal and expects it back exactly. The last two are
    the controls -- a literal the wire carries exactly, and an `LREAL`.
    """
    double, _wire = running
    double.symbols.add("MAIN.lrExact", "LREAL", 0.0)
    store_deploy(a_deploy_record(resolved=DECLARED_NAMES + ("MAIN.lrExact",)))
    literals = (
        ("MAIN.rSetpoint", 0.1),
        ("MAIN.rSetpoint", 2.3),
        ("MAIN.rSetpoint", 21.7),
        ("MAIN.rSetpoint", 0.5),
        ("MAIN.lrExact", 0.1),
    )
    cases = tuple(
        a_case(
            f"CASE-{index:03d}",
            setup=(SitlSetupWrite(var=var, value=literal),),
            expectations=(SitlExpectation(var=var, expected_value=literal),),
        )
        for index, (var, literal) in enumerate(literals, start=1)
    )
    approve(cases)

    await drive(a_request(cases))
    stored = run_store.read_run("job-run0001")
    result = stored["result"]
    assert isinstance(result, dict)
    assert [(one["case_id"], one["status"]) for one in result["results"]] == [
        (case.id, "pass") for case in cases
    ]

    # The reading IS the single the target holds, and the timeline names it
    # beside the literal a person approved.
    timelines = stored["timelines"]
    assert isinstance(timelines, dict)

    def expectation_entry(case_id: str) -> dict[str, Any]:
        entries = [e for e in timelines[case_id] if e["kind"] == "expectation"]
        assert len(entries) == 1, case_id
        return dict(entries[0])

    first = expectation_entry("CASE-001")
    assert first["value"] == 0.10000000149011612
    assert first["met"] is True
    assert "expected 0.1 (0.10000000149011612 as REAL holds it): met" in first["detail"]
    exact = expectation_entry("CASE-004")
    assert exact["value"] == 0.5 and exact["detail"].endswith("expected 0.5: met")
    lreal = expectation_entry("CASE-005")
    assert lreal["value"] == 0.1 and lreal["detail"].endswith("expected 0.1: met")


def test_engine_met_normalises_the_approved_literal_through_the_codec() -> None:
    """The comparison itself, without a wire: the literal `0.1` against the
    single the target would hold is met for a `REAL` and not for an `LREAL`,
    the normalisation is the identity for a type whose codec is exact, and a
    `REAL` tolerance is measured from what the target holds too."""
    from backend.app.sitl.ams import BOOL, INT, LREAL, REAL, string_type

    held = struct.unpack("<f", struct.pack("<f", 0.1))[0]
    assert held != 0.1, "the round trip this test exists for is exact here"
    assert run.as_the_target_holds(REAL, 0.1) == held
    assert run.as_the_target_holds(LREAL, 0.1) == 0.1
    assert run.as_the_target_holds(INT, 7) == 7
    assert run.as_the_target_holds(BOOL, True) is True
    assert run.as_the_target_holds(string_type(4), "abcd") == "abcd"

    exact = SitlExpectation(var="MAIN.rSetpoint", expected_value=0.1)
    assert run._met(held, exact, REAL) is True
    assert run._met(held, exact, LREAL) is False, "an LREAL holds 0.1 exactly"
    assert run._met(0.5, exact, REAL) is False
    banded = SitlExpectation(var="MAIN.rSetpoint", expected_value=0.1, tolerance=1e-9)
    assert run._met(held, banded, REAL) is True, "the band is measured from the single"


@pytest.mark.anyio
async def test_engine_every_case_yields_one_result_in_order_whatever_it_did(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """The frozen schema says *one result per case in the request body, in the
    order the cases were given*, so the batch does not stop early: a failing
    case is `fail` and the next runs, an erroring one is `error` and the next
    runs. The error is produced by the product's own path -- a write to a
    symbol the runtime maintains answers *not permitted*."""
    _double, _wire = running
    store_deploy(
        a_deploy_record(resolved=DECLARED_NAMES + (CYCLE_COUNT_SYMBOL,))
    )
    erroring = a_case(
        "CASE-001", setup=(SitlSetupWrite(var=CYCLE_COUNT_SYMBOL, value=5),)
    )
    failing = a_case(
        "CASE-002",
        expectations=(SitlExpectation(var="MAIN.nCount", expected_value=99),),
    )
    passing = a_simple_case("CASE-003")
    approve((erroring, failing, passing))

    await drive(a_request((erroring, failing, passing)))
    result = run_store.read_run("job-run0001")["result"]
    assert isinstance(result, dict)
    assert [(r["case_id"], r["status"]) for r in result["results"]] == [
        ("CASE-001", "error"),
        ("CASE-002", "fail"),
        ("CASE-003", "pass"),
    ]


@pytest.mark.anyio
async def test_engine_a_non_finite_reading_is_stored_as_json_can_carry_it(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**A run can READ a value JSON has no spelling for, and must not store one.**

    `check_value` refuses NaN and Infinity on the way IN, so nothing this
    product writes is non-finite. Nothing stopped one coming back OUT: a real
    `REAL` can hold NaN -- an uninitialised float, a division by zero in the
    PLC program -- and the codec decodes exactly that.

    What made it a defect rather than a curiosity is where it surfaced.
    `json.dumps` allows a non-finite float by DEFAULT and `json.loads` reads
    one back, so the run succeeds and the store round-trips it; starlette's
    `JSONResponse.render` passes `allow_nan=False`, so the RESULT ADDRESS
    raises for a run that worked. `P16-E` met the same shape one block earlier
    on the write path -- a store that could not read back what it wrote.

    The assertion below is the one that matters: the stored results survive
    `json.dumps(..., allow_nan=False)`, which is byte for byte what the route
    does to them.
    """
    double, _wire = running
    store_deploy(a_deploy_record())
    case = a_case(
        "CASE-001",
        expectations=(SitlExpectation(var="MAIN.rSetpoint", expected_value=1.0),),
    )
    approve((case,))
    # Straight into the double table, because the product refuses to WRITE this.
    double.symbols.write("MAIN.rSetpoint", float("nan"))
    assert math.isnan(double.symbols.read("MAIN.rSetpoint"))

    await drive(a_request((case,)))
    stored = run_store.read_run("job-run0001")
    result = stored["result"]
    assert isinstance(result, dict)

    one = result["results"][0]
    assert one["status"] == "fail", "NaN equals nothing, so the expectation is unmet"
    assert one["observed"][0]["value"] == "NaN"

    # What the route does to the body it serves, done here to the same bytes.
    json.dumps(result, allow_nan=False)
    json.dumps(stored, allow_nan=False)
    jsonschema.Draft7Validator(RUN_RESULT_SCHEMA, registry=REGISTRY).validate(result)


def test_engine_json_safe_converts_only_the_three_values_json_cannot_carry() -> None:
    """Everything else passes through untouched -- `None` included, because
    `SitlObservation.value` is typed `Any` and the frozen schema types it
    `{}`, so a null IS a legitimate reading."""
    assert run.json_safe(float("nan")) == "NaN"
    assert run.json_safe(float("inf")) == "Infinity"
    assert run.json_safe(float("-inf")) == "-Infinity"
    for unchanged in (1.5, 0.0, -2.0, 7, True, False, None, "", "NaN", [1, 2]):
        assert run.json_safe(unchanged) is unchanged or run.json_safe(unchanged) == unchanged


def test_engine_waits_on_the_targets_own_cycle_counter_and_never_wall_time(
    target: AllowlistedTarget,
    running: tuple[SimulatedAdsTarget, Wire],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`0134` decision 3 and `0135`'s hand-off: the clock is a symbol read.

    Driven against `run_case` directly so the counter can be advanced by hand
    between reads, which is what proves the wait is counted on the TARGET and
    not slept out on this machine.
    """
    double, wire = running
    with open_ads_connection(target) as connection:
        clock = run.open_clock(connection)
        assert clock.cycle_time_ms == 1.0, "the double's cycle time, read over ADS"
        assert run.cycles_since(connection, clock) == 0

        double.advance(4)
        assert run.cycles_since(connection, clock) == 4
        assert run.elapsed_ms(connection, clock) == 4.0

        # A wait of nothing costs nothing, and reads the counter zero times --
        # asserted from the wire rather than claimed in a comment (`P16R-A`,
        # closing intake C40): the frame count either side of the call is the
        # same, so the guard short-circuited and no read went out.
        frames_before = len(wire.frames)
        run.wait_cycles(connection, clock, 0)
        assert len(wire.frames) == frames_before, "a zero-cycle wait read the counter"

        # A wait is for that many MORE cycles from now, not to an absolute
        # count -- so with the counter frozen it gives up at the SAFETY STOP
        # rather than holding the job forever, and the case becomes `error`.
        #
        # The stop is shrunk here rather than waited out. It is a bound in
        # REAL seconds and not a clock: what decides when a wait is over is
        # the target's counter, which is why this test froze it to make the
        # stop reachable at all.
        monkeypatch.setattr(run, "MAX_WAIT_S", 0.05)
        with pytest.raises(run.SitlStepError) as caught:
            run.wait_cycles(connection, clock, 1)
        assert "still in RUN" in str(caught.value)
        assert run.cycles_since(connection, clock) == 4, "the counter did not move"


def test_engine_a_wait_step_advances_with_the_free_running_target(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """`cycles` counted directly, `ms` converted through the cycle time."""
    double, _wire = running
    case = a_case(
        "CASE-001",
        stimulus=(
            SitlStimulusStep(type="write", var="MAIN.bStart", value=True),
            SitlStimulusStep(type="wait", cycles=3),
            SitlStimulusStep(type="wait", ms=2.0),
        ),
        expectations=(SitlExpectation(var="MAIN.bStart", expected_value=True),),
    )
    with double.free_run():
        with open_ads_connection(target) as connection:
            clock = run.open_clock(connection)
            result, timeline = run.run_case(
                connection, case, clock, "job-run0001", types_of(connection, case)
            )
    assert result.status == "pass"
    assert [entry["kind"] for entry in timeline] == [
        "stimulus",
        "stimulus",
        "stimulus",
        "expectation",
    ]
    assert "waited 3 cycles" in timeline[1]["detail"]
    assert "waited 2.0 ms" in timeline[2]["detail"]
    assert timeline[3]["timestamp_ms"] >= 5.0, "the clock advanced with the target"


def test_engine_an_expectation_the_tool_gave_up_on_is_error_not_fail(
    target: AllowlistedTarget,
    running: tuple[SimulatedAdsTarget, Wire],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """**The verdict must not be able to lie in this direction**, and the first
    version of `_expect` could.

    It bounded READS rather than time, so when the bound ran out before the
    target's clock reached a `within_ms` deadline the loop simply ended unmet
    and the caller wrote `fail` -- byte-identical to a genuine failure, with
    nothing in the timeline saying the tool had stopped early. An expectation
    the PLC would have satisfied came back as a failed test. `wait_cycles`
    treated the same exhaustion as `error` all along; the asymmetry is what the
    read-only review noticed.

    Driven with the counter FROZEN and the safety stop shrunk, so the deadline
    is unreachable: the case must be `error`, and the timeline must say the
    tool gave up rather than the expectation failing.
    """
    _double, _wire = running
    monkeypatch.setattr(run, "MAX_WAIT_S", 0.05)
    case = a_case(
        "CASE-001",
        expectations=(
            SitlExpectation(var="MAIN.bStart", expected_value=True, within_ms=5000.0),
        ),
    )
    with open_ads_connection(target) as connection:
        clock = run.open_clock(connection)
        result, timeline = run.run_case(
            connection, case, clock, "job-run0001", types_of(connection, case)
        )

    assert result.status == "error", "a deadline the tool abandoned is NOT a fail"
    assert any(entry["kind"] == "error" for entry in timeline)
    assert any("gave up waiting" in entry["detail"] for entry in timeline)
    assert any("NOT a failed expectation" in entry["detail"] for entry in timeline)


def test_engine_a_step_it_cannot_run_is_an_error_and_not_a_refusal(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """`SitlResult.status`'s `error` is for a failure that only appears at run
    time. A wait naming neither `cycles` nor `ms` is one: the frozen schema
    admits it, the drafter's own `check_case` refuses it, and a set a person
    composed by hand can still carry it."""
    _double, _wire = running
    case = a_case("CASE-001", stimulus=(SitlStimulusStep(type="wait"),))
    with open_ads_connection(target) as connection:
        clock = run.open_clock(connection)
        result, timeline = run.run_case(
            connection, case, clock, "job-run0001", types_of(connection, case)
        )
    assert result.status == "error"
    assert timeline[-1]["kind"] == "error"
    assert "neither cycles nor ms" in timeline[-1]["detail"]


def test_engine_a_write_step_naming_no_variable_is_an_error_and_not_a_crash(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**`P16R-A`, intake C31 (`P16M1-17`), and the pragma that came off.**

    `_write`'s `var is None` arm carried a no-cover pragma naming `check_names`
    as the guard that made it unreachable; the review found that guard
    structurally cannot see the step, and named the MODEL validator instead.
    Measured here, neither holds: `SitlStimulusStep` refuses only an EXPLICIT
    null, a write step whose `var` is simply omitted validates with
    `var=None`, and `check_names` and `check_batch` both iterate the steps
    that name a variable -- so a hand-composed set reaches the arm. It is an
    `error` for the case, never a crash, and this test is what covers the
    line.
    """
    _double, wire = running
    step = SitlStimulusStep(type="write", value=True)
    assert step.var is None, "the model admits a write step with no var"
    case = a_case("CASE-001", stimulus=(step,))
    with open_ads_connection(target) as connection:
        clock = run.open_clock(connection)
        result, timeline = run.run_case(
            connection, case, clock, "job-run0001", types_of(connection, case)
        )
    assert result.status == "error"
    assert timeline[-1]["kind"] == "error"
    assert "names no variable" in timeline[-1]["detail"]
    assert wire.controller_writes == []


def test_engine_a_codec_error_at_the_write_fails_one_case_and_not_the_batch() -> None:
    """**`P16R-A`, closing intake C21 (`P16M1-08`).**

    `check_batch` pre-validates every value, so a write that still fails to
    pack is a declared type that changed between `resolve_types` and the write
    -- a TwinCAT online change mid-run. `struct.error` and `OverflowError` are
    the codec's own two exceptions and neither is an `AdsClientError`, so they
    escaped `run_case`, then the task, and lost the whole batch -- results file
    included -- to `ERR_JOB_FAILED`. Now one such write fails ONE case.

    Driven against `run_case` with a connection stub whose `write_symbol`
    raises the codec's exceptions, because the double cannot be made to change
    a declared type between two calls.
    """
    from backend.app.sitl.ams import INT

    class Refusing:
        def __init__(self, exc: Exception) -> None:
            self.exc = exc

        def write_symbol(self, name: str, value: Any) -> None:
            raise self.exc

        def read_symbol(self, name: str) -> Any:
            return 0

    clock = run.RunClock(cycle_time_ms=1.0, start=0)
    case = a_case(
        "CASE-001",
        setup=(SitlSetupWrite(var="MAIN.nCount", value=1),),
        expectations=(SitlExpectation(var="MAIN.nCount", expected_value=1),),
    )
    codec_errors: tuple[Exception, ...] = (
        struct.error("required argument is not an integer"),
        OverflowError("float too large to pack with f format"),
    )
    for exc in codec_errors:
        connection: Any = Refusing(exc)
        result, timeline = run.run_case(
            connection, case, clock, "job-run0001", {"MAIN.nCount": INT}
        )
        assert result.status == "error", exc
        assert timeline[-1]["kind"] == "error"
        assert str(exc) in timeline[-1]["detail"]
        assert result.observed == (), "no expectation was read after the write failed"


@pytest.mark.anyio
async def test_engine_a_connection_that_never_opens_fails_with_the_contracted_code(
    target: AllowlistedTarget, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`P16R-A`, closing intake C27 (`P16M1-06`; the executor landing is
    `P16M5-03` and stays a candidate).**

    `connect_to_router` raises the socket's own `OSError` on a refused
    connection, by design, and the task's only handler around the connection
    was `except AdsClientError` -- so the likeliest way a run dies fell through
    to the executor's blanket `ERR_JOB_FAILED`, and `ERR_SITL_RUN_FAILED`,
    whose docstring names the unopened connection FIRST, was unreachable for
    exactly that situation. No double serves in this test: the router port is
    pointed at a port nothing listens on.
    """
    store_deploy(a_deploy_record())
    case = a_simple_case()
    approve((case,))
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    closed_port = probe.getsockname()[1]
    probe.close()
    monkeypatch.setattr(ads_client, "ROUTER_TCP_PORT", closed_port)

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))
    assert caught.value.code == ERR_SITL_RUN_FAILED
    assert isinstance(caught.value.__cause__, OSError)
    assert "sim-1" in str(caught.value)
    assert "sim-1" not in run._HELD_TARGETS, "the hold was released on this path too"


@pytest.mark.anyio
async def test_engine_refuses_a_target_that_serves_no_cycle_clock(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """A run with no clock has no honest timestamp and nothing to count a
    `wait` on, so it fails rather than inventing one -- and it fails before
    the first write, which is what the wire says."""
    double, wire = running
    with double.symbols.lock:
        del double.symbols._symbols[CYCLE_COUNT_SYMBOL]
    store_deploy(a_deploy_record())
    case = a_simple_case()
    approve((case,))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case,)))
    assert caught.value.code == ERR_SITL_RUN_FAILED
    assert CYCLE_COUNT_SYMBOL in str(caught.value)
    assert wire.controller_writes == []


# --------------------------------------------------------------------------
# run_store (E6) -- `0144` decision 5
# --------------------------------------------------------------------------


def test_run_store_names_itself_the_seventh_accumulating_producer() -> None:
    """`0144` decision 5, in `test_verification.py:817`'s form: the block says
    so out loud in the CODE, so the next reader learns it there rather than
    from a decision record. On the STORE module, which is the one that
    writes -- `run.py` writes nothing under the data directory."""
    doc = run_store.__doc__ or ""
    assert "SEVENTH accumulating producer" in doc
    assert "0038" in doc and "0144" in doc


def test_run_store_writes_one_file_per_run_atomically(data_dir: Path) -> None:
    """Through a sibling temp file and `os.replace` (P15R-G's shape), so the
    address the result route reads never sees a torn file."""
    first = run_store.write_run("job-a", {"result": {"job_id": "job-a"}, "timelines": {}})
    second = run_store.write_run("job-b", {"result": {"job_id": "job-b"}, "timelines": {}})
    assert first == "ref://sitl-run/job-a" and second == "ref://sitl-run/job-b"
    assert run_store.read_run("job-a")["result"] == {"job_id": "job-a"}
    assert run_store.read_run("job-b")["result"] == {"job_id": "job-b"}
    assert sorted(p.name for p in run_store.runs_dir().iterdir()) == [
        "job-a.json",
        "job-b.json",
    ]
    # The atomicity pin, as an AST assertion rather than a substring search
    # (`P16R-A`, closing intake C36): the module's own docstring names the
    # replace call, so a text search was satisfied by prose, and a direct
    # `write_text` with no sibling and no replace kept it green. What is
    # asserted is a CALL to `os.replace` inside `write_run` itself.
    write_run = next(
        node
        for node in ast.walk(_tree(RUN_STORE_MODULE))
        if isinstance(node, ast.FunctionDef) and node.name == "write_run"
    )
    replaces = [
        node
        for node in ast.walk(write_run)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "replace"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "os"
    ]
    assert len(replaces) == 1, "write_run must move the sibling into place with os.replace"


def test_run_store_refuses_a_torn_file_and_reports_an_absent_one(
    data_dir: Path,
) -> None:
    with pytest.raises(FileNotFoundError):
        run_store.read_run("job-never")

    run_store.write_run("job-c", {"result": {}, "timelines": {}})
    run_store.run_path("job-c").write_text("{not json", encoding="utf-8")
    with pytest.raises(run_store.RunUnreadable):
        run_store.read_run("job-c")

    run_store.run_path("job-c").write_text("[]", encoding="utf-8")
    with pytest.raises(run_store.RunUnreadable):
        run_store.read_run("job-c")


def test_run_store_leaves_no_temporary_file_when_the_replace_fails(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """**`P16R-F`**, closing `P16M1-18` and intake C29.

    The replace is what makes the write atomic; it is not what cleans up after
    a write that never got there. Before this row `write_run` had no
    `try/finally`, so a failure in either the write or the replace stranded
    `<job_id>.json.tmp` in an accumulating producer no retention rule will
    ever sweep (`0038` decision 4, extended here by `0144` decision 5).

    The failure is FORCED rather than waited for, and the assertion is over
    the directory rather than over the source: a reverted `finally` leaves the
    sibling and fails here.
    """

    def refusing_replace(
        src: str | os.PathLike[str], dst: str | os.PathLike[str]
    ) -> None:
        raise OSError("no space left on device")

    monkeypatch.setattr(run_store.os, "replace", refusing_replace)

    with pytest.raises(OSError):
        run_store.write_run("job-debris", {"result": {}, "timelines": {}})

    assert not list(run_store.runs_dir().glob("*.tmp"))
    assert not run_store.run_path("job-debris").exists()


def test_run_store_the_timeline_reference_names_the_entry_in_the_run_file() -> None:
    assert run_store.result_ref("job-a") == "ref://sitl-run/job-a"
    assert run_store.timeline_ref("job-a", "CASE-001") == "ref://sitl-run/job-a/CASE-001"


@pytest.mark.anyio
async def test_run_store_holds_the_served_body_and_one_timeline_per_case(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """The document is WIDER than the served body on purpose: the route serves
    `result` alone, so what a client sees validates against the frozen schema
    and no wider, while the timelines sit beside it in the same file."""
    _double, _wire = running
    store_deploy(a_deploy_record())
    cases = (a_simple_case("CASE-001"), a_simple_case("CASE-002"))
    approve(cases)

    await drive(a_request(cases))
    stored = run_store.read_run("job-run0001")
    assert sorted(stored) == ["result", "timelines"]
    result = stored["result"]
    assert isinstance(result, dict)
    jsonschema.Draft7Validator(RUN_RESULT_SCHEMA, registry=REGISTRY).validate(result)
    assert result["job_id"] == "job-run0001" and result["target_id"] == "sim-1"

    timelines = stored["timelines"]
    assert isinstance(timelines, dict)
    assert sorted(timelines) == ["CASE-001", "CASE-002"]
    for one in result["results"]:
        assert one["timeline_ref"] == f"ref://sitl-run/job-run0001/{one['case_id']}"


@pytest.mark.anyio
async def test_run_store_is_the_only_name_the_run_writes_under_the_data_dir(
    data_dir: Path, target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """One new directory, and it is the store's. A refusal creates none at all,
    which is the assertion `test_sitl_interlock.py` makes from the other
    side."""
    _double, _wire = running
    store_deploy(a_deploy_record())
    case = a_simple_case()
    approve((case,))
    before = sorted(p.name for p in data_dir.iterdir())
    assert "sitl-runs" not in before

    await drive(a_request((case,)))
    after = sorted(p.name for p in data_dir.iterdir())
    assert set(after) - set(before) == {"sitl-runs"}


# --------------------------------------------------------------------------
# refusal_order (E8) -- `0144` decision 8 row 4
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_refusal_order_each_stage_wins_over_the_ones_behind_it(
    data_dir: Path, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**Seven refusals, eight stages -- the inventory is driven inside the
    deploy binding -- each with the LATER stages set up to fail too.**

    A test that drove each refusal in isolation would pass just as well if the
    order were reversed, and the order IS the safety argument: every stage
    after the guard costs less than the one behind it, and the last one before
    the first write is the value check. The one-run-per-target hold is the
    second stage, where `0144` decision 12 put it and where the code claims it
    (`P16R-A`, closing intakes C8 and C30: the module docstring used to number
    it last, and this test used to skip it).
    """
    _double, wire = running
    bad_value = a_case(
        "CASE-001", setup=(SitlSetupWrite(var="MAIN.nCount", value=40000),)
    )
    request = a_request((bad_value,))

    # 1. The guard, with nothing else set up either.
    write_sitl_config(SitlConfigFile(targets=()))
    from backend.app.sitl.deploy import DeployRefused

    with pytest.raises(DeployRefused) as guard:
        await drive(request)
    assert guard.value.code == "ERR_SITL_NO_TARGET_REGISTERED"

    registered()
    # 2. The target held by another run -- and the batch ALSO names one id
    #    twice, with nothing approved, no deploy and a bad value behind that:
    #    the hold answers, before any file is read and before the duplicate
    #    check, which is what puts that check at 3 and not at 2.
    await run.claim_target("sim-1", "job-holder")
    try:
        with pytest.raises(SitlRunFailure) as held:
            await drive(a_request((bad_value, bad_value)))
        assert held.value.code == ERR_SITL_RUN_ALREADY_RUNNING
    finally:
        await run.release_target("sim-1", "job-holder")

    # 3. The target free, but the batch names one id twice -- with nothing
    #    approved, no deploy and a bad value behind it: the duplicate answers,
    #    before any file is read (`0165` decision 4). The single-case request
    #    continues from step 4 on.
    with pytest.raises(SitlRunFailure) as duplicate:
        await drive(a_request((bad_value, bad_value)))
    assert duplicate.value.code == ERR_SITL_RUN_DUPLICATE_CASE_ID

    # 4. Nothing approved, no deploy, a bad value: the approval gate answers.
    with pytest.raises(SitlRunFailure) as approval:
        await drive(request)
    assert approval.value.code == ERR_SITL_RUN_NO_APPROVED_CASES

    # 5. Approved with a stale digest, still no deploy: the digest answers.
    approve_requirements(a_requirement())
    approve((bad_value,), digest="0" * 64)
    with pytest.raises(SitlRunFailure) as digest:
        await drive(request)
    assert digest.value.code == ERR_SITL_RUN_REQUIREMENTS_CHANGED

    # 6. Digest good, no deploy, bad value: the deploy binding answers.
    approve((bad_value,), digest=requirements_digest((a_requirement(),)))
    with pytest.raises(SitlRunFailure) as deploy:
        await drive(request)
    assert deploy.value.code == ERR_SITL_RUN_NO_DEPLOY

    # 7. A deploy that resolved something else, bad value: the inventory answers
    #    (the second half of the deploy binding, refusal 6 of the docstring).
    store_deploy(a_deploy_record(resolved=("MAIN.bStart",), inventory=("MAIN.bStart",)))
    with pytest.raises(SitlRunFailure) as inventory:
        await drive(request)
    assert inventory.value.code == ERR_SITL_RUN_VAR_NOT_DEPLOYED

    # 8. Everything else in order, bad value: the value check answers, last
    #    before the first write.
    store_deploy(a_deploy_record("job-deploy02"))
    with pytest.raises(SitlRunFailure) as value:
        await drive(request)
    assert value.value.code == ERR_SITL_RUN_VALUE_TYPE

    assert wire.controller_writes == [], "a refusal wrote to a case variable"


@pytest.mark.anyio
async def test_refusal_order_a_batch_naming_one_id_twice_writes_nothing(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**`0165` decision 4, closing `DEF-67`** (`P16M1-19`).

    Everything else about this run is in order -- the case is approved, the
    requirements match, the deploy resolved every name and every value fits
    its declared type -- so the ONLY thing wrong with it is the repeated id,
    and the refusal is read off the wire rather than inferred from a code:
    before this stage existed, `P16-M1`'s live reproduction recorded **two**
    variable writes on the wire and **one** surviving timeline.

    The control below is what says the refusal is about the id and not about
    the batch size: the same two cases with distinct ids run to completion.
    """
    _double, wire = running
    store_deploy(a_deploy_record())
    approve_requirements(a_requirement())
    case = a_simple_case("CASE-001")
    approve((case, a_simple_case("CASE-002")), digest=requirements_digest((a_requirement(),)))

    with pytest.raises(SitlRunFailure) as caught:
        await drive(a_request((case, case)))
    assert caught.value.code == ERR_SITL_RUN_DUPLICATE_CASE_ID
    assert "CASE-001" in str(caught.value)
    assert wire.controller_writes == [], "the duplicate batch reached the controller"

    # The control: two cases with distinct ids are the same batch size and run.
    ref, _ctx = await drive(a_request((case, a_simple_case("CASE-002"))))
    assert ref
    assert wire.controller_writes, "the control run wrote nothing"
    stored = run_store.read_run("job-run0001")
    timelines = stored["timelines"]
    assert isinstance(timelines, dict)
    assert sorted(timelines) == ["CASE-001", "CASE-002"], (
        "one timeline per distinct case id"
    )


# --------------------------------------------------------------------------
# one_run_per_target (E18) -- `0144` decision 12
# --------------------------------------------------------------------------


@pytest.mark.anyio
async def test_one_run_per_target_refuses_a_second_run_before_it_connects(
    target: AllowlistedTarget,
) -> None:
    """`JobClass.READ` lets two jobs be in flight at once, so the job class is
    NOT what stops two runs driving one PLC -- this is. The refusal names the
    job that holds the target, and happens before a connection is opened,
    which is why no double is serving in this test."""
    await run.claim_target("sim-1", "job-holder")
    try:
        with pytest.raises(SitlRunFailure) as caught:
            await drive(a_request((a_simple_case(),)), Ctx("job-second"))
        assert caught.value.code == ERR_SITL_RUN_ALREADY_RUNNING
        assert "job-holder" in str(caught.value)
    finally:
        await run.release_target("sim-1", "job-holder")


@pytest.mark.anyio
async def test_one_run_per_target_leaves_a_different_target_alone(
    data_dir: Path,
) -> None:
    """Runs against different targets are unaffected and still go in
    parallel: the hold is per target, not a global lock on running."""
    await run.claim_target("bench-1", "job-holder")
    try:
        await run.claim_target("sim-1", "job-second")
        await run.release_target("sim-1", "job-second")
    finally:
        await run.release_target("bench-1", "job-holder")


@pytest.mark.anyio
async def test_one_run_per_target_releases_the_hold_on_every_path(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """Success, refusal and a failure mid-batch alike: the claim is released
    in a `finally`, so a run that died does not strand its target."""
    _double, _wire = running

    # A refusal: the run never reaches a connection, and the hold goes anyway.
    with pytest.raises(SitlRunFailure):
        await drive(a_request((a_simple_case(),)), Ctx("job-refused"))
    assert "sim-1" not in run._HELD_TARGETS

    # A success.
    store_deploy(a_deploy_record())
    case = a_simple_case()
    approve((case,))
    await drive(a_request((case,)), Ctx("job-ok"))
    assert "sim-1" not in run._HELD_TARGETS

    # And a second run against the same target then succeeds.
    await drive(a_request((case,)), Ctx("job-again"))
    assert run_store.run_path("job-again").is_file()


@pytest.mark.anyio
async def test_one_run_per_target_never_releases_another_runs_claim(
    target: AllowlistedTarget,
) -> None:
    """A run refused because another holds the target must not free the holder,
    which is why the release is conditional on the job id rather than a bare
    `pop`.

    **The conditional is pinned DIRECTLY, and the drill is why.** Driving the
    task looks like it covers this and does not: a refused claim raises before
    the `try` whose `finally` releases, so the release is never reached on
    that path at all. The mutation that turned the conditional into an
    unconditional `pop` SURVIVED the first version of this test, which asserted
    only the task-driven half. Both halves are here now, and the second is the
    one that catches it.
    """
    await run.claim_target("sim-1", "job-holder")
    try:
        with pytest.raises(SitlRunFailure):
            await drive(a_request((a_simple_case(),)), Ctx("job-second"))
        assert run._HELD_TARGETS.get("sim-1") == "job-holder"

        # The direct half: another run's release is not this run's to make.
        await run.release_target("sim-1", "job-second")
        assert run._HELD_TARGETS.get("sim-1") == "job-holder", (
            "a release named the wrong job and freed the holder anyway"
        )
    finally:
        await run.release_target("sim-1", "job-holder")
    assert "sim-1" not in run._HELD_TARGETS


# --------------------------------------------------------------------------
# hygiene (E10)
# --------------------------------------------------------------------------


def _tree(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))




#: Exactly what the run executor may call on a connection: the THREE it
#: actually calls, and nothing else. An ALLOWLIST, for the reason
#: `test_sitl_deploy.py`'s docstring already gives one module over --
#: `read_symbol` and `release_handle` each send a `Write` on their way out and
#: `request` / `read_write` carry anything, so a denylist over write-named
#: methods would hold nothing at all.
#:
#: **It listed seven until the read-only review of this block, and the four it
#: has lost matter.** `get_handle` + `read_by_handle` + `write_by_handle` are a
#: complete alternative write path: `write_by_handle` takes RAW BYTES for a
#: raw handle, so nothing it writes ever passes `plc_type.encode`, and
#: `check_value` -- the whole of `0144` decision 6 -- would never see it. The
#: pin existed to catch exactly that regression and would have blessed it.
#: `0144` decision 8 row 8 asked for "exactly the client methods it may call";
#: three is what it calls.
PERMITTED_METHODS = frozenset({"symbol_info", "read_symbol", "write_symbol"})


def _is_connection(annotation: ast.expr | None) -> bool:
    """Whether an annotation names the connection type -- bare, as a string,
    or dotted through its module (`ads_client.AdsConnection`), which the
    first form of this pin did not read and which was one of the intake's
    six aliasing bypasses (C34)."""
    if isinstance(annotation, ast.Name):
        return annotation.id == "AdsConnection"
    if isinstance(annotation, ast.Attribute):
        return annotation.attr == "AdsConnection"
    if isinstance(annotation, ast.Constant):
        return isinstance(annotation.value, str) and (
            annotation.value.split(".")[-1] == "AdsConnection"
        )
    return False


def _opens_a_connection(node: ast.AST) -> bool:
    """A call to `open_ads_connection`, spelled bare or through its module."""
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if isinstance(func, ast.Name):
        return func.id == "open_ads_connection"
    return isinstance(func, ast.Attribute) and func.attr == "open_ads_connection"


#: The one forwarding call the run module makes: `run_in_threadpool(f, *args)`
#: calls `f(*args)` on a worker thread, so the escape check reads it as that
#: call and judges the argument against `f`'s own parameters.
FORWARDER = "run_in_threadpool"


def _connection_names(tree: ast.Module) -> tuple[set[str], int]:
    """Every name that IS a connection in this module, and how many are opened.

    A name qualifies three ways: bound by `with open_ads_connection(...) as x`,
    annotated as the connection type in an assignment, or a parameter so
    annotated. The third is what makes the pin reach the helpers, which is
    where the writes actually happen. `_connection_escapes` is the other
    half: a bound name may be USED only where this pin can follow it.
    """
    bound: set[str] = set()
    opens = 0
    for node in ast.walk(tree):
        if _opens_a_connection(node):
            opens += 1
        if isinstance(node, ast.With | ast.AsyncWith):
            for item in node.items:
                if _opens_a_connection(item.context_expr):
                    assert isinstance(item.optional_vars, ast.Name), ast.dump(node)
                    bound.add(item.optional_vars.id)
        if isinstance(node, ast.AnnAssign) and _is_connection(node.annotation):
            assert isinstance(node.target, ast.Name), ast.dump(node)
            bound.add(node.target.id)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            arguments = node.args
            for argument in (
                *arguments.posonlyargs,
                *arguments.args,
                *arguments.kwonlyargs,
            ):
                if _is_connection(argument.annotation):
                    bound.add(argument.arg)
    return bound, opens


def _connection_escapes(tree: ast.Module, bound: set[str]) -> list[str]:
    """Every use of a bound name that the allowlist could not follow.

    A connection may appear in exactly two positions: as the receiver of an
    attribute, which the allowlist checks by method name, or as an argument
    handed to a function DEFINED in this module at a parameter annotated as
    the connection type, which makes that parameter a bound name in turn.
    The forwarding call `run_in_threadpool(f, *args)` is read as `f(*args)`.
    Everything else -- an alias, a `getattr`, a tuple or a list holding it, a
    helper taking it unannotated, an attribute or a subscript stash -- is an
    escape, listed with its line (`P16R-B`, closing intake C34, `P16M1-04`:
    the intake's eight-form drill re-run against this helper leaves the
    unmutated module standing and catches the other seven).
    """
    functions = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    }
    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent

    def lands_on_a_connection_parameter(call: ast.Call, name: ast.Name) -> bool:
        func = call.func
        args = list(call.args)
        if isinstance(func, ast.Name) and func.id == FORWARDER and args:
            func, args = args[0], args[1:]
        if not isinstance(func, ast.Name) or func.id not in functions:
            return False
        arguments = functions[func.id].args
        positional = [*arguments.posonlyargs, *arguments.args]
        for index, argument in enumerate(args):
            if argument is name:
                return index < len(positional) and _is_connection(
                    positional[index].annotation
                )
        for keyword in call.keywords:
            if keyword.value is name:
                return any(
                    parameter.arg == keyword.arg and _is_connection(parameter.annotation)
                    for parameter in (*positional, *arguments.kwonlyargs)
                )
        return False

    escapes: list[str] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)):
            continue
        if node.id not in bound:
            continue
        parent = parents[node]
        if isinstance(parent, ast.Attribute) and parent.value is node:
            continue
        if isinstance(parent, ast.Call) and (
            any(argument is node for argument in parent.args)
            or any(keyword.value is node for keyword in parent.keywords)
        ):
            if isinstance(parent.func, ast.Name) and parent.func.id == "getattr":
                escapes.append(f"line {node.lineno}: getattr on {node.id}")
                continue
            if lands_on_a_connection_parameter(parent, node):
                continue
        escapes.append(f"line {node.lineno}: {node.id} used as {type(parent).__name__}")
    return escapes


def test_hygiene_the_run_module_may_call_only_the_permitted_connection_methods() -> None:
    """E10, `0144` decision 8 row 8: the new writer's OWN pin, and it is the
    INVERSE of the deploy's.

    `test_sitl_deploy.py`'s allowlist asserts `called == {"symbol_info"}` over
    a hand-written tuple naming `staging.py` and `deploy.py`, so it cannot see
    this module and its claim about those two files still means what it says.
    This module writes on purpose, so what is pinned is exactly WHICH methods
    it may reach: any other attribute -- `request`, `read_write`,
    `write_control`, `read`, `write` -- fails here by name.
    """
    tree = _tree(RUN_MODULE)
    bound, opens = _connection_names(tree)
    assert opens == 1, "one connection for the whole batch (`0144` decision 8 row 7)"
    assert bound, "the pin is vacuous: nothing in this module is a connection"

    called = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id in bound
    }
    assert called, "the pin is vacuous: no method is called on a connection"
    assert called <= PERMITTED_METHODS, called
    assert {"symbol_info", "write_symbol", "read_symbol"} <= called, (
        "the pin is vacuous: this module is supposed to look, write and read"
    )


def test_hygiene_the_connection_is_never_stashed_where_the_pin_cannot_see_it() -> None:
    """The holes the pin above would otherwise have, closed rather than left.

    It recognises a connection by the NAME it is bound to, so a connection
    that travels under another name puts every call it makes out of sight:
    assigned to an attribute (`self._connection = connection`), stashed in a
    subscript, aliased to a plain name, placed in a tuple or a list, handed
    to a helper whose parameter is not annotated, or reached through
    `getattr`. The first form of this test filtered only the attribute and
    subscript targets, and the intake's eight-form drill (C34, `P16M1-04`)
    walked through the other five; `P16R-B` closed them. `_connection_escapes`
    lists every load of a bound name that is neither an attribute receiver
    nor an argument landing on an annotated parameter, and the drill in this
    block's evidence re-runs all eight forms against it. `RunClock` takes the
    connection as an argument for exactly this reason, and this is what
    holds it there.
    """
    tree = _tree(RUN_MODULE)
    bound, _opens = _connection_names(tree)
    assert bound, "the pin is vacuous: nothing in this module is a connection"
    stashed = [
        ast.dump(node)
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign | ast.AugAssign | ast.NamedExpr)
        and isinstance(node.value, ast.Name)
        and node.value.id in bound
    ]
    assert stashed == [], stashed
    assert _connection_escapes(tree, bound) == []


def test_hygiene_the_recorder_counts_every_controller_write_and_excuses_only_the_release(
    target: AllowlistedTarget, running: tuple[SimulatedAdsTarget, Wire]
) -> None:
    """**`P16R-B`, closing intake C35 (`P16M1-05`, `P16M2-02`): the pin
    behind every nothing-was-written assertion in this module.**

    The recorder used to keep exactly one `(command, index group)` pair, so
    a `WriteControl` -- the command that halts the PLC, which carries no
    index group at all -- could never match, and neither could a `Write` to
    any group but the symbol-value one. Driven against the double: a
    `WriteControl` counts, a typed READ does not (its handle release is a
    `Write` to `IG_SYM_RELEASE_HANDLE`, the one write excused), a typed
    write counts, and a raw write to a memory group counts even though the
    double refuses it -- the recorder sees the request.
    """
    from backend.app.sitl.ams import AdsError

    double, wire = running
    with open_ads_connection(target) as connection:
        connection.write_control(ADSSTATE_STOP)
        assert wire.controller_writes == [(CMD_WRITE_CONTROL, -1)]
        connection.write_control(ADSSTATE_RUN)
        assert wire.controller_writes == [(CMD_WRITE_CONTROL, -1)] * 2

        before = len(wire.frames)
        assert connection.read_symbol("MAIN.nCount") == 0
        assert (CMD_WRITE, IG_SYM_RELEASE_HANDLE) in wire.frames[before:], (
            "a typed read releases its handle with a Write, the one excused"
        )
        assert wire.controller_writes == [(CMD_WRITE_CONTROL, -1)] * 2

        connection.write_symbol("MAIN.nCount", 3)
        assert wire.controller_writes[-1] == (CMD_WRITE, IG_SYM_VALUE_BY_HANDLE)
        assert len(wire.controller_writes) == 3

        with pytest.raises(AdsError):
            connection.write(0x4020, 0, b"\x01")
        assert wire.controller_writes[-1] == (CMD_WRITE, 0x4020)
        assert len(wire.controller_writes) == 4
    assert double.ads_state == ADSSTATE_RUN


def test_hygiene_no_product_call_passes_the_router_port_seam() -> None:
    """`router_port` is the test seam; nothing in the product passes it. The
    package-wide version of this lives in `test_sitl_deploy.py`; this is the
    same fact read from the one module this block adds a connection to."""
    for node in ast.walk(_tree(RUN_MODULE)):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.id if isinstance(node.func, ast.Name) else None
        if name in ("open_ads_connection", "run_preflight"):
            assert not any(k.arg == "router_port" for k in node.keywords), node.lineno


def test_hygiene_the_new_modules_are_pure_ascii() -> None:
    """Encoding only, and the ABSENCE of a line-ending assertion here is the
    point rather than an omission.

    **`DEF-65` is what a line-ending assertion in a test costs.** A byte count
    of a file on disk answers about the CHECKOUT, not about the repository:
    under `core.autocrlf=true` CI checks these files out CRLF, so
    `assert b"..." not in raw` for a carriage return passes locally and reds
    windows-latest. That defect has been closed twice and this would have been
    its third occurrence -- the read-only review of this block caught it before
    a push did. The line-ending claim belongs where it can be made honestly:
    `git ls-files --eol`'s INDEX column, in this block's evidence, which
    answers the same on every machine.

    Encoding is different, and that is why this half survives: git does not
    transcode, so a byte above ASCII is in the file wherever it is checked out.
    """
    for module in (RUN_MODULE, RUN_STORE_MODULE, SELF):
        raw = module.read_bytes()
        assert not [byte for byte in raw if byte > 127], module.name


def test_hygiene_the_nine_groups_partition_this_module() -> None:
    """Every collected test in exactly one `-k` group, so the exit criteria's
    proofs together run the whole module and none of it twice."""
    names = [
        node.name
        for node in ast.walk(_tree(SELF))
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        and node.name.startswith("test_")
    ]
    assert names, "no tests were collected by this pin"
    for name in names:
        matched = [group for group in GROUPS if group in name]
        assert len(matched) == 1, f"{name} is in {matched}"
