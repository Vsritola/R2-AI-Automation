"""Context route endpoint, backed by the graph store (decision `0030`).

The request model lives here rather than in `backend/app/context/**`, matching
where `IngestRequest`, `GraphQuery` and `SubgraphRequest` live and where
`test_envelope_freeze.py` looks for the models its generated schemas are
compared against. Keeping it here is also what stops an import cycle: the
context package must not know about HTTP.
"""

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from backend.app.context.budget import ContextBundle
from backend.app.context.sources import (
    DEFAULT_STRATEGY,
    SelectionStrategy,
    build_preview,
    build_prompt_payload,
)
from backend.app.errors import APIException
from backend.app.graph.project_walk import ProjectPathRejectedError
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.rule_reader import generate_st_system_prompt

router = APIRouter(tags=["context"])

#: Deliberately not `routes/ingest.py:37`'s constant, whose *value* is
#: `ERR_INGEST_PATH_REJECTED`: a preview is not an ingest, and sending an
#: ingest-named code would misdescribe the failure to any client switching on
#: it. `ErrorEnvelope.schema.json` types `code` as an unconstrained string
#: with no enum, so a distinct value breaks no frozen contract
#: (`0030` decision 6).
ERR_PATH_REJECTED = "ERR_CONTEXT_PATH_REJECTED"


class ContextPreviewRequest(BaseModel):
    """The body of `POST /context/preview` (decision `0030` decision 2).

    **Every field is optional**, which is the whole point and not an
    accident: an empty body is a real question — "preview a sensible default
    over everything you have" — rather than an error. That is what keeps
    `backend/tests/test_contracts.py:115`, which posts `{}` and asserts
    `200`, passing unchanged. Editing a passing test so new code fits it is
    the failure shape this repository keeps catching.

    `extra="forbid"` and `frozen=True` follow `GraphQuery`
    (`graph/store.py:120-135`): an unknown key is rejected rather than
    silently ignored, so a client's typo is a `422` and not a preview that
    quietly ignored half the request.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Restrict the default pool to one ingested project. Ignored when
    #: `node_ids` is given, since a selection already names its own scope.
    project: str | None = None

    #: The user's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The active total token budget. Omitted, it resolves through
    #: `AUTOMATIONAI_CONTEXT_BUDGET` and then a documented constant
    #: (`0030` decision 4).
    budget: int | None = Field(default=None, gt=0)

    #: Agent/system instructions the caller intends to send. Left empty --
    #: the schema default -- the preview counts the system prompt
    #: `/generate` actually sends, rule pages and all, so the accounting
    #: prices the real bundle rather than a smaller one (`DEF-34`, `0045`
    #: decision 5; the pages join it at `P17-S`). A non-empty value is
    #: still honored, for a caller that genuinely intends different
    #: instructions.
    instructions: str = ""

    #: The user's own question.
    prompt: str = ""


@router.post("/context/preview", response_model=ContextBundle)
async def preview_context(
    request: ContextPreviewRequest, store: GraphStore = Depends(get_graph_store)
) -> ContextBundle:
    """What this tool would send an LLM, and what it would leave out.

    Run off the event loop: the store's reads are blocking SQLite calls and
    the preview opens source files to count them, both of which would stall
    the loop for the duration of a real project.

    A `400` here means the read boundary refused (`0030` decision 1): a stored
    path resolved outside the configured projects root, or no root is
    configured at all while there is code to read. It is a refusal, never a
    clamp — and the message never reveals whether an out-of-root path exists.
    """
    try:
        return await run_in_threadpool(
            build_preview,
            store,
            project=request.project,
            node_ids=request.node_ids,
            strategy=request.strategy,
            budget=request.budget,
            instructions=request.instructions or generate_st_system_prompt(),
            prompt=request.prompt,
        )
    except ProjectPathRejectedError as exc:
        raise APIException(
            code=ERR_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc


# NOTE: this docstring is wire-visible -- it is copied into
# `contracts/schemas/ContextText.schema.json` when that file is generated from
# the model, so it is written for a caller reading the contract. The reasoning
# lives here instead: `ContextBundle` is `extra="forbid"` at both levels
# (`budget.py:158-182`, `:185-199`) and `0026` sealed it on purpose, so the
# text cannot cross that envelope. `0075` decision 4 settled the fork at an
# operator gate -- a new address, rather than unsealing a deliberate guarantee
# or letting the page compose its own guess from what it selected.
class ContextText(BaseModel):
    """The exact text this tool would send a model for a given request.

    Returned by POST /context/text. The two strings are what would go over the
    wire, verbatim and unabridged, for the same request body /context/preview
    accounts for. Send both endpoints the same body and they describe the same
    bundle; send different bodies and they do not.

    system is the agent instructions and prompt is everything else, framed and
    in emission order. They are separate because the model is told the
    engineer's request arrives separately from the project content, and
    because the instructions are the stable cache prefix.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The agent instructions as sent. Empty when the caller supplied none, or
    #: when the budget could not fit them -- `/context/preview` says which.
    system: str

    #: Every other included section, framed and in emission order. This is the
    #: engineer's own source code.
    prompt: str

    #: Characters in `system` plus `prompt`. Not a token count -- the token
    #: accounting is `/context/preview`'s and is priced by a different
    #: counter. This is here so a caller can see at a glance whether the two
    #: strings below are the size they expected.
    total_chars: int = Field(ge=0)


@router.post("/context/text", response_model=ContextText)
async def read_context_text(
    request: ContextPreviewRequest, store: GraphStore = Depends(get_graph_store)
) -> ContextText:
    """The exact text that would leave this machine for this request.

    The product's headline promise is that an offline-first tool lets the
    engineer control what leaves their machine. `/context/preview` tells them
    the truth -- how many units fit, what was dropped, what it costs -- and
    not the detail. This is the detail.

    **It re-implements nothing.** It calls `build_prompt_payload`, the single
    assembly path `0032` decision 3 requires `/generate` and the preview to
    share, and returns the strings that path already produces. Re-deriving the
    text from the bundle's included ids was rejected there for two reasons
    that both still hold: two paths deciding what gets sent drift silently,
    and reaching source files again would mean re-implementing the containment
    guard of `0030` decision 1, which `0033` decision 6 forbids by name.

    It takes `ContextPreviewRequest` rather than a body of its own so the two
    endpoints cannot disagree about which bundle they are describing.

    Protected like every route but the page, liveness and the generated docs,
    and this is the one where it matters most: the response body is the
    engineer's proprietary source code. It is the single most sensitive thing
    the product returns, and it is not allowlist material.

    Same `400` on the same read boundary, for the same reason, from the same
    guard -- see `preview_context` above.
    """
    try:
        payload = await run_in_threadpool(
            build_prompt_payload,
            store,
            project=request.project,
            node_ids=request.node_ids,
            strategy=request.strategy,
            budget=request.budget,
            instructions=request.instructions or generate_st_system_prompt(),
            prompt=request.prompt,
        )
    except ProjectPathRejectedError as exc:
        raise APIException(
            code=ERR_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc

    return ContextText(
        system=payload.system,
        prompt=payload.prompt,
        total_chars=len(payload.system) + len(payload.prompt),
    )
