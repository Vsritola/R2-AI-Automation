# 0149 — `P16-H`'s gate: the log comes from a registered folder, the model sees five rows and a min/max, the import writes nothing, and the time axis is milliseconds

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-H`, lane `L3` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-H.md`, and fills the row's `spec:` field. **It stages no product
  change, ticks nothing and closes nothing.** Execution runs in a fresh session under
  `0080` decision 3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit is exhausted, so this authoring half ran on Opus under the same
  per-row override the operator took at `P16-D`'s gate (`0136` decision 1) and again at
  `P16-E`'s fourth session, `P16-G`'s gate and `P16-I`'s gate (`0142`, `0144` and `0146`
  headers). **The deviation is named rather than absorbed.**
- **Decided by:** the operator, at this gate, on 2026-09-04, in **two rounds — four
  questions, then four** — of plain-language questions with costed options and a named
  recommendation each. **Four of the eight came back PAST the recommendation or against
  it**, and that is recorded plainly rather than smoothed: round one's first answer took
  the path-on-disk option over the body-text recommendation, its second took the
  sample-data option over the headers-only recommendation, its third asked for a **fuller
  option set** rather than choosing, and its fourth asked that the choice be **logged for
  a later review** rather than naming one. Round two re-put the third and fourth with
  richer options and an explicit reading of the fourth; all four of round two came back on
  the recommendation.
- **Helpers:** **none.** The operator's message opened with *"no helpers"*, so the
  question was **settled by the prompt and never put**. **This is NOT a decline and the
  run does NOT advance** — it stands where the `P16-I` executing gate left it, at **61**.
  This line first read *"the 62nd consecutive solo answer"* and that was **wrong on this
  repository's own counting rule**: the prompt-settles-it form is valid precisely when a
  prompt *forbids* helpers, and the rule is *count only put-and-declined*. The error was
  caught in the same session, after the push, and is corrected here in place rather than
  left to be copied forward — a miscounted streak is exactly the failure `0107`'s header
  and `0097`'s anchor were written to stop, where two records in a row carried a number
  nobody earned. The commit that first pushed this record carries the wrong number in its
  message, which is immutable; the amending commit says so. Ultracode was on for this
  session and does **not** carry the answer either way; the operator's standing instruction
  outranks it.
- **Supersedes / amends:** nothing frozen. It **opens the frozen HTTP envelope by
  addition** for the fourth time this release, which `0081` decision 4 permits in terms
  and which `0130` decision 1 already exercised twice — see decision 7. It **discharges**
  the telemetry-replay hand-off standing in `P16-A`'s brief (`docs/plans/v2/P16-A.md:352`,
  *"No telemetry replay. `P16-H`, and it is untrusted content by `0031` decision 5"*). It
  **engages `0031` decision 5** and `run-block` §5 on two counts — a new path guard and
  the product's seventh agent system prompt — which is why a gate record exists for a row
  `0128`'s table described in one line.

---

## Context — measured this session at `0262a3e`, not carried from `0128` or `BLUEPRINT_V2_5.md`

`P16-H` is the row `PROGRESS.md` describes as *"The Telemetry Replay Handler — Scope and
Historian CSV ingest. Untrusted content by `0031` decision 5"*. `BLUEPRINT_V2_5.md:154`
carries the requirement itself, and `BLUEPRINT_V2_4.md:143` and `:291` carry the long
form: the engineer drops a real fault log — a TwinCAT Scope CSV or a generic timestamped
CSV such as a Wonderware Historian export — into the SITL panel; the importer maps CSV
columns to harness variables, auto-suggested from the graph and user-confirmed; resamples
the series to the PLC cycle time; and emits ordinary schema-valid `SitlTestCase`s.
**No new schema** — that clause is load-bearing and every decision below is checked
against it.

Seven measurements shaped this gate. All were taken this session against `0262a3e`; none
is carried from an earlier record.

1. **The product has no file upload and no CSV reader.** `grep -rn -E -e
   "UploadFile|multipart" backend/app --include=*.py` and `grep -rn -E -e "^import
   csv|^from csv" backend/app --include=*.py` both return nothing and **exit 1**, which is
   the passing form of an absence check and is stated so it cannot be misread later. This
   block is first contact with both.
