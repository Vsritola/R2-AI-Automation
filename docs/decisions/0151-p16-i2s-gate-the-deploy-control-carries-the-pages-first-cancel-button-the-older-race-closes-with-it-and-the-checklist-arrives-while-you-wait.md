# 0151 — `P16-I2`'s gate: the deploy control carries the page's first Cancel button, the older race closes with it, and the checklist arrives while you wait

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I2`, lane `L2` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-I2.md`, fills the `P16-I2` row's `spec:` field, and discharges `0146`
  standing obligation 1 by re-owning `DEF-66` in `MILESTONE_2_MASTER_OUTLINE.md` §1.3.
  **It stages no product change, ticks nothing and closes nothing.** Execution runs in a
  fresh session under `0080` decision 3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit is exhausted, so this authoring half ran on Opus under the same
  per-row override taken at `P16-D` (`0136` decision 1) and again at `P16-E`, `P16-G`,
  `P16-I` and `P16-H`. **The deviation is named rather than absorbed**, and it was put as a
  question at this gate rather than inferred from the precedent; the answer was *"author on
  Opus, deviation named"*, over waiting for Fable credit and over scheduling a later Fable
  review of the brief.
- **Decided by:** the operator, at this gate, on 2026-09-04, in **two rounds — four
  questions, then three** — of plain-language questions with costed options and a named
  recommendation each. **All seven came back on the recommendation.** Two of the three in
  the second round are recorded in the *Model* and *Helpers* lines and in decision 6 rather
  than as numbered decisions.
- **Helpers:** **none.** The question was put at the gate, as `feedback-operator-works-solo`
  and `0134` decision 5's read-only-helper clause both require, and answered *solo* — the
  **63rd** consecutive put-and-declined answer. Ultracode was on for this session and does
  **not** carry that answer; the operator's standing instruction outranks it, which is why
  the question was put rather than inferred. The alternative offered was a read-only second
  sweep of the page tests for further count pins, declined because the sweep in *Context*
  below had already been run.
- **The streak count was wrong when this record was first committed, and is corrected here
  rather than quietly.** This line and the question put to the operator both said *62nd*.
  Re-derived afterwards from the records themselves rather than from memory: `0146` is the
  **59th**, the `P16-I` execution halt the 60th, `0148` the **61st**, and `0150` the
  **62nd** — while `0149` is **not** a put at all and does not advance the run, because
  that session's prompt opened with *"no helpers"* and the prompt-settles-it form applies.
  `0149`'s Helpers line made this exact off-by-one and was corrected in its own amendment
  commit (`1bb8e81`); making it again one gate later is why the derivation is written out
  above instead of the number alone. **The answer is unaffected** — *solo* was chosen on
  its merits, not on the ordinal.
- **Supersedes / amends:** nothing frozen. It **corrects a factual premise in `0146`
  decision 4** — see decision 1 — without disturbing that decision's answer. It
  **discharges** `0146` standing obligation 1 and `0146`'s *"whether `DEF-66`'s fix should
  also take `P15B-08`'s check-then-act finding"* question, which that record explicitly
  deferred to this one. It **leaves standing** every obligation `0145`, `0146`, `0149` and
  `0150` opened, in so far as they do not concern the deploy control.

---

## Context — measured this session at `78d616a`, not carried from `0146` or `0139`

`P16-I2` is the second of the three rows `0146` decision 1 split `P16-I` into. `P16-I` is
`done`: the sixth section `<section id="simulate">` is served, the registered-target panel
and the connection test are inside it, and `0148` bounded the apply pin that the sixth
section had collided with. This row draws the **deploy control** below the setup panel.

