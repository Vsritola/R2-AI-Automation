# 0130 — `P16-A`'s gate: the allowlist goes with its store, a run is a batch, and deploy stops claiming success

- **Status:** accepted
- **Date:** 2026-08-30
- **Block:** `P16-A`, lane `PLAN` — **authoring only.** This session authors this record
  and `docs/plans/v2/P16-A.md`, fills the row's `spec:` field, edits two Phase 16 rows
  and registers one defect. **It executes nothing, ticks nothing and closes nothing.**
  The envelope change itself runs in a fresh session under `0080` decision 3, and takes
  its own record — the one that carries the diff **as applied**, on `0087`/`0108`'s
  shape.
- **Model:** Opus 5 — `0128`'s own precedent, stated there in terms: *"a gate record is
  prose about work, not the work."* **`0128` decision 4 binds the block to Fable 5 and
  that is unamended**; `docs/plans/v2/P16-A.md` carries `model: fable-5`, so the session
  that touches the frozen envelope is the one the routing rule names.
- **Decided by:** the operator, at this gate, on 2026-08-30. Four questions were put in
  plain language, each with costed options and a named recommendation. **All four came
  back on the recommendation** — the fifth gate in this repository to do so. Answers:
  **author the brief and stop**; **the allowlist is `P16-B`'s end to end**; **a run
  covers a batch of cases**; **`/sitl/deploy` refuses instead of claiming success**.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks for them,
  which settles it before the streak does. **Ultracode was ON and does not override
  either**, exactly as `0107`, `0128` and `0129` each recorded. Per `0099`–`0102`'s
  precedent restated at `0107`: **this is not a decline and the run does not advance.**
  It stands where `0097` left it, at **fifty-seven**, anchored there rather than on the
  nearest header.
- **Supersedes / amends:**
  - **Narrows `0128` decision 3** by removing one of its four `P16-A` additions: **the
    allowlist configuration surface moves to `P16-B`**, whole (decision 1). `0128`
    stands everywhere else, including its "additive only" bound and its `API_VERSION`
    no-move finding.
  - **Corrects two factual claims in `0128`** that the machine contradicts (decision 6).
    Neither changes a determination; both would have misled the executing session.
  - **Edits two `PROGRESS.md` rows by record** — `P16-A` loses *"the allowlist
    surface"*, `P16-B` gains it — on `0033` decision 3's precedent, which is the
    authority for changing the board from a record rather than by hand.
  - **Registers `DEF-63`** in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and owns it at
    `P16-A` (decision 4).
- **Related:** `0128` (the 4.0.0 gate this narrows in one place and corrects in two),
  `0087` decisions 1–3 (the 2.0.0 envelope opening — the shape this release repeats, and
  the source of the declare-and-serve rule), `0108` (the 3.0.0 envelope record,
  `P14-A`), `0127` decision 3 (the served-equals-frozen pin that makes declare-and-serve
  mechanical), `0032` decision 1 (result-route refusals separated by error code, not by
  status), `0026` decisions 5 and 8 (the parked schemas; a control in a document and not
  in the machine is the failure), `0027` decisions 3 and 6 (typed bodies, deliverable
  codes), `0042` decisions 2 and 3 (a new refusal code owes a sentence on the page),
  `0090` and `0111` (what `P13-B` and `P14-F2` actually built, and where), `0075`
  decision 2 with `0089` (`/settings` retired in principle, deferred in fact), `0101`
  decision 3 (a request schema hand-written so it can `$ref` a sibling file), `0007`
  (the failure shape `DEF-63` is an instance of), `0020` decision 6 and `run-block` §5
  (safety-critical surfaces halt and take a record), `0080` decisions 3 and 5 (the
  author-then-execute split; model routing).

---

## Context — measured this session at `8de4439`, not carried from `0128`

`0128` measured the SITL surface eight days' worth of commits ago and its table is
still accurate on every row this session re-derived. What follows is the part `0128`
did **not** have, and each item changed something.

