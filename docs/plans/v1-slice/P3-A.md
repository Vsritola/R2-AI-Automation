# Block

**P3-A — the Workspace pane: the page stops reading fixtures and drives a real ingest.**
Lane `L2` · dep `P1-G`, `P1-F` (both `done`) · board row proof field
`ev:m2-p3a-workspace.txt`.

Authorized by the `PROGRESS.md` row (`PROGRESS.md:107`). The row's own words: "Workspace
pane: project-path field, ingest trigger, job progress polling /jobs/{job_id}".
`V1_SLICE_MASTER_PLAN.md:1059` states the exit proof as **"Ingest driven from the
browser."**

**This is the block where the page first touches a credential.** `P1-G` built a page that
reads two committed JSON files and calls nothing. Every endpoint this block needs is
behind `verify_bearer_token`, and decision `0028` deliberately left open — naming `P3-A`
as the owner — how a page served *without* a token makes calls that *require* one. That
question is on `run-block` §5's safety-critical list. **It halts and it takes decision
`0039`, however small the resulting diff looks.**

**Scope:** the workspace controls, the ingest call, the polling loop, the `400` refusal
made legible, the tests that can honestly pin any of it, and decision `0039`. Nothing
else. The graph *visualisation* is `P3-B`'s. The full `ErrorEnvelope` → readable-message
mapping (SWEEP-A) is `P3-C`'s and the board row says so; this block surfaces exactly one
error shape, for the reason fact 9 gives.

**Lane L2 is parallel-safe, and that is not permission to fan out.** `CLAUDE.md`'s
single-writer prohibition names lane L1, so it does not bind this block; `/make-plan` and
workflow fan-outs are constrained from L1 and `P3-A` is `L2`, so that constraint is not
what stops a fan-out here. The operator's standing per-session instruction is separate and
does bind — **re-confirm it at the gate, do not infer it from the lane.** **Lane L1 —
`backend/app/graph/**` and `backend/app/routes/ingest.py` — is write-forbidden to this
block** even though tests here may freely read those modules, and this block genuinely
needs to read `project_walk.py` to describe the path rules correctly.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §4 skill constraints, §5 safety-critical surfaces, §6 the `OBSERVED:` rule, §7
halt form), decisions `0018` (the UI substrate and its five constraints), `0026`/`0027`
(the frozen envelopes and the path rules), `0028` (what `P1-G` settled and what it left
here), `0019` (local-only closes).

# Local-only mode governs this block

Per `0019`, `close-block.ps1` runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens; nothing is pushed.
The session ends with a clean tree and a larger `ahead` count. **Do not present that count
as a target.**

# Model routing

`V1_SLICE_MASTER_PLAN.md:899` routes **L2 UI (HTML page) → Sonnet**, reason "Mechanical,
against a frozen envelope". `:903` routes PLAN work to the model of the lane being
planned, so this brief and its execution route the same way.

**Raise it at the gate; do not silently re-route.** The stated reason is weaker here than
anywhere it has been applied so far: this block is *not* mechanical against a frozen
envelope. It carries a safety-critical auth question, a conflict between a frozen record
and the test that pins it (Q2), and a body of behaviour no gate in this repository can
check (fact 12). The routing may still be correct — the diff really is small — but the
operator should choose it knowing that, not inherit it from a table row written for a
different kind of UI block.

# Target files

| Path | Access |
|---|---|
| `backend/app/ui/index.html` | the workspace markup, on whatever document count Q3 settles |
| `backend/app/ui/app.js` | the ingest call and the polling loop |
| `backend/app/ui/*.html` | **only** if Q3 is answered in the direction that adds a second document, and only behind `0039` |
| `backend/tests/test_ui_skeleton.py` | **editable only as Q2 settles it**, and never on the executing session's own authority — see Q2 |
| `backend/tests/**` | the new pins (a new module is fine and probably cleaner) |
| `docs/decisions/0039-*.md` | the record. Confirm `0039` is still the next free number at B0 |
| `docs/verification/evidence/m2-p3a-workspace.txt` | machine-written transcripts + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |

**Write-forbidden for this entire session:** `frontend/**` (frozen by `0018`),
`backend/app/graph/**` and `backend/app/routes/ingest.py` (lane L1),
`backend/app/llm/**` and `routes/generate.py` / `routes/context.py` (lane L3),
`contracts/openapi.json` (`0028` decision 4 settled that a page owes it no entry; this
block adds no endpoint, so it has no business in that file at all),
`docs/decisions/0001`–`0038` (frozen records are never back-edited; the house convention
is a **new** record), and every existing file under `docs/verification/evidence/`.

