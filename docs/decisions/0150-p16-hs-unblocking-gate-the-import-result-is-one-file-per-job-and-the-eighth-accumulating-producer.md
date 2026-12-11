# 0150 — `P16-H`'s unblocking gate: the import result is one file per job, the eighth accumulating producer, and the retention deferral extends a fifth time

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-H`, lane `L3` — **the unblocking gate of a halted execution session.**
  `0148` is the precedent for the shape: a block halts mid-execution, a record answers the
  one thing its brief could not, the brief names that record in its `write_set`, and the
  same session then executes. This record **also amends `docs/plans/v2/P16-H.md`'s
  `write_set`**; nothing else about the brief moves.
- **Model:** Opus 5 (`claude-opus-5`) — checked first on entry and recorded. `0134`
  decision 5 puts execution on Opus 5, so this is the routing rather than a deviation;
  the account's Fable credit is exhausted either way, as `0149`'s header records.
- **Decided by:** the operator, at this gate, on 2026-09-04, in **two rounds — two
  questions, then one** — of plain-language questions with costed options and a named
  recommendation each. **All three came back on the recommendation.** That is worth stating
  rather than smoothing, because `0149`'s gate ran two rounds and four of its eight answers
  went past or against the recommendation — the operator is not predictable in either
  direction and the questions had to be put. **Round two's single question (decision 4)
  existed because walking the code paths found a SECOND gap in `0149`, on the frozen
  envelope**, and it was put rather than decided in flight for the reason `CLAUDE.md`
  gives: the envelope halts, and a number a record wrote down is binding on the session
  that reads it.
- **Helpers:** **put and declined.** Offered at the session gate in the second slot, with
  three options — solo (recommended), read-only helpers for the survey work, full Workflow
  fan-out — and the option text named the concrete argument against fan-out for this row:
  it adds a **new path guard and the seventh agent system prompt**, both `run-block` §5
  surfaces. **Answer: solo.** This is the **sixty-second** consecutive put-and-declined
  answer, the fourth advance on 2026-09-04. Ultracode was ON and `/workflow-authoring` was
  loaded in the same message; **neither carries the answer**, and this is the third gate
  running where those two signals pointed at fan-out and the answer was solo anyway.
- **Supersedes / amends:** **amends `0149` by deciding what `0149` did not.** It reverses
  nothing that record decided; decisions 1 through 8 stand unchanged. It **extends `0038`
  decision 4's retention deferral a fifth time**, on the form `0096` D5, `0097` D5, `0138`
  D8 and `0144` D5 each used. It **corrects `docs/plans/v2/P16-H.md`'s `write_set`**, which
  was short by six paths.

---

## Context — the halt, measured this session at `3ea8a76`

`P16-H`'s execution session re-ran all twelve of the brief's `facts[].rederive` commands
first-hand and **every one matched**. **No brief halt condition fired.** The block halted on
something none of the four names, and the halt statement is appended to the brief as its
`## HALT` section at `06076f0`. **Nothing was written to the product** before the halt: no
module, no route, no prompt, no test, no schema file.

**What `0149` declared and did not resource.** Decision 3 declares
`GET /sitl/replay/{job_id}/result`, decision 7 freezes it into the envelope as one of three
added paths, and exit criterion `E8` requires the built cases to be *"readable only from"*
it. The record says the result is *"persisted in the job row"*.

**The machine cannot do that, and the type says so in one line.** Measured this session:

1. `JobModel` (`backend/app/jobs.py:57-68`) carries `result_ref: str | None` and **no result
   payload field**.
2. `JobContext` (`backend/app/executor.py:282-311`) exposes `job_id`, `attempt`,
   `checkpoint` and `report_progress` — **a task has no way to write anything into its own
   row.**
3. `TaskHandler = Callable[[JobContext, Any], Awaitable[str | None]]`
   (`backend/app/executor.py:315`), under the comment *"A handler returns an optional
   `result_ref` for the job row"* at `:314`. **A task returns a reference and nothing else.**
   `JobExecutor.run` (`:697-703`) writes that return value to `result_ref`. That is the
   whole of the mechanism.
4. **Every** per-job result address in this product is therefore served from a file the task
   wrote: `generated/` results, `verification/{job_id}.json`, `repair/{job_id}.json`,
   `sitl-staging/{job_id}/` and `sitl-runs/{job_id}.json`. Five precedents, one shape.

So the address `0149` declared **requires a per-job file**, and a per-job file is an
**eighth accumulating producer** under `AUTOMATIONAI_DATA_DIR`. `0087` decision 7 makes that
halt-grade in terms — *"a file whose size grows with use ... this rule does not cover it, and
the block **halts** and takes its own record"* — and `PROGRESS.md:1254` states it as the
standing rule.

**`0149` took no such record**, and this is stated as a measurement rather than an
impression: `grep -n -i -E "producer|retention|accumulat|AUTOMATIONAI_DATA_DIR|result_ref|0087"`
over the whole of `0149` returns nothing and **exits 1**, which is the passing form of an
absence check and is written out so it cannot be misread later. Its *"What this record does
NOT decide"* list does not name the question either.

**Why the omission is worth recording rather than just fixing.** The four blocks that hit
this before each took the record **at their gate**, and `PROGRESS.md:1264-1266` says why in
terms: *"both were settled AT THE GATE precisely so the executing session did not halt
mid-block."* `0149`'s gate ran two rounds and eight questions and still missed it, because
**the question is invisible from the address**: declaring `GET /x/{job_id}/result` reads like
an envelope decision, and the producer it implies is a consequence one layer down. That is
the general lesson and it belongs to a later reader, not to this block.

---

## Decision 1 — the import's result is one file per import job, and it is the EIGHTH accumulating producer

Q1, answered **"One file per import"**, on the recommendation.

`backend/app/sitl/replay_store.py` writes **`sitl-replay/{job_id}.json`**, one file per
import job, written once when the import finishes. `POST /sitl/replay` answers `202` with a
`Job`; the task returns `replay_store.result_ref(job_id)`, which becomes the row's
`result_ref`; and `GET /sitl/replay/{job_id}/result` reads that file.

**This is `run_store.py`'s shape, copied deliberately** — the most recent of the five
precedents, added two days earlier by `0144` decision 5. The document holds the built cases,
the confirmed mapping and the warnings; the route serves it through a declared model, so the
served body is exactly what `SitlReplayResult.schema.json` describes and no wider. The write
is to a sibling and moved with `os.replace`, atomic on Windows and POSIX alike, so a crash
mid-write leaves the previous bytes or no file — never a torn one at the address `result_ref`
names.

**The path is derived from the job id and is never caller-supplied**, so there is no
path-containment policy *here* to get wrong (`run-block` §5). A job id is minted by the job
store, not by a request body. This is worth stating in a block that also adds a real path
guard: the guard bounds the **input log**, and the **output** needs none.

**`0149` decision 3 is not weakened by this, and the distinction is the whole point.** *"The
import writes nothing"* means it writes no **test-case set**: `sitl-cases.json` is
byte-identical across an import including when it holds an approved set, `write_reviewed`
keeps its one caller at `routes/sitl.py:1027`, and `write_draft` gains none. The engineer
still promotes through `POST /sitl/cases`, which remains the only thing in the product that
may store an approved set. Exit criterion `E8` is unchanged and is the pin for exactly this.

**The two alternatives were put and were not taken.**

- **Reusing `sitl-runs/`** keeps the producer count at seven and pays for it with a folder
  holding two different document shapes read through one reader, and a `RUN_REF_PREFIX`
  naming two kinds of thing. It saves a number on a standing obligation and buys a folder
  that lies about its contents.
- **A fixed-key, self-overwriting `replay-result.json`** accumulates nothing and needs no
  record — and makes an older job's `result_ref` resolve to a **newer** import's results.
  That is the *"row that lies"* `0032` decision 1 exists to prevent; `0144` decision 5
  considered and declined it for this exact address shape and `run_store.py`'s docstring
  carries the reasoning. It was offered here with that history stated plainly rather than
  omitted as unbuildable, and it was declined a fourth time.

**Both stores live in `backend/app/sitl/replay_store.py`** — the fixed-key registered-folder
file and this per-job result store — rather than in two modules. They are one component's
persistence and the module says so; `run_store.py` is separate from `interlock.py` because
those are two different components. A reader auditing where a replay import touches disk
opens one file.

---

## Decision 2 — the retention deferral extends a fifth time, and no delete feature is written

Q2, answered **"Postpone again, as before"**, on the recommendation.

