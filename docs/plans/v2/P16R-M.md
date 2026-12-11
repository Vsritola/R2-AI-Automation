# P16R-M — tests-only pins: the next drift fails a test instead of passing one

```yaml
block: P16R-M
lane: L4                  # backend/tests/** and one prompts README; serial
dep: [P16-M]
autonomy: ping
model: opus-5             # 0134 D5 point 2; tests only
records: ["0161 D1", "0161 D18", "0161 D20", "0161 D22", "0131 D6", "0027", "0134 D5", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then the ten entries by id
  MILESTONE_2_MASTER_OUTLINE.md: [100, 101]                    # DEF-64's entry and owner line
  backend/tests/test_envelope_freeze.py: [700, 780, 1615, 1660, 2430, 2500, 2560, 2600, 2642, 2696, 2833, 2855]   # the tuple pin (DEF-64); THE THREE WHOLE-DICT COMPARISONS X1 copies (:1615-1660, :2757-2790 head, :2833-2855, each popping $schema first at :1642/:2772/:2846); the seven-paths name AND the docstring that says SEVEN (:2479) with its eighth-path sentence (:2485) and the nine-entry list (:2489-2499); C13's round trip; SitlRunResult's round trip at :2642, the model X2 copies; the four-paths docstring at :2692
  backend/tests/test_contracts.py: [120, 170]                  # ALL_SCHEMA_FILES
  backend/tests/test_sitl_deploy.py: [1200, 1260]              # the leasable row a bare TestClient leaves (C38)
  backend/tests/test_sitl_route.py: [1, 40, 270, 280]          # the false prose at :14 AND its second copy in E7's docstring at :274, which P16M4-12 names explicitly
  backend/tests/test_smv_translation.py: [1250, 1280]          # the dead disjunction
  backend/tests/test_verification.py: [740, 760]               # the six-prompts name
  backend/tests/test_repair.py: [1945, 1965]                   # the one-one-two-one-one-one census name
  backend/prompts/README.md: all
write_set:
  - backend/tests/test_envelope_freeze.py
  - backend/tests/test_contracts.py
  - backend/tests/test_sitl_deploy.py
  - backend/tests/test_sitl_route.py
  - backend/tests/test_smv_translation.py
  - backend/tests/test_verification.py
  - backend/tests/test_repair.py
  - backend/prompts/README.md
  - MILESTONE_2_MASTER_OUTLINE.md
  - docs/verification/evidence/v2-p16r-m-tests-only-pins.txt
forbidden:
  - backend/app/
  - backend/eval/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "the schema-vs-model pin iterates the MODEL's keys only, so a dropped key is invisible (DEF-64, P16M5-04)"
    at: 64e5148
    rederive: 'grep -n -e "for key, value in model.model_json_schema().items():" backend/tests/test_envelope_freeze.py'
  - id: F2
    claim: "three test names state a count the body no longer holds: the seven sitl paths (nine), six agent prompts (seven), the one-one-two-one-one-one census (seven) (P16M11-05, P16M8-12, P16M10-11)"
    at: 64e5148
    rederive: 'grep -n -e "def test_the_only_sitl_paths_are_the_seven_the_records_authorise" backend/tests/test_envelope_freeze.py; grep -rn -e "def test_the_product_now_has_six_agent_prompts\|def test_the_prompt_version_census_is_one_one_two_one_one_one" backend/tests'
  - id: F3
    claim: "one assertion carries a dead disjunction arm (P16M11-08); the prompts README says six templates over seven (P16M3-18)"
    at: 64e5148
    rederive: 'grep -n -e "in latch or \"next(bLatched)\" in latch" backend/tests/test_smv_translation.py; grep -n -e "Six templates live here" backend/prompts/README.md'
  - id: F4
    claim: "three bare TestClients in test_sitl_deploy.py, the one at :1231 leaving a leasable sitl_run row behind (C38, P16M1-12 + P16M3-14); the four P16-H replay schema files are absent from test_contracts.py, zero with exit 1 being the passing form of the absence check (P16M5-06)"
    at: 64e5148
    rederive: 'grep -n -e "client = TestClient(app)" backend/tests/test_sitl_deploy.py; grep -c -e "SitlReplay" backend/tests/test_contracts.py'
exit:
  - id: X1
    claim: "DEF-64 closed: the tuple pin compares the two dicts whole with **$schema popped from the on-disk file (and asserted equal to https://json-schema.org/draft/2020-12/schema)** and title and description popped from both -- the exact shape the file already writes three times, at :1642-1647, :2772-2777 and :2846-2851. WITHOUT the $schema pop the comparison fails all 18 pairs on the first run: every file under contracts/schemas/ carries the key (grep -L finds none without it) and model_json_schema() never emits it. So a dropped key fails the pin; P16-A's mutation M09 (extra=ignore on SitlDeployRequest) now fails it; the register line reads closed by this row with its SHA"
    proof: the M09 mutation replayed against the new pin and caught -- **as a TEMPORARY edit to backend/app/routes/sitl.py:336, which is FORBIDDEN to this row: apply it, run the pin, restore the file and show its SHA-256 equal to HEAD's blob BEFORE anything is staged** (P16-A's own drill shape; `forbidden` beats `write_set` in staged-check, so an unrestored byte refuses the commit). mutate-the-pin recorded; the register line quoted
  - id: X2
    claim: "C13's round trip is built with deploy_job_id set and the file's type asserted both ways; the four P16-H schema files are in ALL_SCHEMA_FILES and SitlReplayResult is loaded by a test whose populated instance is dumped **exclude_unset** -- the route's own form at routes/sitl.py:1353 -- and validates, with the PLAIN dump asserted refused (it fails on cycles: None is not of type integer). Built on SitlRunResult's round trip at :2642, which P16M5-06 names as the model. The docstring that promised a round trip is made true or removed (P16M11-06)"
    proof: the two tests; mutate-the-pin recorded
  - id: X3
    claim: "The three stale count names are renamed to what their bodies hold **and the two docstrings that carry the same stale counts are corrected with them -- test_envelope_freeze.py:2479-2485 (*the list is now SEVEN paths*, over a nine-entry assert list) and :2692 (*The four paths declare post, post, post and get*)**, which is P16M11-05's Expected in full: the name AND the two docstrings say nine. The dead disjunction arm is removed with the assertion made stricter (not looser); the false prose at test_sitl_route.py:14 **AND :274** is corrected (P16M4-12: a REFUSED run creates no job row); C13's leasable row is driven to terminal or cancelled inside the test (P16M5-05); and the README says seven"
    proof: each line quoted before and after; the never-weaken rule checked by a grep for skip/xfail/noqa over the diff exiting 1
evidence: v2-p16r-m-tests-only-pins.txt
```

