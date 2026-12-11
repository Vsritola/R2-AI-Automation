"""Parser contract: result shape, warning shape and the `Parser` protocol.

Implements blueprint §6 (graceful degradation ladder, incremental indexing)
and §5 (the node/edge objects a parse produces). Frozen at Milestone 2
Wave 1 Block C; rationale in
`docs/decisions/0010-graph-and-parser-contract-freeze.md`. Concrete parsers
are Wave 3 and Wave 6 work (S2-2 … S2-6); none exist yet and nothing here
imports a grammar.

The behavioural contract every parser owes (blueprint §6): **`parse` never
raises on malformed input.** It returns a degraded `ParserResult` carrying
warnings, because ingest must never abort on a bad file and never discard
codebase context. A parser that raises is a defect in that parser, not an
expected path for callers to handle.
"""

from __future__ import annotations

import enum
import hashlib
from pathlib import Path
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.graph.models import GraphEdge, GraphNode, Span
from backend.app.parsers.line_map import LineMap

# SHA-256 digests are 64 lowercase hex characters.
_HASH_PATTERN = r"^[0-9a-f]{64}$"

# Stable machine-readable warning codes, same discipline as the `ERR_` codes
# of blueprint §3's error model: acceptance criteria 2 and 6 are proven by
# *counting and naming* warnings, so these strings are contract, not log
# text. Parsers may add codes; every added code must match
# `WARN_CODE_PATTERN` and be recorded in the owning wave's decision entry.
WARN_CODE_PATTERN = r"^WARN_[A-Z0-9_]+$"

# The two codes the ladder itself requires: §6 mandates that every fallback
# warns, so each rung transition has a code from the day the ladder exists.
WARN_FALLBACK_REGEX = "WARN_PARSE_FALLBACK_REGEX"
WARN_FALLBACK_CHUNK = "WARN_PARSE_FALLBACK_CHUNK"


class DegradationStage(enum.StrEnum):
    """The three rungs of blueprint §6's graceful-degradation ladder.

    Exactly three: structured parse, then regex/chunk extraction for the
    content that failed it, then plain chunk-level indexing in the worst
    case. There is no fourth rung and no "unknown" — a file that reached no
    rung at all did not produce a `ParserResult`.
    """

    STRUCTURED = "structured"
    REGEX_CHUNK = "regex_chunk"
    CHUNK_INDEX = "chunk_index"

    @property
    def rung(self) -> int:
        """0 for the highest-fidelity rung, 2 for the lowest."""
        return DEGRADATION_ORDER.index(self)


DEGRADATION_ORDER: tuple[DegradationStage, ...] = (
    DegradationStage.STRUCTURED,
    DegradationStage.REGEX_CHUNK,
    DegradationStage.CHUNK_INDEX,
)


def lowest_stage(
    first: DegradationStage, second: DegradationStage
) -> DegradationStage:
    """The lower-fidelity of two rungs.

    A file's reported stage is the lowest rung any of its content needed, so
    a single degraded region is visible in the file's record.
    """
    return first if first.rung >= second.rung else second


def content_hash_bytes(data: bytes) -> str:
    """SHA-256 over raw bytes, lowercase hex — the frozen hash algorithm.

    Over **bytes**, never over decoded text: a line-ending or encoding change
    rewrites the file and must therefore invalidate the index, which a hash
    of decoded text would silently hide.
    """
    return hashlib.sha256(data).hexdigest()


def content_hash_file(path: Path) -> str:
    """`content_hash_bytes` of a file's contents, read in binary mode."""
    return content_hash_bytes(path.read_bytes())


class ParserWarning(BaseModel):
    """One degradation or tolerated-construct event from a parse.

    Blueprint §6: "every fallback logs a warning; ingest never aborts on a
    bad file and never discards codebase context". These are persisted (see
    the graph schema's `ingest_warnings` table) because a warning that exists
    only in a log file cannot be asserted in an acceptance drill.
    """

    model_config = ConfigDict(extra="forbid")

    code: str = Field(pattern=WARN_CODE_PATTERN)
    message: str = Field(min_length=1)
    file: str = Field(min_length=1)
    span: Span | None = None

    # The rung the parser fell back to when this warning was emitted.
    stage: DegradationStage


class ParserResult(BaseModel):
    """Everything one parse of one file yields.

    `content_hash` and the parser identity together make §6's incremental
    indexing correct rather than approximate: content-only invalidation is
    insufficient, because when a parser improves, unchanged files must be
    re-parsed. Without a recorded parser version the index silently keeps the
    previous milestone's output forever.
    """

    model_config = ConfigDict(extra="forbid")

    source_file: str = Field(min_length=1)
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    warnings: list[ParserWarning]

    # Present for TwinCAT-derived content, absent for everything else.
    line_map: LineMap | None = None

    # The lowest rung any content in this file actually required.
    stage: DegradationStage

    # SHA-256 over `source_file`'s raw bytes, lowercase hex.
    content_hash: str = Field(pattern=_HASH_PATTERN)

    parser_name: str = Field(min_length=1)
    parser_version: str = Field(min_length=1)

    @model_validator(mode="after")
    def _check_line_map_describes_this_file(self) -> ParserResult:
        """A line map must describe exactly the file that was parsed.

        A map whose container path or hash disagrees with the result would
        send every code-view jump for this file to the wrong place, silently.
        """
        if self.line_map is None:
            return self
        if self.line_map.container_file != self.source_file:
            raise ValueError(
                f"line_map describes '{self.line_map.container_file}' but the "
                f"result is for '{self.source_file}'"
            )
        if self.line_map.container_hash != self.content_hash:
            raise ValueError(
                "line_map.container_hash disagrees with content_hash for "
                f"'{self.source_file}'"
            )
        return self


@runtime_checkable
class Parser(Protocol):
    """What every concrete parser must provide (blueprint §6).

    Implementations live in this package from Wave 3 onward. A registry that
    dispatches across parsers is Wave 6's concern, once more than one parser
    exists to register.
    """

    @property
    def name(self) -> str:
        """Stable parser identity, recorded on every `ParserResult`."""
        ...

    @property
    def version(self) -> str:
        """Parser version. Bumping it invalidates this parser's index rows."""
        ...

    @property
    def suffixes(self) -> tuple[str, ...]:
        """Lowercase file suffixes this parser claims (e.g. `(".tcpou",)`)."""
        ...

    def can_parse(self, path: Path) -> bool:
        """Whether this parser claims `path`. Must not read the file."""
        ...

    def parse(self, path: Path) -> ParserResult:
        """Parse one file.

        **Never raises on malformed input.** On failure to parse structurally,
        fall back down `DegradationStage`, emit a `ParserWarning` for each
        fallback, and return the degraded result.
        """
        ...