**The frozen contract and the served document disagree about both SITL routes.**

```
28 33 [] False
```

That is `len(paths)`, `len(components.schemas)`, the SITL routes declaring a
`requestBody` in `contracts/openapi.json`, and whether `/sitl/deploy`'s `200` carries
`content`. Against the running application:

```
[{'type': 'object', 'title': 'Payload'}, {'type': 'object', 'title': 'Payload'}]
```

Both routes take `payload: dict`, which FastAPI renders as a **required, free-form
object body**. So the served document has declared a body on both routes all along and
the frozen one has not.

**Both routes therefore deliver the `422` they declare, today.** Live, against the app:

| Request | Result |
|---|---|
| `POST /sitl/deploy` `{"whatever": true}` | `200` `{"status": "deployed", "target": "local-sim"}` |
| `POST /sitl/deploy` `[1, 2]` | `422`, `ERR_REQUEST_VALIDATION` |
| `POST /sitl/run` `{"anything": 1}` | `202`, a `Job`, `state=queued` |

**`POST /sitl/run` writes a job no worker can ever lease.** The row it creates is
`('job-0661788c', 'sitl_run', 'queued', task_name=None)`, measured from the jobs table
after driving the live route. `routes/sitl.py:19` calls `job_store.create_job_async`
directly rather than going through `JobExecutor.submit`, and `executor.py:567` leases
only `WHERE state = ? AND task_name IS NOT NULL`. The `TaskRegistry` docstring names
this exact failure as the thing the registry exists to prevent — *"an unregistered task
cannot become a row that no worker will ever run (the exact shape of `0007`'s 'nothing
ever moves them out of `queued`')"* — and `routes/generate.py:4` records that
`/generate` had the same defect and was fixed by routing through `submit`. `/sitl/run`
was never fixed. **`DEF-63`**, decision 4.

**Declare-and-serve is now mechanical rather than prose.** `0087` decision 3 recorded
the operator's rule — *"declare it and serve it minimally; nothing declared is unserved
at any point"* — and until eight days ago nothing enforced it.
`test_the_served_path_set_is_exactly_the_frozen_path_set` (`0127` decision 3,
`test_envelope_freeze.py:1178`) now asserts `served == frozen` in **both** directions.
This is the fact that makes decision 1 forced rather than preferred.

**No model exists for either SITL schema.** The token `Sitl` appears in **zero** `.py`
files under `backend/app/` — zero matches, **exit 1**, which is the passing absence
result and is stated so it cannot be misread later. `SitlTestCase` and `SitlResult` are
`$ref`-registered in the contract, named by `DORMANT_SCHEMA_FILES` and
`ALL_SCHEMA_FILES`, and referenced by no path and no code: producerless **and**
consumerless.

**What a new refusal costs, re-derived.** The `ERROR_HELP` census stands at **61**
backend codes (`test_ui_generate.py:249`) with both directions pinned, so every code
coined here owes a sentence in `backend/app/ui/app.js` before the number moves. The
`with_400` set is pinned to exactly four routes, and `with_body <= with_422` is
asserted beside it.

**Push state.** `0129` ended the local-only pause on 2026-08-30;
`docs/verification/GITHUB_PAUSED.md` is gone, `close-block.ps1` reads `PUSH`, and
`RC-1`…`RC-4` all bind again. The ledger holds **zero** live `### OPEN` entries. This
session commits **locally** and pushes nothing: `close-block.ps1` owns the push and no
block closes here, so these commits travel with `P16-A`'s close.

**A second session committed into this repository while this one was working, and that
is recorded rather than smoothed over.** At this session's first derivation `HEAD` and
`origin/main` were both `8de4439`, `ahead 0`. Partway through, `e215fc4` appeared —
*"0129: record the CI verdict - LOCAL ONLY, do not push, per RC-4"* — leaving the tree
`ahead 1` of `origin/main`, which is `RC-4`'s **designed** terminal state and not a
fault. It touched three files: `PROGRESS.md`, `0129` itself, and
`docs/verification/PENDING_CI_RECORDS.md`.

**The overlap was on `PROGRESS.md` and it was checked rather than assumed.** This
session rewrites two Phase 16 rows in that same file. `git diff --numstat` against
`e215fc4` reports **`2 2`** for `PROGRESS.md` and `1 0` for the outline — this session's
two rows and its one register entry, and nothing else — so the twenty lines `e215fc4`
added are intact and were not clobbered by a read-modify-write straddling the commit.
No `.git/index.lock` existed at the check, so no git operation was in flight.

**Every fact in `docs/plans/v2/P16-A.md` was derived at `8de4439` and re-run at
`e215fc4`**, and all nine returned byte-identical output with identical exit codes,
`F7`'s absence result (exit 1, no output) included. `e215fc4` touches no file any fact
reads. The `facts[].at` fields therefore name `8de4439`, which is where they were
measured, and the re-confirmation is recorded here rather than by quietly renumbering
them.

---

## Decision 1 — the allowlist configuration surface is **`P16-B`'s, end to end**

`0128` decision 3 lists four additions at `P16-A`, the fourth being *"the allowlist
configuration surface, on the `/settings` machinery `P13-B` built."* **That fourth item
moves to `P16-B`.** The other three stay.

**Why it could not stay, and this is a contradiction inside `0128` rather than a
preference.** `0128` decision 2 gives **the allowlist store** to `P16-B`, by name, in a
list of what that block builds "in one change". `0128` decision 3 gives **the
allowlist's contract surface** to `P16-A`. Between them sits the declare-and-serve rule,
which since `0127` decision 3 is a test rather than an instruction: a path in
`contracts/openapi.json` that the application does not serve fails
`test_the_served_path_set_is_exactly_the_frozen_path_set`. So `P16-A` cannot declare an
allowlist address without answering it, and cannot answer it without building the store
`0128` decision 2 assigned to `P16-B`. One of the two had to give.

**Why the surface moved to the store rather than the store to the surface.** The
allowlist **is** the Production Safety Interlock's state. Blueprint §16 puts the
Interlock on the list of things *"never changed in flight"*, and `run-block` §5 and
`0020` decision 6 make it halt-grade. Splitting one safety-critical surface across two
blocks, two records and two reviews is the shape that produces a guard that only looks
wired — the `DEF-24` family `0128` decision 2 itself invokes when it insists the
enforcement call site ship with the check. Keeping the wire shape, the stored shape, the
default-deny check and the enforcement call site inside one reviewable unit is what
`0128` decision 2 was written to achieve, and this narrowing serves it rather than
weakening it.

**The counter-argument was real and is recorded rather than dismissed.** `0109`
decision 2 split `P14-F2` off from `P14-F` precisely *"so that a safety-critical
process-spawning block does not also have to open the frozen HTTP envelope"*, and that
precedent points the other way. It does not survive contact with what `P14-F2` then
did: that block **both** opened the envelope for `/config/verification` **and** built
the store behind it, in one change, under `0111`. The precedent is therefore "the
settings surface and its store travel together", which is what this decision does.

**What it costs, stated rather than hidden: the envelope opens twice this release.**
Once at `P16-A` for the three SITL items, once at `P16-B` for the allowlist address.
`0081` decision 4 permits exactly this — the surface *"grows toward the full surface
… only when a block needs each piece"* — and each opening takes a record, which `P16-B`
already owes for being safety-critical. Two openings with two records is the designed
behaviour, not an overrun.

**The address is not decided here.** `/config/sitl` is the shape `0090` and `0111`
established and is the obvious candidate, but naming it would freeze a safety-critical
address in a record written by a session that is not building it. `P16-B`'s own record
answers it, exactly as `0111` answered `/config/verification` at `P14-F2`'s gate. What
this record does fix is that the answer **is not `/settings`** — see decision 6.

## Decision 2 — a `/sitl/run` is a **batch**, and its result is a new `SitlRunResult`

**Answered at the gate: a batch — one run, one or more cases.**

`POST /sitl/run` takes a body carrying **`SitlTestCase[]`**, and
`GET /sitl/{job_id}/result` answers a **`SitlRunResult`** holding the per-case
`SitlResult[]` the run produced.

**The reason that decided it is that a batch subsumes the alternative and never has to
be reopened.** A batch of one *is* a single case, so the single-case product is
reachable from this shape with no contract change. The reverse is not true: freezing a
bare `SitlResult` at the result address would oblige the first block that wants a suite
to open the frozen envelope a second time for a shape, which is the cost `0081`
decision 4 tells each block to weigh. It is the same criterion that governs decision 5.

**Two supporting facts, measured rather than assumed.** One connection to a simulator
is shared across a batch, which matters once `P16-D` is real. And the product already
has this idiom: `/verify` produces one `VerificationReport` over a whole approved
requirement set rather than one report per requirement.

**`SitlRunResult` is hand-written, not generated, and that is `0101` decision 3's rule
applied unchanged.** It must `$ref` `SitlResult.schema.json` **as a file** so that the
parked schema becomes consumed; `model_json_schema()` inlines the definition under
`$defs` instead and cannot produce that reference. So it does **not** join
`test_request_schemas_still_match_the_models_they_were_generated_from`'s tuple; it gets
a populated round-trip pin, the pattern that file already uses for `RequirementSet` and
`VerificationReport`. The same holds for the `/sitl/run` request body, which `$ref`s
`SitlTestCase.schema.json` for the same reason. **`SitlTestCase` and `SitlResult` are
referenced, never edited** — they are frozen as parked, and `P16-A`'s brief puts both
files in `forbidden` so that a convenient widening fails mechanically.

**Neither leaves `DORMANT_SCHEMA_FILES`.** `0087` decision 3 and `0101` decision 3 each
kept a schema on that list after giving it a reference, with a comment saying why: the
property the list pins is *"parked on disk and named by the validity check"*, which
stays true. Third instance, same treatment.

## Decision 3 — both write routes **refuse** until a simulation target is registered

**Answered at the gate for `/sitl/deploy`: refuse, saying no simulation target is
registered. This record extends the same answer to `/sitl/run`**, and says so plainly
because the gate was asked about one route and this binds two.

`POST /sitl/deploy` and `POST /sitl/run` each validate their typed body and then refuse
with **`400`** and **`ERR_SITL_NO_TARGET_REGISTERED`**.

**The refusal is not a placeholder, and that is the whole reason it is the right
answer.** Once `P16-B` ships the allowlist, an empty allowlist produces exactly this
refusal — default-deny's own output. So `P16-B` replaces a hardcoded refusal with a real
lookup that returns the same thing for the same input, and **no commit in this
repository's history ever contains a controller-write path that answers anything but a
refusal without a guard in front of it.** That is `0128` decision 2's stated goal,
reached one block earlier than it asked for.

**Why `/sitl/run` is included though the gate was asked about `/sitl/deploy`.**
Leaving `run` alone would leave the release incoherent — one write route refusing
honestly beside another manufacturing permanently-queued jobs (decision 4). It is also
not separable in practice: typing `run`'s body means rewriting its handler, and the
handler cannot honestly keep calling `create_job_async` for work no worker will do. The
extension is recorded here rather than taken silently, so the operator can reverse it
against this sentence.

**What it costs.** Three new error codes — `ERR_SITL_NO_TARGET_REGISTERED`,
`ERR_SITL_JOB_NOT_FOUND` and `ERR_SITL_RESULT_NOT_READY` — each owing a sentence in
`backend/app/ui/app.js` and moving the census **61 → 64**, and the `with_400` pin
growing from four routes to six. Both are pins that may not be weakened and are
**amended by this record**, which is what makes the amendment legitimate rather than a
session widening a pin to land its work. `test_declared_status_codes_are_exactly_the_0027_set`
does **not** fire, because `400` has been in its pinned set since `0027` — and that was
checked rather than assumed, the distinction `P3-B` drew between *"did not fire"* and
*"was not looked at"*.

**This is deliberately not the interlock.** The refusal is unconditional and knows
nothing about targets; it is what a route with no transport should say. `0128`
decision 2's enforcement call site, the allowlist lookup and the transport discriminator
all remain `P16-B`'s, untouched here.

## Decision 4 — **`DEF-63`**: `/sitl/run` manufactures permanently-queued jobs

Registered in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and **owned by `P16-A`**, which
closes it as a consequence of decision 3 rather than as extra work.

`routes/sitl.py:19` calls `job_store.create_job_async(job_type="sitl_run")`. That
writes a row with `task_name` NULL; `executor.py:567` leases only rows where
`task_name IS NOT NULL`. The job is created `queued` and is never leased, cancelled or
failed — it simply stays. Measured live, not inferred: `POST /sitl/run` returned `202`
and the jobs table then held `('job-0661788c', 'sitl_run', 'queued', None)`.

**It is the exact failure the machine has a guard against, reached by going around the
guard.** `TaskRegistry`'s docstring says `submit` refuses an unknown name *"so an
unregistered task cannot become a row that no worker will ever run"*, and
`routes/generate.py:4` records that `/generate` once had this defect and was fixed by
routing through `submit`. `/sitl/run` is the same defect, never fixed, surviving every
phase since — including a twelve-block full-era review, which is worth stating rather
than glossing: `P15-B` reviewed routes and the frozen contract and did not find it,
because nothing in the review's scope drove the route.

**Why the fix is a refusal rather than a registered task.** Registering a `sitl_run`
task means writing its handler, and the handler is `P16-G`. A refusal removes the orphan
row without inventing the executor a block ahead of its row.

## Decision 5 — `/sitl/deploy`'s `200` declares **`Job`**

`0128` decision 3 gives `P16-A` *"declared response content for `/sitl/deploy`'s
`200`"*. The content is `{"$ref": "#/components/schemas/Job"}`.

**Three things decided it.** Staged deploy through the TwinCAT Automation Interface is
minutes of work, so `P16-F` needs an asynchronous shape; declaring a synchronous receipt
would oblige that block to open the envelope again, the criterion decision 2 also turns
on. `Job` already exists as a component, so `components.schemas` gains nothing for it
and no shape is invented for a producer that does not exist. And the deploy job's state
is readable through `GET /jobs/{job_id}`, which already serves any job, so no second
result address is owed — `GET /sitl/{job_id}/result` refuses a job whose type is not
`sitl_run`, on the `job.type !=` pattern `routes/verify.py` and `routes/generate.py`
already share.

**The status code stays `200` and the mismatch with the other job-returning routes is
recorded rather than fixed.** `/ingest`, `/generate`, `/verify` and `/sitl/run` all
return a `Job` at `202`. `/sitl/deploy` has declared `200` since `0026`, and removing a
declared status code is a contract **removal**, which `0128` decision 3's additive-only
bound forbids. So the inconsistency is inherited, not chosen, and is written down here
so a later reader does not read it as carelessness.

**The `200` is declared and unreachable until `P16-F`, exactly as `0087` decision 3
declared `/verify/{job_id}/result`'s `200` unreachable until `P13-F`.** The *path* has a
producer — `P16-A`'s own code answers every request that reaches it, in the declared
`ErrorEnvelope` — while the `200` has none. That boundary is the one `0087` decision 3
drew and it is honoured here word for word. The response's description, which currently
reads *"Deployment complete"*, is **trued** to describe a job, on `0127`'s precedent for
correcting a false description in place.

**What `P16-F` does with that job, and how activation is guided, is not decided here.**

## Decision 6 — two of `0128`'s factual claims are corrected

Neither changes a determination in `0128`. Both are recorded because the executing
session would have acted on them.

**`0128` decision 3's *"the allowlist configuration surface, on the `/settings`
machinery `P13-B` built"* names a surface that does not exist and a block that built
something else.** `P13-B` built **`/config/llm`** (`0090` decision 1). `/settings` is a
**seventeen-line stub** whose getter returns `{}` and whose setter echoes its argument;
`0075` decision 2 **retired** it and `0089` deferred the deletion, and `0111` says of it
in terms: *"`/settings` is not the home and never was."* The charitable reading — "the
in-product settings machinery, which `P13-B` built" — is almost certainly what was
meant, and under decision 1 the question moves to `P16-B` regardless. It is corrected
here so that no session reads `0128` literally and revives a retired stub for a
safety-critical list.

**`0128`'s Context reads the `422` inconsistency backwards.** It says both routes
declare `422 "Request body failed validation"` *"while declaring **no** `requestBody` at
all"*, which is true of the **document** and false of the **machine**: `payload: dict`
is a required body, and `POST /sitl/deploy` with a JSON array answers `422`
`ERR_REQUEST_VALIDATION` today. So the frozen document is the half that is wrong, and
`P16-A` is **truing** it, not making an unreachable code reachable. The practical
consequence, which is why this matters: `test_declared_error_codes_are_each_deliverable`'s
`with_body <= with_422` subset will hold across the change, and it will hold for an
honest reason — the same note `0087` decision 1 wrote about `/verify`.

---

## Consequences

- `PROGRESS.md`'s `P16-A` row loses *"the allowlist surface"* and gains the pointer to
  `docs/plans/v2/P16-A.md`. `P16-B`'s row gains the allowlist configuration surface and
  the address question `0128` left open. Both edits are made by this record.
- **The envelope opens twice in 4.0.0**, at `P16-A` and at `P16-B`, each under its own
  record. `0128` decision 3's *"opens by addition only"* is untouched and binds both.
- `SitlTestCase` and `SitlResult` stop being unreferenced at `P16-A` and stop being
  producerless at `P16-E`/`P16-G`. `0077` decision 2's producerless catalogue loses two
  entries by their being **built**, in two steps rather than one.
- The `ERROR_HELP` census moves **61 → 64** and `with_400` moves from four routes to
  six. Both are amendments to pins that may not be weakened, authorised by decision 3.
- **`DEF-63` is open and owned** the moment this record lands, and closes at `P16-A`.
- `API_VERSION` does not move, and moving it is a **halt** rather than a decision
  (`0128` decision 3, `0077` decision 6). It is re-derived against the contract at
  `P16-L`, not cited.
- This session commits **locally**. `close-block.ps1` owns the push under `0129`'s
  restored `PUSH` mode, and these commits travel with `P16-A`'s close.

## Not decided here

- **The allowlist's address, its entry shape, its store and its transport
  discriminator.** All four are `P16-B`'s, answered by `P16-B`'s own record with `0128`
  decision 1's "a second transport joins by adding a case" as an exit criterion.
- **Which ADS library.** `0128` leaves it to `P16-D` with the installer cost measured
  first; nothing here touches it.
- **What a deploy job does, and how activation is guided.** `P16-F`.
- **How approved `SitlTestCase`s are held between approval and a run.** The request body
  carries them inline, so `P16-E` and `P16-G` are free to add a store or not; a
  `case_ids` alternative would be an addition to the body, not a change to it.
- **`API_VERSION`'s value at 4.0.0.** `P16-L`, by derivation.
- **Whether `/settings` is finally deleted.** `0075` decision 2's retirement stays
  deferred by `0089`, untouched; decision 6 corrects a description of it and revives
  nothing.
