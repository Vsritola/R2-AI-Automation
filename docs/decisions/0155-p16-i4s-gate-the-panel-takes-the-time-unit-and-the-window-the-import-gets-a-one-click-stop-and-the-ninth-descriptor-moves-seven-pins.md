# 0155 — `P16-I4`'s gate: the panel takes the time unit and the window, the import gets a one-click Stop, and the ninth descriptor moves seven pins of which four carry no number

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I4`, lane `L2` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-I4.md` and fills the `P16-I4` row's `spec:` field. **It stages no
  product change, ticks nothing and closes nothing.** Execution runs in a fresh session
  under `0080` decision 3 and `run-block` §1.3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit has been exhausted since `P16-D`, so this authoring half ran on
  Opus under the same per-row override taken at `P16-D` (`0136` decision 1) and again at
  `P16-E`, `P16-G`, `P16-I`, `P16-H`, `P16-I2` and `P16-I3`. **The deviation is named
  rather than absorbed**, and it was put as a question at this gate rather than inferred
  from the seven precedents, because this session cannot measure whether that credit has
  returned. The answer was *"author on Opus 5 now, deviation named"*, over halting to wait
  for Fable.
- **Decided by:** the operator, at this gate, on 2026-09-04, in **one round of four**
  plain-language questions with costed options and a named recommendation each. **All four
  came back on the recommendation**, as at `0150` (three), `0151` (seven) and `0152`
  (nine). **No count of consecutive such gates is asserted here**: `0146` and `0149` each
  had answers that went past the recommendation, and any run through them would have to
  decide whether `0153` and `0154` are one gate or two — the same session-versus-record
  ambiguity decision 5 corrects below, and not one to reproduce in the record that
  corrects it. Two of the four are recorded in the *Model* and *Helpers* lines rather
  than as numbered decisions.
- **Helpers:** **none.** The question was put at the gate, as `feedback-operator-works-solo`
  and `0134` decision 5's read-only-helper clause both require, and answered *solo* — the
  **67th** consecutive put-and-declined answer. Ultracode was on for this session and
  instructs orchestration through parallel agents; it does **not** carry that answer, the
  operator's standing instruction outranks it, and that conflict was surfaced inside the
  question rather than resolved by the session. The alternatives offered were one read-only
  helper to re-sweep the page tests for further no-integer pins, and a full workflow
  fan-out; both were declined. **The honest ground offered for recommending solo was the
  work itself, not the run of declines**: `0153` standing obligation 2's sweep had already
  been run in this session's *Context* below and had already found what it was asked to
  look for, so a helper would have re-read the same four modules to reach the same list.
  **The ordinal is derived, and `0154` overstated it by one** — see decision 5.
- **Supersedes / amends:** nothing frozen. It **answers the one question `0152` standing
  obligation 1 left to this gate** — how much of `SitlReplayRequest` the panel exposes —
  at decision 1. It **answers `0153` standing obligation 1** — whether the ninth journey
  adds a Cancel — at decision 2. It **corrects `0154`'s helper-streak ordinal** at
  decision 5. `0152` decisions 3, 5 and 6 are carried into the brief **as given and are not
  re-decided here**, exactly as `0152` standing obligation 1 requires. It leaves standing
  every obligation `0145`, `0146`, `0149`, `0150`, `0151`, `0152` and `0153` opened.

---

## Context — measured this session at `646d6fd`, not carried from `0149`, `0152` or `0153`

Every number below was derived in this session. Nothing here is recalled from a handoff.

1. **The page as `P16-I3` left it.** `app.js` is 7,307 lines and `index.html` 2,380. There
   are **eight** journey descriptors, **four** `automationai.*` browser-storage keys and
   **six** `<section id=...>` elements. The `ERROR_HELP` census reads **113** and matches
   the backend's distinct `ERR_` code count exactly; all **twenty** `ERR_REPLAY_*` sentences
   are already present, because `P16-H` coined them itself. So this row **coins no code and
   the census does not move** — it is asserted rather than left implied.