**Every address this row needs is served and behind the token.** `POST /sitl/deploy`
answers a `JobModel` at `200` (`routes/sitl.py:751`); `GET /sitl/deploy/{job_id}/result`
answers a `SitlDeployResult` from the **end of staging onward** (`:814`, `0138` decision 6);
`POST /jobs/{job_id}/cancel` answers a `JobModel` (`routes/jobs.py:137`). All three
`ERR_SITL_DEPLOY_*` codes already carry `ERROR_HELP` sentences (`app.js:763`, `:767`,
`:772`). **So this row opens no route and coins no error code** — the same unusual shape
`0146` named for `P16-I`, and the same consequence: the danger here is **a page that
misreports what the backend said**, not a contract or a controller write. Nothing in this
row writes to a PLC; a deploy only reads.

**The page as `P16-I` left it**, measured rather than recalled: `app.js` stands at **5,681**
lines and `index.html` at **1,974** — `P16-I` added 810 and 334 respectively, plus a
615-line `test_ui_sitl.py`. The script is still pure ES5 (**0** `const`/`let`, **0** arrow
functions, against **380** `var` statements; both absence greps exit 1, which is the passing
form). The `ERROR_HELP` census reads **113** at `test_ui_generate.py:377` — it moved from 93
to 113 at `P16-H`, so a brief carrying `0146`'s number would have been wrong. There are
**five** journey descriptors, **four** `automationai.*` browser-storage keys and **six**
`<section>` elements.

**What made this a gate rather than an execution.** Four things the standing records leave
open or leave wrong: `0146` decision 4's premise for putting `DEF-66` here is factually
false about today's page; `0146` explicitly deferred the `P15B-08` question to this record;
fixing `DEF-66` changes what a cancel *returns*, which is a product-visible behaviour change
nothing has decided; and the record address's whole reason for answering early is a page
behaviour nobody has specified.

**The pin sweep, run before the questions were put and reported here so the executing
session does not rediscover it mid-block.** A sixth journey descriptor falsifies **two count
assertions that `0146` does not mention**:

| Where | What it asserts | Why the sixth journey breaks it |
|---|---|---|
| `test_ui_sitl.py:535` | `len(re.findall(r"^var\s+\w+_JOB\s*=\s*\{", script, re.M)) == 5` | a global count, inside a test whose *name* is about the setup panel |
| `test_ui_generate.py:1907` | `len(error_ids) == 5` — one boxed error element per journey | a sixth descriptor declares a sixth `errorId` |

This is the shape that cost `P16-I` a whole session (`0147`, `0148`): a pin written truly
about one pane, falsified by the next pane, discovered at execution. Finding it at the gate
costs nothing; finding it at execution costs a halt. See decision 5.

---

## Decision 1 — the Cancel button does not exist yet, so this block builds it and fixes it in the same diff

**Answer: "Fix it and add the button (Recommended)."**

**`0146` decision 4's answer stands; its premise does not.** That record assigned `DEF-66`
here because *"`P16-I2` is where a user first meets a Cancel button that lies"*. Measured
this session by two independent methods: `grep -rn -E "jobs/[^\"']*/cancel|/cancel"
backend/app/ui/` returns nothing and **exits 1**, and a Python `re.findall(r'/cancel', …)`
over `app.js` and `index.html` returns **0** in both. **There is no Cancel button anywhere
on the page, for any job, and nothing on screen has ever called that address.** The three
elements whose label reads *Cancel* (`index.html:1368`, `:1762`, `:1935`) are the *no*
buttons of the requirements, apply and interlock confirmation dialogs; none of them touches
a job.

So `DEF-66` fixed alone would land **with no caller in its own diff** — precisely the shape
`0146` decision 4 re-put the question to avoid, in the other direction, and precisely what
`module-can-ship-with-no-caller` records as having gone wrong here before.

**What this block builds.** The backend fix (decisions 2 and 3) **and** a Cancel control on
the deploy job. The deploy is the right and only place for the page's first one: it waits up
to **fifteen minutes** for the engineer to activate the configuration in TwinCAT
(`ACTIVATION_DEADLINE_S`, `deploy.py`), where every other job the page starts finishes in
seconds. **Cancelling a deploy is harmless**, and that is measured rather than assumed: the
watch is a loop of read-only pre-flights plus one symbol probe, it writes nothing to any
controller, and the staging folder and its manifest survive — so
`GET /sitl/deploy/{job_id}/result` still answers the checklist after a cancel, with
`status: "staged"`.

