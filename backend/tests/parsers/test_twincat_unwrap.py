"""Tests for the TwinCAT container unwrap + byte-anchored line map (S2-3).

Ground truth for container line numbers below was captured independently of
this module via ``findstr /N`` over the real fixture files (see
``docs/verification/evidence/m2-w3-st-core.txt``), never re-derived from
``unwrap`` itself. Byte-range fidelity is re-verified here with a naive,
regex-free CDATA/plain-block scanner distinct from ``twincat_unwrap``'s own
tag regex, so a bug shared between the module and its test cannot hide.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pytest

from backend.app.apply import prove_round_trip
from backend.app.parsers.base import DegradationStage, content_hash_bytes
from backend.app.parsers.line_map import BlockKind, LineEnding, LineMapResolutionError
from backend.app.parsers.serializer_twincat import (
    UnsafeReplacementError,
    _check_replacement,
    encode_block_text,
    rewrap,
)
from backend.app.parsers.st_parser import StructuredTextParser
from backend.app.parsers.twincat_unwrap import (
    WARN_XML_MALFORMED,
    WARN_XML_NO_BLOCKS,
    unwrap,
)

FIXTURE_ROOT = Path(__file__).resolve().parents[3] / "testdata"
FB_PUMP = FIXTURE_ROOT / "st" / "FB_Pump.TcPOU"
GVL_CONSTANTS = FIXTURE_ROOT / "st" / "GVL_Constants.TcGVL"
PRAGMAS = FIXTURE_ROOT / "st" / "Pragmas_DirectAddress.TcPOU"
TRUNCATED = FIXTURE_ROOT / "malformed" / "Truncated.TcPOU"

#: TwinCAT's own export form, referenced in place (record 0170 decision 2):
#: a Beckhoff Atlanta demo whose implementation sits inside the ``<ST>``
#: element every real export carries, and probe D1's subject in the P16-M9
#: review. Its bytes are pinned by the vendor rule (``0093`` decision 5)
#: through ``test_public_corpus.py``'s counts, never copied here. The
#: relative form is what the parser is handed (DEF-18: node ids fold the
#: path string); the absolute form is what ``unwrap`` reads.
CLOCK_GENERATOR_REL = Path(
    "testdata/public/atlanta-office-demos/2-Tile-Xplanar_ATL/PLC1/POUs/"
    "10_GeneralPlcBlocks/ClockGenerator.TcPOU"
)
CLOCK_GENERATOR = FIXTURE_ROOT.parent / CLOCK_GENERATOR_REL
GOLDEN_DIR = Path(__file__).resolve().parent / "golden"
ST_OPEN = b"<ST><![CDATA["
ST_CLOSE = b"]]></ST>"

DECL = BlockKind.DECLARATION
IMPL = BlockKind.IMPLEMENTATION


def _naive_cdata_slices(raw: bytes) -> list[bytes]:
    """Independently locate every complete CDATA block's raw byte content.

    Deliberately does not reuse ``twincat_unwrap``'s tag regex: a plain
    ``bytes.find`` walk over the literal ``<![CDATA[`` / ``]]>`` markers,
    stopping (not raising) the moment a closing marker is missing -- which is
    exactly the truncated-file case.
    """
    open_marker = b"<![CDATA["
    close_marker = b"]]>"
    slices: list[bytes] = []
    pos = 0
    while True:
        start = raw.find(open_marker, pos)
        if start == -1:
            break
        start += len(open_marker)
        end = raw.find(close_marker, start)
        if end == -1:
            break
        slices.append(raw[start:end])
        pos = end + len(close_marker)
    return slices


def _naive_plain_block(raw: bytes, tag: str) -> bytes:
    """Independently locate one non-CDATA ``<tag>...</tag>`` block's bytes."""
    open_tag = f"<{tag}>".encode()
    close_tag = f"</{tag}>".encode()
    start = raw.find(open_tag) + len(open_tag)
    end = raw.find(close_tag, start)
    return raw[start:end]


# ---------------------------------------------------------------------------
# FB_Pump.TcPOU -- the wave's line-map unit proof.
# ---------------------------------------------------------------------------


