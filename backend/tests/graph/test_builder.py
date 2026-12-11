"""`builder.py` — the two-phase engine (`0016`) and the `0024` amendments.

Proof obligations carried here, by record:

- `0016` Q4 — re-index one file alone; another file's inbound edge survives.
- `0016` Q5 / `0024` Q5.3 — the alias round trip: capture, re-index,
  re-point, resolve again; and the vanished-target warning branch.
- `0016` Q8 — absolute `node.file` / `warning.file` refused by the builder.
- `0016` Q9 — ambiguity emits no edge and warns with the candidate count.
- `0016` Q10 — duplicate references collapse onto one edge, both spans kept;
  FB-instance calls yield no edge even when a name collision invites one.
- `0024` Q5.1/Q5.2 — `aliases_for_file` scoping and canonicalization.
- `0024` Q5.4–Q5.7 — `append_warnings` persistence, empty-list no-op,
  absolute-path refusal, wipe-on-reindex.
- `0025` Q5.1/Q5.4 — Q10's falsifiable prediction (FB_Pump alone →
  5 `declares`, 0 phase-2 edges), through the real parser.
- `0025` Q5.2 — a `reads`/`writes` self-reference emits no edge and no
  warning; Q5.3 — a `calls` self-edge survives.

The `0016` Q2 obligation (real parser output through `index_file`) lives in
`test_builder_seam.py`. Q10's prediction was checked by an evidence probe and
not asserted here while the record was under amendment: it failed on
observation, and `0016` says a differing observation amends the record rather
than loosening a test. `0025` supplied the missing rule and **restated the
prediction verbatim** (Q3), so it is now a committed test below.

Fixture style mirrors `test_store.py`: pure builders, no `self`, `tmp_path`
databases only.
"""

from __future__ import annotations

import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Iterator

import pytest

from backend.app.graph.builder import (
    BuildResult,
    ProjectTooLargeError,
    UnresolvedReference,
    WARN_ALIAS_TARGET_MISSING,
    build_file,
    resolve_references,
)
from backend.app.graph.identity import WARN_REFERENCE_AMBIGUOUS
from backend.app.graph.models import (
    CONFIDENCE_ALIAS,
    CONFIDENCE_NORMALIZED,
    Domain,
    EdgeKind,
    GraphNode,
    NodeKind,
    Span,
)
from backend.app.graph.store import (
    AbsolutePathRejectedError,
    AliasRow,
    GraphStore,
    MAX_QUERY_LIMIT,
)
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
)
from backend.app.parsers.st_parser import StructuredTextParser

# `0025` Q5.1's fixture. Repository-relative and handed to the parser
# unresolved: `derive_node_id` (frozen) folds the path string into every node
# id, so an absolute path makes every id machine-dependent (DEF-18, `0013`).
# Same fixture and same constant as `test_builder_seam.py`.
REPO_ROOT = Path(__file__).resolve().parents[3]
FB_PUMP = Path("testdata/st/FB_Pump.TcPOU")
FB_PUMP_DECLARES_EDGE_COUNT = 5

# --- Fixture builders (no `self`; pure construction) -----------------------


def node(
    node_id: str,
    *,
    file: str = "plc/a.st",
    project: str = "P",
    name: str | None = None,
    kind: NodeKind = NodeKind.POU,
    domain: Domain = Domain.PLC,
    attrs: dict[str, Any] | None = None,
    line: int = 1,
) -> GraphNode:
    """A minimal, valid `GraphNode` keyed by `node_id`."""
    return GraphNode(
        id=node_id,
        kind=kind,
        name=name if name is not None else node_id,
        domain=domain,
        project=project,
        file=file,
        span=Span(start_line=line, start_col=0, end_line=line, end_col=5),
        attrs=attrs if attrs is not None else {},
    )


def entry(text: str, *, line: int = 1) -> dict[str, Any]:
    """One deferred-reference `attrs` entry in the `0016` Q2 shape."""
    return {
        "text": text,
        "span": {"start_line": line, "start_col": 0, "end_line": line, "end_col": 5},
    }


