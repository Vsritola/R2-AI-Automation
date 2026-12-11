# P16R-A — the controller-write path, executor half: one read feeds both approval decisions, every value is checked the way the wire checks it, and the prose says what the code does

```yaml
block: P16R-A
lane: L4                  # backend/app/sitl/**, routes/sitl.py, one read-only query on jobs.py, the ERROR_HELP entry in app.js and the two census tests; serial
dep: [P16-M]
autonomy: ping            # PushNotification at close and at halt (0085 D6)
model: fable-5            # 0161 D22: safety-critical row (the run executor and the interlock, run-block section 5); the answer-1 option text said the safety rows run on Fable
records: ["0161 D1", "0161 D9", "0161 D18", "0161 D22", "0144 D2", "0144 D4", "0144 D7", "0145 SO2", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 403, 624]   # the answered sheet, then the P16-M1 section whole -- it runs 403 (its heading) to 624 (the Coverage paragraph's last line); P16-M2 opens at 625
  backend/app/sitl/run.py: all
  backend/app/sitl/run_store.py: all
  backend/app/sitl/case_store.py: all
  backend/app/sitl/interlock.py: all
  backend/app/routes/sitl.py: [640, 730, 1020, 1060]          # _refuse_unreachable_or_stopped's docstring (def :695, the C5 sentence at :711-712); POST /sitl/cases
  backend/app/jobs.py: all                                     # JobStore: the D9 query lands here, and get_job/get_job_async at :228-249 is the pairing shape to copy
  backend/app/ui/app.js: [385, 420, 860, 910]                  # var ERROR_HELP = { at :385; the ERR_SITL_CASES_ entries at :864-905 -- written but never read
  backend/app/sitl/deploy.py: [1, 40]
  backend/app/executor.py: [655, 690]                          # the arms P16M5-03 lands beside (read only; the executor is P16R-G's)
  backend/tests/test_sitl_run.py: all
  backend/tests/test_sitl_run_route.py: all
  backend/tests/test_sitl_cases_route.py: [1, 250]             # [1,120] stopped before every fixture the route pin needs: cases_env :126-168, client :171-176 (it ENTERS the lifespan, so the executor is live and would lease a queued row -- that is why the pin needs an unleaseable one), the helpers to :249
  backend/tests/test_ui_generate.py: [40, 62, 370, 420]        # CODE_LITERAL :45, _backend_codes :56-61, the 113 census :377, every-code-has-a-sentence :388, every-sentence-matches-a-code :402
  backend/tests/test_ui_sitl_replay.py: [1255, 1290]           # THE SECOND CENSUS: len(keys) == 113 at :1282 and keys == backend_codes at :1283
  docs/decisions/0144-p16-gs-gate-a-run-executes-only-approved-cases-the-deploy-inventory-bounds-it-every-value-is-checked-before-the-first-write-and-opus-executes.md: all
write_set:
  - backend/app/sitl/run.py
  - backend/app/sitl/run_store.py
  - backend/app/jobs.py                     # ONE read-only query, named in X1; nothing else in this file
  - backend/app/sitl/case_store.py
  - backend/app/sitl/interlock.py
  - backend/app/sitl/deploy.py
  - backend/app/routes/sitl.py
  - backend/app/ui/app.js
  - backend/tests/test_sitl_run.py
  - backend/tests/test_sitl_run_route.py
  - backend/tests/test_sitl_cases_route.py
  - backend/tests/test_sitl_deploy.py       # ONE line, added in flight at execution under section 6.4: the `foreign` sitl_run fixture row at :1431 driven terminal (see the section appended below)
  - backend/tests/test_jobs.py              # the new query's own pin
  - backend/tests/test_ui_generate.py       # the backend ERR_ census at :377 moves +1
  - backend/tests/test_ui_sitl_replay.py    # the ERROR_HELP census at :1282 moves +1 with it
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-a-executor-half.txt
forbidden:
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "the requirements-digest refusal reads the case document a second time, unchecked for approval: approved_or_refuse runs at run.py:1050 and the digest is read again two lines later (C17, P16M1-01)"
    at: 64e5148
    rederive: 'grep -n -e "await run_in_threadpool(approved_or_refuse, payload.cases)" backend/app/sitl/run.py'
  - id: F2
    claim: "check_value measures a STRING with errors=replace, so a character outside windows-1252 passes the length check and reaches the PLC as a question mark (C39's run half, P16M1-02)"
    at: 64e5148
    rederive: 'grep -n -e "errors=\"replace\"" backend/app/sitl/run.py'
  - id: F3
    claim: "three except arms in run.py name AdsClientError alone (:695, :703, :1085); the connect's is :1085, so an OSError on a refused connection falls to the executor's generic arm and answers ERR_JOB_FAILED instead of the contracted code (C27, P16M1-06)"
    at: 64e5148
    rederive: 'grep -n -e "except AdsClientError as exc:" backend/app/sitl/run.py'
  - id: F4
    claim: "POST /sitl/cases writes the reviewed set on the event loop with no read of the job store, so a replacement is accepted while a sitl_run row is queued or running (C17's route half, P16M4-06)"
    at: 64e5148
    rederive: 'grep -n -e "case_store.write_reviewed(request)" backend/app/routes/sitl.py'
  - id: F5
    claim: "the os.replace pin is a substring search over the module's source text, so a direct write with no replace keeps the test green (C36, P16M1-10)"
    at: 64e5148
    rederive: 'grep -n -e "assert \"os.replace\" in RUN_STORE_MODULE.read_text" backend/tests/test_sitl_run.py'
exit:
  - id: X1
    claim: "One read feeds both approval decisions: approved_or_refuse returns the approved set it checked and the run uses that object for the digest and the batch; a draft landing between the two former reads cannot carry a stale digest past approval (C17). The route half (0161 D9, answer 8): POST /sitl/cases answers a NEW refusal code, at HTTP 422, while any sitl_run row is queued or running, naming the run. THE MECHANISM, named here because run.py:264-271 says to halt rather than decide it in flight: one read-only query on JobStore -- active_job_ids(job_type) -> the ids of rows whose type is job_type and whose state is queued or running, plus the _async sibling on get_job_async's exact shape (:245-249: take read_semaphore, delegate to the sync one). It is reachable because the row the route needs carries type == SITL_RUN_TASK_NAME == 'sitl_run' (routes/sitl.py:178/:182/:935). _HELD_TARGETS does NOT satisfy D9: it is claimed at run.py:1047, inside the task and after the lease, so it sees running runs and never queued ones. The new code gets its ERROR_HELP sentence in app.js and BOTH code censuses move by exactly +1"
    proof: test_sitl_run.py forces the interleaving P16M1-01's repro_unit forced and asserts the refusal; test_sitl_cases_route.py posts a set with an unleaseable running row present (the P16M1-12 fixture shape, cancelled inside the test) and asserts the refusal code and its 422; test_jobs.py pins active_job_ids over one row per state; test_ui_generate.py:377 and test_ui_sitl_replay.py:1282 each move 113 -> 114 by amendment, never weakening, each message naming this row's +1; mutate-the-pin for each (restore the second read; drop the job-store check; delete the ERROR_HELP sentence) recorded with SHAs
  - id: X2
    claim: "A STRING value outside windows-1252 is refused at check_value with ERR_SITL_RUN_VALUE_TYPE (strict encode); a BOOL or STRING expectation carrying a tolerance is refused in check_batch AFTER resolve_types with ERR_SITL_RUN_VALUE_TYPE, writing nothing (or the no-tolerance == arm is the only arm for a non-numeric reading) -- NOT at approval, because SitlExpectation carries no type (cases.py:128-132: var, expected_value, tolerance, within_ms) and approved_or_refuse runs at run.py:1050 where no type is known; the first type is resolve_types at :1069, one line before check_batch at :1070; and the codec's struct.error/OverflowError are caught per case so one bad value fails one case, not the batch (C39, C25, C21)"
    proof: three new tests in test_sitl_run.py, each mutate-the-pin recorded
  - id: X3
    claim: "OSError is caught beside AdsClientError at the connect and answers the contracted code (C27); the refusal-order test has a stage per refusal the docstring numbers (C8 with C30); wait_cycles(0) is pinned by counting wire.frames either side (C40); the os.replace pin asserts an ast.Call inside write_run (C36); the pragma at run.py:856 names the model validator as its reason or is removed (C31)"
    proof: the four tests, each mutate-the-pin recorded; the pragma line quoted before and after
  - id: X4
    claim: "The prose is true: run.py's refusal docstring and the _HELD_TARGETS comment describe the order the code takes (C30); routes/sitl.py:711 counts its callers correctly (C5); case_store.py:31/:246, interlock.py:39 and deploy.py:17 stop naming P16-G as future work (0145 SO2); interlock.py:13 says three call sites; run_store.py:13 says eight producers"
    proof: each line quoted before and after in the evidence. The pin is SIX single-line greps, each exit 0 before and exit 1 after, NOT a 'future work' grep -- that phrase is in none of the four modules and already exits 1 at HEAD, so it cannot tell the fixed tree from the unfixed one. The six, each measured to hit exactly once today: case_store.py 'no caller in this' (:31), case_store.py 'caller until' (:246), interlock.py 'no executor (' (:39), deploy.py 'controller write is' (:17), interlock.py 'the two call sites are in' (:13), run_store.py 'says **seven**' (:13). Three of those sentences WRAP across source lines, so the full phrase never matches a one-line grep -- use the fragments as written. interlock.py:313 also names P16-G and is TRUE: it stays, so a bare P16-G grep is the wrong pin too
  - id: X5
    claim: "The decision record for this row (0020 D6: the run executor and the interlock are run-block section 5 surfaces) names every behaviour change above, quotes 0161 D9 verbatim, and states the C19 correction 0161 D23 records (signed zero: the two sentences overstate the closure; the hazard is negligible and no code changes)"
    proof: the record's path and its decision list in the evidence
evidence: v2-p16r-a-executor-half.txt
```