**`backend/tests/test_envelope_freeze.py` is not write-forbidden, but editing it is a
halt signal.** This block declares no endpoint and changes no envelope, so it should have
no reason to touch that file. If a pin there fails, something unintended happened.

# Facts this brief already resolved — do not re-derive

Each verified first-hand while authoring, on 2026-08-15 at `09836ea`. Re-derive only if
you have reason to think the file moved under you. **`0028`'s own line citations for
`main.py` are already stale** (fact 2) — that is the eighth handed-over document in this
project to carry a number that drifted, so **spot-check anyway, and record every
correction in the evidence.**

1. **The page today calls nothing.** `backend/app/ui/app.js` has exactly one `fetch`, at
   `:104`, against `/ui/fixtures/...`. It contains no `Authorization`, no token, no API
   path. `index.html` is 131 lines, all markup and inline CSS.
2. **`0028`'s `main.py` citations have drifted and the current numbers are these.**
   `0028` decision 1 cites `main.py:73`, `:77-86` and `:89-91`. The file has grown. Today:
   `app.include_router(health.router)` with no `dependencies=` is **`main.py:91`**;
   `protected_dependency = [Depends(verify_bearer_token)]` is **`:94`**; the ten protected
   routers are **`:95-104`** (`ingest` at `:96`, `jobs` at `:103`); `GET /` is
   **`:107-109`**; `GET /ui` is **`:126`** and the `StaticFiles` mount **`:138`**. The
   *substance* of `0028` decision 1 is unchanged — only the line numbers moved.
3. **Both endpoints this block needs are protected.** `POST /ingest` (`main.py:96`) and
   `GET /jobs/{job_id}` (`main.py:103`) both carry `protected_dependency`. There is no
   unauthenticated read of job state anywhere.
4. **The token is header-only and compared with `secrets.compare_digest`.** `auth.py:20`,
   `security_scheme = HTTPBearer(auto_error=False)`; `auth.py:72-74` the comparison;
   `auth.py:50-70` the fail-closed path when no token is configured, and
   `AUTOMATIONAI_DEV_NO_AUTH=1` (`auth.py:23`, `:33-35`, `:51-61`) as the explicit dev
   opt-in that logs a one-time warning and returns the string `"dev-no-auth"`.
5. **Same origin, so no CORS work is needed and none may be added.** The page and the API
   are served by the same FastAPI app on the same `127.0.0.1` port. `main.py` registers no
   `CORSMiddleware` — verified by reading the file end to end. Root-relative fetch targets
   (`/ingest`, `/jobs/...`) resolve to the same origin the page came from. **A session that
   finds itself adding CORS middleware has taken a wrong turn**; that would be a new
   cross-origin surface and would owe its own record.
6. **`POST /ingest` takes exactly one field and forbids extras.** `ingest.py:40-58`:
   `IngestRequest`, `model_config = ConfigDict(extra="forbid")`, `project_path: str` with
   `min_length=1`. A misspelled field is a `422`, not a silently-ignored one.
7. **`project_path` is relative to `AUTOMATIONAI_PROJECTS_DIR` and forward-slashed, and
   this is the trap a Windows user walks into first.** `project_walk.py:108-148`
   (`resolve_project_dir`) refuses, before any file is read: an empty path (`:125-126`);
   **a backslash in any position** (`:127-131`); a POSIX-absolute or drive-lettered path
   (`:132-138`); anything escaping the root, `..` and symlinks included, both sides
   `resolve()`d (`:140-144`); and a path that is not a directory (`:145-146`). Separately
   `resolve_projects_root` (`:77-105`) refuses if `AUTOMATIONAI_PROJECTS_DIR`
   (`project_walk.py:42`) is unset, or resolves outside the backend's working directory
   (`0027` decision 7). **So the natural thing a user types — `C:\Users\me\MyProject` —
   fails three of these rules at once.** A field labelled just "Project path" is a defect
   generator.
8. **The refusal is a synchronous `400`, by design.** `ingest.py:103-110`: the guard runs
   in the route, before a job row exists, so a rejected path never becomes a job the caller
   polls only to find failed. Code `ERR_INGEST_PATH_REJECTED` (`ingest.py:37`), message =
   `str(ProjectPathRejectedError)` — i.e. the plain-language reason from fact 7's list.
9. **`0028` Consequences already obliges this block to surface that `400` "as a
   configuration problem".** That is a standing requirement, not an open question, and it
   is why this block surfaces one error shape while SWEEP-A's general mapping stays
   `P3-C`'s.
10. **What comes back from `POST /ingest` is a `JobModel`, `202`.** `ingest.py:93-95`.
    `JobModel` (`jobs.py:45-56`): `id`, `job_type`, `state`, `progress` (float, `ge=0.0`,
    `le=1.0`), `phase_text`, `created_at`, `updated_at`, `result_ref | None`,
    `error | None`. `GET /jobs/{job_id}` returns the same model (`routes/jobs.py:56-66`)
    and `404 ERR_JOB_NOT_FOUND` if the id is unknown (`:61-65`).
11. **The terminal-state set is a named constant.** `routes/jobs.py:12`:
    `TERMINAL_STATES = {"succeeded", "failed", "cancelled"}`. The non-terminal states are
    `queued` and `running` (`jobs.py:50`). **A polling loop that stops on the wrong set
    either spins forever or reports a running job as finished**, and fact 12 means no test
    can watch it do either — which is exactly why the in-flight table below pins the list
    itself rather than the behaviour.
12. **No JavaScript in this repository can be proven by any gate, and none may be added.**
    Still true and re-verified: no `package.json`, no `node_modules`. `0018` constraint 3
    forbids a build step, a bundler and `npm`. **This bites far harder here than it did at
    `P1-G`**: `P1-G`'s unprovable surface was "does a list render"; this block's is "does
    the page authenticate, submit, poll, stop at the right time, and explain a refusal".
    A pytest can prove what the served bytes *say*. It cannot prove what the browser
    *does*. Q3's conferral of the `OBSERVED:` designation and the in-flight table's
    static pins exist because of this fact; neither closes the gap, and the evidence must
    say so in as many words rather than implying coverage the block does not have.
13. **`test_ui_skeleton.py` is 288 lines and its pins are `0028` expressed as code.** The
    ones that matter here: `:74` served-without-a-token; `:116-128`
    unlocking-the-page-did-not-unlock-the-API (which asserts `POST /ingest` still `401`s —
    **that one must keep passing unedited**); `:136-149` and `:152-162` the credential
    rules; `:170-195` offline-first; `:203`/`:225`/`:253` the fixtures; `:280` `/ui` absent
    from the generated schema.
14. **Two of those assertions ban strings this block needs, and they are stricter than the
    record they pin. This is Q2 and it is the reason to read Q2 before writing any code.**
    `test_ui_skeleton.py:148` asserts `"Authorization" not in body` for `/ui` and
    `/ui/app.js`; `:149` asserts `"AUTOMATIONAI_IPC_TOKEN" not in body`; `:161-162` apply
    both to **every file** under `backend/app/ui/**`, comments included. `0028` decision 2
    forbids "the session token or any value read from `AUTOMATIONAI_IPC_TOKEN`" — a rule
    about **the secret**. The test additionally bans **the header's name** and **the
    environment variable's name**, neither of which is a secret. A page that sends
    `Authorization: Bearer …` fails `:148` and `:162`; a page that tells the user which
    environment variable holds the token fails `:149` and `:161`.
15. **A real project to ingest already exists in-tree.** `testdata/project/` (alongside
    `testdata/st/` and `testdata/malformed/`), and `P1-F`'s exit proof was `POST /ingest`
    against it. With the backend's working directory at the repository root, setting
    `AUTOMATIONAI_PROJECTS_DIR=testdata` and typing `project` satisfies every rule in fact
    7. **That is the observation recipe** — it needs no new fixture and no new test data.
16. **`contracts/openapi.json` declares 18 paths and already names `/jobs/{job_id}`
    correctly** (`:981`; `/jobs/dummy` at `:944`, `/jobs/{job_id}/cancel` at `:1038`). The
    `/jobs/{id}` naming drift `0027` reported was discharged at `P2R-A`. **This block adds
    no endpoint and must not touch that file** (`0028` decision 4).
17. **No PyInstaller spec exists anywhere in the tree**, so `backend/app/ui/**` is still
    packaged by nothing. `0028` Consequences already books that against `W6-B`/`DEF-17b`.
    Name it as owed there; do not solve it here.
18. **`0039` is the next free decision number.** `0038` is the highest on disk.

# The three questions

**This brief decides none of them.** Put each to the operator **one at a time**, each with
its own options and its own recorded answer, in **plain language with the real-world cost
stated** — `V1_SLICE_MASTER_PLAN.md` §11.4 makes these human-gated precisely so the model
does not grant itself the answer, and an answer to a question the operator could not parse
defeats that. `P1-F` had an entire question round rejected on those grounds. Record all
answers verbatim in the evidence, attributed.

**Q2 is conditional on Q1 and must be put after it, not alongside it.**

## Q1 — how the page gets a token (SAFETY-CRITICAL)

**Auth/token is on `run-block` §5's halt-and-record list however reversible the edit looks.
This question halts, and its answer takes a decision record.**

Facts 3 and 4 set it up: `POST /ingest` and `GET /jobs/{job_id}` are refused without an
`Authorization: Bearer <token>` header. `0028` decision 1 put the page outside the
authenticated set so a human could open it at all; `0028` decision 2 forbids baking the
token into the served bytes. So the page must obtain the token **at runtime, from the
human**, or the calls must not need one.

- **(a) The human pastes the token into a field on the page.** The page holds it in
  memory and sends it as a header on every call. **Recommended.** It adds **no** new
  authentication mechanism — same header, same `compare_digest`, same `401` — which is the
  only option here that contradicts no frozen record. Cost: the operator copies the token
  from wherever they set `AUTOMATIONAI_IPC_TOKEN` and pastes it once per page load, and
  this block must resolve Q2 before a single line of it can be written.
