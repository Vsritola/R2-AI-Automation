# P13-K: what the SMV spike measured, and what 3.0.0 should be scheduled on

**Block:** `P13-K` | **Engine:** NuSMV 2.7.1 (operator-supplied, unpinned) |
**Records:** `0081 D3`, `0094 D8`, `0094 D10`

`0081` decision 3 built this spike so that 3.0.0's gate record would be written on
evidence instead of hope. `ROADMAP.md`'s 3.0.0 row -- *"Formal verification (ST to
SMV, NuSMV). Gate record owed, informed by 2.0.0's SMV spike"* -- is the obligation
this discharges. Below is the paragraph that record can quote, then the four
findings behind it, then the limits.

---

## The paragraph

> Across all twelve `eval/defects/` fixtures -- 22 Structured Text files, 138
> classified constructs -- **57.2 percent (79/138) fall inside `BLUEPRINT_V2_5.md`
> section 9.2's verifiable subset**, and the distribution is **bimodal rather than
> clustered**: five fixtures sit between 0.0 and 14.3 percent, seven sit between
> 72.7 and 100.0 percent, and **no fixture falls in the 58.4-point gap between
> them**. The dividing question is a single one -- does the block carry `REAL`
> state. **`REAL` alone accounts for 33 of the 59 out-of-subset constructs, 55.9
> percent**, with whole-struct use and `STRING` next at 8 each. The engine confirms
> the subset is not merely nominal: `conveyor-trip-delay-slows-estop`, at 75.0
> percent against a set median of 73.86 percent, hand-translates to a 154-line SMV
> model on which NuSMV **finds the fixture's seeded defect** as a two-state
> counterexample, rendered back into original ST symbol names. But the largest
> obstacle is not the fraction -- it is that **in-subset does not mean
> defect-covered**. Section 9.2 puts timers in the subset as *abstractions*, and an
> abstracted timer has no preset, so `cylinder-clamp-debounce-units` -- **100
> percent in subset** -- carries a defect (`T#250S` where `T#30MS` was meant) that
> the subset as specified **cannot express at all**. 3.0.0 should therefore be
> scoped by *defect class* rather than by construct fraction, and its gate record
> should treat 57.2 percent as an upper bound on reach, not a forecast of yield.

---

## Finding 1 -- 57.2 percent, and the shape matters more than the number

79 of 138 constructs in subset. Per-fixture fractions in `SURVEY.md` section 4;
the arithmetic is `survey_stats.py`, not hand-typed.

The shape is the finding `0094` decision 8 was guarding against without knowing
it. Its method -- survey, then translate the median -- assumed a median would be
representative. Here the median (73.86 percent) is a value **no fixture is near**
and that describes the corpus badly: there is a 58.4-point hole in the middle of
the distribution, from 14.3 percent to 72.7 percent, with zero fixtures inside it.

A block in this corpus is BOOL/enum/int logic or it is `REAL` logic. It is
essentially never a mix. That is a scoping fact for 3.0.0: verification coverage
will not scale smoothly with effort, it will step. Deciding *which POUs* to verify
matters far more than deciding *how much* of each.

## Finding 2 -- the engine finds real defects, and the trace is readable

`fb_conveyor.smv` is a hand translation of `conveyor-trip-delay-slows-estop`,
chosen on its number (75.0 percent, 1.14 points from the median; see `SURVEY.md`
section 5 for the tie-break, which was stated before the tie was known).

Four properties, NuSMV exit code 0, full transcript in `nusmv-transcript.txt`:

| | property | result | why it matters |
|---|---|---|---|
| P1 | `AG (bTripped -> !bEnable)` | **false** | the seeded defect, found |
| P2 | `AG (tonTripDelay.Q -> !bEnable)` | true | non-vacuity: the model is not trivially unsafe |
| P3 | `EF (bTripped & bEnable)` | true | the bad state is genuinely reachable |
| P4 | `(G bEStopActive) -> (F !bEnable)` | **false** | an artifact of the abstraction, not the code -- see Finding 3 |

P1's counterexample is two states, and after `render_trace.py` applies
`symbol-map.tsv` it reads in the original ST symbols, which is what section 9.2's
symbol-mapping requirement asks for:

```
-> State: 1.2 <-
    FB_Conveyor.bRun = TRUE
    GVL_Plant.bEStopActive = TRUE
    FB_Conveyor.fbVfd.bEnable = TRUE
    FB_Conveyor.fbInterlock.bTripped = TRUE
```

