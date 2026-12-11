"""The SQL reader: tables and columns from the pinned grammar's tree, routines by regex.

Record `0184` (`P17-E`). The first reader in this package built on a grammar:
`tree-sitter-sql` 0.3.11, pinned in `backend/pyproject.toml` and both hashed
locks. Every node is in domain `sql`, declared by one `file` node for the file
itself.

- **Tables, views and columns come from the tree.** A top-level
  `create_table` becomes one `db_table` and one `db_column` per
  `column_definition`, each column declared by its table; a `create_view`
  becomes a `db_table` with `object: "view"` and no columns; a
  `create_function` the grammar forms becomes a `db_routine` with
  `source: "grammar"`. Any other statement adds nothing.
- **Routines come by regex, and the file says so.** The grammar has no
  procedure rule. Measured at this row's authoring and re-run at its
  execution, it leaves MySQL's `CREATE PROCEDURE`, `CREATE TRIGGER` and
  `DELIMITER` lines as `ERROR` regions, while the MySQL `CREATE TABLE` forms
  measured parse with none. That coverage is the recorded measurement, not an
  assumption, and a different grammar version must be measured again. One
  regex runs over the text of each top-level `ERROR` region; each hit is one
  `WARN_SQL_ROUTINE_BY_REGEX` note and, unless its routine was already read
  in the file, one `db_routine` with `source: "regex"`.
- **The ladder is told honestly** (blueprint section 6). Every `ERROR` node,
  at any depth, is one `WARN_FALLBACK_REGEX` fall-back, so a file holding one
  reports `regex_chunk`; a file holding none reports `structured`.

Names are unquoted: a surrounding pair of backticks or double quotes is
stripped and nothing else changes. `sql` folds case in a node id
(`CASE_FOLDING_DOMAINS`), and a node id is per file, so a second statement
naming a table, view, column or routine already read in the same file adds
no node -- the first is kept, and a repeated table's columns with it. Spans
are the grammar's own points: lines 1-based, columns 0-based byte offsets
within the line, the same in a CRLF and an LF file.

**A node's project is the loaded project folder** (`0180` Q4): the root the
registry hands the factory, or the file's parent folder when none is
supplied.

Behavioural contract: ``parse`` never raises on malformed input; it returns a
degraded ``ParserResult`` carrying warnings, because ingest must never abort
on a bad file or discard codebase context (blueprint section 6). Only
``OSError`` from reading the bytes propagates. The four `WARN_SQL_` codes
below are recorded in `0184`, as `base.py` requires of an added code.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Final

import tree_sitter_sql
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

#: A NUL byte, zero bytes, or a parse holding no statement and no `ERROR`
#: region: nothing is read from the file.
WARN_SQL_NOT_SQL = "WARN_SQL_NOT_SQL"
#: The bytes are not valid UTF-8; names are decoded with replacement.
WARN_SQL_LOSSY_DECODE = "WARN_SQL_LOSSY_DECODE"
#: A `db_routine` harvested by regex from an `ERROR` region.
WARN_SQL_ROUTINE_BY_REGEX = "WARN_SQL_ROUTINE_BY_REGEX"
#: The never-raise arm: anything raised after the byte read; the file node
#: alone is kept.
WARN_SQL_INTERNAL_ERROR = "WARN_SQL_INTERNAL_ERROR"

#: The pinned grammar, built once at import. A `Parser` is made per file.
_LANGUAGE: Final = Language(tree_sitter_sql.language())

_IDENT: Final = rb'`[^`]+`|"[^"]+"|[A-Za-z_$][A-Za-z0-9_$]*'

#: The routine regex, run case-insensitively over each top-level `ERROR`
#: region: group 1 the routine keyword, group 2 the first identifier, group 3
#: the second when a schema qualifies the name.
_ROUTINE: Final = re.compile(
    rb"\bCREATE\b(?:\s+OR\s+REPLACE)?(?:\s+DEFINER\s*=\s*\S+)?\s+"
    rb"(PROCEDURE|FUNCTION|TRIGGER|EVENT)\s+(?:IF\s+NOT\s+EXISTS\s+)?"
    rb"(" + _IDENT + rb")(?:\.(" + _IDENT + rb"))?",
    re.IGNORECASE,
)

_FIRST_WORD: Final = re.compile(rb"[A-Za-z_][A-Za-z0-9_]*")

_QUOTES: Final = ("`", '"')


def _text(raw: bytes, node: Node) -> str:
    return raw[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _unquote(name: str) -> str:
    """Strip one surrounding pair of backticks or double quotes, nothing else."""
    if len(name) >= 2 and name[0] == name[-1] and name[0] in _QUOTES:
        return name[1:-1]
    return name


def _span(node: Node) -> Span:
    """The node's points as a `Span`, each `Point` read by index.

    Never through `.row` or `.column`: in the pinned binding, tree-sitter
    0.26.0, those two getters hand back a reference they do not own, so each
    read lowers the value's reference count by one, and a line or column past
    the interpreter's cached small integers is freed while still in use. It
    crashed this reader's first test run (record `0184`). Indexing is the
    tuple's own path and counts correctly.
    """
    start, end = node.start_point, node.end_point
    return Span(
        start_line=start[0] + 1,
        start_col=start[1],
        end_line=end[0] + 1,
        end_col=end[1],
    )


def _point(raw: bytes, offset: int) -> tuple[int, int]:
    """The 1-based line and 0-based byte column of `offset` in `raw`."""
    line = raw.count(b"\n", 0, offset) + 1
    column = offset - (raw.rfind(b"\n", 0, offset) + 1)
    return line, column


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


def _file_node(
    file: str, project: str, raw: bytes, attrs: dict[str, Any]
) -> GraphNode:
    total_lines = raw.count(b"\n") + 1
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.FILE,
            domain=Domain.SQL,
            project=project,
            file=file,
            qualified_name=file,
        ),
        kind=NodeKind.FILE,
        name=Path(file).name,
        domain=Domain.SQL,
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
        self._seen: set[str] = set()

    def node_id(self, kind: NodeKind, qualified_name: str) -> str:
        return derive_node_id(
            kind=kind,
            domain=Domain.SQL,
            project=self.project,
            file=self.file,
            qualified_name=qualified_name,
        )

    def seen(self, node_id: str) -> bool:
        return node_id in self._seen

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
            domain=Domain.SQL,
            project=self.project,
            file=self.file,
            span=span,
            attrs=attrs,
        )
        self.nodes.append(node)
        return node


def _object_name(raw: bytes, created: Node) -> tuple[str, str | None] | None:
    """The unquoted name and qualifier of a `create_*` node's
    `object_reference`: the database and schema fields, dotted, or `None`."""
    reference = next(
        (c for c in created.children if c.type == "object_reference"), None
    )
    if reference is None:
        return None
    name_node = reference.child_by_field_name("name")
    if name_node is None:
        return None
    qualifier = [
        _unquote(_text(raw, part))
        for part in (
            reference.child_by_field_name("database"),
            reference.child_by_field_name("schema"),
        )
        if part is not None
    ]
    return _unquote(_text(raw, name_node)), ".".join(qualifier) or None


def _qualified(name: str, schema: str | None) -> str:
    return f"{schema}.{name}" if schema else name


def _not_null(definition: Node) -> bool:
    kinds = [c.type for c in definition.children]
    return any(
        first == "keyword_not" and second == "keyword_null"
        for first, second in zip(kinds, kinds[1:])
    )


def _harvest_table(harvest: _Harvest, created: Node) -> None:
    named = _object_name(harvest.raw, created)
    if named is None:
        return
    name, schema = named
    qualified = _qualified(name, schema)
    if harvest.seen(harvest.node_id(NodeKind.DB_TABLE, qualified)):
        return
    columns_node = next(
        (c for c in created.children if c.type == "column_definitions"), None
    )
    definitions = (
        [c for c in columns_node.children if c.type == "column_definition"]
        if columns_node is not None
        else []
    )
    table = harvest.add(
        NodeKind.DB_TABLE,
        name,
        qualified,
        _span(created),
        {
            "object": "table",
            "schema": schema,
            "column_count": len(definitions),
            "if_not_exists": any(
                c.type == "keyword_exists" for c in created.children
            ),
        },
    )
    if table is None:
        return
    for position, definition in enumerate(definitions, start=1):
        name_node = definition.child_by_field_name("name")
        if name_node is None:
            continue
        column_name = _unquote(_text(harvest.raw, name_node))
        type_node = definition.child_by_field_name("type")
        column = harvest.add(
            NodeKind.DB_COLUMN,
            column_name,
            f"{qualified}.{column_name}",
            _span(definition),
            {
                "table": qualified,
                "data_type": (
                    _text(harvest.raw, type_node) if type_node is not None else None
                ),
                "nullable": False if _not_null(definition) else None,
                "position": position,
            },
        )
        if column is not None:
            harvest.edges.append(_declares_edge(table.id, column))


def _harvest_view(harvest: _Harvest, created: Node) -> None:
    named = _object_name(harvest.raw, created)
    if named is None:
        return
    name, schema = named
    harvest.add(
        NodeKind.DB_TABLE,
        name,
        _qualified(name, schema),
        _span(created),
        {"object": "view", "schema": schema},
    )


def _harvest_function(harvest: _Harvest, created: Node) -> None:
    named = _object_name(harvest.raw, created)
    if named is None:
        return
    name, schema = named
    harvest.add(
        NodeKind.DB_ROUTINE,
        name,
        _qualified(name, schema),
        _span(created),
        {"routine_type": "function", "source": "grammar"},
    )


def _harvest_routines(
    harvest: _Harvest, region: Node, tracker: LadderTracker
) -> None:
    """One note per regex hit in a top-level region, and one `db_routine`
    for each hit whose routine was not already read in the file."""
    raw = harvest.raw
    base = region.start_byte
    for match in _ROUTINE.finditer(raw[base : region.end_byte]):
        start_line, start_col = _point(raw, base + match.start())
        end_line, end_col = _point(raw, base + match.end())
        span = Span(
            start_line=start_line,
            start_col=start_col,
            end_line=end_line,
            end_col=end_col,
        )
        keyword = match.group(1).decode("ascii").lower()
        first = _unquote(match.group(2).decode("utf-8", errors="replace"))
        second = match.group(3)
        if second is None:
            name, schema = first, None
        else:
            name, schema = _unquote(second.decode("utf-8", errors="replace")), first
        harvest.add(
            NodeKind.DB_ROUTINE,
            name,
            _qualified(name, schema),
            span,
            {"routine_type": keyword, "source": "regex"},
        )
        tracker.note(
            WARN_SQL_ROUTINE_BY_REGEX,
            f"'{harvest.file}' line {start_line}: {keyword} {name!r} was found "
            "by regex in a region the grammar could not parse",
            harvest.file,
            span,
        )


_STATEMENT_HARVESTERS: Final = {
    "create_table": _harvest_table,
    "create_view": _harvest_view,
    "create_function": _harvest_function,
}


def _walk(
    root: Node, harvest: _Harvest, errors: list[Node], tracker: LadderTracker
) -> None:
    """Fall back once per `ERROR` node, then read the top-level statements
    and search the top-level `ERROR` regions for routines, in file order."""
    for error in errors:
        found = _FIRST_WORD.search(harvest.raw[error.start_byte : error.end_byte])
        keyword = found.group(0).decode("ascii").upper() if found else "no keyword"
        span = _span(error)
        tracker.fall_back_to_regex(
            harvest.file,
            f"'{harvest.file}' line {span.start_line}: the grammar left an ERROR "
            f"region beginning {keyword!r}; it was not read structurally",
            span,
        )
    for child in root.children:
        if child.type == "ERROR":
            _harvest_routines(harvest, child, tracker)
        elif child.type == "statement" and child.named_children:
            harvester = _STATEMENT_HARVESTERS.get(child.named_children[0].type)
            if harvester is not None:
                harvester(harvest, child.named_children[0])


class SqlParser:
    """Reader for SQL source files: `.sql`, by ending alone.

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
        return "sql"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def suffixes(self) -> tuple[str, ...]:
        return (".sql",)

    def can_parse(self, path: Path) -> bool:
        """Suffix check only. Must not read the file (`base.py` line 193)."""
        return path.suffix.casefold() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        """Read one SQL file.

        Never raises on malformed input; only ``OSError`` from an unreadable
        ``path`` propagates.
        """
        file = path.as_posix()
        raw = path.read_bytes()
        content_hash = content_hash_bytes(raw)
        project = self._project(path)
        if not raw:
            return self._not_sql(file, "it is empty", LadderTracker(), content_hash)
        if b"\x00" in raw:
            return self._not_sql(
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
                        {"statement_count": None, "error_region_count": None},
                    )
                ],
                edges=[],
                warnings=[
                    ParserWarning(
                        code=WARN_SQL_INTERNAL_ERROR,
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

    def _not_sql(
        self, file: str, reason: str, tracker: LadderTracker, content_hash: str
    ) -> ParserResult:
        """No node, and one note at `chunk_index`.

        `chunk_index` is the ladder's floor, not a claim that chunking
        happened, and no tracker fall-back row is added, so the one note
        stays one. A lossy-decode note the tracker already holds is kept.
        """
        note = ParserWarning(
            code=WARN_SQL_NOT_SQL,
            message=f"'{file}' is not SQL: {reason}; nothing was read from it",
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
                WARN_SQL_LOSSY_DECODE,
                f"'{file}' is not valid UTF-8; its names were decoded with "
                "undecodable bytes replaced",
                file,
            )

        root = Parser(_LANGUAGE).parse(raw).root_node
        errors: list[Node] = []
        holds_statement = False
        for node in _descendants(root):
            if node.type == "ERROR":
                errors.append(node)
            elif node.type == "statement":
                holds_statement = True
        if not errors and not holds_statement:
            return self._not_sql(
                file, "it holds no statement and no ERROR region", tracker, content_hash
            )

        harvest = _Harvest(file, project, raw)
        _walk(root, harvest, errors, tracker)
        file_node = _file_node(
            file,
            project,
            raw,
            {
                "statement_count": sum(
                    1 for child in root.children if child.type == "statement"
                ),
                "error_region_count": len(errors),
            },
        )
        declared = [
            node
            for node in harvest.nodes
            if node.kind in (NodeKind.DB_TABLE, NodeKind.DB_ROUTINE)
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
    "WARN_SQL_INTERNAL_ERROR",
    "WARN_SQL_LOSSY_DECODE",
    "WARN_SQL_NOT_SQL",
    "WARN_SQL_ROUTINE_BY_REGEX",
    "SqlParser",
]