def test_fb_pump_block_count_and_stage() -> None:
    result = unwrap(FB_PUMP)
    assert result.tracker.stage == DegradationStage.STRUCTURED
    assert result.tracker.warnings == []
    assert result.line_map is not None
    assert len(result.line_map.blocks) == 9


# (member_path, block_kind, extracted_start_line, extracted_line_count,
#  container_start_line, line_ending, cdata_wrapped) -- ground truth,
# container_start_line cross-checked against the independent `findstr /N`
# capture: Declaration@4, Implementation@30, Method@62/Declaration@63/
# Implementation@67, Action@70/Implementation@71, Property@74/Get@75/
# Declaration@76/Implementation@77/Set@80/Declaration@81/Implementation@82.
# The two zero-length declarations observed no ending and take the container
# default -- CRLF, the dominant ending of FB_Pump's other seven blocks
# (decision 0124 decision 1; they pinned LF until P15R-C).
FB_PUMP_BLOCKS = [
    ("FB_Pump", DECL, 1, 25, 4, LineEnding.CRLF, True),
    ("FB_Pump", IMPL, 26, 31, 30, LineEnding.CRLF, True),
    ("FB_Pump.Run", DECL, 57, 3, 63, LineEnding.CRLF, True),
    ("FB_Pump.Run", IMPL, 60, 1, 67, LineEnding.CRLF, True),
    ("FB_Pump.Reset", IMPL, 61, 1, 71, LineEnding.CRLF, True),
    ("FB_Pump.Speed.Get", DECL, 62, 0, 76, LineEnding.CRLF, True),
    ("FB_Pump.Speed.Get", IMPL, 62, 1, 77, LineEnding.CRLF, True),
    ("FB_Pump.Speed.Set", DECL, 63, 0, 81, LineEnding.CRLF, True),
    ("FB_Pump.Speed.Set", IMPL, 63, 1, 82, LineEnding.CRLF, True),
]


@pytest.mark.parametrize(
    (
        "member_path",
        "block_kind",
        "extracted_start_line",
        "extracted_line_count",
        "container_start_line",
        "line_ending",
        "cdata_wrapped",
    ),
    FB_PUMP_BLOCKS,
)
def test_fb_pump_block_fields(
    member_path: str,
    block_kind: BlockKind,
    extracted_start_line: int,
    extracted_line_count: int,
    container_start_line: int,
    line_ending: LineEnding,
    cdata_wrapped: bool,
) -> None:
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    block = result.line_map.block_for(member_path, block_kind)
    assert block.extracted_start_line == extracted_start_line
    assert block.extracted_line_count == extracted_line_count
    assert block.container_start_line == container_start_line
    assert block.line_ending is line_ending
    assert block.cdata_wrapped is cdata_wrapped


def test_fb_pump_action_has_no_declaration_block() -> None:
    """Action-without-Declaration: Reset has an Implementation, no Declaration."""
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    result.line_map.block_for("FB_Pump.Reset", IMPL)
    with pytest.raises(LineMapResolutionError):
        result.line_map.block_for("FB_Pump.Reset", DECL)


def test_fb_pump_property_has_four_distinct_accessor_blocks() -> None:
    """Property case: Get and Set each carry Declaration and Implementation."""
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    for member_path in ("FB_Pump.Speed.Get", "FB_Pump.Speed.Set"):
        result.line_map.block_for(member_path, DECL)
        result.line_map.block_for(member_path, IMPL)


@pytest.mark.parametrize(
    ("member_path", "block_kind", "extracted_line", "container_line"),
    [
        # FB_Pump declaration: first, interior, last extracted line.
        ("FB_Pump", DECL, 1, 4),
        ("FB_Pump", DECL, 13, 16),
        ("FB_Pump", DECL, 25, 28),
        # FB_Pump implementation: first, interior, last extracted line.
        ("FB_Pump", IMPL, 26, 30),
        ("FB_Pump", IMPL, 41, 45),
        ("FB_Pump", IMPL, 56, 60),
        # FB_Pump.Run implementation: single-line block.
        ("FB_Pump.Run", IMPL, 60, 67),
    ],
)
def test_fb_pump_extracted_to_original_resolution(
    member_path: str, block_kind: BlockKind, extracted_line: int, container_line: int
) -> None:
    """The wave's required extracted->original line-map unit proof."""
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    assert (
        result.line_map.resolve(member_path, block_kind, extracted_line)
        == container_line
    )


