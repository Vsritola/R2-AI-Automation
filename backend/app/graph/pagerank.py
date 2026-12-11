"""Seeded Personalized PageRank over the code & manual graph.

Consumes the frozen store methods ``write_scores`` and ``top_scored_nodes``
from ``backend.app.graph.store`` and runs deterministic power iteration with
confidence-weighted bidirectional propagation across calls, declarations,
reads/writes, cross-domain bindings (``tag_bind``, ``sql_touches``,
``network_exchange``), and manual symbol links (``manual_mentions``).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from backend.app.graph.models import EdgeKind, GraphNode
from backend.app.graph.store import GraphStore

_EDGE_WEIGHTS: dict[str, float] = {
    EdgeKind.CALLS.value: 1.0,
    EdgeKind.TAG_BIND.value: 1.1,
    EdgeKind.SQL_TOUCHES.value: 1.0,
    EdgeKind.NETWORK_EXCHANGE.value: 1.05,
    EdgeKind.WRITES.value: 0.9,
    EdgeKind.READS.value: 0.85,
    EdgeKind.DECLARES.value: 0.65,
}
_REVERSE_FACTOR = 0.65


def compute_personalized_pagerank(
    store: GraphStore,
    seeds: Sequence[str] | Mapping[str, float] = (),
    *,
    damping: float = 0.85,
    max_iter: int = 30,
    tol: float = 1e-6,
    include_manual_links: bool = True,
    persist: bool = False,
    seed_label: str | None = None,
) -> tuple[dict[str, float], dict[str, float]]:
    """Run seeded Personalized PageRank returning ``(node_scores, manual_chunk_scores)``.

    When ``persist=True``, persists code ``node_scores`` via ``store.write_scores``.
    """
    with store._reader_connection() as conn:
        node_ids = [
            str(r[0]) for r in conn.execute("SELECT id FROM nodes").fetchall()
        ]
        if not node_ids:
            return {}, {}

        edge_rows = conn.execute(
            "SELECT src, dst, kind, confidence FROM edges"
        ).fetchall()
        manual_links: list[tuple[str, str, float]] = []
        xref_links: list[tuple[str, str]] = []
        if include_manual_links:
            manual_links = [
                (str(r[0]), str(r[1]), float(r[2]))
                for r in conn.execute(
                    "SELECT chunk_id, node_id, confidence FROM manual_node_links"
                ).fetchall()
            ]
            xref_links = [
                (str(r[0]), str(r[1]))
                for r in conn.execute(
                    """
                    SELECT cr.chunk_id, mc.id
                    FROM manual_cross_refs cr
                    JOIN manual_chunks mc
                      ON mc.manual_id = cr.manual_id
                     AND (
                         mc.section_number = cr.target_section
                         OR mc.section_number LIKE cr.target_section || '.%'
                     )
                    """
                ).fetchall()
            ]

    all_nodes: set[str] = set(node_ids)
    chunk_ids: set[str] = set()
    for cid, nid, _conf in manual_links:
        all_nodes.add(cid)
        all_nodes.add(nid)
        chunk_ids.add(cid)
    for src_c, dst_c in xref_links:
        all_nodes.add(src_c)
        all_nodes.add(dst_c)
        chunk_ids.add(src_c)
        chunk_ids.add(dst_c)

    if isinstance(seeds, Mapping):
        raw_seed_weights = {
            k: float(v) for k, v in seeds.items() if k in all_nodes and float(v) > 0.0
        }
    else:
        raw_seed_weights = {s: 1.0 for s in seeds if s in all_nodes}

    if not raw_seed_weights:
        # Uniform teleportation over all nodes when no explicit seeds match.
        uniform = 1.0 / len(all_nodes)
        personalization = {nid: uniform for nid in all_nodes}
    else:
        total_seed = sum(raw_seed_weights.values())
        personalization = {
            nid: weight / total_seed for nid, weight in raw_seed_weights.items()
        }

    # Build weighted adjacency lists: u -> [(v, weight), ...].
    adj: dict[str, list[tuple[str, float]]] = {nid: [] for nid in all_nodes}
    for src, dst, kind, conf in edge_rows:
        src_s, dst_s = str(src), str(dst)
        if src_s == dst_s or src_s not in adj or dst_s not in adj:
            continue
        base_w = _EDGE_WEIGHTS.get(str(kind), 0.75) * max(0.05, float(conf))
        adj[src_s].append((dst_s, base_w))
        adj[dst_s].append((src_s, base_w * _REVERSE_FACTOR))

    for cid, nid, conf in manual_links:
        w = 0.9 * max(0.1, conf)
        adj[cid].append((nid, w))
        adj[nid].append((cid, w))

    for src_c, dst_c in xref_links:
        if src_c != dst_c:
            adj[src_c].append((dst_c, 0.8))
            adj[dst_c].append((src_c, 0.5))

    out_sum: dict[str, float] = {
        u: sum(w for _, w in nbrs) for u, nbrs in adj.items()
    }
    ranks: dict[str, float] = dict(personalization)
    for nid in all_nodes:
        ranks.setdefault(nid, 0.0)

    for _ in range(max_iter):
        next_ranks: dict[str, float] = {
            nid: (1.0 - damping) * personalization.get(nid, 0.0)
            for nid in all_nodes
        }
        dangling_mass = 0.0
        for u, score in ranks.items():
            if score == 0.0:
                continue
            denom = out_sum[u]
            if denom <= 0.0:
                dangling_mass += score
                continue
            scale = damping * score / denom
            for v, w in adj[u]:
                next_ranks[v] = next_ranks.get(v, 0.0) + scale * w

        if dangling_mass > 0.0:
            for nid, p_val in personalization.items():
                next_ranks[nid] = next_ranks.get(nid, 0.0) + damping * dangling_mass * p_val

        delta = sum(abs(next_ranks[n] - ranks[n]) for n in all_nodes)
        ranks = next_ranks
        if delta < tol:
            break

    code_set = set(node_ids)
    node_scores = {
        nid: ranks[nid] for nid in code_set if ranks.get(nid, 0.0) > 0.0
    }
    chunk_scores = {
        cid: ranks[cid] for cid in chunk_ids if ranks.get(cid, 0.0) > 0.0
    }

    if persist and node_scores:
        store.write_scores(node_scores, seed=seed_label)

    return node_scores, chunk_scores


def score_and_top_nodes(
    store: GraphStore,
    seeds: Sequence[str] | Mapping[str, float] = (),
    *,
    limit: int = 20,
    seed_label: str | None = None,
) -> list[GraphNode]:
    """Compute Personalized PageRank, persist via ``write_scores``, and query ``top_scored_nodes``."""
    compute_personalized_pagerank(
        store,
        seeds,
        persist=True,
        seed_label=seed_label,
    )
    return store.top_scored_nodes(limit=limit)
