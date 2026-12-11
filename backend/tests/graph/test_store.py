"""`GraphStore` (W5, S2-7) — the suite proving decision 0015's determinations.

Every test here asserts against a real, `tmp_path`-backed SQLite database
created through `GraphStore` itself, never against the DDL constants in
isolation (`test_schema_ddl.py` already covers the DDL-level claim; this
module proves the store's *own* connections carry the same guarantees).
No test may create or touch a database anywhere in the working tree.

Named tests cite the `docs/decisions/0015-graphstore-implementation.md`
question they prove, in their docstring, so a future reader does not have to
re-derive which determination a given assertion is protecting.
"""

from __future__ import annotations

import hashlib
import inspect
import os
import random
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator

import pytest
from pydantic import ValidationError

from backend.app.graph import schema
from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NodeKind,
    Span,
)
from backend.app.graph.store import (
    DEFAULT_QUERY_LIMIT,
    MAX_QUERY_LIMIT,
    MAX_SUBGRAPH_NODES,
    MAX_TRAVERSAL_DEPTH,
    _IN_LIST_BATCH_SIZE,
    AbsolutePathRejectedError,
    FileChangeReason,
    FileIndexState,
    GraphIntegrityError,
    GraphOperationalError,
    GraphQuery,
    GraphRebuildBlockedError,
    GraphRebuildFailedError,
    GraphStore,
    GraphStoreNotOpenError,
    SubgraphRequest,
    TraversalDirection,
)
from backend.app.parsers.base import DegradationStage, ParserResult, ParserWarning
from backend.app.parsers.line_map import BlockKind, LineEnding, LineMap, LineMapBlock

# --- Fixture builders (no `self`; pure construction) -----------------------


def node(
    node_id: str,
    *,
    file: str = "plc/default.st",
    project: str = "P",
    name: str | None = None,
    kind: NodeKind = NodeKind.POU,
    domain: Domain = Domain.PLC,
    line: int = 1,
) -> GraphNode:
    """A minimal, valid `GraphNode` keyed by `node_id`."""
    return GraphNode(
        id=node_id,
        kind=kind,
        name=name if name is not None else node_id,
        domain=domain,
        project=project,
        file=file,
        span=Span(start_line=line, start_col=0, end_line=line, end_col=5),
        attrs={},
    )


def edge(
    src: str,
    dst: str,
    *,
    kind: EdgeKind = EdgeKind.CALLS,
    confidence: float = CONFIDENCE_EXACT,
    evidence: list[EvidenceRef] | None = None,
) -> GraphEdge:
    """A minimal, valid `GraphEdge` from `src` to `dst`."""
    return GraphEdge(
        src=src,
        dst=dst,
        kind=kind,
        confidence=confidence,
        evidence=evidence if evidence is not None else [],
    )


def parser_result(
    source_file: str,
    *,
    nodes: list[GraphNode] | None = None,
    edges: list[GraphEdge] | None = None,
    content_hash: str | None = None,
    parser_name: str = "test_parser",
    parser_version: str = "1",
    stage: DegradationStage = DegradationStage.STRUCTURED,
    line_map: LineMap | None = None,
) -> ParserResult:
    """A minimal, valid `ParserResult` for `source_file`.

    `content_hash` defaults to a deterministic hash of the path itself so
    callers that do not care about content-hash semantics never have to
    invent one; tests that DO care (Q13) pass an explicit value.
    """
    if content_hash is None:
        content_hash = hashlib.sha256(source_file.encode("utf-8")).hexdigest()
    return ParserResult(
        source_file=source_file,
        nodes=nodes if nodes is not None else [],
        edges=edges if edges is not None else [],
        warnings=[],
        stage=stage,
        content_hash=content_hash,
        parser_name=parser_name,
        parser_version=parser_version,
        line_map=line_map,
    )


def _vector_capability_probe() -> bool:
    """The Q11 runtime capability check, executed once at collection time.

    Mirrors `ensure_vector_table`'s own three steps exactly, against a
    throwaway `:memory:` connection: `enable_load_extension`,
    `sqlite_vec.load`, then a `CREATE VIRTUAL TABLE ... USING vec0(...)`.
    Never gated on `sys.platform` and never on decision 0015's recorded
    local observation — this is the fixture predicate Q11 requires.
    """
    try:
        import sqlite_vec  # type: ignore[import-not-found]
    except ImportError:
        return False
    conn = sqlite3.connect(":memory:")
    try:
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
        conn.execute("CREATE VIRTUAL TABLE t USING vec0(embedding float[4])")
        return True
    except Exception:
        return False
    finally:
        conn.close()


VECTOR_CAPABLE = _vector_capability_probe()


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """An opened, schema-applied `GraphStore` over a `tmp_path` database."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    try:
        yield s
    finally:
        s.close()


# --- Batch 1: schema, pragma, rebuild ---------------------------------------


def test_schema_applies_and_stamps_version(tmp_path: Path) -> None:
    """Q6: a fresh db, `apply_schema()`'d, stamps `GRAPH_SCHEMA_VERSION`."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    try:
        check = s.check_schema_version()
        assert check.matches is True
        assert check.found_version == schema.GRAPH_SCHEMA_VERSION
    finally:
        s.close()


@pytest.mark.parametrize("policy", list(schema.SchemaMismatchPolicy))
def test_schema_mismatch_triggers_policy(
    tmp_path: Path, policy: schema.SchemaMismatchPolicy
) -> None:
    """Q6: a wrong stamped version is a mismatch under every policy member.

    M2 ships exactly one schema version, so `REBUILD` and `MIGRATE` both
    perform the same full rebuild (Q6's own determination) — this test
    enumerates the policy from the frozen enum, not a hard-coded pair.
    """
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    assert s._writer_conn is not None
    s._writer_conn.execute(
        schema.UPSERT_SCHEMA_META_SQL,
        (
            schema.SCHEMA_COMPONENT_GRAPH,
            schema.GRAPH_SCHEMA_VERSION + 1,
            None,
            "t",
            "t",
        ),
    )
    try:
        check = s.check_schema_version()
        assert check.matches is False
        assert check.action == schema.SchemaMismatchPolicy.REBUILD
        s.rebuild(policy=policy)
        assert s.check_schema_version().matches is True
    finally:
        s.close()


