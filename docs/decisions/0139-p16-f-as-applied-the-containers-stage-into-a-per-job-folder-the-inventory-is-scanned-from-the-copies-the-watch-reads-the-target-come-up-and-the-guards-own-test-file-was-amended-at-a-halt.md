# 0139 — `P16-F` as applied: the containers stage into a per-job folder, the inventory is scanned from the copies, the watch reads the target come up, and the guard's own test file was amended at a halt

- **Status:** accepted
- **Date:** 2026-09-02 (the session's local date; the machine-written captures in the
  evidence carry UTC)
- **Block:** `P16-F`, lane `L2`, executing `docs/plans/v2/P16-F.md` as authored at
  `efa4d48` under `0138` (facts pinned at `163522b`). This is the record `0138` names
  the executing session as owing, in `0137`'s as-applied shape: the diff **as applied**,
  the arithmetic with both sides printed, the pins as they fired, the mutation drill, the
  points decided in flight, and the hand-offs `0138` decision 9 lists. The block opens the
  frozen HTTP envelope a fourth time this release (by addition) and builds the first job
  in this repository that speaks to a controller, so it takes a record however reversible
  the change looks (`0128` decision 2, `0020` decision 6, `run-block` §5).
- **Model:** **Opus 5** (`claude-opus-5`) — checked **first** on entry, before the
  preconditions, and recorded in the evidence header. `0134` decision 5 routes execution
  for the rest of 4.0.0 to Opus 5, and `0138`'s Context records that the per-row override
  to Fable was stated as available and **not taken**. No fix budget was exhausted and the
  one halt was a plan-versus-reality contradiction rather than a failing gate, so the
  *"recommend elevation to Fable 5"* sentence (`0134` decision 5 point 4) is **not** owed
  and is not carried.
- **Helper agents:** **every file in this block was written by this session by hand**, and
  every command in the evidence was run by it. `0134` decision 5 is the standing answer to
  the helper question for the rest of 4.0.0 — read-only helpers need no fresh question and
  a writing helper is not authorised — so no question was put, and **no helper, subagent
  or workflow ran at all**. Stated rather than left to be inferred, because the brief was
  authored by read-only Fable helpers (`0138` decision 1) and the two facts are easy to
  conflate.
- **One session.** Authoring and execution were separated at the session boundary
  `run-block` §1.3 requires (`0080` decision 3): the brief and `0138` were committed at
  `efa4d48` in an earlier session, and this one opened fresh on that commit.

---

## Context — measured at `efa4d48`, before the first edit

