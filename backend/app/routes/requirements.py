"""The requirements list on the wire: draft it, read it, replace it, formalize it.

`0101` decision 3 opens the frozen envelope a second time at 2.0.0, under
`0081` decision 4's growth clause (*"only when a block needs each piece"*).
**`0113` decision 4 opens it once more at 3.0.0**, by addition only, for the
fourth operation below. Four operations on three paths, and each has a producer
in this same repository:

- `POST /requirements/extract` -- `202` + `Job`, exactly the shape
  `POST /verify` has had since `0087` decision 2. It makes a model call, so it
  goes through the executor and is polled with the loop the page already has.
- `GET /requirements` -- the stored document, draft or approved, to fill the
  editor.
- `POST /requirements` -- replace the stored document with what the engineer
  edited, carrying its approval state.
- `POST /requirements/formalize` -- **block `P14-G`**. Draft a
  `formal_property` for each formalizable requirement, against a budgeted
  selection of the project's own Structured Text. The extraction route's shape
  exactly: `202` + `Job`, a task returning `None`, and the page re-reading the
  document with `GET /requirements` once the row reaches `succeeded`.

**Why the formalizer got an address rather than staying an internal module**
(`0113` decision 4). Because the paragraph below already happened once.
`P13-E` shipped `draft_requirements` with zero product callers, and shipping a
second drafter nothing could reach would be the same defect a second time, with
`P14-H` as the block that discovered it.

**Why this module exists at all**, stated once so it is not re-derived: until
it, *nothing in the product wrote a requirements file*.
`backend/app/requirements/extract.py`'s `draft_requirements` had zero product
callers -- only the package export list, the tests, and one comment in
`backend/eval/extraction.py` saying the harness deliberately does not call it
-- and `backend/eval` is not in the PyInstaller bundle. So on a customer's
installed copy `load_approved()` always raised, `POST /verify` always refused
with `ERR_VERIFY_REQUIREMENTS_NOT_FOUND`, and `0097`'s repair loop always
terminated `aborted` before its first iteration. `0081` decision 5's
acceptance criterion 1 had no path for its first arrow. This module is that
path.

**`GET /requirements`, not `GET /requirements/{id}`** (`0101` decision 3,
deliberately diverging from the shape `0094` decision 2 sketched). The store
is one fixed-key document, not a collection, and a path parameter would be a
lie the URL tells about the machine behind it. **`POST` for the save, not
`PUT`**: `contracts/openapi.json` declares `get` and `post` and nothing else
across every path, and `test_envelope_freeze.py` asserts every `422`-declaring
operation is a `post`.

**A separate `POST /requirements/approve` was considered and rejected**
(`0101` decision 3): it would let the page approve a document the server had
never been shown -- approval of *something*, with no guarantee it is the text
the engineer read. Approval is a field of the document and travels with it.

**The honest limitation, recorded rather than discovered** (`0101`
decision 3): two concurrent extraction jobs race for one key. This is a
single-operator loopback product and the store has been fixed-key since
`P13-E`; no locking scheme is invented for it here.
"""

from typing import Protocol

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.concurrency import run_in_threadpool

from backend.app.context.sources import (
    DEFAULT_STRATEGY,
    SelectionStrategy,
    build_prompt_payload,
)
from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.graph.runtime import get_graph_store
from backend.app.jobs import JobModel, job_store
from backend.app.llm.provider import ProviderError, ProviderNotConfiguredError
from backend.app.llm.structured import StructuredOutputError
from backend.app.requirements.extract import draft_requirements
from backend.app.requirements.formalize import (
    FixedSectionExcludedError,
    build_formalization_prompt,
    formalizable_requirements,
    formalize_requirements,
    render_formalize_prompt,
    require_fixed_sections_delivered,
)
from backend.app.requirements.models import ApprovalState, RequirementSet
from backend.app.requirements.review import (
    RequirementsDocumentError,
    RequirementsNotFoundError,
    read_document,
    write_draft,
    write_reviewed,
)
from backend.app.routes.generate import resolve_provider

router = APIRouter(tags=["requirements"])

#: The job `type` this router writes, and the fifth task registered in
#: `main.py`. `JobExecutor.submit` passes it positionally as `job_type`, so
#: this string is what reaches `JobModel.type` and what the page sees.
REQUIREMENTS_TASK_NAME = "requirements_extract"

