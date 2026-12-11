# 0146 — `P16-I`'s gate: the page splits in three, the journey gains a sixth step, the safety list gets a confirmed editor, and the broken Cancel moves to the deploy block

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I`, lane `L2` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-I.md`, splits the `P16-I` row into three, re-points the two rows that
  waited on it, and fills the first row's `spec:` field. **It stages no product change,
  ticks nothing and closes nothing.** Execution runs in a fresh session under `0080`
  decision 3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit is exhausted, so this authoring half ran on Opus under the same
  per-row override the operator took at `P16-D`'s gate (`0136` decision 1) and again at
  `P16-E`'s fourth session and `P16-G`'s gate (`0142` and `0144` headers). **The deviation
  is named rather than absorbed**, and it was put to the operator as a question at this
  gate rather than assumed from the precedent: the answer was *"I write it on Opus,
  deviation named"*, over the two alternatives of waiting for Fable credit or scheduling a
  later Fable review of the brief.
- **Decided by:** the operator, at this gate, on 2026-09-04, in **two rounds — four
  questions, then one** — of plain-language questions with costed options and a named
  recommendation each. Four of the five came back on the recommendation; **decision 1 came
  back one step further than recommended** (a three-way split where two was recommended).
  The fifth question existed only because the split made an earlier answer ambiguous, and
  is decision 4 below. Three further process answers are recorded in the *Block* and
  *Model* lines and in decision 6 rather than as numbered decisions: the authoring model,
  the helper question, and when this session's commits reach the remote.
- **Helpers:** **none.** The question was put at the gate, as `feedback-operator-works-solo`
  and `0134` decision 5's read-only-helper clause both require, and answered *solo* — the
  **59th** consecutive solo answer. Ultracode was on for this session and does **not**
  carry that answer; the operator's standing instruction outranks it, which is why the
  question was put rather than inferred.
- **Supersedes / amends:** nothing frozen. It **reverses, on stated grounds, a claim in
  the docstring of `test_the_five_sections_are_unchanged_and_the_panes_are_inside_one`**
  (`backend/tests/test_ui_generate.py:1050`) — see decision 2. It **discharges** the page
  hand-offs standing in `0132`'s and `0133`'s *Not decided here* sections, `0136`
  decision 6, `0137`, `0139`, `0143` and `0145`, in so far as they concern the setup
  panel, and leaves the deploy, cases and results halves standing for the two rows this
  record creates. It
  **reassigns** `DEF-66` — see decision 4.

---

## Context — measured this session at `0625459`, not carried from `0128`, `0138` or `0142`

`P16-I` is the row `PROGRESS.md` describes as *"the page: the SITL Protocol Selector panel
(blueprint §5 panel 5, `[v1.0: deferred]`) and the results view"*. It was **widened twice
after it was written** — by `0138` decision 7 to add the deploy control, and by `0142`
decision 3 to add the cases pane — each widening re-pointing its `dep` in the same commit,
as `0101` decision 6's lesson requires. Its dependencies `P16-E`, `P16-F` and `P16-G` are
all `done`.

**Nothing of the SITL surface is on the page today.** `grep -c -i -e sitl
backend/app/ui/index.html` answers `0` and exits `1` — the passing form of an absence
check — while `backend/app/ui/app.js` already carries **32** `ERR_SITL_*` sentences inside
a 93-entry `ERROR_HELP` table that `backend/tests/test_ui_generate.py:344` pins exactly.
Every address the row needs is served and behind the token: `GET`/`POST /config/sitl`,
`POST /sitl/preflight`, `POST /sitl/deploy`, `GET /sitl/deploy/{job_id}/result`,
`POST /sitl/cases/generate`, `GET`/`POST /sitl/cases`, `POST /sitl/run` and
`GET /sitl/{job_id}/result`.

**So this row opens no route, coins no code and moves no schema.** That is unusual enough
to say plainly, because it changes what the risk is: every prior Phase 16 row's danger was
a contract or a controller write, and this one's danger is **a page that misreports what
the backend said**. The two are guarded differently, and the decisions below are shaped by
that difference rather than by `P16-G`'s.