def parser_result(
    source_file: str,
    *,
    nodes: list[GraphNode] | None = None,
    warnings: list[ParserWarning] | None = None,
) -> ParserResult:
    """A minimal, valid `ParserResult` for `source_file` (no local edges)."""
    return ParserResult(
        source_file=source_file,
        nodes=nodes if nodes is not None else [],
        edges=[],
        warnings=warnings if warnings is not None else [],
        stage=DegradationStage.STRUCTURED,
        content_hash=hashlib.sha256(source_file.encode("utf-8")).hexdigest(),
        parser_name="test_parser",
        parser_version="1",
    )


def warning(
    file: str,
    *,
    code: str = WARN_ALIAS_TARGET_MISSING,
    message: str = "test warning",
) -> ParserWarning:
    """A minimal builder-shaped warning (`0024` Q2: stage is STRUCTURED)."""
    return ParserWarning(
        code=code,
        message=message,
        file=file,
        span=None,
        stage=DegradationStage.STRUCTURED,
    )


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[GraphStore]:
    """An opened, schema-applied `GraphStore` over a `tmp_path` database."""
    s = GraphStore(db_path=tmp_path / "graph.db")
    s.open()
    s.apply_schema()
    try:
        yield s
    finally:
        s.close()


def ingest(
    store: GraphStore, results: list[ParserResult], project: str = "P"
) -> list[ParserWarning]:
    """The two-phase pipeline exactly as `0016` Q1 orders it.

    Capture aliases before phase 1 deletes them (`0016` Q5), phase 1 through
    `index_file` per file, phase 2 once per ingest set. This is the seam
    P1-F's ingest caller will wire; tests drive it directly.
    """
    captured = {r.source_file: store.aliases_for_file(r.source_file) for r in results}
    build_results = [build_file(r, project) for r in results]
    for r in results:
        store.index_file(r, project)
    return resolve_references(
        store,
        build_results,
        [r.source_file for r in results],
        captured,
    )


def edge_rows(store: GraphStore) -> list[tuple[str, str, str, float]]:
    """Every `(src, dst, kind, confidence)` edge row, read directly.

    `closing(...)` because sqlite3's `with conn` manages transactions, not
    closure — a leaked handle keeps the file locked on Windows.
    """
    with closing(sqlite3.connect(str(store.db_path))) as conn:
        return [
            (row[0], row[1], row[2], row[3])
            for row in conn.execute(
                "SELECT src, dst, kind, confidence FROM edges ORDER BY src, dst, kind"
            )
        ]


def warning_rows(store: GraphStore) -> list[tuple[str, str]]:
    """Every `(file, code)` ingest-warning row — the shape criteria 2/6 count."""
    with closing(sqlite3.connect(str(store.db_path))) as conn:
        return [
            (row[0], row[1])
            for row in conn.execute(
                "SELECT file, code FROM ingest_warnings ORDER BY file, code"
            )
        ]


# --- `0016` Q8: the builder refuses absolute paths -------------------------


def test_build_file_refuses_absolute_node_file() -> None:
    result = parser_result(
        "plc/a.st", nodes=[node("a1", file="C:/Users/anyone/plc/a.st")]
    )
    with pytest.raises(AbsolutePathRejectedError):
        build_file(result, "P")


def test_build_file_refuses_posix_absolute_warning_file() -> None:
    result = parser_result(
        "plc/a.st", warnings=[warning("/abs/plc/a.st")]
    )
    with pytest.raises(AbsolutePathRejectedError):
        build_file(result, "P")


# --- Phase 1: the harvest ---------------------------------------------------


