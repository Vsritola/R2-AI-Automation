# 0113 — The requirement formalizer: the fifth prompt, properties in the engineer's own names, and the lookup that cannot be guessed

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** none. This is a **gate session**, in the shape `0094`, `0107` and `0109` used:
  it authors `docs/plans/v2/P14-G.md`, answers the five questions that block would
  otherwise have halted on, and edits one board row. It writes **no product code** and
  ticks **no row**. `P14-G` executes against it in a fresh context (`0085` decision 2's
  precondition is met by this record and that brief existing on disk before the boundary).
- **Model:** Opus 5 — `0080` decision 5's default. `P14-G` itself is at the **frontier
  floor** and this authoring session changes no safety-critical surface, so no escalation
  was needed. No gate failed; the two-fix budget was never opened.
- **Helper agents:** the question was **not put** this session. This session's standing
  instructions forbid the Agent and Workflow tools absent an explicit ask, and the operator
  did not ask — the same condition `0099`–`0102`, `0107` and `0109` cite for *not put*, and
  therefore **not** a decline: the run of consecutive declines does not advance. Ultracode
  was ON and does not override the standing instruction. **Five** gated questions **were**
  put, in plain language with pros, cons and a recommendation each, and all five were
  answered — decisions 2, 3, 4, 5 and 6.
- **Supersedes / amends:** it **corrects `0107` decision 7** on one point of fact — that
  decision calls `P14-G` *"a fourth agent system prompt"* and it is the **fifth**
  (decision 1). Nothing else in `0107` moves; its eleven-row table, its additive-only
  bound and its safety-critical designation for this row all stand, and the designation is
  **strengthened** rather than weakened by the correction. It **opens the 3.0.0 HTTP
  envelope a second time**, by addition only, under `0107` decision 3's rule and `0081`
  decision 4's growth clause (decision 4). It **opens `backend/app/verification/smv.py`'s
  frozen public surface by exactly one name** (decision 6), which `P14-F`'s brief listed as
  a halt-with-a-proposal and this record is that proposal, answered. It leaves `0108`
  untouched in full.