## What this block is

Eight pins that pin nothing or say the wrong number, one leasable controller-writing job row
left behind by a test, two prose lines. Tests only; `backend/app/` is forbidden, so a pin that
cannot be made true without a product change halts.

## Method

1. Re-run F1–F4; halt on drift. Read **the ten the table assigns to this row**: `P16M1-12`,
   `P16M3-14`, `P16M3-18`, `P16M4-12`, `P16M5-04`, `P16M5-05`, `P16M5-06`, `P16M11-05`,
   `P16M11-06`, `P16M11-08` (`PROGRESS.md`'s row lists the same ten). `P16M8-12` and
   `P16M10-11`, named in F2, are **record-only** entries whose renames ride `P16M11-05`; they
   are not owed exits. Then `P16-M5`'s probe for DEF-64.
2. X1 (DEF-64, with the M09 replay), X2, X3, mutating every pin that gains an assertion.
3. Narrow scope: the **seven** test modules in `write_set`, output to a file. Register line.
   Preflight; close.

## Budget

`0161` D18. Estimate ~78k (reading ~15k). Small.

## Halt conditions

- A pin that needs a product edit to become true (`backend/app/` is forbidden here).
- Two failed mechanical attempts; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **X1's comparison could not have passed.** `grep -L '"$schema"' contracts/schemas/*.json` lists
  **no** file — every schema on disk carries the key, and `model_json_schema()` never emits it. The
  three existing whole-dict pins each pop it first and assert its value:
  `test_envelope_freeze.py:1642`, `:2772`, `:2846`, each followed by `assert on_disk == generated`
  at `:1647`, `:2777`, `:2851`. X1 now names that pop.
- **The false prose has two copies**: `test_sitl_route.py:14` (the module docstring) and `:274`
  (E7's docstring, `"""E7: POST /sitl/run creates NO job row, and the jobs table says so.`), and
  the old `[1, 40]` range could not reach the second.
- **`P16M11-05` names two docstrings as well as the test name**: `:2478-2485` still says *the list
  is now SEVEN paths* above a nine-entry assert list, and `:2692` says *The four paths declare*.
  Both are inside the widened range.
- **The M09 replay edits a forbidden file.** `routes/sitl.py:336` is `SitlDeployRequest`'s
  `extra="forbid"`, and `backend/app/` is forbidden here. `CLAUDE.md`'s new item 4 makes `forbidden`
  beat `write_set` in `staged-check`, so the drill must restore the file byte-identically and prove
  it before staging — `P16-A`'s own shape (`v2-p16a-envelope-record.txt:811`: *every file restored
  byte-identical by SHA-256: YES*).
- **The board row for this row lists six files and the brief writes eight**; `test_verification.py`
  and `test_repair.py` hold two of the three stale count names
  (`test_verification.py:749`, `test_repair.py:1954`). The `P16-M` session corrected the board row.
- **`docs/plans/v2/P16R-M.md` is tracked and LF-only (CR=0) before and after this edit.**
