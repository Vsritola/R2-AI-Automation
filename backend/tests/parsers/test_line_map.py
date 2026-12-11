"""Resolution arithmetic and invariants of the TwinCAT line map (§6).

The map is what makes acceptance criterion 5 ("a finding on a .TcPOU-derived
node jumps to the correct original XML line") provable, so these assertions
cover the three things that silently break it: off-by-one arithmetic,
member-blind lookup, and out-of-range clamping.
"""

import pytest
from pydantic import ValidationError

from backend.app.graph.models import Span
from backend.app.parsers.base import content_hash_bytes
from backend.app.parsers.line_map import (
    BlockKind,
    LineEnding,
    LineMap,
    LineMapBlock,
    LineMapResolutionError,
)

CONTAINER = "plc/PlcProjectA/POUs/FB_Pump.TcPOU"
CONTAINER_HASH = content_hash_bytes(b"<POU>...</POU>")


def pou_declaration() -> LineMapBlock:
    """Extracted lines 1..3 land on container lines 5..7."""
    return LineMapBlock(
        member_path="FB_Pump",
        block_kind=BlockKind.DECLARATION,
        extracted_start_line=1,
        extracted_line_count=3,
        container_start_line=5,
        container_start_byte=120,
        container_end_byte=180,
        line_ending=LineEnding.CRLF,
        cdata_wrapped=True,
    )


def pou_implementation() -> LineMapBlock:
    """Extracted lines 4..7 land on container lines 12..15."""
    return LineMapBlock(
        member_path="FB_Pump",
        block_kind=BlockKind.IMPLEMENTATION,
        extracted_start_line=4,
        extracted_line_count=4,
        container_start_line=12,
        container_first_line_col_offset=9,
        container_start_byte=240,
        container_end_byte=320,
        line_ending=LineEnding.CRLF,
        cdata_wrapped=True,
    )


def method_implementation() -> LineMapBlock:
    """A second implementation block, owned by a method, lines 8..9."""
    return LineMapBlock(
        member_path="FB_Pump.Run",
        block_kind=BlockKind.IMPLEMENTATION,
        extracted_start_line=8,
        extracted_line_count=2,
        container_start_line=31,
        container_start_byte=520,
        container_end_byte=560,
        line_ending=LineEnding.CRLF,
        cdata_wrapped=True,
    )


def sample_map() -> LineMap:
    return LineMap(
        container_file=CONTAINER,
        container_hash=CONTAINER_HASH,
        blocks=[pou_declaration(), pou_implementation(), method_implementation()],
    )


@pytest.mark.parametrize(
    ("block_kind", "extracted_line", "container_line"),
    [
        (BlockKind.DECLARATION, 1, 5),
        (BlockKind.DECLARATION, 2, 6),
        (BlockKind.DECLARATION, 3, 7),
        (BlockKind.IMPLEMENTATION, 4, 12),
        (BlockKind.IMPLEMENTATION, 6, 14),
        (BlockKind.IMPLEMENTATION, 7, 15),
    ],
)
def test_first_interior_and_last_lines_resolve(
    block_kind: BlockKind, extracted_line: int, container_line: int
) -> None:
    """Every boundary and interior line maps to the true container line."""
    assert (
        sample_map().resolve("FB_Pump", block_kind, extracted_line)
        == container_line
    )


def test_resolution_is_member_aware() -> None:
    """The same block kind under two members resolves differently."""
    line_map = sample_map()
    assert line_map.resolve("FB_Pump", BlockKind.IMPLEMENTATION, 4) == 12
    assert line_map.resolve("FB_Pump.Run", BlockKind.IMPLEMENTATION, 8) == 31


def test_member_lookup_is_case_insensitive() -> None:
    """§6 matches IEC identifiers case-insensitively; so does this map."""
    line_map = sample_map()
    assert line_map.resolve("fb_pump.RUN", BlockKind.IMPLEMENTATION, 9) == 32


@pytest.mark.parametrize("extracted_line", [0, 3, 8, 99])
def test_out_of_range_raises_instead_of_clamping(extracted_line: int) -> None:
    """A line outside the block is an error, never a nearest-line guess."""
    with pytest.raises(LineMapResolutionError):
        sample_map().resolve(
            "FB_Pump", BlockKind.IMPLEMENTATION, extracted_line
        )


def test_unknown_member_or_kind_raises() -> None:
    """Addressing a block that does not exist is a named failure."""
    line_map = sample_map()
    with pytest.raises(LineMapResolutionError):
        line_map.resolve("FB_Valve", BlockKind.IMPLEMENTATION, 4)
    with pytest.raises(LineMapResolutionError):
        line_map.resolve("FB_Pump.Run", BlockKind.DECLARATION, 8)


