"""Acceptance criterion 7, drilled through the real ingest (`P13-J`).

> **Criterion 7:** "Two-project NetVar/ADS fixture shows a
> `network_exchange` edge; symbol-rename impact query names the remote
> reader." -- `MILESTONE_2_MASTER_OUTLINE.md` section 5 row 7, `0068` D2

Every input here is a file on disk under `testdata/multiplc/`, and every
assertion runs against a database `ingest_project` filled. Nothing is
hand-inserted: `W5-I` refused a drill that calls the scanner directly --
*"the criterion is about the pipeline, and a drill that bypasses it proves
nothing about the product"* -- and `P13-I` already proved the criterion-7
**shape** at unit level on hand-built inputs
(`test_network_exchange.py::test_impact_query_names_the_remote_reader`).
The whole difference between the two is whether the product does it.

Until `P13-J` it did not. `build_network_edges` had exactly one caller in
the repository and it was a test; nothing under `backend/app/` imported the
module at all, so a real ingest of a perfect fixture wrote **zero**
`network_exchange` edges. `0099` decision 2 assigned that wiring here and
`project_walk._persist` now carries it. These tests are what stop it being
quietly removed again.

`0094` decision 7 measured both existing corpora at the Phase 13 gate --
zero `ADSREAD`, `ADSWRITE`, `ADSRDWRT` and `NETVAR` anywhere under
`testdata/` -- which is why this fixture is the sole end-to-end proof the
feature will ever have, and why `test_an_existing_corpus_gains_no_network_edges`
measures the wiring's blast radius on every run rather than quoting that
table back.

**One granularity note, so it is not rediscovered as a bug.** The reader
the impact query names is the calling *file* node, not the calling POU
node. For a single-unit TwinCAT container the FILE node's span and the POU
node's span are the same width, because `st_parser._parse_container` builds
the file span from the **unwrapped** text (`:704-705`) while every unit
span is line-mapped back into **container** coordinates; `_owning_node`
therefore hits a tie and breaks it on node id. That is a pre-existing
parser-side coordinate mismatch, `backend/app/parsers/**` is forbidden to
this block, and the criterion is met either way -- a file node named
`MAIN_Cell.TcPOU` in `CellController_PLC` does name the remote reader.
Recorded as a finding, asserted here by value so the day it changes is a
red test rather than a surprise.
"""

from __future__ import annotations

import re
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from backend.app.graph.builder import build_file
from backend.app.graph.models import (
    Domain,
    EdgeKind,
    NetworkDirection,
    NetworkProtocol,
    NodeKind,
    fold_identifier,
)
from backend.app.graph.network_exchange import scan_ads_references
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    _decode_source_text,
    _network_scans,
    collect_source_files,
    ingest_project,
    resolve_project_dir,
)
from backend.app.graph.store import (
    GraphStore,
    SubgraphRequest,
    TraversalDirection,
)
from backend.app.parsers.base import DegradationStage
from backend.app.parsers.degradation import LadderTracker
from backend.app.parsers.st_parser import StructuredTextParser, _decode_text

REPO_ROOT = Path(__file__).resolve().parents[3]

#: The walked root holds the two controller projects as siblings, which is
#: what makes them one ingest set: phase 2's scope is derived from the
#: ingest set's own nodes, and all three extractors skip a pair inside one
#: project.
FIXTURE_PARENT = "testdata"
FIXTURE = "multiplc"
FIXTURE_ROOT = f"{FIXTURE_PARENT}/{FIXTURE}"

LINE = "LineController_PLC"
CELL = "CellController_PLC"

#: The six parseable containers, in `collect_source_files`' sorted order.
#: The two `.plcproj` anchors and the README are inert -- `walk_source_files`
#: collects only `.TcPOU`, `.TcDUT` and `.TcGVL`.
FIXTURE_FILES = (
    f"{FIXTURE_ROOT}/{CELL}/GVLs/NVL_LineData.TcGVL",
    f"{FIXTURE_ROOT}/{CELL}/POUs/IO_Bridge.TcPOU",
    f"{FIXTURE_ROOT}/{CELL}/POUs/MAIN_Cell.TcPOU",
    f"{FIXTURE_ROOT}/{LINE}/GVLs/NVL_LineData.TcGVL",
    f"{FIXTURE_ROOT}/{LINE}/POUs/IO_Bridge.TcPOU",
    f"{FIXTURE_ROOT}/{LINE}/POUs/MAIN_Line.TcPOU",
)

