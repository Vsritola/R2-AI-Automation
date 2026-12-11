# 0087 — The 2.0.0 gate record: the envelope opens by two additions, `/settings` is adjudicated, `API_VERSION` does not move

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-22, at `P13-A`'s brief-approval gate (`0080`
  decision 3), which is where Phase 12 onward puts the operator gate. **Both of the
  brief's gated questions were answered there and are binding** — decisions 3 and 5
  below restate them as applied. The determinations the brief *required this record to
  make* rather than putting to the operator — the request body's shape, the credential
  question, the cleanup rule — are decisions 2, 6 and 7, made by the executing session
  under the brief's mandate and inside `V1_SLICE_MASTER_PLAN.md` §6.4's bar.
- **Block:** `P13-A`, lane `PLAN`, autonomy `attended` (the brief confers no more, and
  a frozen HTTP envelope is not a surface a tier above `attended` is available for).
- **Model:** Opus 5 — `0080` decision 5's default. No escalation was triggered: no gate
  failed, so the two-fix budget was never opened.
- **Helper agents:** none. Not put at the gate: the session's standing instruction
  forbids subagent and workflow fan-out, the answer given fifty-three consecutive times
  through `0086`. Ultracode was ON and does not override it (`0083` precedent).
- **Supersedes / amends:**
  - **Opens `0026`'s HTTP envelope freeze, by exactly the two additions `0081`
    decision 4 authorises.** `0026` is not superseded; it is amended at two named
    points and stands everywhere else. `test_envelope_freeze.py` moves in the same
    change, as `0081` decision 4 requires.
  - **Resolves the `0075` decision 2 / `0081` decision 3 contradiction over
    `/settings`** — decision 5. Neither record is overruled and neither is weakened.
  - **Discharges `0075` decision 2's second objection** (a new producer under
    `AUTOMATIONAI_DATA_DIR` with no cleanup rule) — decision 7, which leaves `0038`
    decision 4's deferral standing rather than pretending to have discharged it.
  - **`0032` is extended, not amended:** the result-retrieval shape it froze for
    `/generate/{job_id}/result` is reused for a second job type, unchanged.
- **Related:** `0081` D3 (2.0.0's contents), D4 (the envelope bound and the
  `API_VERSION` reasoning); `0075` D2 (the `/settings` retirement); `0026` D5 (the
  parked schemas), D6 (the `/settings` pin), D8 (the error half); `0027` D3 (typed
  request bodies), D6 (declared codes are deliverable); `0029` D1/D2 (the credential
  surface); `0030` D6 (`ErrorEnvelope.code` has no enum); `0032` D1/D2; `0038` D4 (the
  deferred retention policy) and its carried item 1 (a record before the code); `0077`
  D2 (the eight-kinds failure); `0085` D2/D3 (the context reset and the forward-append
  precondition); `0086` (the reset mechanism this block was run across).

## Context — what 2.0.0 cannot start without

`0081` decision 3 makes 2.0.0 "Check it": a verification agent, a repair loop, and the
eval harness that measures whether either helped. `0081` decision 4 states the blocker
plainly — *"the schemas exist but `/verify` has no request body and no result route"* —
and names `P13-A` as *"the gate record that carries the actual schema diff."*

The envelope has been frozen since `0026`. Three questions had to be answered before any
of Phase 13's code rows can run, and they are what this record answers: how far the
envelope opens, what happens to `/settings`, and whether the IPC contract version moves.

The block's preconditions were re-run first-hand at session open with
`scripts/tools/precheck.py` (`P12-B`, `0080` decision 2's L2): **seven of eight facts
unchanged, one drift, and the drift is benign and is stated in the evidence file** —
`F8`'s two `git grep` counts moved (0 → 2 and 102 → 107) because five documentation
files added since the baseline commit now contain the strings being counted, four of
them written by the sessions that authored this brief and `0086`. No source file, no
contract file and no test moved. `F8`'s actual claim — that MSYS rewrites a
leading-slash argument before `git.exe` sees it — is carried by the third line of its
own output, which is byte-identical in both runs.

## Decision 1 — the envelope opens by exactly two additions, and this is the diff as applied

`0081` decision 4's bound is *"minimally"*, and it says what that buys and what it
forbids: the surface *"grows toward the full surface (`/repair` body + result, a
requirements route, traceability retrieval) **only when a block needs each piece** —
declared-but-producerless surface is exactly the eight-kinds failure `0077` decision 2
recorded."*

