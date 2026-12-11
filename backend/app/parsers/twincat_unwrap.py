"""TwinCAT container unwrapping.

Responsibility: unwrap the <Declaration>/<Implementation> sections from
.TcPOU/.TcDUT/.TcGVL XML containers, and populate the byte-anchored
line-offset map that translates a line number inside the extracted body
back to its original line number inside the container file.

Blueprint anchor: §6 V2.2.

Wave / deliverable: W3 / S2-3.

Frozen symbols this module must consume, never redefine: ``LineMap``,
``LineMapBlock``, ``BlockKind``, ``LineEnding`` from ``parsers/line_map.py``.

Design, recorded in decision 0012:

* The container is read as **bytes**; ``content_hash`` is
  ``content_hash_bytes`` over those raw bytes. Text is produced by an
  encoding ladder (``utf-8-sig`` -> ``cp1252`` -> lossy ``utf-8``); only the
  last rung is a degradation (``WARN_ENCODING_REPLACED`` + fall-back to
  ``regex_chunk``, since a lossy decode cannot be called a structured
  parse).
* Well-formedness is checked once, with :mod:`xml.etree.ElementTree`, purely
  to decide whether to emit ``WARN_XML_MALFORMED``. Extraction never uses
  ``ElementTree`` output directly -- it exposes no byte offsets -- and
  instead runs a byte-anchored scan over the decoded text unconditionally,
  so a merely-truncated file still yields whatever complete blocks it does
  contain.
* Byte offsets for each block's text are computed by re-encoding the
  decoded-text prefix up to each boundary with the same codec the decode
  ladder used, never estimated from character counts.
* The implementation element TwinCAT itself writes -- ``<Implementation>``,
  whitespace, ``<ST><![CDATA[...]]></ST>``, whitespace,
  ``</Implementation>`` -- is a CDATA-wrapped block whose text is the CDATA
  content; the ``<ST>`` wrapper and its whitespace are bytes outside the
  block, unchanged under a rewrap (record 0170 decision 1). Declarations
  are direct CDATA in every export and stay on the first alternative.
* Blocks are concatenated into one extracted-text blob per file, in
  ascending container-byte order, with each block's ``extracted_start_line``
  picking up exactly where the previous block's extracted lines left off --
  matching the coordinate space ``LineMap.resolve`` assumes.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from backend.app.parsers.base import content_hash_bytes
from backend.app.parsers.degradation import WARN_ENCODING_REPLACED, LadderTracker
from backend.app.parsers.line_map import BlockKind, LineEnding, LineMap, LineMapBlock

# New codes this module owns (recorded in decision 0012, per base.py's rule
# that every added WARN_* code is recorded in the owning wave's decision
# entry). Both match WARN_CODE_PATTERN.
WARN_XML_MALFORMED = "WARN_XML_MALFORMED"
WARN_XML_NO_BLOCKS = "WARN_XML_NO_BLOCKS"

# Matches, in document order, every tag this module needs to track:
#   * a container's own opening tag (POU/DUT/GVL), capturing its Name
#   * a member's opening tag (Method/Action/Property), capturing its Name
#   * a property accessor's opening tag (Get/Set) -- the tag name itself
#     (always "Get" or "Set") is the path component, per the plan's mandate
#     that the .Get/.Set suffix come from the accessor, not a Name value
#   * any of the above closing tags, to pop the owner stack
#   * a CDATA-wrapped Declaration/Implementation block, capturing its body
#   * an Implementation block whose CDATA section sits inside TwinCAT's own
#     <ST> element -- the form every real export carries (record 0170
#     decision 1) -- capturing the CDATA content and nothing of the wrapper
#   * a plain-text Declaration/Implementation block (the .TcGVL shape),
#     capturing its body
# The CDATA alternative is listed first so it is preferred whenever CDATA
# markers are actually present; the <ST> alternative is next, admitting only
# whitespace between the element tags; the plain alternative matches only
# bodies neither of them admitted, because at the same
# "<Declaration>"/"<Implementation>" position a CDATA alternative would
# already have consumed them otherwise.
_TAG_RE = re.compile(
    r"<(?P<open_container>POU|DUT|GVL)\b[^>]*\bName=\"(?P<container_name>[^\"]*)\"[^>]*>"
    r"|<(?P<open_member>Method|Action|Property)\b[^>]*\bName=\"(?P<member_name>[^\"]*)\"[^>]*>"
    r"|<(?P<open_accessor>Get|Set)\b[^>]*>"
    r"|</(?P<close_tag>POU|DUT|GVL|Method|Action|Property|Get|Set)>"
    r"|<(?P<block_cdata_tag>Declaration|Implementation)>"
    r"<!\[CDATA\[(?P<cdata_body>.*?)\]\]></(?P=block_cdata_tag)>"
    r"|<Implementation>\s*<ST><!\[CDATA\[(?P<st_body>.*?)\]\]></ST>\s*</Implementation>"
    r"|<(?P<block_plain_tag>Declaration|Implementation)>"
    r"(?P<plain_body>.*?)</(?P=block_plain_tag)>",
    re.DOTALL,
)


@dataclass(frozen=True)
class UnwrapResult:
    """Everything one TwinCAT container unwrap yields.

    A small frozen result type in preference to a bare tuple: every field is
    named at each call site, and ``tracker`` (rather than just its final
    ``.stage``) is carried through so a caller composing this unwrap with
    further degradation (e.g. the ST tokenizer falling back on one member)
    keeps accumulating onto the same history instead of losing it.
    """

    extracted_text: str
    line_map: LineMap | None
    content_hash: str
    tracker: LadderTracker


@dataclass(frozen=True)
class _RawBlock:
    """One matched Declaration/Implementation block, in character offsets."""

    member_path: str
    block_kind: BlockKind
    content: str
    cdata_wrapped: bool
    char_start: int
    char_end: int


def _decode_with_ladder(
    raw: bytes, file: str, tracker: LadderTracker
) -> tuple[str, Callable[[int], int]]:
    """Decode ``raw`` and return (text, char-index -> byte-index function).

    Tries ``utf-8-sig``, then ``cp1252``, then a lossy ``utf-8`` decode. Only
    the last rung degrades the tracker: a lossy decode cannot be called a
    structured parse, so it is recorded with the dedicated
    ``WARN_ENCODING_REPLACED`` code (naming the real cause) *and* a
    regex-chunk fall-back (the ladder's own required transition code), per
    decision 0012.
    """
    try:
        text = raw.decode("utf-8-sig")
        bom_len = 3 if raw[:3] == b"\xef\xbb\xbf" else 0
        encoding = "utf-8"
        errors = "strict"
    except UnicodeDecodeError:
        try:
            text = raw.decode("cp1252")
            bom_len = 0
            encoding = "cp1252"
            errors = "strict"
        except UnicodeDecodeError:
            text = raw.decode("utf-8", errors="replace")
            bom_len = 0
            encoding = "utf-8"
            errors = "replace"
            tracker.note(
                WARN_ENCODING_REPLACED,
                f"'{file}' could not be decoded as utf-8-sig or cp1252; "
                "undecodable bytes were replaced",
                file,
            )
            tracker.fall_back_to_regex(
                file, "lossy byte decode; structural parse abandoned"
            )

    def _byte_offset(char_idx: int) -> int:
        return bom_len + len(text[:char_idx].encode(encoding, errors=errors))

    return text, _byte_offset


def _dominant_line_ending(raw_blocks: list[_RawBlock]) -> LineEnding:
    """The container-level default for blocks that observed no ending.

    Votes are per block, in the same terms as the per-block classification:
    a block containing CRLF votes CRLF, a block containing any other line
    break votes LF, an ending-less block abstains. LF wins only a strict
    majority; a tie or an evidence-free container defaults to CRLF, the form
    TwinCAT's own serializer emits (decision 0124 decision 1).
    """
    crlf_votes = 0
    lf_votes = 0
    for raw_block in raw_blocks:
        if "\r\n" in raw_block.content:
            crlf_votes += 1
        elif "\n" in raw_block.content or "\r" in raw_block.content:
            lf_votes += 1
    return LineEnding.LF if lf_votes > crlf_votes else LineEnding.CRLF


def _block_line_ending(content: str, default: LineEnding) -> LineEnding:
    """Classify one block's ending; an ending-less block takes ``default``.

    The first two arms are the classification as it always was; the third is
    decision 0124's fix for P15C-02 — an empty (or single-line) block used to
    record LF unconditionally, so a text-domain fill spliced LF into a CRLF
    container and the round-trip proof could not object.
    """
    if "\r\n" in content:
        return LineEnding.CRLF
    if "\n" in content or "\r" in content:
        return LineEnding.LF
    return default


def _scan_blocks(text: str) -> list[_RawBlock]:
    """Byte(char)-anchored scan for every Declaration/Implementation block.

    Tracks an owner-path stack across container/member/accessor open and
    close tags so each block's ``member_path`` reflects its true owner
    (``FB_Pump``, ``FB_Pump.Run``, ``FB_Pump.Speed.Get`` ...), without ever
    relying on :mod:`xml.etree.ElementTree` (which exposes no byte offsets).
    """
    stack: list[str] = []
    blocks: list[_RawBlock] = []
    for match in _TAG_RE.finditer(text):
        if match.group("open_container") is not None:
            stack.append(match.group("container_name"))
        elif match.group("open_member") is not None:
            stack.append(match.group("member_name"))
        elif match.group("open_accessor") is not None:
            stack.append(match.group("open_accessor"))
        elif match.group("close_tag") is not None:
            if stack:
                stack.pop()
        elif match.group("block_cdata_tag") is not None:
            tag = match.group("block_cdata_tag")
            blocks.append(
                _RawBlock(
                    member_path=".".join(stack) if stack else tag,
                    block_kind=(
                        BlockKind.DECLARATION
                        if tag == "Declaration"
                        else BlockKind.IMPLEMENTATION
                    ),
                    content=match.group("cdata_body"),
                    cdata_wrapped=True,
                    char_start=match.start("cdata_body"),
                    char_end=match.end("cdata_body"),
                )
            )
        elif match.group("st_body") is not None:
            # TwinCAT's own form (record 0170 decision 1): the block is the
            # CDATA section's content; the element around it, its
            # whitespace and the markers are bytes outside the block, which
            # is what keeps them unchanged under a rewrap and lands the text
            # door inside the section.
            blocks.append(
                _RawBlock(
                    member_path=".".join(stack) if stack else "Implementation",
                    block_kind=BlockKind.IMPLEMENTATION,
                    content=match.group("st_body"),
                    cdata_wrapped=True,
                    char_start=match.start("st_body"),
                    char_end=match.end("st_body"),
                )
            )
        elif match.group("block_plain_tag") is not None:
            tag = match.group("block_plain_tag")
            blocks.append(
                _RawBlock(
                    member_path=".".join(stack) if stack else tag,
                    block_kind=(
                        BlockKind.DECLARATION
                        if tag == "Declaration"
                        else BlockKind.IMPLEMENTATION
                    ),
                    content=match.group("plain_body"),
                    cdata_wrapped=False,
                    char_start=match.start("plain_body"),
                    char_end=match.end("plain_body"),
                )
            )
    return blocks


def unwrap(path: Path) -> UnwrapResult:
    """Unwrap one TwinCAT XML container (``.TcPOU``/``.TcDUT``/``.TcGVL``).

    Reads ``path`` as bytes and never raises on malformed XML content: any
    well-formedness failure degrades the returned ``UnwrapResult`` via its
    ``tracker`` rather than propagating. ``OSError`` from an unreadable path
    is **not** caught here and propagates to the caller.
    """
    raw = path.read_bytes()
    file = path.as_posix()
    tracker = LadderTracker()
    content_hash = content_hash_bytes(raw)

    text, byte_offset = _decode_with_ladder(raw, file, tracker)

    try:
        ET.fromstring(raw)
    except ET.ParseError as exc:
        # `0075` decision 6, message only -- the check, the warning code and
        # the fallback below are all unchanged, and by the XML spec such a
        # file really is ill-formed. What changed is that the old wording,
        # "XML is not well-formed", named the wrong cause for the case that
        # actually turns up: a legacy ANSI export whose declaration says
        # utf-8 while its bytes are cp1252 fails here, and the same bytes
        # declaring windows-1252 parse cleanly (measured both ways at
        # `P8-D`). Telling an engineer their file is broken sends them to
        # repair markup that is fine. Both causes are named because this
        # check cannot tell them apart, and saying which it cannot tell is
        # more use than confidently naming one.
        tracker.note(
            WARN_XML_MALFORMED,
            (
                f"container XML did not parse: {exc}. Either the markup is "
                "genuinely malformed, or -- more often -- the encoding named "
                'in the XML declaration disagrees with the file\'s actual '
                "bytes, which a legacy ANSI export does routinely. The text "
                "was decoded independently and is indexed either way; no "
                "content was lost."
            ),
            file,
        )
        tracker.fall_back_to_regex(
            file, "container XML failed the well-formedness check"
        )

    raw_blocks = _scan_blocks(text)

    if not raw_blocks:
        tracker.note(
            WARN_XML_NO_BLOCKS,
            "no <Declaration>/<Implementation> blocks found in container",
            file,
        )
        return UnwrapResult(
            extracted_text="",
            line_map=None,
            content_hash=content_hash,
            tracker=tracker,
        )

    line_map_blocks: list[LineMapBlock] = []
    extracted_parts: list[str] = []
    cumulative_lines = 0
    default_ending = _dominant_line_ending(raw_blocks)
    for raw_block in raw_blocks:
        line_count = len(raw_block.content.splitlines()) if raw_block.content else 0
        line_start_idx = text.rfind("\n", 0, raw_block.char_start) + 1
        line_map_blocks.append(
            LineMapBlock(
                member_path=raw_block.member_path,
                block_kind=raw_block.block_kind,
                extracted_start_line=cumulative_lines + 1,
                extracted_line_count=line_count,
                container_start_line=text.count("\n", 0, raw_block.char_start) + 1,
                container_first_line_col_offset=raw_block.char_start - line_start_idx,
                container_start_byte=byte_offset(raw_block.char_start),
                container_end_byte=byte_offset(raw_block.char_end),
                line_ending=_block_line_ending(
                    raw_block.content, default_ending
                ),
                cdata_wrapped=raw_block.cdata_wrapped,
            )
        )
        if (
            extracted_parts
            and extracted_parts[-1]
            and not extracted_parts[-1].endswith(("\n", "\r"))
        ):
            extracted_parts.append("\n")
        extracted_parts.append(raw_block.content)
        cumulative_lines += line_count

    line_map_blocks.sort(key=lambda block: block.container_start_byte)

    line_map = LineMap(
        container_file=file,
        container_hash=content_hash,
        blocks=line_map_blocks,
    )

    return UnwrapResult(
        extracted_text="".join(extracted_parts),
        line_map=line_map,
        content_hash=content_hash,
        tracker=tracker,
    )


__all__ = [
    "WARN_XML_MALFORMED",
    "WARN_XML_NO_BLOCKS",
    "UnwrapResult",
    "unwrap",
]
