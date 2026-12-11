"""The context builder's edge fetch under the seed cap (`DEF-62`, P16-R2).

`0158` decision 1 made `subgraph` count its seeds against `max_nodes`, so a
single request seeded with a whole project's nodes would come back with the
edges among a *slice* of that project. `0158` decision 2 fixed the one shipped
caller that would lose edges to it in the same row: `select_pool`'s project
path now asks in pairs of half-cap chunks, so it still ranks by every edge
among its pool. `0158` decision 3 batched the store's IN-lists underneath.

Every expected edge set here is read **straight from SQLite** rather than from
the product code that is under test: a pin that asked `subgraph` for its own
expected value would agree with a wrong implementation about the wrong answer.

The `-k` groups are `onecall` (a pool that fits, asked once) and `pairwise`
(a pool over the cap, asked in pairs); together with `seedcap` and `varlimit`
in `backend/tests/graph/test_store.py` they partition this block's new tests,
which is itself pinned below.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Iterator

import pytest

from backend.app.context import sources
from backend.app.context.sources import (
    SelectionStrategy,
    _edges_among,
    select_pool,
)
from backend.app.graph.store import (
    MAX_SUBGRAPH_NODES,
    GraphResult,
    GraphStore,
    SubgraphRequest,
)
from backend.tests.graph.test_store import edge, node, parser_result

#: The four `-k` groups this block's new tests are selected by.
GROUPS = ("seedcap", "varlimit", "onecall", "pairwise")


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


@pytest.fixture()
def counting(store: GraphStore, monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Records the seed count of every `subgraph` call, and calls through.

    The wrapper goes on the store INSTANCE, so no product code is touched
    and nothing leaks into another test.
    """
    seen: list[int] = []
    real = GraphStore.subgraph

    def wrapper(request: SubgraphRequest) -> GraphResult:
        seen.append(len(request.seed_ids))
        return real(store, request)

    monkeypatch.setattr(store, "subgraph", wrapper)
    return seen


def _truth_edges(store: GraphStore) -> set[tuple[str, str, str]]:
    """Every `(src, dst, kind)` in the database, read outside the product."""
    conn = sqlite3.connect(str(store.db_path))
    try:
        return {
            (row[0], row[1], row[2])
            for row in conn.execute("SELECT src, dst, kind FROM edges")
        }
    finally:
        conn.close()


def _index_pairwise_corpus(store: GraphStore) -> list[str]:
    """Ten `P` nodes whose edges cross every chunk boundary, plus two in `Q`.

    `Q` is indexed FIRST: the `edges` foreign key requires a node row to
    exist before an edge naming it is written, and `P`'s file carries the
    two edges that reach into `Q`.
    """
    q_ids = ["q0", "q1"]
    store.index_file(
        parser_result(
            "plc/q.st",
            nodes=[node(i, file="plc/q.st", project="Q") for i in q_ids],
            edges=[],
        ),
        project="Q",
    )
    ids = [f"p{i:02d}" for i in range(10)]
    edges = [edge(ids[i], ids[i + 1]) for i in range(9)]
    edges.append(edge(ids[9], ids[0]))
    edges.append(edge(ids[0], ids[5]))
    edges.append(edge(ids[2], ids[7]))
    edges.append(edge(ids[3], "q0"))
    edges.append(edge("q1", ids[4]))
    store.index_file(
        parser_result(
            "plc/p.st",
            nodes=[node(i, file="plc/p.st", project="P") for i in ids],
            edges=edges,
        ),
        project="P",
    )
    return ids


def test_pool_onecall_project_path_asks_once_and_orders_by_degree(
    store: GraphStore, counting: list[int]
) -> None:
    """A project under the cap is asked for in exactly ONE request.

    The order is recomputed here from the truth edges by `_degree`'s own
    rule -- descending edge count, ties by id -- so a batching change that
    silently dropped edges would reorder the pool and fail here.
    """
    ids = [f"n{i:02d}" for i in range(12)]
    edges = [edge(ids[0], ids[i]) for i in range(1, 6)]
    edges.append(edge(ids[6], ids[7]))
    store.index_file(
        parser_result(
            "plc/pool.st",
            nodes=[node(i, file="plc/pool.st") for i in ids],
            edges=edges,
        ),
        project="P",
    )
    truth = _truth_edges(store)

    pool, store_capped = select_pool(
        store,
        project="P",
        node_ids=(),
        strategy=SelectionStrategy.CONNECTED,
    )

    assert counting == [12], "the project path asked for its pool more than once"
    assert store_capped is False
    degree = {i: 0 for i in ids}
    for src, dst, _kind in truth:
        if src in degree:
            degree[src] += 1
        if dst in degree:
            degree[dst] += 1
    assert [n.id for n in pool] == sorted(ids, key=lambda i: (-degree[i], i))


