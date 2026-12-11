# 0118 — The twelve fixtures describe code that does not exist yet, so the formalizer is shown the applied corpus

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-J`, **in flight**, at a halt taken under `CLAUDE.md`'s
  *"halt for a genuine plan-versus-reality contradiction"*. The brief was executed as
  written through Method step 3; step 3 returned a result the method cannot proceed from,
  and the operator answered the question at the gate this record opens.
- **Model:** Opus 5 — `0080` decision 5's default, unchanged from `P14-J`'s own routing.
- **Helper agents:** the question was **not put**. This session's standing instructions
  carry *do not call the Agent tool unless the user requested it* and *do not use
  workflows or deep-research unless the user requested it*, and the operator did not ask
  — the same condition `0099`–`0102`, `0107`, `0109`–`0111` and `0113`–`0117` cite for
  *not put*, and therefore **not** a decline: **the run does not advance.** Ultracode was
  ON and does not override the standing instruction.
- **Supersedes / amends:** **amends `0117` decision 7** — which corpus the formalizer is
  shown when drafting the drill's twelve property sets — and **falsifies one sentence of
  `0117` decision 8**, which is corrected below rather than edited in place. `0117` is
  frozen and is not touched; everything else in it stands, including decision 8's
  binding rule that a property may be **rejected but never retyped**.
- **Related:** `0117` decisions 3, 5, 7 and 8 (the drill's method), `0116` decision 5
  (the degradation trap this record deliberately reopens), `0113` decisions 2 and 5 (the
  formalizer and its shape check), `0096` decision 2 (the ordering rule), `0092`
  decisions 4 and 5 (what a hand-authored fixture bounds), `0081` decision 5 (the
  direction is not a gate), `0080` decision 2 (load-bearing drift halts).

---

## Why this record exists

`P14-J`'s Method step 3 is *"the formalize mode, and the twelve drafts"*. It ran. It
produced **zero formal properties**, on **all twelve fixtures** and on **all 22
formalizable requirements**, at a cost of twelve live model calls and with
`check_property` refusing **nothing**.

`0117` decision 7 binds every property in `eval/defect-properties/` to be
formalizer-drafted, and decision 8 forbids the operator retyping one. With the drafted
path returning nothing, the prover-on arms would pose nothing, both would be byte-identical
to their prover-off counterparts, and `P14-J`'s own Method step 2 names that outcome in
advance: *"two arms that look different and are not"*. That is a contradiction between the
plan and the machine, and it is not `P14-J`'s to decide in flight.

## What was measured, this session, at `20fad55`

| # | Measured | Value |
|---|---|---|
| 1 | Fixtures formalized, live, through `python -m backend.eval formalize --record` | **12 of 12** |
| 2 | Requirements marked `formalizable` across the twelve | **22 of 32** |
| 3 | Formal properties drafted | **0** |
| 4 | Properties `check_property` refused | **0** — the model declined *before* proposing, so the shape check never fired |
| 5 | Attempts spent per fixture | **1** — no retry was needed anywhere, because nothing was rejected |
| 6 | Identifiers in the code the formalizer was shown | **273**, identical for all twelve: `build_prompt_payload` selects the whole `PlantLine_PLC` project |

The tool's own `_declined_warnings` named every one of the 22, and the model's warnings
gave the reason each time. Two shapes, and both are correct answers:

- **A signal the answer introduces and the corpus does not have** — `bAckRequest`,
  `bHoldRequest`, `bRising`, `uiTxCount`, `rIntegralTerm`, `bIndexRejected`, `rSpanMin`,
  `rSpanMax`, `rPercentOfSpan`, `rSpeedError`, and a 2-second delay element for
  `conveyor-trip-delay-slows-estop`. *"I will not invent a signal to make the requirement
  expressible."*
- **A requirement about the block's interface** — *"FB_Vfd must declare an output named
  `rSpeedError` of type REAL"* — which is a statement about a declaration and not about
  reachable state, so no temporal property expresses it at all.

## Decision 1 — the cause, proven outside the product rather than inferred

`eval/defects/` is a **generation** corpus. Each fixture's `prompt` asks for a feature to
be *added*, and `0096` decision 2 extracted each requirement set **from that prompt**. So
the requirements describe the code the *answer* introduces. The product's formalizer is
shown `code_identifiers(code_shown(prompt))`, built by `build_prompt_payload` from the
**ingested graph** — the code as it stands *before* the answer. The two never overlap on
the new symbols, by construction.

**Demonstrated, on a throwaway copy, before anything was changed** (the standing rule:
prove the cause before the workaround). `testdata/project` was copied, one fixture's
recorded answer was applied over the copy through the product's own apply gate, the copy
was re-ingested, and the **same** formalizer was asked the **same** requirement set with
the **same** model. Only the corpus differed. It drafted immediately:

> `REQ-001` → `AG (fbInterlock.fbAlarmManager.bCriticalActive & bRun & !tonTripDelay.Q -> fbVfd.bEnable)`

So the declines are a fact about **which code the formalizer is shown**, and not about
the harness, the prompt, the model or the requirement sets.

## Decision 2 — the formalizer is shown the **applied** corpus

Put at this gate as *draft against the applied code* / *report it and run the arms empty*
/ *stop and take a decision record*, and answered **draft against the applied code**.

For each fixture the harness now applies that fixture's recorded answer to a **throwaway
copy** of the corpus, re-ingests the copy, and drafts against that — which is the journey
a real engineer takes: generate, apply, re-ingest, formalize. `eval/defects/` and
`testdata/` are read and **not one byte of either is edited**; the copy is a temporary
directory and is removed when the run ends.

`0117` decision 7's other three bindings are **untouched and re-adopted**: the properties
are formalizer-drafted and never hand-authored; the writer refuses to write an approved
document; and *draft, stop, approve, commit, then record* still gates everything after it.

**The mechanical constraint that shapes the implementation, recorded so it is not
rediscovered.** `resolve_readable_source` resolves a stored path as
`Path.cwd() / candidate`, and `resolve_project_dir` returns a directory **relative to the
process working directory**, so a corpus outside the working directory cannot be ingested
at all — it raises `AbsolutePathRejectedError`. The applied copy therefore needs the
working directory moved onto it, which the harness does with a save-and-restore context
manager of exactly the shape `projects_root_env` already uses for the environment
variable it manipulates. This is `CLAUDE.md`'s already-recorded
*"`AUTOMATIONAI_PROJECTS_DIR` must resolve inside the backend process's working
directory"* trap, met one layer further in.

## Decision 3 — the sentence of `0117` decision 8 that is now false, corrected here

`0117` decision 8 reads:

> *"A drafted property therefore **cannot** name a generated-only symbol; the drafter is
> refused and retried."*

That was true of the path `0117` described and is **false of the path decision 2
adopts**. Under decision 2 the identifier set is built from the **applied** code, so a
drafted property *can* name a generated-only symbol — indeed it usually must, because
that is what the requirement is about.

**So `0116` decision 5's trap is deliberately reopened, with its cost stated rather than
absorbed.** That record warns that a property naming a generated-only symbol degrades to
`unverifiable` the next time the code is generated differently, *"so the arm goes quiet
rather than failing"*. Three things bound the damage here, and none of them removes it:

1. The drill's answers are **recorded fixtures**, not fresh generations, so the code the
   property is drafted against is byte-identical to the code it is checked against, in
   this drill and every replay of it.
2. `check_property` still runs, so a property naming a symbol in **neither** corpus is
   still refused and retried — the mechanism is not disabled, only re-pointed.
3. The refusal count is still published (`0117` decision 8's requirement, unchanged).

What is **not** bounded: a property drafted this way is not portable to a different
answer for the same requirement, and the drill's cards must not be read as if it were.

## Decision 4 — `0117` decision 3's "best case" is corrected before the number exists

`0117` decision 3 calls `conveyor-trip-delay-slows-estop` *"the prover's best case and
nearly a foregone result"*, because `0116` decision 5 recorded
`AG (GVL_Plant.bEStopActive -> !FB_Conveyor.bRun)` refuting on both rounds of `P14-I`'s
live drill.

**That property is not a formalization of that fixture's requirement.** The fixture's
single requirement asks for a **2-second delay** between a critical alarm and the
interlock disabling the VFD; the refuting property asserts that an E-stop takes the belt
down with **no** delay at all. They are different statements, and the recorded one was
**hand-typed through `P14-H`'s review screen** — which is exactly the edited path `0117`
decision 8 forbids this drill from using. The property the formalizer actually drafts
from `REQ-001`, quoted in decision 1 above, describes the delayed behaviour as
*correct*, because the requirement asks for it.

**Consequence, recorded before the drill runs, which is the only time recording it is
honest:** the prover may well **not** convert `conveyor-trip-delay-slows-estop`, and if it
does not, that is not a failure of the prover. It is the fixture's requirement
authorising the behaviour the fixture calls a defect. `0117` decision 3's ceiling — at
best 5/8 → 7/8, realistically 5/8 → 6/8 — is therefore **loosened downward at its best
case**, and a result of 5/8 is now a possible honest outcome rather than a sign that
something broke. `0081` decision 5 governs unchanged: the direction is not a gate.

Also corrected, because it is quoted in `P14-J` fact `F10` and would otherwise be carried
forward: `P14-I`'s hand-typed property named **`fbTripDelay`**, and the symbol the
fixture's answer actually declares is **`tonTripDelay`**. `fbTripDelay` is in neither
corpus. The hand-typed property named a signal that has never existed anywhere, which is
`0116` decision 5's trap in its purest form and a sharper argument for decision 8's
no-retyping rule than that record made for itself.

## What this record does NOT decide

- **Whether the prover helps.** Still the result, still not a gate (`0081` decision 5).
- **Whether a hand-edited `formal_property` should be re-validated.** `0117` decision 8's
  standing obligation 2, unowned, and this record does not take it: it needs
  `routes/requirements.py`, which `P14-J` may not touch.
- **Whether `eval/defects/` should carry a second, pre-existing-behaviour requirement
  set** so the drafted path could work against the unmodified corpus. A real option,
  named and left: it would need a new extraction and would not be comparable with
  `verify-precision-v1`, which is the whole of `0117` decision 2's saving.
- **`0110`'s corpus-sweep obligation.** Still standing, still a fourth consecutive row.
- **`API_VERSION`, the envelope, and the blueprint's falsified lines.** `P14-K`'s,
  untouched, and this record writes no route, no schema and no contract file.

## Consequences

- **`P14-J` resumes at Method step 3**, re-drafts the twelve against the applied corpus,
  and the twelve calls already spent are recorded as spent — they bought the finding in
  decision 1 and they are not recoverable.
- **The drill's honest ceiling is lower than `0117` decision 3 stated**, and it is stated
  here before the number exists.
- **`0116` decision 5's trap is reopened deliberately**, with its bound written down.
- **The evidence must carry decisions 1, 3 and 4 on its face**, because a reader who sees
  only the final cards would otherwise read a modest number as a weak prover rather than
  as a corpus that authorises its own defect.

## Standing obligations this record opens or leaves standing

1. **A drafted property here is not portable to a different answer** — decision 3. It
   binds the reading of every card `P14-J` produces and is not otherwise owned.
2. **`0117` decision 3's best case is downgraded** — decision 4. `P14-K` inherits the
   corrected reading, not the original one.
3. **Whether the fixture corpus should carry pre-existing-behaviour requirements** —
   raised above, unowned.
4. **Every standing obligation `0117` opened stays open**, unchanged by this record.
