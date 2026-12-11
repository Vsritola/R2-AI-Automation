# P16R-F — the result readers answer by name and the file writers leave no debris

```yaml
block: P16R-F
lane: L4                  # the four result stores and their routes, plus one ERROR_HELP sentence in app.js (L2) and the two code censuses; serial, and not beside P16R-I
dep: [P16-M]
autonomy: ping
model: opus-5             # 0134 D5 point 2; no safety surface (P15R-G already fixed the verify sibling the same way)
records: ["0161 D1", "0161 D18", "0161 D22", "0134 D5", "0080 D5", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then the eight entries BY ID: P16M1-07, P16M1-18, P16M3-11, P16M3-12, P16M4-01, P16M4-02, P16M4-03, P16M4-13 (the last is the tests half and was uncited)
  backend/app/sitl/run_store.py: all
  backend/app/sitl/replay_store.py: all
  backend/app/repair/store.py: all
  backend/app/sitl/staging.py: [234, 292, 480, 560]            # copy_containers (:234, its .tmp at :280 and its except OSError that unlinks nothing) AND write_manifest :488 / write_checklist :503 / read_manifest -- three of P16M3-12's four sites are here
  backend/app/routes/sitl.py: [814, 860, 914, 960, 1398, 1437]   # the three result readers WITH their try/except bodies -- P16M4-01 cites :858 and :1437, both past the old ranges
  backend/app/routes/generate.py: [110, 132, 520, 535, 780, 830, 990, 1020]   # the code constants at :114-129 (no UNREADABLE today); _write_result at :527-532, which writes IN PLACE with no sibling (P16M4-02's writer half); _read_result and its caller (:800 is outside any try); the repair reader
  backend/app/routes/verify.py: [124, 132, 1043, 1130]         # THE PATTERN TO COPY: ERR_VERIFY_REPORT_UNREADABLE declared at :128, and read_verification_report's arms at :1098 (ValueError) and :1115 (ValidationError). [1030,1070] reached neither arm
  backend/tests/test_sitl_replay_route.py: [500, 560]
  backend/tests/test_sitl_run_route.py: [330, 375]             # test_route_the_result_address_answers_by_code :333 and the torn write :362. [380,480] held retired-refusal and registration tests
  backend/tests/test_sitl_deploy.py: [425, 465, 1265, 1330]    # the .tmp happy-path pin (:462) and test_routes_the_deploy_record_address_answers_by_code :1267 with its torn write :1313
  backend/tests/test_generate_route.py: [595, 645]             # the result-address tests at :604, :624, :637. [480,560] held provider and budget tests
  backend/tests/test_verify_route.py: [1000, 1075]             # THE TEMPLATE: the parametrize at :1005, test_a_torn_stored_report_is_refused_by_name_and_not_by_500 :1014, test_write_report_lands_through_an_atomic_replace :1048. [1060,1130] held neither
  backend/tests/test_sitl_run.py: [1225, 1260]                 # write_run's own tests
  backend/tests/test_ui_generate.py: [40, 62, 370, 420]        # the backend ERR_ census :377 and every-code-has-a-sentence :388 -- X1 mints one code
  backend/tests/test_ui_sitl_replay.py: [1255, 1290]           # THE SECOND CENSUS: len(keys) == 113 at :1282, keys == backend_codes at :1283
write_set:
  - backend/app/sitl/run_store.py
  - backend/app/sitl/replay_store.py
  - backend/app/sitl/staging.py
  - backend/app/repair/store.py
  - backend/app/routes/sitl.py
  - backend/app/routes/generate.py
  - backend/tests/test_sitl_replay_route.py
  - backend/tests/test_sitl_run_route.py
  - backend/tests/test_sitl_deploy.py
  - backend/tests/test_generate_route.py
  - backend/tests/test_sitl_run.py
  - backend/tests/test_repair.py            # write_trace and mark_loop_started's store-level home
  - backend/tests/test_sitl_replay.py       # write_replay's store-level home
  - backend/app/ui/app.js                   # ONE ERROR_HELP sentence for the new code
  - backend/tests/test_ui_generate.py       # the backend ERR_ census at :377 moves +1
  - backend/tests/test_ui_sitl_replay.py    # the ERROR_HELP census at :1282 moves +1 with it
  - docs/verification/evidence/v2-p16r-f-readers-and-writers.txt
forbidden:
  - backend/app/sitl/run.py
  - backend/app/sitl/replay.py
  - backend/app/sitl/cases.py
  - backend/app/executor.py
  - backend/app/routes/verify.py
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "read_run reads the file outside its try, so a torn or non-UTF-8 document raises past the route and answers 500 where the contract declares a named 404 (C9's store half, P16M1-07); read_manifest and read_replay have the same shape (P16M3-11)"
    at: 64e5148
    rederive: 'grep -n -e "text = run_path(job_id).read_text" backend/app/sitl/run_store.py; grep -n -e "text = manifest_path(job_id).read_text" backend/app/sitl/staging.py'
  - id: F2
    claim: "write_run and four more replace-writers create a .tmp sibling with no finally, so a failed replace strands the temporary file (C29, P16M1-18, P16M3-12)"
    at: 64e5148
    rederive: 'grep -n -e "temp_path = path.with_name(path.name + \".tmp\")" backend/app/sitl/run_store.py backend/app/sitl/staging.py backend/app/sitl/replay_store.py; grep -n -e "temp_path = destination.with_name(destination.name + \".tmp\")" backend/app/sitl/staging.py'   # FIVE sites: run_store :114, staging :497 and :507, replay_store :214, and copy_containers' differently-spelled one at staging :280. The old single grep found three and would have halted step 1 on its own count
  - id: F3
    claim: "the sitl result route validates document.get(result) with no ValueError/ValidationError arm, and the generate reader answers 500 on five of six broken shapes; the repair store writes in place (P16M4-01, P16M4-02, P16M4-03)"
    at: 64e5148
    rederive: 'grep -n -e "return SitlRunResult.model_validate(document.get(\"result\"))" backend/app/routes/sitl.py; grep -n -e "path.write_text(document, encoding=\"utf-8\")" backend/app/repair/store.py; grep -n -e "return GeneratedCode.model_validate(json.loads(raw))" backend/app/routes/generate.py'   # the third command (expect :800) is the generate half of the claim, which had no check at all
exit:
  - id: X1
    claim: "FOUR result readers -- the run result, the deploy record, the replay result and the generate result -- read inside their try, refuse a document with no result object, and answer a NAMED 404 for a torn file, a non-JSON file, a non-UTF-8 file and a document with the wrong shape; verify.py's P15R-G pattern copied, not re-invented. The generate address has no code for an unreadable file today (generate.py:114-129 declares NOT_READY and MISSING only), so this row MINTS ERR_GENERATE_RESULT_UNREADABLE in generate.py -- exactly as P15R-G minted ERR_VERIFY_REPORT_UNREADABLE at verify.py:128, which is likewise absent from the frozen document -- gives it its ERROR_HELP sentence in app.js, and moves BOTH exact code censuses by +1 (test_ui_generate.py:377, test_ui_sitl_replay.py:1282), sentence first, amended never weakened. P16R-O writes it into the document. THE REPAIR TRACE READER IS THE CONTROL, NOT A FIFTH ADDRESS: it already answers ERR_REPAIR_TRACE_UNREADABLE by name on both arms (generate.py:1075 ValueError, :1105-1107 ValidationError, which catches read_trace's UnicodeDecodeError too), and no ledger entry calls it broken"
    proof: the four broken-shape tests test_verify_route.py carries (:1005-1047), mirrored at each of the four addresses -- SIXTEEN cases -- each mutate-the-pin recorded once per reader; the repair address asserted unchanged as the control
  - id: X2
    claim: "All FIVE replace-writers unlink their .tmp in a finally -- write_run (run_store.py:114), write_manifest (staging.py:497), write_checklist (staging.py:507), copy_containers (staging.py:280, whose except OSError re-raises and unlinks nothing) and write_replay (replay_store.py:214) -- which is P16M3-12's four sites plus C29's. write_report is verification/store.py's and is NOT this row's (routes/verify.py is forbidden here). And write_trace, mark_loop_started, the repair store AND generate.py's _write_result (:527-532, which writes in place with path.write_text and is P16M4-02's writer half) write through a sibling and os.replace; a forced replace failure leaves no debris"
    proof: a test per writer forces os.replace to raise and asserts no .tmp remains, each in the module that owns it -- write_run in test_sitl_run.py, write_trace and mark_loop_started in test_repair.py, write_replay in test_sitl_replay.py, _write_result in test_generate_route.py, the staging three in test_sitl_deploy.py; mutate-the-pin recorded for each
evidence: v2-p16r-f-readers-and-writers.txt
```