#: The symbol the cell reads over ADS, and the POU that owns it. `0016` Q10
#: gives a variable no node of its own, so `rLineSpeed` is reachable only
#: through its container -- which is also why that container must be a
#: **POU**: a `.TcGVL` yields only a `FILE` node whose name carries the
#: `.TcGVL` extension, and a symbol path's leading segment could never
#: match it.
REMOTE_SYMBOL = "MAIN_Line.rLineSpeed"
SYMBOL_CONTAINER = "MAIN_Line"

#: The criterion-7 query, in `idx_edges_network_peer`'s own shape. The twin
#: of `test_network_exchange.py`'s constant of the same name -- that one
#: asks it of hand-built inputs, this one asks it of a real ingest.
CRITERION_7_SQL = (
    "SELECT src FROM edges "
    "WHERE kind = 'network_exchange' AND network_peer_project = ?"
)
NETWORK_PEER_INDEX = "idx_edges_network_peer"

#: Every corpus that shipped before this block, as (projects root, project).
EXISTING_CORPORA = (
    ("testdata/project", "PlantLine"),
    ("testdata/public", "atlanta-office-demos"),
    ("testdata/public", "packml-plc-example"),
)

#: A drive-lettered path, the DEF-18 shape that is invisible locally and
#: breaks every node id everywhere else. The lookbehind is load-bearing:
#: without it `http://` matches on its own `p:/` and the sweep fails on
#: the `.plcproj` files' MSBuild xmlns, which is a false positive, not a
#: finding. Pinned in both directions by
#: `test_the_drive_letter_sweep_can_actually_fail`.
_DRIVE_LETTER_RE = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]")


# --- reading one completed ingest back ------------------------------------


class Ingested:
    """One completed ingest, with the readbacks the assertions need.

    Read-only over the database file rather than through `GraphStore`,
    because what is being checked is what the ingest *wrote*.
    """

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        uri = f"file:{db_path.as_posix()}?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as conn:
            self.nodes = {
                str(row[0]): (str(row[1]), str(row[2]), str(row[3]))
                for row in conn.execute(
                    "SELECT id, project, kind, name FROM nodes"
                )
            }
            self.network_edges = [
                (
                    str(row[0]),
                    str(row[1]),
                    str(row[2]),
                    str(row[3]),
                    str(row[4]),
                )
                for row in conn.execute(
                    "SELECT src, dst, network_protocol, network_direction, "
                    "network_peer_project FROM edges WHERE kind = ? "
                    "ORDER BY src, dst",
                    (EdgeKind.NETWORK_EXCHANGE.value,),
                )
            ]
            self.warnings = [
                (str(row[0]), str(row[1]))
                for row in conn.execute(
                    "SELECT file, code FROM ingest_warnings ORDER BY id"
                )
            ]

    def label(self, node_id: str) -> str:
        """`project:name` for a node id -- an endpoint a reader can check."""
        project, _kind, name = self.nodes[node_id]
        return f"{project}:{name}"

    def described(self) -> list[tuple[str, str, str, str, str]]:
        """Every network edge as labels and values, node ids resolved away.

        Sorted on the labels rather than left in the query's `ORDER BY src,
        dst`, which orders by node **id** -- a hash, so a readable expected
        list would sit in an order no reader could predict or check.
        """
        return sorted(
            (self.label(src), self.label(dst), protocol, direction, peer)
            for src, dst, protocol, direction, peer in self.network_edges
        )


async def _ingest(project: str, db_path: Path) -> Ingested:
    """Ingest `project` under the configured root into a fresh database."""
    store = GraphStore(db_path=db_path)
    store.open()
    store.apply_schema()
    store.close()
    await ingest_project(store, resolve_project_dir(project))
    return Ingested(db_path)


@pytest.fixture()
def fixture_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Point the walker at `testdata/multiplc`, from the repository root.

    `resolve_projects_root` refuses a root outside the process working
    directory, and node ids hash the repository-relative path string, so
    the drill runs from `REPO_ROOT` -- `test_public_corpus.py`'s
    `public_root` move aimed at the new fixture, and `test_st_parser.py`'s
    DEF-18 pattern underneath it.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, FIXTURE_PARENT)


# --- E1 / E3: the fixture itself ------------------------------------------