def test_block_for_extracted_line_finds_owner_and_rejects_gaps() -> None:
    """Whole-document lookup finds the owning block, or fails loudly."""
    line_map = sample_map()
    assert line_map.block_for_extracted_line(2) == pou_declaration()
    assert line_map.block_for_extracted_line(9) == method_implementation()
    with pytest.raises(LineMapResolutionError):
        line_map.block_for_extracted_line(50)


def test_span_resolution_uses_container_coordinates() -> None:
    """Spans are translated wholesale, with the first-line column offset."""
    resolved = sample_map().resolve_span(
        "FB_Pump",
        BlockKind.IMPLEMENTATION,
        Span(start_line=4, start_col=0, end_line=5, end_col=12),
    )
    assert resolved == Span(
        start_line=12, start_col=9, end_line=13, end_col=12
    )


def test_span_resolution_rejects_out_of_range_span() -> None:
    """A span reaching past the block end does not silently truncate."""
    with pytest.raises(LineMapResolutionError):
        sample_map().resolve_span(
            "FB_Pump",
            BlockKind.DECLARATION,
            Span(start_line=3, start_col=0, end_line=4, end_col=0),
        )


def test_byte_ranges_are_monotonic_and_disjoint() -> None:
    """The rewrap precondition: ordered, non-overlapping byte ranges."""
    blocks = sample_map().blocks
    for earlier, later in zip(blocks, blocks[1:]):
        assert earlier.container_end_byte >= earlier.container_start_byte
        assert later.container_start_byte >= earlier.container_end_byte


def test_overlapping_byte_ranges_are_rejected() -> None:
    """An overlapping map cannot express a byte-faithful substitution."""
    overlapping = pou_implementation().model_copy(
        update={"container_start_byte": 150}
    )
    with pytest.raises(ValidationError):
        LineMap(
            container_file=CONTAINER,
            container_hash=CONTAINER_HASH,
            blocks=[pou_declaration(), overlapping],
        )


def test_inverted_byte_range_is_rejected() -> None:
    """`container_end_byte` may not precede `container_start_byte`."""
    with pytest.raises(ValidationError):
        LineMapBlock(
            member_path="FB_Pump",
            block_kind=BlockKind.DECLARATION,
            extracted_start_line=1,
            extracted_line_count=1,
            container_start_line=5,
            container_start_byte=200,
            container_end_byte=100,
            line_ending=LineEnding.LF,
            cdata_wrapped=False,
        )


def test_duplicate_block_keys_are_rejected() -> None:
    """One member cannot own two blocks of the same kind."""
    duplicate = pou_declaration().model_copy(
        update={
            "member_path": "fb_pump",
            "container_start_byte": 400,
            "container_end_byte": 420,
        }
    )
    with pytest.raises(ValidationError):
        LineMap(
            container_file=CONTAINER,
            container_hash=CONTAINER_HASH,
            blocks=[pou_declaration(), duplicate],
        )


def test_empty_block_resolves_nothing() -> None:
    """An empty Declaration is representable and resolves no line."""
    empty = LineMapBlock(
        member_path="GVL_Main",
        block_kind=BlockKind.DECLARATION,
        extracted_start_line=1,
        extracted_line_count=0,
        container_start_line=4,
        container_start_byte=80,
        container_end_byte=80,
        line_ending=LineEnding.LF,
        cdata_wrapped=True,
    )
    assert not empty.contains_extracted_line(1)
    with pytest.raises(LineMapResolutionError):
        empty.resolve(1)


def test_line_map_round_trips_through_json_unchanged() -> None:
    """The map is persisted as JSON in the graph DB, so this must hold."""
    line_map = sample_map()
    assert LineMap.model_validate_json(line_map.model_dump_json()) == line_map


def test_line_endings_expose_their_literal_sequence() -> None:
    """Byte-faithful rewrap needs the real characters, not just the name."""
    assert LineEnding.CRLF.sequence == "\r\n"
    assert LineEnding.LF.sequence == "\n"
    assert {member.value for member in LineEnding} == {"crlf", "lf"}


def test_stale_map_is_detectable() -> None:
    """A map records its container's hash so it is never blindly trusted."""
    line_map = sample_map()
    assert line_map.matches_container(CONTAINER_HASH)
    assert not line_map.matches_container(content_hash_bytes(b"edited"))