**Retrofitting Cancel to the other five journeys is out of scope** and becomes a candidate
row, not this block's diff. Ingest, generation, the requirements draft, the formalize draft
and the verification all finish in seconds or minutes and none of them has ever had a stop
control; adding five more is a page job of its own.

**The third option was put and declined by name**: ship the button without the fix. That is
a button that lies, which is the defect itself given a way to be reached. It stays refused
here so a later session reading only this record's answer does not reconstruct it.

## Decision 2 — `P15B-08` closes with `DEF-66`, because the executor already does the check safely

**Answer: "Take both (Recommended)."** `0146`'s *Not decided here* left this to this record;
it is now decided.

`P15B-08` (`docs/verification/review-p15/FINDINGS.md:561`) is that `cancel_job`'s
terminal-state guard is **check-then-act outside the store's writer lock**: it reads the
row, checks the state is not terminal, then writes `cancelled` — so a job that reaches
`succeeded` in the window has its history overwritten by the very rewrite the function's own
docstring says was fixed. The store's lock serialises *writes*, not the route's
read-check-write.

**Delegating to `JobExecutor.request_cancel` closes it as a side effect**, at no design cost,
and that is a fact about the code rather than a hope: `request_cancel`'s `_do` reads the row,
raises `InvalidTransition` on a terminal state and performs the write **all inside
`_with_writer_transaction`** (`executor.py:705-748`, `:421-440`). The transition check and
the write are one atomic step.

**The executor was built expecting exactly this call.** `InvalidTransition` already carries
`code = ERR_JOB_TERMINAL` and its docstring already says *"the only user-driven transition is
cancel, and an inadmissible cancel is reported as `ERR_JOB_TERMINAL` by the route that
already ships"* (`executor.py:242-250`). The route this record repairs is the one that
docstring is describing and has never called. That is `DEF-63`'s sibling shape as the defect
register already says: a route going around the machinery that exists for the case.

**What the route becomes.** The `404` read stays where it is — a job that is not found cannot
become found, so that check has no window worth closing. The terminal check moves inside
`request_cancel`: `InvalidTransition` becomes the same `409 ERR_JOB_TERMINAL` the route
returns today, and `ExecutorError` becomes `404 ERR_JOB_NOT_FOUND`. `except InvalidTransition`
must precede `except ExecutorError` because the first subclasses the second. The
`JobSubmitter` Protocol in `routes/jobs.py:67` gains `request_cancel`; it is a module-local
Protocol and not a contract.

**The residual is named rather than softened.** Only `backend/app/main.py:88` registers into
this module, so no test substitutes a submitter without the new method — verified this
session. The route module keeps its narrow Protocol rather than importing `JobExecutor`,
preserving the seam `routes/ingest.py` and `routes/generate.py` also use.

## Decision 3 — a running job says "Stopping", and no frozen contract moves to make it say so

**Answer: "Say 'Stopping…' and keep watching (Recommended)."**

Cancellation of a *running* job is **cooperative** by design (`0011`, and `request_cancel`'s
own docstring): the flag is set, and the row becomes `cancelled` when the task observes it at
a checkpoint. The deploy checkpoints between polls, so it stops within about
`ACTIVATION_POLL_S` = two seconds. **So the moment Cancel is pressed, the job is still
`running`, and the route returns the row as it truly is.**