`git rev-parse HEAD` read `efa4d48057fff81149fd6167cf52740207c3ff68`, `git status
--porcelain` was **empty**, and `git status -sb` read `## main...origin/main [ahead 2]` —
the two commits `0138` decision 2 says this block's push carries out with its own
(`163522b`, `P16-D`'s RC-4 verdict, and `efa4d48`, the brief and gate record).

`scripts/tools/precheck.py docs/plans/v2/P16-F.md` re-ran **all 33** `facts[].rederive`
commands against a throwaway worktree of `163522b` and reported **33 OK, 0 DRIFT, 0
BASELINE-UNAVAILABLE, 0 TIMEOUT**, exit 0. The seven the brief marks load-bearing — F1,
F2, F6, F8, F9, F12, F26 — are among them. The capture was taken **before the first
edit** and is embedded in the evidence verbatim rather than re-run at assembly time,
because a re-run answers about the wrong moment: this block changed most of what those
commands read.

**Line endings, before the first edit** (`F21`, `DEF-65`). A byte census of every tracked
file in the write set found exactly what the brief predicted: `backend/app/routes/sitl.py`
at **CR=412 LF=412** and `backend/tests/test_envelope_freeze.py` at **CR=2616 LF=2616**
were CRLF in this checkout; every other file was **CR=0**; and `git ls-files --eol`
reported **`i/lf`** for all twelve. Both CRLF files were therefore edited at byte level —
read `rb`, needles carrying their own `\r\n`, written `wb` — and byte-counted after:
`routes/sitl.py` **CR=561 LF=561** and `test_envelope_freeze.py` **CR=2769 LF=2769**, CR
equal to LF on both, which is what proves no line ending flipped. Every new file is LF.
No editing tool was trusted and `git diff` was never used to check this (`CLAUDE.md`:
every editing tool is a flipper, and `git diff` is blind to the flip).

**Close mode.** `docs/verification/GITHUB_PAUSED.md` does not exist, so the closer is in
**PUSH** mode — which is what `0138` decision 2 requires, and the condition on which that
decision was answered.

---

## Decision 1 — the envelope diff as applied: one path, one component, one generated file, two descriptions trued

`0131` is the 4.0.0 envelope record and `0128` decision 3 bounds every opening to
**additive**. This block's opening is one path and one component, both added, plus two
descriptions re-trued to the behaviour that changed underneath them.

**Added to `contracts/openapi.json`:**

- **`GET /sitl/deploy/{job_id}/result`**, `get` only, placed directly after
  `/sitl/deploy`. Its key order and its `parameters` are **copied from
  `/generate/{job_id}/result`** and held equal to it by a new pin, so a later edit to
  either that leaves them disagreeing fails. `200` → `SitlDeployResult`; `401`, `404`,
  `500` → `ErrorEnvelope`, with the `404` description separating its three codes.
- **`components.schemas.SitlDeployResult`** → `./schemas/SitlDeployResult.schema.json`.

**Re-trued, not added:**

- `/sitl/deploy` `post` `200` — it now says the job stages, guides and watches, and names
  both addresses a caller reads it through.
- `/sitl/deploy` `post` `400` — it now names the guard's two, the project check and
  `UNREACHABLE`, and **no longer names `NOT_RUNNING` or `NO_EXECUTOR`**, because this
  route can no longer produce them (decision 4 below). `/sitl/run`'s `400` is
  byte-unchanged.

**`/sitl/run` and `GET /sitl/{job_id}/result` are byte-unchanged**, and `API_VERSION`
stayed `1.0.0`: nothing was removed and nothing narrowed.

The document was edited **on the parsed object** with a byte-identical `json.dumps(...,
indent=2)` round trip asserted **first**, so the only difference between the committed
file before and after is the change intended.

---

## Decision 2 — the shapes as landed

`backend/app/sitl/staging.py` (22,652 bytes) — pure file and text work. No socket, no ADS
import of its own, no clock. It holds `staging_dir`, `containers_dir`, `manifest_path`,
`checklist_path`, `staged_containers`, `staged_names`, `copy_containers`,
`inventory_from_staged`, `checklist_steps`, `render_checklist`, `write_manifest`,
`write_checklist`, `read_manifest`, `StagingFailure` and `ManifestUnreadable`. Its
docstring says **SIXTH accumulating producer** in the words `verification/store.py` and
`repair/store.py` use for theirs.

`backend/app/sitl/deploy.py` (18,887 bytes) — the five wire models, `classify`, `_stage`,
`_probe` and `sitl_deploy_task`, plus `SITL_DEPLOY_TASK_NAME`, `ACTIVATION_DEADLINE_S`
(900.0), `ACTIVATION_POLL_S` (2.0), `PHASE_PROGRESS`, `ERR_SITL_ACTIVATION_TIMEOUT`,
`ActivationTimeout` and `DeployRefused`.

`contracts/schemas/SitlDeployResult.schema.json` (7,067 bytes) — generated from the model
exactly as `P16-D` generated `SitlPreflightReport`, carrying its **four** nested models as
`$defs` and held **whole and in both directions** by a new pin. It is deliberately **not**
in the flat generated-pair tuple, which stayed at **14**: that tuple compares key by key
in one direction only and cannot see a `$def` the file keeps and the model drops.

---

## Decision 3 — the staging half as landed

**One folder per job**, `<data dir>/sitl-staging/<job_id>/`, holding `containers/`,
`ACTIVATE.md` and `MANIFEST.json`. It is the **sixth** accumulating producer under
`AUTOMATIONAI_DATA_DIR`, the count moved **5 → 6** in this block's own diff, and `0138`
decision 8 extends `0038` decision 4's deferral of a retention rule to cover it. It is the
first producer that is a **folder** per job rather than a file, and the first whose
contents a human is meant to open and use while the job that wrote them is still running —
which is also why it is not self-overwriting.

**A stored path is never a path component.** A copy's name is the container's base name
when that base name is unique in the project's set, and `apply.workspace_name`'s flat
digest form for **every** member of a colliding group — not just the second, so a name
never depends on arrival order. The one path decision is delegated whole to
`context.sources.resolve_readable_source` (`0030` decision 1); no second containment check
exists, which is what `0033` decision 6 requires and what `0033` decision 2.1 says is the
right shape. An AST pin holds it as an **allowlist** over the right-hand side of every `/`
in the module, and a second AST pin holds that `read_bytes` is called **once**, on the
value the resolver returned.

**A refusal names the stored path and never the resolved one** (`0027:188-190`). A
`ProjectPathRejectedError` is repeated whole, because it names the stored path by
construction; an `OSError` is rendered from **`exc.strerror`** and not `str(exc)`, because
an `OSError`'s own text carries the resolved absolute path and a refusal that leaks it can
be used to learn where the projects root sits. This was found by writing the test that
proves it, not by review.

Both writes go through a **sibling `.tmp` then `os.replace`**, as `verification/store.py`
and `config_store` already write.

---

## Decision 4 — the inventory grammar as landed

The inventory is scanned from the **staged copies**, never read from the graph store
(`0138` decision 5, on `F8`: the store records a POU's variables as names only and stamps
one kind for `PROGRAM` and `FUNCTION_BLOCK` alike, so it cannot say what is addressable or
with what type).

Per staged container: `xml.etree` finds a `<POU Name=..>` or `<GVL Name=..>` with a
`<Declaration>` child; the text is masked by the parser's own
`mask_comments_and_strings`, and **then** every pragma run `\{[^{}]*\}` is blanked
length-preservingly. The pragma strip is this module's one-liner and the parser's
`_PRAGMA_RE` is deliberately **not** imported, so a change to the parser's masking cannot
silently change what an inventory reports. Strings inside a pragma are already blanked by
the masker that ran first, so a brace inside one cannot mis-close a run.

A POU contributes only when its masked declaration matches `^\s*PROGRAM\s+(\w+)`; the
prefix is the element's **`Name` attribute**, for a program and a global list alike, never
the file name. Sections admitted: `VAR`, `VAR_INPUT`, `VAR_OUTPUT`, `VAR_IN_OUT`,
`VAR_GLOBAL`, each with optional `RETAIN` / `PERSISTENT` / `CONSTANT`. Skipped:
`VAR_TEMP`, `VAR_EXTERNAL`, `VAR_STAT`, `VAR_INST`. One declaration per `;`; names split
on commas; `AT %addr` lifted out and appended to the type text in parentheses; the type is
the text between the declaring colon and `:=` or `;`, whitespace collapsed. A `.TcDUT` is
staged and never scanned.

Measured against the bundled corpus: **45** containers staged, **71** inventory entries
from **seven** programs and **five** global lists, every name an identifier on both sides
of its dot.

**A missing name is data, not a failure** (`0138` decision 5). The record reports
`resolved` and `missing` and does not judge.

---

## Decision 5 — the watch, the probe, and how cancellation actually arrives

The watch is a loop over the **existing** read-only pre-flight and adds no ADS step of its
own. `classify` maps all four `StepName` values and both reachable states onto four
phases — `router`, `loading`, `stopped`, `running` — and a **failed `state` step is
*loading***, not a hard failure: the device answered `ReadDeviceInfo` and refused
`ReadState`, which is a runtime still on its way up. That arm has no end-to-end case (the
double never produces it) and is pinned as a unit instead.

**Observations record transitions, not polls.** An entry is appended only when the phase
changes, and the test that proves it holds the target in `STOP` for ten further polls
before driving `RUN`, so the count is deterministic rather than a race the rule could win
by accident — see the drill below, where that was found.

**The record is written twice** (note 2 of the brief): once at the end of staging with
status `staged`, and once at the end with `verified` or `timed_out`. The address serves it
from the first write onward, which is the property the richer gate option bought.

**The probe calls exactly one method on the one connection this job opens:
`symbol_info`.** That is an **allowlist** and not a denylist, because `read_symbol` and
`release_handle` each send a `Write` on their way and `request` / `read_write` can carry
anything. An AST pin over both new modules collects every attribute call on the name
`open_ads_connection` binds and asserts the set is exactly `{"symbol_info"}`; a second
asserts nothing but `open_ads_connection` is imported from the client and nothing but
error classes and constants from `ams`. Live proof sits beside it: a recorder on the
double's `respond`, installed **after** the test's own `STOP → RUN` drive, sees only
`0x0001`, `0x0004` and `0x0009`, and never `0x0003` or `0x0005`.

**The guard is asked twice** — at lease time and again immediately before the connection —
so a target de-registered while the engineer was activating is refused **at** the
connection rather than after it (`0132` standing obligation 3's shape, applied to a
reader). A refusal inside the task carries the **guard's own code** onto the row, set on
the instance, so no new error literal is minted for it and the census does not move for it.

**Cancellation reaches a running watch only through `JobExecutor.request_cancel`.**
`POST /jobs/{job_id}/cancel` writes the terminal state onto the row directly and never
sets the flag `checkpoint()` reads — `DEF-66`, registered at this block's gate and owned by
its own candidate row. `routes/jobs.py` is forbidden here, so the cancel test drives the
executor's own API (`test_executor_queue.py`'s form) through the `TestClient`'s portal,
and both the test and the module docstring say why rather than leaving a reader to think
the route works.

