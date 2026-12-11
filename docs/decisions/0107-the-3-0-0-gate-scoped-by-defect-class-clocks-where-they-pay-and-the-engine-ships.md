# 0107 — The 3.0.0 gate: scoped by defect class, clocks where they pay, and the engine ships

- **Date:** 2026-08-27
- **Status:** accepted
- **Block:** none — authoring session, the `0080`/`0081` shape. Authors this record, adds
  Phase 14 to `PROGRESS.md`, adds one candidate, and retires `ROADMAP.md`'s *"Gate record
  owed"* on the 3.0.0 row. **Executes nothing, ticks nothing, closes nothing.** Under
  `0095` it cannot push; the session ends with a local commit.
- **Model:** Opus 5 — `0080` decision 5's default, unchanged by this session (decision 6).
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks for them, which
  settles it before the streak does. `0101`/`0102`'s precedent: **this is not a decline and
  the run does not advance.** Ultracode was ON and does not override either.
  **The run stands where `0097` left it, at fifty-seven** — and the count is recorded
  wrongly on both sides of that: `0106` reads *"the fifty-fifth"* having been written two
  days after `0097` recorded fifty-six-then-fifty-seven, and this record's own header read
  *"put at the gate and declined — the fifty-seventh"* until it was corrected in the same
  session. Neither number was earned by a question anybody asked. A later record should
  anchor on `0097` and on `0099`–`0102`'s four explicit *not put* entries rather than on
  the nearest header.
- **Supersedes / amends:** nothing. It **discharges** `ROADMAP.md` line 34's *"Gate record
  owed, informed by 2.0.0's SMV spike"* and fills the first row of `0081`'s *Not decided
  here* — *"Contents of 3.0.0–6.0.0 beyond decision 1's table."* `0081` decision 1's
  one-line 3.0.0 entry is **expanded, not contradicted**. `0080` decision 5 is
  **re-derived and left standing** (decision 6). `0096` decision 7's reservation of
  `unverifiable` is **redeemed** (decision 3).
