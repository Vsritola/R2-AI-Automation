"""SITL routes: typed bodies, a connection pre-flight, an honest refusal on
both write paths, and a served result address (`0130`; the 4.0.0 envelope
record `0131`; the interlock `0132`; the client and pre-flight `0136`).

Until `P16-A` both routes took `payload: dict` and discarded it. `/sitl/deploy`
answered a hardcoded success that was never in the contract, and `/sitl/run`
wrote a job row no worker could ever lease: it called
`JobStore.create_job_async` directly instead of entering the queue through
`JobExecutor.submit`, so the row carried `task_name` NULL and `lease_next`
never saw it -- `0007`'s exact shape, the one the task registry exists to
prevent (`DEF-63`, `0130` decision 4). Since `P16-F` (`0138`) the deploy
route HAS an executor behind it, and since `P16-G` (`0144`) so does the run:
both submit through the registry like every other job-returning route, so a
row either of them writes carries a `task_name` a worker can lease.

**The interlock is in front of every route that reaches a target** (`P16-B`,
`0132`). Each validates its typed body and then calls
`require_simulation_target`, the Production Safety Interlock's one
default-deny check (`backend/app/sitl/interlock.py`), which refuses an empty
allowlist with the code `P16-A` hardcoded here and refuses an unregistered
id with a second code. So no commit in this repository has ever held a
controller-write path answering anything but a refusal without a guard in
front of it (`0130` decision 3).

**The pre-flight is on the write path, since `P16-D`** (`0136` decision 4).
A registered id comes back as a capability; the route runs the connection
pre-flight against it in the thread pool and then refuses in a fixed order,
one code per situation (`0032` decision 1), so the wiring of the transport is
observable from outside: a reachable target and an unreachable one answer
differently. `POST /sitl/preflight` runs the same pre-flight and answers its
report at `200` whatever the outcome, so an engineer can test a connection
before asking for a deploy or a run.

**Both write paths now replace the last refusal with their action, and they
refuse differently.** `P16-D` refused three ways and left each of the two
blocks after it to take the last one away under its own record, exactly as
`P16-D` took away `P16-B`'s. `P16-F` did so first: the deploy runs guard ->
project check -> pre-flight -> submit, and refuses only an UNREACHABLE
target, because a runtime that is stopped or not yet activated is exactly
what the job it submits exists to wait for (`0138` decision 4). `P16-G`
(`0144`) has now done the other: the run runs guard -> pre-flight -> submit
and keeps TWO refusals, because a run drives a program that has to be
executing. Everything a run refuses for a reason the pre-flight cannot see --
the approval gate, the requirements digest, the deploy inventory, the value
checks -- is refused inside the job, in front of the first controller write
(`0144` decision 8 row 4). Nothing here ever adds a route to a PLC; the
report names the one to add.

**`GET /sitl/deploy/{job_id}/result` serves the deploy record** from the end
of staging onward and not only at `succeeded`, so a page can guide the
engineer through the checklist while the job is still watching (`0138`
decision 6, amending `0130` decision 5 by addition). Three `404`s, separated
by code as everything here is.

**`GET /sitl/{job_id}/result` serves a run's results** from `P16-G` onward
(`0144` decision 5), and draws the same three `404`s for the same reasons.
Until this block it answered *no results yet* to every SITL run job there
could be, which was true rather than a stub, because nothing wrote a
`result_ref` onto a `sitl_run` row.

**The three test-case routes call no guard, and that is correct rather
than an omission** (`P16-E`, `0142`). `POST /sitl/cases/generate` submits a
drafting job, `GET /sitl/cases` serves what it stored and `POST /sitl/cases`
stores what a person reviewed. None of the three names a target, opens a
connection or reaches the network at all -- drafting is text work over the
graph store and one fixed-key file -- so there is no capability for
require_simulation_target to return and nothing for it to protect. The
interlock's call-site count in this module is unchanged at three, and
`test_sitl_interlock.py` is what holds it there.
"""

from typing import Any, Literal, Protocol

from fastapi import APIRouter, status
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)
from starlette.concurrency import run_in_threadpool

from backend.app.apply import UnknownProjectError, check_project_is_indexed
from backend.app.context.budget import SectionName
from backend.app.context.sources import (
    DEFAULT_STRATEGY,
    NEIGHBOUR_DEPTH,
    STALE_NOTE_PREFIX,
    SelectionStrategy,
    build_prompt_payload,
)
from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.graph.models import NodeKind
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import MAX_QUERY_LIMIT, GraphQuery, GraphStore, SubgraphRequest
from backend.app.jobs import JobModel, job_store
from backend.app.llm.provider import ProviderError, ProviderNotConfiguredError
from backend.app.llm.structured import StructuredOutputError
from backend.app.requirements.formalize import code_shown
from backend.app.requirements.models import ApprovalState
from backend.app.requirements.review import (
    RequirementsDocumentError,
    RequirementsNotApprovedError,
    RequirementsNotFoundError,
    load_approved,
)
from backend.app.routes.generate import resolve_provider
from backend.app.sitl import case_store
from backend.app.sitl.ams import ADSSTATE_RUN
from backend.app.sitl.cases import (
    SITL_CASES_SOURCE_PREFIX,
    SitlCaseSet,
    build_cases_prompt,
    generate_cases,
    render_sitl_cases_prompt,
    repeated_case_ids,
    requirements_digest,
    selected_code_ids,
    stale_notes,
)

# The four case models moved to `backend/app/sitl/cases.py` at `P16-E`
# (`0142` decision 5), where the drafter that produces them lives, and are
# re-exported here under their own names in the `sitl_deploy_task` form
# below: `SitlRunRequest` still carries them, and every importer of this
# module -- three of them forbidden test modules -- resolves unchanged.
from backend.app.sitl.cases import SitlExpectation as SitlExpectation
from backend.app.sitl.cases import SitlSetupWrite as SitlSetupWrite
from backend.app.sitl.cases import SitlStimulusStep as SitlStimulusStep
from backend.app.sitl.cases import SitlTestCase as SitlTestCase
from backend.app.sitl.deploy import SITL_DEPLOY_TASK_NAME, SitlDeployResult

# Re-exported under its own name so `backend/app/main.py` registers the task
# by importing ONE module, as it does for every other route module's task.
from backend.app.sitl.deploy import sitl_deploy_task as sitl_deploy_task
from backend.app.sitl.interlock import AllowlistedTarget, require_simulation_target
from backend.app.sitl.preflight import SitlPreflightReport, SitlPreflightRequest, run_preflight
from backend.app.sitl.run import ERR_SITL_RESULT_UNREADABLE

# The three run-result models moved to `backend/app/sitl/run.py` at `P16-G`
# (`0144`), where the executor that produces them lives, and are re-exported
# here under their own names in the `sitl_deploy_task` form below:
# `test_envelope_freeze.py` imports all three from this module and keeps
# resolving, which is the proof the move is invisible.
from backend.app.sitl.run import SitlObservation as SitlObservation
from backend.app.sitl.run import SitlResult as SitlResult
from backend.app.sitl.run import SitlRunResult as SitlRunResult

# Re-exported under its own name so `backend/app/main.py` registers the task
# by importing ONE module, as it does for every other route module's task.
from backend.app.sitl.run import sitl_run_task as sitl_run_task
from backend.app.sitl.replay import (
    ERR_REPLAY_BUDGET_TOO_SMALL,
    ERR_REPLAY_NOT_CONFIGURED,
    ERR_REPLAY_NO_MAPPING,
    ERR_REPLAY_PROVIDER_UNAVAILABLE,
    ERR_REPLAY_STALE_INDEX,
    REPLAY_SOURCE_PREFIX,
    ReplayMapping,
    SitlReplayFailure,
    SitlReplayResult,
    build_case,
    build_mapping_prompt,
    check_mappings,
    identifiers_for,
    match_columns,
    propose_mappings,
    qualify_mappings,
    read_log,
    render_telemetry_replay_prompt,
    resolve_replay_log,
    stale_notes_from,
    summarise_column,
)
from backend.app.sitl.replay_store import ReplayUnreadable, read_replay, write_replay
from backend.app.sitl.run_store import RunUnreadable, read_run
from backend.app.sitl.staging import ManifestUnreadable, inventory_from_project, read_manifest

router = APIRouter(tags=["sitl"])

#: The job type a SITL run row carries, and the name `main.py` registers the
#: run task under. **Real from `P16-G` onward**: until then nothing registered
#: a task under it and `POST /sitl/run` deliberately created no row, which is
#: why `DEF-63`'s shape -- a row no worker can lease -- could not come back.
#: The route now submits through the registry like every other job-returning
#: route, so the row carries this name in `task_name` and in `type`.
SITL_RUN_TASK_NAME = "sitl_run"

