# 0169 — P16R-J: the timers model the real behaviour, a skipped instance holds, a double call on one path is unverifiable, and a property that names its own root is always posed

- **Date:** 2026-09-10
- **Status:** accepted
- **Block:** `P16R-J`, discharging nine entries of the `P16-M` sheet under `0161`
  decision 1: `P16M8-01`, `P16M8-02`, `P16M8-03`, `P16M8-04`, `P16M9-04`,
  `P16M10-06`, `P16M10-08`, `P16M8-07`, `P16M12-10`. `0126`'s shape: record
  first, then the module bodies, then the pins, same commit. `0020` decision 6
  requires the record because a changed arm changes what every verdict against
  these modules means.
- **Model:** Fable 5.1, the brief's `model: fable-5` (`0161` decision 22); no
  routing deviation. Written across two sessions against one base, on
  `P16R-G`'s precedent (`0168`): session 1 read, re-derived, ran the probes and
  wrote this record; the edits, pins, mutation drills and close are session 2's.
- **Base commit at authoring:** `3e2f9a1` (HEAD, `ahead 1` of `eea9695` by
  `P16R-G`'s RC-4 verdict). F1–F4 rederived clean before any edit — single hits
  at `smv.py:3346`, `:2909`, `:3329`, `:983` and `subset.py:959`,
  `formalize.py:131`, `measure_project.py:485`, `engine.py:621`, exit 0 each.
  `probes_m8.py` present at its scratchpad path with the digest the M8 evidence
  names (`9f4d372b…b62e`, 546 lines) and re-run whole at HEAD: every section
  reproduces (A1 `nI := 0sd16_4` with zero nondet rows; B1 `bMotor` no row,
  `init(eState) := Init`; C1 `TON_abs(tonCipPhase_trig_2)` with
  `tonCipPhase_trig_2 := ((!(eStationState = Running)) & FALSE)` in both
  modes; D1 `tonX_trig := (bEnable & bIn)` and `rtrigX_clk := bIn`; I1 no
  claims → `[]`; J1 three keywords emitted verbatim, J2 the invariant shape
  raises; K1 nine instances in four PROGRAMs).
- **Amends / corrects:** **`0126` decisions 2, 3, 4 and 5 by number.** Each
  fixed an exact module form — `TON_abs` (`0126:91`), `TOF_abs` (`:125`),
  `TP_abs` (`:160`), `TP_clk` (`:214`) — and decision 1's rule (a forced arm
  only where every preset forces it) stands unchanged; this record adds a
  second module input and one state bit to each form, so the exact texts move
  and the two line-for-line pins move with them (`test_smv_translation.py:869`
  `ABS_MODULE_BODIES`, `:2103` `CLOCK_MODULE_BODIES`). `0126` decision 6's
  fairness reasoning survives (decision 4 below). The edge modules
  `RTRIG_exact`/`FTRIG_exact` (no record fixed them; `P14-D`) take the same
  input. **Corrects `P16M8-13`'s premise:** `0126` decision 5 does state the
  `TP_clk` expiry convention — *"a mid-pulse fall followed by a rise on the
  first scan after the pulse ends (`et = PT`) starts a new pulse"* — and is
  the authority the entry called missing (`P16M12-12`; `0161` decision 23
  item 6). **Corrects one sentence of the brief** (decision 3 below).
- **Related:** `0161` D1/D13/D16/D18/D22, `0126`, `0123` D5/D6, `0108` D2,
  `0109` D6, `0125` D3, `0115` D7, `0085` D6.

## The operator's answers, verbatim

`0161` decision 16, *the timers model the real behaviour*:

