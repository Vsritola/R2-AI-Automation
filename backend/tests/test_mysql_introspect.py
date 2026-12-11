"""P17-E3 (record 0186): the producer, on the SQL reader's exact shape.

From the recording fake's rows -- two tables, one view, five columns, two
routines -- `introspect` builds one file node keyed `mysql://<name>/<database>`,
one `db_table` per `tables` row, one `db_column` per `columns` row and one
`db_routine` per `routines` row, joined by `declares` edges at
`CONFIDENCE_EXACT`, every span (1, 0, 1, 0), ids through `derive_node_id` with
the connection's name as the project (Q2). `write_introspection` writes the
result through the store's EXISTING `index_file` and adds nothing to the store
(E7, E8). No test here reaches a network.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import pytest

from backend.app.config_store import MysqlConnection
from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    NodeKind,
    Span,
    derive_node_id,
)
from backend.app.graph.schema import graph_db_path
from backend.app.mysql import introspect as introspect_module
from backend.app.mysql.executor import (
    QUERIES,
    READ_ONLY_PREAMBLE,
    MysqlIntrospectionError,
    ReadOnlyExecutor,
)
from backend.app.mysql.introspect import introspect, write_introspection
from backend.app.parsers.base import DegradationStage, ParserResult, content_hash_bytes
from backend.tests.mysql_fake_driver import RecordingDriver

PLANT = MysqlConnection(
    name="PLANT",
    host="db.plant.local",
    port=3306,
    database="mes",
    user="reader",
    credential_name="plant-mysql",
)
FILE_KEY = "mysql://PLANT/mes"
ROWS: dict[str, list[tuple[Any, ...]]] = {
    "schema_exists": [("mes",)],
    "version": [("8.0.36",)],
    "tables": [
        ("orders", "BASE TABLE"),
        ("recipes", "BASE TABLE"),
        ("v_open_orders", "VIEW"),
    ],
    "views": [("v_open_orders",)],
    "columns": [
        ("orders", "id", 1, "int", "NO"),
        ("orders", "status", 2, "varchar(16)", "YES"),
        ("recipes", "id", 1, "int", "NO"),
        ("v_open_orders", "id", 1, "int", "NO"),
        ("v_open_orders", "status", 2, "varchar(16)", "YES"),
    ],
    "routines": [("close_order", "PROCEDURE"), ("order_total", "FUNCTION")],
}
SPAN = Span(start_line=1, start_col=0, end_line=1, end_col=0)


def run(rows: dict[str, list[tuple[Any, ...]]] = ROWS) -> tuple[ParserResult, RecordingDriver]:
    driver = RecordingDriver(rows)
    executor = ReadOnlyExecutor(driver)
    executor.open(_params())
    try:
        return introspect(executor, PLANT), driver
    finally:
        executor.close()


def _params() -> Any:
    from backend.app.mysql.driver import ConnectionParams

    return ConnectionParams(
        name=PLANT.name,
        credential_name=PLANT.credential_name,
        host=PLANT.host,
        port=PLANT.port,
        user=PLANT.user,
        password="unused-by-the-producer",
        database=PLANT.database,
    )


def node_id(kind: NodeKind, qualified_name: str) -> str:
    return derive_node_id(
        kind=kind, domain=Domain.SQL, project="PLANT", file=FILE_KEY, qualified_name=qualified_name
    )


def by_name(result: ParserResult, kind: NodeKind) -> dict[str, Any]:
    return {node.name: node for node in result.nodes if node.kind == kind}


def test_the_six_queries_run_in_order_with_the_schema_bound_beside_the_text() -> None:
    _result, driver = run()

    assert driver.calls == [
        (READ_ONLY_PREAMBLE, ()),
        (QUERIES["schema_exists"], ("mes",)),
        (QUERIES["version"], ()),
        (QUERIES["tables"], ("mes",)),
        (QUERIES["views"], ("mes",)),
        (QUERIES["columns"], ("mes",)),
        (QUERIES["routines"], ("mes",)),
    ]


def test_the_result_is_one_structured_file_on_the_file_key() -> None:
    result, _driver = run()

    assert result.source_file == FILE_KEY
    assert result.stage == DegradationStage.STRUCTURED
    assert result.parser_name == "mysql_introspection"
    assert result.parser_version == "1.0.0"
    assert result.line_map is None
    assert result.warnings == []
    assert sorted(node.kind for node in result.nodes).count(NodeKind.FILE) == 1
    assert len(result.nodes) == 11
    for node in result.nodes:
        assert node.domain == Domain.SQL
        assert node.project == "PLANT"
        assert node.file == FILE_KEY
        assert node.span == SPAN


def test_the_file_node_names_the_database_and_counts_what_it_holds() -> None:
    result, _driver = run()

    (file_node,) = [node for node in result.nodes if node.kind == NodeKind.FILE]
    assert file_node.name == "mes"
    assert file_node.id == node_id(NodeKind.FILE, FILE_KEY)
    assert file_node.attrs == {
        "object": "database",
        "source": "introspection",
        "server_version": "8.0.36",
        "table_count": 2,
        "view_count": 1,
        "routine_count": 2,
    }


def test_tables_and_the_view_carry_the_readers_attrs() -> None:
    tables = by_name(run()[0], NodeKind.DB_TABLE)

    assert set(tables) == {"orders", "recipes", "v_open_orders"}
    assert tables["orders"].id == node_id(NodeKind.DB_TABLE, "mes.orders")
    assert tables["orders"].attrs == {
        "object": "table",
        "schema": "mes",
        "column_count": 2,
        "source": "introspection",
    }
    assert tables["recipes"].attrs["column_count"] == 1
    assert tables["v_open_orders"].attrs == {
        "object": "view",
        "schema": "mes",
        "column_count": 2,
        "source": "introspection",
    }


def test_columns_carry_table_type_nullability_and_position() -> None:
    result, _driver = run()
    columns = [node for node in result.nodes if node.kind == NodeKind.DB_COLUMN]

    assert len(columns) == 5
    status = next(c for c in columns if c.id == node_id(NodeKind.DB_COLUMN, "mes.orders.status"))
    assert status.name == "status"
    assert status.attrs == {
        "table": "mes.orders",
        "data_type": "varchar(16)",
        "nullable": True,
        "position": 2,
        "source": "introspection",
    }
    key = next(c for c in columns if c.id == node_id(NodeKind.DB_COLUMN, "mes.recipes.id"))
    assert key.attrs["nullable"] is False
    assert key.attrs["position"] == 1


def test_routines_are_lower_cased_procedure_or_function() -> None:
    routines = by_name(run()[0], NodeKind.DB_ROUTINE)

    assert routines["close_order"].id == node_id(NodeKind.DB_ROUTINE, "mes.close_order")
    assert routines["close_order"].attrs == {
        "routine_type": "procedure",
        "schema": "mes",
        "source": "introspection",
    }
    assert routines["order_total"].attrs["routine_type"] == "function"


def test_declares_edges_run_file_to_table_table_to_column_and_file_to_routine() -> None:
    result, _driver = run()
    file_id = node_id(NodeKind.FILE, FILE_KEY)
    orders = node_id(NodeKind.DB_TABLE, "mes.orders")

    pairs = {(edge.src, edge.dst) for edge in result.edges}
    assert len(result.edges) == 10
    assert (file_id, orders) in pairs
    assert (orders, node_id(NodeKind.DB_COLUMN, "mes.orders.status")) in pairs
    assert (file_id, node_id(NodeKind.DB_ROUTINE, "mes.order_total")) in pairs
    assert (file_id, node_id(NodeKind.DB_COLUMN, "mes.orders.status")) not in pairs
    for edge in result.edges:
        assert edge.kind == EdgeKind.DECLARES
        assert edge.confidence == CONFIDENCE_EXACT
        assert [(ref.file, ref.span) for ref in edge.evidence] == [(FILE_KEY, SPAN)]


def test_the_content_hash_is_over_the_canonical_json_of_the_six_queries_rows() -> None:
    result, _driver = run()
    canonical = json.dumps(
        {query_id: [list(row) for row in rows] for query_id, rows in ROWS.items()},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    assert result.content_hash == content_hash_bytes(canonical)


def test_two_runs_over_the_same_rows_give_identical_ids_and_hash() -> None:
    first, _ = run()
    second, _ = run()

    assert [n.id for n in first.nodes] == [n.id for n in second.nodes]
    assert [(e.src, e.dst) for e in first.edges] == [(e.src, e.dst) for e in second.edges]
    assert first.content_hash == second.content_hash


def test_fewer_rows_drop_the_missing_table_and_its_columns() -> None:
    fewer = dict(ROWS)
    fewer["tables"] = [row for row in ROWS["tables"] if row[0] != "recipes"]
    fewer["columns"] = [row for row in ROWS["columns"] if row[0] != "recipes"]

    result, _driver = run(fewer)

    ids = {node.id for node in result.nodes}
    assert node_id(NodeKind.DB_TABLE, "mes.recipes") not in ids
    assert node_id(NodeKind.DB_COLUMN, "mes.recipes.id") not in ids
    assert len(result.nodes) == 9
    assert result.content_hash != run()[0].content_hash


def test_a_column_whose_table_is_not_listed_is_dropped_with_one_warning() -> None:
    orphaned = dict(ROWS)
    orphaned["columns"] = [*ROWS["columns"], ("gone_table", "id", 1, "int", "NO")]

    result, _driver = run(orphaned)

    assert len(result.nodes) == 11
    (warning,) = result.warnings
    assert warning.code == "WARN_MYSQL_ORPHAN_COLUMN"
    assert warning.file == FILE_KEY
    assert "gone_table" in warning.message
    assert "id" in warning.message


def test_a_table_name_differing_only_in_case_keeps_the_first() -> None:
    folded = dict(ROWS)
    folded["tables"] = [*ROWS["tables"], ("ORDERS", "BASE TABLE")]
    folded["columns"] = [*ROWS["columns"], ("ORDERS", "extra", 1, "int", "NO")]

    result, _driver = run(folded)

    tables = [node for node in result.nodes if node.kind == NodeKind.DB_TABLE]
    assert [node.name for node in tables] == ["orders", "recipes", "v_open_orders"]
    assert len(result.nodes) == 11
    assert result.warnings == []


def test_a_missing_schema_is_an_error_not_an_empty_result() -> None:
    missing = dict(ROWS)
    missing["schema_exists"] = []

    with pytest.raises(MysqlIntrospectionError) as caught:
        run(missing)

    assert caught.value.stage == "query:schema_exists"
    assert caught.value.name == "PLANT"


def test_an_empty_version_answer_is_an_error_at_its_own_stage() -> None:
    empty = dict(ROWS)
    empty["version"] = []

    with pytest.raises(MysqlIntrospectionError) as caught:
        run(empty)

    assert caught.value.stage == "query:version"
    assert caught.value.name == "PLANT"


def test_a_bytes_row_value_is_decoded_utf8_with_replacement() -> None:
    as_bytes = dict(ROWS)
    as_bytes["tables"] = [(b"orders", b"BASE TABLE")]
    as_bytes["views"] = []
    as_bytes["columns"] = [(b"orders", b"status", 2, b"varchar(16)\xff", b"YES")]
    as_bytes["routines"] = []

    result, _ = run(as_bytes)

    assert set(by_name(result, NodeKind.DB_TABLE)) == {"orders"}
    column = by_name(result, NodeKind.DB_COLUMN)["status"]
    assert column.attrs["table"] == "mes.orders"
    assert column.attrs["data_type"] == "varchar(16)\ufffd"
    assert column.attrs["nullable"] is True


def _read_back(path: Path) -> list[tuple[str, str, str]]:
    connection = sqlite3.connect(path)
    try:
        return sorted(
            connection.execute(
                "SELECT id, kind, project FROM nodes WHERE file = ?", (FILE_KEY,)
            ).fetchall()
        )
    finally:
        connection.close()


def test_the_store_round_trip_reads_back_by_file_key_and_a_second_write_replaces_whole(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    result, _driver = run()

    assert write_introspection(result, "PLANT") == 11
    stored = _read_back(graph_db_path())
    assert len(stored) == 11
    assert {project for _id, _kind, project in stored} == {"PLANT"}
    assert sorted(node.id for node in result.nodes) == [row[0] for row in stored]

    fewer = dict(ROWS)
    fewer["tables"] = [row for row in ROWS["tables"] if row[0] != "recipes"]
    fewer["columns"] = [row for row in ROWS["columns"] if row[0] != "recipes"]
    assert write_introspection(run(fewer)[0], "PLANT") == 9
    again = _read_back(graph_db_path())
    assert len(again) == 9
    assert node_id(NodeKind.DB_TABLE, "mes.recipes") not in {row[0] for row in again}


class RecordingStore:
    """Stands in for `GraphStore`: records the sequence, can fail at index_file."""

    log: list[str] = []
    fail = False

    def __init__(self) -> None:
        RecordingStore.log.append("init")

    def open(self) -> None:
        RecordingStore.log.append("open")

    def apply_schema(self) -> None:
        RecordingStore.log.append("apply_schema")

    def index_file(self, result: ParserResult, project: str) -> None:
        RecordingStore.log.append(f"index_file:{result.source_file}:{project}")
        if RecordingStore.fail:
            raise RuntimeError("index_file failed")

    def close(self) -> None:
        RecordingStore.log.append("close")


@pytest.mark.parametrize("fail", [False, True])
def test_the_store_sequence_is_runtimes_with_close_in_finally(
    monkeypatch: pytest.MonkeyPatch, fail: bool
) -> None:
    monkeypatch.setattr(introspect_module, "GraphStore", RecordingStore)
    RecordingStore.log = []
    RecordingStore.fail = fail
    result, _driver = run()

    if fail:
        with pytest.raises(RuntimeError):
            write_introspection(result, "PLANT")
    else:
        write_introspection(result, "PLANT")

    assert RecordingStore.log == [
        "init",
        "open",
        "apply_schema",
        f"index_file:{FILE_KEY}:PLANT",
        "close",
    ]