2. **`/config/replay` is real and the page cannot reach it.** `routes/config.py:446` and
   `:458` serve `GET` and `POST`; `app.js` declares exactly three config addresses —
   `/config/llm`, `/config/sitl`, `/config/verification` — and `/config/replay` is not among
   them. `0152` decision 5's premise, re-measured and standing: registering a telemetry
   folder today means an API call or editing a file on disk.

3. **`0153` standing obligation 2's sweep was run, and it found what that obligation
   predicted.** Searching the four page-test modules for `== {` and for `re.findall` over
   served markup — rather than for `len(...) ==` and bare integers — turned up **seven**
   pins the ninth journey descriptor moves, of which **four carry no number at all**. They
   are enumerated at decision 4. Two of the four move **only because of decision 2**, which
   is why the sweep had to be read against the gate's answers rather than before them.

4. **`0153` standing obligation 3 holds again, and this is the fourth instance.** Three
   page-wide facts — the authorised-cancel set, the descriptor count, and the set of
   descriptors declaring an `onProgress` hook — are asserted inside `test_ui_sitl_cases.py`,
   a module named for one panel. Found **before** writing, which is what that obligation
   asked for.

5. **The backend's own refusal text tells the engineer to type a window.**
   `ERR_REPLAY_GAP_TOO_LONG` reads *"Import a window that does not span the gap"* and
   `ERR_REPLAY_TOO_MANY_STEPS` reads *"import a window ending at or before {N} ms"*, naming
   the millisecond figure. Both are raised by `build_replay_case` in `replay.py`. This is
   the measured fact decision 1 turns on: without a window control those two messages
   instruct a person to do something the page gives them no way to do.

6. **The time unit is a silent factor-of-1000 when the header does not name one.**
   `_resolve_time_axis` (`replay.py:559`) lets the file's own header win when it names a
   unit; when the header names a time column but no unit, and when it names no time column
   at all, **the request's `time_unit` decides** and the result carries a warning saying so
   in as many words — *"its numbers were read as ms"*. With no control on the page that
   sentence is unanswerable: the page could only ever say `ms`.

7. **The import is cancellable at five points and writes nothing until the last one.**
   `sitl_replay_task` calls `ctx.checkpoint()` five times, and one sits immediately before
   the provider is resolved and the model is called. Its only durable output is its own
   result file, written by `write_replay` at the final step (`0150` decision 1's eighth
   accumulating producer). It writes nothing to a controller and nothing to the approved
   case store. **So cancelling destroys nothing**, which is `0151` decision 1's own stated
   test for a one-click Stop rather than a confirmed one.

8. **Both journeys that carry a Cancel drive its visibility through `onProgress`.**
   `DEPLOY_JOB` calls `sitlDeployTick(job)` and `RUN_JOB` calls `sitlRunTick(job)`; a
   descriptor with a plain progress bar and no Stop — `CASES_JOB` — declares no hook at all.
   This is why decision 2 moves a pin that decision 1 does not.

9. **`innerHTML` does not appear in `app.js` outside comments.** All nine occurrences are
   in comment lines asserting the rule. The hand-written renderer tuple at
   `test_ui_generate.py:1451` names **22** functions; `appendSitlChanges` writes DOM and is
   **not** among them. It is safe — it builds text nodes — so this is a coverage gap in a
   tuple that is a list rather than a glob, not a live defect. Named so it is not
   rediscovered as one, and offered to `P16-M`.

10. **The composition machinery `P16-I3` shipped, which this row drives.**
    `saveSitlCases` reads the editor with `readEditedSitlCases`, refuses through
    `repeatedCaseId`/`sitlCasesDuplicateRefusal` (`0152` decision 2 rule 3), forces
    `approval` to `draft`, and sends through `postSitlCases` — the one sender.
    `CASE_ID_FORMAT` is `"CASE-{index:03d}"` and `case_id` counts from 1. The source
    prefixes are `SITL_CASES_SOURCE_PREFIX = "sitl-cases-generate:"` and
    `REPLAY_SOURCE_PREFIX = "sitl-replay:"`.

---

## Decision 1 — the panel exposes the time unit and the window; `deadband` stays at its default

