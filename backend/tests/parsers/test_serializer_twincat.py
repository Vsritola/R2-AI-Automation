"""Round-trip tests for the TwinCAT rewrap serializer (W4-C / O3).

Every expected value here is ground-truthed independently of
``serializer_twincat.py``: the fixture bytes on disk are the ground truth, and
each assertion is expressed against them (byte slices, an explicit ``Id="{...}"``
regex, ``difflib`` line counts) rather than against a snapshot of a previous
serializer run. Decision 0014 Q12 records why no golden JSON is added.

The four clauses of the criterion-8 exit gate — "GUIDs preserved, byte-identical
outside the edit, lossless re-parse, minimal diff" — each get their own named
test over the same unwrap→edit→rewrap fixture:

    clause 1 (GUIDs preserved)          -> test_gate_guids_preserved
    clause 2 (byte-identical outside)   -> test_gate_byte_identical_outside_edit
    clause 3 (lossless re-parse)        -> test_gate_lossless_reparse
    clause 4 (minimal diff)             -> test_gate_minimal_diff

Fixture paths are repository-relative under an autouse ``monkeypatch.chdir``,
per decision 0013's forward obligation (DEF-18 path independence).
"""

from __future__ import annotations

import difflib
import re
import tempfile
from pathlib import Path

import pytest

from backend.app.parsers.base import content_hash_bytes
from backend.app.parsers.line_map import (
    BlockKind,
    LineEnding,
    LineMap,
    LineMapBlock,
)
from backend.app.parsers.serializer_twincat import (
    AmbiguousEditError,
    DegradedContainerError,
    NoBlocksError,
    NonAsciiTextError,
    StaleLineMapError,
    UnknownBlockError,
    UnsafeReplacementError,
    encode_block_text,
    rewrap,
    rewrap_file,
    unchanged_segments,
)
from backend.app.parsers.twincat_unwrap import UnwrapResult, unwrap


REPO_ROOT = Path(__file__).resolve().parents[3]

FB_PUMP = Path("testdata/st/FB_Pump.TcPOU")
GVL_CONSTANTS = Path("testdata/st/GVL_Constants.TcGVL")
PRAGMAS = Path("testdata/st/Pragmas_DirectAddress.TcPOU")
ST_STATUS = Path("testdata/st/ST_Status.TcDUT")
TRUNCATED = Path("testdata/malformed/Truncated.TcPOU")

CONTAINERS = [FB_PUMP, GVL_CONSTANTS, PRAGMAS, ST_STATUS]

# The one-line edit used by the exit-gate tests. This literal occurs exactly
# once in FB_Pump.TcPOU (asserted below), so the resulting diff cannot be
# anything but a single line.
EDIT_FROM = b"SUPER^.Init();"
EDIT_TO = b"SUPER^.Start();"

# Every GUID TwinCAT stamps into a container is an Id="{...}" attribute value.
GUID_RE = re.compile(rb'Id="\{[0-9a-fA-F-]+\}"')

FB_PUMP_KEY: tuple[str, BlockKind] = ("fb_pump", BlockKind.IMPLEMENTATION)
FB_PUMP_DECL_KEY: tuple[str, BlockKind] = ("fb_pump", BlockKind.DECLARATION)
RUN_IMPL_KEY: tuple[str, BlockKind] = ("fb_pump.run", BlockKind.IMPLEMENTATION)
GET_DECL_KEY: tuple[str, BlockKind] = (
    "fb_pump.speed.get",
    BlockKind.DECLARATION,
)
GVL_KEY: tuple[str, BlockKind] = ("gvl_constants", BlockKind.DECLARATION)


@pytest.fixture(autouse=True)
def _run_from_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def _unwrap_bytes(content: bytes) -> UnwrapResult:
    """Unwrap in-memory bytes by staging them where ``unwrap`` can read them."""
    with tempfile.TemporaryDirectory() as directory:
        staged = Path(directory) / "reparse.TcPOU"
        staged.write_bytes(content)
        return unwrap(staged)