**This is a behaviour change and it is stated as one.** Today the route returns
`state: "cancelled"` for every accepted cancel, because it writes that state unconditionally.
After the fix, a **queued** job still returns `cancelled` — `request_cancel` transitions it
immediately, there being no lease to interrupt — and a **running** job returns `running`.
**Whether `test_jobs.py`'s two cancel tests survive that was measured, not reasoned, and
the first reasoning was wrong.** The reading that says they break is available and
plausible: the worker polls every **50 ms** (`executor.py:173`) and the dummy task runs
about 0.9 s (`_DUMMY_STEPS = 10` at `_DUMMY_STEP_SECONDS = 0.1`), so a job could easily be
`running` by the time a `TestClient` round trip delivers the cancel — in which case both
tests' `state == "cancelled"` assertions fail and the second test's `409` stops being
reachable at all. A scratchpad probe replicating the test exactly, reading the row straight
out of SQLite at the instant the cancel is sent, answered **`queued` on 5 runs of 5**, with
a submit-to-cancel gap of **0 to 16 ms**. So both tests do keep passing. **The margin is
about threefold on this machine and CI is slower and noisier**, and after this change that
margin is the only thing holding them up — before it, the route wrote `cancelled`
unconditionally and there was no race at all. `DEF-60` is this repository's record of what
an intermittently red preflight costs. **So the block does not merely add a running-path
test beside them: it makes both existing tests deterministic**, so that neither can begin
flaking on a loaded runner because of a change made here. The probe is a scratchpad
measurement and is not a committed artifact; the numbers above are what it produced, and
the brief's `F9` carries them.

**The page holds the "stopping" state itself.** It knows a stop was asked for because it just
asked; it shows *Stopping…*, keeps polling, and reports `cancelled` when the row actually
says so. This does not survive a page reload — and nothing on this page survives a reload,
which does not resume polling any job.

**The stronger option was put and declined, and its ceiling is written honestly.** Adding a
`cancel_requested` field to `JobModel` and `contracts/schemas/Job.schema.json` would let the
page read the stopping state rather than remember it, and would keep it correct after a
reload and in a second tab. It is an **addition to a frozen envelope**, so it would need this
record's explicit authorisation plus a schema file and a contract-freeze pin, and it cannot
be decided later in flight. It was declined because the page loses far more than this across
a reload already, so the field would buy a correctness the surrounding page does not have.
**If a later block wants it, this paragraph is the thing to argue against, and the answer
here was a judgement about cost, not about safety.**

**The third option was put and declined:** making the route block until the job has actually
stopped. Two seconds is fine for a deploy; the interval between checkpoints is unbounded in
general, and an ordinary button must not hold a connection open for an unspecified time.

## Decision 4 — the checklist reaches the screen when staging finishes, through one hook on the shared poller

**Answer: "Fetch the checklist as soon as staging finishes (Recommended)."**

A deploy stages the containers, then waits up to fifteen minutes **for the engineer** to
activate the configuration in TwinCAT XAE. The instructions for doing that are the record's
six `checklist` sentences, already substituted (`0139`), and
`GET /sitl/deploy/{job_id}/result` **was deliberately built to answer from the end of staging
onward** so a page could show them while the engineer works (`0138` decision 6). A page that
fetched the record only at the end would leave that address's reason for existing unused, and
would leave the engineer looking at a one-line status for the whole wait — while the job waits
on the very action the unshown checklist describes.

**The mechanism: one optional hook on the journey descriptor.** `pollJob` calls
`renderJob(journey, job)` on every non-terminal tick (`app.js:1468`). The descriptor gains an
optional `onProgress`, invoked there, and the deploy control uses it to fetch the record
**once**, guarded by its own flag, at the first tick reporting staging complete. `pollJob`
itself is otherwise untouched.

**Why the descriptor rather than a second loop.** This is exactly what `P3-C` parameterised
`pollJob` for, and the file's own comments say why in three places: *"a second 55-line polling
loop is two places for one bug to live"*. A separate timer loop for the record would be the
thing those comments refuse.

**The cost is named.** This touches machinery the page's five journeys — six after this block
— all share, so the block must **assert** that the other five are unaffected rather than
assume it: `test_ui_generate.py:628`'s collision check and the five-element-per-descriptor
assertion are run unchanged, and the hook must be absent from the five existing descriptors.
The descriptor element regex reads only `statusId|errorId|trackId|barId|buttonId`, so an
added `onProgress` key does not disturb the `len(ids) == 5` assertion — measured, not assumed.