def test_schema_check_on_missing_meta_row(tmp_path: Path) -> None:
    """Q6: no `schema_meta` row at all is `found_version=None`, not a mismatch."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    assert s._writer_conn is not None
    for statement in schema.SCHEMA_STATEMENTS:
        s._writer_conn.execute(statement)
    try:
        check = s.check_schema_version()
        assert check.found_version is None
        assert check.matches is False
        assert check.action is None
    finally:
        s.close()


def test_rebuild_discards_and_recreates(store: GraphStore) -> None:
    """Q6/Q7: `rebuild()` empties the index and re-stamps the schema."""
    store.index_file(parser_result("plc/a.st", nodes=[node("n1", file="plc/a.st")]), project="P")
    store.rebuild()
    assert store.check_schema_version().matches is True
    with store._reader_connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0] == 0


def test_rebuild_with_open_reader(tmp_path: Path) -> None:
    """Q7: `rebuild()` refuses while a store-opened reader is still open.

    A real refusal, not a race-prone detection (0015 Q7) — proven here by
    asserting both the refusal while the reader context is open and success
    immediately after it closes.
    """
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    with s._reader_connection():
        with pytest.raises(GraphRebuildBlockedError):
            s.rebuild()
    s.rebuild()
    assert s.check_schema_version().matches is True
    s.close()


def test_wal_and_foreign_keys_enabled(store: GraphStore) -> None:
    """Q2: the full pragma sequence is in force on writer AND reader connections.

    Per 0010 §13, `foreign_keys`/`busy_timeout`/`synchronous` are
    per-connection and default off; a reader opened without the sequence
    silently loses referential enforcement. This asserts the store's own
    connections, which `test_schema_ddl.py` does not cover.
    """
    assert store._writer_conn is not None
    assert store._writer_conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
    assert store._writer_conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert (
        store._writer_conn.execute("PRAGMA busy_timeout").fetchone()[0]
        == schema.BUSY_TIMEOUT_MS
    )
    assert store._writer_conn.execute("PRAGMA synchronous").fetchone()[0] == 1
    with store._reader_connection() as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == schema.BUSY_TIMEOUT_MS
        assert conn.execute("PRAGMA synchronous").fetchone()[0] == 1


def test_reader_sees_committed_writes_during_open_write(store: GraphStore) -> None:
    """Q2: WAL + `busy_timeout` let a reader read prior state without locking.

    With the writer inside an open `BEGIN IMMEDIATE`, a reader connection
    must read the prior committed state, not raise `database is locked` —
    this is what W6 depends on.
    """
    store.index_file(parser_result("plc/a.st", nodes=[node("n1", file="plc/a.st")]), project="P")
    assert store._writer_conn is not None
    store._writer_conn.execute("BEGIN IMMEDIATE")
    try:
        with store._reader_connection() as conn:
            count = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        assert count == 1
    finally:
        store._writer_conn.execute("COMMIT")


# --- Batch 2: transaction, cascade, idempotency, caps, subgraph ------------


def test_index_file_is_one_transaction(store: GraphStore) -> None:
    """Q3: an FK violation inside `index_file` leaves zero rows from that file."""
    result = parser_result(
        "plc/b.st",
        nodes=[node("n1", file="plc/b.st")],
        edges=[edge("n1", "missing")],
    )
    with pytest.raises(GraphIntegrityError):
        store.index_file(result, project="P")
    with store._reader_connection() as conn:
        assert (
            conn.execute("SELECT COUNT(*) FROM nodes WHERE file = ?", ("plc/b.st",)).fetchone()[
                0
            ]
            == 0
        )
        assert conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0


def test_index_file_rolls_back_on_late_failure(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q3: a non-FK failure AFTER the node/edge loops still rolls back everything.

    The FK test alone only proves the edge loop rolls back; this proves the
    transaction wraps the whole per-file write, including the file-row write
    that runs last.
    """
    result = parser_result("plc/c.st", nodes=[node("n1", file="plc/c.st")])

    def boom(
        self: GraphStore,
        conn: sqlite3.Connection,
        res: ParserResult,
        project: str,
        path: str,
    ) -> None:
        raise RuntimeError("late failure after node/edge loops succeeded")

    monkeypatch.setattr(GraphStore, "_execute_file_row_upsert", boom)
    with pytest.raises(RuntimeError):
        store.index_file(result, project="P")
    with store._reader_connection() as conn:
        assert (
            conn.execute("SELECT COUNT(*) FROM nodes WHERE file = ?", ("plc/c.st",)).fetchone()[
                0
            ]
            == 0
        )


def test_index_file_raises_named_error_not_sqlite3(store: GraphStore) -> None:
    """Q14: the FK violation surfaces as `GraphIntegrityError`, not raw sqlite3."""
    result = parser_result(
        "plc/d.st",
        nodes=[node("n1", file="plc/d.st")],
        edges=[edge("n1", "missing")],
    )
    with pytest.raises(GraphIntegrityError) as excinfo:
        store.index_file(result, project="P")
    assert not isinstance(excinfo.value, sqlite3.IntegrityError)


def test_edge_cascade_on_node_delete(store: GraphStore) -> None:
    """Q5: `delete_file_rows` removes nodes; cascade removes their edges too."""
    n1 = node("n1", file="plc/e.st")
    n2 = node("n2", file="plc/e.st")
    store.index_file(
        parser_result("plc/e.st", nodes=[n1, n2], edges=[edge("n1", "n2")]), project="P"
    )
    store.delete_file_rows("plc/e.st")
    with store._reader_connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0


def test_reindex_same_file_is_idempotent(store: GraphStore) -> None:
    """Q4: re-indexing the same file twice leaves exactly one row per node.

    Asserted on table row counts queried from the database, not on
    `index_file`'s return value — per Q4, the return value is a batch-size
    echo, not a change-detection signal.
    """
    result = parser_result("plc/f.st", nodes=[node("n1", file="plc/f.st")])
    store.index_file(result, project="P")
    store.index_file(result, project="P")
    with store._reader_connection() as conn:
        assert (
            conn.execute("SELECT COUNT(*) FROM nodes WHERE file = ?", ("plc/f.st",)).fetchone()[
                0
            ]
            == 1
        )


