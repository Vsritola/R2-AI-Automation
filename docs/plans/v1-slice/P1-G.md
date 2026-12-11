# Block

**P1-G — the UI lane opens: one page served by the backend at `/ui`, built against the
frozen contract and committed JSON fixtures.** Lane `L2` · dep `P1-E` (done) · board row
proof field `ev:m2-p1g-ui-skeleton.txt`.

Authorized by the `PROGRESS.md` row. The row's own words: "UI lane opens: a page served
at /ui, built against the frozen contract and static JSON fixtures. Never waits on real
payloads."

**This is the first block that puts anything on a screen.** Everything before it is
engine and contract. `P3-A`, `P3-B` and `P3-C` all build on whatever shape this block
establishes, and `P3-A` carries `dep:P1-G` on the board.

**Scope:** create `backend/app/ui/`, serve it at `/ui` from the existing FastAPI app,
render one graph result read from a committed fixture, and discharge whichever of the
three questions below the operator answers. Nothing else. The graph *visualisation*
(Cytoscape.js or a flat list) is `P3-B`'s, not this block's — `0018` Consequences,
"Graph rendering", assigns it there by name.

**Lane L2 is parallel-safe, and that is not permission to fan out here.**
`CLAUDE.md`'s strict single-writer prohibition names lane L1, so it does not bind this
block. The operator's standing instruction against subagent and workflow fan-out is
separate and does bind; re-confirm it at the gate rather than inferring it from the lane.
**Lane L1 — `backend/app/graph/**` and `backend/app/routes/ingest.py` — is
write-forbidden to this block** even though tests here may freely *read* those modules.

**OBSERVED designation: see Q2.** Under run-block §6 the designation is conferred by the
plan and never self-declared by the executing session, so it is settled here or it is not
available at all. This brief does not confer it unilaterally — Q2 puts it to the operator,
with a recommendation.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §4 skill constraints, §5 safety-critical surfaces, §6 the OBSERVED rule, §7
halt form), decision `0018` (the UI substrate and its five binding constraints), decision
`0026` (the frozen envelopes), decision `0027` (which amended `0026` the day before this
brief was written — reading `0026` alone gives a stale contract), decision `0019`
(local-only closes).

# Local-only mode governs this block

Per `0019`, `close-block.ps1` runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens; nothing is pushed.
The session ends with a clean tree and a larger `ahead` count. Do not present that count
as a target.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 line 899 routes **L2 UI (HTML page) → Sonnet**, reason
"Mechanical, against a frozen envelope". The routing is valid and this block is routed —
but **the stated reason is weaker than when it was written**: `0027` moved that envelope
on 2026-08-13, one day before this brief. Four of its eight decisions change what a UI
consumes (facts 6, 7 and 8 below). A "mechanical" framing is exactly what invites a
session to skim past them. Raise it at the gate; do not silently re-route.

# Target files

| Path | Access |
|---|---|
| `backend/app/ui/**` | **new, lane L2.** The page, its assets, and the committed fixture(s) |
| `backend/app/main.py` | mount or include whatever serves `/ui`. Not lane L1 |
| `contracts/openapi.json` | **only** if Q3 is answered in the direction that declares `/ui`, and only behind decision `0028` |
| `docs/decisions/0028-*.md` | the record for whichever questions are answered. Confirm `0028` is still the next free number at B0 |
| `backend/tests/**` | the new pins. Reading L1 modules from a test is allowed and expected |
| `docs/verification/evidence/m2-p1g-ui-skeleton.txt` | machine-written transcripts + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |

**Write-forbidden for this entire session:** `frontend/**` (frozen by `0018`),
`backend/app/graph/**` and `backend/app/routes/ingest.py` (lane L1),
`backend/app/llm/**` and `routes/generate.py` / `routes/context.py` (lane L3),
`docs/decisions/0001`–`0027` (frozen records are never back-edited; the house convention
is a **new** record), and every existing file under `docs/verification/evidence/`.

**`backend/tests/test_envelope_freeze.py` is not write-forbidden, but editing it is a
halt signal.** Its pins are `0026` and `0027` expressed as code. If one fails, the answer
is a new record, not a rewritten assertion. Two of them bite this block directly — fact 8.

# Facts this brief already resolved — do not re-derive

Each verified first-hand while authoring, on 2026-08-14 at `eeace07`. Re-derive only if
you have reason to think the file moved under you. **Seven consecutive sessions have found
a wrong transcribed number in a handed-over document, including in P1-F's own brief — so
spot-check anyway, and record every correction.**

