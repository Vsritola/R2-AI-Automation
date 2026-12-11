"""The C# reader: type declarations and members with bodies from the pinned grammar's tree, every string literal kept on its node, no call edges.

Record `0190` (`P17-G`). The third reader in this package built on a grammar:
`tree-sitter-c-sharp` 0.23.5, pinned in `backend/pyproject.toml` and both
hashed locks. Every node is in domain `app`, which does not fold case
(`CASE_FOLDING_DOMAINS` in `graph/models.py`: C# identifiers are
case-sensitive, so two definitions differing only in case are two nodes),
declared by one `file` node for the file itself.

- **Type declarations and members with bodies come from the tree, and nothing
  else does.** A `class_declaration`, `struct_declaration`,
  `record_declaration` or `interface_declaration` becomes one `class` node,
  with or without a body (C# has no forward declaration; a positional record
  is a full definition). A `method_declaration`, `constructor_declaration` or
  `destructor_declaration` with a `body` field -- a `block` or an
  `arrow_expression_clause` -- whose nearest container is a type body becomes
  one `method`; a `local_function_statement` with a body that is a top-level
  program's statement becomes one `function`. A bodiless member (`abstract`,
  `extern`, `partial void`, an interface member without a body), a property,
  an indexer, an operator, an event, a field, an enum, a delegate and a
  `using` add no node, and nothing inside a body is read, so local functions
  inside a method, lambdas and anonymous methods are not nodes.
- **Every string literal is kept on its node** (`0190` Q2) as
  `string_literals`, a list present on every node this reader emits: each
  entry is exactly `kind` (`plain`, `verbatim`, `interpolated` or `raw`),
  `text` (the source bytes as written, prefix and quotes included, no
  unescaping and no hole substitution), `start_line` and `end_line`. One pass
  over every descendant of the root in document order, `ERROR` regions and
  bodies included, attaches each literal to the innermost enclosing tree node
  that produced a `class`, `method` or `function` node in this file, else to
  the file node. This is the facet `P17-H`'s `sql_touches` reads from the
  store; it never re-parses a `.cs` file. The key is never `calls`, `reads`
  or `writes`, which the builder harvests into edges.
- **No call edge and no call-site data** (`0188` Q3, carried). A name-matched
  edge would run through the identity ladder's rung 2, which folds case and
  underscores in every domain at 0.8 while `app` must not fold. So no node
  here carries an attrs key the builder harvests (`builder.py`'s
  `_HARVEST_EDGE_KINDS`), and the only edge kind is `declares`.
- **The ladder is told honestly** (blueprint section 6). Every `ERROR` node,
  at any depth, is one `WARN_FALLBACK_REGEX` fall-back naming the region's
  first line, and nothing under it becomes a node, so a file holding one
  reports `regex_chunk`. Every token the grammar inserted (`is_missing`) is
  one non-degrading `WARN_CSHARP_MISSING_TOKEN` note naming its line; so is
  the one further shape the grammar was measured to produce -- a lambda with
  no body sets `has_error` with neither an `ERROR` node nor a `MISSING`
  token, exposing a zero-width named leaf instead -- whose note says
  *zero-width*. A file whose `has_error` is true for any other reason reports
  what its nodes say.

The grammar's coverage this reader leans on is the measurement recorded in
`0190` -- taken at `P17-G`'s authoring over in-memory samples and re-run at
its execution over each fixture's own bytes (brief F19) -- not an assumption
about the language. A node's qualified name, from which its id is derived, is
the dotted path of the enclosing namespace and type names plus the
declaration's own `name` field as written, type parameters dropped: `Box<T>`
and `Box` are both `G.Box`, one node, the first kept; two overloads are one
node; a constructor and a static constructor are one node; a destructor is
`~` plus the name, because the grammar's `name` field omits the tilde and the
constructor shares it. A file-scoped namespace covers every later sibling in
the compilation unit. Spans are the grammar's own points, each read by index
(`0184` decision 7): lines 1-based, columns 0-based byte offsets within the
line, the same in a CRLF and an LF file.

**A node's project is the loaded project folder** (`0180` Q4): the root the
registry hands the factory, or the file's parent folder when none is
supplied.

Behavioural contract: ``parse`` never raises on malformed input; it returns a
degraded ``ParserResult`` carrying warnings, because ingest must never abort
on a bad file or discard codebase context (blueprint section 6). Only
``OSError`` from reading the bytes propagates. The four `WARN_CSHARP_` codes
below are recorded in `0190`, as `base.py` requires of an added code.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import tree_sitter_c_sharp
from tree_sitter import Language, Node, Parser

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
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
    content_hash_bytes,
)
from backend.app.parsers.degradation import LadderTracker

#: A NUL byte, zero bytes, or a parse whose root has no named child: nothing
#: is read from the file.
WARN_CSHARP_NOT_CSHARP = "WARN_CSHARP_NOT_CSHARP"
#: The bytes are not valid UTF-8; names and literal text are decoded with
#: replacement.
WARN_CSHARP_LOSSY_DECODE = "WARN_CSHARP_LOSSY_DECODE"
#: A token the grammar inserted (`is_missing`), or a zero-width named leaf
#: carrying `has_error`, one note per token; the stage is untouched.
WARN_CSHARP_MISSING_TOKEN = "WARN_CSHARP_MISSING_TOKEN"
#: The never-raise arm: anything raised after the byte read; the file node
#: alone is kept.
WARN_CSHARP_INTERNAL_ERROR = "WARN_CSHARP_INTERNAL_ERROR"

#: The pinned grammar, built once at import. A `Parser` is made per file.
_LANGUAGE: Final = Language(tree_sitter_c_sharp.language())

#: The one ending the reader claims (`0190` Q3); `.csx` is owed to a later row.
_SUFFIXES: Final = (".cs",)

#: The type declarations that become `class` nodes, and the `kind` each reports.
_TYPE_KINDS: Final[dict[str, str]] = {
    "class_declaration": "class",
    "struct_declaration": "struct",
    "record_declaration": "record",
    "interface_declaration": "interface",
}
#: The members that become `method` nodes when they carry a body.
_MEMBER_TYPES: Final = frozenset(
    {"method_declaration", "constructor_declaration", "destructor_declaration"}
)
#: The two body shapes; a member with no `body` field is declared, not defined.
_BODY_TYPES: Final = frozenset({"block", "arrow_expression_clause"})
#: Preprocessor containers the walk descends without pushing a name; every
#: branch of a conditional is in the tree, and `preproc_elif` and
#: `preproc_else` are nested inside their `preproc_if`.
_PREPROC: Final = frozenset({"preproc_if", "preproc_elif", "preproc_else"})
#: The four literal node types and the `kind` each entry of the facet reports.
_LITERAL_KINDS: Final[dict[str, str]] = {
    "string_literal": "plain",
    "verbatim_string_literal": "verbatim",
    "interpolated_string_expression": "interpolated",
    "raw_string_literal": "raw",
}
_REASON_WIDTH: Final = 60


def _text(raw: bytes, node: Node) -> str:
    return raw[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _span(node: Node) -> Span:
    """The node's points as a `Span`, each `Point` read by index.

    Never through the binding's two getters for the row and the column: in
    the pinned binding, tree-sitter 0.26.0, those hand back a reference they
    do not own, so each read lowers the value's reference count by one, and
    a line or column past the interpreter's cached small integers is freed
    while still in use (record `0184` decision 7). Indexing is the tuple's
    own path and counts correctly.
    """
    start, end = node.start_point, node.end_point
    return Span(
        start_line=start[0] + 1,
        start_col=start[1],
        end_line=end[0] + 1,
        end_col=end[1],
    )


def _descendants(root: Node) -> Iterator[Node]:
    """Every node under `root`, `root` included, in document order."""
    cursor = root.walk()
    while True:
        node = cursor.node
        if node is not None:
            yield node
        if cursor.goto_first_child():
            continue
        while not cursor.goto_next_sibling():
            if not cursor.goto_parent():
                return


def _first_line(raw: bytes, node: Node) -> str:
    """The region's first line, whitespace collapsed and truncated, for a reason."""
    text = raw[node.start_byte : node.end_byte].split(b"\n", 1)[0]
    head = _collapse(text.decode("utf-8", errors="replace"))
    return head if len(head) <= _REASON_WIDTH else head[:_REASON_WIDTH] + "..."