**The third option was put and declined:** fetch only at a terminal state. Cheapest, and it
throws away both `0138` decision 6 and the engineer's fifteen minutes.

## Decision 5 — two count pins are falsified by the sixth journey, and each is amended rather than patched

**Stated, not put.** It follows from the code and from decisions 1 and 4, and it is written
down because it is the single most expensive thing for the executing session to discover
late — `P16-I` halted on the structurally identical thing and it cost a session (`0147`).

Three pins move, and they move in three different ways:

1. **`test_ui_generate.py:628`, `test_each_of_the_five_journeys_names_elements_the_page_actually_serves`.**
   Its **name encodes the count**, so a sixth journey falsifies the name and not merely the
   assertion. It is **renamed**, its exact set extended to six, and its docstring given a
   fourth *"amended, not weakened"* paragraph in the idiom the three before it use. This is
   the treatment `0146` decision 2 required of the sections test, applied to its sibling.
   Anything citing the old name by name moves with it.
2. **`test_ui_generate.py:1880`, `test_every_journey_error_box_joins_all_three_boxed_error_rules`.**
   Its name encodes nothing; only `assert len(error_ids) == 5` at `:1907` moves to six. **Its
   teeth are the loop below the count**, which requires every journey error box to appear in
   all three CSS selector lists at `index.html:181`, `:190` and `:194` — the trap `0111`
   decision 4 named, where an element omitted from the hiding rule renders as an empty
   bordered box on every page load forever.
3. **`test_ui_sitl.py:535`, inside
   `test_the_setup_panel_opens_no_route_coins_no_code_and_adds_no_journey`.** Its **name stays
   true** — the setup panel still adds no journey — while the global count inside it becomes
   false. **Bumping `== 5` to `== 6` would delete the claim rather than preserve it**, because
   the number would then say nothing about the setup panel at all. The amendment must keep
   teeth about *this block's own subject*: the setup panel's five element ids must be claimed
   by **no** journey descriptor. The exact expression is the executing session's under §6.4,
   provided a mutation that gives the setup panel a journey still fails.

**None of these is a weakening and none may be made one.** The two-fix budget and the
never-weaken-a-gate rule apply unchanged: an amendment that makes a pin pass by asserting
less is a halt, not a fix.

## Decision 6 — the sixth journey's progress bar has no pin at all, and this block writes the missing one

**Stated, not put.** Found by the same sweep as decision 5 and reported here because its
absence is invisible by construction.

A journey descriptor names five elements. `errorId` is protected: `test_ui_generate.py:1880`
requires it to join all three boxed-error rules. **`trackId` and `barId` are protected by
nothing.** The progress track and bar are styled by two id-selector lists at
`index.html:147-148` and `:157-158`, and **no test in the suite asserts a journey's track or
bar appears in either** — verified this session by grepping every `test_ui_*.py` for
`trackId`, `barId` and `progress-track`, which finds only the three descriptor-walking
regexes. So a sixth journey whose track and bar are omitted from those two rules renders as
an unstyled bare element and **every gate passes**.

This block adds the symmetric twin of the error-box pin: **every `trackId` and `barId` any
journey descriptor names appears in both progress rules.** It is one new assertion, it
protects the five journeys already shipped as well as the sixth, and the mutation drill
proves it by deleting the new ids from the rules.

---

## What this record hands the rows that follow, as facts

No `P16-I3`, `P16-J`, `P16-K`, `P16-L` or `P16-M` brief exists, so these live here until each
is authored (`0085` decision 3).