def _line_map(path: Path) -> LineMap:
    result = unwrap(path)
    assert result.line_map is not None
    return result.line_map


def _line_map_of_bytes(content: bytes) -> LineMap:
    result = _unwrap_bytes(content)
    assert result.line_map is not None
    return result.line_map


def _block(line_map: LineMap, key: tuple[str, BlockKind]) -> LineMapBlock:
    for block in line_map.blocks:
        if block.key == key:
            return block
    raise AssertionError(f"fixture no longer contains block {key}")


def _one_line_edit(original: bytes, block: LineMapBlock) -> bytes:
    """The block's own bytes with exactly one line changed."""
    body = original[block.container_start_byte : block.container_end_byte]
    assert body.count(EDIT_FROM) == 1, "fixture edit anchor is no longer unique"
    return body.replace(EDIT_FROM, EDIT_TO)


# --------------------------------------------------------------------------
# Identity: the base of every byte-faithfulness claim
# --------------------------------------------------------------------------


@pytest.mark.parametrize("path", CONTAINERS, ids=lambda p: p.name)
def test_empty_edit_reproduces_container_byte_for_byte(path: Path) -> None:
    original = path.read_bytes()
    result = rewrap(original=original, line_map=_line_map(path), edits={})

    assert result.content == original
    assert result.content_hash == result.original_hash == content_hash_bytes(original)
    assert result.substitutions == ()
    assert result.changed is False
    assert result.byte_delta == 0


@pytest.mark.parametrize("path", CONTAINERS, ids=lambda p: p.name)
def test_substituting_every_block_with_itself_is_the_identity(path: Path) -> None:
    original = path.read_bytes()
    line_map = _line_map(path)
    edits = {
        block.key: original[block.container_start_byte : block.container_end_byte]
        for block in line_map.blocks
    }

    result = rewrap(original=original, line_map=line_map, edits=edits)

    assert result.content == original
    assert result.byte_delta == 0
    assert len(result.substitutions) == len(line_map.blocks)


@pytest.mark.parametrize("path", CONTAINERS, ids=lambda p: p.name)
def test_unchanged_segments_partition_the_container(path: Path) -> None:
    original = path.read_bytes()
    line_map = _line_map(path)

    segments = unchanged_segments(original, line_map)

    assert len(segments) == len(line_map.blocks) + 1
    rebuilt = b""
    for index, block in enumerate(line_map.blocks):
        rebuilt += segments[index]
        rebuilt += original[block.container_start_byte : block.container_end_byte]
    rebuilt += segments[-1]
    assert rebuilt == original


# --------------------------------------------------------------------------
# Exit gate, clause by clause (criterion 8)
# --------------------------------------------------------------------------


def test_gate_guids_preserved() -> None:
    """Clause 1: GUIDs preserved."""
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, FB_PUMP_KEY)

    result = rewrap(
        original=original,
        line_map=line_map,
        edits={FB_PUMP_KEY: _one_line_edit(original, block)},
    )

    before = [match.group(0) for match in GUID_RE.finditer(original)]
    after = [match.group(0) for match in GUID_RE.finditer(result.content)]
    assert before == after
    assert len(before) == 6, "FB_Pump.TcPOU carries six Id GUIDs"

    # And the GUIDs provably lie outside every range the serializer may touch,
    # so clause 2's byte-identity proof covers them.
    ranges = [
        (candidate.container_start_byte, candidate.container_end_byte)
        for candidate in line_map.blocks
    ]
    for match in GUID_RE.finditer(original):
        start, end = match.span()
        assert all(end <= lo or start >= hi for lo, hi in ranges)