**What made this a gate rather than an execution.** Four things the standing records leave
open: the row is now four screens and no page block in this project has ever been more than
one; the five numbered sections are pinned by a test whose docstring argues *against* a
sixth; the safety interlock's list would gain its first write control on the page, which
`run-block` §5 makes a halt-and-record surface however reversible it looks; and `DEF-66`
becomes user-reachable for the first time on a fifteen-minute deploy watch.

---

## Decision 1 — the row splits in three, and the two rows that waited on it are re-pointed

**Answer: "Split in three"**, one step further than the recommendation, which was two.

The row as it stood asked for four screens: the target setup form with its connection
test, the Deploy button with its record, the cases pane (draft, list, edit, approve), and
the results view. **The scale was put as a number rather than as an adjective**: the panes
already on that page run **115 to 527 lines** of `app.js` each — the formalize pane 115,
the verification settings 142, the provider panel 198, the requirements list 358, the diff
and apply views 410, the verification report 527 — so four more is on the order of
1,200–1,600 new lines before markup and tests. `app.js` stands at **4,765** lines and
`index.html` at **1,640**. Every page job in this project has been one pane per block, and
`P13-H`/`P13-H2` is the precedent for splitting one that grew.

**The three rows.**

| Row | What it draws | Why it is its own row |
|---|---|---|
| `P16-I` | The **setup panel**: the registered-target list, the editor, the connection test and its report | It is the only one of the three that touches the **interlock**, and it can be reviewed on its own as a safety surface. It creates **no job**, so it touches no polling machinery |
| `P16-I2` | The **deploy control**: Deploy, the live step text, the staging folder, the deploy record | It is the first page control that drives a **long-running job**, and it carries the `DEF-66` fix (decision 4) |
| `P16-I3` | The **cases pane and the results view**: draft, list, edit, approve; then run and read | Draft-approve-run-read is one lifecycle and splitting it would leave a set of cases nothing could execute |

**The re-point, which is the half that is easy to forget** (`0101` decision 6, and the
reason `0138` decision 7 and `0142` decision 3 each wrote it down). `P16-J`'s and `P16-M`'s
`dep` fields both name `P16-I`, and both mean *"after the page is finished"*. Both become
`P16-I3`. This is a board edit in this session's commit and an exit criterion of nothing.

**What the split costs, stated rather than softened.** Three sessions instead of one, and
the first of the three is thin — a form, a list and a button. It is taken anyway because
the alternative concentrates the project's largest page diff and its only interlock write
control in the same reviewable unit, and because a halt part-way through one large block
leaves a half-drawn page where a halt between three leaves a working smaller one.

## Decision 2 — the journey gains a sixth step, and a test's docstring is reversed on the record

**Answer: "A new step 6 (Recommended)."** `<section id="simulate">`, titled
*6 — Run it against a simulator*, after `<section id="review">`. Nothing is renumbered
because nothing moves; a step is added at the end.

**This reverses a claim that is currently written into the test suite**, and that is why it
is a numbered decision instead of an in-flight call.
`test_the_five_sections_are_unchanged_and_the_panes_are_inside_one`
(`backend/tests/test_ui_generate.py:1050`) asserts

```
re.findall(r'<section id="([a-z]+)">', served) == ["connect", "workspace", "browse", "generate", "review"]
```

and its docstring says *a sixth section would have taught the journey in the wrong order*.

**That claim was true of the panes it was written about and is false of this one.** `0101`
decision 7's reasoning was never *"never a sixth section"* — read it and the argument is
entirely about **order**: the repair loop reads the approved requirement set *before* the
Generate button is pressed, so a requirements pane placed in a new section *after* section 4
would have read as a later step while having to be acted on earlier, and *"the page would
teach the journey in the wrong order"*. `0102` and `0114` inherited the placement for panes
in the same position.

Running code against a simulator is **genuinely later** than reviewing and applying it: you
apply a change, then you deploy the applied project and exercise it. Placing it inside
section 5 would put a different job inside *"Review and apply"* — the busiest section on the
page, already holding the verification report, the repair trace, the verification settings,
the diff and the apply confirmation — and would teach the journey in the wrong order in the
*opposite* direction to the one `0101` guarded against. **The same reasoning that produced
the convention produces the exception**, and the convention is not weakened for panes that
belong to an existing step.

