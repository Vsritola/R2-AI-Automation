"""Structured Text (IEC 61131-3 ST) parser.

Parses TwinCAT/IEC 61131-3 Structured Text source (POU/DUT/GVL bodies via
the TwinCAT XML container, or plain `.st`/`.exp` exports) into graph nodes
and edges (blueprint §6 ST v1 scope).

``ParserResult``, ``Parser``, ``DegradationStage`` and the ``WARN_*`` codes
are frozen in ``parsers/base.py``; ``GraphNode``/``GraphEdge`` are frozen in
``graph/models.py``. Both are imported when needed, never redefined here.

Behavioural contract (unchanged from the skeleton, blueprint §6): ``parse``
never raises on malformed input; it returns a degraded ``ParserResult``
carrying warnings, because ingest must never abort on a bad file or discard
codebase context. Only ``OSError`` from an unreadable path propagates.

Design, recorded in decision 0012:

* **Two-pass architecture (Decision W3-D1, approved).** This module emits
  ``declares`` edges only (parent -> child, both ids locally derivable).
  Call/read/write references cannot be given a ``dst`` node id at
  single-file parse time -- the callee usually lives in another file -- so
  each reference is recorded as a structured entry (text + already
  line-map-resolved ``span``) on the declaring node's ``attrs``
  (``calls``, ``reads``, ``writes``, ``direct_addresses``, ``pragmas``,
  ``std_fb_instances``). W5's graph builder (S2-8) resolves these into
  ``calls``/``reads``/``writes``/``tag_bind`` edges.
* **Tolerated constructs (Decision W3-D2, approved).** Pragmas, direct
  addresses and pointer dereferences are recorded in ``attrs`` without
  emitting a warning or dropping the degradation stage -- blueprint §6
  calls these "tolerated and preserved", and a warning-per-pragma would
  make acceptance criterion 6 unfalsifiable.
* **Pipeline order.** unwrap (TwinCAT containers only) -> parse the
  *extracted* text producing extracted-coordinate spans -> resolve every
  span with ``LineMap.resolve_span`` -> only then construct
  ``GraphNode``/``GraphEdge``. Spans are always in original source-file
  coordinates (blueprint §5); they are resolved before node construction,
  never patched afterwards.
* **Comment/string masking before keyword scanning.** ``(* ... *)``
  comments (nested), ``//`` line comments and ``'...'``/``"..."`` string
  literals are blanked to spaces (preserving length and newlines, so
  positions stay valid) before any keyword or block-balance scan. A
  scanner that skips this step mis-balances on the
  ``Pragmas_DirectAddress.TcPOU`` fixture by design.
* **GVL bodies.** A `.TcGVL`'s `<Declaration>` has no wrapping unit
  keyword (`FUNCTION_BLOCK`/`PROGRAM`/`FUNCTION`/`TYPE`), and `NodeKind`
  has no member for a bare global variable list. Its variable
  declarations are therefore merged into the `FILE` node's own
  ``attrs["vars"]`` rather than a synthetic node.
* **Node/kind mapping.** `FILE` once per file; `POU` for
  `PROGRAM`/`FUNCTION_BLOCK`; `FUNCTION` for `FUNCTION`; `METHOD` for a
  `<Method>` (no ``st_kind``), and also for `<Action>`
  (``st_kind="action"``) and property accessors
  (``st_kind="property_get"``/``"property_set"``, identified by the
  member path's trailing ``.Get``/``.Set`` segment -- the frozen
  ``LineMapBlock`` does not itself tag which XML element produced a
  block); `CLASS` for `TYPE ... STRUCT`/`ENUM`/alias declarations.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from backend.app.graph.models import (
    CONFIDENCE_EXACT,
    Domain,
    EdgeKind,
    EvidenceRef,
    GraphEdge,
    GraphNode,
    NodeKind,
    Span,
    derive_node_id,
)
from backend.app.parsers.base import ParserResult, content_hash_bytes
from backend.app.parsers.degradation import (
    WARN_ENCODING_REPLACED,
    LadderTracker,
    chunk_text,
)
from backend.app.parsers.line_map import BlockKind, LineMap, LineMapBlock
from backend.app.parsers.twincat_unwrap import unwrap

# New warning codes this module owns (recorded in decision 0012).
WARN_ST_UNBALANCED_BLOCK = "WARN_ST_UNBALANCED_BLOCK"
WARN_PARSE_INTERNAL_ERROR = "WARN_PARSE_INTERNAL_ERROR"

#: Emitted once per file when `_derive_project`'s ladder misses both real
#: rungs and the PLC project name is a fallback rather than a value read out
#: of a project file (`DEF-57`, record `0076` decision 6). The fallback is
#: still a guess -- a better-chosen one -- and `DEF-34`'s principle is that
#: the product says so rather than guessing quietly.
WARN_PROJECT_NOT_DERIVED = "WARN_PROJECT_NOT_DERIVED"

_CONTAINER_SUFFIXES = (".tcpou", ".tcdut", ".tcgvl")

_UNIT_KEYWORD_RE = re.compile(
    r"^\s*(FUNCTION_BLOCK|PROGRAM|FUNCTION|TYPE)\s+(\w+)", re.IGNORECASE
)
_TOP_LEVEL_UNIT_RE = re.compile(
    r"^[ \t]*(PROGRAM|FUNCTION_BLOCK|FUNCTION)\s+(\w+)",
    re.IGNORECASE | re.MULTILINE,
)
_PRAGMA_RE = re.compile(r"\{[^{}]*\}")
_DIRECT_ADDRESS_RE = re.compile(r"\bAT\s+(%[IQM][A-Za-z]*\d*\*?)", re.IGNORECASE)
_STD_FB_RE = re.compile(
    r"\b(\w+)\s*:\s*(TON|TOF|TP|R_TRIG|F_TRIG)\b", re.IGNORECASE
)
_VAR_DECL_RE = re.compile(
    r"^[ \t]*(\w+)\s*(?:AT\s+%[\w.*]+)?\s*:\s*[^;]+;", re.IGNORECASE | re.MULTILINE
)
_ASSIGN_RE = re.compile(r"([A-Za-z_][\w.^]*)\s*:=\s*([^;]+);")
_CALL_RE = re.compile(r"\b(\w+(?:\^\.\w+)?)\s*\(")
_CONTROL_TOKEN_RE = re.compile(
    r"\b(END_IF|END_CASE|END_FOR|END_WHILE|END_REPEAT|"
    r"IF|CASE|FOR|WHILE|REPEAT|ELSIF|ELSE|UNTIL)\b",
    re.IGNORECASE,
)
_OPEN_TOKENS = {"IF", "CASE", "FOR", "WHILE", "REPEAT"}
_CLOSE_MAP = {
    "END_IF": "IF",
    "END_CASE": "CASE",
    "END_FOR": "FOR",
    "END_WHILE": "WHILE",
    "END_REPEAT": "REPEAT",
}
_CALL_KEYWORD_EXCLUDE = {
    "IF",
    "FOR",
    "WHILE",
    "CASE",
    "UNTIL",
    "REPEAT",
    "SUPER",
    "THIS",
}


def _mask_comments_and_strings(text: str) -> str:
    """Blank `(* ... *)` (nested), `//` comments and string literals.

    Length- and newline-preserving: every masked character becomes a
    single space, so line/column positions computed against the result
    still address the same characters in the original text.
    """
    out = list(text)
    n = len(text)
    i = 0
    depth = 0
    while i < n:
        two = text[i : i + 2]
        if depth == 0 and two == "//":
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
            continue
        if two == "(*":
            depth += 1
            out[i] = " "
            out[i + 1] = " "
            i += 2
            continue
        if depth > 0 and two == "*)":
            depth -= 1
            out[i] = " "
            out[i + 1] = " "
            i += 2
            continue
        if depth > 0:
            if text[i] != "\n":
                out[i] = " "
            i += 1
            continue
        if text[i] in ("'", '"'):
            quote = text[i]
            out[i] = " "
            i += 1
            while i < n and text[i] != quote:
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            if i < n:
                out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)

def mask_comments_and_strings(text: str) -> str:
    """Public form of `_mask_comments_and_strings`, for one named consumer.

    `backend/app/verification/subset.py` (block `P14-C`) needs exactly this
    primitive: a mask that blanks comments and string literals while
    preserving length and newlines, so a construct position computed against
    the masked text still addresses the same characters of the original. It
    could have imported the private name -- there is no ruff configuration
    file in this repository, so the default rule set applies and none of it
    forbids a cross-module private import -- and that is the reason not to:
    the coupling would be invisible to anyone later refactoring this module,
    rather than illegal. Naming the consumer here makes it legible.

    This is a wrapper and not a rename. Every existing call site still calls
    the private name, unchanged (`P14-C` exit criterion **E7**).
    """
    return _mask_comments_and_strings(text)


def _check_balance(masked_text: str) -> tuple[bool, set[str]]:
    """Whether IF/CASE/FOR/WHILE/REPEAT blocks close correctly.

    Returns ``(balanced, found)`` where ``found`` is the lowercase set of
    construct keywords observed (pushed or expected), used to prove "all
    five control constructs ... are recorded" without a second pass.
    """
    stack: list[str] = []
    found: set[str] = set()
    balanced = True
    for match in _CONTROL_TOKEN_RE.finditer(masked_text):
        token = match.group(1).upper()
        if token in _OPEN_TOKENS:
            stack.append(token)
            found.add(token.lower())
        elif token in _CLOSE_MAP:
            expected = _CLOSE_MAP[token]
            found.add(expected.lower())
            if stack and stack[-1] == expected:
                stack.pop()
            else:
                balanced = False
                if stack:
                    stack.pop()
        # ELSIF / ELSE / UNTIL never push or pop.
    if stack:
        balanced = False
    return balanced, found


def _line_col(text: str, pos: int, base_line: int) -> tuple[int, int]:
    line = base_line + text.count("\n", 0, pos)
    col = pos - (text.rfind("\n", 0, pos) + 1)
    return line, col


def _span_for(text: str, start: int, end: int, base_line: int) -> Span:
    start_line, start_col = _line_col(text, start, base_line)
    end_line, end_col = _line_col(text, end, base_line)
    return Span(
        start_line=start_line, start_col=start_col, end_line=end_line, end_col=end_col
    )


def _stored_span(span: Span) -> dict[str, Any]:
    """The JSON-primitive form of a span, for storage inside ``attrs``.

    Decision ``0016`` Q2 (DEF-23): every value a parser puts in
    ``GraphNode.attrs`` must be JSON-primitive, because ``attrs`` is
    persisted by ``store._execute_node_upserts`` with ``json.dumps`` — which
    refuses a pydantic model — and crosses the IPC boundary to a C# client
    that has no pydantic. ``GraphNode.attrs`` is typed ``dict[str, Any]`` and
    declared ``"type": "object"`` in the contract, so the wire shape was
    always JSON; the producer owes it.

    ``Span`` construction is deliberately unchanged everywhere else: only the
    *stored* form differs, and ``builder.py`` reconstructs a model with
    ``Span(**entry["span"])`` when it needs one. This amends ``0012``'s
    Decision W3-D1 entry shape in writing (``0016`` "Not changed", item 1).
    """
    return span.model_dump()


def _extract_pragmas(text: str, base_line: int) -> list[dict[str, Any]]:
    """Verbatim `{...}` pragma/attribute text -- always from unmasked text."""
    return [
        {
            "text": m.group(0),
            "span": _stored_span(_span_for(text, m.start(), m.end(), base_line)),
        }
        for m in _PRAGMA_RE.finditer(text)
    ]


def _extract_direct_addresses(masked_text: str, base_line: int) -> list[dict[str, Any]]:
    return [
        {
            "text": m.group(1),
            "span": _stored_span(
                _span_for(masked_text, m.start(1), m.end(1), base_line)
            ),
        }
        for m in _DIRECT_ADDRESS_RE.finditer(masked_text)
    ]


def _extract_std_fb_instances(masked_text: str, base_line: int) -> list[dict[str, Any]]:
    return [
        {
            "text": m.group(0),
            "span": _stored_span(
                _span_for(masked_text, m.start(), m.end(), base_line)
            ),
        }
        for m in _STD_FB_RE.finditer(masked_text)
    ]


def _extract_vars(masked_text: str, base_line: int) -> list[dict[str, Any]]:
    return [
        {
            "text": m.group(1),
            "span": _stored_span(
                _span_for(masked_text, m.start(1), m.end(1), base_line)
            ),
        }
        for m in _VAR_DECL_RE.finditer(masked_text)
    ]


def _extract_writes_and_reads(
    masked_text: str, base_line: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """`:=` assignments: LHS is a write, the RHS expression text is a read.

    A v1 approximation (recorded in decision 0012): conditional/loop
    expressions are not separately tokenized as reads in this wave.
    """
    writes: list[dict[str, Any]] = []
    reads: list[dict[str, Any]] = []
    for m in _ASSIGN_RE.finditer(masked_text):
        lhs_start, lhs_end = m.start(1), m.end(1)
        writes.append(
            {
                "text": m.group(1),
                "span": _stored_span(
                    _span_for(masked_text, lhs_start, lhs_end, base_line)
                ),
            }
        )
        rhs = m.group(2).strip()
        if rhs:
            rhs_start = m.start(2)
            rhs_end = m.end(2)
            reads.append(
                {
                    "text": rhs,
                    "span": _stored_span(
                        _span_for(masked_text, rhs_start, rhs_end, base_line)
                    ),
                }
            )
    return writes, reads


def _extract_calls(masked_text: str, base_line: int) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for m in _CALL_RE.finditer(masked_text):
        name = m.group(1)
        if name.split("^")[0].upper() in _CALL_KEYWORD_EXCLUDE and "^" not in name:
            continue
        out.append(
            {
                "text": name,
                "span": _stored_span(
                    _span_for(masked_text, m.start(1), m.end(1), base_line)
                ),
            }
        )
    return out


def _resolve_all(
    line_map: LineMap,
    member_path: str,
    block_kind: BlockKind,
    entries: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    resolved: list[dict[str, Any]] = []
    for entry in entries:
        # `entry["span"]` is the JSON-primitive form (`0016` Q2), so it is
        # reconstructed into the model `LineMap.resolve_span` requires and
        # stored back as primitives. Resolution still happens at parse time,
        # before any node is constructed -- blueprint §5's rule that a stored
        # span is always in original source coordinates is unchanged.
        extracted_span = Span(**entry["span"])
        resolved_span = line_map.resolve_span(member_path, block_kind, extracted_span)
        resolved.append({**entry, "span": _stored_span(resolved_span)})
    return resolved


def _block_span(block: LineMapBlock) -> Span:
    """A node's own span: the container line the block starts on.

    Uses ``container_start_line`` directly rather than
    ``LineMap.resolve_span`` because an empty declaration block (a
    property accessor's `<Declaration><![CDATA[]]></Declaration>`)
    "contains" no extracted line at all, so resolving *through* it would
    raise. ``container_start_line`` is always populated regardless.
    """
    start_line = block.container_start_line
    start_col = block.container_first_line_col_offset
    end_line = block.resolve(block.extracted_end_line) if block.extracted_line_count > 0 else start_line
    return Span(start_line=start_line, start_col=start_col, end_line=end_line, end_col=0)


def _member_span(
    decl_block: LineMapBlock | None, impl_block: LineMapBlock | None
) -> Span:
    """A member node's own span: the union of its blocks (`DEF-33`, `P4-D`).

    Built from `_block_span` of each present block so the empty-block
    handling lives in one place: an empty declaration still contributes its
    `container_start_line` rather than raising, and the union keeps the
    first-starting block's line and column, so no `start_line` moves
    relative to the single-block span this replaces. Callers guarantee at
    least one block is present.
    """
    spans = [_block_span(b) for b in (decl_block, impl_block) if b is not None]
    assert spans
    first = min(spans, key=lambda s: (s.start_line, s.start_col))
    return Span(
        start_line=first.start_line,
        start_col=first.start_col,
        end_line=max(s.end_line for s in spans),
        end_col=0,
    )


def _declares_edge(parent_id: str, child: GraphNode) -> GraphEdge:
    return GraphEdge(
        src=parent_id,
        dst=child.id,
        kind=EdgeKind.DECLARES,
        confidence=CONFIDENCE_EXACT,
        evidence=[EvidenceRef(file=child.file, span=child.span)],
    )


def _classify_type_kind(decl_text: str) -> str:
    if re.search(r"\bSTRUCT\b", decl_text, re.IGNORECASE):
        return "struct"
    if re.search(r"\bENUM\b|\(.*\)\s*;", decl_text, re.IGNORECASE):
        return "enum"
    return "alias"


def _collect_member_attrs(
    line_map: LineMap | None,
    member_path: str,
    decl_block: LineMapBlock | None,
    impl_block: LineMapBlock | None,
    decl_text: str,
    impl_text: str,
) -> dict[str, Any]:
    pragmas: list[dict[str, Any]] = []
    direct_addresses: list[dict[str, Any]] = []
    std_fb: list[dict[str, Any]] = []
    var_entries: list[dict[str, Any]] = []
    calls: list[dict[str, Any]] = []
    writes: list[dict[str, Any]] = []
    reads: list[dict[str, Any]] = []
    control_found: set[str] = set()

    def resolve(kind: BlockKind, entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if line_map is None:
            return entries
        return _resolve_all(line_map, member_path, kind, entries)

    if decl_block is not None and decl_text:
        masked_decl = _mask_comments_and_strings(decl_text)
        base = decl_block.extracted_start_line
        pragmas += resolve(decl_block.block_kind, _extract_pragmas(decl_text, base))
        direct_addresses += resolve(
            decl_block.block_kind, _extract_direct_addresses(masked_decl, base)
        )
        std_fb += resolve(
            decl_block.block_kind, _extract_std_fb_instances(masked_decl, base)
        )
        var_entries += resolve(decl_block.block_kind, _extract_vars(masked_decl, base))

    if impl_block is not None and impl_text:
        masked_impl = _mask_comments_and_strings(impl_text)
        base = impl_block.extracted_start_line
        pragmas += resolve(impl_block.block_kind, _extract_pragmas(impl_text, base))
        direct_addresses += resolve(
            impl_block.block_kind, _extract_direct_addresses(masked_impl, base)
        )
        w, r = _extract_writes_and_reads(masked_impl, base)
        writes += resolve(impl_block.block_kind, w)
        reads += resolve(impl_block.block_kind, r)
        calls += resolve(impl_block.block_kind, _extract_calls(masked_impl, base))
        _, control_found = _check_balance(masked_impl)

    return {
        "pragmas": pragmas,
        "direct_addresses": direct_addresses,
        "std_fb_instances": std_fb,
        "vars": var_entries,
        "calls": calls,
        "reads": reads,
        "writes": writes,
        "control_constructs": sorted(control_found),
    }


def _derive_project(
    path: Path, project_root: Path | None = None
) -> tuple[str, bool]:
    """Nearest ancestor `*.plcproj`, else nearest `*.tsproj`, else a fallback.

    Bounded by a `.git` ancestor, the filesystem root, or 20 levels,
    whichever comes first (recorded in decision 0012).

    SENSE 3 of three: the **PLC project**. This is the value stamped on every
    `GraphNode.project` and the one `GraphQuery.projects` filters on, and it
    is generally *not* the ingest's source-directory name -- `PlantLine_PLC`
    against `PlantLine` on the bundled corpus. See `CONTEXT.md`, "project --
    three different things wear this name". The value is also folded into
    `derive_node_id`, so changing what is stamped invalidates every stored
    node id and is a migration rather than an edit.

    Returns `(name, derived)`. **`derived` is `False` when both real rungs
    missed** and the name is a fallback, which is what lets the caller warn
    exactly once per file without walking the tree a second time to find out
    which rung answered (`0076` decision 6).

    `project_root` is the root of the directory being ingested, and it is the
    fallback when supplied (`0076` decision 5). Withheld -- the default, and
    every construction outside `project_walk` -- the fallback stays the
    file's immediate parent folder, which is what it has always been. That
    parent-folder guess is `DEF-57`: in a nested tree it is a different
    answer for every subdirectory, so one solution reports as many PLC
    projects as it has container-holding folders. Only `.name` is ever taken
    from `project_root`; nothing absolute reaches a node id (DEF-18).
    """
    start = path.resolve().parent

    def walk(pattern: str) -> str | None:
        current = start
        for _ in range(20):
            if any(current.glob(pattern)):
                return current.name
            if (current / ".git").exists():
                return None
            parent = current.parent
            if parent == current:
                return None
            current = parent
        return None

    found = walk("*.plcproj") or walk("*.tsproj")
    if found is not None:
        return found, True

    if project_root is not None:
        # `resolve()` for the degenerate relative form only -- `Path(".").name`
        # is the empty string, and an empty project would stamp every node with
        # nothing at all.
        return project_root.resolve().name, False

    return start.name, False


def _decode_text(raw: bytes, file: str, tracker: LadderTracker) -> str:
    """`utf-8-sig` -> `cp1252` -> lossy `utf-8`, matching the unwrap ladder."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            return raw.decode("cp1252")
        except UnicodeDecodeError:
            text = raw.decode("utf-8", errors="replace")
            tracker.note(
                WARN_ENCODING_REPLACED,
                f"'{file}' could not be decoded as utf-8-sig or cp1252; "
                "undecodable bytes were replaced",
                file,
            )
            tracker.fall_back_to_regex(
                file, "lossy byte decode; structural parse abandoned"
            )
            return text


def _file_node(file: str, project: str, span: Span, attrs: dict[str, Any]) -> GraphNode:
    node_id = derive_node_id(
        kind=NodeKind.FILE, domain=Domain.PLC, project=project, file=file, qualified_name=file
    )
    return GraphNode(
        id=node_id,
        kind=NodeKind.FILE,
        name=Path(file).name,
        domain=Domain.PLC,
        project=project,
        file=file,
        span=span,
        attrs=attrs,
    )


def _chunk_fallback_nodes(
    file: str, project: str, text: str
) -> tuple[list[GraphNode], list[GraphEdge]]:
    lines = text.split("\n") if text else [""]
    total_lines = max(1, len(lines))
    span = Span(start_line=1, start_col=0, end_line=total_lines, end_col=0)
    node = _file_node(file, project, span, {"chunk_count": len(chunk_text(text))})
    return [node], []


def _parse_plain(
    file: str, project: str, text: str, tracker: LadderTracker
) -> tuple[list[GraphNode], list[GraphEdge]]:
    """Parse a plain `.st`/`.exp` file (no container, ``line_map`` stays None)."""
    masked = _mask_comments_and_strings(text)
    total_lines = max(1, len(text.split("\n")))
    file_span = Span(start_line=1, start_col=0, end_line=total_lines, end_col=0)
    file_node = _file_node(file, project, file_span, {})
    nodes: list[GraphNode] = [file_node]
    edges: list[GraphEdge] = []

    matches = list(_TOP_LEVEL_UNIT_RE.finditer(masked))
    for idx, match in enumerate(matches):
        keyword = match.group(1).upper()
        name = match.group(2)
        start_pos = match.start()
        start_line = text.count("\n", 0, start_pos) + 1
        end_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        end_line = text.count("\n", 0, end_pos)
        if end_line < start_line:
            end_line = start_line
        segment_original = text[start_pos:end_pos]
        segment_masked = masked[start_pos:end_pos]
        kind = NodeKind.POU if keyword in ("PROGRAM", "FUNCTION_BLOCK") else NodeKind.FUNCTION
        balanced, found = _check_balance(segment_masked)
        writes, reads = _extract_writes_and_reads(segment_masked, start_line)
        attrs: dict[str, Any] = {
            "pragmas": _extract_pragmas(segment_original, start_line),
            "direct_addresses": _extract_direct_addresses(segment_masked, start_line),
            "std_fb_instances": _extract_std_fb_instances(segment_masked, start_line),
            "vars": _extract_vars(segment_masked, start_line),
            "calls": _extract_calls(segment_masked, start_line),
            "writes": writes,
            "reads": reads,
            "control_constructs": sorted(found),
        }
        span = Span(start_line=start_line, start_col=0, end_line=end_line, end_col=0)
        node_id = derive_node_id(
            kind=kind, domain=Domain.PLC, project=project, file=file, qualified_name=name
        )
        node = GraphNode(
            id=node_id,
            kind=kind,
            name=name,
            domain=Domain.PLC,
            project=project,
            file=file,
            span=span,
            attrs=attrs,
        )
        nodes.append(node)
        edges.append(_declares_edge(file_node.id, node))
        if not balanced:
            tracker.note(
                WARN_ST_UNBALANCED_BLOCK,
                f"unit '{name}' has unbalanced control-flow blocks",
                file,
                span,
            )
            tracker.fall_back_to_regex(
                file, f"unit '{name}' failed block-balance check"
            )
    return nodes, edges


def _note_if_unbalanced(
    tracker: LadderTracker,
    file: str,
    member_path: str,
    part: str,
    text: str,
    span: Span,
) -> None:
    balanced, _ = _check_balance(_mask_comments_and_strings(text))
    if not balanced:
        tracker.note(
            WARN_ST_UNBALANCED_BLOCK,
            f"member '{member_path}' {part} has unbalanced control-flow blocks",
            file,
            span,
        )
        tracker.fall_back_to_regex(
            file, f"member '{member_path}' {part} failed block-balance check"
        )


def _parse_container(
    file: str,
    project: str,
    extracted_text: str,
    line_map: LineMap,
    tracker: LadderTracker,
) -> tuple[list[GraphNode], list[GraphEdge]]:
    lines = extracted_text.split("\n")

    def block_text(block: LineMapBlock | None) -> str:
        if block is None or block.extracted_line_count <= 0:
            return ""
        start_idx = block.extracted_start_line - 1
        end_idx = start_idx + block.extracted_line_count
        return "\n".join(lines[start_idx:end_idx])

    blocks_by_key: dict[tuple[str, BlockKind], LineMapBlock] = {}
    member_paths: list[str] = []
    for block in line_map.blocks:
        blocks_by_key[(block.member_path, block.block_kind)] = block
        if block.member_path not in member_paths:
            member_paths.append(block.member_path)

    root_candidates = [mp for mp in member_paths if "." not in mp]
    root_path = root_candidates[0] if root_candidates else None

    total_extracted_lines = max(1, len(lines))
    file_span = Span(start_line=1, start_col=0, end_line=total_extracted_lines, end_col=0)
    file_attrs: dict[str, Any] = {}
    file_node = _file_node(file, project, file_span, file_attrs)
    nodes: list[GraphNode] = [file_node]
    edges: list[GraphEdge] = []

    container_node: GraphNode | None = None
    if root_path is not None:
        decl_block = blocks_by_key.get((root_path, BlockKind.DECLARATION))
        impl_block = blocks_by_key.get((root_path, BlockKind.IMPLEMENTATION))
        decl_text = block_text(decl_block)
        impl_text = block_text(impl_block)
        unit_match = _UNIT_KEYWORD_RE.match(decl_text) if decl_text else None

        if unit_match is not None:
            keyword = unit_match.group(1).upper()
            unit_name = unit_match.group(2)
            kind = (
                NodeKind.POU
                if keyword in ("FUNCTION_BLOCK", "PROGRAM")
                else NodeKind.FUNCTION
                if keyword == "FUNCTION"
                else NodeKind.CLASS
            )
            assert decl_block is not None or impl_block is not None
            span = _member_span(decl_block, impl_block)
            node_id = derive_node_id(
                kind=kind,
                domain=Domain.PLC,
                project=project,
                file=file,
                qualified_name=root_path,
            )
            attrs = _collect_member_attrs(
                line_map, root_path, decl_block, impl_block, decl_text, impl_text
            )
            if keyword == "TYPE":
                attrs["st_kind"] = _classify_type_kind(decl_text)
            container_node = GraphNode(
                id=node_id,
                kind=kind,
                name=unit_name,
                domain=Domain.PLC,
                project=project,
                file=file,
                span=span,
                attrs=attrs,
            )
            nodes.append(container_node)
            edges.append(_declares_edge(file_node.id, container_node))
            if decl_block is not None:
                _note_if_unbalanced(
                    tracker, file, root_path, "declaration", decl_text, span
                )
            if impl_block is not None:
                _note_if_unbalanced(
                    tracker, file, root_path, "implementation", impl_text, span
                )
        elif decl_block is not None and decl_text:
            # GVL-style bare global variable list: no wrapping unit keyword
            # and no `NodeKind` member for it -- merge into the FILE node.
            masked_decl = _mask_comments_and_strings(decl_text)
            raw_vars = _extract_vars(masked_decl, decl_block.extracted_start_line)
            file_node.attrs["vars"] = _resolve_all(
                line_map, root_path, decl_block.block_kind, raw_vars
            )

    parent_id = container_node.id if container_node is not None else file_node.id
    child_paths = [mp for mp in member_paths if mp != root_path]

    def sort_key(mp: str) -> int:
        d = blocks_by_key.get((mp, BlockKind.DECLARATION))
        i = blocks_by_key.get((mp, BlockKind.IMPLEMENTATION))
        b = d or i
        return b.extracted_start_line if b is not None else 0

    child_paths.sort(key=sort_key)

    for member_path in child_paths:
        decl_block = blocks_by_key.get((member_path, BlockKind.DECLARATION))
        impl_block = blocks_by_key.get((member_path, BlockKind.IMPLEMENTATION))
        decl_text = block_text(decl_block)
        impl_text = block_text(impl_block)
        if decl_block is None and impl_block is None:
            continue

        last_segment = member_path.rsplit(".", 1)[-1]
        st_kind: str | None
        if last_segment.casefold() in ("get", "set"):
            st_kind = "property_get" if last_segment.casefold() == "get" else "property_set"
            display_name = member_path.split(".", 1)[1] if "." in member_path else member_path
        elif decl_text and re.match(r"^\s*METHOD\b", decl_text, re.IGNORECASE):
            st_kind = None
            display_name = last_segment
        else:
            st_kind = "action"
            display_name = last_segment

        span = _member_span(decl_block, impl_block)
        node_id = derive_node_id(
            kind=NodeKind.METHOD,
            domain=Domain.PLC,
            project=project,
            file=file,
            qualified_name=member_path,
        )
        attrs = _collect_member_attrs(
            line_map, member_path, decl_block, impl_block, decl_text, impl_text
        )
        if st_kind is not None:
            attrs["st_kind"] = st_kind
        child_node = GraphNode(
            id=node_id,
            kind=NodeKind.METHOD,
            name=display_name,
            domain=Domain.PLC,
            project=project,
            file=file,
            span=span,
            attrs=attrs,
        )
        nodes.append(child_node)
        edges.append(_declares_edge(parent_id, child_node))
        if decl_block is not None:
            _note_if_unbalanced(tracker, file, member_path, "declaration", decl_text, span)
        if impl_block is not None:
            _note_if_unbalanced(tracker, file, member_path, "implementation", impl_text, span)

    return nodes, edges


class StructuredTextParser:
    """Parser for IEC 61131-3 Structured Text source files.

    ``version`` is part of this parser's index-invalidation contract
    (`base.py` lines 120-124): bumping it invalidates every row this
    parser previously produced, so it changes only when this module's
    extraction behaviour changes in a way callers must not silently keep
    stale results for.
    """

    def __init__(self, project_root: Path | None = None) -> None:
        """`project_root` is the directory an ingest is walking.

        Supplied, it becomes `_derive_project`'s fallback when no project
        file is found anywhere above a file -- one name for the whole tree
        instead of one per subdirectory (`DEF-57`, `0076` decision 5).
        `project_walk.py` is the only place in application code that passes
        it; every other construction keeps today's behaviour by default.

        It arrives through the **constructor** rather than through
        `parse(self, path)`, whose protocol signature (`base.py:196`) is a
        declared contract with a conformance test and a `FakeParser` standing
        on it. Widening that signature to carry a value only one caller can
        supply would be a public-contract change for an implementation
        detail.
        """
        self._project_root = project_root

    @property
    def name(self) -> str:
        return "st"

    @property
    def version(self) -> str:
        # 1.1.0 -> 1.2.0 at P9-H2. What `_derive_project` returns is folded
        # into `derive_node_id`, so rows produced by the old fallback carry
        # ids this parser would no longer produce. Owed by the contract in
        # this class's docstring, not by the blast radius: the repository
        # corpus keeps every node id it had, because `PlantLine_PLC.plcproj`
        # is present there and the fallback never fires (`0076` decision 5).
        return "1.2.0"

    @property
    def suffixes(self) -> tuple[str, ...]:
        return (".st", ".exp", ".tcpou", ".tcdut", ".tcgvl")

    def can_parse(self, path: Path) -> bool:
        """Suffix check only. Must not read the file (`base.py` line 193)."""
        return path.suffix.casefold() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        """Parse one ST source file.

        Never raises on malformed input; only ``OSError`` from an
        unreadable ``path`` propagates.
        """
        file = path.as_posix()
        raw = path.read_bytes()
        content_hash = content_hash_bytes(raw)
        project, project_derived = _derive_project(path, self._project_root)
        suffix = path.suffix.casefold()

        line_map: LineMap | None = None
        try:
            if suffix in _CONTAINER_SUFFIXES:
                unwrap_result = unwrap(path)
                tracker = unwrap_result.tracker
                line_map = unwrap_result.line_map
                extracted_text = unwrap_result.extracted_text
                if line_map is None:
                    nodes, edges = _chunk_fallback_nodes(file, project, extracted_text)
                else:
                    nodes, edges = _parse_container(
                        file, project, extracted_text, line_map, tracker
                    )
            else:
                tracker = LadderTracker()
                text = _decode_text(raw, file, tracker)
                nodes, edges = _parse_plain(file, project, text, tracker)
        except Exception as exc:  # noqa: BLE001 - parser must never raise
            tracker = LadderTracker()
            tracker.note(
                WARN_PARSE_INTERNAL_ERROR,
                f"unexpected internal error while parsing '{file}': {exc}",
                file,
            )
            tracker.fall_back_to_chunk(
                file, "unexpected internal error; falling back to chunk-level indexing"
            )
            fallback_text = raw.decode("utf-8", errors="replace")
            nodes, edges = _chunk_fallback_nodes(file, project, fallback_text)
            line_map = None

        # Noted here, at the single exit, because `tracker` is in scope on all
        # three branches above and the stage it holds is the stage the parse
        # actually reached. `note` is non-degrading: a clean structured parse
        # that merely could not name its project reports `structured`, which
        # is accurate -- nothing degraded, and `DegradationStage` has three
        # rungs and no "unknown" (`0076` decision 6).
        #
        # ONCE PER FILE, and that is forced rather than chosen. `index_file`
        # owns `DELETE FROM ingest_warnings WHERE file = ?` and
        # `append_warnings` runs once per ingest after it (`0024` Q3), so a
        # warning whose `file` names anything that is not an indexed file has
        # nothing that will ever wipe it and would gain a row on every
        # ingest, forever.
        if not project_derived:
            tracker.note(
                WARN_PROJECT_NOT_DERIVED,
                f"no *.plcproj or *.tsproj above '{file}'; "
                f"the PLC project name falls back to '{project}'",
                file,
            )

        return ParserResult(
            source_file=file,
            nodes=nodes,
            edges=edges,
            warnings=tracker.warnings,
            line_map=line_map,
            stage=tracker.stage,
            content_hash=content_hash,
            parser_name=self.name,
            parser_version=self.version,
        )


__all__ = [
    "WARN_ST_UNBALANCED_BLOCK",
    "WARN_PARSE_INTERNAL_ERROR",
    "WARN_PROJECT_NOT_DERIVED",
    "StructuredTextParser",
]