---

## Decision 6 — the routes as landed, and the refusal order that changed

`POST /sitl/deploy` runs **guard → project check → pre-flight → submit** and refuses only
an **unreachable** target after the guard and the project check (`0138` decision 4).
`ERR_SITL_PROJECT_NOT_INDEXED` is new and sits **before** the pre-flight, so a deploy that
cannot work never opens a socket — proven with the router port pointed at a closed one and
the same refusal answered. `NOT_RUNNING` and `NO_EXECUTOR` **left this route**: a stopped
or not-yet-activated runtime is precisely what the job waits for. `/sitl/run` keeps all
three in `0136` decision 4's order until `P16-G`.

`_refuse_after_preflight`'s first arm was split out as `_refuse_unreachable` and is shared;
the run route's call and message are byte-unchanged.

`GET /sitl/deploy/{job_id}/result` draws **three** `404`s by code: no such deploy job, no
record written yet, and a record on disk that cannot be read. The third has no counterpart
on the other result addresses and is worth telling apart from the second — one is a job
that has not got there, the other is a file that is there and broken.

The route module gained a `JobSubmitter` protocol and `register_executor` in
`routes/verify.py`'s form, and `main.py` registers **`sitl_deploy` seventh, READ class**,
with `SitlDeployRequest` as its payload model. READ carries a reason this task makes
load-bearing rather than merely true: a fifteen-minute WRITE job, most of it spent waiting
for a human in TwinCAT, would hold `MAX_CONCURRENT_WRITE_JOBS` against every ingest for the
duration.

