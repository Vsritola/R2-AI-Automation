"""`network_exchange` extraction — blueprint §6's multi-PLC clause (`P13-I`).

Every input here is **hand-built, by necessity rather than preference**.
`0094` decision 7 measured both corpora at the Phase 13 gate: zero
`ADSREAD`, `ADSWRITE`, `ADSRDWRT` and `NETVAR` matches across
`testdata/**`, and no `.tsproj`/`.xti` anywhere — which is where TwinCAT
keeps the bridge and I/O mappings. There is nothing real to scan, so this
suite is the whole unit proof and `P13-J`'s two-project fixture is the only
end-to-end proof this feature will ever have.

No fixture is authored under `testdata/` here: that fixture is `P13-J`'s
deliverable, and its declarations must match the recognized contract in
`network_exchange`'s module docstring.

Node spans mirror the ST parser's own arithmetic — a `FILE` node ends at
`len(text.split("\\n"))` while the last unit in the file ends at the last
newline — because "the narrowest node containing this line" is only a
meaningful rule when the file node is genuinely the widest.
"""

from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path
from typing import Iterator

import pytest
from pydantic import ValidationError

from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NetworkDetails,
    NetworkDirection,
    NetworkProtocol,
    NodeKind,
    Span,
    derive_node_id,
)
from backend.app.graph.network_exchange import (
    FileScan,
    build_network_edges,
    extract_ads_exchanges,
    extract_ecat_exchanges,
    extract_netvar_exchanges,
    mask_comments,
    scan_ads_references,
    scan_netvar_lists,
)
from backend.app.graph.store import (
    GraphIntegrityError,
    GraphStore,
    SubgraphRequest,
    TraversalDirection,
)

PROJECT_A = "PlcProjectA"
PROJECT_B = "PlcProjectB"
REMOTE_SYMBOL = "MAIN_B.rActualSpeed"

# The criterion-7 query, quoted here and in the evidence beside `schema.py`'s
# definition of the index it is shaped for.
CRITERION_7_SQL = (
    "SELECT src FROM edges "
    "WHERE kind = 'network_exchange' AND network_peer_project = ?"
)
NETWORK_PEER_INDEX = "idx_edges_network_peer"


# --- hand-built inputs ----------------------------------------------------


def _line_count(text: str) -> int:
    """The parser's `total_lines`: `len(text.split("\\n"))`."""
    return text.count("\n") + 1


def file_node(project: str, file: str, text: str) -> GraphNode:
    """The `FILE` node a parser emits for one file.

    A `.TcGVL` yields only this node — `NodeKind` has no member for a bare
    global variable list — so it is the endpoint of every NetVar edge.
    """
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.FILE,
            domain=Domain.PLC,
            project=project,
            file=file,
            qualified_name=file,
        ),
        kind=NodeKind.FILE,
        name=Path(file).name,
        domain=Domain.PLC,
        project=project,
        file=file,
        span=Span(
            start_line=1, start_col=0, end_line=_line_count(text), end_col=0
        ),
        attrs={},
    )


def pou_node(project: str, file: str, name: str, text: str) -> GraphNode:
    """A `POU` node spanning the unit, ending one line inside the file node."""
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.POU,
            domain=Domain.PLC,
            project=project,
            file=file,
            qualified_name=name,
        ),
        kind=NodeKind.POU,
        name=name,
        domain=Domain.PLC,
        project=project,
        file=file,
        span=Span(
            start_line=1,
            start_col=0,
            end_line=max(1, _line_count(text) - 1),
            end_col=0,
        ),
        attrs={},
    )


def netvar_gvl(role: str | None) -> str:
    attribute = (
        "{attribute 'TcNetworkVariable'}"
        if role is None
        else f"{{attribute 'TcNetworkVariable' := '{role}'}}"
    )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<TcPlcObject>\n"
        '  <GVL Name="NVL_LineData">\n'
        f"    <Declaration><![CDATA[{attribute}\n"
        "VAR_GLOBAL\n"
        "    rLineSpeed : REAL;\n"
        "END_VAR]]></Declaration>\n"
        "  </GVL>\n"
        "</TcPlcObject>\n"
    )


