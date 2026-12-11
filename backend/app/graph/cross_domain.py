"""Cross-domain graph linker: HMI `tag_bind`, C#/QuickScript `sql_touches`, & `manual_mentions`."""

from __future__ import annotations

import re

from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    CONFIDENCE_NORMALIZED,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    NodeKind,
    Span,
    normalized_name,
)
from backend.app.graph.store import GraphStore
from backend.app.manuals.store import ManualStore

_SQL_STMT_TARGET_RE = re.compile(
    r"\b(?:FROM|INTO|UPDATE|JOIN|TABLE|CALL|EXEC(?:UTE)?)\s+"
    r"(?:`?[A-Za-z_][A-Za-z0-9_]*`?\.)?`?([A-Za-z_][A-Za-z0-9_]*)`?",
    re.IGNORECASE,
)
_QUOTED_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{2,63}$")
_QUALIFIED_SEGMENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

_PLC_BINDABLE_KINDS = frozenset(
    {
        NodeKind.POU.value,
        NodeKind.FUNCTION.value,
        NodeKind.CLASS.value,
        NodeKind.METHOD.value,
    }
)


def _node_ref_evidence(file: str, span: Span, line_override: int | None = None) -> list[EvidenceRef]:
    if line_override is not None and line_override >= 1:
        ev_span = Span(
            start_line=line_override,
            start_col=0,
            end_line=line_override,
            end_col=0,
        )
    else:
        ev_span = span
    return [EvidenceRef(file=file, span=ev_span)]


