"""The simulation run executor: the first thing in this product that writes to
a PLC (block `P16-G`, record `0144`).

`POST /sitl/run` submits a job; this module is what the job runs. It drives a
batch of test cases against a registered simulation target over the connection
`P16-D` shipped -- setup writes, an ordered stimulus, expectations read back --
and produces one `SitlResult` per case with its status, its observations and a
reference to its timeline. `backend/app/sitl/run_store.py` stores what it
produces and is the seventh accumulating producer; nothing here writes under
the data directory except through that module.

**Seven refusals stand in front of the first write, and their ORDER is the
whole safety argument** (`0144` decision 8 row 4). A model drafted these cases,
and between that draft and a controller there is:

1. the Production Safety Interlock, re-asked at lease time so a target
   de-registered between submission and execution is refused before a socket
   opens (`0132` standing obligation 3). Its refusal is wrapped in
   `deploy.DeployRefused` and not in this module's own failure class: the guard
   raises `APIException`, which is not an `ExecutorError`, so a wrapper of the
   wrong type would lose the guard's own code to the executor's blanket
   `ERR_JOB_FAILED`.
2. **one run per target.** The target is claimed immediately after the guard
   and before any file is read, and a second run against a target a run
   already holds is refused rather than queued (`0144` decision 12): the task
   is registered `JobClass.READ`, two read jobs may be in flight at once, and
   two runs interleaving writes into one PLC would leave both results
   meaningless. Claiming this early is strictly the safer order -- nothing
   below runs for a target another run holds -- and it is the order the code
   takes, which an earlier version of this list placed last (`P16R-A`,
   closing intake C30).
3. **distinct case ids.** A batch naming one id twice is refused before any
   file is read (`0165` decision 4, closing `DEF-67`). This module keys a
   case's timeline by its id -- `timelines[case.id]` below -- so two cases
   sharing one would have driven the controller twice and kept ONE recording,
   reporting both results against it; that is the loss `P16M1-19` reproduced.
   It is third rather than later because the rule opens nothing: the check
   costs a pass over the batch, and the approval gate behind it reads a file.
   It is third rather than earlier because refusals 1 and 2 are about the
   TARGET, and nothing about a batch may be decided in front of them. The rule
   is `cases.repeated_case_ids`, the same function `POST /sitl/cases` refuses
   with, so the two refusals cannot drift apart.
4. **a person's approval.** Every posted case is compared against the cases of
   the approved document `case_store.load_approved_document()` returns, and a
   run carrying anything else is refused whole (`0144` decision 2). The
   comparison is `==` over a sequence and never set membership: a case's
   `value` is typed `Any` and the frozen schema admits a JSON array, so hashing
   one raises `TypeError` inside the very guard that exists to refuse bad input.
5. **the requirements the cases were drafted from.** The digest stored beside
   the approved set -- read in the SAME read as the cases, so a draft landing
   between two reads cannot carry a fresh digest past approval (`P16R-A`,
   closing intake C17) -- is compared against the approved requirements as they
   read now, and a mismatch refuses before a connection opens (`0144`
   decision 4).
6. **the deploy whose inventory bounds the run.** Every variable a case names
   must be in the chosen deploy record's `resolved` tuple -- the subset the
   runtime actually answered for, so a name in `missing` is refused, which is
   what `0138` decision 5 asked for. A member such as `MAIN.fbPump.Q` is
   admitted through its root, `MAIN.fbPump`, when THAT was resolved, and the
   member itself is confirmed by the target in refusal 7 (`0164` decision 5).
7. **the target's own declared types.** Every value of the whole batch is
   checked against `symbol_info` before the first write, so a refusal writes
   nothing at all (`0144` decision 6); a `STRING` outside windows-1252 and a
   tolerance on a `BOOL` or `STRING` expectation are refused here too
   (`P16R-A`, closing intakes C39 and C25).

**The controller is left as the run left it** (`0144` decision 7). No restore
and no stop: only a registered simulation target can be written at all, and a
restore is never exact against a program that keeps running.

**The clock is the target's own cycle counter**, read over ADS and converted
through its cycle time, never wall time (`0134` decision 3, `0135`'s hand-off).

Every class docstring below is wire-visible -- `contracts/schemas/
SitlResult.schema.json` and `SitlRunResult.schema.json` describe these models
and are frozen -- so each describes the contract and not the reasoning.
"""

from __future__ import annotations

import asyncio
import math
import re
import struct
import time
from collections.abc import Iterable, Sequence
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.jobs import resolve_data_dir
from backend.app.requirements.review import (
    RequirementsDocumentError,
    RequirementsNotApprovedError,
    RequirementsNotFoundError,
)
from backend.app.requirements.review import load_approved as load_approved_requirements
from backend.app.sitl import case_store, run_store
from backend.app.sitl.ads_client import AdsConnection, open_ads_connection
from backend.app.sitl.ams import (
    ADST_BIT,
    ADST_REAL32,
    ADST_REAL64,
    STRING_ENCODING,
    AdsClientError,
    PlcType,
    plc_type_for,
)
from backend.app.sitl.cases import (
    SitlCaseSet,
    SitlExpectation,
    SitlSetupWrite,
    SitlStimulusStep,
    SitlTestCase,
    repeated_case_ids,
    requirements_digest,
)
from backend.app.sitl.deploy import DeployRefused, SitlDeployResult
from backend.app.sitl.interlock import AllowlistedTarget, require_simulation_target
from backend.app.sitl.staging import MANIFEST_FILENAME, STAGING_DIRNAME

if TYPE_CHECKING:  # the body's model lives with the route that declares it
    from backend.app.routes.sitl import SitlRunRequest

# --------------------------------------------------------------------------
# What a run can refuse with (`0144` decision 8 row 10)
# --------------------------------------------------------------------------
#
# Quoted literals, because `test_ui_generate.py`'s census reads quoted `ERR_`
# tokens under `backend/app/` and each owes a sentence in
# `backend/app/ui/app.js`'s `ERROR_HELP` table (`0042` decisions 2 and 3).
# The census moves 84 - 1 + 10 = 93 in this block's own diff: the ten below
# arrive, and the run route's third refusal retires because this module is
# what it was waiting for. That retired code is deliberately not spelled
# anywhere under `backend/app/` -- an evidence check greps this tree for it,
# and a confession quote would re-plant the literal it proves gone.