2. **The product's two existing ways of naming a file both refuse an absolute path.**
   `resolve_project_dir` (`backend/app/graph/project_walk.py:135`) refuses an empty path,
   a backslash *in any position*, a POSIX-absolute or drive-lettered path, anything
   escaping the configured root — `..` and symlinks alike, since both sides are
   `resolve()`d before comparison — and anything that is not a directory. `/source/window`
   does not take a raw path at all: it takes a path the graph store already holds and
   checks containment by querying the index (`backend/app/routes/source.py:150-155`,
   *"Containment already said yes"*). A dropped fault log is in neither shape.
3. **The frozen `SitlTestCase` schema puts no minimum on `req_ids`.**
   `contracts/schemas/SitlTestCase.schema.json` declares it `{"type": "array", "items":
   {"type": "string"}}` with **no `minItems`**; the one-requirement minimum is
   `DraftedCase.req_ids`'s own `min_length=1`, which binds a *model reply* and nothing
   else. And **nothing outside `backend/app/sitl/cases.py` reads it**: a repository-wide
   search excluding that file exits 1. The `unknown_req_ids` and `unverifiable_req_ids`
   hits in `backend/app/repair/` are a different field on a different model.
4. **`sitl-cases.json` is one fixed-key file that `write_draft` replaces whole, including
   an approved set** (`backend/app/sitl/case_store.py:120-148`), and `write_reviewed` — the
   only thing in the product that may store an *approved* set — has **exactly one caller**,
   `POST /sitl/cases` at `backend/app/routes/sitl.py:1027`. `0142` built that property
   deliberately and `0101` decision 4 states it.
5. **Cycle time is not knowable at import.** `RunClock` reads it off the live controller at
   run time (`backend/app/sitl/run.py:733-763`), and `MAX_WAIT_S: Final = 60.0` at `:175`
   is a **per-wait** safety stop: a wait that outlives it fails with *"is the runtime still
   in RUN?"*.
6. **The model endpoint is configurable off-machine.** `LlmConfigFile` carries an
   `endpoint` field (`backend/app/config_store.py:94-105`), so anything shown to the model
   may leave the engineer's machine. This is what made the sample-data question a
   data-egress question rather than a prompt question.
7. **The `ERROR_HELP` census stands at 93** (`backend/tests/test_ui_generate.py:344`), is
   taken over every quoted `ERR_` literal under `backend/app/`, and is enforced in **both
   directions** — a backend code with no sentence fails, and a sentence with no backend
   code fails. There are **six** agent system prompts (`grep -h -E -e "^id: "
   backend/prompts/*.md` returns six ids; `README.md` carries none) and **nine** registered
   job tasks (`grep -c -E -e "^job_executor\.registry\.register\($" backend/app/main.py`
   returns 9).

---

## Decision 1 — the log is named by path, and a registered-folder allowlist is what bounds it (SAFETY-CRITICAL)

Round one Q1, answered **"Send a path to a file on disk"** — *against* the recommendation,
which was to post the file's text in the request body and add no path guard at all. Round
two Q1 then answered **"A registered log folder, default-deny"**, on the recommendation.

The request carries an **absolute path**. Nothing may be read until the engineer has
registered at least one folder, and a path is accepted only if it resolves inside one of
them. The refusal shape is the interlock's, and so is the reasoning `0132` decision 2
recorded for it, in those words: **the registration act *is* the guard.** An engineer who deliberately
names a folder of fault logs has made the decision; the product does not second-guess
which folder, and does not go looking on its own.

Both sides are `resolve()`d before comparison, so `..` and a symlink out of a registered
root are refused by the same comparison rather than by two separate checks — the property
`resolve_project_dir` already holds and the reason its docstring gives.

**This is a new path guard, and `run-block` §5 names path guards among the surfaces that
halt and take a record however reversible the change looks.** That is what this record is.

Three consequences, and the second is the one a later session would otherwise rediscover:

- **The existing guard is not reused, because it answers a different question.**
  `resolve_project_dir` bounds a path to `AUTOMATIONAI_PROJECTS_DIR` and refuses every
  absolute path outright. A fault log lives in a ticket folder or on a share, not under the
  projects root, so reusing it would refuse the feature's ordinary case. The option of
  requiring the engineer to copy the log under the projects root **was put and was not
  taken.**