def test_request_models_reject_over_cap_values() -> None:
    """Q10: the caps are real at the boundary Pydantic owns, not a store clamp."""
    with pytest.raises(ValidationError):
        GraphQuery(limit=MAX_QUERY_LIMIT + 1)
    with pytest.raises(ValidationError):
        SubgraphRequest(seed_ids=("n1",), depth=MAX_TRAVERSAL_DEPTH + 1)
    with pytest.raises(ValidationError):
        SubgraphRequest(seed_ids=("n1",), max_nodes=MAX_SUBGRAPH_NODES + 1)


def test_query_default_limit_applies(store: GraphStore) -> None:
    """Q10: a `GraphQuery` with no explicit limit returns at most the default."""
    many_nodes = [
        node(f"n{i}", file="plc/g.st", name=f"Sym{i}")
        for i in range(DEFAULT_QUERY_LIMIT + 50)
    ]
    store.index_file(parser_result("plc/g.st", nodes=many_nodes), project="P")
    result = store.query(GraphQuery())
    assert len(result.nodes) == DEFAULT_QUERY_LIMIT
    assert result.truncated is True


def test_subgraph_depth_cap(store: GraphStore) -> None:
    """Q9: traversal stops at the requested depth, not at `MAX_TRAVERSAL_DEPTH`."""
    chain = [node(f"c{i}", file="plc/h.st") for i in range(10)]
    edges = [edge(f"c{i}", f"c{i + 1}") for i in range(9)]
    store.index_file(parser_result("plc/h.st", nodes=chain, edges=edges), project="P")
    request = SubgraphRequest(seed_ids=("c0",), depth=3, direction=TraversalDirection.OUTBOUND)
    result = store.subgraph(request)
    assert {n.id for n in result.nodes} == {"c0", "c1", "c2", "c3"}


def test_subgraph_node_cap_sets_truncated(store: GraphStore) -> None:
    """Q9: a fan-out that overflows `max_nodes` is capped and marked truncated."""
    hub = node("hub", file="plc/i.st")
    leaves = [node(f"leaf{i}", file="plc/i.st") for i in range(20)]
    edges = [edge("hub", f"leaf{i}") for i in range(20)]
    store.index_file(parser_result("plc/i.st", nodes=[hub, *leaves], edges=edges), project="P")
    request = SubgraphRequest(
        seed_ids=("hub",), depth=1, direction=TraversalDirection.OUTBOUND, max_nodes=5
    )
    result = store.subgraph(request)
    assert len(result.nodes) == 5
    assert result.truncated is True


def test_subgraph_complete_result_not_truncated(store: GraphStore) -> None:
    """Q9: a traversal that fits inside both caps leaves `truncated` False.

    Without this test, an implementation that hard-codes `truncated=True`
    would still pass the node-cap test above.
    """
    hub = node("hub2", file="plc/j.st")
    leaves = [node(f"leaf2_{i}", file="plc/j.st") for i in range(3)]
    edges = [edge("hub2", f"leaf2_{i}") for i in range(3)]
    store.index_file(parser_result("plc/j.st", nodes=[hub, *leaves], edges=edges), project="P")
    request = SubgraphRequest(seed_ids=("hub2",), depth=2, direction=TraversalDirection.OUTBOUND)
    result = store.subgraph(request)
    assert result.truncated is False


def test_subgraph_cycle_terminates(store: GraphStore) -> None:
    """Q9: a 3-node cycle returns each node exactly once and terminates.

    A `UNION ALL` recursive CTE with only a depth guard would re-expand this
    cycle every level; the visited-set BFS must not.
    """
    nodes = [node(n, file="plc/k.st") for n in ("cy_a", "cy_b", "cy_c")]
    edges = [edge("cy_a", "cy_b"), edge("cy_b", "cy_c"), edge("cy_c", "cy_a")]
    store.index_file(parser_result("plc/k.st", nodes=nodes, edges=edges), project="P")
    request = SubgraphRequest(
        seed_ids=("cy_a",), depth=MAX_TRAVERSAL_DEPTH, direction=TraversalDirection.OUTBOUND
    )
    result = store.subgraph(request)
    ids = [n.id for n in result.nodes]
    assert sorted(ids) == ["cy_a", "cy_b", "cy_c"]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("direction", list(TraversalDirection))
def test_subgraph_direction(store: GraphStore, direction: TraversalDirection) -> None:
    """Q9: each `TraversalDirection` member is honoured, enumerated from the enum."""
    nodes = [node("dir_a", file="plc/l.st"), node("dir_b", file="plc/l.st")]
    store.index_file(
        parser_result("plc/l.st", nodes=nodes, edges=[edge("dir_a", "dir_b")]), project="P"
    )
    request = SubgraphRequest(seed_ids=("dir_a",), depth=1, direction=direction)
    result = store.subgraph(request)
    ids = {n.id for n in result.nodes}
    if direction is TraversalDirection.INBOUND:
        assert ids == {"dir_a"}
    else:
        assert ids == {"dir_a", "dir_b"}


# --- Batch 3: alias, changed_files, scores, line map, paths, vector --------


def test_alias_roundtrip(store: GraphStore) -> None:
    """Q1 identity ladder rung 3: alias write/read, and the `folds_case` boundary.

    An `app`-domain alias must not match case-insensitively; a `plc`-domain
    alias must.
    """
    n1 = node("alias_n1", file="plc/m.st", domain=Domain.PLC)
    n2 = node("alias_n2", file="plc/m.st", domain=Domain.APP)
    store.index_file(parser_result("plc/m.st", nodes=[n1, n2]), project="P")

    store.upsert_alias("Pump_A", Domain.PLC, "alias_n1", source="user")
    store.upsert_alias("Thing", Domain.APP, "alias_n2", source="user")

    assert store.lookup_by_alias("pump_a", Domain.PLC) == "alias_n1"
    assert store.lookup_by_alias("PUMP_A", Domain.PLC) == "alias_n1"
    assert store.lookup_by_alias("thing", Domain.APP) is None
    assert store.lookup_by_alias("Thing", Domain.APP) == "alias_n2"
    assert store.lookup_by_alias("does-not-exist", Domain.PLC) is None


