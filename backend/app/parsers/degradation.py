"""Shared graceful-degradation ladder for parsers.

Responsibility: provide the shared graceful-degradation ladder used by all
parsers — structured parse, falling back to regex chunking, falling back to
chunk-level indexing — so that ingest warns rather than aborts, and never
discards codebase context.

Blueprint anchor: §6.

Wave / deliverable: W3 / S2-4.

Frozen symbols this module must consume, never redefine: ``DegradationStage``,
``DEGRADATION_ORDER``, ``lowest_stage``, ``ParserWarning``, the ``WARN_*``
codes, all from ``parsers/base.py``.

Public surface, frozen by the W3 plan so W6 inherits it unchanged:

* ``LadderTracker`` — accumulates one file's degradation history across
  members. Fidelity is monotonically non-increasing: once a tracker has
  fallen to a lower rung, a later structured success elsewhere in the same
  file never raises the file's reported stage back up (``lowest_stage``
  handles the comparison; this module never re-implements it).
* ``TextChunk`` / ``chunk_text`` — the rung-3 plain chunker: deterministic,
  line-bounded, non-overlapping partitioning of text into ``Span``-tagged
  chunks, used when nothing structured could be recovered from a file.
* ``WARN_ENCODING_REPLACED`` — a new warning code (this module owns it
  because every parser needs it, not just one language) for the lossy-decode
  path, recorded in decision 0012.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from backend.app.graph.models import Span
from backend.app.parsers.base import (
    WARN_FALLBACK_CHUNK,
    WARN_FALLBACK_REGEX,
    DegradationStage,
    ParserWarning,
    lowest_stage,
)

# New code for the lossy-decode path (`utf-8` with `errors="replace"`, after
# `utf-8-sig` and `cp1252` both failed). Matches `WARN_CODE_PATTERN`. Owned
# here, not in a language module, because every parser that reads bytes off
# disk can hit a bad encoding. Recorded in decision 0012.
WARN_ENCODING_REPLACED = "WARN_ENCODING_REPLACED"

# The rung-3 chunker's line budget per chunk. Chosen in the 80-200 line range
# the plan specifies: large enough that a typical POU body, GVL block or SQL
# script fits in one or two chunks (so a chunk boundary rarely bisects a
# single logical unit), small enough that one chunk's text stays inside a
# single `/context/preview` section budget without needing further splitting
# downstream. Not derived from any measurement — a defensible, documented
# choice, not a magic number scattered at call sites.
CHUNK_MAX_LINES = 120


class TextChunk(BaseModel):
    """One line-bounded slice of chunk-level (rung 3) text.

    ``span`` is 1-based in the coordinate system of the text handed to
    ``chunk_text`` — the caller is responsible for resolving it through a
    ``LineMap`` if the chunked text was itself an extracted TwinCAT block.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str
    span: Span


def chunk_text(text: str, *, max_lines: int = CHUNK_MAX_LINES) -> list[TextChunk]:
    """Partition ``text`` into contiguous, non-overlapping line chunks.

    Every input line belongs to exactly one chunk; no chunk exceeds
    ``max_lines`` lines; chunks are emitted in order; empty input yields an
    empty list (there is nothing to index, not one empty chunk). Splitting is
    purely line-count-bounded — rung 3 exists precisely because nothing
    structured could be recovered, so there is no syntax left to respect.
    """
    if text == "":
        return []

    lines = text.split("\n")
    # `str.split` on a trailing "\n" produces a final empty element; a text
    # that ends with a newline should not manifest as an extra empty final
    # line belonging to no real content.
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines = lines[:-1]

    chunks: list[TextChunk] = []
    total = len(lines)
    start = 0
    while start < total:
        end = min(start + max_lines, total)
        chunk_lines = lines[start:end]
        chunk_text_value = "\n".join(chunk_lines)
        chunks.append(
            TextChunk(
                text=chunk_text_value,
                span=Span(
                    start_line=start + 1,
                    start_col=0,
                    end_line=end,
                    end_col=len(chunk_lines[-1]) if chunk_lines else 0,
                ),
            )
        )
        start = end
    return chunks


class LadderTracker:
    """Accumulates one file's degradation history as it is parsed.

    Fidelity is monotonically non-increasing: ``stage`` always reports the
    lowest rung ``lowest_stage`` has seen so far, never a rung that was
    already left behind. This lets a parser process several independent
    members (POU body, methods, actions, property accessors) and report one
    honest file-level stage — the worst any of them needed — exactly as
    blueprint §6 and ``base.lowest_stage`` intend.
    """

    def __init__(self) -> None:
        self._stage: DegradationStage = DegradationStage.STRUCTURED
        self._warnings: list[ParserWarning] = []

    @property
    def stage(self) -> DegradationStage:
        """The lowest rung reached so far by any content in this file."""
        return self._stage

    @property
    def warnings(self) -> list[ParserWarning]:
        """A copy of the accumulated warnings, in emission order."""
        return list(self._warnings)

    def _lower_to(self, target: DegradationStage) -> None:
        self._stage = lowest_stage(self._stage, target)

    def fall_back_to_regex(
        self, file: str, reason: str, span: Span | None = None
    ) -> ParserWarning:
        """Record a structured→regex_chunk fall-back for one region.

        Lowers the tracker's stage via ``lowest_stage`` (never raises it) and
        appends exactly one ``ParserWarning`` carrying the frozen
        ``WARN_FALLBACK_REGEX`` code and the stage the tracker holds *after*
        this fall-back.
        """
        self._lower_to(DegradationStage.REGEX_CHUNK)
        warning = ParserWarning(
            code=WARN_FALLBACK_REGEX,
            message=reason,
            file=file,
            span=span,
            stage=self._stage,
        )
        self._warnings.append(warning)
        return warning

    def fall_back_to_chunk(
        self, file: str, reason: str, span: Span | None = None
    ) -> ParserWarning:
        """Record a fall-back to chunk_index (the lowest rung) for a region.

        Lowers the tracker's stage via ``lowest_stage`` and appends exactly
        one ``ParserWarning`` carrying the frozen ``WARN_FALLBACK_CHUNK`` code
        and the stage the tracker holds after this fall-back
        (``chunk_index``, since it is the lowest rung and ``lowest_stage``
        never climbs back from it).
        """
        self._lower_to(DegradationStage.CHUNK_INDEX)
        warning = ParserWarning(
            code=WARN_FALLBACK_CHUNK,
            message=reason,
            file=file,
            span=span,
            stage=self._stage,
        )
        self._warnings.append(warning)
        return warning

    def note(
        self, code: str, message: str, file: str, span: Span | None = None
    ) -> ParserWarning:
        """Record a non-degrading warning at the tracker's current stage.

        Used for events worth recording (e.g. a lossy-decode notice) that do
        not themselves represent a fall-back and must not change ``stage``.
        """
        warning = ParserWarning(
            code=code,
            message=message,
            file=file,
            span=span,
            stage=self._stage,
        )
        self._warnings.append(warning)
        return warning


__all__ = [
    "CHUNK_MAX_LINES",
    "WARN_ENCODING_REPLACED",
    "LadderTracker",
    "TextChunk",
    "chunk_text",
]
