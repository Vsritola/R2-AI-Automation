"""Data contracts for Tri-Modal Hybrid RRF Retrieval across code and manuals."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SearchHit(BaseModel):
    """One fused search hit from SQLite FTS5, Personalized PageRank, and sqlite-vec."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    item_id: str
    item_type: Literal["code", "manual_chunk"]
    title: str
    snippet: str
    source_path: str
    section_number: str | None = None
    page_start: int | None = None
    page_end: int | None = None
    line_start: int = Field(ge=1)
    line_end: int = Field(ge=1)
    rrf_score: float = Field(ge=0.0)
    vec_rank: int | None = None
    fts_rank: int | None = None
    ppr_rank: int | None = None
    modalities: tuple[str, ...] = ()


class HybridSearchResult(BaseModel):
    """Result envelope for Tri-Modal Hybrid RRF retrieval."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    query: str
    hits: tuple[SearchHit, ...]
    used_vector: bool
    used_fts: bool
    used_pagerank: bool
    warnings: tuple[str, ...] = ()
