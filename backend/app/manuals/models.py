"""Data contracts for hierarchical technical manuals and multimodal ingestion."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ManualSection(BaseModel):
    """One hierarchical ToC node inside a technical manual."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    manual_id: str
    parent_section_id: str | None = None
    section_number: str
    title: str
    level: int = Field(ge=1)
    page_start: int = Field(ge=1)
    page_end: int = Field(ge=1)
    ord: int = Field(ge=0)
    summary: str = ""


class ManualChunk(BaseModel):
    """A layout-preserving chunk tied to a section, page span, and line span."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    manual_id: str
    section_id: str
    section_number: str
    section_title: str
    page_start: int = Field(ge=1)
    page_end: int = Field(ge=1)
    line_start: int = Field(ge=1)
    line_end: int = Field(ge=1)
    chunk_index: int = Field(ge=0)
    text: str
    char_count: int = Field(ge=0)
    extraction_tier: str = "markdown"
    symbols_mentioned: tuple[str, ...] = ()
    cross_refs: tuple[str, ...] = ()


class ManualCrossRef(BaseModel):
    """A 'See Section X.Y' style cross-reference discovered inside a manual chunk."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    chunk_id: str
    manual_id: str
    target_section: str
    raw_text: str


class ManualRecord(BaseModel):
    """Persisted metadata summary for an ingested technical manual."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    title: str
    source_path: str
    doc_type: str
    content_hash: str
    ingester_name: str
    page_count: int = Field(ge=1)
    section_count: int = Field(ge=0)
    chunk_count: int = Field(ge=0)
    vision_pages_used: int = Field(ge=0)
    warnings: tuple[str, ...] = ()
    ingested_at: str


class ParsedManualDocument(BaseModel):
    """Structured output produced by a ``ManualIngester`` before storage."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    title: str
    doc_type: str
    ingester_name: str
    page_count: int = Field(ge=1)
    vision_pages_used: int = Field(ge=0)
    sections: tuple[ManualSection, ...]
    chunks: tuple[ManualChunk, ...]
    cross_refs: tuple[ManualCrossRef, ...]
    warnings: tuple[str, ...] = ()


class ManualMentionLink(BaseModel):
    """Persisted cross-domain ``manual_mentions`` edge between a chunk and code node."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    chunk_id: str
    manual_id: str
    node_id: str
    matched_text: str
    confidence: float = Field(ge=0.0, le=1.0)