1. **Nothing serves a page today.** `grep -rn -e StaticFiles -e HTMLResponse -e
   FileResponse backend/app/ backend/tests/` exits **1 with empty stdout** — which *is*
   the passing result for that absence claim. `backend/app/ui/` does not exist.
2. **`backend/app/ui/**` is lane L2's home, named by the plan, not chosen here.**
   `V1_SLICE_MASTER_PLAN.md:271`, and `0018`'s Scope line names "a new `backend/app/ui/**`".
3. **Two endpoints are already unauthenticated, so the precedent exists.** `main.py:73`
   includes `health.router` with no `dependencies=`; `main.py:89-91` declares `GET /`
   directly on `app`. Every other router — `main.py:77-86` — carries
   `dependencies=protected_dependency`.
4. **The session token is header-only.** `auth.py:20`:
   `security_scheme = HTTPBearer(auto_error=False)`. A browser navigating to a URL sends
   no `Authorization` header, so a `/ui` behind `verify_bearer_token` is **unreachable
   from the address bar**. This is the fact that makes Q1 unavoidable.
5. **`StaticFiles`, `FileResponse` and `HTMLResponse` all import with no new dependency.**
   Probed at authoring with `./.venv/Scripts/python.exe`, exit 0: fastapi 0.109.2,
   starlette 0.36.3. Nothing needs adding to `backend/requirements.lock`, whose install
   gate runs `--require-hashes` (`preflight.ps1:70`).
6. **The response shape the page renders requires three fields, not two.**
   `contracts/schemas/GraphResult.schema.json` — `required: [nodes, edges, truncated]`,
   `additionalProperties: false`. `truncated` became required at `0027` decision 1, after
   `0026` froze the file without it.
7. **`/graph/query` never returns edges.** `0027` decision 2 and `routes/graph.py:21-35`:
   `edges` is always `[]` there by design; connections are `/graph/subgraph`'s answer. A
   screen built on a query response and expecting connections gets an empty array and no
   error.
8. **Two openapi pins bite anything added to `contracts/openapi.json`.**
   `test_envelope_freeze.py:479-500` asserts the declared status-code set is **exactly**
   `{200, 202, 400, 401, 404, 422, 500}`. `:529-560` asserts **every** operation declares
   `500`, that `422` appears only where a `requestBody` exists, and that `400` appears
   only on `POST /ingest`. A `/ui` entry must therefore declare `500`.
9. **`GET /` is already absent from `contracts/openapi.json`** — a drift `0027` reported
   under "Not decided here" and left as a candidate row, not a defect. It is the
   precedent whichever way Q3 goes.
10. **The cross-file `$ref` machinery a fixture pin needs already exists.**
    `test_envelope_freeze.py:71-98` — `_schema_registry()` and `graph_result_validator()`.
    `GraphResult.schema.json` is the only schema with cross-file refs, so a plain
    `jsonschema.validate` on it will not resolve.
11. **A real store bound to the live routes already exists as a test fixture.**
    `test_contracts.py:28-50`, `graph_backed_store`: indexes real `StructuredTextParser`
    output for `testdata/st/FB_Pump.TcPOU` and overrides `get_graph_store` through
    `app.dependency_overrides`. Node ids are deterministic because paths are
    repository-relative (`0013`). This is the cheapest honest source of a fixture.
12. **Preflight lints Python and nothing else.** `preflight.ps1:73/76/79` are
    `ruff check backend/`, `mypy backend/`, `pytest backend/tests`. Note `mypy` and `ruff`
    run over **`backend/`**, tests included — verifying with `mypy backend/app` reports
    Success while the gate fails.
13. **No JavaScript in this repository can be proven by any gate, and none may be added.**
    There is no `package.json` and no `node_modules` anywhere in the tree (`find` printed
    nothing). `0018` constraint 3 forbids a build step, a bundler, and `npm` in the
    repository, so a JS test runner is not merely absent — it is closed off by a frozen
    record. **Every claim about what the page's script does is unproven by machine.** A
    pytest can prove the file is served, that its bytes are what was committed, and that
    the fixture it names validates against the frozen schema. It cannot prove the page
    renders. This is the entire substance of Q2.
14. **None of the planned UI paths is gitignored.** `git check-ignore -v` on
    `backend/app/ui/index.html`, `backend/app/ui/app.js` and
    `backend/app/ui/fixtures/graph_query.json` exits 1 with no output — the passing result.
