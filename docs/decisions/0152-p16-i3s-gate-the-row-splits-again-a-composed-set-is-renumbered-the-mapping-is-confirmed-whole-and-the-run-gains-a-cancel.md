# 0152 — `P16-I3`'s gate: the row splits again, a composed set is renumbered and refused if it is not unique, the mapping is confirmed whole, and the run gains a Cancel

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I3`, lane `L2` — **authoring only.** This session authors this record and
  `docs/plans/v2/P16-I3.md`, splits the `P16-I3` row in two, creates `P16-I4`, re-points the
  two rows that waited on `P16-I3`, fills `P16-I3`'s `spec:` field, and registers `DEF-67` in
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3. **It stages no product change, ticks nothing and
  closes nothing.** Execution runs in a fresh session under `0080` decision 3.
- **Model:** Opus 5 (`claude-opus-5`) — checked **first** on entry and recorded here.
  `0134` decision 5 puts brief *authoring* on Fable 5 and *execution* on Opus 5; the
  account's Fable credit is exhausted, so this authoring half ran on Opus under the same
  per-row override taken at `P16-D` (`0136` decision 1) and again at `P16-E`, `P16-G`,
  `P16-I`, `P16-H` and `P16-I2`. **The deviation is named rather than absorbed**, and it was
  put as a question at this gate rather than inferred from the six precedents; the answer was
  *"author on Opus, deviation named"*, over waiting for Fable credit and over scheduling a
  later Fable review of the brief.
- **Decided by:** the operator, at this gate, on 2026-09-04, in **three rounds — four
  questions, then four, then one** — of plain-language questions with costed options and a
  named recommendation each. **All nine came back on the recommendation.** Two of the nine are
  recorded in the *Model* and *Helpers* lines rather than as numbered decisions.
- **Helpers:** **none.** The question was put at the gate, as `feedback-operator-works-solo`
  and `0134` decision 5's read-only-helper clause both require, and answered *solo* — the
  **65th** consecutive put-and-declined answer. Ultracode was on for this session and
  instructs orchestration through parallel agents; it does **not** carry that answer, the
  operator's standing instruction outranks it, and that conflict was surfaced inside the
  question rather than resolved by the session. **The ordinal is derived from the records
  rather than recalled**, because the last two gates each got it wrong by one: `0146` is the
  59th, the `P16-I` execution halt the 60th, `0148` the 61st, `0150` the 62nd, `0151` the
  63rd, and `P16-I2`'s execution the 64th — recorded in that block's evidence file, not in a
  record, which is why a records-only sweep undercounts. `0149` is **not** a put and does not
  advance the run: that session's prompt opened with *"no helpers"* and the
  prompt-settles-it form applies. The alternatives offered were a read-only re-sweep of the
  page tests for further count pins, declined because the sweep in *Context* below had
  already been run, and a full workflow fan-out, declined.
- **Supersedes / amends:** nothing frozen. It **narrows `0149` decision 6** — that record
  widened the `P16-I3` row to carry the telemetry-replay import panel, and decision 1 below
  moves the panel to a new row rather than dropping it; the substance of `0149` decision 6 is
  untouched and its *address* moves. It **reports that NEITHER of `0149`
  decision 6's two wordings for this control -- a "drag-and-drop" panel and a "file picker" --
  is buildable in a browser** and replaces both — decision 6. It **records that `0149`
  decision 2's central safety promise is enforced by nothing in the product today** and
  assigns it to the page — decision 3. It **answers the composition question `0149`
  decision 3 and `0150` explicitly left to this row** — decision 2. It leaves standing every
  obligation `0145`, `0146`, `0149`, `0150` and `0151` opened.

---

## Context — measured this session at `80cb247`, not carried from `0146`, `0149` or `0151`

`P16-I3` is the third of the three rows `0146` decision 1 split the old four-screen page row
into. `P16-I` and `P16-I2` are both `done`: the sixth section `<section id="simulate">` is
served, it holds the registered-target panel, the connection test, the deploy control and the
page's first Cancel button. What is left of the original row is the cases pane, the run
control and the results view — and, since `0149` decision 6, the telemetry-replay import
panel as well.

**Every address this row needs is served and behind the token.** `POST /sitl/cases/generate`
answers a `JobModel` at `202` (`routes/sitl.py:962`); `GET /sitl/cases` answers a
`SitlCaseSet` (`:1001`); `POST /sitl/cases` replaces it whole and echoes it back (`:1027`);
`POST /sitl/run` answers a `JobModel` at `202` (`:861`); `GET /sitl/{job_id}/result` answers a
`SitlRunResult` (`:914`); `POST /sitl/replay` answers a `JobModel` at `202` (`:1357`);
`GET /sitl/replay/{job_id}/result` answers a `SitlReplayResult` (`:1398`); and `GET`/`POST
/config/replay` serve the registered telemetry-log folders (`routes/config.py:446`, `:458`).

**So this row opens no route, coins no code and moves no schema** — the same unusual shape
`0146` named for `P16-I`, and it changes what the risk is in the same way. The `ERROR_HELP`
census stands at **113** and `backend/tests/test_ui_generate.py:377` pins it exactly; every
code the routes above can raise already carries a sentence, the twenty `P16-H` coined
included. Nothing here is owed one.

**The page today.** `backend/app/ui/app.js` is **6,267** lines and `index.html` **2,080**.
The two finished page rows are measurable rather than estimated, because each closed at a
known commit: `P16-I` took `app.js` 4,765 → 5,575 and `index.html` 1,640 → 1,974, so
**1,144** lines for one panel; `P16-I2` took them to 6,267 and 2,080, so **798** more. The
three panels still owed — the cases pane with its editor and its confirmed approval, the run
control with the results view, and the replay import panel with its own folder allowlist
editor — are each of that size class, and the third is of `P16-I`'s size class rather than
`P16-I2`'s because it carries a whole-list editor of its own. **About 2,700 lines, against
1,942 for the two rows already shipped put together.** That measurement is what made this a
gate rather than an execution, and it is decision 1.

**Three things the standing records leave open, and each was measured rather than reasoned
about.**

1. **A replay case is always numbered `CASE-001`.** `replay.py:1067` builds it with
   `id=case_id(1)`, and one import produces one case by design. A drafted set's first case is
   also `CASE-001`. **Nothing in the product refuses two cases with the same id**: a token
   search for `unique` or `duplicate` across `cases.py`, `case_store.py` and `run.py` returns
   only prose about a *requirement* id appearing twice inside one case, and
   `case_store.write_reviewed` (`:152`) says in its own docstring that it *"makes no refusal
   of its own, and that is the point rather than an omission."* The approval gate does not
   catch it either — `approved_or_refuse` (`run.py:314`) compares `==` down the whole tree
   and never by id, deliberately, so two different cases that happen to share an id are both
   approved. And the run **loses data over it**: `run.py:1084` does
   `timelines[case.id] = timeline`, so the second case's timeline overwrites the first's,
   while `:1012` gives both results the same `timeline_ref`. Two results are reported and one
   recording survives, silently. That is decision 2, and the half of it the page cannot fix
   is decision 7.

2. **`0149` decision 2's central promise is enforced by nothing.** That record says *"every
   mapping is confirmed by the engineer before a case is built. The model proposes; it never
   decides."* `ReplayMapping.how` (`replay.py:615`) is a free-form string whose own comment
   says it is *"carried so the page can show which mappings a person still has to look at"*,
   and no code path refuses an unconfirmed one. The only mechanism that can produce
   `how: "confirmed"` is `SitlReplayRequest.mapping` (`routes/sitl.py:1133`) — mappings sent
   **on the request**, which *"outrank the tool's own matching and are never sent to the
   model."* So the promise is a **page** property, it is unowned today, and it is
   safety-critical by inheritance from the record that made it. Decision 3.

3. **`0149` decision 6 asks for "a file picker bounded to the registered folders", and a
   browser cannot build one.** `SitlReplayRequest.log_path` is an absolute path; a browser's
   file input yields a name and a fabricated `C:\fakepath\` prefix, and the File System
   Access API yields a handle with a name and no path. A route census over
   `backend/app/routes/*.py` finds **no address that lists the contents of a folder**, so
   there is nothing server-side to populate a picker from either. Decision 6.

**A fourth thing, which is smaller and is settled here so it is not rediscovered.**
`0151` decision 1 handed this row the observation that the page's Cancel is deploy-only and
that adding one for the run is *"that row's call under §6.4, not an obligation this record
creates."* It is put at this gate anyway, because `run.py`'s own refusal sentence for a busy
target tells the engineer to *"wait for it or cancel it"* — advice the product currently
gives and cannot be acted on. Decision 4.

**The count pins that move, swept this session** across every `test_ui_*.py` file rather than
inferred from `0151`'s list. Two, both in `backend/tests/test_ui_generate.py`:
`test_each_of_the_six_journeys_names_elements_the_page_actually_serves` (`:628`), whose
descriptor set is pinned exactly and whose **name encodes the count**; and the journey
error-box census `assert len(error_ids) == 6` (`:1957`), whose name encodes nothing. Three
others were checked and do **not** move: `assert len(codes) == 113` (`:377`, no new codes),
`assert len(lists) == 3` (`:1680`) and `assert len(rules) == 3` (`:1949`, the number of CSS
rules and not of ids), and `assert len(declared_tracks) == len(descriptors)` (`:2041`), which
`0151` decision 6 deliberately wrote against the descriptor count rather than against a
literal. One more is named because it is a trap rather than a mover:
`script.count("_STORAGE_KEY = ") == 4` (`:1337`) is a browser-storage census that fires if
either row remembers anything locally, and neither is permitted to.

---

## Decision 1 — the row splits in two, `P16-I4` is created, and the two rows that waited are re-pointed

Round one Q1, answered on the recommendation: **"Split in two: cases+run here, replay import
into a new `P16-I4`."**

`P16-I3` keeps exactly what `0146` decision 1 gave it — **the cases pane, the run control and
the results view**, the seventh and eighth journey descriptors. **`P16-I4` takes the whole
telemetry-replay import panel**: the `/config/replay` folder allowlist editor (decision 5),
the log path field (decision 6), the mapping confirmation (decision 3), the review of the
imported cases, and the ninth journey descriptor.

**This narrows `0149` decision 6 and does not reverse it.** That record widened `P16-I3` on
`0142` decision 3's precedent, and said the panel *"belongs to a page row"* — which is still
true; it belongs to a page row that did not exist when the widening was written. The
substance is untouched: same panel, same three obligations, same dependency graph downstream.

**Why two and not three.** A three-way split — cases pane, then run and results, then the
import — was offered and declined, and the ground is on the record already: `0146` decision 1
says *"draft, approve, run and read are one lifecycle and are not split further: a set of
cases nothing can execute is half a feature."* Taking the finer split would have reversed a
standing decision, and the option said so.

**The re-point, which is the half that is easy to forget** (`0101` decision 6, and the reason
`0138` decision 7, `0142` decision 3 and `0146` decision 1 each wrote it down). `P16-J`'s
`dep` reads `P16-F,P16-G,P16-H,P16-I3` and `P16-M`'s reads `P16-H,P16-I3`; both mean *"after
the page is finished"*, and the page is not finished until the import panel is drawn. **Both
gain `P16-I4`.** `P16-I4` itself depends on `P16-H` — which is `done` — and on `P16-I3`,
because both panels write into `<section id="simulate">` and both promote through
`POST /sitl/cases`, which `P16-I3` draws first. This is a board edit in this session's commit
and an exit criterion of nothing.

**What the split costs, stated rather than softened.** One more session, and `P16-I4` inherits
the harder half: a path-guard allowlist editor is a `run-block` §5 surface, and the mapping
confirmation is a safety property the backend does not hold. That is the argument *for* the
split rather than against it — the same argument taken at `0146`, one row further on.

---

## Decision 2 — a composed set is appended, renumbered, and refused unless every id is unique

Round one Q2, answered on the recommendation: **"Append, renumber, and refuse to save
duplicates."** This is the question `0149` decision 3 and `0150` both named as this row's and
declined to answer.

`POST /sitl/cases` replaces the stored set whole. So a page holding a drafted set and an
imported case has to decide what Save means, and *Context* item 1 shows the cheap answer is
unsafe: both cases are numbered `CASE-001`, nothing refuses that, and a run given both
reports two results while keeping one recording.

**Three rules, and the third is the one that matters.**

- **Append.** An import adds its case to the document the editor is already holding rather
  than replacing it. An engineer can still clear the editor and import alone.
- **Renumber on append.** The appended case takes the next free `CASE-nnn` in
  `CASE_ID_FORMAT`'s zero-padded shape (`cases.py`), so a set stays sorted the way it reads.
- **Refuse a save whose ids are not all distinct**, and name the repeated id. This is the
  belt to the renumbering's braces, and it is not redundant: the editor holds the document
  itself, so a hand-edit can reintroduce a duplicate that no append created. `P16-I3` owns
  this refusal because `P16-I3` draws the editor and the Save; `P16-I4` inherits it by
  posting through the same control.

**`source` becomes a composed value, and that is a new convention rather than a borrowed
one.** `SitlCaseSet.source` is `min_length=1` and `0094` decision 5 requires it to be stamped
by the caller and to name something a reader can go and look at. A drafted set carries
`sitl-cases-generate:<job id>` and an imported one `sitl-replay:<job id>`; a set holding both
carries **both, joined**, so `GET /jobs/{job_id}` resolves either half. The alternative —
keeping whichever source was there first — makes the field lie about half the cases, which is
the exact failure `0094` decision 5 exists to prevent.

**The three rules do not all land in the same row, and that is deliberate rather than a
loose end.** `P16-I3` draws the editor and the Save, so it builds **the refusal** — which it
needs on its own account, because with no import panel yet the one producer of a duplicate is a
hand-edit of the editor. Nothing in `P16-I3` appends, so **append and renumber land in `P16-I4`**
with the importer that drives them. Shipping a renumber helper a row early would put a function
with no caller into `app.js`, which is a shape this repository has already paid for once
(`0152` is not the place to repeat it), and the property this decision is protecting is held by
the refusal in either case.

**What the page is now doing that the backend also does, stated plainly.** Assigning a case
id is `cases.py`'s job on the drafting path, and this decision has the page do it too. That
is a duplicated rule and it is accepted rather than hidden: the alternative is a route that
merges sets server-side, which is a new public contract on a surface this row may not open,
and the refusal above is what keeps a page-side numbering mistake from reaching a run.

**The two alternatives were costed and declined.** *Replace only* is safest by construction
and was declined because it pushes the merge into a hand-edit of the JSON, which walks into
the duplicate-id trap with nothing to stop it. *Append without renumbering, refuse the save*
was declined because it makes the common case a chore for no safety gain over renumbering —
the refusal is kept either way.

---

## Decision 3 — the mapping is confirmed whole, and only an all-confirmed result may be promoted (SAFETY-CRITICAL)

Round one Q3, answered on the recommendation: **"Confirm the whole table in one action, then
re-import."** Safety-critical because it is the page half of `0149` decision 2, which that
record declared safety-critical and which *Context* item 2 shows nothing enforces.

**The flow, in the only shape the contract as built allows.**

1. The engineer submits an import. The result carries `cases`, `mapping` — each entry a
   column, a variable and a `how` of `exact`, `normalized`, `model` or `confirmed` —
   `unmapped`, and `warnings`.
2. The page renders **every** mapping with its `how`, and every unmapped column, and lets the
   engineer correct any variable name.
3. **One action confirms the whole table.** The page re-submits `POST /sitl/replay` with the
   same `log_path` and window and the whole mapping on `SitlReplayRequest.mapping`, which is
   the only way `how: "confirmed"` can be produced.
4. **Cases may be promoted to `POST /sitl/cases` only from a result in which every mapping
   reads `confirmed`.** Before that the promote control is inert.

**The second pass costs no model call and no money**, and that is measured from the code
rather than hoped. `match_columns` (`replay.py:671`) checks a confirmed mapping **first**, so
every column sent on the request comes back `confirmed` and the residual is empty; and
`routes/sitl.py:1275` gates the whole model half behind `if residual:` — the summaries, the
prompt, the reply and `resolve_provider()` itself. So a fully confirmed re-import does not
call a model, does not send one byte of the log's readings, and **cannot fail with**
`ERR_REPLAY_NOT_CONFIGURED`, which is a stronger property than this decision needs and is
recorded because a later reader would otherwise have to re-derive it. **Confirming does not
bypass a guard**: arm 1 of `match_columns` still runs `check_mappings` against the same
identifier set every other arm is checked against, because *an engineer can mistype a name as
easily as a model can invent one* (`0149`'s own `E6`). The pass is not free — it is a
second job row and a second result file under `0150` decision 1's producer — and that is
the price of the promise.

**Why the whole table and not only the model's guesses.** The narrower rule — confirm only
`how == "model"` — was offered and declined. It is cheaper and would let a TwinCAT Scope
export whose columns already are symbol paths import in a single pass. It was declined
because `0149` decision 2 says *every* mapping, and narrowing it here would be amending that
record while appearing to implement it. **What makes the strict reading affordable is that
confirmation is one action over the whole table, not one per column** — a forty-column Scope
import is one button, not forty.

**The third option, showing the labels and blocking nothing, was declined by name.** It would
leave `0149` decision 2's sentence as a claim nothing in the product holds up, and a model's
guess about which column is which PLC variable could reach a set that drives a real
controller.

**This decision is `P16-I4`'s to build**, and it is recorded here rather than deferred to that
row's own gate because it is the answer to a safety promise that is unowned *today*, and
because `P16-I4` has no brief for it to be forward-appended into (`0085` decision 3).

---

## Decision 4 — the run gains a Cancel, and it is confirmed rather than one-click

Round one Q4, answered on the recommendation: **"Yes, with a confirmation step."**

`P16-I2` built the page's first Cancel and `0151` decision 1 scoped it to the deploy, leaving
a run Cancel to this row's judgement. It is taken, for a reason that is in the product's own
text: `run.py`'s `ERR_SITL_RUN_ALREADY_RUNNING` sentence tells the engineer that another job
holds the target and to *"wait for it or cancel it"*, and until this row there is no control
that would let them.

**It is confirmed rather than one-click, and the difference from the deploy is real rather
than stylistic.** `0151`'s *Not decided here* recorded that cancelling a deploy destroys
nothing — the staging folder and its manifest survive. **Cancelling a run does not destroy
anything either, but it leaves something**: `run.py:1075` puts `await ctx.checkpoint()` at the
top of the per-case loop, so a cancel takes effect **between cases** and never mid-case, and
the controller is left holding whatever the last completed case wrote. The confirmation says
that in words. One click with no confirmation was offered, on the deploy's precedent, and
declined on that ground.

**Nothing about the job contract moves.** `0151` decision 3 declined `cancel_requested` on
the job model and wrote its ceiling; this decision does not reopen it. A cancelled job returns
`running` and turns `cancelled` a moment later, so the run pane polls rather than believing
the response — the fact `0151` handed forward, applied.

---

## Decision 5 — `P16-I4` draws the registered-folder editor, with the setup panel's two safety properties (SAFETY-CRITICAL)

Round two Q1, answered on the recommendation: **"Yes, on the target-panel pattern already
built."** Safety-critical because the registered-folder list is a **path guard**, which
`run-block` §5 names among the surfaces that halt and take a record however reversible the
change looks — the same treatment `0146` decision 3 gave the interlock's target list.

Today nothing in the product can fill that list: `GET`/`POST /config/replay` exist
(`routes/config.py:446`, `:458`) and no page control reads or writes them, so registering a
folder means an API call or editing a file on disk. `0146` was explicit that giving the page
the target editor removed exactly that out-of-product step from `P16-J`'s acceptance drill;
leaving this one out would put it back for the replay half.

**The panel is `P16-I`'s, one allowlist over**, and it carries the same two properties for
the same two reasons:

- **The list is edited whole.** `POST /config/replay` replaces it whole and there is no
  add-one and no remove-one, so removing a folder is posting the list without it. A one-folder
  Add was offered and declined precisely because it would fake a shape the contract does not
  offer.
- **Save is inert until a successful read has populated the editor.** This is the safety half.
  Because the post replaces the list whole, the plausible page bug — render nothing because
  the read failed, then save what is on screen — posts an empty list and **silently
  un-registers every folder**, which fails closed for imports and is still a person's
  deliberate list destroyed by a page. And every save is confirmed by naming each folder
  added and removed, on the two-step `applyConfirmed`/`approveConfirmed` already use.

**The cost is named**: this is roughly the 600-line half of `P16-I`'s 1,144, and it is the
reason `P16-I4` is a real row rather than a small one.

---

## Decision 6 — the log path is typed, not picked, because a browser cannot produce one

Round two Q2, answered on the recommendation: **"A typed path box, with the registered folders
listed beside it."**

`0149` describes this control twice and neither wording is buildable. Its decision 6 is headed
*"the block is backend-only, and the **drag-and-drop** panel belongs to a page row"*, and its
hand-off to this row asks for *"a **file picker** bounded to the registered folders"*. **A
browser can build neither**, and this record says so rather than quietly shipping something
else: `log_path` is an absolute path, and every route into a browser gives a name without
one — a file input yields a basename with a fabricated `C:\fakepath\` prefix, a drop event
yields a `File` with the same, and the File System Access API yields a handle with a name and
no path. **The intent behind both wordings survives** — the engineer should not have to know
the exact spelling of a folder they registered — and it is served by rendering the registered
roots beside the box instead.

**The minimum input path** — the thing that must exist for the feature to work at all — is a
text field the engineer types or pastes a full path into. That is not a new pattern: section 2
has taken an absolute project path in `#project-path` since the beginning. The registered
folders are rendered beside the box, read from `GET /config/replay`, so the engineer can see
what is allowed and copy from it, and **the backend guard stays the only thing that decides**
— `resolve_replay_log` runs in `POST /sitl/replay` before a job row exists (`routes/sitl.py`),
reads the list fresh, and refuses default-deny. The page shows; it does not gate.

**Two alternatives were costed and declined by name.**

- **A route that lists the CSV files under each registered folder** would give a real
  dropdown. It is a new public address on the frozen HTTP envelope with its own schema and its
  own refusal codes — backend work and a separate block, not a page row — and it would be the
  first route in the product that reports a folder's contents to the browser. Declined here;
  it is not forbidden to a later record.
- **The browser chooser for the name, joined to a folder picked from the registered list**
  was declined because it is wrong whenever the log sits in a sub-folder, and because it
  presents a guessed path as a chosen one.

**Uploading the file's bytes instead of naming it is refused rather than costed.** It would
bypass the path guard `0149` decision 1 made safety-critical, which is the whole point of
naming a path rather than sending content.

---

## Decision 7 — `DEF-67`: two cases with one id reach a run through the API, and one recording is lost

Round two Q3, answered on the recommendation: **"Register it as a defect (`DEF-67`) and leave
the fix to `P16-M`."**

Decision 2 makes the page refuse to create the shape. **The HTTP surface still accepts it**,
and the HTTP surface is the product's contract, so the finding is a defect rather than a page
concern that decision 2 closes. It is registered in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 in
this session's commit with the four facts that prove it — `replay.py:1067`,
`case_store.py:152`, `run.py:314` and `run.py:1084` — **owned by nobody**, and handed to
`P16-M`, the 4.0.0 full-era review that already holds the nineteen confirmed defects from
`P16-G`'s read-only review, six of them on this same controller-write path.

**Fixing it in this block was offered and declined**, and the ground is the one this
repository keeps returning to: the fix lands in the run executor, which is on the
controller-write path and is a `run-block` §5 halt-and-record surface, so it would turn a page
row into safety-critical backend work and break the one-thing-per-row shape decision 1 has
just re-established. *Noting it in the record only* was also declined: the defect register is
where a reader looks for open defects, and a finding that lives only in a decision record is
not there.

---

## Decision 8 — the journey arithmetic, with both sides printed

Six journey descriptors exist today. **`P16-I3` adds two** — the cases draft
(`POST /sitl/cases/generate`) and the run (`POST /sitl/run`) — taking the count to **eight**.
**`P16-I4` adds the ninth**, the telemetry import (`POST /sitl/replay`), which is a `202` plus
a job id like every other model call in the product and therefore cannot avoid being a
journey. The two-pass confirmation of decision 3 uses that **one** descriptor twice; it does
not need a second.

Two pins move, and each is treated the way `0151` decision 5 treated its two:

- **`test_each_of_the_six_journeys_names_elements_the_page_actually_serves`
  (`test_ui_generate.py:628`) is RENAMED, not patched**, in each of the two rows, because its
  name encodes a count it will no longer hold — the treatment `0146` decision 2 required of
  the sections test and `0151` decision 5 of this one. The descriptor set stays pinned
  exactly, so the tenth journey meets the same wall. The retired name is deliberately not
  spelled out here; the renaming commit is where it still lives.
- **The journey error-box census `assert len(error_ids) == 6` (`:1957`) moves to eight and
  then to nine, and nothing else about that test moves.** Its name encodes nothing and its
  teeth are the loop below the count. A new journey's error box has no choice about joining:
  its id reaches `setJobError`, which calls `showBox`; left out of the hiding rule it renders
  as an empty bordered box under section 6 on every page load, forever.

**Three pins do not move and are named so their stillness is not mistaken for an oversight.**
`assert len(codes) == 113` (`:377`) — neither row coins a code, and every code the routes
raise already carries a sentence. `assert len(rules) == 3` (`:1949`) and
`assert len(lists) == 3` (`:1680`) count CSS **rules**, not ids. And
`assert len(declared_tracks) == len(descriptors)` (`:2041`) is `0151` decision 6's new pin,
written against the descriptor count rather than a literal precisely so that this row does not
have to touch it — but **the two id lists in the stylesheet must gain the new tracks and
bars**, or that pin fails, which is what it is for.

**One census is a trap rather than a mover.** `script.count("_STORAGE_KEY = ") == 4`
(`:1337`). Neither row may remember anything in the browser — not the last log path, not the
selected target, not the editor's contents — and both briefs pin the census unchanged.

---

## What this record hands the rows that follow, as facts

No `P16-I4`, `P16-J`, `P16-K`, `P16-L` or `P16-M` brief exists, so these live here until each
is authored (`0085` decision 3).

- **To `P16-I4`** (the telemetry-replay import panel): decisions 3, 5 and 6 are its
  specification and are **not re-decided at its own gate** — the folder editor with the two
  safety properties, the typed log path with the registered folders beside it, and the
  confirm-whole-then-re-import flow with an inert promote control until every mapping reads
  `confirmed`. It adds the **ninth** journey descriptor and moves the two count pins in
  decision 8 a second time. It posts through the **same** `POST /sitl/cases` control
  `P16-I3` draws, and therefore inherits decision 2's duplicate-id refusal rather than
  writing its own, and **builds the append and the renumber that decision 2's first two rules
  name**, because it is the row that has something to append. `SitlReplayRequest` carries `deadband`,
  `window_start_ms`, `window_end_ms` and `time_unit` as well as the mapping, and how many of
  those the panel exposes is that row's call under §6.4. A second import job and a second
  result file per confirmation is expected and is `0150` decision 1's producer, whose
  retention deferral stands.
- **To `P16-J`** (the acceptance drill): its `dep` gains `P16-I4`. The drill's replay clause
  (`BLUEPRINT_V2_4.md:253`, carried by `0149`) can be run **entirely inside the product** once
  `P16-I4` lands — decision 5 gives it the folder registration it would otherwise have to do
  by API, which is the same gain `0146` recorded for the target list. A run can now be
  stopped from the page (decision 4), which it could not before.
- **To `P16-M`** (the 4.0.0 full-era review): **`DEF-67` is a new named input** beside the
  nineteen confirmed defects, and it is on the same controller-write path six of those are.
  `0149` SO-1, `0150` SO-4 and `0151`'s hand-offs are unchanged. Decision 2's page-side
  renumbering is a duplicated rule offered to that review as evidence, not as a finding.
- **To `P16-L`** (the cut): `BLUEPRINT_V2_5.md` §5 panel 5's `[v1.0: deferred]` marker is
  **still not trued**, and the panel is now not finished until `P16-I4` rather than
  `P16-I3`. `0149`'s §9.3 correction candidate for the marker-truing pass stands.

## What this record does NOT decide

- **How the cases pane renders a case, or the results view a result.** Table, list or
  definition list; the brief names the fields that must reach the page and the shape is the
  executing session's under §6.4, provided every pin holds. `SitlObservation.value` may be the
  **string** `"NaN"`, `"Infinity"` or `"-Infinity"` and is rendered as text and never as a
  number; a case whose status is `error` may mean the tool gave up on a timing deadline rather
  than that an expectation failed, so the panel shows the message and not only the status; and
  `timeline_ref` is **a path to show, never a URL to fetch** (`0145`, carried unchanged by
  `0146`).
- **Whether the cases editor is a JSON textarea.** The requirements pane's is, and it is the
  obvious precedent — *"the editor holds the document itself, not a rendering of it"* — but
  the choice is the executing session's under §6.4.
- **Any change to `case_store.py`, `cases.py`, `run.py`, `replay.py`, the interlock, or
  `SitlTestCase.schema.json`.** All are `forbidden` to both rows. Decision 7 is the register
  entry for the one defect found in them, not a licence to touch them.
- **A retention or cleanup rule for `sitl-staging/`, `sitl-runs/` or `sitl-replay/`.**
  `0038` decision 4's deferral is extended again, as it was at `0146`, `0150` and `0151`.
- **A size bound on either allowlist, an `enabled` flag per entry, or an audit line for a
  change to one.** `0132`'s *Not decided here* leaves all three standing for the interlock,
  and decision 5 adds no reason to move them for the replay roots either. Named so their
  absence is not read as an oversight.
- **A Cancel control for the four remaining journeys.** `0151` standing obligation 3's
  candidate row stands, minus the run, which decision 4 takes.
- **Whether a replay case may be re-derived from a stored mapping.** `0149` declined it and
  nothing here reopens it: an engineer who wants the cases again runs the import again, which
  after decision 3 is what confirming a mapping already does.

## Standing obligations this record opens or leaves standing

1. **`P16-I4`'s brief is authored at its own gate**, and decisions 3, 5 and 6 are carried into
   it as given rather than re-put. The gate that authors it still owns the questions this
   record does not answer — chiefly how much of `SitlReplayRequest` the panel exposes.
2. **`P16-I3` closes the page half of `0143` standing obligation 2** — `0146` standing
   obligation 2, restated because it is now due: the cases pane must not introduce an approve
   route while drawing itself. Approval is a `POST` of the reviewed document with
   `approval: approved` (`0101` decision 3), and `POST /sitl/cases` must keep its single
   caller.
3. **`DEF-67` is `P16-M`'s to disposition**, opened by decision 7 and owned by nobody until
   then. It is named here so that its absence from any earlier fix wave is not read as a
   judgement that it is harmless.
4. **The renamed journeys test must not be renamed back to a count it does not hold.**
   Decision 8 renames it twice in two rows; a later block that returns the page to fewer
   journeys has to argue against this paragraph, and `0146` decision 2 and `0151` decision 5
   are the two precedents it would be arguing against as well.
5. **Left standing, untouched:** every obligation `0145`, `0146`, `0149`, `0150` and `0151`
   opened. In particular `0149` SO-1 and SO-2, `0150` SO-3 and SO-4, and the **nineteen
   confirmed defects** from `P16-G`'s read-only review, which remain `P16-M`'s named input
   and are not either row's work.