def _file_node(
    file: str, project: str, raw: bytes, attrs: dict[str, Any]
) -> GraphNode:
    total_lines = raw.count(b"\n") + 1
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.FILE,
            domain=Domain.APP,
            project=project,
            file=file,
            qualified_name=file,
        ),
        kind=NodeKind.FILE,
        name=Path(file).name,
        domain=Domain.APP,
        project=project,
        file=file,
        span=Span(start_line=1, start_col=0, end_line=total_lines, end_col=0),
        attrs=attrs,
    )


def _declares_edge(parent_id: str, child: GraphNode) -> GraphEdge:
    return GraphEdge(
        src=parent_id,
        dst=child.id,
        kind=EdgeKind.DECLARES,
        confidence=CONFIDENCE_EXACT,
        evidence=[EvidenceRef(file=child.file, span=child.span)],
    )


class _Harvest:
    """The nodes and edges one walk reads from one file, first id kept.

    `owners` maps the byte range of every tree node that produced a node here
    to that node, so the literal pass can find a literal's innermost owner by
    walking its ancestors.
    """

    def __init__(self, file: str, project: str, raw: bytes) -> None:
        self.file = file
        self.project = project
        self.raw = raw
        self.nodes: list[GraphNode] = []
        self.edges: list[GraphEdge] = []
        self.owners: dict[tuple[int, int], GraphNode] = {}
        self._seen: set[str] = set()

    def node_id(self, kind: NodeKind, qualified_name: str) -> str:
        return derive_node_id(
            kind=kind,
            domain=Domain.APP,
            project=self.project,
            file=self.file,
            qualified_name=qualified_name,
        )

    def add(
        self,
        kind: NodeKind,
        name: str,
        qualified_name: str,
        tree_node: Node,
        attrs: dict[str, Any],
    ) -> GraphNode | None:
        """The new node, or `None` when its id was already read here."""
        node_id = self.node_id(kind, qualified_name)
        if node_id in self._seen:
            return None
        self._seen.add(node_id)
        node = GraphNode(
            id=node_id,
            kind=kind,
            name=name,
            domain=Domain.APP,
            project=self.project,
            file=self.file,
            span=_span(tree_node),
            attrs=attrs,
        )
        self.nodes.append(node)
        self.owners[(tree_node.start_byte, tree_node.end_byte)] = node
        return node