def ads_caller(
    symbol: str | None = REMOTE_SYMBOL,
    fb_type: str = "ADSREAD",
    instance: str = "fbRead",
    net_id: str = "'5.62.36.10.1.1'",
    port: str | None = "851",
    symbol_literal: bool = True,
) -> str:
    """One ADS call site, every argument independently removable."""
    body = [
        "PROGRAM MAIN",
        "VAR",
        f"    {instance} : {fb_type};",
        "END_VAR",
        f"{instance}(",
        f"    NETID := {net_id},",
    ]
    if port is not None:
        body.append(f"    PORT := {port},")
    if symbol is not None:
        rendered = f"'{symbol}'" if symbol_literal else symbol
        body.append(f"    SYMBOL := {rendered},")
    body.append("    BUSY => bBusy);")
    return "\n".join(body) + "\n"


REMOTE_POU = "PROGRAM MAIN_B\nVAR\n    rActualSpeed : REAL;\nEND_VAR\n"

ECAT_MAPPING = (
    "PROGRAM IO_Bridge\n"
    "VAR\n"
    "    {attribute 'TcLinkTo' := 'TIID^Device 1 (EtherCAT)^EL6692^Data In'}\n"
    "    nBridgeIn AT %I* : UINT;\n"
    "END_VAR\n"
)


def gvl_scan(project: str, text: str) -> FileScan:
    file = f"{project}/GVLs/NVL_LineData.TcGVL"
    return FileScan(
        project=project,
        file=file,
        text=text,
        nodes=(file_node(project, file, text),),
    )


def netvar_scan(project: str, role: str | None) -> FileScan:
    return gvl_scan(project, netvar_gvl(role))


def pou_scan(project: str, file_name: str, unit: str, text: str) -> FileScan:
    file = f"{project}/POUs/{file_name}"
    return FileScan(
        project=project,
        file=file,
        text=text,
        nodes=(
            file_node(project, file, text),
            pou_node(project, file, unit, text),
        ),
    )


def ads_scan(project: str, text: str | None = None) -> FileScan:
    return pou_scan(project, "MAIN.TcPOU", "MAIN", text or ads_caller())


def remote_scan(project: str) -> FileScan:
    return pou_scan(project, "MAIN_B.TcPOU", "MAIN_B", REMOTE_POU)


def ecat_scan(project: str) -> FileScan:
    return pou_scan(project, "IO_Bridge.TcPOU", "IO_Bridge", ECAT_MAPPING)


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """An opened, schema-applied `GraphStore` over a `tmp_path` database."""
    graph = GraphStore(db_path=tmp_path / "graph.db")
    graph.open()
    graph.apply_schema()
    try:
        yield graph
    finally:
        graph.close()


def persist(store: GraphStore, scans: list[FileScan]) -> list[GraphEdge]:
    """Phase-1 nodes, then phase-2 edges — `0016` Q1's order, which the FK on
    `edges.src`/`edges.dst` makes mandatory rather than tidy."""
    store.upsert_nodes([node for scan in scans for node in scan.nodes])
    edges = build_network_edges(scans)
    store.upsert_edges(edges)
    return edges


# --- E1: one test per source ----------------------------------------------


def test_netvar_lists_pair_across_projects() -> None:
    """A publisher and a subscriber of the same list name, two projects."""
    scans = [
        netvar_scan(PROJECT_A, "Publisher"),
        netvar_scan(PROJECT_B, "Subscriber"),
    ]

    candidates = extract_netvar_exchanges(scans)

    assert len(candidates) == 2, "both ends of the exchange are emitted"
    by_direction = {c.details.direction: c for c in candidates}
    publisher = by_direction[NetworkDirection.PUBLISH]
    subscriber = by_direction[NetworkDirection.SUBSCRIBE]
    assert publisher.details.protocol is NetworkProtocol.NV
    assert publisher.details.peer_project == PROJECT_B
    assert subscriber.details.peer_project == PROJECT_A
    assert publisher.confidence == CONFIDENCE_EXACT, (
        "both endpoint ids are derived, not matched: `0016` Q9 rung 1"
    )
    assert publisher.src == scans[0].nodes[0].id
    assert publisher.dst == scans[1].nodes[0].id


