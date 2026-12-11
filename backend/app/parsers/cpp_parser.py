"""The C++ reader: classes, functions and methods with bodies from the pinned grammar's tree, no call edges.

Record `0188` (`P17-F`). The second reader in this package built on a grammar:
`tree-sitter-cpp` 0.23.4, pinned in `backend/pyproject.toml` and both hashed
locks. Every node is in domain `app`, which does not fold case
(`CASE_FOLDING_DOMAINS` in `graph/models.py`: C++ identifiers are
case-sensitive, so two definitions differing only in case are two nodes),
declared by one `file` node for the file itself.

- **Definitions with bodies come from the tree, and nothing else does.** A
  `class_specifier` or `struct_specifier` with a body becomes one `class`
  node; a `function_definition` with a compound-statement body becomes one
  `method` when its name is qualified (`A::m`, an out-of-line definition) or
  its nearest container is a class body, and one `function` otherwise. A
  forward declaration, a declared-only member, a `= default` or `= delete`
  member, a `typedef`, a `using`, an `enum` or a `union` adds no node, and
  nothing inside a body is read, so local classes and lambdas are not nodes.
- **No call edge and no call-site data** (`0188` Q3). Exact C++ calls need a
  compilation database the offline product does not have, and a name-matched
  edge would run through the identity ladder's rung 2, which folds case and
  underscores in every domain at 0.8 while `app` must not fold. So no node
  here carries an attrs key the builder harvests (`builder.py`'s
  `_HARVEST_EDGE_KINDS`), and the only edge kind is `declares`. The compiler
  path is `P17-F4`'s spike and the final version's.
- **The ladder is told honestly** (blueprint section 6; `0188` Q4). Every
  `ERROR` node, at any depth, is one `WARN_FALLBACK_REGEX` fall-back and
  nothing under it is read, so a file holding one reports `regex_chunk`.
  Every token the grammar inserted (`is_missing`) is one non-degrading
  `WARN_CPP_MISSING_TOKEN` note naming its line: a macro invocation line
  with no semicolon costs one, a C header's `extern "C"` guard costs one, and
  the stage is untouched. Two macro shapes the grammar accepts silently --
  measured at `P17-F`'s authoring and re-run at its execution -- are each one
  fall-back naming the shape, and nothing under them is read: a definition
  whose type is a bodiless class or struct with a bare name
  (`class EXPORT_API Motor { ... };`, which the grammar forms as a function
  named `Motor` of type class `EXPORT_API`), and a top-level, namespace-level
  or `extern "C"` definition with no type and an unqualified name
  (`DECLARE_THING(Foo) { ... };`, a function named `DECLARE_THING`).

The grammar cannot tell a class qualifier from a namespace one, so every
qualified definition is a `method` -- the grammar's own tags query and ctags
read it the same way -- and a method's class is usually defined in another
file. A node's qualified name, from which its id is derived, is the dotted
path of the enclosing namespace and class names plus the declarator's own
qualified path, template arguments dropped: `Box<T>::put` and `Box<int>::put`
in namespace `ns` are both `ns.Box.put`, one node, the first kept. Spans are
the grammar's own points: lines 1-based, columns 0-based byte offsets within
the line, the same in a CRLF and an LF file.

**A node's project is the loaded project folder** (`0180` Q4): the root the
registry hands the factory, or the file's parent folder when none is
supplied.

Behavioural contract: ``parse`` never raises on malformed input; it returns a
degraded ``ParserResult`` carrying warnings, because ingest must never abort
on a bad file or discard codebase context (blueprint section 6). Only
``OSError`` from reading the bytes propagates. The four `WARN_CPP_` codes
below are recorded in `0188`, as `base.py` requires of an added code.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import tree_sitter_cpp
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
WARN_CPP_NOT_CPP = "WARN_CPP_NOT_CPP"
#: The bytes are not valid UTF-8; names are decoded with replacement.
WARN_CPP_LOSSY_DECODE = "WARN_CPP_LOSSY_DECODE"
#: A token the grammar inserted (`is_missing`), one note per token; the
#: stage is untouched.
WARN_CPP_MISSING_TOKEN = "WARN_CPP_MISSING_TOKEN"
#: The never-raise arm: anything raised after the byte read; the file node
#: alone is kept.
WARN_CPP_INTERNAL_ERROR = "WARN_CPP_INTERNAL_ERROR"

#: The pinned grammar, built once at import. A `Parser` is made per file.
_LANGUAGE: Final = Language(tree_sitter_cpp.language())

#: The endings the reader claims (`0188` Q2): sources and every header,
#: `.h` included, so a plain C header is read as C++ too.
_SUFFIXES: Final = (".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx", ".h")

_CLASS_TYPES: Final = frozenset({"class_specifier", "struct_specifier"})
#: Preprocessor containers the walk descends without pushing a name; both
#: branches of a conditional stay in the tree.
_PREPROC: Final = frozenset(
    {"preproc_ifdef", "preproc_if", "preproc_else", "preproc_elif"}
)
#: Declarator wrappers whose declarator carries the name on: a `T*` or `T&`
#: return type nests the function declarator under one of the last three.
_WRAPPERS: Final = frozenset(
    {
        "function_declarator",
        "pointer_declarator",
        "reference_declarator",
        "parenthesized_declarator",
    }
)

#: `operator <<` written with a space becomes `operator<<`; `operator new`
#: keeps its one space.
_OPERATOR_SPACE: Final = re.compile(r"^operator\s+(?=[^A-Za-z_\s])")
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
    """The nodes and edges one walk reads from one file, first id kept."""

    def __init__(self, file: str, project: str, raw: bytes) -> None:
        self.file = file
        self.project = project
        self.raw = raw
        self.nodes: list[GraphNode] = []
        self.edges: list[GraphEdge] = []
        self.skipped = 0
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
        span: Span,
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
            span=span,
            attrs=attrs,
        )
        self.nodes.append(node)
        return node


@dataclass(frozen=True)
class _Scope:
    """Where the walk is: the nearest container's kind -- `file`,
    `namespace`, `linkage` or `class` -- the names pushed so far, and the
    class node whose body is being read, when one is."""

    kind: str
    path: tuple[str, ...]
    owner: GraphNode | None = None


@dataclass(frozen=True)
class _Name:
    """A declarator's name: its dotted segments, the innermost name node's
    type, and whether a `qualified_identifier` was crossed on the way."""

    segments: tuple[str, ...]
    leaf: str
    qualified: bool


def _operator_cast_name(raw: bytes, node: Node) -> str:
    """`operator int`: the node's text up to its parameter list, collapsed."""
    declarator = node.child_by_field_name("declarator")
    end = declarator.start_byte if declarator is not None else node.end_byte
    return _collapse(raw[node.start_byte : end].decode("utf-8", errors="replace"))


