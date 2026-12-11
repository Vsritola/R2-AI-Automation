"""The parser/store seam — DEF-23, decision `0016` Q2.

This module exists because nothing in the tree crossed the seam between a
real parser and a real store. `test_store.py` only ever passes `attrs={}`
(its sole `attrs` occurrence) and `test_st_parser.py` compares
`model_dump(mode="json")`, which converts a `Span` to a dict *before* the
comparison — so both suites' fixtures hid DEF-23 from both sides, and the
first thing to break would have been W5-F itself.

Every test here hands **real `StructuredTextParser` output** — never a
hand-built `ParserResult` — to a real, `tmp_path`-backed `GraphStore`. That
is the binding proof obligation `0016` Q2 places on W5-F: "a fix without
that test is not a fix." No test may create or touch a database anywhere in
the working tree.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

import pytest

from backend.app.graph.models import EdgeKind, Span
from backend.app.graph.store import GraphQuery, GraphStore, SubgraphRequest
from backend.app.parsers.st_parser import StructuredTextParser

# Repository-relative, handed to the parser relative and never resolved:
# `derive_node_id` (frozen) folds the path string into every node id, so an
# absolute path makes every id machine-dependent (DEF-18, decision `0013`).
REPO_ROOT = Path(__file__).resolve().parents[3]
FB_PUMP = Path("testdata/st/FB_Pump.TcPOU")
SAMPLE = Path("testdata/st/Sample.st")

# `0016` Q10's live inputs, from the W5-E probe on this fixture.
FB_PUMP_NODE_COUNT = 6
FB_PUMP_DECLARES_EDGE_COUNT = 5

# The deferred-reference `attrs` keys `0012` W3-D1 defers and `0016` Q2
# re-shapes: every entry is `{"text": str, "span": {...}}`.
DEFERRED_ENTRY_KEYS = (
    "pragmas",
    "direct_addresses",
    "std_fb_instances",
    "vars",
    "calls",
    "reads",
    "writes",
)


@pytest.fixture(autouse=True)
def _run_from_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pin the working directory so the relative fixture paths resolve."""
    monkeypatch.chdir(REPO_ROOT)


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


def _deferred_entries(attrs: dict[str, Any]) -> Iterator[tuple[str, Any]]:
    """Every `{text, span}` entry on one node's `attrs`, by key."""
    for key in DEFERRED_ENTRY_KEYS:
        for entry in attrs.get(key, []):
            yield key, entry


def test_real_parser_output_persists_through_index_file(store: GraphStore) -> None:
    """DEF-23 / `0016` Q2: the binding proof obligation on W5-F.

    Before the Q2 fix this raised
    `TypeError: Object of type Span is not JSON serializable` and persisted
    0 rows (the transaction rolled back correctly — the store's atomicity
    was never at fault).
    """
    result = StructuredTextParser().parse(FB_PUMP)

    store.index_file(result, project="P")

    persisted = store.query(GraphQuery(files=(FB_PUMP.as_posix(),)))
    assert len(persisted.nodes) == FB_PUMP_NODE_COUNT, (
        "real parser output did not persist: "
        f"expected {FB_PUMP_NODE_COUNT} nodes, got {len(persisted.nodes)}"
    )


def test_parser_attrs_are_json_serializable(store: GraphStore) -> None:
    """`0016` Q2: every `attrs` value a parser emits is JSON-primitive.

    Asserted against the parser directly as well as through the store, so a
    regression names the producer rather than only the seam.
    """
    result = StructuredTextParser().parse(FB_PUMP)

    for node in result.nodes:
        # The exact call `store._execute_node_upserts` makes.
        json.dumps(node.attrs)

    entries = [
        entry for node in result.nodes for _, entry in _deferred_entries(node.attrs)
    ]
    assert entries, "fixture produced no deferred-reference entries to check"
    for entry in entries:
        assert isinstance(
            entry["span"], dict
        ), f"attrs span must be a JSON object, got {type(entry['span']).__name__}"
        assert not isinstance(entry["text"], Span)


def test_attrs_round_trip_unchanged_through_sqlite(store: GraphStore) -> None:
    """`0016` Q2: what round-trips through SQLite matches what went in.

    This is the property the rejected "store gains a pydantic-aware encoder"
    option would have broken — `json.dumps` accepting a `Span` while
    `json.loads` returned a `dict` means `_node_from_row` hands callers a
    different shape than `index_file` received.
    """
    result = StructuredTextParser().parse(FB_PUMP)
    before = {node.id: node.attrs for node in result.nodes}

    store.index_file(result, project="P")

    persisted = store.query(GraphQuery(files=(FB_PUMP.as_posix(),)))
    assert persisted.nodes
    for node in persisted.nodes:
        assert node.attrs == before[node.id]


def test_attrs_span_reconstructs_as_a_span_model(store: GraphStore) -> None:
    """`0016` Q2: "`builder.py` ... may reconstruct `Span(**entry["span"])`".

    The dict shape is frozen by that sentence — four integer keys, no extras
    (`Span` forbids extras) — so this asserts the shape the builder is
    entitled to rely on, after a real round trip through SQLite.
    """
    result = StructuredTextParser().parse(FB_PUMP)
    store.index_file(result, project="P")

    persisted = store.query(GraphQuery(files=(FB_PUMP.as_posix(),)))
    reconstructed = 0
    for node in persisted.nodes:
        for _, entry in _deferred_entries(node.attrs):
            span = Span(**entry["span"])
            assert span.start_line >= 1
            reconstructed += 1
    assert reconstructed, "no deferred entry survived the round trip"


def test_real_parser_edges_persist_and_are_traversable(store: GraphStore) -> None:
    """The seam carries edges as well as nodes.

    `0016` Q10 records this fixture's 5 `declares` edges; a seam that
    persisted nodes but silently dropped edges would still be broken.
    """
    result = StructuredTextParser().parse(FB_PUMP)
    store.index_file(result, project="P")

    declares = [e for e in result.edges if e.kind is EdgeKind.DECLARES]
    assert len(declares) == FB_PUMP_DECLARES_EDGE_COUNT

    file_node = next(n for n in result.nodes if n.file == FB_PUMP.as_posix())
    reachable = store.subgraph(SubgraphRequest(seed_ids=(file_node.id,), depth=3))
    assert reachable.edges, "no edge survived the seam"


def test_plain_st_file_persists_through_index_file(store: GraphStore) -> None:
    """The `line_map is None` path — `0016` Q2's second edit site.

    `_parse_plain` builds `attrs` entries without ever calling
    `_resolve_all`, so a fix applied only at the line-map call site would
    leave this path raising. A plain `.st` file is the only thing that
    proves the `_extract_*` helpers themselves emit primitives.
    """
    result = StructuredTextParser().parse(SAMPLE)
    assert result.line_map is None

    store.index_file(result, project="P")

    persisted = store.query(GraphQuery(files=(SAMPLE.as_posix(),)))
    assert persisted.nodes