---

## Decision 7 — the arithmetic, both sides printed

| counter | before | after | held by |
|---|---|---|---|
| `contracts/openapi.json` paths | 31 | **32** | the frozen-set pin and the served-equals-frozen pin, both directions |
| `/sitl` paths | 4 | **5**, the new one second | `test_the_only_sitl_paths_are_the_five_the_records_authorise` |
| `components.schemas` | 40 | **41** | the components pin, renamed to four schemas |
| `ALL_SCHEMA_FILES` | 27 | **28** | `test_contracts.py` |
| generated-pair tuple | 14 | **14** | unchanged: the record is held whole instead |
| `ERROR_HELP` census | 68 | **74** | `test_the_census_is_not_vacuous`, both sibling directions green |
| accumulating producers | 5 | **6** | `PROGRESS.md`'s standing obligation and `staging.py`'s docstring |
| registered tasks | 6 | **7** | `test_registration_sitl_deploy_is_the_seventh_task_and_reads` |
| seam calls in product code | 3 | **5** | `test_hygiene_no_product_call_passes_router_port...`, amended |
| `API_VERSION` | 1.0.0 | **1.0.0** | nothing was removed and nothing narrowed |

The census is **+6 and −0**: `ERR_SITL_NO_EXECUTOR` did **not** retire, because `/sitl/run`
still raises it. The six new codes are `ERR_SITL_PROJECT_NOT_INDEXED`,
`ERR_SITL_STAGING_FAILED`, `ERR_SITL_ACTIVATION_TIMEOUT`, `ERR_SITL_DEPLOY_JOB_NOT_FOUND`,
`ERR_SITL_DEPLOY_RESULT_NOT_READY` and `ERR_SITL_DEPLOY_RESULT_UNREADABLE`. Two existing
sentences were **re-trued** in the same edit, because the deploy route stopped refusing a
reachable target: the `NO_EXECUTOR` sentence said the tool *"cannot deploy"*, and the
`NOT_RUNNING` sentence spoke for both write routes when it now speaks only for the run. In
`0042` decision 3's order: the six sentences went in and the two were trued **first**, the
census pin then fired reporting **74** with both sibling directions green (captured in the
evidence), and only then did the number move.

