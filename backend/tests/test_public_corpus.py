"""The public corpus's golden stats, pinned exactly (`P13-N`, record `0093`).

`testdata/public/` holds two vendored corpora selected at the `P13-N` gate on
a full measured table: `atlanta-office-demos` (primary, 0BSD) and
`packml-plc-example` (supplement, MIT), each extracted from its pinned
upstream commit under `0093` decision 5's deterministic vendor rule. This
module pins the numbers that selection was made on -- per corpus: container
count, container-bytes median and max, resolver-warning count, node and edge
totals, max node span, and the structured-stage fraction -- so any later
drift in the parser, the resolver, or the corpus bytes turns CI red instead
of moving silently.

The derivations mirror `backend/tools/measure_project.py` (the canonical
instrument, `P8-A`'s `SCRIPT_SHA256`) expression for expression: sizes are
`stat().st_size` over `collect_source_files`, the median is
`int(statistics.median(...))`, the graph counts are the same read-only SQL
the instrument runs. A mismatch here is a finding, not a number to adjust
(`0093` decision 10; the vendor rule is why the bytes cannot move without a
deliberate commit touching them).

One ingest per corpus per run, nothing shared between the two. The
`WARN_PROJECT_NOT_DERIVED` each file carries is a recorded artifact of the
vendor rule (`.plcproj` is deliberately not vendored) and is not a pinned
number; the resolver-warning pin counts `IngestSummary.warnings`, exactly
what the instrument reports as `RESOLVER_WARNINGS`.
"""

from __future__ import annotations

import sqlite3
import statistics
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import pytest

from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    collect_source_files,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.base import DegradationStage

REPO_ROOT = Path(__file__).resolve().parents[2]

#: The vendored corpora's root -- a sibling of `testdata/project`, never it.
PUBLIC_ROOT = "testdata/public"

#: `0093` decision 1.6's bar (E4): below this the corpus is a work-queue,
#: not a corpus. Both corpora measured 1.0 at the gate; the exact fraction
#: is pinned per corpus below and this floor documents the admission bar.
STRUCTURED_STAGE_FLOOR = 0.95


@dataclass(frozen=True)
class CorpusPins:
    """One corpus's golden numbers, from `0093` decision 3's table."""

    project: str
    containers: int
    bytes_median: int
    bytes_max: int
    resolver_warnings: int
    nodes_total: int
    edges_total: int
    node_span_max: int
    structured_fraction: float


#: `node_span_max` moved once, at `P16R-K` (record `0170` decision 5,
#: `P16M11-10`), and only it. The largest node in each corpus is the FILE
#: node, whose span is the extracted text's line count; until that block
#: the unwrap captured every `<ST>`-wrapped implementation as a plain block
#: carrying the element's own lines -- the empty remainder of the
#: `<Implementation>` line, a `]]></ST>` line when the body ends in a
#: newline, the indentation-only line before `</Implementation>` -- and the
#: CDATA capture carries the ST alone. `Mover.TcPOU` (41 blocks) reads 93
#: lines fewer and `FB_Machine.TcPOU` (22 blocks) 46 fewer; the evidence
#: carries the per-file census. Every other pinned number held.
PINS = (
    CorpusPins(
        project="atlanta-office-demos",
        containers=114,
        bytes_median=901,
        bytes_max=76757,
        resolver_warnings=450,
        nodes_total=642,
        edges_total=771,
        node_span_max=1711,
        structured_fraction=1.0,
    ),
    CorpusPins(
        project="packml-plc-example",
        containers=21,
        bytes_median=524,
        bytes_max=47024,
        resolver_warnings=113,
        nodes_total=169,
        edges_total=261,
        node_span_max=801,
        structured_fraction=1.0,
    ),
)


@pytest.fixture()
def public_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the walker at the vendored corpora, from the repository root.

    `resolve_projects_root` refuses a root outside the process working
    directory (the parser records repo-relative paths and the store refuses
    an absolute `source_file`), so this is `test_ingest_route.py`'s
    `configured_root` move aimed at `testdata/public`.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, PUBLIC_ROOT)


@pytest.mark.anyio
@pytest.mark.parametrize("pins", PINS, ids=lambda p: p.project)
async def test_the_corpus_reproduces_its_golden_stats(
    pins: CorpusPins, public_root: None, tmp_path: Path
) -> None:
    """Every number `0093` decision 3 recorded, reproduced or red."""
    db_path = tmp_path / "graph.db"
    store = GraphStore(db_path=db_path)
    store.open()
    store.apply_schema()
    store.close()

    project_dir = resolve_project_dir(pins.project)

    sizes = sorted(path.stat().st_size for path in collect_source_files(project_dir))
    assert len(sizes) == pins.containers
    assert int(statistics.median(sizes)) == pins.bytes_median
    assert sizes[-1] == pins.bytes_max

    summary = await ingest_project(store, project_dir)
    assert summary.files_collected == pins.containers
    assert summary.files_indexed == pins.containers
    assert summary.warnings == pins.resolver_warnings

    uri = f"file:{db_path.as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        nodes_total = int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
        edges_total = int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        node_span_max = int(
            conn.execute(
                "SELECT MAX(span_end_line - span_start_line + 1) FROM nodes"
            ).fetchone()[0]
        )
        files_total = int(conn.execute("SELECT COUNT(*) FROM files").fetchone()[0])
        structured = int(
            conn.execute(
                "SELECT COUNT(*) FROM files WHERE stage = ?",
                (DegradationStage.STRUCTURED.value,),
            ).fetchone()[0]
        )
        degraded = conn.execute(
            "SELECT path, stage FROM files WHERE stage != ? ORDER BY path",
            (DegradationStage.STRUCTURED.value,),
        ).fetchall()

    assert nodes_total == pins.nodes_total
    assert edges_total == pins.edges_total
    assert node_span_max == pins.node_span_max

    assert files_total == pins.containers
    fraction = structured / files_total
    # `degraded` first: on a red run it names the files, not just the ratio.
    assert degraded == []
    assert fraction == pins.structured_fraction
    assert fraction >= STRUCTURED_STAGE_FLOOR