> **Operator's answer (15): *"Model the real behaviour (Recommended)"*.**
> Binding on `P16R-J`, `0126`'s shape, three parts:
>
> - A timer called from **mutually exclusive arms** gets the **combined
>   trigger of every arm**; today a timer bound in two arms never fires.
> - A **skipped call keeps its state and outputs frozen**, which is what the
>   PLC does; today a timer under a guard resets where the PLC freezes.
> - **Two calls on one path in one scan are flagged `unverifiable` with a
>   warning**, rather than modelled.
>
> Beside them in the same row: the `FOR` counter holds its final value after
> the loop instead of becoming a constant; a qualified enum label's write no
> longer vanishes (both grammars in one commit); `INVARSPEC`/`CTLSPEC` leave
> the keyword set and the prompt, because `parse_output` cannot read what they
> emit; and the cap field reports what `0125` D3 left. The narrower
> over-approximation was declined — more `unverifiable` verdicts on correct
> code is the failure `0126` exists to prevent.

`0161` decision 13, *the merge rule, decided inside `P16R-J`*:

> **Operator's answer (12): *"Decide it inside the prover fix row"* — the one
> answer that went past the recommendation.** The recommendation was a
> candidate; the operator took the stronger option and made it a decision the
> fix row's own record must carry. Two things follow:
>
> - **A requirement whose property names its own root is always posed** —
>   claim or no claim. That is the `0108` D2 merge rule as it applies to
>   `P16M8-07`, and it is settled here, not deferred.
> - **The `unverifiable`-versus-`fail` override (`0123` D5, `0108` D2) is
>   answered in `P16R-J`'s record**, at execution, by the block that can see
>   both arms.

## The defect class being closed

`smv.py:61-63`'s bar, as `0126` quoted it: *every real behaviour is still in
the model, plus behaviours that are not*. Four constructs on the sample corpus
itself broke it in the direction that proves a false property:

- **(a) the last call site wins** (`P16M8-01`): `_bind_timer` and `_bind_edge`
  overwrite `instance.trigger` on every call, so an instance called in both
  arms of one `IF` is driven by the second arm's binding alone.
  `PRG_Cip.tonCipPhase` is `TON_abs(tonCipPhase_trig_2)` with
  `tonCipPhase_trig_2 := ((!(eStationState = Running)) & FALSE)` — identically
  FALSE — and cannot fire in any model of `PRG_Cip`, in either mode.
  `AG !PRG_Cip.tonCipPhase.Q` proves and is false on the PLC after 300 s of
  `Running`. Nine instances in four PROGRAMs carry a second binding (probe K):
  `tonCipPhase` directly, and `fbDebounce.tonDebounce`,
  `fbEdgeLatch.rtrigIn`, `fbEdgeLatch.ftrigReset` inside `fbCylinder` and
  `fbValve`, inlined once per arm into `PRG_Capper`, `PRG_Cip`, `PRG_Filler`
  and `PRG_Palletizer`.
- **(b) a skipped call is a call with `IN = FALSE`** (`P16M8-02`): the guard
  is conjoined into the trigger (`:3327-3330`), so on a scan the call is
  skipped `TON_abs`'s `Q := trig & fired` reads FALSE and `TON_clk`'s
  `!trig : 0` restarts the count, where the real block holds `Q` and `ET` as
  last computed and its system-time base spans the skipped interval. An edge
  detector under the same guard is bound as if called every scan (the guard
  reaches `_compile` and is never conjoined into the clock), so `previous`
  tracks `CLK` on skipped scans and the edge a resumed call would see is
  deleted. `AG (!bEnable -> !tonX.Q)` proves and is false on the PLC.
- **(c) the `FOR` counter is a constant after the loop** (`P16M8-03`): the
  last unrolled value, whichever iteration ended it — `nI := 0sd16_4` after
  an early `EXIT`, `0sd16_8` (the unroll bound, a number no ST text says)
  after a non-literal bound. `AG (nFirst <> 2)` proves for the search-loop
  idiom `nFirst := nI`.
- **(d) a qualified enum label vanishes** (`P16M8-04`, `P16M9-04`):
  `E_State.Init:` is not a label to either `_CASE_LABEL_RE`, so the label is
  fused into the arm's first statement, `_execute_assignment` returns at
  `:3071` before any row, and the classifier passes the fused unit in-subset
  with reason `enum` because `_path_contribution` (`subset.py:1214-1215`)
  answers `enum` for any dotted path whose head is an enum without reading
  the member. `bMotor` has no row in the model of a state machine that sets
  it; `init(eState) := Init` for a declared `:= E_State.Run`.

