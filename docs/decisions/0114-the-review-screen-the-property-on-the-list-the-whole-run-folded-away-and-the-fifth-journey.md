# 0114 — The review screen: the property on the list, the whole run folded away, and the fifth journey the collision check forces

- **Date:** 2026-08-28
- **Status:** accepted
- **Block:** none. This is a **gate session**, in the shape `0094`, `0107`, `0109` and
  `0113` used: it authors `docs/plans/v2/P14-H.md`, answers the six questions that block
  would otherwise have halted on, and edits one board row. It writes **no product code**
  and ticks **no row**. `P14-H` executes against it in a fresh context (`0085` decision 2's
  precondition is met by this record and that brief existing on disk before the boundary).
- **Model:** Opus 5 — `0080` decision 5's default. Decision 7 below records the
  `run-block` §5 examination that says why this row is **not** at the frontier floor, and
  that examination was made against `P14-H`'s own diff surface rather than inherited from
  a neighbouring row. No gate failed; the two-fix budget was never opened.
- **Helper agents:** the question **was put** this session, in plain language with pros,
  cons and a recommendation, and the operator answered **solo** — so this is a genuine
  decline and the run advances by one. `run-block` §4 records that run at **46 consecutive
  declines as of `P9-F`**; no running total is restated here, because a count written into
  a record is stale the moment the next gate runs. Ultracode was ON and did not override
  it. **Six** gated questions were put in total and all six were answered — decisions 1
  through 6, every one of them with the recommendation.
- **Supersedes / amends:** it **corrects one clause of `0108` decision 5** on a point of
  fact — that record describes `Counterexample.property` as *"the formal property text as
  the engine received it"*, and since `P14-G` shipped `_resolve_property` the engine
  receives an **SMV-name rewrite** while the field carries the requirement's **stored ST
  text, verbatim** (finding A below). `0108`'s *purpose* clause — *"a report naming only
  the requirement would silently misdescribe itself"* — is untouched and is in fact better
  served by what the machine does than by what the sentence says. **`0108` is frozen and is
  not edited**; the correction lives here and is carried into `P14-H`'s brief as a fact
  with a rederive command. Nothing else in `0108` moves. It **declines to re-run `0110`'s
  corpus sweep** and records why (decision 4), leaving that obligation standing rather than
  discharging it. It **declares zero paths**: `contracts/**` is forbidden to `P14-H` and
  the 3.0.0 envelope stays at **28 paths / 33 schemas**, `API_VERSION` still the string
  `1.0.0`.
