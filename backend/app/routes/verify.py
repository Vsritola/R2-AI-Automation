"""Verify route endpoints integrated with JobStore.

`0087` opens the frozen envelope for 2.0.0, minimally (`0081` decision 4):
`POST /verify` gains a declared request body, and `GET /verify/{job_id}/result`
becomes the address a verification report is fetched from, in
`GET /generate/{job_id}/result`'s shape (`0032`).

**`P13-F` makes both of them real** (`0096`). Two things this module declared
and could not do are done here, and both were left here by name:

- `0087` decision 2 -- *"Registering a `verify` task is `P13-F`'s work…
  `P13-F` submits through the executor exactly as `/generate` does, and the
  stored payload appears then."* `POST /verify` now calls
  `JobExecutor.submit`, which is what finally **stores** the validated body.
- `0087` decision 3 -- *"The `200` is declared and is not reachable until
  `P13-F`."* `verify_task` writes a `result_ref` and the `GET` resolves it.

**The declared shape does not move.** `VerifyRequest` keeps its single
`generation_job_id` field: `0081` decision 4's growth clause would have
permitted a `requirements` field now that `P13-E` gives `Requirement[]` a
producer, and the gate answered *leave it alone* (`0096` decision 4). The
approved set is a fixed-key file the job reads itself, so the field would carry
information the machine already has at the price of opening a frozen envelope a
second time at 2.0.0. An unchanged `contracts/` is exit criterion **E9**.
"""

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final, Literal, Protocol

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from backend.app.apply import (
    ApplyError,
    ApplyResult,
    apply_generated_code,
    index_project_containers,
)
from backend.app.config_store import read_verification_config
from backend.app.context.sources import resolve_readable_source
from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.graph.project_walk import (
    ProjectPathRejectedError,
    resolve_projects_root,
)
from backend.app.graph.runtime import get_graph_store
from backend.app.jobs import JobModel, job_store
from backend.app.llm.provider import ProviderError, ProviderNotConfiguredError
from backend.app.llm.structured import GeneratedCode, StructuredOutputError
from backend.app.parsers.serializer_twincat import SerializerError
from backend.app.requirements.models import Requirement
from backend.app.requirements.review import (
    RequirementsDocumentError,
    RequirementsNotApprovedError,
    RequirementsNotFoundError,
    load_approved,
)
from backend.app.routes.generate import (
    SOURCE_DEFAULT,
    SOURCE_SAVED,
    read_generated_code,
    resolve_provider,
)
from backend.app.verification.engine import (
    EngineOutcome,
    EngineOutputError,
    EngineUnavailable,
    models_for_claims,
    run_property,
)
from backend.app.verification.models import (
    Counterexample,
    CounterexampleAssignment,
    CounterexampleState,
    ResolvedClaim,
)
from backend.app.verification.smv import (
    DEFAULT_ENGINE_TIMEOUT_SECONDS,
    DEFAULT_SCAN_TIME_MS,
)
from backend.app.verification.spans import (
    ContainerText,
    SpanMismatchError,
    normalise_source,
)
from backend.app.verification.store import read_report, report_path, write_report
from backend.app.verification.verify import verify_generated_code

router = APIRouter(tags=["verify"])

logger = logging.getLogger("automationai.backend")

#: The job `type` this router writes and reads. A report is fetched by job
#: id, and a *generation* job id must not resolve at a verification address,
#: so the lookup below filters on it exactly as `routes/generate.py` does.
VERIFY_TASK_NAME = "verify"

# `0087` decision 3. Both refusals are `404`s separated by error code rather
# than by status: `422` is pinned to body-taking operations and the `400` set
# to exactly four other routes (`test_envelope_freeze.py`), so a read endpoint
# has neither available (`0032` decision 1). `ErrorEnvelope.code` is an
# unconstrained string with no enum (`0030` decision 6), so a new value breaks
# no frozen contract. These mirror `ERR_GENERATE_JOB_NOT_FOUND` and
# `ERR_GENERATE_RESULT_NOT_READY` rather than reusing them: the situations are
# the same shape, the job type is not, and a client switching on the code
# should be able to tell which surface answered.
ERR_VERIFY_JOB_NOT_FOUND = "ERR_VERIFY_JOB_NOT_FOUND"
ERR_VERIFY_REPORT_NOT_READY = "ERR_VERIFY_REPORT_NOT_READY"

# `P13-F`. The row names a report that is no longer on disk -- the third
# refusal `GET /generate/{job_id}/result` already draws, arriving here for the
# first time because until now no report was ever written. A `404` by code
# like the two above, for the same reason (`0032` decision 1).
ERR_VERIFY_RESULT_MISSING = "ERR_VERIFY_RESULT_MISSING"

# `P15R-G` (P15F-15). Bytes are stored at this row's address and this backend
# cannot read them -- a torn or truncated file, or JSON that is not an object.
# `ERR_REPAIR_TRACE_UNREADABLE`'s reasoning applied one address over: `500` is
# the code for a failure the product did not see coming, and a report the
# store wrote but cannot read back is one it *can* see coming and name. A
# `404` by code like its three siblings above (`0032` decision 1).
ERR_VERIFY_REPORT_UNREADABLE = "ERR_VERIFY_REPORT_UNREADABLE"