def test_the_fixture_is_two_projects_under_one_walked_root(
    fixture_root: None,
) -> None:
    """E1. Two `GraphNode.project` values, derived by a real parse.

    `_derive_project` returns the name of the directory holding the nearest
    ancestor `*.plcproj`, so the two sibling project directories are two
    projects to all three extractors -- every one of which skips a pair
    inside one project. Read out of parser output rather than echoed back
    from the directory names, which would assert nothing.
    """
    root = resolve_project_dir(FIXTURE)
    collected = [path.as_posix() for path in collect_source_files(root)]

    assert collected == list(FIXTURE_FILES)

    parser = StructuredTextParser(project_root=root)
    projects = {
        node.project
        for path in collect_source_files(root)
        for node in parser.parse(path).nodes
    }

    assert projects == {LINE, CELL}


def test_every_fixture_file_parses_at_the_structured_stage(
    fixture_root: None,
) -> None:
    """E3. No silent degradation, or the drill is a degradation test.

    A fixture that fell back to regex or to chunks would still produce
    nodes, the edges would still appear, and nothing would say the
    container path this fixture exists to exercise had been skipped.
    """
    root = resolve_project_dir(FIXTURE)
    parser = StructuredTextParser(project_root=root)

    for path in collect_source_files(root):
        result = parser.parse(path)
        assert result.stage is DegradationStage.STRUCTURED, path.as_posix()
        assert [w.code for w in result.warnings] == [], path.as_posix()


def test_no_fixture_file_carries_an_absolute_path() -> None:
    """DEF-18 / `0013`: node ids hash the path string.

    An absolute path in a fixture is invisible on the machine that wrote it
    and breaks every id on every other one. Swept over the whole fixture
    tree, inert files included, because a `.plcproj` is as easy to paste a
    local path into as a `.TcPOU`.
    """
    root = REPO_ROOT / FIXTURE_ROOT
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8-sig", errors="replace")
        assert not _DRIVE_LETTER_RE.search(text), path.as_posix()


def test_the_drive_letter_sweep_can_actually_fail() -> None:
    """The absence check above, pinned in both directions.

    An absence assertion that cannot fail is worth nothing, and this one
    got both halves wrong on the first attempt: the unanchored pattern fired
    on `http://`'s own `p:/` in the `.plcproj` xmlns, and anchoring it is
    exactly the kind of change that can quietly stop it matching anything at
    all. Both directions are asserted so neither mistake can return.
    """
    backslash = chr(92)

    assert _DRIVE_LETTER_RE.search("C:" + backslash + "Users" + backslash + "x")
    assert _DRIVE_LETTER_RE.search("C:/Users/maddv/Projects/R2-AI")
    assert _DRIVE_LETTER_RE.search("the file is at d:/tmp/out")

    assert not _DRIVE_LETTER_RE.search(
        'xmlns="http://schemas.microsoft.com/developer/msbuild/2003"'
    )
    assert not _DRIVE_LETTER_RE.search("see https://example.invalid/x")
    assert not _DRIVE_LETTER_RE.search("T_CIP_PRERINSE : TIME := T#120S;")


# --- E5: the decode seam --------------------------------------------------


def test_decode_helper_matches_the_parser_ladder(tmp_path: Path) -> None:
    """E5. `0099` decision 6's parity test, on the byte that separates them.

    `0x92` is a `cp1252` right single quote and is **not** valid UTF-8, so
    `utf-8-sig` fails and the second rung answers. The tempting shortcut --
    `read_text(encoding="utf-8-sig", errors="replace")` -- returns U+FFFD
    here where the parser returns U+2019, and that difference would surface
    much later as a span that does not resolve. Without this byte the test
    passes on the lazy implementation and proves nothing.

    Parity is over the returned string. The parser's lossy third rung also
    notes `WARN_ENCODING_REPLACED` and abandons the structural parse; the
    helper cannot and need not, because the parser has already run over the
    same bytes and already warned.
    """
    path = tmp_path / "cp1252.st"
    raw = b"(* don\x92t drop this *)\nnValue := 1;\n"
    path.write_bytes(raw)

    expected = _decode_text(raw, path.as_posix(), LadderTracker())

    assert _decode_source_text(path) == expected
    assert "’" in expected, "the cp1252 rung answered, not the lossy one"
    assert "�" not in expected

    for probe in (
        b"plain ascii\n",
        "with a bom\n".encode("utf-8-sig"),
        "é utf-8 accented\n".encode(),
        b"\xff\xfe\x00 undecodable by either\n",
    ):
        path.write_bytes(probe)
        assert _decode_source_text(path) == _decode_text(
            probe, path.as_posix(), LadderTracker()
        ), probe


