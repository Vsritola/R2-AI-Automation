"""Manual ingestion, hierarchical ToC browsing, and Tier-3 Vision OCR endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field

from backend.app.config_store import resolve_rlm_settings
from backend.app.errors import APIException
from backend.app.graph.cross_domain import link_cross_domain_edges
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphStore
from backend.app.jobs import resolve_data_dir
from backend.app.llm.provider import LLMProvider, build_provider
from backend.app.manuals.ingester import get_manual_ingester, manual_id_for_source
from backend.app.manuals.models import ManualMentionLink, ManualRecord, ManualSection
from backend.app.manuals.store import ManualStore
from backend.app.rag.hybrid import TriModalHybridRetriever
from backend.app.routes.generate import resolve_llm_settings

router = APIRouter(tags=["manuals"])

ERR_MANUAL_NOT_FOUND = "ERR_MANUAL_NOT_FOUND"
ERR_MANUAL_PATH_REJECTED = "ERR_MANUAL_PATH_REJECTED"

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class ManualIngestRequest(BaseModel):
    """Request body for ``POST /manuals/ingest``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(min_length=1)
    title: str | None = None
    prefer_docling: bool = False


class ManualIngestResult(BaseModel):
    """Response envelope for ``POST /manuals/ingest``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    manual: ManualRecord
    cross_domain_links: int = Field(ge=0)
    vectors_indexed: int = Field(ge=0)


class ManualListView(BaseModel):
    """Response envelope for ``GET /manuals``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    manuals: tuple[ManualRecord, ...]


class ManualDetailView(BaseModel):
    """Response envelope for ``GET /manuals/{manual_id}``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    manual: ManualRecord
    toc: tuple[ManualSection, ...]
    mention_links: tuple[ManualMentionLink, ...]


def _allowed_manual_roots() -> list[Path]:
    roots = [
        (REPO_ROOT / "testdata" / "manuals").resolve(),
        (resolve_data_dir() / "manuals").resolve(),
    ]
    try:
        roots.append(resolve_projects_root().resolve())
    except Exception:
        pass
    return roots


def _resolve_manual_path(raw_path: str) -> tuple[Path, str]:
    """Validate manual path containment and resolve readable file on disk."""
    candidate_raw = Path(raw_path)
    roots = _allowed_manual_roots()

    resolved: Path | None = None
    canonical_rel: str | None = None
    if candidate_raw.is_absolute():
        probe = candidate_raw.resolve()
        for root in roots:
            if probe.is_relative_to(root):
                resolved = probe
                try:
                    canonical_rel = probe.relative_to(REPO_ROOT.resolve()).as_posix()
                except ValueError:
                    canonical_rel = f"data/manuals/{probe.relative_to(root).as_posix()}"
                break
        if resolved is None:
            raise APIException(
                code=ERR_MANUAL_PATH_REJECTED,
                message=(
                    f"Manual path {raw_path!r} lies outside allowed manual and workspace roots."
                ),
                status_code=400,
            )
    else:
        for base in [REPO_ROOT, resolve_data_dir(), *roots]:
            probe = (base / raw_path).resolve()
            if any(probe.is_relative_to(root) for root in roots) and probe.exists():
                resolved = probe
                try:
                    canonical_rel = probe.relative_to(REPO_ROOT.resolve()).as_posix()
                except ValueError:
                    canonical_rel = raw_path.replace("\\", "/").lstrip("./")
                break
        if resolved is None:
            # Check traversal attempts that escaped every allowed root.
            probe_repo = (REPO_ROOT / raw_path).resolve()
            if not any(probe_repo.is_relative_to(root) for root in roots):
                raise APIException(
                    code=ERR_MANUAL_PATH_REJECTED,
                    message=(
                        f"Manual path {raw_path!r} escapes allowed manual directories."
                    ),
                    status_code=400,
                )
            resolved = probe_repo
            canonical_rel = raw_path.replace("\\", "/").lstrip("./")

    if not resolved.is_file():
        raise APIException(
            code=ERR_MANUAL_NOT_FOUND,
            message=f"Manual file not found: {raw_path!r}.",
            status_code=404,
        )
    assert canonical_rel is not None
    return resolved, canonical_rel


def _optional_vision_provider() -> LLMProvider | None:
    rlm_cfg = resolve_rlm_settings()
    if rlm_cfg.vision_provider and rlm_cfg.vision_model:
        try:
            return build_provider(
                rlm_cfg.vision_provider,
                model=rlm_cfg.vision_model,
                endpoint=rlm_cfg.vision_endpoint,
                credential_name=rlm_cfg.vision_credential_name,
            )
        except Exception:
            return None
    llm_cfg = resolve_llm_settings()
    if llm_cfg.provider in {"gemini", "anthropic", "openai", "ollama"}:
        try:
            return build_provider(
                llm_cfg.provider,
                model=llm_cfg.model,
                endpoint=llm_cfg.endpoint,
                credential_name=llm_cfg.credential_name,
                context_length=llm_cfg.context_length,
            )
        except Exception:
            return None
    return None


@router.get("/manuals", response_model=ManualListView)
async def list_manuals(store: GraphStore = Depends(get_graph_store)) -> ManualListView:
    """List all ingested engineering manuals."""
    manual_store = ManualStore(store)
    return ManualListView(manuals=tuple(manual_store.list_manuals()))


@router.get("/manuals/{manual_id}", response_model=ManualDetailView)
async def get_manual_detail(
    manual_id: str,
    store: GraphStore = Depends(get_graph_store),
) -> ManualDetailView:
    """Return manual metadata, hierarchical ToC, and cross-domain code mentions."""
    manual_store = ManualStore(store)
    record = manual_store.get_manual(manual_id)
    if record is None:
        raise APIException(
            code=ERR_MANUAL_NOT_FOUND,
            message=f"Manual {manual_id!r} was not found.",
            status_code=404,
        )
    toc = tuple(manual_store.get_manual_toc(manual_id))
    links = tuple(manual_store.get_mentions_for_manual(manual_id))
    return ManualDetailView(manual=record, toc=toc, mention_links=links)


@router.post("/manuals/ingest", response_model=ManualIngestResult)
async def ingest_manual(
    request: ManualIngestRequest,
    store: GraphStore = Depends(get_graph_store),
) -> ManualIngestResult:
    """Ingest a PDF or Markdown engineering manual into the ToC, FTS5, and vector index."""
    file_path, source_rel = _resolve_manual_path(request.path)
    manual_store = ManualStore(store)
    manual_id = manual_id_for_source(source_rel)
    ingester = get_manual_ingester(prefer_docling=request.prefer_docling)
    parsed = await ingester.ingest(
        file_path,
        manual_id=manual_id,
        title=request.title,
        vision_provider=_optional_vision_provider(),
    )
    record, mention_count = manual_store.upsert_manual(
        manual_id=manual_id,
        source_path=source_rel,
        content_hash=manual_store.file_sha256(file_path),
        parsed=parsed,
    )
    opened_here = store._writer_conn is None
    if opened_here:
        store.open()
    try:
        link_counts = link_cross_domain_edges(store)
    finally:
        if opened_here:
            store.close()
    vectors_indexed = 0
    try:
        _, chunk_vecs = await TriModalHybridRetriever(store).index_missing_vectors()
        vectors_indexed = chunk_vecs
    except Exception:
        vectors_indexed = 0

    return ManualIngestResult(
        manual=record,
        cross_domain_links=max(mention_count, link_counts.get("manual_mentions", 0)),
        vectors_indexed=vectors_indexed,
    )
