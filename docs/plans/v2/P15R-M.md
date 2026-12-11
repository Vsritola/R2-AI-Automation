# P15R-M — the corpus sweep, discharged: every model, every printed name, against the changed emissions

```yaml
block: P15R-M
lane: L2
dep: [P15R-E, P15R-F, P14R-A]
autonomy: ping
model: opus-5
records: ["0122 D10", "0110 D1", "0110 D6", "0107 D2"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [2112, 2141]   # P15-H's sweep feasibility statement
  docs/decisions/0110-what-running-the-engine-taught-the-renderer-the-merge-and-the-two-rows-that-follow.md: all
  backend/app/verification/engine.py: [530, 600]
write_set:
  - docs/verification/evidence/v2-p15r-m-corpus-sweep.txt
forbidden:
  - backend/
  - contracts/
  - frontend/
  - scripts/
  - eval/
  - testdata/
  - docs/decisions/
facts:
  - id: F1
    claim: "the corpus-sweep obligation transferred to this row at 0122 D10 and its bullet on the board says so"
    at: 3ceda9f
    rederive: 'grep -c -e "board row .P15R-M. runs the" PROGRESS.md'
  - id: F2
    claim: "the three known 60-second non-finishers are FB_ModbusClient, MAIN and modbus-tx-counter-rollover (0110 D6)"
    at: 3ceda9f
    rederive: 'grep -c -e "modbus-tx-counter-rollover" docs/decisions/0110-what-running-the-engine-taught-the-renderer-the-merge-and-the-two-rows-that-follow.md'
exit:
  - id: X1
    claim: "Every POU in both public corpora plus the twelve fixture answers is translated through models_for_claims and swept: SPEC AG FALSE posed, the refuting trace's first state captured, every printed name resolved against the symbol map — zero unmapped names, or each unmapped name recorded verbatim as a finding"
    proof: the sweep transcript (per-model verdict, name-check result, wall time) machine-written into the evidence; totals restated in a RESULT line from the same output
  - id: X2
    claim: "Each engine run is bounded; the three known non-finishers (and any new ones) get a stated disposition in the evidence — timed out at N seconds, property of the code, 0107 D2's recorded fallback untouched — never a silent skip"
    proof: the timeout table in the evidence names every non-finisher with its bound and exit
  - id: X3
    claim: "The sweep runs READ-ONLY over every product surface: the write_set is the evidence file alone, model files land in the scratchpad or the engine's own self-cleaning directory, and git status over backend/ testdata/ eval/ is empty at close"
    proof: git status --porcelain captured before and after the sweep
evidence: v2-p15r-m-corpus-sweep.txt
```

## What this block is

The obligation `0110` D1 opened and three consecutive rows left standing,
discharged after the translator wave so it validates the CHANGED emissions
(`0122` D10). The sweep is the search that found `0110` D1's defect when the
tests could not; running it against P15R-E/F's and P14R-A's fresh output is
the point of its position in the dependency graph.

## Method

1. Re-run F1–F2; halt on drift. Confirm the three dep rows are done on the
   board first-hand.
2. Resolve the engine per the pinned order; census both corpora and the twelve
   fixture answers; per POU: translate, write the model to scratch, run
   `SPEC AG FALSE` with a per-model bound (60s default; state it), parse the
   trace's first state, check every printed name through the symbol map with
   the peel rule (`0110` D1).
3. Everything into the evidence by pipe; exit codes on every absence claim.
4. Preflight; close.

## Halt conditions

- Any unmapped name (that is a finding — record it verbatim and continue the
  sweep; halt only if the count says the renderer regressed wholesale).
- Any write outside the evidence file and scratch.
- Two failed mechanical attempts at any step.