@dataclass(frozen=True)
class _Scope:
    """Where the walk is: the nearest container's kind -- `file`, `namespace`
    or `class` -- the names pushed so far, and the class node whose body is
    being read, when one is."""

    kind: str
    path: tuple[str, ...]
    owner: GraphNode | None = None


def _namespace_segments(raw: bytes, name: Node | None) -> tuple[str, ...]:
    """`Plant.Control` pushes two segments: the grammar nests `qualified_name`
    nodes and the text is read whole, then split on the dot."""
    if name is None:
        return ()
    return tuple(part.strip() for part in _text(raw, name).split(".") if part.strip())


def _body_of(node: Node) -> Node | None:
    body = node.child_by_field_name("body")
    if body is not None:
        return body
    return next((c for c in node.children if c.type == "declaration_list"), None)


def _read_class(
    node: Node, harvest: _Harvest, tracker: LadderTracker, scope: _Scope
) -> None:
    name_node = node.child_by_field_name("name")
    if name_node is None:
        return  # nothing to derive an id from
    name = _text(harvest.raw, name_node)
    path = scope.path + (name,)
    kind = _TYPE_KINDS[node.type]
    if node.type == "record_declaration" and any(c.type == "struct" for c in node.children):
        kind = "record struct"
    partial = any(
        c.type == "modifier" and _text(harvest.raw, c) == "partial" for c in node.children
    )
    class_node = harvest.add(
        NodeKind.CLASS,
        name,
        ".".join(path),
        node,
        {"kind": kind, "partial": partial, "member_count": 0, "string_literals": []},
    )
    if class_node is None:
        return  # read already in this file: the first is kept, body and all
    body = _body_of(node)
    if body is None:
        return  # a positional record with no body is a full definition
    before = len(harvest.edges)
    _visit_children(body, harvest, tracker, _Scope("class", path, class_node))
    class_node.attrs["member_count"] = sum(
        1 for edge in harvest.edges[before:] if edge.src == class_node.id
    )


def _read_member(node: Node, harvest: _Harvest, scope: _Scope) -> None:
    body = node.child_by_field_name("body")
    if body is None or body.type not in _BODY_TYPES:
        return  # declared, not defined: no node
    name_node = node.child_by_field_name("name")
    if name_node is None:
        return
    name = _text(harvest.raw, name_node)
    if node.type == "destructor_declaration":
        name = "~" + name  # the grammar's `name` field omits the tilde
    method = harvest.add(
        NodeKind.METHOD,
        name,
        ".".join(scope.path + (name,)),
        node,
        {"scope": ".".join(scope.path), "string_literals": []},
    )
    if method is not None and scope.owner is not None:
        harvest.edges.append(_declares_edge(scope.owner.id, method))


def _read_function(node: Node, harvest: _Harvest, scope: _Scope) -> None:
    body = node.child_by_field_name("body")
    if body is None or body.type not in _BODY_TYPES:
        return
    name_node = node.child_by_field_name("name")
    if name_node is None:
        return
    name = _text(harvest.raw, name_node)
    harvest.add(
        NodeKind.FUNCTION,
        name,
        ".".join(scope.path + (name,)),
        node,
        {"namespace": ".".join(scope.path), "string_literals": []},
    )