- **No lane-L1 write is involved, and that is asserted rather than assumed.** Lane L1
  forbids *writes* to `backend/app/graph/**`; the new guard lives in `backend/app/sitl/`
  and touches nothing there. `backend/app/graph/` is `forbidden` in the brief.
- **The registered roots are their own fixed-key file and their own route, NOT a field on
  `sitl-config.json`.** That file holds the controller-write allowlist, `POST /config/sitl`
  replaces the list **whole**, and the interlock is the first surface named in
  `run-block` §5. Putting a second, unrelated allowlist behind the same replace-whole route
  would mean an engineer editing log folders posts a body that also decides which PLCs may
  be written to. The two are kept apart. **The interlock is not touched by this block**, and
  `backend/app/sitl/interlock.py` is `forbidden`.

---

## Decision 2 — the model sees column names, five sample rows and each column's min and max, and nothing more (SAFETY-CRITICAL)

Round one Q2, answered **"Yes — headers AND sample data rows"** — *past* the
recommendation, which was headers only. Round two Q4 then bounded it, on the
recommendation: **five rows, plus each column's min and max.**

Column-name matching is **deterministic first**. Only the columns that do not match a
graph identifier by exact or normalized name reach the model, and this ordering is not a
performance choice — it is what keeps a TwinCAT Scope import, whose columns already *are*
symbol paths, from involving a model at all. The residual is what the blueprint's own
Historian example needs: `PLANT1_PUMP_PRESS` matches no graph name by string equality, and
that is precisely the case a model can carry.

The model is shown, for each unmatched column: **its name, five sample rows of its values,
and its min and max** — and a bounded list of candidate variable names drawn from the code
the budget actually included. It returns a name-to-name mapping and nothing else. It does
**not** produce values, steps, expectations or ids.

**Two properties hold the mapping, and they are the ones `0142` decision 4 established:**

- Every proposed variable is checked against the same identifier set `check_case` uses, by
  the same `.`-separated-segment rule (`_unseen_segments`), so an invented signal is
  refused before it can reach a case.
- What vouches for a name is **exactly what was sent** — `selected_code_ids` reads the
  bundle's `included`, which is written by the boundary and cannot be reached from inside
  the prompt. A CSV whose column header is spelled to look like a code section cannot
  become the identifier set that vouches for it. That forgery is the attack this block
  must assume, because a CSV header is untrusted text by construction.

**Every mapping is confirmed by the engineer before a case is built.** The model proposes;
it never decides.

**This adds the product's SEVENTH agent system prompt**, `backend/prompts/telemetry_replay.md`,
and `0031` decision 5 makes that a safety-critical surface: the prompt must carry the
untrusted-content declaration, and a test must assert the rendered prompt contains it, so
deleting the wording breaks a test rather than passing silently. All six existing prompts
carry such a rule; `sitl_cases.md`'s is the nearest precedent and the one to follow.

**The egress is named plainly rather than left implicit.** `/config/llm`'s `endpoint` may
point off the machine, so five rows and a min/max of a customer's measured process data may
leave it on every import. That was put to the operator as the size of the exposure, with
the token cost of each option stated, and answered at the smallest option that still
satisfies the choice made in round one. The alternative of sending **no verbatim reading at
all** — per-column statistics only — was offered explicitly and **was not taken**.

---

## Decision 3 — the import writes nothing; the job result is the durable copy and the engineer promotes it

Round two Q2, answered on the recommendation: **"The job result is the copy; engineer saves
it."** Round one's answer to the same question asked for a fuller option set instead of
choosing, and two options were added for round two: refuse-over-approved-with-no-override,
and merge-instead-of-replace.

Because decision 2 puts a model on the path, the import **must** be an async job — the
product's shape for every model call, `202` plus a job id. That changed the analysis and
was stated when the question was re-put: the result is persisted in the job row **whichever
option is chosen**, so the response-only option's one real cost, losing the import on a page
reload, does not exist. The recommendation was made honestly on that corrected footing.

So: `POST /sitl/replay` answers `202` with a `Job`; the finished cases and the mapping are
read from `GET /sitl/replay/{job_id}/result`; **nothing on disk changes**; and the engineer
reviews the cases on the page and stores them through the existing `POST /sitl/cases`.

This keeps the property `0142` and `0101` decision 4 built and `P16-G` relied on: **`POST
/sitl/cases` remains the single place in the product that can store an approved set**, and
`case_store.write_reviewed` keeps its one caller. An import can never destroy an approval,
and never destroys a draft either — because it never writes. `write_draft` gains **no second
caller**, and the brief pins that its call-site count is unchanged.

