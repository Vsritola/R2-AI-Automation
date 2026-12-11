"""C# files through ingest, with the shipped reader table.

Record `0190` (`P17-G`). The six hand-written files under `testdata/csharp` are
ingested two ways: `testdata/csharp` itself as a project holding only C# files,
the way `test_ingest_cpp.py` ingests `testdata/cpp`; and byte copies of the six
beside one TwinCAT container in a tree under `tmp_path`, with the projects root
configured the way that module configures it. Every file's stage in the `files`
table is compared with the stage the reader reports for the same path, so a
stage the store rewrote would fail here.

**The round trip `P17-H` leans on** (`0190` Q2): the `string_literals` list read
back from each node's `attrs_json` is compared with the list the reader
produced for the same node id, so a facet the store changed on the way in or
out would fail here.

Nothing installed can bring a C# file into the workspace yet (`P17-P`), so this
is the proof that the reader works on the path ingest takes, not a proof of the
installed product.
"""

from __future__ import annotations

import json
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
from backend.app.parsers.csharp_parser import CSharpParser

REPO_ROOT = Path(__file__).resolve().parents[2]
CSHARP_DIR = REPO_ROOT / "testdata" / "csharp"
#: The six fixtures, in the order the `files` table sorts their paths.
CSHARP_FILES = (
    "Conveyor.Log.cs",
    "Conveyor.cs",
    "Empty.cs",
    "Program.cs",
    "broken.cs",
    "not_csharp.cs",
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


def csharp_nodes(graph: GraphStore) -> list[tuple[str, str, str, str]]:
    """Every node a file read by the `csharp` reader holds: kind, domain, name,
    and the file's path."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return conn.execute(
            "SELECT n.kind, n.domain, n.name, f.path FROM nodes AS n "
            "JOIN files AS f ON f.path = n.file WHERE f.parser_name = ? "
            "ORDER BY f.path, n.kind, n.name",
            ("csharp",),
        ).fetchall()


def stored_literals(graph: GraphStore) -> dict[str, list[dict[str, object]]]:
    """`node id -> string_literals` as read back from `attrs_json`, for every
    node of a file the `csharp` reader read."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        rows = conn.execute(
            "SELECT n.id, n.attrs_json FROM nodes AS n "
            "JOIN files AS f ON f.path = n.file WHERE f.parser_name = ?",
            ("csharp",),
        ).fetchall()
    return {node_id: json.loads(attrs)["string_literals"] for node_id, attrs in rows}


def edge_kinds(graph: GraphStore) -> set[str]:
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {row[0] for row in conn.execute("SELECT DISTINCT kind FROM edges")}


def reader_stages(project: Path, paths: list[str]) -> dict[str, str]:
    reader = CSharpParser(project)
    return {path: reader.parse(Path(path)).stage.value for path in paths}


def reader_literals(project: Path, paths: list[str]) -> dict[str, list[dict[str, object]]]:
    """`node id -> string_literals` as the reader produces them, read with the
    same root ingest hands the factory, so the ids match the store's."""
    reader = CSharpParser(project)
    found: dict[str, list[dict[str, object]]] = {}
    for path in paths:
        for node in reader.parse(Path(path)).nodes:
            found[node.id] = node.attrs["string_literals"]
    return found