def test_ads_literal_call_names_protocol_direction_and_peer() -> None:
    """A fully literal `ADSREAD` reaching a symbol in another project."""
    scans = [ads_scan(PROJECT_A), remote_scan(PROJECT_B)]

    references = scan_ads_references(scans[0])
    assert [r.net_id for r in references] == ["5.62.36.10.1.1"]
    assert [r.port for r in references] == ["851"]
    assert [r.symbol for r in references] == [REMOTE_SYMBOL]

    candidates = extract_ads_exchanges(scans)

    assert len(candidates) == 1
    details = candidates[0].details
    assert details.protocol is NetworkProtocol.ADS
    assert details.direction is NetworkDirection.READ
    assert details.peer_project == PROJECT_B
    assert candidates[0].src == scans[0].nodes[1].id, "the calling POU"
    assert candidates[0].dst == scans[1].nodes[1].id, (
        "the symbol path's leading segment owns the node: `0016` Q10 gives a "
        "variable no node of its own"
    )


def test_ads_direction_follows_the_function_block() -> None:
    """`ADSWRITE` writes and `ADSRDWRT` does both — W5-G's source table."""
    for fb_type, expected in (
        ("ADSREAD", NetworkDirection.READ),
        ("ADSWRITE", NetworkDirection.WRITE),
        ("ADSRDWRT", NetworkDirection.BIDIRECTIONAL),
    ):
        scans = [
            ads_scan(PROJECT_A, ads_caller(fb_type=fb_type)),
            remote_scan(PROJECT_B),
        ]

        candidates = extract_ads_exchanges(scans)

        assert [c.details.direction for c in candidates] == [expected], fb_type


def test_ethercat_link_mappings_pair_bidirectionally() -> None:
    """Two `TcLinkTo` mappings onto one bridge path, in two projects."""
    scans = [ecat_scan(PROJECT_A), ecat_scan(PROJECT_B)]

    candidates = extract_ecat_exchanges(scans)

    assert len(candidates) == 2
    assert {c.details.protocol for c in candidates} == {
        NetworkProtocol.ECAT_BRIDGE
    }
    assert {c.details.direction for c in candidates} == {
        NetworkDirection.BIDIRECTIONAL
    }
    assert {c.details.peer_project for c in candidates} == {PROJECT_A, PROJECT_B}


def test_every_emitted_edge_carries_complete_details() -> None:
    """E1's "complete or nothing", asserted over all three sources at once."""
    scans = [
        netvar_scan(PROJECT_A, "Publisher"),
        netvar_scan(PROJECT_B, "Subscriber"),
        ads_scan(PROJECT_A),
        remote_scan(PROJECT_B),
        ecat_scan(PROJECT_A),
        ecat_scan(PROJECT_B),
    ]

    edges = build_network_edges(scans)

    assert len(edges) == 5, "two NetVar ends, two bridge ends, one ADS caller"
    assert {edge.network_details.protocol for edge in edges if edge.network_details} == {
        NetworkProtocol.NV,
        NetworkProtocol.ECAT_BRIDGE,
        NetworkProtocol.ADS,
    }
    for edge in edges:
        assert edge.kind is EdgeKind.NETWORK_EXCHANGE
        assert edge.network_details is not None
        assert edge.network_details.protocol
        assert edge.network_details.direction
        assert edge.network_details.peer_project
        assert edge.evidence, "an edge names the source that produced it"


# --- E2: the iff invariant, in both directions ----------------------------


def test_network_exchange_edge_without_details_is_refused() -> None:
    """First direction of the frozen iff rule on `GraphEdge`."""
    with pytest.raises(ValidationError, match="require network_details"):
        GraphEdge(
            src="plc:pou:a",
            dst="plc:pou:b",
            kind=EdgeKind.NETWORK_EXCHANGE,
            confidence=CONFIDENCE_EXACT,
            evidence=[],
        )


def test_details_on_a_non_network_edge_is_refused() -> None:
    """Second direction: details on a `calls` edge means a mislabelled kind."""
    with pytest.raises(ValidationError, match="only valid on network_exchange"):
        GraphEdge(
            src="plc:pou:a",
            dst="plc:pou:b",
            kind=EdgeKind.CALLS,
            confidence=CONFIDENCE_EXACT,
            evidence=[],
            network_details=NetworkDetails(
                protocol=NetworkProtocol.NV,
                direction=NetworkDirection.PUBLISH,
                peer_project=PROJECT_B,
            ),
        )


# --- E3: a non-literal ADS target is silent -------------------------------


