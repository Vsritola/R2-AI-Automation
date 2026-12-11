# 0156 — `P16-J`'s gate: the drill runs three arms, the deploy ladder is staged, ten guard refusals are driven, and `OBSERVED:` is conferred for the launcher alone

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-J` (authoring half; execution is a separate session per `run-block` §1.3)
- **Session model:** Opus 5 (`claude-opus-5`), checked first on entry and recorded
- **Supersedes:** nothing. **Amends:** nothing. Extends `0081` decision 8 by writing the
  accept-when that release never received.

---

## Context

`P16-J` is the 4.0.0 acceptance drill: the installed product, driven against the simulated
ADS target. Its four dependencies — `P16-F`, `P16-G`, `P16-H`, `P16-I4` — are all `done`
(derived: `grep -c "^- \[x\] P16-\(F\|G\|H\|I4\) " PROGRESS.md` → `4`), so the row is
actionable, and it was `spec:-`, so this session authored the brief and stopped. The
execution runs in a fresh session.

**Six things were put to the operator at this gate. All six came back on the
recommendation.** The helper question was put first and answered *solo* — the **69th**
consecutive put-and-declined answer, derived rather than copied: the last written ordinal
is `68` at `docs/verification/evidence/v2-p16i4-replay-import-panel.txt:15`, and `0155` is
the record before it at `67`. The ordinal counts **sessions**, not records.

### Four things this gate found before it decided anything

**1. 4.0.0's accept-when had never been written.** `0081` decision 5 wrote 2.0.0's;
`0107` and `0117` wrote 3.0.0's. Nothing writes 4.0.0's — derived as an absence, and the
absence is the passing form of the check: `grep -rn -e "4.0.0's accept-when" -e "Accept
when.*4.0.0" docs/decisions/` returns **zero matches and exits 1**. `0081` decision 8
carries only the operational sentence, that 4.0.0 *"proves everything it can against a
simulated ADS target"* while the bench gets **one** tightly-scripted pass. That sentence
is a mandate without criteria. **Decision 1 writes the criteria**, and it does so here
rather than in the brief because an accept-when is a release-level commitment that
outlives one block.

**2. The drill inherits an eleven-record hand-off chain and nobody had consolidated it.**
`0135`, `0136`, `0137`, `0138`, `0139`, `0144`, `0145`, `0146`, `0149`, `0151`, `0152` and
`0155` each wrote a *To `P16-J`* paragraph, because `0085` decision 3 forbids
forward-appending to a brief that does not exist and no `P16-J` brief did. Those
paragraphs are the block's real input and the brief's `facts` are drawn from them. Two of
them are load-bearing in a way a reader would otherwise discover during the drill:
`0139` says the fifteen-minute activation watch **cannot be shortened from outside a
test**, and `0155` says a **`deadband` cannot be set from the page at all**, so a drill
case needing one needs an API call.

**3. The deploy's phase ladder is skipped entirely against a target that is already up.**
Derived by reading the loop rather than by assuming: `backend/app/sitl/deploy.py:405`
breaks out of the watch on the **first** poll that classifies `running`, and `classify`
(`:228`) is a pure function of one pre-flight report with no memory of a previous phase.
So a deploy run against a simulator that is already in `RUN` completes in roughly one
two-second poll, records exactly **one** observation, and never touches the `router`,
`loading` or `stopped` arms of the classifier or the `0.3 / 0.5 / 0.7` rungs of
`PHASE_PROGRESS`. The fifteen-minute deadline is a **timeout, not a wait** — which is the
good news, because it means the drill is feasible; and the bad news, because the happy
path is also the path that proves least. Decision 2 answers it.

**4. There is no sample Scope CSV anywhere in the repository.** The replay clause the
drill must satisfy is `BLUEPRINT_V2_4.md:253`, carried here by `0149` — *a sample Scope
CSV imports into a schema-valid `SitlTestCase` whose replay reproduces the logged fault
condition in the simulation*. Derived: `find testdata eval -iname "*.csv"` returns **0**.
Every replay test builds its CSV text inline through a `write_csv` helper
(`backend/tests/test_sitl_replay.py:101`). So the drill must author one, and whatever it
authors is a hand-written file rather than a genuine TwinCAT Scope export. Decision 3
answers it, and states the limitation rather than dissolving it.