def test_pool_onecall_node_path_asks_once_with_the_callers_ids(
    store: GraphStore, counting: list[int]
) -> None:
    """The node path is out of scope for `0158` decision 2 and unchanged."""
    ids = [f"m{i:02d}" for i in range(6)]
    store.index_file(
        parser_result(
            "plc/nodes.st",
            nodes=[node(i, file="plc/nodes.st") for i in ids],
            edges=[edge(ids[0], ids[1])],
        ),
        project="P",
    )

    pool, store_capped = select_pool(
        store,
        project="P",
        node_ids=tuple(ids[:3]),
        strategy=SelectionStrategy.SELECTED,
    )

    assert counting == [3]
    assert store_capped is False
    assert {n.id for n in pool} >= set(ids[:3])


def test_pool_onecall_the_four_k_groups_partition_this_blocks_new_tests(
) -> None:
    """E7: every new test is in exactly one `-k` group, and none in two.

    Read off the two modules' own test names rather than a list written
    here, so a new test that forgot its keyword is caught by the same pin
    that catches one carrying two.
    """
    from backend.tests.graph import test_store as store_module

    mine = [n for n in dir(sys.modules[__name__]) if n.startswith("test_")]
    assert mine, "this module collected no tests"
    for name in mine:
        hits = [g for g in GROUPS if g in name]
        assert len(hits) == 1, f"{name} is in {len(hits)} groups, not 1"

    theirs = [n for n in dir(store_module) if n.startswith("test_")]
    keyworded = [n for n in theirs if any(g in n for g in GROUPS)]
    for name in keyworded:
        hits = [g for g in GROUPS if g in name]
        assert len(hits) == 1, f"{name} is in {len(hits)} groups, not 1"
    assert len([n for n in keyworded if "seedcap" in n]) == 4
    assert len([n for n in keyworded if "varlimit" in n]) == 4


