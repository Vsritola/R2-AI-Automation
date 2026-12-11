# 0126 — P15R-F's timer arms: masked reads, a may-start pulse, and no mid-pulse retrigger

- **Date:** 2026-08-29
- **Status:** accepted
- **Block:** `P15R-F`, discharging `P15E-05` and `P15E-06` per `0122` decision 1's
  disposition table. The semantic **direction** was approved at `0122` decision 9
  ("as proposed"); this record fixes the **exact per-module form**, as the brief
  orders: record first, then the module bodies, then the pins, same commit.
  `0020` decision 6 requires the record however reversible the arms look,
  because a changed arm changes what every verdict against these modules means.
- **Model:** Fable 5, above the frontier floor `0080` decision 5 sets; the brief
  routes to Opus 5 and the operator launched the session on Fable 5, so no
  routing rule is weakened (same note as `0125`).
- **Base commit at authoring:** `e2c837d` (HEAD; F1–F2 rederived clean this
  session, exit 0 each, single hits at `smv.py:4024` and `smv.py:4124`, before
  any edit).
- **Amends / corrects:** nothing frozen. The emitted model text of
  `TON_abs`/`TOF_abs`/`TP_abs`/`TP_clk` changes; `0122` decision 9 accepted the
  cost (pre-fix stored `.smv` text stops matching; nothing pins those bytes).
- **Related:** `0122` D1/D9/D10, `0107` D5, `0020` D6, `P14-D` (abstract trio),
  `P14-E` (bounded clock, `0107` D2); findings `P15E-05`, `P15E-06`, `P15E-07`.

## The defect class being closed

`smv.py:61-63` states the module's own bar: *"every real behaviour is still in
the model, plus behaviours that are not — so a property proved against the model
is sound."* The abstract timer helpers broke that bar through their
**deterministic** arms, because a helper's `Q` was module state stepped from the
**previous** scan's trigger while every read of `tonX.Q` returned that state —
scan-k statements read the k−1 call's output. The nondeterministic fire arms
absorb the shift; the forced arms do not (`P15E-05`):

- **(a)** `TON_abs`'s latch arm forced `Q = TRUE` on the scan the input falls,
  where the real TON resets `Q` within that scan's call. The real trace
  *"(held, fired) then (fell, Q reads 0, downstream re-asserts same scan)"* was
  not in the model, so *"when the trip input drops, X may not re-assert that
  scan"* was provable and false.
- **(b)** `TOF_abs` forced `Q = FALSE` on a cold rising scan where the real
  TOF's `Q = IN` is already 1.
- **(c)** `TP_abs`'s start arm `trig & !Q : TRUE` forced a new pulse whenever
  the input was merely held after a pulse ended; its own comment says a pulse
  *"MAY start"*. The real run *"IN held, pulse over, Q low for N scans"* did not
  exist.

And `TP_clk` (`P15E-06`): the `rise : 1` arm was live during the pulse, so a
mid-pulse fall-and-rise restarted the counter and extended `Q` beyond `PT`,
where the real TP ignores the input entirely until the pulse ends. Clock mode is
selected exactly for `kind:timing` requirements, so this landed on the mode's
own use case.

## Decision 1 — the rule the exact forms follow

An abstract timer's `Q` becomes a **`DEFINE` over the current scan's trigger and
the module's state**, the way the `_clk` trio already reads (`0122` D9's
direction). And one sentence sharper, because it is what decides every arm
below: **a forced arm is allowed only where the real semantics force the same
value for every preset the plant could hold** — `PT` spans `[T#0S, ∞)`; `T#0S`
is legal TwinCAT, and abstract mode exists precisely when the preset is not
represented (often not even resolvable, so it may be anything at runtime). Any
arm whose real value depends on the preset goes nondeterministic. The
quantification is over preset **values**, constant per run; a `PT` rewritten
between calls does not break the one latch this record keeps, because the real
TON latches `Q` internally once fired — raising `PT` mid-hold does not unfire
it — so the latch arm is real for preset trajectories too (adversarial-review
note, this session). That is the
brief's own tiebreak — *"when in doubt, the arm goes nondeterministic —
over-approximation is the module's own stated bar"* — applied as a rule rather
than case by case.

The brief's halt condition routes doubt about a trace **into this record**, so
the two traces the finding did **not** name are written out here rather than
left to be rediscovered:

- **The `T#0S` fire.** A real TON with `PT = T#0S` has `ET >= PT` from the
  first call — `Q` goes TRUE on the very scan the input rises. The pre-fix
  model deleted it (the `!trig : FALSE` arm forces the state low across any
  rise), and a *minimal* masked form that kept that arm would keep deleting it:
  *"a freshly-risen input never fires on its first scan"* would remain provable
  and false. The reset arm therefore goes nondeterministic (Decision 2), and
  `TOF_abs`'s mirror-image (`T#0S` means `Q` drops on the falling scan itself)
  gets the same treatment (Decision 3).
