"""SQLite DDL for hierarchical manuals, cross-refs, FTS5 full-text, and vec0 chunks.

Shares the same WAL-mode SQLite file (`graph.db`) managed by `GraphStore` so
cross-domain queries and `ON DELETE CASCADE` triggers stay atomic in a single
database without `ATTACH`.
"""

from __future__ import annotations

import sqlite3

MANUAL_VEC_TABLE_NAME = "vec_manual_chunks"
SCHEMA_COMPONENT_MANUAL_VECTOR = "manual_vector"
MANUAL_VECTOR_SCHEMA_VERSION = 1

MANUAL_AND_FTS_STATEMENTS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS manuals (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        source_path TEXT NOT NULL UNIQUE,
        doc_type TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        ingester_name TEXT NOT NULL,
        page_count INTEGER NOT NULL,
        section_count INTEGER NOT NULL,
        chunk_count INTEGER NOT NULL,
        vision_pages_used INTEGER NOT NULL DEFAULT 0,
        warnings_json TEXT NOT NULL DEFAULT '[]',
        ingested_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS manual_sections (
        id TEXT PRIMARY KEY,
        manual_id TEXT NOT NULL REFERENCES manuals(id) ON DELETE CASCADE,
        parent_section_id TEXT REFERENCES manual_sections(id) ON DELETE CASCADE,
        section_number TEXT NOT NULL,
        title TEXT NOT NULL,
        level INTEGER NOT NULL,
        page_start INTEGER NOT NULL,
        page_end INTEGER NOT NULL,
        ord INTEGER NOT NULL,
        summary TEXT NOT NULL DEFAULT ''
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_sections_manual_ord
        ON manual_sections (manual_id, ord)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_sections_number
        ON manual_sections (manual_id, section_number)
    """,
    """
    CREATE TABLE IF NOT EXISTS manual_chunks (
        id TEXT PRIMARY KEY,
        manual_id TEXT NOT NULL REFERENCES manuals(id) ON DELETE CASCADE,
        section_id TEXT NOT NULL REFERENCES manual_sections(id) ON DELETE CASCADE,
        section_number TEXT NOT NULL,
        section_title TEXT NOT NULL,
        page_start INTEGER NOT NULL,
        page_end INTEGER NOT NULL,
        line_start INTEGER NOT NULL,
        line_end INTEGER NOT NULL,
        chunk_index INTEGER NOT NULL,
        text TEXT NOT NULL,
        char_count INTEGER NOT NULL,
        extraction_tier TEXT NOT NULL,
        symbols_json TEXT NOT NULL DEFAULT '[]',
        cross_refs_json TEXT NOT NULL DEFAULT '[]'
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_chunks_manual_section
        ON manual_chunks (manual_id, section_id, chunk_index)
    """,
    """
    CREATE TABLE IF NOT EXISTS manual_cross_refs (
        chunk_id TEXT NOT NULL REFERENCES manual_chunks(id) ON DELETE CASCADE,
        manual_id TEXT NOT NULL REFERENCES manuals(id) ON DELETE CASCADE,
        target_section TEXT NOT NULL,
        raw_text TEXT NOT NULL,
        PRIMARY KEY (chunk_id, target_section, raw_text)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_cross_refs_target
        ON manual_cross_refs (manual_id, target_section)
    """,
    """
    CREATE TABLE IF NOT EXISTS manual_node_links (
        chunk_id TEXT NOT NULL REFERENCES manual_chunks(id) ON DELETE CASCADE,
        manual_id TEXT NOT NULL REFERENCES manuals(id) ON DELETE CASCADE,
        node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
        link_kind TEXT NOT NULL DEFAULT 'manual_mentions',
        matched_text TEXT NOT NULL,
        confidence REAL NOT NULL CHECK (confidence >= 0.0 AND confidence <= 1.0),
        created_at TEXT NOT NULL,
        PRIMARY KEY (chunk_id, node_id, link_kind)
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_node_links_node
        ON manual_node_links (node_id)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_manual_node_links_manual
        ON manual_node_links (manual_id)
    """,
    """
    CREATE TABLE IF NOT EXISTS manual_chunk_vectors (
        chunk_id TEXT PRIMARY KEY REFERENCES manual_chunks(id) ON DELETE CASCADE,
        vec_rowid INTEGER NOT NULL UNIQUE
    )
    """,
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS manual_chunks_fts USING fts5(
        chunk_id UNINDEXED,
        manual_id UNINDEXED,
        section_number UNINDEXED,
        section_title,
        text,
        tokenize="unicode61 tokenchars '_-'"
    )
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_manual_chunks_fts_ai
    AFTER INSERT ON manual_chunks BEGIN
        INSERT INTO manual_chunks_fts(chunk_id, manual_id, section_number, section_title, text)
        VALUES (new.id, new.manual_id, new.section_number, new.section_title, new.text);
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_manual_chunks_fts_ad
    AFTER DELETE ON manual_chunks BEGIN
        DELETE FROM manual_chunks_fts WHERE chunk_id = old.id;
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_manual_chunks_fts_au
    AFTER UPDATE ON manual_chunks BEGIN
        DELETE FROM manual_chunks_fts WHERE chunk_id = old.id;
        INSERT INTO manual_chunks_fts(chunk_id, manual_id, section_number, section_title, text)
        VALUES (new.id, new.manual_id, new.section_number, new.section_title, new.text);
    END
    """,
    """
    CREATE VIRTUAL TABLE IF NOT EXISTS nodes_fts USING fts5(
        node_id UNINDEXED,
        name,
        kind UNINDEXED,
        domain,
        project,
        file,
        attrs_text,
        tokenize="unicode61 tokenchars '_-'"
    )
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_nodes_fts_ai
    AFTER INSERT ON nodes BEGIN
        INSERT INTO nodes_fts(node_id, name, kind, domain, project, file, attrs_text)
        VALUES (new.id, new.name, new.kind, new.domain, new.project, new.file, new.attrs_json);
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_nodes_fts_ad
    AFTER DELETE ON nodes BEGIN
        DELETE FROM nodes_fts WHERE node_id = old.id;
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_nodes_fts_au
    AFTER UPDATE ON nodes BEGIN
        DELETE FROM nodes_fts WHERE node_id = old.id;
        INSERT INTO nodes_fts(node_id, name, kind, domain, project, file, attrs_text)
        VALUES (new.id, new.name, new.kind, new.domain, new.project, new.file, new.attrs_json);
    END
    """,
)


def manual_vector_table_ddl(dimension: int) -> str:
    """Parameterized `vec0` DDL for manual chunk embeddings."""
    if dimension < 1 or dimension > 8192:
        raise ValueError(f"manual embedding dimension {dimension} is outside 1..8192")
    return (
        f"CREATE VIRTUAL TABLE IF NOT EXISTS {MANUAL_VEC_TABLE_NAME} "
        f"USING vec0(embedding float[{dimension}])"
    )


def ensure_manual_and_fts_schema(conn: sqlite3.Connection) -> None:
    """Create manual tree tables, join links, FTS5 tables, and triggers if absent."""
    for statement in MANUAL_AND_FTS_STATEMENTS:
        conn.execute(statement)
    # Backfill `nodes_fts` once when attaching to an already-populated graph.db.
    existing_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    existing_fts = conn.execute("SELECT COUNT(*) FROM nodes_fts").fetchone()[0]
    if existing_nodes > 0 and existing_fts == 0:
        conn.execute(
            """
            INSERT INTO nodes_fts(node_id, name, kind, domain, project, file, attrs_text)
            SELECT id, name, kind, domain, project, file, attrs_json FROM nodes
            """
        )
