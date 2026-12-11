"""Graph SQLite schema: DDL, indices, pragmas and version policy.

Implements blueprint §6 storage (one SQLite database in WAL mode holding the
graph tables and the SQLite-Vec index), §6 incremental indexing and identity
ladder, and §12's schema-version stamp with migrate-or-rebuild. Frozen at
Milestone 2 Wave 1 Block C; rationale in
`docs/decisions/0010-graph-and-parser-contract-freeze.md`.

This module is **data only** — statement tuples, constants and pure helpers.
Connection handling, pragma application and transactions belong to
`backend.app.graph.store` (implemented at W5, S2-7).

Database identity. The graph lives in its own file next to the job queue's,
in the data directory resolved by `backend.app.jobs.resolve_data_dir` (reused,
never re-implemented: a second resolver is how mutable state ends up written
into the hash-manifested install payload). It is deliberately a **separate
file** from `jobs.db`: SQLite transactions are not atomic across attached
databases, so `ATTACH`-ing the queue to the graph would produce a shared
transaction that cannot actually commit atomically. The two stores coordinate
through the executor's single-writer lease instead.
"""

from __future__ import annotations

import enum
from pathlib import Path

from backend.app.jobs import resolve_data_dir

# --- Database identity -----------------------------------------------------
GRAPH_DB_FILENAME = "graph.db"


def graph_db_path() -> Path:
    """Absolute path of the graph database inside the per-user data dir."""
    return resolve_data_dir() / GRAPH_DB_FILENAME


# --- Version stamping (blueprint §12) --------------------------------------
GRAPH_SCHEMA_VERSION = 1
VECTOR_SCHEMA_VERSION = 1

SCHEMA_COMPONENT_GRAPH = "graph"
SCHEMA_COMPONENT_VECTOR = "vector"


class SchemaMismatchPolicy(enum.StrEnum):
    """What to do when a stamped version is not the expected one.

    Blueprint §12: "the tool offers migrate-or-rebuild (default: rebuild the
    index; never silently corrupt)". Rebuild is therefore the default here;
    migrate is opt-in and only offered for a version the code recognises. An
    unrecognised or *newer* stamp is never opened for writing — the tool
    stops and offers a rebuild rather than guessing at a future layout.
    """

    REBUILD = "rebuild"
    MIGRATE = "migrate"


DEFAULT_SCHEMA_MISMATCH_POLICY = SchemaMismatchPolicy.REBUILD

# --- Pragmas ---------------------------------------------------------------
# Persistent: stored in the database header, set once at creation.
PERSISTENT_PRAGMAS: tuple[str, ...] = ("PRAGMA journal_mode=WAL;",)

# Milliseconds a connection waits for a writer lock before raising
# `sqlite3.OperationalError: database is locked`.
BUSY_TIMEOUT_MS = 5000

# Per-connection: SQLite resets these for every new connection, so the store
# reapplies them on EVERY connection it opens.
#   foreign_keys  - OFF by default in SQLite; without it the ON DELETE
#                   CASCADE clauses below are inert.
#   busy_timeout  - writer contention under the single-writer lease.
#   synchronous   - NORMAL is the WAL-appropriate setting: durable across
#                   process crash, with a small window in which an OS-level
#                   crash or power loss can lose the most recent commits.
#                   Acceptable because the graph is a derived index that can
#                   be rebuilt from source; it is never the system of record.
CONNECTION_PRAGMAS: tuple[str, ...] = (
    "PRAGMA foreign_keys=ON;",
    f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS};",
    "PRAGMA synchronous=NORMAL;",
)