def test_gate_byte_identical_outside_edit() -> None:
    """Clause 2: byte-identical outside the edit."""
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, FB_PUMP_KEY)
    replacement = _one_line_edit(original, block)

    result = rewrap(
        original=original, line_map=line_map, edits={FB_PUMP_KEY: replacement}
    )
    after_map = _line_map_of_bytes(result.content)

    assert unchanged_segments(original, line_map) == unchanged_segments(
        result.content, after_map
    )
    # Every block except the edited one is byte-identical too.
    for before_block in line_map.blocks:
        after_block = _block(after_map, before_block.key)
        before_bytes = original[
            before_block.container_start_byte : before_block.container_end_byte
        ]
        after_bytes = result.content[
            after_block.container_start_byte : after_block.container_end_byte
        ]
        if before_block.key == FB_PUMP_KEY:
            assert after_bytes == replacement
        else:
            assert after_bytes == before_bytes


def test_gate_lossless_reparse() -> None:
    """Clause 3: lossless re-parse."""
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, FB_PUMP_KEY)

    result = rewrap(
        original=original,
        line_map=line_map,
        edits={FB_PUMP_KEY: _one_line_edit(original, block)},
    )
    reparsed = _unwrap_bytes(result.content)

    assert list(reparsed.tracker.warnings) == []
    assert reparsed.line_map is not None
    assert len(reparsed.line_map.blocks) == len(line_map.blocks)
    delta = result.byte_delta
    for before_block, after_block in zip(
        line_map.blocks, reparsed.line_map.blocks, strict=True
    ):
        assert after_block.member_path == before_block.member_path
        assert after_block.block_kind == before_block.block_kind
        assert after_block.cdata_wrapped == before_block.cdata_wrapped
        if after_block.container_start_byte <= block.container_start_byte:
            shift = 0
        else:
            shift = delta
        assert (
            after_block.container_start_byte
            == before_block.container_start_byte + shift
        )
    assert reparsed.line_map.matches_container(result.content_hash)


def test_gate_minimal_diff() -> None:
    """Clause 4: minimal diff — one line added, one removed, nothing else."""
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, FB_PUMP_KEY)

    result = rewrap(
        original=original,
        line_map=line_map,
        edits={FB_PUMP_KEY: _one_line_edit(original, block)},
    )

    added = removed = 0
    for line in difflib.unified_diff(
        original.decode("ascii").splitlines(),
        result.content.decode("ascii").splitlines(),
        lineterm="",
        n=0,
    ):
        if line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    assert (added, removed) == (1, 1)


# --------------------------------------------------------------------------
# Zero-length blocks (decision 0014 Q6) and multi-block ordering (Q10)
# --------------------------------------------------------------------------


def test_filling_a_zero_length_block() -> None:
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, GET_DECL_KEY)
    assert block.container_start_byte == block.container_end_byte

    filled = b"VAR\r\nEND_VAR\r\n"
    result = rewrap(
        original=original, line_map=line_map, edits={GET_DECL_KEY: filled}
    )

    assert result.byte_delta == len(filled)
    assert len(result.content) == len(original) + len(filled)
    reparsed = _unwrap_bytes(result.content)
    assert list(reparsed.tracker.warnings) == []
    assert reparsed.line_map is not None
    after = _block(reparsed.line_map, GET_DECL_KEY)
    assert (
        result.content[after.container_start_byte : after.container_end_byte] == filled
    )


def test_emptying_a_non_empty_block() -> None:
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, RUN_IMPL_KEY)
    assert block.container_end_byte > block.container_start_byte

    result = rewrap(original=original, line_map=line_map, edits={RUN_IMPL_KEY: b""})

    assert result.byte_delta == -(
        block.container_end_byte - block.container_start_byte
    )
    reparsed = _unwrap_bytes(result.content)
    assert reparsed.line_map is not None
    assert len(reparsed.line_map.blocks) == len(line_map.blocks)
    after = _block(reparsed.line_map, RUN_IMPL_KEY)
    assert after.container_start_byte == after.container_end_byte


