# 0072 — DEF-47's fix: `encode_block_text` guarantees TwinCAT's CDATA boundary form

- **Block:** `P9-C` (adopted by `0071` decision 5; this record is the one that
  decision promised). Authored in the same session, at the operator's
  same-session election recorded in `0071`'s header, immediately before `P9-C`
  executes.
- **Model:** Fable 5 authoring a lane-`L1` brief (§11.2 routing minimum: Opus).
  Exceeds the minimum, the safe direction; noted here and in the evidence
  header, not hidden.
- **Supersedes / amends:** nothing frozen moves. `0014`'s text-door design
  (Q5, §5.1 Mechanism 3) is **extended**, not contradicted: the door still
  normalizes line endings, still refuses non-ASCII, and now also owns the
  block's boundary byte. `0058` decision 8's parking of DEF-47 was already
  lifted by `0071` decision 5.
- **Related:** `DEF-47` (`MILESTONE_2_MASTER_OUTLINE.md` §1.3, measured at
  `P6-D`); `run-block` §5 (the apply/serialisation gate is safety-critical —
  the reason this record exists rather than an in-flight edit); `0033`
  (the apply bridge); `0014` (the serializer's contract).

## Context, re-derived at `d27b5b3` before authoring

The defect, reproduced in-memory this session against the committed fixture
(`testdata/st/FB_Pump.TcPOU`, probe output in `P9-C`'s evidence):

1. **Every nonempty block in the fixture ends with its observed line
   terminator** (CRLF here) — the form TwinCAT's own serialiser emits. The
   fixture also holds two **empty** blocks (`fb_pump.speed.get`/`.set`
   declarations, byte range N..N) which end with nothing, because an empty
   CDATA payload has no bytes at all.
2. Replaying `DEF-47`'s field case — the Run implementation's own text minus
   its trailing newline, the delegated CLI's habit — through
   `encode_block_text` + `rewrap` produces a container **2 bytes short**
   (CRLF; the field measurement was 1 byte, an LF file). `produced ==
   original` is `False` on an edit that changed nothing but the boundary.
3. The mechanism: `edit.code` arrives from the model as a string that
   typically does not end with a newline; `encode_block_text`
   (`serializer_twincat.py:353`) normalizes interior line endings but never
   restores the boundary one; nothing downstream (`_check_replacement`,
   `rewrap`, the hunk-count and Id pins) asserts the trailing byte of a
   CDATA payload — which is exactly why no gate ever saw it (`DEF-47`).
4. The diff preview and the written bytes both flow from
   `prepare_container` (`apply.py:300`) — `diff.py` consumes
   `PreparedContainer`, `apply_generated_code` writes `result.content` — so
   a fix at the text door reaches both consumers and they cannot disagree.

## Decision 1 — the rule: TwinCAT's boundary form, content-based, append-only

After line-ending normalization, `encode_block_text` guarantees:

- a **nonempty** payload that does not already end with the block's
  terminator sequence gains **exactly one**;
- an **empty** payload stays empty (`<![CDATA[]]>` keeps its degenerate
  form);
- **nothing is ever stripped** — trailing blank lines inside the model's
  code are content, not structure.

The bytes-domain API (`rewrap` handed raw `bytes`) is untouched: byte
callers keep absolute control, exactly as `0014` designed the two doors.

**Reason.** The bar is TwinCAT's own emitted form — `DEF-47`'s wording:
*"the CDATA payload no longer ends with a newline, where TwinCAT's own
serialiser emits one."* A content-based rule reaches that form for every
edit. The alternative — mirroring the original block's trailing state — was
considered and rejected on a case the fixture itself contains: an edit that
fills a previously **empty** declaration block would inherit the empty
state's missing terminator and produce a nonempty payload in a form TwinCAT
never writes; and it would faithfully preserve anomalies instead of
converging on the canonical form. Append-only means the rule can never
destroy user content, and identity round-trips stay byte-exact for every
TwinCAT-authored container, all of whose nonempty blocks end with their
terminator (measured, point 1 above).

## Decision 2 — the seat: `encode_block_text`, and only it

The rule lands inside `encode_block_text` in
`backend/app/parsers/serializer_twincat.py` — two lines plus docstring —
and **nowhere else**. `prepare_container`, `rewrap`, `_check_replacement`,
`prove_round_trip` and every refusal are unchanged.

**Reason.** The rule is content-based (decision 1), so it needs nothing but
the text and the block's recorded terminator — no original bytes, no
signature change, no persisted-model change (`LineMapBlock` gains no field,
so no store migration). Every text-domain caller present and future
inherits it, and the diff preview shows exactly the bytes the write will
produce (context point 4). The appended terminator passes through
`_check_replacement` inside `rewrap` afterwards, so the safety checks
validate the final payload, not a pre-append draft; appending a terminator
sequence cannot form `]]>` or a NUL, so no refusal case moves.

## Decision 3 — the tests that pin it (the §6.4 requirement, satisfied by name)

In `backend/tests/parsers/test_serializer_twincat.py`:

1. nonempty text without a trailing terminator gains exactly the block's
   sequence — asserted for a CRLF block and an LF block;
2. empty text encodes to empty bytes;
3. text already ending with the terminator is unchanged (the existing
   normalization pin `test_encode_block_text_normalizes_to_the_block_line_ending`
   already covers this and does not change).

In `backend/tests/test_apply_bridge.py`:

4. **the DEF-47 reproduction becomes the regression pin**: applying the Run
   implementation's own text stripped of its trailing newline produces a
   container **byte-identical** to the original — the measured `-2` of the
   probe becomes `0`, asserted as full-file byte equality;
5. the existing hunk-count, Id-preservation and positional-segment tests
   stand unchanged — no assertion is weakened or moved.

Red first: tests 1, 2 and 4 are written and run against the unfixed code;
1 and 4 must fail (2 passes already — empty text was never given a
terminator — and stays as the boundary's other half).

## Decision 4 — what this record deliberately does not claim

Whether TwinCAT itself tolerates the missing byte remains **unestablished**
— no TwinCAT installation was available at `P6-D` and none is available
now. The fix is justified by the product's own byte-faithfulness bar
(`0071` decision 5), not by any claim about the IDE's parser. Nothing here
asserts round-tripping the produced file through the IDE.

## Decision 5 — closure

`P9-C`'s closing commit appends `DEF-47`'s register closure (last `Status:`
**closed**) citing this record and the block's evidence, which carries the
red run, the green run, and the byte-identity proof.
