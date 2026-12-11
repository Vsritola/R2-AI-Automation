# 0174 — `TE-SYN`: a known trap becomes a rule where every session sees it — one f-string bullet in `CLAUDE.md`, proven true on this machine, and `0173` decision 3 stays uncleared

- **Status:** accepted
- **Date:** 2026-09-15
- **Block:** `TE-SYN`, lane `L4` — **execution**, at base `ffc1e3f` (the brief's commit). The
  twelfth Phase TE row, not a stage: one additive sentence in `CLAUDE.md` Platform facts and this
  record, no burn-in (decision 4). It takes a record on the operator's ruling (decision 2, ruling
  4) and `0166` decision 13's reasoning: `CLAUDE.md` carries the halt rule and the safety-critical
  list, so its edit sits inside `0020` decision 6 whatever the diff looks like. No control script,
  settings file, product file or memory note is touched.
- **Model:** Fable 5.1 (`claude-fable-5-1`), the Fable 5 tier as `0131` reads a point release,
  against the brief's `model: fable-5`. Checked first. The session opened on Opus 5; the question
  was put once in `0161`'s three-option form, the operator answered *"Run it on Opus 5, record
  it"*, then switched the session to Fable 5.1 (*"Actually we'll do fable solo no helpers"*)
  before any file was touched, so everything from precheck onward ran on Fable 5.1. No
  escalation: no fix attempt was spent.
- **Helper agents / workflows:** **not put, and none used.** The opening line read *"Solo no
  helpers: execute TE-SYN"* and the model-switch message repeated it — the prompt-FORBIDS form
  (`0132`), not a decline. **The put-and-declined run stays at 71**, derived from `0173`'s Helper
  line (71) and the one evidence file committed since (`v2-te-s1r-rollback.txt` at `4d90420`,
  *not put*). No `Agent`, `Workflow` or subagent call was made; the harness's standing `Workflow`
  directive was present, as in `TE-S1R`'s second session, and the operator's prompt governs.
- **Operator:** four rulings at authoring and one at execution, all in decision 2.
  `autonomy: attended`.
- **Amends no text of `0166` or `0173`.** Decision 3 says what it leaves of `0173` decision 3.
- **Related:** `0173` D3/D5/SO-1/SO-2, `0166` D2/D12/D13, `0085` D2/D3, `0080` D1/D2, `0060`,
  `0020` D6/D7, `0131`, `0132`, `0161`.

## Context — a known trap that kept recurring