#: The batch names one case id more than once (`0165` decision 4, `DEF-67`).
#: Refused as the third stage, before any file is read: this module keys a
#: timeline by case id, so such a batch would drive the controller twice and
#: keep one recording. The route's sibling refusal on the posted set is
#: `ERR_SITL_CASES_DUPLICATE_ID`; both call `cases.repeated_case_ids`. This one
#: has NO HTTP operation -- it is a job failure read off the row -- so it is
#: not declared in `contracts/openapi.json`.
ERR_SITL_RUN_DUPLICATE_CASE_ID: Final = "ERR_SITL_RUN_DUPLICATE_CASE_ID"
#: Nothing approved is stored, so there is nothing to check the body against.
ERR_SITL_RUN_NO_APPROVED_CASES: Final = "ERR_SITL_RUN_NO_APPROVED_CASES"
#: A posted case is not in the approved set. The whole run is refused.
ERR_SITL_RUN_CASE_NOT_APPROVED: Final = "ERR_SITL_RUN_CASE_NOT_APPROVED"
#: The approved requirements moved after these cases were drafted.
ERR_SITL_RUN_REQUIREMENTS_CHANGED: Final = "ERR_SITL_RUN_REQUIREMENTS_CHANGED"
#: No verified deploy exists for this target, and the body named none.
ERR_SITL_RUN_NO_DEPLOY: Final = "ERR_SITL_RUN_NO_DEPLOY"
#: The named deploy is not a verified deploy for this target. One code for
#: three situations -- no such job, not verified, another target -- because
#: the remedy is the same sentence in all three and the message says which.
ERR_SITL_RUN_DEPLOY_NOT_FOUND: Final = "ERR_SITL_RUN_DEPLOY_NOT_FOUND"
#: A case names a variable outside the deploy's `resolved` set.
ERR_SITL_RUN_VAR_NOT_DEPLOYED: Final = "ERR_SITL_RUN_VAR_NOT_DEPLOYED"
#: A value does not fit the variable's declared PLC type, or the type has no
#: codec in this version. Checked for the WHOLE batch before the first write.
ERR_SITL_RUN_VALUE_TYPE: Final = "ERR_SITL_RUN_VALUE_TYPE"
#: The run could not be completed at all: the connection never opened, a
#: symbol vanished before the batch began, or the results could not be stored.
ERR_SITL_RUN_FAILED: Final = "ERR_SITL_RUN_FAILED"
#: Another run already holds this target (`0144` decision 12).
ERR_SITL_RUN_ALREADY_RUNNING: Final = "ERR_SITL_RUN_ALREADY_RUNNING"
#: The stored results file is torn. Drawn by `GET /sitl/{job_id}/result`, and
#: defined here beside the writer rather than in the route, so the module that
#: can produce the situation is the module that names it.
ERR_SITL_RESULT_UNREADABLE: Final = "ERR_SITL_RESULT_UNREADABLE"


# --------------------------------------------------------------------------
# The clock (`0144` decision 8 row 5)
# --------------------------------------------------------------------------

#: TwinCAT's `PlcTaskSystemInfo` cycle counter and cycle time, read as ordinary
#: symbols. The simulated target serves these exact names (`0135`); whether a
#: real runtime answers them is `P16-K`'s one drill to confirm, and a mismatch
#: there is a finding for that block rather than a defect here.
CYCLE_COUNT_SYMBOL: Final = "TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount"
CYCLE_TIME_SYMBOL: Final = "TwinCAT_SystemInfoVarList._TaskInfo[1].CycleTime"

#: TwinCAT reports task times in 100 ns units.
HUNDRED_NS_PER_MS: Final = 10_000

#: A UDINT wraps, and so does the cycle counter, at the same place.
CYCLE_MODULUS: Final = 1 << 32

#: A SAFETY STOP, in seconds of real time, on any wait for the target's
#: counter to move. **This is not the clock and does not tell the clock what
#: time it is** -- the counter does that, and every deadline below is computed
#: in simulation milliseconds from it. This bounds only how long a job may sit
#: waiting for a counter that is not advancing, so a stopped runtime fails the
#: case instead of holding the job forever.
#:
#: It replaced a bound on the NUMBER OF READS, which was wrong in a way worth
#: recording: 200 reads is not a duration. A `wait` of 1000 ms against a 10 ms
#: cycle needs 100 cycles, which is about 1000 ms of real time and thousands of
#: round trips -- so an ordinary step errored the case and blamed the runtime.
MAX_WAIT_S: Final = 60.0

#: Between polls, so waiting on a counter is not a busy spin on the socket.
POLL_SLEEP_S: Final = 0.005


class SitlRunFailure(ExecutorError):
    """A run failure carrying a code the job row can be read by.

    `executor.py` writes `exc.code` for an `ExecutorError` and the blanket
    `ERR_JOB_FAILED` for anything else. `SitlCasesFailure` and
    `StagingFailure` are the same class one module over.

    **The interlock's refusal does NOT travel in this class.**
    `require_simulation_target` raises `APIException`, which is not an
    `ExecutorError` at all, so wrapping it here would still lose its code to
    the blanket arm; `deploy.DeployRefused` exists for exactly that and carries
    the guard's own code onto the row (`0144` decision 8 row 3).
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class SitlStepError(Exception):
    """One case's step could not be carried out. The case is `error`.

    Internal to this module and never a job failure: `SitlResult.status`'s
    `error` is for a failure that only appears at run time, and the batch
    carries on to the next case (`0144` decision 8 row 6).
    """


# --------------------------------------------------------------------------
# The wire models, moved here from the route at `P16-G` (`0144`)
# --------------------------------------------------------------------------
#
# `SitlObservation`, `SitlResult` and `SitlRunResult` moved verbatim from
# `backend/app/routes/sitl.py` to the module that produces them, exactly as
# `P16-E` moved the four case models to `cases.py`, and are re-exported from
# the route under their own names so every importer resolves unchanged.
# `SitlRunRequest` stayed in the route: it is a request body, and
# `SitlDeployResult` living here while `SitlDeployRequest` stays there is the
# shape this matches.
#
# The two below mirror `contracts/schemas/SitlResult.schema.json` field for
# field, under the same rule: `SitlRunResult` `$ref`s that file for each entry
# of `results`, and the file is frozen.


class SitlObservation(BaseModel):
    """One observed variable value and the simulation time it was read at."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    var: str
    value: Any
    timestamp_ms: float = Field(strict=True)


class SitlResult(BaseModel):
    """One test case's outcome: its status, what was observed, and the timeline."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    case_id: str
    status: Literal["pass", "fail", "error"]
    observed: tuple[SitlObservation, ...]
    timeline_ref: str


class SitlRunResult(BaseModel):
    """What a succeeded SITL run produced: one result per case it was given."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    job_id: str
    target_id: str
    results: tuple[SitlResult, ...]


Status = Literal["pass", "fail", "error"]
Timeline = list[dict[str, Any]]


# --------------------------------------------------------------------------
# One run per target (`0144` decision 12)
# --------------------------------------------------------------------------
#
# **In-process, and that is a decision rather than an omission.** When this
# was written `JobStore` exposed `get_job` and `get_job_async` and no list
# operation, so "is another run holding this target" could not be asked of the
# job store without adding a public method to it -- which `run-block` section
# 5 says to halt over rather than decide in flight. `P16R-A` (`0161` decision
# 9) later gave the store ONE read-only state query, `active_job_ids`, for the
# cases route's replacement refusal; it answers "is any run queued or
# running", by job TYPE, and cannot say which target a row holds, because the
# target sits inside the stored request body -- so the per-target hold stays
# here. What this module holds is the set of target ids a run currently holds,
# claimed immediately after the interlock's re-check and before the approval
# gate (the second of the six refusals in the module docstring), and released
# in a `finally` so a failed or cancelled run strands nothing.
#
# Its limits, stated rather than discovered: it is one process wide, which is
# the whole product -- a single supervised backend on `127.0.0.1` (`0011`) --
# and a hard crash clears it, which is the right direction, because after a
# restart no run is holding anything. A cross-process lock is an addition
# under a later record if this product ever grows a second process.
_HELD_TARGETS: dict[str, str] = {}
_HOLD_LOCK = asyncio.Lock()