**Consequence, named so the executing session does not discover it.** That test's
**name** is falsified, not merely its assertion. It is **renamed** —
`test_the_six_sections_are_what_the_page_serves_and_the_panes_are_inside_theirs` or a name
of the executing session's choosing that does not encode a count it no longer holds — its
assertion extended to six, its docstring rewritten to carry this reversal and its reason,
and the pane-containment half kept intact. A renamed test is not a weakened one and this
record is what a later reader will find. `test_the_verification_settings_panel_is_where_the_check_is`
(`:1503`) cites that test by name in its own docstring at `:1512` and must be updated with it.

**The target list itself is a collapsed panel inside the new section**, matching
`#provider-panel` (a `<details>` in section 4) and `#verification-settings` (a `<details>`
in section 5), and for the same stated reason both give: it is set once and then not looked
at. The third option — a seventh numbered section for setup — was put and declined.

## Decision 3 — the safety list gets a full editor, and every save is confirmed by naming what changes

**Answer: "Full editor, every save confirmed (Recommended)."**

**This is the decision that made this a gate.** The registered-target list *is* the
Production Safety Interlock — `require_simulation_target` refuses every write route unless
the named target is on it — and `run-block` §5 names *interlock* first in the list of
surfaces that halt and take a record however reversible the change looks. A page control
that writes it is a new way to reach a safety-critical surface, so it is recorded here and
not decided in flight, on `0020` decision 6.

**What the page may do.** Add, edit and remove entries on screen; a Save that **names
exactly what is being added and what is being removed** and waits for a second, explicit
confirmation before it sends. The transport is written by the page, not typed — `AdsTarget`
declares `transport: Literal["ads"]` and one transport exists.

**Why a full editor is the safe answer here, which is not obvious.** `POST /config/sitl`
replaces the list **whole**; there is no add-one and no remove-one (`0132` decision 1), and
an empty list is a valid body meaning *deny everything*. So the failure a page bug could
cause is **emptying the list**, and emptying the list is **fail-safe**: it denies every
write. The dangerous direction — registering an address that is not a simulator — requires
an engineer to type six octets, a port and a host deliberately, and no editor shape changes
that. `0132` states the residual plainly and this record does not soften it: *an engineer
who deliberately registers a plant PLC's address and calls it a simulation target will have
it accepted.* The list trusts the human's declaration; the pre-flight is the next layer, not
this one.

**The two-step is not new machinery.** The page has confirmed a destructive action twice
already — `showConfirm`/`hideConfirm`/`applyConfirmed` before Apply overwrites files
(`app.js:4039`, `:3822`, `:4118`) and `showRequirementsConfirm`/`hideRequirementsConfirm`/
`approveConfirmed` before an approval is stored (`:2679`, `:2673`, `:2694`). The interlock
editor takes the same shape, so an engineer meets a control they have already met.

**One further property, and it is the one that matters most.** Because `POST` replaces the
list whole, the page's body is only as good as its **read**. **Save is inert until a
successful `GET /config/sitl` has populated the editor**, and a read that failed, was
refused, or never ran leaves Save disabled with a sentence saying why. Without it the
plausible page bug — render nothing because the read failed, then Save what is on screen —
posts an **empty list** and silently revokes every registered target. That direction is
fail-safe in the sense decision 3 already argues (it denies writes rather than permitting
them), but it is still an interlock change nobody asked for, and *"the page quietly
forgot your targets"* is not a failure an engineer would attribute to the right cause.
This is a **safety-critical surface**, so the property is fixed here rather than left to
the executing session's judgement (`run-block` §5, `0020` decision 6), and the brief pins
it by driving a failed read and asserting Save sends nothing.

**The alternatives were put and declined**: add-and-view-only (revoking a target — the one
thing you would want to do in a hurry — would be the one thing the page could not do) and
read-only (the product would ship a safety feature with no way to use it, and `P16-J`'s
acceptance drill would have to script the setup outside the product).

**Prefills, and what a prefill is not.** The form prefills port `851` and host `127.0.0.1`.
Both are **form prefills and never stored defaults** — `0132` and `0133` each say so, and
`0136`/`0137` added the `host` prefill beside the port one. The contract carries no number
the list fills in for you: `AdsTarget.port` is required, strict and has no default, and a
body missing it is a `422`. The distinction is load-bearing: a prefilled value the engineer
leaves alone is a value the engineer accepted, and a defaulted value is one nobody chose.