def test_fb_pump_byte_fidelity_independent_of_module() -> None:
    """Every block's byte range re-decodes to exactly its CDATA content.

    Uses a naive, module-independent CDATA scanner (see
    ``_naive_cdata_slices``) so this proof does not merely restate the
    module's own regex output.
    """
    raw = FB_PUMP.read_bytes()
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    naive_slices = _naive_cdata_slices(raw)
    assert len(naive_slices) == len(result.line_map.blocks) == 9
    for block, expected in zip(result.line_map.blocks, naive_slices, strict=True):
        actual = raw[block.container_start_byte : block.container_end_byte]
        assert actual == expected


def test_fb_pump_content_hash_matches_raw_bytes() -> None:
    """content_hash is over raw bytes; proves .gitattributes is holding."""
    raw = FB_PUMP.read_bytes()
    result = unwrap(FB_PUMP)
    assert result.content_hash == content_hash_bytes(raw)
    assert result.line_map is not None
    assert result.line_map.container_hash == result.content_hash


# ---------------------------------------------------------------------------
# GVL_Constants.TcGVL -- LF, plain-text (not CDATA-wrapped), Declaration only.
# ---------------------------------------------------------------------------


def test_gvl_constants_single_plain_lf_block() -> None:
    result = unwrap(GVL_CONSTANTS)
    assert result.tracker.stage == DegradationStage.STRUCTURED
    assert result.tracker.warnings == []
    assert result.line_map is not None
    assert len(result.line_map.blocks) == 1
    block = result.line_map.block_for("GVL_Constants", DECL)
    assert block.line_ending is LineEnding.LF
    assert block.cdata_wrapped is False
    assert block.container_start_line == 4
    with pytest.raises(LineMapResolutionError):
        result.line_map.block_for("GVL_Constants", IMPL)


def test_gvl_constants_byte_fidelity_independent_of_module() -> None:
    raw = GVL_CONSTANTS.read_bytes()
    result = unwrap(GVL_CONSTANTS)
    assert result.line_map is not None
    block = result.line_map.block_for("GVL_Constants", DECL)
    expected = _naive_plain_block(raw, "Declaration")
    actual = raw[block.container_start_byte : block.container_end_byte]
    assert actual == expected


# ---------------------------------------------------------------------------
# Pragmas_DirectAddress.TcPOU -- criterion 6: tolerated constructs are
# warning-free even at the unwrap layer (Decision W3-D2).
# ---------------------------------------------------------------------------


def test_pragmas_direct_address_structured_zero_warnings() -> None:
    result = unwrap(PRAGMAS)
    assert result.tracker.stage == DegradationStage.STRUCTURED
    assert result.tracker.warnings == []
    assert result.line_map is not None
    assert len(result.line_map.blocks) == 2
    decl = result.line_map.block_for("FB_Station", DECL)
    impl = result.line_map.block_for("FB_Station", IMPL)
    assert decl.container_start_line == 4
    assert impl.container_start_line == 20


def test_pragmas_direct_address_byte_fidelity_preserves_tolerated_content() -> None:
    """The nested comment, pointer deref and string literal survive intact."""
    raw = PRAGMAS.read_bytes()
    result = unwrap(PRAGMAS)
    assert result.line_map is not None
    naive_slices = _naive_cdata_slices(raw)
    assert len(naive_slices) == 2
    for block, expected in zip(result.line_map.blocks, naive_slices, strict=True):
        actual = raw[block.container_start_byte : block.container_end_byte]
        assert actual == expected

    impl_bytes = raw[
        result.line_map.block_for("FB_Station", IMPL).container_start_byte : (
            result.line_map.block_for("FB_Station", IMPL).container_end_byte
        )
    ]
    assert b"(* outer (* inner *) comment about END_IF handling *)" in impl_bytes
    assert b"pStation^.rFlow" in impl_bytes
    assert b"this string contains END_IF and %Q* literally" in impl_bytes

    decl_bytes = raw[
        result.line_map.block_for("FB_Station", DECL).container_start_byte : (
            result.line_map.block_for("FB_Station", DECL).container_end_byte
        )
    ]
    assert b"{attribute 'hide'}" in decl_bytes
    assert b"{attribute 'reflection'}" in decl_bytes
    assert b"{warning disable C0371}" in decl_bytes
    assert b"AT %I*" in decl_bytes
    assert b"AT %Q*" in decl_bytes
    assert b"AT %MW10" in decl_bytes
    assert b"POINTER TO ST_Station" in decl_bytes


