# 0119 — What the acceptance drill measured: one defect counted twice, and a property that was right about the model and wrong about the scan

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-J`, at `7083def95e036c755f2bb4a2c0737fd414ed6a14`, closed at
  `bbb1dd46e333085a00a4ffaa08dcb12a01052c1b`. Written **after** execution rather
  than at a gate, and it exists for the reason `0116` exists: `P14-J`'s own
  `write_set` made a new numbered record **conditional** on a durable `P14-K`
  fact turning up, `docs/plans/v2/P14-K.md` **does not exist**, and `0085`
  decision 3 therefore forbids forward-appending any of it to a brief. The
  evidence hands a fact to `P14-K` on its own face —
  `ev:v2-p14j-acceptance-drill.txt@7083def95e036c755f2bb4a2c0737fd414ed6a14`,
  line 727 — so the condition fired and this record is what it fires into.
- **Model:** Opus 5 — `0080` decision 5's default, as `0117` decision 14's
  section 5 examination fixed it for this row. No fix-attempt escalation was
  reached, so no elevation to Fable 5 was recommended.
- **Helper agents:** the question was **not put** this session. The session's own
  standing instructions carry *do not call the Agent tool unless the user
  requested it* and *do not use workflows or deep-research unless the user
  requested it*, and the operator did not ask — the same condition `0099`–`0102`,
  `0107`, `0109`–`0111`, `0113`–`0116` cite for *not put*, and therefore **not** a
  decline: **the run does not advance.** Ultracode was ON and does not override
  the standing instruction.
- **Amends / corrects:** `0116` decision 9, whose limitation was **measured false
  in this session** (decision 6 below). Nothing frozen is edited; the correction
  is recorded here, on the precedent `0118` set for `0117`'s two false sentences.
- **Related:** `0118` (decisions 1–4, all executed here), `0117` (decisions 1–15,
  the gate this row answered to), `0116` decisions 5, 6, 7 and 9, `0115`
  decisions 1 and 4, `0113`, `0110` decisions 1, 3 and 4, `0109` decision 8,
  `0108` decisions 2 and 4, `0107` decisions 1, 2 and 3, `0096` decision 8,
  `0095`, `0092` decisions 4 and 5, `0085` decisions 2 and 3, `0081` decision 5,
  `0060`, `0044` decision 1, `0031` decision 6.

## Context

`P14-J` ran the 3.0.0 acceptance drill: the prover off and on over the twelve
`eval/defects/` fixtures, in detection and in repair, then the whole journey twice
on the installed product. `0117` fixed the method before the number existed and
`0118` corrected the corpus the formalizer is shown. Everything below is what only
running it could show.

**The headline, because it governs how the rest reads:** the prover did not help.
`0081` decision 5 is explicit that the direction is not a gate and a drill is
allowed to fail; what follows is the mechanism, not an excuse.

## Decision 1 — one defect, counted twice: the formalizer names instances, the model knows only locals

The formalizer is shown the whole project and told to say **which instance** it
means, so it emits instance- or type-qualified paths. `models_for_claims` builds a
model of **one POU in isolation**, whose symbols are that POU's own local names.
The property then does not resolve, the engine answers `unverifiable`, and under
`0108` decision 2 that verdict **supersedes the agent's**.

Two of the three `unverifiable` reasons on the prover-on detection card are this
defect, quoted from the engine itself:

> `REQ-003: The model of FB_EdgeLatch does not represent 'PRG_Labeller.fbEdgeLatch.bIn'`
> `REQ-002: The model of FB_Vfd does not represent 'FB_Vfd.rSpeedError'`

The third is not this defect and is the honest case `0107` decision 2 protects —
`F_Clamp`'s `rMin` is `REAL` and out of the verifiable subset.

**It costs twice, and both halves are measured, not inferred:**

| | prover-off | prover-on |
|---|---|---|
| detection, 8 planted defects | **5 TP / 0 FP / 3 FN** | **4 TP / 0 FP / 4 FN** |
| repair, twelve fixtures at cap 3 | **4/12** repaired, 30 calls | **3/12** repaired, 27 calls |

Both regressions are the **same fixture**, `vfd-speed-error-wrong-source`, and the
same mechanism. In detection the engine's `unverifiable` superseded a correct
agent `fail`, turning a true positive into a false negative. In repair it did
worse than that: iteration 0 reported **zero** failing requirements, so the loop
**never ran a repair at all** on a fixture it had repaired without the prover.

**This is one finding, not two, and the fix is one change.** It needs
`backend/app/verification/**` or `backend/app/requirements/**`, both forbidden to
`P14-J`, so it is recorded and not fixed. The formalizer warned about it in its own
reply: *"If your checker cannot reference function-block internals, this property
will not resolve."*

**For whoever picks it up:** the two sides disagree about what a property may name,
and the choice is a real one — teach `models_for_claims` to build a model wide
enough for a qualified path, or constrain the formalizer to the POU it will be
checked against. This record does not decide it. `P14-K` is the version cut and is
**not** the row that fixes this.

## Decision 2 — a drafted property can be right about the model and wrong about the scan, and the loop then spends its whole budget

Demonstrated on the **installed product**, on the first property a person would
plausibly approve, not reasoned about.

The requirement: *reset dominates the latch.* The formalizer drafted
`AG (bReset -> !bLatched)`, which reads correctly and uses **local** names, so it
resolved and was checked. NuSMV 2.7.1 refuted it with a three-state run in which
`bReset` is TRUE and `bLatched` is still TRUE **in the same state** — because the
assignment establishes the relation on the **next** scan, and the property as
written asks about this one.

The engine is right about the model. The property is subtly wrong about the code.
The repair loop, told the requirement still fails, spent **all three** of its
repairs and terminated at the cap — 4 iterations, 7 model calls, on code the
verification agent judged correct.

The page already warns of this in its own words — *"a property that says the wrong
thing is proved or refuted just as confidently as one that says the right thing"* —
so the product is **not** silent about it. What this drill adds is that the warning
describes a **reachable, first-try outcome**, and that the cost lands as a fully
spent repair budget rather than as a visible error. `0116` decision 5 found the
same family of hazard from the other side (a property naming a generated-only
symbol); this is the timing side of it.

**Not a defect to fix here.** It is a property-authoring hazard, and the honest
response is that the review screen is where it is caught — which is what `P14-H`
built the screen for.

## Decision 3 — the CLI provider discards stdout on a non-zero exit, so a failure reports itself as `no stderr`

`AnthropicCliProvider.complete` raises `ProviderUnavailableError` on a non-zero
return code and carries **only stderr** into the message. A CLI that reports its
failure in its own JSON envelope on **stdout** therefore produces the message
`claude exited 1: no stderr`, and the reason is gone.

`P14-J`'s first prover-on repair run aborted 10 of 12 fixtures that way, having
spent 5 live model calls. The proximate cause is **not provable** from the bytes
the block captured, and the evidence says exactly that rather than guessing. The
same invocation, re-probed with the identical argv from the neutral working
directory, exited 0.

**Recorded, not fixed:** `backend/app/llm/**` is forbidden to `P14-J`. The change a
later row should weigh is small — carry a truncated stdout into the error when
stderr is empty — and its value is that an abort of this shape becomes diagnosable
instead of costing a re-run to characterise.

## Decision 4 — the formalizer is not deterministic on these inputs, and the committed set was NOT re-run to improve it

`alarm-ack-level-not-edge` drafted a property in a one-fixture run and **declined**
in the twelve-fixture run that produced the committed set;
`conveyor-trip-delay-slows-estop` behaved the same way. Same corpus, same prompt,
same model.

**The committed set is the twelve-fixture run, whatever it returned.** Re-running
until a better set appears is shopping for a sample, and a drill that shops for its
own inputs measures nothing. Six properties across twelve fixtures, 0
`check_property` refusals, 12 live calls.

A later row reading `eval/defect-properties/` should know the set is **one draw**,
not the formalizer's fixed answer, and should not treat a differing re-draft as
drift.

## Decision 5 — the prover-on repair arm records into its own transcript directory, and `P14-J`'s `write_set` does not name it

Taken in flight under `V1_SLICE_MASTER_PLAN.md` §6.4 and recorded here because it
is the block's single deviation.

`E7`/`E8` require a prover-off repair re-record and `E9` a prover-on run, both at
cap 3 over the same twelve fixtures, and **both record transcripts** — but the
brief names only one transcripts directory. A prover-on repair prompt carries the
counterexample and so hashes to a different `transcript_key`; recording it into
`eval/repair-transcripts/` would have overwritten the paid baseline `E7` had just
spent 30 live calls creating. The second directory is **forced by the brief's own
requirements**, not chosen around them.

`scripts/tools/brief_check.py staged-check` accordingly refuses 12 of 35 staged
paths, and that refusal is quoted **verbatim** on the face of the evidence rather
than resolved by widening the `write_set`: a block may not silently re-authorise
itself. The choice is reversible, adds no public contract, and is pinned by both
cards' own recorded command lines.

**Binding on later briefs:** a row that runs both repair arms names **both**
transcript directories in its `write_set` from the start.

## Decision 6 — `0116` decision 9's limitation did not hold, and the cause is a scale factor rather than a dead pane

`0116` decision 9 records that the Browser pane cannot composite, so screenshots
are refused and coordinate clicks land on nothing. **Measured false in this
session**, and the correction matters because the failure mode is silent.

A screenshot **succeeded**, returning an 800x3289 image of the live page. A
coordinate click **landed** — once the y axis was scaled by the screenshot's own
ratio rather than the x ratio. The viewport was 1280x5200:

| | factor | click | result |
|---|---|---|---|
| y scaled by the **x** factor | 0.625 | `(321, 1294)` | reported delivered, checkbox **unchanged** |
| y scaled by the **y** factor | 0.63250 | `(321, 1309)` | reported delivered, checkbox **toggled** |

Both clicks reported success. **A wrong scale factor is indistinguishable from a
pane that cannot composite**, which is the likeliest explanation of the original
finding. `0116` is frozen and stays as written; this is the correction, on the
precedent `0118` decision 3 set.

What does **not** change: screenshots still cannot be **exported** to a file, so
they remain unusable as artifacts, and `OBSERVED:` was not conferred on this row
(`0117` decision 13). `P14-J` drove every journey control by its own DOM `click()`
and proved pointer reachability for **one** control only, separately and after the
journeys. The practical rule for a later row: derive **both** factors from the
screenshot's reported size, and verify a click by **reading state back**, never by
the click's return value.

## Decision 7 — MSYS path conversion reaches any native `.exe`, and it cost this block an install

`CLAUDE.md` documents the trap for `git grep -e /settings`. It is not a `git`
property. Invoked from Git-Bash, the Inno installer received its own switches
rewritten into Windows paths — the installer's own log records
`"C:/Program Files/Git/VERYSILENT"` — so setup ran **interactively**, waited, and
exited 2 having installed nothing. Invoked from PowerShell, the identical command
line exited 0.

Named here as a **candidate for promotion into `CLAUDE.md`'s platform-facts
section**, not promoted by this record: `P14-J`'s `write_set` does not include
`CLAUDE.md` and a closed block does not widen itself. The evidence carries the
same candidate.

## Consequences

- **The 3.0.0 detection and repair numbers are what they are, and are not a
  target.** `0107` decision 1's rule binds unweakened: 57.2% is an upper bound on
  reach, never a target, and nothing here states a coverage target as a construct
  percentage. `0092` decision 5's bound is unchanged — the measurement runs on the
  **deterministic half only** — and so is `0092` decision 4's: a hand-written
  defect may not resemble the mistakes a model actually makes.
- **The engine ships and runs.** On the packaged backend, with no NuSMV on `PATH`
  at any scope and the data-root cache absent, the bundled `bin/NuSMV.exe` is the
  only resolution branch that can answer, and it decided a report item and
  produced a counterexample the page displayed. `E11`'s halt condition was met
  rather than dodged.
- **The prover did not break the agent's precision.** False positives are **0** in
  both detection arms. That was the risk `0107` decision 5 named and it did not
  land.
- **Decisions 1 and 3 need a row that neither `P14-K` nor any existing brief
  covers.** `P14-K` is the version cut.

## Standing obligations this record opens or leaves standing

1. **Decision 1's qualified-path defect is unowned.** It needs
   `backend/app/verification/**` or `backend/app/requirements/**`. No row currently
   on the board names it.
2. **Decision 3's provider diagnostic is unowned**, and needs `backend/app/llm/**`.
3. **`0116` decisions 3, 6 and 7 are still owed** and none is discharged here.
   Decision 7 — the loop's absent cancellation point — is **worse** after `P14-J`:
   `0115` decision 1's window is `7200 + 4NT` seconds once a property is posed, and
   the prover-on repair runs are the longest uninterruptible stretches this product
   has had. The installed-product journey observed a 9600s budget on its own face.
4. **`0110` decision 3's corpus sweep is still standing.** `P14-J` added no
   rendering rule, so it does not owe the sweep and does not discharge it; the
   obligation continues to sit with the row that added the rule.
5. **`0110` decision 4's three `P13-M` obligations are untouched** — the `v2.0.0`
   tag push, the stale `dist/` tree, the unmeasured 2.0.0 installed-file counts.
6. **Pushes remain paused under `0095`.** `P14-J` closed LOCAL-ONLY and the
   evidence records that as a stated deviation from RC-2, RC-3 and RC-4 rather than
   absorbing it. Whether the `v3.0.0` tag can be pushed is `P14-K`'s question and
   `0106` decision 5 governs where the tick lands in each mode.
