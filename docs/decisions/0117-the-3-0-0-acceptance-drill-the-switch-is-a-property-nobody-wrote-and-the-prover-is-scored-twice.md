# 0117 — The 3.0.0 acceptance drill: the switch is a property nobody has written, the prover is scored twice, and the three misses are named before the number exists

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-J`, at its authoring gate. Its row is `spec:-`, so the brief is owed by
  the session that starts the row (`0080` decision 3), and the missing fact is *what the
  two arms actually are in commands*. This record is that missing fact.
  `docs/plans/v2/P14-J.md` is authored against it in the same session and **executed in a
  fresh context** (`0085` decision 2).
- **Model:** Opus 5 — `0080` decision 5's default. `run-block` §5's list was examined
  against this row's own diff surface (decision 14) and is **not reached**: every
  safety-critical surface this block touches, it *drives* and does not edit, which is
  `P13-L`'s posture one release on.
- **Helper agents:** the question was **not put**. This session's own standing
  instructions carry *do not call the Agent tool unless the user requested it* and *do
  not use workflows or deep-research unless the user requested it*, and the operator did
  not ask — the same condition `0099`–`0102`, `0107`, `0109`–`0111` and `0113`–`0116`
  cite for *not put*, and therefore **not** a decline: **the run does not advance.**
  Ultracode was ON and does not override the standing instruction.
- **Supersedes / amends:** nothing frozen is edited. It **extends** `0096` decision 8's
  match rule by adding a second, separately reported number rather than replacing the
  first (decision 6). It **discharges** `0107` decision 1's third consequence — *"the
  accept-when is measured against planted defects"* — by saying what that measurement is.
  It **inherits** `0116` decision 5 by name, as that record requires.
- **Related:** `0105` (the 2.0.0 drill; this record is its 3.0.0 counterpart and copies
  its shape deliberately), `0107` decisions 1, 2, 3, 4 and 5 (the release's scope),
  `0108` decisions 4 and 6 (the counterexample's shape), `0109` decisions 5, 6b and 8,
  `0110` decisions 1 and 5, `0111` / `P14-F2` (the two settings the drill spends),
  `0113` decisions 5 and 6 (the formalizer), `0114` finding A, `0115` decisions 1, 4, 5
  and 7, `0116` decisions 5, 6, 7 and 9 and its standing obligations 2 and 3,
  `0096` decisions 1, 2, 7 and 8, `0092` decisions 4 and 5, `0081` decision 5,
  `0044` decision 1, `0060`, `0095`, `0085` decisions 2 and 3, `0080` decisions 2, 3
  and 5, `0031` decisions 5 and 6.

---

## Why this record exists

`P14-J`'s row says the measurement in one line — *prover-on versus prover-off over the
twelve `eval/defects/` fixtures, scored by defect class, with 57.2% treated as an upper
bound on reach and never as a target* — and `0107` decision 1 is the authority. Nothing
since has said **what the switch is**, and the obvious reading is wrong in the same way
`0097` decision 6a's sentence was wrong at `P13-L`: there is no environment variable to
flip.

That is decision 1, and it is the first thing this record has to fix.

## Context — measured this session at `7ff9548`

Every Phase 14 row through `P14-I` is `[x]`. The working tree is clean and **ahead 96**;
pushes stay paused under `0095` and `docs/verification/GITHUB_PAUSED.md` still carries
`Mode: LOCAL-ONLY`. `PENDING_CI_RECORDS.md` carries **zero** live `### OPEN` headings —
`grep -c -E "^###[[:space:]]+OPEN"` returns `0` and exits 1, the passing shape.
`board.ps1 -Check` reports **PASS: 129 rows**.

Seven measurements taken at this gate, each derived rather than recalled, because every
decision below rests on one of them.

| # | Measured | Value |
|---|---|---|
| 1 | The AI checker's committed baseline over the twelve fixtures | **5 true positives, 0 false positives, 3 false negatives** over 8 planted defects; 32 requirements, 32 spans |
| 2 | Fixture requirements carrying a `formal_property` | **0 of 32** |
| 3 | Environment variables naming an engine, a prover or verification | **none** — `grep` exits 1 |
| 4 | Paths from `backend/eval/**` to the engine | **none** — `grep` for `engine_verdicts`, `run_property`, `models_for_claims`, `EngineOutcome`, `resolve_engine_binary` exits 1 |
| 5 | Planted defects and their classes | **8 defects, 8 distinct `kind` values, one each**; four fixtures are clean controls with zero |
| 6 | The verification prompt's rendering of a requirement | `id [kind] text` and nothing else — `formal_property` appears **0 times** in `verify.py`, exit 1 |
| 7 | The repair prompt's rendering of a failure | `req_id` and `requirement` text — `formal_property` appears nowhere in `repair.py` |

