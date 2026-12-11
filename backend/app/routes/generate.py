"""Generate route: graph-selected context through a model and back (`0032`).

Until this block the route created a job row and discarded its payload, and the
row was never run: it called `JobStore.create_job_async` directly rather than
entering the queue, so nothing ever leased it. "Through the executor" in
`PROGRESS.md:87` is the whole substance of `P2-D`.

The queue is entered exactly as `0007` requires and `routes/ingest.py`
demonstrates -- through `JobExecutor.submit`, which calls
`JobStore.create_job_async` itself (`executor.py:543-547`) and passes
`task_name` positionally as `job_type`. The task name equals `"generate"`, the
string the stub already emitted, so the frozen `202`/`Job` envelope is emitted
byte-identically before and after.

This is the first module in the product where project source text leaves the
machine. Two safety properties therefore live here rather than being assumed:
every path to the filesystem goes through `build_prompt_payload`, which is the
one assembly path and reuses `0030` decision 1's containment guard; and the
untrusted-content declaration (`0031` decision 5) arrives as the system prompt,
with the engineer's request delimited separately from project content, which is
what `backend/prompts/generate_st.md` promises the model.
"""

import json
import logging
import os
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from backend.app.apply import (
    BACKUP_DIRNAME,
    ApplyError,
    ProjectWriteError,
    UnknownProjectError,
    apply_generated_code,
    check_project_is_indexed,
    write_into_project,
)
from backend.app.config_store import read_config
from backend.app.context.budget import Chunk, SectionName
from backend.app.context.sources import (
    DEFAULT_STRATEGY,
    PromptPayload,
    SelectionStrategy,
    build_prompt_payload,
)
from backend.app.graph.store import GraphStore
from backend.app.diff import GeneratedDiff, diff_apply_result
from backend.app.errors import APIException
from backend.app.executor import ExecutorError, JobContext
from backend.app.graph.project_walk import ProjectPathRejectedError
from backend.app.graph.runtime import get_graph_store
from backend.app.jobs import JobModel, job_store, resolve_data_dir
from backend.app.llm.provider import (
    LLMProvider,
    ProviderError,
    ProviderNotConfiguredError,
    build_provider,
)
from backend.app.llm.structured import (
    GeneratedCode,
    StructuredOutputError,
    generate_structured,
)
from backend.app.rule_reader import generate_st_system_prompt
from backend.app.parsers.serializer_twincat import SerializerError
from backend.app.repair.coordinator import repair_enabled, run_repair_loop
from backend.app.repair.models import RepairTrace
from backend.app.repair.store import (
    LOOP_STARTED_KEY,
    mark_loop_started,
    read_trace,
    write_trace,
)

router = APIRouter(tags=["generate"])

#: Used for exactly two lines, both in `generate_task`: a repair trace that
#: could not be written, and the placeholder witnessing that the loop started
#: that could not be written either. See `generate_task` for why neither
#: failure may reach the job row.
logger = logging.getLogger("automationai.backend")

#: Registered on the executor by `backend.app.main`. Must equal the `job_type`
#: the row should carry, because `submit` passes it positionally as `job_type`
#: (`executor.py:543-547`). `"generate"` is what the stub emitted, so the
#: envelope does not move.
GENERATE_TASK_NAME = "generate"

#: Where a validated answer is stored, under the same per-user data directory
#: that holds the jobs database. A file rather than a process-local dict: the
#: job row is durable and the caller polls asynchronously, so an in-memory
#: result is lost on restart while the row advertising it survives -- a row
#: that lies (`0032` decision 1).
RESULT_DIRNAME = "generated"

#: The `result_ref` form, following the one shape this repository already uses
#: (`routes/jobs.py:42`'s `ref://dummy-results/{job_id}`).
RESULT_REF_PREFIX = "ref://generated-code/"

# `0032` decision 5. Three codes rather than two: `0029` decision 4 requires a
# typed error naming exactly what is missing, and "nothing is configured" and
# "the endpoint is down" are different things a user has to do something
# different about -- the distinction `provider.py:208-214` already draws in
# prose. `ErrorEnvelope.code` is an unconstrained string with no enum (`0030`
# decision 6), so these break no frozen contract. They are deliberately NOT
# added to `executor.JOB_ERROR_CODES`, which is that module's own closed set
# and is pinned to six `ERR_JOB_*` members by
# `test_executor_contract.py:166-167`.
ERR_NOT_CONFIGURED = "ERR_GENERATE_NOT_CONFIGURED"
ERR_PROVIDER_UNAVAILABLE = "ERR_GENERATE_PROVIDER_UNAVAILABLE"
ERR_INVALID_ANSWER = "ERR_GENERATE_INVALID_ANSWER"

# `0125` decision 2, closing P15D-04 (safety-critical per `0031` decision 5).
# A budget that cannot fit a FIXED section fails the job typed BEFORE any
# provider call: the untrusted-content declaration is delivered or nothing is
# sent. Job-level rather than route-level because `resolve_total_budget`
# reads the environment at execution time inside the task -- a route
# pre-check would duplicate the arithmetic and could drift from the one place
# that decides what a model is shown (`0032` decision 3).
ERR_BUDGET_TOO_SMALL = "ERR_GENERATE_BUDGET_TOO_SMALL"

ERR_JOB_NOT_FOUND = "ERR_GENERATE_JOB_NOT_FOUND"
ERR_RESULT_NOT_READY = "ERR_GENERATE_RESULT_NOT_READY"
ERR_RESULT_MISSING = "ERR_GENERATE_RESULT_MISSING"

# `P16R-F`, closing `P16M4-02` and intake C9 on `P15R-G`'s exact precedent.
# Bytes are stored at this row's address and this backend cannot read them --
# a torn file, one that is not UTF-8, JSON that is not an object, or an object
# that is not a `GeneratedCode`. `500` is the code for a failure the product
# did not see coming, and an answer the store wrote but cannot read back is
# one it *can* see coming and name. A `404` by code like the three above
# (`0032` decision 1).
#
# **Minted here and absent from `contracts/openapi.json`**, exactly as
# `ERR_VERIFY_REPORT_UNREADABLE` has been since `P15R-G`: `ErrorEnvelope.code`
# is an unconstrained string with no enum (`0030` decision 6), so this breaks
# no frozen contract. `P16R-O` writes it into the document (`0161` D17).
ERR_RESULT_UNREADABLE = "ERR_GENERATE_RESULT_UNREADABLE"

