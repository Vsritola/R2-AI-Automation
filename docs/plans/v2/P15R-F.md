# P15R-F — translator timers: the deterministic arms stop deleting real PLC behavior

```yaml
block: P15R-F
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D9", "0122 D1", "0020 D6", "0107 D5"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1095, 1142]   # P15E-05, P15E-06
  backend/app/verification/smv.py: [2230, 2260, 3770, 3930]
  backend/tests/test_smv_translation.py: [800, 870, 1840, 1960]
write_set:
  - backend/app/verification/smv.py
  - backend/tests/test_smv_translation.py
  - docs/decisions/
  - docs/verification/evidence/v2-p15r-f-translator-timers.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/routes/
  - backend/app/verification/engine.py
  - backend/app/verification/subset.py
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "TON_abs's latch arm forces Q TRUE on the scan the input falls; TOF_abs forces Q FALSE on a cold rising scan; TP_abs's start arm is deterministic MUST-start (P15E-05)"
    at: 3ceda9f
    rederive: 'grep -n -e "trig & !Q : TRUE;" backend/app/verification/smv.py'
  - id: F2
    claim: "TP_clk's et restarts on rise while et < PT, so a mid-pulse fall-and-rise extends Q beyond PT, and the line-for-line pin preserves it (P15E-06)"
    at: 3ceda9f
    rederive: 'grep -n -e "rise    : 1;" backend/app/verification/smv.py'
exit:
  - id: X1
    claim: "The semantic direction fixed at 0122 D9 lands, recorded in a NEW decision record (next free number) per 0020 D6's however-reversible-it-looks rule for a semantic model choice: abstract-timer Q reads are masked by the current scan's trigger (the way the _clk forms already read), TP_abs's start arm becomes nondeterministic, and every real trace P15E-05 names (fell-and-Q-reads-0; cold-rise TOF Q=IN; IN-held-pulse-over) exists in the model"
    proof: arm-level pins asserting the three previously-deleted behaviors are reachable; mutate-the-pin recorded
  - id: X2
    claim: "TP_clk's rise arm is guarded by et >= PT — input changes during the running pulse have no effect on ET or Q (IEC/Beckhoff TP) — and the line-for-line CLOCK_MODULE_BODIES pin is edited in the SAME commit as the bodies"
    proof: the edited pin plus a semantic pin for the mid-pulse fall-and-rise; mutate-the-pin recorded
  - id: X3
    claim: "0107 D5's fairness reasoning survives: the fairness constraints and their pins still hold as written"
    proof: the existing fairness pins run green, cited by name in the evidence
evidence: v2-p15r-f-translator-timers.txt
```

## What this block is

The timer half of the false-"proved" class (`0122` D1): P15E-05's three
deterministic-arm deletions in `TON_abs`/`TOF_abs`/`TP_abs`, and P15E-06's
retriggerable-in-mid-pulse `TP_clk`. The semantic direction is already
answered (`0122` D9); this block writes the record that fixes its exact form,
then the arms, then the pins — same commit.

## Method

1. Re-run F1–F2; halt on drift. Read both ledger entries whole, with the
   Beckhoff TON/TOF/TP semantics they cite.
2. Write the record first (X1's rule stated precisely, per-module), then the
   module bodies, then edit the pins beside them. A property proved against the
   new modules must be sound: when in doubt, the arm goes nondeterministic —
   over-approximation is the module's own stated bar (smv.py:61-63).
3. Mutate-the-pin on every edited pin; evidence carries all three steps.
4. Preflight; close.

## Halt conditions

- Any doubt whether a changed arm still contains every real behaviour — halt
  into the record with the questionable trace written out, do not guess.
- Any edit outside smv.py's module bodies + the pin file.
- Two failed mechanical attempts at any step.
