# P16R-C — DEF-69: the tool fills in the full name, a member is admitted only when a person approved it and the PLC confirms it, and the seam is one assertion

```yaml
block: P16R-C
lane: L4                  # backend/app/sitl/replay.py, staging.py, cases.py, run.py's check_names; the prompt; serial
dep: [P16-M]
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (widens what a run may write; the interlock's inventory)
records: ["0161 D1", "0161 D6", "0161 D7", "0161 D18", "0161 D20", "0161 D22", "0157 D2", "0149 D2", "0113 D5", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 741, 994]   # the answered sheet; the P16-M3 section whole
  MILESTONE_2_MASTER_OUTLINE.md: [100, 106]                    # DEF-69's entry and owner line
  backend/app/sitl/replay.py: all
  backend/app/sitl/staging.py: all
  backend/app/sitl/cases.py: [130, 250, 300, 340, 575, 725]   # SitlTestCase :140, DraftedCase :204, CasesReply :228, _unseen_segments :311 (P16M3-02's cite), check_case :324, promote :580, generate_cases :650-718 where promote is called. The old [1,120,380,520] read none of them                # check_case and the model
  backend/app/sitl/run.py: [540, 580]                          # check_names
  backend/app/sitl/deploy.py: [320, 360]                       # _probe and symbol_info
  backend/app/routes/sitl.py: [1270, 1340]                     # the candidate list shown to the model; the promote
  backend/prompts/sitl_cases.md: all
  backend/prompts/telemetry_replay.md: all
  backend/tests/test_sitl_replay.py: all
  backend/tests/test_sitl_cases.py: [120, 230, 285, 460]      # CODE :129, IDENTIFIERS :140, a_drafted_case's bare bStart/bRunning :176-186, and the dotted-path pin :441-452 -- the four the ledger cites and X1 will move
  backend/tests/test_sitl_run.py: [1, 120, 680, 800]          # the a_deploy_record / a_case helpers and the only check_names tests in the suite (:700, :706, :716, :784), which X2's three arms extend
  backend/tests/test_sitl_deploy.py: [720, 800]
write_set:
  - backend/app/sitl/replay.py
  - backend/app/sitl/staging.py
  - backend/app/sitl/cases.py
  - backend/app/sitl/run.py
  - backend/app/sitl/deploy.py
  - backend/app/routes/sitl.py
  - backend/prompts/sitl_cases.md
  - backend/prompts/telemetry_replay.md
  - backend/tests/test_sitl_replay.py
  - backend/tests/test_sitl_cases.py
  - backend/tests/test_sitl_deploy.py
  - backend/tests/test_sitl_replay_route.py   # drives the import path with bare vars (:181, :746, :785); X1 changes what it observes
  - backend/tests/test_sitl_cases_route.py    # drives the draft path with bare vars (:646-648); likewise
  - backend/tests/test_sitl_run.py
  - MILESTONE_2_MASTER_OUTLINE.md
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-c-def69-qualified-names.txt
forbidden:
  - backend/app/sitl/ams.py
  - backend/app/sitl/ads_client.py
  - backend/app/executor.py
  - backend/app/ui/
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "identifiers_for returns every bare word the masked code contains, so the candidate list the model sees holds no qualified name and ST keywords with the variables (P16M3-01)"
    at: 64e5148
    rederive: 'grep -n -e "def identifiers_for" backend/app/sitl/replay.py'
  - id: F2
    claim: "the deploy inventory names a PROGRAM's variables prefix.name, one level deep, never a member (P16M3-03)"
    at: 64e5148
    rederive: 'grep -n -e "prefix}.{name}" backend/app/sitl/staging.py'
  - id: F3
    claim: "the drafter's prompt teaches bare names in its own rule and members in its own examples (P16M3-02, P16M3-03)"
    at: 64e5148
    rederive: 'grep -c -e "must appear in the code you were shown" backend/prompts/sitl_cases.md; grep -c -e "tonDebounce.Q" backend/prompts/sitl_cases.md'
  - id: F4
    claim: "the seam is untested: the only replay test naming a symbol path binds one the deterministic arm already spells, and no test drives a drafted or imported case through check_names (P16M3-16)"
    at: 64e5148
    rederive: 'grep -n -e "def test_deterministic_mapping_binds_columns_that_are_symbol_paths" backend/tests/test_sitl_replay.py; grep -l -e check_names backend/tests/*.py | xargs grep -l -e inventory_from_staged | wc -l'   # the second command is the load-bearing half and must print 0: ZERO test files hold both tokens. Counted, not exit-coded -- xargs answers 123 here, not 1. Without it a later test closing the seam would leave F4 green
exit:
  - id: X1
    claim: "0161 D6 (answer 5, 'The tool fills in the full name'): at import and at draft time a bare name is qualified against the deploy inventory and the qualified name is what the case carries and the review table shows; a bare name matching more than one program is refused with both spellings in the message and the tool never guesses; ST reserved words leave identifiers_for; the prompt's rule and examples teach qualified names"
    proof: test_sitl_replay.py and test_sitl_cases.py drive a bare column and a bare drafted var through to a case whose vars are qualified; a two-program fixture asserts the ambiguity refusal names both spellings; mutate-the-pin recorded for each. NO NEW ERROR CODE IS MINTED: the ambiguity refusal answers with the existing ERR_REPLAY_UNKNOWN_VARIABLE at import (replay.py:199, raised by check_mappings at :826) and through CaseShapeError's retry path at draft. A new code would move two exact censuses -- test_ui_generate.py:377 and test_ui_sitl_replay.py:1282 -- and need an app.js sentence, none of which this write_set holds, and contracts/ is forbidden here; minting one is a halt
  - id: X2
    claim: "0161 D7 (answer 6, 'Only members a person approved, confirmed on the PLC'): check_names accepts MAIN.fbPump.Q only when MAIN.fbPump is a declared inventory entry -- that half is NEW and is this row's edit -- AND the PLC confirms that exact member at run start, which is the EXISTING lookup and adds no PLC read: resolve_types (run.py:679-708) already calls connection.symbol_info for every case variable at :1069 and refuses ERR_SITL_RUN_FAILED for one it cannot look up, before the first write (0144 D6). Note the ordering, which forbids putting the PLC half inside check_names: check_names runs at :1057, EIGHT LINES BEFORE the connection is opened at :1065. A member whose root is not declared is refused by check_names with the existing ERR_SITL_RUN_VAR_NOT_DEPLOYED; one the PLC does not confirm is refused by resolve_types; each message names which half failed; the writable set grows by exactly the approved names"
    proof: test_sitl_run.py drives an approved member through check_names against a double that confirms it (accepted) and one that does not (refused), and a member under an undeclared root (refused); mutate-the-pin recorded for each of the three arms
  - id: X3
    claim: "The seam is one assertion (P16M3-16): a drafted case and an imported case both pass check_names against the inventory the same fixture deployed, in one test that would have caught DEF-69 at 0157"
    proof: the test named in the evidence; mutate-the-pin (re-bare one name) recorded
  - id: X4
    claim: "DEF-69's register entry reads closed by this row with its SHA, and the record for this row quotes 0161 D6 and D7 and answers 5 and 6 verbatim, states the ambiguity rule and the code it answers with, states THE INVENTORY SOURCE the halt below settles, and states that NO NEW PLC READ IS ADDED -- the existing resolve_types lookup is the confirmation (0020 D6)"
    proof: the register line quoted; the record's path in the evidence
evidence: v2-p16r-c-def69-qualified-names.txt
```