`TE-S2`'s run of `TE-S1`'s burn-in gate returned Revert on one number, `SyntaxError`, and all six
W4 hits carried Python 3.11's *f-string expression part cannot include a backslash*, in throwaway
byte-count scripts (`38084db`). `TE-S1R` rolled `TE-S1` back (`0173`), and `0173` decision 3 made
`TE-SYN`'s finding the condition for any future skill-list change. **The operator narrowed the
row at authoring:** two user-scope memory notes already describe the trap and it recurred anyway,
back to 2026-08-14 (decision 3's scan), so the delivery is a rule where every session sees it,
with a one-second check — **not** a study of whether the hidden skill caused the rise.

## Decision 1 — what shipped: one bullet in `CLAUDE.md` Platform facts, proven true in session

- **One bullet, 11 lines and 696 bytes**, inserted after the Python `\b` bullet (after line 293
  of the blob at `9446874`), frozen verbatim in the brief between its `TE-SYN SENTENCE` markers
  and taken from the **committed** brief by a byte-level script — never retyped. The staged blob
  is 33,466 bytes, CR 0, LF 463 — the base's 32,770 / 452 plus 696 / 11 — numstat `11 0`, one
  hunk `@@ -293,0 +294,11 @@`, SHA-256
  `f7c593e1e09ab10cc52990055f0df4b3738ded25bed590f979e17a1b68e77ece`; regenerate with `git show
  <pointer commit>:CLAUDE.md | sha256sum`, the commit the evidence's close stanza names.
- **The rule, in one line:** the venv is Python 3.11 and refuses a backslash inside an f-string's
  braces at compile time, so the script dies before its first line and every guard in it is dead;
  bare `python` here is 3.13, which allows it; bind the value first, and `-m py_compile` with the
  interpreter that will run the script before any probe, patch or assembler launches.
- **Proven, not asserted:** the fixture `data = b'a'` / `print(f"CR={data.count(b'\r')}")` gives
  `.venv/Scripts/python.exe -m py_compile` (3.11.15) exit 1 with that message and bare
  `python -m py_compile` (3.13.12, `~/.local/bin`) exit 0. 3.13 cannot import the backend's
  packages, which is why the sentence says compile with the running interpreter, not switch.
- **Applied to its own edit:** the insert and proof scripts were each compiled under the venv
  (exit 0) before they ran, and bind every count to a name before an f-string.

## Decision 2 — the operator's rulings, in one place

The first question round at authoring (scope, clearance test, "back to normal", record) was
dismissed unanswered; those questions are void and are not re-put. Every ruling below is binding.

| # | When | Question | Answer, verbatim |
|---|---|---|---|
| 1 | authoring | (operator's own) *"This block has run a long time over a simple issue. Shouldn't the delivery be a new rule that the formatting line is not used that isn't allowed in 3.11? Would consolidation prevent future issues?"* | The session answered: a rule is right but prose alone has not stopped it, so it goes in `CLAUDE.md` with the `py_compile` habit; consolidation would not prevent it; skip the cause-finding study and let `0173`'s default stand. *"Yes i agree with those let's do it"* |
| 2 | authoring | The rule sentence, as previewed | *"Use this wording (Recommended)"* — frozen in the brief |
| 3 | authoring | Which model executes `TE-SYN`? | *"Fable 5 (Recommended)"* |
| 4 | authoring | A short decision record at execution? | *"Yes, a short one (Recommended)"* |
| 5 | execution | The session model was Opus 5 against the brief's Fable 5 | *"Run it on Opus 5, record it"* — withdrawn minutes later by the operator's own switch to Fable 5.1 (*"Actually we'll do fable solo no helpers"*), before any edit |

## Decision 3 — what this leaves of `0173` decision 3: nothing is cleared

- **The condition, unchanged:** no row changes the AI's skill list — `"off"` or `"name-only"`
  alike, or any other hiding or shortening — unless **both** `TE-SYN` has found a cause for the
  `SyntaxError` rise other than the skill-list change **and** the rate is back to normal; even
  then a new operator-approved row with a 2-block watch; if `TE-SYN` cannot tell, the answer is
  no.
- **By ruling 1 no cause-and-rate study ran, so neither condition is shown and the default
  holds: no skill-list change** until an operator-approved future row runs such a study. `0173`
  SO-1 stands unchanged — a brief proposing one must show a clearance that does not exist, so
  its session halts.
- **Information, explicitly not a clearance:** a raw text scan of the main transcript corpus —
  every session whose first timestamp precedes `f85ca95` (2026-09-10T04:19:05Z), counting JSONL
  lines carrying both the message and `tool_result` — finds **12 sessions and 14 lines**, the
  first at 2026-08-14T13:24:48 (`5b1e5087`) and the last in `bc742339` (2026-09-09, `P16R-B`).
  Not `quality_scan.py`'s scoped rule and not a rate: it shows the trap predates `TE-S1`, not
  that `TE-S1` left the rate alone.
- **`0173`'s carry items stand as it left them:** the key's whole call-1 effect was 450.0 tok,
  and the attribution is still unmeasured — now by decision, not by omission.
- **`0173` SO-2 is discharged by this row's brief** (`ffc1e3f` carries decision 3's condition
  and the carry section).

## Decision 4 — no burn-in, and why

Determined by the brief, not by the operator (reversible, no public contract), and recorded so it
can be objected to. The change is one additive sentence that no gate reads — `preflight.ps1` does
not name `CLAUDE.md`, and every mention under `backend/tests` is prose — so `0166` decision 2's
rule, burn-in only where quality can degrade, spends none. No window could fill either: `TE-S1R`
is `done`, this row was the only `todo` on main, and `TE-S2` is `blocked` on it.

## Consequences

- Every session reads the rule at call 1; `CLAUDE.md` grows by 696 bytes per call (not measured
  here in tokens). The two user-scope f-string notes and `MEMORY.md` are untouched by this row —
  `TE-S2`'s ground — and the re-authored `TE-S2` brief may treat them as covered by `CLAUDE.md`.
- `TE-S2` is next: its brief is re-authored without `TE-S1`'s gate, and keeps its own watch.

## Not decided here

- **Whether the key caused the rise** (unmeasured, by ruling 1), and **whether a rule in
  `CLAUDE.md` stops the mistake** (only a later window could show that; this row runs none).
- **The `0166` SO-1 / `TE-S1` row-text contradiction:** moot after the rollback, as `0173` says.

## Standing obligations this record opens or leaves standing

- **`0173` SO-1** stands unchanged. **`0173` SO-2** is discharged by this row's brief.
- **`0166` SO-2, SO-3 and SO-4** stay standing; SO-3's owed briefs are now the re-authored
  `TE-S2`'s and those of the stages after it. This record opens none.