#: The job `type` the formalization route writes, and the **sixth** task
#: registered in `main.py` (`P14-G`, `0113` decision 4). Named for the
#: operation the same way `requirements_extract` is, so a page reading
#: `JobModel.type` can tell the two apart.
FORMALIZE_TASK_NAME = "requirements_formalize"

#: The prefix of the `source` every drafted requirement is stamped with.
#:
#: `0094` decision 5's discipline is that `source` is stamped **by the caller
#: and never by the model**, and that the rule binds: it must name something a
#: reader can go and look at. The extraction job's id is exactly that -- the
#: row's stored payload carries the specification text this set was drafted
#: from. `GET /jobs/{job_id}` resolves the row; the text itself is read with
#: `JobStore.get_request_payload`, because the wire `Job` deliberately carries
#: no payload field and `0035` decision 3 kept it that way. It is the one value
#: model could not have supplied, which is what
#: `test_requirements_route.py::test_the_source_is_the_jobs_own_locator` pins
#: (the `run-block` §6.4 in-flight condition this brief attached to the
#: choice: reversible, no contract movement, and a named test).
SOURCE_REF_PREFIX = "requirements-extract:"


def extraction_source(job_id: str) -> str:
    """The `source` string an extraction run stamps onto every requirement."""
    return f"{SOURCE_REF_PREFIX}{job_id}"


# --- What `GET /requirements` can refuse with (`0042` decision 2) -----------
#
# Both are `404`s separated by error code rather than by status, which is
# `0035` decision 5's rule and `GET /verify/{job_id}/result`'s existing shape:
# `422` is pinned to body-taking operations and the `400` set to exactly four
# other routes (`test_envelope_freeze.py`), so a read endpoint has neither
# available (`0032` decision 1).
#
# `500` was considered for the unreadable case and declined. `500` is
# `unhandled_exception_handler`'s envelope -- the code the product emits when
# it did *not* see the failure coming -- and a stored file that fails to
# validate is a refusal this module makes deliberately, by name, with a
# message the engineer can act on. Filing a deliberate refusal under the
# unexpected-error code is the same class of untruth `0035` decision 5
# forbids one level down.
ERR_REQUIREMENTS_NOT_FOUND = "ERR_REQUIREMENTS_NOT_FOUND"
ERR_REQUIREMENTS_UNREADABLE = "ERR_REQUIREMENTS_UNREADABLE"

# --- What the extraction task can fail with (`0042` decision 2) -------------
#
# Mapped **here** rather than left to the executor's bare `except Exception`,
# which writes the blanket `ERR_JOB_FAILED` -- that masking was `DEF-31`. Each
# owes a user-facing sentence in `backend/app/ui/app.js`, and
# `test_ui_generate.py`'s census moves by exactly this many, amended and never
# weakened.

#: `0101` decision 5, and the guard it moves into the product. An **approved**
#: set is already stored and the request did not say `replace`. Raised before
#: the provider is resolved and before any call is spent -- which is the whole
#: reason the flag is worth having. `backend/eval/extraction.py:82` carries
#: the same guard with the reasoning attached: *"a guard that only fires there
#: protects the operator's approval and not their money."* Both halves apply
#: to a person clicking a button: an accidental re-draft costs a model call
#: **and** destroys a set they had read and accepted.
ERR_REQUIREMENTS_APPROVED_EXISTS = "ERR_REQUIREMENTS_APPROVED_EXISTS"

#: No provider is configured. Distinct from the one `/generate` and `/verify`
#: emit for the same situation, on `0035` decision 5's reasoning: the
#: situation is the same shape, the surface is not, and a client switching on
#: the code should be able to tell which one answered.
ERR_REQUIREMENTS_NOT_CONFIGURED = "ERR_REQUIREMENTS_NOT_CONFIGURED"

#: The endpoint failed. Kept apart from the one below for the reason
#: `generate_structured` gives: a provider that is down is a different failure
#: from a model that answers badly, and collapsing them sends the engineer
#: looking in the wrong place.
ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE = "ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE"

#: The model did not return a valid requirement list inside the retry budget
#: (`STRUCTURED_MAX_ATTEMPTS`). No object is stored and the previous document,
#: if any, is untouched -- `write_draft` is never reached.
ERR_REQUIREMENTS_INVALID_DRAFT = "ERR_REQUIREMENTS_INVALID_DRAFT"