And two things the engine's selection and the merge rule left open:
`models_for_claims` walks claims, so a property-rooted requirement with no
claim is never posed (`P16M8-07`), and `0123` D5's supersede question was
owned by nothing (`P16M12-10`).

## Decision 1 — a helper module takes `run`, and every output holds when it is not called

**The rule.** Every timer and edge module gains a second input, `run`, which is
TRUE on a scan in which the instance is called and FALSE otherwise; every
module gains one state bit, `held`, which carries the last computed `Q`
(`init(held) := FALSE; next(held) := Q`); and every `Q` reads
`run ? <0126's form> : held`. The internal state advances by the rule each
module states below. This is the literal reading of answer 15's second part
and of `0126` decision 1: *an uncalled instance's outputs do not change* is
forced by the real semantics for every preset, and for every module.

**What `run` is, per instance.** The disjunction of the guards of every call
site (`TRUE` when any site is unguarded); emitted as a `DEFINE` named
`<instance>_run` when it is not the literal `TRUE`, recorded in the symbol map
against the ST symbol `<instance>.CALLED` with an origin sentence that says
what it is. The trigger stays what `0126` reads — the current scan's guarded
input — but is now **the disjunction of every call site's guarded input**
(decision 2), so on a skipped scan `trig` is FALSE and `run` masks it.

**Why `held` is a bit and not a re-read of the trigger.** The last computed
`Q` is a function of the last call's input and the state at that call; the
module keeps neither once `next(...)` has run. One bit is the cheapest carrier
and the most exact — it is the output register the real block has. Cost: one
state bit per instance, dead weight where `run` is the constant `TRUE`
(`0126` decision 4's precedent: three bits where one stood, accepted for the
same reason).

**Why freezing the abstract state is *not* the rule, and the internal arms
differ per module.** *"Keeps its state frozen"* in answer 15 is the PLC's
output register and its call-local state; the abstract `fired`/`stretch` and
the clocks stand for elapsed **wall time**, which a real timer measures from
`GETTIME()` at the call and which advances across scans in which nothing
calls it. A TON running at `ET < PT` when its caller stops calling it fires
on the first resumed call if the skipped interval crossed `PT`. Freezing
`fired` would delete that trace — `Q = trig & fired` on the resumed scan would
be forced FALSE — so the internal arms below let wall time pass, forcing an
arm only where every preset forces it, per `0126` decision 1.

### `TON_abs`, exact form (amends `0126` decision 2)

```
MODULE TON_abs(trig, run)
VAR
  fired : boolean;
  held : boolean;
ASSIGN
  init(fired) := {FALSE, TRUE};
  next(fired) := case
    fired & (trig | !run) : TRUE;
    TRUE                  : {FALSE, TRUE};
  esac;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  Q := run ? (trig & fired) : held;
```

- **`Q := run ? (trig & fired) : held`** — `0126`'s mask on a called scan; the
  output register otherwise. Forced for every preset: a real TON's `Q` never
  moves between calls.
- **`fired & (trig | !run) : TRUE`** — `0126`'s latch (`trig & fired`) plus
  the skip: a fired TON whose caller has stopped calling it stays fired,
  because `ET` only grows and `IN` is not re-read. Real for every preset. The
  stale-latch case (`fired` TRUE after a reset, unobservable under the mask)
  is kept across a skip exactly as `0126` decision 2 keeps it within a call:
  on resume with `IN` high it permits an immediate `Q`, which the
  nondeterministic arm already permitted on any rise.
- **`TRUE : {FALSE, TRUE}`** — everything else, including every skipped scan
  on which the timer was not yet fired: wall time may or may not have reached
  `PT`. `init(fired)` unchanged.

### `TOF_abs`, exact form (amends `0126` decision 3)