# `0075` decision 1. Carried on the **422 the route already declares**, not a
# new status: a `400` or `404` here would have to be added to
# `contracts/openapi.json` and to `test_envelope_freeze.py`'s exactly-pinned
# `with_400` set, and this block's brief halts on a contracts change. `422`
# is already declared on every body-taking operation and is what
# "unprocessable" means here -- the body parses and is then not actionable.
ERR_UNKNOWN_PROJECT = "ERR_GENERATE_UNKNOWN_PROJECT"

# `0035` decision 5. The diff endpoint reuses the three codes above rather
# than coining its own, which is the opposite of `routes/context.py:27-33`'s
# choice and deliberately so: that precedent applies where a *different*
# concept would otherwise borrow a misdescribing name, whereas these are
# literally the same job lookup on the same job type raised from this same
# module, and a client switching on the code should see what it already sees
# from `/generate/{job_id}/result`. Only the situations peculiar to producing
# a diff get new values.
#
# All three are `404`s: `422` is pinned to body-taking POST operations and the
# `400` set to a closed list of POST routes pinned exactly in
# `test_envelope_freeze.py` -- no numeral or line number here, because a count
# restated in prose is how this comment was carried forward false once already
# (finding P15B-11, trued at `P15R-H`) -- so a read endpoint has neither
# available and separates its refusals by error code instead (`0032`
# decision 1). `ErrorEnvelope.code` is an unconstrained
# string with no enum, so a distinct value breaks no frozen contract (`0030`
# decision 6).
ERR_DIFF_NO_PROJECT = "ERR_DIFF_NO_PROJECT"
ERR_DIFF_NOT_PRODUCIBLE = "ERR_DIFF_NOT_PRODUCIBLE"
ERR_DIFF_PATH_REJECTED = "ERR_DIFF_PATH_REJECTED"

# `0038` decision 5. The apply route follows the diff route's envelope
# exactly: the three job-lookup codes above are reused unchanged, and the
# situations peculiar to applying get their own values. All are `404`s -- a
# `409` for the confirmation mismatch would fire the declared-status-set pin
# and a `400` the two-route `400` pin (`test_envelope_freeze.py:501`,
# `:575-576`); both are tripwires whose answer is a record, and `0038`
# confirms the `404`-by-code pattern instead of tripping either.
ERR_APPLY_NO_PROJECT = "ERR_APPLY_NO_PROJECT"
ERR_APPLY_NOT_PRODUCIBLE = "ERR_APPLY_NOT_PRODUCIBLE"
ERR_APPLY_PATH_REJECTED = "ERR_APPLY_PATH_REJECTED"
ERR_APPLY_CONFIRMATION_MISMATCH = "ERR_APPLY_CONFIRMATION_MISMATCH"
ERR_APPLY_WRITE_FAILED = "ERR_APPLY_WRITE_FAILED"

# `0102` decision 2's trace address, `0103` decision 3's correction to it, and
# `0104`'s completion of both. The fourth member of the `/generate/{job_id}`
# family, so `ERR_GENERATE_JOB_NOT_FOUND` above is **reused** for the job lookup
# exactly as the diff and apply endpoints reuse it -- the same lookup on the same
# job type raised from this same module (`0035` decision 5). Only the situations
# peculiar to the trace get new values, and there are **three** of those.
#
# **The row is still not the witness. The FILE is** (`0104` decision 2), and
# that is what made the third refusal reachable. `0102` decision 2 asked for it
# -- *the row names a trace no longer on disk* -- and `0103` decision 3 found it
# unreachable and said why: `repair.store.write_trace` returns no ref precisely
# so no row advertises something no address resolves (`0097` decision 1), and
# `JobModel` carries one reference field already spent on the `GeneratedCode`,
# so *the loop never ran* and *the trace was lost* were a single observable
# covering two states. Declaring a code for the second then would have been a
# control that
# exists in a document and not in the machine -- the failure `0026` decision 8
# named. `P13-H3` gives the trace a witness instead of declaring the code over
# a machine that could not make the distinction.
#
# `repair.store.mark_loop_started` writes a placeholder into the path the trace
# will occupy before the loop runs, so the file's SHAPE carries three states:
#
#   no file              the loop never ran          ERR_REPAIR_TRACE_NOT_FOUND
#   placeholder          it ran; the trace was lost  ERR_REPAIR_TRACE_INCOMPLETE
#   valid RepairTrace    it ran and was stored       200
#   anything else        stored, unreadable          ERR_REPAIR_TRACE_UNREADABLE
#
# The fourth is `0103` decision 3's open case, settled here on the reasoning
# `routes/requirements.py` already carries for `ERR_REQUIREMENTS_UNREADABLE`:
# `500` is `unhandled_exception_handler`'s envelope, the code the product emits
# when it did *not* see the failure coming, and a stored file that will not parse
# is a refusal this module makes deliberately, by name, with a message an
# engineer can act on.
#
# **The accepted gap** (`0104` decision 1): if the filesystem itself is what
# failed, the placeholder cannot be written either and that job still reads as
# *the loop never ran*. Logged, bounded to one circumstance, and smaller than the
# untruth it replaces, which was unbounded.
#
# All four are `404`s told apart by code, for the reason the three above give.
ERR_REPAIR_TRACE_NOT_FOUND = "ERR_REPAIR_TRACE_NOT_FOUND"
ERR_REPAIR_TRACE_INCOMPLETE = "ERR_REPAIR_TRACE_INCOMPLETE"
ERR_REPAIR_TRACE_UNREADABLE = "ERR_REPAIR_TRACE_UNREADABLE"

# --- Provider configuration (`0032` decision 2) -----------------------------
LLM_PROVIDER_ENV = "AUTOMATIONAI_LLM_PROVIDER"
LLM_MODEL_ENV = "AUTOMATIONAI_LLM_MODEL"
LLM_ENDPOINT_ENV = "AUTOMATIONAI_LLM_ENDPOINT"
LLM_CREDENTIAL_ENV = "AUTOMATIONAI_LLM_CREDENTIAL"
LLM_CONTEXT_LENGTH_ENV = "AUTOMATIONAI_LLM_CONTEXT_LENGTH"