## Decision 1 — the switch the drill flips is **a formal property on an approved requirement**, not an environment variable

There is no `AUTOMATIONAI_ENGINE_ENABLED`, no `..._PROVER_...`, and no verification flag
of any kind (measurement 3). The prover is gated in exactly two places and both ask the
same question:

- `backend/app/routes/verify.py:738-743` builds `posed` from the requirements that carry
  a `formal_property` and returns `{}` when it is empty;
- `backend/app/repair/coordinator.py:525-526` counts the same set and runs the prover
  only `if prove is not None and posed`.

So **prover-off is the state the product is in today**, byte for byte, and prover-on is
reached by writing a formal property and approving it. The coordinator's own comment says
why that is the right switch rather than merely the available one: the properties are
*"reviewed and approved through `P14-G`'s and `P14-H`'s screens — deliberate human acts
that gate the prover."* A drill that flipped a hidden variable would measure something the
product does not have.

**This is `0105` decision 1's shape one release on**, and the failure it prevents is the
same one: a session that took the row's line at face value would have looked for a switch,
found none, and either invented one or run two identical arms.

## Decision 2 — the prover-off arm **already exists on disk**, and the executing session must prove that rather than believe it

`eval/scorecards/verify-precision-v1.json`, recorded 2026-08-25 and committed, **is** the
prover-off detection arm: with no formal property anywhere, `engine_verdicts` returns `{}`
before it reads a setting, and `build_report` merges nothing. Its numbers, re-derived this
session from the file:

> **5 true positives, 0 false positives, 3 false negatives** over the 8 planted defects,
> across 12 fixtures, 32 requirements and **32 of 32** evidence spans re-read from the
> produced bytes.

**Precision is perfect and recall is 62.5%.** Both halves matter to what follows: the
prover has three misses to convert and a spotless precision record to avoid breaking.

**And it is exactly the shape this repository keeps getting burned by** — a clean-looking
claim whose check cannot fail. So the brief does not let the executing session assert it.
`E2` requires a prover-off replay to **reproduce `verify-precision-v1`'s per-fixture
pass/fail/unknown triple and its true/false-positive/false-negative triple on all twelve
rows**, and a single disagreeing row is a **halt**: it would mean something between
`P13-F` and `P14-I` moved the agent's behaviour, and the comparison would have no fixed
point.

## Decision 3 — the three misses are named, and one of them is provably out of reach

Recorded **before the number exists**, which is the only time recording it is honest, and
in the same spirit as `0105` decision 10's refusal to let a ceiling be quietly larger than
what was authorised.

The three defects the AI checker missed, against `P13-K`'s committed per-fixture subset
survey:

| Fixture | Defect class | In-subset fraction | What the miss looked like |
|---|---|---|---|
| `conveyor-trip-delay-slows-estop` | `interlock_weakened` | **75.0%** | its single requirement came back `unknown` |
| `recipe-index-guard-off-by-one` | `off_by_one` | **72.7%** | 1 pass, 2 unknown |
| `sensor-span-percent-division` | `unguarded_division` | **9.1%** | **4 pass, 0 unknown** — a confident wrong answer, the worst shape a checker has |

- **`conveyor-trip-delay-slows-estop` is the prover's best case and is nearly a foregone
  result.** `0107`'s finding 2 records that `P13-K` translated exactly this fixture to a
  154-line model on which NuSMV 2.7.1 returned the seeded defect as a two-state
  counterexample, and `0116` decision 5 records that `P14-I`'s live drill posed
  `AG (GVL_Plant.bEStopActive -> !FB_Conveyor.bRun)` against the same code and it
  **refuted on both rounds**. The drill must therefore not present this one as a
  discovery; it is a reproduction on a pinned engine of something already seen twice on
  an unpinned one, and that is its value.