def test_multiple_blocks_substitute_in_original_coordinates() -> None:
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    decl = _block(line_map, FB_PUMP_DECL_KEY)
    run = _block(line_map, RUN_IMPL_KEY)

    grown = b"X" * (decl.container_end_byte - decl.container_start_byte + 40)
    shrunk = b"Run := FALSE;\r\n"
    result = rewrap(
        original=original,
        line_map=line_map,
        edits={FB_PUMP_DECL_KEY: grown, RUN_IMPL_KEY: shrunk},
    )

    # Reported in ascending original coordinates, never re-indexed.
    starts = [sub.container_start_byte for sub in result.substitutions]
    assert starts == sorted(starts)
    assert [sub.member_path for sub in result.substitutions] == [
        decl.member_path,
        run.member_path,
    ]
    assert result.substitutions[0].container_start_byte == decl.container_start_byte
    assert result.substitutions[1].container_start_byte == run.container_start_byte
    assert result.substitutions[0].byte_delta == 40
    assert result.byte_delta == 40 + len(shrunk) - (
        run.container_end_byte - run.container_start_byte
    )
    assert len(result.content) == len(original) + result.byte_delta
    assert grown in result.content
    assert shrunk in result.content


def test_edit_keys_are_case_insensitive() -> None:
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)

    result = rewrap(
        original=original,
        line_map=line_map,
        edits={("FB_PUMP.Run", BlockKind.IMPLEMENTATION): b"Run := FALSE;\r\n"},
    )

    assert len(result.substitutions) == 1
    assert result.substitutions[0].member_path == "FB_Pump.Run"


# --------------------------------------------------------------------------
# Refusal taxonomy (decision 0014 Q9) — all seven
# --------------------------------------------------------------------------


def test_degraded_container_is_refused() -> None:
    with pytest.raises(DegradedContainerError) as excinfo:
        rewrap_file(TRUNCATED, {("truncated", BlockKind.DECLARATION): b""})
    assert "structured" in str(excinfo.value)


def test_container_without_blocks_is_refused(tmp_path: Path) -> None:
    empty = tmp_path / "NoBlocks.TcPOU"
    empty.write_bytes(
        b'<?xml version="1.0" encoding="utf-8"?>\r\n'
        b'<TcPlcObject Version="1.1.0.1">\r\n'
        b'  <POU Name="FB_Empty" Id="{0a0b0c0d-0000-1111-2222-333344445555}">'
        b"\r\n  </POU>\r\n</TcPlcObject>\r\n"
    )

    with pytest.raises(NoBlocksError):
        rewrap_file(empty, {})


def test_stale_line_map_is_refused() -> None:
    line_map = _line_map(FB_PUMP)

    with pytest.raises(StaleLineMapError):
        rewrap(original=GVL_CONSTANTS.read_bytes(), line_map=line_map, edits={})


def test_unknown_block_is_refused() -> None:
    original = FB_PUMP.read_bytes()

    with pytest.raises(UnknownBlockError) as excinfo:
        rewrap(
            original=original,
            line_map=_line_map(FB_PUMP),
            edits={("fb_pump.nosuch", BlockKind.IMPLEMENTATION): b""},
        )
    assert "fb_pump.nosuch/implementation" in str(excinfo.value)


def test_ambiguous_edit_keys_are_refused() -> None:
    original = FB_PUMP.read_bytes()

    with pytest.raises(AmbiguousEditError):
        rewrap(
            original=original,
            line_map=_line_map(FB_PUMP),
            edits={
                ("FB_Pump.Run", BlockKind.IMPLEMENTATION): b"a\r\n",
                ("fb_pump.run", BlockKind.IMPLEMENTATION): b"b\r\n",
            },
        )