# --- E4: the wiring -------------------------------------------------------


def test_the_scan_project_is_the_parser_derived_one(fixture_root: None) -> None:
    """E4. `_network_scans` takes the project off the file's own nodes.

    `_persist`'s `project` argument is the source *directory*'s name --
    `multiplc` here -- and using it would put every file in one project.
    All three extractors skip a pair inside one project, so every edge this
    block exists to produce would vanish without an error: DEF-23's shape
    exactly. That failure is silent by construction, which is why it is
    asserted here rather than left to the drill to notice indirectly.
    """
    root = resolve_project_dir(FIXTURE)
    parser = StructuredTextParser(project_root=root)
    results = [parser.parse(path) for path in collect_source_files(root)]
    build_results = [build_file(result, root.name) for result in results]

    scans, unread = _network_scans(results, build_results)

    assert unread == [], "every fixture file read back"
    assert root.name == FIXTURE, "the bookkeeping name the scans must NOT take"
    assert {scan.project for scan in scans} == {LINE, CELL}
    assert len(scans) == len(FIXTURE_FILES)
    for scan in scans:
        assert scan.text, "the decode helper read the bytes back"
        assert scan.nodes, "an endpoint-less scan is dropped, not carried"


# --- E6: criterion 7, assertion 1 -- the edge exists ----------------------


@pytest.mark.anyio
async def test_the_ingest_writes_every_network_exchange_edge(
    fixture_root: None, tmp_path: Path
) -> None:
    """E6. The criterion's first half, through the product.

    Five rows on three node pairs, and the arithmetic is the module's own:
    `edges` is keyed `(src, dst, kind)`, and both NetVar ends and both
    bridge ends are emitted so an impact query reaches the remote end from
    either side, while the ADS caller names one direction only. `P13-I`
    pinned exactly this count on hand-built inputs
    (`test_every_emitted_edge_carries_complete_details`: *"two NetVar ends,
    two bridge ends, one ADS caller"*).

    Every field is asserted **by value**. `is not None` on
    `network_details` would pass on an edge carrying three wrong strings,
    and `0010` records why the three fields exist at all: an impact query
    that cannot name them is not usable evidence.
    """
    drill = await _ingest(FIXTURE, tmp_path / "drill.db")

    assert drill.described() == [
        (
            f"{CELL}:IO_Bridge.TcPOU",
            f"{LINE}:IO_Bridge.TcPOU",
            NetworkProtocol.ECAT_BRIDGE.value,
            NetworkDirection.BIDIRECTIONAL.value,
            LINE,
        ),
        (
            f"{CELL}:MAIN_Cell.TcPOU",
            f"{LINE}:MAIN_Line",
            NetworkProtocol.ADS.value,
            NetworkDirection.READ.value,
            LINE,
        ),
        (
            f"{CELL}:NVL_LineData.TcGVL",
            f"{LINE}:NVL_LineData.TcGVL",
            NetworkProtocol.NV.value,
            NetworkDirection.SUBSCRIBE.value,
            LINE,
        ),
        (
            f"{LINE}:IO_Bridge.TcPOU",
            f"{CELL}:IO_Bridge.TcPOU",
            NetworkProtocol.ECAT_BRIDGE.value,
            NetworkDirection.BIDIRECTIONAL.value,
            CELL,
        ),
        (
            f"{LINE}:NVL_LineData.TcGVL",
            f"{CELL}:NVL_LineData.TcGVL",
            NetworkProtocol.NV.value,
            NetworkDirection.PUBLISH.value,
            CELL,
        ),
    ]


