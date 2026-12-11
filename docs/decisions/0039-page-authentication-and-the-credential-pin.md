# 0039 — P3-A: how the page authenticates, where the token may live, and the re-expression of the credential pin

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P3-A` (`PROGRESS.md:107`), lane `L2`, `dep:P1-G,P1-F` (both `done`). Brief:
  `docs/plans/v1-slice/P3-A.md` @ `a4261f5`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md:899` routes L2 UI work to Sonnet, reason
  *"Mechanical, against a frozen envelope"*. The brief's "Model routing" section asked the
  operator to choose **knowingly** rather than inherit that row, on the ground that this
  block is not mechanical: it carries a safety-critical credential question, a conflict
  between a frozen record and the test that pins it, and a body of behaviour no gate here
  can check. The operator chose Opus at this session's gate. Recorded because it is a
  departure from the routing table, not an oversight of it.
- **Decided by:** the user, 2026-08-15, at this **execution** session's B1 gate. Three
  questions put **one at a time**, each in plain language with its real-world cost and a
  named recommendation, per `V1_SLICE_MASTER_PLAN.md` §11.4. This follows the
  `P2-E`/`P2-F` shape (execution session puts the questions, the record transcribes them)
  rather than `P2-G`'s answered-at-authoring deviation. Verbatim answers appear under each
  decision below and in `docs/verification/evidence/m2-p3a-workspace.txt` §B1.
- **Scope:** `docs/decisions/` (this file only), `backend/app/ui/index.html`,
  `backend/app/ui/app.js`, `backend/tests/test_ui_skeleton.py` (**exactly four
  assertions**, per decision 3), `backend/tests/test_ui_workspace.py` (new),
  `docs/verification/evidence/m2-p3a-workspace.txt`. `contracts/openapi.json` is
  **deliberately not touched** — this block declares no endpoint, and `0028` decision 4
  settled that a page owes that document no entry. Lane `L1`
  (`backend/app/graph/**`, `backend/app/routes/ingest.py`) untouched. `frontend/**`
  untouched (`0018`).
- **Amends:** the **pin** attached to `0028` decision 2 — decision 3 below. `0028`
  decision 2's **rule** is unchanged and its reach is widened. No other record is amended.
- **Related:** `0018` (the UI substrate and its five constraints, constraint 1 in
  particular), `0026`/`0027` (the frozen envelopes and the project-path rules), `0028`
  (what `P1-G` settled and what it left here by name), `0019` (why this block pushes
  nothing), `0038` (the precedent of a record committed alone, ahead of its code),
  `run-block` §5 (auth/token halts and takes a record) and §6 (the `OBSERVED:`
  designation).

## Context

`P1-G` built a page that reads two committed JSON fixtures and calls nothing. `0028`
decision 1 placed that page and its assets **outside** the authenticated set, because the
token is checked only in an `Authorization` header (`auth.py:20`,
`security_scheme = HTTPBearer(auto_error=False)`) and a browser navigating to a URL sends
no header — so a protected `/ui` is not "harder to reach", it is unreachable by a human.
`0028` decision 2 then forbade the served bytes from carrying the token, and `0028`'s
"Not decided here" named `P3-A` as the owner of the gap between the two: **a page anyone
can open, which must call endpoints nobody can reach without a credential.**

Both endpoints this block needs are behind that credential — `app.include_router(ingest…,
dependencies=protected_dependency)` at `main.py:96` and `jobs` at `main.py:103`, under
`protected_dependency = [Depends(verify_bearer_token)]` at `main.py:94`. There is no
unauthenticated read of job state anywhere.

All eighteen facts the brief asserted were re-derived at B0, line numbers included, and
**seventeen held exactly** — including every corrected `main.py` citation the brief
supplied for `0028`. One correction was found and is recorded here because the page
depends on it: `JobModel`'s wire field is **`type`**, not `job_type` (`backend/app/jobs.py:49`);
`job_type` is only the keyword argument to `create_job_async`. A page reading `job.job_type`
would render `undefined`.

