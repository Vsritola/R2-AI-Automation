# 0116 — What running the prover inside the loop taught: the trace, the page, and the property that does not hold still

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** `P14-I`, written **during** execution rather than at a gate. `0115`
  answered the questions the row would have halted on; this record carries what
  the block found while doing the work, and it exists because
  `docs/plans/v2/P14-J.md` and `docs/plans/v2/P14-K.md` **do not exist**, so
  `0085` decision 3 forbids forward-appending any of it to a brief and requires
  a decision record with the evidence saying so.
- **Model:** Opus 5 — `0080` decision 5's default, as `0115` decision 9's
  section 5 examination fixed it for this row. No fix-attempt escalation was
  reached.
- **Helper agents:** the question was **not put** this session. The session's own
  standing instructions carry *do not call the Agent tool unless the user
  requested it* and *do not use workflows or deep-research unless the user
  requested it*, and the operator did not ask — the same condition `0099`–`0102`,
  `0107`, `0109`–`0111`, `0113`, `0114` and `0115` cite for *not put*, and
  therefore **not** a decline: **the run does not advance.** Ultracode was ON and
  does not override the standing instruction. `0115`'s own header reserved this
  question for the executing session, and this is that session answering it in
  the `0099`–`0102` form: the condition, not a number.
- **Amends / corrects:** nothing frozen. It records two in-flight determinations
  `0115` authorised in substance but did not spell out (decisions 1 and 2), and
  hands four findings to later rows.
- **Related:** `0115` (decisions 1, 4, 5, 6, 7 and 8 are all executed here),
  `0114` finding A, `0113` decisions 2 and 6, `0110` decisions 1, 3 and 5,
  `0109` decisions 3 and 6b, `0108` decisions 1, 4 and 6, `0102` decision 2,
  `0097` decisions 2, 6 and 6b, `0096` decision 7, `0060`, `0044` decision 1,
  `0043`, `0042` decision 6, `0031` decisions 5 and 6, `0085` decisions 2 and 3.

## Context

`P14-I` put the prover inside the repair loop. Everything `0115` decided held;
what follows is what only running it could show. Four of these are for blocks
that have no brief to receive them, and two are determinations this block made
in flight that three later rows will read.

## Decision 1 — `RepairIteration` gains `unverifiable` and `unverifiable_req_ids`, executing `0115` decision 4's own sentence

`0115` decision 4 says, of the fourth verdict: *"`unverifiable` is not a failure
and is not fed back. It joins `unknown` on `0097` decision 2's side of the line:
recorded for a person, never handed to the agent that writes code."*

**Joining `unknown` means being recorded the way `unknown` is recorded**, and on
`RepairIteration` that is a count and a list of ids. Without both, an
`unverifiable` item would be counted nowhere: `total` would stop equalling
`passed + failed + unknown` and the difference would be a **silent loss** — the
failure shape `0110` decision 1 records for a rendering rule one screen over,
where a dropped row loses a proof result instead of failing.

The alternative readings were each worse and are named so nobody re-opens this
as an oversight. Folding it into `unknown` is the merge `0096` decision 7 refuses
by name — *"merging the two would make `summary.unverifiable` a number nobody
could interpret"*. Leaving the count derivable by subtraction records the number
and loses the ids. Recording nothing contradicts the sentence above.

Both fields are **optional with a default**, so every trace 2.0.0 wrote still
validates and every 2.0.0 reader still finds every field it knows;
`contracts/schemas/RepairTrace.schema.json` moves with them inside the one file
`0115` decision 5 opened. The verdict was reachable on the very first live run —
the drill's first generation recorded `unverifiable: 1` and
`unverifiable_req_ids: ["REQ-001"]` — so this is not a defensive field.

## Decision 2 — `REPAIR_TRACE_SCHEMA_VERSION` is deliberately NOT bumped

The trace gains three fields at `P14-I` and stays at `schema_version: 1`.

Every one of them is optional with a default, and no existing field's meaning
moved, so a 2.0.0 trace validates unchanged against the 3.0.0 schema and a 2.0.0
reader still finds everything it knows. The stamp exists because *"a file on disk
outlives the release that wrote it, and a reader needs to know which shape it is
holding"* — and a reader holding either shape can read both.

Recorded rather than left silent because the opposite reading is reasonable and
a later block should find the question decided: bumping it would be a **second**
contract movement in a release whose brief authorised exactly one, and `0115`
asks for no version move. A block that makes a **breaking** change to the trace
bumps it and cites this decision as the boundary it crossed.

## Decision 3 — the served repair trace carries `null` where the stored file omits, and the schema now says so

**Found by a test written to pin something else, which is the only reason it was
found at all.**

`0108` decision 6's rule — *optional, and omitted rather than sent as null* —
holds of `RepairFailure.counterexample` on the model and in
`repair/{job_id}.json`, which `write_trace` serialises with `exclude_none=True`.
It does **not** hold at `GET /generate/{job_id}/repair`: that route declares
`response_model=RepairTrace` **without** `response_model_exclude_none`, which the
verification result route does set. So the served document carries
`"counterexample": null` and `"loop_start": null` where the stored file omits the
keys entirely.