def test_changed_files_reasons(store: GraphStore) -> None:
    """Q13: NEW / CONTENT_CHANGED / PARSER_CHANGED / omitted-when-unchanged."""
    store.index_file(
        parser_result("plc/n1.st", content_hash="a" * 64, parser_version="1"), project="P"
    )
    store.index_file(
        parser_result("plc/n2.st", content_hash="b" * 64, parser_version="1"), project="P"
    )
    store.index_file(
        parser_result("plc/n3.st", content_hash="c" * 64, parser_version="1"), project="P"
    )

    candidates = [
        FileIndexState(path="plc/new.st", content_hash="d" * 64, parser_name="test_parser", parser_version="1"),
        FileIndexState(path="plc/n2.st", content_hash="e" * 64, parser_name="test_parser", parser_version="1"),
        FileIndexState(path="plc/n3.st", content_hash="c" * 64, parser_name="test_parser", parser_version="2"),
        FileIndexState(path="plc/n1.st", content_hash="a" * 64, parser_name="test_parser", parser_version="1"),
    ]
    changes = store.changed_files(candidates)
    by_path = {c.path: c.reason for c in changes}
    assert by_path["plc/new.st"] == FileChangeReason.NEW
    assert by_path["plc/n2.st"] == FileChangeReason.CONTENT_CHANGED
    assert by_path["plc/n3.st"] == FileChangeReason.PARSER_CHANGED
    assert "plc/n1.st" not in by_path


def test_file_index_state_round_trips_what_index_file_stored(
    store: GraphStore,
) -> None:
    """`0140` D3: the read returns the identity the parse carried (`DEF-61`)."""
    result = parser_result(
        "plc/fis.st", content_hash="f" * 64, parser_version="7"
    )
    store.index_file(result, project="P")

    state = store.file_index_state("plc/fis.st")
    assert state is not None
    assert state.path == "plc/fis.st"
    assert state.content_hash == result.content_hash
    assert state.parser_name == result.parser_name
    assert state.parser_version == result.parser_version


def test_file_index_state_canonicalizes_its_path(store: GraphStore) -> None:
    """Q12: a `./`-prefixed path finds the row `index_file` wrote."""
    store.index_file(
        parser_result("plc/fis_canon.st", content_hash="1" * 64), project="P"
    )

    plain = store.file_index_state("plc/fis_canon.st")
    dotted = store.file_index_state("./plc/fis_canon.st")
    assert plain is not None
    assert dotted == plain


def test_file_index_state_is_none_for_an_unindexed_path(
    store: GraphStore,
) -> None:
    """`0140` D4: no row means the store cannot vouch for the file."""
    assert store.file_index_state("plc/never_indexed.st") is None


def test_file_index_state_is_none_after_delete_file_rows(
    store: GraphStore,
) -> None:
    """`0140` D4: deleting a file's rows takes its identity with them."""
    store.index_file(
        parser_result("plc/fis_del.st", content_hash="2" * 64), project="P"
    )
    assert store.file_index_state("plc/fis_del.st") is not None

    store.delete_file_rows("plc/fis_del.st")
    assert store.file_index_state("plc/fis_del.st") is None


def test_file_index_state_source_holds_one_select_and_no_write(
    store: GraphStore,
) -> None:
    """`0140` D3: the one new store method is a read, proven from its source.

    `run-block` §5 lets this block name exactly one new public store method;
    this pin is what keeps it a read after a later edit.
    """
    source = inspect.getsource(GraphStore.file_index_state)
    assert len(re.findall(r"\bSELECT\b", source)) == 1
    for keyword in ("INSERT", "UPDATE", "DELETE", "BEGIN"):
        assert re.search(rf"\b{keyword}\b", source) is None, keyword


def test_write_and_top_scored_nodes(store: GraphStore) -> None:
    """§6: `write_scores` replaces rather than accumulates; ordering + limit."""
    nodes = [node(f"score_n{i}", file="plc/o.st") for i in range(1, 4)]
    store.index_file(parser_result("plc/o.st", nodes=nodes), project="P")

    store.write_scores(
        {"score_n1": 0.1, "score_n2": 0.9, "score_n3": 0.5}, seed="s1"
    )
    top = store.top_scored_nodes(limit=2)
    assert [n.id for n in top] == ["score_n2", "score_n3"]

    store.write_scores({"score_n1": 0.7}, seed="s2")
    top2 = store.top_scored_nodes(limit=10)
    assert [n.id for n in top2] == ["score_n1"]


def test_line_map_roundtrip(store: GraphStore) -> None:
    """Q8: a byte-anchored map with multi-byte UTF-8 and CRLF survives round trip.

    An ASCII-with-LF fixture would pass under a broken implementation and
    prove nothing.
    """
    content = "PROGRAM Ünïcode\r\n  a := 1;\r\n".encode("utf-8")
    content_hash = hashlib.sha256(content).hexdigest()
    block = LineMapBlock(
        member_path="Ünïcode",
        block_kind=BlockKind.IMPLEMENTATION,
        extracted_start_line=1,
        extracted_line_count=2,
        container_start_line=1,
        container_start_byte=0,
        container_end_byte=len(content),
        line_ending=LineEnding.CRLF,
        cdata_wrapped=False,
    )
    line_map = LineMap(container_file="plc/p.st", container_hash=content_hash, blocks=[block])
    result = parser_result("plc/p.st", content_hash=content_hash, line_map=line_map)
    store.index_file(result, project="P")

    round_tripped = store.line_map_for("plc/p.st")
    assert round_tripped is not None
    assert round_tripped.matches_container(content_hash)
    assert round_tripped == line_map
    assert store.line_map_for("plc/does-not-exist.st") is None