## What this block is

The first row of the 4.0.0 fix wave (`0161` D1): six of the nineteen confirmed defects on the
path where the tool writes a real controller, plus the tests and prose the `P16-M1` review found
beside them. Everything here is on `run-block` section 5's list; the row takes its own record
before the first edit lands, on `0144`'s shape.

## Method

1. Re-run F1–F5; halt on drift. Read the `P16-M1` section whole (`FINDINGS.md` 403-624) and
   the eighteen entries' probes. `repro_unit.py` is **not in the evidence** — the evidence
   holds its output and its digest only. It is at
   `C:/Users/maddv/AppData/Local/Temp/claude/C--Users-maddv-Projects-R2-AI/764604c5-ac21-4fd6-bb1a-250c71eeae70/scratchpad/repro_unit.py`,
   named with its SHA-256 at evidence §2 (`54cd2f26…07b3`, still matching and 20614 bytes on
   2026-09-06). Verify the digest, then run it under `.venv/Scripts/python.exe` with
   `PYTHONPATH=<repo>` and `AUTOMATIONAI_DATA_DIR` redirected. **If it is gone, the step is to
   re-read section 3 of the evidence** — it is not a fix attempt and the two-attempt budget
   does not run on it.
2. Write the decision record first (X5). It names the one-read shape for C17, the strict-encode
   refusal, the tolerance rule, the per-case codec catch, the connect arm, and `0161` D9's route
   refusal with its code name; quote `0161` D9 and answer 8 verbatim.