```
MODULE TOF_abs(trig, run)
VAR
  stretch : boolean;
  held : boolean;
ASSIGN
  init(stretch) := FALSE;
  next(stretch) := case
    run & !trig & !stretch : FALSE;
    TRUE                   : {FALSE, TRUE};
  esac;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  Q := run ? (trig | stretch) : held;
```

- The one forced arm, *a dropped TOF stays dropped until the input returns*,
  is kept **on called scans only**. Across a skip the module cannot tell a
  dropped TOF from one whose last call had `IN` high — the fall that starts
  the hold has not happened yet, and on resume with `IN` low it starts then —
  and forcing FALSE there would delete that hold. So a skipped scan falls to
  the nondeterministic arm. The alternative, carrying `previous` to tell the
  two apart, buys precision across skips only and was declined as a bit with
  no deleted trace behind it. `init(stretch)` unchanged.

### `TP_abs`, exact form (amends `0126` decision 4)

```
MODULE TP_abs(trig, run)
VAR
  previous : boolean;
  pulse : boolean;
  arm : boolean;
  held : boolean;
ASSIGN
  init(previous) := FALSE;
  next(previous) := run ? trig : previous;
  init(pulse) := FALSE;
  next(pulse) := case
    pulse      : {FALSE, TRUE};
    rise & arm : {FALSE, TRUE};
    TRUE       : FALSE;
  esac;
  init(arm) := {FALSE, TRUE};
  next(arm) := {FALSE, TRUE};
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  rise := run & trig & !previous;
  Q := run ? ((rise & arm) | pulse) : held;
```

- `previous` is the input **as of the last call** — it is the real block's
  edge memory, so it freezes on a skipped scan; `rise` needs a call. A running
  pulse may end during a skip (wall time; the first arm never consulted
  `trig` and does not consult `run`); nothing starts without a rise. All
  three of `0126` decision 4's traces are kept.

### `TP_clk`, exact form (amends `0126` decision 5)

```
MODULE TP_clk(trig, run, PT)
VAR
  et : 0..PT;
  previous : boolean;
  held : boolean;
ASSIGN
  init(previous) := FALSE;
  next(previous) := run ? trig : previous;
  init(et) := PT;
  next(et) := case
    rise & et >= PT : 1;
    et < PT         : et + 1;
    TRUE            : PT;
  esac;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  rise := run & trig & !previous;
  Q := run ? (rise | et < PT) : held;
```

The `et >= PT` guard and the expiry convention of `0126` decision 5 are
untouched; a running pulse counts across a skip.

### `TON_clk` and `TOF_clk`, exact forms (`P14-E`'s bodies, no record fixed them)

```
MODULE TON_clk(trig, run, PT)
VAR
  et : 0..PT;
  held : boolean;
ASSIGN
  init(et) := 0;
  next(et) := case
    run & !trig   : 0;
    !run & et = 0 : 0;
    et < PT       : et + 1;
    TRUE          : PT;
  esac;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  Q := run ? (trig & et = PT) : held;
```

```
MODULE TOF_clk(trig, run, PT)
VAR
  et : 0..PT;
  held : boolean;
ASSIGN
  init(et) := PT;
  next(et) := case
    run & trig    : 0;
    !run & et = 0 : 0;
    et < PT       : et + 1;
    TRUE          : PT;
  esac;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  Q := run ? (trig | et < PT) : held;
```

`et = 0` on a skipped scan is exact evidence about the last call: a called
scan with `TON`'s input low (`TOF`'s high) sets `et` to 0 and every other
called scan sets it to 1 or more, so during a skip `et = 0` means *not
running* (`TON`: reset; `TOF`: the hold has not started) and stays 0, and
`et >= 1` means *running in wall time* and counts. Both arms are forced and
real. Reset and start still need a call (`run & ...`).

### The edge detectors

```
MODULE RTRIG_exact(clk, run)
VAR
  previous : boolean;
  held : boolean;
ASSIGN
  init(previous) := FALSE;
  next(previous) := run ? clk : previous;
  init(held) := FALSE;
  next(held) := Q;
DEFINE
  Q := run ? (clk & !previous) : held;
```

