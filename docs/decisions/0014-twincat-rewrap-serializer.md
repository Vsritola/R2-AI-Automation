# 0014 — TwinCAT round-trip rewrap serializer (W4 / O3)

Date: 2026-08-05 · Status: Accepted · Wave: W4-A · Model: Opus (S1)

Governing outline: `MILESTONE_2_MASTER_OUTLINE.md` §2.2, §2.3, §3.1 (O3), §4 (W4),
§5 (criterion 8), §6, §7. Governing handoff: `HANDOFF_TO_ACT.md` Rev 2
(base commit `2bb0e17`). Governing brief: `HANDOFF_TO_OPUS_W4_BRIEF.md` §§1–6,
with the two state corrections recorded in that handoff's §1.

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

## Context

Blueprint §10 routes every apply-path write to a `.TcPOU`/`.TcDUT`/`.TcGVL`
container through one serializer. W3 delivered the read half — `unwrap()` plus
the byte-anchored `LineMap` frozen at W1-C (decision 0010). This wave delivers
the write half: given a container and edited block content, produce the container
bytes that carry the edit and nothing else.

`backend/app/graph/serializer_twincat.py` did **not** exist at W4-A start
(handoff §1; brief §1's "docstring-only stub" claim is false). The module is
created from nothing by this wave.

## §5.1 deliverable — the codec-dependency determination

> Does the W4 serializer design require the codec (and/or `bom_len`) selected by
> `_decode_with_ladder`?

**NO.**

This is not an assertion that the codec "isn't needed"; it is a consequence of
choosing the substitution domain to be **bytes end-to-end**, and the mechanism is
named here as handoff §5.1 requires.

**Mechanism 1 — unchanged bytes are never decoded.** `rewrap()` takes the
container's raw bytes and builds its output by splicing: for blocks in ascending
`container_start_byte` order it emits `original[cursor:block.container_start_byte]`
verbatim, then the replacement bytes, then advances the cursor to
`block.container_end_byte`; the tail `original[cursor:]` is emitted verbatim. No
`bytes.decode` and no `str.encode` occurs anywhere on this path. Every byte
outside a substituted range is therefore the *same object content* the container
held, not a re-encoding of a decode of it — byte-faithfulness outside the edit is
a property of the construction, not of a check performed afterwards. This is
exactly the operation `line_map.py:105–107` describes ("exactly the bytes a
byte-faithful rewrap substitutes. Half-open [start, end)") and exactly what
`LineMap._check_blocks`' disjoint, byte-ordered guarantee makes expressible.

**Mechanism 2 — replacement content enters as `bytes`.** The public entry point
takes `Mapping[tuple[str, BlockKind], bytes]`. The serializer never chooses an
encoding for the caller because the caller hands it bytes. This is the point at
which a codec dependency would otherwise be smuggled in, so it is closed
structurally rather than by convention.

**Mechanism 3 — the one text-domain door is restricted to a codec-invariant
subset.** Callers editing text need *some* way to get bytes, and leaving that
undefined would push the codec problem into the apply layer instead of solving
it. `encode_block_text(text, block)` is therefore provided, and it accepts
**ASCII only**, raising `NonAsciiTextError` otherwise. ASCII is byte-identical
under every rung of `_decode_with_ladder`'s ladder — `utf-8` (and `utf-8-sig`
after its BOM, which is prefix-only and does not perturb later bytes), `cp1252`,
and lossy `utf-8` all map U+0000–U+007F to the same single bytes — so for ASCII
replacement content the container's codec is *provably irrelevant* rather than
assumed irrelevant. Non-ASCII content is refused rather than guessed, and the
refusal names the bytes API as the caller's explicit-encoding escape hatch. The
serializer does **not** re-derive the ladder's codec (handoff §5.1 forbids it)
and does not import `_decode_with_ladder`.

**Consequence:** no amendment to any contract frozen at W1-C/W3-C is required.
`twincat_unwrap.py`, `line_map.py`, `base.py`, `degradation.py` and both
packages' `__init__.py` are untouched by this wave. W4-B proceeds.

Verified against the live fixtures at W4-A (probe output reproduced in
`docs/verification/evidence/m2-w4-serializer.txt` §3): for all four existing
containers, splicing every block's own `[start, end)` back into its own position
reproduces the container byte-for-byte — the identity case of the substitution,
which is the necessary condition for the mechanism above to hold at all.

## Design docket answers (handoff §6)

**Q11 Module placement — outline §6 amended.** The module lands at
`backend/app/parsers/serializer_twincat.py`, not `backend/app/graph/`. Reasons:
every symbol it consumes (`LineMap`, `LineMapBlock`, `BlockKind`, `LineEnding`,
`unwrap`, `UnwrapResult`, `content_hash_bytes`, `DegradationStage`) lives in
`backend/app/parsers/`; a `graph/` placement would make the graph package import
the parser package solely to host a file whose subject is container syntax, not
graph structure. Outline §6 is amended under handoff §9.1: the
`serializer_twincat.py` line moves from the `backend/app/graph/` listing to the
`backend/app/parsers/` listing with its `[O]   ← safety-critical, S1 only` tag
preserved verbatim. No other §6 entry is renumbered, reworded or deleted.
**No `__init__.py` export is required** — every module in this repository is
imported by its full dotted path and neither package's `__init__.py` re-exports
anything — so the handoff §9.1 escalation path is not entered. Test module
follows placement: `backend/tests/parsers/test_serializer_twincat.py`.

**Q1 Public API** (answered jointly with Q3 and §5.1):

```python
def rewrap(*, original: bytes, line_map: LineMap,
           edits: Mapping[tuple[str, BlockKind], bytes]) -> RewrapResult
def rewrap_file(path: Path,
                edits: Mapping[tuple[str, BlockKind], bytes]) -> RewrapResult
def encode_block_text(text: str, block: LineMapBlock) -> bytes
def unchanged_segments(original: bytes, line_map: LineMap) -> tuple[bytes, ...]
```

`edits` is keyed by `LineMapBlock.key` — `(member_path.casefold(), block_kind)` —
because a `.TcPOU` holds many blocks per kind and only that pair addresses one.
Keys are case-folded on lookup, matching the frozen `LineMap.block_for`
behaviour (blueprint §6 matches IEC identifiers case-insensitively); the caller
may pass either casing. A key absent from the map raises rather than being
ignored: silently dropping an edit is a lost user change.

The return is a result object, not bare `bytes`, because the exit gate requires
machine-captured proof and the proof needs the substituted ranges, not just the
output. `RewrapResult` carries `content: bytes`, `content_hash: str` (over the
new bytes, same algorithm as the frozen `content_hash_bytes`),
`original_hash: str`, and `substitutions: tuple[BlockSubstitution, ...]` where
each `BlockSubstitution` records `member_path`, `block_kind`, the original
`[container_start_byte, container_end_byte)` and the original/replacement
lengths. `byte_delta` is derived, not stored.

**Q3 Byte domain vs. text domain — bytes.** See §5.1 Mechanism 1/2. The text
domain is reachable only through `encode_block_text`, which is a caller-side
helper that returns bytes and is not part of the substitution path.

**Q2 Who writes — not the serializer.** `rewrap()`/`rewrap_file()` return bytes
and never touch the filesystem for writing; `rewrap_file` only *reads*. The
atomic temp-file-plus-replace, the user confirmation, and the path-traversal
guard belong to the apply layer, which is a distinct §15.1 routing row ("path
guards") from this one ("apply/serialization gate") and is out of M2 scope
entirely. Keeping the serializer pure means the write-safety refusals below are
provable by unit test with no filesystem state, and means a refusal cannot race
a partially written file.

**Q4 CDATA-escape safety — refuse, never rewrite the caller's bytes.** For a
block with `cdata_wrapped=True`, replacement bytes containing `]]>` raise
`UnsafeReplacementError`. Splitting the CDATA section is rejected because it
would insert `]]><![CDATA[` markers, and the frozen byte range covers the block's
text *excluding* its markers — writing markers inside that range is outside the
contract this module is built on. Escaping is rejected because `unwrap`'s
`plain_body`/`cdata_body` capture is literal: it never unescapes, so any escaping
the serializer performed would come back out of a re-`unwrap()` as escape text
and break the lossless-re-parse clause of the exit gate. For a block with
`cdata_wrapped=False` (the `.TcGVL` shape — `GVL_Constants.TcGVL` is exactly
this), replacement bytes containing `<` or `&` likewise raise
`UnsafeReplacementError`: those are the two characters that cannot appear
literally in XML character data, and for the same literal-capture reason the
serializer will not escape them on the caller's behalf. Both cases are required
test cases.

**Q5 Line endings — fidelity never consults `line_ending`.** An *unchanged*
block is reproduced byte-for-byte because its bytes are copied verbatim; the
collapsing heuristic at `twincat_unwrap.py:266–270` therefore cannot damage
fidelity, and this is why the design tolerates it. `line_ending` is used in
exactly one place: `encode_block_text` normalizes `\r\n`, lone `\r` and lone
`\n` in the caller's text to `block.line_ending.sequence`, so text-domain edits
land in the ending the block was observed to use. A genuinely mixed-ending block
records CRLF, so `encode_block_text` would rewrite its LF-only lines to CRLF —
that is a real, documented limitation of the text door, not of the serializer:
a caller that must preserve mixed endings passes bytes. The module docstring
says so explicitly.

**Q6 Zero-length blocks — no special case needed.** A zero-length range
(`container_end_byte == container_start_byte`, legal per `_check_byte_range`;
`FB_Pump.TcPOU` has two, the `Speed.Get`/`Speed.Set` empty CDATA declarations)
splices as `original[s:s] == b""`, so substituting non-empty content into it and
emptying a non-empty block (`edits[key] = b""`) are the same code path as any
other substitution. Both are required test cases precisely because they are
*not* special-cased — the tests prove the general path covers them.

**Q7 Minimal-diff metric — two machine-captured proofs, defined here.**
1. *Byte-range identity.* `unchanged_segments(original, line_map)` returns the
   ordered tuple of byte runs lying outside every block range. The proof is
   `unchanged_segments(original, map_before) == unchanged_segments(result.content,
   map_after)` — every byte the serializer was not authorized to touch is
   identical, asserted as bytes, not as a line count. Stronger than a diff
   because it is insensitive to how a diff tool chooses to align hunks.
2. *Line-level minimality.* `git diff --no-index --numstat` between the original
   fixture and the rewrapped output for a one-line edit must report exactly
   `1  1` (one line added, one removed) — the smallest possible numstat for a
   content change. Captured verbatim in the criterion-8 evidence file.

**Q8 Lossless re-parse — field-by-field, and GUIDs named explicitly.**
Re-`unwrap()` the rewrapped bytes and assert: `tracker.stage` is `structured`
with zero warnings; `line_map` is not `None`; block count equals the original's;
for every block, `member_path`, `block_kind` and `cdata_wrapped` are unchanged;
byte ranges are unchanged for blocks preceding the edit and shifted by exactly
the cumulative `byte_delta` for blocks following it; the extracted text of every
unchanged block is byte-identical. GUID preservation is proven **by name, not by
subsumption alone**: the test extracts every `Id="{...}"` occurrence and its byte
span from both the original and the rewrapped bytes with an explicit regex,
asserts the ordered lists of GUID values are equal, and separately asserts that
every GUID span is disjoint from every block byte range — so the byte-identity
proof of clause 1 provably covers them. Criterion 8 names GUIDs, so the evidence
names them.

**Q9 Refusal taxonomy — one catchable base, seven named refusals.**

| Condition | Raised |
| --- | --- |
| `unwrap` degraded (malformed XML, lossy decode — any `tracker.stage` below `structured`) | `DegradedContainerError` |
| `line_map is None` (`WARN_XML_NO_BLOCKS`) | `NoBlocksError` |
| `line_map.matches_container()` false — stale map | `StaleLineMapError` |
| edit key absent from the map | `UnknownBlockError` |
| two edit keys fold to the same block under case-folding | `AmbiguousEditError` |
| replacement bytes would break well-formedness (`]]>` in CDATA; `<`/`&` in plain) | `UnsafeReplacementError` |
| non-ASCII text through `encode_block_text` | `NonAsciiTextError` |

All seven derive from `SerializerError`, which derives from `Exception` and **not**
from `LineMapError`. Rationale: `LineMapResolutionError` means "these coordinates
cannot be resolved", a read-path condition; a rewrap refusal means "this write
must not happen", and the apply layer must be able to catch every one of them
with a single `except SerializerError` and turn it into a user-visible refusal.
Folding them into the frozen line-map hierarchy would make that impossible to
express. `rewrap()` (the pure form) does not enforce the degradation rules — it
has no tracker — so the stage/`None` refusals live in `rewrap_file()`, which is
the door the apply layer uses; `rewrap()` still enforces the stale-hash, unknown-
key and unsafe-replacement rules, none of which need a tracker.

**Q10 Multi-block ordering — a single forward pass over the original.** Blocks
are processed in ascending `container_start_byte` (the order `LineMap` already
guarantees) with a cursor into the *original* bytes; output is appended. No
offset is ever re-indexed after a substitution, so earlier substitutions cannot
shift later ones. `substitutions` reports original-coordinate ranges for the same
reason: they are the only coordinates that are stable.

**Q12 Test strategy — byte-identity against the fixtures, no new golden.** A
golden would freeze rewrapped container bytes into a JSON file and inherit the
DEF-18 path-independence burden (decision 0013) for no gain: the fixture itself
is the ground truth, and `unchanged_segments` equality against it is a strictly
stronger assertion than equality against a snapshot of a previous run. Tests are
parametrized round-trips over all five containers plus targeted cases for each
refusal, each zero-length case, and each exit-gate clause. Fixtures are supplied
as repository-relative paths under an autouse `monkeypatch.chdir(REPO_ROOT)`,
per decision 0013's forward obligation.

## Fixture addition — `testdata/st/ST_Status.TcDUT`

Blueprint §10 names `.TcPOU`/`.TcDUT`/`.TcGVL` as the container set and no
`.TcDUT` fixture existed (handoff §4). Rather than scope-limit and record a gap,
this wave adds `testdata/st/ST_Status.TcDUT` — a `TYPE ST_Status : STRUCT`
declaration-only container, matching the `ST_Status` type `FB_Pump.TcPOU`'s
`VAR_IN_OUT` already references. `.gitattributes` already sets `-text` on
`*.TcDUT`, so no `.gitattributes` change is needed (handoff §3.3 flags any such
need as a red flag). The fixture is CRLF-ending and CDATA-wrapped, which also
gives the suite a `.TcDUT`-shaped instance of both.

## Not changed

`twincat_unwrap.py`, `line_map.py`, `base.py`, `degradation.py`, `st_parser.py`,
`backend/app/graph/__init__.py`, `backend/app/parsers/__init__.py`,
`.gitattributes`, `HANDOFF_TO_OPUS_W4_BRIEF.md`, `EVIDENCE_TEMPLATE.md`, the six
existing goldens under `backend/tests/parsers/golden/`. Outline §6 is amended for
Q11 only, under the explicit grant in handoff §9.1.

## Forward obligation (binding on the M4 apply lane)

The apply layer that consumes this module owns, and this module deliberately does
not: the atomic write (temp file + replace on the same volume), the
path-traversal guard, the user confirmation, and re-reading the container
immediately before `rewrap_file` so `StaleLineMapError` is a genuine
concurrent-modification signal rather than a stale-cache artifact. A caller that
persists a `LineMap` (W5, `files.line_map_json`) MUST re-validate
`matches_container` before rewrapping; `rewrap()` enforces this, but a caller
that bypasses it by rebuilding a `LineMap` from a different read defeats it.