#: The job `type` the test-case drafting route writes, and the **eighth**
#: task registered in `main.py` (`P16-E`, `0142` decision 6).
#: `JobExecutor.submit` passes it positionally as `job_type`, so this
#: string is what reaches `JobModel.type` and what the page sees. Named
#: for the operation, so a page reading `JobModel.type` can tell it from
#: the deploy job beside it.
SITL_CASES_TASK_NAME = "sitl_cases_generate"

# Refusals separated by CODE rather than by status (`0032` decision 1);
# `ErrorEnvelope.code` carries no enum (`0030` decision 6), so a new value
# breaks no frozen contract and a removed one breaks none either. Each owes a
# sentence in `backend/app/ui/app.js`'s `ERROR_HELP` table (`0042` decisions
# 2 and 3); the census there moved 61 -> 64 at `P16-A` (`0130` decision 3),
# 64 -> 66 at `P16-B` (`0132` decision 5) and 66 -> 68 at `P16-D` (`0136`
# decision 4).
#
# The two refusals the GUARD raises -- `ERR_SITL_NO_TARGET_REGISTERED`, which
# this module hardcoded at `P16-A`, and `ERR_SITL_TARGET_NOT_REGISTERED` --
# are defined where they are raised, in `backend/app/sitl/interlock.py`. The
# constant moved there with its refusal (`0132` decision 5).
#
# The three below are the ROUTE's, and the three ways both write routes
# refuse AFTER the guard, in this order (`0136` decision 4). They replaced the
# single "no transport" refusal `P16-B` coined, which was short-lived by
# design and left with the client's arrival; its removal was not a contract
# change, because `code` carries no enum.
#
# The pre-flight could not reach the target: a closed port, a silent
# listener, a router with no route to the Net ID, no device at the port. The
# report is the `detail`.
ERR_SITL_TARGET_UNREACHABLE = "ERR_SITL_TARGET_UNREACHABLE"
# The target answered and its runtime is not in RUN. The report is the `detail`.
ERR_SITL_TARGET_NOT_RUNNING = "ERR_SITL_TARGET_NOT_RUNNING"
# A third refusal stood here until `P16-G` (`0144` decision 8 row 1), and its
# name is deliberately not written out: an evidence check greps this tree for
# the retired token and a confession quote would re-plant it.
# It said the target was fine and this version had nothing to hand it to; the
# run executor is what it was waiting for, so the constant, its arm and its
# sentence all left together. Removing a code breaks no frozen contract --
# `ErrorEnvelope.code` carries no enum (`0030` decision 6) -- and `P16-D`
# retired `P16-B`'s "no transport" refusal the same way.
# The deploy route's own refusal, checked after the guard and BEFORE the
# pre-flight so a deploy that cannot work never touches the network: the
# project it names has no indexed container, so there is nothing to stage
# (`0138` decision 4).
ERR_SITL_PROJECT_NOT_INDEXED = "ERR_SITL_PROJECT_NOT_INDEXED"
# The two the RUN result address draws itself. They mirror
# `ERR_VERIFY_JOB_NOT_FOUND` and `ERR_VERIFY_REPORT_NOT_READY` rather than
# reusing them, for `0087` decision 3's reason: same shape, different job
# type, and a client switching on the code should be able to tell which
# surface answered. The third that address draws,
# `ERR_SITL_RESULT_UNREADABLE`, is defined in `backend/app/sitl/run.py` beside
# the writer that can produce the situation and imported above.
ERR_SITL_JOB_NOT_FOUND = "ERR_SITL_JOB_NOT_FOUND"
ERR_SITL_RESULT_NOT_READY = "ERR_SITL_RESULT_NOT_READY"
# The three the DEPLOY result address draws, kept apart from the two above by
# that same reasoning a second time, plus one situation the run address does
# not have: a record that is on disk and cannot be read, which is worth
# telling apart from one that is not there yet (`0138` decision 6).
ERR_SITL_DEPLOY_JOB_NOT_FOUND = "ERR_SITL_DEPLOY_JOB_NOT_FOUND"
ERR_SITL_DEPLOY_RESULT_NOT_READY = "ERR_SITL_DEPLOY_RESULT_NOT_READY"
ERR_SITL_DEPLOY_RESULT_UNREADABLE = "ERR_SITL_DEPLOY_RESULT_UNREADABLE"

# --- What the test-case drafter can fail with (`P16-E`, `0142`) ------------
#
# **Named for the surface, not the situation** (`0035` decision 5, `0113`
# decision 7): several below describe a situation `/requirements/formalize`
# can also be in, and a client switching on a code must be able to tell which
# operation answered. Mapped **here** rather than left to the executor's
# blanket `ERR_JOB_FAILED`, which was `DEF-31`.
#
# Each owes a user-facing sentence in `backend/app/ui/app.js`, and
# `test_ui_generate.py`'s census moves by exactly this many -- 74 -> 84,
# amended and never weakened.

# The two `GET /sitl/cases` draws, separated by code and not by status so a
# page can tell "nothing has been drafted yet" -- an ordinary opening state --
# from "the file on disk is not a test-case set", which needs a person.
ERR_SITL_CASES_NOT_FOUND = "ERR_SITL_CASES_NOT_FOUND"
ERR_SITL_CASES_UNREADABLE = "ERR_SITL_CASES_UNREADABLE"
# An **approved** set is stored and the request did not say `replace`.
# `0101` decision 5's guard, reused shape and reused reasoning: raised before
# the provider is resolved and before any call is spent, because an accidental
# re-draft costs a model call AND destroys a set a person had read and
# accepted.
ERR_SITL_CASES_APPROVED_EXISTS = "ERR_SITL_CASES_APPROVED_EXISTS"
# There is nothing to draft from. No requirement set, or one that cannot be
# read, or one nobody approved, or an approved one holding no requirements.
# All four are one refusal because all four mean the same thing to the person
# who pressed the button, and all four are decided **before the provider is
# resolved** so none of them costs a call.
ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS = "ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS"
# `0142` decision 2, and the answer `0140` decision 5 handed to this gate: a
# selected file changed after it was indexed, so the tool cannot vouch for the
# code it would show the model. **Refused before any model call**, and the
# message is the boundary's own note, which names the file and the remedy.
# The preview's answer -- proceed without the file -- stands everywhere else;
# it is not the answer for the component whose output drives simulator writes.
ERR_SITL_CASES_STALE_INDEX = "ERR_SITL_CASES_STALE_INDEX"
# `0142` decision 9, on `0125` decision 1's standing rule: **the declaration
# is delivered or nothing is sent.** The budget could not fit a FIXED section,
# and `agent_instructions` IS the untrusted-content declaration (`0031`
# decision 5), so sending anyway would put the project's untrusted text in
# front of the model with nothing telling the model it is data.
ERR_SITL_CASES_BUDGET_TOO_SMALL = "ERR_SITL_CASES_BUDGET_TOO_SMALL"
# No unit of the selection reached the prompt. A drafter with no code on
# screen can only invent signal names, and every one of them would then be
# refused by the shape check -- so the refusal is made here, before the call.
ERR_SITL_CASES_NO_CODE = "ERR_SITL_CASES_NO_CODE"
# No provider is configured. Distinct from the ones `/generate`, `/verify` and
# `/requirements` emit for the same situation, on `0035` decision 5's
# reasoning: same shape, different surface.
ERR_SITL_CASES_NOT_CONFIGURED = "ERR_SITL_CASES_NOT_CONFIGURED"
# The endpoint failed. Kept apart from the one below for the reason
# `generate_structured` gives: a provider that is down is a different failure
# from a model that answers badly, and collapsing them sends the engineer
# looking in the wrong place.
ERR_SITL_CASES_PROVIDER_UNAVAILABLE = "ERR_SITL_CASES_PROVIDER_UNAVAILABLE"
# The model did not return usable cases inside the retry budget
# (`STRUCTURED_MAX_ATTEMPTS`). Nothing is stored and the previous set, if any,
# is untouched -- `write_draft` is never reached.
ERR_SITL_CASES_INVALID_DRAFT = "ERR_SITL_CASES_INVALID_DRAFT"
# `0165` decision 3 (`P16R-D`, closing `DEF-67`): `POST /sitl/cases` refuses a
# set whose case ids are not all distinct. Two cases sharing an id reach a run,
# and the run keeps ONE timeline for their two results -- so the set is refused
# rather than stored. Checked FIRST in the operation, in front of the job-store
# read below: the rule is `cases.repeated_case_ids` and it opens nothing, so a
# malformed body costs no query. Answered at `422`, the only status this
# operation declares that fits; an explicit exception rather than a
# `SitlCaseSet` validator, because a validator failure surfaces as
# `RequestValidationError` and `main.py` answers it with
# `ERR_REQUEST_VALIDATION` -- not *its own code*, which `0161` decision 20
# requires. `P16R-E` declares this code in the document.
ERR_SITL_CASES_DUPLICATE_ID = "ERR_SITL_CASES_DUPLICATE_ID"
# `0161` decision 9 (`P16R-A`): `POST /sitl/cases` refuses to REPLACE the
# stored set while a `sitl_run` row is queued or running. A run reads the
# approved set at lease time and compares the posted batch against it, so a
# replacement landing while a run waits or runs could change what that run
# executes, or refuse it for cases a person had approved a moment earlier.
# Answered at `422`, the only status that operation declares; `P16R-E` opens
# the document and declares this code there. Reached through ONE read-only
# query on `JobStore`, `active_job_ids`, the method that row's record carries.
# The message names every run holding the set, so the engineer can wait for
# them or cancel them.
ERR_SITL_CASES_RUN_IN_PROGRESS = "ERR_SITL_CASES_RUN_IN_PROGRESS"


