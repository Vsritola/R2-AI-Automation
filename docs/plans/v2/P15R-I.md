# P15R-I — the page refuses before it destroys, and says what zero means

```yaml
block: P15R-I
lane: L3
dep: [P15R-H]             # renders the warnings field P15R-H puts on the wire
autonomy: ping
model: opus-5
records: ["0122 D1", "0116 D4", "0043 D8", "0042 D2"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1648, 1760]   # P15G-01/02/03/06; P15L-08 at 2612
  backend/app/ui/app.js: [2080, 2140, 3020, 3060, 3160, 3200, 2570, 2600]
  backend/tests/test_ui_apply.py: [280, 300]
  backend/tests/test_ui_workspace.py: [160, 200]
  backend/tests/test_ui_generate.py: [1570, 1600]
write_set:
  - backend/app/ui/app.js
  - backend/tests/test_ui_apply.py
  - backend/tests/test_ui_generate.py
  - backend/tests/test_ui_workspace.py
  - docs/verification/evidence/v2-p15r-i-ui-refusals.txt
forbidden:
  - backend/app/graph/
  - backend/app/routes/
  - backend/app/verification/
  - backend/app/ui/index.html
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "startGenerate wipes the answer, review and context line BEFORE its four guards, so a refused click destroys re-fetchable-by-nothing state (P15G-01)"
    at: 3ceda9f
    rederive: 'grep -n -e "resetReview(.Generate a change in section 4 first..)" backend/app/ui/app.js'
  - id: F2
    claim: "renderCounterexample has no zero-state branch, so a refuted existential renders a 0-steps-long run over an empty fold (P15G-02); the wire shape is probe-confirmed (P15F-12)"
    at: 3ceda9f
    rederive: 'grep -n -e "and does not repeat" backend/app/ui/app.js'
  - id: F3
    claim: "startFormalize never calls hideRequirementsConfirm, so a stale approve confirmation can store the pre-draft document (P15G-06)"
    at: 3ceda9f
    rederive: 'grep -c -e "hideRequirementsConfirm" backend/app/ui/app.js'
  - id: F4
    claim: "test_ui_workspace.py's two polling docstrings still describe the attempt count as the give-up condition, which P14-I retired (0116 D4)"
    at: 3ceda9f
    rederive: 'grep -n -e "def test_the_polling_loop_declares_a_give_up_condition" backend/tests/test_ui_workspace.py'
exit:
  - id: X1
    claim: "startGenerate's guards run before any state is destroyed; every refusal branch leaves the prior answer, report, trace, diff and review key on screen; the existing resetReview-in-body pin stays green (it pins presence, not position)"
    proof: a press test refuses on empty prompt and asserts the answer view is untouched; mutate-the-pin recorded
  - id: X2
    claim: "A states:[] counterexample renders the honest sentence (refuted with no witness run) from both consumers, and the fixture set gains the zero-state shape"
    proof: the new render pin; mutate-the-pin recorded
  - id: X3
    claim: "A refused verification click resets the Checking... placeholder (P15G-03) and startFormalize hides the approve confirmation like its two sibling writers (P15G-06)"
    proof: press tests for both; mutate-the-pin recorded
  - id: X4
    claim: "The report's warnings field (P15R-H) is rendered — the injection-report channel reaches the engineer's eyes; and the two 0116 D4 docstrings describe what the constants now pin"
    proof: a render pin for a report carrying a warning; the reworded docstrings quoted; mutate-the-pin recorded
evidence: v2-p15r-i-ui-refusals.txt
```

## What this block is

The UI honesty batch (`0122` D1): P15G-01's destroy-then-refuse (the worst
user-facing bug the review found — a mis-click costs a paid generation's
on-screen answer), P15G-02's self-contradictory zero-state sentence, the two
small stuck/overwrite refusal holes, `0116` D4's stale docstrings, and the
last hop of P15F-01's warnings channel.

## Method

1. Re-run F1–F4; halt on drift. Read the ledger entries whole.
2. X1 is a statement-ordering fix: move the three resets below the guards;
   every refusal branch already intends "the page stands still". Verify
   against test_ui_apply.py:294's presence pin — it must stay green untouched.
3. X2's sentence: state what a refuted existential means; both consumers reach
   the same renderer. X4's render goes through the established textContent
   idiom — the markup-insertion census (P15-G) stays clean; re-run its grep
   into the evidence.
4. Preflight; close.

## Halt conditions

- Any index.html edit (the selector lists are pinned; nothing here needs
  markup — if a fix does, halt: the error-box selector rules are a known trap).
- Any new fetch or storage key.
- Two failed mechanical attempts at any step.
