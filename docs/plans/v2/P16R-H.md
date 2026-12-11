# P16R-H — the telemetry importer: a fault log replays as recorded

```yaml
block: P16R-H
lane: L4                  # backend/app/sitl/replay.py; serial
dep: [P16R-C, P16R-E]     # C, D and E all write replay.py; E's dep on D carries D and A, so this orders H last on the file
autonomy: ping
model: opus-5             # 0134 D5 point 2; the import writes nothing to a controller (0149 D3) and takes no record
records: ["0161 D1", "0161 D18", "0161 D22", "0149 D3", "0149 D4", "0149 SO1", "0150 D5", "0134 D5", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then the four entries by id (P16M3-05/-06/-07/-09) and P16M3-21
  backend/app/sitl/replay.py: all
  backend/tests/test_sitl_replay.py: all
  docs/decisions/0149-p16-hs-gate-the-log-comes-from-a-registered-folder-the-model-sees-five-rows-and-min-max-and-the-import-writes-nothing.md: [195, 266, 400, 430]   # D3's heading is at :195 and D4 ends at :266; [200,260] held neither end
  docs/decisions/0150-p16-hs-unblocking-gate-the-import-result-is-one-file-per-job-and-the-eighth-accumulating-producer.md: [333, 353]   # D5a: the unit comes from the header when the header names one -- the rule X2 sits beside and must not move
write_set:
  - backend/app/sitl/replay.py
  - backend/tests/test_sitl_replay.py
  - docs/verification/evidence/v2-p16r-h-importer.txt
forbidden:
  - backend/app/sitl/run.py
  - backend/app/sitl/staging.py
  - backend/app/sitl/cases.py
  - backend/app/routes/
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "the change-only writer resets last_written for every bound column when any column changed, so a ramp beside a toggling column is never written (P16M3-05)"
    at: 64e5148
    rederive: 'grep -n -e "for item in bound:" backend/app/sitl/replay.py'
  - id: F2
    claim: "the time axis takes the first header the unit table matches, so a Date,Time export replays a whole fault in one scan (P16M3-06); _parse_time tries ISO before numeric -- fromisoformat at :426 with except ValueError only -- so an eight-digit sample reads as a date and a pre-1970 one raises an uncaught OSError (P16M3-07)"
    at: 64e5148
    rederive: 'grep -n -e "key = _normalise(name)" backend/app/sitl/replay.py; grep -n -e "return datetime.fromisoformat(raw).timestamp" backend/app/sitl/replay.py'
  - id: F3
    claim: "match_columns can bind two columns to one variable by the tool itself (P16M3-09)"
    at: 64e5148
    rederive: 'grep -n -e "candidates = normalised.get(_normalise(column), \[\])" backend/app/sitl/replay.py'
exit:
  - id: X1
    claim: "A column's last_written resets only when that column changed; a ramp beside a toggling column is written on every change of its own"
    proof: a two-column fixture (ramp + toggle) asserts every ramp step is written; mutate-the-pin recorded
  - id: X2
    claim: "P16M3-07: a cell is read as a NUMBER first whenever the header names a unit (scale is not None), so an eight-digit numeric sample is a number; the ISO arm catches (ValueError, OSError, OverflowError), so a pre-1970 or unparseable stamp is the import's own ERR_REPLAY_CSV_MALFORMED refusal, never an uncaught OSError. P16M3-06 (its Expected, verbatim): a header naming a unit outranks one that does not, two candidates of equal rank are REFUSED rather than chosen, and the one-letter keys t and s leave _TIME_UNITS_MS -- so Date,Time is refused by name instead of replaying a whole fault in one scan"
    proof: five fixtures -- an eight-digit sample and a 1969 date under a ms header (each the named refusal, not an OSError); ['T','Time (ms)'] binds axis 1; ['S','Time_ms'] binds axis 1; ['Date','Time'] refused naming both columns -- and test_the_time_unit_comes_from_the_header_when_it_names_one still green; mutate-the-pin recorded
  - id: X3
    claim: "Two columns can no longer be bound to one variable: the deterministic arms leave a second match for an already-bound variable unmatched, AND check_mappings refuses a var bound twice whatever how says -- model, exact, normalized or confirmed alike -- with the same problem shape it already uses for a column (P16M3-09's Expected; :815-819 tracks item.column only, and the confirmed arm at :703-708 collides the same way)"
    proof: two fixtures -- two columns normalising to one variable asserting one binding and one residual, and two confirmed mappings on one var asserting the ERR_REPLAY_UNKNOWN_VARIABLE refusal; mutate-the-pin recorded on both
evidence: v2-p16r-h-importer.txt
```