# ---------------------------------------------------------------------------
# Truncated.TcPOU -- malformed XML: never raises, degrades to regex_chunk.
# ---------------------------------------------------------------------------


def test_truncated_never_raises_and_degrades() -> None:
    result = unwrap(TRUNCATED)  # must not raise
    assert result.tracker.stage.rung >= DegradationStage.REGEX_CHUNK.rung
    codes = {w.code for w in result.tracker.warnings}
    assert WARN_XML_MALFORMED in codes


def test_the_malformed_warning_does_not_name_only_the_wrong_cause() -> None:
    """`P9-G2` phase 3, `0075` decision 6. **Behaviour unchanged** -- the test
    above still pins the code and the rung, and this one pins only the words.

    The old message said "XML is not well-formed", which sends an engineer to
    repair markup. The case that actually turns up is a legacy ANSI export
    whose declaration says utf-8 while its bytes are cp1252: it fails this
    check, and the same bytes declaring windows-1252 parse cleanly (measured
    both ways at `P8-D`). The check cannot tell the two apart, so the message
    must name both rather than confidently name one.
    """
    result = unwrap(TRUNCATED)
    message = next(
        w.message for w in result.tracker.warnings if w.code == WARN_XML_MALFORMED
    )

    assert "encoding" in message, "the message does not offer the encoding cause"
    assert "malformed" in message, "the message dropped the genuine-markup cause"
    assert "no content was lost" in message, "the message does not say what was kept"
    # The parser's own diagnosis is still carried: dropping it would trade one
    # kind of unhelpfulness for another.
    assert "unclosed CDATA section" in message


def test_truncated_yields_only_the_complete_declaration_block() -> None:
    result = unwrap(TRUNCATED)
    assert result.line_map is not None
    assert len(result.line_map.blocks) == 1
    block = result.line_map.block_for("FB_Broken", DECL)
    assert block.container_start_line == 4
    with pytest.raises(LineMapResolutionError):
        result.line_map.block_for("FB_Broken", IMPL)


def test_truncated_byte_fidelity_independent_of_module() -> None:
    raw = TRUNCATED.read_bytes()
    result = unwrap(TRUNCATED)
    assert result.line_map is not None
    naive_slices = _naive_cdata_slices(raw)
    assert len(naive_slices) == 1
    block = result.line_map.blocks[0]
    actual = raw[block.container_start_byte : block.container_end_byte]
    assert actual == naive_slices[0]


# ---------------------------------------------------------------------------
# Ending-less blocks take the container's dominant ending (P15C-02, decision
# 0124 decision 1). The rule, pinned arm by arm: a block that observed an
# ending keeps it; an ending-less block takes the per-block majority of its
# container's other blocks; LF wins only a strict majority, so a tie or an
# evidence-free container defaults to CRLF, TwinCAT's native form.
# ---------------------------------------------------------------------------


def _synthetic_container(*blocks: bytes) -> bytes:
    """A minimal well-formed .TcPOU carrying ``blocks`` as CDATA bodies, in
    document order: the POU's own Declaration, its Implementation, then one
    Method declaration per further block (distinct member paths, or the
    LineMap validator refuses the duplicate keys). CRLF XML framing
    throughout — the framing deliberately never votes, so these tests prove
    the default comes from the blocks alone."""
    parts: list[bytes] = []
    for index, content in enumerate(blocks):
        wrapped = b"<![CDATA[" + content + b"]]>"
        if index == 0:
            parts.append(b"    <Declaration>" + wrapped + b"</Declaration>\r\n")
        elif index == 1:
            parts.append(
                b"    <Implementation>" + wrapped + b"</Implementation>\r\n"
            )
        else:
            parts.append(
                b'    <Method Name="M%d">\r\n' % index
                + b"      <Declaration>"
                + wrapped
                + b"</Declaration>\r\n    </Method>\r\n"
            )
    return (
        b'<?xml version="1.0" encoding="utf-8"?>\r\n'
        b'<TcPlcObject Version="1.1.0.1">\r\n'
        b'  <POU Name="FB_Endings" '
        b'Id="{11111111-2222-3333-4444-555555555555}">\r\n'
        + b"".join(parts)
        + b"  </POU>\r\n</TcPlcObject>\r\n"
    )


