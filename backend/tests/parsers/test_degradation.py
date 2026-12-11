"""The shared degradation ladder (S2-4) behaves per the W3 plan's contract.

Covers: monotonic non-increasing fidelity, exactly-one-warning-per-fall-back
with the correct frozen code and post-fall-back stage, `note()` never
degrading, and the rung-3 chunker's partition/boundary/empty-input behaviour.
"""

from backend.app.graph.models import Span
from backend.app.parsers.base import (
    WARN_CODE_PATTERN,
    WARN_FALLBACK_CHUNK,
    WARN_FALLBACK_REGEX,
    DegradationStage,
    ParserWarning,
)
from backend.app.parsers.degradation import (
    CHUNK_MAX_LINES,
    WARN_ENCODING_REPLACED,
    LadderTracker,
    chunk_text,
)

FILE = "plc/PlcProjectA/POUs/FB_Pump.TcPOU"


def test_tracker_starts_structured() -> None:
    tracker = LadderTracker()
    assert tracker.stage is DegradationStage.STRUCTURED
    assert tracker.warnings == []


def test_regex_then_chunk_fallback_ends_at_chunk_index() -> None:
    tracker = LadderTracker()
    tracker.fall_back_to_regex(FILE, "structured parse failed")
    assert tracker.stage is DegradationStage.REGEX_CHUNK
    tracker.fall_back_to_chunk(FILE, "regex extraction also failed")
    assert tracker.stage is DegradationStage.CHUNK_INDEX


def test_chunk_then_regex_fallback_stays_at_chunk_index() -> None:
    """Fidelity never climbs: chunk_index is a one-way floor."""
    tracker = LadderTracker()
    tracker.fall_back_to_chunk(FILE, "nothing structured recovered")
    assert tracker.stage is DegradationStage.CHUNK_INDEX
    tracker.fall_back_to_regex(FILE, "a different member almost parsed")
    assert tracker.stage is DegradationStage.CHUNK_INDEX


def test_each_fallback_emits_exactly_one_warning_with_frozen_code_and_stage() -> None:
    tracker = LadderTracker()
    span = Span(start_line=3, start_col=0, end_line=5, end_col=0)

    regex_warning = tracker.fall_back_to_regex(FILE, "reason a", span=span)
    assert len(tracker.warnings) == 1
    assert regex_warning.code == WARN_FALLBACK_REGEX
    assert regex_warning.stage is DegradationStage.REGEX_CHUNK
    assert tracker.warnings[0].code == WARN_FALLBACK_REGEX

    chunk_warning = tracker.fall_back_to_chunk(FILE, "reason b")
    assert len(tracker.warnings) == 2
    assert chunk_warning.code == WARN_FALLBACK_CHUNK
    assert chunk_warning.stage is DegradationStage.CHUNK_INDEX


def test_note_does_not_change_stage() -> None:
    tracker = LadderTracker()
    tracker.note(WARN_ENCODING_REPLACED, "decoded with errors='replace'", FILE)
    assert tracker.stage is DegradationStage.STRUCTURED
    assert len(tracker.warnings) == 1
    assert tracker.warnings[0].code == WARN_ENCODING_REPLACED
    assert tracker.warnings[0].stage is DegradationStage.STRUCTURED

    tracker.fall_back_to_regex(FILE, "later fallback")
    tracker.note(WARN_ENCODING_REPLACED, "another notice", FILE)
    assert tracker.stage is DegradationStage.REGEX_CHUNK
    assert tracker.warnings[-1].stage is DegradationStage.REGEX_CHUNK


def test_warnings_returns_a_copy_in_emission_order() -> None:
    tracker = LadderTracker()
    tracker.note(WARN_ENCODING_REPLACED, "first", FILE)
    tracker.fall_back_to_regex(FILE, "second")
    codes = [w.code for w in tracker.warnings]
    assert codes == [WARN_ENCODING_REPLACED, WARN_FALLBACK_REGEX]
    # Mutating the returned list must not affect the tracker's own history.
    tracker.warnings.clear()
    assert len(tracker.warnings) == 2


def test_every_emitted_warning_validates_as_a_parser_warning() -> None:
    tracker = LadderTracker()
    warning = tracker.fall_back_to_chunk(FILE, "validate me")
    assert isinstance(warning, ParserWarning)
    import re

    assert re.match(WARN_CODE_PATTERN, warning.code)
    assert re.match(WARN_CODE_PATTERN, WARN_ENCODING_REPLACED)


def test_chunk_text_partitions_lines_exactly_once_contiguously() -> None:
    text = "\n".join(f"line{i}" for i in range(1, 11))  # 10 lines, no trailing \n
    chunks = chunk_text(text, max_lines=4)
    assert len(chunks) == 3
    assert chunks[0].span.start_line == 1 and chunks[0].span.end_line == 4
    assert chunks[1].span.start_line == 5 and chunks[1].span.end_line == 8
    assert chunks[2].span.start_line == 9 and chunks[2].span.end_line == 10
    # Every original line appears in exactly one chunk, reconstructable in order.
    reconstructed = "\n".join(chunk.text for chunk in chunks)
    assert reconstructed == text


def test_chunk_text_empty_input_yields_no_chunks() -> None:
    assert chunk_text("") == []


def test_chunk_text_boundary_exact_max_lines() -> None:
    text = "\n".join(f"line{i}" for i in range(1, CHUNK_MAX_LINES + 1))
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0].span.start_line == 1
    assert chunks[0].span.end_line == CHUNK_MAX_LINES


def test_chunk_text_boundary_one_over_max_lines() -> None:
    text = "\n".join(f"line{i}" for i in range(1, CHUNK_MAX_LINES + 2))
    chunks = chunk_text(text)
    assert len(chunks) == 2
    assert chunks[0].span.start_line == 1
    assert chunks[0].span.end_line == CHUNK_MAX_LINES
    assert chunks[1].span.start_line == CHUNK_MAX_LINES + 1
    assert chunks[1].span.end_line == CHUNK_MAX_LINES + 1


def test_chunk_text_trailing_newline_does_not_create_a_phantom_chunk() -> None:
    text = "line1\nline2\n"
    chunks = chunk_text(text, max_lines=10)
    assert len(chunks) == 1
    assert chunks[0].text == "line1\nline2"
    assert chunks[0].span.end_line == 2