## What this block is

`0149` SO-1's re-examination, answered by `P16-M3` with four defects and one no-finding
(`P16M3-21`: resampling drops nothing). The import writes nothing to a controller
(`0149` D3) and the row takes no record.

## Method

1. Re-run F1–F3; halt on drift. Read the four entries and `P16M3-21`; re-run
   `probe_pipeline.py`'s **C, D and E** cases — the mapping, the time axis and the
   deadband. B is the two rendered prompts (`0031` D5) and is not this row's evidence.
   Their output is pasted at `v2-p16m3-review-pipeline.txt:137-179`; the script itself is
   NOT in the evidence (only its sha256 and `wc`, at :75-81) and lives in the `P16-M3`
   session's scratchpad named at :75 — rebuild the three cases from the pasted lines if it
   is gone.
2. X1, X2, X3 in order, one fixture each, mutating each pin.
3. Narrow scope: `pytest backend/tests/test_sitl_replay.py -q` to a file. Preflight; close.

## Budget

`0161` D18. Estimate ~120k (reading ~45k: `replay.py` 1165 lines and `test_sitl_replay.py` 989
are ~27k between them, and `FINDINGS.md` [71,400] plus the two record ranges are the rest).
Inside the band.

## Halt conditions

- A fix that changes the mapping's shape or the drafting prompt (row C's), or `ReplayMapping.how`'s
  typing or the route's `how` re-stamp (row E's, `P16M3-04`). **`check_mappings`' var rule is X3
  and is this row's own work** — row E owns no `check_mappings` entry, and an earlier wording of
  this line would have halted the session on its own exit criterion.
- Minting a NEW error code. Every refusal X2 and X3 add reuses `ERR_REPLAY_CSV_MALFORMED`
  (`replay.py:183`, already in `app.js`'s `ERROR_HELP` at :936) and `ERR_REPLAY_UNKNOWN_VARIABLE`.
  A new code would move the `ERR_` census and the every-code-has-a-sentence pin in
  `backend/tests/test_ui_generate.py` and would need `app.js` — both outside this write_set.
- Two failed mechanical attempts at any step; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Every line below was measured in the session that applied the review, not taken from the review.

- **`_parse_time` tries ISO FIRST at HEAD.** `:425-428` `datetime.fromisoformat(raw).timestamp() * 1000.0`
  under `except ValueError` only; `:429-434` the numeric path after. `F2`'s claim said the opposite and
  `X2` named the defect as the target — the brief had them swapped, and both are corrected above.
  Measured under `.venv` python 3.11.15: `fromisoformat('20240101').timestamp()*1000` is
  `1704096000000.0` (a date, not the number); `'10000110'` and `'19690101'` each raise
  `OSError [Errno 22]`, which `except ValueError` does not catch.
- **The ledger's `Seen` cite for the unit table is wrong at HEAD.** `P16M3-06` says *":533-553 the
  table"*; `_TIME_UNITS_MS` is at **`:333-353`** and `533-553` is `read_log`'s row loop. Read the table
  by name, not by that line number.
- **Nothing outside `replay.py` reads `_TIME_UNITS_MS`** (`grep -rn` over `*.py`, `*.js`, `*.md`: three
  hits, all `replay.py` :333, :578, :579), so dropping `t` and `s` is contained in this write_set.
- **No existing fixture has two time candidates or a one-letter time header.** An AST census of every
  CSV header literal in `test_sitl_replay.py`: `time_ms,...` (16), `Timestamp,bRunning` (2),
  `Time (s),bRunning` (1). So the refuse-two-candidates rule and the dropped keys move **no** existing
  pin — including `test_the_time_unit_comes_from_the_header_when_it_names_one`
  (`test_sitl_replay.py:846`), which is `0150` D5a's own pin and uses `Time (s)` and `Timestamp`.
- **`0150` D5a is therefore NOT amended and this row still takes no record.** D5a decides which UNIT a
  header settles (its three arms all survive); it does not decide which of several matching headers is
  the axis, which is what `X2` fixes. If the executing session finds it must move any of D5a's three
  arms, that is a plan-versus-reality contradiction — halt and take a record.
- **`Date,Time` ends as a refusal, not a guess.** That is `P16M3-06`'s Expected read literally
  (*"refuse two candidates rather than choose"*) and it is the safe direction (`0149` D7: every cap
  refuses, none silently truncates). A request-side way to name the time column is **not** in scope
  here; do not invent one.
- **Both editing hazards checked:** `docs/plans/v2/P16R-H.md` is tracked, LF-only (CR=0) before and
  after this edit; `docs/**` carries no `-text` rule.