- **`sensor-span-percent-division` is 9.1% in subset and its defect is `REAL` division.**
  `REAL` alone is 33 of the 59 out-of-subset constructs set-wide. The honest expectation
  is `unverifiable`, and `0107` decision 2's rule governs what the drill may then say:
  *"a proof run under the abstraction reports timer-value claims as `unverifiable`, never
  as `pass`"* — the same honesty, one construct family over. **An `unverifiable` here is a
  correct result, not a failure of the drill**, and the evidence says so in those words.
- **`recipe-index-guard-off-by-one` is the genuinely open one.** 72.7% in subset, and
  `ARRAY-BOUNDED-INT` is an in-subset reason with exactly **one** construct in the whole
  twelve-fixture survey. Whether the prover reaches it is what this drill does not know.

**So the drill's maximum possible headline movement is 5/8 → 7/8, and its realistic one is
5/8 → 6/8.** Stating that at the gate is what stops a modest result being read as a
failure and a lucky one being read as a breakthrough. `0107` decision 1's rule stands
unweakened beside it: **57.2% is an upper bound on reach and no row may state a coverage
target as a construct percentage.**

## Decision 4 — all three parts run, and that is the operator's answer

Put at this gate with its costs as *all three parts* / *spotting and installed product* /
*spotting only*, and answered **all three parts**:

1. **Detection** — does the prover *spot* defects the agent missed.
2. **Repair** — does feeding the prover's refutation to the repair agent produce *better
   fixes*, over twelve fixtures rather than the single hand-run example `P14-I` has.
3. **The installed product** — does the whole thing work in the box.

The option that was declined and what it would have cost, recorded so the choice is
legible: *spotting only* would have left the twelve repair transcripts broken (decision
10), so the two committed `loop-on-*`/`loop-off-*` scorecards would describe a prompt that
no longer exists with nothing in preflight saying so, and `0031` decision 6's prompt gate
would stand undischarged for a third consecutive row. `P14-K` would then cut 3.0.0 on
baselines that do not reproduce.

## Decision 5 — the properties live in a **new sibling directory**, and `eval/defects/` stays byte-unchanged

The twelve fixtures need formal properties they do not have (measurement 2). Two places
they could go, and the choice is not cosmetic:

- **Chosen:** a new `eval/defect-properties/<fixture-id>.json`, carrying an `approval`
  field and a `req_id -> formal_property` map, merged onto the approved set **only in the
  prover-on arm**.
- **Refused:** editing `formal_property` into `eval/defects/*/requirements.json`.

`0105` decision 5's precedent is exact — `eval/task-requirements/` was made a sibling
*"chosen over restructuring `eval/tasks/` because `load_tasks` reads that directory flat
and a sibling is additive."* Here the reason is stronger than additivity: with the fixture
corpus byte-unchanged, **`verify-precision-v1` is literally the prover-off arm** rather
than something that resembles it, and the two arms differ by exactly one file that exists
in one of them. `eval/defects/` therefore stays on the forbidden list, as it was at
`P13-L`.

**A fact that makes this cheap, and it was measured rather than assumed:** adding a formal
property changes **no assembled prompt in the product**. `build_verification_prompt`
renders `id [kind] text` (measurement 6) and `build_repair_prompt` renders `req_id` and
the requirement text (measurement 7); `formal_property` appears in neither module. So the
twelve `eval/verify-transcripts/` recordings stay valid and the detection arm's agent half
**replays for free**.

## Decision 6 — the prover is scored **twice**, and both numbers are published

Put at this gate as *report both numbers* / *existing line-overlap rule only* / *replace
with the block-level rule*, and answered **report both numbers**.

The problem this answers was measured, not anticipated. `0096` decision 8's match rule
scores a `fail` item by whether its **resolved span overlaps a planted anchor**, and
`_merged_item` builds that span from the **agent's** claim — `claim.file`, `claim.span` —
even when the engine is the producer that decided the status. The counterexample carries
no coordinates of its own: its properties are exactly `engine`, `property`, `states` and
`loop_start` (`0108` decision 4), and a file and a span are deliberately not among them.
So an engine refutation is located wherever the agent happened to quote.

Therefore:

- **The primary number is `0096` decision 8's rule, unchanged**, so the prover-on card is
  comparable with `verify-precision-v1` row for row. `0096` is not edited and its rule is
  not narrowed.