Q2, answered on the recommendation: **"Time unit and the window pair."**

This is the one question `0152` standing obligation 1 reserved for this gate.
`SitlReplayRequest` carries four optional knobs beyond the log path and the four selection
fields — `time_unit`, `window_start_ms`, `window_end_ms` and `deadband`. **Three go on the
page and one does not.**

**Why these three.** They are the smallest set that makes every refusal the backend can
produce recoverable inside the product, and *Context* items 5 and 6 are the measurement
rather than the argument. Two refusal messages name a window and give the millisecond
figure to type; without the two window boxes those messages instruct a person to do
something the page cannot do, and the only remaining cure is editing the CSV by hand —
which is precisely the out-of-product step `0146` removed for the interlock target list and
`0152` decision 5 removes for the folder list. And the time unit is the one axis this
feature exists to get right: when the header does not name a unit the result *tells* the
engineer their numbers were read as milliseconds, and with no control that warning has no
answer.

**Why `deadband` stays off, stated as a cost rather than a dismissal.** It is the only
non-lossy cure for `ERR_REPLAY_TOO_MANY_STEPS` — narrowing the window drops coverage, a
deadband drops noise — and leaving it off means a noisy analog column can only be imported
by importing less of it. That cost is accepted for two measured reasons. First, **the
product's own error text never prescribes a deadband**: `ERR_REPLAY_TOO_MANY_STEPS` says
*"import a window ending at or before {N} ms"*, so the page will always offer the cure the
message names. Second, `deadband` is a `dict[str, float]` **keyed by CSV column header**,
and the engineer does not learn a single column header until an import has already
succeeded and returned `mapping` and `unmapped` — so there is no honest place to put it.

**Both fuller shapes were costed and declined by name, and each has a real hole.**

- **Deadband typed as a JSON object on the first submit** is the only shape in which it is
  reachable in the case that needs it, because a step-count refusal produces no result to
  render a table from. Declined: it asks the engineer to spell column headers the page has
  never shown them, and it puts a raw JSON box on the panel that feeds a controller-write
  path.
- **Deadband as a numeric box per column in the mapping table** is much the nicer to use and
  the table is already drawn by `0152` decision 3. Declined for the hole that shape has:
  **a first import that failed with a step-count refusal renders no mapping table**, so the
  control would be unreachable in exactly the case that produces the refusal it cures.

**Exposing none of the four** was also offered and declined; it is the smallest panel and it
makes the two window refusals dead ends.

**What this obliges the confirm pass.** `0152` decision 3 requires the confirmation to
re-submit *"the same `log_path` and window"*. With the window now on the page, **the second
submission must carry the three exposed values unchanged from the first**, and that is a
property the brief pins rather than a convention it hopes for — a confirm pass that
re-imported a different window would confirm mappings against columns from one window and
build cases from another.

---

## Decision 2 — the import journey gets a one-click Stop, and the authorised-cancel set goes to four

Q3, answered on the recommendation: **"Yes, one click."** This answers `0153` standing
obligation 1, which handed exactly this question to this gate.

**One click rather than confirmed, and the ground is `0151` decision 1's own test.** That
record made the deploy's Stop one-click because cancelling a deploy destroys nothing, and
`0152` decision 4 made the run's Stop *confirmed* because a stopped run leaves a controller
holding whatever the last completed case wrote. *Context* item 7 measures which of the two
an import is: five checkpoints, nothing written to a controller, nothing written to the
approved case store, and its own result file written only at the final step — so a cancel
before then leaves no file at all. **Nothing is left behind, so there is nothing for a
confirmation to say.** Adding one anyway was offered and declined: it would be friction
guarding nothing, and it would blur what the run's confirmation means by making a
confirmation the page's habit rather than its warning.

**The cancel saves a real model call.** One of the five checkpoints sits immediately before
`resolve_provider()` and the model half. A person who spots a wrong log path or a wrong
window after pressing Import can stop it before a byte is sent to a provider.

