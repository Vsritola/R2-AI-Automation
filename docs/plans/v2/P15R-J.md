# P15R-J — eval harness honesty: flags that refuse, baselines that cannot be silently destroyed, replays that are actually pinned

```yaml
block: P15R-J
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0119 D5", "0092 D9", "0091 D4", "0117 D8"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1849, 2075]   # P15H-02/03/04/05/12/13
  backend/eval/__main__.py: [1040, 1060, 1180, 1250, 1330, 1360]
  backend/eval/transcript.py: [200, 220]
  eval/README.md: all
  backend/tests/test_eval_replay.py: [1, 60]
write_set:
  - backend/eval/__main__.py
  - backend/eval/transcript.py
  - eval/README.md
  - backend/tests/test_eval_replay.py
  - backend/tests/test_eval_defects.py
  - docs/verification/evidence/v2-p15r-j-eval-honesty.txt
forbidden:
  - backend/app/
  - eval/transcripts/
  - eval/repair-transcripts/
  - eval/repair-prover-on-transcripts/
  - eval/verify-transcripts/
  - eval/formalize-transcripts/
  - eval/scorecards/
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "redaction happens once, in main()'s generation path; run_verify and both repair runners write card.full_json() unconditionally; the flag-validation block is silent on --redact (P15H-02)"
    at: 3ceda9f
    rederive: 'grep -c -e "redact" backend/eval/__main__.py'
  - id: F2
    claim: "write_transcript overwrites unconditionally — the only paid artifact with no overwrite guard (P15H-03); realized twice, authorized both times (P15H-04)"
    at: 3ceda9f
    rederive: 'grep -n -e "def write_transcript" backend/eval/transcript.py'
  - id: F3
    claim: "the byte-identical-replay guarantee is CI-proven for the generation arm only (P15H-05), and the README's directory table lists six of fourteen directories with precision/recall presented as unmeasured (P15H-12)"
    at: 3ceda9f
    rederive: 'grep -c -e "them are measured today" eval/README.md'
exit:
  - id: X1
    claim: "--redact is refused (like every other flag/mode mismatch in the same validation block) on modes that cannot redact, until those cards grow redacted(); the help text stops saying extract/verify only where six modes accept --record (P15H-13)"
    proof: a CLI-validation test per refused mode; mutate-the-pin recorded
  - id: X2
    claim: "write_transcript refuses to overwrite an existing transcript whose content differs unless forced, and both repair transcript directories are named defaults so the 0119 D5 near-miss cannot recur by omission"
    proof: the refusal test (differing content refused, identical content allowed); mutate-the-pin recorded
  - id: X3
    claim: "Every engine-free committed card gains a replay pin (verify + the current repair pair), so the drift class that let P15H-04 go unnoticed from P14-J until the review fails CI instead"
    proof: the new replay tests run green against the committed artifacts; mutate-the-pin recorded
  - id: X4
    claim: "eval/README.md tells the truth: the directory table matches ls eval/, the measured-today sentence matches the committed cards, and a replay-basis paragraph names which committed cards no longer replay from current disk (loop-on-fixtures-v1, repair-loop-v1) and why that loss is recorded rather than repaired (P15H-04)"
    proof: the rewritten sections quoted in the evidence beside an ls census
evidence: v2-p15r-j-eval-honesty.txt
```

## What this block is

The eval harness's honesty batch (`0122` D1). The theme is the repository's own
bar applied to its measurement tooling: a flag that silently does nothing
(P15H-02), a paid artifact any run can silently destroy (P15H-03 — realized
twice already), a reproducibility loss no document states (P15H-04), a
CI-proven guarantee that covers one arm of six (P15H-05), and a front-door
README that describes a corpus two releases old (P15H-12/13).

## Method

1. Re-run F1–F3; halt on drift. Read the six ledger entries whole.
2. Paid transcripts are DATA: nothing in this block re-records, replays-with-
   spend, or writes under eval/'s transcript or scorecard directories — the
   forbidden list enforces it; the replay pins read them only.
3. X1..X4 in order; mutate-the-pin on each new test.
4. Preflight; close.

## Halt conditions

- Any write under a transcript or scorecard directory.
- The overwrite guard wanting a card-format change (that re-stamps artifacts —
  declined at the gate; halt if the refusal cannot be done at the file layer).
- Two failed mechanical attempts at any step.