- **Related:** `0107` decision 3 (additive-only) and its eleven-row table, `0108`
  decisions 4, 5 and 6 (the counterexample's shape, the two item properties, declared
  ahead of a producer), `0109` decision 3 (whole states, not deltas), `0110` decisions 1
  and 5 (the renderer's two suffixes; `assignments` is an ordered array), `0111`
  decision 4 (the setting belongs with the thing it changes), `0113` decisions 2, 3, 4
  and 7 (the drafter sees the code, the property is in the engineer's names, formalizing
  always stores a draft, `app.js` opened for the error table only), `0102` decisions 2
  and 3 (`P13-H2`, the shape this row copies), `0101` decisions 3, 5 and 7 (the
  requirements routes, the `replace` guard, panes go inside existing sections), `0042`
  decisions 2 and 3 (the error-code table and its census), `0043` (no `innerHTML` on this
  page), `0074` decision 4 with `0101` decision 10 and `0102` decision 4 (the drill is real
  and `OBSERVED:` is **not** conferred — the precedent decision 5 follows), `0044`
  decision 1 (the live-call terms), `0018` (`frontend/**` frozen), `0080` decisions 2, 3
  and 5, `0085` decisions 2 and 3, `0020` decision 6, `0095` (pushes paused; why this
  session commits locally).

## Context — measured this session, base commit `9b3b1d6`

Working tree **clean** (`git status --porcelain` prints nothing, exit 0), **ahead 90** of
`origin/main`, pushes paused under `0095`. `PENDING_CI_RECORDS.md` carries **no live
`### OPEN` heading**: `grep -E "^###[[:space:]]+OPEN"` exits **1** with empty stdout, which
is the passing absence and is said explicitly here because an unanchored grep for the same
string matches **five** lines, every one of them prose *about* a closed entry inside
backticks. `board.ps1 -Check` reports **PASS: 129 rows**.

`P14-F` and `P14-G` — `P14-H`'s two `dep:` ids — are both `[x] done`, so `P14-H` is the
first open row on the board whose dependencies are met (`P5-B` is `CUT` and halted).

Eleven facts were derived first-hand before this record was written. Three of them —
findings A, B and C below — changed what this record says. Every one of the eleven is
restated in `docs/plans/v2/P14-H.md`'s `facts` block with a `rederive` command each, so
the executing session re-runs them rather than trusting this paragraph.

## What this block is, in one paragraph

`BLUEPRINT_V2_5.md` §9.2 asks for formal specifications *"with a human review step in the
UI before execution"*. Every piece of that sentence now exists except the UI. `P14-G`
shipped `POST /requirements/formalize` and the drafter behind it; `P14-F` shipped the
engine, the merge and the counterexample. **Neither is reachable or visible from the served
page.** This row closes both gaps at once, and it is the same producerless-surface closure
`P13-H2` performed for `POST /verify` — a route reachable since `P13-F` that the page had
never once called.

## Decision 1 — the review step is the requirements list, and the editor that is already there

**Gate question, answered by the operator 2026-08-28:** *on the list, edit in the JSON box.*
Put as three options — the existing list plus the existing editor, a text box per
requirement, or a separate review screen.

Each requirement's `formal_property` is rendered on its row in section 4's
`#requirements-list`, beside the id, the text and the kind. Editing stays in
`#requirements-editor`, the textarea that already holds the whole document as JSON and
already round-trips it — `renderRequirements` sets `.value = JSON.stringify(doc, null, 2)`
and `readEditedRequirements` parses it straight back. Approval stays on the existing
**Approve this list** button and its confirmation pane.

So §9.2's three verbs are satisfied by machinery that already exists and is already tested:
**read** it on the row, **change** it in the box, **approve** it with the button. The block
adds a rendering, not a workflow.

**Why the second option was refused.** A text box per requirement puts **two editors of one
document on one screen**. If a person types into the row box and the JSON box, one silently
wins, and *no gate in this repository can see that* — there is no JavaScript test runner
here, which is the same reason `0018` constraint 3 exists and the same reason this block
carries an `OBSERVED:` designation at all (decision 5). A defect whose only witness is a
human being is one this product should not manufacture on purpose.

**Why the third was refused, and it is a pin rather than a preference.**
`test_the_five_sections_are_unchanged_and_the_panes_are_inside_one` asserts the served page
declares exactly `connect`, `workspace`, `browse`, `generate`, `review` — five sections, in
order. A sixth is not a judgement call; it fails a committed test. `0101` decision 7 settled
the convention one section earlier and `0102` inherited it: **panes go inside sections and
nothing is renumbered.**

**What this costs, stated rather than hidden.** Changing a property means typing into a JSON
box, and a stray comma makes the document unparseable. The page already refuses to save in
that case rather than saving something wrong (`requirementsEditorRefusal`), so the failure
is loud and local — but it is a genuinely awkward edit and this record does not pretend
otherwise.

## Decision 2 — the refuting run is shown **whole**, folded away, and nothing is filtered

**Gate question, answered by the operator 2026-08-28:** *all of it, folded away.* Put as
three options — the whole run behind a disclosure, the whole run always open, or only what
changed at each step.

The counterexample renders as: a **one-line summary** above (which property was proved
false, which engine proved it, how many states, and whether the trace loops), then a
`<details>` disclosure containing **every state, in order, with every assignment, in the
order stored**.

**The numbers are measured, not imagined.** The live refutation carried in
`docs/verification/evidence/v2-p14f-engine-runs.txt` is **2 states of 33 rows each — 66
rows** — over **22 distinct symbols**, with one symbol,
`FB_Conveyor.fbInterlock.fbAlarmManager.bCriticalActive`, appearing **12 times in a single
state**. `loop_start` is **absent** on that CTL trace. That is the size and shape the page
must draw well, and finding B below says why the repetition is correct.

**Why the third option was refused, and this is the load-bearing half of the decision.**
`0110` decision 5 is binding on this row by name: `CounterexampleState.assignments` **must
be read as an ordered array and never collapsed into a symbol-keyed map**, because the
order is NuSMV's declaration order rather than scan order, so *"the last entry for a
symbol"* is an arbitrary intermediate. A change-only view is a filtering rule, and `0110`
decision 1 records that a rendering rule's defect was found **by a corpus sweep and not by
a test** — a silent loss of a proof result rather than a visible failure. This block
declines to invent a second filtering rule for the same data on a surface where no test can
watch it run.

**Why the second was refused.** 66 rows always open pushes the diff pane, the apply pane and
the repair trace off the screen, and a longer trace would be far worse. The fold has
precedent one pane away: `#verification-settings` is already a `<details>` in the same
section, styled and served (`0111` decision 4).

**What this costs.** Once opened, twelve consecutive rows naming the same signal read as a
bug. They are not: the translator gives a variable written several times in one scan a name
per write, and the map maps each of them back to the ST symbol it **is** (`0110`
decision 5). The pane therefore owes a **sentence saying so**, in the same register as the
rest of this page, and that sentence is an exit criterion rather than a nicety.

## Decision 3 — the drafter is shown what the page has already selected

**Gate question, answered by the operator 2026-08-28:** *reuse the existing selection.* Put
as three options — the generate control's selection, an empty body, or a scope control of
its own.

The **Draft formal properties** button posts the same scope the **Ask for a change** button
posts: `project` from `resolveGraphProject`, `node_ids` from the section-3 selection, and
`strategy` from the section-4 scope dropdown — that is, `generateBody`'s object.

**One field must be dropped and one added, and it is not optional.**
`RequirementsFormalizeRequest` sets `extra="forbid"` and declares no `prompt`, so posting
`generateBody`'s object verbatim is a **422 at the moment of the click** — a failure that
every route test in this repository would pass and that only pressing the button finds.
`prompt` comes out; `replace` (from the existing `#requirements-replace` checkbox) goes in.
This is stated here because it is exactly the class of defect decision 5 exists to catch.

**Why this matters beyond tidiness.** `0113` decision 2 makes the project's real code the
drafter's input, and `engine.py` hands `formal_property` to the translator verbatim: a
property naming a symbol the model does not declare is answered *undefined identifier* by
NuSMV. A drafter shown the wrong project therefore writes properties **nothing can check** —
the producerless shape `0109` decision 7 went out of its way to prove this release does not
have.

**Why the second option was refused.** An empty body spends the budget on whatever the
project-wide pool happens to order first. **Why the third was refused.** A third scope
control on one page, next to two that mean nearly the same thing, is how a page starts
telling small lies about what it actually sent.

**The fallback is inherited, not new.** With nothing selected, `generateBody`'s whole-project
branch already sends `node_ids: []` and the connected strategy. `P14-H` adds no fallback of
its own.

## Decision 4 — `0110`'s corpus sweep is **not** re-run here, and the obligation stays standing

**Gate question, answered by the operator 2026-08-28:** *do not re-run it; record why.* Put
as two options — decline with the reasoning recorded, or re-run the whole sweep.

`0110` standing obligation 3 says *"a block that adds a rendering rule owes the corpus
sweep"* — translate every POU in both corpora with `SPEC AG FALSE`, print the whole
valuation, and check every printed name against the map. `P14-G`'s evidence left that
obligation standing **for this row by name**.

**It is declined, and the reason is a distinction rather than a cost.** The sweep tests a
**translation** rule: whether `engine.py`'s renderer turns every SMV name the engine can
print back into an ST symbol a person recognises. `P14-H` adds no translation rule. It
receives `CounterexampleAssignment.symbol` as a string that another module already
translated, and draws it with `textContent`. There is no shape of symbol that can make a
DOM text node render wrongly, so a sweep over this block's code could not fail and could
not pass — it would be re-proving `P14-F`'s result at real time cost with nothing in this
block able to change the answer.

**The obligation is left standing, explicitly and by name**, in this record's standing
obligations and in `P14-H`'s brief. It is not discharged, and a later reader must not read
this decline as a closure.

**What the block owes instead** is the page-side analogue, and it is a real obligation:
every string this pane draws — a symbol, a value, a property, an engine banner — reached
the page from a model reply or a child process by way of the backend. The rule is `0043`'s
and it is unchanged: **`textContent` throughout, never `innerHTML`**, extended to every new
view function, pinned by the existing `test_neither_new_view_uses_inner_html`.

## Decision 5 — the drill is real and live, and `OBSERVED:` is **not** conferred

**Gate question, answered by the operator 2026-08-28:** *drive it for real, one model call.*
Put as three options — a live drill including a real drafting call, a drill that spends
nothing, or reading-only proof.

The drill is: start the backend, open `/ui`, connect, ingest the tracked corpus, select a
POU, press **Draft formal properties** against a configured model, read the drafted property
on the requirement's row, **edit it**, approve the list, generate a change, let the check
run, and read the refuting run on screen — fold closed, then open.

**The `OBSERVED:` designation is NOT conferred, and that is the stronger form.**
`run-block` §6 would let this brief mark the block UI-observed and permit hand-written
`OBSERVED:` lines. It does not, on `0074` decision 4's precedent and for that record's
reason, carried forward by `0101` decision 10 and `0102` decision 4: **the browser tooling
in this environment cannot export a screenshot**, so a designation whose central artifact
cannot be produced yields `OBSERVED:` lines with nothing behind them — precisely the
non-conforming shape §6 exists to prevent. This is the **fourth** consecutive UI drill to
take the same route, and the route is the house form rather than a concession.

The gate question decided **whether the drill runs live and whether money is spent**. It did
not turn on the label, and this record does not read an answer to one question as an answer
to another.

**Why the reading-only option was refused.** The static tests over the page's text are real
and have caught missing fields before, but they cannot see anything about what appears on a
screen. The on-screen duplication the `P13-H` drill found — a backend message repeating the
`ERROR_HELP` advice, so the reader met it twice — passed every one of them, and `0113`
decision 7 cites it as the reason its message discipline exists.

**Why the spend-nothing option was refused, having first been credited.** It is stronger
than it looks: pressing the button with no model configured still exercises the **whole
page-to-backend wiring**, because a body the request model forbids fails at `POST` time,
before the job runs. It would have caught decision 3's `prompt` field. What it cannot do is
put a property **the model actually wrote** in front of a person — and a human review step
nobody has ever seen a real drafted property in is precisely the shape this project has
been burned by twice (`P13-E`'s producerless drafter; `POST /verify` uncalled from `P13-F`
to `P13-H2`).

**Every claim about the drill is backed by an artifact that CAN be exported**, each
enumerated in `docs/plans/v2/P14-H.md` by filename and digested per `0060` — stage before
digesting, digest the **stored blob** for anything tracked, and an untracked artifact keeps
its on-disk digest and the record **says it is untracked**:

- the backend log for the session, filtered **from the launch line onward** — never a bare
  `grep -c` over the file, which counts earlier days' entries and has misled before;
- the browser's own network log, which is how a page interaction is cited — **never** the
  click itself;
- the stored `requirements.json`, read back **before and after** the formalize press and
  again after approval, so the drafted property, the human edit and the approval are three
  separate readbacks rather than one claim;
- the stored `verification/<job_id>.json`, read back off disk, which is what the rendered
  counterexample is checked against;
- the assembled prompt, captured **before** the call (`0044` decision 1).

**The live-call terms are `0044` decision 1's, re-adopted verbatim**: set no
`AUTOMATIONAI_LLM_*` variable; what leaves is captured before it leaves; what leaves is the
synthetic `testdata/project` corpus committed at `P0-F` and nothing else — no customer code,
no `eval/defects/` fixture. **Ceiling: 12 model calls**, and the evidence states the count
actually made rather than the ceiling. The floor is three — one formalization, one
generation, one verification agent call — and the engine runs cost nothing.

**The drill is against the served page on a locally-run backend, not the installed
product.** `P14-J` is the installed-product drill. **Say that plainly in the evidence**, as
`P13-H`'s and `P13-H2`'s each did: the gap between the two is what `DEF-43` through
`DEF-46` were each made of.

## Decision 6 — the formalize journey is a **fifth descriptor with its own five elements**, and the collision check forces it

**Not a gate question — a fact that determines the design**, found this session and recorded
here so the executing session does not rediscover it half-built or, worse, route around it.

`test_each_journey_names_elements_the_page_actually_serves` does two things. It pins the
descriptor set exactly — `INGEST_JOB`, `GENERATE_JOB`, `REQUIREMENTS_JOB`, `VERIFY_JOB` —
and it asserts that **no element id is claimed by two journeys**, with the failure message
*"the two journeys would overwrite each other"*.

That closes three of the four shapes a formalize journey could take:

- **Reusing `REQUIREMENTS_JOB` outright** passes the test and is wrong on the page:
  `releaseButton` re-enables `journey.buttonId`, which is `requirements-draft`. Pressing
  **Draft formal properties** would disable and re-enable the **extraction** button.
- **A fifth descriptor sharing the status, error and progress ids** fails the collision
  check by design.
- **Building a derived descriptor inside a function** — `buttonId` overridden, the rest
  shared — evades the regex that finds `var (\w+_JOB) = {` and therefore evades the test
  while doing exactly what the test forbids. It is a loophole and it is refused by name.

So: **a fifth journey with its own five elements** — its own status line, its own error box,
its own progress track and bar, and its own button — all inside `#requirements-pane` in
section 4, and the descriptor set assertion is **amended to five and the test renamed**,
never weakened. That is the same amendment `P13-H` made from two to three and `P13-H2` from
three to four, each time in the same commit as the descriptor it added.

**And it drags in a trap that is half-closed already.** A journey's error box must join
**three separate id lists** in `index.html`'s stylesheet — the `display: none` rule, the
`.shown` rule and the margin rule. Omitted from the first, `#formalize-error` renders
**permanently visible** as an empty warning box on every page load, forever. It is **boxed
by construction rather than by choice**: a descriptor's `errorId` goes to `setJobError`,
which calls `showBox`, which toggles the `.shown` class — so `#provider-error`'s plain
`textContent` idiom, which the verification-settings panel deliberately uses, is not
available to a journey.

**The locator for those lists already exists and this record does not claim otherwise.**
`P14-F2` built `_boxed_error_selector_lists` (`test_ui_generate.py:1053`), which finds them
by content rather than by line number and asserts the count is **three**. What it asserts
about ids is the **negative** direction — that the settings panel's ids are *absent*,
because that panel is deliberately plain — and it therefore passes whether or not
`#formalize-error` is present. So the hole is real and specific: **the positive direction is
unasserted**, and `P14-H` owes it, written over the **descriptor set** rather than over one
id, so that the next block adding a journey meets the same wall.

## Three findings, derived this session

### A — `counterexample.property` carries the engineer's own names, not the engine's

`0108` decision 5 describes the field as *"the formal property text **as the engine received
it**"*. Since `P14-G`, that clause is **false as written**, and the machine's behaviour is
the one this row wanted:

`routes/verify.py:786` builds `posed = {requirement.id: requirement.formal_property}` — the
**stored** text. `:823` passes `posed[req_id]` into `run_property`, which carries it to
`parse_output` as `(property_text,)` and onto `EngineOutcome.property` verbatim
(`engine.py:389`, `:401`). `_counterexample` copies it out at `verify.py:594`. Meanwhile the
**model** is built with `properties=(_resolve_property(mapped, requirement.formal_property),)`
— the SMV rewrite. So the `.smv` file the engine parsed and the `property` field the report
carries are **two different strings**, deliberately: the engine gets names it can resolve,
the report keeps names a person can read.

The live example in `P14-F`'s evidence reads
`AG (GVL_Plant_bEStopActive -> !fbVfd_bEnable)` — underscores — only because that property
was hand-written in SMV names before `P14-G`'s resolution existed. A property drafted under
`0113` decision 3 and stored as `GVL_Plant.bEStopActive` comes back on the report **with the
dot**.

`0108`'s purpose clause — *"`P14-H` mandates the human review step that may **edit** a
formal property before it runs, so a report naming only the requirement would silently
misdescribe itself"* — is untouched and is better served by the stored-text-at-run-time
reading than by the sentence that describes it. **`0108` is frozen and is not edited.** The
correction lives here and travels as a fact with a rederive command, exactly as `CLAUDE.md`
requires of a line that reads true and is not.

**The consequence for `P14-H` is direct**: the pane renders `counterexample.property`
verbatim and labels it as *the property that was checked* rather than *what the requirement
says now*, and it needs no second lookup to make it readable.

### B — the twelve-fold repetition is correct and needs a sentence, not a fix

Measured above: one symbol, twelve rows, one state. `0110` decision 5 explains it — a
variable written several times in one scan gets a name per write, and every one of those
names maps back to the ST symbol it is. `0109` decision 3 asks for the model's whole
valuation, so those rows are the answer and not noise. The `origin` column that
distinguishes them (*"after write 4 of the scan"*) is **not on the wire**: `0108`
decision 4's shape is `symbol` and `value` and nothing else, and this record does not reopen
it. The page therefore cannot label the repeats individually and must not try — it explains
them once, in prose, above the fold.

### C — `POST /requirements/formalize` has **zero** page callers today

`grep -c formalize` over `backend/app/ui/app.js` and `backend/app/ui/index.html` returns
**0 and 0**, exit 1. Case-insensitively there are exactly **four** hits, all of them
`ERR_FORMALIZE_*` keys in the `ERROR_HELP` table — `0113` decision 7's deliberate,
minimal opening of `app.js` for the error-code census and nothing more.
`renderVerificationReport` likewise reads neither `producer` nor `counterexample`; it does
read `unverifiable`, which `P14-A` re-derived and which is why the summary line survived
`P14-F` unchanged.

**Two surfaces, both live in the backend, both invisible from the page.** That is the whole
of this row.

## Decision 7 — this row is **not** at the frontier floor, and here is the examination

`run-block` §5's list is: interlock, auth/token, Job Object, path guards, the
apply/serialization gate, MCP exposure, and the untrusted-content declaration in a system
prompt. The examination is made against **`P14-H`'s own diff surface**, not inherited from
`P14-G`'s designation one row back, because an omission makes no claim and a re-derive
cannot catch one.

`P14-H` writes `backend/app/ui/index.html`, `backend/app/ui/app.js`, three test modules, its
evidence file, and `PROGRESS.md`'s tick. It **authors no prompt** — the count stays at five
and `0031` decision 5 is not reached. It **starts no process**: `create_subprocess` still
appears in exactly one file under `backend/app/`. It **opens no path** and touches no
contract. It does not read or write `backend/app/apply.py`, `auth.py`, `external_assets.py`
or anything under `backend/app/graph/**`. It calls two endpoints that already exist and are
already protected by the router they joined.

So the list is not reached, and the model is `0080` decision 5's default. `P13-H2` is the
precedent and its brief carries the same examination in the same words.

**One thing is adjacent to a safety-critical concern without being on the list**, and it is
called out rather than filed away: this pane renders **model-authored text** and **child-process
output** into the DOM. Prompt-injection hardening (`0031` decision 5) governs the
*declaration in a prompt*, which this block does not touch; the page's own defence is
`0043`'s no-`innerHTML` rule, and decision 4 above makes extending it an exit criterion.

## What this record does NOT decide

Named so that no later block reads an omission into it:

- **Anything about `P14-I`.** Feeding the counterexample to the Repair agent is that row's,
  it is still `spec:-`, and this record authors no brief for it. It inherits `0110`
  decision 5 exactly as this row does.
- **`TraceabilityMatrix.proof_results`.** Still declared and empty; `0108` decision 3's
  standing obligation is untouched and unowned.
- **`VerdictStatus`.** Still three-valued. `0109` decision 5 stands.
- **The report store's retention policy.** `0038` decision 4 / `0096` decision 5's deferral
  stands, and decision 2 above makes reports no larger than `P14-F` already made them.
- **`counterexample.origin`, or any second wire field to label the repeated rows.** `0108`
  decision 4's shape is not reopened; finding B explains the repetition in prose instead.
- **Whether the drafting button should be able to run on a requirement-by-requirement
  basis.** The endpoint drafts for the whole formalizable set (`0113` decision 4) and this
  block does not add a narrower call.
- **Anything about the installer, the `v2.0.0` tag push, or `0056`.** `0095` governs the
  first two.

## Consequences

- **`PROGRESS.md`'s `P14-H` row** gains its `spec:` pointer, the six gate answers
  transcribed as binding (`0080` decision 3 — the executing session transcribes them into
  the gate record rather than re-putting them), the live-drill terms with `OBSERVED:`
  explicitly **not** conferred, and finding A's correction. No status field moves; the row
  stays `todo` and `close-block.ps1` remains the sole writer of a tick.
- **`docs/plans/v2/P14-H.md` exists on disk**, which is `0085` decision 2's precondition for
  satisfying the one-block-one-context boundary with a context reset rather than a new
  process.
- **The journey descriptor set becomes five**, and the test that pins it is amended and
  renamed in the same commit — `P13-H`'s and `P13-H2`'s precedent, twice.
- **The error-code census does not move.** It stands at **59** and this block emits no new
  backend code; the four `ERR_FORMALIZE_*` sentences `P14-G` added already satisfy
  `test_every_backend_code_has_a_sentence`.
- **The envelope does not move.** 28 paths, 33 schemas, `API_VERSION` the string `1.0.0`.
  `contracts/**` is `forbidden` to this block and the arithmetic is re-run at `P14-K`
  against the file, never from this sentence.
- **`P14-J`'s `dep:` is one row closer.** It needs `P14-E`, `P14-F2`, `P14-H` and `P14-I`;
  after this row only `P14-I` remains, and `P14-I` is still `spec:-`.

## Standing obligations this record opens or leaves standing

1. **`0110`'s corpus-sweep obligation is left STANDING, not discharged** — decision 4. It is
   owed by the next block that adds a **translation** rule, and `P14-H` is not that block.
   This is the second consecutive row to leave it standing (`P14-G`'s evidence was the
   first), and saying so is the point.
2. **`0031` decision 5's evaluation-harness gate, over five prompts.** The `id`/`version`
   stamp exists so a harness can say which prompt it scored; nothing scores any of them.
   Unchanged and still owed. `P14-H` authors no prompt and does not touch it.
3. **`TraceabilityMatrix.proof_results` has no producer** — `0108` decision 3. Unowned.
4. **The three obligations `P13-M` opened remain untouched and still owed** — the `v2.0.0`
   tag push, the stale `dist/` tree, and the unmeasured 2.0.0 installed-file counts. `0095`
   governs the first.
5. **`DEF-60`** — the intermittent Windows engine-digest test failure — is open and unowned.
   `P14-H` does not touch `test_smv_translation.py` and may still see it in preflight;
   seeing it is not owning it.
6. **`P14-I` is still unbriefed**, by design. A durable `P14-I` fact found during `P14-H`
   **cannot be forward-appended** — `docs/plans/v2/P14-I.md` does not exist — and takes a
   new decision record, with the evidence saying so (`0085` decision 3).
7. **Pushes remain paused under `0095`.** This session commits locally and the tree ends
   clean. No ahead-count is stated in this section; re-derive it with `git status -sb`.