## Decision 1 — the page obtains the token from the human at runtime, and nothing else changes about authentication (SAFETY-CRITICAL)

**Operator's answer, verbatim:** *"(a) The page asks you to paste the token
(Recommended)"*.

**Decision.** The page renders a field into which the operator pastes the value they
configured as `AUTOMATIONAI_IPC_TOKEN`. The page holds that value client-side only and
sends it as an `Authorization: Bearer <value>` header on every call it makes. **No token
is baked into any served byte and none is templated in at serve time** — `0028` decision 2
is untouched and remains binding. No bootstrap endpoint, no cookie, no query-string token,
no second port, no second credential scheme is added.

**Stated as the rule this record is required to state — what may be reached without a
token, and where a token may live:**

1. **Reachable without a token:** exactly what `0028` decision 1 enumerated — `GET /ui`
   and the committed static files beneath `/ui/` — plus the pre-existing `GET /health` and
   `GET /`. **This block adds no file to that directory and no route to that set.** The
   unauthenticated surface is byte-for-byte the same set of URLs it was before this block.
2. **Where a token may live:** in the operator's own environment, where they set it; in
   the browser tab that the operator pasted it into (decision 2 below); and in the
   `Authorization` header of a request in flight. **Nowhere else.** Not in a committed
   file, not in a served response body, not in a URL, not in a log line, not on the server
   side of this page.

**Reason.** This is the only option on the table that adds **no new way of proving
identity** and therefore contradicts no frozen record. The header is the same header, the
comparison is the same `secrets.compare_digest` (`auth.py:72-74`), and the refusal is the
same `401`. `0018` constraint 1 forbids a *second identity path*; a human typing the
existing credential into the existing scheme is not one. The two alternatives both cost
more than they save: running the demo under `AUTOMATIONAI_DEV_NO_AUTH=1` would make a flag
whose entire design is "explicit dev opt-in, never the default" (`auth.py:3-6`) into the
way the product is shown to work, and would hand `P3-C` — the block that writes into a
user's real files — no credential story at all; a bootstrap endpoint, a cookie or a URL
token were each put to the operator at `P1-G` and declined, and each needs `0018` amended
before it is even available.

**`401` semantics are untouched**, as `run-block` §5 requires this record to state
explicitly. What `401` means, when it fires, how the token is compared
(`secrets.compare_digest`, `auth.py:72-74`), and the fail-closed behaviour when no token
is configured (`auth.py:50-70`, raising `ERR_NO_SESSION_TOKEN`) are exactly as they were.
No protected route becomes reachable. **`AUTOMATIONAI_DEV_NO_AUTH` is not consulted by
anything this record adds, is not required to run the page, and must not become the
documented way to use it.**

**What this costs, stated plainly:** the operator copies the token they configured and
pastes it into the page once per browser tab. If they paste the wrong value they get the
same `401` any other caller gets, and the page says so.

**Pin.** The credential pin of decision 3 below, executed **with a token configured** so
it cannot pass vacuously, plus `test_unlocking_the_page_did_not_unlock_the_api`
(`test_ui_skeleton.py:116-128`) continuing to pass **unedited** — it asserts
`POST /ingest` still answers `401` without a credential, which is what proves this record
opened nothing.

## Decision 2 — the pasted token survives a reload and dies with the tab

**Operator's answer, verbatim:** *"Survives refresh (Recommended)"*.

**Decision.** The page stores the pasted value in `window.sessionStorage` under the key
`automationai.session-token`. `sessionStorage` and **not** `localStorage`: the value is
scoped to the one tab and is discarded when that tab closes, rather than persisting on
disk across browser restarts.

**Reason, and the trade stated rather than defaulted into.** Memory-only storage is
strictly safer in the abstract and was offered as such. It also means re-pasting the token
after **every** reload — including the reloads an operator performs precisely because the
page is misbehaving, which is the first thing anyone does. `sessionStorage` is readable by
any script running on that origin; on this page that set is empty, because `0018`
constraint 2 (offline-first, which `0017` did **not** descope) forbids the page from
loading anything from a network origin, and the server binds `127.0.0.1` only. The
operator was given both costs and chose reload-survival.