def test_build_file_harvests_calls_reads_writes_and_passes_nodes_through() -> None:
    n = node(
        "a1",
        attrs={
            "calls": [entry("FB_B", line=3)],
            "reads": [entry("Motor_Speed", line=4), entry("a + b", line=5)],
            "writes": [entry("THIS^.bDone", line=6), entry("aBuffer[1]", line=7)],
            "vars": [entry("localVar")],
            "pragmas": [entry("{attribute 'hide'}")],
        },
    )
    result = parser_result("plc/a.st", nodes=[n])

    built = build_file(result, "P")

    assert built.nodes == [n]
    assert built.edges == []
    assert built.warnings == []
    harvested = {(r.text, r.kind) for r in built.unresolved}
    # Multi-token reads and bracketed writes were never reference claims
    # (`0016` Q10); `THIS^.bDone` is judged by its stripped member path.
    assert harvested == {
        ("FB_B", EdgeKind.CALLS),
        ("Motor_Speed", EdgeKind.READS),
        ("THIS^.bDone", EdgeKind.WRITES),
    }
    for ref in built.unresolved:
        assert ref.src_node_id == "a1"
        assert ref.domain is Domain.PLC
        assert ref.file == "plc/a.st"
        assert ref.span.start_line >= 1


def test_fb_instance_call_yields_no_edge_even_on_a_name_collision(
    store: GraphStore,
) -> None:
    """`0016` Q10 rule 2: instances resolve to their type, never by name.

    `tonRun : TON` plus `tonRun()` must not resolve to some unrelated node
    that happens to be named `tonRun` — the call targets `TON`'s body, and
    no node exists for a standard-library FB in W5.
    """
    caller = node(
        "a1",
        attrs={
            # The real parser's entry text is the declaration as written.
            "std_fb_instances": [entry("tonRun : TON")],
            "calls": [entry("tonRun", line=2)],
        },
    )
    impostor = node("t1", file="plc/t.st", name="tonRun")

    warnings = ingest(
        store,
        [
            parser_result("plc/a.st", nodes=[caller]),
            parser_result("plc/t.st", nodes=[impostor]),
        ],
    )

    assert warnings == []
    assert edge_rows(store) == []


# --- `0016` Q4: dependents' inbound edges are re-derived --------------------


def test_reindexing_one_file_alone_rederives_another_files_inbound_edge(
    store: GraphStore,
) -> None:
    """Probe 1's scenario: the edge the cascade destroyed comes back."""
    target = node("a1", file="plc/a.st", name="FB_A")
    caller = node(
        "b1", file="plc/b.st", name="FB_B", attrs={"calls": [entry("FB_A")]}
    )
    result_a = parser_result("plc/a.st", nodes=[target])
    result_b = parser_result("plc/b.st", nodes=[caller])

    ingest(store, [result_a, result_b])
    assert ("b1", "a1", "calls", CONFIDENCE_NORMALIZED) in edge_rows(store)

    ingest(store, [result_a])  # re-index `plc/a.st` alone

    assert ("b1", "a1", "calls", CONFIDENCE_NORMALIZED) in edge_rows(store), (
        "the inbound edge owned by plc/b.st did not survive plc/a.st's "
        "re-index — `0016` Q4's re-derivation is missing"
    )


def test_outbound_edges_of_the_reindexed_file_are_rederived_too(
    store: GraphStore,
) -> None:
    """A re-indexed file's own outbound edges are cascaded and re-derived."""
    target = node("a1", file="plc/a.st", name="FB_A")
    caller = node(
        "b1", file="plc/b.st", name="FB_B", attrs={"calls": [entry("FB_A")]}
    )
    result_a = parser_result("plc/a.st", nodes=[target])
    result_b = parser_result("plc/b.st", nodes=[caller])

    ingest(store, [result_a, result_b])
    ingest(store, [result_b])  # re-index the *referencing* file alone

    assert ("b1", "a1", "calls", CONFIDENCE_NORMALIZED) in edge_rows(store)


# --- `0016` Q5 / `0024` Q5.3: the alias round trip --------------------------


def test_alias_round_trip_capture_reindex_repoint_resolve(
    store: GraphStore,
) -> None:
    """Capture → re-index → re-point → `lookup_by_alias` resolves again."""
    result_v1 = parser_result(
        "plc/a.st", nodes=[node("a1", name="Motor_Speed")]
    )
    ingest(store, [result_v1])
    store.upsert_alias("MotorSpeed", Domain.PLC, "a1", "user")

    # Re-parse hands back a new node id for the same member.
    result_v2 = parser_result(
        "plc/a.st", nodes=[node("a1_v2", name="Motor_Speed")]
    )
    warnings = ingest(store, [result_v2])

    assert warnings == []
    assert store.lookup_by_alias("MotorSpeed", Domain.PLC) == "a1_v2"


