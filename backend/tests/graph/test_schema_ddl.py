"""The frozen graph DDL, asserted against a live database.

Every assertion here interrogates a real SQLite file created from
`backend.app.graph.schema`, not the constants that produced it: a pragma that
is set but not in force, or a CHECK that parses but never fires, would pass a
constants-only test and fail in production.

Assertion group 7 is decision D5's live proof (sqlite-vec loads, `vec0`
accepts a dimension-bound table, KNN returns). It is deliberately strict — it
fails, it does not skip.
"""

import datetime
import sqlite3
import struct
from pathlib import Path
from typing import Any

import pytest
import sqlite_vec  # type: ignore[import-untyped]

from backend.app.graph.models import CONFIDENCE_EXACT
from backend.app.graph.schema import (
    CONNECTION_PRAGMAS,
    GRAPH_SCHEMA_VERSION,
    INDEX_PURPOSE,
    PERSISTENT_PRAGMAS,
    SCHEMA_COMPONENT_GRAPH,
    SCHEMA_STATEMENTS,
    UPSERT_SCHEMA_META_SQL,
    VECTOR_TABLE_NAME,
    graph_db_path,
    initial_schema_meta_rows,
    vector_table_ddl,
)

INSERT_NODE_SQL = """
    INSERT INTO nodes (
        id, kind, name, name_normalized, domain, project, file,
        span_start_line, span_start_col, span_end_line, span_end_col,
        attrs_json
    ) VALUES (?, 'pou', ?, ?, 'plc', 'PlcProjectA', 'plc/A.TcPOU',
              1, 0, 2, 0, '{}')
"""

INSERT_EDGE_SQL = """
    INSERT INTO edges (
        src, dst, kind, confidence, evidence_json,
        network_protocol, network_direction, network_peer_project
    ) VALUES (?, ?, ?, ?, '[]', ?, ?, ?)
"""

UPSERT_EDGE_SQL = INSERT_EDGE_SQL.rstrip() + """
    ON CONFLICT(src, dst, kind) DO UPDATE SET
        confidence = excluded.confidence,
        evidence_json = excluded.evidence_json
"""


def add_node(conn: sqlite3.Connection, node_id: str, name: str) -> None:
    conn.execute(INSERT_NODE_SQL, (node_id, name, name.casefold()))


def add_edge(
    conn: sqlite3.Connection,
    src: str,
    dst: str,
    kind: str = "calls",
    confidence: float = CONFIDENCE_EXACT,
    network: tuple[str, str, str] | None = None,
    sql: str = INSERT_EDGE_SQL,
) -> None:
    details = network if network is not None else (None, None, None)
    conn.execute(sql, (src, dst, kind, confidence, *details))


@pytest.fixture()
def graph_db(tmp_path: Path) -> Any:
    """A real, on-disk graph database with the frozen schema applied.

    Never the resolved data directory: the path comes from `tmp_path`.
    """
    conn = sqlite3.connect(tmp_path / "graph.db")
    for pragma in PERSISTENT_PRAGMAS:
        conn.execute(pragma)
    for pragma in CONNECTION_PRAGMAS:
        conn.execute(pragma)
    for statement in SCHEMA_STATEMENTS:
        conn.execute(statement)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    conn.executemany(UPSERT_SCHEMA_META_SQL, initial_schema_meta_rows(now))
    conn.commit()
    try:
        yield conn
    finally:
        conn.close()


def test_journal_mode_is_wal(graph_db: sqlite3.Connection) -> None:
    """Blueprint §6: the graph/vector store runs SQLite in WAL mode."""
    mode = graph_db.execute("PRAGMA journal_mode").fetchone()[0]
    assert mode.lower() == "wal"


def test_schema_meta_stamps_the_graph_version(
    graph_db: sqlite3.Connection,
) -> None:
    """§12: the graph DB carries a schema version stamp."""
    row = graph_db.execute(
        "SELECT version, dimension FROM schema_meta WHERE component = ?",
        (SCHEMA_COMPONENT_GRAPH,),
    ).fetchone()
    assert row is not None
    assert row[0] == GRAPH_SCHEMA_VERSION
    assert row[1] is None