@pytest.mark.anyio
async def test_all_three_transports_land_on_distinct_node_pairs(
    fixture_root: None, tmp_path: Path
) -> None:
    """E6 / `0099` decision 7 trap 4. Coverage that cannot quietly shrink.

    `to_edges` merges anything sharing a `(src, dst)` pair, collapsing
    directions to `BIDIRECTIONAL` and resolving protocols by
    `PROTOCOL_PRECEDENCE`. Two transports declared on one node pair would
    still produce an edge and still pass a laxer count, while B1's
    three-transport coverage claim quietly became one-third smaller. Three
    *unordered* pairs is the shape that forbids it.
    """
    drill = await _ingest(FIXTURE, tmp_path / "drill.db")

    pairs = {frozenset((src, dst)) for src, dst, *_ in drill.network_edges}

    assert len(pairs) == 3
    assert {row[2] for row in drill.network_edges} == {
        NetworkProtocol.NV.value,
        NetworkProtocol.ECAT_BRIDGE.value,
        NetworkProtocol.ADS.value,
    }


# --- E7: criterion 7, assertion 2 -- the impact query ---------------------


@pytest.mark.anyio
async def test_the_impact_query_names_the_remote_reader(
    fixture_root: None, tmp_path: Path
) -> None:
    """E7. The criterion's second half, and the reason it exists.

    Blueprint section 6: *"a symbol change in PLC A surfaces every network
    reader in PLC B before code is applied."* `rLineSpeed` is about to be
    renamed in `LineController_PLC`; the question is who else breaks.

    Seeded on the node that owns the symbol -- `0016` Q10 gives a variable
    no node of its own -- and walked `INBOUND` over `network_exchange`
    only. **A non-empty result is not the criterion; naming the reader
    is** (`W5-I`), so the returned node's name and project are both
    asserted by value.
    """
    drill = await _ingest(FIXTURE, tmp_path / "drill.db")
    seed = next(
        node_id
        for node_id, (project, kind, name) in drill.nodes.items()
        if project == LINE
        and kind == NodeKind.POU.value
        and name == SYMBOL_CONTAINER
    )

    store = GraphStore(db_path=drill.db_path)
    store.open()
    try:
        result = store.subgraph(
            SubgraphRequest(
                seed_ids=(seed,),
                direction=TraversalDirection.INBOUND,
                edge_kinds=(EdgeKind.NETWORK_EXCHANGE,),
            )
        )
    finally:
        store.close()

    readers = [node for node in result.nodes if node.id != seed]

    assert [(node.project, node.name) for node in readers] == [
        (CELL, "MAIN_Cell.TcPOU")
    ]
    assert len(result.edges) == 1
    details = result.edges[0].network_details
    assert details is not None
    assert details.protocol is NetworkProtocol.ADS
    assert details.direction is NetworkDirection.READ
    assert details.peer_project == LINE


@pytest.mark.anyio
async def test_the_criterion_query_uses_the_partial_index(
    fixture_root: None, tmp_path: Path
) -> None:
    """E7. `idx_edges_network_peer` is a contract, on a real database.

    `schema.py`'s `INDEX_PURPOSE` names acceptance criterion 7 as this
    index's reason, and the index is partial over
    `(network_peer_project, src) WHERE kind = 'network_exchange'`. `P13-I`
    pinned the plan on hand-built inputs; this asks the same question of
    the database `ingest_project` actually wrote, where a planner ignoring
    the index would answer just as correctly and much worse.
    """
    drill = await _ingest(FIXTURE, tmp_path / "drill.db")

    uri = f"file:{drill.db_path.as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        plan = conn.execute(
            "EXPLAIN QUERY PLAN " + CRITERION_7_SQL, (LINE,)
        ).fetchall()
        rows = conn.execute(CRITERION_7_SQL, (LINE,)).fetchall()

    assert any(NETWORK_PEER_INDEX in str(step) for step in plan), plan
    assert sorted(drill.label(str(row[0])) for row in rows) == [
        f"{CELL}:IO_Bridge.TcPOU",
        f"{CELL}:MAIN_Cell.TcPOU",
        f"{CELL}:NVL_LineData.TcGVL",
    ], "every remote participant reaching into the line controller"


# --- trap 3: the ADS symbol folded to exactly one node --------------------


def test_the_ads_symbol_folds_to_exactly_one_remote_node(
    fixture_root: None,
) -> None:
    """`0099` decision 7 trap 3. Ambiguity yields nothing, in silence.

    `0016` Q9 allows no fall-through past an ambiguous rung and no
    warning-free guess, so a second node folding to `MAIN_Line` anywhere in
    the line controller would delete the ADS edge and say nothing at all.
    The count is asserted rather than assumed: the fixture is one careless
    addition away from breaking this, and nothing else would report it.
    """
    root = resolve_project_dir(FIXTURE)
    parser = StructuredTextParser(project_root=root)
    wanted = fold_identifier(SYMBOL_CONTAINER, Domain.PLC)

    matches = [
        node
        for path in collect_source_files(root)
        for node in parser.parse(path).nodes
        if node.project == LINE
        and fold_identifier(node.name, Domain.PLC) == wanted
    ]

    assert [(node.kind, node.name) for node in matches] == [
        (NodeKind.POU, SYMBOL_CONTAINER)
    ]