### One trap met and closed while deriving, recorded because it nearly went the other way

The simulated target is a **dev tool** that must not reach the shipped bundle (`0134`
decision 1; `P16-C`'s own `E7` pins that nothing under `backend/app/` or `installer/`
imports it, because PyInstaller collects what `backend/app/main.py` imports). The obvious
check is a token sweep for `ads_simulator` under those trees. **That sweep returns a hit
and exits 0** — `backend/app/sitl/ams.py:7`, which is *prose in a module docstring*
saying the module is **independent of** the simulator on purpose. A session reading that
exit code would conclude the double is reachable from `backend/app/`, which is false.

The check that answers the actual question is import-shaped:
`grep -rnE "^[[:space:]]*(from|import)[[:space:]]+backend\.tools" backend/app/ installer/
--include=*.py` returns **zero matches and exits 1**. Same family as `git status
--porcelain` on a gitignored path and `git diff` on a line-ending flip: the clean-looking
check is the one blind to the question, and here it is blind in the **favourable**
direction, which is the worse one. `F19` pins the import-shaped form and `E13` makes the
executing session run it against the installed tree rather than the checkout.

---

## Decision 1 — the drill runs three arms, and this is 4.0.0's accept-when

**Put to the operator with three costed scopes; answered on the recommendation, the
widest of the three.**