def test_store_paths_are_repository_relative(store: GraphStore) -> None:
    """Q12: no stored path is absolute, and an absolute `source_file` is refused.

    `index_file` verifies-and-refuses; it never silently normalizes an
    absolute path on the caller's behalf (DEF-18's forward obligation).
    """
    store.index_file(
        parser_result("plc/q.st", nodes=[node("rel_n1", file="plc/q.st")]), project="P"
    )
    with store._reader_connection() as conn:
        file_paths = [r[0] for r in conn.execute("SELECT path FROM files").fetchall()]
        node_files = [r[0] for r in conn.execute("SELECT file FROM nodes").fetchall()]
    for value in [*file_paths, *node_files]:
        assert ":" not in value
        assert "\\" not in value
        assert not value.startswith("/")

    with pytest.raises(AbsolutePathRejectedError):
        store.index_file(parser_result("/abs/path.st"), project="P")
    with pytest.raises(AbsolutePathRejectedError):
        store.index_file(parser_result("C:\\abs\\path.st"), project="P")


def test_ensure_vector_table_rejects_non_int_dimension(store: GraphStore) -> None:
    """Q14/F-06: a `bool` or `float` dimension fails before any sqlite-vec call.

    Not gated on the capability probe: this validation runs before the
    capability probe is ever reached, regardless of platform.
    """
    with pytest.raises(ValueError):
        store.ensure_vector_table(True)  # bool is an int subclass
    with pytest.raises(ValueError):
        store.ensure_vector_table(3.5)  # type: ignore[arg-type]


@pytest.mark.skipif(
    not VECTOR_CAPABLE, reason="sqlite-vec runtime capability probe failed (Q11)"
)
def test_ensure_vector_table_creates_and_stamps(store: GraphStore) -> None:
    """Q11: on a capable platform, the table is created and the dimension stamped."""
    store.ensure_vector_table(4)
    assert store.vector_dimension() == 4


def test_vector_dimension_is_none_before_creation(tmp_path: Path) -> None:
    """Q11: `vector_dimension()` is `None` on any db where the table never ran.

    Not gated on the capability probe: this is true regardless of whether
    the platform can load sqlite-vec at all.
    """
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    try:
        assert s.vector_dimension() is None
    finally:
        s.close()


# --- Batch 4: W5-C review fixes — F-19, F-22, F-23 --------------------------


def test_corrupt_database_file_raises_named_error(tmp_path: Path) -> None:
    """Q14/F-19: a `graph.db` of garbage bytes raises `GraphOperationalError`.

    A single-byte or empty file is not acceptable here: SQLite accepts a
    zero-length file as a valid empty database, so this writes >= 512 bytes
    of non-SQLite garbage. `open()` and `query()` are both inside one
    `pytest.raises` block because which of the two first touches the corrupt
    header is a libsqlite build detail that may differ between this machine
    and CI; the test asserts the refusal, not the statement.
    """
    db_path = tmp_path / "graph.db"
    db_path.write_bytes(b"not a sqlite database, just garbage bytes" * 16)
    assert db_path.stat().st_size >= 512
    s = GraphStore(db_path=db_path)
    with pytest.raises(GraphOperationalError):
        s.open()
        s.query(GraphQuery())


@pytest.mark.parametrize(
    "call",
    [
        lambda s: s.upsert_nodes([node("n1")]),
        lambda s: s.upsert_edges([edge("n1", "n2")]),
        lambda s: s.delete_file_rows("plc/a.st"),
        lambda s: s.write_scores({"n1": 1.0}),
        lambda s: s.index_file(parser_result("plc/a.st"), project="P"),
    ],
    ids=["upsert_nodes", "upsert_edges", "delete_file_rows", "write_scores", "index_file"],
)
def test_write_before_open_raises_named_error(
    tmp_path: Path, call: Callable[[GraphStore], object]
) -> None:
    """Q14/F-23: every write/lifecycle method refuses with a named error,
    never a bare `AssertionError`, before `open()` has run.

    `assert` is elided under `python -O` — the packaged build's own
    condition — which would otherwise turn this refusal into an
    `AttributeError` on `None` instead of a caught, named exception.
    """
    s = GraphStore(db_path=tmp_path / "graph.db")
    with pytest.raises(GraphStoreNotOpenError) as excinfo:
        call(s)
    assert not isinstance(excinfo.value, AssertionError)


def test_bulk_upsert_is_atomic(store: GraphStore) -> None:
    """Q14/F-22: a batch failing on its LAST row leaves zero rows written.

    A batch failing on its *first* element proves nothing about atomicity —
    a single statement that fails writes nothing regardless of any
    transaction wrap. The discriminating case is a later row's failure
    after earlier rows in the same `executemany` already succeeded.
    """
    store.upsert_nodes([node("n1"), node("n2")])
    with pytest.raises(GraphIntegrityError):
        store.upsert_edges([edge("n1", "n2"), edge("n1", "missing")])
    with store._reader_connection() as conn:
        assert conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0