15. **No `m2-p1g-ui-skeleton.txt` exists yet**, so `board.ps1 -Check`'s reverse-drift rule
    is not armed against this row. 46 files sit under `docs/verification/evidence/`.
    Writing the evidence file before the row is `done` will fire the Stop guard — that is
    the guard working, not a defect.
16. **Packaging is not affected by this block.** No PyInstaller spec exists anywhere in
    the tree, and `installer/generate_manifest.py` hashes *build-output* directories
    passed as `label=path`, not the source tree. Bundling the page's assets is
    `W6-B`/`DEF-17b`'s question once a bundle exists. Name it in the evidence as owed by
    that block; do not solve it here.

# The three questions

**This brief decides none of them.** Put each to the operator **one at a time**, each with
its own options and its own recorded answer, in **plain language with the real-world cost
stated** — `V1_SLICE_MASTER_PLAN.md` §11.4 makes these human-gated precisely so the model
does not grant itself the answer, and an answer to a question the operator could not parse
defeats that. P1-F had an entire question round rejected on those grounds. Record all
answers verbatim in the evidence, attributed.

## Q1 — how a browser gets past the session token (SAFETY-CRITICAL)

**Auth/token is on run-block §5's halt-and-record list however reversible the edit looks.
This question halts, and its answer takes a decision record.**

Facts 3 and 4 set it up: the token is checked only in an `Authorization` header, and a
browser opening a URL cannot send one. So a `/ui` behind `verify_bearer_token` cannot be
opened by a human at all. `0018` constraint 1 says the page is "served from the existing
backend, on the existing authenticated localhost origin. No second web server, no second
port, **no second auth path**."

What is actually exposed in *this* block is small: the page's own HTML/JS/CSS and a
committed fixture, all of which are already in the repository and contain no project data
and no token. The decision matters because it is structural for `P3-A`, where the page
starts making real calls.

- **(a) Serve `/ui` and its assets unauthenticated**, on the same footing as `/health` and
  `GET /` already have (fact 3), with an explicit rider recorded: **the served page must
  never contain the session token**, and how the page acquires a token for real API calls
  is left open to `P3-A`. Cost: one more unauthenticated surface on a localhost-bound
  server. It leaks nothing that is not already in the repository. **Recommended** — it is
  the only option that contradicts no frozen record.
- **(b) Token in the URL** (`/ui?token=…`, the supervisor launches the browser with it).
  Cost: the token lands in browser history, the address bar and any proxy or log that sees
  the URL — and it is a **second auth path**, which `0018` constraint 1 forbids, so it
  needs a record amending `0018` as well.
- **(c) A cookie set by a small unauthenticated bootstrap endpoint.** Also a second auth
  path under `0018` constraint 1, and it adds a CSRF surface the header scheme does not
  have.
- **(d) Do not serve the page over HTTP in this block** — open the file from disk. Cost:
  contradicts the row and `0018` constraint 1, and a `file://` page cannot `fetch` a
  sibling JSON fixture, so the fixture would have to be inlined and thrown away at `P3-A`.

Whichever is chosen, the record must state it as a rule about **what may be reached
without a token**, not as an implementation note — and must say explicitly that `401`
semantics, when it fires, and how the token is compared are all unchanged.

## Q2 — "the page loads in a browser" is not a machine-checkable exit proof

`V1_SLICE_MASTER_PLAN.md:1038` gives this block the exit proof *"The page loads a fixture
graph in a browser."* Fact 13 is that **no gate in this repository can check that**, and
`0018` constraint 3 closes off adding one.

Run-block §6: the `OBSERVED:` designation is conferred by the plan and is **never
self-declared by the executing session**. A conferring brief must additionally enumerate
every artifact the tooling can export, each by filename and SHA-256. The outline confers
UI-observed on **`W8-D` only** (`MILESTONE_2_MASTER_OUTLINE.md:320`) and hardware-gated on
`M1-J` (`:324`). **P1-G is named nowhere**, so the designation is available only if this
brief grants it.

*A reading this brief is stating rather than assuming:* a screenshot that does not exist
yet cannot have its SHA-256 written into the brief. §6 is read here as requiring the brief
to **name each artifact by filename and require its SHA-256 be recorded with it**. If the
operator reads §6 more strictly, option (b) is the only conforming answer.

- **(a) Confer the designation and require the observation.** The block cannot close until
  a screenshot exists at a named path with its SHA-256 recorded. Cost: the operator must
  run the backend, open the page, and save a file before the block can close — and a
  binary lands in the repository.