def test_vector_row_is_absent_until_a_dimension_exists(
    graph_db: sqlite3.Connection,
) -> None:
    """No embedding model is chosen in M2, so no vector stamp is written."""
    assert (
        graph_db.execute(
            "SELECT COUNT(*) FROM schema_meta WHERE component = 'vector'"
        ).fetchone()[0]
        == 0
    )


def test_core_schema_contains_no_vector_table(
    graph_db: sqlite3.Connection,
) -> None:
    """`vec0` fixes its dimension at creation, so the table is lazy (D5)."""
    names = {
        row[0]
        for row in graph_db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    assert VECTOR_TABLE_NAME not in names


def test_foreign_keys_are_enforced(graph_db: sqlite3.Connection) -> None:
    """The pragma is doing work: a dangling edge is rejected."""
    assert graph_db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    add_node(graph_db, "plc:pou:a", "FB_A")
    with pytest.raises(sqlite3.IntegrityError):
        add_edge(graph_db, "plc:pou:a", "plc:pou:missing")
    add_node(graph_db, "plc:pou:b", "FB_B")
    add_edge(graph_db, "plc:pou:a", "plc:pou:b")
    assert graph_db.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 1


def test_deleting_a_node_cascades_to_its_edges(
    graph_db: sqlite3.Connection,
) -> None:
    """Per-file re-index removes nodes; their edges must not survive."""
    add_node(graph_db, "plc:pou:a", "FB_A")
    add_node(graph_db, "plc:pou:b", "FB_B")
    add_edge(graph_db, "plc:pou:a", "plc:pou:b")
    graph_db.execute("DELETE FROM nodes WHERE id = 'plc:pou:b'")
    assert graph_db.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0


@pytest.mark.parametrize("confidence", [1.5, -0.1])
def test_confidence_check_rejects_out_of_range(
    graph_db: sqlite3.Connection, confidence: float
) -> None:
    """The 0..1 contract bound is enforced by the database too."""
    add_node(graph_db, "plc:pou:a", "FB_A")
    add_node(graph_db, "plc:pou:b", "FB_B")
    with pytest.raises(sqlite3.IntegrityError):
        add_edge(graph_db, "plc:pou:a", "plc:pou:b", confidence=confidence)


def test_network_columns_are_required_iff_network_exchange(
    graph_db: sqlite3.Connection,
) -> None:
    """The storage twin of the model's network_details iff-rule."""
    add_node(graph_db, "plc:pou:a", "FB_A")
    add_node(graph_db, "plc:pou:b", "FB_B")
    with pytest.raises(sqlite3.IntegrityError):
        add_edge(graph_db, "plc:pou:a", "plc:pou:b", kind="network_exchange")
    with pytest.raises(sqlite3.IntegrityError):
        add_edge(
            graph_db,
            "plc:pou:a",
            "plc:pou:b",
            kind="calls",
            network=("nv", "publish", "PlcProjectB"),
        )
    add_edge(
        graph_db,
        "plc:pou:a",
        "plc:pou:b",
        kind="network_exchange",
        network=("nv", "publish", "PlcProjectB"),
    )
    assert (
        graph_db.execute(
            "SELECT network_peer_project FROM edges "
            "WHERE kind = 'network_exchange'"
        ).fetchone()[0]
        == "PlcProjectB"
    )


def test_edge_natural_key_upserts_instead_of_duplicating(
    graph_db: sqlite3.Connection,
) -> None:
    """Re-ingest must update (src, dst, kind), never append a duplicate."""
    add_node(graph_db, "plc:pou:a", "FB_A")
    add_node(graph_db, "plc:pou:b", "FB_B")
    add_edge(graph_db, "plc:pou:a", "plc:pou:b", confidence=0.6)
    with pytest.raises(sqlite3.IntegrityError):
        add_edge(graph_db, "plc:pou:a", "plc:pou:b", confidence=0.8)
    add_edge(
        graph_db,
        "plc:pou:a",
        "plc:pou:b",
        confidence=0.8,
        sql=UPSERT_EDGE_SQL,
    )
    rows = graph_db.execute("SELECT confidence FROM edges").fetchall()
    assert rows == [(0.8,)]


def test_alias_key_is_unique_per_domain(graph_db: sqlite3.Connection) -> None:
    """Identity ladder rung 3: one canonical node per (alias, domain)."""
    add_node(graph_db, "plc:pou:a", "FB_A")
    insert = (
        "INSERT INTO aliases (alias_normalized, domain, node_id, alias, "
        "source, created_at) VALUES (?, 'plc', 'plc:pou:a', ?, 'user', '0')"
    )
    graph_db.execute(insert, ("pumpa", "Pump_A"))
    with pytest.raises(sqlite3.IntegrityError):
        graph_db.execute(insert, ("pumpa", "PUMPA"))


def test_every_documented_index_exists(graph_db: sqlite3.Connection) -> None:
    """Each index in `INDEX_PURPOSE` is real, and each has a stated purpose."""
    existing = {
        row[0]
        for row in graph_db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'index'"
        )
    }
    assert set(INDEX_PURPOSE) <= existing
    assert all(purpose.strip() for purpose in INDEX_PURPOSE.values())