def test_non_literal_ads_target_yields_no_edge_and_no_warning(
    store: GraphStore,
) -> None:
    """A variable NetID is not an edge, and not a warning either.

    `0016` Q10 treats unresolvable references exactly this way: dropped in
    silence, because they are the expected majority in a partial ingest and
    a warning each would flood `ingest_warnings` and make acceptance
    criteria 2 and 6 unfalsifiable. The absence is asserted at the
    persistence layer, not merely inferred from an empty return.
    """
    scans = [
        ads_scan(PROJECT_A, ads_caller(net_id="sTargetNetId")),
        remote_scan(PROJECT_B),
    ]

    assert scan_ads_references(scans[0]) == []
    assert extract_ads_exchanges(scans) == []

    edges = persist(store, scans)

    assert edges == []
    with contextlib.closing(sqlite3.connect(str(store.db_path))) as conn:
        assert (
            conn.execute("SELECT COUNT(*) FROM ingest_warnings").fetchone()[0] == 0
        )
        assert conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0] == 0


def test_a_missing_literal_argument_yields_nothing() -> None:
    """All three of NetID, port and symbol are required, or there is no call."""
    for label, caller in (
        ("no port", ads_caller(port=None)),
        ("no symbol", ads_caller(symbol=None)),
        ("variable port", ads_caller(port="nPort")),
        ("variable symbol", ads_caller(symbol="sSymbolName", symbol_literal=False)),
    ):
        scans = [ads_scan(PROJECT_A, caller), remote_scan(PROJECT_B)]

        assert scan_ads_references(scans[0]) == [], label
        assert extract_ads_exchanges(scans) == [], label


def test_a_commented_out_ads_call_is_not_a_reference() -> None:
    """Comments are masked; string literals are not — the inverse of the
    parser's policy, and the reason this module reads text at all."""
    live = ads_caller()
    commented = live.replace("fbRead(\n", "(* fbRead(\n").replace(
        "BUSY => bBusy);", "BUSY => bBusy); *)"
    )
    scans = [ads_scan(PROJECT_A, commented), remote_scan(PROJECT_B)]

    assert scan_ads_references(scans[0]) == []
    assert extract_ads_exchanges(scans) == []
    assert "'5.62.36.10.1.1'" in mask_comments(live), (
        "masking must preserve the literals this module exists to read"
    )


def test_an_ambiguous_ads_symbol_yields_nothing() -> None:
    """`0016` Q9: a rung finding two candidates stops the reference."""
    scans = [
        ads_scan(PROJECT_A),
        remote_scan(PROJECT_B),
        remote_scan("PlcProjectC"),
    ]

    assert extract_ads_exchanges(scans) == []


def test_a_netvar_pragma_without_a_role_yields_nothing() -> None:
    """A list with no role has no `NetworkDirection`, so it has no edge."""
    scan = netvar_scan(PROJECT_A, None)

    assert scan_netvar_lists(scan) == []
    assert extract_netvar_exchanges([scan, netvar_scan(PROJECT_B, "Subscriber")]) == []


def test_an_exchange_inside_one_project_is_not_a_network_edge() -> None:
    """§6's clause is about edges *between* controller projects."""
    publisher = netvar_scan(PROJECT_A, "Publisher")
    subscriber = FileScan(
        project=PROJECT_A,
        file=f"{PROJECT_A}/GVLs/Copy/NVL_LineData.TcGVL",
        text=netvar_gvl("Subscriber"),
        nodes=(
            file_node(
                PROJECT_A,
                f"{PROJECT_A}/GVLs/Copy/NVL_LineData.TcGVL",
                netvar_gvl("Subscriber"),
            ),
        ),
    )

    assert extract_netvar_exchanges([publisher, subscriber]) == []


# --- E4: the FK limitation, recorded rather than routed around ------------


def test_a_peer_outside_the_scan_set_yields_no_candidate() -> None:
    """The recorded limitation `F5` predicts.

    `edges.src`/`edges.dst` are `REFERENCES nodes(id) ON DELETE CASCADE`, so
    an edge naming a peer project absent from the graph cannot be written
    however much §6 would want it. Nothing here works around the FK: the
    peer's absence means there is no node to resolve against, so no
    candidate is produced in the first place.
    """
    scans = [ads_scan(PROJECT_A)]

    assert scan_ads_references(scans[0]), "the call itself is still literal"
    assert extract_ads_exchanges(scans) == []
    assert build_network_edges(scans) == []