Nothing had ever noticed because **`RepairTrace` carried no optional-`None` field
before `P14-I`**. The moment one existed, the served document stopped validating
against its own declared schema.

**What this block did, and what it deliberately did not.** The schema declares
both fields nullable, so it describes what both addresses really produce, and a
new test validates the **real response body** rather than only the stored form.
The route was **not** changed: `backend/app/routes/generate.py` is `forbidden` to
this block, and adding a response flag to a served route is a contract-shaped
change that should be decided rather than slipped into a block that may not touch
the file.

**Handed forward as a candidate**, not as a defect: adding
`response_model_exclude_none=True` to that route would make its wire match the
verification report's and let both nullables be tightened back to non-nullable in
one change. It is one line and one schema edit, and it is nobody's yet.

## Decision 4 — `POLL_MAX_ATTEMPTS` is retained, no longer gates a running job, and two docstrings elsewhere now describe a ceiling that is not one

`0115` decision 2 removed the elapsed-attempt give-up. The constant itself is
**kept**, for a reason that is about this repository rather than about the page:
`backend/tests/test_ui_workspace.py` holds it above the server's own worst case
(`0045` decision 6, after `DEF-35`), and that file is outside `P14-I`'s write
set. Deleting the constant would have meant editing a file the brief does not
name — an unexpected path, which is a halt.

So the number stays declared and stops being read by `pollJob`, and
`test_ui_generate.py` asserts that absence **over the function** rather than over
the file, because a file-wide search would pass on the declaration alone.

**Two docstrings in `test_ui_workspace.py` now describe behaviour the page no
longer has** — `test_the_polling_loop_declares_a_give_up_condition` and
`test_the_page_waits_out_the_servers_own_worst_case`. Both still **pass**, and
both still assert something true: the constants exist and are sane, and the
declared figure exceeds the server's worst case. What is stale is the prose
around them, which reads as though the count were the give-up condition. Left
standing rather than corrected outside the write set, and named here so the next
block that owns that file corrects it instead of carrying it forward — the
failure `CLAUDE.md` keeps a whole section about.

## Decision 5 — a formal property naming a symbol only the GENERATED code introduces does not hold still across regenerations

**Measured twice, in one session, from two real generations of the same request.**

The drill asked for a two-second debounce on the conveyor interlock and posed
`AG (GVL_Plant.bEStopActive -> FB_Conveyor.fbTripDelay.Q)`. The first generation
named its timer `fbTripDelay` and the property resolved; the second generation
named it **`fbTripDebounce`**, and the same property came back `unverifiable`
with the engine's own reason: *"The model of FB_Conveyor does not represent
'FB_Conveyor.fbTripDelay.Q'."*

Nothing is wrong. The model reported exactly what it could not check, in plain
English, which is `BLUEPRINT_V2_5.md` section 9.2's requirement working. What is
wrong is the **property**: a formal property is approved against the code as it
is *now*, and the loop poses it against the code the model has just *written*.
A property whose identifiers exist only after the change is a property that
silently stops being checkable the next time the change is generated
differently — and it degrades to `unverifiable`, which the loop records and never
feeds back, so the arm goes quiet rather than failing.

**This is `P14-J`'s to plan around**, and it is why this is a record and not a
sentence in an evidence file. That block drills twelve `eval/defects/` fixtures
across two arms; a property drafted against one arm's output and posed against
the other's is the same trap at twelve times the scale, and it would show up as
a prover-on arm that scored no better rather than as an error. The drill's third
property — `AG (GVL_Plant.bEStopActive -> !FB_Conveyor.bRun)` — names only
symbols that exist in the **original** code, and refuted on both rounds.

## Decision 6 — the translator does not map every DEFINE back to an ST symbol, and `fbVfd.bEnable` is the case that proves it

Also measured, and also not a defect this block may touch:
`backend/app/verification/smv.py` is `forbidden` here and the lookup is
`P14-G`'s.

The drill's first property was `AG (GVL_Plant.bEStopActive -> !fbVfd.bEnable)` —
the exact property `P14-H` approved one block ago. It came back `unverifiable`.
The emitted model **does** carry `fbVfd_bEnable` as a `DEFINE`, but that line
carries **no `-- <ST name>` mapping comment**, unlike every `VAR` line and unlike
two of the DEFINEs below it. `FB_Conveyor.fbVfd` is out of subset
(`nested-fb-out`), so `fbVfd.bEnable` is a **call argument** rather than a
modelled variable, and the name in the model is the argument expression.
`smv_name_for` is an exact-match inverse (`0113` decision 5) and has nothing to
match, so `_resolve_property` leaves the dotted name alone and the classifier
reports, correctly, that the model does not represent it.

