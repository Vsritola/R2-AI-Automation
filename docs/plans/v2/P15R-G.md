# P15R-G — engine and verify observability: a crash is not a verdict, and an absorbed failure leaves a trace

```yaml
block: P15R-G
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0110 D3", "0109 D6", "0108 D2", "0032 D4"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [1342, 1400, 1534, 1646]  # P15F-02/03/11/15; P15L-01 at 2570
  backend/app/verification/engine.py: [190, 210, 380, 410]
  backend/app/verification/engine_binary.py: all
  backend/app/verification/store.py: all
  backend/app/routes/verify.py: [700, 800, 980, 1000]
  backend/tests/test_engine_run.py: [100, 200]
  backend/tests/test_verify_route.py: [1080, 1110]
write_set:
  - backend/app/verification/engine.py
  - backend/app/verification/engine_binary.py
  - backend/app/verification/store.py
  - backend/app/routes/verify.py
  - backend/app/ui/app.js
  - backend/tests/test_engine_run.py
  - backend/tests/test_verify_route.py
  - backend/tests/test_ui_generate.py
  - docs/verification/evidence/v2-p15r-g-engine-observability.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/verification/smv.py
  - backend/app/verification/subset.py
  - backend/app/requirements/
  - contracts/
  - frontend/
  - scripts/
facts:
  - id: F1
    claim: "run_property binds the child's exit code to _returncode and never consults it (P15F-02)"
    at: 3ceda9f
    rederive: 'grep -n -e "_returncode, stdout, stderr = completed" backend/app/verification/engine.py'
  - id: F2
    claim: "the EngineOutputError arm is a bare continue — no log, no item mark — and neither absorb arm is tested (P15F-03, P15F-11)"
    at: 3ceda9f
    rederive: 'grep -n -e "except EngineOutputError" backend/app/routes/verify.py'
  - id: F3
    claim: "write_report writes directly (no tmp+replace) and the result route names only FileNotFoundError (P15F-15)"
    at: 3ceda9f
    rederive: 'grep -n -e "path.write_text(document" backend/app/verification/store.py'
  - id: F4
    claim: "engine_binary.py's docstring still claims provider.py is the only spawn site, false since P14-F (P15L-01; 0109 D1 predicted it)"
    at: 3ceda9f
    rederive: 'grep -c -e "the only place the backend starts a child process" backend/app/verification/engine_binary.py'
exit:
  - id: X1
    claim: "A parsed verdict beside a non-zero exit is not reported as that verdict: the run raises EngineOutputError (or records the abnormal exit on the outcome) — the false-'proved' crash case P15F-02 probed is closed"
    proof: a parse-level test drives the verdict-then-fatal transcript with returncode 1; mutate-the-pin recorded
  - id: X2
    claim: "The EngineOutputError absorb becomes visible: a log line carrying .output plus a sentence on the item's EXISTING notes field (no schema movement — notes is already on the wire); the verdict rule itself stays 0108 D2's. Both absorb arms gain route tests, including EngineUnavailable's break-after-k semantics (P15F-11)"
    proof: two new tests in test_verify_route.py; mutate-the-pin recorded
  - id: X3
    claim: "write_report goes tmp+os.replace like its siblings, and an unreadable stored report answers the result route with a named refusal instead of a bare 500; the new code gets its ERROR_HELP sentence and the app.js census pin moves 59 to 60 in the same commit"
    proof: store test + route test for the torn-file case; the census pin edit; mutate-the-pin recorded
  - id: X4
    claim: "engine_binary.py's census clause is corrected (two spawn sites, provider.py and engine.py, this module still neither)"
    proof: the corrected docstring quoted; F4's grep flips to zero matches, exit 1
evidence: v2-p15r-g-engine-observability.txt
```

## What this block is

The engine's honesty batch (`0122` D1): P15F-02 (exit code never consulted —
narrow but in the false-"proved" class), P15F-03 (a translator failure on legal
input invisible end to end — the P15E-12 blink-idiom chain), P15F-11 (both
absorb arms untested), P15F-15 (the one non-atomic store in its family), and
P15L-01's false spawn census.

## Method

1. Re-run F1–F4; halt on drift. Read the five ledger entries whole.
2. X1 in `engine.py` (the parse boundary); X2 at the route's absorb arm —
   `notes` is an existing wire field, so writing a sentence into it moves no
   schema; verify with the envelope freeze pins. X3 in `store.py` + the route's
   reader + the one-line ERROR_HELP addition. X4 is one clause.
3. Mutate-the-pin on every new test. Narrow scope while working; preflight runs
   the suite.
4. Preflight; close.

## Halt conditions

- Any schema or declared-status movement (P15R-H owns the opening; this block
  touches behavior and prose only).
- The X2 note wanting a new wire field — halt; the notes field is the boundary.
- Two failed mechanical attempts at any step.
