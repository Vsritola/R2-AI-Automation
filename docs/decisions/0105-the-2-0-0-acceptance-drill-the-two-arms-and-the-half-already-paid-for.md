# 0105 — The 2.0.0 acceptance drill: the two arms of the mandatory measurement, and the half that is already paid for

- **Status:** accepted
- **Date:** 2026-08-26
- **Block:** `P13-L`, at its authoring gate
- **Supersedes:** nothing. **Discharges** the design question `0092` decision 7 raised
  and left for this row — *"`P13-L`'s measurement must be semantic"* — and settles what
  `0081` decision 5's mandatory loop-on-versus-loop-off comparison actually compares.
- **Authority for existing at all:** `P13-L`'s row is `spec:-`. Its brief is owed by the
  session that starts the row, authored at its own gate under `0080` decision 3, and the
  missing fact is *what the measurement is*. This record is that missing fact. The brief
  `docs/plans/v2/P13-L.md` is authored against it in the same session and **executed in a
  fresh context** (`0085` decision 2).

---

## Why this record exists

`0081` decision 5 makes one measurement mandatory for 2.0.0 and names it in six words:

> the **loop-on-versus-loop-off measurement on the golden set is mandatory**

Nothing since has said what that means in commands. Three separate artifacts point at
this row and none of them answers it — `eval/scorecards/repair-loop-v1.txt` prints
*"That question — loop-on versus loop-off over the golden set — is `P13-L`'s ... and has
its own authorisation"* on its own face; `0097` decision 6a records that the loop ships
off and that *"`P13-L` measures loop-on versus loop-off by flipping it"*; `0092`
decision 7 bought two points of headroom so the comparison would not start against a
saturated bar.

**Read literally, `0097` decision 6a's sentence does not work**, and that is the first
thing this record has to fix.

## Decision 1 — the switch the harness must flip is the **cap**, not `AUTOMATIONAI_REPAIR_ENABLED`

`repair_enabled()` is read in exactly **one** place — `backend/app/routes/generate.py`,
inside the generation job's task function. The evaluation harness does not go through
that route. `backend/eval/runner.py`'s `run_task` calls `generate_structured` directly
and stops there; `backend/eval/repair.py`'s `score_repair_fixture` calls
`run_repair_loop` directly and is not gated by `repair_enabled()` at all. So setting
`AUTOMATIONAI_REPAIR_ENABLED` and re-running `python -m backend.eval` changes **nothing
about any number the harness produces**. A session that took `0097` decision 6a's
sentence at its word would have run two arms, got two identical cards, and had no way to
tell that from a null result.

**The arm that isolates repair is `AUTOMATIONAI_REPAIR_MAX_ITERATIONS=0`**, and the
coordinator already says so in its own words:

> **Zero is accepted and meaningful**: verify once and never repair. That is not the same
> as off — the loop still runs, still produces a report and still writes a trace.

That is the *better* control, not merely the available one. `ENABLED=0` removes the
verification too, so the comparison would be *generation* against *generation plus
verification plus repair* and could not say which half moved the number. Cap 0 against
cap 3 holds the verification fixed and varies **only repair**, which is the thing 2.0.0
added and the thing the measurement is for.

**`AUTOMATIONAI_REPAIR_ENABLED` is still flipped** — in the installed-product arm
(decision 8), where it is the real switch a real engineer would set, and where
`repair_enabled()` is genuinely the code that runs.

## Decision 2 — the measurement runs on **both** halves, and that is the operator's answer

Put at this gate as a three-way question with its costs, and answered **"Both sets"**:

- **the twelve planted-defect fixtures** (`eval/defects/`) — a controlled comparison with
  known ground truth, where the only thing that differs between arms is the cap;
- **the nine golden generation tasks** (`eval/tasks/`) — the same comparison over answers
  **the model itself wrote**, which is the only form of the number that says anything
  about the product.

The second is not decoration. `0092` decision 4 is printed on two committed scorecards:
*"A hand-written bug may not resemble the mistakes a model actually makes, so this figure
bounds nothing about real generated code."* A 2.0.0 acceptance number carrying that
sentence would be a measurement that disclaims itself. The fixture arm supplies the
control the golden-task arm cannot; the golden-task arm supplies the external validity
the fixture arm cannot; neither substitutes for the other, which is why both were bought.

**This puts `backend/eval/**` in the write set.** The golden-task arm needs harness work —
the loop cannot be pointed at `eval/tasks/` today. That is scope conferred by the gate
answer and recorded here so it is not read as creep.

## Decision 3 — the fixture arm's loop-off number **already exists**, and the executing session must prove that rather than believe it

Measured at this gate, not reasoned:

`score_repair_fixture` builds iteration 0's containers with
`produced_from_answer(parse_generated_code(item.reply), …)`. `produced_containers` — the
function `verify` mode's `load_inputs` calls — **is** that expression, verbatim. Both
paths then call `verify_generated_code(provider, request=<the fixture prompt>,
requirements=<the approved set>, containers=<those containers>)` with the same three
arguments. `transcript_key` is a SHA-256 over `system + NUL + prompt`. Therefore:

> **The repair loop's iteration-0 verification and `verify` mode's only call assemble the
> same prompt and carry the same transcript key.**

Three consequences, and they are the reason this block is cheap:

1. `eval/verify-transcripts/` **already holds a replayable reply** for the loop's
   iteration 0 on all twelve fixtures.
2. `eval/scorecards/verify-precision-v1.json` **is the fixture arm's loop-off number**,
   recorded 2026-08-25 and committed: **17 pass, 5 fail, 10 unknown** over 32
   requirements across 12/12 fixtures, with **32** evidence spans re-read from the
   produced bytes and matched byte for byte.
3. A cap-0 arm therefore costs **nothing**.

**And it is exactly the shape this repository keeps getting burned by** — a clean-looking
claim whose check cannot fail. So the brief does not let the executing session assert it.
`E2` requires a cap-0 replay to **reproduce `verify-precision-v1`'s per-fixture
pass/fail/unknown triple, all twelve rows**, and a single disagreeing row is a **halt**,
not a note: it would mean one of the three arguments is not what this record says it is,
and every cost estimate below rests on that.

## Decision 4 — the cap moves onto the command line, in flight under §6.4

`--max-iterations` joins `--fixture` on `python -m backend.eval repair`, for `--fixture`'s
own recorded reasoning: *"without this the replay of a recorded run would not be
reproducible from a committed command line."* A cap that lives only in the environment
puts the single most load-bearing parameter of this measurement in a place no committed
artifact records.

Reversible, adds no public contract, and pinned by a test in `test_eval_repair.py` — the
master plan §6.4 bar, met and named. `run-block` §5's safety-critical list was examined
and is **not** reached: no interlock, no auth or token, no Job Object, no path guard, no
apply/serialisation gate, no MCP exposure, no prompt text.

The flag **overrides** the environment rather than replacing it: `score_repair_fixture`
already takes `max_iterations` and already documents `None` as *"resolved from the
environment"*, so the flag threads an existing parameter and changes no default.

## Decision 5 — the golden-task arm re-pays for nothing it already has

`eval/transcripts/` holds all nine recorded generations, one entry each. The loop starts
from the recorded reply, exactly as the fixture arm starts from `fixture.reply`. **No
generation is re-paid**, and the answers under test stay byte-identical to the ones
`golden-generate-st-v1` scored, so the two cards describe the same nine answers.

Requirement sets are drafted through the product's own extractor and land in a **new
sibling directory**, `eval/task-requirements/`, chosen over restructuring `eval/tasks/`
because `load_tasks` reads that directory flat and a sibling is additive.

**`0096` decision 2's ordering rule is re-adopted verbatim and is not optional**: the
assembled verification prompt contains the requirements, so every set must be drafted,
**read and approved by the operator**, and committed *before* any verification reply is
recorded. Recorded in the other order, every replay misses forever.
`write_fixture_requirements` already refuses to overwrite an approved file; the golden-task
writer takes the same refusal.

## Decision 6 — two of the nine abort for free, and that is recorded as a finding

`vfd-current-trend` and `ramp-hold-resume` are the two `unresolved_edit` rows on
`golden-generate-st-v1`. Their answers produce **no containers**, so
`produced_from_answer` raises before any call, `run_repair_loop` terminates `aborted`, and
the arm spends nothing on them.

They are recorded as `aborted` and **never scored as failures** — `run_task`'s standing
rule, that a run which could not be made is not a measurement of the model. They are also
the second sighting of the container-creation capability gap `0092` decision 7 named and
left, and the evidence says so rather than letting seven-of-nine read as attrition.

## Decision 7 — accept-when 2 is **checked over the traces**, not asserted from the producer

`0096` decision 1 makes every span resolve *by construction*: the model returns a
quotation, the tool computes the span, and a quote that does not occur exactly once is a
retry and then a hard failure. That is the right producer, and it is also precisely the
shape `0096` decision 1 itself rejected A2 for — **a check that cannot fail is not a
check**. So the criterion is discharged by re-reading, not by citing the design.