def _scope_segment(raw: bytes, scope: Node) -> str:
    """One segment of a qualified name's scope: a namespace or class name, or
    a template type with its arguments dropped (`Box<T>` is `Box`)."""
    if scope.type == "template_type":
        name = scope.child_by_field_name("name")
        if name is not None:
            return _text(raw, name)
    return _collapse(_text(raw, scope))


def _declarator_name(raw: bytes, node: Node) -> _Name | None:
    """Follow the declarator path to the innermost name node.

    The path follows the `declarator` field, and where a wrapper has none
    takes its first named child. The name node is an `identifier` or
    `field_identifier`, a `destructor_name`, an `operator_name`, an
    `operator_cast`, or a `qualified_identifier` whose `name` is recursed
    the same way and whose `scope` is prepended, one segment per level.
    """
    kind = node.type
    if kind in _WRAPPERS:
        inner = node.child_by_field_name("declarator")
        if inner is None:
            inner = next((c for c in node.children if c.is_named), None)
        return _declarator_name(raw, inner) if inner is not None else None
    if kind in ("template_function", "template_method"):
        inner = node.child_by_field_name("name")
        return _declarator_name(raw, inner) if inner is not None else None
    if kind in ("identifier", "field_identifier", "destructor_name"):
        return _Name((_text(raw, node),), kind, False)
    if kind == "operator_name":
        return _Name((_OPERATOR_SPACE.sub("operator", _collapse(_text(raw, node))),), kind, False)
    if kind == "operator_cast":
        return _Name((_operator_cast_name(raw, node),), kind, False)
    if kind == "qualified_identifier":
        inner = node.child_by_field_name("name")
        if inner is None:
            return None
        rest = _declarator_name(raw, inner)
        if rest is None:
            return None
        scope = node.child_by_field_name("scope")
        prefix = (_scope_segment(raw, scope),) if scope is not None else ()
        return _Name(prefix + rest.segments, rest.leaf, True)
    return None