async def claim_target(target_id: str, job_id: str) -> None:
    """Claim `target_id` for this run, or refuse.

    Raises:
        SitlRunFailure: another run holds it. The message names the holder so
            the engineer can watch or cancel it.
    """
    async with _HOLD_LOCK:
        holder = _HELD_TARGETS.get(target_id)
        if holder is not None:
            raise SitlRunFailure(
                ERR_SITL_RUN_ALREADY_RUNNING,
                f"simulation target {target_id!r} is already being run by job "
                f"{holder}, and two runs writing to one controller would leave "
                "both results meaningless; wait for it or cancel it",
            )
        _HELD_TARGETS[target_id] = job_id


async def release_target(target_id: str, job_id: str) -> None:
    """Release a claim this run holds. Never raises, and never releases another
    run's claim -- a re-run that never claimed must not free the holder."""
    async with _HOLD_LOCK:
        if _HELD_TARGETS.get(target_id) == job_id:
            del _HELD_TARGETS[target_id]


# --------------------------------------------------------------------------
# The approval gate (`0144` decision 2)
# --------------------------------------------------------------------------


def approved_or_refuse(posted: Sequence[SitlTestCase]) -> SitlCaseSet:
    """Refuse unless every posted case is one a person approved.

    Returns the approved DOCUMENT -- the cases the posted batch was compared
    against and the requirements digest stored beside them -- so the caller
    reads the digest from the same object this comparison read, and never
    from a second read of the file (`P16R-A`, closing intake C17). Two reads
    left a window: a draft landing between them carried the CURRENT digest,
    so the digest check passed against a document nobody had approved while
    the approval check had passed against the one a person had. One read
    closes it structurally rather than by timing.

    Raises:
        SitlRunFailure: nothing approved is stored, or a posted case is not in
            the approved set.

    **The comparison is `==` down the tree and never set membership.**
    `SitlTestCase` is frozen and so is hashable in principle, but
    `SitlSetupWrite.value` and `SitlExpectation.expected_value` are typed `Any`
    and the frozen schema types them `{}` -- a JSON array is a legal value --
    so hashing a posted case raises `TypeError` inside the guard that exists to
    refuse bad input. Measured against the real models at this row's gate.

    **`==` is not byte-identity**, and the gap is narrowed rather than ignored:
    `True == 1` and `1 == 1.0` in Python, so a posted case can satisfy this
    comparison while differing from the approved document in a value's type.
    `check_value` runs against the POSTED value, so a `1` offered for a `BOOL`
    and a `True` offered for an `INT` are both refused there. Both halves are
    pinned, so neither guard can be removed on the belief the other covers it.
    One pair survives both: signed zero. `0.0 == -0.0`, the float arm accepts
    any finite number, and `json.loads` preserves the sign, so `-0.0` posted
    for an approved `0.0` writes different bytes than were approved. IEC 61131
    compares `-0.0 = 0.0`, the hazard is negligible, and `0161` decision 23
    item 1 records it rather than closing it (intake C19).
    """
    try:
        approved = case_store.load_approved_document()
    except case_store.SitlCasesError as exc:
        raise SitlRunFailure(ERR_SITL_RUN_NO_APPROVED_CASES, str(exc)) from exc
    if not approved.cases:
        raise SitlRunFailure(
            ERR_SITL_RUN_NO_APPROVED_CASES,
            "the approved test-case set holds no cases, so there is nothing "
            "this run could have been approved to execute",
        )

    for case in posted:
        if not any(case == one for one in approved.cases):
            raise SitlRunFailure(
                ERR_SITL_RUN_CASE_NOT_APPROVED,
                f"case {case.id!r} is not in the approved test-case set, so "
                "the whole run is refused: an engineer must read it and "
                "approve it before it can drive a controller",
            )
    return approved


def digest_or_refuse(stored_digest: str | None) -> None:
    """Refuse if the approved requirements moved after the cases were drafted.

    Raises:
        SitlRunFailure: the stored digest and the digest of the requirements
            `load_approved()` returns now disagree.

    **A stored `None` is not a mismatch.** The field is nullable and a set
    drafted with no digest is legal; refusing on an absence would invent a rule
    `0144` decision 4 did not make.

    A run whose requirements moved is refused rather than annotated, the answer
    `0142` decision 2 gave for a stale index one block ago and for the same
    reason: a warning on a result an engineer reads AFTER the controller was
    written arrives too late to be a guard.
    """
    if stored_digest is None:
        return
    try:
        requirements = load_approved_requirements()
    except (
        RequirementsNotFoundError,
        RequirementsDocumentError,
        RequirementsNotApprovedError,
    ) as exc:
        raise SitlRunFailure(
            ERR_SITL_RUN_REQUIREMENTS_CHANGED,
            "the approved requirements these cases were drafted from cannot "
            f"be read now: {exc}",
        ) from exc
    if requirements_digest(requirements) != stored_digest:
        raise SitlRunFailure(
            ERR_SITL_RUN_REQUIREMENTS_CHANGED,
            "the approved requirements have changed since these test cases "
            "were drafted, so the cases may no longer test what they claim "
            "to; re-draft them and approve the new set",
        )


# --------------------------------------------------------------------------
# The deploy binding (`0144` decision 3)
# --------------------------------------------------------------------------


#: A deploy id may become ONE path component under the staging folder, and
#: nothing else. Letters, digits, dot, dash and underscore: no separator, no
#: drive letter, no colon, so an absolute path and a UNC path are unspellable
#: rather than merely checked for.
_DEPLOY_ID = re.compile(r"[A-Za-z0-9._-]+")