- **(b) Run with `AUTOMATIONAI_DEV_NO_AUTH=1` and send no credential at all.** Cost: the
  v1.0 demo — the thing `P4-A` rehearses twice on a clean clone — runs with
  authentication **disabled**, and a flag whose entire design is "explicit dev opt-in,
  never the default" (`auth.py:3-6`) becomes the way the product is shown to work. It also
  leaves `P3-C` (Apply — the block that writes into the user's real files) with no
  credential story at all. Cheap now, and it moves the same question onto the block where
  the stakes are highest.
- **(c) A bootstrap endpoint, a cookie, or a token in the URL.** All three were put to the
  operator at `P1-G` and declined; each is a **second way of proving identity**, which
  `0018` constraint 1 forbids outright. Available only by amending `0018` first. Listed so
  the option set is honest, not because it is cheap.

Whichever is chosen, `0039` must state it as a rule about **what may be reached without a
token and where a token may live**, not as an implementation note, and must say explicitly
that `401` semantics — what it means, when it fires, how the token is compared — are
unchanged.

**A sub-choice belongs to (a) and must be put with it, because it is the part the operator
will actually feel:** does the pasted token survive a page reload (`sessionStorage`) or
not (memory only)? Memory-only means retyping after every refresh, and a refresh is the
first thing anyone does when a page misbehaves. `sessionStorage` means the token sits in a
browser store readable by any script on that origin — on a page that loads no third-party
script, on a loopback-bound server. **Recommended: `sessionStorage`**, recorded as a
deliberate, stated trade rather than a default that was never noticed.

## Q2 — the `P1-G` pin that Q1(a) breaks (put only if Q1 was answered (a))

Fact 14 is the whole question: `test_ui_skeleton.py` bans the literal strings
`Authorization` and `AUTOMATIONAI_IPC_TOKEN` from every file under `backend/app/ui/**`.
`0028` decision 2, the record those assertions pin, bans **the secret's value**. A header
name is not a secret and an environment variable's name is not a secret, so the test is
stricter than its own record — but it is a **safety pin on the credential surface**, and
`CLAUDE.md` is unambiguous that a session may not delete an assertion to make its code
pass. The sanctioned route is exactly this: **record the conflict and stop**, which is
what putting this question is.

- **(a) Re-express the pin as a value rule.** Keep `SENTINEL_TOKEN not in body` and
  **strengthen** it — today it covers two URLs at response level; extend it to every file
  under `backend/app/ui/**`, which is where the leak would actually live. Drop the two
  name bans, and have `0039` state on its face why a header name and an env-var name are
  not credentials. **Recommended:** the protection that matters gets wider, not narrower,
  and the change is recorded rather than quietly applied.
- **(b) Keep the pin exactly as written and take Q1(b).** Nothing is edited. Cost: fact
  14's conflict is not resolved, it is avoided, and the price is Q1(b)'s price — the demo
  runs unauthenticated.
- **(c) Halt.** State the conflict, set the row `blocked`, close nothing. Cost: `P3-A`,
  `P3-B` and `P3-C` all stop, which is the whole remaining journey.

**Under (a), the executing session may edit `test_ui_skeleton.py` only after `0039` is
written and only in the way `0039` describes.** Not on the brief's authority and not on
its own. If the required edit turns out to be wider than "those four assertions", that is
a new undetermined question — halt per `run-block` §7.

## Q3 — one page, or two?

`0028` "Not decided here" states: "Serving any second page, or any asset that is not a
committed static file. Decision 1 unlocks an enumerated directory, not a pattern for
future unauthenticated surfaces. A block adding one is adding an unauthenticated surface
and owes its own record." `0039` exists either way, so the cost of a second page is one
clause in it — the question is genuinely about what the product should look like, not
about paperwork.

- **(a) One page, growing sections.** The workspace controls go above the existing result
  list in `index.html`. **Recommended.** No new unauthenticated surface; the token is
  entered once and every later pane (`P3-B`'s tree, `P3-C`'s prompt and diff) can use it
  without re-entry; and the `P4-A` rehearsal is "open one URL and click down the page".
  Cost: by `P3-C` that page is doing four jobs and will be long.
- **(b) A second document at `/ui/workspace.html`.** Cleaner separation, and `P3-B`/`P3-C`
  get their own files instead of appending to one. Cost: a token entered on one page is
  gone on the next unless Q1's sub-choice went to `sessionStorage`, so **(b) silently
  depends on that answer**; `0039` gains a clause enumerating the new surface; and every
  later pane inherits the same decision again.

# The `OBSERVED:` designation — conferred here

**This block is designated UI-observed under `run-block` §6.** The executing session may
emit `OBSERVED:` lines.

§6 gives the designation to the *plan*, and this brief is the plan. It is conferred rather
than put to the operator because declining forecloses it **permanently** — no later
session can grant it retroactively — while conferring costs nothing if unused, and because
fact 12 means this block's stated exit proof ("Ingest driven from the browser") is
otherwise not evidenceable at all. **This is a decision the brief made rather than
deferred; reject it at the gate if that is wrong.** It follows `0028` decision 3's balance
exactly, which the operator chose at `P1-G` over the stricter form.

**Closure rests on the automated pins, not on the observation.** If the observation is
performed and the page is visibly wrong, the block **halts** rather than closing on a
recorded defect.

**The enumerated artifacts**, as §6 requires — each named here by filename, with its
SHA-256 to be recorded beside it in the evidence file:

- `docs/verification/evidence/p3a-ui-workspace.png` — the page after a real ingest reaches
  a terminal state.
- `docs/verification/evidence/p3a-ui-refusal.png` — the page showing the `400` refusal for
  a path that breaks fact 7's rules.
- `docs/verification/evidence/p3a-backend.txt` — the backend's stdout for that run.

No other `OBSERVED:` line is permitted in this block, whatever else is seen. The recipe is
fact 15: `AUTOMATIONAI_PROJECTS_DIR=testdata`, project path `project`, and for the refusal
shot any absolute or backslashed path.

*The reading this brief states rather than assumes, following `0028` decision 3:* §6
requires a conferring plan to enumerate artifacts "by filename and SHA-256", and a
screenshot that does not exist when the brief is written cannot have its hash written into
it. §6 is read here as requiring the brief to **name each artifact and require its SHA-256
be recorded with it**.

# Decidable in flight (§6.4), with the pin named

Reversible, adding no public contract. `V1_SLICE_MASTER_PLAN.md` §6.4 permits deciding
these in flight **provided the pin is named and the decision is recorded in the evidence.**
Listed so the session does not burn an operator round-trip on them.

| Decision | Pin that must exist before it counts as decided |
|---|---|
| **Which URLs the page calls.** | **A test that extracts every fetch target from `app.js` and asserts each one resolves to a route the application declares** (walk `app.openapi()["paths"]` plus `app.routes` for the templated form). This is the single highest-value pin available to this block: a typo'd path is the most likely defect and the only one a static check can actually catch. Name any URL it cannot resolve, rather than skipping it |
| **When the polling loop stops.** | A test asserting the terminal-state list in `app.js` equals `routes/jobs.py:TERMINAL_STATES` exactly — parse the literal out of the script text. Pins the *list*, never the loop; say so plainly in the evidence rather than letting it read as coverage of the behaviour |
| Polling interval, backoff, and give-up condition | none available (fact 12). State the chosen interval in the evidence **and** in a code comment. A give-up condition is required, not optional: a page that polls a `404`ing id forever is a hang with no error |
| How the `400` refusal is worded | a test asserting the served HTML or script names `AUTOMATIONAI_PROJECTS_DIR` and states the relative-path rule, so the page tells the user what fact 7 requires **before** they type. Subject to Q2 — the string is currently banned by `test_ui_skeleton.py:149`/`:161` |
| Whether the project-path field carries a worked example | the same test may assert the example is root-relative and forward-slashed. `testdata` + `project` (fact 15) is the honest one |
| Whether the `P1-G` fixture list stays on the page until `P3-B` | **it stays.** `test_ui_skeleton.py`'s fixture pins (`:203`, `:225`, `:253`) must keep passing **unedited** — they are `0028`'s in-flight table expressed as code and nothing here supersedes them |
| Progress rendering — bar, percentage, or phase text | none; script behaviour. `progress` is a float `0.0`–`1.0` (fact 10), not a percentage; converting it is the page's job |
| Whether the new tests live in `test_ui_skeleton.py` or a new module | the module name appears in the evidence. A new module is likely cleaner — `test_ui_skeleton.py` is `P1-G`'s record and Q2 already touches it |

# The method

1. **B0 — re-derive, do not trust this brief.** Confirm facts 1–18 still hold, line numbers
   included. Confirm `0039` is the next free decision number. **Fact 2 exists because
   `0028`'s own citations had drifted** — assume this brief's have too, and record every
   correction in the evidence, including any this brief got wrong.
2. **B1 — the questions.** Q1, then Q2 **only if Q1 went (a)**, then Q3. One at a time, in
   plain language with costs. **Q1 gates every line of calling code**; if the operator
   defers it, the block does not proceed — say so and stop, per `run-block` §7.
3. **B2 — the record.** Write `0039` in the `0028`/`0038` house shape: decision / reason /
   citation per numbered item, the verbatim operator answers, a Consequences section naming
   `P3-B`, `P3-C` and `P4-A` by name, and an explicit "Not decided here". Under Q2(a) it
   must carry the pin re-expression on its face — what was removed, what was strengthened,
   and why a header name is not a credential. **`0039` lands before the code it governs**
   (`0026`; the precedent is `0038` at `ed83ceb`, committed alone).
4. **B3 — the page.** The workspace controls, the ingest call, the polling loop, the
   refusal message. Smallest thing that drives a real ingest and reports its end state
   honestly.
5. **B4 — the pins.** The fetch-target resolution test, the terminal-state equality test,
   the strengthened credential test, and the offline-assets assertion still passing.
6. **B5 — evidence, preflight, close.** Assemble the evidence file **in Python**, not
   PowerShell (read parts as `utf-8-sig`, write UTF-8 LF without BOM). Do **not** author a
   `## CLOSE STANZA` header — `close-block.ps1` writes its own and you will get two.

# Execution steps

Narrow the test scope during the block and send output to a file; the full suite runs in
preflight (`CLAUDE.md`, context economy). **`./.venv/Scripts/python.exe` — a bare `python`
on PATH has no pytest** (`DEF-09`). Run `ruff check backend/` and `mypy backend/` **before**
preflight; both cover tests, and finding out inside a ten-minute detached preflight costs
one of the two fix attempts.

Before the close commit, assert the staged set by derivation (`git status --porcelain`,
`git diff --cached --name-only`) against the Target files table. Halt on any unexpected
path, any `*.db` / `-wal` / `-shm`, or any expected file missing. **`git diff HEAD` does
not show untracked files** — a new test module or a new asset is invisible to it; use
`git status --porcelain` and `git grep --untracked` for any before/after claim.
`close-block.ps1` stages **only** `PROGRESS.md` and the evidence file — everything else
must be committed before it runs. The precedent is two commits per block plus the record's
own, and the proof SHA the row ends up citing is the *implementation* commit, not the
close.

`close-block.ps1` outruns a 600s foreground timeout, and **`-WhatIf` exits 255 on a healthy
dry run** — it prints `Close mode: LOCAL-ONLY`, `Preconditions OK` and the covered-commit
list, then exits non-zero. **The mode line is the verdict, not the exit code.** Run the
real close detached, watch `git rev-parse HEAD` against the pre-close SHA rather than
grepping its stdout (which replays `git log`), hold the turn with a foreground Bash
until-loop against the task-output file so the Stop guard never sees the reverse-drift
window, then `dotnet build-server shutdown` from a separate foreground call to release the
pipe.

# Failure protocol

Two targeted fix attempts on any preflight gate, then halt. **Never weaken a gate** — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
**Q2 is the one and only sanctioned exception in this block, and only in the exact shape
`0039` records after the operator answers.** Anything beyond that is a new undetermined
question.

If a question here turns out to be underdetermined in a way the operator's answer does not
settle, halt per `run-block` §7: state what is undetermined, which record should have
determined it, and what you did **not** do. Set the row to `blocked` with the reason.
Commit nothing speculative, and do not offer a best guess in the same breath.

# Repo state at authoring time (2026-08-15)

Derived, not remembered — and stale the moment the next commit lands. Re-derive with
`git status -sb` and `scripts/board.ps1 -Check`.

- `HEAD` = `09836ea72cf6cc6cd15c42f23a602bd9645f0f4d`, tree clean, `ahead 125`.
- `origin/main` (live `ls-remote`) = `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`. Under
  `0019` nothing pushes, so this does not move.
- `scripts/board.ps1 -Check` **PASS at 48 rows**, exit 0.
- Decisions `0001`–`0038`, 38 files; next free is **`0039`**.
- `pytest backend/tests --collect-only -q` = **695** tests.
- `docs/verification/evidence/` = **58** tracked files. **No `m2-p3a-workspace.txt`
  exists**, so `board.ps1`'s reverse-drift rule is not armed against this row — writing the
  evidence file before the row is `done` will fire the Stop guard. That is the guard
  working, not a defect.
- `contracts/openapi.json` declares **18** paths.
- One OPEN ledger entry, `W5-D2 push 1` — a **different** block, so the block-scoped rule
  legitimately passes. Not a defect.
- Both hooks firing: `.smoke.log` **111** lines, `.stop-check.log` **119**. Both
  gitignored — re-read them, do not infer.

# Exit criteria

1. The page carries a project-path field and a trigger that issues `POST /ingest` with a
   root-relative `project_path`, on the auth footing Q1 settled, and receives the `202`
   `JobModel`.
2. The page polls `GET /jobs/{job_id}` and stops at a terminal state, with a give-up
   condition for a `404` or a non-responding backend. The terminal-state list in the script
   is asserted equal to `routes/jobs.py:TERMINAL_STATES`.
3. Every fetch target in the served script resolves to a route the application declares,
   asserted by test. Any target the test cannot resolve is named in the evidence, not
   skipped.
4. A `400 ERR_INGEST_PATH_REJECTED` is surfaced as a **configuration** problem that names
   `AUTOMATIONAI_PROJECTS_DIR` and the relative-path rule (`0028` Consequences). SWEEP-A's
   general `ErrorEnvelope` mapping remains `P3-C`'s and is **not** attempted here.
5. No served byte and no committed file under `backend/app/ui/**` contains the session
   token, asserted **with a token configured** so the check is not vacuous, and covering
   every file rather than two URLs.
6. Offline-first still holds: no `http://`, no `https://`, no protocol-relative source, no
   script source outside `/ui/` (`0018` constraint 2, which `0017` did **not** descope).
7. `test_ui_skeleton.py`'s fixture, offline, schema-absence and
   `unlocking-the-page-did-not-unlock-the-API` pins all pass **unedited**. Only the
   assertions Q2 names may change, and only as `0039` describes.
8. Decision `0039` records Q1 — required by `run-block` §5 however the answer falls — plus
   Q2's disposition if it was reached and Q3, with the verbatim operator answers and an
   explicit statement of what is still owed and by whom.
9. `contracts/openapi.json` is unchanged and `test_envelope_freeze.py` passes unedited.
10. Nothing under `backend/app/graph/**`, `backend/app/routes/ingest.py` or `frontend/**`
    is modified, proven by the staged-set derivation.
11. The evidence states plainly **which behaviour this block does not prove** (fact 12) and
    records the `OBSERVED:` artifacts with their SHA-256 if the observation was performed,
    or says it was not.
12. Preflight's nine gates exit 0; `close-block.ps1 -BlockId P3-A` writes the evidence and
    ticks the row.