PROVIDER_ANTHROPIC_CLI = "anthropic_cli"
PROVIDER_OPENAI_COMPATIBLE = "openai_compatible"
PROVIDER_OLLAMA = "ollama"
PROVIDER_GEMINI = "gemini"
PROVIDER_ANTHROPIC = "anthropic"
PROVIDER_OPENAI = "openai"
PROVIDER_DEEPSEEK = "deepseek"

KNOWN_LLM_PROVIDERS = (
    PROVIDER_ANTHROPIC_CLI,
    PROVIDER_OPENAI_COMPATIBLE,
    PROVIDER_OLLAMA,
    PROVIDER_GEMINI,
    PROVIDER_ANTHROPIC,
    PROVIDER_OPENAI,
    PROVIDER_DEEPSEEK,
)

#: The installed Claude CLI, per the operator's answer at this block's gate.
#: It stores no credential of the user's -- the tool owns its own sign-in --
#: but it needs internet and cannot work air-gapped, which is why the other
#: transport stays reachable.
DEFAULT_PROVIDER = PROVIDER_ANTHROPIC_CLI

#: `AnthropicCliProvider.build_argv` passes `--model` and `ModelProfile.model`
#: has no default, so a default profile cannot exist without naming one. Taken
#: from the `claude-api` skill's model table, not from memory (`0032`
#: decision 2).
DEFAULT_MODEL = "claude-opus-5"
DEFAULT_CONTEXT_LENGTH = 1_000_000