**Pin: none is available, and that is stated rather than implied.** Which browser storage
a script uses is script behaviour, and fact 12's constraint is absolute — there is no
`package.json` and no `node_modules` in this repository and `0018` constraint 3 forbids
adding either, so **no gate here can observe it.** The `OBSERVED:` artifacts under
`run-block` §6 are the only evidence this decision will ever have, and the evidence file
says so in those words.

## Decision 3 — `0028` decision 2's pin is re-expressed as a rule about the secret's value, and widened in the same edit

**Operator's answer, verbatim:** *"(a) Rewrite the test to guard the secret, and widen it
(Recommended)"*.

**The conflict this resolves.** `0028` decision 2 forbids a served file containing "the
session token or any value read from `AUTOMATIONAI_IPC_TOKEN`" — a rule about **the
secret's value**. The assertions `P1-G` wrote to pin it went further and banned two
**names**: `test_ui_skeleton.py:148` asserts `"Authorization" not in body`, `:149` asserts
`"AUTOMATIONAI_IPC_TOKEN" not in body`, and `:161-162` apply both to every file under
`backend/app/ui/**`. Decision 1 requires the page to send a header literally named
`Authorization`, and telling the operator which environment variable holds the token
requires naming it. **The test is therefore stricter than the record it pins, and
`CLAUDE.md` forbids deleting an assertion to make code pass.** Halting and recording is
the sanctioned route; this decision is that record.

**Why a header name is not a credential.** `Authorization` is the name of a standard HTTP
request header. It is written in `auth.py`, in `0028` itself, in
`contracts/openapi.json`'s security scheme, and in `test_ui_skeleton.py:238` — which
constructs `{"Authorization": f"Bearer {SENTINEL_TOKEN}"}` in the very file that bans the
string elsewhere. Knowing that a server reads a bearer header tells an attacker nothing
they did not already know from the HTTP specification. **Why an environment variable's
name is not a credential.** `AUTOMATIONAI_IPC_TOKEN` is a public identifier: it is declared
at `auth.py:22`, named in this project's documentation, and printed in the server's own
warning text (`auth.py:53-59`). Naming the variable tells an operator where to look; it
discloses no value.

**Removed — exactly four assertions, and no others:**

| Line | Assertion removed |
|---|---|
| `test_ui_skeleton.py:148` | `assert "Authorization" not in body, url` |
| `test_ui_skeleton.py:149` | `assert "AUTOMATIONAI_IPC_TOKEN" not in body, url` |
| `test_ui_skeleton.py:161` | `assert "AUTOMATIONAI_IPC_TOKEN" not in text, path` |
| `test_ui_skeleton.py:162` | `assert "Authorization" not in text, path` |

**Strengthened, in the same edit — the protection that matters gets wider, not narrower:**

1. `test_served_page_and_script_carry_no_session_token` covered **two URLs**, `/ui` and
   `/ui/app.js`. It now covers **every file under `backend/app/ui/**` fetched over HTTP**,
   with the token set in the environment, asserting the configured value appears in no
   response body. This is the check that carries real force: the realistic leak is a
   server templating the secret into a response, and it is now checked on every served
   byte rather than on two of them.
2. `test_no_committed_ui_file_contains_a_credential` asserted **only the two name bans and
   no value rule at all**. It now asserts the token value is absent from every committed
   file under that directory.

**The honest limitation, stated so it cannot be misread later as equivalent coverage.**
The file-level value assertion in (2) is **weaker** than the response-level one in (1). A
committed file is static, and the real token's value is unknown at commit time, so what
(2) can check is the absence of the test's own sentinel — it guards against a sentinel
being committed, not against an unknown real token being pasted in by a future author. (1)
is non-vacuous because the environment genuinely holds the value while the request is
made. Both are kept; only (1) should be relied on.