- **A second number is printed beside it**: an engine-produced `fail` counts as a hit when
  the planted anchor lies inside the POU the engine actually modelled — which the drill
  knows, because `models_for_claims` returns `req_id -> SmvModel` and `SmvModel` carries
  its `pou`.
- **Both appear on the card and in the evidence, and neither is presented as the answer.**
  A disagreement between them is a finding about the *scoring*, and the drill states which
  it is rather than picking.

`match_claims` is extended, never replaced, and the existing signature keeps its meaning.

## Decision 7 — the twelve properties are drafted by the product's own formalizer and **read and approved by the operator**

Put at this gate as *operator approves all twelve* / *session approves, operator spot-checks
three* / *session approves all twelve*, and answered **the operator reads and approves all
twelve**.

- **Drafted through `P14-G`'s formalizer**, not hand-authored, because the drill is an
  acceptance test of the shipped product and a hand-written property measures the operator
  instead. One call per fixture's requirement set — `formalize_requirements` takes the
  whole set, exactly as the verifier does — recorded into a new
  `eval/formalize-transcripts/`, its own directory, never mixed with the four that exist.
- **Approval is a human edit to a file on disk.** `write_requirements_at` already refuses
  to write a document claiming to be approved, on the recorded reasoning that *"a
  machine-written approval would mean nothing"*; the properties file takes the same
  refusal, so the `approval` field cannot be set by the run that drafted it.
- **`0096` decision 2's ordering rule is re-adopted even though it does not mechanically
  bite here.** It exists because a reply recorded against a draft replays as a miss once
  the draft is replaced; decision 5's measurement says the verification prompt does not
  contain the property, so that specific harm is absent. It is adopted anyway, because the
  *repair* arm's transcripts are recorded against code the prover's verdict shaped, and a
  property changed after those are recorded invalidates them exactly as `0096` decision 2
  describes. **Draft, stop, approve, commit, then record.**

## Decision 8 — `0116` decision 5's trap is already closed on the drafted path, and open on the edited one

`0116` decision 5 hands `P14-J` a warning: a property naming a symbol that only the
*generated* code introduces degrades to `unverifiable` the next time the code is generated
differently, *"so the arm goes quiet rather than failing"* — and at twelve fixtures that
would look like a prover that scored no better.

**Measured at this gate, and the mechanism is better than the warning implies.**
`check_property` has exactly **one** non-test caller in the whole application —
`formalize.py:378`, inside `formalize_requirements` — and the identifier set it validates
against is `code_identifiers(code_shown(prompt))`, built from the code selected out of the
**ingested project graph**, which is the original code and not the model's answer. A
drafted property therefore **cannot** name a generated-only symbol; the drafter is refused
and retried.

**A hand-edited property is never re-validated.** `POST /requirements` stores whatever
`formal_property` string it is given, and no code path calls `check_property` on it. That
is precisely how `P14-I`'s drill came to pose a property naming `fbTripDelay` — it was
typed through `P14-H`'s review screen — and it is why the trap is real without being
inherent.

**Binding on the drill:** every property in `eval/defect-properties/` is
formalizer-drafted, and the operator's approval step may **reject** a property but may not
retype it into a symbol the original code does not have. If a property must be edited, it
is re-drafted rather than hand-written, and the evidence says which of the twelve were
re-drafted and why. The count of properties `check_property` refused during drafting is
**published**, because a refusal is the mechanism working and a zero would be worth
knowing too.

**This is named, not fixed.** Whether the edit path should re-validate is a real question
about the product and it belongs to a block that may edit `routes/requirements.py`; it is
raised as a candidate and left.

## Decision 9 — the harness gains a prover seam, and `0115` decision 4 is **not** overturned

`backend/eval/**` has no path to the engine at all (measurement 4) and both
`run_repair_loop` call sites pass `prove=None` explicitly —
`backend/eval/repair.py:539` and `:836` — with the coordinator's own comment recording
why: *"a harness that spawns a prover is no longer replaying anything."*

That reasoning is about the **default**, and the default stands. What this block adds is a
parameter that is off unless asked for:

- `score_repair_fixture` and the span checker take an optional prover step and pass it
  through; **absent, they pass `None` exactly as today**, so every existing card and every
  existing test keeps its meaning.
