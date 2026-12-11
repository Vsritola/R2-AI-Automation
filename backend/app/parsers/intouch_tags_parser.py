"""The InTouch tag-list reader: the CSV file InTouch's DBDump utility exports.

Record `0180` (`P17-D`). Each tag in the list becomes one `hmi_tag` node in
domain `hmi` -- the first producer of that kind -- declared by one `file`
node for the list itself. Nothing is linked to anything else here: binding a
tag to a PLC symbol is `P17-H`'s, and no node carries a `calls`, `reads` or
`writes` key, so the builder harvests no reference from one.

**The layout is read from web descriptions nobody has checked against a real
export** (`testdata/intouch/README.md`, and the check-later candidate at the
foot of `PROGRESS.md`):

- a file is a tag list when its first non-blank row's first cell, stripped,
  begins with a colon; any other CSV adds nothing to the graph and leaves
  one `WARN_INTOUCH_NOT_A_TAG_LIST` note (`0180` Q2);
- a row whose first cell, stripped and case-folded, begins with `:mode=` is
  the directive row and is ignored;
- any other colon row opens a section: the text after the colon, stripped,
  is the tag type, and the row's cells are the column names;
- each following row is one tag, its first cell, stripped, the tag name, and
  the remaining cells map to the section's column names in order;
- blank rows are skipped silently.

A file in the single-table layout one source describes (a `:mode=` row, then
one header row with no colon) reads as a tag list whose every row sits
outside a section: each row warns and no tag is produced.

**A tag's project is the loaded project folder** (`0180` Q4): the root the
registry hands the factory, or the file's parent folder when none is
supplied. It is the name ingest gives the file's `files` row, so a tag's
`GraphNode.project` equals `files.project`.

**A repeated tag is refused here, not by the store.** `hmi` folds case
(`CASE_FOLDING_DOMAINS`), and the store upserts nodes by id, so `Tank1` and
`TANK1` in one file would otherwise collapse silently into one node. The
first is kept and the second warns.

Never raises on malformed input (`0010` decision 7): only `OSError` from
reading the bytes propagates, which is what lets the walker's unreadable-file
warning apply. The five `WARN_INTOUCH_` codes below are recorded in `0180`,
as `base.py` requires of an added code.
"""

from __future__ import annotations

import csv
from collections.abc import Iterator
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
    fold_identifier,
)
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
    content_hash_bytes,
)
from backend.app.parsers.degradation import WARN_ENCODING_REPLACED, LadderTracker

#: The file is not a tag list (`0180` Q2): nothing is read from it.
WARN_INTOUCH_NOT_A_TAG_LIST = "WARN_INTOUCH_NOT_A_TAG_LIST"
#: A tag row before any section header; the row is skipped.
WARN_INTOUCH_ROW_OUTSIDE_SECTION = "WARN_INTOUCH_ROW_OUTSIDE_SECTION"
#: An empty tag name beside data, or more cells than the section has columns.
WARN_INTOUCH_ROW_MALFORMED = "WARN_INTOUCH_ROW_MALFORMED"
#: A tag name repeated in one file after case folding; the first is kept.
WARN_INTOUCH_DUPLICATE_TAG = "WARN_INTOUCH_DUPLICATE_TAG"
#: The never-raise arm: an unexpected error while reading the list.
WARN_INTOUCH_INTERNAL_ERROR = "WARN_INTOUCH_INTERNAL_ERROR"

_SECTION_MARK = ":"
_DIRECTIVE_PREFIX = ":mode="


def _decode_text(raw: bytes, file: str, tracker: LadderTracker) -> str:
    """`utf-8-sig` -> `cp1252` -> lossy `utf-8`, mirroring the ST reader.

    Mirrored rather than imported, because `st_parser._decode_text` is
    private. The lossy rung notes `WARN_ENCODING_REPLACED` and lowers the
    stage exactly as the original does; the tags are still read.
    """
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


def _physical_lines(text: str) -> list[str]:
    """`text` split after each `\\n`, every line keeping its own ending.

    A line is what ends at a line feed, the numbering the ST reader's spans
    use, so a CRLF file and its LF copy give the same line numbers.
    """
    lines: list[str] = []
    start = 0
    while start < len(text):
        end = text.find("\n", start)
        if end == -1:
            lines.append(text[start:])
            break
        lines.append(text[start : end + 1])
        start = end + 1
    return lines


def _records(text: str) -> Iterator[tuple[list[str], Span]]:
    """Each CSV record with the span of the lines it occupies.

    A record runs from the line after the previous record to the last line
    the reader consumed for it, so a quoted cell holding a line break widens
    its record's span. `end_col` is the last line's length without its line
    ending.
    """
    lines = _physical_lines(text)
    reader = csv.reader(lines)
    previous = 0
    for cells in reader:
        first = previous + 1
        last = reader.line_num
        previous = last
        end_col = len(lines[last - 1].removesuffix("\n").removesuffix("\r"))
        yield cells, Span(start_line=first, start_col=0, end_line=last, end_col=end_col)


def _is_blank(cells: list[str]) -> bool:
    return all(not cell.strip() for cell in cells)


def _file_node(file: str, project: str, text: str, tag_count: int) -> GraphNode:
    total_lines = max(1, len(text.split("\n")))
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.FILE,
            domain=Domain.HMI,
            project=project,
            file=file,
            qualified_name=file,
        ),
        kind=NodeKind.FILE,
        name=Path(file).name,
        domain=Domain.HMI,
        project=project,
        file=file,
        span=Span(start_line=1, start_col=0, end_line=total_lines, end_col=0),
        attrs={"tag_count": tag_count},
    )


