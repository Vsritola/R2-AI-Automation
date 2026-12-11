"""The InTouch tag list through ingest, with the shipped reader table.

Record `0180` (`P17-D`). `testdata/intouch` is ingested as a project the way
`test_ingest_dispatch.py` ingests `testdata/st`: the working directory is the
repository and the projects root is `testdata`. The not-a-tag-list note is
driven over a tree under `tmp_path`, with the projects root configured the
way that module's `project_dir` fixture configures it.

Nothing installed can bring a tag list into the workspace yet (`P17-P`), so
this is the proof that the reader works on the path ingest takes, not a proof
of the installed product.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from backend.app.graph.models import EdgeKind, NodeKind
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.intouch_tags_parser import WARN_INTOUCH_NOT_A_TAG_LIST

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "testdata" / "intouch" / "TagExport.csv"


def fresh_store(path: Path) -> GraphStore:
    graph = GraphStore(db_path=path)
    graph.open()
    graph.apply_schema()
    graph.close()
    return graph


def counts(graph: GraphStore) -> dict[str, int]:
    """Row counts of the three tables an ingest writes per file."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        return {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("nodes", "edges", "ingest_warnings")
        }


@pytest.mark.anyio
async def test_the_tag_list_loads_through_ingest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("intouch")
    graph = fresh_store(tmp_path / "intouch.db")

    summary = await ingest_project(graph, project)

    assert (summary.files_collected, summary.files_indexed, summary.warnings) == (
        1,
        1,
        0,
    )
    assert summary.project == "intouch"
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        files = conn.execute(
            "SELECT path, project, parser_name, parser_version FROM files"
        ).fetchall()
        nodes = conn.execute(
            "SELECT n.kind, n.domain, n.project, f.project "
            "FROM nodes AS n JOIN files AS f ON f.path = n.file"
        ).fetchall()
        edge_kinds = [row[0] for row in conn.execute("SELECT kind FROM edges")]
        warnings = conn.execute("SELECT COUNT(*) FROM ingest_warnings").fetchone()[0]

    assert files == [
        ("testdata/intouch/TagExport.csv", "intouch", "intouch_tags", "1.0.0")
    ]
    assert sorted(kind for kind, _d, _p, _f in nodes) == ["file"] + ["hmi_tag"] * 9
    assert {domain for _k, domain, _p, _f in nodes} == {"hmi"}
    assert all(node_project == file_project for _k, _d, node_project, file_project in nodes)
    assert {node_project for _k, _d, node_project, _f in nodes} == {"intouch"}
    assert edge_kinds == [EdgeKind.DECLARES.value] * 9
    assert EdgeKind.NETWORK_EXCHANGE.value not in edge_kinds
    assert warnings == 0

    findings = graph.warnings_for_project("intouch")
    assert findings.warnings == ()
    assert findings.stamped_projects == ("intouch",)

    before = counts(graph)
    await ingest_project(graph, project)
    assert counts(graph) == before == {"nodes": 10, "edges": 9, "ingest_warnings": 0}


@pytest.mark.anyio
async def test_a_csv_that_is_not_a_tag_list_leaves_one_note_and_no_duplicate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    demo = tmp_path / "projects" / "demo"
    (demo / "hmi").mkdir(parents=True)
    (demo / "hmi" / "TagExport.csv").write_bytes(FIXTURE.read_bytes())
    (demo / "trend.csv").write_bytes(b"Time,Level\r\n08:00,41.5\r\n")
    project = resolve_project_dir("demo")
    graph = fresh_store(tmp_path / "demo.db")

    for _ingest in range(2):
        summary = await ingest_project(graph, project)
        assert (summary.files_collected, summary.files_indexed) == (2, 2)

        findings = graph.warnings_for_project("demo")
        assert [(w.file, w.code) for w in findings.warnings] == [
            ("projects/demo/trend.csv", WARN_INTOUCH_NOT_A_TAG_LIST)
        ]
        assert findings.stamped_projects == ("demo",)

        with closing(sqlite3.connect(str(graph.db_path))) as conn:
            tag_projects = [
                row[0]
                for row in conn.execute(
                    "SELECT project FROM nodes WHERE kind = ?",
                    (NodeKind.HMI_TAG.value,),
                )
            ]
            trend_nodes = conn.execute(
                "SELECT COUNT(*) FROM nodes WHERE file = ?",
                ("projects/demo/trend.csv",),
            ).fetchone()[0]
            trend_file = conn.execute(
                "SELECT parser_name FROM files WHERE path = ?",
                ("projects/demo/trend.csv",),
            ).fetchall()
            network = conn.execute(
                "SELECT COUNT(*) FROM edges WHERE kind = ?",
                (EdgeKind.NETWORK_EXCHANGE.value,),
            ).fetchone()[0]
        assert tag_projects == ["demo"] * 9
        assert trend_nodes == 0
        assert trend_file == [("intouch_tags",)]
        assert network == 0