## What this block is

The oldest reader and two writers are worse than the new ones; `P15R-G` fixed the verify
sibling exactly this way, so this row copies a pattern. No safety surface, no record.

## Method

1. Re-run F1–F3; halt on drift. Read the eight entries. Neither probe script is in the
   repository: `probe_routes.py`'s path and digest are at
   `v2-p16m4-review-routes.txt:78-87` and `repro_unit.py`'s at `v2-p16m1-review-run-path.txt:81-82`,
   both machine-local under other sessions' scratchpads. Verify each digest and run it; **if
   either is gone, reconstruct the shapes from §3a of its evidence** — a baseline read, not a
   fix attempt, so the two-attempt budget does not run on it.
2. Readers first (X1), one address at a time with its four shapes; then writers (X2).
3. Narrow scope: every test module in `write_set` — including `test_ui_generate.py` and
   `test_ui_sitl_replay.py`, the two that hold an exact code census — output to a file.
   Preflight; close.

## Budget

`0161` D18. Estimate ~120k (reading ~34k). Inside the band.

## Halt conditions

- A reader whose named 404 the **product** does not declare. The three SITL addresses answer
  codes the frozen document already carries; the generate address's code is minted HERE on
  `P15R-G`'s precedent and written into the document by `P16R-O`. An undeclared code in the
  frozen document is not a halt — `ERR_VERIFY_REPORT_UNREADABLE` has shipped that way since
  `P15R-G` — but a code raised nowhere in the product is.