# --- What `verify_task` can fail with (`0042` decision 2) -------------------
#
# Every one of these is mapped **here** rather than left to the executor's bare
# `except Exception`, which writes the blanket `ERR_JOB_FAILED` -- that masking
# was `DEF-31`. Each owes a user-facing sentence in `backend/app/ui/app.js`,
# and the census in `test_ui_generate.py` moves by exactly this many, amended
# and never weakened (the move `P9-G` made 32->33 and `P13-A` made 33->35).
#
# The three job-lookup refusals -- no such generation job, no answer yet, an
# answer no longer stored -- are **not** here. `verify_task` reuses
# `read_generated_code`'s by calling it, exactly as the diff endpoint does:
# the same three situations reported with the same three `ERR_GENERATE_*`
# codes, because a client switching on the code should see what it already
# sees from `/generate/{job_id}/result` (`0035` decision 5's reasoning).
ERR_VERIFY_NOT_CONFIGURED = "ERR_VERIFY_NOT_CONFIGURED"
ERR_VERIFY_PROVIDER_UNAVAILABLE = "ERR_VERIFY_PROVIDER_UNAVAILABLE"

#: `0035` decision 3: neither the job row nor the stored answer carries the
#: project, so the only honest source is the request the generation was
#: submitted with. An unscoped fallback is not available -- it would resolve
#: edits against files the answer was never generated against.
ERR_VERIFY_NO_PROJECT = "ERR_VERIFY_NO_PROJECT"

#: The approval gate's three refusals, mapped one to one rather than collapsed.
#: `P13-E` made every one of them raise and none of them read as empty,
#: deliberately: there is no safe fallback for "the engineer's approved
#: requirements could not be read", and "nothing drafted", "unreadable" and
#: "nobody approved it" are three different things to do something about.
ERR_VERIFY_REQUIREMENTS_NOT_FOUND = "ERR_VERIFY_REQUIREMENTS_NOT_FOUND"
ERR_VERIFY_REQUIREMENTS_UNREADABLE = "ERR_VERIFY_REQUIREMENTS_UNREADABLE"
ERR_VERIFY_REQUIREMENTS_NOT_APPROVED = "ERR_VERIFY_REQUIREMENTS_NOT_APPROVED"

#: The apply half, following the diff endpoint's two exactly (`0035`
#: decisions 5 and 7): a rejected path never reveals whether an out-of-root
#: path exists, and `ApplyError` / `SerializerError` messages are passed
#: through unrewritten because they already name the member path and block
#: kind the answer used.
ERR_VERIFY_PATH_REJECTED = "ERR_VERIFY_PATH_REJECTED"
ERR_VERIFY_NOT_PRODUCIBLE = "ERR_VERIFY_NOT_PRODUCIBLE"

#: The model never answered in the required shape inside the retry budget --
#: including a quotation that could not be located in the produced code, which
#: is fed back and re-quoted before it counts as a failure (`0096` decision 1).
ERR_VERIFY_INVALID_REPORT = "ERR_VERIFY_INVALID_REPORT"

#: A span the tool computed did not read back as the text it was computed
#: from. **Not a model failure** and deliberately not reported as one: it is a
#: fault in this tool, and collapsing it into `ERR_VERIFY_INVALID_REPORT`
#: would file the tool's own defect under the model's (exit criterion E3).
ERR_VERIFY_SPAN_MISMATCH = "ERR_VERIFY_SPAN_MISMATCH"


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/VerifyRequest.schema.json` when that file is regenerated
# from the model, so it describes the contract and not the reasoning. The
# reasoning is `0087` decision 2: one required field, because the only thing a
# verification can be run against today is the answer a generation job stored,
# and a field the machine cannot yet act on is the declared-but-producerless
# surface `0081` decision 4 forbids. `extra="forbid"` follows every request
# model before it (`0027` decision 3) and is what makes the `422` `/verify`
# has always declared reachable for the first time.
class VerifyRequest(BaseModel):
    """The body of `POST /verify`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The generation job whose stored answer is to be verified -- the same id
    #: `GET /generate/{job_id}/result` resolves.
    generation_job_id: str = Field(min_length=1)


# The models below mirror `contracts/schemas/VerificationReport.schema.json`
# field for field. That file has been on disk since `0026` decision 5 parked it
# outside the freeze, with no model anywhere in the machine; `0087` decision 3
# gives it one, because this block declares a `200` that names it and a shape
# declared in a document and absent from the machine is the failure `0026`
# decision 8 named. `test_envelope_freeze.py` pins the two against each other.
#
# `0108` decision 5 adds the three counterexample models below and two
# properties on the item. The numeral this comment used to carry is dropped
# rather than corrected: it counted the sub-objects the schema inlines, and a
# count restated in prose beside a set that grows is a line a later block
# carries forward false.
class VerificationSpan(BaseModel):
    """Where in a container file a piece of evidence sits."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    start_line: int
    start_col: int
    end_line: int
    end_col: int


class VerificationEvidence(BaseModel):
    """A pointer into the code that supports one requirement's verdict."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    file: str
    span: VerificationSpan

    #: Optional, and omitted rather than sent as null when absent -- the
    #: schema declares a string, so a null would not validate against it.
    #: `response_model_exclude_none` on the route below is what enforces that.
    snippet: str | None = None


# `Counterexample`, `CounterexampleState` and `CounterexampleAssignment` were
# declared here by `0108` decision 4 and given a producer at `P14-F`. They now
# live in `backend/app/verification/models.py` and are imported above
# (`0115` decision 3): `P14-I` puts a `Counterexample` on `RepairFailure`, a
# pydantic field needs the real class at class-creation time, and
# `repair/models.py` importing this module would close a real three-edge
# import cycle. **Only the definitions moved.** `build_report`, `_merged_item`,
# `_merged_notes` and `_counterexample` below are `P14-F`'s and stay exactly
# where it put them, and the wire is byte-identical -- the shape is inlined in
# `VerificationReport.schema.json` with no `$ref`, so a pydantic schema built
# from the same class name and the same fields cannot move.
class VerificationItem(BaseModel):
    """One requirement's verdict, with the evidence behind it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    req_id: str
    status: Literal["pass", "fail", "unknown", "unverifiable"]
    evidence: tuple[VerificationEvidence, ...]
    notes: str

    #: Which producer decided this item's `status`. **Defaulted, not
    #: required**, and the default is a fact rather than a convenience: every
    #: report stored before 3.0.0 *was* agent-produced, and `GET
    #: /verify/{job_id}/result` validates a document written by an earlier
    #: version of the product. Reports accumulate one file per job with no
    #: retention rule (`0096` decision 5, extending `0038` decision 4), so a
    #: required field would answer `500` for every one of them.
    producer: Literal["agent", "engine"] = "agent"

    #: Present only when the engine refuted the property; omitted rather than
    #: sent as null when absent, exactly as `snippet` is one model up.
    #: **Declared here, produced at `P14-F`** (`0108` decision 6).
    counterexample: Counterexample | None = None