`FTRIG_exact(clk, run)` is the mirror: `init(previous) := TRUE`,
`Q := run ? (!clk & previous) : held`. Still exact — a real `R_TRIG`'s `Q`
stays TRUE until its next call, which is what `held` says — and still owes no
fairness constraint.

## Decision 2 — one instance, every call site: the disjunction, or `unverifiable`

**Mutually exclusive call sites.** Each call site still emits its own guarded
input `DEFINE` (`<instance>_trig`, `_trig_2`, …; edges `_clk`, and **the
edge's guard is now conjoined exactly as the timer's is** — `P16M8-02`'s
second half). An instance bound at more than one site is declared over the
**disjunction** of every site's guarded input, emitted as
`<instance>_trig_all` (edges `_clk_all`) and recorded as the instance's `.IN`
(`.CLK`) row — the per-site rows keep their names and take an origin naming
the call site — and over `run` = the disjunction of the sites' guards. For
`PRG_Cip.tonCipPhase` that is `TON_abs(tonCipPhase_trig_all,
tonCipPhase_run)` with `tonCipPhase_trig_all := (tonCipPhase_trig |
tonCipPhase_trig_2)`, which is `eStationState = Running` — the timer fires,
`AG !PRG_Cip.tonCipPhase.Q` no longer proves, `EF PRG_Cip.tonCipPhase.Q`
holds. A single-site instance's emission is byte-identical to today's plus
the `run` argument (`TRUE` when unguarded), so `smv_name_for(…tonDebounce.IN)`
still answers `…_trig` (`test_smv_translation.py:2311`).