- Two failed mechanical attempts at any step; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The generate reader's code does not exist and no other row mints it.**
  `grep -c "ERR_GENERATE" contracts/openapi.json` → **0**; `generate.py:114-129` declares
  `ERR_GENERATE_RESULT_NOT_READY` and `ERR_GENERATE_RESULT_MISSING` and nothing for an unreadable
  file. The precedent is exact: `P15R-G` declared `ERR_VERIFY_REPORT_UNREADABLE` at
  `verify.py:128`, gave it an `app.js` sentence (present today), and left the frozen document
  alone. So this row mints it — which makes it **a code-minting row**, and it needs `app.js` and
  both census modules, none of which the write_set held.
- **Both exact code censuses move**: `test_ui_generate.py:377` and `test_ui_sitl_replay.py:1282`
  (with `keys == backend_codes` at `:1283`). `grep -rn "== 113" backend/tests/*.py` returns those
  two lines only.
- **F2's rederive found three of five sites** and Method step 1 says *halt on drift* — the brief
  would have halted itself. The five: `run_store.py:114`, `staging.py:497`, `staging.py:507`,
  `replay_store.py:214`, and `staging.py:280`, which spells it `destination.with_name(...)` and is
  why one grep could not see it.
- **`_write_result` (`generate.py:527-532`) writes in place** — `path.write_text(...)`, no sibling,
  no `os.replace` — and `grep -ln _write_result backend/tests/*.py` finds no test module. That is
  `P16M4-02`'s writer half, which the brief never named.
- **The repair trace reader is already correct**: `generate.py:1075` and `:1105-1107` both raise
  `ERR_REPAIR_TRACE_UNREADABLE`, and `read_trace`'s `UnicodeDecodeError` is a `ValueError` the first
  arm catches. Counting it as a fifth broken address would have produced pins for a fix not made.
- **`docs/plans/v2/P16R-F.md` is tracked and LF-only (CR=0) before and after this edit.**