def _endings_of(container: bytes, tmp_path: Path) -> list[LineEnding]:
    staged = tmp_path / "Endings.TcPOU"
    staged.write_bytes(container)
    result = unwrap(staged)
    assert result.line_map is not None
    return [block.line_ending for block in result.line_map.blocks]


def test_an_ending_less_block_takes_a_crlf_majority(tmp_path: Path) -> None:
    """Two CRLF-observing siblings, one LF, one ending-less: the majority is
    CRLF and the ending-less block records it. The observing blocks keep
    exactly what they observed — the default never overrides evidence."""
    endings = _endings_of(
        _synthetic_container(
            b"VAR\r\nEND_VAR\r\n", b"a := 1;\r\n", b"b := 2;\n", b""
        ),
        tmp_path,
    )
    assert endings == [
        LineEnding.CRLF,
        LineEnding.CRLF,
        LineEnding.LF,
        LineEnding.CRLF,
    ]


def test_an_ending_less_block_takes_an_lf_majority(tmp_path: Path) -> None:
    """LF strictly outvotes CRLF (2:1), so the ending-less block records LF —
    the CRLF XML framing around the blocks does not vote."""
    endings = _endings_of(
        _synthetic_container(
            b"VAR\nEND_VAR\n", b"a := 1;\n", b"b := 2;\r\n", b""
        ),
        tmp_path,
    )
    assert endings == [
        LineEnding.LF,
        LineEnding.LF,
        LineEnding.CRLF,
        LineEnding.LF,
    ]


def test_a_tied_container_defaults_its_ending_less_block_to_crlf(
    tmp_path: Path,
) -> None:
    """One vote each way is not a strict LF majority: CRLF wins the tie."""
    endings = _endings_of(
        _synthetic_container(b"a := 1;\r\n", b"b := 2;\n", b""), tmp_path
    )
    assert endings == [LineEnding.CRLF, LineEnding.LF, LineEnding.CRLF]


def test_an_evidence_free_container_defaults_to_crlf(tmp_path: Path) -> None:
    """No block observed any ending — empty and single-line-without-newline
    blocks all abstain — so every one records CRLF, the TwinCAT-native form."""
    endings = _endings_of(
        _synthetic_container(b"", b"VAR x : INT; END_VAR"), tmp_path
    )
    assert endings == [LineEnding.CRLF, LineEnding.CRLF]


# ---------------------------------------------------------------------------
# Zero-blocks case -- must yield line_map is None, never an empty LineMap.
# ---------------------------------------------------------------------------


def test_no_blocks_yields_no_line_map(tmp_path: Path) -> None:
    empty_pou = tmp_path / "Empty.TcPOU"
    empty_pou.write_bytes(
        b'<?xml version="1.0" encoding="utf-8"?>\r\n'
        b'<TcPlcObject Version="1.1.0.1" ProductVersion="3.1.4024.0">\r\n'
        b'  <POU Name="Empty" Id="{00000000-0000-0000-0000-000000000000}">'
        b"</POU>\r\n"
        b"</TcPlcObject>\r\n"
    )
    result = unwrap(empty_pou)
    assert result.line_map is None
    codes = {w.code for w in result.tracker.warnings}
    assert WARN_XML_NO_BLOCKS in codes
    assert result.content_hash == content_hash_bytes(empty_pou.read_bytes())


# ---------------------------------------------------------------------------
# TwinCAT's own export form (P16M9-01 / P16M9-14; record 0170 decisions 1-2):
# <Implementation>, whitespace, <ST><![CDATA[...]]></ST>, whitespace,
# </Implementation>. The block is the CDATA content; the element and its
# whitespace are bytes outside it. The P16-M9 review's probe D1, as pins.
# ---------------------------------------------------------------------------


def _st_form_implementation() -> tuple[bytes, Any, Any]:
    """The vendored file's bytes, its unwrap, and its implementation block."""
    raw = CLOCK_GENERATOR.read_bytes()
    result = unwrap(CLOCK_GENERATOR)
    assert result.line_map is not None
    return raw, result, result.line_map.block_for("ClockGenerator", IMPL)