def _tag_node(
    file: str,
    project: str,
    name: str,
    tag_type: str,
    columns: list[str],
    cells: list[str],
    span: Span,
) -> GraphNode:
    fields: dict[str, Any] = dict(zip(columns[1:], cells[1:]))
    return GraphNode(
        id=derive_node_id(
            kind=NodeKind.HMI_TAG,
            domain=Domain.HMI,
            project=project,
            file=file,
            qualified_name=name,
        ),
        kind=NodeKind.HMI_TAG,
        name=name,
        domain=Domain.HMI,
        project=project,
        file=file,
        span=span,
        attrs={"tag_type": tag_type, "fields": fields},
    )


def _declares_edge(parent_id: str, child: GraphNode) -> GraphEdge:
    return GraphEdge(
        src=parent_id,
        dst=child.id,
        kind=EdgeKind.DECLARES,
        confidence=CONFIDENCE_EXACT,
        evidence=[EvidenceRef(file=child.file, span=child.span)],
    )


class InTouchTagListParser:
    """Reader for the InTouch tag list, the CSV file DBDump exports.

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
        return "intouch_tags"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def suffixes(self) -> tuple[str, ...]:
        return (".csv",)

    def can_parse(self, path: Path) -> bool:
        """Suffix check only. Must not read the file (`base.py` line 193)."""
        return path.suffix.casefold() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        """Read one tag list.

        Never raises on malformed input; only ``OSError`` from an unreadable
        ``path`` propagates.
        """
        file = path.as_posix()
        raw = path.read_bytes()
        content_hash = content_hash_bytes(raw)
        try:
            return self._read(path, file, raw, content_hash)
        except Exception as exc:
            detail = " ".join(f"{type(exc).__name__}: {exc}".split())
            return ParserResult(
                source_file=file,
                nodes=[],
                edges=[],
                warnings=[
                    ParserWarning(
                        code=WARN_INTOUCH_INTERNAL_ERROR,
                        message=(
                            f"unexpected internal error while reading '{file}'; "
                            f"nothing was read from it: {detail}"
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

    def _not_a_tag_list(
        self, file: str, tracker: LadderTracker, content_hash: str
    ) -> ParserResult:
        """No node, and one note at `chunk_index` (`0180` Q2).

        `chunk_index` is the ladder's floor, not a claim that chunking
        happened, and no tracker fall-back row is added, so the one note
        stays one. A lossy-decode note the tracker already holds is kept.
        """
        note = ParserWarning(
            code=WARN_INTOUCH_NOT_A_TAG_LIST,
            message=(
                f"'{file}' is not an InTouch tag list: its first non-blank row "
                "does not begin with a colon; nothing was read from it"
            ),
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
        self, path: Path, file: str, raw: bytes, content_hash: str
    ) -> ParserResult:
        tracker = LadderTracker()
        text = _decode_text(raw, file, tracker)
        project = self._project(path)

        tags: list[GraphNode] = []
        first_line_of: dict[str, int] = {}
        columns: list[str] | None = None
        tag_type = ""
        recognised = False
        for cells, span in _records(text):
            if _is_blank(cells):
                continue
            head = cells[0].strip()
            if not recognised:
                if not head.startswith(_SECTION_MARK):
                    return self._not_a_tag_list(file, tracker, content_hash)
                recognised = True
            if head.startswith(_SECTION_MARK):
                if head.casefold().startswith(_DIRECTIVE_PREFIX):
                    continue
                tag_type = head[len(_SECTION_MARK) :].strip()
                columns = cells
                continue
            if columns is None:
                tracker.note(
                    WARN_INTOUCH_ROW_OUTSIDE_SECTION,
                    f"'{file}' line {span.start_line}: a tag row before any "
                    "section header; the row was skipped",
                    file,
                    span,
                )
                continue
            if not head or len(cells) > len(columns):
                tracker.note(
                    WARN_INTOUCH_ROW_MALFORMED,
                    f"'{file}' line {span.start_line}: the row has an empty "
                    "tag name beside data, or more cells than its section's "
                    f"{len(columns)} columns; the row was skipped",
                    file,
                    span,
                )
                continue
            folded = fold_identifier(head, Domain.HMI)
            if folded in first_line_of:
                tracker.note(
                    WARN_INTOUCH_DUPLICATE_TAG,
                    f"'{file}' line {span.start_line}: the tag {head!r} repeats "
                    f"the tag on line {first_line_of[folded]} once case is "
                    "folded; the first was kept and this row was skipped",
                    file,
                    span,
                )
                continue
            first_line_of[folded] = span.start_line
            tags.append(_tag_node(file, project, head, tag_type, columns, cells, span))

        if not recognised:
            return self._not_a_tag_list(file, tracker, content_hash)

        file_node = _file_node(file, project, text, len(tags))
        return ParserResult(
            source_file=file,
            nodes=[file_node, *tags],
            edges=[_declares_edge(file_node.id, tag) for tag in tags],
            warnings=tracker.warnings,
            stage=tracker.stage,
            content_hash=content_hash,
            parser_name=self.name,
            parser_version=self.version,
        )


__all__ = [
    "WARN_INTOUCH_DUPLICATE_TAG",
    "WARN_INTOUCH_INTERNAL_ERROR",
    "WARN_INTOUCH_NOT_A_TAG_LIST",
    "WARN_INTOUCH_ROW_MALFORMED",
    "WARN_INTOUCH_ROW_OUTSIDE_SECTION",
    "InTouchTagListParser",
]
