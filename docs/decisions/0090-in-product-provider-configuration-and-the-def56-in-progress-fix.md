# 0090 — In-product provider configuration: `/config/llm`, the environment still wins, and `DEF-56`'s in-progress fix

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-22, at `P13-B`'s brief-approval gate (`0080`
  decision 3). **All three of the brief's gated questions were answered there and are
  binding** — Q-A (A1), Q-B (B1), Q-C (C1) — and decisions 3, 4, 5 and 8 below restate
  them *as applied* rather than re-opening them. The determinations the brief left to the
  executing session inside `V1_SLICE_MASTER_PLAN.md` §6.4's bar — the path string, the
  HTTP method, the model shapes, the file name, the route module's location — are
  decisions 1, 2, 6 and 7.
- **Block:** `P13-B`, lane `L4`, autonomy `attended` (the brief confers no more; a new
  HTTP path is a frozen-envelope change and close-tooling writes the `done` tick).
- **Model:** Opus 5 — `0080` decision 5's default. No escalation triggered: no gate
  failed, so the two-fix budget was never opened.
- **Helper agents:** none. Not put at the gate: the session's standing instruction
  forbids subagent and workflow fan-out, and ultracode does not override it (`0083`
  precedent, `0087` continued it).
- **Supersedes / amends:**
  - **Opens `0026`'s HTTP envelope freeze by exactly one path**, `/config/llm`, with
    `GET` and `POST`. `0026` is amended at that one point and stands everywhere else.
    `test_envelope_freeze.py` moves in the same change, as `0081` decision 4 requires.
  - **Extends `0032` decision 2, and does not overturn it.** That record froze
    environment variables as the configuration mechanism and *rejected the settings
    endpoint* for it. The environment still wins, per value. What is added is a layer
    *beneath* it, not one above it.
  - **Applies `0087` decision 7's bound** — a single, fixed-key, self-overwriting file —
    and is the design that bound was written for. `0038` decision 4's deferral is left
    standing and its producer count does not change.
  - **Closes `DEF-56`.** `0073` decision 2's three-attempt fetch budget and `DEF-55`'s
    `Unavailable` guarantee are untouched; decision 8 is additive.
  - **`0089` is unaffected.** The `/settings` retirement stays deferred and the stub is
    untouched by this block. Nothing here revives it and nothing here replaces it: this
    is a new surface at a new address.
- **Related:** `0081` D3 (gap 18 as an in-flight §6.4 option), D4 (the envelope bound),
  D7 (the UI substrate does not move); `0075` D2 (the retirement, deferred by `0089`),
  D4 (a display that lies is declined); `0087` D5 (`/settings` adjudicated), D6 (the
  credential determination), D7 (the cleanup rule); `0029` D1 (no credential value in a
  served byte), D2 (an outbound credential is safety-critical), D4 (resolution is lazy,
  never at import); `0026` D8 / `0027` D3, D6 (typed bodies, deliverable codes); `0030`
  D6 (`ErrorEnvelope.code` has no enum); `0018` (`frontend/**` frozen); `0064` D3/D5 and
  `0071` D2 (the auth allowlist is an enumeration, and opening a route is a decision);
  `0073` D2 (bounds are named in a record), D5 (the testable helpers live in the lib);
  `0022` D1 (a defect closes in the session that fixed it); `0038` D4 and its carried
  item 1 (a record before the code).

## Context — the product explains a setting it gives no way to make

Gap 18, measured rather than cited (`P13-B` `F8`):
`frontend/AutomationAI/Services/BackendSupervisor.cs` names five `AUTOMATIONAI` constants
and **zero** `AUTOMATIONAI_LLM_*` ones, so the packaged product forwards none of the five
variables that choose a model provider. The served page, meanwhile, carries two mentions
of those variables — it *explains* `AUTOMATIONAI_LLM_PROVIDER` and
`AUTOMATIONAI_LLM_ENDPOINT` in its own generate-section notice, and then says, truthfully,
that *"this page cannot read it."* An engineer who installs the product and wants it to
talk to a model server on their own network has no path that does not involve editing
Windows environment variables outside the tool.

`0081` decision 3 offers closing that gap as an in-flight §6.4 option. §6.4's latitude
stops at safety-critical surfaces, and `0029` decision 2 puts an outbound provider
credential on that list — which is exactly why Q-A had to be answered by the operator
before this block could take any of it.

The block's preconditions were re-run first-hand at session open with
`scripts/tools/precheck.py` (`0080` decision 2's L2): **nine facts, nine OK, zero drift.**
The inherited-drift warning `P13-B`'s brief carried — that every fact pinned against
`contracts/openapi.json` or `test_envelope_freeze.py` *"will report drift at `93364a2`"* —
did not materialise, exactly as `P13-A`'s forward-appended section predicted and for the
reason it gave: `P13-A` added to those two files and touched no counted line in either.

## Decision 1 — one new path, `/config/llm`, with `GET` and `POST`

`0081` decision 4's *"minimally"* is a bound, not a style note, and `P13-B`'s halt
conditions make a second new path a halt. **One path. Two operations on it. Nothing else
in `contracts/openapi.json` moves except the two `components/schemas` entries the two new
models need.** The contract diff is purely additive, the same shape `P13-A`'s was.

- `GET /config/llm` → `200`, `401`, `500`. No arguments, no prior state.
- `POST /config/llm` → `200`, `401`, `422`, `500`. Full replacement of the one stored
  resource.

Both operations are protected, by router inclusion under `main.py`'s
`protected_dependency`, exactly as every route but the six allowlisted ones is.
`test_auth_surface.py`'s enumeration is what proves that rather than this sentence.

**Why `POST` and not `PUT`, decided on evidence rather than taste.** `PUT` is the more
natural verb for full replacement of a fixed resource, and it was the first choice. It is
wrong here, and the repository says so mechanically:
`test_envelope_freeze.py::test_declared_error_codes_are_each_deliverable` asserts
`all(method == "post" for _, method in with_422)` — *"422 is declared only on body-taking
operations"*, expressed as a pin on the method name. A body-taking `PUT` fails that
assertion. The only ways to introduce `PUT` are to weaken that pin or to declare a body
with no reachable `422`, and both are refused: the first by the never-weaken-a-gate rule,
the second by `0026` decision 8's whole point. Independently, no `put` or `patch`
operation exists anywhere in the contract today — the envelope's mutation vocabulary is
`POST` and has been since `0026`. Adding a verb is a novelty this block was not scoped
for, and `0081` decision 4 argues against it on its own.

**Why `/config/llm` and not a revival of `/settings`.** `0089` defers the retirement and
`P13-B` puts `backend/app/routes/settings.py` in `forbidden`; the stub is untouched by
this block. `/settings` is also the wrong address on the merits: `0087` decision 5 upheld
`0075` decision 2's ruling that it is a stub that must eventually go, and building the
real thing at the address that is scheduled for deletion would tie a live feature to a
retirement that is currently blocked by a caller in a frozen tree. The two coexist: one
is a stub awaiting deletion, the other is a served surface. Nothing in this block makes
the retirement harder — the `/settings` declaration, its route file, its
`test_envelope_freeze.py` *"Decision 6"* section, its two `test_contracts.py` tests and
all six `test_ipc_auth.py` callers are byte-identical after this block.

**The prefix is not a surface.** `/config` alone is not declared and answers FastAPI's
default `404`. `/config/llm` is the whole of what this record authorises; a second path
under the prefix takes its own record, and `test_envelope_freeze.py` gains the same
prefix-scoped pin `0087` decision 1 gave `/verify`.

## Decision 2 — the two models, and the two generated schema files

`0027` decision 3's pattern, eighth instance: the request body is a typed model with
`extra="forbid"` and `frozen=True`, and its schema is **generated from the model** rather
than hand-written.

- `LlmConfigRequest` — `provider`, `model`, `endpoint`, `credential_name`,
  `context_length`. Every field is optional and nullable, because the resource is
  replaced whole and an omitted field means *"nothing saved for this value"*, which is a
  real and reachable state. `provider` is a `Literal` of the two kinds
  `resolve_provider()` knows, so a typo is a `422` at the moment it is made rather than a
  `ProviderNotConfiguredError` at the moment a generation is attempted.
  `context_length` is `gt=0`.
- `LlmConfigView` — the `200` of both operations. Three parts:
  `effective` (what `resolve_provider()` would use right now), `sources` (where each of
  the five values came from), and `saved` (what is actually in the file). The page needs
  all three: `saved` populates the form, `effective` says what is in force, and `sources`
  is what turns a silent override into a visible one.

Both are declared by `$ref` into `contracts/schemas/`, not inline. The contract already
carries nine inline schemas and every one of them belongs to a stub or a bare `202`;
a modelled shape gets a file, which is what makes
`test_request_schemas_still_match_the_models_they_were_generated_from` able to catch
drift. `LlmConfigRequest` joins that test's `pairs` tuple as its **eighth** member.

**The class docstrings are wire-visible** — they are copied verbatim into the generated
schema files — so the reasoning lives in `#` comments above each class and the docstrings
describe the contract.

## Decision 3 — precedence is environment → saved file → documented constant, **per value**

Q-B's answer (B1) as applied. Nothing that works today changes behaviour.

- **Per value, not per file.** A saved `model` still applies when only
  `AUTOMATIONAI_LLM_ENDPOINT` is set in the environment. The seam resolves each of the
  five independently.
- **Nothing under `backend/tests/` that sets an `AUTOMATIONAI_LLM_*` variable may need
  editing, and `P13-B`'s halt conditions make an edit there a signal that the precedence
  went in backwards** — fix the code, not the test.
- **One behaviour is deliberately preserved rather than tidied.** `_resolve_context_length`
  ignores an unparseable or non-positive environment value and falls through to the
  documented constant, following `resolve_total_budget`'s recorded reasoning: a malformed
  setting should not make the feature unreachable when a documented fallback exists.
  Under the new order a malformed environment value now falls through to the *saved*
  layer and then to the constant. With no saved value that is byte-identical to today's
  behaviour, which is why no existing test moves.
- **Resolution stays lazy and never happens at import** (`0029` decision 4, `0032`
  decision 2). The saved file is read inside `resolve_provider()` and inside the route
  handler, never at module scope — `conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import
  time, which is the concrete reason that rule exists.
- **There is still no silent fall-through to `MockLLM`.** Unchanged.

**Reporting the winning source is a requirement, not decoration.** Someone who once set
`AUTOMATIONAI_LLM_MODEL` in Windows would otherwise change it in the page and see nothing
happen, with nothing anywhere saying why. `sources` names the winner for each value and
the page renders it. This is `DEF-34`'s principle and `0075` decision 4's refusal to ship
a display that lies, applied to a new surface.

The four source values are `environment`, `saved`, `default` and `unset`. `unset` is the
honest answer for `endpoint` and `credential_name`, which have no documented constant:
saying `default` for a value that is `null` would be the same class of untruth.

## Decision 4 — the store: one fixed-key, self-overwriting file, `llm-config.json`

`0087` decision 7's bound, and this is the design it was written for.

`resolve_data_dir() / "llm-config.json"`. One file, five fixed keys, rewritten in place.
It does not grow with use, is not per-job or per-project or per-session, and therefore has
nothing to retain and nothing to clean up. **`0038` decision 4's deferral is untouched and
its count of accumulating producers does not change** — a non-accumulating file is not the
kind of producer it counts. `PROGRESS.md`'s standing obligation stays exactly where it is,
and is not edited by this block by any hand.

Two properties the implementation carries, neither of which is a decision so much as the
absence of a defect:

- **The write is atomic** — a temporary file in the same directory, then `os.replace`. A
  torn config file would be read at generation time, which is the worst possible moment
  for it.
- **An unreadable or invalid file reads as empty, not as an error.** A corrupt config
  falls back to the environment and the documented constants, which is the same
  forgiveness `_resolve_context_length` already extends to a malformed environment value
  and for the same reason. It does not make the product unusable and it does not silently
  discard the file — the next `POST` overwrites it.

## Decision 5 — no credential value moves, and the surface does not even confirm one exists

Q-A's answer (A1) as applied, and `0087` decision 6 confirmed rather than voided: **no
credential value is persisted by anything this design authorises.**

The surface carries the *name* of a credential — a plain string, exactly as
`AUTOMATIONAI_LLM_CREDENTIAL` already is — and nothing else about it.

- It **does not** accept, echo, store, display, or log a key value.
- It **does not read or list the credential store.** It does not resolve a name to a
  value and it does not report whether a name exists. `backend/app/llm/credentials.py` is
  in `P13-B`'s `forbidden` list and is neither edited nor imported by any file this block
  adds.
- The one-time console command stays the only way a key enters the product:
  `python -m backend.app.llm.credentials set <name>`.
- A wrong name surfaces exactly as it does today: `OpenAICompatibleProvider` resolves it
  lazily on first use and raises `CredentialNotFoundError`. That path is unchanged.

This is what keeps `0081` decision 3's §6.4 latitude genuinely available. Under Q-A's
(A2) it would not have been — `0029` decision 2 would have made it halt.

**One residual risk, named rather than left to be discovered.** `credential_name` accepts
any string, so a user who misreads the field can paste an actual key into it, and it is
then written to `llm-config.json` in plain text. Three things bound it, and none of them
is *"nobody would do that"*:

- The page says so in bold immediately under the field, and names the console command
  that is the real way in.
- **This block does not create the failure mode.** `AUTOMATIONAI_LLM_CREDENTIAL` has
  accepted any string since `0029`, and a key pasted *there* has exactly the same
  outcome. What this adds is a second door to a room that was already open.
- Refusing values that *look* like keys was considered and rejected: it is a heuristic
  that would refuse legitimate names, and a guard that is right most of the time teaches
  people to trust it the rest of the time.

Closing it properly means the store learning the difference between a name and a secret,
which is `0029` decision 2's surface and takes its own record. It is named here so the
block that eventually takes Q-A's (A2) inherits it rather than rediscovering it.

**And one measured fact about the refusal path**, so a later reader does not mistake it
for a leak this block introduced. A body carrying an unknown key is refused `422`, and the
frozen validation envelope echoes the rejected `input` back — app-wide behaviour since
`0027`, pinned by `test_the_422_detail_drops_pydantics_link_and_keeps_everything_else`,
and returned over the same authenticated connection the value arrived on. Measured live at
`P13-B` against the running app: a posted `api_key` of `sk-not-a-real-key` reaches **no
log line and no stored byte** — the backend log records the correlation id and the path
and nothing else, and the store file does not contain it. Both greps return zero matches
and exit 1, which is the passing result for an absence check and is what the evidence file
says.

## Decision 6 — the route module is `backend/app/routes/config.py`, decided in flight

**`P13-B`'s `write_set` does not name it, and that is an authoring gap rather than a
prohibition.** The list names `backend/app/main.py` with the comment *"include_router for
the NEW configuration route only"*, which presupposes a route module that the list then
does not enumerate; it names `backend/app/config_store.py` as *"new: the persisted
provider configuration"*, which is the store, not the router.

The choice is made in flight under `V1_SLICE_MASTER_PLAN.md` §6.4 and recorded here
because §6.4 requires exactly that. It qualifies on every count: it is **reversible** (a
file move), it **adds no public contract** beyond the path decision 1 already fixes, and
it touches **no safety-critical surface** — not interlock, auth, the Job Object, a path
guard, the apply gate, MCP exposure or the untrusted-content declaration. It is also not
lane L1.

`backend/app/routes/config.py` is the repository's own idiom without exception: every one
of the fourteen existing routers is one module under `backend/app/routes/`. The
alternative — putting HTTP handlers inside `config_store.py` to stay literally inside the
`write_set` — would put a router in a store module and break that idiom to satisfy a list
that was written before the module existed.

**The test that pins it**, per §6.4's requirement to name one: `test_auth_surface.py`'s
`test_every_route_is_protected_or_allowlisted` walks the live route table, so the route
must be registered on `app` from wherever it lives; and `test_config_route.py` imports
`backend.app.routes.config` by name, so a later move breaks a test rather than drifting
silently. The block's staged-set assertion names this file explicitly as an expected path
rather than passing it off as unremarkable.

## Decision 7 — the page gains the control, and no substrate moves

`0081` decision 7 and `P13-B` method step 7. The served page —
`backend/app/ui/index.html` and `backend/app/ui/app.js` — gains the control.
`frontend/**` is frozen (`0018`) and is in `forbidden`; gap 18 closes without touching it,
which is possible precisely because the served page is reachable from the packaged product.

The generate-section notice that currently ends *"this page cannot read it"* is the one
piece of existing copy this block changes, because after this block it is false. It is
rewritten to point at the control rather than at a Windows environment variable, and it
keeps saying the thing that actually matters — that generating sends the selected code to
an AI provider, and which provider that is.

No new front-end substrate: no framework, no build step, no new file under
`backend/app/ui/`. The same `fetch` + `authHeaders` idiom every other section uses.

## Decision 8 — `DEF-56`: still running is an **answer**, not a failed attempt

Q-C's answer (C1) as applied, at the site `P13-B`'s `F5` measured rather than guessed.

**The defect, precisely.** `close-block.ps1:373` already asks
`gh run view <id> --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`
— `status` included. `Resolve-CiVerdict` in `scripts/close-block.lib.ps1` reads only
`conclusion`. A run that answers honestly with *in progress, no conclusion yet* is
therefore indistinguishable from a fetch that failed, and burns the three-attempt
`DEF-55` budget in about ten seconds against a run with minutes left. The cost is a
second push and a second CI run over bookkeeping commits — twice in one four-close
sequence.

**The fix.**

- `Resolve-CiVerdict` reads `status` alongside `conclusion`. A status of `queued`,
  `in_progress`, `waiting`, `requested` or `pending` with no conclusion is an **answer**:
  the run has not finished. The function waits and asks again.
- **An in-progress answer does not consume one of the three fetch attempts.** That budget
  is `0073` decision 2's and continues to govern the *fetch-failed* path only —
  a throw, or a result carrying neither a status nor a conclusion.
- **The bound is 10 minutes of elapsed wall time in the in-progress state**, named here
  rather than invented at 2am (`0073` decision 2's precedent). Measured at `P13-B`'s
  authoring across the twelve most recent `main` runs: build 4.8–6.8 minutes, median 5.4,
  **queue time zero on all twelve**. The wait begins only after `gh run watch` has already
  returned, so the remaining time is a fraction of that; 10 minutes is ~47% above the
  slowest measured run counted from its *start*.
- **On the cap expiring the block falls through to the existing `Unavailable` behaviour,
  unchanged**: `New-VerdictUnavailableNote`, no `Conclusion:` line, ledger left OPEN,
  halt. `DEF-55`'s guarantee is not weakened, and test 11 — which asserts the *absence* of
  a `Conclusion:` line — still passes untouched.
- **Both bounds are parameters with the values above as defaults**, so every new test case
  runs against fakes with no network and no sleeping, exactly as cases 05–11 already pin
  `DEF-55`.

**The new cases are run RED against the unfixed lib before the fix exists**, and that
transcript goes in this block's evidence file. A harness that was only ever green proves
the test compiles, not that it tests. `P13-B`'s `E7` is that requirement; this record is
committed before the code it authorises, so `E7` is stated here as the obligation and the
evidence file is where it is discharged.

## What this record does NOT decide

- **Whether the credential itself ever becomes settable from the page.** Q-A answered
  (A1) and `0029` decision 2 makes the other half halt and take its own record. Nothing
  here makes that record easier or harder to write.
- **Whether `/settings` is ever retired.** `0089` defers it to whichever block answers
  the `frontend/**` freeze question, and `PROGRESS.md`'s standing obligation stays live.
  This record adds a surface; it does not remove one.
- **Whether `frontend/**` ever learns the five `AUTOMATIONAI_LLM_*` variables.** It is
  frozen and it is untouched. The variables still work if an operator sets them in the
  environment, and they still win when they are set.
- **A cleanup rule for the three accumulating producers.** `0038` decision 4 defers it
  and `0087` decision 7 left that deferral standing. Decision 4 above adds a
  non-accumulating file, which is not a fourth producer of the kind being counted.
- **Whether `/repair` gets a body or a result path.** Still owed to whichever later block
  needs it, exactly as `0087` left it: `POST /repair` continues to take `payload: dict`
  and discard it, and its declared `422` continues to be unreachable.
- **Any change to how `gh run watch` is invoked.** RC-2's single blocking watch is
  unchanged; `0073` decision 2's ruling that its exit code is non-authoritative is
  unchanged. Decision 8 changes only what the closer does with the *fetched* answer.

## Determined by the records — carried, not re-litigated

1. A new HTTP path takes a record, committed **before** the code (`0026`, carried as
   `0038` item 1). This record's commit is a strict ancestor of the commit that adds the
   route, and `P13-B`'s `E3` proves it by ancestry rather than by intention.
2. The freeze test moves in the same change as the contract (`0081` decision 4).
3. `422` is declared only on body-taking operations, and only on `post`; the `400` set is
   exactly four routes and is untouched here; `500` is declared everywhere (`0027`
   decision 6, as amended four times).
4. Request bodies are typed models with `extra="forbid"`, and their schemas are generated
   from the model rather than hand-written (`0027` decision 3).
5. Opening a route to unauthenticated traffic is a decision that owes a record (`0071`
   decision 2). Nothing is opened here: both operations are protected.
6. `backend/app/graph/**` and `backend/app/routes/ingest.py` are lane L1 and are not this
   row's; `frontend/**` is frozen; `backend/app/auth.py`,
   `backend/app/llm/credentials.py` and `backend/app/version.py` are untouched.
7. `API_VERSION` does not move (`0081` decision 4, `0087` decision 4). This block adds a
   path to the 2.0.0 envelope and changes nothing an existing client depends on.
8. A defect closes in the session that fixed it, naming its evidence file (`0022`
   decision 1, `run-block` §2).