def test_cdata_terminator_in_replacement_is_refused() -> None:
    original = FB_PUMP.read_bytes()
    assert _block(_line_map(FB_PUMP), RUN_IMPL_KEY).cdata_wrapped is True

    with pytest.raises(UnsafeReplacementError) as excinfo:
        rewrap(
            original=original,
            line_map=_line_map(FB_PUMP),
            edits={RUN_IMPL_KEY: b"Run := TRUE; (* ]]> *)\r\n"},
        )
    assert "]]>" in str(excinfo.value)


@pytest.mark.parametrize("payload", [b"a < b;\n", b"a & b;\n"])
def test_markup_in_a_plain_text_block_is_refused(payload: bytes) -> None:
    original = GVL_CONSTANTS.read_bytes()
    assert _block(_line_map(GVL_CONSTANTS), GVL_KEY).cdata_wrapped is False

    with pytest.raises(UnsafeReplacementError):
        rewrap(
            original=original,
            line_map=_line_map(GVL_CONSTANTS),
            edits={GVL_KEY: payload},
        )


def test_nul_byte_in_replacement_is_refused() -> None:
    original = FB_PUMP.read_bytes()

    with pytest.raises(UnsafeReplacementError) as excinfo:
        rewrap(
            original=original,
            line_map=_line_map(FB_PUMP),
            edits={RUN_IMPL_KEY: b"Run := TRUE;\x00\r\n"},
        )
    assert "NUL" in str(excinfo.value)


def test_cdata_terminator_in_a_plain_text_block_is_refused() -> None:
    """``]]>`` cannot appear literally in ANY block: it terminates a
    CDATA-wrapped block's section early, and in a plain-text block XML 1.0
    section 2.4's CDEnd rule forbids the literal sequence in character data.
    This pin blessed the allowance until P15R-C, with a rationale claiming
    XML permits it in a plain block — the false half P15C-06 named; decision
    0124 decision 3 corrected the check and this sentence together."""
    original = GVL_CONSTANTS.read_bytes()
    line_map = _line_map(GVL_CONSTANTS)
    assert _block(line_map, GVL_KEY).cdata_wrapped is False

    with pytest.raises(UnsafeReplacementError) as excinfo:
        rewrap(
            original=original,
            line_map=line_map,
            edits={GVL_KEY: b"VAR_GLOBAL CONSTANT\nEND_VAR\n(* ]]> *)\n"},
        )
    assert "]]>" in str(excinfo.value)


# --------------------------------------------------------------------------
# The text door (decision 0014 Q5, §5.1 Mechanism 3)
# --------------------------------------------------------------------------


def test_encode_block_text_normalizes_to_the_block_line_ending() -> None:
    crlf_block = _block(_line_map(FB_PUMP), RUN_IMPL_KEY)
    lf_block = _block(_line_map(GVL_CONSTANTS), GVL_KEY)

    mixed = "a := 1;\r\nb := 2;\nc := 3;\r"
    assert encode_block_text(mixed, crlf_block) == (
        b"a := 1;\r\nb := 2;\r\nc := 3;\r\n"
    )
    assert encode_block_text(mixed, lf_block) == b"a := 1;\nb := 2;\nc := 3;\n"


def test_encode_block_text_refuses_non_ascii() -> None:
    block = _block(_line_map(FB_PUMP), RUN_IMPL_KEY)

    with pytest.raises(NonAsciiTextError):
        encode_block_text("rWert := 1.0; (* Größe *)\n", block)


def test_encode_block_text_output_round_trips_through_rewrap() -> None:
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, RUN_IMPL_KEY)

    result = rewrap(
        original=original,
        line_map=line_map,
        edits={RUN_IMPL_KEY: encode_block_text("Run := FALSE;\n", block)},
    )
    reparsed = _unwrap_bytes(result.content)

    assert list(reparsed.tracker.warnings) == []
    assert reparsed.line_map is not None
    after = _block(reparsed.line_map, RUN_IMPL_KEY)
    assert (
        result.content[after.container_start_byte : after.container_end_byte]
        == b"Run := FALSE;\r\n"
    )