`test_declared_status_codes_are_exactly_the_0027_set` was **checked and did not fire**: the
new path declares `200`, `401`, `404` and `500`, all already in that set.

---

## Decision 8 — the points decided in flight, each with the test that pins it

Each is reversible, adds no public contract, and is named here with the test that holds it
(`V1_SLICE_MASTER_PLAN.md` §6.4). None touches a safety-critical surface.

1. **The two new modules import each other as MODULE OBJECTS.** `staging.py` builds the
   wire models `deploy.py` declares, and `deploy.py` calls `staging.py`'s functions, so
   they need each other. A `from ... import <name>` in either direction fails whenever the
   **other** module is imported first, and only one of the two orders occurs in the running
   product — so the failure would stay invisible until something imported the staging half
   on its own. Binding the module object and reading names at call time works in both
   orders. Pinned by `test_hygiene_the_two_new_modules_import_in_either_order`, which
   imports each first in a **fresh interpreter**.
2. **`ERR_SITL_STAGING_FAILED` is defined in `staging.py`**, where it is raised, and not in
   `deploy.py` where the brief's shape table listed it. A class-level `code = <name>`
   evaluated at import time is exactly the attribute access the module-object form exists
   to avoid, and the repository's own rule is that a code is defined where it is raised.
   The census reads quoted literals and does not care which module holds one. Pinned by
   `test_staging_refuses_a_project_with_no_indexed_container`, which reads `.code`.
3. **`inventory_from_staged` takes `job_id` as well as the staged records.** The brief's
   signature has one argument, and a staged record carries no directory, so the function
   could not find the copies it is asked to scan. `job_id` is what `copy_containers`
   already takes and what `staging_dir` already derives from. Pinned by both `inventory`
   tests.
4. **`checklist_steps` is a second public function** beside `render_checklist`. The record
   carries the checklist as data **and** `ACTIVATE.md` shows it as prose, and the two must
   not be able to disagree; every substitution therefore happens in one place and
   `render_checklist` formats nothing of its own. Pinned by
   `test_staging_writes_a_valid_record_and_a_filled_ascii_checklist`, which asserts every
   step of the record appears verbatim in the file and that no placeholder survives.
5. **The graph-store read runs in the same thread-pool hop as the staging**, rather than on
   the event loop where the brief's step 2 placed it. `F25`'s claim is that no blocking
   socket or file call sits on the event loop, and a SQLite read is a blocking file call;
   moving it inside costs nothing and makes the claim true as written. Order is unchanged:
   the progress line, then the query, then the empty-set refusal.

---

## The halt, and the operator's answer

**The block halted once**, at the point `run-block` §7 exists for, and did not improvise.

`0138` decision 4 puts the project check **between** the guard and the pre-flight. Two
live-route tests in `backend/tests/test_sitl_interlock.py` — the Production Safety
Interlock's own test module, which the brief lists as `forbidden` **and** names in a halt
condition as *"must stay green untouched"* — drive `POST /sitl/deploy` against an **empty**
graph store with the router port closed and assert the third refusal is
`ERR_SITL_TARGET_UNREACHABLE`. Under decision 4's order it is
`ERR_SITL_PROJECT_NOT_INDEXED`. The brief's route specification and its `forbidden` list
therefore contradicted each other in reality — a genuine plan-versus-reality contradiction,
on a surface `run-block` §5 makes safety-critical.

The session **stopped, committed nothing, and put the question** with three costed options:
amend the two tests; move the project check after the pre-flight (which would make the two
tests pass untouched, at the cost of contradicting decision 4 and of shipping a mutation
the drill is supposed to catch); or halt the block outright and re-derive the whole diff in
a later session. **The operator answered: amend the two tests.**

What was amended, and what was not:

- `test_live_routes_refuse_one_code_per_situation_the_guards_two_then_the_pre_flights_first`
  — the `UNREACHABLE` assertion moved to the run leg and the deploy leg asserts
  `ERR_SITL_PROJECT_NOT_INDEXED` with the router port **still closed**, which is what
  proves the check answers without a connection. **The guard's own two refusals are still
  asserted on BOTH routes**, unchanged.
- `test_the_registered_refusal_writes_nothing_and_creates_no_job_row` — the same one-line
  change, plus a second amendment described below.
