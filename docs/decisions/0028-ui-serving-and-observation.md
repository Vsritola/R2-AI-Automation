# 0028 — P1-G: how the page is reached, and what counts as proof that it renders

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P1-G (lane `L2`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's B1 operator gate. Three questions,
  asked **one at a time**, three separate answers, recorded verbatim in
  `docs/verification/evidence/m2-p1g-ui-skeleton.txt` §B1. Each was put in plain language
  with its real-world cost stated and a named recommendation, per
  `V1_SLICE_MASTER_PLAN.md` §11.4 and the precedent `0027` set after P1-F's first framing
  was rejected as unintelligible to a reader who guides this codebase rather than writes
  it.
- **Scope:** `docs/decisions/` (this file only), `backend/app/ui/**` (new),
  `backend/app/main.py`, `backend/tests/`. `contracts/openapi.json` is **deliberately not
  touched** — that is decision 4. `frontend/**` untouched (`0018`). Lane `L1`
  (`backend/app/graph/**`, `backend/app/routes/ingest.py`) untouched.
- **Amends:** nothing. Decision 1 **interprets** `0018` constraint 1 rather than amending
  it, and says on its face why the interpretation is the only one available.
- **Related:** `0018` (the UI substrate and its five constraints), `0026` and `0027` (the
  frozen envelopes this page consumes), `0019` (why this block pushes nothing),
  `0013` (why fixture node ids are machine-independent), `0017` (offline-first was **not**
  descoped), `run-block` §5 (auth/token halts and takes a record) and §6 (the `OBSERVED:`
  designation is conferred by the plan, never self-declared).

## Context

`P1-G` is the first block in this project that puts anything on a screen. Everything
before it is engine and contract. Three questions had to be settled before a line of
serving code could be written, and none of them was the executing session's to answer:
one is on `run-block` §5's safety-critical list, one is a designation only a plan can
confer, and one touches a frozen contract document.

All sixteen facts the block brief asserted were re-derived at B0, line numbers included,
and **all sixteen held** — the first handed-over document in seven sessions to survive
that check without a correction. One thing the brief did not know was found at the gate
and changes decision 3: the operator granted browser access for checking the program, so
the visual observation the brief assumed only the operator could perform is performable
by the executing session.

## Decision 1 — `/ui` and its assets are reachable without a session token (SAFETY-CRITICAL)

**Decision.** `GET /ui` and everything served beneath `/ui/` answer without an
`Authorization` header, on the same footing `GET /health` and `GET /` already have. The
protected routers are untouched.

**Reason.** The token is checked only in an `Authorization` header —
`auth.py:20`, `security_scheme = HTTPBearer(auto_error=False)` — and a browser navigating
to a URL sends no such header. A `/ui` behind `verify_bearer_token` is therefore not
"harder to reach"; it is **unreachable by a human at a keyboard**, which is the entire
purpose of the page. The precedent already exists in the same file: `main.py:73` includes
`health.router` with no `dependencies=`, and `main.py:89-91` declares `GET /` directly on
`app`, while `main.py:77-86` carry `dependencies=protected_dependency`.

**Why this is not a "second auth path" under `0018` constraint 1.** That constraint
forbids a second *way of proving identity* — a second web server, a second port, a second
credential scheme. This decision adds **no** authentication mechanism. It places a small,
enumerated set of static files outside the authenticated set, exactly as two endpoints
already are. The three alternatives were put to the operator and each **would** have
created a second identity path: a token in the URL query string, a cookie issued by an
unauthenticated bootstrap endpoint, or a page opened from `file://` outside the server
entirely. The first two need `0018` amended before they are even available; the third
contradicts the board row.

**What is actually exposed, stated exactly rather than in general terms:** the page's
HTML, its script, and two committed JSON fixtures. All four are files already in this
repository, readable by anyone who can read the repository. They contain no project
source, no customer data, and no token. The server binds `127.0.0.1` (`bootstrap.py`) and
that is unchanged here.

**`401` semantics are untouched**, as `run-block` §5 requires this record to state
explicitly: what `401` means, when it fires, how the token is compared
(`secrets.compare_digest`, `auth.py:72-74`), and the fail-closed behaviour when no token
is configured (`auth.py:50-70`) are all exactly as they were. No protected route becomes
reachable. `AUTOMATIONAI_DEV_NO_AUTH` is not consulted by anything this record adds.

**Pin.** A test asserting `GET /ui` returns `200` **with no `Authorization` header
supplied**, and — separately — that a protected route still returns `401` under the same
conditions, so the unauthenticated surface is proven to be the enumerated one and not a
hole in the scheme.

## Decision 2 — the served page must never contain the session token

**Decision.** No file under `backend/app/ui/**` may contain the session token or any
value read from `AUTOMATIONAI_IPC_TOKEN`, and nothing may template one in at serve time.
The page is served as committed bytes.

**Reason.** Decision 1's safety rests entirely on *what* is behind the unlocked door. A
page that carried a token would move the secret from a header that a browser cannot send
into a document that anyone can fetch — converting an unauthenticated static surface into
a credential disclosure. This is recorded as a standing rule rather than an implementation
note precisely because the temptation arrives in the **next** block, where the page starts
making authenticated calls.

**Pin.** A test asserting the bytes served at `/ui` and `/ui/app.js` contain neither the
configured token value nor the string `Authorization`, executed with a token set in the
environment so the assertion is not vacuous.

**Not decided here:** how the page acquires a token for real API calls. That is `P3-A`'s
question and it is named in Consequences below.

## Decision 3 — the `OBSERVED:` designation is conferred; the machine pins remain the closure gate

**Decision.** This block is designated **UI-observed** under `run-block` §6. The executing
session may emit `OBSERVED:` lines. **Closure rests on the automated pins**, not on the
observation. If the observation is performed and the page is visibly wrong, the block
halts rather than closing on a recorded defect.

**The enumerated artifacts**, as §6 requires — each named here by filename, with its
SHA-256 to be recorded beside it in the evidence file:

- `docs/verification/evidence/p1g-ui.png` — the page loaded in a browser.
- `docs/verification/evidence/p1g-ui-backend.txt` — the backend's stdout for that run.

No other `OBSERVED:` line is permitted in this block, whatever else is seen.

**Reason.** `V1_SLICE_MASTER_PLAN.md:1038` states this block's exit proof as *"The page
loads a fixture graph in a browser."* No gate in this repository can check that, and
`0018` constraint 3 forbids adding one: there is no `package.json` and no `node_modules`
anywhere in the tree, and a build step, a bundler and `npm` are all closed off by that
record. Every claim about what the page's **script** does is therefore unproven by
machine. A pytest can prove the page is served, that its bytes are the committed bytes,
and that each fixture validates against the frozen schema; it cannot prove the page
renders.

**Why conferral could not be deferred.** Under §6 the designation is conferred by the plan
and **never** self-declared by the executing session, so declining it forecloses it
permanently for this block — no later session can grant it retroactively. Conferring costs
nothing when unused.

**Why the pins and not the observation are the gate.** With browser access granted the
observation is cheap, and it will be performed. But a screenshot proves the page rendered
**once, on one machine**, which is weaker evidence than a test; and making it the gate
would let a failure of the browser tooling — a server that will not bind a port under a
sandbox, say — present as a code failure and strand a block that is in fact correct. The
operator chose this balance explicitly over the stricter form.

**A reading this record states rather than assumes.** §6 requires a conferring brief to
enumerate every exportable artifact "by filename and SHA-256". A screenshot that does not
exist when the record is written cannot have its SHA-256 written into it. §6 is read here
as requiring the record to **name each artifact and require its SHA-256 be recorded with
it**. This is stated on the record's face so it can be rejected later on the merits rather
than discovered as an assumption.

## Decision 4 — `/ui` is not declared in `contracts/openapi.json`, and that document is not a complete list of what the server answers

**Decision.** `contracts/openapi.json` describes the **JSON API that programs are written
against**. Human-facing pages are outside it. `GET /ui` is therefore not declared there,
and the route is registered with `include_in_schema=False` so the application's own
generated schema agrees with this record rather than contradicting it.

**Reason.** `0018` constraint 4 requires the page to *consume* the frozen envelopes in
that document; it says nothing about whether the page's own URL is *described* by it. The
document's consumers are the page itself and v1.1's WPF client, both of which program
against JSON shapes. An HTML page is not such a shape. Declaring it would also oblige
every screen `P3-A`, `P3-B` and `P3-C` add to carry an entry, taxing three consecutive
blocks for a document none of their consumers reads for that purpose.

**Feasibility was checked before the question was put**, so the operator was choosing on
merits and not around an obstacle: `test_envelope_freeze.py:529-560` requires every
declared operation to carry `500` and permits `422` only on body-taking `POST`
operations, and `:479-500` pins the declared code set to exactly
`{200, 202, 400, 401, 404, 422, 500}`. An entry declaring `200` and `500` satisfies all of
it. Declaring `/ui` was mechanically available and was declined on judgement.

**The cost this record must state plainly:** `contracts/openapi.json` is now **knowingly
not** a complete inventory of what the server answers. It is a description of the machine
contract. Anyone auditing "what does this server expose" must read the route table in
`backend/app/main.py` as well, and this record is the reason.

**This settles an existing drift as a stated position.** `GET /` is served by the app
(`main.py:89-91`) and absent from that document — reported by `0027` under "Not decided
here" as an ambiguous omission and left as a candidate. Under this record its absence is
**correct and intended**, not an oversight. The candidate row for it is discharged; the
separate `/jobs/{id}` versus `/jobs/{job_id}` naming drift `0027` reported alongside it is
**not** touched here and remains a candidate.

**No pin is added and none is needed.** Nothing in the repository compares the
application's generated schema to the committed document — verified by search, which
returned only the constant definition `test_envelope_freeze.py:52`. Adding a route
therefore cannot disturb the openapi pins, and both of them pass unedited.

## Decided in flight under §6.4, with the pin named

Reversible, adding no public contract. `V1_SLICE_MASTER_PLAN.md` §6.4 permits these
provided the pin is named and the decision recorded; the block brief listed each as
in-flight in advance.

| Decision | Pin |
|---|---|
| `GET /ui` is an explicit route returning `FileResponse`; the rest of `backend/app/ui/` is a `StaticFiles` mount at `/ui`. The explicit route is registered first so `/ui` answers `200` directly instead of redirecting to `/ui/` | a test asserting `GET /ui` returns `200` with a `text/html` content type and **no** redirect |
| The fixtures are **fetched at runtime**, not inlined into the script | a test asserting `GET /ui/fixtures/graph_query.json` returns the committed bytes. Fetching is also what `P3-A` replaces with a real call; inlining would be thrown away |
| Fixture paths are `backend/app/ui/fixtures/graph_query.json` and `graph_query_truncated.json` | the validating tests name both paths, so a rename breaks a test rather than the page |
| **How the fixtures were produced.** The preferred pin in the brief was met, not the fallback: each is the **exact response body** of `POST /graph/query` driven against a store holding real `StructuredTextParser` output for `testdata/st/FB_Pump.TcPOU`. Exact equality is stable because `GraphStore.query` orders by node id (`store.py:1124`) and ids are repository-relative (`0013`) | a test that rebuilds the store, drives the route, and asserts the committed file equals the response body |
| A **second** fixture covers `truncated: true`, produced by the same route with `limit: 2` | it validates through `graph_result_validator()` and carries `truncated: true`. The **banner** it drives is script behaviour and remains unprovable by machine |
| Markup and styling are hand-written, CSS inline in the page, no framework and nothing vendored | the offline assertion — no `http://` or `https://` reference and no external script source |

## Consequences

- **`P3-A` (`dep:P1-G,P1-F`)** inherits an unauthenticated page that must make
  **authenticated** calls. Decision 2 forbids baking a token into the served bytes, so
  `P3-A` owns the question decision 1 left open and must answer it in its own record. It
  also inherits `0027`'s constraint that the project path it sends is **root-relative**,
  and must surface the `400` refusal as a configuration problem.
- **`P3-B`** owns the graph *visualisation*. This block deliberately renders a flat list —
  `0018` Consequences assigns rendering to `P3-B` by name, and the board row for `P3-B`
  already names a flat list as the acceptable fallback.
- **`P3-C`** inherits the page shell and the truncation banner pattern.
- **Every later block adding a screen** inherits decision 4: no `openapi.json` entry, and
  `include_in_schema=False` on the route.
- **`W6-B` / `DEF-17b`** gains a packaging obligation the moment a bundle exists: no
  PyInstaller spec exists anywhere in the tree today, so `backend/app/ui/**` is packaged by
  nothing. `installer/generate_manifest.py` hashes build-output directories passed as
  `label=path`, not the source tree. Named here as owed by that block, not solved here.

## Not decided here

- **How the page authenticates its real API calls.** Decision 1 leaves it open by design
  and decision 2 constrains it: whatever `P3-A` chooses, the token does not live in the
  served bytes.
- **Whether the page renders correctly.** Decision 3 confers the designation and permits
  the observation; it does not make the observation a closure gate, and no test in this
  repository proves any script behaviour.
- **Graph visualisation**, which is `P3-B`'s.
- **Serving any second page, or any asset that is not a committed static file.** Decision 1
  unlocks an enumerated directory, not a pattern for future unauthenticated surfaces. A
  block adding one is adding an unauthenticated surface and owes its own record.
- **The `/jobs/{id}` versus `/jobs/{job_id}` naming drift** in `contracts/openapi.json`,
  reported by `0027` and still a candidate row. Decision 4 discharges only the `GET /`
  half of that pair.
- **The ProcMon replacement obligation** (`0017`) — a test asserting the backend writes
  nothing outside `AUTOMATIONAI_DATA_DIR`. Still owed, still unowned by any row. This block
  adds no write path.