- **Related:** `0107` (the 3.0.0 gate — decisions 3 and 7), `0108` (the 3.0.0 envelope
  record), `0109` (the engine runs; decision 7 is the fact this row now discharges),
  `0110` (what running the engine taught), `0031` decision 5 (**the** untrusted-content
  record; decision 1 is its fifth application), `0094` decisions 2, 4 and 5 (the
  draft-then-approve machinery, the second prompt, `formal_property` left null *"3.0.0
  writes it"*), `0096` decisions 6 and 7 (the third prompt; `unverifiable`'s meaning),
  `0097` decision 3 (the fourth prompt — the one `0107` decision 7 did not count),
  `0101` decisions 3, 4 and 5 (the requirements routes, what approval means, the
  `replace` guard), `0032` decision 3 (`build_prompt_payload` — the single place that
  decides what a model is shown), `0042` decisions 2 and 3 (the error-code table and its
  census), `0030` decision 1 (`resolve_readable_source`), `0080` decisions 2, 3 and 5,
  `0085` decisions 2 and 3, `0020` decision 6, `0095` (pushes paused; why this session
  commits locally).

## Context — measured this session, base commit `977ba37`

Working tree clean, **ahead 87** of `origin/main`, pushes paused under `0095`.
`PENDING_CI_RECORDS.md` carries **no** `### OPEN` heading — the grep exits 1 with empty
stdout, which is the passing absence. `board.ps1 -Check` reports **PASS: 129 rows**.
`P14-A` through `P14-F2` are all `[x] done`; `P14-G`'s single `dep:P14-A` is therefore
satisfied and it is the first open row on the board whose dependencies are met (`P5-B` is
`CUT`).

Eleven facts were derived first-hand before this record was written, and four of them —
`F1`, `F5`, `F6` and `F9` — are what shaped it. Every one of the eleven is restated in
`docs/plans/v2/P14-G.md`'s `facts` block with a
`rederive` command each, so the executing session re-runs them rather than trusting this
paragraph.

## Decision 1 — the formalizer's prompt is the product's **fifth**, not its fourth

`0107` decision 7 reads: *"`P14-G` is safety-critical — it is a fourth agent system
prompt."* `PROGRESS.md`'s row copies the phrase. **Four prompt ids exist on disk today**:

```
$ grep -h -m1 "^id:" backend/prompts/*.md | sort
id: generate_st
id: repair_st
id: requirements
id: verify_st
```

`generate_st` was *"the only system prompt in the product"* at `0031` decision 5;
`0094` decision 4 recorded the second (`requirements`), `0096` decision 6 the third
(`verify_st`), and **`0097` decision 3 the fourth** (`repair_st`, shipped at `P13-G`).
`0107` was written after all four existed and still said *fourth* — an arithmetic slip,
not a boundary, and it is corrected here rather than carried into a sixth document.

**The correction changes nothing about the designation and everything about two counts.**
`P14-G` remains safety-critical at the frontier floor with a mandatory halt, for exactly
the reason `0107` gave. But two assertions in the suite are keyed to the number and they
say different things on purpose:

- `backend/tests/test_verification.py:749`,
  `test_the_product_now_has_four_agent_prompts`, is a **census** —
  `ids == {"generate_st", "requirements", "verify_st", "repair_st"}`. It is edited to five
  **and renamed in the same commit**. Its own docstring says why it is a census and not a
  `>=`: *"a `>=` would have absorbed the fourth prompt in silence."*
- `backend/tests/test_requirements.py:287`'s non-vacuity floor is `>= 4` and moves to
  `>= 5` — a **strengthening**, the same direction it moved at `P13-F` and `P13-G`.
- `backend/tests/test_repair.py:361`'s `len(templates) >= 4` still passes at five and is
  **not** touched. Stated so that a session finding two failures and not three does not go
  looking for a third.

Neither is weakened, and neither is bypassed. `test_requirements.py`'s enumeration reads
`PROMPTS_DIR` rather than naming files, so **the new prompt fails the existing suite the
moment the file exists and before it carries the declaration** — the design `0096`
decision 6 recorded as having paid for itself twice. It pays for itself a third time here.

The obligations `0031` decision 5 attaches are unchanged and bind the new template:
the untrusted-content declaration is present in the **rendered** prompt, absent from every
module of the package that renders it (which is what proves it came off disk), and the
prompt carries a front-matter `id` and `version` so a later evaluation harness can say
*which* prompt it scored.

## Decision 2 — the drafter is shown the project's real code

**Gate question, answered by the operator 2026-08-28:** *requirement + project code.*
Put with three options — the requirement text alone, the requirement plus a budgeted
selection of the project's Structured Text, or the requirement plus one generation run's
output — and answered with the second.

**Why the first was refused, and it is a measurement rather than a preference.** The
property the drafter writes is handed to the engine **verbatim**:
`backend/app/verification/engine.py:511` passes `requirement.formal_property` straight into
`translate_pou(properties=…)`, and `smv.py`'s `_property_section` emits it under `SPEC` or
`LTLSPEC` with no rewriting at all. NuSMV then answers *undefined identifier* for any name
the model does not declare — measured, not supposed: `PROPERTY_OUTSIDE_THE_SUBSET`
(`backend/tests/test_verify_route.py:703`) is exactly that case against the real binary. A
drafter shown only the requirement text must invent its identifiers, so nearly every
property it wrote would be refused by the engine and reported `unverifiable`. That is a
producer whose output nothing can consume, which is the shape `0109` decision 7 went out
of its way to prove this release does *not* have.

**Why the third was refused.** Scoping formalization to a generation job would make the
property a function of one run's output, and would force the engineer to generate code
before they could formalize a requirement — the reverse of the order the product already
works in, where an approved requirement set is the *input* to generation and
`POST /verify` refuses without one.

**The mechanism already exists and no new selection path is invented.**
`backend/app/context/sources.py:347`'s `build_prompt_payload(store, *, project, node_ids,
strategy, budget, instructions, prompt, count_tokens)` is *"the single place that decides
what a model is shown"* (`0032` decision 3), it is what `/generate` and `/context/preview`
both call, and every path it takes into the filesystem goes through
`resolve_readable_source` (`0030` decision 1). The formalizer calls it. It does **not**
grow a second selection path, and it adds nothing to `GraphStore` — `select_pool` reads
through `query` and `subgraph`, both already public and already frozen, so this block
**reads** lane L1 and writes none of it.

## Decision 3 — the property is written in the engineer's own ST symbol names

**Gate question, answered by the operator 2026-08-28:** *the engineer's names.*
Put as two options — `GVL_Plant.bEStopActive` or `GVL_Plant_bEStopActive`.

The reason is `BLUEPRINT_V2_5.md` §9.2's own sentence: *"with a human review step in the
UI before execution."* A review step is a person reading a property and deciding whether it
says what they meant. `AG (GVL_Plant.bEStopActive -> !fbVfd.bEnable)` can be read by the
engineer who wrote those names. `AG (GVL_Plant_bEStopActive -> !fbVfd_bEnable)` cannot be
reviewed so much as tolerated, and the block that renders it on screen is `P14-H`, whose
whole subject is that review.

It is also the same rule the product already applies in the opposite direction: `0107`
decision 5 requires counterexample traces to render in original ST symbol names, and
`P14-D` built `SymbolMapping` and `st_symbol_for` to do it. A product that renders its
*answers* in the engineer's names and demands its *questions* in the engine's would be
inconsistent for no gain.

**What this costs is decision 6.**

## Decision 4 — the drafting has its own address: `POST /requirements/formalize`

**Gate question, answered by the operator 2026-08-28:** *its own endpoint now.* Put with
three options — its own path, an internal module wired up later by `P14-H`, or a flag
folded into the existing extraction call.

- **The shape is `POST /requirements/extract`'s, exactly** (`0101` decision 3): `202` with
  a `Job`, polled with the loop the page already has, because it makes a model call. The
  task returns `None` for the reason `requirements_extract_task` returns `None` — a drafted
  set is not per-job, it lands at the fixed key, and the page re-reads it with
  `GET /requirements`.
- **The envelope opens by addition only.** `contracts/openapi.json` declares **27** paths
  at `977ba37` and will declare **28**. `0107` decision 3's bound is *"no path, method,
  schema or property is removed or narrowed"*, which an addition satisfies; `0081`
  decision 4's growth clause is *"only when a block needs each piece"*, and this block
  needs this piece. **`API_VERSION` does not move** — it is the string `1.0.0` at
  `backend/app/version.py:8` and moving it is a **halt**, not a decision a block may take
  (`0077` decision 6, `0107` decision 3). The arithmetic is re-run at `P14-K`.
- **Why the second option was refused, and it is a repeat rather than a hypothetical.**
  `P13-E` shipped `draft_requirements` with **zero product callers**;
  `backend/app/routes/requirements.py`'s own docstring records the consequence in as many
  words — *"until it, nothing in the product wrote a requirements file"*, so on a
  customer's installed copy `load_approved()` always raised and `POST /verify` always
  refused. Shipping a second drafter with no address would be the same defect a second
  time, with `P14-H` as the block that discovers it.
- **Why the third was refused.** Folding property drafting into `POST /requirements/extract`
  would make re-drafting a property impossible without re-drafting the requirements, and
  re-drafting the requirements destroys the wording the engineer edited and read. `0101`
  decision 5 built `replace` to protect exactly that.

**The request body carries the selection, not the text.** `RequirementsFormalizeRequest`
mirrors `GenerateRequest`'s selection fields — `project`, `node_ids`, `strategy`, `budget` —
plus `replace`, because decision 2 makes the code the input and `build_prompt_payload`
takes precisely those. It carries **no `source`** and no requirement text: the requirements
come from the stored document, and a body that could name them would let a caller formalize
something the server never drafted.

**The approved-set guard is reused, not re-invented.** Formalizing an approved set replaces
it — `write_draft` refuses to *write* an approved document but happily *replaces* one, and
the replacement is a draft. That is precisely §9.2's review step and it is the safe
direction, but it must be **asked for** rather than suffered: the same `replace: bool =
False` flag and the same `ERR_REQUIREMENTS_APPROVED_EXISTS` refusal, checked before the
provider is resolved and before any call is spent, for the reason `0101` decision 5 gives —
*"a guard that only fires there protects the operator's approval and not their money."*

## Decision 5 — a drafted property is shape-checked before it is stored, and the engine is not run

**Gate question, answered by the operator 2026-08-28:** *shape check only.* Put with three
options — no check, a shape check, or running the prover on the draft.

The check is **pure**, runs inside the block's own module, and has two halves:

1. **The text is a well-formed temporal-logic expression** — balanced parentheses, an
   optional leading `SPEC` / `LTLSPEC` / `CTLSPEC` / `INVARSPEC` keyword, and no token
   outside the permitted set of identifiers, integer literals, the boolean and comparison
   operators, and the CTL/LTL modalities.
2. **Every identifier it names occurs in the code the drafter was shown**, computed over
   the same text `build_prompt_payload` returned, with comments and string literals masked.

A reply failing either is fed back through the retry loop — the pattern
`generate_structured` already implements at `STRUCTURED_MAX_ATTEMPTS = 3` — and a reply
that never validates fails the job with a code of its own, never storing a partial set.

**Running the engine at draft time was refused, and the reason is `run-block` §5 rather
than cost.** It would start the prover from a **second** place in the product. `0109`
decision 1 made the first such site safety-critical on `0029` decision 3's constraint list,
and refused by name to generalise `_run_cli` into a shared spawn helper *"because it would
put a safety-critical surface's guarantees behind a parameter list"*. Adding a second
spawn site to buy a convenience on the drafting path is the same trade in the other
direction, and it is declined. **The block starts no process.**

The half of the check that is *not* claimed, stated so no later block reads more into it:
a property can pass both halves and still be false, meaningless, or a faithful statement of
the wrong requirement. That is what the human review step is for, and it is `P14-H`'s.

## Decision 6 — `smv.py` gains exactly one public name, `smv_name_for`, and the reason is measured

**Gate question, answered by the operator 2026-08-28:** *add one function to the
translator.* Put with three options — the lookup inside the translator, the lookup
reconstructed from outside it, or a refusal of every ambiguous name.

Decision 3 stores properties in ST symbol names; the engine consumes SMV names. Something
must translate between them. **It cannot be a spelling rule, and this was measured against
the corpus rather than argued.** Translating the **32** `PlantLine_PLC` container POUs —
`_container_blocks()`'s population, `.tcpou` only — yields **966** symbol-map rows. Of
those, **344** name a real location rather than a mid-scan intermediate, and **131 of the
344 — 38% — are not reachable by any naming rule.** Four distinct families, one example
each, every one from the tracked corpus:

| ST symbol | what a spelling rule gives | what the model actually calls it |
|---|---|---|
| `GVL_Io.xPalletizerSensor` | `xPalletizerSensor` | `GVL_Io_xPalletizerSensor` |
| `FB_AlarmManager.bCriticalActive` | `bCriticalActive` | `bCriticalActive_nd1` |
| `FB_Conveyor.fbSensor.fbDebounce.tonDebounce.Q` | `fbSensor_fbDebounce_tonDebounce_Q` | `fbSensor_fbDebounce_tonDebounce.Q` |
| `FB_Conveyor.fbSensor.fbDebounce.tonDebounce.IN` | `fbSensor_fbDebounce_tonDebounce_IN` | `fbSensor_fbDebounce_tonDebounce_trig` |

The third row is the one to read twice: an SMV name may itself **contain a dot**, because a
timer is a submodule and `Q` is its field. So the SMV namespace is not flat, and "replace
dots with underscores" is not merely lossy — it is wrong in both directions at once.

**And the map is not injective in the ST direction.** `_fresh` disambiguates, so two
distinct ST symbols whose naive forms collide get different names. Demonstrated on a
synthetic pair rather than found by luck, because the corpus does not happen to contain
one:

```
FB_Outer declares  fbA_b : BOOL;  and  fbA : FB_Inner;   (FB_Inner declares b : BOOL)
  -> st 'FB_Outer.fbA.b'   smv 'fbA_b'
  -> st 'FB_Outer.fbA_b'   smv 'fbA_b_2'