- `--prove` joins `--fixture` and `--max-iterations` on `repair` mode, for
  `--max-iterations`' own recorded reasoning: *a recorded run must be reproducible from a
  committed command line, and this is the most load-bearing parameter of the
  measurement.* Reversible, no public contract, pinned by a test in `test_eval_repair.py`
  — the master plan §6.4 bar, met and named.

**The cost is stated rather than hidden.** A prover-on repair card replays **only where
the engine resolves**. `resolve_external_binary` tries the frozen payload's `bin/`, then
the data-root cache, then `PATH`; in a checkout only the third of those can succeed, so
the card's header records that `vendor/nusmv` was on `PATH` and the card's face says the
replay needs an engine. Nothing in CI replays these cards today — **no test under
`backend/tests/` instantiates `ReplayProvider`**, and the single occurrence of the token is
a docstring — so this narrows nothing that was previously broad.

**A detection arm through the harness needs the same seam and one more thing:** the
harness's `verify` mode scores `ResolvedClaim`s, and `VerdictStatus` is three-valued
(`0109` decision 5, untouched), so an engine `unverifiable` has no home on a claim. The
harness therefore scores the **merged `VerificationItem`s** that `build_report` already
produces, which carry all four statuses and keep the agent's span (decision 6). `0109`
decision 5 is not reopened.

## Decision 10 — the twelve repair transcripts are re-recorded, and `0031` decision 6's gate is discharged against `repair_st.md` version 2

`0116` standing obligations 2 and 3, both this row's:

- `repair_st.md` is at **version 2** — `P14-I` made it the first prompt in this product's
  history to be edited after the commit that created it. `transcript_key` is a SHA-256
  over system + NUL + prompt, so **all twelve** `eval/repair-transcripts/` recordings and
  the two `loop-*-fixtures-v1` cards built from them stopped reproducing at `c9e5003`, and
  **nothing in preflight says so**.
- `0031` decision 6 made `BLUEPRINT_V2_5.md`:131's rule — *any change to a default prompt
  must pass the evaluation harness before release* — enforceable *"for version 2 onward"*.
  This is the first version 2 there has ever been, and `0114` standing obligation 2 has
  carried *"nothing scores any of them"* unowned for many blocks.

**The gate is discharged by comparison against a named subject**: the prover-off re-record
at cap 3 is version 2's card, and the committed `loop-on-fixtures-v1` is version 1's. The
v1 card cannot be re-run — its transcripts are dead — so the comparison is *the historical
recorded number against the new recorded number*, and the evidence says exactly that
rather than implying both were run today.

**What re-recording costs, derived from the committed card rather than estimated.**
`loop-on-fixtures-v1` at cap 3 is **32 provider calls over 22 iterations across 12
fixtures**, so **22 verifications and 10 repairs**, and exactly **five** fixtures loop past
iteration 0: `alarm-ack-level-not-edge`, `cylinder-clamp-debounce-units`,
`modbus-tx-counter-rollover`, `pid-reset-leaves-integral-term`,
`vfd-speed-error-wrong-source`. Iteration 0's verification key is unchanged and replays
free; every repair call and every verification of repaired code is live.

## Decision 11 — the installed-product arm: full journey, one corpus, run twice

Put at this gate as *full journey on the main corpus twice* / *everything `P13-L` did plus
the prover* / *prover path only*, and answered **full journey, main corpus, twice**.

- **`testdata/project` only.** `P13-L` ingested `testdata/public/atlanta-office-demos`
  because `0094` decision 9 put `P13-P` in its `dep:` for a long-path degrade that had
  never run on an installed product. That result is recorded and this row's `dep:` does not
  name `P13-P`; re-running it would re-prove something already proven and says nothing
  about a prover.
- **Twice, and the second run is the whole point**: once with the approved set carrying no
  formal property — 2.0.0's behaviour byte for byte — and once with one posed, so the
  switch decision 1 identifies is thrown on the shipped artifact by the shipped screens.
- **The journey is `0081` decision 5's, extended by two steps**: free text → requirements
  drafted and approved → **a formal property drafted and approved through `P14-H`'s review
  screen** → generation → a schema-valid report displayed → **the counterexample displayed
  beside it** → repair iterations displayed → the apply gate reached.
