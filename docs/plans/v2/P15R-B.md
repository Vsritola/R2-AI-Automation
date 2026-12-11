# P15R-B — job lifecycle honesty: leases that expire, cancels that survive a crash, a data dir that stays absolute, and a loop that can be interrupted

```yaml
block: P15R-B
lane: L2
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0116 D7", "0115 D1", "0011", "0032 D4"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [519, 730]   # P15C-01/05/07; P15-D's 0116 D7 confirmation
  backend/app/executor.py: [550, 840]
  backend/app/jobs.py: [1, 60]
  backend/app/repair/coordinator.py: [270, 300, 430, 470, 620, 690]
  backend/app/routes/generate.py: [600, 665]
  backend/tests/test_executor_recovery.py: all
write_set:
  - backend/app/executor.py
  - backend/app/jobs.py
  - backend/app/repair/coordinator.py
  - backend/app/routes/generate.py
  - backend/tests/test_executor_recovery.py
  - backend/tests/test_jobs.py
  - backend/tests/test_repair.py
  - docs/verification/evidence/v2-p15r-b-job-lifecycle.txt
forbidden:
  - backend/app/graph/
  - backend/app/parsers/
  - backend/app/llm/
  - contracts/
  - frontend/
  - scripts/
  - eval/
facts:
  - id: F1
    claim: "reclaim_expired_leases has exactly one caller, start(), and lease_next counts every running row toward the class caps without reading lease_expires_at"
    at: 3ceda9f
    rederive: 'grep -c -e "reclaim_expired_leases" backend/app/executor.py'
  - id: F2
    claim: "reclaim resets lease fields only and lease_next leases queued candidates without reading cancel_requested"
    at: 3ceda9f
    rederive: 'grep -n -e "cancel_requested" backend/app/executor.py'
  - id: F3
    claim: "resolve_data_dir returns Path(override) verbatim with no absoluteness check, against its own docstring"
    at: 3ceda9f
    rederive: 'grep -n -e "return Path(override)" backend/app/jobs.py'
  - id: F4
    claim: "run_repair_loop takes no context and the one live checkpoint sits before the loop, so a loop-on generation runs its agent calls with no cooperative cancellation point (0116 D7)"
    at: 3ceda9f
    rederive: 'grep -c -e "checkpoint" backend/app/repair/coordinator.py'
exit:
  - id: X1
    claim: "A running row whose lease has expired stops counting toward its class cap (or is re-leased): a kill-then-restart inside the lease window no longer starves the write lane for the process lifetime (P15C-01)"
    proof: a test restarts an executor within the lease window against a stranded running row and asserts a new job of the same class leases; mutate-the-pin recorded
  - id: X2
    claim: "A cancelled-then-crashed job does not do fresh work on recovery: reclaim transitions a flagged row to cancelled, or run() checks the flag before dispatching (P15C-05)"
    proof: a test constructs the reclaimed-with-flag state and asserts no handler runs; mutate-the-pin recorded
  - id: X3
    claim: "A relative AUTOMATIONAI_DATA_DIR is refused or resolved to an absolute path, making resolve_data_dir's docstring true (P15C-07)"
    proof: test_jobs.py gains the relative-override case; mutate-the-pin recorded
  - id: X4
    claim: "run_repair_loop accepts a context kwarg threaded from generate_task and calls checkpoint() at each iteration boundary, so a mid-loop cancel lands within one iteration instead of after hours (0116 D7); a cancel before iteration 0 still stores nothing, and CancelledError still propagates"
    proof: a test cancels between iterations and asserts the loop stops at the boundary; mutate-the-pin recorded
evidence: v2-p15r-b-job-lifecycle.txt
```

## What this block is

Four lifecycle holes with one theme — the machine's bookkeeping outliving the
truth (`0122` D1): P15C-01's zombie leases, P15C-05's forgotten cancel flag,
P15C-07's relative data dir, and `0116` D7's uninterruptible repair loop, whose
window `0115` D1 put at `7200 + 4NT` seconds.

## Method

1. Re-run F1–F4; halt on drift. Read the ledger entries and `0116` D7 whole.
2. X1 and X2 land in `executor.py` together (same census, same reclaim); X3 in
   `jobs.py`; X4 threads one kwarg from `generate_task` into the loop and adds
   `await ctx.checkpoint()` at the iteration boundary — the exact seam `0116`
   D7 names. Preserve: `_write_result` ordering, the `_NoProgress` default for
   test callers, and `mark_loop_started`'s witness semantics.
3. Narrow test scope while working; the full suite runs in preflight. Close.

## Halt conditions

- Any change to the Job wire envelope or a route's declared statuses.
- The X4 thread requiring more than the context kwarg + checkpoint calls
  (e.g. a new store field) — that is a design change, halt and record.
- Two failed mechanical attempts at any step.