def test_an_edge_to_a_missing_node_row_raises_graph_integrity_error(
    store: GraphStore,
) -> None:
    """The limitation's other half, at the storage layer.

    This is what phase 2 running before phase 1 would look like, and it is
    why `0016` Q1 makes the ordering mandatory rather than tidy.
    """
    scans = [
        netvar_scan(PROJECT_A, "Publisher"),
        netvar_scan(PROJECT_B, "Subscriber"),
    ]
    edges = build_network_edges(scans)
    store.upsert_nodes(list(scans[0].nodes))  # the peer's node is never written

    with pytest.raises(GraphIntegrityError):
        store.upsert_edges(edges)


# --- E5: the criterion-7 shape --------------------------------------------


def test_impact_query_names_the_remote_reader(store: GraphStore) -> None:
    """A symbol-rename impact query, walked inbound from the changed node.

    The full drill over real fixtures is `P13-J`; this is the unit proof of
    the mechanism.
    """
    caller = ads_scan(PROJECT_A)
    remote = remote_scan(PROJECT_B)
    persist(store, [caller, remote])
    changed_symbol = remote.nodes[1]

    result = store.subgraph(
        SubgraphRequest(
            seed_ids=(changed_symbol.id,),
            direction=TraversalDirection.INBOUND,
            edge_kinds=(EdgeKind.NETWORK_EXCHANGE,),
        )
    )

    readers = [node for node in result.nodes if node.id != changed_symbol.id]
    assert [node.project for node in readers] == [PROJECT_A]
    assert [node.name for node in readers] == ["MAIN"]
    assert len(result.edges) == 1
    assert result.edges[0].network_details is not None
    assert result.edges[0].network_details.peer_project == PROJECT_B


def test_criterion_seven_query_uses_the_partial_index(store: GraphStore) -> None:
    """The index is a contract, not decoration.

    `schema.py`'s `INDEX_PURPOSE` states `idx_edges_network_peer`'s reason as
    "acceptance criterion 7: partial index over network_exchange edges so
    'which remote project reads this symbol' is cheap". The query below is
    that question in the index's own shape, and the plan is asserted rather
    than assumed.
    """
    caller = ads_scan(PROJECT_A)
    remote = remote_scan(PROJECT_B)
    persist(store, [caller, remote])

    with contextlib.closing(sqlite3.connect(str(store.db_path))) as conn:
        plan = conn.execute(
            "EXPLAIN QUERY PLAN " + CRITERION_7_SQL, (PROJECT_B,)
        ).fetchall()
        rows = conn.execute(CRITERION_7_SQL, (PROJECT_B,)).fetchall()

    assert any(NETWORK_PEER_INDEX in str(step) for step in plan), plan
    assert [row[0] for row in rows] == [caller.nodes[1].id], (
        "the reader in the other project, found without touching the table"
    )


# --- merge onto the natural key -------------------------------------------


def test_two_directions_between_one_pair_merge_to_bidirectional(
    store: GraphStore,
) -> None:
    """`edges` admits one `network_exchange` row per node pair, so a read and
    a write between the same two nodes must collapse deterministically."""
    both = ads_caller() + ads_caller(fb_type="ADSWRITE", instance="fbWrite")
    scans = [ads_scan(PROJECT_A, both), remote_scan(PROJECT_B)]

    edges = persist(store, scans)

    assert len(edges) == 1
    assert edges[0].network_details is not None
    assert edges[0].network_details.direction is NetworkDirection.BIDIRECTIONAL
    assert len(edges[0].evidence) == 2, "the merge loses no span"


def test_ingest_order_does_not_change_the_graph() -> None:
    """Determinism, because ingest order is not part of the answer."""
    scans = [
        netvar_scan(PROJECT_A, "Publisher"),
        netvar_scan(PROJECT_B, "Subscriber"),
        ads_scan(PROJECT_A),
        remote_scan(PROJECT_B),
    ]

    forward = build_network_edges(scans)
    backward = build_network_edges(list(reversed(scans)))

    assert [edge.model_dump(mode="json") for edge in forward] == [
        edge.model_dump(mode="json") for edge in backward
    ]


def test_evidence_names_both_ends_of_a_declared_pair() -> None:
    """A NetVar edge's evidence points at the two declarations that made it."""
    scans = [
        netvar_scan(PROJECT_A, "Publisher"),
        netvar_scan(PROJECT_B, "Subscriber"),
    ]

    edges = build_network_edges(scans)

    assert edges
    for edge in edges:
        files = {reference.file for reference in edge.evidence}
        assert files == {scans[0].file, scans[1].file}
        assert all(isinstance(ref, EvidenceRef) for ref in edge.evidence)
