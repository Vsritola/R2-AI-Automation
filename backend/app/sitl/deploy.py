"""The staged deploy: the job that stages a project, guides the engineer
through activating it, watches the target come up and asks it which of the
staged variables it knows (block `P16-F`, record `0138`).

`BLUEPRINT_V2_4.md:146` fixes the shape and this module builds the
**baseline** it names, not the optional upgrade: *the tool writes the
generated POU and a test-harness variable interface into a staging folder and
walks the user through activating the pre-built simulation project (guided
checklist); ADS then drives only the declared harness variables.* Activation
is the engineer's -- driving TwinCAT XAE from the product through its
Automation Interface is a candidate and not this release's (`0138` decision
3). The tool stages (`staging.py`), guides (`ACTIVATE.md` and the job's own
step text), watches (the read-only connection pre-flight `P16-D` shipped) and
records (`MANIFEST.json`, served by `GET /sitl/deploy/{job_id}/result`).

**This job reads the controller and writes nothing to it.** The controller
writes are `run.py`'s -- the run executor `P16-G` shipped behind the same
guard (`0144`) -- and this module makes none. The watch runs `run_preflight`,
which never
sends `Write` or `WriteControl`, and the probe calls exactly one method on the
one connection it opens: `symbol_info`, whose semantics are a read. That is an
allowlist and not a denylist on purpose -- `read_symbol` and `release_handle`
each send a `Write` on their way, and `request` and `read_write` can carry
anything -- and `test_sitl_deploy.py`'s hygiene group holds it by AST over
this module and `staging.py` alike.

**The capability, twice.** The route hands the task a target id, not an
address; the task asks the guard for the capability at lease time and asks it
again immediately before the probe, so a target de-registered while the
engineer was activating takes effect at the connection rather than after it
(`0132` standing obligation 3's shape, applied to a reader). A refusal from
the guard inside the task carries the guard's own code onto the row, so no new
error literal is minted for it.

**A missing name is data, not a failure.** A global list the project never
references is not compiled and loaded unless it carries
`{attribute 'linkalways'}`, and a program the engineer left out of the
simulation project has no symbols at all. The record reports `resolved` and
`missing` and does not judge (`0138` decision 5).

Every class docstring below is wire-visible -- `contracts/schemas/
SitlDeployResult.schema.json` is generated from `SitlDeployResult` and carries
its four nested models as `$defs` -- so each describes the contract and not
the reasoning.
"""

from __future__ import annotations

import asyncio
from time import monotonic
from typing import TYPE_CHECKING, Final, Literal

from pydantic import BaseModel, ConfigDict
from starlette.concurrency import run_in_threadpool

from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.graph.project_walk import ProjectPathRejectedError, resolve_projects_root
from backend.app.graph.runtime import get_graph_store
from backend.app.sitl.ads_client import open_ads_connection
from backend.app.sitl.ams import (
    ADS_ERR_SYMBOL_NOT_FOUND,
    ADSSTATE_RUN,
    AdsClientError,
    AdsError,
)
from backend.app.sitl.interlock import (
    AllowlistedTarget,
    require_simulation_target,
)
from backend.app.sitl.preflight import SitlPreflightReport, run_preflight

# `staging` is imported as a MODULE and its names are read at call time. The
# reason is the mirror of the one written into that module: the two need each
# other, and binding the module object is what makes either import order work.
from backend.app.sitl import staging

if TYPE_CHECKING:  # the body's model lives with the route that declares it
    from backend.app.routes.sitl import SitlDeployRequest

#: The job type a staged-deploy row carries, and the name `main.py` registers
#: the handler below under. Seventh on the registry, READ class.
SITL_DEPLOY_TASK_NAME: Final = "sitl_deploy"

#: How long the watch waits for the engineer to activate the configuration
#: before it gives up: fifteen minutes (`0138` decision 6). A module constant
#: read at call time, so a test can shrink it and nothing else can: no
#: environment variable, no configuration key and no request field names it
#: (`0138` decision 6, the brief's F28).
ACTIVATION_DEADLINE_S: Final = 900.0

#: How often the watch asks. Two seconds is slow enough that a fifteen-minute
#: watch is 450 read-only pre-flights and fast enough that a state change
#: reaches the page while the engineer is still looking at XAE.
ACTIVATION_POLL_S: Final = 2.0