# --- What the formalization task can fail with (`P14-G`, `0113` decision 7) --
#
# **Named for the surface, not the situation** (`0035` decision 5, `0113`
# decision 7): three of the four below describe a situation `/requirements/
# extract` can also be in, and a client switching on a code must be able to
# tell which operation answered. `ERR_REQUIREMENTS_APPROVED_EXISTS` is the
# deliberate exception -- it is **reused** rather than duplicated, because the
# situation *and* the surface are the same one `0101` decision 5 built it for:
# an approved set is stored and the request did not ask to replace it.
#
# Each owes a user-facing sentence in `backend/app/ui/app.js`, and
# `test_ui_generate.py`'s census moves by exactly this many, amended and never
# weakened.

#: There is nothing to formalize. Either no requirement set has been drafted,
#: or the stored one is unreadable, or every requirement in it is marked
#: `formalizable: false`. All three are one refusal because all three mean the
#: same thing to the person who pressed the button, and all three are decided
#: **before the provider is resolved** so none of them costs a call.
ERR_FORMALIZE_NO_REQUIREMENTS = "ERR_FORMALIZE_NO_REQUIREMENTS"

#: No provider is configured. Distinct from `/generate`'s, `/verify`'s and
#: `/requirements/extract`'s for the same situation, on `0035` decision 5's
#: reasoning.
ERR_FORMALIZE_NOT_CONFIGURED = "ERR_FORMALIZE_NOT_CONFIGURED"

#: The endpoint failed. Kept apart from the one below for the reason
#: `generate_structured` gives: a provider that is down is a different failure
#: from a model that answers badly.
ERR_FORMALIZE_PROVIDER_UNAVAILABLE = "ERR_FORMALIZE_PROVIDER_UNAVAILABLE"

#: The model did not return valid formal properties inside the retry budget --
#: which here covers the **shape check** as well as the reply schema (`0113`
#: decision 5): a malformed temporal-logic expression, or one naming an
#: identifier absent from the code the drafter was shown, is fed back through
#: the same bounded budget. Nothing is stored and the previous document is
#: untouched: `write_draft` is never reached.
ERR_FORMALIZE_INVALID_DRAFT = "ERR_FORMALIZE_INVALID_DRAFT"

#: The budget could not fit a FIXED section -- the untrusted-content
#: declaration (`agent_instructions`) or the request (`user_prompt`) -- so
#: **nothing was sent** (`0125` decision 1, carried to this caller by `0171`
#: decision 5; `P16M10-01`). `ERR_GENERATE_BUDGET_TOO_SMALL`'s twin one
#: surface over, on `0035` decision 5's reasoning. Decided from the bundle's
#: own accounting before the provider is called, so it costs no call, and
#: the stored document is untouched because `write_draft` is never reached.
ERR_FORMALIZE_BUDGET_TOO_SMALL = "ERR_FORMALIZE_BUDGET_TOO_SMALL"


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/RequirementsExtractRequest.schema.json` when that file is
# regenerated from the model, so it describes the contract and not the
# reasoning. The reasoning is `0094` decision 5 and `0101` decision 5: there
# is deliberately no `source` field, because `source` is stamped by the task
# from the job's own id and a body that could carry it would let the caller
# name an origin the tool did not give it.
class RequirementsExtractRequest(BaseModel):
    """The body of `POST /requirements/extract`. Free text in, a drafted set out."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The specification prose. **Untrusted content** -- the extractor frames
    #: it between marker lines and the system prompt's untrusted-content
    #: declaration is what actually governs it.
    text: str = Field(min_length=1)

    #: Overwrite a set that has already been approved. False by default, so
    #: the ordinary path cannot destroy an approval by accident.
    replace: bool = False

    @field_validator("text")
    @classmethod
    def _text_is_not_only_whitespace(cls, value: str) -> str:
        """Whitespace-only text is refused at the boundary, not in the task.

        `extract_requirements` raises `ValueError` for it, which inside a job
        would arrive as the blanket `ERR_JOB_FAILED` after a row had been
        created and queued. A `422` at the moment the body is sent says the
        same thing sooner and costs no row.
        """
        if not value.strip():
            raise ValueError("the specification text is empty")
        return value


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/RequirementsFormalizeRequest.schema.json`, so it describes
# the contract and not the reasoning. The reasoning is `0113` decisions 2 and 4:
# the body carries the **selection**, not the text, because the requirements
# come from the stored document and a body that could name them would let a
# caller formalize something the server never drafted. The four selection
# fields mirror `GenerateRequest`'s exactly, because they are the four
# `build_prompt_payload` takes and this block adds no second selection path
# (`0032` decision 3).
class RequirementsFormalizeRequest(BaseModel):
    """The body of `POST /requirements/formalize`. Selects the code the drafter is shown."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Restrict the default pool to one ingested project. Ignored when
    #: `node_ids` is given, since a selection already names its own scope.
    project: str | None = None

    #: The engineer's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The active total token budget. Omitted, it resolves through
    #: AUTOMATIONAI_CONTEXT_BUDGET and then a documented constant.
    budget: int | None = Field(default=None, gt=0)

    #: Overwrite a set that has already been approved. False by default, so
    #: the ordinary path cannot destroy an approval by accident. Formalizing
    #: always stores a **draft**, so an approved set must be re-approved
    #: afterwards through POST /requirements.
    replace: bool = False


class RequirementsFailure(ExecutorError):
    """An extraction failure carrying a code the job row can be read by.

    `executor.py` writes `exc.code` for an `ExecutorError` and the blanket
    `ERR_JOB_FAILED` for anything else. `GenerateFailure` and `VerifyFailure`
    are the same class one route over, and all three are deliberately separate
    types: a client should be able to tell which surface failed.
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class JobSubmitter(Protocol):
    """The one method of `JobExecutor` this module needs to touch."""

    async def submit(self, task_name: str, payload: BaseModel) -> str: ...


