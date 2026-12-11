# 0123 — P14R-A's widening rule: the model roots where the property points, and what stays honestly unverifiable

- **Date:** 2026-08-29
- **Status:** accepted
- **Block:** `P14R-A`, executing the fork `0122` decision 3 answered. Written
  **before** the implementation, as the brief's X4 requires: `0122` D3 fixed the
  direction (widen the model), this record fixes the details, and the widening is
  a semantic surface (`0020` D6's spirit — the model a property is checked
  against decides what "proved" means to an engineer).
- **Model:** Fable 5. The brief routes the row to Opus 5 with Fable 5 as the
  recorded escalation (`0080` D5); the operator launched this session on Fable 5,
  which sits above the frontier floor, so no routing rule is weakened.
- **Base commit at authoring:** `26a59fb` (HEAD; F1–F4 rederived clean this
  session).
- **Amends / corrects:** nothing frozen is edited. Decision 5 **corrects a
  reading of `0119` decision 1** in a later record, on `0118`'s precedent, and
  says exactly which half survives.
- **Related:** `0122` D3, `0119` D1/D4, `0120` D5, `0116` D5/D6, `0113` D2/D3/D6,
  `0108` D2, `0107` D2, `0109` D6b, `0031` D5, `0020` D6; findings P15F-05..10,
  P15E-08.

## Decision 1 — the selection rule: the property's own qualified path picks the model

