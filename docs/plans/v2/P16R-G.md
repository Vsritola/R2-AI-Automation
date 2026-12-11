# P16R-G — one execution per approval: a controller-writing run is never re-run without a person, and a shutdown closes the row it interrupted

```yaml
block: P16R-G
lane: L4                  # backend/app/executor.py; serial. app.js is ONE ERROR_HELP entry (L2 by the board's legend) -- NOT to run beside P16R-I, which writes the same file
dep: [P16-M]
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (the run executor's runner, run-block section 5)
records: ["0161 D1", "0161 D8", "0161 D18", "0161 D22", "0144 (the six-refusal order, :461-464)", "0011", "0130 D4", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 1165, 1337]   # the answered sheet; the P16-M5 section whole (P16M5-01 and its probe D; P16M5-03's rider)
  backend/app/executor.py: all
  backend/app/sitl/run.py: [15, 25, 1020, 1110]                 # the DeployRefused wrapper P16M5-03's rider cites (:19-22); sitl_run_task's arms, where attempt would be read
  backend/app/main.py: [195, 235]                              # the registry: sitl_run at :204-209 is READ, and :226-228 says ten of ten are READ but for ingest
  backend/tests/test_executor_recovery.py: all
  backend/tests/test_executor_queue.py: all
  backend/tests/test_executor_contract.py: [1, 60, 150, 272]   # :155-167 is the six-code set pin the new code and ERR_JOB_FAILED both move -- and :167 requires the ERR_JOB_ prefix
  backend/tests/test_sitl_run.py: [190, 215, 405, 425]         # class Ctx :197 with self.attempt = 1 at :206, and drive() at :408-412 -- the fake context guard one meets. [1180,1260] read engine cycle-clock tests
  backend/tests/test_ui_generate.py: [40, 62, 370, 420]        # CODE_LITERAL :45, _backend_codes :56-61, the 113 census :377, every-code-has-a-sentence :388
  backend/tests/test_ui_sitl_replay.py: [1255, 1290]           # THE SECOND CENSUS: len(keys) == 113 at :1282, keys == backend_codes at :1283
write_set:
  - backend/app/executor.py
  - backend/app/main.py
  - backend/app/sitl/run.py
  - backend/app/ui/app.js
  - backend/tests/test_executor_recovery.py
  - backend/tests/test_executor_queue.py
  - backend/tests/test_executor_contract.py
  - backend/tests/test_sitl_run.py
  - backend/tests/test_ui_generate.py       # the backend ERR_ census at :377 moves +1
  - backend/tests/test_ui_sitl_replay.py    # the ERROR_HELP census at :1282 moves +1 with it
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-g-one-execution-per-approval.txt
forbidden:
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/sitl/case_store.py
  - backend/app/routes/
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "stop() cancels each still-pending task at :867 (the other three task.cancel() hits are the renewal and worker wrappers, which are also where the module's CancelledError mentions live); no terminal write follows a cancelled handler task, so an interrupted run keeps state=running with a live lease that this process never revisits (P16M5-01)"
    at: 64e5148
    rederive: 'grep -n -e "task.cancel()" backend/app/executor.py'
  - id: F2
    claim: "the run task never reads its attempt counter: the token attempt occurs zero times in run.py, so the requeue after lease expiry runs the handler again from its first case (the passing form of the absence check is zero with exit 1)"
    at: 64e5148
    rederive: 'grep -c -e "attempt" backend/app/sitl/run.py'
  - id: F3
    claim: "sitl_run is registered READ like nine of the ten tasks (ingest is the only WRITE, main.py:226-228), so nothing in the registry marks it as one whose second execution is a controller write"
    at: 64e5148
    rederive: 'grep -n -A2 -e "sitl.sitl_run_task," backend/app/main.py'
exit:
  - id: X1
    claim: "0161 D8 (answer 7, 'Never re-run without a person, and close the row at shutdown'), guard one: a controller-writing run whose attempt is greater than one is refused before its first case with its own error code (a task-level attribute or the registry marks which tasks are one-execution; sitl_run is), the row ends failed with that code, and the code joins the page's ERROR_HELP census"
    proof: test_executor_recovery.py re-creates probe D's shape (a running row, a dead owner, an expired lease, no cancel flag) and asserts start() yields failed with the code and handler-runs=0 for the second attempt. The code MUST be `ERR_JOB_`-prefixed: test_executor_contract.py:167 asserts it of every member of JOB_ERROR_CODES, and :155-166 is the exact six-code set it joins. Both exact code censuses then move +1 — test_ui_generate.py:377 and test_ui_sitl_replay.py:1282 — sentence into ERROR_HELP first, watch each pin fire, then move each number, amending and never weakening; mutate-the-pin recorded for each
  - id: X2
    claim: "Guard two: a graceful stop() writes the interrupted run to a terminal failed state at once (a CancelledError arm in run(), the lease released, cancel_requested honoured), so no half-done row waits in the queue; a crash still leaves the row, and guard one catches it at the next start. run() IS THE ONE PATH FOR ALL TEN REGISTERED TASKS, so the arm cannot be narrow by accident: the record (X4) states which it is -- (a) every task closes failed at a graceful stop, a shutdown being not a crash, or (b) only tasks the registry marks one-execution -- and either way reclaim-and-retry after a CRASH stays as it is, pinned by test_executor_recovery.py:192 test_reclaim_returns_expired_lease_to_queued_below_max_attempts, which must still pass unchanged"
    proof: test_executor_queue.py stops the executor mid-handler and asserts the row is terminal before stop() returns; test_executor_recovery.py:192 asserted green unchanged; mutate-the-pin recorded
  - id: X3
    claim: "P16M5-03's rider: the executor's APIException arm answers the exception's own code and ERR_JOB_FAILED is in the declared set only where a generic failure is meant; the P16R-A connect fix's code reaches the job row unchanged"
    proof: the behaviour pin goes in **test_executor_queue.py** (or test_executor_recovery.py) — test_executor_contract.py's own header says it tests *only what exists at Wave 1 Block C: pure data and pure helpers*, imports no JobStore or JobExecutor and carries no anyio mark, so a handler-driven row cannot be built there. test_executor_contract.py:155-167 is amended instead, for ERR_JOB_FAILED and the new code; mutate-the-pin recorded for both halves
  - id: X4
    claim: "The decision record (0020 D6) quotes 0161 D8 and answer 7 verbatim, names the registry marking and the two arms, ANSWERS X2's (a)-or-(b) fork in its own words, states what a crash still leaves (a row guard one refuses at the next start), and says where the new job-row code is declared — either handed to P16R-O for Job.error.code, or stated to sit outside 0161 D17 with P16M5-09's census (all eight job-row codes appear nowhere in openapi.json) as the reason. There is no *0144 D4 one-execution-per-approval sentence* to make true: 0144 D4 is the requirements-digest decision, and the phrase is P16M5-01's own inference from 0144:461-464's six-refusal order — cite it that way"
    proof: the record's path and decision list in the evidence
evidence: v2-p16r-g-one-execution-per-approval.txt
```