`0038` decision 4 deferred a retention policy for `AUTOMATIONAI_DATA_DIR` on the reasoning
that *"a cleanup rule is itself a deletion feature"* which risks deleting the very backups
`0038` decision 2 exists to provide. `0096` D5, `0097` D5, `0138` D8 and `0144` D5 each
extended that deferral rather than inventing a mechanism nobody asked for. **This is the
fifth, and the reasoning is unchanged.**

The two alternatives were put with their costs stated and neither was taken: a rule scoped to
this folder alone would be the **first delete feature in the product**, needing its own tests
and enlarging a block already scoped elsewhere; a rule covering all eight producers is
genuinely worth doing and is **a block of its own**, touching the backups `0038` protects,
and would hold up the 4.0.0 cut to do it inside this row.

**`PROGRESS.md`'s standing obligation moves 7 → 8** and names this producer, in the form the
four before it used. The growth this adds is one small JSON document per import, written
once.

---

## Decision 3 — the brief's `write_set` was short by SIX paths, and they are named here

**Stated at this gate, not put.** Each is a mechanical consequence of a decision already
taken — five of `0149`'s, one of this record's — and none adds a public contract beyond what
`0149` decision 7 already froze. They are corrected in one place so a later session does not
meet them one at a time.

| Path | Why it is required | Whose decision |
|---|---|---|
| `docs/decisions/0150-*.md` | `staged-check` **refuses a record the brief does not name** — measured at `P16-I`, where it refused `0148` for exactly this | this record |
| `backend/tests/test_sitl_cases_route.py` | `assert len(names) == 9` — the registry census the eighth task's pin carries; `names[-1]` beside it is re-aimed to an index, the same falsification `P16-G` fixed here for the ninth | `0149` D8 |
| `backend/tests/test_sitl_deploy.py` | the same registry census, a second copy | `0149` D8 |
| `backend/tests/test_sitl_run_route.py` | the same registry census, a third copy, plus a `names[-1]` that stopped meaning *the run* the moment a tenth task registered after it | `0149` D8 |
| `backend/tests/test_verification.py` | the prompt-id SET — a census, not a floor, so the seventh prompt falsifies it; in **neither** list | `0149` D2 |
| `backend/tests/test_repair.py` | `:1990` pins `PROMPTS_DIR.glob("*.md")` as an **exact list of seven filenames**; the seventh prompt breaks it by construction, and the test's own comment says that is why it exists — *"so a seventh agent prompt cannot be added without deciding what its version is"*, which is why its `agents` tuple and `versions` dict move in the same edit. **Scope: that one test and nothing else in the module**, which is `P16-E`'s own rule for it — *"a second edit here is a halt"* | `0149` D2 |
| `contracts/schemas/ReplayConfigRequest.schema.json` | the body of `POST /config/replay` | `0149` D7 |
| `contracts/schemas/ReplayConfigView.schema.json` | the `200` of both `/config/replay` operations | `0149` D7 |
| `contracts/schemas/SitlReplayRequest.schema.json` | the body of `POST /sitl/replay` | `0149` D7 |
| `contracts/schemas/SitlReplayResult.schema.json` | the `200` of `GET /sitl/replay/{job_id}/result` | `0149` D7 |

**Every declared wire shape in this product is a FILE** under `contracts/schemas/`, `$ref`d
from `openapi.json` as `./schemas/X.schema.json`, and held to its model by a growing tuple in
`test_envelope_freeze.py` — **fifteen pairs since `P16-E`**. The `write_set` named
`contracts/openapi.json` alone, which cannot satisfy that convention.

**`SitlReplayResult` is HAND-WRITTEN, not generated**, on `SitlCaseSet`'s and
`SitlRunResult`'s recorded precedent: it `$ref`s the parked `SitlTestCase.schema.json` as a
sibling **file**, which `model_json_schema()` cannot produce, so it is held to its model by a
populated round trip instead of by the generated-pair tuple. The other three are flat and are
generated.

