"""Tri-Modal Hybrid RRF Retrieval: sqlite-vec + SQLite FTS5 BM25 + Personalized PageRank."""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass

from backend.app.graph.pagerank import compute_personalized_pagerank
from backend.app.graph.store import GraphStore
from backend.app.llm.embeddings import EmbeddingClient, resolve_embedding_client
from backend.app.manuals.store import ManualStore
from backend.app.rag.models import HybridSearchResult, SearchHit

_FTS_TOKEN_RE = re.compile(r"[A-Za-z0-9_]{2,}")
_RRF_K = 60.0


def build_fts_query(query: str) -> str:
    """Turn natural-language text into a safe SQLite FTS5 prefix-OR expression."""
    tokens: list[str] = []
    seen: set[str] = set()
    for match in _FTS_TOKEN_RE.finditer(query):
        tok = match.group(0)
        fold = tok.casefold()
        if fold in seen or fold in {"the", "and", "for", "with", "what", "how", "why", "where"}:
            continue
        seen.add(fold)
        # Split underscores so `FB_Conveyor` matches both exact `FB_Conveyor` and parts.
        tokens.append(f'"{tok}"*')
    return " OR ".join(tokens[:16])


def fts_search_code(
    store: GraphStore,
    query: str,
    *,
    limit: int = 20,
    project: str | None = None,
) -> list[tuple[str, float]]:
    """Run FTS5 BM25 lookup over indexed code ``nodes_fts``."""
    expr = build_fts_query(query)
    if not expr or limit < 1:
        return []
    sql = (
        "SELECT node_id, bm25(nodes_fts) AS rank "
        "FROM nodes_fts WHERE nodes_fts MATCH ? "
    )
    params: list[object] = [expr]
    if project:
        sql += "AND project = ? "
        params.append(project)
    sql += "ORDER BY rank ASC LIMIT ?"
    params.append(int(limit))
    with store._reader_connection() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    return [(f"code:{r[0]}", float(r[1])) for r in rows]


def fts_search_manuals(
    store: GraphStore,
    query: str,
    *,
    limit: int = 20,
    manual_id: str | None = None,
) -> list[tuple[str, float]]:
    """Run FTS5 BM25 lookup over ingested ``manual_chunks_fts``."""
    expr = build_fts_query(query)
    if not expr or limit < 1:
        return []
    sql = (
        "SELECT chunk_id, bm25(manual_chunks_fts) AS rank "
        "FROM manual_chunks_fts WHERE manual_chunks_fts MATCH ? "
    )
    params: list[object] = [expr]
    if manual_id:
        sql += "AND manual_id = ? "
        params.append(manual_id)
    sql += "ORDER BY rank ASC LIMIT ?"
    params.append(int(limit))
    with store._reader_connection() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    return [(f"chunk:{r[0]}", float(r[1])) for r in rows]