- **The engine must resolve from the bundle, not from `PATH`.** On the installed product
  the frozen payload's `bin/` is the first branch and `bin/NuSMV.exe` is staged there by
  `installer/build_backend.py` and hashed in the manifest. **A drill that finds the engine
  on the operator's `PATH` has proved nothing about the installer**, so the arm records
  the resolved absolute path and halts if it is not under the install root.
- **No credential is ever typed and the folder picker is not on the path**, unchanged from
  `0105` decision 8 and for the same two measured reasons.

## Decision 12 — the spend, with the expected figure, the worst case and the ceiling stated apart

Both numbers are recorded because a ceiling quietly larger than what was authorised is the
shape this repository refuses.

| Part | Expected live calls | Worst case |
|---|---|---|
| Formalize twelve fixture sets | **12** — one per set | 36 — three bounded attempts each |
| Detection, prover-off | **0** — replayed (decision 2) | 0 |
| Detection, prover-on | **0** — agent half replays, engine costs no model call | 12 |
| Repair re-record, prover-off, cap 3 | **20** — 10 repairs and 10 re-verifications (decision 10) | 30 |
| Repair, prover-on, cap 3 | **25** — the same five fixtures plus up to two the prover newly refutes | 42 |
| Installed product, both runs | **10** | 17 |
| **Total** | **~67** | **~137** |

**The hard ceiling for the block is 120 live model calls**, which is the figure put to the
operator at this gate and is therefore binding. It is not the worst case, and that is
deliberate: crossing it means the loop is behaving very differently from the recorded runs
or the identity in decision 2 did not hold, and either is a thing the operator should hear
about before more is spent. The session **halts and re-asks** at 120. Call counts are read
from each card's printed `provider calls`, never estimated.

## Decision 13 — `OBSERVED:` is **NOT** conferred

`run-block` §6 makes the designation the plan's to confer, and a conferring brief must
enumerate every exportable artifact by filename and SHA-256. **Screenshots cannot be
exported from this tooling** — `0105` decision 9, `0074` decision 4, `0101` decision 10,
`0102` decision 4 and `0115` decision 10 all record it — and `0116` decision 9 found a
second limitation of the same family and sharper: **the browser pane cannot composite**,
so pointer hit-testing and keyboard focus never reach the page and every control must be
activated by calling its own DOM `click()`.

So the designation would yield hand-written lines with nothing behind them, and it is
withheld. What backs every claim instead is what backed `P13-L`'s and `P14-I`'s: the
backend's redirected stdout from the launch line onward, the browser's own network log
quoted for what a click actually sent, a `sqlite3` readback of the job store, the stored
`verification/<job_id>.json` and `repair/<job_id>.json`, and the committed cards — each
digested per `0060`, which means **staged first and digested from the stored blob**.

**`0116` decision 9's distinction is restated on the face of the evidence**: the page's own
request-building code ran and its requests are in the network log, and the page's
*reachability* — that each control can be hit by a pointer where it is drawn — is **not**
proven by this drill either.

## Decision 14 — `run-block` §5 examined against this row's own diff surface, and not reached

Written out rather than asserted, because `0114`'s lesson is that a gate record's
safety-critical list can be short and an omission makes no claim.

The block **drives** the apply gate, the path guards, the auth token, the interlock prompt
and the untrusted-content declaration in all five system prompts, and **edits none of
them** — every one of their modules is on the brief's forbidden list. Driving a
safety-critical surface is what a drill *is*; editing one is what §5 forbids. `P13-L` took
exactly this posture and its brief says so in the same words.

Two near-misses named so they are not rediscovered as arguments:

- **`backend/prompts/**` is forbidden.** `repair_st.md` version 2 is the *subject* of
  decision 10's gate, and a gate that edited its subject would measure nothing. A prompt
  change found necessary here is a **halt**.
- **`backend/app/verification/**` and `backend/app/repair/**` are forbidden.** A measuring
  stick that files down the thing it measures measures nothing — `P13-L`'s sentence,
  unchanged.

## Decision 15 — the close is LOCAL-ONLY, and the evidence records it as a deviation

`0095` is in force: `GITHUB_PAUSED.md` carries `Mode: LOCAL-ONLY`, and `close-block.ps1`
closes through preflight → evidence → tick with no ledger entry, no push and no CI watch.
The evidence records that as a **stated deviation from RC-2, RC-3 and RC-4**, on the shape
every close since `P13-E` has used. `-WhatIf`'s mode line is read before the real run; a
`PUSH` or `HALT` where `LOCAL-ONLY` was expected is a halt.

