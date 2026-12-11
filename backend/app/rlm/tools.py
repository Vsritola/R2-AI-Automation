"""Symbolic environment handles exposed to the RLM Root Controller.

Manuals and code graphs are never stuffed raw into the Root prompt; the
controller navigates ToC outlines, runs Tri-Modal Hybrid RRF search, inspects
specific sections/cross-references, and traverses cross-domain code subgraphs
through these deterministic handles.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.store import GraphStore, SubgraphRequest, TraversalDirection
from backend.app.manuals.models import ManualChunk
from backend.app.manuals.store import ManualStore
from backend.app.rag.hybrid import TriModalHybridRetriever
from backend.app.rag.models import SearchHit
from backend.app.rlm.models import RlmCitation


class SymbolicEnvironment:
    """Symbolic environment backing Bounded RLM inspection tools."""

    def __init__(
        self,
        store: GraphStore,
        *,
        retriever: TriModalHybridRetriever | None = None,
    ) -> None:
        self.store = store
        self.manual_store = ManualStore(store)
        self.retriever = retriever or TriModalHybridRetriever(store)
        self._manual_paths: dict[str, str] | None = None

    def _manual_path_map(self) -> dict[str, str]:
        if self._manual_paths is None:
            self._manual_paths = {
                m.id: m.source_path for m in self.manual_store.list_manuals()
            }
        return self._manual_paths

    def list_manuals_toc(self) -> list[dict[str, object]]:
        """Return compact hierarchical ToC outlines across all ingested manuals."""
        manuals = self.manual_store.list_manuals()
        out: list[dict[str, object]] = []
        for man in manuals:
            sections = self.manual_store.get_manual_toc(man.id)
            out.append(
                {
                    "manual_id": man.id,
                    "title": man.title,
                    "source_path": man.source_path,
                    "page_count": man.page_count,
                    "sections": [
                        {
                            "section_number": s.section_number,
                            "title": s.title,
                            "pages": f"{s.page_start}-{s.page_end}",
                        }
                        for s in sections[:40]
                    ],
                }
            )
        return out

    async def hybrid_search(
        self,
        query: str,
        *,
        limit: int = 8,
        project: str | None = None,
        manual_id: str | None = None,
        seed_node_ids: Sequence[str] = (),
    ) -> tuple[list[SearchHit], list[RlmCitation], str]:
        """Run Tri-Modal Hybrid RRF search and return hits + citations + summary."""
        result = await self.retriever.search(
            query,
            limit=limit,
            project=project,
            manual_id=manual_id,
            seed_node_ids=seed_node_ids,
        )
        citations = [self._citation_from_hit(hit) for hit in result.hits]
        summary_lines = [
            f"- [{h.item_type}] {h.title} @ {h.source_path} "
            f"(L{h.line_start}-{h.line_end}"
            + (f", p.{h.page_start}" if h.page_start else "")
            + f", mods={','.join(h.modalities)})"
            for h in result.hits
        ]
        summary = (
            f"hybrid_search(vec={result.used_vector}, fts={result.used_fts}, "
            f"ppr={result.used_pagerank}):\n" + "\n".join(summary_lines)
        )
        return list(result.hits), citations, summary

    def read_manual_section(
        self,
        manual_id: str,
        section_number: str,
        *,
        max_chars: int = 4200,
    ) -> tuple[str, list[RlmCitation], list[tuple[str, str]]]:
        """Read bounded section text, citations, and target `(manual_id, section_number)` xrefs."""
        chunks = self.manual_store.get_section_chunks(manual_id, section_number)
        if not chunks:
            # Prefix match e.g. reading "3" fetches "3.1"/"3.2" first chunk if empty.
            toc = self.manual_store.get_manual_toc(manual_id)
            for sec in toc:
                if sec.section_number.startswith(section_number):
                    chunks.extend(
                        self.manual_store.get_section_chunks(
                            manual_id, section_id=sec.id
                        )
                    )
                    if sum(c.char_count for c in chunks) >= max_chars:
                        break
        if not chunks:
            return "", [], []

        man_paths = self._manual_path_map()
        text_parts: list[str] = []
        citations: list[RlmCitation] = []
        xrefs: list[tuple[str, str]] = []
        seen_xrefs: set[tuple[str, str]] = set()
        used = 0
        for chk in chunks:
            if used >= max_chars and text_parts:
                break
            slice_text = chk.text[: max(400, max_chars - used)]
            header = (
                f"[{man_paths.get(chk.manual_id, chk.manual_id)} "
                f"p.{chk.page_start}-{chk.page_end} L{chk.line_start}-{chk.line_end} "
                f"§{chk.section_number} {chk.section_title}]"
            )
            text_parts.append(f"{header}\n{slice_text}")
            used += len(slice_text)
            citations.append(self._citation_from_chunk(chk))
            for ref_sec in chk.cross_refs:
                pair = (chk.manual_id, ref_sec)
                if pair not in seen_xrefs:
                    seen_xrefs.add(pair)
                    xrefs.append(pair)

        return "\n\n".join(text_parts), citations, xrefs

    def traverse_code_graph(
        self,
        seed_node_ids: Sequence[str],
        *,
        depth: int = 2,
        limit: int = 25,
    ) -> tuple[str, list[RlmCitation], list[tuple[str, str]]]:
        """Walk cross-domain code edges + source snippets + linked manual sections."""
        seeds = [sid for sid in seed_node_ids if sid]
        if not seeds:
            return "", [], []

        sub = self.store.subgraph(
            SubgraphRequest(
                seed_ids=tuple(seeds),
                direction=TraversalDirection.BOTH,
                depth=depth,
                max_nodes=limit,
            )
        )
        root_dir = self._safe_projects_root()
        lines: list[str] = ["Code Subgraph Nodes:"]
        citations: list[RlmCitation] = []
        for node in sub.nodes:
            src_excerpt = _read_node_excerpt(root_dir, node.file, node.span.start_line, node.span.end_line)
            lines.append(
                f"- {node.domain.value}:{node.kind.value} {node.name} "
                f"[{node.file} L{node.span.start_line}-{node.span.end_line}]"
                + (f"\n  {src_excerpt}" if src_excerpt else "")
            )
            citations.append(
                RlmCitation(
                    source_path=node.file,
                    item_type="code",
                    title=f"{node.name} ({node.domain.value}:{node.kind.value})",
                    section_number=None,
                    page_start=None,
                    page_end=None,
                    line_start=max(1, node.span.start_line),
                    line_end=max(node.span.start_line, node.span.end_line),
                    snippet=src_excerpt or f"{node.kind.value} {node.name}",
                )
            )
        if sub.edges:
            id_to_name = {n.id: n.name for n in sub.nodes}
            lines.append("Cross-Domain Edges:")
            for edge in sub.edges[:30]:
                lines.append(
                    f"- {id_to_name.get(edge.src, edge.src)} --[{edge.kind.value}]--> "
                    f"{id_to_name.get(edge.dst, edge.dst)} (conf={edge.confidence:.2f})"
                )

        # Also inspect manual_mentions linked to these nodes
        placeholders = ",".join("?" for _ in [n.id for n in sub.nodes])
        linked_sections: list[tuple[str, str]] = []
        if placeholders:
            with self.store._reader_connection() as conn:
                rows = conn.execute(
                    f"""
                    SELECT DISTINCT mc.manual_id, mc.section_number
                    FROM manual_node_links l
                    JOIN manual_chunks mc ON mc.id = l.chunk_id
                    WHERE l.node_id IN ({placeholders})
                    LIMIT 8
                    """,
                    tuple(n.id for n in sub.nodes),
                ).fetchall()
            linked_sections = [(str(r[0]), str(r[1])) for r in rows]

        return "\n".join(lines), citations, linked_sections

    def _citation_from_hit(self, hit: SearchHit) -> RlmCitation:
        return RlmCitation(
            source_path=hit.source_path,
            item_type=hit.item_type,
            title=hit.title,
            section_number=hit.section_number,
            page_start=hit.page_start,
            page_end=hit.page_end,
            line_start=hit.line_start,
            line_end=hit.line_end,
            snippet=hit.snippet[:260],
        )

    def _citation_from_chunk(self, chk: ManualChunk) -> RlmCitation:
        man_paths = self._manual_path_map()
        return RlmCitation(
            source_path=man_paths.get(chk.manual_id, chk.manual_id),
            item_type="manual_chunk",
            title=f"{chk.section_number} {chk.section_title}",
            section_number=chk.section_number,
            page_start=chk.page_start,
            page_end=chk.page_end,
            line_start=chk.line_start,
            line_end=chk.line_end,
            snippet=chk.text[:260],
        )

    @staticmethod
    def _safe_projects_root() -> Path | None:
        try:
            return resolve_projects_root()
        except Exception:
            return None


def _read_node_excerpt(
    root_dir: Path | None,
    rel_file: str,
    start_line: int,
    end_line: int,
) -> str:
    candidate = (root_dir / rel_file) if root_dir is not None else Path(rel_file)
    if not candidate.is_file():
        return ""
    try:
        lines = candidate.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    s_idx = max(0, start_line - 1)
    e_idx = min(len(lines), max(start_line, end_line))
    excerpt = "\n".join(lines[s_idx:min(e_idx, s_idx + 14)])
    return excerpt[:500].strip()


def slice_text_windows(text: str, *, max_chars: int = 10_000) -> list[str]:
    """Partition text into bounded ~2k-3k token (~8k-12k char) sub-reader windows."""
    if len(text) <= max_chars:
        return [text]
    windows: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + max_chars)
        if end < len(text):
            split_at = text.rfind("\n", start + max_chars // 2, end)
            if split_at > start:
                end = split_at
        windows.append(text[start:end].strip())
        start = end
    return [w for w in windows if w]
