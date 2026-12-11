# 0124 — P15R-C's serialization gate: an ending-less block takes the container's dominant ending

- **Date:** 2026-08-29
- **Status:** accepted
- **Block:** `P15R-C`, discharging `P15C-02` and `P15C-06` per `0122` decision 1's
  disposition table. Written **before** the implementation, as the brief's method
  orders: the surface is the apply/serialization gate, so `0020` decision 6
  requires this record however small the diff looks — in-flight latitude does
  not apply.
- **Model:** Fable 5, above the frontier floor `0080` decision 5 sets for
  safety-critical surfaces; the brief routes to Opus 5 and the operator launched
  the session on Fable 5, so no routing rule is weakened.
- **Base commit at authoring:** `c0b26a7` (HEAD; F1–F3 rederived clean this
  session, exit 0 each).
- **Amends / corrects:** nothing frozen. Decision 4 extends the `P15R-C` brief's
  `write_set` with the operator's approval, given at this session's gate.
- **Related:** `0122` D1, `0121` D6, `0020` D6, `0014` Q5/Q6, `0072` D1,
  `0012` (decode ladder); findings `P15C-02`, `P15C-06`, and the carried-in
  `P15A-05` composition note.

## The defect being closed (P15C-02, S1)

`twincat_unwrap.py` classifies a block's `line_ending` as `CRLF` only when the
block's **own content** contains `\r\n`, so a block that was empty — or a
single line with no newline — at ingest records `LF` whatever the container
uses. `encode_block_text` then normalizes a text-domain fill to that recorded
ending, so filling the committed FB_Pump `Speed.Get` declaration through the
product's text door splices LF-terminated text into a CRLF TwinCAT container.
The round-trip proof cannot object: the spliced XML is well-formed, and the
re-unwrap simply records the LF it now observes. The corpus census run this
session found 123 ending-less property-accessor declarations across the
PlantLine, XPlanar, XTS and PackML trees, all recorded `lf` unconditionally:
the six sitting in CRLF-dominant containers (FB_Pump's `Speed.Get`/`Speed.Set`
and PlantLine's `FB_Pid.Gain`/`FB_Motor.Speed` accessors) were recorded
wrongly, and the 117 in LF-stored containers were only accidentally right —
the old rule never looked at the container either way.

## Decision 1 — the default rule

A block's `line_ending` is classified in three steps, the first two identical
to today's behaviour:

1. Content contains `\r\n` → `CRLF` (unchanged).
2. Otherwise content contains `\n` or `\r` → `LF` (unchanged — including the
   lone-`\r` corner, which stays `LF` exactly as today; this record neither
   blesses nor changes it, and `LineEnding` gains no `CR` member).
3. Otherwise the block observed no ending, and it takes the **container
   default**: a per-block vote over the container's blocks, in the same terms
   as the per-block classification — a block containing `\r\n` votes CRLF, a
   block containing any other line break votes LF, an ending-less block
   abstains. **LF wins only a strict majority of votes; a tie or an
   evidence-free container defaults to CRLF**, the form TwinCAT's own
   serializer emits. Votes are per block rather than per occurrence so the
   default has exactly the granularity of the existing classification (a
   mixed block is CRLF today, and it is one CRLF vote here).

Why CRLF on silence: the door's promise — "a text-domain edit lands in the
ending the block was observed to use" — extends to blocks that observed none
by asking what the container observed. When the whole container is silent
too, guessing LF is wrong for every TwinCAT-authored container; CRLF is wrong
only for a hand-built LF container consisting entirely of ending-less blocks,
which the corpus census found zero of.

## Decision 2 — the change lands at classify time, not in the serializer

The classifier in `twincat_unwrap.py` records the defaulted ending in the
`LineMapBlock`; `encode_block_text` is not touched. The serializer's promise
stays exactly as written, and the loop `P15C-02` described closes: after a
CRLF fill, the re-unwrap observes CRLF and records CRLF.

Consequence stated rather than left to be rediscovered: a **line map persisted
before this change** still carries `lf` for its ending-less blocks, and an
apply against such a map still splices LF until the project is re-ingested.
No migration is performed — rewriting stored maps is the graph store's write
surface, which this block's brief forbids and lane L1 owns. Re-ingest
re-derives every map through the fixed classifier; that is the discharge path.

## Decision 3 — the `]]>` refusal covers plain-text blocks (P15C-06)

`_check_replacement`'s plain-block branch refuses `]]>` alongside `<` and `&`.
XML 1.0 §2.4's CDEnd compatibility rule forbids the literal sequence `]]>` in
character data, so the old allowance — and the pin whose rationale said
"``]]>`` only breaks a CDATA-wrapped block" — stated the false half. The pin
`test_cdata_terminator_is_allowed_in_a_plain_text_block` is **edited in
place** into the refusal test, its docstring corrected in the same commit,
per the finding's "together" disposition. Unreachable through the product
(`CodeEdit`'s validator pre-empts `]]>` wholesale) — the gain is a refusal
that matches the module contract's own sentence, not a closed write path.

## Decision 4 — the brief's `write_set` is extended by two pin files

The chartered change falsifies four pinned values that live outside the
brief's `write_set`, and no implementation avoids them:

- `backend/tests/parsers/test_twincat_unwrap.py:94,96` — the FB_Pump
  ground-truth table pins `Speed.Get`/`Speed.Set` declarations as
  `LineEnding.LF`; both become `CRLF` (FB_Pump's other seven blocks all vote
  CRLF).
- `backend/tests/parsers/golden/fb_pump.json:161,185` — the golden dump
  stores `"lf"` for the same two blocks; both become `"crlf"`.

The operator approved extending the `write_set` with exactly these two files
at this session's gate (2026-08-29) rather than halting the block; the brief
is amended in the same commit as this record. The four values are pins of the
defective behaviour edited **with** the change — no pin is deleted and no
assertion weakened. `GVL_Constants`' `lf` golden value is genuinely observed
(its block contains `\n`) and does not change; no other committed pin names a
flipped value (repo-wide `line_ending|LineEnding` sweep, this session).

## Decision 5 — the composition test the carried-in note asked for

One new test in `test_apply_route.py` pins the refusal chain the `P15A-05`
carried-in answer traced by hand: a container healthy at ingest but **lossy at
apply time** (a `0x81` byte — invalid UTF-8, undefined in cp1252 — forces the
decode ladder's lossy rung) is refused by `apply_generated_code`'s stage check
with `DegradedContainerError` before `rewrap` runs. That the refusal is
`DegradedContainerError` and not `StaleLineMapError` is itself the ordering
proof: the corrupted bytes would fail the rewrap hash check too, so the stage
check demonstrably fired first.

## What does not change

- `LineEnding` keeps exactly two members; the persisted line-map schema, the
  HTTP envelope and every contract file are untouched.
- `encode_block_text`'s normalization, terminator restoration (`0072` D1) and
  ASCII-only rule (`0014`) are untouched.
- The byte door (`rewrap` with caller-supplied bytes) keeps absolute control,
  exactly as before: this record governs only what the classifier records and
  what the text door therefore emits.