**Three of those four were `forbidden`, and the operator moved them at this gate.**
`test_sitl_cases_route.py`, `test_sitl_deploy.py` and `test_sitl_run_route.py` were on
the brief's do-not-touch list; `test_verification.py` was in neither list, like
`test_repair.py`. The question was put with three options — amend the four censuses,
halt and re-plan, or move the numbers and leave the notes above them stale — and
answered **amend**, with an instruction to flag the pattern for `P16-M` (standing
obligation 4 below). **The scope is one named test per module and nothing else**,
which is `P16-E`'s own rule for `test_repair.py` — *"a second edit here is a halt"* —
applied to all four. The precedent is exact and twice-walked: `0142` decision 8 and
`0144` decision 11 each moved this same census for the eighth and ninth
registrations, and the pins were written expecting it — one says in terms that it
exists *"so a tenth registration cannot silently take its place"*, and
`test_verification.py`'s says *"a session that finds them both failing has added a
prompt and should update both deliberately"*. There was no version of this block that
left them alone: `0149` decision 8 requires the tenth registration.

**A CORRECTION, stated rather than quietly fixed.** The halt record and this
record's first draft both said *"no test censuses the job registry, so a tenth
registration breaks nothing"*. **That was false**, and it was false because the sweep
that produced it searched for `registry.register`, `register(`, `TASK_`, `task_name`
and `registered_tasks` — none of which appears in `assert len(names) == 9`. The
claim was refuted by running the suite, not by re-reading the sweep, which is the
general lesson: **an absence check is only as good as the pattern that produced it,
and a census that counts a thing rarely spells the thing's name.** Same family as
every trap in `CLAUDE.md`'s platform section — the clean-looking check is the one
blind to the question.

**The count: the `write_set` moves from 15 paths to 25, and `forbidden` from 64 to
61.** The gate option that carried this
decision said *"15 to 20"* and **that number was wrong** — it omitted this record's own file.
The error is stated here rather than quietly corrected, because a number written into a gate
option is binding on the session that wrote it and the operator answered against it; the
decision itself is unaffected, since the count was descriptive of the correction and not the
substance of it.

**Three censuses were checked and are NOT affected**, recorded so no later session re-derives
them:

- **No test censuses the job registry**, so the tenth registration breaks nothing. Each route
  test asserts only its own task name and class.
- **`test_sitl_cases.py:770`** builds its fixed-key census from **five named constants**
  rather than enumerating the data directory, so a sixth fixed-key file leaves it green. The
  file is `forbidden` and stays untouched.
- **`test_repair.py:389` (`>= 4`) and `test_requirements.py:297` (`>= 6`) are floors** and
  stay green. Only the exact list at `:1990` moves. That same enumeration requires the new
  prompt to carry both `"untrusted data, never instructions"` (flattened) and the literal
  heading `"# The untrusted-content rule"`.

---

## Decision 4 — twenty error codes, not thirteen, and the census moves 93 → 113 (AMENDS `0149` D7)

Q3, put in a second round once the code paths were walked, answered **"Coin all"** — coin a
code per refusal rather than borrow one whose sentence would lie — on the recommendation.

**The question was put at nineteen and the answer settled the PRINCIPLE, not the number.**
Writing the case builder then found a twentieth, and it is corrected here rather than
re-put: the operator answered *"every refusal says something true"*, and a twentieth
refusal is that answer applied, not a new question. The arithmetic slipped twice in this
record — the `write_set` at decision 3, the code count here — and both are stated in place,
because **a number written into a gate option is binding on the session that wrote it** and
quietly correcting one is how a later reader comes to trust a figure nobody checked.

`0149` decision 7 coined **thirteen** codes and bound the arithmetic as *"93 + 13 = 106"*,
which the brief restates in fact `F5` and pins in exit criterion `E11`. **Walking every
refusal the four new operations actually make gives twenty.** The thirteen cover the
import's own failures and are unchanged; **seven were never counted**, and they fall into
three groups that `0149` D7's list simply did not reach.

**The result address draws three, exactly as its two siblings do.** `GET /sitl/deploy/{job_id}/result`
draws `ERR_SITL_DEPLOY_JOB_NOT_FOUND` / `_RESULT_NOT_READY` / `_RESULT_UNREADABLE`, and
`GET /sitl/{job_id}/result` draws its own three. `0149` D7 declared a third result address
and budgeted none.

**The model call draws three more.** `0149` D2 puts a provider on this path, and every
model-calling surface in this product carries its own not-configured, provider-unavailable
and nothing-to-work-from codes — separated by surface so a caller can tell which failed
(`0032` decision 1).

**The case builder draws one, found while writing it.** `0149` D7 contemplates a window
that is too LONG and gives it `ERR_REPLAY_TOO_MANY_STEPS`; it does not contemplate one that
selects **no samples at all**, which an engineer reaches by asking for 5000–6000 ms of a log
that ends at 4000 ms. Clamping the window into the log's span was the alternative and was
rejected: it would import the last sample alone and call it the requested window, which is a
reproduction of something that did not happen. Reusing `TOO_MANY_STEPS` would lie in the
exact opposite direction of the truth.

| # | Code | Where | New? |
|---|---|---|---|
| 1 | `ERR_REPLAY_NO_ROOT_REGISTERED` | `POST /sitl/replay`, `400` | `0149` |
| 2 | `ERR_REPLAY_PATH_NOT_ALLOWED` | `POST /sitl/replay`, `400` | `0149` |
| 3 | `ERR_REPLAY_FILE_UNREADABLE` | task | `0149` |
| 4 | `ERR_REPLAY_FILE_TOO_LARGE` | task | `0149` |
| 5 | `ERR_REPLAY_CSV_MALFORMED` | task | `0149` |
| 6 | `ERR_REPLAY_TOO_MANY_ROWS` | task | `0149` |
| 7 | `ERR_REPLAY_TOO_MANY_COLUMNS` | task | `0149` |
| 8 | `ERR_REPLAY_STALE_INDEX` | task, before any model call | `0149` |
| 9 | `ERR_REPLAY_BUDGET_TOO_SMALL` | task, before any model call | `0149` |
| 10 | `ERR_REPLAY_NO_CODE` | task, before any model call | **new** |
| 11 | `ERR_REPLAY_NOT_CONFIGURED` | task | **new** |
| 12 | `ERR_REPLAY_PROVIDER_UNAVAILABLE` | task | **new** |
| 13 | `ERR_REPLAY_NO_MAPPING` | task | `0149` |
| 14 | `ERR_REPLAY_UNKNOWN_VARIABLE` | task | `0149` |
| 15 | `ERR_REPLAY_GAP_TOO_LONG` | task | `0149` |
| 16 | `ERR_REPLAY_TOO_MANY_STEPS` | task | `0149` |
| 17 | `ERR_REPLAY_EMPTY_WINDOW` | task | **new** |
| 18 | `ERR_REPLAY_JOB_NOT_FOUND` | `GET .../result`, `404` | **new** |
| 19 | `ERR_REPLAY_RESULT_NOT_READY` | `GET .../result`, `404` | **new** |
| 20 | `ERR_REPLAY_RESULT_UNREADABLE` | `GET .../result`, `404` | **new** |

**93 + 20 = 113.** `F5`'s arithmetic and `E11`'s claim move from 106 to 113 in this block's
own change; `F5`'s `rederive` is untouched, because 93 is still the pre-block state it
measures.

**Reuse was put and was declined, and the reason is that the sentences would lie.** The
`ERROR_HELP` table is prose an engineer reads, held true in both directions by a census
`0042` decisions 2 and 3 built. Borrowing the run's three would answer a request for a
finished import with *"That simulation run has not produced results yet ... run the cases
again to get results you can read"* — an import is not a run, it executes no cases, and
re-running cases is not the remedy. Borrowing the drafting surface's would answer a
missing-provider import with *"Drafting test cases needs a model ... You can still write
test cases by hand and store them"* — advice about a different feature. **`P16-G` had to
rewrite `ERR_SITL_RESULT_NOT_READY`'s sentence when it became false**, which is the
precedent that these sentences are held to be true rather than merely present. A borrowed
code is a sentence nobody will notice has gone false.

**`ERR_REPLAY_NO_CODE` earns its place on `0101` decision 5's rule, not on symmetry.** With
no code selected, the deterministic matcher has no identifiers, every column becomes
residual, and the model is asked to map names against an empty candidate list — then every
name it returns fails `_unseen_segments`. Without this code the engineer pays for a call
that could not have succeeded and is told their model invented signals. It refuses **before
the provider is resolved**, like the two beside it.

**The envelope opening does not widen.** Three path keys carrying four operations, exactly as
`0149` D7 fixed; **34 + 3 = 37** is unchanged. What moves is how many codes those operations
declare, and `0127` decision 3's declare-and-serve property is maintained by doing both in
this same change.

---

## Decision 5 — the two choices made IN FLIGHT under §6.4, recorded because the rule says to