def _namespace_segments(raw: bytes, name: Node | None) -> tuple[str, ...]:
    """A named namespace pushes its name, a nested `a::b` each segment, an
    anonymous namespace nothing."""
    if name is None:
        return ()
    if name.type == "nested_namespace_specifier":
        return tuple(
            _text(raw, part)
            for part in _descendants(name)
            if part.type == "namespace_identifier"
        )
    return (_text(raw, name),)


def _class_name(raw: bytes, node: Node) -> str | None:
    name = node.child_by_field_name("name")
    if name is None:
        return None
    if name.type == "template_type":
        inner = name.child_by_field_name("name")
        return _text(raw, inner) if inner is not None else None
    return _collapse(_text(raw, name))


def _read_class(
    node: Node,
    harvest: _Harvest,
    tracker: LadderTracker,
    scope: _Scope,
    templated: bool,
) -> None:
    body = node.child_by_field_name("body")
    if body is None:
        return  # a forward declaration: no node
    name = _class_name(harvest.raw, node)
    if name is None:
        return  # an anonymous class or struct has no name to derive an id from
    path = scope.path + (name,)
    class_node = harvest.add(
        NodeKind.CLASS,
        name,
        ".".join(path),
        _span(node),
        {
            "kind": "class" if node.type == "class_specifier" else "struct",
            "template": templated,
            "member_count": 0,
        },
    )
    if class_node is None:
        return  # read already in this file: the first is kept, body and all
    before = len(harvest.edges)
    _visit_children(body, harvest, tracker, _Scope("class", path, class_node), False)
    class_node.attrs["member_count"] = sum(
        1 for edge in harvest.edges[before:] if edge.src == class_node.id
    )


def _read_function(
    node: Node, harvest: _Harvest, tracker: LadderTracker, scope: _Scope
) -> None:
    body = node.child_by_field_name("body")
    if body is None or body.type != "compound_statement":
        return  # `= default`, `= delete`, a function-try-block: no body to read
    declarator = node.child_by_field_name("declarator")
    if declarator is None:
        return
    name = _declarator_name(harvest.raw, declarator)
    if name is None:
        return
    span = _span(node)
    type_node = node.child_by_field_name("type")
    bare = name.leaf == "identifier" and not name.qualified
    if (
        bare
        and type_node is not None
        and type_node.type in _CLASS_TYPES
        and type_node.child_by_field_name("body") is None
    ):
        harvest.skipped += 1
        tracker.fall_back_to_regex(
            harvest.file,
            f"'{harvest.file}' line {span.start_line}: a definition whose type is "
            f"a bodiless class or struct with the bare name {name.segments[-1]!r} "
            "-- the export-macro class head, a macro shape the grammar accepts "
            "silently; nothing inside it was read",
            span,
        )
        return
    if bare and type_node is None and scope.kind != "class":
        harvest.skipped += 1
        tracker.fall_back_to_regex(
            harvest.file,
            f"'{harvest.file}' line {span.start_line}: a definition with no type "
            f"and the unqualified name {name.segments[-1]!r} outside any class "
            "body -- the declare-macro class head, a macro shape the grammar "
            "accepts silently; nothing inside it was read",
            span,
        )
        return
    own = name.segments[-1]
    if name.qualified or scope.kind == "class":
        qualifier = scope.path + name.segments[:-1]
        method = harvest.add(
            NodeKind.METHOD,
            own,
            ".".join(qualifier + (own,)),
            span,
            {"scope": ".".join(qualifier), "out_of_line": name.qualified},
        )
        if method is not None and not name.qualified and scope.owner is not None:
            harvest.edges.append(_declares_edge(scope.owner.id, method))
        return
    harvest.add(
        NodeKind.FUNCTION,
        own,
        ".".join(scope.path + (own,)),
        span,
        {"namespace": ".".join(scope.path)},
    )