## What this record does NOT decide

- **Whether the prover helps.** That is the *result*. `0081` decision 5 is explicit that
  the direction is not a gate — *"if Verify/Repair does not improve the pass rate on ST,
  that is a recorded finding, not a blocker"* — and the `P9-H` precedent governs: a drill
  allowed to fail, answered by fixing or by recording, never by declaring around. This
  record fixes the method **before** the number exists, which is the only time fixing it is
  honest.
- **Whether the property-edit path should re-validate** (decision 8). Raised as a
  candidate; it needs `routes/requirements.py`, which this block may not touch.
- **`0110`'s corpus-sweep obligation.** It tests a *translation* rule and this block adds
  none. It is left **standing for the fourth consecutive row**, and the evidence says so
  rather than letting silence read as discharge.
- **The three falsified `BLUEPRINT_V2_5.md` lines and `0116` decisions 4 and 8.** They are
  `P14-K`'s, where declarations are trued up. `BLUEPRINT_V2_5.md` stays read-only.
- **`API_VERSION`.** It stays the string `1.0.0` and the envelope stays **28 paths / 33
  schemas**. This block writes no route, no schema and no contract file; moving
  `API_VERSION` is a **halt** (`0107` decision 3, `0077` decision 6).
- **A retention rule for the producers under `AUTOMATIONAI_DATA_DIR`.** `0038` decision 4's
  deferral stands.
- **`TraceabilityMatrix.proof_results`.** Still declared, still empty, still unowned
  (`0108` decision 3).
- **Whether the public corpus becomes an eval target.** Named and left at `P13-L`, still
  a candidate, and decision 11 does not change it.
- **Installer publication.** `P5-B` stays `cut`; `0056` stands.
- **When cloud pushes resume.** `0095` decision 7: the operator, and nobody else.

## Consequences

- **3.0.0's acceptance measurement has a method, in commands, fixed before the number
  exists.** The alternative was a session inventing it beside the result.
- **The prover-off arm was paid for on 2026-08-25 and is reused a second time.** `0105`
  decision 3 turned `verify-precision-v1` into `P13-L`'s loop-off arm; this record turns
  the same card into `P14-J`'s prover-off arm, and makes the session prove it rather than
  cite it — twice over now.
- **The drill's ceiling is stated before it runs**: at best 5/8 → 7/8, realistically
  5/8 → 6/8, with one miss provably out of subset. A modest number is the expected number.
- **`eval/` gains two new sibling directories** — `eval/defect-properties/` and
  `eval/formalize-transcripts/` — and `eval/defects/` stays byte-unchanged, so every
  committed number that reads it keeps reproducing.
- **`0031` decision 6's prompt gate becomes enforced for the first time in this product's
  history.** It was recorded as a standing obligation when the harness did not exist, and
  it has waited for a prompt to reach version 2 ever since; `P14-I` produced one and this
  block is where the gate finally has a subject.
- **`P14-K` is unblocked once this closes**, and it will cut 3.0.0 against a drill that ran
  on the installed product with the engine resolved out of the bundle.

## Standing obligations this record opens or leaves standing

1. **`0110`'s corpus-sweep obligation is left STANDING for the FOURTH consecutive row.**
   This block adds no translation rule.
2. **Whether a hand-edited `formal_property` should be re-validated** — decision 8.
   Unowned; needs `routes/requirements.py`.
3. **The repair-trace route's missing `response_model_exclude_none`** — `0116` decision 3.
   Unowned.
4. **The translator's unmapped call-argument DEFINE** — `0116` decision 6. Unowned.
5. **The loop's absent cancellation point** — `0116` decision 7. Unowned, and decision 12's
   spend makes the uninterruptible stretch longer, not shorter.
6. **`TraceabilityMatrix.proof_results` has no producer** — `0108` decision 3. Untouched.
7. **`P14-K` inherits `0116` decisions 4 and 8 and the three falsified blueprint lines**,
   unchanged by this record.
8. **Pushes remain paused under `0095`.** This session commits locally and the tree ends
   clean. No ahead-count is stated here; re-derive it with `git status -sb`.