def _visit_children(
    node: Node, harvest: _Harvest, tracker: LadderTracker, scope: _Scope
) -> None:
    for child in node.children:
        _visit(child, harvest, tracker, scope)


def _visit(
    node: Node, harvest: _Harvest, tracker: LadderTracker, scope: _Scope
) -> None:
    """Descend exactly the containers the shape names; pass everything else
    over. An `ERROR` region and a body are never descended for nodes."""
    kind = node.type
    if kind == "namespace_declaration":
        body = _body_of(node)
        if body is not None:
            segments = _namespace_segments(harvest.raw, node.child_by_field_name("name"))
            _visit_children(body, harvest, tracker, _Scope("namespace", scope.path + segments))
    elif kind in _PREPROC:
        _visit_children(node, harvest, tracker, scope)
    elif kind in _TYPE_KINDS:
        _read_class(node, harvest, tracker, scope)
    elif kind in _MEMBER_TYPES:
        if scope.kind == "class":
            _read_member(node, harvest, scope)
    elif kind == "global_statement":
        child = next((c for c in node.children if c.is_named), None)
        if child is not None and child.type == "local_function_statement":
            _read_function(child, harvest, scope)


def _walk(root: Node, harvest: _Harvest, tracker: LadderTracker) -> None:
    """Read every definition under `root`, in file order. A file-scoped
    namespace has no body: its segments are pushed for every later sibling,
    and a second one replaces the first for what follows."""
    path: tuple[str, ...] = ()
    for child in root.children:
        if child.type == "file_scoped_namespace_declaration":
            path = _namespace_segments(harvest.raw, child.child_by_field_name("name"))
            continue
        _visit(child, harvest, tracker, _Scope("file", path))


def _owner_of(node: Node, harvest: _Harvest) -> GraphNode | None:
    """The innermost ancestor that produced a node in this file, if any."""
    ancestor = node.parent
    while ancestor is not None:
        owner = harvest.owners.get((ancestor.start_byte, ancestor.end_byte))
        if owner is not None:
            return owner
        ancestor = ancestor.parent
    return None


def _collect_literals(root: Node, harvest: _Harvest, file_node: GraphNode) -> int:
    """The facet (`0190` Q2): one pass over every descendant in document order,
    `ERROR` regions and bodies included; each literal lands on its innermost
    owner, else on the file node. Returns the count over the whole file."""
    count = 0
    for node in _descendants(root):
        kind = _LITERAL_KINDS.get(node.type)
        if kind is None:
            continue
        count += 1
        span = _span(node)
        owner = _owner_of(node, harvest) or file_node
        owner.attrs["string_literals"].append(
            {
                "kind": kind,
                "text": _text(harvest.raw, node),
                "start_line": span.start_line,
                "end_line": span.end_line,
            }
        )
    return count


