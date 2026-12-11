# Block

**`P9-C` — make the apply round-trip byte-faithful, closing `DEF-47`.**
Adopted 2026-08-20 by record `0071` decision 5; the fix's every design fork is
settled in record `0072`, authored with this brief. Where this brief and `0072`
could ever disagree, the record governs. The apply/serialisation gate is
`run-block` §5 **safety-critical**: nothing beyond what `0072` names is decided
in flight.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L1` (`backend/app/parsers/serializer_twincat.py`; strictly serial, single writer — this session) |
| Dep | — |
| Proof | `ev:m2-p9c-byte-faithful-apply.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **`0072` governs the fix; `0071` decision 5 the adoption** |
| Model | Opus minimum (`L1`, §11.2); session runs Fable 5, deviation recorded in the evidence header |

Derived at `d27b5b3`; re-derive before relying on any line number.

## The defect, in one paragraph

Applying a change drops the trailing newline inside the `<Implementation>`
CDATA (`DEF-47`, measured end-to-end at `P6-D`: one hunk, `+1/-2`, everything
else byte-identical). Mechanism, reproduced at authoring: the model's
`edit.code` typically ends without a newline; `encode_block_text`
(`serializer_twincat.py:353`) normalizes interior line endings but never
restores the boundary one; and no test asserts the trailing byte of a CDATA
payload. Replaying the fixture's own Run implementation minus its trailing
newline produces a container 2 bytes short (CRLF), `produced == original`
False on an edit that changed no code.

## Phase 0 — allowed surface (verified at authoring; do not invent alternatives)

- `backend/app/parsers/serializer_twincat.py` — `encode_block_text` only:
  the rule of `0072` decision 1 (nonempty payload gains exactly one missing
  terminator; empty stays empty; nothing stripped) plus its docstring.
- `backend/tests/parsers/test_serializer_twincat.py` — tests 1–3 of `0072`
  decision 3, beside the existing text-door tests (`:494` onward).
- `backend/tests/test_apply_bridge.py` — test 4 of `0072` decision 3, beside
  the byte-faithfulness tests (`:307` onward), reusing `repo_store` /
  `projects_root` / `workspace` and the `an_answer(a_run_edit(...))` idiom —
  `a_run_edit` takes `code` as a parameter, so the newline-less case needs no
  new fixture.
- The register (`DEF-47` closure append) and the row's `spec:`/`proof:`
  fields. **Nothing else.** `prepare_container`, `rewrap`,
  `_check_replacement`, `prove_round_trip`, every refusal, `diff.py`,
  `LineMapBlock` (no new field, no store migration), `contracts/**`,
  `frontend/**` — all untouched.

## Phase 1 — red

Write tests 1, 2 and 4 first; run the two files scoped, output to a file,
tail in. Tests 1 and 4 must fail against the unfixed door (capture — the
`P8R-F` rule: a pin that cannot fail pins nothing); test 2 (empty stays
empty) passes already and is kept as the boundary's other half, said so in
evidence rather than presented as red.

## Phase 2 — green

The `0072` decision 1 rule inside `encode_block_text` — after the existing
normalization, append one `block.line_ending.sequence` iff the normalized
text is nonempty and does not already end with it. Docstring states the
boundary guarantee and cites `0072`. Re-run both files scoped: all green,
existing assertions untouched.

## Phase 3 — records

In the closing commit: append `DEF-47`'s register closure — dated, citing
`0072` and this block, last `Status:` reads **closed**. No other register
line; no blueprint line (the seam table does not name this defect).

## Phase 4 — verify, then close

1. `ruff check backend/`, `mypy backend/` (the gates' own invocations).
2. Assert the staged set by derivation: exactly the two test files, the
   serializer, the register, `PROGRESS.md`. Halt on anything else.
3. Evidence `m2-p9c-byte-faithful-apply.txt`: machine-written sections —
   pre-block absence (no boundary test at base; the probe's `-2` delta),
   red captured at its own moment, green, gates, the byte-identity proof,
   stored-blob CR counts. Structural verification before commit.
4. `close-block.ps1 -BlockId P9-C`: evidence committed first, pointer
   hand-set without `@sha`, `-WhatIf` read, Bash OS-level redirect,
   `EXITCODE=` marker, bounded wait, hold the turn to the tick. The close
   carries the P9-B verdict commit out with the push (designed shape).

## Halt lines

- Any edit to `rewrap`, `_check_replacement`, `prepare_container`,
  `prove_round_trip`, any refusal path, or any file Phase 0 does not name.
- Any change that strips or rewrites payload content (the rule is
  append-only, `0072` decision 1).
- Any existing assertion moved or weakened — `0072` decision 3 point 5.
- Any store-schema or `LineMapBlock` change.
- A red run failing for any reason other than the missing-terminator
  behavior this brief describes.