## Decision 4 — `DEF-66` moves to `P16-I2`, where the broken Cancel first becomes reachable

**Answer, in two parts.** Put first as *"Fix it in this block (Recommended)"* against the
four-screen row; then, once decision 1 split that row, **re-put** — because *"this block"*
had stopped naming one thing — and answered *"The Deploy block, where it's first needed
(Recommended)."*

`DEF-66` is `POST /jobs/{job_id}/cancel` writing `state="cancelled"` straight onto the row
and never calling `JobExecutor.request_cancel`, so `cancel_requested` is never set,
`checkpoint()` never raises, and the handler runs to its own end under a row that already
says cancelled. It has never mattered because every job the page can cancel finishes in
seconds. A `P16-F` deploy watches a target for up to **fifteen minutes**, so `P16-I2` is
where a user first meets a Cancel button that lies.

**The re-put is the point, not a formality.** A gate answer given about one row does not
automatically survive that row being split, and resolving the ambiguity silently would have
put `backend/app/routes/jobs.py` into the write set of a block whose own screen creates no
job at all — a fix with no caller in its own diff, which this repository has a memory of
going wrong in the other direction. Asking cost one question.

**Consequently `backend/app/routes/jobs.py` and `backend/tests/test_jobs.py` are
`forbidden` in `P16-I`** and belong to `P16-I2`. `MILESTONE_2_MASTER_OUTLINE.md` §1.3's
`DEF-66` entry is edited to read **owned by `P16-I2`** rather than *open, unowned* — by the
session that authors `P16-I2`'s brief, not by this one, because an owner recorded before the
brief exists is a claim with nothing behind it.

## Decision 5 — the setup panel adds no journey, and that is asserted rather than assumed

**Stated, not put.** It follows from decisions 1 and 2 and the code, and it is written down
because it is the cheapest thing for an executing session to get wrong.

`pollJob` is parameterised by a **journey descriptor**, and there are exactly five —
`INGEST_JOB`, `REQUIREMENTS_JOB`, `FORMALIZE_JOB`, `GENERATE_JOB`, `VERIFY_JOB` — pinned as
an exact set by `test_each_of_the_five_journeys_names_elements_the_page_actually_serves`
(`test_ui_generate.py:595`), which has been *amended and never weakened* three times and
whose collision check is what does the real work.

**`POST /sitl/preflight` is synchronous.** It answers `SitlPreflightReport` at `200`; it
creates no job. So `P16-I` adds **zero** descriptors and that pin is untouched — which the
block **asserts** rather than assumes, because "we did not touch it" and "it still holds"
are different claims. `P16-I2` will add one and `P16-I3` two, each amending that pin the way
the three amendments before them did.

**And the trap that goes with it.** `/sitl/preflight` answers `200` for a target that could
not be reached: *a target that could not be reached is the report's content, not a refusal of
the request* (`routes/sitl.py:717`). `reachable` and `ok` are fields, and `guidance` is a
sentence about the failure. Its only `400`s are the guard's two —
`ERR_SITL_NO_TARGET_REGISTERED` and `ERR_SITL_TARGET_NOT_REGISTERED`. **A panel that routes
an unreachable target into an error box is wrong**, and would hide the report that says
which of the four steps failed and what static route to add. The brief pins this directly.

## Decision 6 — this session's commits reach the remote, and the RC-4 verdict rides out with them

**Stated in the gate message rather than put as a design question**, and answered: *"Push
all three together when the brief is done."*

Two commits were already local and unpushed at session start — `a9fccf3`, `P16-G`'s CI
verdict held back by RC-4, and `0625459`, yesterday's `P16-M` board row. This session's
commit joins them and all three go up in **one** push, under **one** ledger entry opened
before it (RC-3) and **one** blocking `gh run watch --exit-status` (RC-2). The verdict that
push produces is committed **locally and unpushed** (RC-4), so this session ends `ahead 1`
with a clean tree — the designed terminal state, not a loose end.

---

## What this record hands the rows that follow, as facts