def test_delete_file_rows_is_atomic(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q14/F-22: a failure between the two `DELETE`s rolls back the first.

    A thin proxy around the real writer connection raises on the second
    statement (`DELETE FROM ingest_warnings`), proving the first
    (`DELETE FROM nodes`) is rolled back rather than left committed alone —
    exactly the defect class F-22 closes. Patched via `monkeypatch.setattr`
    on the `GraphStore` instance (not on `sqlite3.Connection` itself, whose
    methods are not reliably patchable), which pytest also restores before
    the `store` fixture's own teardown calls `close()` on the real
    connection.
    """
    store.index_file(
        parser_result("plc/z.st", nodes=[node("nz", file="plc/z.st")]), project="P"
    )
    real_conn = store._writer_conn
    assert real_conn is not None

    class _FlakyConn:
        def __init__(self, conn: sqlite3.Connection) -> None:
            self._conn = conn

        def execute(self, sql: str, params: tuple[object, ...] = ()) -> object:
            if sql.startswith("DELETE FROM ingest_warnings"):
                raise sqlite3.OperationalError("injected failure")
            return self._conn.execute(sql, params)

        @property
        def in_transaction(self) -> bool:
            return self._conn.in_transaction

    monkeypatch.setattr(store, "_writer_conn", _FlakyConn(real_conn))
    with pytest.raises(GraphOperationalError):
        store.delete_file_rows("plc/z.st")
    monkeypatch.undo()
    with store._reader_connection() as conn:
        assert (
            conn.execute(
                "SELECT COUNT(*) FROM nodes WHERE file = ?", ("plc/z.st",)
            ).fetchone()[0]
            == 1
        )


# --- Batch 5: W5-C review fixes — F-08, F-10, F-13 --------------------------


def test_delete_file_rows_makes_file_new_again(store: GraphStore) -> None:
    """Q5 amendment/F-08: deleting a file's rows also removes its `files` row.

    `files` has no foreign key to `nodes`, so it never cascades; left
    standing, `changed_files` would keep reading the stale row and never
    report the deleted file as `NEW` again.
    """
    store.index_file(
        parser_result("plc/del.st", nodes=[node("del_n1", file="plc/del.st")]),
        project="P",
    )
    store.delete_file_rows("plc/del.st")
    changes = store.changed_files(
        [
            FileIndexState(
                path="plc/del.st",
                content_hash="a" * 64,
                parser_name="test_parser",
                parser_version="1",
            )
        ]
    )
    assert len(changes) == 1
    assert changes[0].reason is FileChangeReason.NEW


def test_rebuild_wraps_unlink_oserror(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Q14/F-10: an `OSError` unlinking a database file raises the named error.

    Mandatory and platform-independent: `monkeypatch.setattr(Path, "unlink",
    raiser)` fails every unlink attempt regardless of OS, which is what
    makes this the gate test rather than the WAL-handle test below.
    """

    def raiser(self: Path, *args: object, **kwargs: object) -> None:
        raise OSError("injected unlink failure")

    monkeypatch.setattr(Path, "unlink", raiser)
    with pytest.raises(GraphRebuildFailedError):
        store.rebuild()


@pytest.mark.skipif(os.name != "nt", reason="Windows-only: held-handle unlink failure")
def test_rebuild_blocked_by_held_wal_handle(store: GraphStore) -> None:
    """Q14/F-10 (supplement): a live handle on `-wal` blocks `rebuild()` on Windows.

    Additive to `test_rebuild_wraps_unlink_oserror`, never a replacement: on
    Linux, unlinking a file with an open handle succeeds, so this predicate
    is platform-specific while the code path it exercises is not.
    """
    wal_path = store.db_path.with_name(store.db_path.name + "-wal")
    wal_path.touch(exist_ok=True)
    handle = open(wal_path, "rb")
    try:
        with pytest.raises(GraphRebuildFailedError):
            store.rebuild()
    finally:
        handle.close()


def test_subgraph_ignores_nonexistent_seeds(store: GraphStore) -> None:
    """Q9/F-13: nonexistent seed ids are dropped, never consuming `max_nodes`.

    One real seed `A` with two real neighbours `B`, `C`, plus three bogus
    seeds, `max_nodes=2`. Under the old behaviour the bogus seeds would fill
    `visited` to 4 before traversal even starts, so remaining capacity would
    be `<= 0` and only `A` would come back — `len(result.nodes) == 2` is the
    discriminating assertion that the old behaviour cannot satisfy.
    """
    a = node("seed_a", file="plc/seed.st")
    b = node("seed_b", file="plc/seed.st")
    c = node("seed_c", file="plc/seed.st")
    edges = [edge("seed_a", "seed_b"), edge("seed_a", "seed_c")]
    store.index_file(
        parser_result("plc/seed.st", nodes=[a, b, c], edges=edges), project="P"
    )
    request = SubgraphRequest(
        seed_ids=("seed_a", "bogus1", "bogus2", "bogus3"),
        depth=1,
        direction=TraversalDirection.OUTBOUND,
        max_nodes=2,
    )
    result = store.subgraph(request)
    assert len(result.nodes) == 2
    assert result.truncated is True


# --- The ingest-warnings reader -- `P9-G2`, `0075` decision 6 ---------------
#
# `append_warnings` had no counterpart: one INSERT, two DELETEs and no SELECT
# anywhere in this module, so every WARN_* the ingest wrote was read by
# nobody. These tests pin the reader that closes that, and they deliberately
# set up the "project" collision while doing it -- `index_file(..., project=)`
# writes the DIRECTORY name to the `files` row while the node rows carry what
# the parser stamped, and the two are different strings here on purpose.

WALKED_PROJECT = "Walked"
STAMPED_PROJECT = "Stamped_PLC"


def a_warning(file: str, code: str = "WARN_ENCODING_REPLACED") -> ParserWarning:
    """One persistable warning against `file`."""
    return ParserWarning(
        code=code,
        message=f"something was tolerated in {file}",
        file=file,
        stage=DegradationStage.STRUCTURED,
    )


def _ingested(store: GraphStore, *files: str) -> None:
    """Index `files` under the walked-directory name, stamped differently.

    `append_warnings` runs strictly after every `index_file`, because
    `index_file` owns the per-file DELETE and would otherwise erase them --
    the ordering `append_warnings`' own docstring requires.
    """
    for file in files:
        store.index_file(
            parser_result(
                file, nodes=[node(f"n:{file}", file=file, project=STAMPED_PROJECT)]
            ),
            project=WALKED_PROJECT,
        )


def test_warnings_for_project_reads_back_what_the_ingest_wrote(
    store: GraphStore,
) -> None:
    """The tap for `0024` Q3's sink. Before `P9-G2` there was no SELECT over
    `ingest_warnings` anywhere in this module, so this could not be asked."""
    _ingested(store, "plc/a.st", "plc/b.st")
    store.append_warnings([a_warning("plc/a.st"), a_warning("plc/b.st")])

    findings = store.warnings_for_project(WALKED_PROJECT)

    assert [w.file for w in findings.warnings] == ["plc/a.st", "plc/b.st"]
    assert {w.code for w in findings.warnings} == {"WARN_ENCODING_REPLACED"}
    assert findings.warnings[0].stage is DegradationStage.STRUCTURED


def test_warnings_for_project_is_keyed_on_the_walked_name_not_the_stamped_one(
    store: GraphStore,
) -> None:
    """The collision, asserted rather than assumed. `files.project` is the
    directory the ingest walked; `nodes.project` is what the parser stamped.
    This reader answers "what did the ingest find", so it keys on the first --
    and asking it under the second must therefore find nothing."""
    _ingested(store, "plc/a.st")
    store.append_warnings([a_warning("plc/a.st")])

    assert store.warnings_for_project(WALKED_PROJECT).warnings
    assert store.warnings_for_project(STAMPED_PROJECT).warnings == ()


def test_warnings_for_project_reports_the_stamped_names(store: GraphStore) -> None:
    """`0075` decision 6's second limb, handed over from `P9-G`: the caller is
    told the PLC project names the parser stamped, which are the only values
    `GraphQuery.projects` and `GenerateRequest.project` will match."""
    _ingested(store, "plc/a.st", "plc/b.st")

    findings = store.warnings_for_project(WALKED_PROJECT)

    assert findings.stamped_projects == (STAMPED_PROJECT,)


def test_warnings_for_project_reports_stamped_names_with_no_warnings(
    store: GraphStore,
) -> None:
    """A clean ingest still has to answer the second limb. If the stamped
    names were derived from the warning rows they would vanish exactly when
    the project is healthy, which is when a caller is most likely to ask."""
    _ingested(store, "plc/a.st")

    findings = store.warnings_for_project(WALKED_PROJECT)

    assert findings.warnings == ()
    assert findings.stamped_projects == (STAMPED_PROJECT,)


def test_warnings_for_project_is_empty_for_a_project_that_was_never_ingested(
    store: GraphStore,
) -> None:
    """An unknown project is not an error here. This address reports; the
    refusal `P9-G` added is what tells a caller their name is wrong."""
    findings = store.warnings_for_project("NeverIngested")

    assert findings.warnings == ()
    assert findings.stamped_projects == ()


def test_warnings_for_project_returns_duplicates_rather_than_hiding_them(
    store: GraphStore,
) -> None:
    """`append_warnings` is explicitly NOT idempotent and its docstring says
    so. A reader that silently de-duplicated would make a double-append
    invisible, which is the opposite of what a warnings table is for."""
    _ingested(store, "plc/a.st")
    store.append_warnings([a_warning("plc/a.st")])
    store.append_warnings([a_warning("plc/a.st")])

    findings = store.warnings_for_project(WALKED_PROJECT)

    assert len(findings.warnings) == 2, "the reader collapsed a duplicate row"


def test_warnings_for_project_carries_the_span_when_one_was_stored(
    store: GraphStore,
) -> None:
    """The table has four span columns and they are written; a reader that
    dropped them would make the stored span unreachable, which is the same
    write-only defect one level down."""
    _ingested(store, "plc/a.st")
    warning = ParserWarning(
        code="WARN_XML_MALFORMED",
        message="declared encoding disagrees with the bytes",
        file="plc/a.st",
        stage=DegradationStage.REGEX_CHUNK,
        span=Span(start_line=3, start_col=1, end_line=3, end_col=9),
    )
    store.append_warnings([warning])

    findings = store.warnings_for_project(WALKED_PROJECT)

    assert findings.warnings[0].span == Span(
        start_line=3, start_col=1, end_line=3, end_col=9
    )
    assert findings.warnings[0].stage is DegradationStage.REGEX_CHUNK


# --- P16-R2 / DEF-62: the seed cap and the batched IN-lists ----------------
#
# `subgraph` counts its seeds against `max_nodes` (0158 decision 1) and the
# traversal helpers ask their IN-lists in batches of `_IN_LIST_BATCH_SIZE`
# (0158 decision 3). The `seedcap` group pins the first, the `varlimit` group
# the second; neither word appears anywhere else under `backend`, so each -k
# run selects only its own tests.


def _seedcap_corpus(store: GraphStore) -> list[str]:
    """Ten real seeds in one file; edges among the first four by id order.

    Returns the ids in sorted order, which is the order the cap keeps.
    """
    ids = [f"s{i:02d}" for i in range(10)]
    nodes = [node(i, file="plc/seedcap.st") for i in ids]
    edges = [
        edge(ids[0], ids[1]),
        edge(ids[1], ids[2]),
        edge(ids[2], ids[3]),
        edge(ids[9], ids[4]),
    ]
    store.index_file(
        parser_result("plc/seedcap.st", nodes=nodes, edges=edges), project="P"
    )
    return sorted(ids)


def test_subgraph_seedcap_keeps_the_first_max_nodes_seeds_by_id(
    store: GraphStore,
) -> None:
    """DEF-62: ten real seeds with `max_nodes=4` keep `sorted(ids)[:4]`.

    The discriminating assertion is the node-id list against a sorted list:
    an implementation that cut the seed set by set-iteration order would
    return four ids that are not the first four, and one that did not cut at
    all would return ten.
    """
    ids = _seedcap_corpus(store)

    result = store.subgraph(
        SubgraphRequest(
            seed_ids=tuple(ids),
            depth=1,
            direction=TraversalDirection.BOTH,
            max_nodes=4,
        )
    )

    assert sorted(n.id for n in result.nodes) == ids[:4]
    assert result.truncated is True
    assert {(e.src, e.dst) for e in result.edges} == {
        (ids[0], ids[1]),
        (ids[1], ids[2]),
        (ids[2], ids[3]),
    }


def test_subgraph_seedcap_full_seed_set_with_no_neighbour_is_not_truncated(
    store: GraphStore,
) -> None:
    """DEF-62: seeds exactly filling `max_nodes` with nothing beyond them.

    `truncated` keeps its meaning — nothing the traversal would have reached
    was cut — so a cap that set the flag unconditionally would fail here.
    """
    ids = [f"t{i:02d}" for i in range(4)]
    store.index_file(
        parser_result(
            "plc/seedcap_exact.st",
            nodes=[node(i, file="plc/seedcap_exact.st") for i in ids],
            edges=[],
        ),
        project="P",
    )

    result = store.subgraph(
        SubgraphRequest(
            seed_ids=tuple(ids),
            depth=1,
            direction=TraversalDirection.BOTH,
            max_nodes=4,
        )
    )

    assert sorted(n.id for n in result.nodes) == sorted(ids)
    assert result.truncated is False


def test_subgraph_seedcap_full_seed_set_with_a_neighbour_beyond_is_truncated(
    store: GraphStore,
) -> None:
    """DEF-62: a full seed set plus one neighbour there is no capacity for.

    The seeds fit exactly, so the cap does not fire on them; the expansion
    has no capacity left and the neighbour is cut, which is what sets the
    flag. Only the four seeds come back.
    """
    ids = [f"u{i:02d}" for i in range(4)]
    outsider = "u99"
    store.index_file(
        parser_result(
            "plc/seedcap_edge.st",
            nodes=[
                node(i, file="plc/seedcap_edge.st") for i in [*ids, outsider]
            ],
            edges=[edge(ids[3], outsider)],
        ),
        project="P",
    )

    result = store.subgraph(
        SubgraphRequest(
            seed_ids=tuple(ids),
            depth=1,
            direction=TraversalDirection.BOTH,
            max_nodes=4,
        )
    )

    assert sorted(n.id for n in result.nodes) == sorted(ids)
    assert result.truncated is True


def test_subgraph_seedcap_returns_no_edge_leaving_the_kept_set(
    store: GraphStore,
) -> None:
    """DEF-62: with seeds over the cap, no edge may name a dropped node.

    `s09 -> s04` joins two seeds that are both dropped by the cap; an
    implementation that cut `visited` but fetched edges over the whole seed
    set would return that edge and fail here.
    """
    ids = _seedcap_corpus(store)

    result = store.subgraph(
        SubgraphRequest(
            seed_ids=tuple(ids),
            depth=1,
            direction=TraversalDirection.BOTH,
            max_nodes=4,
        )
    )

    returned = {n.id for n in result.nodes}
    assert all(
        e.src in returned and e.dst in returned for e in result.edges
    ), "an edge reached a node outside the capped set"


@contextmanager
def _capped_reader(store: GraphStore) -> Iterator[sqlite3.Connection]:
    """The store's real reader connection, capped at 999 bound variables.

    SQLite's default `SQLITE_LIMIT_VARIABLE_NUMBER` is 32766 on the
    interpreter this suite runs against, so the crash `DEF-62` describes is
    not reachable at the default. `Connection.setlimit` lowers it per
    connection to the pre-3.32 value of 999, which is what makes the
    batching provable here rather than argued.
    """
    with GraphStore._reader_connection(store) as conn:
        conn.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, 999)
        yield conn