class JobSubmitter(Protocol):
    """The one method of `JobExecutor` this module needs to touch."""

    async def submit(self, task_name: str, payload: BaseModel) -> str:
        ...


# Bound by backend.app.main at import, mirroring routes/verify.py.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


# NOTE: every class docstring below is wire-visible -- it is copied into a
# schema regenerated from the model -- so each describes the contract and not
# the reasoning. The reasoning sits in `#` comments above the class.

# Generated INTO `contracts/schemas/SitlDeployRequest.schema.json` -- the
# twelfth pair in `test_request_schemas_still_match_the_models_they_were_
# generated_from`'s tuple. Flat, which is what lets it be generated. `0130`
# decision 1 fixes `target_id` as a bare string that NAMES an allowlist entry
# `P16-B` defines, not an address: an address that was never approved cannot
# then be expressed in a request at all, so the default-deny check has nothing
# to fall through, and the whole address grammar -- `0128` decision 1's
# transport discriminator with it -- stays inside `P16-B`.
class SitlDeployRequest(BaseModel):
    """The body of `POST /sitl/deploy`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The ingested project whose code is staged for deployment.
    project: str = Field(min_length=1)
    #: Names a registered simulation target: an `AdsTarget.id` on the
    #: allowlist at `/config/sitl` (`0132` decision 2).
    target_id: str = Field(min_length=1)


# HAND-WRITTEN on disk, not generated: the schema `$ref`s
# `SitlTestCase.schema.json` as a sibling FILE so that the parked schema
# becomes consumed, and `model_json_schema()` inlines the definition under
# `$defs` instead (`0101` decision 3, `0130` decision 2). So this model does
# NOT join the generated-pair tuple; `test_envelope_freeze.py` holds it to the
# file by a populated round trip, the pattern `RequirementSet` uses.
#
# **`cases` stay inline, and `P16-G` is what makes that safe** (`0144`
# decision 2). The reasoning written here until then was *nothing stores a
# `SitlTestCase`, so a `case_ids` field would be one the machine cannot act
# on* -- true when it was written and falsified by `P16-E` the next day, which
# gave the product a draft-and-approve store. What closes the gap is
# COMPARISON rather than a second addressing scheme: the executor refuses the
# whole run unless every case here is one a person approved, so the body does
# not move and the approval gate is still what a controller write passes
# through. A `case_ids` alternative added later is an addition to the body,
# not a change to it.
class SitlRunRequest(BaseModel):
    """The body of `POST /sitl/run`: one run over a batch of one or more cases."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Names a registered simulation target, exactly as on the deploy body.
    target_id: str = Field(min_length=1)
    #: The cases this run executes, carried inline. At least one.
    cases: tuple[SitlTestCase, ...] = Field(min_length=1)
    #: Names a verified deploy this run's cases were written against. Omitted,
    #: the newest verified deploy for this target is used.
    deploy_job_id: str | None = None

    def model_dump(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """Dump the way this body VALIDATES: an absent optional is omitted.

        **A request body must survive the queue's own round trip**, and before
        `P16-G` no `SitlRunRequest` was ever submitted, so nothing met this.
        `JobExecutor.submit` does `payload.model_dump(mode="json")` and then
        `payload_model.model_validate(...)` on the result, and does it again
        from the stored row at lease time. A plain dump writes `"cycles": null`
        for every optional field nobody set, and `SitlStimulusStep`'s
        `_no_explicit_null` -- `P16-E`'s guard, which exists because the parked
        `SitlTestCase.schema.json` types those fields with no null -- refuses
        exactly that on the way back in. The first submission hit it
        immediately.

        Fixed HERE rather than in three other places, each of which was tried
        or considered and costs more:

        - `backend/app/executor.py` is not this block's to edit, and the round
          trip is deliberate: it is what refuses an unrunnable job before a row
          is written.
        - Relaxing `_no_explicit_null` would weaken a guard the frozen schema
          requires, which the never-weaken-a-gate rule forbids outright.
        - A `model_serializer` on `SitlStimulusStep` and `SitlExpectation` was
          written first and **reverted**: pydantic derives a model's
          SERIALIZATION schema from the serializer's return annotation, so it
          collapsed both models to a bare `{"type": "object"}` in that mode --
          losing every property and `additionalProperties: false` from the
          schema FastAPI derives for `GET /sitl/cases`. The read-only review of
          this block found it; `contracts/openapi.json` is hand-written, so
          nothing else would have.

        `exclude_unset` is exact in both directions and **cannot drop a
        required field**, because a required field is by construction always in
        `model_fields_set`. What it drops is exactly the optional-with-a-default
        fields nobody set, which is exactly what the schema says to omit -- and
        a `value` that was explicitly sent as `null` IS set, so it survives,
        which matters because the file types `value` and `expected_value` `{}`
        and both are required. That is `case_store.stored_form`'s reasoning,
        one module over, applied to the body instead of the file.

        An explicit `exclude_unset=` from a caller still wins.
        """
        kwargs.setdefault("exclude_unset", True)
        return super().model_dump(*args, **kwargs)


# Generated INTO `contracts/schemas/SitlCasesGenerateRequest.schema.json` --
# the fifteenth pair in `test_request_schemas_still_match_the_models_they_
# were_generated_from`'s tuple. `RequirementsFormalizeRequest` field for
# field (`0142` decision 4): the body carries the **selection**, not the
# requirements, because those come from the stored approved document and a
# body that could name them would let a caller draft cases against something
# the server never approved. The four selection fields are the four
# `build_prompt_payload` takes, and this block adds no second selection path
# (`0032` decision 3).
class SitlCasesGenerateRequest(BaseModel):
    """Draft simulation test cases from the approved requirements list and the selected code.

    `replace` allows the draft to replace a case set someone has already
    approved; the selection fields are the formalizer's.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Restrict the default pool to one ingested project. Ignored when
    #: `node_ids` is given, since a selection already names its own scope.
    project: str | None = None

    #: The engineer's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The active total token budget. Omitted, it resolves through a
    #: documented constant.
    budget: int | None = Field(default=None, gt=0)

    #: Overwrite a set that has already been approved. False by default, so
    #: the ordinary path cannot destroy an approval by accident. Drafting
    #: always stores a **draft**, so an approved set must be re-approved
    #: afterwards through POST /sitl/cases.
    replace: bool = False


class SitlCasesFailure(ExecutorError):
    """A drafting failure carrying a code the job row can be read by.

    `executor.py` writes `exc.code` for an `ExecutorError` and the blanket
    `ERR_JOB_FAILED` for anything else. `RequirementsFailure`,
    `GenerateFailure` and `VerifyFailure` are the same class one route over,
    and all of them are deliberately separate types: a client should be able
    to tell which surface failed.
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def cases_approved_already() -> bool:
    """Whether an **approved** test-case set is already stored.

    Never raises, and the two forgiven failures are deliberate --
    `approved_already` one route over, with its reasoning intact. Absent is
    not approved. **Unreadable is not approved either**: refusing to replace a
    document nothing can parse would leave the engineer with a file they
    cannot fix from the page and cannot get past.

    The refusal it feeds is made **before any call is spent**, which is what
    makes `replace` worth having.
    """
    try:
        return case_store.read_document().approval is ApprovalState.APPROVED
    except (case_store.SitlCasesNotFoundError, case_store.SitlCasesDocumentError):
        return False


def _qualification_projects(
    store: GraphStore, *, project: str | None, node_ids: tuple[str, ...]
) -> tuple[str, ...]:
    """The projects whose declarations qualify a short name (`0164` decision 1).

    `select_pool`'s own precedence, so the scope is the pool's: with a
    selection, the projects of every node the same seeded traversal returns
    (the seeds and their depth-1 neighbours); else the named project; else
    every ingested project. Two projects' entries merge by name, so a name
    declared at two paths is an ambiguity the person settles and a name
    declared identically in both is one spelling.
    """
    if node_ids:
        found = store.subgraph(
            SubgraphRequest(seed_ids=tuple(node_ids), depth=NEIGHBOUR_DEPTH)
        )
        return tuple(sorted({node.project for node in found.nodes}))
    if project:
        return (project,)
    files = store.query(GraphQuery(kinds=(NodeKind.FILE,), limit=MAX_QUERY_LIMIT))
    return tuple(sorted({node.project for node in files.nodes}))


def _qualification_inventory(
    project: str | None, node_ids: tuple[str, ...]
) -> tuple[tuple[str, ...], str]:
    """The declared names a short name is written in full against, and the
    phrase the tool's warnings name that scope by. Blocking.

    File work over the project the selection already opened: each container
    goes through `resolve_readable_source` and the deploy's own declaration
    grammar (`staging.inventory_from_project`), nothing reaches a target, and
    the projects root is the one `build_prompt_payload` resolved a moment
    earlier for the code section, so a refusal there was already a refusal.
    """
    store = get_graph_store()
    projects = _qualification_projects(store, project=project, node_ids=node_ids)
    projects_root = resolve_projects_root()
    names: list[str] = []
    for one in projects:
        names.extend(
            variable.name
            for variable in inventory_from_project(store, one, projects_root)
        )
    if len(projects) == 1:
        scope = f"project {projects[0]!r}"
    elif projects:
        scope = "projects " + ", ".join(repr(one) for one in projects)
    else:
        scope = "the selected code's project"
    return tuple(names), scope


async def sitl_cases_generate_task(
    ctx: JobContext, payload: SitlCasesGenerateRequest
) -> None:
    """Draft simulation test cases from the approved requirements and store them.

    **Returns `None`**, for the reason `requirements_formalize_task` returns
    `None`: a drafted set is not per-job, it lands at the fixed key, and the
    page reads it with `GET /sitl/cases` once the row reaches `succeeded`.

    **The order of the steps is the design.** Every refusal that can be
    decided from stored state is made before `resolve_provider`, and the two
    that can only be decided once the payload is assembled are still made
    before the provider is *called* -- `0101` decision 5's rule that *"a guard
    that only fires there protects the operator's approval and not their
    money"*, applied to all of them and not only to `replace`.

    **Two of those refusals are safety, not economy** (`0142` decisions 2 and
    9, and `run-block` section 5 is why they are written down rather than
    decided here): a selected file that changed after it was indexed means the
    tool cannot vouch for the code it would show, and a budget that could not
    fit `agent_instructions` means the untrusted-content declaration would be
    missing from a call that still carried the project's untrusted text. Both
    refuse **before any provider call**, and neither is a warning.

    **What lands is always a draft** (`0142` decision 5). `write_draft`
    replaces whatever was there, including an approved set, and the
    replacement is a draft -- so drafting over an approved set returns it to
    draft and the engineer must read the new cases and re-approve through
    `POST /sitl/cases`. That is `BLUEPRINT_V2_5.md` section 9.2's human review
    step falling out of machinery that already existed, and it is why
    `write_reviewed` is not called here and still has exactly one caller.

    **Nothing here reaches a target.** No interlock call, no pre-flight, no
    connection: drafting is text work over the graph store and one file.
    """
    # First, before the provider is resolved and before anything is spent.
    await ctx.report_progress(0.05, "Checking the stored test-case set")
    if not payload.replace and cases_approved_already():
        # The FACT, and no advice -- `0042` decision 2.
        raise SitlCasesFailure(
            ERR_SITL_CASES_APPROVED_EXISTS,
            "the stored test-case set is approved, and this request did not "
            "ask to replace it",
        )

    try:
        requirements = load_approved()
    except (
        RequirementsNotFoundError,
        RequirementsDocumentError,
        RequirementsNotApprovedError,
    ) as exc:
        raise SitlCasesFailure(
            ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS, str(exc)
        ) from exc
    if not requirements:
        raise SitlCasesFailure(
            ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS,
            "the approved requirement set holds no requirements",
        )

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Resolving the configured model")
    try:
        provider = resolve_provider()
    except ProviderNotConfiguredError as exc:
        raise SitlCasesFailure(ERR_SITL_CASES_NOT_CONFIGURED, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.3, "Selecting context from the graph")
    # Blocking -- the store's reads are blocking SQLite and the assembly opens
    # source files -- so it goes to the threadpool exactly as the formalization
    # task runs it. `build_prompt_payload` is *"the single place that decides
    # what a model is shown"* (`0032` decision 3) and every path it takes into
    # the filesystem goes through `resolve_readable_source` (`0030`
    # decision 1); this block calls it and adds no second selection path.
    prompt_payload = await run_in_threadpool(
        build_prompt_payload,
        get_graph_store(),
        project=payload.project,
        node_ids=payload.node_ids,
        strategy=payload.strategy,
        budget=payload.budget,
        instructions=render_sitl_cases_prompt(),
        prompt=build_cases_prompt(requirements),
    )

    # `0125` decision 1, applied here by `0142` decision 9: **the declaration
    # is delivered or nothing is sent.** `assemble` funds the FIXED sections
    # first and may report that they did not fit ("it may not quietly drop
    # them" -- `budget.py`'s own pass-1 contract); nothing in the formalization
    # task this one copies reads that report, because `0125` decision 2 put
    # `routes/requirements.py` out of that block's scope -- so copying its
    # order alone would inherit the hole.
    #
    # Read the BUNDLE, never `prompt_payload.system == ""`. The bundle
    # distinguishes *the caller passed no instructions* from *the budget
    # dropped them*; the empty-string test cannot, and would call a
    # deliberately instruction-free call a budget failure while missing the
    # real one on any path that ever passed none.
    for fixed_name in (SectionName.AGENT_INSTRUCTIONS, SectionName.USER_PROMPT):
        fixed_section = next(
            (
                section
                for section in prompt_payload.bundle.sections
                if section.name == fixed_name.value
            ),
            None,
        )
        if fixed_section is not None and fixed_section.excluded:
            # The environment variable's name stays out of this message
            # deliberately: `0069` decision 6 -- the packaged launcher does
            # not forward it, and the request's `budget` field outranks it
            # everywhere. `test_the_page_never_names_the_context_budget_
            # variable` fires on the name.
            raise SitlCasesFailure(
                ERR_SITL_CASES_BUDGET_TOO_SMALL,
                f"the context budget of {prompt_payload.bundle.budget} tokens "
                f"cannot fit the {fixed_name.value} section, so nothing was "
                "sent to the model; raise the request's budget field or leave "
                "it unset for the default",
            )

    # `0142` decision 2. The notes already name the stored path and the page's
    # own remedy, so they ARE the message: a sentence written here could only
    # say less, and could not name the file.
    notes = stale_notes(prompt_payload.bundle)
    if notes:
        raise SitlCasesFailure(ERR_SITL_CASES_STALE_INDEX, "; ".join(notes))

    # **Read the BUNDLE first, and never `code_shown` alone.** `code_shown`
    # matches the section tags ANYWHERE in the rendered prompt, and
    # `build_prompt_payload` omits a section entirely when nothing was
    # included -- so on an empty selection the only `<graph_selected_code>`
    # block left is one spelled inside untrusted requirement text, and that
    # forgery would satisfy a text-only guard AND go on to become the
    # identifier set that vouches for every `var` the model returns. The
    # guard that exists because "a drafter with no code on screen can only
    # invent signal names" would have been defeated by exactly that. The
    # bundle's `included` is written by the boundary and cannot be reached
    # from inside the prompt. Both are checked: the second is defence in
    # depth once the first has passed.
    if not selected_code_ids(prompt_payload.bundle) or not code_shown(
        prompt_payload.prompt
    ):
        raise SitlCasesFailure(
            ERR_SITL_CASES_NO_CODE,
            "no unit of the selection reached the prompt, so there is no code "
            "to draft test cases against",
        )

    # The project's own declared inventory, read AFTER the code check above
    # proved a selection reached the prompt and BEFORE the model is asked
    # (`0164` decision 1): a short name the model returns is written in full
    # against it, one declared in more than one place is fed back with every
    # spelling, and one declared nowhere is left as typed and said so.
    inventory, scope_text = await run_in_threadpool(
        _qualification_inventory, payload.project, payload.node_ids
    )

    await ctx.checkpoint()
    await ctx.report_progress(0.45, "Asking the model to draft the cases")
    try:
        case_set = await generate_cases(
            provider,
            requirements,
            system=prompt_payload.system,
            prompt=prompt_payload.prompt,
            source=SITL_CASES_SOURCE_PREFIX + ctx.job_id,
            requirements_digest=requirements_digest(requirements),
            inventory=inventory,
            project_text=scope_text,
        )
    except ProviderNotConfiguredError as exc:
        raise SitlCasesFailure(ERR_SITL_CASES_NOT_CONFIGURED, str(exc)) from exc
    except ProviderError as exc:
        raise SitlCasesFailure(
            ERR_SITL_CASES_PROVIDER_UNAVAILABLE, str(exc)
        ) from exc
    except StructuredOutputError as exc:
        raise SitlCasesFailure(ERR_SITL_CASES_INVALID_DRAFT, str(exc)) from exc

    await ctx.report_progress(0.95, "Storing the drafted test cases")
    # The same small atomic replace of one fixed-key file the formalization
    # task makes, and not moved to a thread for the same reason.
    case_store.write_draft(case_set)
    return None


def _refuse_unreachable(report: SitlPreflightReport) -> APIException | None:
    """The one refusal BOTH write paths still share, or `None`.

    Split out of `_refuse_after_preflight` at `P16-F`, where the two paths
    stopped agreeing: a staged deploy ACCEPTS a runtime that is stopped or not
    yet activated, because watching it come up is the whole job, while a run
    still refuses one (`0138` decision 4). The arm below is byte-identical to
    the one it was lifted out of, so the run route's message did not move.
    """
    where = f"{report.host}:{report.tcp_port}"
    if not report.reachable:
        return APIException(
            code=ERR_SITL_TARGET_UNREACHABLE,
            message=(
                f"Simulation target {report.target_id!r} could not be reached at {where} "
                f"(AMS Net ID {report.ams_net_id}, port {report.port}), so nothing was "
                f"written. {report.guidance}"
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=report.model_dump(mode="json"),
        )
    return None


def _refuse_unreachable_or_stopped(report: SitlPreflightReport) -> APIException | None:
    """The RUN path's two refusals after the guard, or `None` to proceed.

    Not reachable first, then not in `RUN`. Both carry the report as `detail`,
    so the page can show which step failed and the route to add, and neither
    writes anything.

    **The third arm left at `P16-G`** (`0144` decision 8 row 1), and the rename
    is what stops the name outliving the behaviour. It said the target was
    registered, reachable and running and this version had nothing to hand it
    to; the run executor is what it was waiting for, so a run that reaches the
    end of this helper is now submitted instead of refused. A run still
    refuses a stopped runtime -- unlike the deploy, which waits for exactly
    that (`0138` decision 4) -- because a run drives a program that has to be
    executing.

    One caller: this module's run path, `run_sitl`. `_refuse_unreachable`
    above is this helper's CALLEE, not a second caller -- the deploy path calls
    that one directly, as its shared first arm (`P16R-A`, closing intake C5).
    """
    where = f"{report.host}:{report.tcp_port}"
    unreachable = _refuse_unreachable(report)
    if unreachable is not None:
        return unreachable
    if report.ads_state != ADSSTATE_RUN:
        return APIException(
            code=ERR_SITL_TARGET_NOT_RUNNING,
            message=(
                f"Simulation target {report.target_id!r} is reachable at {where}, but its "
                f"runtime is in {report.ads_state_name}, not RUN, so nothing was written. "
                f"{report.guidance}"
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=report.model_dump(mode="json"),
        )
    return None


@router.post("/sitl/preflight", response_model=SitlPreflightReport)
async def preflight_sitl(payload: SitlPreflightRequest) -> SitlPreflightReport:
    """Pre-flight a registered simulation target and report what it answered.

    The body names an allowlist entry and nothing else (`0130` decision 1),
    the Production Safety Interlock refuses an empty list and an unknown id
    (`0132` decision 4), and a registered target is pre-flighted in the
    thread pool -- connect, register over loopback, device info, state --
    with the report answered at `200` whatever it met (`0136` decision 4).
    A target that could not be reached is the report's content, not a
    refusal of the request; the `400`s here are the guard's two and no
    other. Read-only: no write, no `WriteControl`, no symbol touched, and
    no route added -- the report names the static route to add by hand.
    """
    target: AllowlistedTarget = require_simulation_target(payload.target_id)
    report: SitlPreflightReport = await run_in_threadpool(run_preflight, target)
    return report


@router.post("/sitl/deploy", response_model=JobModel)
async def deploy_sitl(payload: SitlDeployRequest) -> JobModel:
    """Stage a project's containers for a registered target and watch it come up.

    Declares `Job` at `200` (`0130` decision 5): a staged deploy is minutes
    of the engineer's work in TwinCAT XAE, so it needs an asynchronous shape,
    and the job's state is read through `GET /jobs/{job_id}` like any other
    job's. The `200` stays `200` because removing a declared status code is a
    contract removal; the mismatch with the other job-returning routes' `202`
    is inherited from `0026`, not chosen.

    **The `200` became reachable at `P16-F`** (`0138`), exactly as
    `/verify/{job_id}/result`'s did at `P13-F` (`0087` decision 3). The order
    is guard, project check, pre-flight, submit. The body is validated -- an
    unknown key or an empty string is a `422`; the Production Safety Interlock
    refuses an empty allowlist and an unregistered id (`0132` decision 4); a
    project with no indexed container is refused BEFORE the network is
    touched, because a deploy that cannot work should not cost a connection;
    and the pre-flight refuses a target that could not be reached.

    **A target that answered is accepted whatever state its runtime is in.**
    A stopped or not-yet-activated runtime is precisely what the job waits
    for, so `NOT_RUNNING` and `NO_EXECUTOR` left this route (`0138` decision
    4). The run route kept two of the three at `P16-G` (`0144`): it refuses
    a stopped runtime, because a run drives a program that has to be
    executing, and both jobs re-check the allowlist at lease time (`0132`
    standing obligation 3) -- this one again before it reads a symbol, the
    run again before it writes one.
    """
    target: AllowlistedTarget = require_simulation_target(payload.target_id)
    try:
        await run_in_threadpool(
            check_project_is_indexed, get_graph_store(), payload.project
        )
    except UnknownProjectError as exc:
        raise APIException(
            code=ERR_SITL_PROJECT_NOT_INDEXED,
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc

    report: SitlPreflightReport = await run_in_threadpool(run_preflight, target)
    refusal = _refuse_unreachable(report)
    if refusal is not None:
        raise refusal

    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    job_id = await _executor.submit(SITL_DEPLOY_TASK_NAME, payload)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get("/sitl/deploy/{job_id}/result", response_model=SitlDeployResult)
async def read_sitl_deploy_result(job_id: str) -> SitlDeployResult:
    """The record a staged deploy produced: what was staged, what to do, what was seen.

    **Readable from the end of staging onward**, not only once the job
    succeeds (`0138` decision 6, which amends `0130` decision 5's *no second
    result address is owed* by ADDITION -- both halves of that clause stay
    true). That is the whole reason the address exists: a page can show the
    checklist and the inventory while the engineer is still in TwinCAT and
    the job is still watching.

    `404` covers three distinguishable situations, separated by error code
    and not by status code (`0032` decision 1): no such deploy job, the job
    has written no record yet, and the record on disk cannot be read. The
    third has no counterpart on the other result addresses and is worth
    telling apart from the second -- one is a job that has not got there, the
    other is a file that is there and broken.

    **The third covers every way the record can be unreadable** (`P16R-F`,
    closing `P16M4-01` and intake C9). It used to answer for one broken shape
    only -- a file that is not JSON. A record that is not UTF-8, one holding a
    JSON value that is not an object, and one that is an object but not a
    `SitlDeployResult` each reached the caller as the blanket `500` that is
    the code for a failure the product did not see coming. `read_manifest`
    now raises `ManifestUnreadable` for the first two and the
    `except ValidationError` below answers for the third -- `verify.py`'s
    shape at `P15R-G`, copied rather than re-invented.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != SITL_DEPLOY_TASK_NAME:
        raise APIException(
            code=ERR_SITL_DEPLOY_JOB_NOT_FOUND,
            message=f"No SITL deploy job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        document = await run_in_threadpool(read_manifest, job_id)
    except FileNotFoundError as exc:
        raise APIException(
            code=ERR_SITL_DEPLOY_RESULT_NOT_READY,
            message=(
                f"Deploy job {job_id} is {job.state} and has written no record "
                "yet: staging had not finished, or it failed before it did. "
                "Poll /jobs/{job_id} for where it stands."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except ManifestUnreadable as exc:
        raise APIException(
            code=ERR_SITL_DEPLOY_RESULT_UNREADABLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    try:
        return SitlDeployResult.model_validate(document)
    except ValidationError as exc:
        # A JSON object that is not a deploy record -- the other half of the
        # same refusal, on `verify.py:1113-1128`'s precedent: same code, same
        # reason, and `500` stays the code for a failure the product did not
        # see coming.
        raise APIException(
            code=ERR_SITL_DEPLOY_RESULT_UNREADABLE,
            message=(
                f"the deploy record for job {job_id} is not a record this "
                f"backend can read: {exc.error_count()} field(s) did not "
                "validate"
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc


@router.post(
    "/sitl/run", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED
)
async def run_sitl(payload: SitlRunRequest) -> JobModel:
    """Run a batch of approved simulation test cases against a registered target.

    The body is validated -- an unknown key at any level, an empty batch or an
    empty `target_id` is a `422` -- and the route then passes `target_id` to
    the Production Safety Interlock, exactly as `/sitl/deploy` does: an empty
    allowlist and an unregistered id are refused by the guard (`0132`
    decisions 4 and 5), and a registered one is pre-flighted and refused in
    `0136` decision 4's order -- not reachable, or not in `RUN`.

    **The `202` became reachable at `P16-G`** (`0144`), the last of the three
    declared job addresses to do so after `/verify/{job_id}/result` at
    `P13-F` and `/sitl/deploy` at `P16-F`. Until then this route refused a
    target that was reachable and running because there was no executor to
    hand it to, and wrote no row: registering a task with no handler is
    `DEF-63`'s shape and a stub is not an answer. It now submits through the
    registry like every other job-returning route.

    **The route makes no check the run itself repeats, and skips none the run
    needs.** The guard's answer is a capability this coroutine holds and
    cannot hand to a job, so the executor asks the guard AGAIN at lease time
    (`0132` standing obligation 3); everything that decides whether these
    cases may run at all -- the approval gate, the requirements digest, the
    deploy's inventory and the value checks -- happens there, in front of the
    first write, because a request that has already answered `202` is the
    wrong place to refuse a controller write from.
    """
    target: AllowlistedTarget = require_simulation_target(payload.target_id)
    report: SitlPreflightReport = await run_in_threadpool(run_preflight, target)
    refusal = _refuse_unreachable_or_stopped(report)
    if refusal is not None:
        raise refusal

    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    job_id = await _executor.submit(SITL_RUN_TASK_NAME, payload)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get("/sitl/{job_id}/result", response_model=SitlRunResult)
async def read_sitl_run_result(job_id: str) -> SitlRunResult:
    """The results a succeeded SITL run job produced, one per case.

    **This address has a producer from `P16-G`** (`0144` decision 5), which is
    what `0081` decision 4 means by serving an address rather than declaring a
    producerless one. The run stores its results and every case's timeline in
    one file per run, and this route serves the results alone, so the served
    body is exactly what `SitlRunResult.schema.json` describes and no wider;
    a case's timeline sits beside them in the same file, named by
    `SitlResult.timeline_ref`, and nothing resolves that reference --
    `observed` is what a page renders.

    `404` covers three distinguishable situations, separated by error code and
    not by status code (`0032` decision 1): no such SITL run job, the job has
    produced no results yet, and the stored results cannot be read. The third
    arrived with the producer and is the deploy record address's own third
    (`0138` decision 6) -- one is a job that has not got there, the other is a
    file that is there and broken.

    **The third covers every way the results can be unreadable** (`P16R-F`,
    closing `P16M1-07`, `P16M4-01` and intake C9). It used to answer for one
    broken shape only. A file that is not UTF-8, one holding a JSON value that
    is not an object, one with no `result` object at all and one whose
    `result` is not a `SitlRunResult` each reached the caller as the blanket
    `500`. `read_run` now raises `RunUnreadable` for the first two and the
    `except ValidationError` below answers for the last two.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != SITL_RUN_TASK_NAME:
        raise APIException(
            code=ERR_SITL_JOB_NOT_FOUND,
            message=f"No SITL run job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        document = await run_in_threadpool(read_run, job_id)
    except FileNotFoundError as exc:
        raise APIException(
            code=ERR_SITL_RESULT_NOT_READY,
            message=(
                f"SITL run job {job_id} is {job.state} and has produced no "
                "results. Poll /jobs/{job_id} until it succeeds."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except RunUnreadable as exc:
        raise APIException(
            code=ERR_SITL_RESULT_UNREADABLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    try:
        return SitlRunResult.model_validate(document.get("result"))
    except ValidationError as exc:
        # A stored document with no `result` object, or one holding something
        # that is not a `SitlRunResult`. `document.get("result")` is `None`
        # for the first, which is itself a validation failure -- so one arm
        # answers both, and the store is left free to keep returning whatever
        # JSON object it read (`verify.py:1113-1128`'s shape).
        raise APIException(
            code=ERR_SITL_RESULT_UNREADABLE,
            message=(
                f"the results for run {job_id} are not results this backend "
                f"can read: {exc.error_count()} field(s) did not validate"
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc


@router.post(
    "/sitl/cases/generate",
    response_model=JobModel,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_sitl_cases_generation(
    request: SitlCasesGenerateRequest,
) -> JobModel:
    """Draft simulation test cases from the approved requirements and the selected code.

    `POST /requirements/formalize`'s shape exactly. **The guard is not
    called**: nothing here reaches a target.
    """
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(SITL_CASES_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


# `response_model_exclude_unset` on BOTH halves, and it is a contract
# matter rather than tidiness. `SitlTestCase.schema.json` types a stimulus
# step's optional fields `string`, `integer` and `number` with **no null**,
# so a body carrying `"cycles": null` does not validate against the schema
# this route declares -- and the default serialisation emits exactly that
# for every field the stored document omitted. Excluding unset fields makes
# the served body the same shape as the stored file, which is the shape the
# frozen file describes (`case_store.stored_form` carries the long form).
@router.get(
    "/sitl/cases", response_model=SitlCaseSet, response_model_exclude_unset=True
)
async def read_sitl_cases() -> SitlCaseSet:
    """The stored test-case set, whatever its approval state.

    The two refusals are separated by code and not by status, so a page can
    tell "nothing has been drafted yet" -- an ordinary opening state -- from
    "the file on disk is not a test-case set", which needs a person.
    """
    try:
        return case_store.read_document()
    except case_store.SitlCasesNotFoundError as exc:
        raise APIException(
            code=ERR_SITL_CASES_NOT_FOUND,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except case_store.SitlCasesDocumentError as exc:
        raise APIException(
            code=ERR_SITL_CASES_UNREADABLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc


@router.post(
    "/sitl/cases", response_model=SitlCaseSet, response_model_exclude_unset=True
)
async def replace_sitl_cases(request: SitlCaseSet) -> SitlCaseSet:
    """Replace the stored test-case set with the one the engineer reviewed.

    **This is the only operation in the product that may store an approved
    test-case set**, and what makes that safe rather than a hole is that
    `write_draft` is untouched and still refuses approval -- so it remains
    impossible for a model reply to arrive approved however the drafting was
    triggered (`0101` decision 4's property, one package over). What reaches
    `write_reviewed` came through this route, which is behind the session
    token, and the only thing that reaches this route is a person acting on
    the served page.

    **No separate approve route** (`0101` decision 3): approval is a field on
    the document a person composed, not an operation on a resource.

    The body is echoed back rather than re-read from disk, for the reason
    `POST /requirements` gives: the write is a total, atomic replacement of
    one fixed-key file, so what was validated here and what the store now
    holds are the same document, and re-reading would report a *different*
    failure from an operation that had already succeeded.

    **Refused when two cases share an id** (`0165` decision 3, `P16R-D`;
    `DEF-67`). A run keeps one timeline per case id, so a set like this loses
    one recording while reporting both results. The refusal is
    `ERR_SITL_CASES_DUPLICATE_ID` at `422`, names every repeated id, and is the
    **first** thing this operation does -- in front of the job-store read
    below, because `repeated_case_ids` opens nothing and a malformed body
    should not cost a query. It applies to a draft as well as an approved set:
    the served page refuses every save of this shape (`0152` decision 2), and a
    client that is not the page gets the same answer whichever field it set.

    **Refused while a run is queued or running** (`0161` decision 9, `P16R-A`;
    intake C17's route half). The run executor reads the approved set at
    lease time and compares the posted batch against it, so a replacement
    landing while a `sitl_run` row waits or runs could change what that run
    executes. The refusal is `ERR_SITL_CASES_RUN_IN_PROGRESS` at `422`, names
    every such run, and is made BEFORE the write, so the stored set is
    untouched.
    """
    repeated = repeated_case_ids(request.cases)
    if repeated:
        raise APIException(
            code=ERR_SITL_CASES_DUPLICATE_ID,
            message=(
                "the test-case set was not stored: more than one case carries "
                f"the id {', '.join(repr(one) for one in repeated)}. A run "
                "keeps one recording per case id, so a set like this would "
                "lose one of the recordings while reporting both results. "
                "Give every case its own id and store the set again."
            ),
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    active = await job_store.active_job_ids_async(SITL_RUN_TASK_NAME)
    if active:
        raise APIException(
            code=ERR_SITL_CASES_RUN_IN_PROGRESS,
            message=(
                "the test-case set was not replaced: a simulation run is "
                f"queued or running ({', '.join(active)}), and a run executes "
                "the approved set it reads at lease time, so replacing the set "
                "now could change what that run drives into the controller. "
                "Wait for the run to finish, or cancel it at "
                "POST /jobs/{job_id}/cancel, then store the set again."
            ),
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    case_store.write_reviewed(request)
    return request


# --------------------------------------------------------------------------
# Telemetry replay import (`P16-H`, `0149`, `0150`)
# --------------------------------------------------------------------------

#: The TENTH registered task (`0149` decision 8), and it is `READ`: it reads a
#: CSV, reads the graph store through the one assembly path, asks a model, and
#: writes nothing to the graph store at all. Nothing it touches is the single
#: writer connection `WRITE` exists to serialise. `0144` decision 12's warning
#: does NOT transfer -- that consequence was two runs driving one PLC, and an
#: import reaches no controller.
SITL_REPLAY_TASK_NAME = "sitl_replay_import"

#: The three the RESULT ADDRESS draws (`0150` decision 4), beside their route
#: rather than in `replay.py`, exactly as the run's and the deploy record's
#: three are. They are separate from the run's and the deploy's on `0032`
#: decision 1's rule: a client should be able to tell which surface failed, and
#: an import is not a run. Borrowing `ERR_SITL_RESULT_NOT_READY` was put to the
#: operator and declined, because its sentence says *"That simulation run has
#: not produced results yet ... run the cases again"* -- an import executes no
#: cases and re-running cases is not the remedy.
ERR_REPLAY_JOB_NOT_FOUND = "ERR_REPLAY_JOB_NOT_FOUND"
ERR_REPLAY_RESULT_NOT_READY = "ERR_REPLAY_RESULT_NOT_READY"
ERR_REPLAY_RESULT_UNREADABLE = "ERR_REPLAY_RESULT_UNREADABLE"


# The body carries an ABSOLUTE path (`0149` decision 1), which is the one place
# this product accepts one -- and it is safe only because of what stands in
# front of it: nothing is opened until the engineer has registered a folder at
# `/config/replay`, and the path must resolve inside one. The selection fields
# are the formalizer's four, unchanged, because `build_prompt_payload` is *"the
# single place that decides what a model is shown"* (`0032` decision 3) and this
# block adds no second selection path.
class SitlReplayRequest(BaseModel):
    """Import a telemetry log from a registered folder and build simulation test cases.

    `log_path` is an absolute path to a CSV inside a folder registered at
    `/config/replay`; the selection fields choose the code its columns are bound
    against.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The absolute path of the log. Refused unless it resolves inside a
    #: registered folder.
    log_path: str = Field(min_length=1)

    #: Restrict the default pool to one ingested project. Ignored when
    #: `node_ids` is given, since a selection already names its own scope.
    project: str | None = None

    #: The engineer's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The active total token budget. Omitted, it resolves through a documented
    #: constant.
    budget: int | None = Field(default=None, gt=0)

    #: What a bare number in the log's time column means, used only when the
    #: column's own header does not say. An ISO-8601 timestamp needs no unit.
    time_unit: Literal["ms", "s", "us"] = "ms"

    #: The window to import, in milliseconds from the log's FIRST row. Omitted,
    #: the whole log is imported.
    window_start_ms: float | None = Field(default=None, ge=0)
    window_end_ms: float | None = Field(default=None, ge=0)

    #: Per-column, keyed by the CSV column header: a numeric change of this much
    #: or less is not a change and emits no write. Absent, the comparison is
    #: exact equality on the parsed value (`0149` decision 4).
    deadband: dict[str, float] = Field(default_factory=dict)

    #: Mappings the engineer has already confirmed. They outrank the tool's own
    #: matching and are never sent to the model -- and they are checked by the
    #: SAME identifier rule everything else is (`E6`), because an engineer can
    #: mistype a name as easily as a model can invent one.
    mapping: tuple[ReplayMapping, ...] = ()

    @model_validator(mode="after")
    def _window_is_ordered(self) -> "SitlReplayRequest":
        if (
            self.window_start_ms is not None
            and self.window_end_ms is not None
            and self.window_start_ms > self.window_end_ms
        ):
            raise ValueError(
                "window_start_ms must not be greater than window_end_ms"
            )
        return self


def _replay_guard_payload(prompt_payload: Any) -> None:
    """The three refusals made BEFORE any provider call, in `0101` D5's order.

    *"A guard that only fires there protects the operator's approval and not
    their money."* All three are decided from what has already been assembled,
    so none of them costs a call.

    **Two of the three are safety rather than economy** and are written down
    rather than decided here (`run-block` section 5): a selected file that
    changed after it was indexed means the tool cannot vouch for the code it
    would bind columns to (`0142` decision 2, `ERR_REPLAY_STALE_INDEX`), and a
    budget that could not fit `agent_instructions` means the untrusted-content
    declaration would be missing from a call that still carried the log's
    untrusted column headers -- `0125` decision 1's *delivered or nothing is
    sent*, the hole `0142` decision 9 refused to copy and this does not copy
    either.

    **The budget check runs even when no model call will follow**, and that is
    deliberate: a budget too small to fit the fixed sections has also truncated
    the code section, so the deterministic matcher would silently under-match
    and the import would look like it simply bound fewer columns.
    """
    for fixed_name in (SectionName.AGENT_INSTRUCTIONS, SectionName.USER_PROMPT):
        fixed_section = next(
            (
                section
                for section in prompt_payload.bundle.sections
                if section.name == fixed_name.value
            ),
            None,
        )
        if fixed_section is not None and fixed_section.excluded:
            # The environment variable's name stays out of this message
            # deliberately (`0069` decision 6): the packaged launcher does not
            # forward it and the request's `budget` field outranks it.
            raise SitlReplayFailure(
                ERR_REPLAY_BUDGET_TOO_SMALL,
                f"the context budget of {prompt_payload.bundle.budget} tokens "
                f"cannot fit the {fixed_name.value} section, so nothing was "
                "sent to the model; raise the request's budget field or leave "
                "it unset for the default",
            )

    notes = stale_notes_from(prompt_payload.bundle, STALE_NOTE_PREFIX)
    if notes:
        raise SitlReplayFailure(ERR_REPLAY_STALE_INDEX, "; ".join(notes))


async def _assemble_replay_payload(payload: SitlReplayRequest, prompt: str) -> Any:
    """One context assembly for this import, guarded. Blocking work off-loop.

    Blocking -- the store's reads are blocking SQLite and the assembly opens
    source files -- so it goes to the threadpool exactly as the drafting task
    runs it.
    """
    assembled = await run_in_threadpool(
        build_prompt_payload,
        get_graph_store(),
        project=payload.project,
        node_ids=payload.node_ids,
        strategy=payload.strategy,
        budget=payload.budget,
        instructions=render_telemetry_replay_prompt(),
        prompt=prompt,
    )
    _replay_guard_payload(assembled)
    return assembled


async def sitl_replay_task(ctx: JobContext, payload: SitlReplayRequest) -> str:
    """Import one telemetry log and build simulation test cases from it.

    **Returns the `result_ref`**, unlike the drafting task which returns `None`:
    an import's cases are per-job and land at `sitl-replay/{job_id}.json`, not
    at a fixed key, because an older import's reference must never resolve to a
    newer import's cases (`0150` decision 1).

    **This task writes no test-case set, ever** (`0149` decision 3). It does not
    import `case_store` and does not call it; `write_reviewed` keeps its one
    caller and `write_draft` gains none. The engineer reviews the cases the
    result address serves and stores them through `POST /sitl/cases`, which
    stays the only place in the product that can store an approved set.

    **The order of the steps is the design**, on the drafting task's shape: the
    guard runs again first, then the log is read and every cap refuses, then the
    three pre-call refusals, and only then is a provider resolved -- and only if
    a column is left for it. Last, every binding is written in full against the
    project's own declared inventory (`0164`), and the case is built from those
    spellings.

    **The guard runs AGAIN here, at lease time.** The route already refused a
    path outside every registered folder, and that refusal cannot be handed to a
    job: the registered list is read from disk on every call and may have
    changed between the `202` and the lease. `0132` standing obligation 3 is the
    same property for the interlock, and this is it for the log guard.

    **Nothing here reaches a target.** No interlock call, no pre-flight, no
    connection: an import is file work over the graph store, which is why
    `0149` decision 8 makes it `READ` and why `0144` decision 12's warning does
    not transfer.
    """
    await ctx.report_progress(0.05, "Checking the log is in a registered folder")
    try:
        log_file = resolve_replay_log(payload.log_path)
    except APIException as exc:
        # The guard answers in HTTP terms because the route calls it first; a
        # job carries the SAME code so the row reads identically either way.
        raise SitlReplayFailure(exc.code, exc.message) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Reading the log")
    log = await run_in_threadpool(
        read_log, log_file, request_time_unit=payload.time_unit
    )

    await ctx.checkpoint()
    await ctx.report_progress(0.3, "Selecting context from the graph")
    # Pass one exists to answer ONE question -- is a model needed at all -- and
    # its prompt carries no column data, so a fully deterministic import
    # (`E3`) never assembles a payload holding the log's readings. The code
    # section it produces is what the identifiers come from.
    probe = await _assemble_replay_payload(payload, build_mapping_prompt((), ()))
    identifiers = identifiers_for(probe.bundle, probe.prompt)
    matched, residual = match_columns(
        log.columns, identifiers, confirmed=payload.mapping
    )
    check_mappings(matched, identifiers=identifiers, columns=log.columns)

    # The project's own declared inventory (`0164` decision 1), read once the
    # payload above has proved a selection reached the prompt. Every binding
    # is written in full against it below, after the model has answered and
    # before the case is built.
    inventory, scope_text = await run_in_threadpool(
        _qualification_inventory, payload.project, payload.node_ids
    )

    model_warnings: tuple[str, ...] = ()
    if residual:
        await ctx.checkpoint()
        await ctx.report_progress(0.45, "Resolving the configured model")
        try:
            provider = resolve_provider()
        except ProviderNotConfiguredError as exc:
            raise SitlReplayFailure(ERR_REPLAY_NOT_CONFIGURED, str(exc)) from exc

        await ctx.checkpoint()
        await ctx.report_progress(0.55, "Asking the model about the columns")
        summaries = tuple(
            summarise_column(column, log.values[column]) for column in residual
        )
        # Pass two carries the real question, so its code section may be
        # smaller than pass one's. The identifiers are therefore re-derived
        # from the payload that is ACTUALLY SENT, and the matching is re-run
        # against them -- what vouches for a name has to be exactly what was
        # sent, and pass one's identifiers are not that.
        sending = await _assemble_replay_payload(
            payload, build_mapping_prompt(summaries, sorted(identifiers))
        )
        identifiers = identifiers_for(sending.bundle, sending.prompt)
        matched, residual = match_columns(
            log.columns, identifiers, confirmed=payload.mapping
        )
        check_mappings(matched, identifiers=identifiers, columns=log.columns)

        try:
            reply = await propose_mappings(
                provider,
                system=sending.system,
                prompt=sending.prompt,
                identifiers=identifiers,
                columns=log.columns,
            )
        except ProviderNotConfiguredError as exc:
            raise SitlReplayFailure(ERR_REPLAY_NOT_CONFIGURED, str(exc)) from exc
        except ProviderError as exc:
            raise SitlReplayFailure(
                ERR_REPLAY_PROVIDER_UNAVAILABLE, str(exc)
            ) from exc
        except StructuredOutputError as exc:
            raise SitlReplayFailure(ERR_REPLAY_NO_MAPPING, str(exc)) from exc

        # The tool's own matches outrank the model's for a column it already
        # bound: the model was asked about the residual and an answer outside
        # it is discarded rather than allowed to overwrite a deterministic
        # binding.
        #
        # AND THE WORD IS THE TOOL'S, NEVER THE REPLY'S (`0167` decision 2).
        # Every proposal that is accepted is rebuilt with `how="model"`,
        # whatever the reply spelled there, so `confirmed` can reach the served
        # result through `match_columns`' first arm alone -- a column the
        # engineer sent on the request. The page's promote gate reads that
        # word, and before this a reply could write it (`P16M3-04`,
        # `P16M4-08`); the enum on `ReplayMapping.how` closes the wire to four
        # words and this line decides which of them the model's arm gets.
        still_open = set(residual)
        matched = matched + tuple(
            ReplayMapping(column=item.column, var=item.var, how="model")
            for item in reply.mappings
            if item.column in still_open
        )
        model_warnings = reply.warnings

    await ctx.checkpoint()
    await ctx.report_progress(0.85, "Building the test case")
    # The seam `DEF-69` failed across (`0164` decision 2): the tool's, the
    # model's and the engineer's bindings alike, written in full against the
    # inventory -- refused with every spelling when a short name is declared in
    # more than one place, never guessed -- so the mapping the review table
    # shows and the case that is built both name what a run accepts.
    matched, qualification_warnings = qualify_mappings(
        matched, inventory=inventory, project_text=scope_text
    )
    case, build_warnings = build_case(
        log,
        matched,
        deadband=payload.deadband,
        window_start_ms=payload.window_start_ms,
        window_end_ms=payload.window_end_ms,
    )

    bound_columns = {item.column for item in matched}
    unmapped = tuple(name for name in log.columns if name not in bound_columns)
    result = SitlReplayResult(
        cases=(case,),
        mapping=matched,
        unmapped=unmapped,
        source=REPLAY_SOURCE_PREFIX + ctx.job_id,
        warnings=build_warnings + qualification_warnings + model_warnings,
    )

    await ctx.report_progress(0.95, "Storing the imported cases")
    return await run_in_threadpool(
        write_replay,
        ctx.job_id,
        {"result": result.model_dump(mode="json", exclude_unset=True)},
    )


@router.post(
    "/sitl/replay", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED
)
async def submit_sitl_replay(request: SitlReplayRequest) -> JobModel:
    """Import a telemetry log from a registered folder and build test cases from it.

    `POST /sitl/cases/generate`'s shape, plus one thing that route does not
    have: **the path guard runs here, before a job row exists** (`0149`
    decision 1). It is the interlock's shape and its reasoning -- default-deny,
    the registered list read fresh on every call, and a refusal the caller sees
    as a `400` rather than as a job that fails a second later. Refusing from
    stored state before anything is spent is `0101` decision 5's rule.

    **The interlock itself is NOT called**: nothing here reaches a target, and
    the two allowlists are deliberately separate (`0149` decision 1).
    """
    resolve_replay_log(request.log_path)

    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(SITL_REPLAY_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


# `response_model_exclude_unset`, for `GET /sitl/cases`'s contract reason:
# `SitlTestCase.schema.json` types a stimulus step's optional fields with no
# null, so a body carrying `"cycles": null` does not validate against the
# schema this route declares -- and the default serialisation emits exactly
# that for every field the built case omitted.
@router.get(
    "/sitl/replay/{job_id}/result",
    response_model=SitlReplayResult,
    response_model_exclude_unset=True,
)
async def read_sitl_replay_result(job_id: str) -> SitlReplayResult:
    """The cases, the mapping and the warnings one succeeded import produced.

    `404` covers three distinguishable situations, separated by error code and
    not by status code (`0032` decision 1): no such import job, the import has
    produced no result yet, and the stored result cannot be read. The three
    codes are the import's own and are not the run's (`0150` decision 4) -- an
    import is not a run, so the run's sentences would be false here.

    **The third covers every way the result can be unreadable** (`P16R-F`,
    closing `P16M3-11`, `P16M4-01` and intake C9), exactly as the run
    address's does: a file that is not UTF-8, a JSON value that is not an
    object, a document with no `result` object and a `result` that is not a
    `SitlReplayResult` each answered `500` before this row.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != SITL_REPLAY_TASK_NAME:
        raise APIException(
            code=ERR_REPLAY_JOB_NOT_FOUND,
            message=f"No telemetry import job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        document = await run_in_threadpool(read_replay, job_id)
    except FileNotFoundError as exc:
        raise APIException(
            code=ERR_REPLAY_RESULT_NOT_READY,
            message=(
                f"Telemetry import job {job_id} is {job.state} and has "
                "produced no cases. Poll /jobs/{job_id} until it succeeds."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except ReplayUnreadable as exc:
        raise APIException(
            code=ERR_REPLAY_RESULT_UNREADABLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    try:
        return SitlReplayResult.model_validate(document.get("result"))
    except ValidationError as exc:
        # The run address's arm one route over, for the same two shapes.
        raise APIException(
            code=ERR_REPLAY_RESULT_UNREADABLE,
            message=(
                f"the results for import {job_id} are not results this "
                f"backend can read: {exc.error_count()} field(s) did not "
                "validate"
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