3. Fix in this order, one test per fix, mutate-the-pin after each: C17 executor half (X1),
   C39/C25/C21 (X2), C27 and the four test fixes (X3), the route refusal (X1's second half,
   with the `app.js` census sentence), then the prose (X4).
4. Narrow scope: `pytest backend/tests/test_sitl_run.py backend/tests/test_sitl_run_route.py
   backend/tests/test_sitl_cases_route.py backend/tests/test_jobs.py
   backend/tests/test_ui_generate.py backend/tests/test_ui_sitl_replay.py`. The last two are
   the two census modules **by name** — six test modules read `ERROR_HELP` and only these two
   hold an exact count. Output to a file, tail into context.
5. Preflight; close. The `0161` verdict rides out with this row's push if it is still local.

## Budget

`0161` D18: target 200k, ceiling 300k. Estimate ~216k (reading ~78k: `run.py` whole 49 kB,
the three sibling modules 37 kB, `test_sitl_run.py` whole 69 kB, `0144` whole, the ledger
section, targeted reads of `routes/sitl.py`; x2.2 plus 45k), the wave's largest, inside the
band. If the ceiling approaches with X4's prose unfixed, close with X1–X3 landed and X4
forward-appended to `P16R-N` as a carried-in fact — X1–X3 are the safety half and never split.

## Halt conditions

- Any fix that needs `ams.py`, `ads_client.py` or `executor.py` (rows B and G) or a contract
  edit (row E's opening declares this row's code; this row does not open the contract).
- **Any status but 422 for the D9 refusal.** `POST /sitl/cases` declares exactly
  `200, 401, 422, 500` in the frozen document. A `400` would have to be added to
  `test_envelope_freeze.py`'s `with_400` **exact set** (:873-883, eight operations, and
  `/sitl/cases` is not one) and to `contracts/openapi.json`; a `409` likewise. Both files are
  outside this write_set, and row E — which opens the contract — depends on THIS row.
