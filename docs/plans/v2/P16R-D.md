# P16R-D — DEF-67: the product refuses a duplicate case id where the page already does

```yaml
block: P16R-D
lane: L4                  # backend/app/sitl/cases.py, run.py, routes/sitl.py; case_store.py and sitl/__init__.py prose only; app.js: the two ERROR_HELP sentences ONLY; serial -- rows E, G and L each take one app.js sentence too and none of the four runs concurrently (0161 D1)
dep: [P16-M]
autonomy: ping
model: opus-5             # the operator's ruling of 2026-09-09 at this brief's re-authoring session, verbatim "it will then be complete by opus in a fresh session, solo no helpers": overrides 0161 D22's fable-5 for THIS ROW ONLY. Legal under 0080 D5 -- the safety-critical floor is *frontier*, which Opus 5 meets (0134 D5) -- and it is the standing 4.0.0 routing (0134 D5: Fable authors, Opus executes) that 0161 D22 had carved the safety rows out of. Check the session model FIRST; a Fable session here is not in breach (0134 D5 point 2); anything below Opus 5 is the operator's call -- say so and stop. A halt after two exhausted fix attempts carries "recommend elevation to Fable 5" (0134 D5 point 4). HELPERS: none -- the same ruling is the prompt-FORBIDS form (0132, 0160's header), settled and NOT a decline; no Agent, Workflow or subagent call; the put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0162-0164)
records: ["0161 D1", "0161 D9", "0161 D17", "0161 D18", "0161 D20", "0161 D22", "0162 D2", "0162 D10", "0162 D11", "0164 SO-1", "0152 D2", "0152 D7", "0134 D5", "0080 D5", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [387, 402, 559, 566, 845, 852, 1075, 1082, 1611, 1618]   # the gate as answered (answer 8 is the shape this row's route refusal copies); then the four entries by id: P16M1-19 :559, P16M3-10 :845, P16M4-07 :1075, P16M7-11 :1611. Their sheet rows are :154, :180, :203, :246. The old [71,400] read the whole 47 kB sheet for four rows
  docs/verification/evidence/v2-p16m1-review-run-path.txt: [190, 197]   # P16-M1's live reproduction of DEF-67 -- the probe script is NOT in the repository; this is its output (two writes on the wire, one timeline surviving)
  MILESTONE_2_MASTER_OUTLINE.md: [103, 105]                    # DEF-67 is ONE line, :103, its 0161 D20 owner sentence the Status clause inside it; :105 is DEF-69's line, whose closing sentence is the shape X3 copies. :104 is DEF-68 and is not this row's
  backend/app/sitl/__init__.py: [36, 50]                       # the package docstring's order sentence (:41-46), which gains the new stage; its `load_approved` sentence is 0164 SO-1's candidate and is NOT this row's
  backend/app/sitl/cases.py: [1, 60, 150, 200, 252, 270, 588, 625, 844, 890]   # imports; SitlTestCase :152, CASE_ID_FORMAT :190, case_id :193; SitlCaseSet :254 (NO validator is added here, see X1); check_case's req_id `seen` loop :611-623, the only duplicate rule in the module and it is over req_ids; promote :844, ids by position
  backend/app/sitl/case_store.py: all
  backend/app/sitl/run.py: [1, 62, 130, 160, 190, 215, 333, 395, 1160, 1300]  # the module docstring's numbered order :12-56 (SIX refusals today); the codes :133-153; SitlRunFailure :194; approved_or_refuse :333-390; the result's timeline_ref :1179; sitl_run_task :1190, its guard chain :1213-1222, the keying :1250, __all__ :1288
  backend/app/routes/sitl.py: [265, 330, 384, 395, 977, 1000, 1160, 1212]   # the route codes :269-323 (ERR_SITL_CASES_RUN_IN_PROGRESS :323 is P16R-A's, the shape to copy); SitlRunRequest :384; run_sitl :977 (makes no check the run repeats); replace_sitl_cases :1167-1211 with P16R-A's 422 refusal at :1196-1208
  backend/app/sitl/replay.py: [1013, 1030, 1135, 1150]        # READ-ONLY, and forbidden below: build_case's head; id=case_id(1) at :1142
  backend/app/ui/app.js: [385, 395, 790, 845, 875, 930, 6875, 6912, 8290, 8335]   # var ERROR_HELP :385; the ERR_SITL_RUN_ block :793-842 and the ERR_SITL_CASES_ block :875-927 (WRITTEN: one sentence into each); repeatedCaseId :6887, sitlCasesDuplicateRefusal :6900, appendSitlReplayCases :8306 -- read-only, P16M7-11's Expected is *nothing owed*
  backend/tests/test_sitl_cases.py: [1, 40, 1150, 1170, 1305, 1328]   # the module's six -k tokens (GROUPS :1156; `case_identity` is the one the repeated_case_ids pins carry) and the partition pin :1309
  backend/tests/test_sitl_cases_route.py: all
  backend/tests/test_sitl_run.py: [186, 215, 228, 290, 427, 530, 1116, 1142, 1852, 1925, 2320, 2340]   # GROUPS :190 (nine tokens); a_case/a_simple_case/approve :228-268; drive/a_request :427; the approval_gate tests :466-527 with the repeat pin at :517; the zero-writes batch pin :1116; the refusal-order pin :1852-1920; the partition pin :2320
  backend/tests/test_sitl_replay.py: [725, 760, 890, 905]     # a_log, ONE and the first build_case pins; the warnings pin at :897. No pin names CASE-001 today (X2 adds one)
  backend/tests/test_ui_generate.py: [40, 64, 392, 440]       # CODE_LITERAL :45, _backend_codes :56; the census :400 and its history message; the two direction pins :413, :427
  backend/tests/test_ui_sitl_replay.py: [1250, 1306]          # THE SECOND CENSUS: len(keys) == 115 at :1302, keys == backend_codes at :1303, the ERR_REPLAY_ twenty at :1304
  docs/decisions/0161-p16-ms-gate-the-full-wave-the-cut-waits-on-it-and-sixteen-answers.md: [268, 279, 421, 443, 485, 498, 527, 540]   # D9 (answer 8: the 422 with its own code), D17 (row E declares), D20 (this row's owner line), D22 (the routing this brief's model line overrides)
  docs/decisions/0162-p16r-a-the-executor-half-one-read-feeds-both-approval-decisions-values-checked-as-the-wire-checks-them-and-a-replacement-is-refused-during-a-run.md: [1, 40, 122, 166, 264, 316]   # the header (Model and Helper lines' shape); D2 (the refusal this row's route check precedes); D10 (planted-row hygiene the same route's tests live with); D11 (census arithmetic, both sides printed)
  docs/decisions/0164-p16r-c-the-qualified-name-seam-the-tool-fills-in-the-full-name-from-the-projects-own-declarations-a-member-is-admitted-when-its-root-was-resolved-and-the-plc-confirms-it-and-the-seam-is-one-assertion.md: [1, 42]   # the latest record's header, the template for this row's
  docs/plans/v2/P16R-E.md: [1, 20, 85, 100]                   # row E reads THIS row's record for the code names and statuses (its method step 1); the forward-append lands there
write_set:
  - backend/app/sitl/cases.py                  # the ONE rule: repeated_case_ids
  - backend/app/sitl/case_store.py             # prose only: write_reviewed's docstring names the route's refusal; no refusal is added here
  - backend/app/sitl/run.py                    # the run-side code, the new stage, the docstring's order renumbered, __all__
  - backend/app/sitl/__init__.py               # prose only: the package docstring's order sentence
  - backend/app/routes/sitl.py                 # the route-side code and its refusal, first in replace_sitl_cases
  - backend/app/ui/app.js                      # exactly two ERROR_HELP sentences
  - backend/tests/test_sitl_cases.py           # the repeated_case_ids pins, in the case_identity group
  - backend/tests/test_sitl_cases_route.py
  - backend/tests/test_sitl_run.py
  - backend/tests/test_sitl_replay.py
  - backend/tests/test_ui_generate.py          # the backend ERR_ census at :400 moves by +2 from what it reads
  - backend/tests/test_ui_sitl_replay.py       # the ERROR_HELP census at :1302 moves by +2 with it
  - MILESTONE_2_MASTER_OUTLINE.md              # the DEF-67 line closes
  - docs/decisions/
  - docs/plans/v2/P16R-E.md                    # the forward-append: the two code names and the route's status, which row E declares
  - docs/verification/evidence/v2-p16r-d-def67-duplicate-ids.txt
forbidden:
  - backend/app/sitl/replay.py                 # X2: build_case keeps case_id(1); a renumber is a halt, and the tool enforces it
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/sitl/staging.py
  - backend/app/sitl/deploy.py
  - backend/app/executor.py
  - backend/app/jobs.py                        # no new store query here; the one this route reads is P16R-A's
  - backend/app/graph/
  - backend/app/parsers/
  - backend/tests/test_envelope_freeze.py      # rows E and O open the envelope; this row declares nothing
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "the run keys timelines by case id, so the second of two cases sharing an id overwrites the first's timeline while both results are reported with the same timeline_ref (P16M1-19); the keying STAYS -- 0161 D20 took the refusal, which is what makes the key unique"
    at: c687818
    rederive: 'grep -n -e "timelines\[case.id\] = timeline" backend/app/sitl/run.py'
  - id: F2
    claim: "every telemetry import numbers its one case CASE-001, so two imports composed THROUGH THE API collide on CASE-001 (P16M3-10); the page does not collide -- appendSitlReplayCases renumbers past the highest id (P16M7-11); the numbering is right for one case and is not the defect"
    at: c687818
    rederive: 'grep -n -e "id=case_id(1)," backend/app/sitl/replay.py'
  - id: F3
    claim: "POST /sitl/cases stores a set with two CASE-001 and answers 200 -- the write at :1210 is reached with no distinctness check in front of it; only the page refuses (P16M4-07, P16M7-11)"
    at: c687818
    rederive: 'grep -n -e "case_store.write_reviewed(request)" backend/app/routes/sitl.py; grep -n -e "function repeatedCaseId" backend/app/ui/app.js'
  - id: F4
    claim: "a pin says BY NAME that approved_or_refuse accepts a batch naming one approved case twice; the pin is over the FUNCTION, whose question (was every posted case approved?) does not change, so the run-side refusal is a separate stage in front of it and this pin's docstring is trued rather than the pin moved"
    at: c687818
    rederive: 'grep -n -e "def test_approval_gate_accepts_a_subset_and_a_repeat" backend/tests/test_sitl_run.py'
  - id: F5
    claim: "both exact code censuses read 115 today (113 at 64e5148, +1 P16R-F, +1 P16R-A); a P16R-G or P16R-L close landing before this row moves both again, so DRIFT HERE IS NOT LOAD-BEARING -- X1's delta rule governs, never a hard-coded number"
    at: c687818
    rederive: 'grep -n -e "== 115" backend/tests/test_ui_generate.py backend/tests/test_ui_sitl_replay.py'
  - id: F6
    claim: "neither code this row mints exists anywhere under backend/ or contracts/ (0 lines, exit 1), so minting them collides with nothing; this fact DRIFTS by this row's own edit and that drift is the deliverable -- but a drift BEFORE the edit is a collision and a halt"
    at: c687818
    rederive: 'grep -rn -e "ERR_SITL_CASES_DUPLICATE_ID" -e "ERR_SITL_RUN_DUPLICATE_CASE_ID" backend/app backend/tests contracts --include=*.py --include=*.js --include=*.json'
  - id: F7
    claim: "the run module's docstring counts SIX refusals in front of the first write and the refusal-order pin's docstring reads six refusals, seven stages; both become seven and eight when the new stage lands (X1)"
    at: c687818
    rederive: 'grep -n -e "Six refusals stand in front of the first write" backend/app/sitl/run.py; grep -n -e "Six refusals, seven stages" backend/tests/test_sitl_run.py'
  - id: F8
    claim: "P16R-A's run-in-progress refusal is the first thing replace_sitl_cases does and it READS the job store; the distinctness refusal goes in front of it, so a malformed body is refused with no read and no state to plant in a test (0162 D10's hygiene is P16R-A's test's, not the new one's)"
    at: c687818
    rederive: 'grep -n -e "active = await job_store.active_job_ids_async(SITL_RUN_TASK_NAME)" backend/app/routes/sitl.py'
  - id: F9
    claim: "test_sitl_run.py partitions into NINE named groups and test_sitl_cases.py into SIX, each with a pin over the count; no new group is added by this row -- every new test name carries exactly one existing token as a substring"
    at: c687818
    rederive: 'grep -n -e "def test_hygiene_the_nine_groups_partition_this_module" backend/tests/test_sitl_run.py; grep -n -e "def test_hygiene_the_six_groups_partition_this_module" backend/tests/test_sitl_cases.py'
exit:
  - id: X1
    claim: "TWO REFUSALS, ONE RULE. (1) POST /sitl/cases refuses a set whose case ids are not all distinct with ERR_SITL_CASES_DUPLICATE_ID at HTTP 422 -- an explicit APIException raised FIRST in replace_sitl_cases, before the job-store read P16R-A's ERR_SITL_CASES_RUN_IN_PROGRESS refusal makes (F8) and before the write -- naming every repeated id in its message and leaving the stored set untouched; it applies to every posted set, draft or approved, because the page refuses every save (0152 D2). (2) The run refuses a batch naming one id twice with ERR_SITL_RUN_DUPLICATE_CASE_ID, a SitlRunFailure raised as the THIRD stage of sitl_run_task's guard chain -- after claim_target and before approved_or_refuse, so before any file is read and before the first write -- the module docstring's numbered list becoming SEVEN refusals with the new one at 3 and 3-6 renumbered 4-7, __all__ carrying the code, sitl/__init__.py's order sentence gaining the stage. (3) The rule is ONE function, cases.repeated_case_ids(cases) returning the ids that occur more than once, in first-seen order, each once; both sites call it, so the two refusals cannot drift apart. (4) Each code is a literal in the module that raises it (routes/sitl.py beside :323; run.py beside :153); each gets ONE ERROR_HELP sentence in app.js (the ERR_SITL_CASES_ block and the ERR_SITL_RUN_ block), each sentence saying the true thing the page's sitlCasesDuplicateRefusal already says -- a run keeps one recording per case id, so the set (the batch) was refused and nothing was stored (written); and both exact censuses move by +2 FROM WHATEVER THEY READ (F5): sentences into ERROR_HELP first, watch both pins fire, then move each number, appending `+2 at P16R-D` to test_ui_generate.py:400's history message (0125 D2's order; 0162 D11's arithmetic printed both sides). THE FORM IS DECIDED, NOT OPEN: (a) 422 is the only status reachable at POST /sitl/cases -- it declares 200, 401, 422, 500, and a 400 needs contracts/ (forbidden) plus test_envelope_freeze.py's with_400 exact set (forbidden); (b) the refusal is an explicit exception and NOT a SitlCaseSet or SitlRunRequest validator, because a validator failure surfaces as RequestValidationError and main.py:258's handler answers ERR_REQUEST_VALIDATION -- not *its own code*, which 0161 D20 requires; (c) the run-side code has NO HTTP operation (it is a job failure, read from the row) and stays undeclared, as the P16R-E row records from P16M5-09; the route-side code is declared by P16R-E's opening (0161 D17), and contracts/ is untouched here. Any other status, a validator, a second copy of the rule, or a stage anywhere but third is a halt"
    proof: test_sitl_cases_route.py posts two CASE-001 (once approved, once draft) and asserts 422, the code, both ids in the message and cases_path() absent; a second test posts a duplicate set WHILE a sitl_run row is queued (the :726 shape, driven terminal in a finally) and asserts the duplicate code answers, pinning the order; test_sitl_cases.py pins repeated_case_ids in the case_identity group over no repeat, one repeat, two distinct repeats in first-seen order, and a triple counted once; test_sitl_run.py hands the executor a batch naming CASE-001 twice through drive() with the running fixture and asserts the run code and wire.controller_writes == []; the refusal-order pin at :1852 gains the new stage between its steps 2 and 3 and its docstring reads seven refusals, eight stages; the repeat pin at :517 stays green and its docstring says the run refuses one stage earlier; test_ui_generate.py:400 and test_ui_sitl_replay.py:1302 move by +2 by amendment, never weakening; mutate-the-pin recorded for every new pin
  - id: X2
    claim: "An imported CASE-001 no longer collides with a drafted one BY THE X1 REFUSAL, which is what all three product entries ask for. No server-side compose, promote or renumber is built: POST /sitl/cases is a whole-set replace, cases.promote assigns ids by position, and the append-and-renumber is the page's (appendSitlReplayCases :8306). P16M3-10's Expected says so in terms -- *the numbering here is right for one case and is not itself the defect* -- so build_case keeps id=case_id(1) (F2) and replay.py is FORBIDDEN to this row. The run's keying stays keyed by case id (F1; timeline_ref(job_id, case.id) at :1179): P16M1-19 offered *or the timeline keyed so nothing is lost* and 0161 D20 took the refusal instead, so a comment at :1250 names the stage that makes the key unique and nothing else moves. A server-side renumber or a position-keyed timeline is a design addition no entry's disposition carries: HALT and put it, do not build it"
    proof: test_sitl_replay.py pins build_case's numbering by name (case.id == CASE-001; no pin names it today); test_sitl_cases_route.py posts a set composed of a drafted CASE-001 and an import-shaped CASE-001 and asserts X1's refusal; git diff --stat over backend/app/sitl/replay.py is empty at the close and the evidence quotes it; mutate-the-pin recorded
  - id: X3
    claim: "DEF-67's register line reads closed by this row with its SHA and record, in DEF-69's :105 shape. The record for this row (0020 D6: the run's batch is on the controller-write path) is the next free number under docs/decisions/ (0165 at authoring -- derive it), on 0162-0164's header shape, opened BEFORE the first product edit and finished after the pins move, carrying: the two codes and their statuses; the one rule and its two call sites; the stage's place in the order and why (cheapest check first, after the claim that keeps a held target safe, before any file read); the numbering rule (X2) and the alternatives declined -- a validator, a renumber, a position-keyed timeline; the census arithmetic both sides printed; a Model line in 0131's words naming the operator's 2026-09-09 ruling that overrode 0161 D22 for this row; a Helper line in the prompt-FORBIDS form with the run's ordinal DERIVED; and the statement that the page half (repeatedCaseId, sitlCasesDuplicateRefusal, appendSitlReplayCases) is unchanged. docs/plans/v2/P16R-E.md gains a `## Carried in from P16R-D` section naming both codes and the route's 422, which row E's method step 1 reads"
    proof: the register line and the record's path quoted in the evidence; git diff over app.js shows exactly two ERROR_HELP entries added and nothing else; the P16R-E.md append quoted; the closure report's deviations line reads None or names each