- **To `P16-I3`** (the cases pane and the results view): everything `0146` hands it stands
  unchanged, and `0149` decision 6's telemetry-replay widening stands. Add four things from
  here. **It adds the seventh and eighth journey descriptors, so the two amended count pins
  in decision 5 move again** — the renamed journeys test goes six to eight and the error-box
  count five to eight, and decision 6's new progress pin covers them without further change.
  **Decision 4's `onProgress` hook exists** and is available to the cases and run journeys;
  it is a descriptor key, so a journey that does not need it simply omits it. **The page's
  Cancel control is deploy-only** (decision 1): a run that takes minutes will meet `DEF-66`'s
  *user-facing* half already fixed but will have no stop control of its own, and adding one
  is that row's call under §6.4, not an obligation this record creates. **A cancelled job now
  returns `running` and turns `cancelled` a moment later** (decision 3), so any pane that
  cancels must poll rather than believe the response.
- **To `P16-J`** (the acceptance drill): the drill's deploy step can now be driven **entirely
  inside the product** — `P16-I` gave it the registration editor and this row gives it Deploy
  and the record view. The fifteen-minute watch still cannot be shortened from outside a test
  (`0139`), and the drill can now **stop** one, which it could not before.
- **To `P16-M`** (the 4.0.0 full-era review): `P15B-08` leaves the candidate list as **fixed**
  rather than as a finding to re-triage (decision 2); the nineteen confirmed defects from
  `P16-G`'s read-only review are unchanged by this record. Decisions 5 and 6 are two more
  instances of `0150` standing obligation 4's four-copy census pattern — a count in one module
  that the next block falsifies — and are offered to that obligation as evidence rather than
  as a separate finding.
- **To `P16-L`** (the cut): `BLUEPRINT_V2_5.md` §5 panel 5's `[v1.0: deferred]` marker is
  **still not trued by this row**; the panel is not finished until `P16-I3`.

## What this record does NOT decide

- **How the deploy record renders.** Table, list or definition list for the checklist, the
  staged files, the inventory, the resolved and missing names and the observations; the brief
  names the fields that must reach the page and the shape is the executing session's under
  §6.4, provided every pin holds.
- **Whether the Cancel control asks for a confirmation.** Cancelling a deploy destroys
  nothing — the staging folder and its manifest survive — so the two-step the interlock and
  apply controls use is not required here. One-click or confirmed is the executing session's,
  under §6.4.
- **How the staging folder path is presented.** It is a machine path the engineer must open
  in Windows; the page shows it as text, and whether it is also offered for copying is an
  in-flight call. **The browser cannot open it and must not pretend to.**
- **A Cancel control for the other five journeys.** Decision 1: out of scope, candidate row.
- **Adding `cancel_requested` to the job contract.** Decision 3 declined it and wrote its
  ceiling; a later block that wants it argues against that paragraph.
- **Any retention rule** for `sitl-staging/` or `sitl-runs/`. `0038` decision 4's deferral is
  extended again, not resolved. Nothing cleans the staging folder up and this row does not
  change that.
- **A size bound on the allowlist, an `enabled` flag per entry, or an audit line for interlock
  changes.** `0132`'s *Not decided here* leaves all three standing; this row does not touch
  the interlock at all.

## Standing obligations this record opens or leaves standing

1. **`0146` standing obligation 1 is discharged in this session's commit.** `DEF-66`'s entry
   in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 moves from *open, unowned* to **owned by
   `P16-I2`**, now that the brief exists — which is exactly the condition `0146` set for
   doing it.
2. **`P15B-08`'s disposition is recorded when `P16-I2` closes**, not here. Its row in
   `docs/verification/review-p15/FINDINGS.md` is a review ledger, not the defect register;
   the executing session records the fix against `DEF-66`'s entry and names `P15B-08` in it,
   so a `P16-M` reader meets the closure where the defect lives.
3. **A Cancel control for the other five journeys is a candidate row**, opened by decision 1
   and owned by nobody. It is named so its absence after `P16-I2` is not read as an oversight.
4. **Left standing, untouched:** every obligation `0145`, `0146`, `0149` and `0150` left open,
   including `0150` standing obligation 4's four-copy census review and `0149` SO-1 and SO-2.
   The nineteen confirmed defects from `P16-G`'s read-only review remain `P16-M`'s named input
   and are not this block's work.