**Authority and its limit.** This edit is made on the operator's answer plus this record,
in that order, and **not** on the executing session's own authority. The executing session
may edit **only** the four assertions tabulated above. `test_ui_skeleton.py`'s fixture
pins (`:203`, `:225`, `:253`), its offline pin (`:170-195`), its schema-absence pin
(`:280`) and `test_unlocking_the_page_did_not_unlock_the_api` (`:116-128`) all pass
**unedited**. If the required edit turns out to be wider than these four lines, that is a
new undetermined question and the block halts under `run-block` §7.

## Decision 4 — one page that grows sections; no second unauthenticated surface is created

**Operator's answer, verbatim:** *"(a) One page that grows sections (Recommended)"*.

**Decision.** The workspace controls are added to the existing `backend/app/ui/index.html`
above the result list `P1-G` built. **No second document is served, and no file is added
to `backend/app/ui/**`.** The two files this block edits are already members of the
enumerated set `0028` decision 1 unlocked.

**Reason.** `0028`'s "Not decided here" states that serving a second page is adding an
unauthenticated surface and owes its own record. Choosing one page means that clause is
**not engaged at all** — there is nothing new to enumerate, justify or secure. The token
is entered once and every later pane can use it without re-entry; the `P4-A` rehearsal is
"open one address and work down the page". The cost the operator accepted is that by
`P3-C` the page is doing four jobs and will be long to scroll.

**Pin.** `test_ui_is_absent_from_the_generated_schema` (`test_ui_skeleton.py:280`) and
`test_ui_assets_are_served_and_are_the_committed_bytes` (`:93-113`) both pass unedited;
the new credential test of decision 3 enumerates the directory, so a file added later is
caught rather than silently inheriting the unauthenticated footing.

## The `OBSERVED:` designation — conferred by the brief, ratified at the gate

The `P3-A` brief conferred the **UI-observed** designation on itself under `run-block` §6,
stating on its face that it was a decision the brief made rather than deferred, and
inviting rejection. It was put to the operator at this session's opening gate and
**accepted**. Operator's answer, verbatim: *"Accept the conferral (Recommended)"*.

**Closure rests on the automated pins, not on the observation.** If the observation is
performed and the page is visibly wrong, the block **halts** rather than closing on a
recorded defect. The enumerated artifacts are the three the brief named —
`docs/verification/evidence/p3a-ui-workspace.png`,
`docs/verification/evidence/p3a-ui-refusal.png` and
`docs/verification/evidence/p3a-backend.txt` — each to be recorded in the evidence file
with its SHA-256, or the evidence must state plainly that the observation was not
performed. No other `OBSERVED:` line is permitted in this block, whatever else is seen.

## Decided in flight under §6.4, with the pin named

Reversible, adding no public contract. The brief listed each of these as in-flight in
advance; `V1_SLICE_MASTER_PLAN.md` §6.4 permits them provided the pin is named and the
decision recorded.

| Decision | Pin |
|---|---|
| The page calls exactly two API URLs: `POST /ingest` and `GET /jobs/{job_id}` | a test extracting **every** root-relative string literal from `app.js` and asserting each resolves to something the application actually serves — a declared path in `app.openapi()["paths"]`, a non-schema route, or a `StaticFiles` mount prefix. A literal ending at a path template's first `{` resolves against that template. Any literal it cannot resolve is **named in the evidence**, not skipped |
| The polling loop stops on `succeeded`, `failed`, `cancelled` | a test parsing the `TERMINAL_STATES` literal out of the script text and asserting set equality with `backend.app.routes.jobs.TERMINAL_STATES` (`routes/jobs.py:12`). **This pins the list, never the loop** — that the script *stops* on those states is unprovable here and the evidence says so |
| Polling interval 1000 ms; give up after 600 consecutive polls (~10 minutes), after 5 consecutive transport failures, or immediately on `404` | **none available** (fact 12). Stated here, in a code comment, and in the evidence. A give-up condition is required rather than optional: a page polling an unknown id forever is a hang with no error |
| The `400 ERR_INGEST_PATH_REJECTED` refusal is surfaced as a **configuration** problem, and the same guidance is on the page *before* the operator types | a test asserting the served HTML names `AUTOMATIONAI_PROJECTS_DIR`, states the relative-and-forward-slashed rule, and carries the worked example. Enabled by decision 3; banned by `:149`/`:161` until this record |
| The worked example is `AUTOMATIONAI_PROJECTS_DIR=testdata` with project path `project` | the same test asserts the example is root-relative and forward-slashed. It is honest: `testdata/project/` is committed and holds 49 files |
| The `P1-G` fixture list **stays** on the page until `P3-B` | `test_ui_skeleton.py:203`, `:225`, `:253` keep passing unedited |
| Progress renders as a percentage plus the job's `phase_text`; `progress` is a float `0.0`–`1.0` and converting it is the page's job | none; script behaviour |
| The new pins live in a new module, `backend/tests/test_ui_workspace.py` | the module name is recorded in the evidence. A new module rather than an append, because `test_ui_skeleton.py` is `P1-G`'s record and decision 3 already touches it |

