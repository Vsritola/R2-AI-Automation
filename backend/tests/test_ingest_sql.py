"""SQL files through ingest, with the shipped reader table.

Record `0184` (`P17-E`). The five hand-written files under `testdata/sql` are
ingested two ways: `testdata/sql` itself as a project holding only `.sql`
files, the way `test_ingest_quickscript.py` ingests `testdata/quickscripts`;
and byte copies of the five beside one TwinCAT container in a tree under
`tmp_path`, with the projects root configured the way that module configures
it. Every file's stage in the `files` table is compared with the stage the
reader reports for the same path, so a stage the store rewrote would fail here.

Nothing installed can bring a `.sql` file into the workspace yet (`P17-P`), so
this is the proof that the reader works on the path ingest takes, not a proof
of the installed product.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    WARN_PARSER_RAISED,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.sql_parser import SqlParser

REPO_ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = REPO_ROOT / "testdata" / "sql"
SQL_FILES = (
    "dump_header.sql",
    "empty.sql",
    "not_sql.sql",
    "routines.sql",
    "schema.sql",
)
CONTAINER = REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU"


def fresh_store(path: Path) -> GraphStore:
    graph = GraphStore(db_path=path)
    graph.open()
    graph.apply_schema()
    graph.close()
    return graph


def files_rows(graph: GraphStore) -> list[tuple[str, str, str, str, str]]:
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return conn.execute(
            "SELECT path, project, parser_name, parser_version, stage FROM files "
            "ORDER BY path"
        ).fetchall()


def sql_nodes(graph: GraphStore) -> list[tuple[str, str, str, str]]:
    """Every node a file read by the `sql` reader holds: kind, domain, name,
    and the file's path."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return conn.execute(
            "SELECT n.kind, n.domain, n.name, f.path FROM nodes AS n "
            "JOIN files AS f ON f.path = n.file WHERE f.parser_name = ? "
            "ORDER BY f.path, n.kind, n.name",
            ("sql",),
        ).fetchall()


def reader_stages(project: Path, paths: list[str]) -> dict[str, str]:
    reader = SqlParser(project)
    return {path: reader.parse(Path(path)).stage.value for path in paths}


@pytest.mark.anyio
async def test_a_project_holding_only_sql_files_ingests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("sql")
    graph = fresh_store(tmp_path / "sql.db")

    summary = await ingest_project(graph, project)

    assert (summary.files_collected, summary.files_indexed) == (5, 5)
    assert summary.project == "sql"
    rows = files_rows(graph)
    paths = [f"testdata/sql/{name}" for name in SQL_FILES]
    assert [row[:4] for row in rows] == [
        (path, "sql", "sql", "1.0.0") for path in paths
    ]
    stages = {path: stage for path, _p, _n, _v, stage in rows}
    assert stages == reader_stages(project, paths)
    assert stages == {
        "testdata/sql/dump_header.sql": "regex_chunk",
        "testdata/sql/empty.sql": "chunk_index",
        "testdata/sql/not_sql.sql": "chunk_index",
        "testdata/sql/routines.sql": "regex_chunk",
        "testdata/sql/schema.sql": "structured",
    }

    nodes = sql_nodes(graph)
    assert {domain for _k, domain, _n, _f in nodes} == {"sql"}
    kinds = [kind for kind, _d, _n, _f in nodes]
    assert kinds.count("file") == 3
    assert kinds.count("db_table") == 5
    assert kinds.count("db_column") == 13
    assert kinds.count("db_routine") == 4

    findings = graph.warnings_for_project("sql")
    assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []


@pytest.mark.anyio
async def test_the_five_files_ingest_beside_a_container_without_a_raised_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    plant = tmp_path / "projects" / "plant"
    (plant / "db").mkdir(parents=True)
    for name in SQL_FILES:
        (plant / "db" / name).write_bytes((SQL_DIR / name).read_bytes())
    (plant / "FB_Pump.TcPOU").write_bytes(CONTAINER.read_bytes())
    project = resolve_project_dir("plant")
    graph = fresh_store(tmp_path / "plant.db")

    for _ingest in range(2):
        summary = await ingest_project(graph, project)
        assert (summary.files_collected, summary.files_indexed) == (6, 6)

        rows = files_rows(graph)
        by_reader = {path: name for path, _p, name, _v, _s in rows}
        assert by_reader == {
            "projects/plant/FB_Pump.TcPOU": "st",
            **{f"projects/plant/db/{name}": "sql" for name in SQL_FILES},
        }
        sql_paths = [f"projects/plant/db/{name}" for name in SQL_FILES]
        stages = {path: stage for path, _p, _n, _v, stage in rows if path in sql_paths}
        assert stages == reader_stages(project, sql_paths)
        assert {project_name for _path, project_name, _n, _v, _s in rows} == {"plant"}

        nodes = sql_nodes(graph)
        assert {domain for _k, domain, _n, _f in nodes} == {"sql"}
        assert ("db_table", "sql", "tank", "projects/plant/db/dump_header.sql") in nodes
        assert (
            "db_routine",
            "sql",
            "tr_batch_insert",
            "projects/plant/db/routines.sql",
        ) in nodes

        findings = graph.warnings_for_project("plant")
        assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []
