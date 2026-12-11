"""The SQL reader reads what the pinned grammar parses, finds routines by regex, and never raises.

Record `0184` (`P17-E`). The committed files are the five under `testdata/sql`,
hand-written; the lossy decode, the internal-error arm, the case-folding pair,
the LF copy and a function the grammar does parse are built under `tmp_path`.

The grammar's coverage these tests lean on was measured at `P17-E`'s authoring
and re-run at its execution: `tree-sitter-sql` 0.3.11 parses the MySQL
`CREATE TABLE` forms in `schema.sql` with no `ERROR` region and has no
procedure rule, so `CREATE PROCEDURE`, `CREATE TRIGGER` and `DELIMITER`
blocks arrive as `ERROR` regions and the reader reports such a file at
`regex_chunk`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.graph.models import (
    Domain,
    EdgeKind,
    GraphNode,
    NodeKind,
    derive_node_id,
)
from backend.app.parsers import sql_parser
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.degradation import WARN_FALLBACK_REGEX
from backend.app.parsers.sql_parser import (
    WARN_SQL_INTERNAL_ERROR,
    WARN_SQL_LOSSY_DECODE,
    WARN_SQL_NOT_SQL,
    WARN_SQL_ROUTINE_BY_REGEX,
    SqlParser,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path("testdata/sql")
SCHEMA = FIXTURES / "schema.sql"
ROUTINES = FIXTURES / "routines.sql"
DUMP = FIXTURES / "dump_header.sql"

#: The tables and the view in `schema.sql`, in file order: name, schema,
#: object, first and last line of the statement.
SCHEMA_TABLES = [
    ("line", None, "table", 4, 10),
    ("batch", None, "table", 12, 18),
    ("alarm_log", "plant", "table", 20, 25),
    ("active_batches", None, "view", 27, 27),
]

#: The columns in `schema.sql`, in file order: table, column, data type,
#: nullable, position.
SCHEMA_COLUMNS = [
    ("line", "id", "INT UNSIGNED", False, 1),
    ("line", "name", "VARCHAR(64)", False, 2),
    ("line", "area", "VARCHAR(32)", None, 3),
    ("batch", "batch_id", "BIGINT", False, 1),
    ("batch", "line_id", "INT UNSIGNED", False, 2),
    ("batch", "started_at", "DATETIME", None, 3),
    ("batch", "quantity", "DECIMAL(10,2)", None, 4),
    ("plant.alarm_log", "id", "INT", False, 1),
    ("plant.alarm_log", "code", "INT", None, 2),
    ("plant.alarm_log", "message", "TEXT", None, 3),
]


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def codes(result: ParserResult) -> list[str]:
    return [warning.code for warning in result.warnings]


def of_kind(result: ParserResult, kind: NodeKind) -> list[GraphNode]:
    return [node for node in result.nodes if node.kind is kind]


def by_id(result: ParserResult) -> dict[str, GraphNode]:
    return {node.id: node for node in result.nodes}


def declared(result: ParserResult, src: GraphNode) -> list[str]:
    """The names `src` declares, in edge order."""
    nodes = by_id(result)
    return [
        nodes[edge.dst].name
        for edge in result.edges
        if edge.src == src.id and edge.kind is EdgeKind.DECLARES
    ]


# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------


def test_the_reader_is_a_parser_and_can_parse_reads_nothing(tmp_path: Path) -> None:
    reader = SqlParser()
    assert isinstance(reader, Parser)
    assert reader.name == "sql"
    assert reader.version == "1.0.0"
    assert reader.suffixes == (".sql",)
    missing = tmp_path / "never_written.SQL"
    assert reader.can_parse(missing)
    assert not missing.exists()
    assert not reader.can_parse(tmp_path / "schema.ddl")
    assert not reader.can_parse(tmp_path / "script.vbi")


# --------------------------------------------------------------------------
# Tables, columns and views: from the grammar's tree
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_the_schema_yields_its_tables_its_view_and_one_column_per_column() -> None:
    result = SqlParser().parse(SCHEMA)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    assert result.parser_name == "sql"
    assert result.parser_version == "1.0.0"
    assert result.source_file == "testdata/sql/schema.sql"

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.name == "schema.sql"
    assert file_node.attrs == {"statement_count": 4, "error_region_count": 0}

    tables = of_kind(result, NodeKind.DB_TABLE)
    assert [
        (t.name, t.attrs["schema"], t.attrs["object"], t.span.start_line, t.span.end_line)
        for t in tables
    ] == SCHEMA_TABLES
    assert {node.domain for node in result.nodes} == {Domain.SQL}
    assert {node.project for node in result.nodes} == {"sql"}
    assert {node.file for node in result.nodes} == {"testdata/sql/schema.sql"}

    line, batch, alarm_log, view = tables
    assert line.attrs == {
        "object": "table",
        "schema": None,
        "column_count": 3,
        "if_not_exists": False,
    }
    assert batch.attrs["if_not_exists"] is True
    assert batch.attrs["column_count"] == 4
    assert alarm_log.attrs["column_count"] == 3
    assert view.attrs == {"object": "view", "schema": None}

    columns = of_kind(result, NodeKind.DB_COLUMN)
    assert [
        (
            c.attrs["table"],
            c.name,
            c.attrs["data_type"],
            c.attrs["nullable"],
            c.attrs["position"],
        )
        for c in columns
    ] == SCHEMA_COLUMNS
    assert of_kind(result, NodeKind.DB_ROUTINE) == []

    assert declared(result, file_node) == [
        "line",
        "batch",
        "alarm_log",
        "active_batches",
    ]
    assert declared(result, line) == ["id", "name", "area"]
    assert declared(result, batch) == ["batch_id", "line_id", "started_at", "quantity"]
    assert declared(result, alarm_log) == ["id", "code", "message"]
    assert declared(result, view) == []
    assert len(result.edges) == 4 + len(SCHEMA_COLUMNS)
    assert {edge.kind for edge in result.edges} == {EdgeKind.DECLARES}


@pytest.mark.usefixtures("at_repo_root")
def test_every_name_is_unquoted() -> None:
    """A surrounding pair of backticks or double quotes is stripped from every
    name, and nothing else in the name changes."""
    for fixture in (SCHEMA, ROUTINES, DUMP):
        result = SqlParser().parse(fixture)
        for node in result.nodes:
            assert "`" not in node.name, (fixture, node.name)
            assert '"' not in node.name, (fixture, node.name)


def test_double_quoted_names_are_unquoted_too(tmp_path: Path) -> None:
    path = tmp_path / "quoted.sql"
    path.write_bytes(b'CREATE TABLE "Quoted Name" ("Col A" INT);\n')
    result = SqlParser().parse(path)
    assert [n.name for n in of_kind(result, NodeKind.DB_TABLE)] == ["Quoted Name"]
    assert [n.name for n in of_kind(result, NodeKind.DB_COLUMN)] == ["Col A"]


@pytest.mark.usefixtures("at_repo_root")
def test_a_schema_qualified_table_carries_its_schema_and_a_qualified_id() -> None:
    result = SqlParser().parse(SCHEMA)
    (alarm_log,) = [n for n in of_kind(result, NodeKind.DB_TABLE) if n.name == "alarm_log"]
    assert alarm_log.attrs["schema"] == "plant"
    assert alarm_log.id == derive_node_id(
        kind=NodeKind.DB_TABLE,
        domain=Domain.SQL,
        project="sql",
        file="testdata/sql/schema.sql",
        qualified_name="plant.alarm_log",
    )
    column_ids = {
        n.id for n in of_kind(result, NodeKind.DB_COLUMN) if n.attrs["table"] == "plant.alarm_log"
    }
    assert (
        derive_node_id(
            kind=NodeKind.DB_COLUMN,
            domain=Domain.SQL,
            project="sql",
            file="testdata/sql/schema.sql",
            qualified_name="plant.alarm_log.code",
        )
        in column_ids
    )


@pytest.mark.usefixtures("at_repo_root")
def test_spans_are_the_statements_lines_in_crlf_and_lf_files_alike(
    tmp_path: Path,
) -> None:
    crlf = SCHEMA.read_bytes()
    assert crlf.count(b"\r\n") == crlf.count(b"\n") > 0
    lf_path = tmp_path / "schema_lf.sql"
    lf_path.write_bytes(crlf.replace(b"\r\n", b"\n"))
    assert b"\r" not in lf_path.read_bytes()

    def spans(result: ParserResult) -> list[tuple[str, int, int, int, int]]:
        return [
            (n.name, n.span.start_line, n.span.start_col, n.span.end_line, n.span.end_col)
            for n in result.nodes
            if n.kind is not NodeKind.FILE
        ]

    from_crlf = spans(SqlParser().parse(SCHEMA))
    from_lf = spans(SqlParser().parse(lf_path))
    assert from_crlf == from_lf
    assert from_crlf[0] == ("line", 4, 0, 10, 39)
    assert ("id", 5, 2, 5, 43) in from_crlf
    assert ("active_batches", 27, 0, 27, 94) in from_crlf


@pytest.mark.usefixtures("at_repo_root")
def test_two_parses_of_one_file_are_byte_identical() -> None:
    for fixture in (SCHEMA, ROUTINES, DUMP):
        first = SqlParser().parse(fixture).model_dump_json()
        second = SqlParser().parse(fixture).model_dump_json()
        assert first == second


def test_two_tables_differing_only_in_case_are_one_node(tmp_path: Path) -> None:
    """`sql` folds case in a node id (`CASE_FOLDING_DOMAINS` in
    `graph/models.py` -- that module's decision, not this reader's), so the
    two statements name one table. The first is kept, columns and all."""
    path = tmp_path / "case.sql"
    path.write_bytes(b"CREATE TABLE Pump (a INT);\nCREATE TABLE PUMP (b INT);\n")
    result = SqlParser().parse(path)
    (table,) = of_kind(result, NodeKind.DB_TABLE)
    assert table.name == "Pump"
    assert [c.name for c in of_kind(result, NodeKind.DB_COLUMN)] == ["a"]
    assert len({n.id for n in result.nodes}) == len(result.nodes)
    assert result.stage is DegradationStage.STRUCTURED


def test_a_function_the_grammar_parses_is_a_grammar_routine(tmp_path: Path) -> None:
    """MySQL's `DETERMINISTIC` is an `ERROR` child inside a `create_function`
    the grammar still forms: the routine comes from the tree, and the region
    still lowers the file to `regex_chunk`."""
    path = tmp_path / "function.sql"
    path.write_bytes(
        b"CREATE FUNCTION f_x(a INT) RETURNS INT DETERMINISTIC RETURN a + 1;\n"
    )
    result = SqlParser().parse(path)
    (routine,) = of_kind(result, NodeKind.DB_ROUTINE)
    assert routine.name == "f_x"
    assert routine.attrs == {"routine_type": "function", "source": "grammar"}
    assert codes(result) == [WARN_FALLBACK_REGEX]
    assert result.stage is DegradationStage.REGEX_CHUNK


# --------------------------------------------------------------------------
# The ladder: ERROR regions, routines by regex
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_routines_come_by_regex_from_the_error_regions() -> None:
    result = SqlParser().parse(ROUTINES)

    assert result.stage is DegradationStage.REGEX_CHUNK
    routines = of_kind(result, NodeKind.DB_ROUTINE)
    assert [
        (r.name, r.attrs["routine_type"], r.attrs["source"], r.span.start_line)
        for r in routines
    ] == [
        ("sp_start_batch", "procedure", "regex", 5),
        ("sp_close_batch", "procedure", "regex", 10),
        ("f_line_name", "function", "regex", 15),
        ("tr_batch_insert", "trigger", "regex", 21),
    ]
    assert of_kind(result, NodeKind.DB_TABLE) == []
    assert codes(result).count(WARN_SQL_ROUTINE_BY_REGEX) == 4
    assert codes(result).count(WARN_FALLBACK_REGEX) >= 1
    by_regex = [w for w in result.warnings if w.code == WARN_SQL_ROUTINE_BY_REGEX]
    assert [w.span.start_line for w in by_regex if w.span is not None] == [5, 10, 15, 21]
    assert all(w.stage is DegradationStage.REGEX_CHUNK for w in result.warnings)

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert declared(result, file_node) == [r.name for r in routines]
    assert file_node.attrs["error_region_count"] == codes(result).count(WARN_FALLBACK_REGEX)


def test_a_routine_created_twice_is_one_node_and_two_notes(tmp_path: Path) -> None:
    path = tmp_path / "twice.sql"
    path.write_bytes(
        b"DELIMITER //\n"
        b"CREATE PROCEDURE sp_a() BEGIN SELECT 1; END //\n"
        b"DROP PROCEDURE sp_a //\n"
        b"CREATE PROCEDURE `sp_a`() BEGIN SELECT 2; END //\n"
        b"DELIMITER ;\n"
    )
    result = SqlParser().parse(path)
    (routine,) = of_kind(result, NodeKind.DB_ROUTINE)
    assert routine.name == "sp_a"
    assert routine.span.start_line == 2
    assert codes(result).count(WARN_SQL_ROUTINE_BY_REGEX) == 2


def test_a_schema_qualified_routine_found_by_regex_keeps_its_schema(
    tmp_path: Path,
) -> None:
    path = tmp_path / "qualified.sql"
    path.write_bytes(
        b"DELIMITER //\n"
        b"CREATE PROCEDURE `plant`.`sp.dotted`() BEGIN SELECT 1; END //\n"
        b"DELIMITER ;\n"
    )
    result = SqlParser().parse(path)
    (routine,) = of_kind(result, NodeKind.DB_ROUTINE)
    assert routine.name == "sp.dotted"
    assert routine.id == derive_node_id(
        kind=NodeKind.DB_ROUTINE,
        domain=Domain.SQL,
        project=tmp_path.name,
        file=path.as_posix(),
        qualified_name="plant.sp.dotted",
    )
    assert routine.attrs == {"routine_type": "procedure", "source": "regex"}


@pytest.mark.usefixtures("at_repo_root")
def test_the_dump_header_is_read_at_regex_chunk_beside_its_error_regions() -> None:
    result = SqlParser().parse(DUMP)

    assert result.stage is DegradationStage.REGEX_CHUNK
    (table,) = of_kind(result, NodeKind.DB_TABLE)
    assert table.name == "tank"
    assert (table.span.start_line, table.span.end_line) == (14, 19)
    assert [c.name for c in of_kind(result, NodeKind.DB_COLUMN)] == [
        "id",
        "level_pct",
        "updated_at",
    ]
    assert declared(result, table) == ["id", "level_pct", "updated_at"]
    assert of_kind(result, NodeKind.DB_ROUTINE) == []
    fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
    assert [w.span.start_line for w in fallbacks if w.span is not None] == [6, 25, 28]
    assert codes(result) == [WARN_FALLBACK_REGEX] * 3
    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs == {"statement_count": 4, "error_region_count": 3}


# --------------------------------------------------------------------------
# Not SQL, lossy decode, the internal-error arm, and never raising
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
@pytest.mark.parametrize("name", ["not_sql.sql", "empty.sql"])
def test_not_sql_and_empty_yield_no_node_and_one_note(name: str) -> None:
    result = SqlParser().parse(FIXTURES / name)
    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_SQL_NOT_SQL]
    (warning,) = result.warnings
    assert warning.span is None
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.parser_name == "sql"
    assert result.parser_version == "1.0.0"


def test_a_file_of_comments_alone_is_not_sql(tmp_path: Path) -> None:
    path = tmp_path / "comments.sql"
    path.write_bytes(b"-- only a comment\n/* and a block comment */\n")
    result = SqlParser().parse(path)
    assert result.nodes == []
    assert codes(result) == [WARN_SQL_NOT_SQL]
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_a_lossy_decode_notes_and_the_nodes_are_still_read(tmp_path: Path) -> None:
    path = tmp_path / "latin1.sql"
    path.write_bytes(b"CREATE TABLE t (id INT COMMENT 'caf\xe9');\n")
    result = SqlParser().parse(path)
    assert codes(result) == [WARN_SQL_LOSSY_DECODE]
    (warning,) = result.warnings
    assert warning.span is None
    assert result.stage is DegradationStage.STRUCTURED
    assert [n.name for n in of_kind(result, NodeKind.DB_TABLE)] == ["t"]
    assert [n.name for n in of_kind(result, NodeKind.DB_COLUMN)] == ["id"]


def test_a_utf8_bom_is_allowed_without_a_note(tmp_path: Path) -> None:
    path = tmp_path / "bom.sql"
    path.write_bytes(b"\xef\xbb\xbfCREATE TABLE t (id INT);\n")
    result = SqlParser().parse(path)
    assert result.warnings == []
    assert [n.name for n in of_kind(result, NodeKind.DB_TABLE)] == ["t"]


@pytest.mark.usefixtures("at_repo_root")
def test_a_walker_that_raises_takes_the_internal_error_arm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("walker exploded\non two lines")

    monkeypatch.setattr(sql_parser, "_walk", boom)
    result = SqlParser().parse(SCHEMA)

    (file_node,) = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.domain is Domain.SQL
    assert result.edges == []
    assert codes(result) == [WARN_SQL_INTERNAL_ERROR]
    (warning,) = result.warnings
    assert "RuntimeError" in warning.message
    assert "\n" not in warning.message
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.content_hash == SqlParser().parse(SCHEMA).content_hash


def test_every_byte_value_never_raises(tmp_path: Path) -> None:
    path = tmp_path / "bytes.sql"
    for payload in (bytes(range(1, 256)) * 4, bytes(range(256)), b"CREATE" * 50):
        path.write_bytes(payload)
        result = SqlParser().parse(path)
        assert result.content_hash


def test_points_past_the_cached_integers_are_read_safely(tmp_path: Path) -> None:
    """A line and a column past 256, read many times over. The pinned binding's
    `Point.row` and `Point.column` getters return a reference they do not own
    (record `0184`); read through them, this test ended the process with an
    access violation. The reader indexes the point instead."""
    path = tmp_path / "far.sql"
    path.write_bytes(b"\n" * 300 + b" " * 300 + b"CREATE TABLE far (id INT);\n" + b"CREATE" * 60)
    for _repeat in range(25):
        result = SqlParser().parse(path)
        (table,) = of_kind(result, NodeKind.DB_TABLE)
        assert (table.span.start_line, table.span.start_col) == (301, 300)
        fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
        assert [(w.span.start_line, w.span.end_col) for w in fallbacks if w.span] == [
            (302, 360)
        ]


def test_an_unreadable_path_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        SqlParser().parse(tmp_path / "missing.sql")