Phase = Literal["router", "loading", "stopped", "running"]

#: What the job reports as its progress in each phase. The staging half owns
#: everything below `router`, and `1.0` is the executor's own on success.
PHASE_PROGRESS: Final[dict[Phase, float]] = {
    "router": 0.3,
    "loading": 0.5,
    "stopped": 0.7,
    "running": 0.9,
}

#: The target never reached `RUN` inside the deadline. A job failure code, not
#: a route refusal: the row carries it and the record reads `timed_out`.
ERR_SITL_ACTIVATION_TIMEOUT: Final = "ERR_SITL_ACTIVATION_TIMEOUT"


class ActivationTimeout(ExecutorError):
    """The engineer did not activate the configuration inside the deadline."""

    code = ERR_SITL_ACTIVATION_TIMEOUT


class DeployRefused(ExecutorError):
    """The guard refused this target while the job held it.

    Carries the guard's OWN code onto the row rather than minting a new one:
    the situation is the same one the route reports, met later. The code is
    set on the instance, which is what `JobExecutor._run` reads.
    """

    def __init__(self, exc: APIException) -> None:
        super().__init__(exc.message)
        self.code = exc.code


# NOTE: every class docstring below is wire-visible -- the schema under
# `contracts/schemas/` is generated from `SitlDeployResult` and inlines these
# four as `$defs` -- so each describes the contract and not the reasoning.


class SitlDeployStagedFile(BaseModel):
    """One PLC container copied into the staging folder: its staged name, the path it came from, its digest and its size."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The name the copy takes in the staging folder: the container's base
    #: name, or a flat digest form when two containers of the project share
    #: one. A stored path is never used as a path component.
    name: str
    #: The path as the graph store holds it, relative to the projects root.
    file: str
    #: SHA-256 of the copied bytes, which are the original's byte for byte.
    sha256: str
    #: The size of the copied file in bytes.
    size_bytes: int


class SitlDeployVariable(BaseModel):
    """One variable the staged files declare at program scope or globally: its addressable name, its declared type and where it came from."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The name a symbol query uses: `<PROGRAM>.<var>` or `<GVL>.<var>`.
    name: str
    #: The declared type as written, whitespace collapsed, with any `AT`
    #: address appended in parentheses.
    type: str
    #: Where the declaration sits: a program's own variables, or a global
    #: variable list's.
    scope: Literal["program", "global"]
    #: The stored path of the container that declares it.
    file: str


class SitlDeployStep(BaseModel):
    """One numbered step of the activation checklist the engineer follows in TwinCAT XAE."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    number: int
    text: str


class SitlDeployObservation(BaseModel):
    """One change the watch saw while waiting for the target: how long in, whether it answered, its ADS state and a sentence about it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Seconds since the watch began.
    elapsed_s: float
    #: Every attempted pre-flight step passed.
    reachable: bool
    #: The runtime's ADS state by name, or absent when it never answered.
    ads_state_name: str | None
    #: One sentence describing what was seen, in the words the job reported.
    detail: str