## Consequences

- **`P3-B`** (`dep:P3-A`) inherits a page that already holds a token for the tab and a
  working authenticated-call pattern. It adds the browse pane to the **same document**
  under decision 4 and needs no credential question of its own. If it ever wants a second
  document, decision 4 does not pre-authorise one — `0028`'s "Not decided here" clause is
  still live and that block would owe its own record.
- **`P3-C`** (`dep:P3-B,P2-F,P2-G`) inherits the credential story decision 1 establishes,
  which is the point of settling it here: the block that writes into a user's real project
  files under `0038` now has an authenticated caller and does not have to invent one. It
  also owns the full `ErrorEnvelope` → readable-message mapping (SWEEP-A); this block
  surfaces exactly **one** error shape, the `400`, because `0028` Consequences already
  obliged it to.
- **`P4-A`** (`dep:P3-C`) rehearses the journey twice on a clean clone. Under decisions 1
  and 4 that rehearsal is: start the backend with `AUTOMATIONAI_IPC_TOKEN` and
  `AUTOMATIONAI_PROJECTS_DIR` set, open one address, paste the token once, and work down
  the page. **It must not be rehearsed under `AUTOMATIONAI_DEV_NO_AUTH=1`** — that would
  demonstrate a configuration this record deliberately declined.
- **`W6-B` / `DEF-17b`** — `backend/app/ui/**` is packaged by nothing; no PyInstaller spec
  exists anywhere in the tree, re-verified at this block's B0. This block adds no file to
  that directory, so it adds no new packaging obligation, but the standing one is
  undischarged. Named as owed there, not solved here.
- **Anyone auditing the unauthenticated surface** reads `0028` decision 1 for the
  enumeration and this record's decision 1 for the rule that nothing was added to it.

## Not decided here

- **The general `ErrorEnvelope` → readable-message mapping (SWEEP-A).** `P3-C`'s, by its
  board row. This block surfaces the `400 ERR_INGEST_PATH_REJECTED` shape only.
- **Graph visualisation.** `P3-B`'s, per `0018` Consequences and `0028` Consequences,
  both of which assign it to that block by name.
- **Whether the page behaves correctly at runtime.** No gate in this repository can prove
  any script behaviour, and `0018` constraint 3 forbids adding one. The `OBSERVED:`
  artifacts are the only evidence, and they prove one run on one machine.
- **Serving any second page or any non-committed asset.** `0028`'s clause stands
  unamended; decision 4 declines to engage it rather than settling it.
- **Any change to `AUTOMATIONAI_DEV_NO_AUTH`.** It remains an explicit dev opt-in. This
  record neither uses it nor removes it.
- **Token rotation, expiry, or a logout control.** The token lives for the tab and dies
  with it. Nothing here gives it a lifetime beyond that, and no block owns that question.
- **The `AUTOMATIONAI_DATA_DIR` standing obligation** (`PROGRESS.md:239-240`, re-scoped by
  `0038` decision 8). Still owed, still unowned. This block adds no write path.
