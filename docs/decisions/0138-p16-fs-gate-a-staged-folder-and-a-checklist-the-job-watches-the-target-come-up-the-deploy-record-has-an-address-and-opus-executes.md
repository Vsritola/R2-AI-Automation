# 0138 — `P16-F`'s gate: a staged folder and a checklist, the job watches the target come up, the deploy record has an address, and Opus executes

- **Status:** accepted
- **Date:** 2026-09-02
- **Block:** `P16-F`, lane `L2` — **authoring only.** This session authors this record
  and `docs/plans/v2/P16-F.md`, fills the row's `spec:` field, restates the row, widens
  the `P16-I` row and re-points its dependency (decision 7), names two candidates, and
  edits nothing executable. **It stages nothing, registers no task, ticks nothing and
  closes nothing.** Execution runs in a fresh session under `0080` decision 3 — on
  **Opus 5**, by `0134` decision 5, which stands for this row (Context). `P16-F` is not
  on `run-block` §5's safety-critical list and `0128`'s row table does not mark it so,
  but it is the first row whose job talks to a controller and it opens the frozen
  envelope, so this is the block's gate record and the executing session owes an
  as-applied record — `0137`'s shape for `P16-D` — carrying the diff, the pins as they
  fired and the mutation drill.
- **Model:** Fable 5.1 (`claude-fable-5-1`) — checked **first** on entry. `0134`
  decision 5 puts brief authoring on Fable; this is that half.
- **Decided by:** the operator, at this gate, on 2026-09-02, in two rounds of plain-
  language questions with costed options and a named recommendation each. **Round one
  (four questions) came back on the recommendation at the first put**: read-only Fable
  helpers for the authoring half; the closer keeps pushing (the local-only mode is not
  engaged); the staged-folder baseline only, no Automation Interface in 4.0.0; a deploy
  refuses only an unreachable target. **Round two (three questions)**: the harness
  interface is an inventory scanned from the staged files — on the recommendation, with
  a note recorded verbatim in decision 5; **the deploy record gets its own read address
  — against the recommendation**, the operator taking the richer option (decision 6);
  and the page control belongs to `P16-I`, whose scope this record widens — on the
  recommendation (decision 7). One further determination was **stated in the gate
  message rather than put**, because two earlier records answered the identical
  question at the identical point and the operator's answers here already imply it:
  the staging folder is the **sixth** accumulating producer under the data directory,
  and the existing retention deferral is extended to it (decision 8). It was not
  objected to.
- **Helper agents:** **two, both read-only, under the standing ruling `0134` decision 5
  records — and the question was put again anyway, as decision 1.** (1) A
  `general-purpose` agent with **`model: "fable"` passed explicitly** (`0133`'s lesson:
  an agent type brings its own model) for documentation discovery: it read Beckhoff
  InfoSys, the pyads 3.6.0 constants and the `ads-client` README, ran 116 tool calls
  over twelve and a half minutes, and wrote **one** file of 430 lines, pure ASCII (byte
  census zero), into the session scratchpad — a cited fact sheet on the XAE activation
  sequence, the ADS ports and states, symbol naming and the `linkalways` pin, with
  **ten items listed as unconfirmed rather than guessed** — nine bench questions, which
  decision 9 carries, and one naming note about the router error constants that is not
  a bench finding. As at `0134` and `0136`, the model it ran on cannot be read back from
  the tooling, so this record says *requested as Fable*, not *ran on Fable*. **It wrote
  nothing in the repository**: `git status --porcelain` was empty at `163522b` before it
  started, and afterwards showed exactly the two files this session wrote by hand while
  it ran (this record and the brief), which the agent itself reported seeing appear.
  (2) **A read-only review Workflow over the two drafts**, every agent requested with
  `model: "fable"`: five reviewers with distinct lenses (frozen records, buildability in
  one session, safety and path guards, every number and fact, the envelope and the wire
  models), one merge agent, and two skeptics per merged finding — 36 agents requested,
  **27 completed and 9 skeptic runs failed on the account's session limit** part-way
  through the verify phase, so three merged findings received no vote and two received
  one. 38 raw findings merged to 15: **8 confirmed** by the skeptics, **4 refuted** with
  votes (each still yielding a wording nit that was taken), and the **3 unvoted ones
  verified by this session by hand against the code — all three real**. Every confirmed
  finding is listed with what changed in the brief's *What the review changed* section;
  the one that reached this record's substance is the cancel route (decision 6,
  `DEF-66`). The review wrote nothing: porcelain and a SHA-256 listing of the three
  drafted files were taken before it started; this record's digest was unchanged after,
  and the brief's had changed only by three edits this session made by hand while the
  review ran (a corrected read-set filename, a record citation, a placeholder name),
  which two reviewers reported seeing. Ultracode was **on** for the session and
  authorised nothing by itself; the run of put-and-declined helper answers does not
  advance, because the answer was *yes*.