@pytest.fixture()
def limited_store(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> GraphStore:
    """`store`, with every reader connection capped at 999 bound variables.

    Only the store INSTANCE's `_reader_connection` is wrapped; no product
    code is touched, and `monkeypatch` puts the real one back.
    """
    monkeypatch.setattr(
        store, "_reader_connection", lambda: _capped_reader(store)
    )
    return store


def _varlimit_corpus(store: GraphStore) -> tuple[list[str], set[tuple[str, str]]]:
    """1200 nodes in one file: a 1199-edge chain plus 300 more.

    1200 is chosen so every unbatched helper is over the 999 limit —
    `_expand_frontier` would bind 1201, `_fetch_nodes_by_id` 1200 and
    `_fetch_edges_among` 2401 — while the pre-existing 500-wide chunking of
    `_existing_seed_ids` was already under it, so no un-batching can hide
    behind chunking that was already there.
    """
    ids = [f"v{i:04d}" for i in range(1200)]
    pairs = {(ids[i], ids[i + 1]) for i in range(1199)}
    rng = random.Random(62)
    while len(pairs) < 1499:
        src, dst = rng.sample(ids, 2)
        pairs.add((src, dst))
    store.index_file(
        parser_result(
            "plc/varlimit.st",
            nodes=[node(i, file="plc/varlimit.st") for i in ids],
            edges=[edge(src, dst) for src, dst in sorted(pairs)],
        ),
        project="P",
    )
    return ids, pairs


def _varlimit_request(ids: list[str]) -> SubgraphRequest:
    """The widest request the cap allows: every edge kind bound, both ways."""
    return SubgraphRequest(
        seed_ids=tuple(ids),
        depth=1,
        direction=TraversalDirection.BOTH,
        edge_kinds=tuple(EdgeKind),
        max_nodes=MAX_SUBGRAPH_NODES,
    )


def test_subgraph_varlimit_fixture_really_lowers_the_limit(
    limited_store: GraphStore,
) -> None:
    """The control pin: without it, green could mean an inert fixture."""
    with limited_store._reader_connection() as conn:
        assert conn.getlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER) == 999


