"""C++ files through ingest, with the shipped reader table.

Record `0188` (`P17-F`). The five hand-written files under `testdata/cpp` are
ingested two ways: `testdata/cpp` itself as a project holding only C++ files,
the way `test_ingest_sql.py` ingests `testdata/sql`; and byte copies of the
five beside one TwinCAT container in a tree under `tmp_path`, with the
projects root configured the way that module configures it. Every file's
stage in the `files` table is compared with the stage the reader reports for
the same path, so a stage the store rewrote would fail here.

Nothing installed can bring a C++ file into the workspace yet (`P17-P`), so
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
from backend.app.parsers.cpp_parser import CppParser

REPO_ROOT = Path(__file__).resolve().parents[2]
CPP_DIR = REPO_ROOT / "testdata" / "cpp"
#: The five fixtures, in the order the `files` table sorts their paths.
CPP_FILES = (
    "empty.h",
    "macros.cpp",
    "not_cpp.cpp",
    "plant.cpp",
    "plant.h",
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


def cpp_nodes(graph: GraphStore) -> list[tuple[str, str, str, str]]:
    """Every node a file read by the `cpp` reader holds: kind, domain, name,
    and the file's path."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return conn.execute(
            "SELECT n.kind, n.domain, n.name, f.path FROM nodes AS n "
            "JOIN files AS f ON f.path = n.file WHERE f.parser_name = ? "
            "ORDER BY f.path, n.kind, n.name",
            ("cpp",),
        ).fetchall()


def edge_kinds(graph: GraphStore) -> set[str]:
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {row[0] for row in conn.execute("SELECT DISTINCT kind FROM edges")}


def reader_stages(project: Path, paths: list[str]) -> dict[str, str]:
    reader = CppParser(project)
    return {path: reader.parse(Path(path)).stage.value for path in paths}


@pytest.mark.anyio
async def test_a_project_holding_only_cpp_files_ingests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("cpp")
    graph = fresh_store(tmp_path / "cpp.db")

    summary = await ingest_project(graph, project)

    assert (summary.files_collected, summary.files_indexed) == (5, 5)
    assert summary.project == "cpp"
    rows = files_rows(graph)
    paths = [f"testdata/cpp/{name}" for name in CPP_FILES]
    assert [row[:4] for row in rows] == [
        (path, "cpp", "cpp", "1.0.0") for path in paths
    ]
    stages = {path: stage for path, _p, _n, _v, stage in rows}
    assert stages == reader_stages(project, paths)
    assert stages == {
        "testdata/cpp/empty.h": "chunk_index",
        "testdata/cpp/macros.cpp": "regex_chunk",
        "testdata/cpp/not_cpp.cpp": "chunk_index",
        "testdata/cpp/plant.cpp": "structured",
        "testdata/cpp/plant.h": "structured",
    }

    nodes = cpp_nodes(graph)
    assert {domain for _k, domain, _n, _f in nodes} == {"app"}
    kinds = [kind for kind, _d, _n, _f in nodes]
    assert kinds.count("file") == 3
    assert kinds.count("class") == 4
    assert kinds.count("method") == 9
    assert kinds.count("function") == 7
    assert set(kinds) == {"file", "class", "method", "function"}
    assert edge_kinds(graph) == {"declares"}

    findings = graph.warnings_for_project("cpp")
    assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []


@pytest.mark.anyio
async def test_the_five_files_ingest_beside_a_container_without_a_raised_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    plant = tmp_path / "projects" / "plant"
    (plant / "src").mkdir(parents=True)
    for name in CPP_FILES:
        (plant / "src" / name).write_bytes((CPP_DIR / name).read_bytes())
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
            **{f"projects/plant/src/{name}": "cpp" for name in CPP_FILES},
        }
        cpp_paths = [f"projects/plant/src/{name}" for name in CPP_FILES]
        stages = {path: stage for path, _p, _n, _v, stage in rows if path in cpp_paths}
        assert stages == reader_stages(project, cpp_paths)
        assert {project_name for _path, project_name, _n, _v, _s in rows} == {"plant"}

        nodes = cpp_nodes(graph)
        assert {domain for _k, domain, _n, _f in nodes} == {"app"}
        assert ("class", "app", "Belt", "projects/plant/src/macros.cpp") in nodes
        assert ("method", "app", "put", "projects/plant/src/plant.cpp") in nodes
        assert ("method", "app", "id", "projects/plant/src/plant.h") in nodes
        assert ("function", "app", "c_entry", "projects/plant/src/plant.cpp") in nodes

        findings = graph.warnings_for_project("plant")
        assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []
