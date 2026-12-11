# 0131 — The 4.0.0 envelope record: both SITL bodies typed, a batch result address, and two write routes that refuse

- **Date:** 2026-09-01
- **Status:** accepted
- **Block:** `P16-A`, executing `docs/plans/v2/P16-A.md` as authored at `bc2d71c` and
  restated in that row at `49607dc`. Phase 16's first block, and `0128` decision 3's gate
  record for 4.0.0. It moves the wire and freezes the shape; it builds **no transport, no
  interlock, no simulated target and no executor** — `P16-B`, `P16-C`, `P16-D` and `P16-G`
  do that.
- **Model:** Fable 5.1 (`claude-fable-5-1`) — `0128` decision 4's routing for every
  Phase 16 block, **honoured rather than deviated from**. The question that memory
  carried from the 2026-08-30 session — a session cannot change its own model, and the
  prior attempt ran on Opus 5 — was moot on arrival: the session model was checked first,
  and it was the one the record names — read as the Fable 5 **tier**, which is the only
  thing any routing record names; none names a point release, and 5.1 is that line. No escalation was triggered: no gate failed, so the
  two-fix budget was never opened, and this block carries no *"recommend elevation"*
  sentence because there is no tier above the one it ran on (`0128` decision 4).
- **Helper agents:** **every file in this block was written by this session alone**, and
  every command in the evidence was run by it. Ultracode was **on**, and this session's
  standing instructions — unlike those `0107`, `0128`, `0129` and `0130` each recorded —
  define that setting as the operator's opt-in to the Workflow tool. It was used for
  exactly one thing: a **read-only adversarial review** of the finished diff and of this
  record, after both existed and before preflight, on `run-block` §4's terms for
  `/code-review` — findings reported, nothing applied by a subagent, nothing frozen
  touched. The lane rule permits reads to fan out and forbids writes to; no write fanned
  out. What the review found and what was done about it is in the evidence file's own
  section and restated under *The review* below. The per-session gate question was
  therefore not put as a question: the operator's session setting answered the read
  half, and the write half was never on the table for a frozen-envelope block. **One
  reviewer did write**, and it is recorded rather than smoothed over: scratch files into
  the session's scratchpad directory, outside the repository, one of which overwrote the
  session's own census script. `git status --porcelain` before and after the review
  listed exactly this block's twelve paths with nothing staged, so the repository was
  untouched; the script was restored from the session's copy and re-run, byte-identical
  to the capture taken before the review.
- **Supersedes / amends:** nothing frozen is *removed*. It **opens** the 4.0.0 envelope
  by addition only, exactly as `0128` decision 3 bounds it, and it **executes** `0130`
  decisions 1–6 — restating each as applied. Three pins are **amended, not weakened**,
  each with its reason (decision 6): `test_declared_error_codes_are_each_deliverable`'s
  `with_400` set, four routes → six; `test_the_census_is_not_vacuous`, 61 → 64; and the
  generated-pair tuple in
  `test_request_schemas_still_match_the_models_they_were_generated_from`, eleven → twelve.
  `DORMANT_SCHEMA_FILES` is **unchanged**, with the comment `0087` decision 3 and `0101`
  decision 3 each wrote for the same situation. **`DEF-63` is closed** (decision 3).
  **`DEF-64` is registered** (decision 6): a one-directional pin found by the mutation
  drill, not by this block's change. `0087` decision 4's `API_VERSION` finding is
  **re-derived and left standing** (decision 7).
- **Related:** `0130` (this block's own gate; every determination below is that record's,
  applied), `0128` (the 4.0.0 gate; decision 3's additive-only bound and `API_VERSION`
  no-move, both re-derived here; decision 2's interlock, untouched), `0087` decisions 1–4
  (the 2.0.0 envelope record — the shape this repeats a third time, the declare-and-serve
  rule, the producerless boundary for a declared `200`), `0108` (the 3.0.0 envelope record;
  decision 7's arithmetic form), `0127` decision 3 (the served-equals-frozen pin that
  makes declare-and-serve mechanical), `0032` decision 1 (result-route refusals separated
  by code), `0026` decisions 5 and 8, `0027` decisions 3 and 6, `0042` decisions 2 and 3,
  `0101` decision 3 (hand-written so it can `$ref` a file), `0081` decision 4 (bounded
  openings), `0007` (`DEF-63`'s failure shape), `0060` (evidence digests), `0129` (pushes
  resumed; why this close pushes).

---

## Context — measured this session at `49607dc`, not carried from the brief

`origin/main` stood at `8de4439` and the tree **ahead 3** at the first derivation:
`e215fc4` (`0129`'s verdict, `RC-4`'s designed terminal state), `bc2d71c` (this brief and
`0130`) and `49607dc` (the row citing the brief's commit). Working tree clean. The ledger
held **zero** `### OPEN` entries; `docs/verification/GITHUB_PAUSED.md` is absent, so
`close-block.ps1` reads `PUSH` and `RC-1`…`RC-4` all bind. Those three commits travel with
this close, as `0130` said they would.

**All nine facts were re-derived before any file moved**, by `scripts/tools/precheck.py`
over the brief: **7 OK, 2 DRIFT**. Both drifts are `F1` and `F2`, and both are the same
non-drift: their `rederive` commands invoke `.venv/Scripts/python.exe`, which is
gitignored, so the baseline run in a throwaway checkout of `8de4439` exits **127** —
*"No such file or directory"* — while the live run answers exactly what each claim says:
`28 33 [] False` for `F1`, and two `Payload` free-form objects for `F2`. That is the
gitignored-interpreter shape this repository has already recorded; the live outputs are
the claims, byte for byte. **`F3` and `F4`, the load-bearing pair, were OK in both runs**:
`/sitl/run` still called `create_job_async` at `sitl.py:19`, the executor still leased
only `WHERE task_name IS NOT NULL` at `executor.py:567`, and `served == frozen` still held
in both directions at `test_envelope_freeze.py:1178`. Had either moved, decisions 1 and 3
below would have been built on sand.

**The pre-block precheck run cannot be reproduced from the finished tree**, because the
block changed the tree — `CLAUDE.md`'s trap. It was captured to a file **before the first
edit**, with `git rev-parse HEAD` and an empty `git status --porcelain` printed beside it,
and that capture is what the evidence embeds.

**Line endings were byte-counted before the first edit and after the last.** Two files in
the write set are CRLF — `backend/app/routes/sitl.py` (CR=20) and
`backend/tests/test_envelope_freeze.py` (CR=1914) — and every other one is LF. Both CRLF
files were edited **at byte level** (`rb`, replace with `\r\n` needles, `wb`) and are CRLF
after (285 and 2219, CR equal to LF in each); every LF file is LF after. **No file
flipped.** The Bash tool's heredoc mangled the route module's first write — a known trap
with large prose containing apostrophes — and the file was written from a scratch copy
instead; the failed attempt wrote nothing.

---

## Decision 1 — the envelope diff as applied: one path, three components, two bodies, two refusals, one trued `200`

`0128` decision 3's bound is *"additive only"*, and `0130` decision 1 removed one of its
four items. What landed in `contracts/openapi.json` — **114 insertions, 1 deletion**, the
deletion being the `"Deployment complete"` description line that decision 4 trues:

| # | Addition | Shape |
|---|---|---|
| 1 | `requestBody` on `POST /sitl/deploy` | `required: true`, `application/json` → `$ref: #/components/schemas/SitlDeployRequest` |
| 2 | `requestBody` on `POST /sitl/run` | `required: true`, `application/json` → `$ref: #/components/schemas/SitlRunRequest` |
| 3 | `content` on `/sitl/deploy`'s `200` | `$ref: #/components/schemas/Job`; description trued (decision 4) |
| 4 | `400` on both posts | `$ref: ErrorEnvelope`, one description: *"No simulation target is registered"* |
| 5 | `GET /sitl/{job_id}/result` | `200` → `$ref: SitlRunResult`; `401`, `404`, `500` → `$ref: ErrorEnvelope`; one `job_id` path parameter — `/generate/{job_id}/result`'s shape, key for key |
| 6 | `components.schemas.SitlDeployRequest`, `.SitlRunRequest`, `.SitlRunResult` | each `$ref: ./schemas/<Name>.schema.json`, the sibling-file convention every other component uses |

Item 6 is not a further addition to the *surface*: it is how this document expresses items
1, 2 and 5, exactly as `VerifyRequest` expressed `POST /verify`'s body at `0087`. **No
path, no operation, no response code, no `requestBody` and no `required` entry was
removed anywhere**, and no pre-existing `components.schemas` entry changed — decision 7
prints every counter. The new path sits directly after `/sitl/run`, as
`/verify/{job_id}/result` sits after `/verify`.

**The document was edited canonically.** `contracts/openapi.json` round-trips through
`json.dumps(indent=2)` byte-identically, which was asserted before the edit; the edit was
made on the parsed document and written back the same way, so the diff is the change and
nothing else. Nothing regenerates this document from the app (`0028` decision 4); the
agreement with the machine was **checked against the running application**: the served
document's path set equals the frozen one (29 each), both served `requestBody` entries
name the same `#/components/schemas/…` refs as the frozen ones with `required: true`, and
the served `GET /sitl/{job_id}/result` declares `get` alone with `SitlRunResult` at
`200`. One difference is inherited and stated so it is not rediscovered: the served
`/sitl/deploy` `200` names `JobModel`, the Pydantic class, where the frozen document
names `Job`, the component — the same file, `Job.schema.json`, and the same naming gap
every job-returning route has carried since `0026`.

## Decision 2 — the three shapes as applied, and which of them is generated

`0130` decision 2 fixed a run as a **batch**; the brief fixed the field lists. Applied:

```
SitlDeployRequest        GENERATED from the model -- the twelfth pair in the tuple
  project    string, required, minLength 1
  target_id  string, required, minLength 1
  additionalProperties: false

SitlRunRequest           HAND-WRITTEN, draft-07, so `cases` can $ref a sibling FILE
  target_id  string, required, minLength 1
  cases      array, required, minItems 1, items: $ref ./SitlTestCase.schema.json
  additionalProperties: false

SitlRunResult            HAND-WRITTEN, draft-07, same reason for `results`
  job_id     string, required
  target_id  string, required
  results    array, required, items: $ref ./SitlResult.schema.json
  additionalProperties: false
```

**`SitlDeployRequest` joins the generated-pair tuple; the other two do not, and that is
`0101` decision 3's rule applied unchanged.** `model_json_schema()` inlines a nested model
under `$defs` and cannot emit a file-level `$ref`, so the two schemas that must consume a
parked sibling file are hand-written and each is held to its model by a **populated
round trip** — `test_sitl_run_request_model_and_its_hand_written_schema_agree` and
`test_sitl_run_result_model_and_its_hand_written_schema_agree`, on the pattern
`test_envelope_freeze.py` already uses for `RequirementSet` and `VerificationReport`.
Each round trip proves the `$ref` is **load-bearing in both directions**: a stimulus step
of type `read`, which the parked enum does not name, is refused by the file *and* by the
model; an empty batch and an unknown key at either level are refused by both. **The mirror holds on the file's own terms, and the review sharpened it.** A stimulus
step's and an expectation's optional fields are typed `string`, `integer` and `number`
in the parked file with no `null`, so the models refuse an explicit `null` there
(`_no_explicit_null`, keyed on `model_fields_set` so an absent field stays optional) and
carry `strict=True` on every numeric field so a numeric string is refused as the file
refuses it; fields the file types `{}` keep accepting `null`. Before the review the
models accepted both — the round trip and the live tests now pin each case, and the
round trip serialises with `exclude_none` because an absent optional is omitted, not
sent. One asymmetry is stated rather than hidden: draft-07 admits a float with a zero
fraction for `integer`, so the file accepts `10.0` where the strict model refuses it —
the model is narrower than the file by exactly that, the safe direction for a typed body
(`0027` decision 3), and the pin asserts the asymmetry by name so a widening fails.

**`SitlTestCase` and `SitlResult` have models in the machine for the first time**, in
`backend/app/routes/sitl.py`: `SitlSetupWrite`, `SitlStimulusStep`, `SitlExpectation`,
`SitlTestCase`, `SitlObservation`, `SitlResult`, each `extra="forbid"` because the parked
files close every object they declare, each mirroring its file **as parked** — a stimulus
step has no required field in the file and none in the model. `0130` Context measured the
token `Sitl` in zero `.py` files under `backend/app/`; it now appears in one. **Both parked
files are referenced, never edited**: they are in the brief's `forbidden` list, and the
staged set was checked against it.

**Referenced here, produced elsewhere — field by field, `0096` decision 7's form, third
instance:**

| Field | Consumer here | Producer |
|---|---|---|
| `SitlRunRequest.cases[]` (`SitlTestCase`) | `POST /sitl/run` validates it inline | **none in the product** — `P16-E` drafts cases from approved requirements |
| `SitlRunResult.results[]` (`SitlResult`) | `GET /sitl/{job_id}/result` declares it | **none** — `P16-G`'s executor |
| `SitlDeployRequest.project` | validated, then refused | the page, at `P16-I` |
| `SitlDeployRequest.target_id`, `SitlRunRequest.target_id` | validated as a non-empty string and **nothing else** | what it names is `P16-B`'s allowlist entry |

`target_id` is a bare string and names an entry, not an address — `0130` decision 1's
capability shape. **Nothing in this block's diff names an allowlist, a target registry, or a transport
discriminator** — as a path, an operation, a property or a code literal — and that was
checked rather than assumed: a structural sweep over the three `/sitl` paths, their
summaries and every property key of the three new schemas found **0** such names, and a
token sweep over the route module's 109 non-comment, non-docstring code lines found **0**.
The prose that says those things are `P16-B`'s is not a surface, and is not counted.

## Decision 3 — both write routes refuse, and `DEF-63` is closed by that refusal

`0130` decision 3, applied to both routes. Each validates its typed body and then raises
one shared refusal:

```
400  ERR_SITL_NO_TARGET_REGISTERED
     "No simulation target is registered, so there is nothing to deploy to or run
      against. Registering one is the Production Safety Interlock's work, which does
      not exist yet."
```

**It is unconditional and knows nothing about targets.** That is the whole reason it is
the right answer rather than a stub: an empty allowlist produces exactly this refusal once
`P16-B`'s lookup exists, so `P16-B` replaces a hardcoded refusal with a real lookup that
returns the same thing for the same input, and no commit in this repository's history holds
a controller-write path answering anything but a refusal without a guard in front of it.
The interlock — store, default-deny check, enforcement call site, transport discriminator —
is untouched and remains `P16-B`'s.

**`DEF-63` is closed, as a consequence rather than as extra work.** The
`create_job_async` call at the old `sitl.py:19` is gone; `POST /sitl/run` creates **no
row**. `test_sitl_route.py::test_run_creates_no_orphan_job_row` reads the store rather
than inferring from the status: the route module's `job_store` is pointed at a **fresh**
store whose jobs table is asserted **empty** after the call — the literal form of exit
criterion `E7` — and the session store's `(id, type)` set is asserted **unchanged**. The
pin was drilled: with the `create_job_async` call put back (mutation `M08`), the test
failed; the file was restored by SHA-256. No `sitl_run` task was registered — registering
one means writing `P16-G`'s executor, and the brief names a stub task as *not an answer*.
Removing the call broke nothing the brief did not anticipate: nothing else in the product
referenced the row it used to write. **The register's closing line names the fix commit
by SHA**, on the form `DEF-60` and `DEF-59` use, and it is written by the evidence commit
that follows the fix commit — the SHA does not exist until the fix is committed, and a
pointer at the board's `proof:` field would resolve to the tick commit, not the fix (the
review's first finding).

**What the live route now does with what it used to accept.** `{"whatever": true}` on
`/sitl/deploy` used to answer `200 {"status": "deployed", "target": "local-sim"}`; it
answers `422` `ERR_REQUEST_VALIDATION`. `{"anything": 1}` on `/sitl/run` used to answer
`202` and leave `('job-…', 'sitl_run', 'queued', None)` in the table; it answers `422`. A
valid body on either answers the `400` above. All three are driven live in
`test_sitl_route.py`, and `test_both_write_routes_and_the_result_path_are_behind_the_token`
reads the brief's `auth.py` halt condition from the three live routes: `401` without the
token on each, the router still mounted under `protected_dependency` at `main.py:199`.

## Decision 4 — `/sitl/deploy`'s `200` declares `Job`, is trued, and stays `200`

`0130` decision 5, applied. The `200`'s `content` is `$ref: Job`; `components.schemas`
gains nothing for it. Its description, which read *"Deployment complete"* — a claim the
route never honoured — now reads *"Deployment job accepted; its state is read through
`GET /jobs/{job_id}`"*, on `0127`'s precedent for truing a false description in place.
That one line is the diff's single deletion.

**The `200` is declared and unreachable until `P16-F`**, exactly as `/verify/{job_id}/result`'s
was until `P13-F` (`0087` decision 3): the *path* has a producer — this block's route
answers every request that reaches it, in the declared `ErrorEnvelope` — while the `200`
has none. `test_sitl_deploy_declares_a_job_at_200_and_keeps_the_200` pins both halves and
asserts `"202" not in deploy`: a later block that *"fixes"* the inherited mismatch with the
other job-returning routes fails there and is sent to a record, because removing a declared
status code is a contract removal (`0128` decision 3). Drilled both ways: renaming the
`200` to `202` (`M14`) and pointing it at `ErrorEnvelope` (`M01`) each failed that test
alone.

## Decision 5 — the result path is served, not merely declared

`0087` decision 3's rule and its check, reused word for word. The route is
`read_sitl_run_result` in `backend/app/routes/sitl.py`, on `routes/verify.py`'s pattern
**as it stood at `P13-A`** (`a6cd9eb`) — the form for a result route whose `200` has no
producer yet:

| Situation | Code | Status |
|---|---|---|
| No such job, or the id names a job of another type | `ERR_SITL_JOB_NOT_FOUND` | 404 |
| The job exists and has produced no results | `ERR_SITL_RESULT_NOT_READY` | 404 |

The second is currently the only outcome for a real `sitl_run` job, and the docstring
says so: nothing writes a `result_ref` onto such a row until `P16-G` exists, so *"no
results yet"* is true of every SITL run job there can be. `P16-G` resolves the stored
results and returns them; the two refusals stay. New values rather than reuses of the
verify or generate codes, for `0087` decision 3's reason.

Live, side by side, from `test_sitl_route.py`:

```
GET /sitl/job-00000000/result          404  ErrorEnvelope, code=ERR_SITL_JOB_NOT_FOUND, correlation_id=…
GET /sitl/<a dummy job's id>/result    404  ErrorEnvelope, code=ERR_SITL_JOB_NOT_FOUND   (wrong type)
GET /sitl/<a sitl_run row's id>/result 404  ErrorEnvelope, code=ERR_SITL_RESULT_NOT_READY, the id and state in the message
GET /sitl/job-00000000/no-such-thing   404  {"detail": "Not Found"}                  (FastAPI's default -- what unserved looks like)
POST /sitl/job-00000000/result         405
```

The `sitl_run` row in the third line is created through the store's own API by the test,
on purpose — the exact thing the route no longer does — because it is the only way to
reach the second arm until the type has a producer. Dropping the type check (`M10`) failed
the test that distinguishes the first two lines.

## Decision 6 — three pins amended, one kept, and what fired

Each amendment is authorised by `0130` decision 3 and recorded here; each was observed
firing before it was amended, in the runs the evidence embeds.

- **`with_400`, four routes → six.** With the contract edited and the test untouched,
  `test_declared_error_codes_are_each_deliverable` failed naming exactly
  `('/sitl/deploy', 'post')` and `('/sitl/run', 'post')` as extra members, and it **fired
  alone** — `1 failed, 52 passed`: `test_declared_status_codes_are_exactly_the_0027_set`
  did not fire, because `400` has been in its pinned set since `0027`, and the new `GET`
  declares only codes the result paths before it declare. Checked rather than assumed,
  and both docstrings now say so. `with_body` grew by the same two routes, and the subset
  `with_body <= with_422` holds after the change for a reason `0130` decision 6 makes
  sharper than `0087` decision 1's: the machine had produced this `422` all along.
- **The `ERROR_HELP` census, 61 → 64.** In `0042` decision 3's fixed order: the three
  sentences went into `backend/app/ui/app.js` first; `test_the_census_is_not_vacuous` then
  failed reporting **64** with `test_every_backend_code_has_a_sentence` and
  `test_every_sentence_matches_a_code_the_backend_emits` both green; only then did the
  number move. The sentences describe the product as it is — no simulation runs in this
  version — and the SITL panel is `P16-I`'s, exactly as `0087` decision 3's two sentences
  preceded the pane `P13-H` built.
- **The generated-pair tuple, eleven → twelve.** `SitlDeployRequest` is flat and is
  generated; its file round-trips against the model with `title` and `description`
  excluded. `SitlRunRequest` and `SitlRunResult` deliberately do **not** join it (decision 2).
- **`DORMANT_SCHEMA_FILES`, unchanged**, with the paragraph `0087` decision 3 and `0101`
  decision 3 each wrote: the property the list pins — parked on disk and named by the
  validity check — is still true of `SitlTestCase.schema.json` and `SitlResult.schema.json`,
  and both are still producerless. `ALL_SCHEMA_FILES` in `test_contracts.py` gains the
  three new files, with the restatement that adding the entry is what *creates* the check.

**Nine pins were added** to `test_envelope_freeze.py`, in the `0087`/`0102` forms: the
bodies and their component refs; the `200`-stays-`200` pin above; the shared `400`
declaration; the result path compared to `/generate/{job_id}/result`'s own declaration
**rather than to a copied literal**, so the two cannot drift apart; the `/sitl` path set
pinned to exactly three with their method sets, on `test_the_only_verify_paths…`'s model,
so a fourth path — an allowlist address declared here by mistake — fails **and** fails
`test_the_served_path_set_is_exactly_the_frozen_path_set` beside it (`M04` produced both
failures); the three component refs and the two file-level `$ref`s; the two round trips;
and a verb pin. Module counts: `test_envelope_freeze.py` 53 → 62 tests, `test_sitl_route.py`
new with 6.

**`DEF-64`, registered from the drill and not from this block's change.** Mutation `M09`
— `SitlDeployRequest` switched to `extra="ignore"` — was caught by the live-route test and
**not** by the generated-pair tuple, and the reason is structural: that pin iterates the
*model's* `model_json_schema()` keys and asserts each against the file, so a model that
**drops** `additionalProperties` (or any key) is invisible to it, while a model that
*changes* one is caught. The pin is one-directional. It has been so since `0027`; every
request model in the tuple carries `extra="forbid"` today, so no live drift is hidden, and
the live-route tests are the pin that holds in that direction. Registered in
`MILESTONE_2_MASTER_OUTLINE.md` §1.3 as **open, unowned** — by the evidence commit that
follows the fix commit, in the same register edit that names `DEF-63`'s fix SHA — fix
direction named: iterate
the *file's* keys too, or compare the two dicts whole with `title`/`description` popped.
Not fixed here — `test_envelope_freeze.py` is in the write set, but the tuple pin is `0027`'s
and widening it is a change to how eleven other schemas are held, which is another row's
work.

## Decision 7 — the additive-only arithmetic, and `API_VERSION` did not move

Re-derived by machine census over the **stored blob** at `49607dc`
(`git show 49607dc:contracts/openapi.json`) and the working tree, each number printed from
its own side:

| Measure | base `49607dc` | after | verdict |
|---|---|---|---|
| paths | 28 | 29 | +1: `/sitl/{job_id}/result` |
| `components.schemas` | 33 | 36 | +3 |
| operations (path, method) | 32 | 33 | +1 |
| declared response codes (op, code) | 126 | 132 | +6: two `400`s, four on the new `GET` |
| operations declaring a `requestBody` | 14 | 16 | +2 |
| `required` lists in the document | 3 | 3 | SAME |
| `required` entries summed over those lists | 5 | 5 | SAME |
| `info.version` | `1.0.0` | `1.0.0` | SAME |
| paths / schemas / operations / codes / bodies / `required` lists **removed** | — | 0 | SAME |
| entries added to a **pre-existing** `required` list | — | 0 | SAME |
| pre-existing `components.schemas` entries changed | — | 0 | SAME |
| existing operations whose declaration changed | — | 2 | both `/sitl/*` posts, every change an addition or the trued `200` |

The document's own `required` lists are the three inline schemas it carries; every
component is a `$ref` to a sibling file, so the three new files' `required` lists (2, 2
and 3 entries) live in files that did not exist at the base — nothing pre-existing grew.

**`API_VERSION` did not move.** It is the string `1.0.0` at `backend/app/version.py:8`,
`contracts/openapi.json`'s `info.version` is `1.0.0`, and
`test_api_version_did_not_move_when_the_envelope_opened` holds the two to each other. The
file is in the brief's `forbidden` list and is not in the staged set, so the finding cannot
quietly become an edit. The IPC contract version moves when the contract's *shape* moves in
a way that breaks a caller; adding a path, three components, two bodies the routes had
always demanded, and two refusals breaks none — nothing in the product or the page calls
either SITL route. It is re-derived again, not cited, at `P16-L`.

## The mutation drill — every new pin was broken before it was trusted

Fourteen mutations in the first drill, each applied at byte level, each run against the
test meant to catch it, each restored from the captured bytes and verified by SHA-256:
**14 caught, 14 restored** — and a second, smaller drill after the review over the pins
the review caused (the explicit-null refusal and the strict numerics), recorded in the
evidence beside the first. They cover the contract (`M01`–`M05`, `M14`), the two hand-written schemas
(`M06`, `M07`), the route module (`M08`–`M12`: `DEF-63` reintroduced, `extra="ignore"`,
the type check dropped, the enum widened, the batch minimum dropped) and the help table
(`M13`). The drill's full table is in the evidence. `M09` is the one that taught something,
and it became `DEF-64` above.

## The review — twelve findings, twenty-four skeptic votes, and what was done with each

Run after the diff and this record existed and before preflight, under the Workflow tool:
five read-only lenses — halt conditions and bounds; shapes and mirrors; whether the tests
pin; every claim in this record; the user-facing sentences and the register — then two
skeptics per finding, each prompted to refute it. Twelve findings: **four survived both
skeptics, two survived one, six were refuted by both.** Every one was dispositioned by
this session, by hand; no subagent changed a file in the repository.

| # | Finding | Votes | Disposition |
|---|---|---|---|
| 1 | `DEF-63`'s closing update named no fix-commit SHA and pointed at the board's `proof:` field, which resolves to the **tick** commit, not the fix — against Method step 8 and the register's own form. Three lenses found it independently. | stands 2/2, three times over | **Fixed by sequencing**, `DEF-60`'s way: the block's substantive work is committed first, and the register entry naming that SHA lands in the evidence commit that follows. |
| 2 | The models accepted an explicit `null` and numeric strings on a stimulus step's optional fields where the parked file refuses both, so *"load-bearing in both directions"* was overstated. | stands 2/2 (once as `fix`, once as `note`) | **Fixed in the model** (decision 2): strict numerics and an explicit-null refusal on the typed optionals; `value`-style fields typed `{}` untouched. Pinned live and in the round trip, drilled. The one remaining asymmetry (`10.0` for `integer`) is stated and pinned by name. |
| 3 | This record promised a section, *The review*, and an evidence section that did not exist at review time. | stands 1/2 | **This section.** The evidence section exists once the assembler runs, which is after the review by construction. |
| 4 | The not-ready message emits the literal `/jobs/{job_id}`, its second string not being an f-string. | stands 1/2 | **Kept.** It is the house form in `verify.py` and `generate.py`, quoted verbatim by `test_repair_trace_route.py` as canonical, and the first sentence carries the real id and state. Changing three routes' convention is not an envelope block's work. |
| 5 | The `ERR_SITL_RESULT_NOT_READY` sentence spoke of *"a run started now"*, which cannot exist. | refuted 2/2 | **Reworded anyway**, to describe only what exists — a true sentence is cheaper than a defended one. |
| 6 | The orphan test's third assertion was vacuous once the second held. | refuted 2/2 | **Removed.** The two pins that matter are untouched and drilled. |
| 7 | The result route omits a conditional `result_ref` arm the brief's Method step 4 names. | refuted 2/2 | **Kept**: `P13-A`'s exact form for a result route whose `200` has no producer (decision 5). Listed as a deviation in the closure report. |
| 8 | *"Fable 5.1"* against the records' *"Fable 5"*. | refuted 2/2 | **One clause added** in the header: the point release is read as the Fable 5 tier. |
| 9 | *"allowlist"* appears in schema `description` strings though the brief's clause reads absolute. | refuted 2/2 | **Kept**: the brief's own shape table uses the word for `target_id`, and `contracts/openapi.json` serves none of it. |
| 10 | The stimulus mirror was wider than the file — finding 2 seen through the shapes lens. | refuted 2/2 as a *defect*, true as a *fact* | Folded into 2. |
| 11, 12 | Finding 1 seen through two further lenses. | stands 2/2 | Folded into 1. |

## What this record does NOT decide

- **The allowlist's address, entry shape, store and transport discriminator, and the
  enforcement call site.** All `P16-B`'s, under `P16-B`'s own record (`0130` decision 1,
  `0128` decision 2). `target_id` names an entry; what an entry is, is not said here.
- **What a deploy job does, and how activation is guided.** `P16-F`. The `200` declares a
  `Job` and nothing yet produces one.
- **The `sitl_run` task and what it writes as `result_ref`.** `P16-G`. The result route's
  second arm becomes conditional then; the refusals do not move.
- **Where approved `SitlTestCase`s are held.** The body carries them inline; a `case_ids`
  alternative is an addition, not a change.
- **`DEF-64`'s fix.** Named, registered, unowned.
- **`API_VERSION`'s value at 4.0.0.** `P16-L`, by derivation.
- **`0085` decision 2's context-reset precondition is NOT met after this block.** No
  later brief is authored here; `docs/plans/v2/P16-B.md` does not exist when this block
  closes. A fresh process is the boundary, not a `/clear`.
