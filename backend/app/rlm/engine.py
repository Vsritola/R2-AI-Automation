"""Bounded Recursive Language Model (RLM) controller & Split Sub-Reader engine.

Implements MIT RLM-style external symbolic recursion:
- Manuals & code graphs live in SQLite + FTS5 + sqlite-vec as external handles.
- Root controller plans symbolic reconnaissance (ToC, Tri-Modal Hybrid Search,
  code subgraph) and delegates focused 2k-4k token slices to isolated
  `sub_reader` calls (optionally routed to a fast/local Split RLM sub-model).
- Hard recursion limits (`max_depth` default 2, `max_subcalls` default 6) ensure
  predictable cost, latency, and peak single-call context size.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Sequence

from backend.app.llm.provider import LLMProvider
from backend.app.rag.models import SearchHit
from backend.app.rlm.models import (
    RlmCitation,
    RlmExecutionStats,
    RlmQueryResponse,
    RlmTraceNode,
)
from backend.app.rlm.tools import SymbolicEnvironment, slice_text_windows

_JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)


class RecursiveLanguageModelEngine:
    """Bounded RLM orchestrator producing grounded answers + Recursive Execution Tree."""

    def __init__(
        self,
        *,
        env: SymbolicEnvironment,
        root_provider: LLMProvider,
        sub_provider: LLMProvider | None = None,
        max_depth: int = 2,
        max_subcalls: int = 6,
    ) -> None:
        self.env = env
        self.root_provider = root_provider
        self.sub_provider = sub_provider or root_provider
        self.max_depth = max(1, min(int(max_depth), 3))
        self.max_subcalls = max(1, min(int(max_subcalls), 12))

    async def run(
        self,
        question: str,
        *,
        project: str | None = None,
        manual_ids: Sequence[str] = (),
        seed_node_ids: Sequence[str] = (),
    ) -> RlmQueryResponse:
        """Execute bounded recursive reasoning and return grounded answer + tree."""
        t0 = time.perf_counter()
        subcalls_used = 0
        max_depth_reached = 0
        total_prompt_tokens = 0
        total_completion_tokens = 0
        peak_single_call_tokens = 0
        all_citations: list[RlmCitation] = []
        root_children: list[RlmTraceNode] = []

        def _record_tokens(prompt_t: int, resp_t: int) -> None:
            nonlocal total_prompt_tokens, total_completion_tokens, peak_single_call_tokens
            total_prompt_tokens += prompt_t
            total_completion_tokens += resp_t
            peak_single_call_tokens = max(peak_single_call_tokens, prompt_t + resp_t)

        # Step 1 (Depth 0 Tool Call): Inspect ToC outlines + initial Tri-Modal Hybrid Search
        toc_t0 = time.perf_counter()
        toc = self.env.list_manuals_toc()
        toc_brief = json.dumps(toc, indent=None)[:2400]
        root_children.append(
            RlmTraceNode(
                node_id="root.toc",
                depth=1,
                role="tool_call",
                action="list_manuals_toc",
                model_used="symbolic",
                prompt_tokens_est=0,
                response_tokens_est=self.root_provider.count_tokens(toc_brief),
                duration_ms=(time.perf_counter() - toc_t0) * 1000.0,
                input_summary="List hierarchical manual Table of Contents",
                output_summary=f"{len(toc)} manual(s) indexed",
            )
        )

        search_t0 = time.perf_counter()
        manual_filter = manual_ids[0] if len(manual_ids) == 1 else None
        hits, search_cits, search_summary = await self.env.hybrid_search(
            question,
            limit=8,
            project=project,
            manual_id=manual_filter,
            seed_node_ids=seed_node_ids,
        )
        all_citations.extend(search_cits)
        root_children.append(
            RlmTraceNode(
                node_id="root.search",
                depth=1,
                role="tool_call",
                action="hybrid_search",
                model_used="tri_modal_rrf",
                prompt_tokens_est=0,
                response_tokens_est=self.root_provider.count_tokens(search_summary),
                duration_ms=(time.perf_counter() - search_t0) * 1000.0,
                input_summary=question,
                output_summary=f"{len(hits)} fused hit(s)",
                citations=tuple(search_cits[:5]),
            )
        )

        # Discover initial code seeds from explicit selection + top code search hits
        discovered_code_ids = list(seed_node_ids) + [
            h.item_id for h in hits if h.item_type == "code" and h.item_id not in seed_node_ids
        ]
        code_context = ""
        linked_sections: list[tuple[str, str]] = []
        if discovered_code_ids:
            cg_t0 = time.perf_counter()
            code_context, cg_cits, linked_sections = self.env.traverse_code_graph(
                discovered_code_ids[:6], depth=2, limit=20
            )
            all_citations.extend(cg_cits)
            root_children.append(
                RlmTraceNode(
                    node_id="root.code_graph",
                    depth=1,
                    role="tool_call",
                    action="traverse_code_graph",
                    model_used="graph_store",
                    prompt_tokens_est=0,
                    response_tokens_est=self.root_provider.count_tokens(code_context),
                    duration_ms=(time.perf_counter() - cg_t0) * 1000.0,
                    input_summary=f"seeds={discovered_code_ids[:6]}",
                    output_summary=f"{len(cg_cits)} code node(s), {len(linked_sections)} linked manual section(s)",
                    citations=tuple(cg_cits[:6]),
                )
            )

        # Step 2 (Depth 0 Controller Planning Call): Ask Root LLM which manual sections/code slices need Sub-Reader inspection
        plan_t0 = time.perf_counter()
        plan_prompt = (
            "You are the R2-AI Root RLM Controller. Inspect the query, manual ToCs, and "
            "Tri-Modal Hybrid Search summary below. Decide which manual sections or code "
            "slices require isolated sub-reader examination.\n\n"
            f"Question: {question}\n\n"
            f"Manuals ToC:\n{toc_brief or '(none)'}\n\n"
            f"Hybrid Search Hits:\n{search_summary}\n\n"
            "Return JSON ONLY with shape:\n"
            '{"plan_notes": "...", "section_targets": [{"manual_id": "...", "section_number": "...", "sub_question": "..."}], "ready_without_subcalls": false}'
        )
        plan_system = (
            "Output concise valid JSON only. Never guess fault steps without reading "
            "specific manual sections or linked PLC/HMI/SQL code."
        )
        plan_raw = await self.root_provider.complete(plan_prompt, system=plan_system)
        p_tok = self.root_provider.count_tokens(plan_prompt)
        r_tok = self.root_provider.count_tokens(plan_raw)
        _record_tokens(p_tok, r_tok)

        section_targets = _parse_plan_targets(
            plan_raw,
            fallback_hits=hits,
            linked_sections=linked_sections,
            question=question,
            max_targets=self.max_subcalls,
        )
        root_children.append(
            RlmTraceNode(
                node_id="root.plan",
                depth=1,
                role="tool_call",
                action="plan_sub_reads",
                model_used=self.root_provider.profile.model,
                prompt_tokens_est=p_tok,
                response_tokens_est=r_tok,
                duration_ms=(time.perf_counter() - plan_t0) * 1000.0,
                input_summary=f"Plan research over {len(hits)} hits",
                output_summary=f"Scheduled {len(section_targets)} sub-read target(s)",
            )
        )

        # Step 3 (Bounded Recursion Depth 1 -> Depth 2): Isolated Sub-Readers
        sub_findings: list[str] = []
        visited_sections: set[tuple[str, str]] = set()

        async def _execute_sub_reader(
            *,
            node_prefix: str,
            depth: int,
            manual_id: str,
            section_number: str,
            sub_question: str,
        ) -> tuple[RlmTraceNode | None, list[str]]:
            nonlocal subcalls_used, max_depth_reached
            if depth > self.max_depth or subcalls_used >= self.max_subcalls:
                return None, []
            key = (manual_id, section_number)
            if key in visited_sections:
                return None, []
            visited_sections.add(key)

            sec_text, sec_cits, xrefs = self.env.read_manual_section(
                manual_id, section_number, max_chars=7500
            )
            if not sec_text:
                return None, []

            all_citations.extend(sec_cits)
            windows = slice_text_windows(sec_text, max_chars=7500)
            local_findings: list[str] = []
            sub_children: list[RlmTraceNode] = []

            sub_t0 = time.perf_counter()
            subcalls_used += 1
            max_depth_reached = max(max_depth_reached, depth)

            # Feed isolated 2k-4k token slice ONLY (zero prior transcript leakage)
            slice_prompt = (
                f"Sub-question: {sub_question}\n\n"
                f"Document Slice (Section {section_number}):\n{windows[0]}\n\n"
                "Extract exact troubleshooting steps, PLC/HMI/SQL symbols, register codes, "
                "alarm thresholds, and cite page & section numbers. Return concise grounded findings."
            )
            slice_system = (
                "You are an isolated RLM Sub-Reader analyzing ONE bounded document slice. "
                "Report only verified facts present in the slice and flag any referenced sections."
            )
            sub_ans = await self.sub_provider.complete(slice_prompt, system=slice_system)
            sp_tok = self.sub_provider.count_tokens(slice_prompt)
            sr_tok = self.sub_provider.count_tokens(sub_ans)
            _record_tokens(sp_tok, sr_tok)
            local_findings.append(f"[Section {section_number}] {sub_ans.strip()}")

            # Depth + 1 recursion on discovered cross-references ("See Section X.Y") within hard bounds
            if depth < self.max_depth and xrefs and subcalls_used < self.max_subcalls:
                for x_idx, (ref_man_id, ref_sec) in enumerate(xrefs[:2], start=1):
                    if subcalls_used >= self.max_subcalls:
                        break
                    child_node, child_findings = await _execute_sub_reader(
                        node_prefix=f"{node_prefix}.{x_idx}",
                        depth=depth + 1,
                        manual_id=ref_man_id,
                        section_number=ref_sec,
                        sub_question=f"Follow cross-reference §{ref_sec} for: {sub_question}",
                    )
                    if child_node is not None:
                        sub_children.append(child_node)
                        local_findings.extend(child_findings)

            node = RlmTraceNode(
                node_id=node_prefix,
                depth=depth,
                role="sub_reader",
                action=f"read_section({section_number})",
                model_used=self.sub_provider.profile.model,
                prompt_tokens_est=sp_tok,
                response_tokens_est=sr_tok,
                duration_ms=(time.perf_counter() - sub_t0) * 1000.0,
                input_summary=f"manual={manual_id} §{section_number} | {sub_question[:100]}",
                output_summary=sub_ans.strip()[:260],
                citations=tuple(sec_cits[:4]),
                children=tuple(sub_children),
            )
            return node, local_findings

        for idx, (m_id, s_num, sub_q) in enumerate(section_targets, start=1):
            if subcalls_used >= self.max_subcalls:
                break
            sub_node, found = await _execute_sub_reader(
                node_prefix=f"root.sub{idx}",
                depth=1,
                manual_id=m_id,
                section_number=s_num,
                sub_question=sub_q,
            )
            if sub_node is not None:
                root_children.append(sub_node)
                sub_findings.extend(found)

        # Also inspect one code sub-reader window if code_context is present and budget remains
        if code_context and subcalls_used < self.max_subcalls:
            cg_sub_t0 = time.perf_counter()
            subcalls_used += 1
            max_depth_reached = max(max_depth_reached, 1)
            cg_prompt = (
                f"Sub-question: Identify PLC/HMI/C#/SQL symbols, fault bits, and cross-domain "
                f"edges relevant to: {question}\n\nCode Context:\n{code_context[:7000]}"
            )
            cg_ans = await self.sub_provider.complete(
                cg_prompt,
                system="You are an isolated Code Graph Sub-Reader. Summarize exact symbols and bindings.",
            )
            cp_tok = self.sub_provider.count_tokens(cg_prompt)
            cr_tok = self.sub_provider.count_tokens(cg_ans)
            _record_tokens(cp_tok, cr_tok)
            sub_findings.append(f"[Code Subgraph] {cg_ans.strip()}")
            root_children.append(
                RlmTraceNode(
                    node_id=f"root.sub{len(section_targets) + 1}",
                    depth=1,
                    role="sub_reader",
                    action="analyze_code_subgraph",
                    model_used=self.sub_provider.profile.model,
                    prompt_tokens_est=cp_tok,
                    response_tokens_est=cr_tok,
                    duration_ms=(time.perf_counter() - cg_sub_t0) * 1000.0,
                    input_summary=f"Cross-domain code subgraph ({len(discovered_code_ids)} seed(s))",
                    output_summary=cg_ans.strip()[:260],
                )
            )

        # Step 4 (Depth 0 Synthesis Call): Combine verified sub-reader findings with page/line citations
        synth_t0 = time.perf_counter()
        deduped_citations = _dedupe_citations(all_citations)[:20]
        cit_ref_list = "\n".join(
            f"- {c.source_path}"
            + (f" p.{c.page_start}" if c.page_start else "")
            + (f" §{c.section_number}" if c.section_number else "")
            + f" (L{c.line_start}-{c.line_end}): {c.title}"
            for c in deduped_citations[:12]
        )
        synth_prompt = (
            "Synthesize a clear, actionable engineering answer grounded strictly in the "
            "verified sub-reader findings and citations below.\n\n"
            f"Question: {question}\n\n"
            "Sub-Reader Findings:\n"
            + ("\n\n".join(sub_findings) if sub_findings else search_summary)
            + f"\n\nAvailable Citations:\n{cit_ref_list or '(none)'}"
        )
        synth_system = (
            "You are the R2-AI Root RLM Synthesizer. Always include explicit source, "
            "page, section, or file/line citations from the verified findings."
        )
        final_answer = await self.root_provider.complete(synth_prompt, system=synth_system)
        sp_root = self.root_provider.count_tokens(synth_prompt)
        sr_root = self.root_provider.count_tokens(final_answer)
        _record_tokens(sp_root, sr_root)

        root_children.append(
            RlmTraceNode(
                node_id="root.synth",
                depth=1,
                role="tool_call",
                action="synthesize",
                model_used=self.root_provider.profile.model,
                prompt_tokens_est=sp_root,
                response_tokens_est=sr_root,
                duration_ms=(time.perf_counter() - synth_t0) * 1000.0,
                input_summary=f"Synthesize {len(sub_findings)} sub-reader finding(s)",
                output_summary=final_answer.strip()[:240],
                citations=tuple(deduped_citations[:8]),
            )
        )

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        root_tree = RlmTraceNode(
            node_id="root",
            depth=0,
            role="root_controller",
            action="rlm_solve",
            model_used=self.root_provider.profile.model,
            prompt_tokens_est=total_prompt_tokens,
            response_tokens_est=total_completion_tokens,
            duration_ms=elapsed_ms,
            input_summary=question,
            output_summary=final_answer.strip()[:240],
            citations=tuple(deduped_citations[:8]),
            children=tuple(root_children),
        )
        stats = RlmExecutionStats(
            max_depth_configured=self.max_depth,
            max_depth_reached=max_depth_reached,
            subcalls_used=subcalls_used,
            max_subcalls_configured=self.max_subcalls,
            root_model=self.root_provider.profile.model,
            sub_model=self.sub_provider.profile.model,
            total_prompt_tokens=total_prompt_tokens,
            total_completion_tokens=total_completion_tokens,
            peak_single_call_tokens=peak_single_call_tokens,
            elapsed_ms=elapsed_ms,
        )
        return RlmQueryResponse(
            question=question,
            answer=final_answer.strip(),
            citations=tuple(deduped_citations),
            trace=root_tree,
            stats=stats,
        )


def _parse_plan_targets(
    raw: str,
    *,
    fallback_hits: Sequence[SearchHit],
    linked_sections: Sequence[tuple[str, str]],
    question: str,
    max_targets: int,
) -> list[tuple[str, str, str]]:
    """Parse Root controller's planned section targets, supplemented by deterministic fallbacks."""
    targets: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()

    match = _JSON_BLOCK_RE.search(raw)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict) and isinstance(parsed.get("section_targets"), list):
                for item in parsed["section_targets"]:
                    if not isinstance(item, dict):
                        continue
                    m_id = str(item.get("manual_id", "")).strip()
                    s_num = str(item.get("section_number", "")).strip()
                    sub_q = str(item.get("sub_question", question)).strip() or question
                    if m_id and s_num and (m_id, s_num) not in seen:
                        seen.add((m_id, s_num))
                        targets.append((m_id, s_num, sub_q))
        except json.JSONDecodeError:
            pass

    for hit in fallback_hits:
        if hit.item_type == "manual_chunk" and hit.section_number:
            # Find manual_id encoded inside chunk_id prefix `<man_id>:sec:...`
            man_id = hit.item_id.split(":sec:", 1)[0]
            pair = (man_id, hit.section_number)
            if pair not in seen:
                seen.add(pair)
                targets.append((man_id, hit.section_number, question))

    for man_id, sec_num in linked_sections:
        if (man_id, sec_num) not in seen:
            seen.add((man_id, sec_num))
            targets.append((man_id, sec_num, question))

    return targets[: max(1, min(max_targets, 4))]


def _dedupe_citations(citations: Sequence[RlmCitation]) -> list[RlmCitation]:
    seen: set[tuple[str, str | None, int | None, int]] = set()
    unique: list[RlmCitation] = []
    for c in citations:
        key = (c.source_path, c.section_number, c.page_start, c.line_start)
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique
