"""TwinCAT line-offset map (blueprint §6 line-offset mapping).

The XML unwrap step emits one of these per container file: an explicit index
from a line of *extracted* ST text back to the true line of the
`.TcPOU`/`.TcGVL` file as seen in TwinCAT XAE / Visual Studio. Every node
span, verification finding, counterexample line and code-view jump target
resolves through it, so this structure is load-bearing for M2 acceptance
criterion 5 and for all of M4's findings.

Frozen at Milestone 2 Wave 1 Block C; rationale in
`docs/decisions/0010-graph-and-parser-contract-freeze.md`. Two freezes here
are deliberate and consequential:

* **Byte anchoring.** Each block records the byte range its text occupies
  inside the container. A line-number-only map cannot express "replace
  exactly these bytes and leave every other byte alone", which is precisely
  what the W4 round-trip serializer must do; discovering that at W4 would
  force a redesign after W3's unwrap and W5's persisted maps already depend
  on the shape.
* **Byte-faithfulness facts.** The observed line ending and whether the text
  was CDATA-wrapped are recorded because neither is recoverable from the
  extracted text alone, and both are required to reproduce the container
  byte-for-byte.

This module is structure plus resolution arithmetic only. The XML unwrap that
populates it is Wave 3 work (S2-3); nothing here imports an XML parser.
"""

from __future__ import annotations

import enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.graph.models import Span


class LineMapError(Exception):
    """Base class for line-map failures."""


class LineMapResolutionError(LineMapError):
    """A resolution request could not be satisfied.

    Raised instead of clamping to the nearest line or returning a best guess:
    a clamped resolve is a wrong jump target that looks like a working
    feature, which is the exact failure acceptance criterion 5 exists to
    catch.
    """


class BlockKind(enum.StrEnum):
    """The two extractable block kinds of a TwinCAT XML container."""

    DECLARATION = "declaration"
    IMPLEMENTATION = "implementation"


class LineEnding(enum.StrEnum):
    """Line ending observed inside a block's text.

    Stored as a name rather than the literal sequence so the map stays
    readable when persisted as JSON; `sequence` returns the real characters.
    """

    CRLF = "crlf"
    LF = "lf"

    @property
    def sequence(self) -> str:
        """The literal characters this member denotes."""
        return "\r\n" if self is LineEnding.CRLF else "\n"


class LineMapBlock(BaseModel):
    """One `<Declaration>`/`<Implementation>` block of one container member.

    A `.TcPOU` holds many Declaration/Implementation pairs — the POU body
    plus one pair per `<Method>`, `<Action>` and `<Property>` accessor — so a
    map keyed only by block kind cannot address them. `member_path` is the
    owning member's dotted path (`FB_Pump` for the POU's own blocks,
    `FB_Pump.Run` for a method's). A `.TcGVL` may carry a Declaration alone.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    member_path: str = Field(min_length=1)
    block_kind: BlockKind

    # Position of this block inside the extracted text (1-based). The
    # extracted text for a container may concatenate several blocks, so a
    # block does not necessarily start at extracted line 1.
    extracted_start_line: int = Field(ge=1)
    extracted_line_count: int = Field(ge=0)

    # Container line on which this block's first extracted line lands.
    container_start_line: int = Field(ge=1)

    # Container columns preceding extracted column 0 on the block's *first*
    # line. Non-zero only when the extracted text begins on the same
    # container line as the opening tag; without it, a first-line span points
    # at the wrong column of the right line.
    container_first_line_col_offset: int = Field(default=0, ge=0)

    # Byte range the block's **text** occupies in the container, excluding
    # the element and CDATA markers around it: exactly the bytes a
    # byte-faithful rewrap substitutes. Half-open [start, end).
    container_start_byte: int = Field(ge=0)
    container_end_byte: int = Field(ge=0)

    # Byte-faithfulness facts, unrecoverable from the extracted text.
    line_ending: LineEnding
    cdata_wrapped: bool

    @model_validator(mode="after")
    def _check_byte_range(self) -> LineMapBlock:
        if self.container_end_byte < self.container_start_byte:
            raise ValueError(
                f"container_end_byte ({self.container_end_byte}) precedes "
                f"container_start_byte ({self.container_start_byte}) for "
                f"{self.member_path}/{self.block_kind.value}"
            )
        return self

    @property
    def key(self) -> tuple[str, BlockKind]:
        """Lookup key for this block, case-folded per §6 (IEC identifiers)."""
        return (self.member_path.casefold(), self.block_kind)

    @property
    def extracted_end_line(self) -> int:
        """Last extracted line belonging to this block.

        For an empty block this is one *below* the start line, so
        `contains_extracted_line` is false for every input.
        """
        return self.extracted_start_line + self.extracted_line_count - 1

    def contains_extracted_line(self, extracted_line: int) -> bool:
        """Whether `extracted_line` falls inside this block."""
        return self.extracted_start_line <= extracted_line <= (
            self.extracted_end_line
        )

    def resolve(self, extracted_line: int) -> int:
        """Map one extracted line to its container line.

        Raises:
            LineMapResolutionError: if the line is outside this block. Never
                clamps.
        """
        if not self.contains_extracted_line(extracted_line):
            raise LineMapResolutionError(
                f"extracted line {extracted_line} is outside "
                f"{self.member_path}/{self.block_kind.value} "
                f"(lines {self.extracted_start_line}.."
                f"{self.extracted_end_line})"
            )
        return self.container_start_line + (
            extracted_line - self.extracted_start_line
        )

    def resolve_column(self, extracted_line: int, extracted_col: int) -> int:
        """Map a column, applying the first-line container offset."""
        if extracted_line == self.extracted_start_line:
            return extracted_col + self.container_first_line_col_offset
        return extracted_col


class LineMap(BaseModel):
    """The container-level map: one entry per extracted block.

    Persisted as JSON in the graph database (`files.line_map_json`) so a
    code-view jump never re-parses the container.
    """

    model_config = ConfigDict(extra="forbid")

    container_file: str = Field(min_length=1)

    # SHA-256 over the container's raw bytes, lowercase hex — the same
    # algorithm as `parsers.base.content_hash_bytes`. Present so a stale map
    # is *detectable* rather than silently trusted.
    container_hash: str = Field(min_length=64, max_length=64)

    blocks: list[LineMapBlock] = Field(min_length=1)

    @model_validator(mode="after")
    def _check_blocks(self) -> LineMap:
        """Keys are unique; byte ranges are monotonic and non-overlapping.

        Disjoint, ordered byte ranges are what make a byte-faithful rewrap
        expressible at all: overlapping ranges cannot both be substituted.
        """
        seen: set[tuple[str, BlockKind]] = set()
        previous_end: int | None = None
        for block in self.blocks:
            if block.key in seen:
                raise ValueError(
                    f"duplicate block {block.member_path}/"
                    f"{block.block_kind.value} in line map for "
                    f"{self.container_file}"
                )
            seen.add(block.key)
            if previous_end is not None and (
                block.container_start_byte < previous_end
            ):
                raise ValueError(
                    f"block {block.member_path}/{block.block_kind.value} "
                    f"starts at byte {block.container_start_byte}, which "
                    f"overlaps or precedes the previous block's end "
                    f"({previous_end}); blocks must be ordered and disjoint"
                )
            previous_end = block.container_end_byte
        return self

    def block_for(
        self, member_path: str, block_kind: BlockKind
    ) -> LineMapBlock:
        """Find one block by member path and kind.

        `member_path` is matched case-insensitively: a line map only ever
        describes a TwinCAT container, and blueprint §6 matches IEC
        identifiers case-insensitively.

        Raises:
            LineMapResolutionError: if no such block exists.
        """
        wanted = (member_path.casefold(), block_kind)
        for block in self.blocks:
            if block.key == wanted:
                return block
        raise LineMapResolutionError(
            f"no {block_kind.value} block for member '{member_path}' in "
            f"{self.container_file}"
        )

    def resolve(
        self, member_path: str, block_kind: BlockKind, extracted_line: int
    ) -> int:
        """Map an extracted line of one block to its container line."""
        return self.block_for(member_path, block_kind).resolve(extracted_line)

    def resolve_span(
        self, member_path: str, block_kind: BlockKind, span: Span
    ) -> Span:
        """Translate a span from extracted to container coordinates.

        The result is in original source-file coordinates, which is what
        blueprint §5 requires every stored span to be.
        """
        block = self.block_for(member_path, block_kind)
        return Span(
            start_line=block.resolve(span.start_line),
            start_col=block.resolve_column(span.start_line, span.start_col),
            end_line=block.resolve(span.end_line),
            end_col=block.resolve_column(span.end_line, span.end_col),
        )

    def block_for_extracted_line(self, extracted_line: int) -> LineMapBlock:
        """Find the block owning an extracted line.

        Raises:
            LineMapResolutionError: if no block covers the line.
        """
        for block in self.blocks:
            if block.contains_extracted_line(extracted_line):
                return block
        raise LineMapResolutionError(
            f"extracted line {extracted_line} is covered by no block in "
            f"{self.container_file}"
        )

    def matches_container(self, container_hash: str) -> bool:
        """Whether this map still describes the given container content."""
        return self.container_hash == container_hash