**Applied to `contracts/openapi.json`, measured — 70 insertions, 0 deletions:**

| # | Addition | Shape |
|---|---|---|
| 1 | `requestBody` on `POST /verify` | `required: true`, `application/json` → `$ref: #/components/schemas/VerifyRequest` |
| 2 | `GET /verify/{job_id}/result` | `200` → `$ref: VerificationReport`; `401`, `404`, `500` → `$ref: ErrorEnvelope`; one `job_id` path parameter |
| 3 | `components.schemas.VerifyRequest` | `$ref: ./schemas/VerifyRequest.schema.json`, the sibling-file convention every other component uses |

Item 3 is not a third addition to the *surface*: it is how this document expresses item
1, exactly as `GenerateRequest` expresses `POST /generate`'s body. No existing path, no
existing response, and no existing schema was edited. `contracts/schemas/` gains one
file, `VerifyRequest.schema.json`, generated from the model rather than hand-written.

**Two pins did not fire, and that was checked rather than assumed** — the distinction
`P3-B` drew between *"did not fire"* and *"was not looked at"*, and both docstrings now
say so:

- `test_declared_status_codes_are_exactly_the_0027_set` — every code the new path
  declares (`200`, `401`, `404`, `500`) was already in the pinned set, and a
  `requestBody` declares no status code at all.
- `test_declared_error_codes_are_each_deliverable`'s `with_400` set — untouched, still
  exactly its four members. What **did** grow is `with_body`, and the subset assertion
  `with_body <= with_422` is what made that safe: `/verify` has declared a `422` since
  `0026` and could not produce one. The subset held before this change for a reason that
  was not honest and holds after it for a reason that is.

**A third path under this prefix is now a test failure, not a judgement call.**
`test_the_only_verify_paths_are_the_two_the_record_authorises` pins the `/verify` path
set to exactly these two and their method sets to exactly `post` and `get`. `0081`
decision 4's "minimally" was prose; it is now a tripwire.

## Decision 2 — the request body is one required field, validated and deliberately not stored

`VerifyRequest` carries exactly one field:

```
generation_job_id: str, min_length 1, required, additionalProperties false
```

**Why one field.** The only artefact a verification can run against today is the answer
a generation job stored — `GET /generate/{job_id}/result` resolves it, and
`BLUEPRINT_V2_5.md` §9.1 describes the verification agent as mapping *generated code*
back to the logical specifications. A `requirements` field would name `Requirement[]`,
which `P13-E` owns and nothing produces; a `project` field duplicates what the
generation job already carries. Either is a field the machine cannot act on, which is
the producerless failure wearing a different hat. `0081` decision 4's growth clause
covers the rest: when `P13-E` and `P13-F` need a piece, they add it and take a record.

**The `422` `/verify` has declared since `0026` becomes reachable for the first time.**
Before this block the route took `payload: dict` and discarded it, so nothing could fail
body validation — a declared code the machine could not produce, which is precisely what
`0027` decision 6 exists to prevent and what its own test could not see, because the
route had no body for the subset rule to bite on. Live, against a running backend:

| Request | Result |
|---|---|
| `{"generation_job_id": "job-1234abcd"}` | `202`, a `Job` |
| `{"generation_job_id": "...", "unknown_key": 1}` | `422`, `ERR_REQUEST_VALIDATION`, `extra_forbidden` |
| `{}` | `422`, `ERR_REQUEST_VALIDATION`, `missing` |
| no bearer token | `401`, `ERR_UNAUTHORIZED` |

**The body is validated and NOT stored, and that is a decision rather than an
oversight.** `job_store.create_job_async` writes `payload_json` only when a `task_name`
is passed alongside it, and a `task_name` enrols the row in the executor's queue
surface — crash-recovery reclaim included (`executor.py`). Registering a `verify` task
is `P13-F`'s work. Doing it here would put an engine's queue behaviour inside a gate
record's block, on a route whose brief bounds it to the declaration. `P13-F` submits
through the executor exactly as `/generate` does, and the stored payload appears then.

**Also deliberately not done: a semantic `422` for a `generation_job_id` that names no
job.** `POST /generate` has one (`ERR_GENERATE_UNKNOWN_PROJECT`, `0075` decision 1's
refuse-before-you-spend), and the same shape is available here. It is not built, because
a new refusal on a frozen route is a change to that route's behaviour beyond the two
additions `0081` decision 4 authorises, and because the check is only meaningful once
something consumes the body. `P13-F` is where it belongs.

## Decision 3 — the result path is *served*, not merely declared — and `VerificationReport` gains a model

The operator's answer at the gate was **declare it and serve it minimally; nothing
declared is unserved at any point.** What that means operationally, and what the check
is:

**A path answered by FastAPI's own default handler is producerless. A path answered by
this repository's code, in the declared `ErrorEnvelope`, is served.** They are told apart
by the body, not the status — both are `404`s. Live, side by side:

```
GET /verify/job-10197aae/result   404  {"code":"ERR_VERIFY_REPORT_NOT_READY", ... "correlation_id": ...}
GET /verify/job-00000000/result   404  {"code":"ERR_VERIFY_JOB_NOT_FOUND",    ... "correlation_id": ...}
GET /verify/job-00000000/no-such-thing
                                  404  {"detail":"Not Found"}
```

The first two are this block's code. The third is what a declared-but-unserved path
would have looked like.

**The refusal table.** Both are `404`s separated by error code, not by status: `422` is
pinned to body-taking operations and the `400` set to exactly four other routes, so a
read endpoint has neither available (`0032` decision 1). `ErrorEnvelope.code` is an
unconstrained string with no enum (`0030` decision 6), so new values break no contract.

| Situation | Code | Status |
|---|---|---|
| No such job, or the id names a job of another type | `ERR_VERIFY_JOB_NOT_FOUND` | 404 |
| The job exists and has produced no report yet | `ERR_VERIFY_REPORT_NOT_READY` | 404 |

They are new values rather than reuses of `ERR_GENERATE_JOB_NOT_FOUND` /
`ERR_GENERATE_RESULT_NOT_READY`: the situations are the same shape, the job type is not,
and a client switching on the code should be able to tell which surface answered. This
is the `routes/context.py` side of the fork `0035` decision 5 drew, and it applies here
for the reason that record gives — a *different* concept should not borrow a
misdescribing name.

**A new error code owes a sentence, and this record nearly forgot it.** `0042`
decision 2 requires every code the backend can emit to carry a user-facing sentence in
the served page's `ERROR_HELP` table, and `test_ui_generate.py` pins both directions plus
an exact census count. This record's first draft coined the two codes above and said
nothing about the obligation; **preflight fired**, naming both, and it fired on a block
whose targeted test scope had not included that module. The sentences were written and
the census moved 33 → 35 with an *"amended, not weakened"* note, exactly as `P9-G` moved
it 32 → 33, and `P13-A`'s brief records the resulting `write_set` amendment. The general
form, for whichever block coins the next code: **the page's help table is part of what a
new refusal costs**, and it does not wait for a pane to display it in — `P13-H` builds
the verification pane, and until then the sentences describe the product as it is.

**The `200` is declared and is not reachable until `P13-F`. That is inside `0081`
decision 4's bound, and the alternative was considered and rejected.** The honest
statement of the boundary: the *path* has a producer today — this block's own code
answers every request that reaches it — while the *`200`* has none, because nothing
writes a `result_ref` onto a `verify` row until the verification agent exists. Declaring
only `401`/`404`/`500` would have made every declared response reachable, and was
rejected on two grounds: `0081` decision 4 instructs this block to use
`/generate/{job_id}/result`'s shape and that shape has a `200`, so omitting it invents a
fourth shape rather than copying one; and a result route that declares no result would
oblige `P13-F` to open the frozen envelope a second time, for a single response code.
`test_verify_result_is_declared_in_the_generate_result_shape` compares the two
declarations to each other rather than to a copied literal, so they cannot drift apart.

**`VerificationReport.schema.json` stops being unreferenced, and gains a model.** It has
been on disk since `0026` decision 5 parked the dormant five *"outside the freeze"*, with
nothing in the machine shaped like it. This block declares it as the new path's `200`, so
`0026` decision 8's rule — a control that exists in a document and not in the machine is
the failure, not the fix — applies to it for the first time. Four Pydantic models mirror
it field for field in `backend/app/routes/verify.py`, and
`test_verification_report_model_and_its_parked_schema_agree` validates a populated
instance against the schema file in both of the shapes `snippet` allows. One detail worth
recording because it would otherwise be found by a failure in the field: the schema types
`snippet` as a string, so a `null` does not validate against it, and the route carries
`response_model_exclude_none=True` so the first report ever returned omits it instead.

**It stays in `DORMANT_SCHEMA_FILES`**, with a comment saying why: the property that list
pins is *"parked on disk and named by the validity check"*, which is still true of it and
still worth a tripwire. What changed is recorded here rather than by quietly editing the
list.

**Document and machine agree, checked against the running app** rather than inferred:
`GET /openapi.json` from the live backend declares the same two additions, the same
`$ref` targets, and a `VerificationReport` with the same `required` set as the committed
contract. Nothing regenerates `contracts/openapi.json` from the app (`0028` decision 4),
so this agreement is maintained by hand and is worth stating as measured.

## Decision 4 — `API_VERSION` stays `1.0.0`, recorded against the code rather than assumed

`0081` decision 4 did the reasoning and asked for it to be *recorded* rather than
re-decided (`0077` decision 6): adding a request body to a POST that declared none, and
adding a new path, breaks **no existing caller**.

**Re-derived first-hand at this block, and the sweep was cross-checked because the
obvious tool lies here.** `git grep -e /verify` is silently useless — MSYS rewrites a
leading-slash argument to a Windows path before `git.exe` sees it, and every route in
this codebase begins with a slash (`F8`, and `CLAUDE.md`'s Platform facts). The doubled-
slash form and a plain `grep` sweep of the whole tree — including frozen `frontend/**`,
where `0075` decision 2's caller table had already been caught short once — agree:

- **The only occurrence of the string `"/verify"` in any executable file in this
  repository is the route decorator itself.** No `.py`, no `.cs`, no `.js`, no test and
  no script calls it. `installer/verify_bundle.py` and `ci.yml`'s reference to it are a
  filename coincidence, not a caller.
- Every route but `/health` is protected by `verify_bearer_token` at router inclusion
  (`F7`), so the `401` the new path declares is honest by inheritance and
  `backend/app/auth.py` was not touched. `test_auth_surface.py` already covers the new
  route by construction — it enumerates `app.routes` rather than a list.

`API_VERSION` therefore stays `1.0.0`. `backend/app/version.py` is in the brief's
`forbidden` set and is unstaged in this block's commit.

**One thing this record adds beyond the finding.** `version.py`'s own docstring says the
constant *"must equal `info.version` in contracts/openapi.json"*, and nothing anywhere
held those two to each other. `test_api_version_did_not_move_when_the_envelope_opened`
now does. `0081` decision 4 warns that the package version and `API_VERSION` will
*disagree* when the package moves to 2.0.0 and that this is correct; the new pin is
against `info.version` in the contract document, which is the one that must agree, and it
is deliberately not against the package version.

## Decision 5 — `/settings`: `0075` D2 and `0081` D3 are about different things, both stand, and `P13-B` executes

**This was the operator's answer at the approval gate on 2026-08-22 and is restated here
as applied.** The contradiction was real and is of the class `CLAUDE.md` says to halt on:
`0075` decision 2 ordered `/settings` *"retired… the route is deleted, and its
declaration is removed from `contracts/openapi.json`"*; the retirement was never
executed; `0081` decision 3 then scheduled *"`/settings` persistence"* at `P13-B` without
mentioning `0075` anywhere.

**The collision is on a route name, not on a requirement.**

- **The page-settings stub is retired, as `0075` decision 2 ordered.** The route file is
  deleted, the declaration leaves the contract, `test_envelope_freeze.py`'s *"Decision 6"*
  section and the two `test_contracts.py` tests go with it, and the six
  `test_ipc_auth.py` callers are **re-pointed at another protected route, not deleted**.
  `0075` decision 2's halt line stands verbatim: if re-pointing any of those six cannot be
  done without weakening it, halt.
- **In-product provider configuration is a separate, newly designed surface** — gap 18,
  which has no other home. `0075` decision 2's first objection, that a real `/settings`
  creates a *third* answer to "where does a page setting live", does not reach it:
  provider configuration is not a page setting, and this is the *first* answer to where
  it lives. That is why both records survive intact rather than one winning on recency.
- **`0075` decision 2's second objection survives and is answered by decision 7 below.**

**The caller table is corrected here, because `0075` decision 2's is short by one that
matters.** Re-derived: **eleven** tracked non-documentation files carry the string, and
`backend/tests/test_ui_skeleton.py:150` — `assert client.get("/settings").status_code ==
401` — is a live protected-route assertion that no record has ever named and that breaks
the moment the route is deleted. Three further hits are false positives, listed so nobody
re-chases them: `provider.py:428` and `test_llm_cli_transport.py:140` match only
`.claude/settings.json`, and `test_ui_apply.py:409` is a comment. `P13-B` re-derives the
table with the doubled-slash form before deleting anything.

### A halt condition this block found, that no record and no caller table has ever named

**There is a twelfth caller, it is in the frozen tree, and every `/settings` sweep ever
run in this repository was structurally incapable of seeing it.**

`frontend/AutomationAI.Tests/BackendIntegrationTests.cs:79` issues
`unauthenticatedClient.GetAsync("settings")` against
`http://127.0.0.1:{port}/` and asserts `HttpStatusCode.Unauthorized`. It is a plain
`[Fact]` with no `Skip`, inside the test that starts the **real backend process** — it is
the product's live proof that the bearer token is enforced across the process boundary.
It runs in `scripts/preflight.ps1`'s .NET gate and in CI's frontend job.

**The argument has no leading slash**, so it matches neither `git grep -e //settings`
(`F6`'s eleven-file table, and `0075` decision 2's table before it) nor
`grep -e "/settings"`. Both of the sweeps this repository has learned to trust — the
doubled-slash form that works around the MSYS rewrite, and the plain-`grep` cross-check
that catches what `git grep` cannot — search for a string this caller does not contain.
The lesson generalises past `/settings`: **a caller table built from a route pattern that
begins with a slash cannot see a caller that omits it**, and an HTTP client with a base
address makes omitting it the natural style.

**The consequence, measured against the running backend rather than reasoned about:**

| Request, unauthenticated | Today | After the route is deleted |
|---|---|---|
| `GET /settings` | `401`, `ERR_UNAUTHORIZED` | — |
| `GET /no-such-route` | — | `404`, `{"detail":"Not Found"}` |

Authentication is a **router-inclusion dependency** (`main.py`), not middleware, so a
request that matches no route is answered before any dependency runs. Deleting
`/settings` therefore turns that assertion's answer from `401` into `404`, and the xUnit
test fails. **`frontend/**` is frozen (`0018`), so `P13-B` cannot re-point it the way it
re-points the six `test_ipc_auth.py` callers.**

**This record does not resolve it, and deliberately so.** Every available resolution is a
record's work, not an executing session's: editing the frozen tree needs `0018` reopened;
making an unmatched path answer `401` is a change to the auth surface and halts under
`run-block` §5; and keeping a route alive at `/settings` to satisfy a test contradicts the
retirement this decision just upheld. What this record does is convert a landmine into a
**named halt condition for `P13-B`**, with the measurement already done, so the operator
decides it at that block's gate with the cost in front of them. `0075` decision 2's halt
line — *if re-pointing a caller cannot be done without weakening it, halt* — now has a
caller it cannot re-point at all.

**Nothing about the adjudication changes.** The two records are still about different
things and both still stand; what moved is the price of the retirement half, and it moved
before `P13-B` started rather than during it.

**The split is mechanical, not a matter of care.** `P13-A` adjudicates and designs;
`P13-B` executes both halves. `backend/app/routes/settings.py` is in this block's
`forbidden` set, and this block's staged set contains no file whose name contains
`settings` — checked, not asserted.

## Decision 6 — the credential determination: **no credential value is persisted by anything this design authorises**

`P13-A`'s Q-A created an explicit halt condition — *"the gate record must determine,
explicitly, whether any credential is persisted at all"* — because `0029` decision 2 puts
an outbound provider credential on `run-block` §5's safety-critical list, where a block
halts and takes its own record however reversible the change looks.

**Determined: no. The credential does not move, and no surface this record authorises
accepts, echoes, stores or displays a key value.**

- The configuration surface `P13-B` builds carries **provider, model, endpoint, context
  length and the *name* of a stored credential** — the five values `resolve_provider()`
  already reads from the environment. The name is a plain string, exactly as
  `AUTOMATIONAI_LLM_CREDENTIAL` already is.
- The key itself continues to enter through the existing one-time console command,
  `python -m backend.app.llm.credentials set <name>`, and `backend/app/llm/credentials.py`
  stays in `P13-B`'s `forbidden` set — read its API, do not edit it.
- `P13-B` neither reads nor lists the credential store: it does not resolve a name to a
  value and does not report whether a name exists. A wrong name surfaces the way it does
  today, through `CredentialNotFoundError` on first use.
- **This is what keeps `0081` decision 3's §6.4 latitude genuinely available.** Taking
  the other half of gap 18 would not have been an in-flight option at all; it would have
  halted under `0029` decision 2 and become its own block. Any drift toward accepting a
  key value **halts**.

This determination is not new policy: it is the operator's (A1) answer at `P13-B`'s
approval gate, recorded here because `P13-B`'s brief says it *"cannot start without"* it
and no `facts[]` entry can re-derive a determination that lives in a record.

## Decision 7 — the cleanup rule for the new `AUTOMATIONAI_DATA_DIR` producer: **it never grows**

`0075` decision 2's second objection was that a real settings store puts *"a new producer
under `AUTOMATIONAI_DATA_DIR` with no cleanup rule"* — the rule `0038` decision 4
explicitly defers. That objection survived the adjudication and is this record's to
answer. The brief allowed either answer: say what the rule is, or say which record will
and why deferring is safe.

**The rule, and it is binding on `P13-B`: the provider-configuration store is a single,
fixed-key, self-overwriting file. It is rewritten in place and never accumulates, so it
has nothing to retain and nothing to clean up.**

- **Not one file per job, per session, per project or per anything else.** If `P13-B`'s
  design turns out to need more than one file, or a file whose size grows with use, it is
  a fourth *accumulating* producer, this rule does not cover it, and the block **halts**
  and takes its own record.
- The precedent is already in the tree: `credentials/` writes one entry per named
  credential and has needed no retention rule for the same reason.

**`0038` decision 4's deferral is left standing, and this record does not pretend to have
discharged it.** That deferral covers the three accumulating producers — `generated/`
results, the `apply/` workspace, `backups/<job_id>/` originals — and its stated reasoning
is that *"a cleanup rule is itself a deletion feature"* that risks deleting the very
backups `0038` decision 2 exists to provide. Nothing above writes a deletion feature; a
store that does not grow is the opposite of one. The standing obligation in `PROGRESS.md`
stays exactly where it is, unowned, and **its count of producers does not change**,
because a non-accumulating file is not the kind of producer it is counting.
`PROGRESS.md` is not edited by this block by any hand — only `close-block.ps1`'s tick.

## What this record does NOT decide

- **Whether `/repair` gets a body or a result path.** `0081` decision 4 lists it among
  the pieces that arrive *"only when a block needs each piece"*. No block needs it yet.
  `POST /repair` still takes `payload: dict` and discards it, and its declared `422` is
  still unreachable — the same defect this record fixed for `/verify`, left standing
  deliberately rather than fixed in passing.
- **A requirements route, or traceability retrieval.** `P13-E` and later.
- **What the verification agent does.** `P13-F`. This record declares the address its
  output is fetched from and the shape of that output; it builds no engine and stores no
  report.
- **The shape of `P13-B`'s configuration file** beyond decision 7's bound — the file
  name, its location under the data directory, and its key names are `P13-B`'s to design
  under Q-B's answer (the environment still wins per value, and the page shows which
  source won).
- **Whether `frontend/**` ever learns the five `AUTOMATIONAI_LLM_*` variables.** It is
  frozen (`0018`), gap 18 is closed without touching it, and the standing obligation in
  `PROGRESS.md` is untouched.

## Determined by the records — carried, not re-litigated

1. A new HTTP path takes a record, committed **before** the code (`0026`, carried as
   `0038`'s item 1). This record's commit is a strict ancestor of the commit that adds
   the route.
2. The freeze test moves in the same change as the contract (`0081` decision 4).
3. `422` is declared only on body-taking operations; the `400` set is exactly four
   routes; `500` is declared everywhere (`0027` decision 6, as amended three times).
4. `ErrorEnvelope.code` is an unconstrained string with no enum, so a new code breaks no
   frozen contract (`0030` decision 6, `0032` decision 1).
5. Refusals on a read endpoint separate by error code, never by inventing a status
   (`0032` decision 1).
6. Request bodies are typed models with `extra="forbid"`, and their schemas are
   generated from the model rather than hand-written (`0027` decision 3).
7. `backend/app/auth.py`, `backend/app/graph/**`, `backend/app/routes/ingest.py`,
   `frontend/**` and `backend/app/version.py` are untouched by this block — lane L1 is
   strictly serial, `frontend/**` is frozen, and the other two are safety-critical or
   pinned (`run-block` §5, `0018`, `0081` decision 4).
8. `PROGRESS.md` is written only by `close-block.ps1` (`0022`, `0073`).