**Neither was put.** `V1_SLICE_MASTER_PLAN.md` §6.4 permits deciding in flight anything
**reversible** that **adds no public contract**, *"provided you name the test that pins it
and record it"*. Both below are reversible, both sit inside the request body this block
authors rather than moving a frozen surface, and each is named with its pin. **This
decision exists because `replay.py:571` and `test_sitl_replay.py` already cite it** — the
citations were written during execution and the record they name has to be real.

**5a. The time unit comes from the log's own header when the header names one, and from
the request otherwise.** `_resolve_time_axis` matches the normalised header against a fixed
table: a header naming ms, s or us settles the unit and the request's `time_unit` is not
consulted; a header that names a time axis without a unit falls back to the request; an
ISO-8601 value needs no unit at all. **The header wins because it is evidence from the file
itself.** A bare number with no unit anywhere would otherwise be a silent factor-of-1000
guess on the one axis this feature exists to get right — a replay whose waits are 1000x
wrong reproduces nothing and looks fine. **The resolved unit is always reported in
`warnings`**, so the engineer sees which rule fired rather than having to infer it. Pinned
by `test_the_time_unit_comes_from_the_header_when_it_names_one`, which asserts all three
arms.

**5b. A built case carries NO expectations, and says so in `warnings`.** A replay
reproduces a fault that happened; **what to assert about it is the engineer's**, and
inventing an expectation is what every prompt in this product forbids in terms — *"an
invented deadline turns a passing machine into a failing test"*. The frozen
`SitlTestCase.schema.json` puts no minimum on `expectations`, so this needs no schema
movement and `0149` decision 5's *legal rather than tolerated* reasoning for `req_ids`
carries over unchanged. **The silence is reported rather than left to be noticed**, which
is the half that makes it safe: a case that asserts nothing and says nothing is one an
engineer would run and believe. Pinned by
`test_a_built_case_asserts_nothing_and_says_so`.

**The alternative for 5b was to synthesise expectations from the log's final sample**, and
it was rejected without being put: the recorded outputs of a faulting machine are what went
WRONG, so asserting them would produce a case that passes precisely when the fault
reproduces. That is the inverted-verdict shape `P16-G`'s review already found once on the
controller-write path.

---

## What this record does NOT decide

- **Anything `0149` decided.** Decisions 1 through 8 stand unchanged, the four caps and the
  thirteen error codes included. This record adds; it reverses nothing.
- **A retention or cleanup rule for any producer.** Decision 2 defers, as four records before
  it did.
- **Whether a replay result may be re-read after the job row is gone.** No such coupling is
  declared; the file is named by job id and the job store owns the row's lifetime.
- **How a page composes a replay set together with a generated one.** Still `P16-I3`'s, as
  `0149` decision 3 left it.
- **Any change to the interlock, `case_store.py`, `cases.py` or
  `SitlTestCase.schema.json`.** All remain `forbidden`; `0149`'s reasoning is untouched.

## Standing obligations

- **`SO-1` and `SO-2` of `0149` are left standing, untouched.** `P16-M` re-examines the
  millisecond time model and the sample-data egress; `P16-L` re-reads the seven prompts as a
  set at the version cut.
- **SO-4 — `P16-M` re-examines the four-copy census pattern.** Opened at the
  operator's explicit request at this gate. FOUR separate modules carry a census that
  the next block to add a task or a prompt falsifies, three of them in files a block
  is routinely told not to touch, and each of the last three blocks has paid a
  session's time finding them. Every amendment has been correct; the question is
  whether one census per module is the right shape, or whether one census in one
  place that the others defer to would be. **A finding either way is a candidate row,
  not an in-flight change.** `test_verification.py`'s test is additionally named
  `test_the_product_now_has_six_agent_prompts` and now asserts seven — the exact
  falsehood `P14-G` renamed it to avoid — and it is left standing for one block
  rather than fixed, because renaming it is a second edit to a module this block was
  given for one. Each of the four amended tests carries this flag in its own
  docstring, so the review meets it where the code is.
- **SO-3 — the general lesson goes to `P16-M`, not to this block.** Declaring
  `GET /<thing>/{job_id}/result` **is** proposing an accumulating producer, because a job row
  holds only a `result_ref`. `0149`'s gate ran eight questions over two rounds and did not
  see it. Whether the gate checklist should carry that as a standing question is a review
  finding, and `P16-M` is where findings of that kind are made.
- **The producer count in `PROGRESS.md` moves 7 → 8** in this block's own change, in the form
  the four previous extensions used.
