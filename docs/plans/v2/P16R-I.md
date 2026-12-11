# P16R-I — the page tells the truth after a backend restart and never silently does nothing on a click

```yaml
block: P16R-I
lane: L2                  # backend/app/ui/app.js; the page tests; serial
dep: [P16-M]
autonomy: ping
model: opus-5             # 0134 D5 point 2; page-only, no record
records: ["0161 D1", "0161 D4", "0161 D18", "0161 D22", "0134 D5", "0146 D1", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then the seven entries by id (P16M6-01/-02, P16M7-02/-03/-04/-06/-07)
  backend/app/ui/app.js: [845, 865, 1240, 1260, 1660, 1800, 2900, 2916, 3000, 3060, 6080, 6200, 6400, 6435, 6710, 6725, 6805, 6820, 7030, 7100, 7210, 7245, 7460, 7550, 7770, 7860]   # pollJob :1671; readEditedRequirements :2907 (P16M6-02's OTHER site) and the cases editor; ALL THREE Stop pairs, not just the deploy one -- showSitlDeployCancel :6091, showSitlRunCancel :7039, showSitlReplayCancel :7465, each with its press handler (:6408-6414, :7218-7224, :7521-7527) and its tick; the record reader; the replay confirm pass
  backend/app/ui/index.html: [2430, 2445, 2525, 2540, 2738, 2760]   # the three hidden Stop controls: #sitl-deploy-cancel :2438, #sitl-replay-cancel :2532, #sitl-run-cancel :2745. [1,60] reached none of them, and the file is 2,790 lines. READ ONLY -- it stays out of write_set
  backend/tests/test_ui_sitl_deploy.py: [1, 60, 300, 420, 540, 575]   # and the EXISTING tick pin at :544-549 that X1 collides with
  backend/tests/test_ui_sitl_replay.py: [1, 60, 480, 600, 945, 965]   # and the existing tick pin at :952-958
  backend/tests/test_ui_sitl_cases.py: [1, 60, 400, 520, 795, 815]    # and the existing tick pin at :801-807
  backend/tests/test_ui_sitl.py: [1, 60, 300, 400]
  backend/tests/test_ui_browse.py: [50, 60, 160, 180]          # THE file-wide markup pin: test_the_script_never_uses_inner_html at :161-177. test_ui_skeleton.py holds neither it nor _function_body (grep -c _function_body -> 0)
  backend/tests/test_ui_generate.py: [95, 110, 1990, 2030]     # the ONLY module that covers the requirements editor, which is P16M6-02's second site
write_set:
  - backend/app/ui/app.js
  - backend/tests/test_ui_sitl_deploy.py
  - backend/tests/test_ui_sitl_replay.py
  - backend/tests/test_ui_sitl_cases.py
  - backend/tests/test_ui_sitl.py
  - backend/tests/test_ui_generate.py       # the requirements editor's only tests (X2's second site)
  - docs/verification/evidence/v2-p16r-i-page-truth.txt
forbidden:
  - backend/app/sitl/
  - backend/app/routes/
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "pollJob has two exits that skip the journey's stop hook, so three Stop controls stay live after a dead poll (P16M6-01), and every tick re-enables a Stop the press disabled (P16M7-07)"
    at: 64e5148
    rederive: 'grep -n -e "function pollJob(journey, jobId, token, waitedMs, consecutiveErrors)" backend/app/ui/app.js; grep -n -e "showSitlDeployCancel(false);" backend/app/ui/app.js'
  - id: F2
    claim: "two editors throw TypeError on a JSON primitive under strict mode (P16M6-02, P16M7-06): doc.approval is assigned on whatever the parse returned"
    at: 64e5148
    rederive: 'grep -n -e "doc.approval = \"draft\";" backend/app/ui/app.js'
  - id: F3
    claim: "the deploy record reader swallows three 404 codes by status (P16M7-02) and a refused confirm pass discards the table and the typing (P16M7-03)"
    at: 64e5148
    rederive: 'grep -n -e "if (result.status === 404) {" backend/app/ui/app.js; grep -n -e "clearSitlReplayResult();" backend/app/ui/app.js'
exit:
  - id: X1
    claim: "pollJob runs the journey's stop hook on every exit, so a dead poll leaves no live Stop control and a Stop the person pressed stays disabled through later ticks (P16M6-01, P16M7-04, P16M7-07)"
    proof: THE SUBSTRING SHAPE, in the three modules that own the three journeys -- test_ui_sitl_deploy.py, test_ui_sitl_cases.py (the run) and test_ui_sitl_replay.py -- each asserting through `_function_body` that pollJob's two error exits reach the journey's stop hook before returning, and that each `showSitl*Cancel(true)` and each tick respects the stopping flag. NOT a node-driven harness: `page_functions.js` is an untracked scratchpad file from another session, no test module runs node, and the workflow installs none (`grep -rn '\"node\"' backend/tests/*.py .github/workflows/*.yml` finds nothing). Not test_ui_sitl.py either -- it holds no Stop or tick pin. The three EXISTING tick pins this collides with are test_ui_sitl_deploy.py:544-549, test_ui_sitl_cases.py:801-807 and test_ui_sitl_replay.py:952-958, each asserting `showSitl*Cancel(true) in tick`; they move with the fix, amended not weakened. mutate-the-pin recorded for each
  - id: X2
    claim: "BOTH editors -- readEditedRequirements (app.js:2907, whose doc.approval assignment is at :3025) and readEditedSitlCases -- guard a JSON primitive (a number, a string, null) with the page's own refusal sentence instead of a TypeError (P16M6-02, P16M7-06). The requirements editor is P16M6-02's own site and the earlier wording dropped it"
    proof: test_ui_sitl_cases.py feeds each primitive to the cases editor and test_ui_generate.py feeds each to the requirements editor -- its ONLY test module; `grep -rln readEditedRequirements backend/tests/` names no other -- each asserting the sentence; mutate-the-pin recorded for both
  - id: X3
    claim: "The deploy record reader distinguishes the three 404 codes by code and shows each one's own sentence (P16M7-02); a refused confirm pass keeps the table and the typing and shows the refusal beside it (P16M7-03)"
    proof: test_ui_sitl_deploy.py asserts three sentences for three codes; test_ui_sitl_replay.py asserts the table survives a refused pass; mutate-the-pin recorded
  - id: X4
    claim: "The page's structural pins hold: the file-wide markup pin -- test_ui_browse.py's test_the_script_never_uses_inner_html (:161-177), which strips comments and asserts innerHTML, outerHTML, insertAdjacentHTML and document.write absent from the WHOLE script -- and every function-body pin over the functions this row edits are green, and no innerHTML is introduced"
    proof: test_ui_browse.py's run tail and each page module's, in the evidence. (test_ui_skeleton.py holds neither pin and is not touched by this row.)
evidence: v2-p16r-i-page-truth.txt
```

## What this block is

Four S1 page bugs the reviewing blocks logged as candidates and the gate raised to fixes
(answer 3), two of them around a Stop button on a controller run, plus two *with* halves
(`P16M7-04`, `P16M7-06`) and one S5 raise (`P16M7-07`, raised by `P16-M`, not asked for by
`P16-M7`). Page only; no record. The `P16-M6`/`P16-M7` sessions' probe harness
(`page_functions.js`, `dom_census.py`) is **untracked scratch in those sessions' own
scratchpads and cannot be run from here**; the page tests load functions by name through
`_function_body`, which is the shape to reuse and the only shape this suite can run.

## Method

1. Re-run F1–F3; halt on drift. Read the seven entries and the cited regions only — `app.js`
   is 8,738 lines and is not read whole.
2. X1, X2, X3 in order, mutating each pin; X4 last.
3. Narrow scope: the five page test modules, output to a file. Preflight; close.

## Budget

`0161` D18. Estimate ~135k (reading ~45k: thirteen `app.js` regions of roughly 600 lines — the
five originals were about 410 — plus `index.html`'s three control blocks and the test modules'
cited regions). Inside the band; the whole-file read of `app.js` (8,738 lines) would not be.

## Halt conditions

- A fix that needs a route or a schema change (the record reader's codes are declared
  already; if one is not, that is row E's or O's).
- Two failed mechanical attempts at any step; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **`P16M6-02` has two sites and the brief had one.** `readEditedRequirements` is at
  `app.js:2907` and its `doc.approval = "draft"` at `:3025`;
  `grep -rln -E "readEditedRequirements|saveRequirements|requirementsEditorRefusal" backend/tests/`
  names exactly one module, `test_ui_generate.py`, which was in neither set.
- **`test_ui_skeleton.py` holds neither pin the brief attributed to it.** `grep -c _function_body`
  → **0**, and it contains no `innerHTML`. The file-wide markup pin is
  `test_ui_browse.py:161-177`; `_function_body` is defined separately in each of
  `test_ui_sitl.py:97`, `test_ui_sitl_deploy.py:119`, `test_ui_sitl_cases.py:158`,
  `test_ui_sitl_replay.py:180`. The module left the write_set because nothing in it is edited.
- **No node harness can run here.** `grep -rn '"node"' backend/tests/*.py .github/workflows/*.yml`
  returns nothing, and `page_functions.js` is untracked scratch in the `P16-M7` session's
  scratchpad — reproducible only beside that file.
- **Three Stop pairs, not one**: `showSitlDeployCancel` (`:6091`), `showSitlRunCancel` (`:7039`),
  `showSitlReplayCancel` (`:7465`), with press handlers at `:6408-6414`, `:7218-7224`, `:7521-7527`.
  The old `app.js` ranges held nothing between `6200` and `6870`, so two of the three pairs and all
  three existing tick pins were unread.
- **`index.html`'s controls are at `:2438`, `:2532`, `:2745`** in a 2,790-line file; `[1, 60]` was
  the header.
- **The ledger's wave table calls this row `L4 (page, serial)` at `FINDINGS.md:121`** while the
  brief and `PROGRESS.md:498` say **L2**, which `V1_SLICE_MASTER_PLAN.md:289` supports
  (`backend/app/ui/**` is L2). The brief is right; the `P16-M` session corrected the ledger cell.
- **`docs/plans/v2/P16R-I.md` is tracked and LF-only (CR=0) before and after this edit.**