def test_st_form_is_a_cdata_wrapped_implementation_block() -> None:
    """The block TwinCAT wrote inside ``<ST>`` is CDATA-wrapped in the map.

    Until P16R-K the plain alternative captured it as a plain-text block
    whose content was the ``<ST>`` element itself -- ``cdata_wrapped``
    False, starting on the ``<Implementation>`` line (12) at column 16 --
    and every comparison in a replacement was refused for the ``<`` it
    carries. The content begins on the ``<ST>`` line, after the six-space
    indentation and the element's own opening markers.
    """
    _raw, result, impl = _st_form_implementation()
    assert result.tracker.stage == DegradationStage.STRUCTURED
    assert result.tracker.warnings == []
    assert result.line_map is not None
    assert len(result.line_map.blocks) == 2
    decl = result.line_map.block_for("ClockGenerator", DECL)
    assert decl.cdata_wrapped is True
    assert decl.container_start_line == 4
    assert impl.cdata_wrapped is True
    assert impl.container_start_line == 13
    assert impl.container_first_line_col_offset == len("      " + ST_OPEN.decode())
    assert impl.line_ending is LineEnding.LF


def test_st_form_byte_fidelity_independent_of_module() -> None:
    """The block's byte range is exactly the CDATA content, and the bytes on
    either side of it are the element's markers: the wrapper is outside."""
    raw, result, impl = _st_form_implementation()
    assert result.line_map is not None
    naive_slices = _naive_cdata_slices(raw)
    assert len(naive_slices) == len(result.line_map.blocks) == 2
    for block, expected in zip(result.line_map.blocks, naive_slices, strict=True):
        assert raw[block.container_start_byte : block.container_end_byte] == expected
    body = raw[impl.container_start_byte : impl.container_end_byte]
    assert body.startswith(b"(* Clock generator *)")
    assert body.endswith(b"(* End *)")
    assert raw[impl.container_start_byte - len(ST_OPEN) : impl.container_start_byte] == ST_OPEN
    assert raw[impl.container_end_byte : impl.container_end_byte + len(ST_CLOSE)] == ST_CLOSE


def test_st_form_extracted_text_carries_no_element() -> None:
    """What the ST parser is handed is Structured Text, not XML."""
    _raw, result, impl = _st_form_implementation()
    assert "<ST>" not in result.extracted_text
    assert "</ST>" not in result.extracted_text
    assert "]]>" not in result.extracted_text
    lines = result.extracted_text.split("\n")
    assert lines[impl.extracted_start_line - 1] == "(* Clock generator *)"


def test_st_form_text_door_lands_inside_the_cdata_section(tmp_path: Path) -> None:
    """Probe D1's fill, as a pin: the element survives, the proof passes for
    the right reason.

    Before the fix the same fill wrote ``<Implementation>nCycleTime := 1;``
    ``</Implementation>`` -- ``<ST>`` count 1 before, 0 after -- and the
    round-trip proof passed on the produced container anyway, because it
    did re-unwrap with two blocks. Every byte outside the block is asserted
    equal, and the element is counted on both sides of the substitution.
    """
    raw, result, impl = _st_form_implementation()
    assert result.line_map is not None
    filled = encode_block_text("nCycleTime := 1;\n", impl)
    assert filled == b"nCycleTime := 1;\n"

    produced = rewrap(original=raw, line_map=result.line_map, edits={impl.key: filled})

    assert raw.count(b"<ST>") == produced.content.count(b"<ST>") == 1
    assert raw.count(b"</ST>") == produced.content.count(b"</ST>") == 1
    assert produced.content == (
        raw[: impl.container_start_byte] + filled + raw[impl.container_end_byte :]
    )

    written = tmp_path / CLOCK_GENERATOR.name
    written.write_bytes(produced.content)
    prove_round_trip(written, produced.substitutions)
    again = unwrap(written)
    assert again.tracker.stage == DegradationStage.STRUCTURED
    assert again.tracker.warnings == []
    assert again.line_map is not None
    after = again.line_map.block_for("ClockGenerator", IMPL)
    assert after.cdata_wrapped is True
    assert after.container_start_line == impl.container_start_line
    assert produced.content[after.container_start_byte : after.container_end_byte] == filled


