# P16R-O — the error codes in the contract: every operation names the codes it can answer, and a pin holds the list

```yaml
block: P16R-O
lane: L4                  # contracts/openapi.json, contracts/schemas/, test_envelope_freeze.py; serial
dep: [P16R-E, P16R-F, P16R-L]   # every row that mints a code in a ROUTE module lands first, because this row's census reads those modules: E's opening declares the 409 and rows A and D's codes (E deps on both); F coins ERR_GENERATE_RESULT_UNREADABLE in routes/generate.py; L coins ERR_FORMALIZE_BUDGET_TOO_SMALL in routes/requirements.py. G's is an ERR_JOB_ code on the executor, outside a route module -- see the halt below
autonomy: ping
model: opus-5             # 0134 D5 point 2; a mechanical opening under 0127 D3's discipline; takes a record because it is an envelope edit
records: ["0161 D1", "0161 D17", "0161 D18", "0161 D22", "0127 D3", "0030 D6", "0027", "0134 D5", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then P16M5-09, P16M5-08, P16M4-16 by id
  contracts/openapi.json: all                                  # the 44 operations, read whole: the row edits their responses
  backend/app/ui/app.js: [385, 1018]                           # ERROR_HELP: opens at :385, closes at :1018. [1,260] held the URL constants and not one ERR_ token
  backend/tests/test_envelope_freeze.py: [560, 660, 936, 961, 1330, 1352, 1562, 1600, 2400, 2480, 2708, 2735, 2793, 2830]   # the status-code set pin (:866-885); the verify shape pin (:936-961); THE served-equals-frozen pin is at :1330 and compares set(paths) only; :1582 and :2730 compare a whole response object and so fire on any per-response addition; P16M5-08's deploy substring pin at :2820-2826
  backend/tests/test_ui_generate.py: [1, 130]                  # the ERROR_HELP table reader and test_the_census_is_not_vacuous (:115). test_ui_skeleton.py holds NO census -- its only ERR_-ish line, :230, points elsewhere
write_set:
  - contracts/openapi.json
  - contracts/schemas/
  - backend/tests/test_envelope_freeze.py
  - backend/tests/test_contracts.py
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-o-error-codes-in-the-contract.txt
forbidden:
  - backend/app/
  - backend/eval/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "codes appear in the frozen document only inside the prose of eight 4xx descriptions (16 distinct codes); ErrorEnvelope.code carries no enum; the 43 other route codes appear nowhere in it (P16M5-09, P16M4-16)"
    at: 64e5148
    rederive: 'grep -c -e "ERR_" contracts/openapi.json; grep -o -E "ERR_[A-Z_]+" contracts/openapi.json | sort -u | wc -l'
  - id: F2
    claim: "the verify result 404 description names two of its four codes (P16M5-08)"
    at: 64e5148
    rederive: 'grep -n -e "No such verification job, or the job has produced no report yet" contracts/openapi.json'
  - id: F3
    claim: "P16M4-16's 54 is a FIVE-MODULE count (sitl, verify, generate, config, jobs) and there are sixteen route modules; app.js names 115 distinct ERR_ tokens because the page composes sentences for codes it never receives. Nothing is copied: this row re-derives the census across all sixteen route modules AND the modules they raise through, by script at execution, and quotes the output"
    at: 64e5148
    rederive: 'grep -o -E "ERR_[A-Z_]+" backend/app/ui/app.js | sort -u | wc -l; ls backend/app/routes/*.py | wc -l'
exit:
  - id: X1
    claim: "0161 D17 (answer 16, 'The document is the authority'): every one of the 44 operations lists, in a machine-readable place (an x-error-codes extension per response or an enum on the response's ErrorEnvelope code), every code it can answer, derived from the product by a census the evidence quotes, not from the prose; the eight prose-only mentions become declarations; the verify result 404 names all four"
    proof: a new pin in test_envelope_freeze.py holds, per operation, the declared code list equal to the census of codes that operation can ANSWER. The census cannot be the route module alone: the 401 pair (ERR_NO_SESSION_TOKEN, ERR_UNAUTHORIZED) is raised in backend/app/auth.py on every protected operation, the SITL guard codes in sitl/interlock.py, the replay codes in sitl/replay.py, and jobs.py imports ERR_JOB_NOT_FOUND and ERR_JOB_TERMINAL from executor.py. So the census is: AST over the route module's `code=` keyword values (Name AND string literal -- P16M4-16 found two literals used eight times each) PLUS the raising modules that operation reaches (auth.py, sitl/interlock.py, sitl/replay.py, executor.py), or a per-operation map the record declares and the pin checks in BOTH directions. Every module is READ, none is written -- `backend/app/` stays forbidden, which also keeps L1's routes/ingest.py (4 codes, in the census) out of this row's writes. mutate-the-pin (drop one code) recorded
  - id: X2
    claim: "The FROZEN document is the authority and the new per-operation pin reads it against the product census; the status-code set pin reads the set E declared. THE SERVED HALF IS NOT BUILDABLE IN THIS ROW and is not silently dropped: measured at execution as step 1 and recorded, `grep -rn -E \"responses\\s*=\" backend/app --include=*.py` returns ZERO -- no route decorator declares any error response and main.py installs no custom openapi hook -- so the served document declares no 401, 404 or 500 anywhere, and giving it any means editing route decorators under backend/app/, which this row forbids and which includes lane L1's routes/ingest.py. The served-versus-frozen comparison therefore STAYS at the path level (test_the_served_path_set_is_exactly_the_frozen_path_set, :1330-1352, which compares set(paths)), and X3's record states that deferral, its cost and who it goes to. The board row promises the served half: if the executing session judges the deferral impermissible, it HALTS to the operator rather than opening backend/app/ on its own"
    proof: the zero-result grep with its exit code in the evidence; the path-level pin quoted unchanged; the record's deferral paragraph. Note the two pins that compare a WHOLE response object -- :1582 and :2730 -- fire on any per-response addition and are amended, never weakened
  - id: X3
    claim: "The record for the opening (0127 D3's discipline) states the machine-readable form chosen, quotes 0161 D17 and answer 16 verbatim, lists the codes added per operation, AND carries X2's deferral in its own words: what the served document declares today (nothing), what declaring it would cost (a responses= edit on every route decorator under a forbidden path, one of them L1), and that the path-level comparison is what holds until then"
    proof: the record's path and its per-operation table in the evidence