def test_alias_with_vanished_target_warns_and_is_not_repointed(
    store: GraphStore,
) -> None:
    result_v1 = parser_result(
        "plc/a.st", nodes=[node("a1", name="Motor_Speed")]
    )
    ingest(store, [result_v1])
    store.upsert_alias("MotorSpeed", Domain.PLC, "a1", "user")

    # The member the alias bound to is gone from the new parse.
    result_v2 = parser_result("plc/a.st", nodes=[node("x1", name="Unrelated")])
    warnings = ingest(store, [result_v2])

    assert [w.code for w in warnings] == [WARN_ALIAS_TARGET_MISSING]
    assert "MotorSpeed" in warnings[0].message
    assert warnings[0].file == "plc/a.st"
    assert warnings[0].stage is DegradationStage.STRUCTURED
    assert store.lookup_by_alias("MotorSpeed", Domain.PLC) is None


def test_rung_3_edge_survives_reindex_because_repoint_runs_first(
    store: GraphStore,
) -> None:
    """An edge resolvable only through a user alias outlives a re-index.

    Pins phase 2's internal order: aliases are re-pointed before references
    resolve, so rung 3 sees the restored row. Were the order reversed, the
    dependents pass would find nothing and the edge would silently vanish —
    the exact class of loss Q4/Q5 exist to prevent.
    """
    target = node("a1", file="plc/a.st", name="PumpDrive")
    caller = node(
        "b1", file="plc/b.st", name="FB_B", attrs={"calls": [entry("MotorSpeed")]}
    )
    result_a = parser_result("plc/a.st", nodes=[target])
    result_b = parser_result("plc/b.st", nodes=[caller])

    ingest(store, [result_a])
    store.upsert_alias("MotorSpeed", Domain.PLC, "a1", "user")
    ingest(store, [result_b])
    assert ("b1", "a1", "calls", CONFIDENCE_ALIAS) in edge_rows(store)

    warnings = ingest(store, [result_a])  # re-index the alias's target file

    assert warnings == []
    assert store.lookup_by_alias("MotorSpeed", Domain.PLC) == "a1"
    assert ("b1", "a1", "calls", CONFIDENCE_ALIAS) in edge_rows(store)


# --- `0016` Q9: ambiguity ---------------------------------------------------


def test_ambiguous_reference_emits_no_edge_and_warns_with_count(
    store: GraphStore,
) -> None:
    """`Motor_Speed` vs `motorspeed` — the by-design rung-2 collision."""
    colliding = parser_result(
        "plc/a.st",
        nodes=[
            node("a1", name="Motor_Speed"),
            node("a2", name="motorspeed", line=2),
        ],
    )
    reader = parser_result(
        "plc/b.st",
        nodes=[
            node(
                "b1",
                file="plc/b.st",
                name="FB_B",
                attrs={"reads": [entry("MotorSpeed", line=9)]},
            )
        ],
    )

    warnings = ingest(store, [colliding, reader])

    assert edge_rows(store) == []
    assert [w.code for w in warnings] == [WARN_REFERENCE_AMBIGUOUS]
    assert "2" in warnings[0].message
    assert warnings[0].file == "plc/b.st"
    assert warnings[0].span is not None and warnings[0].span.start_line == 9