# Bound by backend.app.main at import, mirroring routes/verify.py.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


def approved_already() -> bool:
    """Whether an **approved** requirement set is already stored.

    Never raises, and the two forgiven failures are deliberate -- this is
    `backend/eval/extraction.py:approved_already` moved into the product, with
    its reasoning intact. Absent is not approved. **Unreadable is not approved
    either**: refusing to replace a document nothing can parse would leave the
    engineer with a file they cannot fix from the page and cannot get past.

    The refusal it feeds is made **before any call is spent**, which is what
    makes `replace` worth having. A flag checked after the reply arrived would
    protect the file and not the money.
    """
    try:
        return read_document().approval is ApprovalState.APPROVED
    except (RequirementsNotFoundError, RequirementsDocumentError):
        return False


async def requirements_extract_task(
    ctx: JobContext, payload: RequirementsExtractRequest
) -> str | None:
    """Draft a requirement set from free text and store it for review.

    **Returns `None`, and that is the design rather than an omission**
    (`0101` decision 3). `verify_task` returns a `result_ref` because a report
    is per-job; a drafted set is not -- it lands at the fixed key, and the
    page reads it with `GET /requirements` once the row reaches `succeeded`.
    The task signature already permits it (`str | None`).

    A job may be re-run after a crash-recovery lease reclaim
    (`JobContext.attempt`), and for this task that means a **duplicate model
    call** -- on a metered endpoint, real money. `0032` decision 4 records
    that and leaves the reclaim in place; suppressing it per-task is a change
    to a queue surface this block does not own.
    """
    # First, before the provider is resolved and before anything is spent.
    # `0101` decision 5: the guard that only fires after the reply protects
    # the operator's approval and not their money.
    await ctx.report_progress(0.05, "Checking the stored requirement set")
    if not payload.replace and approved_already():
        # The FACT, and no advice. `app.js`'s `explainCode` composes this
        # message with the code's `ERROR_HELP` sentence, so a message that
        # restates the guidance reaches the reader as the same instruction
        # twice -- which is what the `P13-H` drill saw on screen and no unit
        # test could see, because the tests assert the code and the page
        # composes the prose. Every other backend message in this product is
        # a technical detail for the same reason; the table is where the
        # "what to do about it" lives (`0042` decision 2).
        raise RequirementsFailure(
            ERR_REQUIREMENTS_APPROVED_EXISTS,
            "the stored requirement set is approved, and this request did "
            "not ask to replace it",
        )

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Resolving the configured model")
    try:
        provider = resolve_provider()
    except ProviderNotConfiguredError as exc:
        raise RequirementsFailure(ERR_REQUIREMENTS_NOT_CONFIGURED, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.35, "Asking the model to draft the requirements")
    try:
        # `draft_requirements` extracts and then writes, which is exactly this
        # step: the model drafts, and the draft lands where a person can edit
        # it. `source` is supplied here and never by the caller.
        #
        # The write inside it is a small atomic replace of one fixed-key file
        # and is not moved to a thread: it is the same blocking call
        # `routes/config.py` makes on the request path for the sibling store.
        await draft_requirements(
            provider, payload.text, source=extraction_source(ctx.job_id)
        )
    except ProviderNotConfiguredError as exc:
        raise RequirementsFailure(ERR_REQUIREMENTS_NOT_CONFIGURED, str(exc)) from exc
    except ProviderError as exc:
        raise RequirementsFailure(
            ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE, str(exc)
        ) from exc
    except StructuredOutputError as exc:
        raise RequirementsFailure(ERR_REQUIREMENTS_INVALID_DRAFT, str(exc)) from exc

    await ctx.report_progress(0.95, "Storing the drafted requirements")
    return None