evidence: v2-p16r-o-error-codes-in-the-contract.txt
```

## What this block is

The convention question `P16M4-16` forwarded and the gate answered: the frozen document is the
authority on which error codes each address can answer. A client of the API can then rely on
it; today 43 codes the tool answers are in no document. Mechanical, after row E's opening.

## Method

1. Re-run F1–F3; halt on drift. Read the three entries and `0127` D3; confirm `P16R-E` **and
   `P16R-F` and `P16R-L`** are `done` on the board first-hand (E's opening declares the 409 and
   rows A and D's codes; F and L each coin one, in `routes/generate.py` and
   `routes/requirements.py`). Measure the served document's error
   responses — the zero-result grep in X2 — and put it in the evidence before deciding anything.
2. Derive the per-operation code census from the route modules by AST (the evidence quotes
   it), then write it into the document (X1), extend the two pins (X1, X2), write the record
   (X3). Mutate the new pin.
3. Narrow scope: `pytest backend/tests/test_envelope_freeze.py backend/tests/test_contracts.py -q`
   to a file. Preflight; close.

## Budget

`0161` D18. Estimate ~121k (reading ~34k: `openapi.json` whole is 86 kB and is read whole
because every operation is edited). Inside the band.

## Halt conditions

- `P16R-E`, `P16R-F` or `P16R-L` not `done` (halt back to the board rather than declare a code
  twice, or miss one this row's census would then contradict).
- A code the census finds that no operation can be assigned to (a product question: candidate,
  not a guess). The job-row codes are the known case: `P16M5-09` found all eight absent from
  `openapi.json`, and `P16R-G` mints a ninth — a job-row code is answered on the `Job` envelope,
  not by an operation, so the record says which side of D17 it sits on rather than forcing it in.
- **Opening `backend/app/` to serve the codes** (X2's deferred half). Halt to the operator.
- Two failed mechanical attempts; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The served document declares no error responses at all.**
  `grep -rn -E "responses\s*=" backend/app --include=*.py | wc -l` → **0**, and `main.py` mentions
  `openapi` only in two comments (`:289`, `:307`) — no custom hook. That is why X2's served half is
  not buildable inside a write_set that forbids `backend/app/`.
- **Codes an operation answers are raised outside its route module.** `auth.py:64/:76` hold
  `ERR_NO_SESSION_TOKEN` and `ERR_UNAUTHORIZED` (the 401 on every protected operation);
  `sitl/interlock.py` and `sitl/replay.py` hold the guard codes the document already names in prose;
  `routes/jobs.py` imports two from `executor.py`. A census that is *AST over the route module*
  alone therefore cannot equal *every code it can answer*.
- **The counts, re-derived**: sixteen `.py` modules under `backend/app/routes/`; **138** distinct
  `ERR_` tokens under `backend/app/**/*.py`; **76** across the five modules `P16M4-16` measured
  (`config.py` contributes 0). Per module: `sitl.py` 34, `generate.py` 31, `verify.py` 21,
  `requirements.py` 14, `source.py` 8, `ingest.py` 4, `context.py` 3, `jobs.py` 3, the rest 0.
  `ingest.py`'s four are in the census and are **read only** — it is lane L1.
- **`app.js`'s `ERROR_HELP` runs `:385` to `:1018`** (the table opens at `:385`, its `};` closes at
  `:1018`). The old `[1, 260]` range held URL constants and no `ERR_` token.
- **`test_ui_skeleton.py` holds no census.** Its only near-hit is `:230`, a docstring pointing at
  `test_ui_graphview.py`'s network-call-site census. The `ERROR_HELP` census lives in
  `test_ui_generate.py`.
- **Two freeze pins compare whole response objects** — `:1582` (`sitl[method]["responses"][code] ==
  response`) and `:2730` (`preflight["responses"][code] == response`) — so any per-response addition
  fires them. The served-versus-frozen pin at `:1330` compares path SETS only.
- **`docs/plans/v2/P16R-O.md` is tracked and LF-only (CR=0) before and after this edit.**