- **A second public method on `JobStore`.** X1 names one query (with its `_async` sibling in
  the module's own pairing shape). Anything beyond it is the surface `run.py:264-271` says to
  halt over, and the record cannot cover what the brief did not name.
- A refusal code name that collides with an existing code
  (`grep -rn --include=*.py ERR_SITL_CASES backend/` — `--include` keeps a stale `.pyc` from
  answering for a code the tree no longer holds).
- Two failed mechanical attempts at any step; the halt carries no elevation sentence — this
  row already runs on Fable 5.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The D9 refusal had no reachable mechanism and now has exactly one.** `JobStore`'s public
  surface is `db_path, create_job, create_job_async, get_job, get_job_async, get_request_payload,
  get_request_payload_async, update_job, update_job_async` — no list, no state query — and the only
  two `FROM jobs` reads in the module are `WHERE id = ?` (:230, :266). `routes/jobs.py` serves only
  `GET /jobs/{job_id}` and `POST /jobs/{job_id}/cancel`. The executor's queue lives in the **same
  `jobs` table** (`executor.py:_apply_queue_columns` ALTERs it), so `JobStore`'s own `state` column
  already carries `queued | running | succeeded | failed | cancelled` (`JobModel`, `jobs.py:62`) and
  the query needs nothing from `executor.py`, which this row forbids.
- **Both code censuses are exact counts of 113, and the review named only one.**
  `test_ui_generate.py:377` counts `ERR_` string literals under `backend/app/**/*.py`
  (`CODE_LITERAL = re.compile(r'"(ERR_[A-Z_]+)"')`, `_backend_codes` rglobs); an independent
  re-derivation with that exact regex returns **113**. `test_ui_sitl_replay.py:1282` counts the
  `ERROR_HELP` keys in `app.js` — also **113** — and `:1283` asserts `keys == backend_codes`, so a
  code with no sentence fails there too. `grep -rn "== 113" backend/tests/*.py` returns those two
  lines and nothing else. A third pin at `:1284` counts the `ERR_REPLAY_` codes (20) and moves only
  for a code named `ERR_REPLAY_*` — this row's is not.
- **422 is the only status this row can answer.** `POST /sitl/cases` in `contracts/openapi.json`
  declares `200, 401, 422, 500`; `POST /sitl/run` declares a `400` and `/sitl/cases` does not.
- **`repro_unit.py` verified present and unchanged**: `sha256sum` returns
  `54cd2f260e6812dccab5316b6536e5a24f9bdbc8d1e7cf2ad8d224f6989607b3`, byte-identical to the digest
  the `P16-M1` evidence recorded at §2.
- **X4's old pin passed before the fix.** `grep -n -i "future work"` over the four modules exits 1
  at HEAD with no output — the same result it would give after the fix. The replacement fragments
  are measured above; three of the six sentences wrap across source lines, which is why the pin
  greps fragments and not the phrases the ledger quotes.
- **`docs/plans/v2/P16R-A.md` is tracked and LF-only (CR=0) before and after this edit.**

## Amended in flight at execution, 2026-09-08 (`run-block` section 6.4; record `0162` decision 10)

The D9 refusal reads the job store every test module shares. `test_sitl_deploy.py:1431` plants a
`sitl_run` row through `job_store.create_job` as a fixture for the deploy result address, never
leases it and never retires it, so it sits `queued` for the rest of the session; two modules later
`test_sitl_replay_route.py::test_ordinary_cases_are_accepted_by_POST_sitl_cases_unchanged` posts an
approved set through `POST /sitl/cases` expecting `200`. Measured in the executing session, not
reasoned: with X1's route half in place that post answered **422** naming the planted row. Neither
module was in this write_set. The fix is one line -- the planted row driven `cancelled` before its
test returns, the shape `P16R-M` gave the same module's other planted row (C38) and the shape this
row's own `test_sitl_run_route.py` now uses for its five -- and it is reversible, adds no public
contract, and is pinned by the very test that measured the collision plus the new cases-route test.
`backend/tests/test_sitl_deploy.py` therefore joins the write_set above for that one line, and the
block's record and evidence carry this as its one deviation. `test_sitl_route.py:350` plants a
second such row that nothing after it posts against today; it is named in `0162` as a candidate
and left alone. A stricter reading of the staged-set rule would have halted here; the executing
session chose the latitude section 6.4 grants because the change touches no product behaviour and
the operator can reverse it with one line.