That is the defect the fixture is named for, stated in the engineer's own names: the
E-Stop is active, the interlock has tripped, and the drive is still enabled --
because `tonTripDelay` sits between them. **This is the strongest single result in
the spike.** The Repair agent could consume that trace as-is.

## Finding 3 -- in-subset is not defect-covered, and this is the largest obstacle

Section 9.2 puts timers in the subset as **"timer abstractions"**. Read
`TON_abs` in `fb_conveyor.smv`: it has no `PT` parameter. There is nowhere for a
preset to go. The abstraction says only *the timer may elapse at some point*, which
is sound for safety properties and is why P1's counterexample is trustworthy.

The cost lands on a different fixture. `cylinder-clamp-debounce-units` is **100
percent in subset** -- four constructs, all BOOL and timer. Its seeded defect is
`fbDebounce(bIn := ..., tDebounce := T#250S)` where the original reads `T#30MS`: a
units error, four orders of magnitude, on a debounce. Under the subset **as section
9.2 defines it**, `T#250S` and `T#30MS` translate to the identical model. The
defect is not hard to find; it is **not expressible**.

So the 57.2 percent is an upper bound on what verification can *reach*, and says
nothing about what it will *catch*. Two of the two defects examined closely fall on
opposite sides of that line -- one found by the engine, one invisible to it -- and
the in-subset fraction predicted neither.

**For 3.0.0 this is the decision to take first:** either the subset grows a bounded
discrete-time clock so presets survive translation (state-space cost: a `T#2S`
preset at a 10 ms scan is roughly 200 counter states for one timer), or timer-value
defects are declared out of scope in writing and routed to the test-based half of
the loop. Silently keeping the abstraction and reporting timers as "verified" is
the one option that would be dishonest.

## Finding 4 -- liveness needs a fairness constraint that section 9.2 does not mention

P4 fails. Held E-Stop should eventually disable the drive; a real `TON` fires after
2 s, so on real hardware it does. In the model the nondeterministic branch may
choose "not yet" forever, so a run exists where the timer never elapses. NuSMV
returns it as a lasso.

This is not a defect in the code and not a defect in the model -- it is what an
unconstrained over-approximation means for liveness. The translation layer would
have to emit a `FAIRNESS` or `JUSTICE` constraint per abstracted timer for any
`F`/`AF` property to be meaningful. **Section 9.2 does not mention fairness at
all.** A translation layer built to its text as written would silently produce
false liveness counterexamples on every timer in the project.

---

## Limits of this measurement -- read before quoting the number

- **The population is twelve hand-authored fixtures cut from a synthetic demo
  project** (`testdata/project/PlantLine/PlantLine_PLC`), not a customer project.
  They were authored to seed defects for the eval harness, not to be
  representative of a real Beckhoff codebase's construct mix. 57.2 percent is a
  measurement over *this* corpus and is honest about *this* corpus only. A real
  project heavy in motion control would be far lower; one heavy in interlock and
  sequencing logic, far higher. The bimodality finding suggests those are the two
  populations that exist, which makes a project-level average close to meaningless
  and a per-POU classification the thing worth building.
- **The classification is a reading of one blueprint line.** Section 9.2 defines
  the subset by naming five type families and nothing else. Every statement-level
  judgement is `SURVEY.md` section 3's, particularly the struct sub-rule, and a
  different defensible reading would move the number. The per-construct verdicts
  are in `survey.tsv` so a disagreement can be re-run rather than argued.
- **`ARRAY[0..255] OF BYTE` was counted IN** on the rule as stated -- bounded
  integers. It is 2048 bits of state in one declaration. In-subset does not imply
  tractable, and the one fixture carrying it (`modbus-tx-counter-rollover`, 92.9
  percent) would need that array abstracted away before a BDD engine saw it.
- **One model, one engine, one run.** No claim is made about NuSMV performance at
  project scale; this model is small enough that timing is not informative.
- **The engine is not shipped and not pinned.** NuSMV 2.7.1 was supplied by the
  operator for this session and lives outside the working tree. `PINNED_ASSETS` is
  still `{}`. Shipping an engine is 3.0.0's work and needs its own record --
  `ensure_asset`'s digest-pinning seam (`0070` decision 2) exists so that when it
  happens it happens deliberately.