**What this costs, printed rather than discovered later.** `AUTHORISED_CANCEL_CONTROLS` in
`test_ui_sitl_cases.py` is an exact set of **three** — `apply-cancel`, `sitl-deploy-cancel`,
`sitl-run-cancel` — each carrying the record that authorised it, and the pin reads the
served page for `<button id="...cancel...">`. It goes to **four**, and **the fourth entry
names this record by number**, which is the property `0153` decision 2 built the set to
have. And because a Stop's visibility is driven through `onProgress` in both existing cases
(*Context* item 8), the ninth descriptor declares that hook, which moves a second no-integer
pin — `sorted(with_hook) == ["DEPLOY_JOB", "RUN_JOB"]` becomes
`["DEPLOY_JOB", "REPLAY_JOB", "RUN_JOB"]`.

**Declining the Stop was a real option and is recorded as such.** It is the cheapest outcome
for this row: the set stays at three and that assertion runs unchanged. It was declined
because an import that hangs on a slow or unresponsive provider would leave the engineer with
no way out of the page, and the checkpoint before the model call would go unused.

**Not decided here:** a Cancel for the four remaining journeys. `0151` standing obligation 3's
candidate row stands, minus the run and now minus the import. Four is the number this record
authorises, not a direction of travel.

---

## Decision 3 — the folder editor is served in the collapsed setup panel and is named apart from the import journey (SAFETY-CRITICAL)

`0152` decision 5 specified the registered-folder editor and declared it safety-critical
because the registered list is a **path guard** (`run-block` §5). That specification is
carried into the brief **as given**. What that record did not settle is *where the control is
served and what its elements are called*, and this record settles both here rather than
leaving them to §6.4 — because the surface is safety-critical, and because the naming choice
turns out to decide whether an existing pin keeps its teeth.

**Where.** The editor goes **inside the collapsed `<details>` setup panel in section 6,
beside the interlock target editor**. `0152` decision 5's own words are that the panel is
*"`P16-I`'s, one allowlist over"*, and the two allowlists are the same kind of thing —
configuration set once, not part of an import. The **read-only list of registered roots
still renders beside the typed path box** in the import panel, as `0152` decision 6 requires,
from the same `GET /config/replay` read; the page shows there and edits here.

**What the elements are called, and why this is not cosmetic.**
`test_ui_sitl.py:510` derives the setup panel's element set as *every* `el("sitl-...")`
literal that does not begin with `sitl-deploy`, `sitl-cases` or `sitl-run`, and asserts that
**not one** of them is claimed by a journey descriptor, behind a `>= 12` floor that keeps the
pin from going vacuous. Measured this session: **45** distinct `sitl-` `el()` ids, of which
**22** are in the derived panel set, and the overlap with journey-claimed ids is **empty**,
as the pin asserts.

The ninth journey's own elements *are* journey-claimed, so a prefix for them must join that
exclusion list. **If the folder editor shared that prefix it would be excluded too** — and it
would leave the pin passing while quietly covering less than it did before, which is the
weakening this repository refuses. So:

- the **import journey's** elements take `sitl-replay-*`, and `sitl-replay` joins the
  exclusion list;
- the **folder editor's** elements take `sitl-roots-*`, which is outside every excluded
  prefix, so they **join** the derived panel set and are covered by the same assertion that
  covers the interlock editor today.

The floor rises rather than falls, and the brief pins the direction rather than the number.

**The two safety properties `0152` decision 5 named are unchanged and are the brief's exit
criteria**: the list is edited **whole** — there is no add-one and no remove-one, because
`POST /config/replay` replaces it whole — and **Save is inert until a successful read has
populated the editor**, guarded inside the sender rather than only on the button's `disabled`
attribute, exactly as `postSitlTargets` guards on `sitlRegistered === null` and says why in
its own comment. Every save is confirmed by naming each folder added and removed, on
`showSitlConfirm`'s shape minus its `changed` list — a root is a bare string, so a root
cannot be *changed*, only added or removed.

---

## Decision 4 — the seven pins the ninth descriptor moves, with both sides printed

`0152` decision 8 printed this arithmetic for the seventh and eighth descriptors and the
practice is kept, for the reason `0153` standing obligation 2 gives: a sweep for `len(...) ==`
and bare integers walks past pins that hold an exact set. **Seven pins move. Four of them
carry no number at all.** Two of the four move only because of decision 2.

