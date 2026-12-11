"""Hierarchical engineering manual & multimodal PDF ingestion package."""

from backend.app.manuals.ingester import (
    DoclingManualIngester,
    FastOcrManualIngester,
    ManualIngester,
    get_manual_ingester,
    manual_id_for_source,
)
from backend.app.manuals.models import (
    ManualChunk,
    ManualCrossRef,
    ManualMentionLink,
    ManualRecord,
    ManualSection,
    ParsedManualDocument,
)
from backend.app.manuals.store import ManualStore

__all__ = [
    "DoclingManualIngester",
    "FastOcrManualIngester",
    "ManualChunk",
    "ManualCrossRef",
    "ManualIngester",
    "ManualMentionLink",
    "ManualRecord",
    "ManualSection",
    "ManualStore",
    "ParsedManualDocument",
    "get_manual_ingester",
    "manual_id_for_source",
]