- **The rise-scan pulse.** A real TP with `PT > 0` fires `Q` **at the rising
  call itself** — for every nonzero preset, i.e. the overwhelmingly common
  case. The pre-fix `TP_abs` deleted it (state cannot see the current rise),
  and the minimal approved change alone — making the start arm
  nondeterministic — would keep deleting it. `TP_abs` therefore carries
  `previous` exactly as `TP_clk` does, so the rise is visible to a `DEFINE`,
  plus one free choice bit for whether the rise shows a pulse this scan
  (`T#0S` shows none) (Decision 4).

## Decision 2 — `TON_abs`, exact form

```
MODULE TON_abs(trig)
VAR
  fired : boolean;
ASSIGN
  init(fired) := {FALSE, TRUE};
  next(fired) := case
    trig & fired : TRUE;
    TRUE         : {FALSE, TRUE};
  esac;
DEFINE
  Q := trig & fired;
```

`fired` abstracts *"ET has reached PT"*. Per arm, against the real TON over
every `PT`:

- **`Q := trig & fired`** — the mask. `Q` is FALSE the scan the input falls
  (trace (a) restored, and forced: the real TON's `Q` is never TRUE with `IN`
  low, for any preset). The stale-latch discrepancy this leaves in `fired` on a
  falling scan is unobservable: the mask zeroes it, and the next arm evaluation
  falls to the nondeterministic arm.
- **`trig & fired : TRUE`** — the latch, the one forced transition kept. Real:
  with `IN` held, `ET` only grows, so a fired TON never unfires while held —
  for every preset. This is the determinism that keeps *"once fired, a held
  input keeps Q"* provable, and it is real.
- **`TRUE : {FALSE, TRUE}`** and **`init(fired) := {FALSE, TRUE}`** — every
  other transition is preset-dependent (`T#0S` holds `fired` TRUE even while
  the input is low; `PT > 0` holds it FALSE there; a held input may reach `PT`
  on any scan; a cold start with `IN` already TRUE fires immediately iff
  `T#0S`), so all of it is nondeterministic per Decision 1's rule.

## Decision 3 — `TOF_abs`, exact form

```
MODULE TOF_abs(trig)
VAR
  stretch : boolean;
ASSIGN
  init(stretch) := FALSE;
  next(stretch) := case
    !trig & !stretch : FALSE;
    TRUE             : {FALSE, TRUE};
  esac;
DEFINE
  Q := trig | stretch;
```

`stretch` abstracts *"the after-fall hold is still live"* (`TOF_clk`'s
`et < PT`). Per arm:

- **`Q := trig | stretch`** — the mask. A cold rising scan reads `Q = TRUE`
  (trace (b) restored, and forced: the real TOF's `Q` is `IN` OR the hold, so
  it is never FALSE while `IN` is TRUE, for any preset).
- **`!trig & !stretch : FALSE`** — forced, and real for every preset: with the
  input low and the hold expired, time-since-fall only grows, so the hold never
  comes back before a rise. This keeps *"a dropped TOF stays dropped until the
  input returns"* provable. A rise makes the arm's condition false, so it
  forces nothing across rising scans.
- **`TRUE : {FALSE, TRUE}`** — the rest is preset-dependent: the falling scan
  itself reads `Q = FALSE` under `T#0S` and `Q = TRUE` under any `PT > 0`
  (written out per Decision 1 — the arm that fed the falling scan was
  previously the forced `trig : TRUE`), and a live hold may expire on any
  scan.
- **`init(stretch) := FALSE`** — deterministic and real: a fresh TOF holds
  nothing; its first call reads `Q = IN` exactly, which the mask gives.

## Decision 4 — `TP_abs`, exact form

```
MODULE TP_abs(trig)
VAR
  previous : boolean;
  pulse : boolean;
  arm : boolean;
ASSIGN
  init(previous) := FALSE;
  next(previous) := trig;
  init(pulse) := FALSE;
  next(pulse) := case
    pulse      : {FALSE, TRUE};
    rise & arm : {FALSE, TRUE};
    TRUE       : FALSE;
  esac;
  init(arm) := {FALSE, TRUE};
  next(arm) := {FALSE, TRUE};
DEFINE
  rise := trig & !previous;
  Q := (rise & arm) | pulse;
```

`previous` is carried exactly as `TP_clk` carries it, so a rise is visible to
the `DEFINE`; `pulse` is *"a pulse is running"*; `arm` is one free choice bit —
*"does the rise at this scan show a pulse?"* — nondeterministic every scan
because the answer is the preset's (`T#0S`: never; `PT > 0`: yes, and the real
TP **must** fire at the rising call, which is why `Q` cannot be state alone).
Per arm:

- **`Q := (rise & arm) | pulse`** — a pulse shows at the rising call (the
  rise-scan trace from Decision 1 restored) or while running. With no rise and
  no pulse, `Q = FALSE` forced — real for every preset: a TP's output is only
  ever a pulse.