`RepairFailure` carries `file`, `start_line`, `end_line` and `snippet`, so every claim the
loop ever handed the repair agent is re-readable offline from a committed card. The drill
re-reads every one of them, in both arms and in the installed-product trace, against the
produced text, and **publishes the count** — on `check_spans`'s own reasoning: *"a claim
that a check ran is worth less than the count it ran over."* The existing four-run card
carries **9** such records; the number after this block is larger and is stated, never
implied.

## Decision 8 — the installed-product arm: both corpora, no credential, no picker

Accept-when 1 says *on the installed product*. That is the whole of what separates this
row from `P13-H2`, which drove the same page against a backend started from the checkout
and said so on its face. The installer is built **from the CI locks**, never from the
repository `.venv`: measured at `P9-H`, the dev venv packages 164 files where CI ships 96,
so three earlier evidence files describe a product nobody shipped.

**Both corpora are ingested, in order**, which was the operator's answer at this gate:

- `testdata/project` first — 49 files, `PlantLine_PLC`, the project every eval task
  targets, so the generation half of the drill runs against the thing the harness
  measured;
- `testdata/public/atlanta-office-demos` second — **115 files, 114 of them TwinCAT
  containers**, 11 directory levels, longest relative path 157 characters. (`testdata/public/`
  as a whole holds 137 files across **two** vendor projects; the second,
  `packml-plc-example`, is 22 files and reaches only 8 levels, so it is the shallower one
  and is not what this criterion is for. An earlier draft of this record attributed the
  whole-tree count to `atlanta-office-demos` alone and is corrected here.) This is why `0094` decision 9 put `P13-P` in this row's
  `dep:` at all: the long-path degrade has never been exercised on an installed product,
  and ingest costs no model calls, so the second corpus is nearly free.

**Two traps this drill is commonly assumed to hit and does not**, both derived at this
gate so the brief does not budget for them:

- **No credential is ever typed.** `resolve_llm_settings()` defaults to `anthropic_cli`,
  which resolves the `claude` binary from `PATH` and delegates to the separately installed,
  already-signed-in CLI. Nothing asks for a key. (Entering one would be prohibited anyway;
  the point is that the drill does not need the operator to do it either.)
- **The folder picker is not on the path.** The page ingests by **typed relative path** —
  `#project-path`, resolved under `AUTOMATIONAI_PROJECTS_DIR` — so the Win32 dialog that
  cost `P9-H` an operator's hands, and the AMSI refusal that came with it, are simply not
  reached. The corpora are copied into the launcher's projects directory and named in the
  field.

**`AUTOMATIONAI_REPAIR_ENABLED` reaches the packaged backend by inheritance, and that is a
claim to prove, not to assume.** `BackendSupervisor.BuildStartInfo` sets four variables
explicitly and its own comment records that the fourth is declared *"rather than inherited
from the launcher's environment, **even though inheritance would work**"* — with
`UseShellExecute = false`, `ProcessStartInfo.EnvironmentVariables` is seeded from the
parent process. So setting the variable before launching the launcher should reach the
child. `frontend/**` is frozen and nothing here edits it. If inheritance does **not** work,
that is a real finding about the shipped product, it is recorded as one, and the drill
halts rather than routing around it — the loop being unreachable in the installed product
would be a fact 2.0.0's cut needs to know.

## Decision 9 — the `OBSERVED:` conferral, and what backs it

`run-block` §6: the designation is conferred by the plan and never self-declared, and the
conferring brief must enumerate every exportable artifact by filename and SHA-256. The
brief confers it for the installed-product arm only, and enumerates the artifacts that can
actually be produced on this machine.

**Screenshots are not among them.** They have been enumerated by briefs before and could
not be exported; a brief that names an artifact the tooling cannot produce yields
`OBSERVED:` lines with nothing behind them. What backs the claims instead is what backed
them at `P6-D` and `P9-H`: the backend's redirected stdout, a `sqlite3` readback of the job
store, the browser's network log quoted for what a click actually sent, and the committed
scorecards. Anything only a screenshot could show is recorded as **seen and not as
evidence**.

## Decision 10 — the spend, with the expected figure and the ceiling stated apart

The gate answer authorised *"roughly 85–100 live model calls"* for the measurement. The
refined estimate, derived after the gate from decision 3's identity, is **lower**, and both
numbers are recorded because a ceiling that is quietly larger than what was authorised is
the shape this repository refuses.

| arm | expected live calls | worst case |
|---|---|---|
| fixture, loop-off (cap 0) | **0** — replayed (decision 3) | 12 |
| fixture, loop-on (cap 3) | **~14** — seven fixtures pass at iteration 0 for one call each; `pid-reset-leaves-integral-term` is the only unrecorded fixture with a failing requirement, and the other four are already recorded | 84 |
| golden tasks, requirement drafting | **9** — one extractor call per task | 9 |
| golden tasks, loop-on (cap 3) | **~25** over the seven runnable tasks | 49 |
| golden tasks, loop-off (cap 0) | **0** — replayed, same identity | 7 |
| installed-product drill | **~8** — one generation, one verification, up to three repair pairs | 16 |
| **total** | **~56** | 177 |