## What this block is

The happy path of the feature `P16-H`/`P16-I4` built, measured broken on the installed product
(`0157` D2). Both halves are correct on their own and nothing joins them; the gate decided
where the join lives (answer 5) and how far a run may reach into a building block (answer 6).
Neither is re-put here.

## Method

1. Re-run F1–F4; halt on drift. Read the `P16-M3` section whole (`FINDINGS.md` 741-994).
   Confirm `docs/decisions/0161-*.md` exists and its D6/D7 read as answers 5 and 6 (quoted at
   `FINDINGS.md:387-400`); halt if the number or the D-numbering differs. Re-run
   `probe_pipeline.py`'s A3/A6/A7/A8 — the script is **not** in the evidence, only its digest;
   it is in the `P16-M3` session's scratchpad named at `v2-p16m3-review-pipeline.txt:75`.
   **Then answer the halt below before writing anything.**
2. Write the record (X4) quoting `0161` D6/D7 before any edit.
3. X1 first (the qualification at import and draft, the ambiguity refusal, the keyword set,
   the prompt), then X2 (the member rule and its run-start lookup), then X3 (the seam test).
   Mutate every pin.
4. Update the register line; narrow scope:
   `pytest backend/tests/test_sitl_replay.py backend/tests/test_sitl_cases.py backend/tests/test_sitl_deploy.py backend/tests/test_sitl_run.py -q`
   to a file. Preflight; close.