class TriModalHybridRetriever:
    """Fuses Vector KNN (sqlite-vec), Lexical BM25 (FTS5), and Graph PPR via RRF."""

    def __init__(
        self,
        store: GraphStore,
        *,
        embedding_client: EmbeddingClient | None = None,
        vec_weight: float = 1.0,
        fts_weight: float = 1.0,
        ppr_weight: float = 0.85,
        rrf_k: float = _RRF_K,
    ) -> None:
        self.store = store
        self.manual_store = ManualStore(store)
        self._embedding_client = embedding_client
        self.vec_weight = vec_weight
        self.fts_weight = fts_weight
        self.ppr_weight = ppr_weight
        self.rrf_k = rrf_k

    async def index_missing_vectors(
        self,
        *,
        batch_size: int = 32,
    ) -> tuple[int, int]:
        """Compute and persist ``sqlite-vec`` embeddings for nodes & manual chunks."""
        client = self._embedding_client or resolve_embedding_client()
        if client is None:
            return 0, 0

        with self.store._reader_connection() as conn:
            missing_nodes = conn.execute(
                """
                SELECT n.id, n.kind, n.name, n.domain, n.file
                FROM nodes n
                LEFT JOIN node_vectors nv ON nv.node_id = n.id
                WHERE nv.node_id IS NULL
                  AND n.kind != 'file'
                """
            ).fetchall()
            missing_chunks = conn.execute(
                """
                SELECT mc.id, mc.section_number, mc.section_title, mc.text
                FROM manual_chunks mc
                LEFT JOIN manual_chunk_vectors mcv ON mcv.chunk_id = mc.id
                WHERE mcv.chunk_id IS NULL
                """
            ).fetchall()

        node_count = 0
        for start in range(0, len(missing_nodes), batch_size):
            batch = missing_nodes[start : start + batch_size]
            texts = [
                f"{r[1]} {r[2]} ({r[3]}) in {r[4]}"
                for r in batch
            ]
            vecs = await client.embed_texts(texts)
            node_count += self.store.upsert_node_vectors(
                [(str(r[0]), v) for r, v in zip(batch, vecs, strict=True)]
            )

        chunk_count = 0
        for start in range(0, len(missing_chunks), batch_size):
            batch = missing_chunks[start : start + batch_size]
            texts = [
                f"Section {r[1]} {r[2]}\n{str(r[3])[:1200]}"
                for r in batch
            ]
            vecs = await client.embed_texts(texts)
            chunk_count += self.manual_store.upsert_chunk_vectors(
                [(str(r[0]), v) for r, v in zip(batch, vecs, strict=True)]
            )
        return node_count, chunk_count

    async def search(
        self,
        query: str,
        *,
        limit: int = 12,
        project: str | None = None,
        manual_id: str | None = None,
        seed_node_ids: Sequence[str] = (),
        scope: str = "all",
    ) -> HybridSearchResult:
        """Execute Tri-Modal Hybrid RRF search degrading cleanly to BM25 + PPR offline."""
        if limit < 1:
            return HybridSearchResult(
                query=query,
                hits=(),
                used_vector=False,
                used_fts=False,
                used_pagerank=False,
            )

        warnings: list[str] = []
        pool_k = max(limit * 3, 24)

        # Modality 1: FTS5 BM25
        fts_ranked_ids: list[str] = []
        code_fts = (
            fts_search_code(self.store, query, limit=pool_k, project=project)
            if scope in {"all", "code"}
            else []
        )
        chunk_fts = (
            fts_search_manuals(self.store, query, limit=pool_k, manual_id=manual_id)
            if scope in {"all", "manuals"}
            else []
        )
        merged_fts = sorted([*code_fts, *chunk_fts], key=lambda pair: pair[1])
        fts_ranked_ids = [item_id for item_id, _ in merged_fts]

        # Modality 2: Dense Vector KNN via sqlite-vec (when configured & indexed)
        vec_ranked_ids: list[str] = []
        client = self._embedding_client or resolve_embedding_client()
        has_vec_index = (
            self.store.vector_dimension() is not None
            or self.manual_store.manual_vector_dimension() is not None
        )
        if client is not None and has_vec_index:
            try:
                q_vecs = await client.embed_texts([query])
                q_vec = q_vecs[0]
                raw_vec_hits: list[tuple[str, float]] = []
                if scope in {"all", "code"} and self.store.vector_dimension() == len(q_vec):
                    for nid, dist in self.store.query_similar_nodes(q_vec, limit=pool_k):
                        raw_vec_hits.append((f"code:{nid}", dist))
                if (
                    scope in {"all", "manuals"}
                    and self.manual_store.manual_vector_dimension() == len(q_vec)
                ):
                    for cid, dist in self.manual_store.query_similar_chunks(
                        q_vec, limit=pool_k
                    ):
                        raw_vec_hits.append((f"chunk:{cid}", dist))
                raw_vec_hits.sort(key=lambda pair: pair[1])
                vec_ranked_ids = [item_id for item_id, _ in raw_vec_hits]
            except Exception as exc:
                warnings.append(f"vector modality degraded cleanly to FTS5+PageRank: {exc}")

        # Modality 3: Seeded Personalized PageRank
        ppr_seeds: dict[str, float] = {sid: 2.0 for sid in seed_node_ids}
        for rank_idx, key in enumerate(fts_ranked_ids[:6], start=1):
            raw_id = key.split(":", 1)[1]
            ppr_seeds[raw_id] = max(ppr_seeds.get(raw_id, 0.0), 1.5 / rank_idx)
        for rank_idx, key in enumerate(vec_ranked_ids[:4], start=1):
            raw_id = key.split(":", 1)[1]
            ppr_seeds[raw_id] = max(ppr_seeds.get(raw_id, 0.0), 1.2 / rank_idx)

        node_ppr, chunk_ppr = compute_personalized_pagerank(
            self.store,
            ppr_seeds,
            include_manual_links=True,
            persist=False,
        )
        merged_ppr: list[tuple[str, float]] = []
        if scope in {"all", "code"}:
            merged_ppr.extend((f"code:{nid}", score) for nid, score in node_ppr.items())
        if scope in {"all", "manuals"}:
            merged_ppr.extend((f"chunk:{cid}", score) for cid, score in chunk_ppr.items())
        merged_ppr.sort(key=lambda pair: pair[1], reverse=True)
        ppr_ranked_ids = [item_id for item_id, _ in merged_ppr[:pool_k]]

        # Fuse with Reciprocal Rank Fusion
        fused: dict[str, dict[str, object]] = {}

        def _accumulate(ranked: list[str], weight: float, modality: str) -> None:
            for pos, key in enumerate(ranked, start=1):
                entry = fused.setdefault(
                    key,
                    {
                        "score": 0.0,
                        "vec_rank": None,
                        "fts_rank": None,
                        "ppr_rank": None,
                        "modalities": [],
                    },
                )
                entry["score"] = float(entry["score"]) + weight / (self.rrf_k + pos)  # type: ignore[arg-type]
                entry[f"{modality}_rank"] = pos
                mods = entry["modalities"]
                assert isinstance(mods, list)
                if modality not in mods:
                    mods.append(modality)

        _accumulate(vec_ranked_ids, self.vec_weight, "vec")
        _accumulate(fts_ranked_ids, self.fts_weight, "fts")
        _accumulate(ppr_ranked_ids, self.ppr_weight, "ppr")

        # Hydrate candidates from SQLite
        ordered_keys = sorted(
            fused.keys(),
            key=lambda k: float(fused[k]["score"]),  # type: ignore[arg-type]
            reverse=True,
        )
        code_ids = [k[5:] for k in ordered_keys if k.startswith("code:")]
        chunk_ids = [k[6:] for k in ordered_keys if k.startswith("chunk:")]

        code_meta = _load_code_metadata(self.store, code_ids, project=project)
        chunk_meta = {
            c.id: c
            for c in self.manual_store.get_chunks_by_ids(chunk_ids)
            if manual_id is None or c.manual_id == manual_id
        }
        manual_paths = {m.id: m.source_path for m in self.manual_store.list_manuals()}

        hits: list[SearchHit] = []
        for key in ordered_keys:
            if len(hits) >= limit:
                break
            meta = fused[key]
            if key.startswith("code:"):
                raw_id = key[5:]
                cinfo = code_meta.get(raw_id)
                if cinfo is None:
                    continue
                hits.append(
                    SearchHit(
                        item_id=raw_id,
                        item_type="code",
                        title=f"{cinfo.name} ({cinfo.domain}:{cinfo.kind})",
                        snippet=cinfo.snippet,
                        source_path=cinfo.file,
                        section_number=None,
                        page_start=None,
                        page_end=None,
                        line_start=cinfo.line_start,
                        line_end=cinfo.line_end,
                        rrf_score=float(meta["score"]),  # type: ignore[arg-type]
                        vec_rank=meta["vec_rank"],  # type: ignore[arg-type]
                        fts_rank=meta["fts_rank"],  # type: ignore[arg-type]
                        ppr_rank=meta["ppr_rank"],  # type: ignore[arg-type]
                        modalities=tuple(meta["modalities"]),  # type: ignore[arg-type]
                    )
                )
            else:
                raw_id = key[6:]
                chk = chunk_meta.get(raw_id)
                if chk is None:
                    continue
                hits.append(
                    SearchHit(
                        item_id=chk.id,
                        item_type="manual_chunk",
                        title=f"{chk.section_number} {chk.section_title}",
                        snippet=chk.text[:600],
                        source_path=manual_paths.get(chk.manual_id, chk.manual_id),
                        section_number=chk.section_number,
                        page_start=chk.page_start,
                        page_end=chk.page_end,
                        line_start=chk.line_start,
                        line_end=chk.line_end,
                        rrf_score=float(meta["score"]),  # type: ignore[arg-type]
                        vec_rank=meta["vec_rank"],  # type: ignore[arg-type]
                        fts_rank=meta["fts_rank"],  # type: ignore[arg-type]
                        ppr_rank=meta["ppr_rank"],  # type: ignore[arg-type]
                        modalities=tuple(meta["modalities"]),  # type: ignore[arg-type]
                    )
                )

        return HybridSearchResult(
            query=query,
            hits=tuple(hits),
            used_vector=bool(vec_ranked_ids),
            used_fts=bool(fts_ranked_ids),
            used_pagerank=bool(ppr_ranked_ids),
            warnings=tuple(warnings),
        )