# --- Tables ----------------------------------------------------------------
CREATE_TABLES: tuple[str, ...] = (
    # Version stamps, one row per component (§12). `dimension` is meaningful
    # only for the `vector` row.
    """
    CREATE TABLE IF NOT EXISTS schema_meta (
        component TEXT PRIMARY KEY,
        version INTEGER NOT NULL,
        dimension INTEGER,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
    # §6 incremental indexing: content hash AND parser identity, plus the
    # persisted line map so a jump-to-line never re-parses the container.
    """
    CREATE TABLE IF NOT EXISTS files (
        path TEXT PRIMARY KEY,
        project TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        parser_name TEXT NOT NULL,
        parser_version TEXT NOT NULL,
        stage TEXT NOT NULL,
        indexed_at TEXT NOT NULL,
        line_map_json TEXT
    )
    """,
    # GraphNode flattened: span as four integers, plus the normalized name
    # that backs the identity ladder's 0.8 rung.
    """
    CREATE TABLE IF NOT EXISTS nodes (
        id TEXT PRIMARY KEY,
        kind TEXT NOT NULL,
        name TEXT NOT NULL,
        name_normalized TEXT NOT NULL,
        domain TEXT NOT NULL,
        project TEXT NOT NULL,
        file TEXT NOT NULL,
        span_start_line INTEGER NOT NULL,
        span_start_col INTEGER NOT NULL,
        span_end_line INTEGER NOT NULL,
        span_end_col INTEGER NOT NULL,
        attrs_json TEXT NOT NULL
    )
    """,
    # GraphEdge flattened. The (src, dst, kind) primary key is the natural
    # key, so re-ingest upserts instead of duplicating; its implicit index
    # also serves outbound traversal. The second CHECK is the storage-layer
    # twin of the model's network_details-iff-network_exchange validator.
    """
    CREATE TABLE IF NOT EXISTS edges (
        src TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
        dst TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
        kind TEXT NOT NULL,
        confidence REAL NOT NULL
            CHECK (confidence >= 0.0 AND confidence <= 1.0),
        evidence_json TEXT NOT NULL,
        network_protocol TEXT,
        network_direction TEXT,
        network_peer_project TEXT,
        PRIMARY KEY (src, dst, kind),
        CHECK (
            (kind = 'network_exchange') = (
                network_protocol IS NOT NULL
                AND network_direction IS NOT NULL
                AND network_peer_project IS NOT NULL
            )
        )
    )
    """,
    # §6 identity ladder, third rung: the user-maintained alias table.
    """
    CREATE TABLE IF NOT EXISTS aliases (
        alias_normalized TEXT NOT NULL,
        domain TEXT NOT NULL,
        node_id TEXT NOT NULL REFERENCES nodes(id) ON DELETE CASCADE,
        alias TEXT NOT NULL,
        source TEXT NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY (alias_normalized, domain)
    )
    """,
    # §6 PageRank output, kept out of `nodes` so a re-scoring run never
    # rewrites node rows (and never invalidates an unrelated read).
    """
    CREATE TABLE IF NOT EXISTS node_scores (
        node_id TEXT PRIMARY KEY REFERENCES nodes(id) ON DELETE CASCADE,
        score REAL NOT NULL,
        seed TEXT,
        computed_at TEXT NOT NULL
    )
    """,
    # The ParserWarning stream, persisted: §6 requires every fallback to
    # warn, and acceptance criteria 2 and 6 are proven by *querying* these
    # rows. A warning that exists only in a log file cannot be asserted.
    """
    CREATE TABLE IF NOT EXISTS ingest_warnings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file TEXT NOT NULL,
        code TEXT NOT NULL,
        message TEXT NOT NULL,
        stage TEXT NOT NULL,
        span_start_line INTEGER,
        span_start_col INTEGER,
        span_end_line INTEGER,
        span_end_col INTEGER,
        created_at TEXT NOT NULL
    )
    """,
    # node id <-> vec0 rowid mapping. `vec0` is rowid-keyed at the pinned
    # sqlite-vec version, and the vector table itself is dimension-bound and
    # created lazily (see `vector_table_ddl`); keeping the mapping in a plain
    # table means node ids survive a vector-index rebuild.
    """
    CREATE TABLE IF NOT EXISTS node_vectors (
        node_id TEXT PRIMARY KEY REFERENCES nodes(id) ON DELETE CASCADE,
        vec_rowid INTEGER NOT NULL UNIQUE
    )
    """,
)

# --- Indices ---------------------------------------------------------------
# Every index is here to serve a named query shape, against §12's p95 <
# 500 ms graph-query target. An index nobody can explain is one nobody dares
# delete later, so the mapping below is part of the contract and Step 8's
# test asserts each one exists.
INDEX_PURPOSE: dict[str, str] = {
    "idx_nodes_domain_kind": (
        "/graph/query filtered lookup by domain and kind (the graph UI's "
        "domain filter bar)."
    ),
    "idx_nodes_project": (
        "/graph/query filtered lookup by owning project; also the "
        "per-project impact scope."
    ),
    "idx_nodes_file": (
        "per-file re-index (delete this file's nodes) and the code-view "
        "jump from a file to its nodes."
    ),
    "idx_nodes_name_normalized": (
        "identity ladder rung 2 (normalized match, 0.8) and cross-domain "
        "name resolution."
    ),
    "idx_edges_dst": (
        "inbound traversal for /graph/subgraph and for impact queries, "
        "which walk edges backwards from a changed symbol. Outbound "
        "traversal is served by the (src, dst, kind) primary-key index."
    ),
    "idx_edges_network_peer": (
        "acceptance criterion 7: partial index over network_exchange edges "
        "so 'which remote project reads this symbol' is cheap."
    ),
    "idx_node_scores_score": (
        "PageRank top-N selection when assembling a context bundle."
    ),
    "idx_ingest_warnings_file_code": (
        "acceptance criteria 2 and 6: count and name the warnings a file "
        "produced."
    ),
    "idx_aliases_node": (
        "reverse alias lookup (which aliases point at this node) for the "
        "node-inspection panel."
    ),
}

CREATE_INDICES: tuple[str, ...] = (
    """
    CREATE INDEX IF NOT EXISTS idx_nodes_domain_kind
        ON nodes (domain, kind)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_nodes_project
        ON nodes (project)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_nodes_file
        ON nodes (file)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_nodes_name_normalized
        ON nodes (name_normalized)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_edges_dst
        ON edges (dst, kind)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_edges_network_peer
        ON edges (network_peer_project, src)
        WHERE kind = 'network_exchange'
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_node_scores_score
        ON node_scores (score DESC)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_ingest_warnings_file_code
        ON ingest_warnings (file, code)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_aliases_node
        ON aliases (node_id)
    """,
)

# The full static schema, in application order.
SCHEMA_STATEMENTS: tuple[str, ...] = CREATE_TABLES + CREATE_INDICES

# --- schema_meta helpers (pure data) --------------------------------------
UPSERT_SCHEMA_META_SQL = """
    INSERT INTO schema_meta
        (component, version, dimension, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(component) DO UPDATE SET
        version = excluded.version,
        dimension = excluded.dimension,
        updated_at = excluded.updated_at
"""

SELECT_SCHEMA_META_SQL = """
    SELECT component, version, dimension FROM schema_meta WHERE component = ?
"""


def initial_schema_meta_rows(
    timestamp: str,
) -> tuple[tuple[str, int, int | None, str, str], ...]:
    """Parameter rows stamped when the graph schema is first applied.

    Only the `graph` component is stamped here. The `vector` row is written
    when the vector table is actually created, because its dimension is not
    known until an embedding model exists (M3, blueprint §8).
    """
    return (
        (
            SCHEMA_COMPONENT_GRAPH,
            GRAPH_SCHEMA_VERSION,
            None,
            timestamp,
            timestamp,
        ),
    )


# --- Vector index (decision D5) -------------------------------------------
# `vec0` requires a fixed dimension at CREATE time and no embedding model is
# chosen until M3 (blueprint §8 is an M3 fence), so the static schema above
# contains no vector table. It is created lazily on the first embedding, at
# the dimension that model produces, and that dimension is recorded in
# `schema_meta`'s `vector` row. A dimension change is a **rebuild** of the
# vector index, never an in-place migration (§12's default).
#
# M2 may therefore ship with this table never created. D5 (SQLite-Vec as the
# vector store) is confirmed by the extension's loadability plus a `vec0`
# create/insert/KNN probe — see Step 8's assertion 7 and the W1-C evidence
# file — and is ratified at W9.
VECTOR_TABLE_NAME = "vec_nodes"
VECTOR_EMBEDDING_COLUMN = "embedding"
MAX_VECTOR_DIMENSION = 8192


def vector_table_ddl(dimension: int) -> str:
    """Parameterized `vec0` DDL for a given embedding dimension.

    Raises:
        ValueError: if the dimension is not a usable positive size. A
            malformed dimension must fail here, not become a virtual table
            that cannot be queried.
    """
    if dimension < 1 or dimension > MAX_VECTOR_DIMENSION:
        raise ValueError(
            f"embedding dimension {dimension} is outside 1.."
            f"{MAX_VECTOR_DIMENSION}"
        )
    return (
        f"CREATE VIRTUAL TABLE IF NOT EXISTS {VECTOR_TABLE_NAME} "
        f"USING vec0({VECTOR_EMBEDDING_COLUMN} float[{dimension}])"
    )
