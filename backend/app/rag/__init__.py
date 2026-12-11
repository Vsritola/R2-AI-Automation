"""Tri-Modal Hybrid RRF Retrieval package (sqlite-vec + FTS5 + Personalized PageRank)."""

from backend.app.rag.hybrid import (
    TriModalHybridRetriever,
    build_fts_query,
    fts_search_code,
    fts_search_manuals,
)
from backend.app.rag.models import HybridSearchResult, SearchHit

__all__ = [
    "HybridSearchResult",
    "SearchHit",
    "TriModalHybridRetriever",
    "build_fts_query",
    "fts_search_code",
    "fts_search_manuals",
]