```

**Even after excluding mid-scan intermediates, 24 ST symbols still carry more than one
row** — a state variable and an over-approximated free input standing for the same
location, for instance. So the lookup needs a *rule* for choosing, not just a match.

That rule is structural **inside** the translator and prose **outside** it. Inside,
`_Slot` carries `smv` (the state name), `free`, `external` and `assigned`; the choice is
made from fields. Outside, the only discriminator a consumer has is the English in
`SymbolMapping.origin` — `"… after write 2 of the scan"`, `"over-approximated: …"` — so a
later reword of that sentence would silently select a different signal and the proof would
quietly become a proof about something else. **This repository's whole platform-facts
section is a list of clean-looking checks that were blind to the question**, and building a
new one deliberately, on a verification surface, is the trade this decision refuses.

The third option — refuse every ambiguous name — was refused because on the measured
corpus it discards **24** signals outright, `FB_Conveyor.fbInterlock.fbAlarmManager.
bCriticalActive` among them, which is a symbol in this release's flagship trace.

So, binding on the executing session:

- **One name is added: `smv_name_for(model: SmvModel, st_symbol: str) -> str | None`**, the
  exact-match inverse of `st_symbol_for`, returning the **state** row and never a mid-scan
  intermediate or an over-approximation. `run-block` §5's guard shape applies — the
  identifier is named here and in the brief, and the block may not add a second.
- **`smv.py`'s public surface moves from ten names to eleven**, and
  `test_public_surface_is_exactly_the_ten_names_p14e_opened_it_to`
  (`backend/tests/test_smv_translation.py:310`) is **edited and renamed in the same
  commit**, never bypassed — the procedure `P14-D` and `P14-E` each used on the same test.
- **`properties` are still emitted verbatim.** `translate_pou`'s D-10 contract does not
  move: the rewriting happens in `backend/app/verification/engine.py`, at
  `models_for_claims`, which already holds the model and the map.
- **Resolution is three steps, in order, and step 3 is what preserves `P14-F`.** For each
  identifier in the stored property: (1) if it is already an `smv_name` in the map, keep
  it; (2) else if it is an `st_symbol` in the map, rewrite it; (3) else leave it, and let
  the engine refuse it as it does today. Step 1 keeps `PROPERTY_THE_CODE_REFUTES`
  (`AG (bStart -> bRunning)`) working unchanged and step 3 keeps
  `PROPERTY_OUTSIDE_THE_SUBSET` (`AG (rSetpoint = 0)`) reaching *undefined identifier*, so
  **`P14-F`'s two pinned properties keep their present verdicts** and that is an exit
  criterion rather than an expectation.
- Identifiers are tokenised **longest-dotted-path first**, for the reason `SymbolMapping`'s
  own docstring gives about `tonTripDelay` and `tonTripDelay.Q`: a shorter match reached
  first rewrites the wrong thing.

## Decision 7 — the new error codes owe sentences in `app.js`, and that is not a page change

`test_the_census_is_not_vacuous` (`backend/tests/test_ui_generate.py:112`, asserting at
`:212`) pins the backend's error-code census at **55**, and
`test_every_backend_code_has_a_sentence` (`:221`) requires each one to have an entry in
`app.js`'s
`ERROR_HELP` table. A block that adds codes and no sentences fails that test — as it fired
at `P9-G` and again at `P13-A`, both times *"from the direction that matters"*.

So `backend/app/ui/app.js` is in this block's `write_set`, **restricted to `ERROR_HELP`
entries and the census constant's counterpart**, and to nothing else. It is a table edit
the suite demands, not the review screen; the screen is `P14-H`'s and this block adds no
control, no journey step and no rendering. Stated here because three Phase 14 briefs list
`backend/app/ui/**` as `forbidden` with the words *"`P14-H` owns the report page"*, and a
session reading that as covering the error table would be stuck between two tests.

Message discipline is `0042` decision 2's, unchanged: the backend message states the
**fact** and the `ERROR_HELP` sentence states what to do about it, because `explainCode`
composes the two and a backend message that repeats the advice reaches the reader twice —
the defect the `P13-H` drill saw on screen and no unit test could see.

## What this record does NOT decide

Named so that no later block reads an omission into it:

- **The page.** No screen, no control, no rendering of a property or a trace. `P14-H`, and
  `frontend/**` stays frozen. The single exception is mechanical and is decision 7's
  subject.
- **`VerdictStatus`.** It stays three-valued. `0109` decision 5's correction stands: that
  vocabulary is the **agent's** reply surface, and this block does not touch the agent.
- **`unverifiable`'s meaning.** Unchanged from `0096` decision 7. A property naming a
  symbol that resolves to nothing is refused by the engine exactly as it is today, and
  arrives as `unverifiable` through `P14-F`'s existing path. No new status, no new
  producer.
- **`TraceabilityMatrix.proof_results`.** Still declared and empty; `0108` decision 3's
  standing obligation is untouched.
- **Retention, or a second stored document.** One fixed-key requirements file, as
  `0101` decision 3 left it, including its recorded concurrency limitation.
- **Anything about the installer, the `v2.0.0` tag push, or `0056`.** `0095`'s pause
  governs the first two, and the three obligations `P13-M` opened remain owed.

## Consequences

- **`PROGRESS.md`'s `P14-G` row** gains its `spec:` pointer, the five gate answers
  transcribed as binding, and the correction from decision 1. No status field moves; the
  row stays `todo` and `close-block.ps1` remains the sole writer of a tick.
- **`docs/plans/v2/P14-G.md` exists on disk**, which is `0085` decision 2's precondition
  for satisfying the one-block-one-context boundary with a context reset rather than a new
  process.
- **`P14-H`'s two deps are now both briefed or done.** `P14-F` is `done`; `P14-G` has a
  brief. `P14-H` itself remains `spec:-` and this record authors no brief for it — so a
  durable `P14-H` fact found during `P14-G` **cannot be forward-appended** and takes a new
  decision record, with the evidence saying so (`0085` decision 3).
- **The 3.0.0 path count becomes 28** and is re-derived at `P14-K` against
  `contracts/openapi.json`, never from this sentence.
- **`formalizable` gains its first consumer.** It is written once at
  `backend/app/requirements/models.py:153` and read by nothing in `backend/app/` today;
  `0094` decision 5 called it *"a judgement about whether a formal statement is possible,
  not a promise to write one"*, and this is the block that reads the judgement.

## Standing obligations this record opens or leaves standing

1. **`0031` decision 5's evaluation-harness gate, now over five prompts.** The
   `id`/`version` stamp exists so a harness can say which prompt it scored; the harness
   still does not score any of them. Unchanged and still owed.
2. **`TraceabilityMatrix.proof_results` has no producer** — `0108` decision 3. Unowned.
3. **`0110`'s corpus-sweep obligation**, owed by the block that adds a rendering rule.
   `P14-G` adds none; it is left standing for `P14-H`.
4. **The three obligations `P13-M` opened remain untouched and still owed** — the `v2.0.0`
   tag push, the stale `dist/` tree, and the unmeasured 2.0.0 installed-file counts.
   `0095`'s pause governs the first.
5. **`DEF-60`** — the intermittent Windows engine-digest test failure registered at
   `977ba37` — is open and unowned. `P14-G` touches `test_smv_translation.py` and may see
   it; seeing it is not owning it.