- **(b) Do not confer.** Restate the exit proof machine-side: a test asserts `GET /ui`
  serves the committed bytes and that the fixture validates against the frozen schema.
  Record plainly in the evidence that **whether the page renders is not proven by this
  block** and is carried to `P3-A`/`P3-B`. Cost: the page could pass every gate and be
  visually broken, and nobody would find out until Phase 3.
- **(c) Confer the designation, but keep the machine pins as the closure gate.**
  **Recommended.** The `OBSERVED:` line becomes *permitted and backed by an enumerated
  artifact* if the operator looks; the block still closes on the pins if they do not, with
  the evidence saying so in as many words. Conferring costs nothing when unused, and **not**
  conferring forecloses it — under §6 the executing session cannot grant it later.

Under (a) or (c) the enumerated artifacts are: **`docs/verification/evidence/p1g-ui.png`**
(the page loaded in a browser, SHA-256 recorded beside it) and the backend's stdout for
that run, captured to a file and named the same way. No other `OBSERVED:` line is
permitted, whatever is chosen.

## Q3 — does `/ui` belong in `contracts/openapi.json`?

`0018` constraint 4 says the page "consumes the same frozen envelopes in
`contracts/openapi.json`" — that is about the JSON the page *reads*. It does not say
whether the page's **own** URL is described in the document. `CLAUDE.md` halts for
"anything touching a frozen HTTP envelope", and that document is the frozen contract, so
this is not an in-flight call.

Fact 8 is the concrete consequence: any operation added to that file must declare `500`,
and the declared code set is pinned exactly. Fact 9 is the precedent: `GET /` is served by
the app and absent from the document already.

- **(a) Declare it** — `GET /ui`, `200` with `text/html`, plus the `500` fact 8 requires.
  Cost: the document starts describing human-facing pages as well as the machine contract,
  and every future page owes an entry.
- **(b) Do not declare it, and record why.** **Recommended.** The document describes the
  JSON API that clients — the page itself, and v1.1's WPF client — program against; a
  human-facing page is not part of that surface. Recording it as a **rule** also converts
  the existing `GET /` omission from an ambiguous drift into a stated position, which is
  worth more than the entry would be. Cost: `contracts/openapi.json` is then knowingly not
  a complete list of what the server answers, and the record must say that in plain words.

# Decidable in flight (§6.4), with the pin named

Reversible, no public contract. `V1_SLICE_MASTER_PLAN.md` §6.4 permits deciding these in
flight **provided the pin is named and the decision is recorded in the evidence.** Listed
so the session does not burn an operator round-trip on them.

| Decision | Pin that must exist before it counts as decided |
|---|---|
| `/ui` as a route returning `FileResponse` vs a `StaticFiles` mount | a test asserting `GET /ui` returns `200` with a `text/html` content type, on the footing Q1 settled |
| Whether the fixture is fetched at runtime or inlined into the script | if fetched, a test asserting the fixture URL returns the committed bytes; if inlined, a test asserting the inlined text parses as JSON and validates |
| The fixture's filename and directory under `backend/app/ui/` | the validating test names the path, so a rename breaks a test instead of the page |
| **How the fixture is produced.** It must come from real output, not be hand-written — the DEF-23 lesson, restated at `test_contracts.py:32-38`: hand-built fixtures hid a defect from both sides of the seam | **Preferred:** a test that drives `POST /graph/query` against the `graph_backed_store` fixture (fact 11) and asserts the committed file equals the response body. **Fallback if ordering or ids make exact equality brittle:** validation through `graph_result_validator()` plus non-empty `nodes` plus a committed regeneration script. **State which was used and why, in the evidence** |
| Whether a second fixture covers the `truncated: true` case | that fixture validates too. Note honestly that the *banner* it drives is script behaviour and unprovable (fact 13) |
| The page's markup and styling | the offline assertion in exit criterion 4. No CSS framework, nothing vendored that is not needed (`0018` constraints 2 and 3) |

# The method

1. **B0 — re-derive, do not trust this brief.** Confirm facts 1–16 still hold, line numbers
   included. Confirm `0028` is the next free decision number. Record every correction in
   the evidence, including any this brief got wrong.
2. **B1 — the questions.** Q1, Q2, Q3, one at a time, in plain language with costs.
   **Q1 gates every line of serving code**; if the operator defers it, the block does not
   proceed — say so and stop, per run-block §7.
3. **B2 — the record.** Write `0028` in the `0026`/`0027` house shape: decision / reason /
   citation per numbered item, a Consequences section naming `P3-A`, `P3-B` and `P3-C` by
   name, and an explicit "Not decided here".