## Budget

`0161` D18. Estimate ~165k (reading ~57k: `replay.py` and `staging.py` whole, the two prompts,
`test_sitl_replay.py` whole, and the widened `cases.py`, `test_sitl_cases.py` and
`test_sitl_run.py` windows). Inside the band.

## Halt conditions

- **FIRST, AND BLOCKING: which deploy inventory qualifies a bare name at import and at draft
  time?** `0161` D6 says *qualified against the deploy inventory*, and **no import or draft
  request identifies one.** Measured: `SitlReplayRequest` carries `log_path, project,
  node_ids, strategy, budget, time_unit, window_start_ms, window_end_ms, deadband, mapping`
  (`routes/sitl.py:1087-1133`) and `SitlCasesGenerateRequest` carries `project, node_ids,
  strategy, budget` (`:430-452`) — neither has a `target_id` or a `deploy_job_id`, which only
  `SitlRunRequest` has (`:373`). `deploy_for` needs a target (`run.py:491`), and
  `staging.inventory_from_staged` needs a deploy **job id** and its staged copies
  (`staging.py:405-407`, reading `containers_dir(job_id)`) — so it is **not** a
  deploy-free option, whatever it looks like. The import task's own docstring says *nothing
  here reaches a target* (`routes/sitl.py:1242-1245`). The three candidates, none free:
  (a) a new declaration scan over the SELECTION's own containers, which is a new function and
  a new seam; (b) a named deploy record, which needs a new request field on a **frozen**
  schema — `contracts/` is forbidden here and the field would have to ride row `P16R-E`'s
  opening; (c) qualify at RUN instead, where the deploy record already exists
  (`run.py:1056`), which moves `0161` D6's *at import and at draft time* wording.
  **Each changes something the gate answered. HALT and put it; do not pick.**
- The member rule needs a change to the ADS client's public surface (row B's file).
- A qualification the inventory cannot resolve for a fixture the corpus already ships,
  beyond the two-program ambiguity case the gate decided.
- Two failed mechanical attempts at any step.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The inventory-source gap is real and is the halt above.** Every field of both requests was
  read; neither names a target or a deploy. `inventory_from_staged(job_id, staged)` reads
  `containers_dir(job_id)`, so it is a *deploy-scoped* scan, not a selection-scoped one — the
  review's option (a) was framed as needing no deploy record and that is wrong.
- **The PLC confirmation D7 asks for already exists.** `resolve_types` (`run.py:679-708`) calls
  `connection.symbol_info(name)` for every case variable and raises `ERR_SITL_RUN_FAILED` for one it
  cannot look up; it runs at `:1069`, before the first write, under `0144` D6. So no new PLC read,
  and X4 must not claim one. The ordering also matters: `check_names` is called at `:1057` and the
  connection is opened at `:1065`, so the PLC half **cannot** live inside `check_names`.
- **`check_names` refuses with `ERR_SITL_RUN_VAR_NOT_DEPLOYED`** (`run.py:545-585`) — the existing
  code X2 means by *the existing code*.
- **No new error code is needed anywhere in this row**, which is what keeps it clear of the two
  exact code censuses (`test_ui_generate.py:377`, `test_ui_sitl_replay.py:1282`) that rows A, D, G
  and L each move.
- **`docs/plans/v2/P16R-C.md` is tracked and LF-only (CR=0) before and after this edit.**

## Carried in from `P16R-A` (2026-09-08)

- **`test_sitl_cases.py:894`'s docstring is stale.** It reads *"**The consuming path.** `P16-G`
  reads through this and nothing else."* over `test_case_store_load_approved_refuses_an_unapproved_set`.
  Since `P16R-A` (record `0162` decision 1) the run executor reads the approved document through
  `case_store.load_approved_document()`, which carries the requirements digest beside the cases;
  `load_approved()` is that read narrowed to the cases and has no caller in the product. The pin
  itself still holds -- both wrappers share the one refusal body, `load_approved_document_at` -- so
  this is prose to true, not a test to move. `test_sitl_cases.py` is in this row's write_set and was
  not in `P16R-A`'s. A sibling pin over `load_approved_document` refusing an unapproved set would put
  the consuming read's own name in the module that guards it; `P16R-A` did not add one because the
  module is outside its write_set.