| # | Where | Today | After | Number in it? |
|---|---|---|---|---|
| 1 | `test_ui_generate.py:628` — the test's **name** | `..._eight_journeys_...` | `..._nine_journeys_...` | in the name; **renamed, not patched** |
| 2 | `test_ui_generate.py:729` — exact set of descriptor names | eight names | plus `REPLAY_JOB` | **none** |
| 3 | `test_ui_generate.py:2006` — `len(error_ids)` | `== 8` | `== 9` | yes |
| 4 | `test_ui_sitl_cases.py:847` — `len(descriptors)` | `== 8` | `== 9` | yes |
| 5 | `test_ui_sitl_cases.py:843` — descriptors declaring `onProgress` | `["DEPLOY_JOB", "RUN_JOB"]` | plus `"REPLAY_JOB"` | **none**; moves only under decision 2 |
| 6 | `test_ui_sitl_cases.py:873` + `AUTHORISED_CANCEL_CONTROLS` | three controls | four, the new one naming `0155` | **none**; moves only under decision 2 |
| 7 | `test_ui_sitl.py:589` — the setup panel's prefix exclusion | three prefixes | plus `sitl-replay` | **none** |

**Four counts do NOT move, and saying so is half the point of printing this.** The
`ERROR_HELP` census stays at **113** because this row coins no code (*Context* item 1); the
four `automationai.*` storage keys stay at four, because `0042` decision 6 requires a key to
be a standing preference the operator was asked about and nothing at this gate was asked; the
six sections stay at six, because `0146` decision 2 decided the sixth and it is not re-decided;
and `test_ui_sitl_deploy.py:393`'s five-descriptor no-hook list is unaffected, because
`REPLAY_JOB` is not in it.

**`P16-I4` therefore needs write access to `test_ui_sitl_cases.py` and `test_ui_sitl.py`**,
both of which `P16-I3` treated as its own or as forbidden. This follows `0153` decision 2's
finding exactly — *a page row which changes a page-wide fact needs write access to wherever
that fact is asserted* — and the brief scopes it to **named tests only**, not to the modules.
`test_ui_sitl_deploy.py` stays **forbidden**, as `0153` returned it.

---

## Decision 5 — the helper-streak ordinal: the run stood at 66 before this gate, not 67

`0154`'s *Helpers* line reads *"The **67th** consecutive solo answer, following `0153` (66th)
in this same session."* **That is one too many, and this record corrects it in place rather
than inheriting it.**

`feedback-operator-works-solo`'s rule is *count only put-and-declined*, and the question is
put once per session at its gate. `0153` and `0154` are **both** from the `P16-I3` execution
session — two halts, one session, one put. `0153` says the question *"was put at this gate"*;
`0154` says only *"none"* and names no second put, and that session's evidence file header —
written at the same close — reads **66th**. So the session earned one, not two.

**The derived chain, from the records and the evidence files together:** `0146` 59, the
`P16-I` execution halt 60, `0148` 61, `0150` 62, `0151` 63, `P16-I2`'s execution 64 (recorded
in `docs/verification/evidence/v2-p16i2-deploy-control.txt`, not in a record, which is why a
records-only sweep undercounts), `0152` 65, `P16-I3`'s execution 66. **This gate is the
67th.**

This is the **fourth** consecutive time this ordinal has been got wrong — `0149`, `0151`,
`0151`'s own first draft, and now `0154` — and the first three all erred the same way. The
shape of the error has changed, though, and that is worth recording: the first three
**undercounted** by sweeping records alone; `0154` **overcounted** by giving one session two
numbers. So the derivation needs both halves stated: sweep `docs/decisions/` *and*
`docs/verification/evidence/*.txt` for `Helpers:`, **and count sessions, not records.**

---

## What this record hands the rows that follow, as facts

No `P16-J`, `P16-K`, `P16-L` or `P16-M` brief exists, so these live here until each is
authored (`0085` decision 3).