**Exclusivity is decided by the branch path, not by reading the guards.** The
walk keeps a stack of `(node, branch index)` pairs pushed around every
`IF`/`ELSIF`/`ELSE` body and every `CASE` arm (inlined bodies extend the
caller's stack); a call site records the stack at the call. *Execution note
(session 2): the node is identified by a serial taken per execution of the
node, not by the node object, so two unrolled rounds of one loop and two
inlinings of one callee never share a pair; `id()` of a parsed node can be
reused once the node is discarded, and a reused id would have let two calls
that both run in one scan pass as exclusive.* Two call sites are
exclusive iff their paths diverge — at some depth the same node with different
branch indices. Two calls in sequence at one depth, a call inside an arm and
another after the `IF`, and the same call site executed in two unrolled rounds
of a loop all share a path and are **not** exclusive. Guard texts are never
compared: `IF a THEN x() END_IF; IF !a THEN x() END_IF` is two paths that are
exclusive in fact and is deliberately treated as a double call, because
proving exclusivity from expressions is the model checker's job, not the
translator's, and the cost is one more `unverifiable` on an idiom neither
corpus uses.

**Two calls on one path in one scan.** The instance is **not modelled**: it is
not declared, it binds no trigger, it emits no fairness line, and every read
of its `.Q` compiles to a `_nondet` whose symbol-map row is
`<instance>.Q` with origin *over-approximated: called twice on one path in one
scan (lines L1 and L2), so the order of the two calls is not modelled*, plus
one note in the model text naming the instance and both lines. Nothing this
POU derives from the instance is deleted — every downstream read is a free
input — and a property naming `<instance>.Q` reaches the engine unresolved
(`smv_name_for` answers `None` for an over-approximated row, `0113` D6), the
engine answers *undefined identifier*, and the item comes back
**`unverifiable`** with `_unrepresented_reason`'s head sentence naming the
instance. That is answer 15's third part, on the one channel the translator
has.

**Discovering the double call before the reads are compiled.** A read of
`tonX.Q` may be compiled before the walk meets the second call. The builder
therefore runs the walk **twice when, and only when, the first walk finds a
double-called instance**: the second walk is a fresh builder over the same
inputs carrying the set of instances to leave unmodelled. Both walks are pure
and the corpus has no double call (probe K's nine are all `IF`/`ELSE` pairs),
so the corpus pays nothing; the alternative — rewriting emitted text after the
fact — is the substring hazard `F12` removed and is not taken.

## Decision 3 — the brief's mechanism sentence, corrected

The brief's X1 says a double call is *"over-approximated through `_nondet`
with a reason naming the instance — the `smv.py:3321-3326` shape — so a
property naming it reports `unverifiable`"*. The shape at `:3321` makes the
**input** a free variable; the instance is still declared, `tonX.Q` still
resolves, and the engine answers a verdict against the over-approximate model
— sound, but a verdict, not `unverifiable`. To reach answer 15's word the
nondeterminism has to land on the **output** and the instance has to be
absent from the model, which is decision 2's form. Recorded rather than
silently substituted, because the brief's sentence is what a later reader
would grep for.

## Decision 4 — `0126` decision 6's fairness reasoning survives

The emitted constraints keep their form, `FAIRNESS (!trig | tonX.Q)` and the
`TOF`/`TP` mirrors, one per abstracted timer, none for clocks or edges, with
`trig` now the instance's combined trigger. On a skipped scan the combined
trigger is FALSE (every site's guard is), so the constraint is satisfied
vacuously and the quiet run stands; on a called scan it reads exactly as
`0126` decision 6 argued. `Q` is still a `DEFINE`.

## Decision 5 — the `FOR` counter after the loop is over-approximated

After a `FOR` loop the counter slot takes a fresh `_nondet` (one row, one
reason: *the FOR counter's value after the loop is not modelled*), whether
the loop completed, exited early, or ran past `MAX_LOOP_UNROLL`. Inside the
loop each unrolled round still sees its literal value. The review's
*"a completed literal loop may keep a stated final value"* is declined:
IEC 61131-3 leaves the control variable's value after normal termination to
the implementation, no measurement here says what TwinCAT leaves, and a
stated constant that is wrong is exactly (c)'s defect in a second place. The
cost is confined to code that reads a counter after its own loop.

## Decision 6 — a qualified enum label is a label, in both grammars, and the classifier reads the member

- `_CASE_LABEL_RE` in `smv.py:983` and `subset.py:959` admits `Type.Literal`
  and `Type#Literal` beside the bare identifier and the signed number, the
  same regex text in both files (the agreement pin `_leaves == statements`
  holds only while they are identical).
- `_label_value` and `_compile_reference` resolve a two-part reference whose
  head names an enum unit and whose tail is one of its literals to that
  literal — so the label matches, `eState := E_State.Idle` assigns, `eState =
  E_State.Run` compares and `:= E_State.Run` initialises, all through the one
  seam. A head that is an enum with a tail the enum lacks (`E_State.Bogus`)
  stays what it is today: the label takes the whole arm to a recorded nondet
  (`P15E-03`'s rule); a comparand or assigned value carrying it is out of
  subset (`unresolved`, the third bullet); and an initialiser carrying it
  falls to the type's default through `_init_for` **silently**. Measured at
  execution (session 2): session 1 wrote *"the initialiser records the
  refusal"* and no code does, so that clause is corrected here rather than
  carried. The silent default is a candidate bullet, not this row's.
- `_path_contribution`'s enum arm (`subset.py:1214`) checks the member against
  `unit.literals` (case-folded) and answers `unresolved` for one the enum
  lacks — `P16M9-04`'s second half. A bare enum literal's arm (`:1216`) is
  unchanged.

## Decision 7 — a property that names its own root is always posed

`models_for_claims` walks the **posed requirements** in order, not the claims:
for each, `_property_root` first; where it names a root the model is built,
claim or no claim; where it names none, the first resolved claim for that
requirement gives the POU through `_pou_at` as today; a requirement with no
root and no claim is not posed. `0109` D6b's *"nothing could be asked"* still
covers the last case and no longer covers a property that determines its own
model. Every existing selection pin keeps its verdict (a claim-driven case
resolves exactly as before).

**The bound.** The route builds the report's items from the resolved claims
(`routes/verify.py:489-496`, forbidden here), so a verdict for a requirement
whose claim did not resolve has no item to merge into; whether it should is
the route's question and becomes a candidate bullet, not a decision here.

## Decision 8 — the override rule: `unverifiable` supersedes, road (a), confirmed

`0123` D5's question — *should `unverifiable` supersede a correct agent
`fail`?* — is answered **yes, as the merge rule already reads**, and no code
moves. `_WIRE_STATUS` (`routes/verify.py:432-437`) and `_merged_notes`' else
branch (`:581-585`) make an engine `unverifiable` the item's status with
`producer` `"engine"` and the agent's verdict preserved in `notes` as a
sentence. The standing pins are `test_verify_route.py:1077`
(`test_unverifiable_is_emitted_for_a_construct_outside_the_defined_subset`)
and `:1165` (the summary recounted from the merged items). Why: an item's
status says what was *established*; an agent `fail` is a reading and an
engine `unverifiable` says the machine could not check the property — letting
the reading stand as `fail` would report a failure nobody proved and hide, in
the summary, that the property was not checked at all. The agent's `fail`
is not lost (it is in `notes`, `0108` D2's sentence), and the repair loop's
detection cost `0123` D5 named — an honest `unverifiable` on a `REAL` fixture
never counts as a failing item — is the price of a total, legible rule and is
carried as a candidate bullet against the repair loop, not against the merge.
Road (b) would have changed `routes/verify.py` and halted this row.

## Decision 9 — the keyword set, the prompt, and the tool field

- `_SPEC_KEYWORDS` becomes `{"SPEC", "LTLSPEC"}` — the two shapes
  `parse_output` reads. `test_formalize.py:231`'s `INVARSPEC` case moves from
  the accepted list to a refusal. `smv.py`'s `_KEYWORD_RE` is `P16M8-08`,
  record-only under `0161` D23, and is not touched.
- **`formalize.md` is not edited.** `0123` decision 6 is titled *`formalize.md`
  stays at version 1* and costs any byte at twelve committed transcripts, a
  scoring under `0115` D7 and `test_repair.py:1954`'s census; this row pays
  none of those. The prompt's sentence *"You may begin a property with one of
  `SPEC`, `LTLSPEC`, `CTLSPEC` or `INVARSPEC`"* stays and is now false by two
  words; a drafter that writes one of them has its reply refused in full by
  `check_property` and the reason fed back through the bounded retry — loud,
  not silent. The sentence is owed to a prompt-versioning row (candidate
  bullet).
- `measure_project.py:485` compares the pool to `MAX_QUERY_LIMIT` — the bound
  `0125` D3 raised the read to — under the same field name, so
  `POOL_CAPPED_AT_QUERY_LIMIT` says what it always claimed to say. The
  `POOL_CAPPED_BY_*` fields are `P16M9-03`'s (row `K`), and row `K`'s brief
  names `measure_project.py` nowhere: they stay unowned and this record says
  so.

## What this record does not change

- `_clock_timer`'s preset resolution and its two-presets disarm
  (`P16M8-05`, candidate); the `.Q` read site's text (`{prefix}.Q`); the
  symbol map's shape; mode selection; the wire (`producer`, `counterexample`,
  the four statuses); `routes/**`; `formalize.md`; `test_repair.py`.
- No public contract: module bodies and instance declarations are text inside
  the model envelope.

## Validation this block carries

Same shape as `0126`: the two line-for-line pins edited with the bodies in the
same commit; one named pin per rule of decisions 1, 2, 5, 6, 7 and 9 — the
`PRG_Cip` corpus fixture for the disjunction, probe D's synthetic for the
hold, a synthetic double call for `unverifiable`, probe A's two loops, probe
B's enum, probe I's three claim shapes, the keyword set before and after, the
tool's field — each mutation-tested (break the arm or the rule, watch the pin
fail, restore by SHA-256) with all three steps in the evidence; the whole
corpus translated as the M8 evidence ran it; probes A, B, C, D, I, J and K
re-run after the edits beside their HEAD baseline. The tracked engine runs in
preflight through the existing `windows_engine` tests, which is what shows the
`run` parameter and the constant `TRUE` argument accepted by NuSMV 2.7.1.
