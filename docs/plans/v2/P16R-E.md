# P16R-E — the word "confirmed" is a person's word: the mapping's `how` is a closed enum the model cannot write, the page reads a person's confirmation, and the seventh envelope opening declares what rows A and D owe

```yaml
block: P16R-E
lane: L4                  # backend/app/sitl/replay.py, routes/sitl.py, the two replay schemas + L2 for app.js's promote gate; serial by board order, and NOT beside P16R-I, which writes the same file under L2
dep: [P16R-A, P16R-D]     # A's and D's refusal codes must exist before this opening declares them
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (0149 D2 / 0152 D3's promise that a person confirms every binding)
records: ["0161 D1", "0161 D9", "0161 D17", "0161 D18", "0161 D22", "0149 D2", "0152 D3", "0127 D3", "0031 D5", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then the four entries by id (P16M3-04, P16M4-08, P16M5-07, P16M7-01) and P16M5-09
  backend/app/sitl/replay.py: [590, 640, 690, 730, 860, 880]   # ReplayMapping and how; match_columns' stamps (the confirmed arm is :703-708); propose_mappings' return at :876, which P16M3-04 cites as where the reply passes through validated
  backend/app/routes/sitl.py: [1280, 1340]                     # the reply's mappings appended unchanged
  contracts/schemas/SitlReplayResult.schema.json: all
  contracts/schemas/SitlReplayRequest.schema.json: all
  contracts/openapi.json: [1700, 1770]                         # the cancel operation: where the 409 goes
  backend/app/ui/app.js: [7590, 7615, 7780, 7835, 8020, 8100, 8216, 8270]   # everySitlMappingConfirmed :8061; confirmSitlReplayMapping and sitlReplayConfirmBody :7787; sitlReplayResult = { result, request } :7829-7832; promoteSitlReplayCases' guard :8216-8219 -- X2 changes all of them
  backend/tests/test_sitl_replay_route.py: [1, 80, 660, 792]   # THE how-pins are at :732-792 (:747 "how": "model"; :764 and :791 read the how map). [480,560] held none of them
  backend/tests/test_ui_sitl_replay.py: [520, 600, 764, 890]   # and test_promote_inert_until_every_mapping_reads_confirmed at :839-885 (:871 asserts the exact guard string) -- the pin X2 moves
  backend/tests/test_envelope_freeze.py: [590, 640, 705, 720, 730, 780, 759, 885]  # the status-code set pin; :708-716 says SitlReplayResult is DELIBERATELY not schema-pinned; test_declared_error_codes_are_each_deliverable (:759-885) holds BOTH the 422 subset rule and the with_400 EXACT set (:873-883)
  backend/app/routes/jobs.py: [164, 223]                       # the cancel operation this row declares the 409 on: no responses= today
  backend/tests/test_jobs.py: [342, 388]                       # the cancel tests the 409-body assertion extends
  docs/decisions/0127-p15r-h-the-envelope-opens-once-six-items-all-additive-and-the-warnings-channel-reaches-the-report.md: [91, 116, 225, 252]   # D3 (the path-set pin) at :91, and the API_VERSION census at :235 -- the counters this row re-runs. [1,80] held neither
write_set:
  - backend/app/sitl/replay.py
  - backend/app/routes/sitl.py
  - backend/app/routes/jobs.py
  - backend/app/ui/app.js
  - contracts/openapi.json
  - contracts/schemas/SitlReplayResult.schema.json
  - contracts/schemas/SitlReplayRequest.schema.json
  - backend/tests/test_sitl_replay_route.py
  - backend/tests/test_ui_sitl_replay.py
  - backend/tests/test_envelope_freeze.py
  - backend/tests/test_jobs.py
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-e-confirmed-is-a-persons-word.txt
forbidden:
  - backend/app/sitl/run.py
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "ReplayMapping.how is an open str the model's reply validates into, so a reply can write confirmed on its own column guesses (P16M3-04)"
    at: 64e5148
    rederive: 'grep -n -e "^    how: str" backend/app/sitl/replay.py'
  - id: F2
    claim: "the frozen result file's how enum is narrower than the model on a served body (P16M5-07)"
    at: 64e5148
    rederive: 'grep -n -e "\"how\": {" contracts/schemas/SitlReplayResult.schema.json'
  - id: F3
    claim: "the page's promote gate reads how off the result payload the model writes, so a model-written confirmed unlocks Promote on the first pass (P16M7-01)"
    at: 64e5148
    rederive: 'grep -n -e "function everySitlMappingConfirmed" backend/app/ui/app.js'
  - id: F4
    claim: "the frozen document declares no 409 anywhere while POST /jobs/{job_id}/cancel answers 409 ERR_JOB_TERMINAL on a terminal row (P15B-01, P16M5-09); the passing form of the absence check is zero with exit 1"
    at: 64e5148
    rederive: 'grep -c -e "\"409\"" contracts/openapi.json'
exit:
  - id: X1
    claim: "ReplayMapping.how is the CLOSED FOUR-VALUE enum Literal[\"exact\",\"normalized\",\"model\",\"confirmed\"] -- it must keep confirmed, because match_columns itself stamps it at replay.py:706 and the frozen file enumerates all four (SitlReplayResult.schema.json:37-44). What narrows is the REPLY: the reply's mapping type is Literal[\"model\"], or the route re-stamps how=\"model\" at routes/sitl.py:1325 whatever the reply wrote (P16M3-04's Expected offers either). confirmed is reachable only by match_columns re-stamping a column that arrived on SitlReplayRequest.mapping -- the page's confirm pass through POST /sitl/replay; there is no confirm ROUTE, and naming one would send the session looking for an operation that does not exist. The served result's enum equals the frozen file's (0152 D3 made true)"
    proof: test_sitl_replay_route.py posts a reply carrying how=confirmed and asserts the stored mapping reads model. There is NO schema-vs-model pin for SitlReplayResult to hold *both ways*: it is deliberately absent (test_envelope_freeze.py:708-716) because the file is hand-written so `cases` can `$ref` the parked sibling. So the pin is a NEW, narrow one -- SitlReplayResult.schema.json's mapping.items.how.enum equals the Literal's four values, and the generated request pair still matches. `ALL_SCHEMA_FILES`/`test_contracts.py` is P16R-M's (P16M5-06) and is not touched here; mutate-the-pin recorded
  - id: X2
    claim: "The page's Promote gate unlocks only on a confirmation the page itself recorded (its own confirm pass), never on the payload's how; a served result whose every mapping reads confirmed leaves Promote locked until the person confirms"
    proof: test_ui_sitl_replay.py drives the served-confirmed shape and asserts Promote locked, then the confirm pass and asserts unlocked; mutate-the-pin recorded
  - id: X3
    claim: "The seventh envelope opening (0127 D3's discipline): the 409 ERR_JOB_TERMINAL on cancel is declared, and the ROUTE-SIDE new codes are declared where their operations live -- row A's replacement-while-running refusal and row D's POST /sitl/cases duplicate-id refusal, both at 422 on POST /sitl/cases, read from A's and D's own records rather than guessed. Row D's SECOND code is raised inside the run task: it is a Job.error.code with no operation to hang on, so it is left undeclared exactly as P16M5-09 records, and the form question goes to P16R-O. The codes are named in the response description prose, the only form the document uses today (openapi.json:1196); the per-operation inventory and its pin are P16R-O's work and this row does NOT pre-empt the form it chooses"
    proof: the status-code set pin quoted before and after; **test_declared_error_codes_are_each_deliverable (:759-885) is the pin that actually fires** -- its `with_400` EXACT set (:873-883) has eight operations and `/sitl/cases` is not one, and its `with_body <= with_422` rule already covers the 422s; test_jobs.py:342-388 extended so the 409 body validates against ErrorEnvelope.schema.json; a new assertion that the frozen cancel operation declares 409 -> ErrorEnvelope. NOT the served-equals-frozen pin: `:1330-1352` compares `set(paths)` only and cannot see a status code at all
  - id: X4
    claim: "The decision record (0020 D6: the untrusted-content declaration's promise, 0149 D2/0152 D3) names the enum, the re-stamp, the page gate and the opening's contents, states the P16M13-07 correction (0152's only-mechanism premise was false of the reply path until this row), and quotes 0161 D17 verbatim"
    proof: the record's path and decision list in the evidence
evidence: v2-p16r-e-confirmed-is-a-persons-word.txt
```