`models_for_claims` today resolves the POU from `claim.file` + `claim.span` — the
verification agent's quote location — so which model the prover checks is a
function of the agent's nondeterministic narrative choice (P15F-06), and a
property naming `PRG_Labeller.fbEdgeLatch.bIn` can be checked against a model of
`FB_EdgeLatch` (`0119` D1's REQ-003).

The rule, replacing it:

1. Scan the requirement's `formal_property` with the existing
   `_PROPERTY_IDENTIFIER` pattern (longest dotted path first, `0113` D6's
   discipline).
2. Collect the **head segment** of every identifier with **two or more
   segments** whose head names a unit that contributed an **implementation
   block** to the ingested set. A single-segment identifier never nominates a
   root (`AG (FB_Pump)` is not a location), and a declaration-only unit — a
   GVL or a DUT — never roots a model. That second bound is measured, not
   stylistic: `GVL_Plant` and the corpus enums appear in the block index
   exactly like POUs, and without it the prompt's own canonical example
   `AG (GVL_Plant.bEStopActive -> !fbVfd.bEnable)` would root the model at a
   variable list, where `fbVfd` does not exist — a new regression in the exact
   shape this block exists to fix.
3. **Exactly one distinct head** → the model is built of that POU, by the
   existing `translate_pou`, exactly as the claim-selected POU is today.
4. **Zero heads, or more than one** → the claim-POU fallback stands, verbatim
   and stated: the pre-existing `_pou_at(line_map, claim.span.start_line)` walk
   decides, with its known quote-dependence. A property written entirely in
   local spellings therefore keeps today's selection; a property spanning two
   POUs' models is not modellable by a single-rooted translator and falls back
   rather than guessing a winner.

Determinism, which is the P15F-06 half of the fix: for a property that names a
root, a re-run builds the same model for the same requirement whatever the
agent chose to quote — `translate_pou` is pure and the selection input is now
the stored property text. The fallback arm remains quote-driven and this record
says so rather than implying the nondeterminism died everywhere.

A head that names a POU *and* collides with a local variable of the fallback
POU is resolved in favour of the POU root. The collision is theoretical in both
corpora; if it ever fires, the wrong-rooted property fails to resolve and lands
`unverifiable` with the model named in the reason — visible, not silent.

## Decision 2 — the resolver accepts the model root's own local spellings

`_resolve_property` keeps `0113` D6's exact-match-first, pass-through-last
discipline and gains one step between match and pass-through. For each
identifier token:

1. already an `smv_name` in the map — keep it (unchanged);
2. an `st_symbol` in the map — rewrite it (unchanged);
3. **new:** `<model.pou>.<token>` is an `st_symbol` in the map — rewrite to
   that row's `smv_name`. This is what makes the taught local spelling
   (`fbVfd.bEnable`, `formalize.md`'s own example — P15F-05) resolve when the
   model root is the POU that declares it;
4. otherwise pass through and let the engine refuse it (unchanged — the
   load-bearing step, exactly as before).

Step 3 goes through `smv_name_for`, so its two never-returned row kinds —
mid-scan intermediates and over-approximations — are inherited, not
re-implemented. `P14-F`'s two pinned properties are unaffected by derivation:
`AG (bStart -> bRunning)` still resolves entirely through step 1, and
`AG (rSetpoint = 0)` still passes through, because `FB_Pump.rSetpoint` has no
state row for step 3 to find (`REAL` is over-approximated and `smv_name_for`
refuses those rows).

P15E-08 / `0116` D6's call-argument DEFINE is covered by the same two steps:
the labelled bool actual of an out-of-subset callee carries a row under the
POU-qualified spelling (`FB_Conveyor.fbVfd.bEnable` → `fbVfd_bEnable`,
probe-measured this session), so the qualified spelling resolves via step 2
and the local spelling via step 3.

## Decision 3 — bounds: no new state-space bound is introduced

The widening builds **one POU's model** through `translate_pou`'s existing
inlining — `MAX_INLINE_DEPTH = 8`, the cycle cut, opaque callee
over-approximation — and `smv.py` is not edited. "Wide enough for the
qualified path" means *rooted at the POU the path's head names*, nothing more;
the instance path resolves inside that root because inlining already records
root-qualified symbol rows.

Measured this session at `26a59fb`: the `0119` D1 fixture's root,
`PRG_Labeller`, translates to a 3,952-character model with 22 symbol rows and
5 abstractions, carrying `PRG_Labeller.fbEdgeLatch.bIn → fbEdgeLatch_bIn` —
tractable, so the brief's state-space-blowup halt condition does not fire. The
known 60-second non-finishers (`MAIN`, `FB_ModbusClient` — `0110` D6) are
unchanged by this rule: a property whose head names one of them gets that
model exactly as a claim landing there does today, and a run that exceeds the
engine timeout lands `unverifiable` with the timeout reason — bounded by the
existing per-run timeout setting, which this block does not touch.

## Decision 4 — what stays honestly unverifiable

Stated so the widening cannot be read as a promise:

1. **Out-of-subset members, whatever the root.** `FB_Vfd.rSpeedError` is
   `REAL`; no model in the current subset represents it and none will after
   this block (`0107` D2's honesty rule, unweakened).
2. **Properties naming more than one implementation root.** The fallback model
   cannot represent both; the unresolved names reach the engine and come back
   `unverifiable` with the model named.
3. **Local spellings against a root that does not declare them.** A property
   written as `fbVfd.bEnable` while the selected model root has no `fbVfd`
   stays unresolved — step 3 finds no row.
4. **Generated-only symbols** (`0116` D5): unchanged; nothing here stabilises
   regenerated names.

## Decision 5 — the regression fixture, and the half of `0119` D1 this corrects

**`vfd-speed-error-wrong-source` does not get its drill numbers back from this
block, and saying so is this decision.** The drill's committed transcript
drafted REQ-002 as
`AG (FB_Vfd.rSpeedError = FB_Vfd.rFreqSetpoint - FB_Vfd.fbMotor.stStatus.rActualSpeed)`
— `REAL` arithmetic end to end. Under the widening the head `FB_Vfd` roots the
model deterministically at `FB_Vfd` (the same root the quote happened to give),
and the property remains honestly unrepresentable: `rSpeedError` has no state
row, the engine still answers *undefined identifier*, and the item is still
`unverifiable`. `0108` D2's merge — an engine verdict, `unverifiable`
included, supersedes the agent's — is not reopened here (`routes/` is
forbidden to this row, and P15F-03's disposition already fixed that the verdict
rule stays), so the detection false-negative and the repair iteration-0
zero-failing outcome on this fixture persist until someone owns the supersede
question. This record leaves it **named and unowned**: *should `unverifiable`
supersede a correct agent `fail`?* — a merge-rule question, not a model-width
question.

The correction to `0119` D1, on `0118`'s precedent: its tally counts REQ-002
among the qualified-path defect's costs. The mechanism distinguishes them.
REQ-003 (`PRG_Labeller.fbEdgeLatch.bIn` checked against a model of
`FB_EdgeLatch`) is the naming/selection defect and is what this block fixes —
probe-measured this session, the property resolves once the model roots at
`PRG_Labeller`. REQ-002 was always the honest `REAL` case — the same class as
the record's own third example, `F_Clamp`'s `rMin` — because no model root
makes `REAL` representable. One defect counted twice is really: one selection
defect (fixed here), meeting one merge rule (`0108` D2) that turns every
honest `unverifiable` into a supersede (named here, owned nowhere yet).

## Decision 6 — `formalize.md` stays at version 1

The resolver moves to meet the prompt, not the prompt to meet the resolver.
After decisions 1–2 the prompt's instruction ("write every identifier exactly
as the Structured Text you were shown spells it, including the dotted path")
and its canonical example resolve in full — the GVL reference through step 2,
the local instance reference through step 3 — so no semantic instruction needs
to change, and X2's "the prompt and the resolver agree" is satisfied by code
alone.

The declined alternative, editing the prompt to teach qualified spellings, was
declined with its cost stated: `transcript_key` is a SHA-256 over
system + NUL + prompt, so any byte of `formalize.md` invalidates the twelve
committed formalize transcripts under `eval/formalize-transcripts/` and every
scorecard built from them — the exact `P14-I`/`P14-J` cost — and `eval/**` is
forbidden to this row, so they could not be re-recorded here.

## Decision 7 — the formalizer seam batch (X3), each choice named

1. **`code_shown` anchors to the first closing tag** (non-greedy capture). A
   forged `</graph_selected_code>` in requirement text — which the real
   emission order places *after* the code section — can no longer extend the
   vouched-identifier set (P15F-07, probe A). A closing tag embedded in the
   code itself now truncates the capture instead; that failure lands in the
   safe direction — fewer vouched identifiers, more refusals — and the test
   suite says so in prose.
2. **The test fixture flips to the real emission order** and gains the
   forged-tag case (P15F-08), so the pin exercises the shape the product
   emits.
3. **Warnings carry forward on `apply_properties`** (P15F-09):
   `document.warnings` survive, this run's are appended, and an exact
   duplicate string is not doubled. Chosen over latest-run-wins because
   extraction-time warnings are the untrusted-content declaration's own
   reporting channel (`0031` D5) and a formalization run erasing an injection
   report is the same severed-channel shape as P15F-01. The dedupe bounds the
   accumulation the `P15R-A` reaper closed elsewhere: the tool's own
   deterministic sentences cannot pile up across re-runs.
4. **`_TOKEN` drops the fractional number arm** (P15F-10): `REAL` is outside
   the verifiable subset, so no in-subset model can use a fractional literal,
   and the whitelist's stated purpose is to refuse what nobody thought about
   rather than forward it to a whole-file engine rejection that P15F-03's arm
   then absorbs.

## Consequences

- `models_for_claims` becomes deterministic for every property that names its
  root (closes P15F-06's mechanism for that class; the fallback arm is stated
  as still quote-driven).
- No contract movement: no schema, no route, no new public name — the
  selection helper and resolver step are private, `models_for_claims`'s
  signature is unchanged, and `engine.__all__` does not move. `smv.py` and the
  frozen envelope are untouched.
- The corpus sweep (`P15R-M`) runs after this row and validates emissions over
  both corpora plus the fixture answers; nothing here pre-empts it.
- Every new behaviour is pinned with the mutate-the-pin discipline; the
  evidence file records each mutation.