Named, not fixed. Whether an out-of-subset call argument **should** be
addressable by an approved property is a translator question, and the honest
answer may be that it should not be — in which case what is owed is a better
sentence at the point of drafting, not a mapping. Either way it belongs to a
block that may edit `smv.py`.

## Decision 7 — the repair loop still has no cooperative cancellation point, and the prover step does not remove one

`routes/verify.engine_verdicts` takes a `JobContext` so that a job checking
twelve requirements does not appear hung. The loop has none to give: it is
called from `generate_task` without one, and `backend/app/routes/generate.py` is
`forbidden`. So the loop passes a null context that reports nothing and cancels
nothing.

**This costs no cancellation the loop had.** `run_repair_loop` has never called
`checkpoint()` — it has no context — so a loop-on generation has always run its
agent calls without a cooperative cancellation point. What changed is the
**length** of that stretch: `0115` decision 1's window is `7200 + 4NT` seconds,
so the uninterruptible stretch can now be hours where it was minutes. That is a
real cost of the answer the operator gave and is recorded as one.

Closing it needs the call site, which is one keyword argument threaded from
`generate_task` into `run_repair_loop`. Nobody's yet.

## Decision 8 — `VerificationReport.schema.json` still describes `property` as *"as the engine received it"*, and that has been false since `P14-G`

`0114` finding A recorded that `0108` decision 5's phrase is false as written:
`verify.py` hands `run_property` the requirement's **stored** ST text while the
`.smv` model is built from `_resolve_property`'s rewrite, so the file the engine
parsed and the field the report carries are two different strings **on purpose**
— and the purpose is that this one reads in the engineer's own names.

`0108` is frozen and `0114` carries the correction. The **schema file** carries
the same false sentence in its `counterexample.property` description, and
`contracts/` is `forbidden` to `P14-I` — the class move was measured to leave the
wire byte-identical precisely so that no file under `contracts/` other than
`RepairTrace.schema.json` would appear in the diff. `P14-I`'s copy of the models,
which did move, carries the correction in a `#` comment.

Handed to `P14-K`, which is where declarations are trued up, alongside the three
`BLUEPRINT_V2_5.md` lines that row already holds.

## Decision 9 — what the drill could not do, stated so no later reader infers more from it than it proves

`0115` decision 10 did not confer `OBSERVED:` because screenshots cannot be
exported from this tooling. Executing the drill found a **second** limitation of
the same family, and it is sharper: **the browser pane could not composite**, so
pointer hit-testing and keyboard focus never reached the page. A click dispatched
at a control's own rendered coordinates landed on a different element, and
`focus()` left `document.activeElement` empty.

Every control was therefore activated by calling its own DOM `click()`, which
runs the page's own handler — `generateBody`, `saveProviderSettings`, the
requirements editor's save and approve, `verify-run`. **What that proves and what
it does not** is worth stating exactly, because the difference is the whole value
of a page drill: the page's own request-building code ran and its requests are in
the browser's own network log, which is the artifact every claim is cited
against; the page's **reachability** — that each control can be hit by a pointer
where it is drawn — is **not** proven by this drill and was not proven by
`P14-H`'s either.

## Consequences

- **`PROGRESS.md` takes no edit from this record.** `0115` decision 11 wrote its
  two candidates at the gate; the three this record adds (decisions 3, 6 and 7)
  are named here and are deliberately **not** written to the board, because the
  board's *Candidates* section is `0115`'s to have edited at its gate and this
  session's only board write is `close-block.ps1`'s tick.
- **`P14-J` inherits decision 5 by name**, on top of the three things `0115`
  already hands it.
- **`P14-K` inherits decisions 4 and 8**, alongside the three falsified
  `BLUEPRINT_V2_5.md` lines its row already carries.
- **The envelope does not move.** 28 paths, 33 schemas, `API_VERSION` still
  `1.0.0`, the error-code census still 59, and exactly one file under
  `contracts/` in the diff.

## Standing obligations this record opens or leaves standing

1. **`0110`'s corpus-sweep obligation is left STANDING for the THIRD consecutive
   row.** `P14-I` adds a rendering into a prompt and touches
   `backend/app/verification/smv.py` not at all, so it is not the block that owes
   it (`0115` standing obligation 1).
2. **The twelve committed repair transcripts and the `loop-on-*` scorecards stop
   reproducing at this block's close**, and nothing in preflight says so
   (`0115` decision 7). `P14-J` re-records them.
3. **`0031` decision 5's evaluation-harness gate is owed against
   `repair_st.md` version 2** and is `P14-J`'s (`0115` standing obligation 2).
4. **The repair-trace route's missing `response_model_exclude_none`** —
   decision 3. Unowned.
5. **The translator's unmapped call-argument DEFINE** — decision 6. Unowned.
6. **The loop's absent cancellation point** — decision 7. Unowned.
7. **`TraceabilityMatrix.proof_results` has no producer** — `0108` decision 3.
   Untouched here and still unowned.
8. **Pushes remain paused under `0095`.** This session commits locally and the
   tree ends clean. No ahead-count is stated here; re-derive it with
   `git status -sb`.