No `P16-I2`, `P16-I3`, `P16-J`, `P16-K` or `P16-L` brief exists, so these live here until
each is authored (`0085` decision 3).

- **To `P16-I2`** (the deploy control): `<section id="simulate">` exists and the deploy
  control goes **inside it**, below the setup panel — the sixth section is decided here and
  is not re-decided. `DEF-66` is this row's (decision 4), and `MILESTONE_2_MASTER_OUTLINE.md`
  §1.3's entry is re-owned by the session that authors its brief. It adds the **sixth**
  journey descriptor and amends `test_ui_generate.py:595`'s exact-set pin as the three
  amendments before it did. `0139`'s hand-off stands unchanged: `phase_text` is the live step
  text across `router`/`loading`/`stopped`/`running` at progress 0.3/0.5/0.7/0.9 then 1.0;
  `GET /sitl/deploy/{job_id}/result` answers from the **end of staging onward**, so a page
  polling during the watch gets `status: "staged"` with checklist and inventory already
  populated; the six checklist sentences arrive **already substituted** and the page renders
  data rather than re-formatting a template; all six codes have sentences.
- **To `P16-I3`** (the cases pane and the results view): it adds the **seventh and eighth**
  journey descriptors. `GET /sitl/cases` answering `404` with `ERR_SITL_CASES_NOT_FOUND` is
  **the ordinary opening state** and must render as *nothing drafted yet*, never as an error
  (`0143`). There is **no approve route and none is owed** — approval is a `POST` of the
  reviewed document with `approval: approved` (`0101` decision 3, `0143` standing obligation
  2). The run control sends the **approved** cases and `deploy_job_id` is optional and
  ordinarily omitted (`0144` decision 10). `SitlObservation.value` may be the **string**
  `"NaN"`, `"Infinity"` or `"-Infinity"` and is rendered as text, never as a number; a case
  whose status is `error` may mean *the tool gave up on a timing deadline* rather than *the
  expectation failed*, and the distinction lives in a timeline that has **no read address**,
  so the panel shows the message and not only the status (`0145`). `timeline_ref` is **a path
  to show, never a URL to fetch**.
- **To `P16-J`** (the acceptance drill): `0145`'s hand-off stands unchanged. Add that the
  drill's setup step is now **inside the product** — decision 3 gives the page a registration
  editor, so a full pass no longer needs the allowlist written by hand or by API.
- **To `P16-M`** (the 4.0.0 full-era review) and **`P16-L`** (the cut): both now wait on
  `P16-I3`, not `P16-I` (decision 1). `P16-M`'s named input — the nineteen confirmed defects
  from `P16-G`'s read-only review — is unchanged by this record.

## What this record does NOT decide

- **The deploy control, the cases pane and the results view.** `P16-I2` and `P16-I3`, each
  under its own gate record. This record fixes only that the sixth section exists and that
  they live inside it.
- **How the editor renders a row.** Table, list or fieldset; the brief names the fields and
  the confirm behaviour, and the shape is the executing session's under §6.4 provided the
  named pins hold.
- **A size bound on the allowlist, an `enabled` flag per entry, or an audit line for
  interlock changes.** `0132`'s *Not decided here* leaves all three standing and this record
  adds no page reason to move them. Named so their absence is not read as an oversight.
- **Any retention rule** for `sitl-staging/` or `sitl-runs/`. `0038` decision 4's deferral is
  extended again, not resolved.
- **Whether `DEF-66`'s fix should also take `P15B-08`'s check-then-act finding on the same
  function.** `P16-I2`'s record, where the fix lands.

## Standing obligations this record opens or leaves standing

1. **`P16-I2`'s brief re-owns `DEF-66` in `MILESTONE_2_MASTER_OUTLINE.md` §1.3**, from *open,
   unowned* to that block. Not done here: an owner recorded before the brief exists is a claim
   with nothing behind it.
2. **`P16-I3` closes the page half of `0143` standing obligation 2** — the cases pane must not
   introduce an approve route while drawing itself. Standing, and it is not `P16-I`'s.
3. **The renamed five-sections test must not be renamed back.** Decision 2 reverses a claim a
   docstring makes; if a later block returns the page to five sections, that reversal is what
   it has to argue against, and this record is the thing to cite.