- **Nothing else in that file changed**, and its other 120 tests are untouched and green.
- `backend/tests/test_sitl_interlock.py` moved from the brief's `forbidden` list to its
  `write_set`, and the brief's halt condition was **trued in place** rather than deleted:
  it now records that the move happened during execution, on the operator's answer, and
  why.

**A correction inside that amendment, stated rather than smoothed over.** The session told
the operator, when putting the question, that both tests would keep proving a refused
deploy writes *"no job row and no file"*. That was **wrong about the second one**. The
project check reads the graph store, and `get_graph_store()` creates the product's own
`graph.db` **lazily on first use in the process** — so whether that file appears in the
test's data directory depends on which test in the run reached the graph store first, and
the sidecars SQLite keeps beside a database come and go with its own checkpoints. Comparing
the raw directory listing made the test pass or fail on **suite order**: run alone it
failed because a `graph.db` appeared, run in the suite it failed because the `jobs.db`
sidecars had gone. The listing was therefore narrowed to exclude the two stores' own files
by name — exactly as the sibling pin in `test_sitl_ads_client.py` already excludes them,
and for the same reason — and **strengthened where it matters** in the same edit: the
allowlist is now compared **byte for byte**, and a `sitl-staging` folder, the one artefact
this release could newly leave behind, is asserted absent by name. The docstring carries
all of this. The correction was reported to the operator as soon as it was measured.

---

## The mutation drill — 27 mutations, 27 caught, two pins strengthened to get there

Every mutation was applied **at byte level**, run against the pin it targets with
`__pycache__` cleared first (`0135`: a same-length mutation is otherwise masked by a stale
`.pyc`), then restored from the bytes captured before it and **verified by SHA-256**. The
working tree's `git status --porcelain` was captured before the drill and after it and is
**identical**. The table is in the evidence.

The first run reported **25 of 27 caught**. The two escapes were fixed **in the pins, not
in the mutations**:

- **An observation appended on every poll instead of every change** survived because the
  test drove the target to `RUN` within a poll interval or two of seeing it stopped, so a
  watch recording *every* poll still recorded two. The test now holds the target in `STOP`
  for ten further polls first, and asserts no two consecutive observations are alike.
- **The deploy result address serving a run job's id** survived because no `sitl_run` row
  can exist — nothing registers that task and `/sitl/run` creates no row — so the widened
  type check was unobservable. The test now writes a `sitl_run` row directly and asserts
  the deploy address refuses it by code. It is a fixture and not `DEF-63`'s shape returning:
  nothing leases it and nothing claims it will.

Two pins were **added** during the drill for the same reason, each because a mutation the
brief names had nothing to catch it: `classify`'s four arms as a unit (the `state`-failed
arm has no end-to-end case), and `read_bytes` being called once on the resolver's own
return value.

One mutation is drilled by a **grep** rather than a test, and the table says so: the
producer count in `PROGRESS.md` has no pytest pin — exit criterion E9's proof is the grep
itself.

One mutation was **substituted and the substitution is named**: *"the NOT_READY arm
answering `200` with an empty record"* was drilled as *"the NOT_READY arm answering the
UNREADABLE code"*, because the former is a multi-line insertion rather than a byte swap
and both break the same assertion.

---

## The close — push 1 red on `windows-latest`, and `DEF-65` met a second time

**Push 1 went red on `windows-latest` alone**, run `33686662773`, with
`ubuntu-latest`, the C# gates and the changed-path detector all green and 2068 of
2069 tests passing. The ledger entry was opened before the push (RC-3), one blocking
watch ran (RC-2), the verdict was committed locally and unpushed (RC-4), and
`close-block.ps1` halted rather than pushing again — which is the script working, not
a failure of it.

**The cause is `DEF-65`, and this block is its second occurrence.** The hygiene pin
`test_hygiene_the_new_files_are_ascii_with_one_line_ending` counted CR bytes in the
**working copy** and demanded zero. That is a property of the *checkout*: `core.autocrlf`
is true on the Windows runner, so all four new files arrive there CRLF, and the pin
failed on `windows-latest` while passing on `ubuntu-latest` and on the authoring machine
— which is the only machine pre-flight runs on.

