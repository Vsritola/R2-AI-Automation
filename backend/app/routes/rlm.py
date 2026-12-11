"""Bounded Recursive Language Model (`POST /rlm/query`) API endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.config_store import resolve_rlm_settings
from backend.app.errors import APIException
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import (
    LLMProvider,
    ProviderError,
    ProviderNotConfiguredError,
    build_provider,
)
from backend.app.rag.hybrid import TriModalHybridRetriever
from backend.app.rlm.engine import RecursiveLanguageModelEngine
from backend.app.rlm.models import RlmQueryRequest, RlmQueryResponse
from backend.app.rlm.tools import SymbolicEnvironment
from backend.app.routes.generate import resolve_provider

router = APIRouter(tags=["rlm"])

ERR_RLM_NOT_CONFIGURED = "ERR_RLM_NOT_CONFIGURED"
ERR_RLM_PROVIDER_UNAVAILABLE = "ERR_RLM_PROVIDER_UNAVAILABLE"


def _resolve_sub_provider(
    request: RlmQueryRequest,
    root_provider: LLMProvider,
) -> LLMProvider:
    rlm_cfg = resolve_rlm_settings()
    sub_kind = (request.sub_provider or rlm_cfg.sub_provider or "").strip()
    if not sub_kind:
        return root_provider
    sub_model = (request.sub_model or rlm_cfg.sub_model or root_provider.profile.model).strip()
    sub_endpoint = (
        request.sub_endpoint if request.sub_endpoint is not None else rlm_cfg.sub_endpoint
    )
    sub_cred = (
        request.sub_credential_name
        if request.sub_credential_name is not None
        else rlm_cfg.sub_credential_name
    )
    return build_provider(
        sub_kind,
        model=sub_model,
        endpoint=sub_endpoint,
        credential_name=sub_cred,
        context_length=32_768,
    )


@router.post("/rlm/query", response_model=RlmQueryResponse)
async def query_rlm(
    request: RlmQueryRequest,
    store: GraphStore = Depends(get_graph_store),
) -> RlmQueryResponse:
    """Execute bounded RLM reasoning over ingested manuals and cross-domain code graph."""
    try:
        root_provider = resolve_provider()
        sub_provider = _resolve_sub_provider(request, root_provider)
    except ProviderNotConfiguredError as exc:
        raise APIException(
            code=ERR_RLM_NOT_CONFIGURED,
            message=str(exc),
            status_code=400,
        ) from exc

    rlm_cfg = resolve_rlm_settings()
    max_depth = request.max_depth if request.max_depth is not None else rlm_cfg.max_depth
    max_subcalls = (
        request.max_subcalls if request.max_subcalls is not None else rlm_cfg.max_subcalls
    )

    env = SymbolicEnvironment(store, retriever=TriModalHybridRetriever(store))
    engine = RecursiveLanguageModelEngine(
        env=env,
        root_provider=root_provider,
        sub_provider=sub_provider,
        max_depth=max_depth,
        max_subcalls=max_subcalls,
    )
    try:
        return await engine.run(
            request.question,
            project=request.project,
            manual_ids=request.manual_ids,
            seed_node_ids=request.node_ids,
        )
    except ProviderNotConfiguredError as exc:
        raise APIException(
            code=ERR_RLM_NOT_CONFIGURED,
            message=str(exc),
            status_code=400,
        ) from exc
    except ProviderError as exc:
        raise APIException(
            code=ERR_RLM_PROVIDER_UNAVAILABLE,
            message=str(exc),
            status_code=400,
        ) from exc