The stored set's `source` names the import job — prefix `sitl-replay:` — on
`SITL_CASES_SOURCE_PREFIX`'s precedent and `0094` decision 5's discipline: `source` is
stamped by the caller, never by the model, and must name something a reader can go and look
at. `GET /jobs/{job_id}` resolves the row, and the row carries the CSV path and the confirmed
mapping the cases were built from. Provenance costs nothing extra here.

**What this does not settle** is how a page composes a replay set together with a generated
one, since `POST /sitl/cases` replaces the stored set whole. That is a page concern and it
belongs to `P16-I3`; it is named in *What this record does NOT decide* rather than answered
here.

---

## Decision 4 — the time axis becomes millisecond waits, and a gap over the executor's own limit is refused at import

Round one Q4 answered *"Also log this decision so in future Fable 5.1 reviews if this causes
issues down stream it can be refined"* — which named no option. **It was not guessed at.**
The question was re-put in round two with the ambiguity stated, and answered on the
recommendation: **`ms` waits, and refuse a gap over 60 s at import.** The logging request is
honoured as standing obligation SO-1 below.

Timestamp deltas become `ms` waits. The executor already converts `ms` to cycles at run time
against the clock it reads from the live controller (`wait_ms` → `ceil(ms /
clock.cycle_time_ms)`), so the importer never needs a cycle time it cannot know, and a case
stays correct if the controller is later retuned. The hand-entered-cycle-time option was
offered — it is the blueprint's literal wording — and was **not** taken, on the stated
ground that the number goes stale silently.

**This is a departure from the blueprint's phrase *"resamples the series to the PLC cycle
time"*, and it is named rather than absorbed.** The resampling still happens; it happens in
the executor, at run time, against the real clock, instead of in the importer against a
guess. `BLUEPRINT_V2_5.md` is read-only and its `[v1.0: deferred]` markers are trued at the
version cut (`0120`'s precedent, `P16-L`'s row); this is a candidate correction for that
pass and SO-1 carries it.

A gap longer than `MAX_WAIT_S` is refused **at import**, naming the row and the timestamps.
Left to run time it surfaces as *"is the runtime still in RUN?"* — a message about a
controller fault, for a file the engineer chose. Refusing it while they are still looking at
the file is the cheaper failure by a wide margin.

**Writes are emitted on change, not per sample.** A sample that repeats the previous value
for a column produces no step for that column. This is what keeps a replay reviewable and
runnable: real process data at a 10 ms sample rate is mostly unchanged between rows, and a
write-every-sample importer would emit tens of thousands of ADS writes to reproduce a few
seconds of steady state. An optional per-column `deadband` may be supplied by the engineer;
absent, the comparison is exact equality on the parsed value.

---

## Decision 5 — a replay case carries an empty `req_ids`, and that is legal rather than tolerated

**Stated and refined at this gate, not put.** It follows from Context measurement 3 and
changes no contract.

A replay reproduces a fault that happened. It is not derived from a requirement, and the
blueprint's own framing — *"the crash that actually happened"* — is the reason. Requiring an
approved requirement id would make the importer unusable in exactly the case it exists for.

This is legal at the wire: `SitlTestCase.schema.json` declares no `minItems` on `req_ids`,
so `[]` validates against the frozen schema, and **the schema is not tightened or loosened
to say so**. It is safe downstream: nothing outside `cases.py` reads the field, measured
this session. And it does not weaken the model's leash, because `DraftedCase` — which does
carry `min_length=1` — is not on this path at all; the replay model returns a *mapping*, and
the case is built by the tool.

The engineer may add requirement ids on the page afterwards, through the ordinary review of
the set. Nothing prevents it and nothing requires it.

---

## Decision 6 — the block is backend-only, and the drag-and-drop panel belongs to a page row

**Stated at this gate, not put**, on `0142` decision 3's precedent — where the page's cases
pane was assigned to `P16-I` and that row widened in the same change.

`P16-H` is lane `L3`. `0146` decision 1 split the page into `P16-I`, `P16-I2` and `P16-I3`,
and `P16-I3` — *"the cases pane and the results view"* — is where a replay import panel
belongs, beside the cases it produces. `P16-I3` is still `spec:-`, so it can absorb the
panel when its brief is authored; its row is widened to name it in the same change that
lands this record.

`P16-J`, the acceptance drill, already depends on **both** `P16-H` and `P16-I3`, so the
feature is whole before anything asserts it end to end. No dependency moves.

**One UI file is nonetheless in this block's `write_set`, and it is not a scope leak.**
Context measurement 7: the `ERROR_HELP` census is bidirectional over every quoted `ERR_`
literal under `backend/app/`, so a backend module coining a code **must** add its sentence to
`backend/app/ui/app.js` or three tests fail. That is the census working as designed
(`0042` decisions 2 and 3, `DEF-12`), and every block since has paid it. `app.js` is opened
for the `ERROR_HELP` table only; the brief's exit criteria pin that no renderer, no journey
descriptor and no browser-storage key moves.

---

## Decision 7 — the envelope opens by addition, and the census moves 93 → 106

**Stated at this gate, not put.** `0081` decision 4 permits an opening under its own record;
`0130` decision 1 exercised it twice this release and `0142` a third time. This is the
fourth, and it is by **addition only** — no declared path, status code, schema or field is
removed or narrowed, so `0127` decision 3's served-set-equals-frozen-set property is
maintained by declaring and serving in the same change, as every opening since has done.

**Three** paths are added to the 34 measured this session, carrying **four** operations
between them — `paths` is keyed by path template, so the two counts differ and the
distinction is stated here rather than left for the executing session to trip over.
**34 + 3 = 37.**

| Path | Method | Answers |
|---|---|---|
| `/config/replay` | `GET`, `POST` | the registered log folders; `POST` replaces the list whole |
| `/sitl/replay` | `POST` | `202` + `Job` — the import job |
| `/sitl/replay/{job_id}/result` | `GET` | the built cases, the mapping, the warnings |

**Thirteen error codes are coined**, and the arithmetic is done here rather than left to the
executing session, because a number written into a brief becomes binding:

`ERR_REPLAY_NO_ROOT_REGISTERED`, `ERR_REPLAY_PATH_NOT_ALLOWED`, `ERR_REPLAY_FILE_UNREADABLE`,
`ERR_REPLAY_FILE_TOO_LARGE`, `ERR_REPLAY_CSV_MALFORMED`, `ERR_REPLAY_TOO_MANY_ROWS`,
`ERR_REPLAY_TOO_MANY_COLUMNS`, `ERR_REPLAY_GAP_TOO_LONG`, `ERR_REPLAY_TOO_MANY_STEPS`,
`ERR_REPLAY_NO_MAPPING`, `ERR_REPLAY_UNKNOWN_VARIABLE`, `ERR_REPLAY_STALE_INDEX`,
`ERR_REPLAY_BUDGET_TOO_SMALL`.

**93 + 13 = 106.** The executing session re-derives 93 first and halts if it has moved.

The last two are copied deliberately rather than invented. `ERR_REPLAY_STALE_INDEX` is
`0142` decision 2's rule for this component: a mapping checked against code that changed
after it was indexed vouches for nothing, so the import is refused **before any model call**.
`ERR_REPLAY_BUDGET_TOO_SMALL` is `0142` decision 9's, in `0125` decision 1's form —
*delivered or nothing is sent* — because a budget that fits the candidate identifiers but
drops the `agent_instructions` section would send untrusted column names with the
untrusted-content declaration **missing**. That is the failure `0142` decision 9 found in the
formalize task's own shape and refused to copy; it is not copied here either.

**Four caps are fixed here, with the arithmetic stated**, on the `MAX_FRAME_BYTES` /
`MAX_WAIT_S` precedent of named `Final` constants:

| Constant | Value | Why this number |
|---|---|---|
| `MAX_REPLAY_BYTES` | `64 << 20` (64 MiB) | a ten-column log at 10 ms is roughly 100 bytes a row, so 64 MiB is about 1.5 hours of recording — generous for a fault log, and it bounds the read |
| `MAX_REPLAY_ROWS` | `500_000` | at 10 ms sampling, about 83 minutes |
| `MAX_REPLAY_COLUMNS` | `512` | a recording with more channels than this is not one an engineer reviews column by column |
| `MAX_REPLAY_STEPS` | `20_000` | the emitted stimulus length. With five mapped columns and change-only writes this covers a fault window of tens of seconds; every step is a real ADS write at run time, so the cap is also a bound on what `P16-G`'s executor is asked to do |