def test_dependents_pass_appends_no_warnings_for_unchanged_files(
    store: GraphStore,
) -> None:
    """Pins the in-flight choice `resolve_references` documents.

    A warning describes one resolution run over one version of its own file
    (`0024` Q3's wipe-on-reindex lifecycle). If the dependents pass warned,
    every re-index of `plc/a.st` would append `plc/b.st`'s ambiguity again —
    `append_warnings` never deletes — flooding `ingest_warnings` with
    duplicates for a file nobody re-ingested.
    """
    colliding = parser_result(
        "plc/a.st",
        nodes=[
            node("a1", name="Motor_Speed"),
            node("a2", name="motorspeed", line=2),
        ],
    )
    reader = parser_result(
        "plc/b.st",
        nodes=[
            node(
                "b1",
                file="plc/b.st",
                name="FB_B",
                attrs={"reads": [entry("MotorSpeed")]},
            )
        ],
    )
    first = ingest(store, [colliding, reader])
    assert [w.code for w in first] == [WARN_REFERENCE_AMBIGUOUS]

    second = ingest(store, [colliding])  # re-index only the colliding file

    assert second == []


# --- `0016` Q10: duplicates and cross-domain mechanism ----------------------


def test_duplicate_references_collapse_onto_one_edge_with_both_spans(
    store: GraphStore,
) -> None:
    target = node("a1", file="plc/a.st", name="FB_A")
    caller = node(
        "b1",
        file="plc/b.st",
        name="FB_B",
        attrs={"calls": [entry("FB_A", line=3), entry("FB_A", line=8)]},
    )

    ingest(
        store,
        [
            parser_result("plc/a.st", nodes=[target]),
            parser_result("plc/b.st", nodes=[caller]),
        ],
    )

    assert edge_rows(store) == [("b1", "a1", "calls", CONFIDENCE_NORMALIZED)]
    with closing(sqlite3.connect(str(store.db_path))) as conn:
        evidence_json = conn.execute(
            "SELECT evidence_json FROM edges WHERE src = 'b1'"
        ).fetchone()[0]
    assert evidence_json.count('"start_line"') == 2, (
        "both occurrences' spans must be retained on the collapsed edge"
    )


def test_hand_built_tag_bind_reference_resolves_cross_domain(
    store: GraphStore,
) -> None:
    """The routing mechanism is domain-agnostic (brief, scope boundary).

    No HMI parser exists until W6-C, so the `tag_bind` leg is driven by a
    hand-built reference — legitimate, because phase 2's input contract is
    `UnresolvedReference`, not a parser. The reference lives on an HMI node
    and resolves in the PLC domain, exactly the HMI-tag → PLC-symbol shape.
    """
    tag = node(
        "h1",
        file="hmi/tags.csv",
        name="TT_101",
        kind=NodeKind.HMI_TAG,
        domain=Domain.HMI,
    )
    symbol = node("a1", file="plc/a.st", name="Motor_Speed")
    store.index_file(parser_result("hmi/tags.csv", nodes=[tag]), "P")
    store.index_file(parser_result("plc/a.st", nodes=[symbol]), "P")

    hand_built = BuildResult(
        nodes=[tag],
        edges=[],
        unresolved=[
            UnresolvedReference(
                text="MotorSpeed",
                span=Span(start_line=12, start_col=0, end_line=12, end_col=9),
                src_node_id="h1",
                kind=EdgeKind.TAG_BIND,
                domain=Domain.PLC,
                file="hmi/tags.csv",
            )
        ],
        warnings=[],
    )
    warnings = resolve_references(
        store, [hand_built], ["hmi/tags.csv", "plc/a.st"], None
    )

    assert warnings == []
    assert edge_rows(store) == [("h1", "a1", "tag_bind", CONFIDENCE_NORMALIZED)]


def test_project_overflowing_one_query_page_is_refused(store: GraphStore) -> None:
    """Resolving against a silently truncated candidate set emits wrong
    edges; the builder refuses loudly instead (documented on
    `ProjectTooLargeError`)."""
    store.upsert_nodes(
        [node(f"n{i}", name=f"N_{i}") for i in range(MAX_QUERY_LIMIT + 1)]
    )
    # The scope is derived from the ingest set's nodes; one project-"P" node
    # in a hand-built BuildResult keys the enumeration.
    seed = BuildResult(nodes=[node("seed")], edges=[], unresolved=[], warnings=[])

    with pytest.raises(ProjectTooLargeError):
        resolve_references(store, [seed], [], None)