@dataclass(frozen=True)
class _CodeSnippet:
    kind: str
    name: str
    domain: str
    file: str
    line_start: int
    line_end: int
    snippet: str


def _load_code_metadata(
    store: GraphStore,
    node_ids: Sequence[str],
    *,
    project: str | None = None,
) -> dict[str, _CodeSnippet]:
    if not node_ids:
        return {}
    placeholders = ",".join("?" for _ in node_ids)
    sql = (
        f"SELECT id, kind, name, domain, project, file, "
        f"span_start_line, span_end_line, attrs_json "
        f"FROM nodes WHERE id IN ({placeholders})"
    )
    params: list[object] = list(node_ids)
    if project:
        sql += " AND project = ?"
        params.append(project)
    with store._reader_connection() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()
    out: dict[str, _CodeSnippet] = {}
    for r in rows:
        attrs = json.loads(str(r[8]))
        sig_bits = [f"{r[1]} {r[2]} ({r[3]} / {r[4]})"]
        if isinstance(attrs, dict) and attrs.get("calls"):
            sig_bits.append(f"calls={attrs['calls']}")
        if isinstance(attrs, dict) and attrs.get("string_literals"):
            lits = [
                str(item.get("text", ""))[:80]
                for item in attrs["string_literals"][:3]
                if isinstance(item, dict)
            ]
            if lits:
                sig_bits.append("literals=" + "; ".join(lits))
        out[str(r[0])] = _CodeSnippet(
            kind=str(r[1]),
            name=str(r[2]),
            domain=str(r[3]),
            file=str(r[5]),
            line_start=max(1, int(r[6])),
            line_end=max(1, int(r[7])),
            snippet=" | ".join(sig_bits),
        )
    return out
