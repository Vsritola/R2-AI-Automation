# P15R-E — translator control flow: jumps that guard, labels that refuse, literals that do not wrap

```yaml
block: P15R-E
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0121 D6", "0107 D1"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [996, 1110, 1143, 1165]  # P15E-01..04, E-07; P15J-03 at 2376
  backend/app/verification/smv.py: [2400, 2900]     # execute/dispatch, case, unify/coerce, jumps
  backend/app/verification/subset.py: [940, 980]    # the shared label grammar
  backend/tests/test_smv_translation.py: all
write_set:
  - backend/app/verification/smv.py
  - backend/app/verification/subset.py
  - backend/tests/test_smv_translation.py
  - backend/tests/test_verifiable_subset.py
  - docs/verification/evidence/v2-p15r-e-translator-control-flow.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/routes/
  - backend/app/verification/engine.py
  - backend/app/requirements/
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "_execute dispatches a _Jump with the remainder of the SAME node list only, so statements after the enclosing END_IF are executed unconditionally (P15E-01, probe-verified)"
    at: 3ceda9f
    rederive: 'grep -n -e "self._execute_jump(node, nodes.index + 1 " backend/app/verification/smv.py'
  - id: F2
    claim: "_body_jumps scans only top-level nodes of a loop body (P15E-02)"
    at: 3ceda9f
    rederive: 'grep -n -e "for node in body if isinstance(node, _Jump)" backend/app/verification/smv.py'
  - id: F3
    claim: "_case_match continues per failing label and falls back to nondet only when every label fails; _CASE_LABEL_RE admits no negative label (P15E-03)"
    at: 3ceda9f
    rederive: 'grep -c -e "no CASE label was encodable" backend/app/verification/smv.py'
  - id: F4
    claim: "_word_lit wraps modulo 2^width with no range check, reached from _unify and _coerce (P15E-04)"
    at: 3ceda9f
    rederive: 'grep -n -e "def _word_lit" backend/app/verification/smv.py'
exit:
  - id: X1
    claim: "A jump guards or poisons everything that executes after it at every enclosing level up to the block root (carry a terminated condition through the walk); the guard-clause shape (IF cond THEN RETURN; END_IF stmt) is pinned, and the emitted header's over-approximation sentence is true of the model's own content"
    proof: pins for the guard-clause RETURN, the nested-EXIT FOR, and the flat shape (which must keep working); mutate-the-pin recorded for each
  - id: X2
    claim: "_body_jumps sees jumps at any nesting depth (the walk _leaves already owns)"
    proof: the nested-EXIT pin from X1 fails before the fix and passes after; recorded
  - id: X3
    claim: "One unencodable CASE label makes the whole arm's match a recorded nondet (the module's own rule for the unencodable), and the signed-label grammar lands in BOTH smv.py and subset.py so a negative label is a label"
    proof: pins for the named-constant label and the negative label; mutate-the-pin recorded
  - id: X4
    claim: "A literal that does not round-trip at the target width refuses the unify/coerce and the expression over-approximates, recorded — no number in the model that no ST text says (P15E-04); P15J-03's or-weakened assertion is repinned exact in the same file"
    proof: the out-of-range comparison pin + the corrected edge-instances assertion; mutate-the-pin recorded
evidence: v2-p15r-e-translator-control-flow.txt
```

## What this block is

Four of the six probe-demonstrated false-"proved" defects (`0122` D1): P15E-01
(jumps guard nothing outside their branch), P15E-02 (nested EXIT invisible),
P15E-03 (CASE labels silently dropped), P15E-04 (literal width wrap) — plus the
pins P15E-07 showed were shaped around exactly the handled placements, and
P15J-03's or-weakened assertion in the same test file. Soundness only: every
change may only remove real-behavior deletions (add runs to the model or refuse
with a recorded row), never tighten the model.

## Method

1. Re-run F1–F4; halt on drift. Read the five ledger entries whole — each
   carries its probe transcript pointer in `P15-E`'s evidence file; re-run any
   probe you need from the scratchpad (imports only, no engine).
2. Fix in the X order; after each fix, its pin: break it, watch it fail,
   restore by SHA-256 (the mutate-the-pin discipline), and record all three in
   the evidence.
3. The timer surfaces are `P15R-F`'s; do not touch module bodies beyond what
   the jump/case/literal fixes require.
4. Preflight; close.

## Halt conditions

- A fix that would tighten the model (delete a run) rather than
  over-approximate or refuse — that is the unsound direction; halt and record.
- Any change to `engine.py` or the report path.
- Two failed mechanical attempts at any step.