class VerificationSummary(BaseModel):
    """The verdict counts across every requirement checked."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    total: int = Field(ge=0)
    passed: int = Field(ge=0)
    failed: int = Field(ge=0)
    unknown: int = Field(ge=0)
    unverifiable: int = Field(ge=0)


class VerificationReport(BaseModel):
    """What a verification job found, one verdict per requirement."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    job_id: str
    items: tuple[VerificationItem, ...]
    summary: VerificationSummary

    #: The verification agent's prompt-injection reporting channel (`0031`
    #: decision 5), on the report at last (`0127` decision 6; P15F-01 found it
    #: severed). Straight from `VerificationOutcome.warnings`: a non-empty
    #: entry is the only place a reviewing engineer learns that the code they
    #: are verifying contained text addressed to the model. **Defaulted, not
    #: required**, for `producer`'s reason above: every report stored before
    #: this field existed lacks the key, and `GET /verify/{job_id}/result`
    #: validates those documents. Written to the report and never fed back to
    #: any model -- feeding it back would hand an attacker the loop.
    warnings: tuple[str, ...] = ()


class VerifyFailure(ExecutorError):
    """A verification failure carrying a code the job row can be read by.

    `executor.py` writes `exc.code` for an `ExecutorError` and the blanket
    `ERR_JOB_FAILED` for anything else, so without this every refusal above
    would arrive at the caller as the same opaque code -- the masking `DEF-31`
    recorded. `GenerateFailure` is the same class one route over, and the two
    are deliberately separate types: a client should be able to tell which
    surface failed.
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class JobSubmitter(Protocol):
    """The one method of `JobExecutor` this module needs to touch."""

    async def submit(self, task_name: str, payload: BaseModel) -> str:
        ...


# Bound by backend.app.main at import, mirroring routes/generate.py.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


def produced_containers(
    answer: GeneratedCode, *, project: str
) -> tuple[ContainerText, ...]:
    """Drive the answer through the apply gate and take the produced text.

    **Public since `P13-G`, and that rename is the whole of what this module
    changed there** (`0097`, fact `F10`). `backend/app/repair/coordinator.py`
    re-applies and re-verifies once per iteration and needs the same step;
    duplicating it into that package would put these ten lines in two places,
    and the text the model is shown and the text the resolver searches must be
    the **same string**. `verify_task` calls it exactly as it did, no behaviour
    moved and no error code moved.

    Blocking throughout: the store's reads are blocking SQLite, source
    containers are opened, and the produced container is written and re-parsed
    -- `routes/context.py`'s reasoning, more so. Called through
    `run_in_threadpool` by the task below, exactly as the diff endpoint calls
    `apply_generated_code`.

    **Nothing in `backend/app/apply.py` changes to make this possible, and
    that is fact F5 rather than luck**: `ApplyResult.containers` already
    carries a `PreparedContainer` per container, each holding the
    `RewrapResult` whose `.content` is the rewrapped bytes the round-trip
    proof passed. The text below is therefore the code the product would
    really have written -- not the model's `code` string and not the original
    corpus file.

    `normalise_source` is applied **here, once**, so the text the model is
    shown and the text the resolver searches are the same string. See that
    function for why it is not a loosening of the check.
    """
    return container_texts(produced_application(answer, project=project))


def produced_application(answer: GeneratedCode, *, project: str) -> ApplyResult:
    """Drive the answer through the apply gate and keep the whole result.

    **`produced_containers` gains a sibling, not a wider return type**
    (`P14-F` D-2). That function is public since `P13-G` and
    `backend/app/repair/coordinator.py` calls it; widening its tuple would move
    a caller this block must not touch. So the full `ApplyResult` -- which the
    existing function already built internally and threw away -- is returned
    here instead, and `produced_containers` is re-expressed in terms of it, so
    the apply gate still runs exactly once per job.

    The engine needs what the discarded half carried: `PreparedContainer`
    holds `written_to`, the workspace file `apply_generated_code` proved
    lossless, and reaching a produced container's **blocks** means reaching that
    path -- `unwrap()` takes a `Path` and nothing else (fact **F7**).

    Blocking, for every reason `produced_containers` gives.
    """
    return apply_generated_code(
        answer,
        store=get_graph_store(),
        project=project,
    )


def container_texts(result: ApplyResult) -> tuple[ContainerText, ...]:
    """The produced text of every container in `result`.

    `normalise_source` is applied **here, once**, so the text the model is shown
    and the text the resolver searches are the same string. Split out of
    `produced_containers` unchanged, so the one apply run can serve both the
    agent and the engine.
    """
    return tuple(
        ContainerText(
            file=container.file,
            text=normalise_source(container.result.content.decode("utf-8")),
        )
        for container in result.containers
    )


#: No engine verdicts at all -- the 2.0.0 report, from the 3.0.0 code path.
#: A read-only mapping rather than a `None` default, so the merge below has one
#: shape to read and `build_report(job_id, claims)` still means what it meant.
NO_ENGINE_VERDICTS: Final[Mapping[str, EngineOutcome]] = MappingProxyType({})

#: The default for `build_report`'s absorbed-run sentences, mirroring
#: `NO_ENGINE_VERDICTS`: a 2.0.0-shaped call that never ran the engine has
#: nothing absorbed to report.
NO_ENGINE_FAILURES: Final[Mapping[str, str]] = MappingProxyType({})

#: The engine's vocabulary to the wire's. Total over `EngineOutcome.verdict`,
#: and the **only** place the fourth wire value is produced: `VerdictStatus` in
#: `backend/app/verification/models.py` stays three-valued, because `0096`
#: decision 7's reasoning is about the agent and widening it would let the agent
#: emit `unverifiable` -- the opposite of redeeming the reservation (`0109`
#: decision 5).
_WIRE_STATUS: Final[Mapping[str, Literal["pass", "fail", "unverifiable"]]] = (
    MappingProxyType(
        {
            "proved": "pass",
            "refuted": "fail",
            "unverifiable": "unverifiable",
        }
    )
)


def build_report(
    job_id: str,
    claims: tuple[ResolvedClaim, ...],
    engine_verdicts: Mapping[str, EngineOutcome] = NO_ENGINE_VERDICTS,
    engine_failures: Mapping[str, str] = NO_ENGINE_FAILURES,
    warnings: tuple[str, ...] = (),
) -> VerificationReport:
    """Assemble the wire report, merging the engine's verdicts into the agent's.

    **`warnings` is carried onto the report verbatim** (`0127` decision 6):
    the agent's injection reports, which P15F-01 found dropped between
    `verify_generated_code`'s return and this call. Defaulted empty so both
    prior call shapes still mean what they meant -- the repair coordinator's
    and the eval harness's calls do not move.

    **`summary` is counted from `items` and is never asked of the model**
    (`0096` decision 1). A model-claimed total that disagreed with its own item
    list would validate against `VerificationReport.schema.json` and be silently
    false -- the family of failure `0077` decision 2 records.

    **It is now counted from the merged `items` and no longer from the claims**
    (`0109` decision 6a). Counting the agent's claims was correct at 2.0.0,
    where items and claims are the same set with the same statuses; after the
    merge they are not, and an item the engine moved to `unverifiable` or
    flipped to `fail` would be counted under its superseded status. The call
    this replaces is named in `P14-F` fact `F6` and is deliberately not spelled
    here: exit criterion E7 greps this file for its absence, and a mention in
    prose would falsify that check while changing nothing about the code -- the
    same trap `engine_binary.py` records for its own criterion. `total` still
    means *"requirements checked"* and still equals the approved requirement
    count,
    because the merge changes statuses and never the item set -- the one-to-one
    invariant `0108` decision 2 rests on is untouched.

    **The merge rule is `0108` decision 2's and is not re-decided here.** Where
    the engine reached a verdict it wins and `producer` is `"engine"`; the
    agent's superseded verdict is preserved in `notes` as a sentence, so nothing
    is silently discarded. Where it reached none, the item is exactly what 2.0.0
    produced, `producer` `"agent"`.

    **`producer` is set explicitly on every item rather than left to its
    default** (`0108` decision 6). The default exists for documents this process
    did not write -- the 2.0.0-era reports already on disk -- and stating it here
    keeps the live producer legible in the diff instead of resting on a model
    default a reader has to go and look up.
    """
    items = tuple(
        _merged_item(
            claim,
            engine_verdicts.get(claim.req_id),
            engine_failures.get(claim.req_id, ""),
        )
        for claim in claims
    )
    return VerificationReport(
        job_id=job_id,
        items=items,
        summary=VerificationSummary(
            total=len(items),
            passed=sum(1 for item in items if item.status == "pass"),
            failed=sum(1 for item in items if item.status == "fail"),
            unknown=sum(1 for item in items if item.status == "unknown"),
            unverifiable=sum(1 for item in items if item.status == "unverifiable"),
        ),
        warnings=warnings,
    )


def _merged_item(
    claim: ResolvedClaim,
    outcome: EngineOutcome | None,
    failure_note: str = "",
) -> VerificationItem:
    """One requirement's item: the agent's, or the engine's over the agent's.

    `failure_note` is non-empty only when this requirement's engine run was
    absorbed under `engine_verdicts`' `EngineOutputError` arm (P15F-03). It is
    appended to the agent's `notes` exactly as `_merged_notes` appends a
    supersession sentence -- an existing wire field, no schema movement -- and
    the item's status, `producer` and everything else stay the 2.0.0 shape
    `0110` decision 3 fixed for this arm.
    """
    evidence = (
        VerificationEvidence(
            file=claim.file,
            span=VerificationSpan(
                start_line=claim.span.start_line,
                start_col=claim.span.start_col,
                end_line=claim.span.end_line,
                end_col=claim.span.end_col,
            ),
            snippet=claim.snippet,
        ),
    )
    if outcome is None:
        existing = claim.notes.strip()
        notes = (
            f"{existing} {failure_note}" if existing and failure_note
            else (failure_note or claim.notes)
        )
        return VerificationItem(
            req_id=claim.req_id,
            status=claim.status,
            evidence=evidence,
            notes=notes,
            producer="agent",
        )
    return VerificationItem(
        req_id=claim.req_id,
        status=_WIRE_STATUS[outcome.verdict],
        evidence=evidence,
        notes=_merged_notes(claim, outcome),
        producer="engine",
        counterexample=_counterexample(outcome),
    )


def _merged_notes(claim: ResolvedClaim, outcome: EngineOutcome) -> str:
    """The agent's notes, plus the sentence that says what superseded them.

    `0108` decision 2: *"the agent's superseded verdict is preserved in
    `notes`, as a sentence"*. That is not in tension with `0107` decision 3's
    refusal to flatten the counterexample into `notes` -- a superseded verdict
    is a sentence a human reads, and the counterexample is a structure a machine
    reads, which is why it rides on its own field.
    """
    if outcome.verdict == "proved":
        supersession = (
            f'The verification agent answered "{claim.status}"; the engine '
            "proved the formal property, and a proof supersedes a reading."
        )
    elif outcome.verdict == "refuted":
        supersession = (
            f'The verification agent answered "{claim.status}"; the engine '
            "refuted the formal property, and the refuting run is carried on "
            "this item."
        )
    else:
        supersession = (
            f'The verification agent answered "{claim.status}"; the engine was '
            "asked the formal property and could not answer it, so this item is "
            f"reported unverifiable. {outcome.reason}"
        )
    existing = claim.notes.strip()
    return f"{existing} {supersession}" if existing else supersession


def _counterexample(outcome: EngineOutcome) -> Counterexample | None:
    """The refuting run as the wire carries it, or `None`.

    The three models this fills in were declared at `0108` decision 6 with no
    producer, *"deliberately, on `0096` decision 7's precedent"*. This is the
    redemption. Every state carries the **whole** valuation (`0109` decision 3);
    the carrying-forward happens in the parser, because that is where the
    engine's deltas are read.
    """
    if outcome.verdict != "refuted":
        return None
    return Counterexample(
        engine=outcome.engine,
        property=outcome.property,
        states=tuple(
            CounterexampleState(
                assignments=tuple(
                    CounterexampleAssignment(symbol=symbol, value=value)
                    for symbol, value in state
                )
            )
            for state in outcome.states
        ),
        loop_start=outcome.loop_start,
    )


#: Where the engine step's per-requirement progress runs, between the agent's
#: verdicts at `0.6` and the store at `0.9`. A job checking twelve requirements
#: against twelve models must not appear hung (`P14-F` D-7).
_ENGINE_PROGRESS_FROM: Final = 0.65
_ENGINE_PROGRESS_TO: Final = 0.88


# --- The two verification settings (`P14-F2`, `0111`) -----------------------
#
# The resolver lives **here, beside its consumer**, and `routes/config.py`
# imports it (`P14-F2` D-2). That is the exact mirror of the shape `0090`
# already built for the provider settings: `resolve_llm_settings()` sits in
# `routes/generate.py` next to the code that uses it, and the config route
# imports it from there to build its view. The edge is one this tree already
# has and it is cycle-free -- this module imports `routes/generate.py`,
# `routes/config.py` imports both, and `routes/generate.py` imports neither.
#
# It does **not** live in `config_store.py`. That module knows about files; it
# does not know about defaults, and pulling `verification/smv.py` into it
# would invert the layering and make every provider-configuration read import
# the translator. The LLM constants are not in the store either, for the same
# reason.
#
# **Two layers, not three** (`0111` decision 2, answered at `P14-F2`'s gate):
# the saved file, then the documented constant, resolved per value. Neither
# number has an environment variable, none is added here, and `sources`
# therefore carries only `saved` and `default` -- declaring `environment` or
# `unset` on the wire would name two states this machine cannot produce.


@dataclass(frozen=True)
class ResolvedVerificationSettings:
    """The two verification values in force, and where each one came from.

    `sources` is keyed by the two field names above it and every value is
    `SOURCE_SAVED` or `SOURCE_DEFAULT`; the two remaining `SOURCE_*` constants
    are unreachable here by construction. `GET /config/verification`
    serialises this, and `engine_verdicts` below reads the values and ignores
    the sources.
    """

    verification_timeout_seconds: int
    scan_time_ms: int
    sources: dict[str, str]


def _resolve_positive_int(saved: int | None, default: int) -> tuple[int, str]:
    """One saved integer over its documented constant, with the winner named.

    A saved value that is absent, non-positive or unusable falls through to
    the constant rather than raising. That is `_coerce_context_length`'s
    recorded precedent (`routes/generate.py`, following `resolve_total_budget`)
    and it is why `VerificationConfigFile` carries no `gt=0`: the constraint
    belongs on the request, where a bad value earns a `422` at the moment it
    is made, and a bad value that somehow reached the file must not take the
    *other*, good, value down with it.
    """
    if saved is not None and saved > 0:
        return saved, SOURCE_SAVED
    return default, SOURCE_DEFAULT


def resolve_verification_settings() -> ResolvedVerificationSettings:
    """The verification settings in force, layer by layer.

    The saved file is read **here and never at import**, for the reason
    `0029` decision 4 and `0032` decision 2 give and `resolve_llm_settings()`
    repeats: `conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import time, so a
    value captured at module scope would resolve against the wrong directory.

    It is also what makes the setting take effect without a restart -- the
    file is read once per job, so a number saved between two checks is in
    force for the second one.
    """
    saved = read_verification_config()

    timeout, timeout_source = _resolve_positive_int(
        saved.verification_timeout_seconds, DEFAULT_ENGINE_TIMEOUT_SECONDS
    )
    scan_time, scan_time_source = _resolve_positive_int(
        saved.scan_time_ms, DEFAULT_SCAN_TIME_MS
    )

    return ResolvedVerificationSettings(
        verification_timeout_seconds=timeout,
        scan_time_ms=scan_time,
        sources={
            "verification_timeout_seconds": timeout_source,
            "scan_time_ms": scan_time_source,
        },
    )


def engine_sources(result: ApplyResult, *, project: str) -> dict[str, Path]:
    """Stored path -> the file to read for it, for every container in `project`.

    The **produced** workspace container for everything the answer touched, and
    the project's own file for everything else. That is what makes the model a
    model of the code the product would really have written, in the context of
    the project it belongs to: without the rest of the project the call tree has
    no callees to inline and every global resolves to nothing, so a property
    about a real POU would be answered against an over-approximation of almost
    all of it.

    Nothing new is enumerated. `index_project_containers` is `apply.py`'s own
    public enumeration, built from the persisted line maps, and
    `apply_generated_code` has already called it through `resolve_edits` by the
    time this runs -- so its capped-enumeration refusal has already been made.

    A stored path the guard refuses is **skipped, not raised on**. Skipping is
    what the guard is for: the container contributes no unit and the job that
    2.0.0 completed still completes. The refusal is not silent about anything
    the caller asked for -- the containers the *answer* touched came through the
    apply gate, which raises.
    """
    root = resolve_projects_root()
    sources: dict[str, Path] = {}
    for holders in index_project_containers(get_graph_store(), project).values():
        for file in holders:
            if file in sources:
                continue
            try:
                sources[file] = resolve_readable_source(file, root)
            except ProjectPathRejectedError:
                continue
    for container in result.containers:
        sources[container.file] = container.written_to
    return sources


async def engine_verdicts(
    ctx: JobContext,
    *,
    claims: tuple[ResolvedClaim, ...],
    requirements: tuple[Requirement, ...],
    applied: ApplyResult,
    project: str,
    absorbed: dict[str, str] | None = None,
) -> dict[str, EngineOutcome]:
    """Run the engine once per posed property, and report as it goes.

    `absorbed` is an opt-in second channel (P15F-03): a caller that passes a
    dict receives, keyed by requirement id, a sentence for the item's existing
    `notes` field for each run absorbed under the `EngineOutputError` arm
    below. A keyword with a default rather than a second return value so that
    `repair/coordinator.py`'s call -- which returns this function's result
    as-is and predates the channel -- keeps its shape untouched; the log line
    below fires for every caller either way. A requirement appears in the
    verdicts or in `absorbed`, never both.

    **The engine's absence is a reported path and never a failed job** (`0109`
    decision 8), and it is the dev-checkout default rather than an edge case:
    `run_property` raises `EngineUnavailable`, the loop stops, and every item
    stays exactly what 2.0.0 produced. **Whether an engine exists is asked in
    exactly one place** -- inside `run_property` -- so this function has no
    second opinion about it to keep in step.

    **One run per requirement** (`P14-F` D-3). Each run is bounded by the
    timeout and the job is not separately bounded -- a second, differently
    calibrated bound on the same hazard is what `P14-E` refused for the
    translator, and the reasoning transfers unchanged.

    **Both numbers are now the user's** (`P14-F2`, `0111`). The bound and the
    assumed scan period come from `resolve_verification_settings()` -- the
    saved file if there is one, else the constants `P14-D` and `P14-E`
    measured. What changed is who chooses them, not what they are: with
    nothing saved this function calls exactly what it called before, argument
    for argument.

    Two failures are absorbed rather than failing the job, and each is `0109`
    decision 6b's *"nothing could be asked"* arm rather than a finding about
    the code:

    - `EngineUnavailable` -- no engine, or one that stopped resolving mid-job.
      The loop stops and what it has is kept.
    - `EngineOutputError` -- the engine answered in a form the parser cannot
      read, or answered a verdict beside an abnormal exit. `0109` decision 6b
      does not list this case, and the conservative reading is the only honest
      one: an answer that could not be read is an answer that was never
      received, so the item's status is what 2.0.0 produced. It is emphatically
      **not** degraded into `unverifiable`, which `0096` decision 7 reserved
      for a statement about the language, nor into `unknown`, which belongs to
      the agent. **The absorb is no longer silent** (P15F-03, taking `0110`
      decision 3's own invitation -- *"a later block that makes the fallback
      observable is welcome to"*): the diagnostic transcript the exception
      exists to carry (`.output`) is logged verbatim, and the item's existing
      `notes` field gains a sentence saying the prover errored -- the field is
      already on the wire, so nothing moves in the schema, and the verdict
      rule itself stays `0108` decision 2's.

    The model building below is reached only when some requirement carries a
    formal property. All 32 fixture requirements carry none, so the common path
    costs one dictionary comprehension.
    """
    posed = {
        requirement.id: requirement.formal_property
        for requirement in requirements
        if requirement.formal_property
    }
    if not posed:
        return {}

    # Read once per job, and only on the path that actually runs the engine.
    # Per job rather than at import is what lets a number saved from the page
    # take effect on the next check with no restart (`P14-F2` E5); after the
    # `posed` guard is what keeps the common case -- no formal property
    # anywhere -- at the one dictionary comprehension above.
    settings = resolve_verification_settings()

    await ctx.checkpoint()
    await ctx.report_progress(
        _ENGINE_PROGRESS_FROM, "Building a model for each formal property"
    )
    models = await run_in_threadpool(
        models_for_claims, claims, requirements, containers=engine_sources(
            applied, project=project
        ),
        scan_time_ms=settings.scan_time_ms,
    )

    verdicts: dict[str, EngineOutcome] = {}
    failures = absorbed if absorbed is not None else {}
    span = _ENGINE_PROGRESS_TO - _ENGINE_PROGRESS_FROM
    for index, req_id in enumerate(sorted(models), start=1):
        model = models[req_id]
        await ctx.checkpoint()
        await ctx.report_progress(
            _ENGINE_PROGRESS_FROM + span * index / len(models),
            f"Checking {req_id} against the {model.pou} model",
        )
        try:
            verdicts[req_id] = await run_property(
                model,
                posed[req_id],
                timeout_seconds=settings.verification_timeout_seconds,
            )
        except EngineUnavailable:
            break
        except EngineOutputError as exc:
            # The transcript is recorded, never described: the exception
            # carries the engine's output verbatim precisely so this arm can
            # write it down instead of summarising it (engine.py's own
            # docstring for `.output`).
            logger.warning(
                "the engine's run for %s against the %s model failed "
                "structurally and reached no verdict (%s); its output "
                "follows verbatim:\n%s",
                req_id,
                model.pou,
                exc,
                exc.output,
            )
            failures[req_id] = (
                "A formal property was posed for this requirement, but the "
                "engine's run failed structurally and reached no verdict, so "
                "the reading above is the verification agent's own. The "
                "engine's output is recorded in the backend log."
            )
            continue
    return verdicts


def _load_approved_or_fail() -> tuple[Requirement, ...]:
    """The approved requirement set, or a `VerifyFailure` naming which refusal."""
    try:
        return load_approved()
    except RequirementsNotFoundError as exc:
        raise VerifyFailure(ERR_VERIFY_REQUIREMENTS_NOT_FOUND, str(exc)) from exc
    except RequirementsNotApprovedError as exc:
        raise VerifyFailure(ERR_VERIFY_REQUIREMENTS_NOT_APPROVED, str(exc)) from exc
    except RequirementsDocumentError as exc:
        raise VerifyFailure(ERR_VERIFY_REQUIREMENTS_UNREADABLE, str(exc)) from exc


async def verify_task(ctx: JobContext, payload: VerifyRequest) -> str | None:
    """Read the stored answer, ask the verifier, store the report.

    The returned string becomes the row's `result_ref`, and
    `GET /verify/{job_id}/result` is what resolves it -- which is the whole of
    what makes the declared `200` reachable (`0087` decision 3).

    Follows `generate.generate_task` step for step, and `routes/generate.py`'s
    diff endpoint for the apply half (fact **F6**). A job may be re-run after a
    crash-recovery lease reclaim, and for this task that means a **duplicate
    model call** -- on a metered endpoint, real money. `0032` decision 4
    records that for generation and leaves the reclaim in place; the same
    applies here and for the same reason.
    """
    await ctx.report_progress(0.05, "Resolving the configured model")
    try:
        provider = resolve_provider()
    except ProviderNotConfiguredError as exc:
        raise VerifyFailure(ERR_VERIFY_NOT_CONFIGURED, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Reading the generated answer")

    # The three job-lookup refusals are `read_generated_code`'s, reused by
    # calling it. It raises `APIException`, which inside a task would reach
    # the executor's blanket handler and become `ERR_JOB_FAILED`; re-raising
    # as a `VerifyFailure` **carrying its code unchanged** is what keeps the
    # codes the same while letting the row be read by them (`DEF-31`).
    try:
        answer = await read_generated_code(payload.generation_job_id)
    except APIException as exc:
        raise VerifyFailure(exc.code, exc.message) from exc

    request_payload = await job_store.get_request_payload_async(
        payload.generation_job_id
    )
    project = request_payload.get("project") if request_payload else None
    if not isinstance(project, str) or not project:
        raise VerifyFailure(
            ERR_VERIFY_NO_PROJECT,
            f"Generation job {payload.generation_job_id} named no project, so "
            "there is no scope in which to work out which files its changes "
            "belong to. Run the generation again naming a project.",
        )

    await ctx.checkpoint()
    await ctx.report_progress(0.3, "Reading the approved requirements")
    requirements = _load_approved_or_fail()

    await ctx.checkpoint()
    await ctx.report_progress(0.45, "Producing the code to be checked")
    try:
        applied = await run_in_threadpool(
            produced_application, answer, project=project
        )
        containers = container_texts(applied)
    except ProjectPathRejectedError as exc:
        # `0030` decision 1's message discipline: the refusal never reveals
        # whether an out-of-root path exists.
        raise VerifyFailure(ERR_VERIFY_PATH_REJECTED, str(exc)) from exc
    except (ApplyError, SerializerError) as exc:
        raise VerifyFailure(ERR_VERIFY_NOT_PRODUCIBLE, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.6, "Checking the code against each requirement")
    try:
        outcome = await verify_generated_code(
            provider,
            request=_request_text(request_payload),
            requirements=requirements,
            containers=containers,
        )
    except ProviderNotConfiguredError as exc:
        raise VerifyFailure(ERR_VERIFY_NOT_CONFIGURED, str(exc)) from exc
    except ProviderError as exc:
        raise VerifyFailure(ERR_VERIFY_PROVIDER_UNAVAILABLE, str(exc)) from exc
    except StructuredOutputError as exc:
        raise VerifyFailure(ERR_VERIFY_INVALID_REPORT, str(exc)) from exc
    except SpanMismatchError as exc:
        raise VerifyFailure(ERR_VERIFY_SPAN_MISMATCH, str(exc)) from exc

    absorbed: dict[str, str] = {}
    engine = await engine_verdicts(
        ctx,
        claims=outcome.claims,
        requirements=requirements,
        applied=applied,
        project=project,
        absorbed=absorbed,
    )

    await ctx.report_progress(0.9, "Storing the verification report")
    # Passing the outcome's warnings through is `0127` decision 6's seam:
    # this call is where P15F-01 measured the injection-report channel
    # severed. The keyword is spelled only in the code below, deliberately --
    # prose that repeats a code literal is what this block's own pin-mutation
    # harness mutated instead of the code, the first time it ran.
    report = build_report(
        ctx.job_id, outcome.claims, engine, absorbed, warnings=outcome.warnings
    )
    return await run_in_threadpool(
        write_report, ctx.job_id, report.model_dump_json(exclude_none=True)
    )


def _request_text(request_payload: dict[str, object] | None) -> str:
    """The engineer's original request, from the generation job's stored body.

    `GenerateRequest.prompt` is required and non-empty, so a stored payload
    always carries one. The fallback exists for a row written before this
    field was stored at all and says what it is rather than inventing prose:
    the verifier is told there was no recorded request rather than being given
    an empty string, which reads as "the engineer asked for nothing".
    """
    prompt = request_payload.get("prompt") if request_payload else None
    if isinstance(prompt, str) and prompt.strip():
        return prompt
    return (
        "No original request text was recorded for this generation job. Judge "
        "the requirements against the code alone."
    )


@router.post("/verify", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED)
async def verify_code(request: VerifyRequest) -> JobModel:
    """Trigger a verification job."""
    # Through the executor, exactly as `POST /generate` does. `submit` calls
    # `JobStore.create_job_async` itself and passes `task_name` positionally as
    # `job_type`, so the row still carries `type="verify"` and the frozen
    # `202`/`Job` envelope is emitted byte-identically before and after. What
    # changes is that a `task_name` is now written -- which is what **stores**
    # the validated body and enrols the row in the queue surface, crash
    # recovery included. `0087` decision 2 predicted this sequence exactly:
    # *"the stored payload appears then."*
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(VERIFY_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get(
    "/verify/{job_id}/result",
    response_model=VerificationReport,
    # So an absent `snippet` is omitted rather than serialised as `null`,
    # which `VerificationReport.schema.json` would refuse. It has no effect
    # until `P13-F` makes a `200` reachable; it is set here so the first
    # report ever returned validates against the schema this block declared.
    response_model_exclude_none=True,
)
async def read_verification_report(job_id: str) -> VerificationReport:
    """The report a succeeded verification job produced.

    `404` covers four distinguishable situations -- no such verification job,
    the job has produced no report yet, the row names a report that is no
    longer on disk, and a stored report this backend cannot read back --
    separated by error code, not by status code (`0032` decision 1). That is
    `GET /generate/{job_id}/result`'s own shape; the fourth arm arrived at
    `P15R-G` on the repair trace's precedent.

    **`P13-F` makes the `200` reachable** (`0087` decision 3). The two
    refusals that were already here do **not** move: the first is unchanged,
    and the second is now what it always said it was -- true while the job is
    still queued or running, and no longer true of every verification job
    there can be.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != VERIFY_TASK_NAME:
        raise APIException(
            code=ERR_VERIFY_JOB_NOT_FOUND,
            message=f"No verification job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    if not job.result_ref:
        raise APIException(
            code=ERR_VERIFY_REPORT_NOT_READY,
            message=(
                f"Verification job {job_id} is {job.state} and has produced no "
                "report. Poll /jobs/{job_id} until it succeeds."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    if not report_path(job_id).is_file():
        raise APIException(
            code=ERR_VERIFY_RESULT_MISSING,
            message=(
                f"Verification job {job_id} names a report that is no longer "
                "stored. Run the verification again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        stored = await run_in_threadpool(read_report, job_id)
    except ValueError as exc:
        # `json.JSONDecodeError` is a `ValueError`, and `read_report` raises a
        # plain one for a file that parses to something other than an object.
        # Both are the same thing to a reader: bytes are stored at this row's
        # address and this backend cannot read them (P15F-15, on
        # `ERR_REPAIR_TRACE_UNREADABLE`'s precedent).
        raise APIException(
            code=ERR_VERIFY_REPORT_UNREADABLE,
            message=(
                f"The report stored for verification job {job_id} is not "
                f"readable: {exc}. Run the verification again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    try:
        return VerificationReport.model_validate(stored)
    except ValidationError as exc:
        # A JSON object that is not a report -- the other half of the
        # repair-trace precedent (`routes/generate.py`'s `ValidationError`
        # arm), applied with it: same refusal, same reason, `500` stays the
        # code for a failure the product did not see coming.
        raise APIException(
            code=ERR_VERIFY_REPORT_UNREADABLE,
            message=(
                f"The report stored for verification job {job_id} is not a "
                f"report this backend can read: {exc.error_count()} field(s) "
                "did not validate. Run the verification again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