- **`pulse : {FALSE, TRUE}`, first arm** — a running pulse continues or ends on
  any scan, **without consulting `trig`**: input changes during the pulse have
  no effect, which is the real TP's defining behaviour. The real
  exactly-`PT`-then-drop run is one of the contained paths.
- **`rise & arm : {FALSE, TRUE}`** — the may-start arm `0122` D9 named: the
  pulse that showed at the rise may run on (`PT` beyond one scan) or be over by
  the next (`PT` within one). `arm` FALSE at the rise means no pulse begins
  (`T#0S`).
- **`TRUE : FALSE`** — forced, and real for every preset: no rise and no
  running pulse starts nothing. With the input **held** after a pulse ends,
  `rise` stays FALSE, so `Q` is forced low until a fall-and-rise — trace (c)
  restored **structurally**: the model now proves, rather than merely permits,
  that a held input cannot restart a TP (IEC/Beckhoff: a new pulse needs a new
  rising edge).

Cost: three state bits per `TP_abs` instance where one stood. Accepted —
neither corpus contains a `TP` (`P15E-07`), the instances are synthetic-pinned,
and the alternative that keeps one bit deletes real traces or all structure.

## Decision 5 — `TP_clk`, the guarded rise arm

```
next(et) := case
  rise & et >= PT : 1;
  et < PT         : et + 1;
  TRUE            : PT;
esac;
```

One change from the shipped body: the `rise : 1;` arm gains the guard
`et >= PT`. During a running pulse (`et < PT`) a fall-and-rise now falls
through to `et + 1` — the counter and `Q := rise | et < PT` are untouched, so
mid-pulse input changes have no effect on `ET` or `Q` (IEC/Beckhoff TP; the
module's own *"NOT retriggerable"* comment becomes true during the pulse, not
only after it). At rest (`et = PT`, where `init(et) := PT` also starts it) a
rise starts a pulse exactly as before. The boundary case is real: a mid-pulse
fall followed by a rise on the first scan **after** the pulse ends
(`et = PT`) starts a new pulse, which is what the real TP does — the pulse is
over, the input is low-then-rising. A rise cannot occur on two consecutive
scans (`previous` blocks it), so the arms cannot race. The line-for-line
`CLOCK_MODULE_BODIES` pin is edited in the same commit as the body, per the
brief's X2.

## Decision 6 — `0107` decision 5's fairness reasoning survives

The emitted constraints do not change: `FAIRNESS (!trig | tonX.Q)`,
`FAIRNESS (trig | !tofX.Q)`, `FAIRNESS (!tpX.Q)`, one per abstracted timer,
none for clocked timers or edge detectors. What changes is that `Q` is now a
module `DEFINE` rather than a `VAR` — legal in a `FAIRNESS` expression (the
engine expands defines; `P15R-M`'s engine sweep validates the changed emissions
end-to-end, `0122` decision 10). Per module: the TON constraint remains
satisfiable (a held input reaches `fired`, the latch keeps it) and still leaves
the quiet run standing (`!trig` satisfies it vacuously); the TOF mirror
likewise (`stretch` may drop and then stays dropped); the TP constraint still
excludes exactly the infinite pulse (`pulse` may always end, and `rise` cannot
hold on consecutive scans, so `!Q` recurs). The guarded forms' reason for
existing — repair liveness without deleting the quiet run — is untouched.

## What this record does not change

- The read site: `_compile_reference` emits `{prefix}.Q` for a timer member
  read, unchanged — its comment *"read in the same state the scan computed it
  in"* becomes true for the abstract trio rather than aspirational.
- `TON_clk` and `TOF_clk` bodies, all fairness emission logic, the symbol map's
  `.Q` rows, `_declared_identifiers`' census shape, and mode selection.
- No public contract: module bodies are emitted text inside the model envelope;
  nothing outside `smv.py` and its pins names these arms.
- One behavioural edge moves from silent to loud: a trigger expression that
  reads its own instance's `Q` (ST like `ton(IN := NOT ton.Q)`) would now emit
  a circular `DEFINE`, which the engine rejects with an error — a build
  failure, never a wrong verdict. Whether the translator can produce such an
  emission at all is for `P15R-M`'s engine sweep to surface.

## Validation this block carries

Arm-level pins land beside the bodies in the same commit: the abstract trio
gains a line-for-line `ABS_MODULE_BODIES` pin (the clk trio's existing
discipline) plus one named pin per previously-deleted trace; `TP_clk`'s
line-for-line pin is edited and a mid-pulse semantic pin added. Every new and
edited pin is mutation-tested (break the arm, watch the pin fail, restore by
SHA-256) and the evidence records all three steps. The tracked engine
(`vendor/nusmv/NuSMV.exe`) is run in evidence over synthetic models to show
each restored trace **reachable** (the negated claim returns a counterexample),
which pytest cannot do (`P15E-07`; the systematic sweep is `P15R-M`'s).