- **Related:** `0081` (the roadmap; decision 1's table is the entry this expands),
  `0080` (the operating model — gate at brief approval, autonomy tiers, model routing),
  `0087` (2.0.0's envelope record; the precedent this release repeats at `P14-A`),
  `0096` (the verification agent; decision 7 reserved `unverifiable` for this release),
  `0097` (the repair loop living inside a job — the shape decision 3 points `P14-A` at),
  `0070` (`resolve_external_binary` / `ensure_asset`, decision 2's digest pinning — this
  release is their first real caller), `0017` (`V1-DESCOPE-09`, discharged at `P14-B`),
  `0095` (cloud pushes paused; why this session commits locally),
  `0056` (installer publication — untouched, and this record must not be read as
  pre-answering it).

## Context — measured this session at `55824ad`

Every Phase 13 row is `[x]`. `v2.0.0` is tagged and the tag is local only; `origin/main`
stands at `287dae2` and this working tree is **ahead 51**, pushes paused under `0095`.
`PENDING_CI_RECORDS.md` carries **no** `### OPEN` entry. `MILESTONE_2_MASTER_OUTLINE.md`
§1.3 carries 47 bolded `DEF-nn` entries over lines 45–102, of which **8 carry no
`Status:` field at all** and **none** has a last `Status:` reading `open` —
`ROADMAP.md`'s *"2 open (`DEF-56`, `DEF-20`)"* is stale exactly as that file instructs a
reader to expect, `DEF-56` having closed at `P13-B`.

So the board is quiet and the next artifact is the one `ROADMAP.md` says is owed.

### What `P13-K` already settled, and why it changes the shape of this release

`P13-K` @ `41c98b2855411d99c13fcb9debf151d6ba69a0b9` exists precisely so this record is
written on evidence. Four findings, each restated here from that block's own machine
output rather than from its prose:

1. **57.2% (79/138) of constructs across twelve fixtures fall inside `BLUEPRINT_V2_5.md`
   §9.2's subset — and the distribution is bimodal.** Five fixtures sit at 0.0–14.3%,
   seven at 72.7–100.0%, and **zero** fall in the 58.4-point gap between. The dividing
   question is whether the block carries `REAL` state; `REAL` alone is 33 of the 59
   out-of-subset constructs. **Coverage steps, it does not scale.** The set median,
   73.86%, is a value no fixture is near.
2. **The engine works and its output is readable.** `conveyor-trip-delay-slows-estop`
   translates to a 154-line model on which NuSMV 2.7.1 returns the seeded defect as a
   two-state counterexample, rendered back into the engineer's own ST symbol names.
3. **In-subset does not mean defect-covered, and this is the largest obstacle.** §9.2
   places timers in the subset *as abstractions*; the spike's `TON_abs` takes exactly one
   parameter — the input — and carries no preset on any code line. So
   `cylinder-clamp-debounce-units`, **100% in subset**, holds a defect (`T#250S` where
   `T#30MS` was meant) that the subset **cannot express at all**.
4. **§9.2 does not mention fairness.** P4, a liveness property, fails on the spike's model
   because the abstracted timer may choose "not yet" forever. A translator built to §9.2's
   text as written would emit a false liveness counterexample on **every timer in the
   project**.

### What the frozen envelope already holds, derived from `contracts/` this session

The contract is unexpectedly well prepared for this release, which narrows the work:

| Surface | State at `55824ad` |
|---|---|
| `Requirement.formal_property` | `["string","null"]`, **no producer** — `0094` decision 5 left it null deliberately |
| `Requirement.kind` | enum already admits `timing` |
| `VerificationReport.items[].status` | enum already admits `unverifiable`; `0096` decision 7 reserved it for this release and `backend/app/routes/verify.py:304` says so in the code |
| `TraceabilityMatrix.rows[].proof_results` | declared, **no producer** |
| `POST /verify`, `GET /verify/{job_id}/result` | exist, consumed by the **LLM** verification agent since `P13-F` |
| `PINNED_ASSETS` | `{}` at `backend/app/external_assets.py:63` — the seam has never had a real caller |

**What has no slot anywhere is the counterexample.** `VerificationReport.items[]` is
`additionalProperties: false` over `req_id` / `status` / `evidence` / `notes`, and
`RepairTrace` is locked the same way. The single most useful thing `P13-K` produced has
nowhere on the wire to live. That is decision 3.

## Decision 1 — 3.0.0 is scoped by **defect class**, not by construct fraction

`P13-K`'s own instruction, adopted verbatim as this release's organising rule: *"3.0.0
should therefore be scoped by defect class rather than by construct fraction, and its gate
record should treat 57.2 percent as an upper bound on reach, not a forecast of yield."*

Three consequences that bind the rows below:

- **No row may state a coverage target as a construct percentage.** 57.2% is an upper
  bound on what the prover can *reach* and says nothing about what it will *catch*. Two
  of the two defects `P13-K` examined closely fall on opposite sides of that line and the
  in-subset fraction predicted neither.
- **Classification is per POU, never per project.** Finding 1 makes a project-level
  average close to meaningless: a POU is BOOL/enum/int logic or it is `REAL` logic, and
  essentially never a mix. `P14-C` builds the per-POU classifier, and it is the first
  real row of this release rather than a detail of the translator.
- **The accept-when is measured against planted defects**, not against constructs.
  `P14-J` mirrors `P13-L`'s two-arm shape: prover-on versus prover-off over the twelve
  `eval/defects/` fixtures, scored by which planted defects each arm finds.

## Decision 2 — timers get real clocks, but only where a requirement asks for timing

**Gate question, answered by the operator 2026-08-27:** *clocks only for timing
requirements.* Put with four options — clocks everywhere, clocks for `kind:timing` only,
declare timer-value defects out of scope in writing, or cost it with a second spike — and
answered with the second.

So the translator carries **two timer modes**:

- **Abstraction** (`P13-K`'s `TON_abs`) is the default and stays exactly as the spike
  proved it: sound for safety properties, and the reason finding 2's counterexample is
  trustworthy.
- **Bounded discrete clock** is selected when the requirement under proof has
  `kind == "timing"`. The preset survives translation, so `T#250S` and `T#30MS` no longer
  produce the identical model.

**Why this and not the other three.** Clocks everywhere pays the state cost on every
timer in every proof — `P13-K` prices one `T#2S` preset at a 10 ms scan at roughly 200
counter states, and timers multiply against one another — for a benefit that only
`kind:timing` requirements can collect. Declaring timer-value defects out of scope was the
honest cheap option and remains recorded here as the fallback if `P14-E` measures the cost
as prohibitive on a real POU; what it forfeits is that `Requirement.kind`'s `timing` value,
already in the frozen contract, could never be proved by anything. A second spike was
declined because `P13-K` already points at the hybrid and the measurement `P14-E` needs is
one it will take anyway.

**The one option that was never on the table**, restated from `P13-K` so it cannot be
rediscovered as an argument: *"Silently keeping the abstraction and reporting timers as
'verified' is the one option that would be dishonest."* A proof run under the abstraction
reports timer-value claims as `unverifiable`, never as `pass`.

**`P14-E` carries a named halt.** If the bounded clock makes a real POU intractable, that
block halts to this record rather than quietly narrowing the mode — and the fallback above
is what it halts *to*.

## Decision 3 — the counterexample rides on the verification report, and the envelope opens by **addition only**

**Gate question, answered by the operator 2026-08-27:** *add a field to the verification
report.* Put with four options — a report field, flatten it into `notes`, carry it in the
repair trace's independently-versioned file, or defer to `P14-A` — and answered with the
first.

**This record decides the principle. It does not write the schema.** That is exactly
`0081` decision 4 → `0087`'s division of labour at 2.0.0 and it is repeated deliberately:
the frozen HTTP envelope is halt-grade per `CLAUDE.md`, so the exact delta takes its own
record, written by a block, against the contract rather than against this prose.

The principle, binding on `P14-A`:

- **Additive only.** No path, method, schema or property is removed or narrowed. `P13-M`
  re-derived the 2.0.0 cut the same way — 5 paths and 6 schemas added, **0** removed —
  and concluded `API_VERSION` does not move. The same arithmetic must be re-run at
  `P14-A` and again at `P14-K`, and **`API_VERSION` moving is a halt**, not a decision a
  block may take (`0077` decision 6).
- **The counterexample travels with the finding it explains.** Flattening a structured
  trace into `notes` would discard the structure that made finding 2 the strongest result
  in the spike, and would leave the Repair agent parsing English back into states.
- **`unverifiable` is emitted for the first time**, redeeming `0096` decision 7. Its
  meaning is unchanged and remains distinct from `unknown`: `unverifiable` is a statement
  the *engine* makes about the language — a construct outside the subset — while
  `unknown` stays a statement a *model* makes about itself.

**Three questions this record deliberately leaves to `P14-A`**, because each is a public
contract and none is determined by the answers above:

1. Whether the engine runs inside the existing `/verify` job — the shape `0097` chose for
   the repair loop inside generation — or as its own job type.
2. Whether one `VerificationReport` carries both the LLM agent's items and the engine's,
   or the engine produces its own report and the two are joined downstream. Today the
   report has exactly one producer; this release gives it a second.
3. Whether `TraceabilityMatrix.proof_results` gains its producer here or stays declared
   and empty. It is the only pre-shaped slot this record does not claim.

## Decision 4 — NuSMV ships in the installer; nuXmv stays a user-supplied drop-in

**Gate question, answered by the operator 2026-08-27:** *ship NuSMV in the installer.*

- **`PINNED_ASSETS` gains its first entry** and `resolve_external_binary` / `ensure_asset`
  get their first real caller since `P9-A` built them. `0070` decision 2's digest pinning
  at resolve time is the mechanism, unchanged.
- **`V1-DESCOPE-09` is discharged at `P14-B`** — *"verification-engine binaries confined
  to a whitelisted `bin\`; never download, extract or generate an engine binary at
  runtime."* `0017` lists its re-add point as *"v2 — seams 3 and 4"*, and this is where
  those seams acquire a caller. The other nine `V1-DESCOPE` clauses are **untouched** and
  remain 6.0.0's per `0081` decision 1.
- **Licensing is unchanged and is not re-litigated.** §9.2 already settles it: NuSMV is
  LGPL and is the packaged engine; nuXmv is not redistributable for commercial use without
  an enterprise agreement and stays an optional drop-in placed into `bin\`. `P14-B`
  documents the drop-in path; it does not ship nuXmv.
- **The engine `P13-K` ran was operator-supplied and unpinned** — NuSMV 2.7.1, outside the
  working tree. `P14-B` is what makes a result reproducible from a commit rather than from
  a machine.
- **This is not installer publication.** `P5-B` stays `cut` and `0056` stands verbatim, on
  `P10-A`'s precedent: bundling a binary into a locally-built installer adds no tag
  trigger and no `contents: write` grant. A later session must not read this decision as
  permitting either.

## Decision 5 — the fairness constraint is an implementation obligation, not an open question

Finding 4 is recorded here so no block rediscovers it as a defect: **the translator emits a
`FAIRNESS` (or `JUSTICE`) constraint per abstracted timer**, and any `F`/`AF` property run
without one is meaningless. `P14-D` carries it.

This is stated as an obligation rather than put to the operator because it is not a fork —
§9.2 is silent, the omission produces a false counterexample on every timer, and there is
no second defensible behaviour. It is exactly the class `V1_SLICE_MASTER_PLAN.md` §6.4
allows to be settled in the plan: reversible, no public contract, and `P14-D`'s liveness
test pins it.

## Decision 6 — `0080` decision 5 is unchanged, and the v2.0.0 review is a candidate

Both put to the operator 2026-08-27 and both answered narrowly, which is why they are
recorded rather than absorbed.

**Model routing does not move.** The operator's words at the first gate were *"in the
future we will use Fable alone instead of helpers, and run it in 120k sections."* Put back
with three scopes — everything from Phase 14 on, the review only, or model-and-helpers-but-
not-sectioning — and answered **"just the re-run of the review."** So `0080` decision 5
stands verbatim: Opus 5 default, Fable 5 as the recorded escalation, frontier floor for
safety-critical surfaces. Helper agents continue to be **asked at each gate and declined**,
which is what the running count in every record header measures. The Fable-alone /
120k-section instruction attaches to the review candidate and to nothing else.

**The v2.0.0 review is a candidate, not a row.** It was launched 2026-08-26 and it
**failed silently**: workflow `wf_ea7f74e0-eb4` logged 36 `started` and 36 `failed`, three
rounds of twelve at 16:08Z, 16:33Z and 20:51Z, every agent terminated by `rate_limit`
HTTP 429. **No finding was produced, nothing was committed, `HEAD` never moved.** Its
twelve dimensions survive in the transcripts and are carried onto the candidate bullet so a
re-run does not re-derive them. Put to the operator as row-first / row-last / candidate and
answered **candidate**, on the board's own terms: it has no owner and no dependency, and
`PROGRESS.md` says a candidate is *"named, not yet owned."*

**Stated plainly, because the operator chose it with the trade-off in front of them:**
3.0.0 will be built on v2.0.0 code that has had no adversarial read. Derived this session
over `v1.0.0..55824ad` — 119 commits, 481 files, 97,856 insertions against 231 deletions —
and split, because the headline number is mostly not code:

| Area | Files | Insertions |
|---|---|---|
| `backend/app`, `backend/eval`, `backend/prompts` | 39 | 11,646 |
| `backend/tests` | 24 | 11,306 |
| `docs/**` (records and evidence) | 86 | 40,400 |
| `testdata/**`, `eval/**` (the public corpus and fixtures) | 302 | 31,164 |

**The unreviewed surface that matters is the first row: 39 files, 11,646 lines**, with a
test suite of comparable size that has itself never been read for weakened gates — one of
the twelve dimensions. Phase 13 closed on a passing preflight, an acceptance drill on the
installed product, and per-block evidence. That is the assurance this release inherits, and
it is not a review.

## Decision 7 — Phase 14, eleven rows

Added to `PROGRESS.md` by this session. Short-form per `0080` decision 6; briefs live under
`docs/plans/v2/` and are **not** authored here — they are batch-authored at their own
approval gates, per `0080` decision 3, and the fresh-session boundary between authoring and
executing is unchanged.

| Row | Lane | Dep | Scope |
|---|---|---|---|
| `P14-A` | PLAN | `P13-M` | The 3.0.0 envelope record; decision 3's three open questions |
| `P14-B` | L4 | `P13-M` | Ship NuSMV; `PINNED_ASSETS`; `V1-DESCOPE-09` discharged |
| `P14-C` | L3 | `P13-M` | The per-POU subset classifier — decision 1's first row |
| `P14-D` | L3 | `P14-C` | ST→SMV translator, symbol map, per-timer fairness |
| `P14-E` | L3 | `P14-D` | The bounded-clock mode for `kind:timing`; named halt |
| `P14-F` | L3 | `P14-A`,`P14-B`,`P14-D` | Run the engine; counterexample on the report; first `unverifiable` |
| `P14-G` | L3 | `P14-A` | The requirement formalizer — `formal_property` gains a producer |
| `P14-H` | L2 | `P14-F`,`P14-G` | The page: approve a property before it runs; show the proof and its trace |
| `P14-I` | L3 | `P14-F` | Feed the counterexample to the Repair agent |
| `P14-J` | L3 | `P14-E`,`P14-H`,`P14-I` | The 3.0.0 acceptance drill, scored by defect class |
| `P14-K` | L4 | `P14-J` | The 3.0.0 version cut |

**`P14-G` is safety-critical** — it is a fourth agent system prompt, and `0031` decision 5's
untrusted-content declaration plus `run-block` §5 put it at the frontier floor with a
mandatory halt rather than an in-flight decision. `0096` decision 6 is the precedent.

**No row is `auto`.** `P14-C`/`P14-D`/`P14-E`/`P14-F`/`P14-I` touch no L1 path, but the
autonomy tier is conferred by a brief and none exists yet; `0080` decision 3's default of
`attended` therefore holds until a brief grants otherwise.

## Consequences

- `ROADMAP.md`'s 3.0.0 row loses *"Gate record owed"* and gains a pointer to this record.
  The other four *"Gate record owed"* entries are untouched.
- `PROGRESS.md` gains Phase 14 and one candidate. The three standing obligations `P13-M`
  opened — the `v2.0.0` tag push, the stale `dist/` tree, the unmeasured 2.0.0 installed-
  file counts — are **unchanged and still owed**; nothing here discharges them.
- `PINNED_ASSETS` stops being empty at `P14-B`, which makes `resolve_external_binary`'s
  earlier steps non-vacuous for the first time. `0070` decision 3 recorded them as
  provably vacuous for the CLI provider; that finding is about the provider and is not
  disturbed.
- `VerificationReport` acquires a second producer at `P14-F`. Every claim in `0096` about
  "the model" as the report's source becomes a claim about one of two producers, and
  `P14-A` is where that is written down.

## Not decided here

- **The exact schema delta for the counterexample field** — decision 3; `P14-A`'s work,
  against the contract.
- **Where the engine runs, and whether the report has one producer or two** — decision 3's
  three questions.
- **The bounded clock's scan-time basis and state budget** — `P14-E` measures it on a real
  POU. This record fixes the *rule* (clocks when `kind == "timing"`), not the arithmetic.
- **Anything about 4.0.0–6.0.0.** `0081` decision 1's table stands; each takes its own
  gate record. In particular the **Production Safety Interlock** remains 4.0.0's and
  remains bound by §9.3's rule that it is built in the same change as the first controller
  write. Nothing in 3.0.0 reaches a controller.
- **Installer publication.** `P5-B` stays `cut`; `0056` stands.
- **When the v2.0.0 review runs.** Decision 6 makes it a candidate; promoting it is the
  operator's call.
- **When cloud pushes resume.** `0095` decision 7: the operator, and nobody else.