# --- `0025` Q1: the ST return-value idiom emits no edge ---------------------


def test_fb_pump_alone_yields_five_declares_and_no_phase_2_edges(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0025` Q5.1 and Q5.4 — `0016` Q10's prediction, as a committed test.

    Real `StructuredTextParser` output through the real two-phase pipeline,
    never a hand-built `ParserResult` — the DEF-23 discipline `0016` Q2
    established. This is the assertion the halt at brief 3.5 was called
    over: before `0025`'s rule the fixture emitted one phase-2 edge,
    `writes Run -> Run` at 0.8, ST's way of spelling *return `TRUE`*.

    The two phases are spelled out rather than driven through `ingest()`
    because the claim is about the phase boundary itself: every edge in the
    store before `resolve_references` runs is phase 1's, and anything the
    call adds is phase 2's. Asserting the `declares` half here (Q5.4) pins
    the phase-1 path too, so a guard misplaced upstream of `_merge` fails
    this test instead of passing it quietly.
    """
    monkeypatch.chdir(REPO_ROOT)
    result = StructuredTextParser().parse(FB_PUMP)

    captured = {result.source_file: store.aliases_for_file(result.source_file)}
    built = build_file(result, "P")
    store.index_file(result, "P")
    phase_1 = edge_rows(store)
    warnings = resolve_references(store, [built], [result.source_file], captured)
    phase_2 = [row for row in edge_rows(store) if row not in phase_1]

    assert [row for row in phase_1 if row[2] != "declares"] == []
    assert len(phase_1) == FB_PUMP_DECLARES_EDGE_COUNT, (
        f"phase 1 emitted {len(phase_1)} edges, not "
        f"{FB_PUMP_DECLARES_EDGE_COUNT} `declares` — the prediction is "
        "about a graph phase 1 no longer produces"
    )
    assert phase_2 == [], (
        f"`0016` Q10 predicts zero phase-2 edges; got {phase_2}. `0025` Q3 "
        "restates that prediction verbatim, so a non-empty result means the "
        "Q1 guard is wrong or `0025` is — halt, do not loosen this test"
    )
    assert warnings == []


def test_reads_writes_self_reference_emits_no_edge_and_no_warning(
    store: GraphStore,
) -> None:
    """`0025` Q5.2 — the exclusion excludes, and it is what excludes.

    `control` carries the same reference text against the same target, so a
    run where `Run` had simply stopped resolving for an unrelated reason
    fails on the missing control edge rather than passing on the absent
    self-edge — the false pass Q5.2 names. Both kinds the rule is scoped to
    (`0025` Q2) are exercised.

    The no-warning half is asserted on `resolve_references`' return value,
    because that is where a builder warning appears: phase 2 returns
    warnings and never persists them, the ingest caller appends them
    (`0024` Q3). The table is checked as well, since `index_file` does
    write parser warnings there.
    """
    subject = node(
        "a1",
        file="plc/a.st",
        name="Run",
        attrs={
            "reads": [entry("Run", line=2)],
            "writes": [entry("Run", line=3)],
        },
    )
    control = node(
        "b1",
        file="plc/b.st",
        name="FB_B",
        attrs={"writes": [entry("Run", line=4)]},
    )

    warnings = ingest(
        store,
        [
            parser_result("plc/a.st", nodes=[subject]),
            parser_result("plc/b.st", nodes=[control]),
        ],
    )

    assert edge_rows(store) == [("b1", "a1", "writes", CONFIDENCE_NORMALIZED)], (
        "the self-reference must emit no edge while the identical reference "
        "from another node still resolves"
    )
    assert warnings == []
    assert warning_rows(store) == []


def test_calls_self_edge_survives_because_recursion_is_a_real_fact(
    store: GraphStore,
) -> None:
    """`0025` Q5.3 — `calls` is outside the rule, pinned by construction.

    Probe 7 found no recursive call anywhere in `testdata/project`, so the
    corpus cannot witness this and its silence must not be mistaken for a
    decision. A later session that reads "self-edges are noise" and widens
    the rule past `reads`/`writes` fails here.
    """
    recursive = node(
        "a1",
        file="plc/a.st",
        name="FB_A",
        attrs={"calls": [entry("FB_A", line=2)]},
    )

    warnings = ingest(store, [parser_result("plc/a.st", nodes=[recursive])])

    assert warnings == []
    assert edge_rows(store) == [("a1", "a1", "calls", CONFIDENCE_NORMALIZED)]


# --- `0024` Q5.1/Q5.2: `aliases_for_file` -----------------------------------


def test_aliases_for_file_returns_only_that_files_rows(store: GraphStore) -> None:
    store.index_file(parser_result("plc/a.st", nodes=[node("a1")]), "P")
    store.index_file(
        parser_result("plc/b.st", nodes=[node("b1", file="plc/b.st")]), "P"
    )
    store.index_file(
        parser_result("plc/c.st", nodes=[node("c1", file="plc/c.st")]), "P"
    )
    store.upsert_alias("AliasA", Domain.PLC, "a1", "user")
    store.upsert_alias("AliasB", Domain.PLC, "b1", "user")

    assert store.aliases_for_file("plc/a.st") == [
        AliasRow(alias="AliasA", domain=Domain.PLC, node_id="a1", source="user")
    ]
    assert store.aliases_for_file("plc/c.st") == []  # indexed, no aliases
    assert store.aliases_for_file("plc/never.st") == []  # never indexed


def test_aliases_for_file_canonicalizes_its_argument(store: GraphStore) -> None:
    store.index_file(parser_result("plc/a.st", nodes=[node("a1")]), "P")
    store.upsert_alias("AliasA", Domain.PLC, "a1", "user")

    assert store.aliases_for_file("./plc/a.st") == store.aliases_for_file("plc/a.st")
    assert store.aliases_for_file("./plc/a.st") != []


# --- `0024` Q5.4–Q5.7: `append_warnings` ------------------------------------


def test_append_warnings_persists_rows_queryable_by_file_and_code(
    store: GraphStore,
) -> None:
    store.index_file(parser_result("plc/a.st", nodes=[node("a1")]), "P")

    written = store.append_warnings(
        [
            warning("plc/a.st"),
            warning("plc/a.st", code=WARN_REFERENCE_AMBIGUOUS),
        ]
    )

    assert written == 2
    assert warning_rows(store) == [
        ("plc/a.st", WARN_ALIAS_TARGET_MISSING),
        ("plc/a.st", WARN_REFERENCE_AMBIGUOUS),
    ]


def test_append_warnings_empty_list_writes_nothing_and_needs_no_writer(
    tmp_path: Path,
) -> None:
    """`0024` Q5.5, mirrored on `upsert_edges`: the empty batch returns 0
    before the writer connection is even required — proven on a store whose
    `open()` never ran, where any transaction attempt would raise."""
    never_opened = GraphStore(db_path=tmp_path / "unopened.db")

    assert never_opened.append_warnings([]) == 0


def test_append_warnings_refuses_absolute_file_before_writing_any_row(
    store: GraphStore,
) -> None:
    store.index_file(parser_result("plc/a.st", nodes=[node("a1")]), "P")

    with pytest.raises(AbsolutePathRejectedError):
        store.append_warnings(
            [warning("plc/a.st"), warning("C:/Users/anyone/plc/a.st")]
        )

    assert warning_rows(store) == [], (
        "the batch must be refused whole, before any row is written"
    )


def test_appended_warning_is_wiped_by_its_files_next_index(
    store: GraphStore,
) -> None:
    """`0024` probe 3 as a test: regenerate-per-ingest, pinned."""
    result = parser_result("plc/a.st", nodes=[node("a1")])
    store.index_file(result, "P")
    store.append_warnings([warning("plc/a.st")])
    assert warning_rows(store) == [("plc/a.st", WARN_ALIAS_TARGET_MISSING)]

    store.index_file(result, "P")  # the file's next `index_file`

    assert warning_rows(store) == []