class CSharpParser:
    """Reader for C# source files, by ending alone.

    `version` is part of the index-invalidation contract (`base.py`): bumping
    it invalidates every row this reader produced.
    """

    def __init__(self, project_root: Path | None = None) -> None:
        """`project_root` is the directory an ingest is walking.

        Supplied, its `.name` is every node's project -- the same string
        `ingest_project` gives the `files` row -- whatever subdirectory the
        file sits in (`0180` Q4). Withheld, as when a test constructs the
        reader directly, the file's parent folder is the project.
        """
        self._project_root = project_root

    @property
    def name(self) -> str:
        return "csharp"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def suffixes(self) -> tuple[str, ...]:
        return _SUFFIXES

    def can_parse(self, path: Path) -> bool:
        """Suffix check only. Must not read the file (`base.py` line 193)."""
        return path.suffix.casefold() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        """Read one C# file.

        Never raises on malformed input; only ``OSError`` from an unreadable
        ``path`` propagates.
        """
        file = path.as_posix()
        raw = path.read_bytes()
        content_hash = content_hash_bytes(raw)
        project = self._project(path)
        if not raw:
            return self._not_csharp(file, "it is empty", LadderTracker(), content_hash)
        if b"\x00" in raw:
            return self._not_csharp(
                file, "it holds a NUL byte", LadderTracker(), content_hash
            )
        try:
            return self._read(file, project, raw, content_hash)
        except Exception as exc:
            detail = " ".join(f"{type(exc).__name__}: {exc}".split())
            return ParserResult(
                source_file=file,
                nodes=[
                    _file_node(
                        file,
                        project,
                        raw,
                        {
                            "definition_count": None,
                            "error_region_count": None,
                            "missing_token_count": None,
                            "string_literal_count": None,
                            "string_literals": [],
                        },
                    )
                ],
                edges=[],
                warnings=[
                    ParserWarning(
                        code=WARN_CSHARP_INTERNAL_ERROR,
                        message=(
                            f"unexpected internal error while reading '{file}'; "
                            f"only its file node was kept: {detail}"
                        ),
                        file=file,
                        stage=DegradationStage.CHUNK_INDEX,
                    )
                ],
                stage=DegradationStage.CHUNK_INDEX,
                content_hash=content_hash,
                parser_name=self.name,
                parser_version=self.version,
            )

    def _not_csharp(
        self, file: str, reason: str, tracker: LadderTracker, content_hash: str
    ) -> ParserResult:
        """No node, and one note at `chunk_index`.

        `chunk_index` is the ladder's floor, not a claim that chunking
        happened, and no tracker fall-back row is added, so the one note
        stays one. A lossy-decode note the tracker already holds is kept.
        """
        note = ParserWarning(
            code=WARN_CSHARP_NOT_CSHARP,
            message=f"'{file}' is not C#: {reason}; nothing was read from it",
            file=file,
            span=None,
            stage=DegradationStage.CHUNK_INDEX,
        )
        return ParserResult(
            source_file=file,
            nodes=[],
            edges=[],
            warnings=[*tracker.warnings, note],
            stage=DegradationStage.CHUNK_INDEX,
            content_hash=content_hash,
            parser_name=self.name,
            parser_version=self.version,
        )

    def _project(self, path: Path) -> str:
        if self._project_root is not None:
            return self._project_root.name
        return path.parent.name

    def _read(
        self, file: str, project: str, raw: bytes, content_hash: str
    ) -> ParserResult:
        tracker = LadderTracker()
        try:
            raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            tracker.note(
                WARN_CSHARP_LOSSY_DECODE,
                f"'{file}' is not valid UTF-8; its names and literal text were "
                "decoded with undecodable bytes replaced",
                file,
            )

        root = Parser(_LANGUAGE).parse(raw).root_node
        if root.named_child_count == 0:
            return self._not_csharp(
                file, "the grammar found nothing in it", tracker, content_hash
            )

        errors: list[Node] = []
        missing: list[Node] = []
        for node in _descendants(root):
            if node.type == "ERROR":
                errors.append(node)
            elif node.is_missing:
                missing.append(node)
            elif node.is_named and node.has_error and node.start_byte == node.end_byte:
                missing.append(node)  # the zero-width leaf: the third note shape
        for error in errors:
            span = _span(error)
            tracker.fall_back_to_regex(
                file,
                f"'{file}' line {span.start_line}: the grammar left an ERROR "
                f"region beginning {_first_line(raw, error)!r}; nothing inside "
                "it was read",
                span,
            )
        for token in missing:
            span = _span(token)
            if token.is_missing:
                message = (
                    f"'{file}' line {span.start_line}: the grammar inserted a "
                    f"missing {token.type!r} token and read on as if it were there"
                )
            else:
                message = (
                    f"'{file}' line {span.start_line}: the grammar left a "
                    f"zero-width {token.type!r} where a token was expected and "
                    "read on"
                )
            tracker.note(WARN_CSHARP_MISSING_TOKEN, message, file, span)

        harvest = _Harvest(file, project, raw)
        _walk(root, harvest, tracker)
        file_node = _file_node(
            file,
            project,
            raw,
            {
                "definition_count": len(harvest.nodes),
                "error_region_count": len(errors),
                "missing_token_count": len(missing),
                "string_literal_count": 0,
                "string_literals": [],
            },
        )
        file_node.attrs["string_literal_count"] = _collect_literals(root, harvest, file_node)
        declared = [node for node in harvest.nodes if node.kind is not NodeKind.METHOD]
        return ParserResult(
            source_file=file,
            nodes=[file_node, *harvest.nodes],
            edges=[
                *(_declares_edge(file_node.id, node) for node in declared),
                *harvest.edges,
            ],
            warnings=tracker.warnings,
            stage=tracker.stage,
            content_hash=content_hash,
            parser_name=self.name,
            parser_version=self.version,
        )


__all__ = [
    "WARN_CSHARP_INTERNAL_ERROR",
    "WARN_CSHARP_LOSSY_DECODE",
    "WARN_CSHARP_MISSING_TOKEN",
    "WARN_CSHARP_NOT_CSHARP",
    "CSharpParser",
]