- **Supersedes / amends:**
  - **Amends `0130` decision 5 by addition.** Its clause, quoted before it is amended:
    *"the deploy job's state is readable through `GET /jobs/{job_id}`, which already
    serves any job, so no second result address is owed — `GET /sitl/{job_id}/result`
    refuses a job whose type is not `sitl_run`"*. Both halves stay true: the job's
    *state* is still read through `/jobs/{job_id}`, and the run result address still
    refuses a deploy job. What is added is a **second result address for the deploy
    record** — `GET /sitl/deploy/{job_id}/result` — which `0130` said was not *owed*, not
    that it was forbidden; the operator chose to add it (decision 6).
  - **Amends `0136` decision 4's write-path table for `/sitl/deploy` only** (decision
    4): the deploy route refuses an unreachable target and no longer refuses a runtime
    that is not in `RUN`; the third refusal, `ERR_SITL_NO_EXECUTOR`, is replaced by the
    deploy on that route, exactly as `0136` said `P16-F` would. `POST /sitl/run` keeps
    all three, in the same order, until `P16-G`.
  - **Amends `0128` decision 6's row table for `P16-I`** (decision 7): the page row
    gains the deploy control and depends on `P16-F` as well as `P16-G`. No row is added,
    removed or renumbered.
  - **Extends `0038` decision 4's deferral a third time** (decision 8), on `0096`
    decision 5's and `0097` decision 5's precedent: the per-job staging folder is the
    sixth accumulating producer under `AUTOMATIONAI_DATA_DIR`, the retention rule stays
    deferred to its own row, and the count in `PROGRESS.md`'s standing obligation moves
    **5 → 6 in the block's own diff**.
  - **Answers `0134`'s open item** *"What `P16-F` deploys against"* (decision 3): the
    baseline never calls the Automation Interface, so nothing has to stand in for it;
    the watch runs against the simulated target in CI and against TwinCAT on the bench,
    and the activation itself is a test's `WriteControl` in the first case and the
    engineer's hands in the second.
  - **`0134` decision 5 stands.** Opus 5 executes; the operator did not take the per-row
    override here (it was stated as available, not put), so the escalation sentence of
    `0134` decision 5 point 4 applies to this block's halts.
  - **Does not touch** `0132` (the entry, the guard, the store), `0136` decisions 1–3 and
    5 (the client, the entry's `host`, strict `port`), or `0135` (the double). The
    deploy takes the capability the guard returns, uses the client and the pre-flight as
    they are, and constructs nothing of its own on the wire.

---

## Context — measured this session at `163522b`, not carried from `0136` or `0137`

**The row.** `P16-F | todo | L2 | dep:P16-D | spec:- | proof:- | Staged deploy with
guided activation — blueprint D7, TwinCAT Automation Interface`. `P16-D` is `done`
(record `0137`, run `33649711194` success); the tree is clean; local `HEAD` is one
commit ahead of `origin/main` — `P16-D`'s RC-4 verdict commit, designed to ride out on
the next push.

**The product spec, in its own words.** `BLUEPRINT_V2_5.md` §9.3 says only *"staged
deploy with guided activation (D7)"* and its D-table row reads *"Staged deploy + guided
activation | TwinCAT Automation Interface | Not reached"*. The requirement it points at
is unchanged from V2.4, whose §9.3 carries the full sentence and settles the shape:

> *"Deployment path (new in V2.1, Decision D7): baseline is staged deploy — the tool
> writes the generated POU and a test-harness variable interface into a staging folder
> and walks the user through activating the pre-built simulation project (guided
> checklist); ADS/OPC-UA then drives only the declared harness variables. Optional
> upgrade: automated activation via the TwinCAT Automation Interface. Fully automated
> online-change is explicitly out of scope for v1."* (`BLUEPRINT_V2_4.md:146`)

So the **baseline** is a staging folder plus a checklist, the Automation Interface is
an **optional upgrade**, and the D-table's "Alternative" column names the upgrade, not
the baseline. §10's *"User-gated actions"* rule — *no agent may autonomously trigger
SITL writes; those always require an explicit user action in the UI* — is satisfied by
construction under the baseline: the product writes files into its own data directory
and reads the target; the engineer performs the activation.

**The route as it stands** (`backend/app/routes/sitl.py`, `0136` decision 4 as
applied). `POST /sitl/deploy` validates `SitlDeployRequest` (`project`, `target_id`,
both required, `extra="forbid"`), calls `require_simulation_target`, runs the pre-flight
in the thread pool, and raises `_refuse_after_preflight(report, "no staged-deploy path
to hand it to (P16-F)")` — three refusals in a fixed order, the third being
`ERR_SITL_NO_EXECUTOR`. The helper has **three** occurrences in the module (the
definition and two call sites), and `test_sitl_ads_client.py` pins the literal
`"(P16-F)"` in the deploy refusal's message. `test_routes_no_job_row_is_created_by_any_
of_the_three` asserts that no route creates a job row; after this block the deploy
route creates exactly one, so that pin is re-aimed by name. The `200` declares `Job`
and is *"declared and unreachable until `P16-F`"* (`0131` decision 4); this block is
where it becomes reachable, and `test_sitl_deploy_declares_a_job_at_200_and_keeps_the_
200` does not move.

**The job machinery.** `backend/app/executor.py`: `TaskRegistry.register(name, handler,
job_class, payload_model)`; six registrations in `main.py` (`ingest` WRITE; `generate`,
`dummy`, `verify`, `requirements_extract`, `requirements_formalize` READ); a handler is
`Callable[[JobContext, Any], Awaitable[str | None]]` whose return becomes the row's
`result_ref`; `JobContext` offers `job_id` and `attempt` as properties and
`checkpoint()` (raises `JobCancelled`) and `report_progress(progress, phase_text)` as
methods; an `ExecutorError` subclass carries a class-level `code` that `run()` records
on the row's `error`; **`POST /jobs/{job_id}/cancel` writes `state="cancelled"` onto the
row directly and never calls `JobExecutor.request_cancel`** — `request_cancel` has no
caller outside the executor — so a running handler never sees a route cancel, its
`checkpoint()` never raises, and its terminal transition is dropped silently when it
finishes under a row that already says cancelled (decision 6, `DEF-66`); the proof that a
cancel lands through `checkpoint()` is `test_executor_queue.py`'s, through
`request_cancel`, not the route's; `MAX_CONCURRENT_WRITE_JOBS = 1`,
`DEFAULT_MAX_CONCURRENT_READ_JOBS = 2`, `LEASE_DURATION_SECONDS = 300` renewed every
`60`. No task name containing `sitl` is registered; the literal `sitl_deploy` appears
nowhere under `backend/` or `contracts/`. `SITL_RUN_TASK_NAME = "sitl_run"` exists in
the route module for the result address's type check.

**What the graph knows about variables.** `backend/app/parsers/st_parser.py` records a
POU's declarations as `attrs["vars"]` entries carrying the variable **name only**
(`_extract_vars`: `"text": m.group(1)`), and stamps `NodeKind.POU` for both `PROGRAM`
and `FUNCTION_BLOCK` — the keyword is not stored. So the store cannot say which
variables are addressable at program scope, nor with what type. The containers can:
every `.TcPOU` under `testdata/` carries `<POU Name="…"><Declaration><![CDATA[PROGRAM
… VAR … END_VAR]]>` (112 files) and every `.TcGVL` carries `<GVL Name="…"><Declaration>
<![CDATA[VAR_GLOBAL … END_VAR]]>` (18 files). `mask_comments_and_strings` is public
(`st_parser.py:190`) for exactly one named consumer and is the masker to reuse.

**The project name the body carries.** `CONTEXT.md` — *"project — three different things
wear this name"* — and `0131`'s schema description: the deploy body's `project` is the
**PLC project the parser stamped** (sense 3, `PlantLine_PLC` on the bundled corpus),
*"what every query filters on"*. `check_project_is_indexed(store, project)` in
`backend/app/apply.py` refuses a name no indexed container carries and names the ones
that would work; `routes/generate.py:739` already calls it through `get_graph_store()`.
A stored container path is resolved to a readable file only through
`resolve_readable_source(node_file, projects_root)` (`backend/app/context/sources.py`,
**safety-critical**, `0030` decision 1), and a stored path becomes a file *name* only
through `workspace_name(file)` (`0033` decision 2.1: *derived, never joined*).

**The data directory's producers.** `PROGRESS.md`'s standing obligation reads
*"**Five** producers now write under `AUTOMATIONAI_DATA_DIR` with no cleanup rule"*
(`generated/`, `apply/`, `backups/<job_id>/`, `verification/<job_id>.json`,
`repair/<job_id>.json`); `backend/app/repair/store.py` calls itself *"the FIFTH
accumulating producer"*. `0087` decision 7 makes a new accumulating producer
**halt-grade**; `0096` decision 5 and `0097` decision 5 are the two records that
answered it at a gate so the executing session did not halt.

**The envelope's counters.** 31 paths; the `/sitl` path pin holds four; `ALL_SCHEMA_FILES`
27; the generated-pair tuple 14; `SitlPreflightReport` is held whole with its `$defs`
by a both-direction pin (`0132` decision 6's local form); the two SITL posts' `400`
descriptions are byte-equal and `test_both_sitl_write_routes_declare_the_refusal_they_
produce` asserts `deploy_400 == run_400`; the `ERROR_HELP` census reads **68** and its
collector reads every quoted `ERR_` literal under `backend/app/` — a job's failure code
counts exactly as a route's refusal does.

**CI and endings.** The suite runs whole on `ubuntu-latest` and `windows-latest`, Python
3.11, no TwinCAT; every file this block edits is stored `i/lf`; in the authoring
checkout `routes/sitl.py` and `test_envelope_freeze.py` are CRLF and the rest LF
(`DEF-65`: a test may not assert what a checkout does to a file).

**The double.** `SimulatedAdsTarget(ams_net_id, ads_port, symbols=SymbolTable())`
starts in `RUN`, moves state through `WriteControl` over the wire, and answers
`ReadWrite 0xF009` for a declared name and `0x710` for an unknown one; its CLI takes
`--symbols <json>`. A test therefore declares the inventory it wants resolved and
drives `STOP → RUN` exactly as an engineer's activation would be observed.

---

## Decision 1 — read-only Fable helpers for the authoring half

Put as the first question, on the rule of 2026-09-01 (`0132`'s header amendment) that
the question is put every session whatever a setting says. **Answer: "Read-only Fable
helpers (Recommended)"** — two uses were named in the option and both are what ran: a
documentation-discovery agent on the TwinCAT activation sequence and the symbol-table
facts the watch depends on, and a read-only review of the drafted brief and this
record. Neither writes; the disclosure is in the header. The run of put-and-declined
helper answers does **not** advance — the question was put and answered *yes* — and
stands where `0097` left it.

## Decision 2 — the closer keeps pushing; the local-only mode is not engaged

The operator's line of this morning, verbatim, sent while `P16-D`'s second close was
already watching CI: *"Don't bother backing up to github, let's keep it local"*. Put
back at this gate as a question, because in this repository a push is not a backup: it
is what runs the suite on a Linux runner and a Windows runner, and `P16-D`'s push 1 went
red on the Windows runner for a defect this machine could not see (`DEF-65`). The
backup mechanism is `scripts/local-backup.ps1`, unchanged since `0019`.

**Answer: "Keep pushing through the closer (Recommended)".** Consequences:
`close-block.ps1` stays in `PUSH` mode (`docs/verification/GITHUB_PAUSED.md` is absent
and stays absent); `P16-F`'s close pushes once, watches once, and its board proof cites
that run; `P16-D`'s unpushed verdict commit and this record's commit ride out on that
push; RC-1…RC-4 bind unchanged. The option not taken — engaging `0019`/`0095`'s
`LOCAL-ONLY` marker by record — is recorded here so the next session does not re-derive
it: it costs the two-OS cross-check, and only the operator can resume pushes once it is
engaged (`0095` decision 7).

## Decision 3 — the staged-folder baseline only; the Automation Interface is a candidate, not this release's

**Answer: "Baseline only (Recommended)".** The product writes the staged files and a
numbered checklist; the engineer performs the activation in TwinCAT XAE by hand; the
product watches the target come up and confirms it. Nothing in 4.0.0 calls the TwinCAT
Automation Interface — a Windows-only COM hook into the development environment that
needs that environment installed and that neither CI runner nor the acceptance drill's
machine has.

**This answers `0134`'s open item.** `0134`'s *Not decided here* said *"this double cannot
stand in for it, and `P16-F`'s brief must say what does."* Nothing stands in for the
Automation Interface because the baseline never calls it. What the double stands in for
is the **target**: the watch (decision 6) is read-only ADS — the pre-flight's four
steps, then a symbol probe — and the double answers both. In CI the activation is a
test's `WriteControl STOP → RUN`; on the bench (`P16-K`) it is the engineer following
the checklist, and the watch's transitions there are a finding to record.

**The candidate is named** in `PROGRESS.md`'s *Candidates* section so its absence is not
read as an oversight: *automated activation through the TwinCAT Automation Interface,
on the engineer's explicit click, when the development environment is present* — the
upgrade V2.4 §9.3 calls optional. Its first real test would be a bench pass, which is
the reason it is not this release's.

## Decision 4 — a deploy refuses only an unreachable target

**Answer: "Refuse only an unreachable target (Recommended)".** The write-path table for
`POST /sitl/deploy` becomes, after the guard's two refusals and a third this block adds:

| The check, in order | `POST /sitl/deploy` answers |
|---|---|
| `require_simulation_target` | `400` `ERR_SITL_NO_TARGET_REGISTERED` / `ERR_SITL_TARGET_NOT_REGISTERED` — unchanged |
| `check_project_is_indexed` | `400` **`ERR_SITL_PROJECT_NOT_INDEXED`** — the body's `project` names no indexed container; the message names the ones that would work (the function's own wording), and the network is not touched |
| the pre-flight: not `reachable` | `400` `ERR_SITL_TARGET_UNREACHABLE`, `detail` = the report — unchanged |
| the pre-flight: `reachable`, any state | **the deploy is submitted** and the route answers `200` with the `Job` |

**Why the project check sits between the guard and the pre-flight.** The guard is
default-deny and runs first on every controller path (`0132`); the project probe is one
store query and cannot touch a controller; the pre-flight opens a socket. A request
that names a project the store does not hold should be refused before the product
speaks to a target on its behalf. `POST /sitl/run` is **untouched**: guard, pre-flight,
three refusals in `0136`'s order, `ERR_SITL_NO_EXECUTOR` last, until `P16-G`.

**Why `NOT_RUNNING` is relaxed here and not on the run route.** Activating a
configuration is what brings the runtime up; a runtime in `STOP` is the ordinary state
*before* a deploy. (A system in Config mode answers nothing at the PLC port and is
refused at the route as *unreachable* by the table above — the engineer loads a runtime
first; the watch's *loading* phase exists for the restart the activation itself causes
mid-job, not for the state at the door.) A run, by contrast, writes and reads a running
program and has nothing to do against a stopped one. `0136` decision 4 said in terms that this record may relax it
for a deploy; it does, for the deploy alone.

**The watch tolerates what the route refuses.** The route refuses an unreachable target
so a wrong address or a missing route is caught before anything is staged. The *job*,
once running, treats unreachability as a phase rather than a failure: TwinCAT's restart
into Run Mode may drop and re-raise the router (no page read says what the listener does
across the restart — a bench finding, decision 9), and the PLC port answers nothing
while the system is in `CONFIG` mode (confirmed only from a third-party client's
documentation, likewise a finding), so the watch keeps polling until the deadline
(decision 6).

## Decision 5 — the harness interface is an inventory scanned from the staged files; a generated harness is a candidate

**The operator's answer, verbatim:** *"Inventory scanned from staged files, with a note
that generated harness block and wrapper program might be needed later since im not
sure about that."*

**Resolution.** The deploy job reads each staged `PROGRAM` and each staged global
variable list and writes every variable it declares — qualified name, declared type
text, scope, declaring container — into the manifest beside the files. After
activation it asks the running target, by name, which of those it knows, and records
the two sets: **resolved** and **missing**. That manifest is V2.4's *"test-harness
variable interface"* in its declared form: a written-down list of what a later run may
drive. The scan is:

- **Sources.** The staged copies, not the store (Context: the store holds names without
  types or scope). Each container is parsed as XML; a `<POU>` whose masked declaration
  opens with `PROGRAM <name>` contributes `<name>.<var>` for every variable in its
  `VAR`, `VAR_INPUT`, `VAR_OUTPUT` and `VAR_IN_OUT` sections (with `RETAIN`,
  `PERSISTENT` and `CONSTANT` qualifiers accepted; `VAR_TEMP` and `VAR_EXTERNAL`
  skipped, because neither is addressable from outside); a `<GVL>` contributes
  `<GvlName>.<var>` for every variable in its `VAR_GLOBAL` sections, `<GvlName>` being
  the container's `Name` attribute. `FUNCTION_BLOCK`, `FUNCTION`, `METHOD`, `PROPERTY`
  and data types contribute nothing: their variables are reachable only through an
  instance, and an instance is itself one entry of the program that declares it.
- **Grammar.** Comments and strings masked first through the parser's public
  `mask_comments_and_strings`; then one declaration per `;`: `name [, name…] [AT %addr]
  : type [:= initial] ;` — the names split on commas, the type being the text between
  the colon and the initialiser or the semicolon with internal whitespace collapsed,
  an `AT` address kept beside the entry. An `ARRAY[…] OF …`, a `STRING(n)`, a `STRUCT`
  type or a function-block type is one entry with its declared type text; nothing is
  expanded.
- **What the probe means.** A name the running target does not know is recorded as
  missing, not treated as a failure: a global variable list the project never
  references is not compiled and loaded unless it carries `{attribute 'linkalways'}`
  (Beckhoff's own words, *always compiled and loaded* — an object-level pin on a POU or
  a whole list); whether an unused variable *inside* a linked list receives a symbol at
  all is unconfirmed from any primary source read, and decision 9 hands it to the
  bench; and a program the engineer did not include in the simulation project has no
  symbols at all. Each is a fact about the activated project that the engineer needs to
  see, and none is something the tool can fix. The job **succeeds** when the runtime is
  `RUN` and the probe has run; the sets are the result.

**The candidate, and why it is kept rather than dropped.** The operator is not sure the
inventory is enough, and said so. The alternative V2.4 §9.3 literally describes — the
tool generating a global variable list and a wrapper program that copies harness
variables in and out of the block under test each cycle — is named in `PROGRESS.md`'s
*Candidates* with that sentence quoted, so that the first run against a real project
(`P16-K`) can answer it with a measurement rather than a memory. The inventory is
designed so a generated harness would *add* names to it, not replace it.

**What this hands `P16-G`, and it is binding by the option's own words.** The chosen
option read *"The run block then refuses a test step that names a variable outside that
inventory."* That sentence is now `P16-G`'s obligation: a run refuses a case whose
`var` is outside the **resolved** inventory of the deploy it is bound to. *How* a run
finds that deploy — an optional `deploy_job_id` on the run body is an addition to a
frozen body, not a change; the most recent verified manifest for the target is the
other shape — is `P16-G`'s record's to decide, and this record does not pre-answer it.

## Decision 6 — guidance is a checklist file plus live step text on the job, **and** the deploy record has its own address

**Answer: "Also add a read address for the deploy record"** — the second option,
against the recommendation. The recommended option's content is kept whole and the
address is added on top.

**The staging folder.** `<data dir>/sitl-staging/<job_id>/` holds `containers/` (the
project's `.TcPOU`, `.TcDUT` and `.TcGVL` files, byte-for-byte, under their own base
names — see the naming rule below), `MANIFEST.json` (the deploy record, decision 6's
model, written when staging completes and rewritten when the watch concludes) and
`ACTIVATE.md` (the numbered checklist, pure ASCII, generated from a fixed template
with the target's values filled in). The `result_ref` is `ref://sitl-deploy/<job_id>`,
the form every producer uses.

**The naming rule, fixed here and not in flight.** A staged file is named by the
container's **base name** — what XAE expects to see, because a `.TcPOU` whose file name
differs from the object inside is not something to hand an engineer — and, only when
two containers in one staging set share a base name, by `workspace_name(file)`'s
digest-derived flat form for both, the manifest carrying the stored path beside every
name. The rule never joins a stored path's segments (`0033` decision 2.1), so no second
containment check exists and none is needed (`0033` decision 6). The bytes are read
through `resolve_readable_source` only.

**The checklist.** Six numbered steps with the target's Net ID, port and host, the
staged folder and the staged names filled in, using the command names Beckhoff InfoSys
gives them (read by the helper of decision 1): open the simulation project for that
target in TwinCAT XAE and select it as the target system (*Choose Target System*); add
or replace the staged files in the PLC project; build the PLC project (*Build PLC
project* — whether *Activate Configuration* compiles implicitly is not documented on any
page read, so the step stays explicit); *Activate Configuration*, confirming *Restart
TwinCAT system in Run mode* when asked; when *Autostart boot project* is not set,
*Login* (confirming that the program is loaded) and *Start*; return to the tool, which
is watching and will say when the runtime is running and which inventory names it can
see. The template is pinned by a test that renders it and asserts its bytes are ASCII
and its placeholders are all filled; the brief carries the six sentences.

**The watch.** After staging, the job polls the target through `run_preflight` — the
four read-only steps `P16-D` shipped, unchanged — every `ACTIVATION_POLL_S = 2.0`
seconds for up to `ACTIVATION_DEADLINE_S = 900.0` seconds (**fifteen minutes**, the
figure the option carried and therefore binding), calling `checkpoint()` between polls
so a cancel requested through the executor lands within one interval. Each poll is
classified from the report and the job's `phase_text` says which step the engineer is
on: *connect* or *register* failed — *waiting for TwinCAT's router at host:port
(restarting, or not yet started)*; *device_info* failed with `0x6`, or *state* failed
after the device answered — *the PLC runtime is not loaded at port N: activation in
progress, or the system is in Config mode*; state not `RUN` — *the runtime is loaded and
in STATE: log in and start it*; `RUN` — *running; checking the inventory*. An
observation is appended to the record **only when the classification changes**, with
the elapsed seconds, so the record shows the transitions and not two hundred identical
polls. On `RUN` the job obtains the capability from the guard once more, opens one
connection, asks `symbol_info` for every inventory name (an `AdsError 0x710` is
*missing*; any other refusal is recorded as the name's detail and counted missing),
writes the manifest with `status: verified`, and returns the ref. Past the deadline it
writes `status: timed_out` and fails typed with `ERR_SITL_ACTIVATION_TIMEOUT`, the
message naming the last classification seen. A cancel leaves the manifest at `staged`;
the row is the authority for `cancelled`. **The only connection method the deploy
package calls is `symbol_info`** — a `ReadWrite` whose semantics are a read — and an
**allowlist** AST pin holds it: any other attribute called on the connection fails by
node, because `read_symbol` and `release_handle` send a `Write` on their way and
`request` / `read_write` can send anything (the review found the first draft's denylist
of four write names did not hold what it claimed). So this block's job reads the
controller and writes nothing to it; the first controller write stays `P16-G`'s.

**Cancel, and `DEF-66`.** The watch stops when `checkpoint()` raises, which happens only
when `cancel_requested` is set on the row — and the only thing that sets it is
`JobExecutor.request_cancel`. The review found that **`POST /jobs/{job_id}/cancel` does
not call it**: the route writes `state="cancelled"` straight onto the row (the shape it
has had since `0011`, when no executor existed), so for a *running* job the handler
never learns, keeps running to its own end, and its terminal transition is then dropped
silently — for a deploy, up to fifteen minutes of polling under a row that already says
cancelled. That is `DEF-63`'s sibling shape — a route going around the executor — and it
is **registered as `DEF-66`, open and unowned, with a candidate row**, not fixed here:
`routes/jobs.py` and its pins are forbidden to this block, and the fix belongs to the
job machinery, not to the deploy. Consequences stated rather than hidden: (a) the
brief's cancel test drives `job_executor.request_cancel`, the executor's own API, which
is what the route will call once `DEF-66` is fixed; (b) until then the page's Cancel
marks a deploy cancelled and does not stop its watch — `P16-I` is told so (decision 9);
(c) the checklist's *can be cancelled* is true of the job and will be true of the page
when `DEF-66` closes.

**Why the lease survives a fifteen-minute job.** `LEASE_DURATION_SECONDS` is 300 and the
executor renews every 60 while the handler runs; a job that outlives one lease period
is the shape the renewal loop exists for, and `test_executor_queue.py` proves a cancel
lands through `checkpoint()` via `request_cancel`. The task is **READ** class on
`generate`'s recorded reasoning — it reads the store through the frozen `query`, writes
nothing to it, and giving it WRITE would hold an ingest for fifteen minutes. **A guard
refusal inside the task** — the target de-registered between the route and the lease,
or between staging and the probe — is re-raised as a typed failure carrying the
guard's own code, so `/jobs/{job_id}` shows `ERR_SITL_TARGET_NOT_REGISTERED` and not a
generic failure; no new literal is minted for it.

**The address.** `GET /sitl/deploy/{job_id}/result` → `SitlDeployResult` at `200`, in
`/generate/{job_id}/result`'s shape key for key (`summary`, `parameters`, `responses`;
`401`, `404`, `500` as `ErrorEnvelope`), the fourth instance of a settled pattern. Its
`404` separates three situations by code, on `GET /verify/{job_id}/result`'s and the run
result address's precedent: **`ERR_SITL_DEPLOY_JOB_NOT_FOUND`** (no such job, or a job
whose type is not `sitl_deploy` — a run job's id does not work here);
**`ERR_SITL_DEPLOY_RESULT_NOT_READY`** (the job exists and staging has not written the
manifest yet, or failed before it did); **`ERR_SITL_DEPLOY_RESULT_UNREADABLE`** (the
manifest is on disk and is not a readable document — `P15R-G`'s
`ERR_VERIFY_REPORT_UNREADABLE` shape, so a torn file is refused by name and not by a
`500`). **The address answers while the job is still running**: the manifest is written
at the end of staging with `status: staged`, which is what lets a page render the
checklist and the inventory during the watch — the reason the operator chose the
address. The path is derived from the job id and never caller-supplied.

**The record's model**, generated into `contracts/schemas/SitlDeployResult.schema.json`
with its `$defs` and held whole by a both-direction pin (`0132` decision 6's local form,
as `SitlPreflightReport` is):

```
SitlDeployStagedFile   name, file, sha256, size_bytes
SitlDeployVariable     name, type, scope ("program" | "global"), file
SitlDeployStep         number, text
SitlDeployObservation  elapsed_s, reachable, ads_state_name | null, detail
SitlDeployResult       job_id, project, target_id, ams_net_id, port, host, staging_dir,
                       files[], inventory[], checklist[], status ("staged" | "verified" |
                       "timed_out"), observations[], resolved[], missing[],
                       device_name | null, device_version | null, deadline_s,
                       verified_after_s | null
```

Every object closed (`extra="forbid"`, `additionalProperties: false`), every model
frozen, every field required, the nullables spelled as such.

**This is the fourth opening of the frozen envelope this release**, under this record,
by addition only (`0128` decision 3), and the executing session prints every counter
with both sides: paths **31 → 32**; the `/sitl` path pin **four → five** (the new path
sorts second, between `/sitl/deploy` and `/sitl/preflight`); `ALL_SCHEMA_FILES`
**27 → 28**; the generated-pair tuple **does not move** (the record has nested models,
so it is held whole, not by the flat-schema tuple); `with_body` and `with_422` do not
move (a `GET` with no body); `test_declared_status_codes_are_exactly_the_0027_set` does
not fire (`200`/`401`/`404`/`500` are all in its set — checked, not assumed); the two
SITL posts' `400` descriptions **diverge** — deploy's names the guard's two codes, the
project code and `UNREACHABLE`; run's keeps all five — and `test_both_sitl_write_routes_
declare_the_refusal_they_produce` is re-aimed to say so, its `deploy_400 == run_400`
assertion being the one this block deliberately breaks; `components.schemas` gains
`SitlDeployResult` as a sibling-file `$ref`; served equals frozen in both directions
after the change; `API_VERSION` does not move. The `ERROR_HELP` census moves **68 → 74**
in `0042` decision 3's order — the six sentences in, the two existing sentences that
say the tool cannot deploy re-trued, then the number.

## Decision 7 — the page control is `P16-I`'s; its row widens and gains a dependency

**Answer: "Widen the page block by record (Recommended)".** `P16-F` ships the backend
and the `ERROR_HELP` sentences only, exactly as `P16-D` did. The `P16-I` row now reads,
beside the panel and the results view: *the deploy control — a Deploy button beside the
connection test, the job's step text as it advances, the staging folder, and the deploy
record rendered from its address (checklist, inventory, resolved and missing)*; its
dependency becomes `dep:P16-G,P16-F`. `P16-J`'s acceptance drill already depends on
`P16-I`, so the drill is not delayed by this; no other row moves. The re-point is the
half of a widening that is easy to forget (`0101` decision 6's lesson), so it is a
board edit in this commit and an exit criterion of nothing.

## Decision 8 — the staging folder is the sixth accumulating producer; the deferral is extended, and the count moves in the block's diff

Stated in the gate message rather than put: `0096` decision 5 and `0097` decision 5 each
answered this exact question at a gate, for the same reason, and the operator's answers
here already imply a per-job folder (a checklist and a record that a page reads *by job
id*). It was not objected to.

**Resolution.** `sitl-staging/<job_id>/` is the **sixth** accumulating producer under
`AUTOMATIONAI_DATA_DIR`. `0038` decision 4's deferral is extended to it: no retention
rule is written here, the reasoning being unchanged — *a cleanup rule is itself a
deletion feature* — and the rule stays owed to its own row. The self-overwriting shape
`0087` decision 7 prefers was considered and **not taken**, for the reason the standing
obligation already records: an older job's `result_ref` would resolve to a *different*
job's files, the *row that lies* `0032` decision 1 exists to prevent. **What is larger
this time is said out loud**: the earlier producers add small text files; this one adds
a copy of every PLC container in the project per deploy — on the bundled corpus a few
hundred kilobytes, on a real project more. The executing session moves the count
**5 → 6** in `PROGRESS.md`'s standing obligation in the block's own diff, the module's
docstring says *SIXTH* the way `verification/store.py` and `repair/store.py` say theirs,
and the evidence prints the staged bytes for the corpus so the growth is a number.

## Decision 9 — what this record hands the rows that follow, as facts

- **To `P16-G`:** the inventory and its two sets (`resolved`, `missing`), read from the
  manifest at `ref://sitl-deploy/<job_id>` or through the address; the obligation of
  decision 5 (a run refuses a case naming a variable outside the resolved inventory)
  with the binding mechanism left to its record; `SITL_DEPLOY_TASK_NAME = "sitl_deploy"`
  and `sitl.register_executor` bound in `main.py`, so the run task's registration joins
  an existing pattern in the same module; the write-path helper split — a shared
  *unreachable* refusal and a run-only *not running / no executor* tail — so replacing
  `ERR_SITL_NO_EXECUTOR` on the run route touches one call site.
- **To `P16-I`:** the deploy control (decision 7); the address and the record's fields to
  render; `phase_text` as the one-line step during the watch; the three `404` codes and
  the project refusal, each with an `ERROR_HELP` sentence already in place; and
  **`DEF-66`** — until it is fixed, the page's Cancel on a running deploy marks the row
  and does not stop the watch, so the control should say so or the row should be fixed
  first.
- **To `P16-J`:** the double's `--symbols <json>` option declares the inventory names a
  drill wants resolved; a double constructed without them answers `verified` with every
  name missing, which is a true statement about a target that runs none of the project's
  code and is the expected reading on the installed product against the double.
- **To `P16-K`:** the checklist is the scripted activation step; the watch's transitions
  on a real runtime are the bench findings to record, beside the two `0136` decision 6
  names — and specifically the nine questions the helper of decision 1 could not settle
  from a primary source, which are bench findings by construction: whether *Activate
  Configuration* compiles the PLC project implicitly; what port 851 answers while the
  system is in Config mode (router error `0x6`, silence, or a state); whether the
  router's TCP listener survives the restart into Run mode; what `ReadState` answers
  after an activation without *Autostart boot project*; the transient state order while
  the runtime loads (`INIT`, `START`, then `RUN`, or not); whether unused variables
  inside a linked list receive symbols; whether the symbol-info query is answered while
  logged in but stopped; how XAE treats a `.TcPOU` whose file name differs from its
  `Name` attribute (the staging rule keeps them equal precisely so this never has to be
  known); and whether a list's symbol prefix comes from its file name or its `Name`
  attribute (the scan uses the attribute; the manifest carries both names).

## Consequences

- `PROGRESS.md`: the `P16-F` row carries its `spec:` pointer and this record's
  determinations; the `P16-I` row is widened and re-pointed; two candidates are named.
- The frozen envelope will open a fourth time at 4.0.0, at `P16-F`, by addition only.
- The first job in the product that talks to a controller is a job that **only reads**
  it; the first controller write remains `P16-G`'s, behind the same guard, and the AST
  pin over the deploy package is the tripwire until then.
- `docs/verification/GITHUB_PAUSED.md` stays absent; the next close pushes, and carries
  `P16-D`'s verdict commit and this record out.
- **`DEF-66` is registered** in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and named as a
  candidate in `PROGRESS.md`: the cancel route bypasses `request_cancel`, so a running
  job is never told. Found by this gate's review, owned by nobody yet, and not this
  block's diff.

## Not decided here

- **`DEF-66`'s fix.** A candidate row; `routes/jobs.py` and `test_jobs.py` are forbidden
  to `P16-F`, and the fix is one line in the route (call `request_cancel` and return the
  row) plus its pins, best taken with `P15B-08`'s check-then-act finding on the same
  function.

- **The automated activation through the Automation Interface.** A candidate (decision
  3); a later release's record, after a bench pass has shown what the manual step costs.
- **A generated harness block and wrapper program.** A candidate (decision 5), kept on
  the operator's own uncertainty; answered by a measurement at `P16-K`, not before.
- **How a run is bound to a deploy.** `P16-G`'s record (decision 5).
- **Retention of `sitl-staging/`.** Deferred with the other five (decision 8).
- **Staging anything but the three container kinds** — `.plcproj`, `.tsproj`, solution
  files, libraries. The engineer's pre-built simulation project supplies them.
- **Function-block-scope variables in the inventory.** An instance is one entry; its
  members are reachable through it and a later record may expand them if a run needs
  to.
- **`P16-K`'s model.** Its own gate's, as `0134` and `0136` both say.
- **`0085` decision 2's context-reset precondition after `P16-F`:** no `P16-G` or `P16-I`
  brief exists, so the boundary after the executing session is a fresh process, not a
  reset.

## Standing obligations this record opens or leaves standing

1. **The executing session runs on Opus 5** (`0134` decision 5), checks and records its
   model first, re-runs every brief fact with `precheck.py` before the first edit, drills
   every new pin, and closes through `close-block.ps1` in `PUSH` mode — the push that
   carries `163522b` and this record out. A halt after two exhausted fix attempts
   carries *"recommend elevation to Fable 5"* (`0134` decision 5 point 4).
2. **The executing session owes record `0139`** in `0137`'s as-applied shape: the diff,
   the envelope arithmetic with both sides, the pins as they fired, the drill, and the
   hand-offs to `P16-G`, `P16-I`, `P16-J` and `P16-K` restated with what then exists.
3. **The producer count moves 5 → 6** in `PROGRESS.md`'s standing obligation in the
   block's own diff (decision 8), with this record cited beside `0096` and `0097`.
4. **`P16-G`'s brief, when authored, cites decision 5's obligation and decision 9's
   hand-off**; `P16-I`'s cites decision 7 and the address; `P16-J`'s carries the
   `--symbols` fact; `P16-K`'s carries the checklist as its scripted activation step and
   the watch's transitions as findings.
5. **The helper disclosure in this header is true of what ran**, and the review's
   findings that changed the brief are listed in the brief's own *What the review
   changed* section before the commit that carries both.