# NOTE: this class's docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/GenerateRequest.schema.json` when that file is regenerated
# from the model, so it describes the contract and not the reasoning. The
# reasoning: the field list deliberately mirrors `ContextPreviewRequest` so the
# preview a user ran and the generation they then request are expressed in the
# same terms. There is no `instructions` field, and that is the one deliberate
# difference: the agent's system prompt is the product's, not the caller's, and
# a caller who could supply it could replace the untrusted-content declaration
# `0031` decision 5 requires. `prompt` is required and non-empty because,
# unlike a preview, a generation with no question is meaningless.
class GenerateRequest(BaseModel):
    """The body of `POST /generate`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Restrict the default pool to one ingested project. Ignored when
    #: `node_ids` is given, since a selection already names its own scope.
    project: str | None = None

    #: The user's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The active total token budget. Omitted, it resolves through
    #: AUTOMATIONAI_CONTEXT_BUDGET and then a documented constant.
    budget: int | None = Field(default=None, gt=0)

    #: The engineer's request. Required: a generation with no question is
    #: meaningless.
    prompt: str = Field(min_length=1)


class GenerateFailure(ExecutorError):
    """A generation failure carrying a code the job row can be read by.

    `executor.py:656-662` writes `exc.code` for an `ExecutorError` and
    `ERR_JOB_FAILED` for anything else, so without this the two failure modes
    `generate_structured` deliberately keeps apart -- an endpoint that is down
    versus a model that answers badly -- would arrive at the caller as the same
    opaque code.
    """

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class JobSubmitter(Protocol):
    """The one method of `JobExecutor` this module needs to touch."""

    async def submit(self, task_name: str, payload: BaseModel) -> str:
        ...


# Bound by backend.app.main at import, mirroring routes/ingest.py.
_executor: JobSubmitter | None = None


def register_executor(executor: JobSubmitter) -> None:
    """Bind the executor this route submits to."""
    global _executor
    _executor = executor


# --- The three configuration layers (`0090` decision 3) --------------------
#
# Environment, then the saved file, then a documented constant -- resolved
# PER VALUE, so a saved `model` still applies when only
# AUTOMATIONAI_LLM_ENDPOINT is set in the environment.
#
# `0032` decision 2 froze the environment as the configuration mechanism and
# explicitly rejected a settings endpoint for it. This does not overturn it:
# the new layer sits BENEATH the environment, so nothing that works today
# changes behaviour and no test that sets one of these variables moves.
#
# Reporting the winning source is a requirement rather than decoration
# (`0090` decision 3, Q-B at `P13-B`'s gate). Without it, someone who once set
# AUTOMATIONAI_LLM_MODEL in Windows changes it in the page and sees nothing
# happen, with nothing anywhere saying why -- `DEF-34`'s principle, and the
# same display-that-lies `0075` decision 4 declined by name.
SOURCE_ENVIRONMENT = "environment"
SOURCE_SAVED = "saved"
SOURCE_DEFAULT = "default"

#: For a value with no documented constant -- `endpoint` and
#: `credential_name`. Reporting `default` for a value that is null would be
#: the same class of untruth the display requirement exists to prevent.
SOURCE_UNSET = "unset"


@dataclass(frozen=True)
class ResolvedLlmSettings:
    """The five provider values in force, and where each one came from.

    `sources` is keyed by the field names above it, and every value is one of
    the four `SOURCE_*` constants. `GET /config/llm` serialises this; nothing
    else in the product needs it, and `resolve_provider()` below reads the
    values and ignores the sources.
    """

    provider: str
    model: str
    endpoint: str | None
    credential_name: str | None
    context_length: int
    sources: dict[str, str]


def _resolve_text(
    env_name: str, saved: str | None, default: str | None
) -> tuple[str | None, str]:
    """One string value across the three layers, with its winning source."""
    from_env = os.environ.get(env_name, "").strip()
    if from_env:
        return from_env, SOURCE_ENVIRONMENT
    from_file = (saved or "").strip()
    if from_file:
        return from_file, SOURCE_SAVED
    if default is None:
        return None, SOURCE_UNSET
    return default, SOURCE_DEFAULT


def _resolve_required_text(
    env_name: str, saved: str | None, default: str
) -> tuple[str, str]:
    """`_resolve_text` for a value that has a documented constant."""
    value, source = _resolve_text(env_name, saved, default)
    # Unreachable while `default` is non-empty; written out rather than
    # asserted so a later edit that empties a default degrades to the
    # constant instead of typing a `None` as a `str`.
    return value if value is not None else default, source


def _coerce_context_length(value: object) -> int | None:
    """A positive int, or `None` if the value is absent or malformed.

    An unparseable or non-positive value is ignored rather than raised on,
    following `resolve_total_budget` (`budget.py:202-223`) for the same reason
    recorded there: a malformed setting should not make the feature
    unreachable when a documented fallback exists.
    """
    if value is None:
        return None
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


def _resolve_context_length(saved: int | None) -> tuple[int, str]:
    """`ModelProfile.context_length`, and where it came from.

    A malformed *environment* value now falls through to the saved layer and
    then to the constant, where before it fell straight to the constant. With
    nothing saved the two are byte-identical, which is why
    `test_an_unparseable_context_length_falls_back_rather_than_raising`
    needed no edit (`0090` decision 3).
    """
    from_env = _coerce_context_length(os.environ.get(LLM_CONTEXT_LENGTH_ENV))
    if from_env is not None:
        return from_env, SOURCE_ENVIRONMENT
    from_file = _coerce_context_length(saved)
    if from_file is not None:
        return from_file, SOURCE_SAVED
    return DEFAULT_CONTEXT_LENGTH, SOURCE_DEFAULT


def resolve_llm_settings() -> ResolvedLlmSettings:
    """The provider configuration in force, layer by layer.

    The saved file is read HERE and never at import (`0029` decision 4,
    `0032` decision 2). `conftest.py:14` sets AUTOMATIONAI_DATA_DIR at import
    time, which is the concrete reason that rule exists: a path captured at
    module scope would resolve against the wrong directory.

    No credential is read, resolved or reported on. `credential_name` is a
    name and nothing else (`0029` decision 1, `0090` decision 5).
    """
    saved = read_config()

    provider, provider_source = _resolve_required_text(
        LLM_PROVIDER_ENV, saved.provider, DEFAULT_PROVIDER
    )
    model, model_source = _resolve_required_text(
        LLM_MODEL_ENV, saved.model, DEFAULT_MODEL
    )
    endpoint, endpoint_source = _resolve_text(LLM_ENDPOINT_ENV, saved.endpoint, None)
    credential_name, credential_source = _resolve_text(
        LLM_CREDENTIAL_ENV, saved.credential_name, None
    )
    context_length, context_length_source = _resolve_context_length(
        saved.context_length
    )

    return ResolvedLlmSettings(
        provider=provider.lower(),
        model=model,
        endpoint=endpoint,
        credential_name=credential_name,
        context_length=context_length,
        sources={
            "provider": provider_source,
            "model": model_source,
            "endpoint": endpoint_source,
            "credential_name": credential_source,
            "context_length": context_length_source,
        },
    )


def resolve_provider() -> LLMProvider:
    """Build the configured provider, or raise naming what is missing.

    Called on the generation path and never at import, per `0029` decision 4:
    the backend starts normally with nothing configured and the error appears
    only when generation is actually requested. There is no fall-through to a
    stub or any canned response -- the one outcome that could let a user
    believe they received generated code when they did not. That named
    `MockLLM` until `P13-C` retired the module (`0091` decision 11); the
    guarantee is unchanged and is now simply true of a stub that no longer
    exists anywhere in the tree.

    No credential is read here. `OpenAICompatibleProvider` resolves one lazily
    from the DPAPI store by name, on first use (`0029` decision 1).

    Raises:
        ProviderNotConfiguredError: the provider name is unknown, or an
            OpenAI-compatible endpoint was selected without an address.
    """
    settings = resolve_llm_settings()
    return build_provider(
        settings.provider,
        model=settings.model,
        endpoint=settings.endpoint,
        credential_name=settings.credential_name,
        context_length=settings.context_length,
        source_layer=settings.sources["provider"],
        env_var_name=LLM_PROVIDER_ENV,
        endpoint_env_var_name=LLM_ENDPOINT_ENV,
    )


async def _assemble_generate_payload(
    payload: GenerateRequest,
    *,
    store: GraphStore | None = None,
) -> PromptPayload:
    """Assemble prompt payload with code graph selection + hybrid RAG manual chunks."""
    active_store = store if store is not None else get_graph_store()
    rag_chunks = await _retrieve_rag_chunks_if_present(
        active_store,
        prompt=payload.prompt,
        project=payload.project,
        node_ids=payload.node_ids,
    )
    return await run_in_threadpool(
        build_prompt_payload,
        active_store,
        project=payload.project,
        node_ids=payload.node_ids,
        strategy=payload.strategy,
        budget=payload.budget,
        instructions=generate_st_system_prompt(),
        prompt=payload.prompt,
        rag_chunks=rag_chunks,
    )


async def _retrieve_rag_chunks_if_present(
    store: GraphStore,
    *,
    prompt: str,
    project: str | None,
    node_ids: Sequence[str],
) -> list[Chunk]:
    """Pull bounded RAG chunks from ingested manuals via Tri-Modal Hybrid RRF."""
    try:
        from backend.app.manuals.store import ManualStore
        from backend.app.rag.hybrid import TriModalHybridRetriever

        manual_store = ManualStore(store)
        if not manual_store.list_manuals():
            return []
        retriever = TriModalHybridRetriever(store)
        result = await retriever.search(
            prompt,
            limit=6,
            project=project,
            seed_node_ids=node_ids,
            scope="manuals",
        )
        chunks: list[Chunk] = []
        for hit in result.hits:
            if hit.item_type != "manual_chunk":
                continue
            page_info = f" p.{hit.page_start}" if hit.page_start else ""
            sec_info = f" sec.{hit.section_number}" if hit.section_number else ""
            chunks.append(
                Chunk(
                    id=hit.item_id,
                    text=(
                        f"[Manual: {hit.source_path}{page_info}{sec_info} | "
                        f"{hit.title}]\n{hit.snippet}"
                    ),
                )
            )
        return chunks
    except Exception:
        return []


def result_path(job_id: str) -> Path:
    """Where this job's validated answer is stored."""
    return resolve_data_dir() / RESULT_DIRNAME / f"{job_id}.json"