- **To `P16-J`** (the acceptance drill): the replay clause can now be run entirely inside the
  product. Decision 1 gives it the window and the time unit, so a log that trips
  `ERR_REPLAY_GAP_TOO_LONG` or `ERR_REPLAY_TOO_MANY_STEPS` can be recovered from on the page
  instead of by trimming a CSV; `0152` decision 5 gives it the folder registration. An import
  can be stopped from the page (decision 2). **A `deadband` cannot be set from the page**, so
  a drill case that needs one needs an API call, and that limitation is named here rather
  than discovered during the drill.
- **To `P16-M`** (the 4.0.0 full-era review): three named inputs are added to the nineteen
  confirmed defects and `DEF-67`. **(a)** `appendSitlChanges` writes DOM and is not in
  `test_no_new_view_uses_inner_html`'s 22-name tuple — safe today, unpinned (*Context* 9), and
  the general question is whether that tuple should be derived rather than hand-written.
  **(b)** `0153` standing obligation 3 has now produced a **fourth** instance, so the pattern
  is confirmed rather than suspected. **(c)** Decision 1's `deadband` gap is a deliberate
  product limitation, offered as evidence and not as a finding.
- **To `P16-L`** (the cut): `BLUEPRINT_V2_5.md` §5 panel 5's `[v1.0: deferred]` marker is
  **still not trued**, and the panel is finished when `P16-I4` lands. `0149`'s §9.3 correction
  candidate stands.

## What this record does NOT decide

- **The mapping table's rendering, the review of the built cases, or the panel's internal
  layout.** The brief names the fields that must reach the page; the shape is the executing
  session's under §6.4, provided every pin holds.
- **Anything `0152` decisions 3, 5 or 6 already settled.** They are carried into the brief as
  given. This record adds only *where* the folder editor is served and *what its elements are
  called* (decision 3), which those records left open.
- **Any change to `replay.py`, `cases.py`, `case_store.py`, `run.py`, `routes/config.py`,
  `routes/sitl.py`, the interlock, or any schema.** All forbidden to this row. The panel drives
  addresses that already exist and opens none.
- **A retention or cleanup rule for `sitl-staging/`, `sitl-runs/` or `sitl-replay/`.**
  `0038` decision 4's deferral is extended again, as it was at `0146`, `0150`, `0151` and
  `0152`. Decision 2 makes a cancelled import write no file at all, which reduces the pressure
  on that deferral without answering it.
- **A size bound on either allowlist, an `enabled` flag per entry, or an audit line for a
  change to one.** `0132`'s *Not decided here* leaves all three standing, and `0152` decision 5
  added no reason to move them. Named so their absence is not read as an oversight.
- **`DEF-67`.** Untouched, still `P16-M`'s, still opened by `0152` decision 7.

## Standing obligations

1. **The confirm pass must re-submit the exposed values unchanged.** Decision 1 puts three
   knobs on the page and `0152` decision 3 requires the confirmation to re-submit the same
   log path and window; the brief pins this rather than trusting it. Handed to the executing
   session as an exit criterion, not to a later row.
2. **`sitl-roots-*` and `sitl-replay-*` must stay distinct.** Decision 3's naming is what keeps
   `test_ui_sitl.py:510` covering the folder editor rather than excluding it. A later row that
   renames either prefix, or that adds a `sitl-replay-*` element to the setup panel, has to
   argue against this paragraph. Handed to `P16-M` as well, because the pin passes either way.
3. **The renamed journeys test must not be renamed back to a count it does not hold.**
   `0152` standing obligation 4, restated because this record renames it a third time.
4. **Count sessions, not records, and sweep the evidence files too.** Decision 5's correction,
   handed forward so a fifth session does not make a fifth version of the same error.
5. **Left standing, untouched:** every obligation `0145`, `0146`, `0149`, `0150`, `0151`,
   `0152` and `0153` opened — in particular `0149` SO-1 and SO-2, `0150` SO-3 and SO-4,
   `0152` SO-3, `0153` SO-2 and SO-3, and the **nineteen confirmed defects** from `P16-G`'s
   read-only review, which remain `P16-M`'s named input and are not this row's work.