def _visit_children(
    node: Node,
    harvest: _Harvest,
    tracker: LadderTracker,
    scope: _Scope,
    templated: bool,
) -> None:
    for child in node.children:
        _visit(child, harvest, tracker, scope, templated)


def _visit(
    node: Node,
    harvest: _Harvest,
    tracker: LadderTracker,
    scope: _Scope,
    templated: bool,
) -> None:
    """Descend exactly the containers the shape names; pass everything else
    over. An `ERROR` region and a body are never descended."""
    kind = node.type
    if kind == "namespace_definition":
        body = node.child_by_field_name("body")
        if body is not None:
            segments = _namespace_segments(harvest.raw, node.child_by_field_name("name"))
            inner = _Scope("namespace", scope.path + segments)
            _visit_children(body, harvest, tracker, inner, False)
    elif kind == "linkage_specification":
        body = node.child_by_field_name("body")
        if body is None:
            return
        inner = _Scope("linkage", scope.path)
        if body.type == "declaration_list":
            _visit_children(body, harvest, tracker, inner, False)
        else:
            _visit(body, harvest, tracker, inner, False)
    elif kind == "template_declaration":
        _visit_children(node, harvest, tracker, scope, True)
    elif kind in _PREPROC:
        _visit_children(node, harvest, tracker, scope, templated)
    elif kind in _CLASS_TYPES:
        _read_class(node, harvest, tracker, scope, templated)
    elif kind == "function_definition":
        _read_function(node, harvest, tracker, scope)


def _walk(root: Node, harvest: _Harvest, tracker: LadderTracker) -> None:
    """Read every definition with a body under `root`, in file order."""
    _visit_children(root, harvest, tracker, _Scope("file", ()), False)


class CppParser:
    """Reader for C++ source files and headers, by ending alone.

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
        return "cpp"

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
        """Read one C++ file.

        Never raises on malformed input; only ``OSError`` from an unreadable
        ``path`` propagates.
        """
        file = path.as_posix()
        raw = path.read_bytes()
        content_hash = content_hash_bytes(raw)
        project = self._project(path)
        if not raw:
            return self._not_cpp(file, "it is empty", LadderTracker(), content_hash)
        if b"\x00" in raw:
            return self._not_cpp(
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
                            "skipped_shape_count": None,
                        },
                    )
                ],
                edges=[],
                warnings=[
                    ParserWarning(
                        code=WARN_CPP_INTERNAL_ERROR,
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

    def _not_cpp(
        self, file: str, reason: str, tracker: LadderTracker, content_hash: str
    ) -> ParserResult:
        """No node, and one note at `chunk_index`.

        `chunk_index` is the ladder's floor, not a claim that chunking
        happened, and no tracker fall-back row is added, so the one note
        stays one. A lossy-decode note the tracker already holds is kept.
        """
        note = ParserWarning(
            code=WARN_CPP_NOT_CPP,
            message=f"'{file}' is not C++: {reason}; nothing was read from it",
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
                WARN_CPP_LOSSY_DECODE,
                f"'{file}' is not valid UTF-8; its names were decoded with "
                "undecodable bytes replaced",
                file,
            )

        root = Parser(_LANGUAGE).parse(raw).root_node
        if root.named_child_count == 0:
            return self._not_cpp(
                file, "the grammar found nothing in it", tracker, content_hash
            )

        errors: list[Node] = []
        missing: list[Node] = []
        for node in _descendants(root):
            if node.type == "ERROR":
                errors.append(node)
            elif node.is_missing:
                missing.append(node)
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
            tracker.note(
                WARN_CPP_MISSING_TOKEN,
                f"'{file}' line {span.start_line}: the grammar inserted a "
                f"missing {token.type!r} token and read on as if it were there",
                file,
                span,
            )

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
                "skipped_shape_count": harvest.skipped,
            },
        )
        declared = [
            node
            for node in harvest.nodes
            if node.kind is not NodeKind.METHOD or node.attrs["out_of_line"]
        ]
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
    "WARN_CPP_INTERNAL_ERROR",
    "WARN_CPP_LOSSY_DECODE",
    "WARN_CPP_MISSING_TOKEN",
    "WARN_CPP_NOT_CPP",
    "CppParser",
]