def link_cross_domain_edges(store: GraphStore) -> dict[str, int]:
    """Derive cross-domain `tag_bind`, `sql_touches`, and `manual_mentions` edges."""
    import json

    with store._reader_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, kind, name, name_normalized, domain, project, file,
                   span_start_line, span_start_col, span_end_line, span_end_col,
                   attrs_json
            FROM nodes
            """
        ).fetchall()

    plc_by_exact: dict[str, list[str]] = {}
    plc_by_norm: dict[str, list[str]] = {}
    hmi_tags_by_fold: dict[str, str] = {}
    sql_targets_by_fold: dict[str, list[str]] = {}
    hmi_tag_rows: list[tuple[str, str, str, Span, dict[str, object]]] = []
    caller_nodes: list[tuple[str, str, str, str, Span, dict[str, object]]] = []

    for row in rows:
        nid, kind, name, name_norm, domain, _proj, file, sl, sc, el, ec, attrs_json = row
        nid_s = str(nid)
        kind_s = str(kind)
        name_s = str(name)
        norm_s = str(name_norm)
        domain_s = str(domain)
        span = Span(start_line=int(sl), start_col=int(sc), end_line=int(el), end_col=int(ec))
        attrs = json.loads(str(attrs_json))

        if domain_s == Domain.PLC.value and kind_s in _PLC_BINDABLE_KINDS:
            plc_by_exact.setdefault(name_s.casefold(), []).append(nid_s)
            plc_by_norm.setdefault(norm_s, []).append(nid_s)
        elif domain_s == Domain.HMI.value and kind_s == NodeKind.HMI_TAG.value:
            hmi_tags_by_fold[name_s.casefold()] = nid_s
            hmi_tag_rows.append((nid_s, name_s, str(file), span, attrs))
        elif domain_s == Domain.SQL.value and kind_s in {
            NodeKind.DB_TABLE.value,
            NodeKind.DB_ROUTINE.value,
        }:
            sql_targets_by_fold.setdefault(name_s.casefold(), []).append(nid_s)
            # Also index unqualified leaf for `schema`.`table` names.
            if "." in name_s:
                leaf = name_s.split(".")[-1].strip("`\"[] ")
                sql_targets_by_fold.setdefault(leaf.casefold(), []).append(nid_s)

        if kind_s in {
            NodeKind.CLASS.value,
            NodeKind.METHOD.value,
            NodeKind.FUNCTION.value,
            NodeKind.SCRIPT.value,
            NodeKind.FILE.value,
        }:
            caller_nodes.append((nid_s, kind_s, domain_s, str(file), span, attrs))

    edges_to_upsert: list[GraphEdge] = []
    seen_edge_keys: set[tuple[str, str, str]] = set()
    tag_bind_count = 0
    sql_touches_count = 0

    def _add_edge(edge: GraphEdge) -> bool:
        key = (edge.src, edge.dst, edge.kind.value)
        if edge.src == edge.dst or key in seen_edge_keys:
            return False
        seen_edge_keys.add(key)
        edges_to_upsert.append(edge)
        return True

    # 1. HMI Tag -> PLC Symbol (`tag_bind`)
    for tag_id, tag_name, file, span, attrs in hmi_tag_rows:
        candidates: list[tuple[str, float]] = []
        fields = attrs.get("fields")
        if isinstance(fields, dict):
            item_name = str(fields.get("ItemName", "") or "").strip()
            comment = str(fields.get("Comment", "") or "").strip()
            if item_name and not item_name.isdigit():
                for seg in reversed(_QUALIFIED_SEGMENT_RE.findall(item_name)):
                    if len(seg) >= 3:
                        candidates.append((seg, CONFIDENCE_EXACT))
            for tok in _QUALIFIED_SEGMENT_RE.findall(comment):
                if "_" in tok and len(tok) >= 4:
                    candidates.append((tok, CONFIDENCE_NORMALIZED))
        candidates.append((tag_name, CONFIDENCE_NORMALIZED))

        for candidate, conf in candidates:
            targets = plc_by_exact.get(candidate.casefold())
            effective_conf = conf
            if not targets:
                targets = plc_by_norm.get(normalized_name(candidate))
                effective_conf = min(conf, CONFIDENCE_NORMALIZED)
            if not targets:
                continue
            for dst_id in targets:
                if _add_edge(
                    GraphEdge(
                        src=tag_id,
                        dst=dst_id,
                        kind=EdgeKind.TAG_BIND,
                        confidence=effective_conf,
                        evidence=_node_ref_evidence(file, span),
                    )
                ):
                    tag_bind_count += 1
            break

    # 2. C# / QuickScript -> SQL (`sql_touches`) and QuickScript remote_references -> HMI/PLC (`tag_bind`)
    for caller_id, _kind, _domain, file, span, attrs in caller_nodes:
        literals = attrs.get("string_literals")
        if isinstance(literals, list):
            for lit in literals:
                if not isinstance(lit, dict):
                    continue
                lit_text = str(lit.get("text", "") or "").strip().strip("\"'")
                line_no = lit.get("start_line")
                line_int = int(line_no) if isinstance(line_no, int) else None
                if not lit_text:
                    continue
                matched_sql_names: list[tuple[str, float]] = [
                    (m.group(1), CONFIDENCE_EXACT)
                    for m in _SQL_STMT_TARGET_RE.finditer(lit_text)
                ]
                if _QUOTED_IDENT_RE.match(lit_text):
                    matched_sql_names.append((lit_text, CONFIDENCE_NORMALIZED))
                for sql_name, conf in matched_sql_names:
                    for dst_id in sql_targets_by_fold.get(sql_name.casefold(), ()):
                        if _add_edge(
                            GraphEdge(
                                src=caller_id,
                                dst=dst_id,
                                kind=EdgeKind.SQL_TOUCHES,
                                confidence=conf,
                                evidence=_node_ref_evidence(file, span, line_int),
                            )
                        ):
                            sql_touches_count += 1

        # QuickScript remote references (`AccessName:Tag` or `Tag`) -> `hmi_tag` or PLC node (`tag_bind`).
        remote_refs = attrs.get("remote_references")
        if isinstance(remote_refs, list):
            for rref in remote_refs:
                raw_ref = str(rref or "").strip()
                if not raw_ref:
                    continue
                leaf = raw_ref.split(":")[-1].split(".")[-1].strip()
                hmi_dst = hmi_tags_by_fold.get(leaf.casefold())
                if hmi_dst and _add_edge(
                    GraphEdge(
                        src=caller_id,
                        dst=hmi_dst,
                        kind=EdgeKind.TAG_BIND,
                        confidence=CONFIDENCE_EXACT,
                        evidence=_node_ref_evidence(file, span),
                    )
                ):
                    tag_bind_count += 1
                for plc_dst in plc_by_exact.get(leaf.casefold(), ()):
                    if _add_edge(
                        GraphEdge(
                            src=caller_id,
                            dst=plc_dst,
                            kind=EdgeKind.TAG_BIND,
                            confidence=CONFIDENCE_NORMALIZED,
                            evidence=_node_ref_evidence(file, span),
                        )
                    ):
                        tag_bind_count += 1

    if edges_to_upsert:
        store.upsert_edges(edges_to_upsert)

    manual_mentions_count = ManualStore(store).link_manual_mentions()
    return {
        "tag_bind": tag_bind_count,
        "sql_touches": sql_touches_count,
        "manual_mentions": manual_mentions_count,
    }