# --- E8: the negative -----------------------------------------------------


def test_the_non_literal_ads_call_is_not_extracted(fixture_root: None) -> None:
    """E8, at the scanner. Two ADS calls in the file, one reference out.

    `MAIN_Cell` calls ADS twice: once with a literal NetID and once with
    the NetID in a variable. A fixture where every call resolves cannot
    prove that the scanner declines to guess, which is the only thing this
    second call is there for.
    """
    root = resolve_project_dir(FIXTURE)
    caller = root / CELL / "POUs" / "MAIN_Cell.TcPOU"
    parser = StructuredTextParser(project_root=root)
    result = parser.parse(caller)

    scans, unread = _network_scans([result], [build_file(result, root.name)])

    assert unread == [], "the caller read back"
    assert scans[0].text.count("ADSREAD") == 2, "two instances are declared"
    assert scans[0].text.count("NETID :=") == 2, "and both are called"

    references = scan_ads_references(scans[0])

    assert [reference.symbol for reference in references] == [REMOTE_SYMBOL]


@pytest.mark.anyio
async def test_the_ingest_warns_about_no_call_site(
    fixture_root: None, tmp_path: Path
) -> None:
    """E8, at the ingest. Silence is deliberate and is tested, not assumed.

    `0016` Q10 treats an unresolvable ADS target exactly as it treats every
    unresolvable reference: no edge, and **no warning**. One warning per
    dropped call would flood `ingest_warnings` and make acceptance criteria
    2 and 6 unfalsifiable, so the whole persisted warning set is put into
    the assertion rather than filtered down to something that passes.
    """
    drill = await _ingest(FIXTURE, tmp_path / "drill.db")

    assert drill.warnings == []


# --- E9: nothing else moved ----------------------------------------------


@pytest.mark.anyio
@pytest.mark.parametrize(("parent", "project"), EXISTING_CORPORA)
async def test_an_existing_corpus_gains_no_network_edges(
    parent: str,
    project: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """E9. The wiring's blast radius, measured rather than argued.

    `0094` decision 7's table says neither corpus holds a single ADS call
    or NetVar declaration, and the whole no-blast-radius argument for
    wiring the scanner into **every** ingest rests on it. A table is a
    claim about one moment; this is that claim re-asked of the product on
    every run.
    """
    monkeypatch.chdir(REPO_ROOT)
    monkeypatch.setenv(PROJECTS_DIR_ENV, parent)

    ingested = await _ingest(project, tmp_path / "corpus.db")

    assert ingested.network_edges == []
    assert ingested.nodes, "the corpus really was ingested"


@pytest.mark.anyio
async def test_the_drill_is_location_independent(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """E9 / DEF-18. The same edges from two differently named checkouts.

    Node ids hash the repository-relative path string, so if anything in
    this chain resolved a path to absolute the endpoints would differ
    between two machines and nothing local would notice.
    `test_st_parser.py::test_golden_results_are_location_independent`
    established the shape: mirror the tree into two differently named roots
    -- each with a `.git` marker, which is what bounds `_derive_project`'s
    upward walk in a real checkout -- and compare.
    """
    described = []
    edges = []
    for index, root_name in enumerate(("root_alpha", "root_beta")):
        root = tmp_path / root_name
        (root / ".git").mkdir(parents=True)
        shutil.copytree(REPO_ROOT / FIXTURE_ROOT, root / FIXTURE_ROOT)

        monkeypatch.chdir(root)
        monkeypatch.setenv(PROJECTS_DIR_ENV, FIXTURE_PARENT)
        ingested = await _ingest(FIXTURE, tmp_path / f"relocated{index}.db")
        described.append(ingested.described())
        edges.append(ingested.network_edges)

    assert described[0] == described[1]
    assert edges[0] == edges[1], (
        "identical node ids, so no absolute path reached derive_node_id"
    )
    assert len(edges[0]) == 5