def deploy_manifest_path(deploy_job_id: str) -> Path | None:
    """The manifest path for a caller-supplied deploy id, or `None`.

    **The one caller-supplied path component in this package.** Every other
    store here derives its path from a job id the job store minted and says so
    in its own docstring; `0144` decision 3 put a job id on the REQUEST BODY,
    which makes it untrusted input, and `run-block` section 5 puts path guards
    on the safety-critical list.

    Two checks, and the first makes the second unreachable rather than merely
    redundant:

    1. The id must match `_DEPLOY_ID` whole. That excludes both separators
       and the colon, so a parent-directory hop, `/etc/passwd` and
       `C:/Windows` cannot be spelled at all. The absolute case is the one
       that matters most, because `Path("a") / "C:/Windows"` IS
       `C:/Windows` -- the left side is discarded entirely. Measured on
       this machine before the guard was written, not assumed.

       (No example above writes a literal backslash, deliberately: one in
       a docstring is an escape, and the two-character sequence that
       begins a hex escape fails at IMPORT time. That is how the first
       draft of this docstring broke the module, and it is the trap
       `CLAUDE.md` names under the Python half of the backslash rule.)
    2. The resolved path must sit exactly one directory under the staging root
       and be named `MANIFEST.json`. A belt beside the braces, because a rule
       that holds only through a regex holds only as well as the regex.

    `None` rather than an exception: the caller answers
    `ERR_SITL_RUN_DEPLOY_NOT_FOUND` for this exactly as it does for a deploy
    that does not exist, because to the engineer they are the same situation
    and a separate code would only tell an attacker which of the two it was.
    """
    if not _DEPLOY_ID.fullmatch(deploy_job_id) or deploy_job_id in (".", ".."):
        return None
    root = (resolve_data_dir() / STAGING_DIRNAME).resolve()
    candidate = (root / deploy_job_id / MANIFEST_FILENAME).resolve()
    if candidate.name != MANIFEST_FILENAME or candidate.parent.parent != root:
        return None
    return candidate


