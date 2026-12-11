# P16R-J — the translator and the merge rule: the prover stops proving what the PLC does not do, and a requirement that names its own root is always asked

```yaml
block: P16R-J
lane: L4                  # backend/app/verification/**, requirements/formalize.py, the prompt, one tool; serial
dep: [P16-M]
autonomy: ping
model: fable-5            # 0161 D22: the headline feature's soundness (the sheet costed this row on Fable 5 and answer 1 took it)
records: ["0161 D1", "0161 D13", "0161 D16", "0161 D18", "0161 D22", "0126 D5", "0123 D5", "0108 D2", "0109 D6", "0125 D3", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 1678, 1920]   # the answered sheet; the P16-M8 section whole; then P16M9-04, P16M10-06, P16M10-08, P16M12-10 by id
  backend/app/verification/smv.py: [960, 1010, 1980, 1995, 2880, 2930, 3020, 3080, 3300, 3470, 3780, 3930, 3975, 4160]   # _CASE_LABEL_RE; _init_for :1986-1991 and _execute_assignment :3060-3075 (M8-04); the FOR counter; _targets_of :3027 (M8-03); _bind_timer/_bind_edge/_clock_timer; _var_section/_fairness_section; AND the module bodies X1's hold rule rewrites -- _HELPER_MODULES :3980 with 'Q := trig & fired' :4002, _CLOCK_MODULES :4090 with 'rise & et >= PT : 1' :4143
  backend/app/verification/subset.py: [940, 990, 1185, 1220]    # the classifier's label grammar AND _path_contribution's enum arm at :1214-1215, which returns in-subset without reading the member (P16M9-04's second half)
  backend/app/verification/engine.py: [485, 560, 600, 640]      # _property_root :489 and models_for_claims
  backend/app/requirements/formalize.py: [120, 140]             # _SPEC_KEYWORDS
  backend/prompts/formalize.md: all
  backend/tools/measure_project.py: [470, 500]
  backend/tests/test_smv_translation.py: [1, 80, 600, 700, 860, 990, 1050, 1100, 1240, 1300, 1435, 1455, 2085, 2140, 2300, 2428]   # ABS_MODULE_BODIES :869 and the token tests X4/X1 move (:938, :980); the case-label tests X2 extends (:1057, :1078); CLOCK_MODULE_BODIES :2093-2132 -- the two LINE-FOR-LINE body pins X1's hold rule moves
  backend/tests/test_engine_run.py: [1, 60, 560, 640, 850, 1020]
  backend/tests/test_verifiable_subset.py: [640, 660]           # written but never read: X2's second half is pinned here
  backend/tests/test_formalize.py: [1, 60, 300, 360]
  docs/decisions/0126-p15r-f-timer-arms-masked-reads-may-start-and-no-mid-pulse-retrigger.md: all
  docs/decisions/0123-p14r-a-the-widening-rule-the-model-roots-where-the-property-points.md: [120, 176]   # D5's question AND D6, whose HEADING is 'formalize.md stays at version 1' and which declined a prompt edit with its cost: transcript_key is a SHA over system + NUL + prompt, so any byte invalidates the twelve committed transcripts
  docs/decisions/0108-the-3-0-0-envelope-record-the-counterexample-rides-on-the-item.md: [105, 160]   # THE MERGE RULE X3 must answer against, frozen here (D2, with its own heading at :137)
  docs/decisions/0109-the-engine-runs-a-second-spawn-site-whole-states-and-the-settings-take-their-own-row.md: [238, 284]   # D6: the merge, the recount, and the three ways the engine reaches no verdict
  docs/decisions/0125-p15r-d-the-declaration-is-delivered-or-nothing-is-sent.md: [107, 136]   # D3, for X4's POOL_CAPPED field
  docs/decisions/0115-the-prover-joins-the-repair-loop-as-long-as-it-takes-and-the-first-prompt-to-reach-version-2.md: [382, 391]   # D7: a changed prompt moves to version 2 and owes a scoring -- the rule X4's formalize.md edit triggers
  backend/app/routes/verify.py: [470, 590]                      # READ ONLY, and FORBIDDEN to write: the 0108 D2 merge X3 must answer about lives at :476-584
  backend/tests/test_verify_route.py: [1070, 1100, 1160, 1175]  # READ ONLY: the existing merge pins at :1077 and :1165
write_set:
  - backend/app/verification/smv.py
  - backend/app/verification/subset.py
  - backend/app/verification/engine.py
  - backend/app/requirements/formalize.py
  - backend/prompts/formalize.md
  - backend/tools/measure_project.py
  - backend/tests/test_smv_translation.py
  - backend/tests/test_engine_run.py
  - backend/tests/test_formalize.py
  - backend/tests/test_verifiable_subset.py
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-j-translator-and-merge-rule.txt
forbidden:
  - backend/app/sitl/
  - backend/app/routes/
  - backend/app/executor.py
  - backend/app/llm/
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "_bind_timer overwrites instance.trigger on every call site, so the last site's trigger is the instance's only trigger and PRG_Cip.tonCipPhase can never fire in any model (P16M8-01)"
    at: 64e5148
    rederive: 'grep -n -e "instance.trigger = _E(name, _BOOL, trigger.deps)" backend/app/verification/smv.py'
  - id: F2
    claim: "a guarded timer call conjoins the guard into the trigger, so a skipped scan reads IN=FALSE where the PLC freezes (P16M8-02); the FOR counter is written as the slot's value after the loop (P16M8-03)"
    at: 64e5148
    rederive: 'grep -n -e "slot.value = counter" backend/app/verification/smv.py; grep -n -e "f\"({guard.text} & {trigger.text})\"" backend/app/verification/smv.py'   # the second command (expect :3329) is the GUARDED-TIMER half; without it, drift at that site passes step 1's halt-on-drift
  - id: F3
    claim: "both grammars carry a _CASE_LABEL_RE that drops a qualified enum label, the translator silently and the classifier by passing it in-subset (P16M8-04, P16M9-04)"
    at: 64e5148
    rederive: 'grep -n -e "_CASE_LABEL_RE = re.compile(" backend/app/verification/smv.py backend/app/verification/subset.py'
  - id: F4
    claim: "_SPEC_KEYWORDS admits INVARSPEC and CTLSPEC, which the engine's reader cannot parse (P16M10-06); measure_project.py reports a cap 0125 D3 removed (P16M10-08); models_for_claims walks claims, so a property-rooted requirement with no claim is never posed (P16M8-07)"
    at: 64e5148
    rederive: 'grep -n -e "{\"SPEC\", \"LTLSPEC\", \"CTLSPEC\", \"INVARSPEC\"}" backend/app/requirements/formalize.py; grep -n -e "POOL_CAPPED_AT_QUERY_LIMIT" backend/tools/measure_project.py; grep -n -e "for claim in claims:" backend/app/verification/engine.py'
exit:
  - id: X1
    claim: "0161 D16 (answer 15, 'Model the real behaviour'): a timer or edge called from mutually exclusive arms gets the disjunction of every arm's guarded trigger; a call skipped by a guard leaves the instance's state and outputs as they were (next(state) := guard ? f(...) : state, Q holds); two calls on one path in one scan are over-approximated through `_nondet` with a reason naming the instance -- the `smv.py:3321-3326` shape -- so a property naming it reports `unverifiable`; the translator has NO warnings channel of its own, and 'a warning' would send the session looking for one. PRG_Cip.tonCipPhase fires in the corpus model; AG (!bEnable -> !tonX.Q) no longer proves"
    proof: the corpus fixture (PRG_Cip) and P16-M8's probes C, D and K re-run as tests in test_smv_translation.py: the nine two-binding instances each carry both triggers, the guarded timer holds, the one-path double call warns; mutate-the-pin recorded for each of the three rules
  - id: X2
    claim: "The FOR counter holds its final value after the loop (P16M8-03); a qualified enum label's CASE arm is kept and the initialiser reads the label, in both grammars in one commit (P16M8-04, P16M9-04); AND _path_contribution's enum arm (subset.py:1214-1215) checks the member against unit.literals instead of returning in-subset for any dotted path whose head is an enum -- reporting unresolved for a member the enum lacks, which is P16M9-04's second half and E_State.Bogus's case"
    proof: three tests, mutate-the-pin recorded for each; test_verifiable_subset.py gains the qualified-label case and the E_State.Bogus case
  - id: X3
    claim: "0161 D13 (answer 12, 'Decide it inside the prover fix row'): models_for_claims poses every requirement whose property names its own root, claim or no claim (0109 D6b's 'nothing could be asked' no longer applies to a property that determines its own model); and the decision record answers 0123 D5's question -- whether unverifiable supersedes a correct agent fail (0108 D2) -- in its own words, with the rule pinned by a test"
    proof: test_engine_run.py drives a property-rooted requirement with no claim and asserts it is posed; mutate-the-pin recorded. **The override half is bounded by where the code lives:** `0108` D2's merge is implemented in `backend/app/routes/verify.py:476-584` — **forbidden here** — and pinned at `test_verify_route.py:1077` and `:1165`, neither in this write_set. Today `unverifiable` DOES supersede a correct agent `fail` (`_WIRE_STATUS` at `:432-437`, `_merged_notes`' else-branch at `:561-584`). So this row may take exactly one of two roads: **(a)** the record CONFIRMS today's rule in its own words and names `test_verify_route.py:1077` as the standing pin, changing no code — or **(b)** the record decides the other way and the row **HALTS** for a `routes/` row to implement it. Deciding (b) and implementing it here is the failure this line exists to prevent
  - id: X4
    claim: "INVARSPEC and CTLSPEC leave _SPEC_KEYWORDS (P16M10-06, with P16M8-08 record-only). **THE formalize.md HALF CONTRADICTS A FROZEN DECISION.** 0123 decision 6 is titled *formalize.md stays at version 1* and declined a prompt edit with its cost stated in terms: transcript_key is a SHA-256 over system + NUL + prompt, so any byte of formalize.md invalidates the twelve committed transcripts under eval/formalize-transcripts/ and every scorecard built from them. Beside it, 0115 D7 makes any changed prompt move to version 2 and owe a scoring, and test_repair.py:1954 pins the version census at formalize: 1 with its own docstring calling a second edit here a halt. So the DEFAULT is: narrow X4 to the _SPEC_KEYWORDS code change, leave formalize.md untouched, and record the prompt sentence as owed to a prompt-versioning row. Editing it is permitted ONLY by a record that AMENDS 0123 D6 by number and pays all three costs -- version 2, test_repair.py in the write_set with the census moved, and the twelve transcript misses and the owed scoring named. POOL_CAPPED_AT_QUERY_LIMIT is dropped or compared to MAX_QUERY_LIMIT -- the one line; the POOL_CAPPED_BY_* fields are row K's and are NOT touched here (row K names measure_project.py nowhere, so they stay unowned and this row's record says so). The timer tests P16M8-11 called substring pins may gain the simulation shape where this row touches them -- OPTIONAL, riding X1's pins; P16M8-11 stays record-only (0161 D23) and is not an owed exit"
    proof: the keyword set quoted before and after; the tool's field quoted; test tails. IF the prompt road is taken, the prompt quoted before and after with the version bump, the moved census and the twelve misses named in the record
  - id: X5
    claim: "The decision record (0126's shape) states the three semantic rules of X1 with the corpus instance each one changes, the two X3 decisions, quotes 0161 D13, D16 and answers 12 and 15 verbatim, and corrects P16M8-13's premise by citing 0126 D5 as the expiry convention's authority. Its **Amends** field names `0126` D2-D5 by number: X1's hold rule changes the exact module forms those decisions fix (`TON_abs` :91, `TOF_abs` :125, `TP_abs` :160, `TP_clk` :214), and the two line-for-line pins move with them (`test_smv_translation.py:869-881` ABS_MODULE_BODIES and `:2093-2132` CLOCK_MODULE_BODIES). A record that says *sibling of 0126* without saying *amends 0126 D2-D5* leaves a frozen exact form changed by nothing"
    proof: the record's path and decision list in the evidence
evidence: v2-p16r-j-translator-and-merge-rule.txt
```