## What this block is

`P15C-01`'s zombie, one release later, with a producer that writes a PLC. `0144`'s six refusals
(`0144:461-464`, item 4 of the order list — **not** a decision of its own) presuppose one
execution per approval; this row makes it true with the two guards the gate chose (answer 7).

## Method

1. Re-run F1–F3; halt on drift. Read the `P16-M5` section whole. `probe_spine.py` is **not in
   the evidence** — only its stdout and digest are. It is at
   `C:/Users/maddv/AppData/Local/Temp/claude/C--Users-maddv-Projects-R2-AI/20438659-baee-4fda-9f13-6eac8b8b10eb/scratchpad/probe_spine.py`,
   named at evidence `:152` with SHA-256 `51f642e7…0371` (still matching, 459 lines, on
   2026-09-06). Verify the digest, then run probe D and watch handler-runs reach 2. **If it is
   gone**, re-create D from `FINDINGS.md:1208`: a running row, a live lease, a dead owner;
   expire the lease; `start()`; expect `state=succeeded attempt=2 handler-runs=1`. Either way
   this is a baseline read, not a fix attempt — the two-attempt budget does not run on it.
2. Record first (X4). Then guard one (X1), guard two (X2), the rider (X3), mutating each pin.
3. Narrow scope: `pytest backend/tests/test_executor_recovery.py backend/tests/test_executor_queue.py
   backend/tests/test_executor_contract.py backend/tests/test_sitl_run.py
   backend/tests/test_ui_generate.py backend/tests/test_ui_sitl_replay.py -q` to a file. The
   last two are the two census modules **by name** — six modules read `ERROR_HELP` and only
   these two hold an exact count. Preflight; close.

## Budget

`0161` D18. Estimate ~115k (reading ~40k: `executor.py` 40 kB, the two executor test modules
28 kB, `FINDINGS.md` [71,400] 47 kB and [1165,1337] 29 kB, plus the windows — about 159 kB).
**Below** the 200k target, not inside the band; that is a floor, not a ceiling, and no split
is owed.

## Halt conditions

- The registry marking needs a change to the job envelope or the `Job` schema (a contract
  edit: row E's opening or a record, not this row).
- `0161` is absent from `docs/decisions/`, or its D8/D18/D22 text differs from what this brief
  quotes. Assert it at step 1, before any edit.
- A new code that is not `ERR_JOB_`-prefixed (`test_executor_contract.py:167`).
- Two failed mechanical attempts at any step (no elevation sentence: Fable 5).

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **Two exact code censuses move, not one**: `test_ui_generate.py:377` (`ERR_` literals under
  `backend/app/**/*.py`) and `test_ui_sitl_replay.py:1282` (the `ERROR_HELP` keys), with
  `keys == backend_codes` at `:1283`. `grep -rn "== 113" backend/tests/*.py` returns those two lines
  and nothing else; an independent count with the test's own regex returns 113 today.
- **`0144` D4 is *the requirements digest is narrowed, then compared, and a mismatch refuses***
  (`:234`). The six-refusal order is `:461-464`, item 4 of a list, and the words *one execution per
  approval* are `P16M5-01`'s Expected (`FINDINGS.md:1206`), not `0144`'s. The old X4 sent the session
  hunting a sentence that does not exist.
- **`test_executor_contract.py` cannot host X3's pin.** Its header says it tests *only what exists at
  Wave 1 Block C — pure data and pure helpers*; it imports no `JobStore`/`JobExecutor` and has no
  anyio mark. Its `:155-167` six-code set pin IS moved by this row, and `:167` forces the `ERR_JOB_`
  prefix. `ERR_JOB_FAILED` is **not** in that set today.
- **`run()`'s arms at HEAD are `JobCancelled`, `LeaseLost`, `ExecutorError`, `Exception`** — no
  top-level `CancelledError` arm, exactly as `P16M5-01` says. And `run()` is the single path for all
  ten registered tasks (`main.py:204-209`, `:226-228`: ten of ten READ but for ingest), which is why
  X2's arm needs the record to say how wide it is.
- **`probe_spine.py` verified present and unchanged**: sha256
  `51f642e79f97d787d93f8d3ff612de889874e24081df7d75af1591df170d0371`, identical to the digest at
  `v2-p16m5-review-spine-contract.txt:149`.
- **`docs/plans/v2/P16R-G.md` is tracked and LF-only (CR=0) before and after this edit.**