The engineer supplies the time window. A window that would exceed `MAX_REPLAY_STEPS` is
refused with `ERR_REPLAY_TOO_MANY_STEPS`, naming how much of the log the cap does cover, so
the refusal tells them what to type next.

---

## Decision 8 — the import task is the TENTH registered job, and it is READ

**Stated at this gate, not put.** Nine registrations were measured this session
(`backend/app/main.py`); `0144` decision 12 requires the class to be reasoned rather than
copied, because *"a job class carries a reason, not its consequence"* — the eighth and ninth
tasks are both `READ`, and the ninth's comment is longer than its neighbours for exactly
this reason.

`READ` here, and the reason is the plainest on the page: the replay import **reads** a CSV,
**reads** the graph store through the one assembly path, asks a model, and **writes
nothing at all** — decision 3. It does not touch the single writer connection that `WRITE`
exists to serialise, and it does not reach a controller, so the consequence that made
`0144` decision 12 careful — *two runs can drive the same PLC at once* — has no analogue
here. Two concurrent imports produce two independent job results and collide over nothing.

Ten of ten registrations are then `READ` but for ingest, which remains the only `WRITE`.

---

## What this record hands the rows that follow, as facts

- **`P16-I3`** gains the replay import panel: a file picker bounded to the registered
  folders, the mapping confirmation, and the review of the resulting cases before they are
  posted to `POST /sitl/cases`. Its row is widened in the same change that lands this
  record. It also owns the unanswered composition question in decision 3.
- **`P16-J`** already depends on both `P16-H` and `P16-I3`; the acceptance drill's replay
  clause is `BLUEPRINT_V2_4.md:253`'s — *a sample Scope CSV imports into a schema-valid
  `SitlTestCase` whose replay reproduces the logged fault condition in the simulation*.
  Nothing in this record moves that.
- **`P16-M`**, the 4.0.0 full-era review on Fable 5.1, receives SO-1 below.
- **`P16-L`**, the version cut, receives the `BLUEPRINT_V2_5.md` §9.3 correction candidate
  named in decision 4, for the marker-truing pass `0120` set the precedent for.

## What this record does NOT decide

- **How a page composes a replay set together with a generated one.** `POST /sitl/cases`
  replaces the stored set whole. `P16-I3`'s.
- **Whether a replay case may later be re-derived from a stored mapping.** No re-import
  route is declared; an engineer who wants the cases again runs the import again.
- **Any change to the interlock, to `sitl-config.json`, or to the allowlist that guards
  controller writes.** Decision 1 keeps the two allowlists apart, and
  `backend/app/sitl/interlock.py` is `forbidden` to this block.
- **Any change to `SitlTestCase.schema.json`.** Decision 5 relies on what it already says.
- **Whether OPC-UA logs are in scope.** They are not; `0128` decision 1 moved OPC-UA to
  5.0.0 and this record does not reopen it.

## Standing obligations this record opens or leaves standing

- **SO-1 — `P16-M` revisits decisions 2 and 4.** Opened at the operator's explicit request
  at this gate: *"log this decision so in future Fable 5.1 reviews if this causes issues
  down stream it can be refined."* Two things are to be re-examined against the code as
  built, not against this record's prose: **the millisecond time model** (decision 4) —
  whether pushing resampling to the executor produced replays that reproduce their logged
  fault, and whether the change-only write rule dropped anything a fault needed; and **the
  sample-data egress** (decision 2) — whether five rows and a min/max proved necessary, or
  whether the per-column-statistics option that was offered and declined would have served.
  A finding either way is a candidate row, not an in-flight change.
- **SO-2 — the seventh prompt's declaration is re-read at the version cut.** `0031`
  decision 5 requires the untrusted-content declaration in every agent system prompt and a
  test asserting the rendered prompt contains it. Seven prompts is a larger surface than
  the one `0031` was written against, and `P16-L` re-reads them as a set.
- **Left standing, untouched:** every obligation `0145` and `0146` left open. In particular
  the **nineteen confirmed defects** `P16-G`'s read-only review left behind are `P16-M`'s
  named input and are **not** this block's work; six of them are on the controller-write
  path and this block does not touch it.