4. **B3 — the page.** `backend/app/ui/`, the fixture, and the serving seam in `main.py`.
   Smallest thing that renders one graph result and states plainly when `truncated` is
   true — `0027` decision 1 made that field required so a partial answer can never be
   mistaken for a complete one, and a page that hides it defeats the field.
5. **B4 — the pins.** Serving, fixture-validates-against-schema, fixture-from-real-output,
   and the offline-assets assertion.
6. **B5 — evidence, preflight, close.** Assemble the evidence file **in Python**, not
   PowerShell (read parts as `utf-8-sig`, write UTF-8 LF without BOM). Do **not** author a
   `## CLOSE STANZA` header — `close-block.ps1` writes its own and you will get two.

# Execution steps

Narrow the test scope during the block and send output to a file; the full suite runs in
preflight (`CLAUDE.md`, context economy). `./.venv/Scripts/python.exe` — a bare `python`
on PATH has no pytest. Run `ruff check backend/` and `mypy backend/` **before** preflight;
both cover tests, and finding out inside a ten-minute detached preflight costs one of the
two fix attempts.

Before the close commit, assert the staged set by derivation (`git status --porcelain`,
`git diff --cached --name-only`) against the Target files table. Halt on any unexpected
path, any `*.db` / `-wal` / `-shm`, or any expected file missing. `close-block.ps1` stages
**only** `PROGRESS.md` and the evidence file — everything else must be committed before it
runs. The precedent is two commits per block, and the proof SHA the row ends up citing is
the *implementation* commit, not the close.

`close-block.ps1` outruns a 600s timeout and its `-WhatIf` prints `HALT` *after* the mode
line; read the mode line, not the halt. Run it detached, watch `git rev-parse HEAD` against
the pre-close SHA rather than grepping its stdout (which replays `git log`), then
`dotnet build-server shutdown` to release the pipe.

# Failure protocol

Two targeted fix attempts on any preflight gate, then halt. **Never weaken a gate** — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
That covers `test_envelope_freeze.py` with particular force: a failing pin there is a
message from `0026`/`0027`, not an obstacle.

If a question here turns out to be underdetermined in a way the operator's answer does not
settle, halt per run-block §7: state what is undetermined, which record should have
determined it, and what you did **not** do. Set the row to `blocked` with the reason.
Commit nothing speculative, and do not offer a best guess in the same breath.

# Repo state at authoring time (2026-08-14)

Derived, not remembered — and stale the moment the next commit lands. Re-derive with
`git status -sb` and `scripts/board.ps1 -State`.

- `HEAD` = `eeace07803a9c618da89fc12988e6a2e2c6e7c51`, tree clean, `ahead 78`.
- `origin/main` (live `ls-remote`) = `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`.
- `scripts/board.ps1 -Check` PASS at 45 rows.
- One OPEN ledger entry, `W5-D2 push 1` — a **different** block, so the block-scoped rule
  legitimately passes. Not a defect.
- `pytest backend/tests --collect-only -q` = **434** tests.
- Both hooks firing: `.smoke.log` 66 lines, `.stop-check.log` 73. Both gitignored — re-read
  them, do not infer.

# Exit criteria

1. `GET /ui` serves the page from the existing backend and port, on the auth footing Q1
   settled, proven by a test asserting the status, the content type, and that the body is
   the committed file rather than a placeholder. **The served bytes contain no session
   token** — asserted, not assumed.
2. The page renders a graph result from a committed fixture and states plainly when
   `truncated` is true. A test asserts the fixture validates through
   `graph_result_validator()`, carries a non-empty `nodes` array, and carries `truncated`.
3. The fixture derives from real output by whichever pin the in-flight table's row was
   satisfied with, and the evidence says which and why.
4. No asset reaches a network origin: a test asserts the served HTML and script contain no
   `http://` or `https://` reference and no `<script src>` outside `backend/app/ui/`
   (`0018` constraint 2, offline-first, which `0017` did **not** descope).
5. Whatever Q3 settles about `contracts/openapi.json` is true in the file, and
   `test_envelope_freeze.py`'s two openapi pins still pass **unedited**.
6. Decision `0028` records Q1 — required by run-block §5 however the answer falls — plus
   whichever of Q2 and Q3 were answered, and states plainly what is still owed and by whom.
7. Nothing under `backend/app/graph/**`, `backend/app/routes/ingest.py` or `frontend/**`
   is modified, proven by the staged-set derivation.
8. Preflight's gates exit 0; `close-block.ps1 -BlockId P1-G` writes the evidence and ticks
   the row.
