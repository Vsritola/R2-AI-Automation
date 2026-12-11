# P15R-K — tests hygiene: DEF-60 closed, two pins that pin something, and marks that cannot be misspelled

```yaml
block: P15R-K
lane: L4
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0122 D6", "0117 D9"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1585, 1620, 2355, 2425]  # P15F-14; P15J-01/02/04/07/09
  backend/tests/test_engine_run.py: [850, 910]
  backend/tests/test_repair.py: [1920, 1960, 1995, 2010]
  backend/tests/test_eval_task.py: [165, 180]
  backend/pyproject.toml: all
  MILESTONE_2_MASTER_OUTLINE.md: [96, 97]
write_set:
  - backend/tests/test_engine_run.py
  - backend/tests/test_repair.py
  - backend/tests/test_eval_task.py
  - backend/pyproject.toml
  - MILESTONE_2_MASTER_OUTLINE.md
  - docs/verification/evidence/v2-p15r-k-tests-hygiene.txt
forbidden:
  - backend/app/
  - contracts/
  - frontend/
  - scripts/
  - eval/
facts:
  - id: F1
    claim: "pinned_engine_root is module-scoped (one shared NuSMV.exe copy) and the tamper test rewrites those bytes in place — the DEF-60 sharing mechanism (P15J-09, P15F-14)"
    at: 3ceda9f
    rederive: 'grep -n -e "tmp_path_factory.mktemp" backend/tests/test_engine_run.py'
  - id: F2
    claim: "the two test_repair.py meta-pins assert nothing falsifiable: __defaults__ is None for a keyword-only signature, and the two-call-sites pin guards only non-emptiness (P15J-01, P15J-02)"
    at: 3ceda9f
    rederive: 'grep -n -e "__defaults__ is None" backend/tests/test_repair.py'
  - id: F3
    claim: "pyproject's pytest options carry pythonpath only — no strict markers, no filterwarnings — and one file write is locale-dependent (P15J-04, P15J-07)"
    at: 3ceda9f
    rederive: 'grep -c -e "strict-markers" backend/pyproject.toml'
exit:
  - id: X1
    claim: "The tamper test uses its own function-scoped copy of the binary, and its writes (plus the fixture's copy2) retry PermissionError with short bounded backoff — DEF-60's candidate fix, exactly as the register's owner line names it. On green preflight runs the register entry flips to closed citing this block (pre-approved at 0122 D6)"
    proof: the reworked fixture/test quoted; preflight green; the register Status line
  - id: X2
    claim: "P15J-01 re-pins on __kwdefaults__ content (clock=time.monotonic named), and P15J-02 asserts len(seen) == 2 so the pin covers both call sites 0117 D9 names"
    proof: both edited tests; mutate-the-pin recorded for each
  - id: X3
    claim: "--strict-markers plus a filterwarnings error for unhandled-coroutine warnings land in pyproject: a typo'd async mark becomes a loud failure, never a silent skip (the anyio-trap class); the suite stays green (the marks census measured 131/131 attached)"
    proof: the pyproject diff + a deliberate-typo scratch run showing the loud failure; suite green in preflight
  - id: X4
    claim: "test_eval_task.py's one unpinned write_text gains encoding=utf-8 (P15J-07)"
    proof: the one-line diff quoted
evidence: v2-p15r-k-tests-hygiene.txt
```

## What this block is

The tests-only batch (`0122` D1): the DEF-60 fix (diagnosed at P15F-14/P15J-09 —
AV/indexer contention on a shared, freshly-written executable), the two
meta-pins in test_repair.py that pass unconditionally, and the two one-line
hardenings the P15-J census showed cost nothing today.

## Method

1. Re-run F1–F3; halt on drift. Read the five ledger entries and the DEF-60
   register entry whole.
2. X1 first. X3 strengthens a gate: that is this block's PURPOSE, decided at
   the 0122 gate — the never-weaken rule is about weakening; run the full
   suite locally before preflight to prove no hidden skip was masking a red.
3. Mutate-the-pin on X2's two re-pins. Register edit last, only after preflight
   is green.
4. Preflight; close.

## Halt conditions

- The strict-markers flip surfacing a real silent skip: that is a finding, not
  a fix-in-flight — record it and halt if it cannot be attached correctly.
- Any product-surface edit.
- Two failed mechanical attempts at any step.