def test_subgraph_varlimit_1200_seeds_answer_under_a_999_variable_limit(
    limited_store: GraphStore,
) -> None:
    """DEF-62: the widest request the cap allows, under the pre-3.32 limit.

    All seven edge kinds are bound, so the edge lookup carries the widest
    statement there is: `2N + 7 + 1` placeholders. Unbatched this raises
    `too many SQL variables`; batched it answers with every node and every
    edge, uncut.
    """
    ids, pairs = _varlimit_corpus(limited_store)

    result = limited_store.subgraph(_varlimit_request(ids))

    assert {n.id for n in result.nodes} == set(ids)
    assert {(e.src, e.dst) for e in result.edges} == pairs
    assert result.truncated is False


def test_subgraph_varlimit_batched_read_equals_the_unbatched_read(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """DEF-62: lowering the limit may change the path, never the answer.

    The same request is run through the default connection and through the
    capped one; the node-id set and the `(src, dst, kind)` set must be
    equal. This is the pin a wrong batch decomposition — a missed pair of
    chunks in the edge lookup — fails while the counts alone still look
    plausible.
    """
    ids, _ = _varlimit_corpus(store)
    request = _varlimit_request(ids)

    unlimited = store.subgraph(request)

    monkeypatch.setattr(
        store, "_reader_connection", lambda: _capped_reader(store)
    )
    capped = store.subgraph(request)

    assert {n.id for n in capped.nodes} == {n.id for n in unlimited.nodes}
    assert {(e.src, e.dst, e.kind) for e in capped.edges} == {
        (e.src, e.dst, e.kind) for e in unlimited.edges
    }


def test_subgraph_varlimit_batch_size_fits_the_widest_statement() -> None:
    """The arithmetic the measured constant has to satisfy (0158 decision 3).

    The edge lookup binds both ends plus every kind plus one confidence, so
    `2N + len(EdgeKind) + 1` must fit a 999-variable build; and a size below
    100 would be below anything the measurement ran.
    """
    assert 2 * _IN_LIST_BATCH_SIZE + len(EdgeKind) + 1 <= 999
    assert _IN_LIST_BATCH_SIZE >= 100