def _read_deploy_record(path: Path) -> SitlDeployResult | None:
    """One stored deploy record, or `None` if it cannot be read as one."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return None
    try:
        return SitlDeployResult.model_validate_json(raw)
    except ValidationError:
        return None


def _verified_records(target_id: str) -> list[tuple[float, str, SitlDeployResult]]:
    """Every verified deploy record for `target_id`, with its file's mtime.

    The staging folder is read directly rather than asked of the job store,
    because `JobStore` has no list operation and `SitlDeployResult` carries a
    duration rather than a timestamp -- so the file the record already writes
    is what carries its time (`0144` decision 3). A later block that adds a
    listing API to the job store is the caller to re-point here.
    """
    root = resolve_data_dir() / STAGING_DIRNAME
    if not root.is_dir():
        return []
    found: list[tuple[float, str, SitlDeployResult]] = []
    for folder in sorted(root.iterdir()):
        if not folder.is_dir():
            continue
        path = folder / MANIFEST_FILENAME
        if not path.is_file():
            continue
        record = _read_deploy_record(path)
        if record is None or record.status != "verified" or record.target_id != target_id:
            continue
        found.append((path.stat().st_mtime, folder.name, record))
    return found


def deploy_for(target_id: str, deploy_job_id: str | None) -> SitlDeployResult:
    """The deploy record whose inventory bounds this run.

    Named, it must be a verified deploy for this target. Omitted, the newest
    verified record for this target by its manifest file's modification time is
    used, tie-broken by job id so the choice is deterministic.

    Raises:
        SitlRunFailure: the named record is not a verified deploy for this
            target, or none was named and none was found.
    """
    if deploy_job_id is not None:
        path = deploy_manifest_path(deploy_job_id)
        record = None if path is None else _read_deploy_record(path)
        if record is None:
            raise SitlRunFailure(
                ERR_SITL_RUN_DEPLOY_NOT_FOUND,
                f"deploy job {deploy_job_id!r} has no readable deploy record, "
                "so there is no variable inventory to bound this run by",
            )
        if record.status != "verified":
            raise SitlRunFailure(
                ERR_SITL_RUN_DEPLOY_NOT_FOUND,
                f"deploy job {deploy_job_id!r} is {record.status}, not "
                "verified: its inventory was never confirmed against a "
                "running target, so it cannot bound a run",
            )
        if record.target_id != target_id:
            raise SitlRunFailure(
                ERR_SITL_RUN_DEPLOY_NOT_FOUND,
                f"deploy job {deploy_job_id!r} was staged for target "
                f"{record.target_id!r}, not {target_id!r}",
            )
        return record

    found = _verified_records(target_id)
    if not found:
        raise SitlRunFailure(
            ERR_SITL_RUN_NO_DEPLOY,
            f"no verified deploy exists for simulation target {target_id!r}, "
            "so nothing says which variables this target was given; deploy "
            "the project and activate it, then run the cases",
        )
    return max(found, key=lambda entry: (entry[0], entry[1]))[2]


def case_variables(case: SitlTestCase) -> tuple[str, ...]:
    """Every variable name one case names, in the order it names them."""
    names: list[str] = [write.var for write in case.setup]
    names.extend(step.var for step in case.stimulus if step.var is not None)
    names.extend(expectation.var for expectation in case.expectations)
    return tuple(names)


def _inventory_root(name: str) -> str:
    """The inventory entry a name is admitted through: itself, or its first two segments.

    Every entry the deploy scans is `<PROGRAM>.<var>` or `<GVL>.<var>`, two
    segments. A name of more than two -- `MAIN.fbPump.Q`,
    `GVL_Io.stStation.nLevel` -- is a MEMBER of the entry its first two
    segments spell, and that entry is what `check_names` tests (`0164`
    decision 5). A name of one or two segments is its own root.
    """
    segments = name.split(".")
    return name if len(segments) <= 2 else ".".join(segments[:2])


def check_names(cases: Sequence[SitlTestCase], record: SitlDeployResult) -> None:
    """Refuse a case naming a variable whose root is outside the deploy's `resolved` set.

    Raises:
        SitlRunFailure: a name's root is in the record's `missing` tuple, or
            is not in its inventory at all. The message says which of the two
            it was, because *the project you staged never declares this name*
            is a different problem from *this PLC does not know it* -- and,
            for a member, it names the root the member hangs off.

    `resolved` and not `inventory`: `resolved` is the subset the runtime
    actually answered for, and a name in `missing` is precisely the case
    `0138` decision 5 asked this row to refuse.

    **A member is admitted through its root** (`0161` decision 7, `0164`
    decision 5). The exact-name rule comes FIRST and is unchanged: a name in
    `resolved` passes, whatever its depth -- the runtime's own
    `TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount` is three segments and
    is resolved as itself. Only a name the record does not hold is then tried
    by its root: `MAIN.fbPump.Q` passes when `MAIN.fbPump` was resolved --
    declared by the staged project AND answered for by the runtime at the
    deploy -- and the member itself is confirmed by the target at run start,
    by `resolve_types`' existing `symbol_info` lookup, before the first write.
    Both halves, not either: the writable set grows by exactly the approved
    names whose root a person's deploy resolved and whose path the PLC holds.
    The PLC half cannot live here, because the connection is opened after this
    function returns; that order is the safety argument (`0144` decision 8).
    """
    resolved = set(record.resolved)
    missing = set(record.missing)
    declared = {variable.name for variable in record.inventory}
    for case in cases:
        for name in case_variables(case):
            if name in resolved:
                continue
            root = _inventory_root(name)
            if root != name and root in resolved:
                continue
            # Refused. The message is about the name itself when the record
            # knows the name, and about the root otherwise.
            subject = name if name in missing or name in declared else root
            if subject in missing:
                why = (
                    f"deploy {record.job_id} staged it, and target "
                    f"{record.target_id!r} did not know it when the deploy was "
                    "verified"
                )
            elif subject in declared:
                why = f"deploy {record.job_id} staged it but never resolved it"
            else:
                why = (
                    f"the project {record.project!r} staged by deploy "
                    f"{record.job_id} declares no such variable"
                )
            if subject == name:
                what = (
                    f"case {case.id!r} names variable {name!r}, which is not in "
                    f"the deploy's resolved inventory: {why}"
                )
            else:
                what = (
                    f"case {case.id!r} names variable {name!r}, a member of "
                    f"{root!r}, and that root is not in the deploy's resolved "
                    f"inventory: {why}. A member is admitted only when its root "
                    "was resolved by the deploy and the target confirms the "
                    "exact path at run start"
                )
            raise SitlRunFailure(ERR_SITL_RUN_VAR_NOT_DEPLOYED, what)


# --------------------------------------------------------------------------
# The value check (`0144` decision 6)
# --------------------------------------------------------------------------


def check_value(plc_type: PlcType, value: Any) -> str | None:
    """`None` if `value` fits `plc_type`, or a sentence saying why it does not.

    **The range check is delegated to `struct.pack` against the codec's own
    format**, so the accepted range and the encoder cannot drift; `STRING(n)`
    is checked against `PlcType.length` in the codec's **windows-1252**
    encoding, because `struct` does not carry it and the codec silently
    truncates rather than raising.

    Four things this gets wrong if written the obvious way, each measured
    rather than reasoned about:

    - `isinstance(True, int)` is `True` in Python, so `bool` is excluded from
      every integer arm explicitly. Without that, `True` written to an `INT`
      packs as `1`.
    - `struct.pack("<f", 1e39)` raises `OverflowError`, which is **not** a
      `struct.error` subclass, so a two-name catch would let a float escape as
      a bare exception and reach the engineer as `ERR_JOB_FAILED`.
    - `NaN` and `Infinity` pack happily into a `REAL`. They are refused, not
      because `struct` objects but because a controller setpoint has no such
      value.
    - A lenient encode measures the RIGHT length for a character windows-1252
      cannot spell and lets the codec write `?` to the controller in its
      place, which is not the text a person approved. The encode here is
      strict, so the value is refused before the first write (`P16R-A`,
      closing intake C39's run half); since `P16R-B` the codec itself is
      strict as well, and `AdsConnection.write_symbol` raises what it
      refuses as `AdsClientError`.
    """
    if plc_type.length is not None:
        if not isinstance(value, str):
            return f"{plc_type.name} takes a string; got {type(value).__name__}"
        try:
            encoded = len(value.encode(STRING_ENCODING))
        except UnicodeEncodeError as exc:
            return (
                f"{plc_type.name} is {STRING_ENCODING}, and {value!r} holds a "
                f"character that encoding cannot spell (position {exc.start}); "
                "a lenient encode would have written a question mark in its "
                "place, which is not the text a person approved"
            )
        if encoded > plc_type.length:
            return (
                f"{plc_type.name} holds {plc_type.length} characters; this one "
                f"is {encoded} once encoded, and the codec would silently "
                "truncate it"
            )
        return None

    if plc_type.adst_id == ADST_BIT:
        if not isinstance(value, bool):
            return f"{plc_type.name} takes true or false; got {value!r}"
        return None

    if plc_type.adst_id in (ADST_REAL32, ADST_REAL64):
        if isinstance(value, bool) or not isinstance(value, int | float):
            return f"{plc_type.name} takes a number; got {value!r}"
        if not math.isfinite(value):
            return f"{plc_type.name} takes a finite number; got {value!r}"
    elif isinstance(value, bool) or not isinstance(value, int):
        return f"{plc_type.name} takes a whole number; got {value!r}"

    try:
        struct.pack(plc_type.struct_format, value)
    except (struct.error, OverflowError, TypeError) as exc:
        return f"{plc_type.name} cannot carry {value!r}: {exc}"
    return None


def check_batch(
    cases: Sequence[SitlTestCase], types: dict[str, PlcType]
) -> None:
    """Check every value of the whole batch, before the first write.

    Raises:
        SitlRunFailure: a value does not fit its variable's declared type.

    The WHOLE batch, so a refusal writes nothing at all. Checking case by case
    would refuse case five after cases one to four had already driven the
    controller (`0144` decision 6).

    **A tolerance on a `BOOL` or `STRING` expectation is refused here too**
    (`P16R-A`, closing intake C25). `SitlExpectation` carries no type, so the
    approval gate cannot see the combination; the first place the declared
    type is known is `resolve_types`, one line before this. Before this rule
    `_met` took the tolerance arm for such a reading and answered `False`
    without comparing, so an approved case failed with a self-contradicting
    timeline entry. A tolerance is a numeric band; a reading that is not a
    number can never fall inside one.
    """
    for case in cases:
        checked: list[tuple[str, Any]] = [
            (write.var, write.value) for write in case.setup
        ]
        checked.extend(
            (step.var, step.value)
            for step in case.stimulus
            if step.var is not None and step.type == "write"
        )
        checked.extend(
            (expectation.var, expectation.expected_value)
            for expectation in case.expectations
        )
        for name, value in checked:
            complaint = check_value(types[name], value)
            if complaint is not None:
                raise SitlRunFailure(
                    ERR_SITL_RUN_VALUE_TYPE,
                    f"case {case.id!r} offers {value!r} for variable {name!r}, "
                    f"which target declares as {types[name].name}: {complaint}",
                )
        for expectation in case.expectations:
            if expectation.tolerance is None:
                continue
            declared = types[expectation.var]
            if declared.length is not None or declared.adst_id == ADST_BIT:
                raise SitlRunFailure(
                    ERR_SITL_RUN_VALUE_TYPE,
                    f"case {case.id!r} gives its expectation on "
                    f"{expectation.var!r} a tolerance of "
                    f"{expectation.tolerance!r}, and the target declares that "
                    f"variable as {declared.name}: a tolerance is a numeric "
                    "band, and a reading that is not a number can never fall "
                    "inside one, so the case could never pass",
                )


def resolve_types(
    connection: AdsConnection, names: Iterable[str]
) -> dict[str, PlcType]:
    """Ask the target for each variable's declared type. Blocking, read-only.

    Raises:
        SitlRunFailure: a symbol could not be looked up at all
            (`ERR_SITL_RUN_FAILED`), or its declared type has no codec in this
            version (`ERR_SITL_RUN_VALUE_TYPE`). A structure, an array or an
            enum is the second case, and it is an addition under a later
            record rather than a defect here.
    """
    types: dict[str, PlcType] = {}
    for name in names:
        try:
            entry = connection.symbol_info(name)
        except AdsClientError as exc:
            raise SitlRunFailure(
                ERR_SITL_RUN_FAILED,
                f"variable {name!r} could not be looked up on the target, so "
                f"nothing was written: {exc}",
            ) from exc
        try:
            types[name] = plc_type_for(entry.type_name, entry.size)
        except AdsClientError as exc:
            raise SitlRunFailure(
                ERR_SITL_RUN_VALUE_TYPE,
                f"variable {name!r} is declared {entry.type_name!r}, which "
                f"this version cannot read or write: {exc}",
            ) from exc
    return types


# --------------------------------------------------------------------------
# The engine (`0144` decision 8 rows 5 and 6)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class RunClock:
    """The target's own cycle counter, as a run reads it.

    Never wall time: a simulated target's clock is its cycle count, and a
    timestamp taken from the machine running the tool would describe the tool
    rather than the run (`0134` decision 3).

    **The connection is passed to every reader below rather than held here**,
    and that is deliberate: `test_sitl_run.py`'s hygiene allowlist recognises a
    connection by the NAME it is bound to, so a connection stashed on an
    instance would put every call it makes out of the pin's sight. A pin that
    cannot see the calls is the version of this that holds nothing.
    """

    #: Milliseconds per task cycle, read from the target once.
    cycle_time_ms: float
    #: The counter's value when the run began.
    start: int


def open_clock(connection: AdsConnection) -> RunClock:
    """Read the cycle time once and take the counter's value now as zero.

    Raises:
        SitlRunFailure: the target does not serve the cycle symbols, so a
            `wait` step would have nothing to count and an observation would
            have no honest timestamp.
    """
    try:
        hundred_ns = int(connection.read_symbol(CYCLE_TIME_SYMBOL))
        start = int(connection.read_symbol(CYCLE_COUNT_SYMBOL))
    except (AdsClientError, TypeError, ValueError) as exc:
        raise SitlRunFailure(
            ERR_SITL_RUN_FAILED,
            f"the target does not serve {CYCLE_TIME_SYMBOL} and "
            f"{CYCLE_COUNT_SYMBOL}, so a run has no clock to time itself by "
            f"and nothing was written: {exc}",
        ) from exc
    cycle_time_ms = hundred_ns / HUNDRED_NS_PER_MS
    if cycle_time_ms <= 0:
        raise SitlRunFailure(
            ERR_SITL_RUN_FAILED,
            f"the target reports a cycle time of {hundred_ns} (100 ns units), "
            "which is not a duration a run can be timed by",
        )
    return RunClock(cycle_time_ms=cycle_time_ms, start=start)


def cycles_since(connection: AdsConnection, clock: RunClock) -> int:
    """Cycles completed since the clock opened, across the counter's wrap."""
    now = int(connection.read_symbol(CYCLE_COUNT_SYMBOL))
    return (now - clock.start) % CYCLE_MODULUS


def elapsed_ms(connection: AdsConnection, clock: RunClock) -> float:
    """Simulation milliseconds since the clock opened."""
    return float(cycles_since(connection, clock)) * clock.cycle_time_ms


def wait_cycles(connection: AdsConnection, clock: RunClock, cycles: int) -> None:
    """Block until the target's counter has advanced `cycles` further.

    The wait is counted on the TARGET: the loop asks the counter, and only the
    counter decides when the wait is over. `MAX_WAIT_S` is a safety stop on how
    long the job may sit here, not a second clock.

    Raises:
        SitlStepError: the counter did not advance far enough inside
            `MAX_WAIT_S`, which means the runtime stopped. The case becomes
            `error` and the batch carries on to the next one.
    """
    if cycles <= 0:
        return
    target = cycles_since(connection, clock) + cycles
    give_up_at = time.monotonic() + MAX_WAIT_S
    while cycles_since(connection, clock) < target:
        if time.monotonic() >= give_up_at:
            raise SitlStepError(
                f"the target's cycle counter did not advance {cycles} cycles "
                f"within {MAX_WAIT_S:g}s; is the runtime still in RUN?"
            )
        time.sleep(POLL_SLEEP_S)


def wait_ms(connection: AdsConnection, clock: RunClock, milliseconds: float) -> None:
    """Block for `milliseconds` of simulation time, converted through cycles."""
    wait_cycles(connection, clock, math.ceil(milliseconds / clock.cycle_time_ms))


def json_safe(value: Any) -> Any:
    """A value as JSON can carry it: a non-finite float becomes its name.

    **JSON has no NaN and no Infinity**, and this product's own serving layer
    says so: starlette's `JSONResponse.render` passes `allow_nan=False`, so a
    non-finite value anywhere in a served body raises rather than being
    written. `json.dumps` allows one by DEFAULT and `json.loads` reads one
    back, so the store round-trips it happily and the failure surfaces at the
    address instead -- a run that worked, answering 500.

    `check_value` refuses a non-finite value on the way IN, so nothing this
    product WRITES to a controller is one. This is the way out: a real `REAL`
    can hold NaN -- an uninitialised float, a division by zero in the PLC
    program -- and `read_symbol` decodes exactly that. The reading is kept and
    reported under the name JSON would use for it if it could, rather than
    dropped or turned into a number it is not.

    Only floats are converted; everything else, `None` included, is returned
    unchanged, because `SitlObservation.value` is typed `Any` and the frozen
    schema types it `{}`.
    """
    if isinstance(value, float) and not math.isfinite(value):
        if math.isnan(value):
            return "NaN"
        return "Infinity" if value > 0 else "-Infinity"
    return value


def _entry(
    kind: str, timestamp_ms: float, detail: str, **extra: Any
) -> dict[str, Any]:
    """One timeline entry. Plain JSON, because the store writes plain JSON."""
    entry: dict[str, Any] = {
        "kind": kind,
        "timestamp_ms": timestamp_ms,
        "detail": detail,
    }
    entry.update({name: json_safe(value) for name, value in extra.items()})
    return entry


def _write(
    connection: AdsConnection,
    clock: RunClock,
    timeline: Timeline,
    kind: str,
    write: SitlSetupWrite | SitlStimulusStep,
) -> None:
    """One value into one variable, recorded on the timeline."""
    if write.var is None:
        # Reachable, and tested: a write step with `var` OMITTED passes
        # `SitlStimulusStep` (only an EXPLICIT null is refused there), is
        # skipped by `check_names` and `check_batch` because both iterate the
        # steps that name a variable, and arrives here from a hand-composed
        # set. The case is `error`, never a crash (`P16R-A`, intake C31).
        raise SitlStepError("a write step names no variable")
    connection.write_symbol(write.var, write.value)
    timeline.append(
        _entry(
            kind,
            elapsed_ms(connection, clock),
            f"wrote {write.value!r} to {write.var}",
            var=write.var,
            value=write.value,
        )
    )


def _step(
    connection: AdsConnection,
    clock: RunClock,
    timeline: Timeline,
    step: SitlStimulusStep,
) -> None:
    """One ordered stimulus step: a write, or a wait counted on the target."""
    if step.type == "write":
        _write(connection, clock, timeline, "stimulus", step)
        return
    if step.type == "wait":
        if step.cycles is not None:
            wait_cycles(connection, clock, step.cycles)
        elif step.ms is not None:
            wait_ms(connection, clock, step.ms)
        else:
            raise SitlStepError("a wait step names neither cycles nor ms")
        timeline.append(
            _entry(
                "stimulus",
                elapsed_ms(connection, clock),
                f"waited {step.cycles} cycles"
                if step.cycles is not None
                else f"waited {step.ms} ms",
            )
        )
        return
    raise SitlStepError(f"a stimulus step of type {step.type!r} cannot be run")


def as_the_target_holds(plc_type: PlcType, value: Any) -> Any:
    """`value` after one round trip through the variable's own codec: what
    the controller can actually hold, which is what a reading is compared to.

    A `REAL` is a four-byte float, so the decimal literal `0.1` a person
    approves is stored as the nearest single, `0.10000000149011612`, and is
    read back as exactly that: compared against the literal, the expectation
    could never be met, and every literal that is not exact in binary32 is
    such a value (`P16R-B`, closing the review's `P16M2-03`; `0161` decision
    15, the operator's answer 14 -- *compare against what the PLC can hold*).
    An `LREAL`, every integer type, a `BOOL` and a `STRING` come back as they
    went in. `check_batch` has already checked the value against this same
    codec, so on the run path the round trip cannot raise.
    """
    return plc_type.decode(plc_type.encode(value))


def _met(observed: Any, expectation: SitlExpectation, plc_type: PlcType) -> bool:
    """Whether one reading satisfies one expectation, tolerance included.

    The approved value goes through `as_the_target_holds` first, in both
    arms: the comparison is against what the controller holds, never against
    the decimal a person typed.
    """
    expected = as_the_target_holds(plc_type, expectation.expected_value)
    if expectation.tolerance is not None:
        if isinstance(observed, bool) or not isinstance(observed, int | float):
            return False
        if isinstance(expected, bool) or not isinstance(expected, int | float):
            return False
        return abs(observed - expected) <= expectation.tolerance
    return bool(observed == expected)


def _expect(
    connection: AdsConnection,
    clock: RunClock,
    timeline: Timeline,
    expectation: SitlExpectation,
    plc_type: PlcType,
) -> tuple[bool, SitlObservation]:
    """Read one expectation's variable and say whether it was met.

    `plc_type` is the variable's declared type, resolved once for the batch
    before the first write: the comparison runs through it (`_met`), and the
    timeline entry names the value the target holds beside the approved
    literal whenever the two differ, so a reader sees why `0.1` is met by
    `0.10000000149011612`.

    With `within_ms` the value is re-read until it is met or that much
    SIMULATION time has passed on the target's own clock; without it, once. The
    observation carries the LAST reading either way, which is what an engineer
    needs to see.

    Raises:
        SitlStepError: the safety stop ran out before the target's clock
            reached the deadline, so the tool gave up rather than the
            expectation failing. **That is deliberately an `error` and not a
            `fail`**, and it is the defect this docstring exists to keep
            closed: the first version bounded READS instead of time, and an
            expectation the PLC would have satisfied came back as a failed test
            with nothing in the timeline saying the tool stopped early. A
            verdict an engineer acts on must not be able to lie in that
            direction.
    """
    deadline_ms = elapsed_ms(connection, clock) + (expectation.within_ms or 0.0)
    give_up_at = time.monotonic() + MAX_WAIT_S
    met = False
    observed: Any = None
    stamp = 0.0
    while True:
        observed = connection.read_symbol(expectation.var)
        stamp = elapsed_ms(connection, clock)
        met = _met(observed, expectation, plc_type)
        if met or expectation.within_ms is None or stamp >= deadline_ms:
            break
        if time.monotonic() >= give_up_at:
            timeline.append(
                _entry(
                    "error",
                    stamp,
                    f"gave up waiting for {expectation.var} after "
                    f"{MAX_WAIT_S:g}s of real time: the target's clock reached "
                    f"{stamp:g} ms of the {deadline_ms:g} ms deadline, so this "
                    "is NOT a failed expectation",
                )
            )
            raise SitlStepError(
                f"the target's clock did not reach the {expectation.within_ms} "
                f"ms deadline for {expectation.var} within {MAX_WAIT_S:g}s; is "
                "the runtime still in RUN?"
            )
        time.sleep(POLL_SLEEP_S)
    expected = expectation.expected_value
    held = as_the_target_holds(plc_type, expected)
    holds = "" if held == expected else f" ({held!r} as {plc_type.name} holds it)"
    timeline.append(
        _entry(
            "expectation",
            stamp,
            f"read {observed!r} from {expectation.var}; expected "
            f"{expected!r}{holds}: {'met' if met else 'not met'}",
            var=expectation.var,
            value=observed,
            met=met,
        )
    )
    return met, SitlObservation(
        var=expectation.var, value=json_safe(observed), timestamp_ms=stamp
    )


def run_case(
    connection: AdsConnection,
    case: SitlTestCase,
    clock: RunClock,
    job_id: str,
    types: dict[str, PlcType],
) -> tuple[SitlResult, Timeline]:
    """Drive one case and return its result and its timeline. Blocking.

    Setup writes, then the stimulus in order, then the expectations. An unmet
    expectation is `fail` and the remaining expectations are still read; a
    failure at run time is `error`. Neither stops the batch -- the frozen
    schema says *one result per case in the request body, in the order the
    cases were given* -- so the caller runs the next case either way.

    `types` is the batch's resolved type map, the one `check_batch` checked
    every value against: each expectation is compared through its own
    variable's codec (`P16R-B`), which is why the map is threaded here
    rather than looked up again on the wire.
    """
    timeline: Timeline = []
    observed: list[SitlObservation] = []
    status: Status = "pass"
    try:
        for write in case.setup:
            _write(connection, clock, timeline, "setup", write)
        for step in case.stimulus:
            _step(connection, clock, timeline, step)
        for expectation in case.expectations:
            met, observation = _expect(
                connection, clock, timeline, expectation, types[expectation.var]
            )
            observed.append(observation)
            if not met:
                status = "fail"
    except (AdsClientError, SitlStepError, struct.error, OverflowError) as exc:
        # The codec's own two exceptions are caught per case (`P16R-A`,
        # closing intake C21): `check_batch` pre-validates every value, so a
        # value that still fails to pack is a declared type that changed
        # between `resolve_types` and the write -- a TwinCAT online change
        # mid-run -- and one such write fails ONE case, not the batch and not
        # the results file of the cases that already ran. Since `P16R-B` the
        # client raises them as `AdsClientError` itself; the two bare names
        # stay in this arm as belt and braces.
        status = "error"
        timeline.append(_entry("error", 0.0, f"the case stopped here: {exc}"))
    return (
        SitlResult(
            case_id=case.id,
            status=status,
            observed=tuple(observed),
            timeline_ref=run_store.timeline_ref(job_id, case.id),
        ),
        timeline,
    )


# --------------------------------------------------------------------------
# The task (`0144` decision 8 rows 3, 4 and 7)
# --------------------------------------------------------------------------


async def sitl_run_task(ctx: JobContext, payload: SitlRunRequest) -> str:
    """Run a batch of approved test cases against a registered target.

    The returned string becomes the row's `result_ref`, and
    `GET /sitl/{job_id}/result` is what resolves it.

    **The order below is the safety argument** (`0144` decision 8 row 4), and
    the module docstring above says why each step is there. Nothing is written
    to the controller until every one of them has passed.

    **One connection for the whole batch** (`0144` decision 8 row 7). Opening
    it blocks, so it is entered in the thread pool and closed there too; every
    call on it runs in the thread pool for the same reason, which is what
    leaves the event loop free to observe a cancellation between cases.

    **The controller is left as the run left it** (`0144` decision 7): no
    restore, no stop.

    **This function is entered at most once per row** (`0168` decision 2,
    `P16M5-01`). The task is registered `one_execution=True`, and the
    executor refuses a second lease of the same row before this function is
    entered, with `ERR_JOB_REEXECUTION_REFUSED` on the row -- so a crash or a
    restart in the middle of a batch never re-drives the controller from the
    first case, and nothing here needs to read how many times the row was
    leased. The guard is the executor's, applied in front of the handler,
    not this module's.
    """
    job_id = ctx.job_id
    try:
        target: AllowlistedTarget = require_simulation_target(payload.target_id)
    except APIException as exc:
        raise DeployRefused(exc) from exc

    await claim_target(payload.target_id, job_id)
    try:
        # Refusal 3, and it opens nothing (`0165` decision 4, `DEF-67`). Inside
        # the `try` so the claim taken above is released by the `finally`
        # below; in front of the approval gate because that gate READS a file,
        # and because it accepts a repeat by design -- `approved_or_refuse`
        # asks whether every posted case was approved, and a case named twice
        # was. `timelines[case.id]` further down is what makes this load-
        # bearing rather than tidy: two cases sharing an id wrote to the
        # controller twice and left one recording.
        repeated = repeated_case_ids(payload.cases)
        if repeated:
            raise SitlRunFailure(
                ERR_SITL_RUN_DUPLICATE_CASE_ID,
                "the batch names the case id "
                f"{', '.join(repr(one) for one in repeated)} more than once, "
                "so the whole run is refused and nothing was written: a run "
                "keeps one recording per case id, and a batch like this would "
                "drive the controller for both cases while losing one of the "
                "two recordings. Give every case its own id and run again.",
            )

        await ctx.report_progress(0.05, "Checking the cases against the approved set")
        approved = await run_in_threadpool(approved_or_refuse, payload.cases)
        await run_in_threadpool(digest_or_refuse, approved.requirements_digest)

        await ctx.checkpoint()
        await ctx.report_progress(0.15, "Checking the cases against the deploy")
        record = await run_in_threadpool(deploy_for, payload.target_id, payload.deploy_job_id)
        await run_in_threadpool(check_names, payload.cases, record)

        names = sorted({name for case in payload.cases for name in case_variables(case)})
        results: list[SitlResult] = []
        timelines: dict[str, Timeline] = {}
        stack = ExitStack()
        try:
            await ctx.report_progress(0.2, f"Opening a connection to {payload.target_id}")
            connection: AdsConnection = await run_in_threadpool(
                stack.enter_context, open_ads_connection(target)
            )
            await ctx.report_progress(0.3, f"Checking {len(names)} variables against the target")
            types = await run_in_threadpool(resolve_types, connection, names)
            await run_in_threadpool(check_batch, payload.cases, types)

            clock = await run_in_threadpool(open_clock, connection)
            total = len(payload.cases)
            for index, case in enumerate(payload.cases, start=1):
                await ctx.checkpoint()
                await ctx.report_progress(
                    0.3 + 0.6 * (index - 1) / total,
                    f"Running case {index} of {total}: {case.id}",
                )
                result, timeline = await run_in_threadpool(
                    run_case, connection, case, clock, job_id, types
                )
                results.append(result)
                # Keyed by case id, and refusal 3 above is what makes the key
                # unique (`0165` decisions 4 and 6, closing `DEF-67`). Before
                # that stage existed this line silently overwrote the first of
                # two cases sharing an id while `SitlResult.timeline_ref` gave
                # both results the same reference (`P16M1-19`, reproduced live
                # at `P16-M1`). `0161` decision 20 took the refusal rather than
                # `P16M1-19`'s other offer -- a position-keyed timeline --
                # because `timeline_ref` is a served contract, so the key stays
                # and the batch that could collide it is refused instead.
                timelines[case.id] = timeline
        except (AdsClientError, OSError) as exc:
            # `OSError` beside the client's own class (`P16R-A`, closing
            # intake C27): `connect_to_router` raises the socket's own
            # `OSError` on a refused or unreachable router, by design, and
            # nothing in this task turns it into an `AdsClientError`. Without
            # this arm the likeliest way a run dies -- the connection never
            # opened -- fell through to the executor's blanket `ERR_JOB_FAILED`
            # and the contracted code below was unreachable for exactly the
            # situation its own docstring names first.
            raise SitlRunFailure(
                ERR_SITL_RUN_FAILED,
                f"the run against {payload.target_id!r} could not be "
                f"completed: {exc}",
            ) from exc
        finally:
            await run_in_threadpool(stack.close)

        await ctx.report_progress(0.95, f"Storing the results of {len(results)} cases")
        document = {
            "result": SitlRunResult(
                job_id=job_id, target_id=payload.target_id, results=tuple(results)
            ).model_dump(mode="json"),
            "timelines": timelines,
        }
        try:
            return await run_in_threadpool(run_store.write_run, job_id, document)
        except OSError as exc:
            raise SitlRunFailure(
                ERR_SITL_RUN_FAILED,
                f"the run finished and its results could not be stored: {exc}",
            ) from exc
    finally:
        await release_target(payload.target_id, job_id)


__all__ = [
    "CYCLE_COUNT_SYMBOL",
    "CYCLE_TIME_SYMBOL",
    "ERR_SITL_RESULT_UNREADABLE",
    "ERR_SITL_RUN_ALREADY_RUNNING",
    "ERR_SITL_RUN_CASE_NOT_APPROVED",
    "ERR_SITL_RUN_DEPLOY_NOT_FOUND",
    "ERR_SITL_RUN_DUPLICATE_CASE_ID",
    "ERR_SITL_RUN_FAILED",
    "ERR_SITL_RUN_NO_APPROVED_CASES",
    "ERR_SITL_RUN_NO_DEPLOY",
    "ERR_SITL_RUN_REQUIREMENTS_CHANGED",
    "ERR_SITL_RUN_VALUE_TYPE",
    "ERR_SITL_RUN_VAR_NOT_DEPLOYED",
    "MAX_WAIT_S",
    "RunClock",
    "cycles_since",
    "elapsed_ms",
    "SitlObservation",
    "SitlResult",
    "SitlRunFailure",
    "SitlRunResult",
    "SitlStepError",
    "approved_or_refuse",
    "check_batch",
    "check_names",
    "check_value",
    "open_clock",
    "claim_target",
    "deploy_for",
    "deploy_manifest_path",
    "json_safe",
    "digest_or_refuse",
    "release_target",
    "resolve_types",
    "run_case",
    "sitl_run_task",
    "wait_cycles",
    "wait_ms",
]
