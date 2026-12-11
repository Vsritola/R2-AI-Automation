# 0115 — The prover joins the repair loop: as long as it takes, the trace on the record, and the first prompt to reach version 2

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-I`. A **gate** record, in the shape `0094`, `0107`, `0109`, `0113` and
  `0114` used: written before the block runs, answering the questions the row would
  otherwise halt on. `P14-I` is `spec:-` **by design** — `0114` standing obligation 6
  says so in terms — so this record and the brief beside it are the whole of this
  session's output. No product code, no tick.
- **Model:** Opus 5 — `0080` decision 5's default. Section 5 of `run-block` was examined
  against this row's own diff surface and the finding is in decision 9: **one listed
  surface is reached** (the untrusted-content declaration in a system prompt, `0031`
  decision 5), which is why decision 7 exists and why this record had to be written
  before a single line of the prompt moved.
- **Helper agents:** the question was **not put** this session. The session's standing
  instructions carry *do not call the Agent tool unless the user requested it* and *do
  not use workflows or deep-research unless the user requested it*, and the operator did
  not ask — the same condition `0099`–`0102`, `0107`, `0109`, `0110`, `0111`, `0113` and
  `0114` cite for *not put*, and therefore **not** a decline: **the run does not
  advance.** Ultracode was ON and does not override the standing instruction. It was
  said in the gate message rather than spending one of four `AskUserQuestion` slots on a
  foregone conclusion; this session had five substantive questions and the cap is four,
  which is the concrete reason the slot mattered.
- **Supersedes / amends:** it **amends `0097` decision 6b** — the repair loop's deadline
  is no longer the fixed 900 s that arithmetic produced, because the arithmetic's input
  changed (decision 1). It **falsifies one line of `BLUEPRINT_V2_5.md`** and hands it to
  `P14-K` rather than editing it (decision 2), on `P14-B`'s precedent. It **amends
  nothing in `0108`**: the wire shape of `Counterexample` does not move, and decision 3
  moves the Python classes between modules with the schema byte-identical. It leaves
  `0107` decision 3's answer intact — the counterexample's **home** is the verification
  report, and decision 5 adds a *second* record of a *different* event.
- **Related:** `0097` (the repair loop: decisions 1, 2, 5, 6, 6a, 6b, 7, 8 are all
  touched below), `0110` (decisions 1 and 5, both binding on this row by name), `0109`
  (decisions 3, 5, 6b, 8), `0108` (decisions 1, 2, 4, 6), `0107` (decisions 1 and 3),
  `0111` (the two verification settings this row now spends), `0104` (the witness, and
  the wrapping this row copies), `0102` (`RepairTrace` as a served contract), `0103`
  decision 2, `0043` (no `innerHTML`), `0042` decision 6 (the storage-key census),
  `0031` decisions 5 and 6 (the untrusted-content declaration; the prompt version stamp
  and the harness gate), `0044` decision 1, `0060`, `0081` decision 4, `0085` decisions
  2 and 3, `0080` decisions 2, 3 and 5, `0095` (pushes paused), `0020` decision 6.

## Context

`BLUEPRINT_V2_5.md` §9.2 ends its symbol-mapping clause with six words this product has
never executed: counterexample traces render in the original ST symbol names, *"then
feed the Repair agent as readable traces."* `P13-K` discharged the first half in a spike
and wrote the second half down as a finding — the rendered trace *"reads in the
engineer's own symbols … A Repair agent could consume that trace as it stands"* — and
`P14-F` shipped the producer. Nothing consumes it.

Four measurements taken at this gate say how far apart the two halves are, and each was
derived rather than recalled:

- **The repair package has no prover vocabulary at all.** A whole-word search for
  `engine`, `Counterexample`, `run_property` or `EngineOutcome` over
  `backend/app/repair/**.py` returns **zero matches and exits 1** — the passing shape of
  an absence check, stated with its exit code because a search that finds nothing and a
  search that aborted look identical. The loop calls the LLM checker directly
  (`coordinator.py:333`) and the prover runs only in the separate `/verify` job.
- **`repair_st.md` has no vocabulary for a trace either.** A case-insensitive search for
  `counterexample`, `trace`, `prover` or `refut` over the file returns **zero matches,
  exit 1**.
- **The loop's internal checks store no report.** `run_repair_loop` calls
  `verify_generated_code` and never `write_report`. So a refuting run the fixer was shown
  would exist **nowhere on the machine** unless the repair trace carries it. That single
  fact is what makes decision 5 a real question rather than a duplicate of `0107`
  decision 3.
- **No prompt in this product has ever been edited after the commit that created it.**
  All five — `formalize.md`, `generate_st.md`, `repair_st.md`, `requirements.md`,
  `verify_st.md` — are at `version: 1` with **exactly one commit each**. `P14-I` is the
  first edit of a shipped prompt in this product's history, and decision 7 is about what
  that costs.

## The five questions, and the answers

Put at the approval gate, 2026-08-28, under `0080` decision 3. Every one was posed in
plain language with its costs named and a recommendation, because an answer to a
question the operator did not understand is not an answer — it is the model granting
itself the decision, which `V1_SLICE_MASTER_PLAN.md` §11.4 lists as must-stay-
human-gated. **The executing session transcribes these rather than re-putting them.** Four went in one block; the
fifth was a re-put, and why is worth recording.

| # | Question | Answer |
|---|---|---|
| Q1 | Where the prover's time inside the loop comes from | *direction, not a selection* — re-put as Q1b |
| Q1b | How far this block goes for jobs that run for hours | **Wait as long as it takes, ask less often** (recommended) |
| Q2 | How much of the refuting run survives into the repair record | **Record it in full and show it** (recommended) |
| Q3 | What to do about the rule that a changed prompt must be scored | **Change it, version 2, hand the scoring to the next block** (recommended) |
| Q4 | The session's shape | **Write the brief and stop** (recommended) |

**Q1 was answered with direction that exceeded every option, and the answer was right
about the options.** Verbatim:

> Sounds like 3 is the same as 2 but with more time? We want quality over speed, it
> takes as long as it takes to reach the  highest possible quality.

It **is** the same. Option 2 kept the thirty-minute page ceiling and the ten-minute
prover limit and let the arithmetic refuse rounds; option 3 kept the prover limit and
raised the ceiling. The second is the first with a bigger number, and putting both as
distinct choices was a fault in how the question was framed, not in how it was read —
reading each option label alone and asking what single thing changes if it is chosen
would have caught it before it was sent.

The move `0030` and `0031` set the precedent for was taken: identify the one fork inside
the direction that has real cost, deliver the cheap richness unasked, and re-put only the
expensive fork. The cheap richness — the prover keeps its full per-requirement limit
inside the loop, nothing is shortened to fit a clock, and the loop's own bound is derived
from the work rather than chosen — is **decision 1**, taken without asking. The expensive
fork was that at full strength one generation can honestly need hours, and a page that
gives up, or a tab that is closed, loses the job to the engineer even though the server
finishes it and stores the answer. That was Q1b, and it was answered on the
recommendation.

## Decision 1 — the prover runs inside the repair loop at full strength, and the loop's deadline is derived from the work instead of fixed at 900 s

**There is no other source for a counterexample.** The loop runs inside the generation
job (`0097` decision 1), and `/verify` runs *after* generation, so at the moment the
fixer is called no verification report exists. A second address that produced one was
refused twice already, and for a reason that has not changed: `0097` decision 1 and
`0108` decision 1 both found that a proof stored under a second job type is a proof
nothing can fetch, and making it fetchable is a second result path — which for the apply
gate is a `run-block` §5 halt. So the prover runs in the loop or the row cannot be
built.

**What the operator's direction settles.** *Quality over speed, as long as it takes.* The
prover is given the engineer's own per-requirement limit from the `P14-F2` settings panel
(`0111`), unchanged and unshortened. Nothing is divided, capped or squeezed to fit a
clock.

**What that costs, stated as arithmetic rather than as a worry.** With the iteration cap
at `BLUEPRINT_V2_5.md` §9.1's default of 3, one job runs one generation call, four
verifications and three repairs. Each model call's worst case is
`STRUCTURED_MAX_ATTEMPTS` (3) × `DEFAULT_TIMEOUT_SECONDS` (300 s) = **900 s**. Each
verification additionally poses `N` formal properties at `T` seconds each. So

```
worst case  =  900  +  4x900  +  3x900  +  4xNxT   =   7200 + 4NT  seconds
```

- `N`=1, `T`=600 (the shipped default): **9 600 s — 2 h 40 m.**
- `N`=12, `T`=600 (the `eval/defects/` fixture count `P14-J` drills): **36 000 s — 10 h.**

**`0097` decision 6b's number is therefore amended, and the amendment is a change of
input, not of rule.** That decision derived the loop's 900 s deadline as *page ceiling
1800 − one call's worst case 900*, and its rule — *a deadline checked before a call must
leave room for the worst case of the call it is about to permit* — is untouched and still
binds. What changed is that the permitted step is no longer one model call: it is one
model call plus `N` prover runs. Keeping 900 with the shipped defaults would make the
loop start **at most one round with one formal property and none at all with two**, which
is the option the operator declined.

**So the loop derives its own window.** Before the first round, with `cap`, `N` and `T`
all in hand, it computes the worst case above and uses it. Precisely:

- With **no** formal property posed, `resolve_deadline_seconds()` returns exactly what it
  returns today — the 900 s constant, or `AUTOMATIONAI_REPAIR_DEADLINE_SECONDS`. 2.0.0's
  behaviour is byte-for-byte unchanged on the path that has no prover work to do.
- With properties posed, the window is the **larger** of that value and the derived worst
  case, so an operator who has deliberately set a small deadline is never overridden
  upward without having asked for the prover, and is never cut short by it either.
- Both existing deadline checks stay exactly where they are and keep their rule. The
  check before a verification now accounts for the prover runs that step will make; the
  check before a repair call accounts for one model call, as it always did.

**This adds no public contract**: no path, no request field, no `contracts/` schema,
nothing on the graph store's write surface. It is a `V1_SLICE_MASTER_PLAN.md` §6.4
in-flight determination recorded here because three later rows read it, and the test that
pins it is named in the brief's `E2`.

**The prover is not separately switchable, and that is deliberate.** `0108` decision 1
named an environment toggle as the available relief and said it was *"not built here,
because nothing reads it yet"*. It is still not built, and the reason is that the switch
already exists twice over: the loop ships **off** (`0097` decision 6a), and the prover
does nothing inside it unless a requirement carries a `formal_property` that a human
drafted, reviewed and approved through `P14-G`'s and `P14-H`'s screens. A third switch
would gate a path that two deliberate human acts already gate. A later block that
measures a need for one may add it under `0108` decision 1's standing authorisation; this
record does not foreclose it and does not spend it.

## Decision 2 — the page waits while the job runs and asks less often as it ages; the give-up condition stops being an attempt count

**Q1b, answered: wait as long as it takes, ask less often.**

`backend/app/ui/app.js` polls at `POLL_INTERVAL_MS` = 1000 for `POLL_MAX_ATTEMPTS` = 1800
attempts and then gives up. Against decision 1's worst case that ceiling is short by a
factor of five in the mild case and by twenty in `P14-J`'s. Raising the count is not the
fix on its own: at one request per second a ten-hour job is thirty-six thousand requests
for a page that is doing nothing but waiting.

**Answered in two parts, and they are one change.**

1. **The interval backs off as a job ages.** Fast while a person is watching something
   happen, slow once it is plainly a long run. The schedule is the block's to choose and
   the brief requires a test to pin it, because a backoff nobody pinned is a number that
   drifts.
2. **The give-up condition becomes unreachability, not elapsed attempts.** The page keeps
   asking while the server keeps answering and the job row still says the job is running;
   it gives up when the endpoint stops answering for a bounded run of consecutive
   attempts. `BLUEPRINT_V2_5.md`:129's other clause — *"the interface never hangs on a
   dead endpoint"* — is what this preserves, and it is the clause that actually matters:
   a page that waits out a working server is patient, and a page that waits out a dead
   one is hung. They are different conditions and the current code cannot tell them
   apart, because an attempt count answers neither.

**The inequality that clause states is then satisfied by construction rather than by
arithmetic.** `BLUEPRINT_V2_5.md`:129 requires the page ceiling to exceed the server's
worst case *"or the page abandons a job the server is still running and advises a reload
that discards the only copy of the job id."* With no wall-clock ceiling there is nothing
left to be exceeded. The failure the clause exists to prevent is prevented more strongly,
not less.

**One blueprint line is falsified by this and is handed to `P14-K`, not edited.**
`BLUEPRINT_V2_5.md`:129 reads, in part, *"a page that polls once a second for **1800
attempts — thirty minutes**"* and *"The page ceiling must exceed the server's worst case
of 3 × 300 s"*. Both halves stop being true at this block. `BLUEPRINT_V2_5.md` is
**read-only** per `CLAUDE.md` and the version cut is where declarations are trued up —
exactly the route `P14-B`'s two falsified lines took to `P14-K`'s row at `0114`'s gate.
The substance of the clause is met either way, and **this gate writes it into `P14-K`'s
row rather than leaving it for the executing session to remember** — that row already
carries two falsified lines from `P14-B` on the same footing, and this is the third.

**What this block does NOT do about long jobs**, named so nobody reads an omission into
the answer: the page still cannot **find a running job again**. Close the tab or reload
and the work is finished and stored on the machine, and the engineer has no way back to
it. Four `*_STORAGE_KEY` values exist on the page today —
`automationai.session-token`, `automationai.window-size`, `automationai.graph-view`,
`automationai.auto-check` — and **none of them is a job id**, so re-attaching is a fifth
key plus reconnect handling, which is a feature of its own. It was put as an option at
the gate and not taken, on the stated ground that it makes this two blocks rather than
one. Decision 11 writes it to the board's *Candidates* section.

## Decision 3 — the three counterexample models move to `backend/app/verification/models.py`, and the wire does not move at all

Decision 5 puts a `Counterexample` on a repair-trace model. `Counterexample`,
`CounterexampleState` and `CounterexampleAssignment` live in
`backend/app/routes/verify.py` (lines 229–283), and a pydantic field needs the real class
at class-creation time — a deferred import cannot serve one.

**The cycle is real and was proven at this gate, not inferred.** Three module-scope
edges:

```
backend/app/routes/verify.py:63       from backend.app.routes.generate import (...)
backend/app/routes/generate.py:70-72  from backend.app.repair.coordinator import ...
                                      from backend.app.repair.models import RepairTrace
```

so `repair/models.py` importing `routes/verify.py` closes the ring. This is the same
cycle `coordinator.py:191` already dodges with a call-time import for
`produced_containers`, and that dodge is unavailable here.

**Answered: the three classes move down to `backend/app/verification/models.py`, and
`routes/verify.py` imports them from there.** That module is below both routes — its own
imports are `graph.models`, `llm.structured`, `requirements.models` and
`verification.spans` — and `repair/` already imports it for `ResolvedClaim` and
`count_claims`, so no new edge is created in either direction.

**The wire is byte-identical and that was measured.** The counterexample is **inlined** in
`contracts/schemas/VerificationReport.schema.json` with no `$ref`, and `Counterexample`
appears **zero** times in `contracts/openapi.json` (grep exits 1). A pydantic schema is
built from the class name and its fields, neither of which moves. `0108`'s declared shape
is untouched, and `test_envelope_freeze.py` is the thing that proves it rather than this
sentence.

**Why not the alternatives.** Defining a second counterexample shape inside `repair/` is
two definitions of one thing, which is how two shapes drift; `0110` decision 5 has already
had to bind consumers to read `assignments` one particular way, and a second declaration
is a second place for that to be got wrong. Leaving them in `routes/verify.py` and
rebuilding the model at runtime makes the import order load-bearing in a package that
already has one deferred import for the same cycle.

**`0108` decision 2's merge rule is not reopened and `routes/verify.py` stays its owner.**
Only the class definitions move; `build_report`, `_merged_item`, `_merged_notes` and
`_counterexample` stay exactly where `P14-F` put them.

## Decision 4 — the loop's failure set is the **merged** one, and the merge is `routes/verify.py`'s, reached the way the loop already reaches that module

The loop counts today with `count_claims(outcome.claims)` — the LLM checker's verdicts,
and only those. With the prover in the loop that is no longer the truth of the run.

**Answered: the loop builds the same merged report the `/verify` job builds, through
`build_report`, reached by the call-time import `coordinator.py:191` already uses; its
failure set is the merged `fail` items, and its stopping rule counts those.**

Three consequences, each stated because each is a behaviour change a reader would
otherwise have to derive:

- **A proof beats an opinion, in the loop as on the report.** `0108` decision 2's rule
  applies unchanged: where the prover reached a verdict it wins, `producer` is `engine`,
  and the checker's superseded verdict is preserved in `notes` as a sentence. So the loop
  will now repair a requirement the LLM checker passed, when the prover refutes it. That
  is the row's entire purpose.
- **`all_pass` becomes honest.** Today it means *the checker found no failures*; with the
  prover posed it means *neither producer found a failure*. Terminating on the checker's
  opinion alone, after the prover had refuted something, would be the loop reporting
  success for a run it had proof was wrong.
- **`unverifiable` is not a failure and is not fed back.** It joins `unknown` on `0097`
  decision 2's side of the line: recorded for a person, never handed to the agent that
  writes code. `0096` decision 7's meaning is unchanged — a statement the engine makes
  about the language, not a finding about the code — and there is nothing in it for a
  fixer to act on.

**The apply seam widens by one function that already exists.** The prover needs
`engine_sources(ApplyResult, project=...)`, and the loop's `ProduceContainers` protocol
returns `tuple[ContainerText, ...]`. `P14-F` already split `produced_application` (the
whole `ApplyResult`) from `container_texts` for exactly this reason one block earlier, so
the product side needs no new apply work — the loop asks for the result it was already
throwing away, and the apply gate still runs once per iteration.

**The harness keeps a loop with no prover in it, deliberately.** `ProduceContainers` has
two non-test implementations, both in `backend/eval/repair.py` (lines 507 and 810), and
neither has an `ApplyResult` or a graph store to give — the harness replays transcripts
over a fixture store and a scratch workspace. So the prover step is injected the way
`produce` is: an optional seam defaulting to the product's, and **absent means no
prover**, which is what the harness gets and wants. A measuring stick that files down the
thing it measures measures nothing, and a harness that spawned NuSMV would no longer be
replaying anything. `test_eval_task_arm.py`'s named-caller pin over `run_repair_loop`
(`score_answer`, `drive_and_check_spans`) is not disturbed by adding a keyword argument.

## Decision 5 — the repair trace carries the refuting run in full, the schema moves with it, and the freeze test is extended one level down

**Q2, answered: record it in full and show it.**

**`0107` decision 3 is not being reopened.** That gate asked where the counterexample
*lives* and answered *on the verification report*, declining the repair trace as its home.
This is a different document answering a different question. The trace's own promise, in
`RepairFailure`'s docstring, is: *"Every field here is a field `build_repair_prompt` puts
in front of the agent, so the trace answers what was the agent actually told rather than a
reconstruction of it."* Once a counterexample is put in front of the agent, a trace
without it makes that promise false — and because the loop's internal checks store no
verification report, there is no other document in which the proof that drove a repair
could be found. The choice was between recording it and having no record of it at all.

**`RepairFailure` gains the counterexample, optional and omitted when absent**, mirroring
`VerificationItem.counterexample` exactly (`0108` decision 6): present only when the
prover refuted the property, omitted rather than sent as null.
`contracts/schemas/RepairTrace.schema.json` is updated in the same change. This is an
**additive** opening of a frozen contract, which is halt-grade under `CLAUDE.md` and is
why it is written here rather than decided in flight, and it is what `0107` decision 3's
*additive only* principle permits. **`API_VERSION` does not move**; the envelope stands at
**28 paths and 33 schemas**, re-derived at this gate, and no schema **file** is added.

**A gap in the enforcement was found at this gate and is closed by this block.**
`test_envelope_freeze.py::test_the_repair_trace_schema_and_its_model_agree` compares the
trace's properties and required set, then the **iteration's** — and stops. `RepairFailure`
is one level further down (`iterations[].failures[]`), carries seven properties, all
required, `additionalProperties: false`, and **is compared by nothing**. A field added to
the model and not to the schema would leave preflight green. The populated round trip in
`test_repair_trace_route.py` would catch it only if its fixture happened to populate the
new field, which no rule makes it do. So this block extends the comparison one level down
**as a general rule over the nested shape**, not as an assertion about the one field it is
adding — the same reasoning `P14-H`'s `E2` used for the error-box lists: naming one id
would not stop the next block hitting the same wall.

**`0110` decision 5 binds this consumer by name and is obeyed literally.**
`assignments` is stored and rendered as an **ordered array**, never collapsed into a
symbol-keyed map and never de-duplicated. One ST symbol appears once per SSA version — the
real trace `P14-H` measured has one symbol repeated twelve times in a single state, and
those are twelve separate writes within one scan, not a bug. A consumer taking *the last
entry for a symbol* gets an arbitrary intermediate.

## Decision 6 — the repair-history pane draws it, and the pane is the one that already exists

The second half of Q2's answer. `renderRepairTrace` (`app.js:3325`) already draws each
iteration's failures, its unknown ids and its warnings, all with `textContent`. The
refuting run joins that card, folded away, in the shape `P14-H` built for the verification
pane one screen over — the same summary line naming the property, the engine, the state
count and whether the trace loops, and the same prose sentence explaining the repeated
symbol, because twelve consecutive rows naming one signal read as a defect and are not
one.

**`0043`'s no-`innerHTML` rule extends to the new view by name.** Every string it draws —
a symbol, a value, a property, an engine banner — reached the page from a child process or
a model reply by way of the backend. There is no sanitiser on this page and there must not
need to be one. `P14-H` took the pin from three views to six; this block adds its own and
the pin covers it.

**No sixth section and no new browser storage key.** The pane is inside the existing
review section; the fold is a `<details>` element, not a preference. `0042` decision 6's
census stays at four.

## Decision 7 — `repair_st.md` is edited, moves to **version 2**, and the scoring it owes is handed to `P14-J`

**Q3, answered: change it, version 2, hand the scoring to the next block.**

Three facts make this a governance question and not a formatting one:

- `BLUEPRINT_V2_5.md` §11 requires the evaluation harness to be run *"mandatorily before
  changing any default prompt or default model"*, and `0031` decision 6 records that
  version 1 is the first subject and *"the `:116` gate becomes enforceable for version 2
  onward"*. **This is the first prompt in the product's history to reach version 2.**
- The declaration must change. `0031` decision 5 makes the untrusted-content declaration
  in a system prompt **safety-critical**, and `repair_st.md`'s enumerates what the agent
  is given: *"the produced code, the requirement text, the failure notes and the
  engineer's request"*. A refuting run is none of those, and it is attacker-reachable in
  the ordinary way: every symbol in it is an identifier lifted from the engineer's own
  project. Leaving it off the list is the one input the tool itself generates going
  unnamed.
- **Editing the prompt or the user prompt invalidates twelve recorded conversations we
  paid for.** `transcript_key` is a SHA-256 over `system + NUL + prompt`
  (`backend/eval/transcript.py:112-116`), so both halves are in the key.
  `eval/repair-transcripts/` holds **12** files, and the `loop-on-*` scorecards were built
  from them. A replay miss raises `TranscriptMissError` and never falls back to a live
  call (`0091` decision 3).

**And the invalidation is silent by construction, which is the part that had to be
written down.** **No test under `backend/tests/` instantiates `ReplayProvider`** — the
only occurrence is a docstring at `test_eval_verification.py:412`. The transcripts are
replayed by the on-demand harness CLI (`backend/eval/__main__.py`) and by nothing
preflight runs. So preflight stays green while the paid baselines quietly stop
reproducing, and nothing anywhere would say so. This record is where it is said.

**What the answer buys.** The version stamp goes on telling the truth about which text
ran — it is the only field a future harness could attribute a score by, and `0031`
decision 6 built it for exactly that. The owed scoring stops floating: `0114` standing
obligation 2 has carried *"nothing scores any of them"* unowned across many blocks, and it
now names a concrete subject and a concrete owner. `P14-J` is the 3.0.0 acceptance drill
and is going to re-run the prover-on and prover-off arms against real models regardless,
so the re-recording is scheduled work rather than new work.

**What it costs, unhidden.** Between this block closing and `P14-J` running, the twelve
repair transcripts and the two loop scorecards built on them do not reproduce. The brief
requires the evidence to say so in those words and requires the block to leave the
transcripts **untouched** — re-recording them is `P14-J`'s, under `P14-J`'s own
authorisation and its own model budget, and overwriting a paid baseline from a different
run is the mixing failure `test_the_task_arm_s_directories_are_none_of_the_paid_ones`
exists to prevent.

**`eval/**` therefore stays `forbidden` to this block, not one byte edited.**

## Decision 8 — the whole run goes into the prompt, in order, uncollapsed

Not a gate question; determined here with its reason, because the alternative is the kind
of choice that looks like a tidy-up and is a data loss.

`0109` decision 3 stores every state's **whole valuation**, carrying values forward,
precisely so a consumer does not have to reconstruct one. `0110` decision 5 forbids
consumers to key or collapse `assignments`. Feeding the fixer a change-only view would
undo the first and feeding it a symbol-keyed map would breach the second, and the trimming
would be applied to the one document `0107` decision 3 kept structured so that the Repair
agent would not be *"parsing English back into states"*.

**The size is measured, not assumed.** The real trace `P14-H` measured is 2 states of 33
rows — 66 rows over 22 distinct symbols. The worst case is larger: `0110` decision 1
records that an in-subset `ARRAY[0..255]` prints element by element, and that one ST
symbol can render eleven times per state. That worst case is bounded in practice by the
same thing that bounds everything else here — a model that big is a model the prover is
unlikely to finish inside the engineer's limit, and an unfinished run poses no trace at
all. `build_repair_prompt` already sends whole container files unbudgeted, so this adds no
new *kind* of unboundedness; the brief requires the assembled prompt to be captured in the
drill so the real number is on the record rather than in this paragraph.

## Decision 9 — the `run-block` §5 examination, against this row's own diff surface

Run against the diff surface rather than against the row's lane, because a gate record's
safety-critical list can be short and an omission makes no claim — nothing re-derives its
way to a surface nobody named.

| §5 surface | Reached? |
|---|---|
| Interlock | No. No controller path exists; §9.3 is deferred whole |
| Auth / token | No. Both routes inherit the router's protection and `auth.py` is `forbidden` |
| Job Object | No |
| Path guards | **Read, not written.** `engine_sources` calls `resolve_readable_source` and skips what it refuses; that behaviour is `P14-F`'s and is called unchanged |
| The apply / serialization gate | **Reached only as an existing caller.** The loop already drives `apply_generated_code` once per iteration through `produced_containers`; this block asks the same call for the result object it already built. `backend/app/apply.py` is `forbidden` |
| MCP exposure | No |
| **The untrusted-content declaration in a system prompt** | **YES — decision 7.** `0031` decision 5 |

**One surface is reached, and it is the reason this record exists in this shape.** A block
touching the declaration halts and takes a decision record however reversible the change
looks (`0020` decision 6, re-expressing `0008` §2.2 rule 3). Decision 7 is that record,
written before the block starts, so the executing session finds the question decided
rather than meeting it mid-edit.

**The model is `0080` decision 5's default and not the frontier floor.** The floor applies
to the §5 list, and what this block does to the one listed surface is **add an item to an
enumeration** — the declaration's rule, its overriding force and its scope are untouched.
The brief makes the declaration's survival an exit criterion asserted against the
**rendered** prompt, which is `0094` decision 4's shape and is stronger than a file read:
what protects the product is the string that reaches the transport.

**One thing is adjacent to the list without being on it**, called out rather than filed
away: `repair_st.md` is the prompt for the agent that **writes code that is applied to a
machine control project**, and this block hands it a new input produced by a child
process. The existing rules that guard that — *a repair makes the requirement true, it
never makes the check go away*, and the five forbidden evasions under it — are not
weakened, not reworded and not reordered by this block, and the brief pins each of the
five by name.

## Decision 10 — the live drill, its bounds, and `OBSERVED:` not conferred

The row cannot be closed on unit tests. Everything new here is a behaviour of the whole
chain: a property drafted and approved, a change generated, a prover refuting it, a fixer
told about the refutation, and a second round proving the repair. Green route tests and a
first real click that 422s is a lesson this repository has already paid for.

**The drill is real, live, and deliberately configured small.** The shipped defaults stay
full-strength; the drill lowers the prover limit through the settings panel and sets the
iteration cap to 1 through its environment variable, so the drill costs at most **four
model calls** and finishes in minutes rather than hours. That is a measurement of the
mechanism, and the brief says so in those words — it is **not** a measurement of how often
the loop helps, which is `P14-J`'s and is bought under `P14-J`'s authorisation.

**`OBSERVED:` is NOT conferred**, on `0074` decision 4 / `0101` decision 10 / `0102`
decision 4 / `0114` decision 5's precedent: screenshots cannot be exported from this
session's tooling, and `run-block` §6 requires a conferring brief to enumerate every
exportable artifact by filename and SHA-256. The brief enumerates what **is** exportable —
the backend log from the launch line onward, the browser's own network log, the stored
repair trace read back, the assembled repair prompt captured before the call, and the
stored verification report — and every claim is backed by one of those, digested per
`0060` (staged first, digest the stored blob, or labelled untracked).

## Decision 11 — two candidates are named and written to the board, and neither is this block's

- **Re-attaching to a running job.** Decision 2's named cost. A fifth storage key holding
  the job id, plus reconnect handling, so a closed tab or a reload can find a ten-hour job
  again. Put at the gate as an option and declined on the ground that it makes this two
  blocks; recorded here so the declining is a decision rather than an omission.
- **Making `0110` decision 3's silent fallback observable.** Untouched by this block and
  now slightly more load-bearing: an `EngineOutputError` inside the loop means the fixer is
  told nothing about a property the prover was asked, and the arm is indistinguishable on
  the wire from no property having been posed. `0110` decision 3 named this cost, left it
  open, and created no row; this record does the same and says so twice rather than
  letting the second block walk past it.

**Both were written into `PROGRESS.md`'s *Candidates — named, not yet owned* section at
this gate**, each with the verdict stamp that section requires, so neither depends on a
later session remembering it. They are candidates and not rows: `board.ps1` parses any
checkbox line as a board row and would demand seven fields, and neither has an id, a lane
or a dep yet. Neither is `P14-I`'s diff (`CLAUDE.md`, Scope).

## What this record does NOT decide

Named so that no later block reads an omission into it:

- **`TraceabilityMatrix.proof_results`.** Still declared and empty. `0108` decision 3's
  standing obligation is untouched and unowned. It is the natural home for *requirement ↔
  proof result* and this block does not claim it.
- **`VerdictStatus`.** Still three-valued. `0109` decision 5 stands, and the fourth wire
  value is still produced only by `_WIRE_STATUS` in `routes/verify.py`.
- **The report store's or the trace store's retention policy.** `0038` decision 4 /
  `0096` decision 5's deferral stands. Decision 5 makes traces larger; that is named as a
  cost here and is not reopened.
- **`counterexample.origin`, or any wire field labelling the repeated rows.** `0108`
  decision 4's shape is not reopened; decisions 5, 6 and 8 explain the repetition in prose,
  as `0114` decision 3 did one screen over.
- **The iteration cap.** `BLUEPRINT_V2_5.md` §9.1 fixes it at *"default 3, configurable"*
  and `0097` set both; neither moves.
- **Whether the prover inside the loop should be separately switchable.** Decision 1
  explains why not now, and `0108` decision 1's authorisation for one is left standing and
  unspent.
- **`0110`'s corpus sweep.** Owed by the next block that adds a **translation** rule.
  `P14-I` adds a *rendering into a prompt* and touches `backend/app/verification/smv.py`
  not at all, so it is not that block. Standing obligation 1 below says so.
- **Anything about the installer, the `v2.0.0` tag push, or `0056`.** `0095` governs the
  first two.

## Consequences

- **`PROGRESS.md` takes three edits at this gate and none afterwards.** The `P14-I` row
  gains its `spec:` pointer and the five gate answers transcribed as binding (`0080`
  decision 3); the `P14-K` row gains decision 2's falsified blueprint line beside
  `P14-B`'s two; and the *Candidates* section gains decision 11's two bullets. No status field moves; the row stays `todo`
  and `close-block.ps1` remains the sole writer of a tick. `proof:` stays `-`, because
  setting it opens the reverse-drift window and no evidence file exists yet.
- **`docs/plans/v2/P14-I.md` exists on disk**, which is `0085` decision 2's precondition
  for satisfying the one-block-one-context boundary with a context reset rather than a new
  process.
- **The prompt census stays at five files** and the *version* census moves from
  `1,1,1,1,1` to `1,1,2,1,1`. The first is asserted by
  `test_repair.py::test_the_prompt_directory_holds_the_repair_template`; the second is
  asserted by nothing today and the brief adds a pin.
- **The error-code census does not move.** It stands at **59**. This block coins no code:
  `0097` decision 6's safety property means every in-loop failure terminates the loop with
  `aborted` and a reason, and a prover that cannot run is `0110` decision 3's silent arm.
- **The envelope's path and schema counts do not move** — 28 and 33, and `API_VERSION` is
  still the string `1.0.0`. One existing schema file gains properties. The arithmetic is
  re-run at `P14-K` against the file, never from this sentence.
- **`P14-J` becomes unblocked by this row.** Its `dep:` is `P14-E`, `P14-F2`, `P14-H`,
  `P14-I`; the first three are `done`.
- **`P14-J` inherits three things by name**: the re-recording of the twelve repair
  transcripts (decision 7), the prover-on arm's time budget under decision 1's arithmetic,
  and the fact that its two arms are now *three* behaviours — prover off, prover on outside
  the loop, prover on inside it.

## Standing obligations this record opens or leaves standing

1. **`0110`'s corpus-sweep obligation is left STANDING, not discharged** — decision 4 of
   that record. Owed by the next block that adds a **translation** rule; `P14-I` is not
   that block. This is the **third** consecutive row to leave it standing (`P14-G`'s
   evidence was the first, `P14-H`'s the second), and saying so is the point.
2. **`0031` decision 5's evaluation-harness gate is now OWED AGAINST A NAMED SUBJECT**,
   and is handed to `P14-J` — decision 7. `repair_st.md` version 2 is the first prompt
   version in this product's history that the `BLUEPRINT_V2_5.md` §11 gate actually binds.
   The other four prompts remain at version 1 and remain unscored.
3. **The twelve committed repair transcripts and the `loop-on-*` scorecards do not
   reproduce** from the moment this block closes until `P14-J` re-records them, and
   **nothing in preflight will say so** — decision 7's silent-by-construction finding.
4. **`TraceabilityMatrix.proof_results` has no producer** — `0108` decision 3. Unowned.
5. **The three obligations `P13-M` opened remain untouched and still owed** — the `v2.0.0`
   tag push, the stale `dist/` tree, and the unmeasured 2.0.0 installed-file counts.
   `0095` governs the first.
6. **`DEF-60`** — the intermittent Windows engine-digest test failure — is open and
   unowned. This block may see it in preflight; seeing it is not owning it.
7. **`P14-J` and `P14-K` are both still unbriefed**, by design. A durable fact for either,
   found while `P14-I` executes, **cannot be forward-appended** — neither
   `docs/plans/v2/P14-J.md` nor `docs/plans/v2/P14-K.md` exists — and takes a new decision
   record, with the evidence saying so (`0085` decision 3).
8. **Pushes remain paused under `0095`.** This session commits locally and the tree ends
   clean. No ahead-count is stated here; re-derive it with `git status -sb`.