def test_encode_block_text_restores_the_boundary_terminator() -> None:
    """DEF-47 / 0072 decision 1: a nonempty payload ends with the block's
    terminator, because TwinCAT's own serialiser always emits one and the
    model's code habitually arrives without it. Append-only: text already
    ending with the terminator is covered by the normalization test above.
    """
    crlf_block = _block(_line_map(FB_PUMP), RUN_IMPL_KEY)
    lf_block = _block(_line_map(GVL_CONSTANTS), GVL_KEY)

    assert encode_block_text("Run := FALSE;", crlf_block) == b"Run := FALSE;\r\n"
    assert (
        encode_block_text("VAR_GLOBAL\nEND_VAR", lf_block)
        == b"VAR_GLOBAL\nEND_VAR\n"
    )


def test_filling_the_empty_declaration_lands_the_container_ending() -> None:
    """P15C-02 / decision 0124: FB_Pump's ``Speed.Get`` declaration was empty
    at ingest, so it observed no ending — and until P15R-C it recorded LF, so
    a text-domain fill spliced LF into this CRLF container and the re-unwrap
    just recorded the LF it now observed. The classifier now records the
    container's dominant ending (CRLF), the fill lands CRLF, and the loop
    closes: the re-unwrap observes CRLF. Every line-ending assertion below is
    a byte count over ``rb``-read bytes, never a wrapper's grep."""
    original = FB_PUMP.read_bytes()
    line_map = _line_map(FB_PUMP)
    block = _block(line_map, GET_DECL_KEY)
    assert block.container_start_byte == block.container_end_byte
    assert block.line_ending is LineEnding.CRLF

    filled = encode_block_text("VAR\nrLast : REAL;\nEND_VAR", block)
    assert filled == b"VAR\r\nrLast : REAL;\r\nEND_VAR\r\n"
    assert filled.count(b"\r\n") == 3
    assert filled.count(b"\n") == filled.count(b"\r\n"), "a lone LF slipped in"

    result = rewrap(
        original=original, line_map=line_map, edits={GET_DECL_KEY: filled}
    )
    # The container gained exactly the fill's three CRLF sequences and not a
    # single lone LF or lone CR anywhere.
    for sequence, gained in ((b"\r\n", 3), (b"\r", 3), (b"\n", 3)):
        assert result.content.count(sequence) == (
            original.count(sequence) + gained
        ), f"byte count of {sequence!r} moved by more than the fill"

    reparsed = _unwrap_bytes(result.content)
    assert list(reparsed.tracker.warnings) == []
    assert reparsed.line_map is not None
    after = _block(reparsed.line_map, GET_DECL_KEY)
    assert after.line_ending is LineEnding.CRLF
    assert (
        result.content[after.container_start_byte : after.container_end_byte]
        == filled
    )


def test_encode_block_text_keeps_an_empty_payload_empty() -> None:
    """0072 decision 1's other half: an empty CDATA payload has no bytes to
    terminate — the fixture's own empty declaration block is the ground
    truth that ``<![CDATA[]]>`` carries nothing.
    """
    empty_block = _block(_line_map(FB_PUMP), GET_DECL_KEY)

    assert encode_block_text("", empty_block) == b""


# --------------------------------------------------------------------------
# rewrap_file: reads only, never writes
# --------------------------------------------------------------------------


def test_rewrap_file_does_not_modify_the_container(tmp_path: Path) -> None:
    source = ST_STATUS.read_bytes()
    target = tmp_path / ST_STATUS.name
    target.write_bytes(source)

    result = rewrap_file(
        target, {("st_status", BlockKind.DECLARATION): b"TYPE ST_Status :\r\n"}
    )

    assert target.read_bytes() == source
    assert result.content != source
    assert result.original_hash == content_hash_bytes(source)