@pytest.mark.anyio
async def test_a_project_holding_only_csharp_files_ingests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("csharp")
    graph = fresh_store(tmp_path / "csharp.db")

    summary = await ingest_project(graph, project)

    assert (summary.files_collected, summary.files_indexed) == (6, 6)
    assert summary.project == "csharp"
    rows = files_rows(graph)
    paths = [f"testdata/csharp/{name}" for name in CSHARP_FILES]
    assert [row[:4] for row in rows] == [
        (path, "csharp", "csharp", "1.0.0") for path in paths
    ]
    stages = {path: stage for path, _p, _n, _v, stage in rows}
    assert stages == reader_stages(project, paths)
    assert stages == {
        "testdata/csharp/Conveyor.Log.cs": "structured",
        "testdata/csharp/Conveyor.cs": "structured",
        "testdata/csharp/Empty.cs": "chunk_index",
        "testdata/csharp/Program.cs": "structured",
        "testdata/csharp/broken.cs": "regex_chunk",
        "testdata/csharp/not_csharp.cs": "chunk_index",
    }

    nodes = csharp_nodes(graph)
    assert {domain for _k, domain, _n, _f in nodes} == {"app"}
    kinds = [kind for kind, _d, _n, _f in nodes]
    assert kinds.count("file") == 4
    assert kinds.count("class") == 12
    assert kinds.count("method") == 21
    assert kinds.count("function") == 1
    assert set(kinds) == {"file", "class", "method", "function"}
    assert edge_kinds(graph) == {"declares"}

    findings = graph.warnings_for_project("csharp")
    assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []


@pytest.mark.anyio
async def test_the_string_literals_facet_round_trips_through_the_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0190` Q2: `P17-H` reads the facet from the store and never re-parses a
    file, so what comes back from `attrs_json` must be what the reader wrote
    -- every node, every entry, kind, text and lines alike."""
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("csharp")
    graph = fresh_store(tmp_path / "facet.db")

    await ingest_project(graph, project)

    paths = [f"testdata/csharp/{name}" for name in CSHARP_FILES]
    from_reader = reader_literals(project, paths)
    from_store = stored_literals(graph)
    assert from_store == from_reader
    assert len(from_store) == 38, "every node the reader emitted has a row"
    entries = [entry for entries in from_store.values() for entry in entries]
    assert len(entries) == 13
    assert all(set(entry) == {"kind", "text", "start_line", "end_line"} for entry in entries)
    assert {entry["kind"] for entry in entries} == {"plain", "verbatim", "interpolated", "raw"}


@pytest.mark.anyio
async def test_the_six_files_ingest_beside_a_container_without_a_raised_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    plant = tmp_path / "projects" / "plant"
    (plant / "src").mkdir(parents=True)
    for name in CSHARP_FILES:
        (plant / "src" / name).write_bytes((CSHARP_DIR / name).read_bytes())
    (plant / "FB_Pump.TcPOU").write_bytes(CONTAINER.read_bytes())
    project = resolve_project_dir("plant")
    graph = fresh_store(tmp_path / "plant.db")

    for _ingest in range(2):
        summary = await ingest_project(graph, project)
        assert (summary.files_collected, summary.files_indexed) == (7, 7)

        rows = files_rows(graph)
        by_reader = {path: name for path, _p, name, _v, _s in rows}
        assert by_reader == {
            "projects/plant/FB_Pump.TcPOU": "st",
            **{f"projects/plant/src/{name}": "csharp" for name in CSHARP_FILES},
        }
        cs_paths = [f"projects/plant/src/{name}" for name in CSHARP_FILES]
        stages = {path: stage for path, _p, _n, _v, stage in rows if path in cs_paths}
        assert stages == reader_stages(project, cs_paths)
        assert {project_name for _path, project_name, _n, _v, _s in rows} == {"plant"}

        nodes = csharp_nodes(graph)
        assert {domain for _k, domain, _n, _f in nodes} == {"app"}
        assert ("class", "app", "Conveyor", "projects/plant/src/Conveyor.cs") in nodes
        assert ("class", "app", "Conveyor", "projects/plant/src/Conveyor.Log.cs") in nodes
        assert ("method", "app", "Log", "projects/plant/src/Conveyor.Log.cs") in nodes
        assert ("method", "app", "~Conveyor", "projects/plant/src/Conveyor.cs") in nodes
        assert ("function", "app", "Add", "projects/plant/src/Program.cs") in nodes
        assert ("class", "app", "Lambda", "projects/plant/src/broken.cs") in nodes
        assert stored_literals(graph) == reader_literals(project, cs_paths)

        findings = graph.warnings_for_project("plant")
        assert [w for w in findings.warnings if w.code == WARN_PARSER_RAISED] == []