**The hard ceiling for the block is 120 live model calls.** It is not the worst case, and
that is deliberate: crossing it means decision 3's identity did not hold or the loop is
behaving very differently from the recorded four runs, and either is a thing the operator
should hear about before more is spent. The session **halts and re-asks** at 120 rather
than continuing. Call counts are read from each card's printed `provider calls`, never
estimated.

**A fact that shortens the fixture arm and is worth recording for its own sake:** exactly
**five** of the twelve fixtures have a failing requirement at iteration 0 —
`alarm-ack-level-not-edge`, `cylinder-clamp-debounce-units`, `modbus-tx-counter-rollover`,
`pid-reset-leaves-integral-term`, `vfd-speed-error-wrong-source`. `0097` decision 4 bought
four runs and chose *"the four runs that demonstrate anything ... because the loop only has
something to repair on a fixture whose verification failed"*. It got four of the five.
**`pid-reset-leaves-integral-term` is the one it missed**, and it is the only fixture in the
set on which this block can watch a repair land for the first time.

## Decision 11 — the close is LOCAL-ONLY, and the evidence says so rather than absorbing it

`0095` is in force: `docs/verification/GITHUB_PAUSED.md` carries `Mode: LOCAL-ONLY`, the
GitHub account is out of Actions minutes, and `close-block.ps1` closes through preflight →
evidence → tick with no ledger entry, no push and no CI watch. The evidence records that as
a **stated deviation from RC-2, RC-3 and RC-4**, on the shape every Phase 13 close has used
since `P13-E`. `-WhatIf`'s mode line is read before the real run; a `PUSH` or `HALT` where
`LOCAL-ONLY` was expected is a halt.

## What this record does NOT decide

- **Whether the loop helps.** That is the *result*, and `0081` decision 5 is explicit that
  its direction is not a gate: *"if Verify/Repair does not improve the pass rate on ST,
  that is a recorded finding, not a blocker."* The `P9-H` precedent governs — a drill
  allowed to fail, answered by fixing or by recording, never by declaring around. This
  record fixes the method **before** the number exists, which is the only time fixing it
  is honest.
- **The real-project half of the golden set.** `0092` decision 5 settled it — the
  proprietary corpus does not leave the machine, the deterministic half is what runs, and
  *"2.0.0's headline measurement at `P13-L` runs on the deterministic half only and its
  evidence must say so."* It says so.
- **Whether the public corpus becomes an eval target.** Nothing under `eval/` references
  `testdata/public/` today. This block **ingests** it in the installed-product arm and
  writes no task against it: a golden task on a new corpus needs a recorded generation, a
  requirement set and an approval, which is another block's work. Named and left, as a
  candidate.
- **`P13-H3`.** `0103` decision 4 and `0104` both record that `P13-L` is **not**
  re-pointed at it, and nothing here re-opens that. The drill needs the report and the
  trace *displayed*, which `P13-H2` delivers; it does not need the tool to tell a deleted
  trace from one never written.
- **A retention rule for the six producers under `AUTOMATIONAI_DATA_DIR`.** `0038`
  decision 4's deferral stands. This block adds no producer: `backend/eval/**` writes only
  into directories its caller hands it, and the installed-product arm writes through the
  product, which already owns its own.
- **`POST /repair`.** Still the hollow address `0097` decision 1 left standing.
- **`API_VERSION`.** `0081` decision 4: it stays `1.0.0` and disagreeing with the package
  version at 2.0.0 is correct. No envelope opens here.

## Consequences

- **2.0.0's mandatory measurement has a method, in commands, fixed before the number
  exists.** The alternative was a session inventing it beside the result.
- **`0097` decision 6a's sentence is corrected in place by decision 1.** It said `P13-L`
  measures by flipping `AUTOMATIONAI_REPAIR_ENABLED`; in the harness that flip is inert.
  The record is not edited — `0097` stands as written and this decision governs where they
  disagree.
- **The fixture arm's loop-off half was paid for on 2026-08-25 and nobody knew.** Decision
  3 turns a committed card into an arm of a measurement it was not written for, and makes
  the session prove that rather than accept it.
- **`P13-M` is unblocked once this closes**, and it will cut 2.0.0 against a drill that ran
  on the installed product rather than on a checkout.
- **A capability gap gets its second measured sighting**: two of nine golden answers cannot
  be repaired because they could never be applied, and the loop cannot reach a request that
  needs a container the product cannot create.