`0081` decision 8's constraint is the reason the widest answer is the right one and not
merely the most thorough: **`P16-K` gets one bench pass and a second is not authorised**
(`PROGRESS.md`'s own row says so). Whatever this drill does not prove, the bench either
discovers under time pressure with a real controller attached, or nobody proves before the
version cut. A drill that is cheap here is expensive there.

**The three arms:**

1. **The four new SITL journeys, end to end on the installed product.** Register a target
   through the page's own editor; pre-flight; deploy and activate; draft cases, approve
   them, run them, read the results; register a replay folder, import a log, confirm the
   mapping whole, review the built cases, promote them, and run those. Every step has an
   address and every step is driven **inside the product** — `0146` decision 3 gave the
   drill the target editor and `0152` decision 5 gave it the folder editor, which between
   them removed the last two out-of-product setup steps this drill would otherwise have
   performed by API.
2. **The ten guard refusals** (decision 5).
3. **A regression pass of the pre-existing journey** — ingest, requirements drafted and
   approved, generation, a schema-valid `VerificationReport`, the apply gate reached. This
   is `0081` decision 5's accept-when 1, which did not expire at 2.0.0. Nothing else
   checks it before the cut: `P16-M` is a **read-only review**, not a run, and `P16-L` is
   the cut itself.

**4.0.0's accept-when, written here** (outcome-measured and result-agnostic, on `0081`
decision 5's own form):

1. The SITL lifecycle runs end to end **on the installed product** against the simulated
   target: register → pre-flight → deploy and activate → draft → approve → run → read
   results.
2. A sample Scope CSV imports into a schema-valid `SitlTestCase`, its mapping is confirmed
   on the page, and the promoted case runs (`BLUEPRINT_V2_4.md:253`).
3. Every guard refusal in decision 5's list fires **on the installed product**, each
   reported by its own contracted code.
4. The pre-existing loop still reaches the apply gate on the same installed build.
5. The engine of the release — the first controller write — is exercised against the
   double and **nothing is written that was not approved**.

**The direction of a finding is not a gate.** `0081` decision 5's rule and the `P9-H`
precedent both bind: a drill is allowed to fail and is answered by fixing or by recording,
never by declaring around. This record fixes the method **before** any number exists,
which is the only point at which fixing it is honest.

---

## Decision 2 — the deploy watch is driven through the staged lifecycle, not the one-poll path

**Put with three options; answered on the recommendation.**

The executing session starts the deploy with the simulated target **not listening**, and
brings it up partway through the watch. The watch then walks the real ladder and the
evidence carries the observation list with its elapsed times and the progress rungs it
actually reported.

**Why this and not the cheap path.** Context item 3 measured that a deploy against an
already-running double records one observation and exercises one arm of a four-arm
classifier. The `router`, `loading` and `stopped` arms, the `PHASE_PROGRESS` ladder and the
`SitlDeployObservation` list are what an engineer looks at for up to fifteen minutes while
they are in XAE activating a configuration — shipped in 4.0.0, and otherwise never run
outside a unit test. The cost of driving them properly is a minute of scripting and no
extra wall-clock, because the deadline is a timeout and the drill controls when the double
comes up.

**Why not the third option, a real `ERR_SITL_ACTIVATION_TIMEOUT`.** It was costed and
declined by name. `ACTIVATION_DEADLINE_S` is `900.0`, a module constant read at call time
that no environment variable, configuration key or request field names (`0138` decision 6,
restated at `0139`), so an installed product cannot shorten it — the option costs a real
fifteen minutes of wall-clock to buy an assertion the unit tests already hold. The drill
may instead **stop** a deploy from the page, which `0151` decision 1 gave it and which it
could not do before.

---

## Decision 3 — two Scope CSVs are authored and committed, one of them deliberately refusable

**Put with three options; answered on the recommendation, which was the widest.**

The drill commits **two** hand-authored CSV fixtures:

- a **good** one, which satisfies `BLUEPRINT_V2_4.md:253`'s clause end to end; and
- a **refusable** one, whose sample gaps trip `ERR_REPLAY_GAP_TOO_LONG`.

The second exists to drive something no test drives on the installed product: `0155`
decision 1 put `time_unit`, `window_start_ms` and `window_end_ms` on the page **precisely
so that a refused import is recoverable in-product rather than by editing a CSV**, and the
sentences `ERR_REPLAY_GAP_TOO_LONG` and `ERR_REPLAY_TOO_MANY_STEPS` carry instruct the
engineer to type a window. An acceptance drill that never makes the product refuse never
finds out whether the recovery its own gate bought actually works.

**Both fixtures are committed, and the limitation is on the face of the evidence.** They
are hand-written files in the shape `backend/app/sitl/replay.py`'s reader documents; they
are **not** genuine TwinCAT Scope exports, and nobody in this project has yet seen one.
Whether a real Scope export's header row, delimiter, time column and units match what this
reader accepts is a **`P16-K` bench finding** — hand-off below — and a mismatch there is a
finding about the reader, not a defect in this drill. This is `0092` decision 4's bound in
a new place: a hand-authored artefact may not resemble the thing the field actually
produces, and saying so is cheaper than discovering it.

Keeping them untracked under `0060`'s untracked clause was costed and declined: a drill
input that is not in the repository makes the headline claim non-reproducible from the
commit the record cites, which `0060` requires be **labelled** as a limitation — a thing
to avoid where avoidable, not a thing to choose on purpose.

---

## Decision 4 — the live-call ceiling is 40, and it is binding

**Put with three numbers; answered on the recommendation.** Precedent: `0105` decision 10
and `0117` decision 12 both fix a ceiling at the gate and make the executing session
**halt and re-ask** rather than cross it.

**The arithmetic was done before the option was written, because a number in a gate option
is binding the moment it is answered.** Every model step in this product goes through
`generate_structured`-shaped code, which calls `provider.complete` **at most
`STRUCTURED_MAX_ATTEMPTS` times** — `backend/app/llm/structured.py:67`, and the value is
**3**. The drill has five such steps: requirements extraction
(`backend/app/requirements/extract.py:121`), generation
(`backend/app/routes/generate.py:633`), verification
(`backend/app/verification/verify.py:182`), case drafting
(`backend/app/sitl/cases.py:701`) and the replay mapping
(`backend/app/sitl/replay.py:860`). The replay **confirmation** pass costs **zero** by
design — a fully confirmed table leaves no residual columns, so there is nothing to ask
about (`0155` decision 3).

- **Expected: about 8 calls** — one attempt at each of the five, plus a repair iteration
  or two.
- **Worst case: about 33** — five steps each retrying to their cap is 15, plus a repair
  loop at cap 3 contributing roughly 18.
- **Ceiling: 40.** Above the derived worst case with a little room, so a legitimate run
  cannot trip it; low enough that a loop behaving very differently from the recorded runs
  halts early.

**25 was costed and declined** because it sits *below* the derived worst case, so a run in
which several structured steps legitimately retried would halt mid-drill and need
re-asking — paying for the drill twice to save money on it. **60 was costed and declined**
because a ceiling that cannot realistically fire is not a control.

The count is taken from the recorded provider calls, **never estimated**, and is stated in
the evidence whatever it turns out to be.

---

## Decision 5 — ten guard refusals are driven on the installed product (SAFETY-CRITICAL)

**Put with three sets; answered on the recommendation.** This decision is
**safety-critical under `run-block` §5** — it concerns the interlock, the path guards and
the controller-write path — and it is taken as a record for that reason, not because the
change looks irreversible.

Derived first: **33** distinct `ERR_SITL_*` / `ERR_REPLAY_*` codes exist under
`backend/app/sitl/`. The ten below are the ones standing between a request and either a
**controller write** or a **file read outside an allowlist**. Each was confirmed present
by name before this list was written.

**The run executor's six** — `0145`'s *six refusals* in front of the product's first
controller write:

| Code | What it refuses |
|---|---|
| `ERR_SITL_RUN_NO_DEPLOY` | a run with no deploy behind it |
| `ERR_SITL_RUN_DEPLOY_NOT_FOUND` | a run naming a deploy that is not there |
| `ERR_SITL_RUN_NO_APPROVED_CASES` | a run when nothing has been approved |
| `ERR_SITL_RUN_CASE_NOT_APPROVED` | a case that is not the approved one, compared by value |
| `ERR_SITL_RUN_REQUIREMENTS_CHANGED` | requirements that moved under the approval |
| `ERR_SITL_RUN_VAR_NOT_DEPLOYED` | a variable outside the deployed inventory |
| `ERR_SITL_RUN_VALUE_TYPE` | a value the declared type cannot hold |

*(Seven rows for "six refusals": `NO_DEPLOY` and `DEPLOY_NOT_FOUND` are the two halves of
`0145`'s first refusal and are driven separately because they are separately reachable.
The count in `0145` is not restated as seven — that record's wording stands and this one
says why the table is longer.)*

**The interlock's two** — `0132`'s default-deny:
`ERR_SITL_NO_TARGET_REGISTERED` (nothing registered at all) and
`ERR_SITL_TARGET_NOT_REGISTERED` (a target that is not on the allowlist).

**The replay path guard's two** — `0149` decision 1's registered-folder allowlist:
`ERR_REPLAY_NO_ROOT_REGISTERED` and `ERR_REPLAY_PATH_NOT_ALLOWED`.

**The remaining 23 were costed and declined by name.** They are input-validation refusals
— malformed CSV, too many rows, file too large, an empty window — which already carry
direct unit coverage and which touch neither a controller nor a path. Driving all 33
through the page buys repetition rather than assurance, and a long mechanical battery is
exactly where a drill starts recording passes it did not observe.

**The four path/allowlist guards alone were also declined**, because the run executor's
six are the ones that decide whether an unapproved or wrongly-typed value reaches a PLC,
which is the specific risk 4.0.0 introduces and the reason §9.3's
interlock-in-the-same-change rule exists.

---

## Decision 6 — `OBSERVED:` is conferred for the installed launcher window, and nowhere else

**Put with three options; answered on the recommendation.** `run-block` §6: the
designation is **conferred by the plan and never self-declared**, and a brief conferring it
must enumerate every artefact the tooling can export, by filename and SHA-256.

**Conferred:** the installed **WPF launcher window**. Its text — the port, the resolved
LLM provider, and the fact that a session token is present — is read out of the live
process by UI Automation, which returns text this session can write to a file and digest.
The brief enumerates that dump by filename and SHA-256, and it is the **only** enumerated
artefact.

**Withheld everywhere else, and the reason is stated in the evidence in these words.** The
browser tooling cannot export a screenshot, so an `OBSERVED:` line about the page would
have nothing enumerable behind it — which §6 calls non-conforming evidence, and which this
repository has already produced once by naming screenshots a brief could not export. Every
claim about the page therefore rests on the backend request log, the job-store readback,
the stored result files, and the simulated target's own transcript.

**The limitation `0116` decision 9 states is restated on the face of the evidence**, as
`P14-J`'s `E13` required one release ago: activating a control by calling its own DOM
`click()` runs the page's own handler and puts its request in the network log, so what that
proves is **the page's request-building code**; what it does **not** prove is
**reachability** — that each control can be hit by a pointer where it is drawn — and the
evidence says so in those words.

Conferring it over the whole installed-product arm was costed and declined for the reason
above.

---

## Stated, not put

Each of these follows from a rule already frozen, or from a precedent this gate had no
reason to reopen. They are written down so their absence from the decision list is not
read as an oversight.

- **The block drives safety-critical surfaces and edits none.** `run-block` §5's list was
  examined against this row's diff surface. The drill **drives** the interlock, both path
  guards, the apply gate, the auth token, the Job Object and the controller-write path, and
  **edits** none of them — every one of their modules is `forbidden` in the brief. Driving
  a safety-critical surface is what a drill *is*; editing one is what §5 forbids. `P13-L`
  and `P14-J` took exactly this posture, one release apart, and this row takes it a third
  time.
- **The nineteen confirmed defects and `DEF-67` are not this block's to fix.** They are
  `P16-M`'s named input; six of the nineteen are on the same controller-write path this
  drill walks. **Meeting one is a recorded finding that names `P16-M`, not a halt and not
  a fix.** A drill that repaired what it measured would measure nothing.
- **The drill may not go around the page to reach `DEF-67`.** `0152` decision 2 makes the
  page append, renumber and refuse a duplicate id, so the collision cannot be created from
  the served page; only `POST /sitl/cases` followed by `POST /sitl/run` still accepts it.
  Driving the raw HTTP surface to reproduce a defect that is already registered, already
  owned and already understood adds nothing and would put a known-bad case set in front of
  the run executor on purpose.
- **The installed product is built from the CI locks**, a fresh venv from
  `backend/requirements-runtime.lock` plus `backend/requirements-build.lock`, and the
  bundle file count is **measured and stated** rather than compared to an earlier figure.
  The repository `.venv` carries the larger dev set and packages a different artefact.
- **The shipped bundle is proved free of the simulated target**, by the **import-shaped**
  check of the Context section and never by a token sweep, and the check is run against the
  **installed tree** rather than the checkout.
- **The drill leaves its producers behind by design.** `sitl-staging/`, `sitl-runs/` and
  `sitl-replay/` accumulate and nothing cleans them up (`0139`, `0145`, `0150` decision 2).
  `0038` decision 4's retention deferral is **extended again**, not resolved, and no delete
  feature is written. **No ordinal is minted for it here**: the last *numbered* extension is
  `0150` decision 2's *fifth*, and records since have extended it without numbering, so
  adding one to the last number written would not be a derivation.
- **A `deadband` cannot be set from the page** (`0155` decision 1), so a drill case needing
  one needs an API call. Named here rather than discovered during the drill.
- **`AUTOMATIONAI_PROJECTS_DIR` must resolve inside the backend process's working
  directory** — `backend/app/graph/project_walk.py:99` enforces it, and the refusal becomes
  a `StagingFailure` that names the environment variable and never a path (`0139`). That
  module is **lane L1**: read for its shape, never written.
- **No route, no schema, no error code, no envelope movement.** The contract stands at
  **37 paths and 47 schemas**, with 47 files under `contracts/schemas/`, and the
  `ERROR_HELP` census stands at **113**. A drill that had to open the envelope would be
  reporting a defect, not completing a pass, and `API_VERSION` moving is a halt.

---

## Hand-offs

These live here rather than in a brief, because `0085` decision 3 forbids forward-appending
to a brief that does not exist and none of `P16-K`, `P16-L` or `P16-M` has one.

- **To `P16-K`** (the bench, one scripted pass): three things this gate adds to the bench
  list, beside the ones `0135`, `0136`, `0137`, `0138` and `0145` already name. **First,
  the Scope CSV format**: decision 3's fixtures are hand-authored and nobody has seen a
  real TwinCAT Scope export, so confirming the real header row, delimiter, time column and
  units against `backend/app/sitl/replay.py`'s reader is a bench finding — and a mismatch
  is a finding about the reader, not a defect in `P16-J`. **Second, the phase ladder on a
  real runtime**: decision 2 drives `router → loading → stopped → running` against a double
  whose lifecycle the drill controls; which of those a real *Activate Configuration*
  actually produces, and in what order, is the bench's to record. **Third**, the ten guard
  refusals of decision 5 are proved against the double only; whether a real controller
  reaches the same refusals by the same codes is worth one line of the scripted pass.
- **To `P16-L`** (the cut): the census is **113**, the envelope is **37 paths and 47
  schemas**, and `API_VERSION` is unmoved — restated here so the cut has a figure with a
  date on it. On `BLUEPRINT_V2_5.md` §5 panel 5: `0155` said the marker was *still not
  trued* and that the panel would be **finished** when `P16-I4` landed. `P16-I4` has
  landed, so the panel is finished — but **the marker is still not trued**, because truing
  it was never `P16-I4`'s to do. It is the cut's, and the distinction is kept sharp here
  because *the panel is done* and *the marker says done* are two different facts and this
  chain has already carried the second one forward as the first. `0149`'s §9.3 correction
  candidate stands.
- **To `P16-M`** (the 4.0.0 full-era review): its named input is unchanged — the nineteen
  confirmed defects plus `DEF-67`. This gate adds **no new defect** and deliberately fixes
  none. It does add one piece of evidence for `0150` standing obligation 4's four-copy
  census pattern: the token-versus-import trap in the Context section is the same shape one
  layer down — a check whose clean exit code answers a different question than the one
  asked.

---

## What this record does NOT decide

- **Whether the drill's result is good.** Decision 1's last paragraph is explicit that the
  direction is not a gate. The method is fixed here, before any number exists.
- **How the evidence is laid out.** Section order, table shapes and the wording of the
  headline paragraph are the executing session's under master plan §6.4, provided the
  brief's exit criteria are each discharged by name.
- **Any retention rule** for `sitl-staging/`, `sitl-runs/` or `sitl-replay/`. Extended a
  sixth time, as above.
- **Any change to the interlock, to the path guards, or to the run executor.** All are
  driven and all are `forbidden`. A change found necessary is a **halt**.
- **`P16-K`'s script.** This record hands it three items; the bench pass is planned in its
  own brief, at its own gate.

---

## Standing obligations

- **SO-1 — the Scope CSV format is unconfirmed until the bench.** Decision 3's fixtures
  are hand-authored. Any later claim that the product reads *real* Scope exports rests on
  `P16-K`, not on `P16-J`, and a session that cites `P16-J` for it is citing the wrong
  block.
- **SO-2 — the reachability limitation must be restated, not inherited.** Decision 6
  withholds `OBSERVED:` from the page half for a concrete reason. Any later block driving
  the page for evidence restates the limitation in its own evidence; silence reads as a
  claim that reachability was proved.
- **SO-3 — `0110`'s corpus-sweep obligation stands, and this record does not invent a
  count for it.** The evidence says so rather than letting silence read as discharge, and
  this block adds no translation rule. **The consecutive-row tally was last maintained at
  `0118`, which said *fourth*** — derived, not recalled — and many rows have passed since
  without anyone incrementing it. Writing *fifth* here would therefore be a fabricated
  increment dressed as a measurement, which is the failure this repository's evidence rules
  exist to prevent. A later session that wants the number re-derives it from the rows
  between `0118` and now; until someone does, the obligation is *standing*, not *standing
  for N rows*.
