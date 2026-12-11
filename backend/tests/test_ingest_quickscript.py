"""QuickScripts through ingest, with the shipped reader table and builder.

Record `0181` (`P17-D2`). `testdata/quickscripts` is ingested as a project the
way `test_ingest_intouch.py` ingests `testdata/intouch`: the working directory
is the repository and the projects root is `testdata`. The links to the tag
list, the idempotence case and the not-a-script note are driven over a tree
under `tmp_path` holding byte copies of the four scripts and of
`testdata/intouch/TagExport.csv`, with the projects root configured the way
that module configures it.

The links are the shipped builder's, not the reader's. Two of this module's
numbers differ from the brief as written, by the operator's answers at
execution on 2026-09-17, recorded in `0181` and owed a later review: a script
naming a tag as the tag list spells it links at rung 1, `CONFIDENCE_EXACT`,
not rung 2; and the scripts loaded alone still yield one `calls` edge, from
the window script to the QuickFunction beside it.

Nothing installed can bring a script into the workspace yet (`P17-P`), so this
is the proof that the reader works on the path ingest takes, not a proof of
the installed product.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest

from backend.app.graph.models import CONFIDENCE_EXACT, EdgeKind
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.quickscript_parser import WARN_QUICKSCRIPT_NOT_A_SCRIPT

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "testdata" / "quickscripts"
SCRIPT_FILES = (
    "BatchCount_DataChange.vbi",
    "Overview_OnShow.vbi",
    "ScaleFlow.vi",
    "Startup.vi",
)
TAG_LIST = REPO_ROOT / "testdata" / "intouch" / "TagExport.csv"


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


def linked_edges(graph: GraphStore) -> list[tuple[str, str, str, str, str, float, Any]]:
    """Every edge that is not `declares`: source and target by kind and name."""
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        rows = conn.execute(
            "SELECT s.kind, s.name, e.kind, d.kind, d.name, e.confidence, "
            "e.evidence_json FROM edges AS e "
            "JOIN nodes AS s ON s.id = e.src JOIN nodes AS d ON d.id = e.dst "
            "WHERE e.kind <> ? ORDER BY s.name, e.kind, d.name",
            (EdgeKind.DECLARES.value,),
        ).fetchall()
    return [
        (s_kind, s_name, kind, d_kind, d_name, confidence, json.loads(evidence))
        for s_kind, s_name, kind, d_kind, d_name, confidence, evidence in rows
    ]


def span(start_line: int, start_col: int, end_line: int, end_col: int) -> dict[str, int]:
    return {
        "start_line": start_line,
        "start_col": start_col,
        "end_line": end_line,
        "end_col": end_col,
    }


@pytest.mark.anyio
async def test_the_scripts_load_alone_and_link_to_no_tag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "testdata")
    project = resolve_project_dir("quickscripts")
    graph = fresh_store(tmp_path / "quickscripts.db")

    summary = await ingest_project(graph, project)

    assert (summary.files_collected, summary.files_indexed, summary.warnings) == (
        4,
        4,
        0,
    )
    assert summary.project == "quickscripts"
    with closing(sqlite3.connect(str(graph.db_path))) as conn:
        files = conn.execute(
            "SELECT path, project, parser_name, parser_version FROM files ORDER BY path"
        ).fetchall()
        nodes = conn.execute(
            "SELECT n.kind, n.domain, n.project, f.project "
            "FROM nodes AS n JOIN files AS f ON f.path = n.file"
        ).fetchall()
        edge_kinds = sorted(row[0] for row in conn.execute("SELECT kind FROM edges"))

    assert files == [
        (f"testdata/quickscripts/{name}", "quickscripts", "quickscript", "1.0.0")
        for name in SCRIPT_FILES
    ]
    assert sorted(kind for kind, _d, _p, _f in nodes) == (
        ["file"] * 4 + ["function"] + ["script"] * 3
    )
    assert {domain for _k, domain, _p, _f in nodes} == {"hmi"}
    assert all(node_project == file_project for _k, _d, node_project, file_project in nodes)
    assert {node_project for _k, _d, node_project, _f in nodes} == {"quickscripts"}
    assert EdgeKind.NETWORK_EXCHANGE.value not in edge_kinds
    assert EdgeKind.READS.value not in edge_kinds
    assert EdgeKind.WRITES.value not in edge_kinds
    assert edge_kinds == sorted(
        [EdgeKind.DECLARES.value] * 4 + [EdgeKind.CALLS.value]
    )
    assert [edge[:6] for edge in linked_edges(graph)] == [
        ("script", "Overview", "calls", "function", "ScaleFlow", CONFIDENCE_EXACT)
    ]

    findings = graph.warnings_for_project("quickscripts")
    assert findings.warnings == ()
    assert findings.stamped_projects == ("quickscripts",)

    before = counts(graph)
    await ingest_project(graph, project)
    assert counts(graph) == before == {"nodes": 8, "edges": 5, "ingest_warnings": 0}


@pytest.mark.anyio
async def test_scripts_and_the_tag_list_link_through_the_shipped_builder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv(PROJECTS_DIR_ENV, "projects")
    plant = tmp_path / "projects" / "plant"
    (plant / "hmi" / "scripts").mkdir(parents=True)
    for name in SCRIPT_FILES:
        (plant / "hmi" / "scripts" / name).write_bytes((SCRIPTS / name).read_bytes())
    (plant / "hmi" / "TagExport.csv").write_bytes(TAG_LIST.read_bytes())
    (plant / "hmi" / "Gauge.vi").write_bytes(b"RSRC\r\n\x00\x03LVINLBVW\x00\x00")
    project = resolve_project_dir("plant")
    graph = fresh_store(tmp_path / "plant.db")
    overview = "projects/plant/hmi/scripts/Overview_OnShow.vbi"

    for _ingest in range(2):
        summary = await ingest_project(graph, project)
        assert (summary.files_collected, summary.files_indexed) == (6, 6)

        edges = linked_edges(graph)
        assert [edge[:6] for edge in edges] == [
            ("script", "BatchCounted", "reads", "hmi_tag", "BatchCount", CONFIDENCE_EXACT),
            ("script", "Overview", "calls", "function", "ScaleFlow", CONFIDENCE_EXACT),
            ("script", "Overview", "reads", "hmi_tag", "HighLevelAlarm", CONFIDENCE_EXACT),
            ("script", "Overview", "reads", "hmi_tag", "LineFlow", CONFIDENCE_EXACT),
            ("script", "Overview", "reads", "hmi_tag", "PumpRunning", CONFIDENCE_EXACT),
            ("script", "Overview", "reads", "hmi_tag", "TankLevel", CONFIDENCE_EXACT),
            ("script", "Overview", "writes", "hmi_tag", "FaultCode", CONFIDENCE_EXACT),
            ("script", "Overview", "writes", "hmi_tag", "RecipeNumber", CONFIDENCE_EXACT),
            ("script", "Startup", "writes", "hmi_tag", "FaultCode", CONFIDENCE_EXACT),
            ("script", "Startup", "writes", "hmi_tag", "PumpRunning", CONFIDENCE_EXACT),
        ]
        evidence = {(edge[1], edge[2], edge[4]): edge[6] for edge in edges}
        assert [
            (ref["file"], ref["span"])
            for ref in evidence[("Overview", "reads", "TankLevel")]
        ] == [(overview, span(8, 8, 8, 17))]
        assert [
            (ref["file"], ref["span"])
            for ref in evidence[("Overview", "reads", "HighLevelAlarm")]
        ] == [(overview, span(13, 7, 13, 21))]
        assert [
            ref["span"] for ref in evidence[("Overview", "writes", "FaultCode")]
        ] == [span(11, 4, 11, 13), span(14, 8, 14, 17), span(17, 12, 17, 21)]
        assert [
            ref["span"] for ref in evidence[("Overview", "calls", "ScaleFlow")]
        ] == [span(21, 5, 21, 14)]

        with closing(sqlite3.connect(str(graph.db_path))) as conn:
            network = conn.execute(
                "SELECT COUNT(*) FROM edges WHERE kind = ?",
                (EdgeKind.NETWORK_EXCHANGE.value,),
            ).fetchone()[0]
            projects = {
                row[0] for row in conn.execute("SELECT DISTINCT project FROM nodes")
            }
            gauge = conn.execute(
                "SELECT parser_name FROM files WHERE path = ?",
                ("projects/plant/hmi/Gauge.vi",),
            ).fetchall()
        assert network == 0
        assert projects == {"plant"}
        assert gauge == [("quickscript",)]

        findings = graph.warnings_for_project("plant")
        assert [(w.file, w.code) for w in findings.warnings] == [
            ("projects/plant/hmi/Gauge.vi", WARN_QUICKSCRIPT_NOT_A_SCRIPT)
        ]
        assert findings.stamped_projects == ("plant",)
        assert counts(graph) == {"nodes": 18, "edges": 23, "ingest_warnings": 1}