@router.post(
    "/requirements/extract",
    response_model=JobModel,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_requirements_extraction(
    request: RequirementsExtractRequest,
) -> JobModel:
    """Trigger an extraction job. `POST /verify`'s shape exactly."""
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(REQUIREMENTS_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


async def requirements_formalize_task(
    ctx: JobContext, payload: RequirementsFormalizeRequest
) -> str | None:
    """Draft a formal property for each formalizable requirement.

    **Returns `None`**, for the reason `requirements_extract_task` returns
    `None` (`0101` decision 3, `P14-G` D-8): a drafted set is not per-job, it
    lands at the fixed key, and the page reads it with `GET /requirements` once
    the row reaches `succeeded`.

    **The order of the first three steps is the design.** Every refusal that
    can be decided from stored state is made before `resolve_provider`, so none
    of them costs a model call -- `0101` decision 5's rule that *"a guard that
    only fires there protects the operator's approval and not their money"*,
    applied to all of them and not only to `replace`.

    **What lands is always a draft** (`0113` decision 4). `write_draft`
    replaces whatever was there, including an approved set, and the replacement
    is a draft -- so formalizing an approved document returns it to draft and
    the engineer must read the new properties and re-approve through
    `POST /requirements`. That is `BLUEPRINT_V2_5.md` section 9.2's human
    review step falling out of machinery that already existed, and it is why
    `write_reviewed` is not called here and still has exactly one caller.
    """
    # First, before the provider is resolved and before anything is spent.
    await ctx.report_progress(0.05, "Checking the stored requirement set")
    if not payload.replace and approved_already():
        # The FACT, and no advice -- `0042` decision 2, and the same message
        # discipline the extraction task above records at length.
        raise RequirementsFailure(
            ERR_REQUIREMENTS_APPROVED_EXISTS,
            "the stored requirement set is approved, and this request did "
            "not ask to replace it",
        )

    try:
        document = read_document()
    except (RequirementsNotFoundError, RequirementsDocumentError) as exc:
        raise RequirementsFailure(ERR_FORMALIZE_NO_REQUIREMENTS, str(exc)) from exc

    if not formalizable_requirements(document.requirements):
        # `formalizable`'s first consumer in the product (`0094` decision 5,
        # `0113` consequences). The extractor's judgement that no formal
        # statement is possible is honoured rather than re-litigated: a set of
        # requirements none of which can be formalized has nothing to ask about.
        raise RequirementsFailure(
            ERR_FORMALIZE_NO_REQUIREMENTS,
            "no requirement in the stored set is marked formalizable, so "
            "there is nothing to write a formal property for",
        )

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Resolving the configured model")
    try:
        provider = resolve_provider()
    except ProviderNotConfiguredError as exc:
        raise RequirementsFailure(ERR_FORMALIZE_NOT_CONFIGURED, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.3, "Selecting context from the graph")
    # Blocking -- the store's reads are blocking SQLite and the assembly opens
    # source files -- so it goes to the threadpool exactly as `generate_task`
    # runs it. `build_prompt_payload` is *"the single place that decides what a
    # model is shown"* (`0032` decision 3) and every path it takes into the
    # filesystem goes through `resolve_readable_source` (`0030` decision 1);
    # this block calls it and adds no second selection path. `select_pool`
    # reads `GraphStore.query` and `.subgraph`, both already public and already
    # frozen, so lane L1 is read and never written.
    prompt_payload = await run_in_threadpool(
        build_prompt_payload,
        get_graph_store(),
        project=payload.project,
        node_ids=payload.node_ids,
        strategy=payload.strategy,
        budget=payload.budget,
        instructions=render_formalize_prompt(),
        prompt=build_formalization_prompt(
            formalizable_requirements(document.requirements)
        ),
    )

    # `0125` decision 1 at this caller (`0171` decision 5, `P16M10-01`): the
    # declaration is delivered or nothing is sent. Both FIXED chunks are
    # always offered on this path (`instructions` is always rendered and the
    # formalization prompt is never empty for a formalizable set), so a
    # non-empty `excluded` on either means exactly one thing: the budget
    # could not fit it. Checked before the provider call, so the failure
    # reports under the phase whose name says what it was doing (`0045`
    # decision 2). The env var's name stays out of the message: `0069`
    # decision 6 -- the packaged product cannot receive it, and the
    # request's `budget` field outranks it everywhere.
    try:
        require_fixed_sections_delivered(prompt_payload.bundle)
    except FixedSectionExcludedError as exc:
        raise RequirementsFailure(
            ERR_FORMALIZE_BUDGET_TOO_SMALL,
            f"{exc}; raise the request's budget field or leave it unset for "
            "the default",
        ) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.45, "Asking the model to draft the properties")
    try:
        drafted = await formalize_requirements(
            provider,
            document,
            system=prompt_payload.system,
            prompt=prompt_payload.prompt,
        )
    except ProviderNotConfiguredError as exc:
        raise RequirementsFailure(ERR_FORMALIZE_NOT_CONFIGURED, str(exc)) from exc
    except ProviderError as exc:
        raise RequirementsFailure(
            ERR_FORMALIZE_PROVIDER_UNAVAILABLE, str(exc)
        ) from exc
    except StructuredOutputError as exc:
        raise RequirementsFailure(ERR_FORMALIZE_INVALID_DRAFT, str(exc)) from exc

    await ctx.report_progress(0.95, "Storing the drafted properties")
    # The same small atomic replace of one fixed-key file the extraction task
    # makes, and not moved to a thread for the same reason.
    write_draft(drafted)
    return None


@router.post(
    "/requirements/formalize",
    response_model=JobModel,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_requirements_formalization(
    request: RequirementsFormalizeRequest,
) -> JobModel:
    """Trigger a formalization job. `POST /requirements/extract`'s shape exactly."""
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    job_id = await _executor.submit(FORMALIZE_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get("/requirements", response_model=RequirementSet)
async def read_requirements() -> RequirementSet:
    """The stored requirement set, whatever its approval state.

    The two refusals are separated by code and not by status, so a page can
    tell "nothing has been drafted yet" -- an ordinary opening state -- from
    "the file on disk is not a requirement set", which needs a person.
    """
    try:
        return read_document()
    except RequirementsNotFoundError as exc:
        raise APIException(
            code=ERR_REQUIREMENTS_NOT_FOUND,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except RequirementsDocumentError as exc:
        raise APIException(
            code=ERR_REQUIREMENTS_UNREADABLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc


@router.post("/requirements", response_model=RequirementSet)
async def replace_requirements(request: RequirementSet) -> RequirementSet:
    """Replace the stored document with the one the engineer reviewed.

    **This is the only operation in the product that may store an approved
    set**, and `0101` decision 4 is what makes that safe rather than a hole:
    `write_draft` is untouched and still refuses approval, so it remains
    impossible for a model reply to arrive approved however the extraction was
    triggered. What reaches `write_reviewed` came through this route, which is
    behind the session token, and the only thing that reaches this route is a
    person acting on the served page.

    The body is echoed back rather than re-read from disk. The write is a
    total, atomic replacement of one fixed-key file, so what was validated
    here and what the store now holds are the same document -- and re-reading
    would report a *different* failure (an unreadable file) from an operation
    that had already succeeded.
    """
    write_reviewed(request)
    return request