def test_st_form_admits_a_comparison_in_the_replacement(tmp_path: Path) -> None:
    """``_check_replacement``'s CDATA rule applies to the block: ``<`` and
    ``&`` pass, ``]]>`` is still refused, and the produced container is
    well-formed XML whose re-unwrap carries the comparison verbatim."""
    raw, result, impl = _st_form_implementation()
    assert result.line_map is not None
    replacement = b"IF nA < nB & bC THEN\n\tbOut := TRUE;\nEND_IF\n"

    _check_replacement(impl, replacement)
    with pytest.raises(UnsafeReplacementError):
        _check_replacement(impl, b"a := 1; ]]> b := 2;\n")

    produced = rewrap(original=raw, line_map=result.line_map, edits={impl.key: replacement})
    ET.fromstring(produced.content)
    written = tmp_path / CLOCK_GENERATOR.name
    written.write_bytes(produced.content)
    again = unwrap(written)
    assert again.tracker.warnings == []
    assert again.line_map is not None
    after = again.line_map.block_for("ClockGenerator", IMPL)
    assert produced.content[after.container_start_byte : after.container_end_byte] == replacement


def test_st_form_parses_to_its_golden(monkeypatch: pytest.MonkeyPatch) -> None:
    """The parse of TwinCAT's own form, pinned whole (record 0170 decision 2).

    Parsed from the repository root by its repository-relative path, the
    DEF-18 discipline of ``test_st_parser.py``'s goldens. The POU's span
    ends on the last line of the ST; the plain capture ran it one line
    further, onto the indentation-only line before ``</Implementation>``.
    The ST's first and last lines share their line with the CDATA markers
    and stay inside the span, as every direct-CDATA block's do.
    """
    monkeypatch.chdir(FIXTURE_ROOT.parent)
    result = StructuredTextParser().parse(CLOCK_GENERATOR_REL)
    dump = result.model_dump(mode="json", exclude_none=True)
    golden = json.loads((GOLDEN_DIR / "clock_generator.json").read_text(encoding="utf-8"))
    assert dump == golden

    assert result.stage == DegradationStage.STRUCTURED.value
    pou = next(node for node in result.nodes if node.kind == "pou")
    container_lines = CLOCK_GENERATOR.read_bytes().decode("utf-8-sig").split("\n")
    assert container_lines[pou.span.end_line - 1] == "(* End *)]]></ST>"
    assert container_lines[pou.span.end_line].strip() == "</Implementation>"


def test_a_synthetic_st_form_container_with_crlf_whitespace(tmp_path: Path) -> None:
    """The whitespace arm on the ending the vendored file does not carry:
    CRLF around the element is admitted and none of it enters the block,
    which classifies CRLF from its own body."""
    body = b"a := 1;\r\nb := 2;\r\n"
    container = (
        b'<?xml version="1.0" encoding="utf-8"?>\r\n'
        b'<TcPlcObject Version="1.1.0.1">\r\n'
        b'  <POU Name="FB_StForm" Id="{11111111-2222-3333-4444-555555555555}">\r\n'
        b"    <Declaration><![CDATA[FUNCTION_BLOCK FB_StForm\r\nVAR\r\nEND_VAR\r\n]]></Declaration>\r\n"
        b"    <Implementation>\r\n"
        b"      <ST><![CDATA[" + body + b"]]></ST>\r\n"
        b"    </Implementation>\r\n"
        b"  </POU>\r\n</TcPlcObject>\r\n"
    )
    staged = tmp_path / "FB_StForm.TcPOU"
    staged.write_bytes(container)

    result = unwrap(staged)

    assert result.tracker.warnings == []
    assert result.line_map is not None
    impl = result.line_map.block_for("FB_StForm", IMPL)
    assert impl.cdata_wrapped is True
    assert impl.line_ending is LineEnding.CRLF
    # The element's line, counted off the bytes: one more than the CRLFs
    # before it (9 here -- the declaration body takes four lines).
    st_line = container[: container.index(ST_OPEN)].count(b"\r\n") + 1
    assert impl.container_start_line == st_line == 9
    assert container[impl.container_start_byte : impl.container_end_byte] == body
    assert "<ST>" not in result.extracted_text