def test_pool_pairwise_recovers_every_edge_among_a_pool_over_the_cap(
    store: GraphStore, counting: list[int], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A pool over the cap is asked in pairs, and loses no edge to the cut.

    With the cap at 4 the ten nodes fall into five chunks of two, so every
    pair is `C(5, 2) = 10` requests of 4 seeds each. The expected set is the
    database's own edges restricted to both ends in the pool: the two edges
    that reach into project `Q` must NOT come back.
    """
    monkeypatch.setattr(sources, "MAX_SUBGRAPH_NODES", 4)
    ids = _index_pairwise_corpus(store)
    pool = set(ids)
    expected = {
        (src, dst, kind)
        for src, dst, kind in _truth_edges(store)
        if src in pool and dst in pool
    }

    edges, capped = _edges_among(store, ids)

    keys = [(e.src, e.dst, e.kind) for e in edges]
    assert set(keys) == expected
    assert len(keys) == len(set(keys)), "an edge was returned twice"
    # Every one of the ten requests reports `truncated` -- each pair's seeds
    # have neighbours in the next chunk -- and not one of them cut an edge
    # this result keeps, which the equality above proves. `0170` decision 4:
    # a complete result carries no cut; until `P16R-K` this line pinned the
    # over-report (`P16M9-03`, `P16M9-13`).
    assert capped is False
    assert counting == [4] * 10


def test_pool_pairwise_drops_an_edge_reached_out_of_the_pool(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A SHORT last chunk leaves capacity, and expansion then leaves the pool.

    This is the only shape in which the both-ends-in-the-pool filter is
    load-bearing, and it is why the pool is nine nodes here rather than ten.
    At a cap of 4 the chunks are 2, 2, 2, 2, 1; a pair holding the short
    chunk seeds only 3, so `subgraph` has one slot of capacity left and
    spends it on the lowest-sorting neighbour -- `a_out`, which is in
    project `Q` and NOT in the pool. The edge `p08 -> a_out` therefore comes
    back inside a request, and only the filter keeps it out of the result.

    With ten nodes every pair seeds exactly `max_nodes`, no expansion can
    happen, and dropping the filter changes nothing -- the mutation drill
    caught that this pin was missing.
    """
    monkeypatch.setattr(sources, "MAX_SUBGRAPH_NODES", 4)
    outsider = "a_out"
    store.index_file(
        parser_result(
            "plc/q.st",
            nodes=[node(outsider, file="plc/q.st", project="Q")],
            edges=[],
        ),
        project="Q",
    )
    ids = [f"p{i:02d}" for i in range(9)]
    edges = [edge(ids[i], ids[i + 1]) for i in range(8)]
    edges.append(edge(ids[0], ids[5]))
    edges.append(edge(ids[2], ids[7]))
    edges.append(edge(ids[8], outsider))
    store.index_file(
        parser_result(
            "plc/p.st",
            nodes=[node(i, file="plc/p.st", project="P") for i in ids],
            edges=edges,
        ),
        project="P",
    )
    pool = set(ids)
    expected = {
        (src, dst, kind)
        for src, dst, kind in _truth_edges(store)
        if src in pool and dst in pool
    }

    found, capped = _edges_among(store, ids)

    keys = {(e.src, e.dst, e.kind) for e in found}
    assert (ids[8], outsider, "calls") not in keys, (
        "an edge reached out of the pool by expansion was kept"
    )
    assert keys == expected
    # The expansion that reached `a_out` was the only thing `subgraph` had
    # capacity for, and the filter dropped it: nothing this branch keeps was
    # cut, so nothing is reported (`0170` decision 4).
    assert capped is False


def test_pool_pairwise_previews_a_complete_pool_over_the_cap_with_no_marker(
    store: GraphStore, counting: list[int], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A project wider than the cap whose every edge was recovered is not
    reported capped by `select_pool`, so the preview carries no marker.

    `0170` decision 4 amending `0158` decision 2: the pairwise branch cannot
    lose an edge it keeps, so what it folds into `store_capped` is False;
    the feeding reads left to report a cut are the project query (over
    `MAX_QUERY_LIMIT`) and a single-request edge fetch.
    """
    monkeypatch.setattr(sources, "MAX_SUBGRAPH_NODES", 4)
    ids = _index_pairwise_corpus(store)

    pool, store_capped = select_pool(
        store,
        project="P",
        node_ids=(),
        strategy=SelectionStrategy.CONNECTED,
    )

    assert {n.id for n in pool} == set(ids)
    assert counting == [4] * 10, "the pool was asked in the ten pairs"
    assert store_capped is False


def test_pool_onecall_reports_the_cut_when_the_neighbours_exceed_the_cap(
    store: GraphStore, counting: list[int], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one branch on which `_edges_among` can still report a cut.

    Seeds at or under the cap are asked in one request whose expansion
    edges are returned and counted into `_degree`; when the neighbours
    exceed the remaining capacity `subgraph` cuts them, and the ordering
    signal really is short. `0170` decision 4 keeps `truncated` there.
    """
    monkeypatch.setattr(sources, "MAX_SUBGRAPH_NODES", 4)
    seeds = ["s00", "s01", "s02"]
    neighbours = [f"t{i:02d}" for i in range(5)]
    store.index_file(
        parser_result(
            "plc/s.st",
            nodes=[node(i, file="plc/s.st") for i in seeds + neighbours],
            edges=[edge(seeds[0], n) for n in neighbours],
        ),
        project="P",
    )
    truth = _truth_edges(store)

    edges, capped = _edges_among(store, seeds)

    assert counting == [3], "under the cap: one request, the seeds alone"
    assert capped is True
    assert {(e.src, e.dst, e.kind) for e in edges} < truth, (
        "the cut left some neighbour edges unreturned"
    )


def test_pool_pairwise_reports_no_cut_when_there_was_nothing_to_cut(
    store: GraphStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same pool with no edges at all leaves `capped` False.

    An implementation that hard-coded the flag whenever it batched would
    label an uncut bundle as capped, which is the failure this separates.
    """
    monkeypatch.setattr(sources, "MAX_SUBGRAPH_NODES", 4)
    ids = [f"z{i:02d}" for i in range(10)]
    store.index_file(
        parser_result(
            "plc/z.st",
            nodes=[node(i, file="plc/z.st") for i in ids],
            edges=[],
        ),
        project="P",
    )

    edges, capped = _edges_among(store, ids)

    assert edges == []
    assert capped is False


def test_pool_pairwise_crosses_chunks_at_the_real_constant(
    store: GraphStore, counting: list[int]
) -> None:
    """At the shipped cap, 2001 nodes are three chunks and three requests.

    The single edge runs from the first id to the last, which land in
    different chunks, so only the pair that holds both returns it: an
    implementation that asked each chunk on its own would lose it.
    """
    ids = [f"w{i:05d}" for i in range(2001)]
    store.index_file(
        parser_result(
            "plc/w.st",
            nodes=[node(i, file="plc/w.st") for i in ids],
            edges=[edge(ids[0], ids[-1])],
        ),
        project="P",
    )

    edges, _capped = _edges_among(store, ids)

    assert len(counting) == 3, "C(3, 2) pairs over three half-cap chunks"
    assert (ids[0], ids[-1]) in {(e.src, e.dst) for e in edges}
    assert MAX_SUBGRAPH_NODES == 2000, "the arithmetic above assumes the cap"
