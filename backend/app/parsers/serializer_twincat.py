"""TwinCAT container round-trip serializer (blueprint §10, §16-V2.3).

Responsibility: substitute new content into one or more `<Declaration>` /
`<Implementation>` blocks of a `.TcPOU`/`.TcDUT`/`.TcGVL` container and return
the resulting container bytes, leaving **every byte outside the substituted
ranges bit-for-bit unchanged** — GUIDs, ObjectIds, attributes, element
structure, indentation, encoding and line endings included.

Blueprint anchor: §10 (apply path), §6 V2.2 (line-offset map).

Wave / deliverable: W4 / O3. Safety-critical: this module is the
"apply/serialization gate" row of blueprint §15.1 — every apply-path write to
a TwinCAT container passes through it, so a defect here is a write-safety
defect, not a formatting nuisance.

Frozen symbols this module must consume, never redefine: ``LineMap``,
``LineMapBlock``, ``BlockKind``, ``LineEnding`` from ``parsers/line_map.py``;
``unwrap``/``UnwrapResult`` from ``parsers/twincat_unwrap.py``;
``content_hash_bytes`` and ``DegradationStage`` from ``parsers/base.py``.

Design, recorded in decision 0014:

* **Bytes end-to-end.** The substitution domain is raw container bytes. The
  output is built by a single forward pass that copies
  ``original[cursor:block.container_start_byte]`` verbatim, appends the
  caller's replacement bytes, and advances the cursor to
  ``block.container_end_byte``. Nothing on this path decodes or re-encodes the
  container, so byte-faithfulness outside the edit is a property of the
  construction rather than of a check performed afterwards. This is why the
  serializer needs **no** knowledge of the codec the unwrap ladder selected
  (decision 0014, "the codec-dependency determination": NO).
* **One forward pass, original coordinates only.** Blocks are visited in the
  ascending, disjoint ``container_start_byte`` order ``LineMap`` already
  guarantees, and no offset is ever re-indexed after a substitution, so an
  earlier substitution cannot shift a later one. Every offset this module
  reports is in *original* coordinates, the only stable ones.
* **Refuse, never repair.** A replacement that would break XML
  well-formedness, a stale line map, an unknown block, or a container whose
  unwrap degraded are all refusals (``SerializerError`` subclasses). The
  serializer never escapes, splits or normalizes the caller's bytes to make a
  write succeed: `unwrap` captures block bodies literally, so any escaping
  performed here would come back out of a re-``unwrap()`` as escape text and
  break the round-trip it was meant to protect.
* **This module never writes.** It returns bytes. The atomic
  temp-file-plus-replace, the path-traversal guard and the user confirmation
  belong to the apply layer (a separate §15.1 row), which keeps every refusal
  here provable without filesystem state and makes a refusal unable to race a
  partially written file.

Text-domain callers use :func:`encode_block_text`, which is deliberately
restricted to ASCII — ASCII is byte-identical under every rung of the unwrap
ladder, which is what keeps the codec irrelevant. It normalizes line endings
to the block's recorded ``line_ending``; because ``twincat_unwrap`` collapses a
mixed-ending block to CRLF, a caller that must preserve genuinely mixed
endings has to pass bytes instead. Unchanged blocks are never affected by
either behaviour: their bytes are copied verbatim.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from backend.app.parsers.base import DegradationStage, content_hash_bytes
from backend.app.parsers.line_map import BlockKind, LineMap, LineMapBlock
from backend.app.parsers.twincat_unwrap import unwrap

# Byte sequences that cannot appear in a block's replacement content without
# changing the container's element structure — the whole point of this module
# being that the caller's edit stays inside its own block.
_CDATA_TERMINATOR = b"]]>"
_XML_MARKUP_START = b"<"
_XML_ENTITY_START = b"&"
_NUL = b"\x00"

# The edit key type: `LineMapBlock.key`, i.e. (case-folded member path, kind).
EditKey = tuple[str, BlockKind]


class SerializerError(Exception):
    """Base class for every rewrap refusal.

    Deliberately **not** derived from ``LineMapError``: a line-map error means
    "these coordinates cannot be resolved" (a read-path condition), whereas
    every subclass here means "this write must not happen". The apply layer
    catches this one class and turns it into a user-visible refusal.
    """


class DegradedContainerError(SerializerError):
    """The container's unwrap degraded below a structured parse.

    A malformed container or a lossy decode means the extracted text no longer
    describes the bytes on disk faithfully; rewrapping it would write content
    derived from a guess.
    """


class NoBlocksError(SerializerError):
    """The container yielded no Declaration/Implementation blocks at all."""


class StaleLineMapError(SerializerError):
    """The line map does not describe the bytes it is being applied to.

    ``LineMap.container_hash`` exists precisely so this is detectable rather
    than silently trusted; substituting against a stale map would write the
    caller's content over whatever now occupies those offsets.
    """


class UnknownBlockError(SerializerError):
    """An edit names a block the line map does not contain.

    Never ignored: silently dropping an edit is a lost user change.
    """


class AmbiguousEditError(SerializerError):
    """Two edit keys collapse to the same block once case-folded.

    Member paths are matched case-insensitively (blueprint §6), so
    ``("FB_Pump", DECLARATION)`` and ``("fb_pump", DECLARATION)`` address one
    block. Two different replacements for it have no defined winner.
    """


class UnsafeReplacementError(SerializerError):
    """Replacement bytes would break the container's well-formedness.

    ``]]>`` inside a CDATA-wrapped block would terminate the section early;
    ``<`` or ``&`` inside a plain-text block would open markup or an entity
    reference; a NUL byte is not legal XML character data at all.
    """


class NonAsciiTextError(SerializerError):
    """Text handed to :func:`encode_block_text` is not pure ASCII.

    Refused rather than guessed: the container's decode codec is not carried
    by ``UnwrapResult``, so encoding non-ASCII text here would be a guess.
    Callers with non-ASCII content encode it themselves and pass bytes.
    """


@dataclass(frozen=True)
class BlockSubstitution:
    """One block replacement, in original container coordinates."""

    member_path: str
    block_kind: BlockKind
    container_start_byte: int
    container_end_byte: int
    replacement_length: int

    @property
    def original_length(self) -> int:
        """Bytes the block occupied in the original container."""
        return self.container_end_byte - self.container_start_byte

    @property
    def byte_delta(self) -> int:
        """Signed change in container length caused by this substitution."""
        return self.replacement_length - self.original_length


@dataclass(frozen=True)
class RewrapResult:
    """Everything one rewrap yields.

    ``substitutions`` is what makes the exit gate provable: it names exactly
    which byte ranges the serializer claimed authority over, so a test can
    assert that every byte outside them is unchanged.
    """

    content: bytes
    content_hash: str
    original_hash: str
    substitutions: tuple[BlockSubstitution, ...]

    @property
    def byte_delta(self) -> int:
        """Total signed length change across every substitution."""
        return sum(sub.byte_delta for sub in self.substitutions)

    @property
    def changed(self) -> bool:
        """Whether any block was actually substituted."""
        return bool(self.substitutions)


def _check_replacement(block: LineMapBlock, replacement: bytes) -> None:
    """Refuse replacement bytes that would not survive a re-parse."""
    if _NUL in replacement:
        raise UnsafeReplacementError(
            f"replacement for {block.member_path}/{block.block_kind.value} "
            "contains a NUL byte, which is not legal XML character data"
        )
    if block.cdata_wrapped:
        if _CDATA_TERMINATOR in replacement:
            raise UnsafeReplacementError(
                f"replacement for {block.member_path}/"
                f"{block.block_kind.value} contains ']]>', which would "
                "terminate the block's CDATA section early; the serializer "
                "does not split or escape CDATA on the caller's behalf"
            )
        return
    # ']]>' joins the refused set per decision 0124 decision 3 (P15C-06):
    # XML 1.0 section 2.4's CDEnd rule forbids the literal sequence in
    # character data, so it breaks a plain-text block's well-formedness too.
    for marker in (_XML_MARKUP_START, _XML_ENTITY_START, _CDATA_TERMINATOR):
        if marker in replacement:
            raise UnsafeReplacementError(
                f"replacement for {block.member_path}/"
                f"{block.block_kind.value} contains "
                f"{marker.decode('ascii')!r}, which cannot appear literally "
                "in a plain-text (non-CDATA) block; the serializer does not "
                "escape on the caller's behalf"
            )


def _fold_edits(edits: Mapping[EditKey, bytes]) -> dict[EditKey, bytes]:
    """Case-fold every edit key, refusing collisions."""
    folded: dict[EditKey, bytes] = {}
    for (member_path, block_kind), replacement in edits.items():
        key: EditKey = (member_path.casefold(), block_kind)
        if key in folded:
            raise AmbiguousEditError(
                f"two edits address {member_path}/{block_kind.value} after "
                "case-folding; member paths are matched case-insensitively"
            )
        folded[key] = replacement
    return folded


def rewrap(
    *,
    original: bytes,
    line_map: LineMap,
    edits: Mapping[EditKey, bytes],
) -> RewrapResult:
    """Substitute ``edits`` into ``original`` and return the new bytes.

    ``edits`` is keyed by ``LineMapBlock.key`` — ``(member_path, block_kind)``,
    with the member path matched case-insensitively, so the caller may pass
    either casing. An empty mapping is legal and reproduces ``original``
    exactly; that identity case is the base of the byte-faithfulness proof.

    Args:
        original: the container's raw bytes, exactly as read from disk.
        line_map: the map produced by ``unwrap`` for *these* bytes.
        edits: replacement bytes per block. Content is written verbatim; no
            escaping, encoding or line-ending normalization is applied.

    Returns:
        A ``RewrapResult`` carrying the new bytes and the substituted ranges
        in original coordinates.

    Raises:
        StaleLineMapError: ``line_map`` does not describe ``original``.
        UnknownBlockError: an edit names a block the map does not contain.
        AmbiguousEditError: two edit keys collapse to one block.
        UnsafeReplacementError: replacement bytes would break the container.
    """
    original_hash = content_hash_bytes(original)
    if not line_map.matches_container(original_hash):
        raise StaleLineMapError(
            f"line map for {line_map.container_file} describes container "
            f"{line_map.container_hash}, not {original_hash}; refusing to "
            "substitute against a stale map"
        )

    pending = _fold_edits(edits)

    parts: list[bytes] = []
    substitutions: list[BlockSubstitution] = []
    cursor = 0
    for block in line_map.blocks:
        if block.key not in pending:
            continue
        replacement = pending.pop(block.key)
        _check_replacement(block, replacement)
        # Everything from the previous substitution up to this block's text —
        # markers, attributes, GUIDs, indentation — is copied verbatim.
        parts.append(original[cursor : block.container_start_byte])
        parts.append(replacement)
        cursor = block.container_end_byte
        substitutions.append(
            BlockSubstitution(
                member_path=block.member_path,
                block_kind=block.block_kind,
                container_start_byte=block.container_start_byte,
                container_end_byte=block.container_end_byte,
                replacement_length=len(replacement),
            )
        )
    parts.append(original[cursor:])

    if pending:
        unknown = ", ".join(
            f"{member_path}/{block_kind.value}"
            for member_path, block_kind in sorted(
                pending, key=lambda key: (key[0], key[1].value)
            )
        )
        raise UnknownBlockError(
            f"no such block(s) in the line map for {line_map.container_file}: "
            f"{unknown}"
        )

    content = b"".join(parts)
    return RewrapResult(
        content=content,
        content_hash=content_hash_bytes(content),
        original_hash=original_hash,
        substitutions=tuple(substitutions),
    )


def rewrap_file(path: Path, edits: Mapping[EditKey, bytes]) -> RewrapResult:
    """Unwrap ``path``, substitute ``edits``, and return the new bytes.

    This is the door the apply layer uses. It **reads** ``path`` and never
    writes it: the atomic write is the apply layer's responsibility, and
    keeping it there means a refusal below can never leave a half-written
    container behind.

    Raises:
        DegradedContainerError: the unwrap fell below a structured parse
            (malformed XML or a lossy decode).
        NoBlocksError: the container has no Declaration/Implementation blocks.
        SerializerError: any refusal raised by :func:`rewrap`.
        OSError: propagated from reading ``path``.
    """
    original = path.read_bytes()
    result = unwrap(path)

    if result.tracker.stage is not DegradationStage.STRUCTURED:
        codes = ", ".join(warning.code for warning in result.tracker.warnings)
        raise DegradedContainerError(
            f"'{path.as_posix()}' unwrapped at stage "
            f"'{result.tracker.stage.value}', not 'structured' "
            f"({codes or 'no warnings recorded'}); refusing to rewrap a "
            "container whose extracted text is not byte-faithful"
        )
    if result.line_map is None:
        raise NoBlocksError(
            f"'{path.as_posix()}' contains no <Declaration>/<Implementation> "
            "blocks; there is nothing to substitute"
        )

    return rewrap(original=original, line_map=result.line_map, edits=edits)


def encode_block_text(text: str, block: LineMapBlock) -> bytes:
    """Encode edited ST ``text`` for substitution into ``block``.

    Line endings in ``text`` (CRLF, lone CR, lone LF) are normalized to
    ``block.line_ending.sequence``, so a text-domain edit lands in the ending
    the block was observed to use.

    ASCII-only, by design: the codec the container decoded with is not carried
    by ``UnwrapResult``, and ASCII is byte-identical under every rung of the
    unwrap ladder, so restricting this door is what keeps the codec
    irrelevant to the rewrap (decision 0014). Non-ASCII content is refused
    rather than guessed — encode it yourself and use the bytes API.

    A **nonempty** payload is guaranteed to end with the block's terminator:
    TwinCAT's serializer always emits one there, while generated code
    habitually arrives without it, which made every apply one byte short of
    a faithful round-trip (DEF-47). Append-only — nothing is ever stripped,
    and an empty payload stays empty — per decision 0072. Byte-domain
    callers of :func:`rewrap` are exempt and keep absolute control.

    Raises:
        NonAsciiTextError: ``text`` contains a non-ASCII character.
    """
    if not text.isascii():
        raise NonAsciiTextError(
            f"text for {block.member_path}/{block.block_kind.value} contains "
            "non-ASCII characters; encode it explicitly and pass bytes, since "
            "the container's decode codec is not recoverable here"
        )
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    sequence = block.line_ending.sequence
    rewrapped = normalized.replace("\n", sequence)
    if rewrapped and not rewrapped.endswith(sequence):
        rewrapped += sequence
    return rewrapped.encode("ascii")


def unchanged_segments(original: bytes, line_map: LineMap) -> tuple[bytes, ...]:
    """Every byte run of ``original`` lying outside all block ranges.

    The minimal-diff and byte-faithfulness proofs (decision 0014, Q7) compare
    this tuple before and after a rewrap: equality means every byte the
    serializer was not authorized to touch is identical, asserted as bytes
    rather than as a line count. Always returns ``len(blocks) + 1`` segments,
    including empty leading/trailing ones, so the comparison is positional.
    """
    segments: list[bytes] = []
    cursor = 0
    for block in line_map.blocks:
        segments.append(original[cursor : block.container_start_byte])
        cursor = block.container_end_byte
    segments.append(original[cursor:])
    return tuple(segments)


__all__ = [
    "AmbiguousEditError",
    "BlockSubstitution",
    "DegradedContainerError",
    "EditKey",
    "NoBlocksError",
    "NonAsciiTextError",
    "RewrapResult",
    "SerializerError",
    "StaleLineMapError",
    "UnknownBlockError",
    "UnsafeReplacementError",
    "encode_block_text",
    "rewrap",
    "rewrap_file",
    "unchanged_segments",
]