evidence: v2-p16r-d-def67-duplicate-ids.txt
```

## What this block is

`0152` D2 made the page refuse what this row makes the product refuse: two cases sharing an
id. The page is not the only client (`0152` D7 handed it to `P16-M`, whose gate sent it here
with answer 8's shape: *refuse, with its own error code*). The run's half matters even for
the page's own users: the page posts the STORE's copy of the cases to `POST /sitl/run`
(`P16M7-11`), so a duplicate any other client stored reaches the run unrefused today.

**Re-authored 2026-09-09 at `c687818`**, three closes after the gate wrote it at `64e5148`.
Every window, count and line above was re-derived against today's tree; the routing and the
helper answer are the operator's instruction of that day, quoted on the `model:` line.

## Method

1. **Check the session model first** (`model:` above), then re-run F1–F9 with
   `precheck.py` and keep the capture (`precheck-open.txt` in the scratchpad); halt on
   load-bearing drift. F5 drifting because `P16R-G` or `P16R-L` closed first is NOT
   load-bearing — read the number, apply the delta. F6 drifting before you edit is a
   collision and a halt. Read the four entries, the gate block and the `P16-M1` evidence
   section named in the read_set. Derive the record number.
2. **Open the record (X3) before the first product edit** — decisions listed in X3 — and
   finish its census arithmetic after step 4.
3. **X1, in this order, mutating every new pin as it lands:** (a) `repeated_case_ids` in
   `cases.py` and its `case_identity` pins; (b) the route refusal, first in
   `replace_sitl_cases`, and the two route tests; (c) the run stage third in the chain, the
   docstring's list renumbered, `__all__`, the package docstring's sentence, the run tests,
   the refusal-order pin extended, the repeat pin's docstring trued; (d) the two `ERROR_HELP`
   sentences, both census pins fired, both numbers moved.
4. **X2:** the `build_case` numbering pin and the composition test;
   `git diff --stat -- backend/app/sitl/replay.py` empty.
5. **X3:** the register line; `case_store.write_reviewed`'s docstring; the `P16R-E.md`
   append.
6. **Names:** before running either partitioned module, assert every new test name holds
   exactly ONE of its module's group tokens as a substring (`test_sitl_run.py`'s nine at
   `:190`, `test_sitl_cases.py`'s six at `:1156`; `test_sitl_cases_route.py`'s five are in
   its docstring at `:3` and the `reviewed` group is the one its new tests carry). A
   six-line check over `^def test_` / `^async def test_` lines does it.
7. **Narrow scope**, to a file, tail into context:
   `pytest backend/tests/test_sitl_cases.py backend/tests/test_sitl_cases_route.py backend/tests/test_sitl_run.py backend/tests/test_sitl_replay.py backend/tests/test_ui_generate.py backend/tests/test_ui_sitl_replay.py -q`.
   If any new test plants a job row, also run `test_sitl_deploy.py test_sitl_replay_route.py
   test_sitl_cases_route.py` together in ONE process (`0162` D10's collision shape).
8. Evidence; `brief_check.py staged-check`; preflight; `close-block.ps1` (expect `PUSH`;
   detached, output to a file); `PushNotification` at close and at any halt (`ping`).

## Budget

`0161` D18. Estimate ~135k: reading ~41k tokens (≈142 kB — `case_store.py` 13.7 kB and
`test_sitl_cases_route.py` 33 kB whole, the rest windows: `run.py` ~17 kB, `test_sitl_run.py`
~14 kB, `routes/sitl.py` ~8.5 kB, `app.js` ~7.5 kB, `cases.py` ~7 kB, the four entries and
the gate block ~8 kB, the three records ~14 kB, the rest under 4 kB each), then
2.2 × reading + 45k for the session. Inside the band; no split point.

## Halt conditions

- **Any status but 422** for the route refusal; **a validator** on either model; **a second
  copy of the rule**; **the run stage anywhere but third**; **a server-side renumber or a
  position-keyed timeline**; any edit to `replay.py`, `contracts/`, `executor.py`, `jobs.py`
  or `test_envelope_freeze.py`. Each is a halt, not a judgement call — X1 and X2 say why.
- F6 drifts before your edit (a code name already taken).
- The session model is below Opus 5 — the operator's call; say so and stop.
- A preflight failure this row did not cause: measure it alone first (`CLAUDE.md`, Before
  any push, item 5).
- Two failed mechanical attempts at any step — *recommend elevation to Fable 5*.

## Measured 2026-09-09 at `c687818` (the re-authoring), superseding the `P16-M` carry-in

Measured in this session by command; the `64e5148` numbers below are quoted from the gate's
brief so the drift is visible.

- **Both exact censuses read 115**, not 113: `P16R-F` +1 (`ERR_GENERATE_RESULT_UNREADABLE`)
  and `P16R-A` +1 (`ERR_SITL_CASES_RUN_IN_PROGRESS`). `grep -rn "== 115" backend/tests/*.py`
  returns exactly `test_ui_generate.py:400` and `test_ui_sitl_replay.py:1302`. Six modules
  read `ERROR_HELP`; only these two hold a number.
- **`routes/sitl.py` HAS a 422 now** — `P16R-A`'s refusal at `:1196-1208`, an explicit
  `APIException` with `status.HTTP_422_UNPROCESSABLE_ENTITY`. The gate's brief said the
  module had none; that was true at `64e5148` and is the shape to copy today.
- **The frozen contract**: `POST /sitl/cases` declares `200, 401, 422, 500`; `POST /sitl/run`
  declares `202, 400, 401, 422, 500`; neither description names a code (`0161` D17 makes
  descriptions contract — row `O`'s work). Derived with a five-line Python read of
  `contracts/openapi.json`, not by grep; re-derive it the same way.
- **The repeat pin** `test_approval_gate_accepts_a_subset_and_a_repeat` (`test_sitl_run.py:517`)
  asserts `approved_or_refuse((CASE-001, CASE-001))` returns the approved set. It is the ONE
  existing pin the gate's answer touches, and it is over the function, not the task — which
  is why the stage is separate and the pin stands (F4). No other test in the SITL modules
  posts or approves two cases sharing an id: every `CASE-001` line in
  `test_sitl_replay_route.py`, `test_sitl_cases.py`, `test_sitl_cases_route.py` and
  `test_sitl_run_route.py` was read.
- **The refusal-order pin** (`test_sitl_run.py:1852`) drives seven stages with the later
  ones set up to fail too; its step 2 holds the target with nothing approved and its step 3
  is the approval gate. The new stage slots between them with a duplicate batch and the
  original single-case request continues from step 4 on.
- **`sitl/__init__.py:41-46`** states the order in prose (*the guard again at lease time,
  then a person's approval, ...*) and gains the new clause; its `load_approved` sentence is
  `0164` SO-1's candidate and is left alone.
- **The gate's carry-in about `cases.py` still holds and its evidence line was false:** the
  review's `grep -i -e duplicate -e unique -e seen` is the `-i`-with-two-`-e` abort
  (`CLAUDE.md`, exit 134). Re-run as one alternation it returns eleven hits at `c687818`, every
  one about `req_ids` (`check_case`'s `seen` set, `:611-623`) or prose; **no rule anywhere
  compares case ids across a set.**
- **`SitlCaseSet`'s validator cannot carry *its own code*** — a `model_validator` failure
  surfaces as `RequestValidationError`, which `main.py:258` routes to the envelope's
  `ERR_REQUEST_VALIDATION`. Hence the explicit exception at both sites.
- **`build_case` has exactly one product caller**, `routes/sitl.py:1508`; `promote` (`:844`)
  is the drafter assigning ids by position; `write_draft` is reached only through `promote`.
  So no product path writes a duplicate set except `POST /sitl/cases` and no product path
  runs one except `POST /sitl/run` — the two sites X1 names are the whole surface.
- **Planted job rows** (`0162` D10): `test_sitl_cases_route.py:726` plants a `sitl_run` row
  for `P16R-A`'s refusal test and drives it terminal in a `finally`; the distinctness refusal
  reads no store, so its own test plants nothing. A test that pins the ORDER (a duplicate
  set posted during a run) copies the `:726` shape whole, `finally` included.
- **`docs/plans/v2/P16R-D.md` is tracked and LF-only (CR=0) before and after this edit.**