## What this block is

Four ways the prover says "proved" about a PLC that does the opposite, found on the sample
corpus itself, plus the merge-rule question two records left unowned and the gate folded in
here (answer 12, past the recommendation). `0126` is the precedent for a record that fixes
timer semantics; this row's record is its sibling.

## Method

1. Re-run F1–F4; halt on drift. Confirm `docs/decisions/0161-*.md` exists and carries D13,
   D16, D18 and D22 as this brief cites them; halt if the number or the numbering differs.
   Read the `P16-M8` section whole and `0126` whole. `probes_m8.py` is **not in the evidence**:
   it is at
   `C:/Users/maddv/AppData/Local/Temp/claude/C--Users-maddv-Projects-R2-AI/5069af58-f7fd-44d5-9b7c-21ff8374f492/scratchpad/probes_m8.py`
   (546 lines), named with its SHA-256 at `v2-p16m8-review-verification.txt:229-232`
   (`9f4d372b…b62e`). Verify the digest, then re-run C, D and K against HEAD to see the nine
   instances and the guarded freeze. **If it is absent or the digest differs, rebuild the three
   from the entries' own `Seen` lines and say so in the evidence** — a baseline read, not a fix
   attempt.
2. Record first (X5), naming the three rules and the two merge-rule decisions before any edit.
3. X1 (the three timer rules), X2 (counter, labels), X3 (the engine's selection and the
   override rule), X4 (keywords, prompt, tool), mutating every pin.