def test_graph_db_is_a_separate_file_from_the_job_queue() -> None:
    """No ATTACH: transactions are not atomic across attached databases."""
    path = graph_db_path()
    assert path.name == "graph.db"
    assert path.parent == (path.parent / "jobs.db").parent
    assert path != path.parent / "jobs.db"


@pytest.mark.parametrize("dimension", [0, -1, 100_000])
def test_vector_table_ddl_rejects_unusable_dimensions(
    dimension: int,
) -> None:
    """A malformed dimension fails loudly, not as an unqueryable table."""
    with pytest.raises(ValueError):
        vector_table_ddl(dimension)


def test_sqlite_vec_loads_and_serves_knn(graph_db: sqlite3.Connection) -> None:
    """Decision D5's live proof, on the real graph database file.

    Strict on purpose: if an environment cannot load SQLite extensions, that
    is a D5-relevant fact worth learning now rather than at W5.
    """
    graph_db.enable_load_extension(True)
    sqlite_vec.load(graph_db)
    graph_db.enable_load_extension(False)

    version = graph_db.execute("SELECT vec_version()").fetchone()[0]
    assert version

    graph_db.execute(vector_table_ddl(4))
    tables = {
        row[0]
        for row in graph_db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    assert VECTOR_TABLE_NAME in tables

    embedding = struct.pack("4f", 1.0, 2.0, 3.0, 4.0)
    graph_db.execute(
        f"INSERT INTO {VECTOR_TABLE_NAME}(rowid, embedding) VALUES (?, ?)",
        (1, embedding),
    )
    add_node(graph_db, "plc:pou:a", "FB_A")
    graph_db.execute(
        "INSERT INTO node_vectors (node_id, vec_rowid) VALUES (?, ?)",
        ("plc:pou:a", 1),
    )
    # The KNN search must be its own scan with an explicit `k`: vec0 rejects
    # a MATCH whose LIMIT it cannot see, which is exactly what happens when
    # the match is written inside a JOIN. Recorded in decision 0010 so W5's
    # implementation does not rediscover it.
    hits = graph_db.execute(
        "WITH knn AS ("
        f" SELECT rowid AS vec_rowid, distance FROM {VECTOR_TABLE_NAME}"
        " WHERE embedding MATCH ? AND k = 1"
        ") SELECT node_vectors.node_id, knn.distance FROM knn "
        "JOIN node_vectors USING (vec_rowid)",
        (embedding,),
    ).fetchall()
    assert hits == [("plc:pou:a", 0.0)]