## What this block is

`0149` D2 and `0152` D3 promised a person confirms every column binding before a case can be
promoted; the model's reply could write the word itself and the page believed it. This row
closes that on the model, at the route and on the page, and, because it opens the frozen
contract anyway, carries the declarations two earlier rows owe and the 409 owed since `P15B-01`.

## Method

1. Re-run F1–F4; halt on drift. Read the four entries and the **409 half** of `P16M5-09`
   (the entry itself is `P16R-O`'s, which closes the rest). Read `0127` D3's opening
   discipline and its API_VERSION census before touching `contracts/`. **Read `P16R-A`'s and
   `P16R-D`'s records** for the exact code names and the status each chose — this row declares
   what they raise and must not invent either.
2. Record first (X4). Then X1 (model, route, request schema), X2 (the page gate), X3 (the
   opening: `openapi.json` and the two schemas, the status-code pin, the census), mutating
   every pin.
3. Narrow scope: `pytest backend/tests/test_sitl_replay_route.py backend/tests/test_ui_sitl_replay.py
   backend/tests/test_envelope_freeze.py backend/tests/test_jobs.py -q` to a file.
   (`test_contracts.py` left the set with the write_set entry: `ALL_SCHEMA_FILES` is `P16R-M`'s.)
   Preflight; close.

## Budget

`0161` D18. Estimate ~106k (reading ~28k). Inside the band.

## Halt conditions

- A code this row must declare does not yet exist in the tree (row A or D not `done` on the
  board): halt back to the board rather than declare a code nothing raises.
- The served-equals-frozen pin cannot be made green without a second schema change this
  brief did not name.
- A `400` or a `409` on `POST /sitl/cases`. Rows A and D refuse at **422**, the only status the
  operation declares; a 400 there would move `with_400`'s exact set, which is a different
  decision from this row's opening and is not in it.
- Two failed mechanical attempts at any step.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The enum keeps four values.** `match_columns` stamps `how="confirmed"` itself at
  `replay.py:706`, and `SitlReplayResult.schema.json:37-44` enumerates
  `exact, normalized, model, confirmed`. A three-value `Literal` would contradict the same exit
  criterion's *served enum equals the frozen file's*. What narrows is the reply.
- **There is no schema-vs-model pin for `SitlReplayResult`.** It appears exactly ONCE in
  `test_envelope_freeze.py` — the prose at `:708-716` saying it is *deliberately not here*, because
  it is hand-written so `cases` can `$ref` the parked `SitlTestCase.schema.json`. So X1's pin is new
  and narrow, and it must not stray into `ALL_SCHEMA_FILES`, which is `P16R-M`'s `P16M5-06`.
- **The status pin that fires is `test_declared_error_codes_are_each_deliverable` (`:759-885`)**, not
  the served-equals-frozen pin: that one (`:1330-1352`) compares `set(paths)` and sees no status at
  all. Inside it, `with_400` is an EXACT set of eight operations and `/sitl/cases` is not among them;
  `POST /sitl/cases` declares `200, 401, 422, 500`, so rows A and D refuse at **422** and this row
  declares them there.
- **`POST /jobs/{job_id}/cancel` declares `200, 401, 404, 500`** — no 409 — which is `P15B-01`
  exactly. `routes/jobs.py:164` carries no `responses=`, and nothing under `backend/app` does
  (`grep -rn -E "responses\s*=" backend/app --include=*.py` → 0), so *declare and serve* below the
  path level is `P16R-O`'s open question, not something this row can quietly deliver.
- **`docs/plans/v2/P16R-E.md` is tracked and LF-only (CR=0) before and after this edit.**

## Carried in from P16R-D

`0080` decision 1's forward-append, written at `P16R-D`'s close (record `0165`, closing
`DEF-67`). This row's method step 1 reads it for the code names and statuses it declares.

- **`ERR_SITL_CASES_DUPLICATE_ID` exists and is UNDECLARED.** Minted at
  `backend/app/routes/sitl.py` as a module-level literal beside
  `ERR_SITL_CASES_RUN_IN_PROGRESS`. `POST /sitl/cases` raises it as an explicit
  `APIException` at **422** — `status.HTTP_422_UNPROCESSABLE_ENTITY` — when the posted set
  names any case id more than once. It is the **first** statement of
  `replace_sitl_cases`, in front of `P16R-A`'s job-store read, so the two refusals this
  operation makes are, in order: duplicate id, then run-in-progress. This row's opening
  declares it at 422 alongside `P16R-A`'s, exactly as this brief's last bullet already
  anticipated ("rows A and D refuse at **422** and this row declares them there").
- **`ERR_SITL_RUN_DUPLICATE_CASE_ID` exists and stays UNDECLARED — deliberately.** Minted
  at `backend/app/sitl/run.py` and carried in its `__all__`. It is a `SitlRunFailure`
  raised as the **third** stage of `sitl_run_task`'s guard chain, so it reaches a caller
  only as the `error_code` on a job row. It has **no HTTP operation**, which is
  `P16M5-09`'s point and this row's own record: do **not** add it to `contracts/`. `0165`
  decision 9 states this; nothing is owed here beyond leaving it alone.
- **Both exact code censuses moved 115 → 117** at `P16R-D` (`test_ui_generate.py` and
  `test_ui_sitl_replay.py`). If this row mints a code, the delta is taken from whatever
  those pins read at the time, never from 117.
- **`replay.py` was NOT touched by `P16R-D`** — it was `forbidden` to that row and
  `git diff --stat` over it is empty at its close. `build_case` still numbers its one case
  `case_id(1)`, and `test_sitl_replay.py` now pins that BY NAME
  (`test_a_built_case_is_numbered_case_001_and_that_stays`). This row writes `replay.py`;
  that pin is a neighbour to be kept green, not a constraint on `ReplayMapping.how`.