4. Narrow scope: `pytest backend/tests/test_smv_translation.py backend/tests/test_engine_run.py
   backend/tests/test_formalize.py backend/tests/test_verifiable_subset.py -q` to a file; the whole
   corpus translation as the P16-M8 evidence ran it. Preflight; close.

## Budget

`0161` D18. Estimate ~135k (reading ~45k: fourteen `smv.py` regions, `0126` whole, four more
record ranges, the prompt, and the widened test reads). `smv.py` is 4,151 lines and is not read
whole. Inside the band.

## Halt conditions

- A rule of X1 that cannot be pinned by the corpus fixture without a synthetic POU the
  fixture set does not carry (write the POU under `testdata/` and say so; halt only if the
  rule itself is undetermined).
- The override rule (X3) needs a change to the verification result's wire shape (contract),
  **or a change to `routes/verify.py`** — road (b) above. Either is a halt, not an edit.
- `formalize.md` is edited without taking `0115` D7's version bump, `test_repair.py`'s census
  and the twelve transcript misses together.
- Two failed mechanical attempts at any step (no elevation sentence: Fable 5).

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **X3's merge rule is in a file this row forbids.** `routes/verify.py:477` says in terms *The merge
  rule is `0108` decision 2's and is not re-decided here*, the implementation runs `:476-584`, and
  its pins are `test_verify_route.py:1077` and `:1165` — none of them in this write_set. Both files
  are now in the read_set, read-only, and X3 names the two roads.
- **F2 checked one of its two halves.** The FOR counter grep hits; the guarded-timer conjunction at
  `smv.py:3327-3330` (`f"({guard.text} & {trigger.text})"`) had no command at all, so drift there
  would have passed *halt on drift*.
- **`_path_contribution`'s enum arm returns without reading the member**: `subset.py:1214-1215`,
  `if unit is not None and unit.kind == "enum": return _Contribution(True, "enum")`. That is
  `P16M9-04`'s second half and X2 had only the label half.
- **The `formalize.md` edit costs three things**, each measured: the file's front matter reads
  `version: 1`; `test_repair.py:1954`'s `test_the_prompt_version_census_is_one_one_two_one_one_one`
  pins it; and `ls eval/formalize-transcripts | wc -l` → **12** transcripts keyed by a SHA over the
  prompt.
- **`docs/plans/v2/P16R-J.md` is tracked and LF-only (CR=0) before and after this edit.**