class SitlDeployResult(BaseModel):
    """The record a staged deploy produces: the files staged, the variable inventory scanned from them, the activation checklist, and what the target answered while it was watched."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    job_id: str
    #: The ingested PLC project whose containers were staged.
    project: str
    #: The registered simulation target the job watched.
    target_id: str
    ams_net_id: str
    port: int
    host: str
    #: The staging folder, as an absolute path on this machine.
    staging_dir: str
    files: tuple[SitlDeployStagedFile, ...]
    inventory: tuple[SitlDeployVariable, ...]
    checklist: tuple[SitlDeployStep, ...]
    #: `staged` while the engineer is activating, then `verified` once the
    #: runtime reached RUN and the inventory was probed, or `timed_out`.
    status: Literal["staged", "verified", "timed_out"]
    #: One entry per change the watch saw, not one per poll.
    observations: tuple[SitlDeployObservation, ...]
    #: Inventory names the runtime answered for.
    resolved: tuple[str, ...]
    #: Inventory names the runtime did not know. Data, not a failure.
    missing: tuple[str, ...]
    device_name: str | None
    device_version: str | None
    #: How long the watch was willing to wait, in seconds.
    deadline_s: float
    #: Seconds from the start of the watch to the runtime reaching RUN.
    verified_after_s: float | None


def classify(report: SitlPreflightReport) -> tuple[Phase, str]:
    """Which phase of coming up the target is in, and a sentence to show.

    Exactly four step names exist and every one is mapped. A failed `state`
    step is *loading* rather than a hard failure: the device answered
    `ReadDeviceInfo` and refused `ReadState`, which is a runtime still on its
    way up rather than one that is not there.
    """
    where = f"{report.host}:{report.tcp_port}"
    last = report.steps[-1].name if report.steps else "connect"
    if not report.reachable:
        if last in ("connect", "register"):
            return "router", (
                f"Waiting for the AMS router at {where}: {report.guidance}"
            )
        return "loading", (
            f"The router at {where} answered, and the runtime at port {report.port} on "
            f"AMS Net ID {report.ams_net_id} is not loaded yet. {report.guidance}"
        )
    if report.ads_state != ADSSTATE_RUN:
        return "stopped", (
            f"The runtime at port {report.port} on AMS Net ID {report.ams_net_id} is "
            f"loaded and in {report.ads_state_name}, not RUN. Activate the "
            "configuration and start the program."
        )
    return "running", (
        f"The runtime at port {report.port} on AMS Net ID {report.ams_net_id} is in "
        "RUN. Checking which inventory variables it knows."
    )


def _stage(job_id: str, project: str, target: AllowlistedTarget) -> SitlDeployResult:
    """Everything the staging half does, blocking, in one call.

    Runs in the thread pool: a store read, a file copy per container, an XML
    scan per staged copy and two file writes are all blocking work, and none
    of it belongs on the event loop.

    Raises:
        staging.StagingFailure: nothing is indexed for the project, the
            projects root is refused, or a container could not be staged.
    """
    files = staging.staged_containers(get_graph_store(), project)
    if not files:
        raise staging.StagingFailure(
            f"no PLC container is indexed for project {project!r}, so there is "
            "nothing to stage. Ingest the project first."
        )
    try:
        projects_root = resolve_projects_root()
    except ProjectPathRejectedError as exc:
        raise staging.StagingFailure(str(exc)) from exc

    entry = target.entry
    staged = staging.copy_containers(job_id, files, projects_root)
    inventory = staging.inventory_from_staged(job_id, staged)
    staged_dir_text = str(staging.staging_dir(job_id))
    checklist = staging.checklist_steps(
        ams_net_id=entry.ams_net_id,
        port=entry.port,
        host=entry.host,
        staged_dir_text=staged_dir_text,
        file_names=tuple(one.name for one in staged),
        variable_count=len(inventory),
        deadline_s=ACTIVATION_DEADLINE_S,
    )
    record = SitlDeployResult(
        job_id=job_id,
        project=project,
        target_id=entry.id,
        ams_net_id=entry.ams_net_id,
        port=entry.port,
        host=entry.host,
        staging_dir=staged_dir_text,
        files=staged,
        inventory=inventory,
        checklist=checklist,
        status="staged",
        observations=(),
        resolved=(),
        missing=(),
        device_name=None,
        device_version=None,
        deadline_s=ACTIVATION_DEADLINE_S,
        verified_after_s=None,
    )
    staging.write_manifest(job_id, record)
    staging.write_checklist(job_id, record)
    return record


def _probe(
    target_id: str, inventory: tuple[SitlDeployVariable, ...]
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """Ask the runtime which inventory names it knows. Blocking, read-only.

    The capability is re-obtained here, immediately before the one connection
    this module opens, so a target de-registered while the engineer was
    activating is refused at the connection rather than after it.

    Returns `(resolved, missing, notes)`, where a note is one sentence per
    name whose lookup failed with something other than *symbol not found* --
    still missing, but for a reason worth recording.
    """
    target: AllowlistedTarget = require_simulation_target(target_id)
    resolved: list[str] = []
    missing: list[str] = []
    notes: list[str] = []
    with open_ads_connection(target) as connection:
        for variable in inventory:
            try:
                connection.symbol_info(variable.name)
            except AdsError as exc:
                missing.append(variable.name)
                if exc.code != ADS_ERR_SYMBOL_NOT_FOUND:
                    notes.append(
                        f"{variable.name} was refused with ADS error 0x{exc.code:X}."
                    )
            except AdsClientError as exc:
                missing.append(variable.name)
                notes.append(f"{variable.name} could not be looked up: {exc}.")
            else:
                resolved.append(variable.name)
    return tuple(resolved), tuple(missing), tuple(notes)


async def sitl_deploy_task(ctx: JobContext, payload: SitlDeployRequest) -> str | None:
    """Stage the project, guide the activation, watch the target, record it.

    The returned string becomes the row's `result_ref`, and
    `GET /sitl/deploy/{job_id}/result` is what resolves it -- but the record
    is readable from the END of staging onward, not only at `succeeded`,
    because the whole point of the address is to let a page guide the
    engineer while the job is still running (`0138` decision 6).

    Cancellation arrives at `checkpoint()` between polls, is not caught, and
    leaves the record at `staged` while the executor records `cancelled`. It
    reaches a running watch only through `JobExecutor.request_cancel`:
    `POST /jobs/{job_id}/cancel` writes the terminal state onto the row
    directly and never sets the flag, so a route cancel marks the row and
    does not stop the watch. That is `DEF-66`, registered with its own
    candidate row; nothing here is its fix.
    """
    job_id = ctx.job_id
    try:
        target: AllowlistedTarget = require_simulation_target(payload.target_id)
    except APIException as exc:
        raise DeployRefused(exc) from exc

    await ctx.report_progress(0.05, f"Staging {payload.project} for {payload.target_id}")
    record = await run_in_threadpool(_stage, job_id, payload.project, target)
    await ctx.report_progress(
        0.3,
        f"Staged {len(record.files)} files to {record.staging_dir}; "
        "follow ACTIVATE.md there",
    )

    start = monotonic()
    last_phase: Phase | None = None
    observations: list[SitlDeployObservation] = []
    report: SitlPreflightReport
    sentence = ""
    while True:
        await ctx.checkpoint()
        report = await run_in_threadpool(run_preflight, target)
        phase, sentence = classify(report)
        if phase != last_phase:
            observations.append(
                SitlDeployObservation(
                    elapsed_s=monotonic() - start,
                    reachable=report.reachable,
                    ads_state_name=report.ads_state_name,
                    detail=sentence,
                )
            )
            await ctx.report_progress(PHASE_PROGRESS[phase], sentence)
            last_phase = phase
        if phase == "running":
            break
        if monotonic() - start >= ACTIVATION_DEADLINE_S:
            record = record.model_copy(
                update={"status": "timed_out", "observations": tuple(observations)}
            )
            await run_in_threadpool(staging.write_manifest, job_id, record)
            raise ActivationTimeout(sentence)
        await asyncio.sleep(ACTIVATION_POLL_S)

    verified_after_s = monotonic() - start
    try:
        resolved, missing, notes = await run_in_threadpool(
            _probe, payload.target_id, record.inventory
        )
    except APIException as exc:
        raise DeployRefused(exc) from exc
    for note in notes:
        observations.append(
            SitlDeployObservation(
                elapsed_s=monotonic() - start,
                reachable=True,
                ads_state_name=report.ads_state_name,
                detail=note,
            )
        )

    record = record.model_copy(
        update={
            "status": "verified",
            "observations": tuple(observations),
            "resolved": resolved,
            "missing": missing,
            "device_name": report.device_name,
            "device_version": report.device_version,
            "verified_after_s": verified_after_s,
        }
    )
    result_ref = await run_in_threadpool(staging.write_manifest, job_id, record)
    await ctx.report_progress(
        1.0,
        f"Verified: {len(resolved)} of {len(record.inventory)} inventory variables "
        f"resolved on {payload.target_id}",
    )
    return result_ref


__all__ = [
    "ACTIVATION_DEADLINE_S",
    "ACTIVATION_POLL_S",
    "ERR_SITL_ACTIVATION_TIMEOUT",
    "PHASE_PROGRESS",
    "SITL_DEPLOY_TASK_NAME",
    "ActivationTimeout",
    "DeployRefused",
    "Phase",
    "SitlDeployObservation",
    "SitlDeployResult",
    "SitlDeployStagedFile",
    "SitlDeployStep",
    "SitlDeployVariable",
    "classify",
    "sitl_deploy_task",
]