def _write_result(job_id: str, answer: GeneratedCode) -> str:
    """Persist the answer and return the ref that names it. Blocking.

    **Written to a sibling and moved into place with `os.replace`, and the
    sibling is removed in a `finally`** (`P16R-F`, closing `P16M4-02`'s writer
    half and intake C29). This was the oldest producer under the data
    directory and one of the two that still wrote IN PLACE at 4.0.0, so the
    torn file the reader below could not name was one the product could leave
    by itself. The replace is atomic on Windows and POSIX alike; after it the
    sibling is gone and the unlink is a no-op.
    """
    path = result_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(answer.model_dump_json(), encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return f"{RESULT_REF_PREFIX}{job_id}"


def _read_result(path: Path) -> str:
    """Read a stored answer. Blocking."""
    return path.read_text(encoding="utf-8")


async def generate_task(ctx: JobContext, payload: GenerateRequest) -> str | None:
    """Select context, ask the model, validate the answer, store it.

    The returned string becomes the row's `result_ref`
    (`executor.py:680-686`), and `GET /generate/{job_id}/result` is what
    resolves it.

    A job may be re-run after a crash-recovery lease reclaim
    (`JobContext.attempt`), and for this task that means a **duplicate model
    call** -- on a metered endpoint, real money. `0032` decision 4 records
    that and leaves the reclaim in place: it is also what stops a crashed job
    sitting in `running` forever, and suppressing it per-task is a change to a
    queue surface this block does not own.

    **`started` is read first, before anything else happens**, because it is
    the origin of the repair loop's wall-clock deadline (`0097` decision 6b)
    and that deadline is derived from the *page's* patience, which began when
    this job was submitted. Measuring it from the start of the loop instead
    would let a job that spent 900 s generating run another 900 s repairing
    and be abandoned by the page at 1800 s -- the exact failure
    `BLUEPRINT_V2_5.md`:130's rule exists to prevent.
    """
    started = time.monotonic()
    await ctx.report_progress(0.05, "Resolving the configured model")
    # Mapped here rather than left to the executor's bare `except Exception`,
    # which writes the blanket ERR_JOB_FAILED -- that masking was `DEF-31`.
    # The mapping is duplicated at the generate call below deliberately, so a
    # resolve failure still reports at the phase whose name says what it was
    # doing (`0045` decision 2).
    try:
        provider = resolve_provider()
    except ProviderNotConfiguredError as exc:
        raise GenerateFailure(ERR_NOT_CONFIGURED, str(exc)) from exc

    await ctx.checkpoint()
    await ctx.report_progress(0.15, "Selecting context from the graph")

    # Blocking: the store's reads are blocking SQLite and the assembly opens
    # source files, exactly as `routes/context.py:93-103` runs the preview.
    #
    # `count_tokens` is deliberately NOT the live provider's counter. The
    # preview prices with `default_token_counter()`, and if generation priced
    # differently the two could select different chunks -- which is precisely
    # the drift `0032` decision 3 exists to prevent. `0029` made
    # `LLMProvider.count_tokens` "the single place that changes" when a real
    # tokenizer lands, so when one does it lands for both at once.
    payload_text = await _assemble_generate_payload(payload)

    # `0125` decision 1: the declaration is delivered or nothing is sent
    # (P15D-04). `assemble` funds the FIXED sections first and may report
    # that they do not fit ("it may not quietly drop them" -- budget.py's
    # own pass-1 contract); nothing read that report, so a small budget
    # stripped the untrusted-content declaration (`0031` decision 5) while
    # the untrusted project content still went out. Both FIXED chunks are
    # always offered on this path (`prompt` is min_length=1, `instructions`
    # is always rendered), so a non-empty `excluded` on either means exactly
    # one thing: the budget could not fit it. Checked here, before the
    # provider call, so the failure reports under the phase whose name says
    # what it was doing (`0045` decision 2).
    for fixed_name in (SectionName.AGENT_INSTRUCTIONS, SectionName.USER_PROMPT):
        fixed_section = next(
            (
                section
                for section in payload_text.bundle.sections
                if section.name == fixed_name.value
            ),
            None,
        )
        if fixed_section is not None and fixed_section.excluded:
            # The env var's name stays out of this message deliberately:
            # `0069` decision 6 -- the packaged product cannot receive it,
            # and the request's `budget` field outranks it everywhere.
            raise GenerateFailure(
                ERR_BUDGET_TOO_SMALL,
                f"the context budget of {payload_text.bundle.budget} tokens "
                f"cannot fit the {fixed_name.value} section, so nothing was "
                "sent to the model; raise the request's budget field or "
                "leave it unset for the default",
            )

    await ctx.checkpoint()
    await ctx.report_progress(0.35, "Asking the model")

    try:
        answer = await generate_structured(
            provider, payload_text.prompt, system=payload_text.system
        )
    except ProviderNotConfiguredError as exc:
        raise GenerateFailure(ERR_NOT_CONFIGURED, str(exc)) from exc
    except ProviderError as exc:
        raise GenerateFailure(ERR_PROVIDER_UNAVAILABLE, str(exc)) from exc
    except StructuredOutputError as exc:
        raise GenerateFailure(ERR_INVALID_ANSWER, str(exc)) from exc

    # The repair loop, and the whole of this block's change to this
    # function (`0097` decision 1, fact **F5**). It lives here rather than
    # behind a `/repair` job because `GET /generate/{job_id}/result` refuses
    # a job whose type is not `generate` and `/diff` and `/apply` reach the
    # answer through that same lookup -- so an answer stored under a repair
    # job could be fetched and could not be **applied**, and a second apply
    # path is a `run-block` section 5 halt rather than a minimal envelope
    # opening.
    #
    # **Off unless switched on** (`0097` decision 6a), and
    # `test_repair.py` proves that by counting calls rather than by reading
    # the constant: a regression that silently switched it on fails a test
    # instead of merely costing money.
    #
    # `run_repair_loop` does not raise for repair failures. Every in-loop
    # failure terminates the loop with `aborted` and a reason in the trace,
    # and this job still succeeds -- which is why no error code is coined
    # here and the `ERROR_HELP` census does not move. Cancellation is the
    # one exception (`P15R-B`, closing `0116` decision 7): `ctx` is threaded
    # in below and the loop checkpoints it at every iteration boundary, so a
    # `JobCancelled` propagates to `run()` exactly as from any other
    # checkpoint in this task -- the job ends `cancelled` and stores nothing.
    if repair_enabled():
        await ctx.checkpoint()
        await ctx.report_progress(0.6, "Checking and repairing the answer")
        # The witness (`0104` decision 2, `P13-H3`), written BEFORE the loop
        # runs and overwritten by the real trace below. It is what lets
        # `GET /generate/{job_id}/repair` tell "the loop never ran" from "it ran
        # and its trace was lost" -- two states nothing on this machine could
        # tell apart until this line existed, which is why `0103` decision 3
        # found that refusal unreachable.
        #
        # Wrapped exactly as the trace write below is, and for the same reason
        # (`0104` decision 7 restating `0097` decision 6): the witness is
        # diagnostic and never load-bearing, so a generation that would have
        # succeeded with the loop off must not fail because it could not be
        # stored. The gap that leaves is stated at the code's declaration.
        try:
            await run_in_threadpool(mark_loop_started, ctx.job_id)
        except OSError as exc:
            logger.warning("could not mark the repair loop as started: %s", exc)
        outcome = await run_repair_loop(
            provider,
            job_id=ctx.job_id,
            answer=answer,
            project=payload.project,
            request=payload.prompt,
            started=started,
            context=ctx,
        )
        answer = outcome.answer
        try:
            await run_in_threadpool(
                write_trace,
                ctx.job_id,
                outcome.trace.model_dump_json(exclude_none=True),
            )
        except OSError as exc:
            # `0097` decision 6's safety property reaches the trace write as
            # well as the loop: a generation that would have succeeded with
            # the loop off must not fail because an optional trace could not
            # be stored. Logged rather than swallowed, so the one case this
            # hides is still visible to whoever is reading the backend log.
            logger.warning("could not write the repair trace: %s", exc)

    await ctx.report_progress(0.9, "Storing the generated code")
    return await run_in_threadpool(_write_result, ctx.job_id, answer)


@router.post("/generate", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED)
async def generate_code(request: GenerateRequest) -> JobModel:
    """Submit a code generation job against graph-selected context."""
    if _executor is None:  # pragma: no cover - main binds this at import
        raise APIException(
            code="ERR_EXECUTOR_UNAVAILABLE",
            message="No job executor is bound to this process.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # `0075` decision 1, refused **here** rather than at the diff, which is
    # where it used to surface. Measured at `P9-G` against the bundled
    # corpus: a caller naming the directory the ingest walked
    # (`'PlantLine'`) instead of the PLC project the parser stamped
    # (`'PlantLine_PLC'`) got HTTP 202, a job that *succeeded*, a result --
    # a real model call, real money on a metered endpoint -- and only then a
    # 404 from the diff, whose message named the missing *block* rather than
    # the project name that was wrong. The scope is knowable before any of
    # that is spent, so it is checked before any of it is spent.
    #
    # Blocking: the store's reads are blocking SQLite, exactly as
    # `generate_task` runs its own read below. `project is None` is a
    # different situation with its own refusal at the diff
    # (`ERR_DIFF_NO_PROJECT`) and is deliberately not touched here.
    if request.project is not None:
        try:
            await run_in_threadpool(
                check_project_is_indexed, get_graph_store(), request.project
            )
        except UnknownProjectError as exc:
            raise APIException(
                code=ERR_UNKNOWN_PROJECT,
                message=str(exc),
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            ) from exc

    job_id = await _executor.submit(GENERATE_TASK_NAME, request)
    job = await job_store.get_job_async(job_id)
    if job is None:  # pragma: no cover - submit just created this row
        raise APIException(
            code="ERR_JOB_NOT_FOUND",
            message=f"Job {job_id} vanished between submission and read.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return job


@router.get("/generate/{job_id}/result", response_model=GeneratedCode)
async def read_generated_code(job_id: str) -> GeneratedCode:
    """The validated answer a succeeded generation job produced.

    `404` covers four distinguishable situations -- no such generation job,
    the job has not produced an answer yet, the row names a result that is no
    longer on disk, and a stored answer this backend cannot read back. They
    are separated by the error code, not the status code:
    `test_envelope_freeze.py:571-576` pins `422` to body-taking operations and
    pins the `400` set to exactly two routes, so neither is available to a
    read endpoint (`0032` decision 1).

    **The fourth arrived at `P16R-F`** (`P16M4-02`), and it is the same
    treatment `P15R-G` gave the verification report one module over. This was
    the oldest of the five result addresses and the worst: `json.loads` and
    `GeneratedCode.model_validate` both sat outside any `try`, so FIVE of the
    six broken shapes -- the unparseable file included, because `_read_result`
    is where the bytes are decoded -- answered the blanket `500`, and
    `/generate/{job_id}/diff` and `/generate/{job_id}/apply` answered the same
    `500` because both begin by calling this function.

    **`OSError` on read that is not a missing file** -- a permission failure,
    say -- is deliberately **not** caught and stays a `500`, exactly as
    `read_repair_trace` below states for the trace: widening that catch is a
    judgement about what `ERR_GENERATE_RESULT_UNREADABLE` means and no record
    makes it.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != GENERATE_TASK_NAME:
        raise APIException(
            code=ERR_JOB_NOT_FOUND,
            message=f"No generation job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    if not job.result_ref:
        raise APIException(
            code=ERR_RESULT_NOT_READY,
            message=(
                f"Generation job {job_id} is {job.state} and has produced no "
                "answer. Poll /jobs/{job_id} until it succeeds."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    path = result_path(job_id)
    if not path.is_file():
        raise APIException(
            code=ERR_RESULT_MISSING,
            message=(
                f"Generation job {job_id} names a result that is no longer "
                "stored. Run the generation again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        raw = await run_in_threadpool(_read_result, path)
        stored = json.loads(raw)
    except ValueError as exc:
        # `json.JSONDecodeError` is a `ValueError`, and so is the
        # `UnicodeDecodeError` `_read_result` raises for bytes that are not
        # UTF-8. Both are the same thing to a reader: bytes are stored at this
        # row's address and this backend cannot read them (`P15R-G`'s arm, on
        # `ERR_REPAIR_TRACE_UNREADABLE`'s precedent).
        raise APIException(
            code=ERR_RESULT_UNREADABLE,
            message=(
                f"The answer stored for generation job {job_id} is not "
                f"readable: {exc}. Run the generation again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    try:
        return GeneratedCode.model_validate(stored)
    except ValidationError as exc:
        # A JSON value that is not an answer -- a list, a bare number, an
        # object missing the fields. The other half of the same refusal.
        raise APIException(
            code=ERR_RESULT_UNREADABLE,
            message=(
                f"The answer stored for generation job {job_id} is not an "
                f"answer this backend can read: {exc.error_count()} field(s) "
                "did not validate. Run the generation again."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc


@router.get("/generate/{job_id}/diff", response_model=GeneratedDiff)
async def read_generated_diff(job_id: str) -> GeneratedDiff:
    """What this job's answer would do to the engineer's files, as a diff.

    **Producing this writes a file** (`0035` decision 2). The only routine
    that produces the "after" bytes also saves them under the tool's own data
    directory and re-opens them to prove the round trip is lossless, and the
    diff is computed from that proven result -- so the caller is shown
    something that has already passed the safety check rather than a proposal
    that might not survive it. The write is into the tool's own workspace
    under a deterministic name that overwrites itself, never into the
    engineer's project. `P2-G` owns the write into a real project.

    The first four refusals are `read_generated_code`'s own, reused by
    calling it: the same four situations, reported with the same codes. The
    fourth -- a stored answer this backend cannot read back -- arrived at
    `P16R-F`, where it replaced the `500` this endpoint answered for a torn
    stored file (`P16M4-02`).
    """
    answer = await read_generated_code(job_id)

    # `0035` decision 3. `GenerateRequest.project` is optional and neither the
    # job row nor the stored answer carries it, so the only honest source is
    # the request the job was submitted with. An unscoped fallback is not
    # available: `GraphQuery.projects = ()` means *every* project, which would
    # resolve an edit against files the answer was never generated against.
    payload = await job_store.get_request_payload_async(job_id)
    project = payload.get("project") if payload else None
    if not isinstance(project, str) or not project:
        raise APIException(
            code=ERR_DIFF_NO_PROJECT,
            message=(
                f"Generation job {job_id} named no project, so there is no "
                "scope in which to work out which files its changes belong "
                "to. Run the generation again naming a project."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        # Blocking throughout: the store's reads are blocking SQLite, source
        # containers are opened, and the produced container is written and
        # re-parsed -- `routes/context.py:93-103`'s reasoning, more so.
        result = await run_in_threadpool(
            apply_generated_code,
            answer,
            store=get_graph_store(),
            project=project,
        )
    except ProjectPathRejectedError as exc:
        # `0030` decision 1's message discipline: the refusal never reveals
        # whether an out-of-root path exists.
        raise APIException(
            code=ERR_DIFF_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except (ApplyError, SerializerError) as exc:
        # Both vocabularies, deliberately caught together and passed through
        # unrewritten: they already name the member path and block kind the
        # answer used, which is the only vocabulary the caller has seen
        # (`0035` decision 7, `0033` decision 4).
        raise APIException(
            code=ERR_DIFF_NOT_PRODUCIBLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    return diff_apply_result(result, job_id=job_id, project=project)


# NOTE: this class's docstring is wire-visible -- it is copied into
# `contracts/schemas/ApplyRequest.schema.json` when that file is regenerated
# from the model. The reasoning: a bare confirmation flag records intent and
# proves nothing (any script sets it), so the caller must echo the one thing
# only the diff response could have told it -- the current file list (`0038`
# decision 1). `min_length=1` because an answer always touches at least one
# container, so an empty confirmation can only be a caller bug.
class ApplyRequest(BaseModel):
    """The body of `POST /generate/{job_id}/apply`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The container files the caller reviewed, exactly as
    #: `GeneratedDiff.containers[].file` listed them, in the same order. The
    #: apply is refused if the answer no longer resolves to this list.
    files: tuple[str, ...] = Field(min_length=1)


# NOTE: wire-visible docstring, as above.
class AppliedCode(BaseModel):
    """What an apply wrote into the engineer's project.

    Returned by POST /generate/{job_id}/apply, after every container was
    replaced. The originals were first copied into the tool's own data
    directory, so an unwanted change is recoverable even without version
    control.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The generation job whose answer was applied.
    job_id: str

    #: The ingested project the answer's edits were resolved against.
    project: str

    #: Every container file replaced, as the index stores them, in
    #: stored-path order.
    files: tuple[str, ...]


@router.post("/generate/{job_id}/apply", response_model=AppliedCode)
async def apply_generated_answer(job_id: str, request: ApplyRequest) -> AppliedCode:
    """Write this job's verified answer into the engineer's project (`0038`).

    The product's first write into a user's codebase, and the journey's last
    step. The pipeline is **re-run** rather than reusing bytes the diff
    request produced (`0033` decision 8): re-running is what makes
    `StaleLineMapError` fire for a file edited since ingest, before anything
    is touched. The confirmation is checked after that re-run, because the
    server's file list is only knowable once resolution has run against the
    project as it is now. Then every original is backed up under the tool's
    own data directory, and every file is replaced atomically, all or
    nothing.

    The first four refusals are `read_generated_code`'s own, reused by
    calling it: the same four situations, reported with the same codes. The
    fourth arrived at `P16R-F` (`P16M4-02`), as it did on the diff endpoint.
    """
    answer = await read_generated_code(job_id)

    # `0035` decision 3, transferred: the only honest source of the project
    # is the request the job was submitted with.
    payload = await job_store.get_request_payload_async(job_id)
    project = payload.get("project") if payload else None
    if not isinstance(project, str) or not project:
        raise APIException(
            code=ERR_APPLY_NO_PROJECT,
            message=(
                f"Generation job {job_id} named no project, so there is no "
                "scope in which to work out which files its changes belong "
                "to. Run the generation again naming a project."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        result = await run_in_threadpool(
            apply_generated_code,
            answer,
            store=get_graph_store(),
            project=project,
        )
    except ProjectPathRejectedError as exc:
        # `0030` decision 1's message discipline: the refusal never reveals
        # whether an out-of-root path exists.
        raise APIException(
            code=ERR_APPLY_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except (ApplyError, SerializerError) as exc:
        raise APIException(
            code=ERR_APPLY_NOT_PRODUCIBLE,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    # `0038` decision 1: exact comparison, order included -- the caller
    # echoes stored-path order because that is how the diff listed them.
    # Both lists are stored project-relative paths the caller has already
    # seen, so naming them reveals nothing.
    computed = tuple(container.file for container in result.containers)
    if tuple(request.files) != computed:
        raise APIException(
            code=ERR_APPLY_CONFIRMATION_MISMATCH,
            message=(
                f"the apply names {list(request.files)!r} but the answer now "
                f"resolves to {list(computed)!r} -- the project has changed "
                "since the diff was reviewed. Fetch the diff again and "
                "confirm what it shows."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        await run_in_threadpool(
            write_into_project,
            result,
            backup_dir=resolve_data_dir() / BACKUP_DIRNAME / job_id,
        )
    except ProjectWriteError as exc:
        raise APIException(
            code=ERR_APPLY_WRITE_FAILED,
            message=str(exc),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    return AppliedCode(job_id=job_id, project=project, files=computed)


@router.get(
    "/generate/{job_id}/repair",
    response_model=RepairTrace,
    # `0127` decision 5, executing the candidate `0116` decision 3 handed
    # forward: the served document now omits an absent optional exactly as the
    # stored `repair/{job_id}.json` does (`write_trace` serialises with
    # `exclude_none=True`), instead of carrying `null` where the file omits
    # the key. Matches the verification result route and both graph routes.
    response_model_exclude_none=True,
)
async def read_repair_trace(job_id: str) -> RepairTrace:
    """What the automatic repair loop did to this job's answer, if it ran.

    `0102` decision 2 gives the trace its address here rather than under
    `/repair/{job_id}`, because the id is the **generation** job's -- the only
    id the trace has, since `0097` decision 1 puts the loop inside that job and
    there is no repair job. Hanging it off a name that says *repair job* would
    be the untruth `0101` decision 3 refused when it declined
    `GET /requirements/{id}`. `/repair` stays the hollow route `0097`
    decision 1 deliberately left it as.

    **Four refusals, every one a `404`, told apart by code** (`0104` decision 2,
    completing `0102` decision 2 where `0103` decision 3 had to stop): no such
    generation job, reusing the code this family already answers with; no trace
    stored for this job; a trace the loop started and never completed; and a
    stored file this address cannot read. The comment over
    `ERR_REPAIR_TRACE_NOT_FOUND` carries the three on-disk states and why the
    third refusal is reachable now and was not before.

    **The second is the ordinary case and not a failure.** The loop is off
    unless `AUTOMATIONAI_REPAIR_ENABLED` is set (`0097` decision 6a), so a
    generation that ran without it writes no trace and almost every reader
    meets this refusal first. The page draws it as an ordinary state.

    **The placeholder is checked BEFORE validation, and the order is the
    substance rather than a style choice.** A placeholder fails `RepairTrace`
    validation, so validating first would report every incomplete trace as
    unreadable -- true of the bytes on disk and false about the world, which is
    the class of untruth this whole row exists to remove.

    **`OSError` on read that is not a missing file** -- a permission failure,
    say -- is deliberately **not** caught and stays a `500`. `FileNotFoundError`
    is an `OSError` subclass and is caught; a bare `OSError` is not. Widening
    that catch is a judgement about what `ERR_REPAIR_TRACE_UNREADABLE` means
    and no record makes it, so it is named here as a limitation rather than
    settled in passing (`P13-H3`'s brief).

    **Read, never polled.** The loop runs inside the generation job, so the
    trace is complete exactly when that job reaches `succeeded` -- which the
    page already knows, because it already polls it.
    """
    job = await job_store.get_job_async(job_id)
    if job is None or job.type != GENERATE_TASK_NAME:
        raise APIException(
            code=ERR_JOB_NOT_FOUND,
            message=f"No generation job {job_id}.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        stored = await run_in_threadpool(read_trace, job_id)
    except FileNotFoundError as exc:
        # `read_trace`'s own docstring calls this "the ordinary case". The
        # message carries the FACT and leaves the ACTION to the page's
        # `ERROR_HELP` sentence: `explainCode` composes the two, so a backend
        # message written as advice reaches the reader as the same instruction
        # twice (`0102` decision 5, the finding `P13-H`'s drill produced).
        raise APIException(
            code=ERR_REPAIR_TRACE_NOT_FOUND,
            message=(
                f"No repair trace is stored for generation job {job_id}. The "
                "automatic repair loop did not run for it."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
    except ValueError as exc:
        # `json.JSONDecodeError` is a `ValueError`, and `read_trace` raises a
        # plain one for a file that parses to something other than an object.
        # Both are the same thing to a reader: bytes are stored and this
        # address cannot read them.
        raise APIException(
            code=ERR_REPAIR_TRACE_UNREADABLE,
            message=(
                f"The repair trace stored for generation job {job_id} is not "
                f"readable: {exc}"
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    if LOOP_STARTED_KEY in stored:
        # The placeholder `mark_loop_started` wrote, never overwritten. THE
        # THIRD REFUSAL (`0102` decision 2, unreachable until `0104` decision 2
        # gave the file a witness). Checked before validation: a placeholder
        # does not validate, so the order below would report it as unreadable.
        raise APIException(
            code=ERR_REPAIR_TRACE_INCOMPLETE,
            message=(
                f"The automatic repair loop ran for generation job {job_id}, "
                "but its trace was never completed. The generated code is "
                "unaffected."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    try:
        return RepairTrace.model_validate(stored)
    except ValidationError as exc:
        # A JSON object that is not a trace. Same refusal as the unparseable
        # file above and for the same reason: deliberate, by name, with a
        # message an engineer can act on -- not `unhandled_exception_handler`'s
        # `500`, which is the code for a failure the product did not see coming
        # (`routes/requirements.py`'s reasoning, applied here by `0104`).
        raise APIException(
            code=ERR_REPAIR_TRACE_UNREADABLE,
            message=(
                f"The repair trace stored for generation job {job_id} is not a "
                f"repair trace this backend can read: {exc.error_count()} "
                "field(s) did not validate."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc
