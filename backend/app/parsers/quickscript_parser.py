"""The QuickScript reader: one InTouch script per text file.

Record `0181` (`P17-D2`). Each file this reader recognises becomes one
`script` node -- the first producer of that kind -- or one `function` node when
its header names a QuickFunction, in domain `hmi`, declared by one `file` node.
Its references are kept under `calls`, `reads` and `writes` in `0016` Q2's
entry shape, so the shipped builder links a script to the tag list's `hmi_tag`
nodes, and a `CALL` to a QuickFunction's `function` node, whenever both are in
the loaded project set. The links are the builder's, never this reader's.

**Nothing here has been checked against a real InTouch** (`0181` Q4;
`testdata/quickscripts/README.md`; the check-later candidate at the foot of
`PROGRESS.md`):

- every script file inside an InTouch application is binary (the vendor's
  file list, Tech Note 145), so nothing this reader collects is written by
  InTouch itself: the engineer saves each script as text;
- the endings `.vbi` and `.vi`, one script per file, and the optional header
  are a community editor extension's convention (`intouch-language` 1.6.1),
  not the vendor's;
- the syntax follows the vendor's *InTouch HMI Scripting and Logic Guide*
  (2007, Revision A).

What the reader does, in order:

- decodes `utf-8-sig`, then `cp1252`, then lossy `utf-8`, mirroring the ST
  reader;
- masks every `{ ... }` comment and every `" ... "` string literal with spaces
  of the same length, keeping line feeds, so lines and columns still address
  the original text. Braces do not nest. A comment or string that never
  closes masks to the end of the file, warns, and nothing after it is read;
- recognises a script: no NUL in the text, a `;` in the masked text, and a
  first non-blank masked character that opens an identifier. Any other file
  yields no node and one `WARN_QUICKSCRIPT_NOT_A_SCRIPT` note;
- reads the header: the first comment, when it opens `{>`, holding
  `@Field value` lines up to its closing brace (the `{<}` marker). An
  `@ScriptType` that is not a known type makes the whole header ignored, with
  one warning; a repeated field other than `@Param` keeps its first value,
  with one warning;
- splits the masked text into pieces at every `;`, at every whole-word `THEN`
  and `ELSE`, and after the line of a piece that begins with `FOR`;
- keeps references: every identifier that is not a keyword, a `DIM` local
  declared before it, a QuickFunction parameter, or a name followed by `(`.
  A dotted `Tag.Dotfield` is kept as `Tag` alone, because the builder's
  normalized rung also matches a dotted reference's trailing segment, and
  its whole text goes to `dotfields`. `Access:Item` goes to
  `remote_references` only. A name after `CALL` is the only source of
  `calls`; any other `name(` -- and a statement `name <one token>` -- is a
  standard function, kept in `builtin_calls`, which yields no edge;
- checks `IF`/`ENDIF` and `FOR`/`NEXT` balance; each imbalance warns and
  lowers the stage to `regex_chunk`, and references are still read.

**A script's project is the loaded project folder** (`0180` Q4): the root the
registry hands the factory, or the file's parent folder when none is supplied.

Never raises on malformed input (`0010` decision 7): only `OSError` from
reading the bytes propagates. The five `WARN_QUICKSCRIPT_` codes below are
recorded in `0181`, as `base.py` requires of an added code.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass, field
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
from backend.app.parsers.base import (
    DegradationStage,
    ParserResult,
    ParserWarning,
    content_hash_bytes,
)
from backend.app.parsers.degradation import WARN_ENCODING_REPLACED, LadderTracker

#: The file is not a QuickScript: nothing is read from it.
WARN_QUICKSCRIPT_NOT_A_SCRIPT = "WARN_QUICKSCRIPT_NOT_A_SCRIPT"
#: An `IF` without `ENDIF`, a `FOR` without `NEXT`, or a closer without an opener.
WARN_QUICKSCRIPT_UNBALANCED_BLOCK = "WARN_QUICKSCRIPT_UNBALANCED_BLOCK"
#: A comment or a string literal that never closes.
WARN_QUICKSCRIPT_UNTERMINATED = "WARN_QUICKSCRIPT_UNTERMINATED"
#: A header whose `@ScriptType` is not a known type, or a field repeated.
WARN_QUICKSCRIPT_HEADER_IGNORED = "WARN_QUICKSCRIPT_HEADER_IGNORED"
#: The never-raise arm: an unexpected error while reading the script.
WARN_QUICKSCRIPT_INTERNAL_ERROR = "WARN_QUICKSCRIPT_INTERNAL_ERROR"

#: A script whose header names no type, or has no header.
UNKNOWN_SCRIPT_TYPE = "unknown"

_KEYWORDS = frozenset(
    {
        "if", "then", "else", "endif", "for", "to", "step", "next", "exit",
        "dim", "as", "call", "return", "and", "or", "not", "mod", "shl", "shr",
    }
)
#: The `DIM ... AS` data types, keywords only directly after `AS`.
_TYPE_NAMES = frozenset({"discrete", "integer", "real", "message"})

_SCRIPT_TYPES = frozenset(
    {
        "application",
        "window",
        "key",
        "condition",
        "data_change",
        "action",
        "activex_event",
        "quickfunction",
    }
)
#: The community extension's spellings, case-folded.
_SCRIPT_TYPE_ALIASES = {
    "keyscript": "key",
    "datachange": "data_change",
    "application-script": "application",
}

_IDENTIFIER = r"[A-Za-z_$][A-Za-z0-9_$]*"
_IDENTIFIER_RE = re.compile(_IDENTIFIER)
_TOKEN_RE = re.compile(
    rf"(?P<remote>{_IDENTIFIER}:[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*)"
    rf"|(?P<ident>{_IDENTIFIER}(?:\.{_IDENTIFIER})*)"
    r"|(?P<number>0[xX][0-9A-Fa-f]+"
    r"|[0-9]+(?:\.[0-9]*)?(?:[eE][+-]?[0-9]+)?"
    r"|\.[0-9]+(?:[eE][+-]?[0-9]+)?)"
    r"|(?P<op>\*\*|==|<>|<=|>=|[-+*/~&|^<>=(),:;])"
)
_RECOGNISED_START_RE = re.compile(r"\s*[A-Za-z_$]")
_HEADER_FIELD_RE = re.compile(r"(?m)^[ \t]*@(\S+)[ \t]*([^\r\n]*)")


def _decode_text(raw: bytes, file: str, tracker: LadderTracker) -> str:
    """`utf-8-sig` -> `cp1252` -> lossy `utf-8`, mirroring the ST reader.

    Mirrored rather than imported, because `st_parser._decode_text` is
    private. The lossy rung notes `WARN_ENCODING_REPLACED` and lowers the
    stage exactly as the original does; the script is still read.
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


class _Positions:
    """1-based lines and 0-based columns of offsets into one text."""

    def __init__(self, text: str) -> None:
        self._starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]

    def line_col(self, offset: int) -> tuple[int, int]:
        index = bisect.bisect_right(self._starts, offset) - 1
        return index + 1, offset - self._starts[index]

    def span(self, start: int, end: int) -> Span:
        start_line, start_col = self.line_col(start)
        end_line, end_col = self.line_col(end)
        return Span(
            start_line=start_line,
            start_col=start_col,
            end_line=end_line,
            end_col=end_col,
        )

    def entry(self, text: str, start: int, end: int) -> dict[str, Any]:
        """One `0016` Q2 entry: the text and its span as JSON primitives."""
        return {"text": text, "span": self.span(start, end).model_dump()}


@dataclass
class _Masked:
    text: str
    #: `(start, end, content)`: the literal with its quotes, and its content.
    literals: list[tuple[int, int, str]]
    #: `(offset, what)` of a comment or string that never closes.
    unterminated: tuple[int, str] | None
    #: `(open, close)` brace offsets of the first comment, when it closes.
    first_comment: tuple[int, int] | None


def _mask(text: str) -> _Masked:
    """Blank `{ ... }` comments and `" ... "` string literals, keeping `\\n`."""
    out = list(text)
    literals: list[tuple[int, int, str]] = []
    unterminated: tuple[int, str] | None = None
    first_comment: tuple[int, int] | None = None
    seen_comment = False
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch not in "{\"":
            i += 1
            continue
        closer = "}" if ch == "{" else '"'
        close = text.find(closer, i + 1)
        end = n if close == -1 else close + 1
        for k in range(i, end):
            if text[k] != "\n":
                out[k] = " "
        if close == -1:
            unterminated = (i, "comment" if ch == "{" else "string literal")
            break
        if ch == "{":
            if not seen_comment:
                first_comment = (i, close)
            seen_comment = True
        else:
            literals.append((i, end, text[i + 1 : close]))
        i = end
    return _Masked("".join(out), literals, unterminated, first_comment)


@dataclass
class _Header:
    fields: dict[str, Any]
    script_type: str
    name: str | None
    params: list[str]
    #: Offset just past the header's closing brace.
    end: int


def _read_header(
    text: str,
    masked: _Masked,
    positions: _Positions,
    file: str,
    tracker: LadderTracker,
) -> _Header | None:
    """The community header, when the first comment opens `{>`.

    `None` when there is none, and when its `@ScriptType` is not a known type:
    that header is ignored whole, with one warning, as if it were absent.
    """
    if masked.first_comment is None:
        return None
    open_at, close_at = masked.first_comment
    if not text.startswith(">", open_at + 1):
        return None
    body_start = open_at + 2
    body = text[body_start:close_at]

    fields: dict[str, Any] = {}
    written: dict[str, str] = {}
    repeats: list[tuple[str, int, int]] = []
    type_at: tuple[int, int] | None = None
    for match in _HEADER_FIELD_RE.finditer(body):
        name = match.group(1)
        value = match.group(2).strip()
        if value.endswith("{<"):
            value = value[:-2].rstrip()
        start = body_start + match.start(1) - 1
        end = body_start + match.end()
        folded = name.casefold()
        if folded == "param":
            key = written.setdefault(folded, name)
            fields.setdefault(key, []).append(value)
            continue
        if folded in written:
            repeats.append((name, start, end))
            continue
        written[folded] = name
        fields[name] = value
        if folded == "scripttype":
            type_at = (start, end)

    script_type = UNKNOWN_SCRIPT_TYPE
    if type_at is not None:
        stated = fields[written["scripttype"]]
        folded_type = stated.casefold()
        folded_type = _SCRIPT_TYPE_ALIASES.get(folded_type, folded_type)
        if folded_type not in _SCRIPT_TYPES:
            span = positions.span(*type_at)
            tracker.note(
                WARN_QUICKSCRIPT_HEADER_IGNORED,
                f"'{file}' line {span.start_line}: the header's @ScriptType "
                f"{stated!r} is not a known script type; the whole header was "
                "ignored",
                file,
                span,
            )
            return None
        script_type = folded_type
    for name, start, end in repeats:
        span = positions.span(start, end)
        tracker.note(
            WARN_QUICKSCRIPT_HEADER_IGNORED,
            f"'{file}' line {span.start_line}: the header field @{name} repeats "
            "an earlier field; the first value was kept",
            file,
            span,
        )

    name_key = written.get("name")
    stated_name = fields[name_key].strip() if name_key is not None else ""
    params: list[str] = []
    if script_type == "quickfunction" and "param" in written:
        for value in fields[written["param"]]:
            for word in _IDENTIFIER_RE.findall(value):
                if word.casefold() not in _TYPE_NAMES:
                    params.append(word)
                    break
    return _Header(
        fields=fields,
        script_type=script_type,
        name=stated_name or None,
        params=params,
        end=close_at + 1,
    )


@dataclass
class _Token:
    kind: str
    text: str
    start: int
    end: int
    keyword: bool = False

    def is_keyword(self, word: str) -> bool:
        return self.keyword and self.text.casefold() == word

    def is_op(self, op: str) -> bool:
        return self.kind == "op" and self.text == op


def _tokens(masked: _Masked) -> list[_Token]:
    """The masked text's tokens, with each string literal as one token."""
    found: list[_Token] = []
    for match in _TOKEN_RE.finditer(masked.text):
        kind = match.lastgroup or "op"
        found.append(_Token(kind, match.group(0), match.start(), match.end()))
    for start, end, content in masked.literals:
        found.append(_Token("string", content, start, end))
    found.sort(key=lambda token: token.start)
    previous: _Token | None = None
    for token in found:
        if token.kind == "ident" and "." not in token.text:
            folded = token.text.casefold()
            token.keyword = folded in _KEYWORDS or (
                folded in _TYPE_NAMES
                and previous is not None
                and previous.is_keyword("as")
            )
        previous = token
    return found


def _pieces(tokens: list[_Token], positions: _Positions) -> list[list[_Token]]:
    """Split at `;`, at whole-word `THEN` and `ELSE`, and after a FOR line."""
    pieces: list[list[_Token]] = []
    current: list[_Token] = []
    for_line: int | None = None
    for token in tokens:
        if for_line is not None and positions.line_col(token.start)[0] > for_line:
            pieces.append(current)
            current, for_line = [], None
        if token.is_op(";") or token.is_keyword("then") or token.is_keyword("else"):
            pieces.append(current)
            current, for_line = [], None
            continue
        if not current and token.is_keyword("for"):
            for_line = positions.line_col(token.start)[0]
        current.append(token)
    if current:
        pieces.append(current)
    return pieces


@dataclass
class _References:
    positions: _Positions
    excluded: set[str]
    dims: list[dict[str, Any]] = field(default_factory=list)
    calls: list[dict[str, Any]] = field(default_factory=list)
    reads: list[dict[str, Any]] = field(default_factory=list)
    writes: list[dict[str, Any]] = field(default_factory=list)
    dotfields: list[dict[str, Any]] = field(default_factory=list)
    remote_references: list[dict[str, Any]] = field(default_factory=list)
    builtin_calls: list[dict[str, Any]] = field(default_factory=list)

    def entry(self, token: _Token) -> dict[str, Any]:
        return self.positions.entry(token.text, token.start, token.end)

    def reference(self, token: _Token, into: list[dict[str, Any]]) -> None:
        """A tag reference, or a remote one; locals and parameters are not."""
        if token.kind == "remote":
            self.remote_references.append(self.entry(token))
            return
        head = token.text.split(".", 1)[0]
        if head.casefold() in self.excluded:
            return
        if head != token.text:
            self.dotfields.append(self.entry(token))
            into.append(
                self.positions.entry(head, token.start, token.start + len(head))
            )
            return
        into.append(self.entry(token))

    def scan(self, tokens: list[_Token]) -> None:
        """References, calls and standard-function calls in an expression."""
        i = 0
        while i < len(tokens):
            token = tokens[i]
            following = tokens[i + 1] if i + 1 < len(tokens) else None
            if token.kind == "remote":
                self.reference(token, self.reads)
            elif token.is_keyword("call"):
                if (
                    following is not None
                    and following.kind == "ident"
                    and not following.keyword
                ):
                    self.calls.append(self.entry(following))
                    i += 1
            elif token.kind == "ident" and not token.keyword:
                if following is not None and following.is_op("("):
                    self.builtin_calls.append(self.entry(token))
                else:
                    self.reference(token, self.reads)
            i += 1


def _is_name(token: _Token) -> bool:
    return token.kind == "ident" and not token.keyword


class QuickScriptParser:
    """Reader for one InTouch QuickScript saved as `.vbi` or `.vi` text.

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
        return "quickscript"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def suffixes(self) -> tuple[str, ...]:
        return (".vbi", ".vi")

    def can_parse(self, path: Path) -> bool:
        """Suffix check only. Must not read the file (`base.py` line 193)."""
        return path.suffix.casefold() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        """Read one script.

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
                        code=WARN_QUICKSCRIPT_INTERNAL_ERROR,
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

    def _not_a_script(
        self, file: str, reason: str, tracker: LadderTracker, content_hash: str
    ) -> ParserResult:
        """No node, and one note at `chunk_index`.

        `chunk_index` is the ladder's floor, not a claim that chunking
        happened, and no tracker fall-back row is added, so the one note
        stays one. A lossy-decode note the tracker already holds is kept.
        """
        note = ParserWarning(
            code=WARN_QUICKSCRIPT_NOT_A_SCRIPT,
            message=f"'{file}' is not a QuickScript: {reason}; nothing was read from it",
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
        if "\x00" in text:
            return self._not_a_script(
                file, "it holds a NUL character", tracker, content_hash
            )
        masked = _mask(text)
        if ";" not in masked.text:
            return self._not_a_script(
                file, "it holds no statement ending in ';'", tracker, content_hash
            )
        if not _RECOGNISED_START_RE.match(masked.text):
            return self._not_a_script(
                file,
                "its first token outside comments and strings is not a name",
                tracker,
                content_hash,
            )

        positions = _Positions(text)
        if masked.unterminated is not None:
            offset, what = masked.unterminated
            span = positions.span(offset, offset + 1)
            tracker.note(
                WARN_QUICKSCRIPT_UNTERMINATED,
                f"'{file}' line {span.start_line}: a {what} opened here never "
                "closes; nothing after it was read",
                file,
                span,
            )
            tracker.fall_back_to_regex(
                file,
                f"unterminated {what} at line {span.start_line}; read up to it only",
                span,
            )

        header = _read_header(text, masked, positions, file, tracker)
        script_type = header.script_type if header else UNKNOWN_SCRIPT_TYPE
        params = header.params if header else []
        refs = _References(positions, excluded={p.casefold() for p in params})
        opened: list[tuple[str, int]] = []
        for piece in _pieces(_tokens(masked), positions):
            if not piece:
                continue
            head = piece[0]
            line = positions.line_col(head.start)[0]
            if head.is_keyword("dim"):
                if len(piece) > 1 and _is_name(piece[1]) and "." not in piece[1].text:
                    refs.dims.append(refs.entry(piece[1]))
                    refs.excluded.add(piece[1].text.casefold())
            elif head.is_keyword("if") or head.is_keyword("for"):
                opened.append((head.text.upper(), line))
                if (
                    head.is_keyword("for")
                    and len(piece) > 2
                    and _is_name(piece[1])
                    and piece[2].is_op("=")
                ):
                    refs.reference(piece[1], refs.writes)
                    refs.scan(piece[3:])
                else:
                    refs.scan(piece[1:])
            elif head.is_keyword("endif") or head.is_keyword("next"):
                wanted = "IF" if head.is_keyword("endif") else "FOR"
                if opened and opened[-1][0] == wanted:
                    opened.pop()
                else:
                    self._unbalanced(
                        file,
                        f"{head.text.upper()} with no open {wanted}",
                        positions.span(head.start, head.end),
                        tracker,
                    )
            elif head.is_keyword("exit"):
                continue
            elif (
                (_is_name(head) or head.kind == "remote")
                and len(piece) > 1
                and piece[1].is_op("=")
            ):
                refs.reference(head, refs.writes)
                refs.scan(piece[2:])
            elif (
                _is_name(head)
                and "." not in head.text
                and len(piece) == 2
                and piece[1].kind in ("string", "number", "ident", "remote")
            ):
                refs.builtin_calls.append(refs.entry(head))
                refs.scan(piece[1:])
            else:
                refs.scan(piece)
        for opener, line in opened:
            closer = "ENDIF" if opener == "IF" else "NEXT"
            self._unbalanced(
                file,
                f"a {opener} without its {closer}",
                Span(start_line=line, start_col=0, end_line=line, end_col=0),
                tracker,
            )

        project = self._project(path)
        name = (header.name if header else None) or path.stem
        file_node = _file_node(file, project, text, script_type)
        script_node = GraphNode(
            id=derive_node_id(
                kind=_script_kind(script_type),
                domain=Domain.HMI,
                project=project,
                file=file,
                qualified_name=name,
            ),
            kind=_script_kind(script_type),
            name=name,
            domain=Domain.HMI,
            project=project,
            file=file,
            span=_script_span(text, header.end if header else 0),
            attrs={
                "script_type": script_type,
                "header": header.fields if header else {},
                "params": params,
                "dims": refs.dims,
                "calls": refs.calls,
                "reads": refs.reads,
                "writes": refs.writes,
                "dotfields": refs.dotfields,
                "remote_references": refs.remote_references,
                "builtin_calls": refs.builtin_calls,
                "string_literals": [
                    positions.entry(content, start, end)
                    for start, end, content in masked.literals
                ],
            },
        )
        return ParserResult(
            source_file=file,
            nodes=[file_node, script_node],
            edges=[_declares_edge(file_node.id, script_node)],
            warnings=tracker.warnings,
            stage=tracker.stage,
            content_hash=content_hash,
            parser_name=self.name,
            parser_version=self.version,
        )

    @staticmethod
    def _unbalanced(
        file: str, what: str, span: Span, tracker: LadderTracker
    ) -> None:
        tracker.note(
            WARN_QUICKSCRIPT_UNBALANCED_BLOCK,
            f"'{file}' line {span.start_line}: {what}",
            file,
            span,
        )
        tracker.fall_back_to_regex(
            file,
            f"unbalanced block at line {span.start_line}; references still read",
            span,
        )


def _script_kind(script_type: str) -> NodeKind:
    return NodeKind.FUNCTION if script_type == "quickfunction" else NodeKind.SCRIPT


def _script_span(text: str, after: int) -> Span:
    """From the first non-blank line after the header to the last non-blank line.

    `start_col` is 0; `end_col` is the last line's length without its ending.
    """
    lines = _physical_lines(text)
    first_line = text.count("\n", 0, after) + 1
    rest = text[after:]
    stripped = rest.lstrip()
    if stripped:
        first_line += rest.count("\n", 0, len(rest) - len(stripped))
    last_line = first_line
    for number in range(len(lines), 0, -1):
        if lines[number - 1].strip():
            last_line = max(number, first_line)
            break
    end_col = (
        len(lines[last_line - 1].removesuffix("\n").removesuffix("\r"))
        if last_line <= len(lines)
        else 0
    )
    return Span(start_line=first_line, start_col=0, end_line=last_line, end_col=end_col)


def _file_node(file: str, project: str, text: str, script_type: str) -> GraphNode:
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
        attrs={"script_type": script_type},
    )


def _declares_edge(parent_id: str, child: GraphNode) -> GraphEdge:
    return GraphEdge(
        src=parent_id,
        dst=child.id,
        kind=EdgeKind.DECLARES,
        confidence=CONFIDENCE_EXACT,
        evidence=[EvidenceRef(file=child.file, span=child.span)],
    )


__all__ = [
    "UNKNOWN_SCRIPT_TYPE",
    "WARN_QUICKSCRIPT_HEADER_IGNORED",
    "WARN_QUICKSCRIPT_INTERNAL_ERROR",
    "WARN_QUICKSCRIPT_NOT_A_SCRIPT",
    "WARN_QUICKSCRIPT_UNBALANCED_BLOCK",
    "WARN_QUICKSCRIPT_UNTERMINATED",
    "QuickScriptParser",
]