**What makes this worth a section rather than a line.** `DEF-65` was found, fixed and
closed at `P16-D` on 2026-09-02, hours before this block began. Its lesson was promoted
into this block's brief as fact **F21**, in so many words: *a test may not assert what a
checkout does to a file.* The precondition check re-ran that fact and reported it OK. And
the pin was written anyway. **A warning in prose — even one quoted into the executing
brief's own facts, even one re-derived at session open — did not stop the shape being
written a second time.** The durable answer is therefore not a third warning but a
**form**: `git ls-files --eol`, whose `i/` column is the index's and is the same answer on
every machine. The replacement pin reads that column, holds the four names in writing so
the checked set cannot shrink silently, and keeps the ASCII half reading bytes on disk,
because ASCII is checkout-independent — a CR is below 128 either way.

**Drilled, three ways, all caught**: the stored form asserted as `i/crlf`; the set the pin
reads shrunk by one module; and the working-copy column read in place of the index column.
Each restored from captured bytes and verified by SHA-256.

**The demonstration is in this checkout, not inferred.** `git ls-files --eol
backend/app/routes/sitl.py` reads **`i/lf  w/crlf`** here and now: the two columns
disagree on this very machine, exactly as they do on the runner, and the pin reads the one
that does not move.

`DEF-65`'s register entry is amended to record the recurrence and to state the rule as a
form rather than a caution, and it is closed a second time.

**Fix attempts used: one of the two the brief allows.** No elevation sentence is owed.

---

## Deviations from the brief, each with its reason

1. **`backend/tests/test_sitl_interlock.py` moved from `forbidden` to `write_set`** — the
   halt above, answered by the operator. The brief's front-matter and its halt condition
   were both amended in place, with the reason written where the rule lives.
2. **`ERR_SITL_STAGING_FAILED` lives in `staging.py`**, not `deploy.py` — decision 8.2.
3. **`inventory_from_staged` takes `job_id`** — decision 8.3.
4. **`checklist_steps` exists** beside `render_checklist` — decision 8.4.
5. **The store read moved into the staging thread-pool hop** — decision 8.5.
6. **Two pins added and two strengthened during the drill** — the drill section above. The
   brief's drill list is a floor, not a ceiling; every item on it is present.
7. **`MILESTONE_2_MASTER_OUTLINE.md` was NOT edited**, though the brief's `write_set`
   permits it: `DEF-66` was already registered there at the gate (`efa4d48`) and nothing
   durable this session found belongs in the defect register. Named so its absence from the
   diff is not read as an omission.
8. **`backend/tests/test_sitl_route.py` was NOT edited**, though the `write_set` permits
   it: both of its deploy assertions were already true after the change — the guard still
   refuses first with nothing registered — and `test_run_creates_no_orphan_job_row` is
   untouched, as exit criterion E7 requires.

---

## What this record hands the rows that follow, as facts

`0138` decision 9 names four rows. **None of them has a brief on disk**, so these facts go
here rather than into a `## Carried in from P16-F` section, and the evidence says so
(`0085` decision 3).

**To `P16-G`** — the run executor, and the first controller **write**:

- The order `guard → pre-flight → action` is now realised twice, and the deploy's version
  differs: `/sitl/run` still refuses three ways after the guard and `_refuse_after_preflight`
  is now its **only** caller. `_refuse_unreachable` is the shared first arm; reuse it.
- `open_ads_connection` yields a connection whose `read_symbol` and `release_handle` **send
  a `Write`** on their way, and `request` / `read_write` carry anything. The AST allowlist
  in `test_sitl_deploy.py` is scoped to `staging.py` and `deploy.py` and will **not** see a
  third module; a run executor that writes needs its own pin, and the no-write claim in
  this release's records is about those two files only.
- `write_symbol` validates nothing about JSON-typed input (`0137`). That is still `P16-G`'s.
- `SITL_RUN_TASK_NAME` is still registered under **no** task. Registering it makes
  `GET /sitl/{job_id}/result`'s `NOT_READY` branch reachable for a real row for the first
  time.
- `DEF-66` is live: a page cancel does not stop a running handler. A run that takes minutes
  will meet it exactly as the deploy watch would have.

**To `P16-I`** — the page, widened by `0138` decision 7 to include the deploy control:

- The job's `phase_text` advances with the target's state and is the live step text: one
  sentence per phase, `router` / `loading` / `stopped` / `running`, with the phase's
  progress at 0.3 / 0.5 / 0.7 / 0.9 and 1.0 on success.
- `GET /sitl/deploy/{job_id}/result` answers from the **end of staging onward**, not only
  at `succeeded`, and its `404` separates three codes. A page that polls it during the
  watch gets `status: "staged"` with the checklist and inventory already populated.
- The record's `checklist` is the same six sentences `ACTIVATE.md` carries, already
  substituted, so the page renders the data and never re-formats the template.
- All six new codes have `ERROR_HELP` sentences already; the panel needs no new prose.

**To `P16-J`** — the acceptance drill on the installed product:

- The double's CLI takes `--symbols <json>`, so a drill can declare exactly which inventory
  names should resolve and which should not; `missing` is data and a drill should exercise
  a name that is absent on purpose.
- The deploy needs `AUTOMATIONAI_PROJECTS_DIR` to resolve **inside the backend process's
  working directory** — `resolve_projects_root` refuses otherwise, and the refusal becomes
  a `StagingFailure` that names the environment variable and never a path.
- The staging folder is `<data dir>/sitl-staging/<job_id>/`, and nothing cleans it up. An
  acceptance run leaves it behind by design.
- The watch waits **fifteen minutes** by default and nothing outside a test can shorten it;
  a drill that needs it shorter must patch the module constant, which an installed product
  does not expose.

**To `P16-K`** — the first run against a real project and a real target:

- **Nine things about a real runtime remain unconfirmed** (`0138` decision 9) and this block
  changed none of them: whether *Activate Configuration* compiles implicitly; what port 851
  answers in Config mode; whether the router's listener survives the restart; what
  `ReadState` answers after an activation without autostart; the transient state order while
  loading; whether unused variables inside a linked list get symbols; whether a symbol-info
  query answers while stopped; how XAE treats a `.TcPOU` whose file name differs from its
  `Name`; and whether a list's prefix is its file name or its `Name` attribute. **This block
  chose the `Name` attribute** for both a program and a global list and pins it with a
  fixture whose file names deliberately differ — a bench measurement that disagrees is a
  finding for `P16-K` and a change to `staging.py`, not a defect here.
- The `observations` list is the shape the bench needs: one entry per **change**, each with
  the elapsed seconds, whether the target answered, its ADS state name and the sentence the
  engineer saw. A real activation's transient order is exactly what it will record.
- The generated harness block and wrapper program remain a **candidate** on the operator's
  own note. The inventory is designed so a generated harness would **add** names to it
  rather than replace it.

---

## What this record does NOT decide

- **No controller write.** The first is `P16-G`'s, and the allowlist pin in this block is
  scoped to two files.
- **No Automation Interface, no COM, no XAE process, no generated harness.** `0138`
  decisions 3 and 5; both remain candidates on `PROGRESS.md`.
- **No page work beyond the `ERROR_HELP` table.** `0138` decision 7.
- **No retention rule for `sitl-staging/`.** Deferred with the other five.
- **No fix for `DEF-66`.** Registered, unowned, and driven around here.
- **No change to the guard, the client, the pre-flight or the double.** All four are
  byte-untouched; only two tests of the guard's own module moved, and only where this
  block's own change made them false.
- **No bench fidelity claim.** What a real router does across a restart is `P16-K`'s.

---

## Standing obligations this record opens or leaves standing

1. **`sitl-staging/<job_id>/` is the sixth accumulating producer under
   `AUTOMATIONAI_DATA_DIR` with no cleanup rule.** `0038` decision 4's deferral, extended
   by `0096` decision 5, `0097` decision 5 and now `0138` decision 8. `PROGRESS.md`'s
   standing obligation reads **Six**. `0087` decision 7 keeps a seventh producer
   halt-grade.
2. **The no-controller-write pin is an ALLOWLIST scoped to two files.** Any third module in
   `backend/app/sitl/` that opens a connection is outside its reach and needs its own pin.
   Stated here because the pin looks broader than it is.
3. **`DEF-66` stays open and unowned.** Every job the page can cancel still finishes in
   seconds except a deploy watch, which cannot be cancelled from the page at all.
4. **The inventory grammar matches uppercase ST keywords only.** `PROGRESS`, `VAR`,
   `END_VAR` and the section qualifiers are matched as written; the corpus and XAE's own
   output are uppercase. A lowercase project yields an **empty** inventory rather than an
   error, which the record reports as zero names and the checklist reports as zero
   variables. A bench finding here is `P16-K`'s, and the fix is one flag on three patterns.
