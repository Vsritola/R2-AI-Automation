# 0043 — P3-C2: the diff view and Apply, and what "explicit user confirmation" is

- **Status:** Accepted
- **Date:** 2026-08-16
- **Block:** `P3-C2` (`PROGRESS.md:111`), lane `L2`, `dep:P3-C` (`done`).
  Brief: `docs/plans/v1-slice/P3-C2.md` @ `4acde4a`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md:899` routes L2 UI work to Sonnet, reason
  *"Mechanical, against a frozen envelope"*. Against a frozen envelope, yes — this block
  changes none of it. Mechanical, no: this is the block whose defects write the wrong bytes
  into an engineer's real `.TcPOU`, and the confirmation gate had to be built so that a human
  reads it rather than clicks through it. The operator chose Opus at the authoring gate,
  naming the safety-critical surface as the reason, and again at this execution session's
  `run-block` §1.2 gate.
- **Decided by:** the user. The four substantive questions (Q1–Q4 below) were put during the
  **authoring** session on 2026-08-15 and answered there, on the `P2-G`/`0038`,
  `P3-B2`/`0041` and `P3-C`/`0042` pattern; the brief required this session to transcribe
  them here and **not** re-ask them, and it did not. The per-session gate questions — helper
  agents (answered *"Fully solo"*, the twenty-third consecutive time) and model (answered
  *"stay on Opus"*) — were put at this session's gate. The `OBSERVED:` designation was
  conferred by the brief (`run-block` §6) with its artifacts enumerated, so it was not
  re-put.
- **Scope:** `docs/decisions/` (this file), `backend/app/ui/index.html`,
  `backend/app/ui/app.js`, `backend/tests/test_ui_apply.py` (new),
  `backend/tests/test_ui_generate.py` (**one deletion**, decision 3), `PROGRESS.md`
  (candidate rows only), and `docs/verification/evidence/m2-p3c2-apply.txt`,
  `p3c2-backend.txt`, `p3c2-readback.txt`.
  **`contracts/openapi.json` and `contracts/schemas/**` untouched** — both endpoints this
  block calls were already declared and frozen; the brief made opening either one to write
  the halt signal, and neither was opened. `backend/app/routes/**`, `backend/app/apply.py`
  and `backend/app/diff.py` **untouched** — the backend half of this journey is `P2-F`'s and
  `P2-G`'s and is finished. The serialization gate (`parsers/serializer_twincat.py`,
  `twincat_unwrap.py`, `line_map.py`) **untouched**. Lane `L1`
  (`backend/app/graph/**`, `backend/app/routes/ingest.py`) **untouched**. `frontend/**`
  untouched (`0018`). `testdata/**` **unmodified**, which decision 4 makes a rule rather than
  an outcome.
- **Amends:** `0042` decision 5 — **the invariant stands, the value it named was wrong.**
  See decision 9, which is this block's one unplanned decision and was put to the operator at
  a mid-block halt rather than decided in flight. It **completes** `0038` decision 1, which
  built the machine-checkable half of the apply gate and said in as many words that the human
  half was owed to the block that shipped the button.
- **Closes:** no registered defect. `DEF-31` remains open and was deliberately not taken
  (Consequences).
- **Related:** `0038` (the apply step — decisions 1, 2, 3 and 5 govern the confirmation, the
  backups, the rollback and every refusal code), `0035` (the diff endpoint — decisions 1–4
  govern what the pane renders and what producing it costs), `0042` (SWEEP-A's dispatch rule,
  the `project`-always-sent invariant, and the split that created this row), `0033`
  decision 3 and `0040` decision 6 (the precedent for creating a row into this board by
  record), `0019` (local-only mode), `0018` (no build step, no JS runner).

## Context

`BLUEPRINT_V2_4.md:157`/`:159` locates the apply gate *"only through the UI diff viewer with
explicit user confirmation"* and defines neither the viewer nor the confirmation. `0038`
shipped the machine-checkable half early — the caller must echo the exact file list the diff
showed it, in order — and stated plainly that it was doing so ahead of the screen, because
the slice ordering had made the blueprint's assumption false: *"when `P3-C` ships its Apply
button, the button supplies the file list it showed."* `P3-C` then split (`0042` decision 1)
and the button landed here.

**This record is what makes the blueprint sentence true.** It is owed under `run-block` §5 —
the apply/serialization gate is on the safety-critical list, §6.4's in-flight latitude does
not reach it, and reversibility is not an argument (`0020` Decision 6) — and it is owed for
four things that outlive the block, none of which is a contract change. There is none: both
endpoints were already declared (`contracts/openapi.json:664` and `:722`, re-derived this
session as 19 paths carrying 20 operations, unchanged).

## The operator's questions, verbatim

Put at authoring on 2026-08-15 and answered there. All four took the recommended option.
Transcribed here, not re-asked.

### Q1 — what "explicit user confirmation" is

*"This block builds the button that writes the AI's change into your real project files.
What should the tool make you do before it writes?"*

**Answered: a second step listing the files.** You review the comparison, click Apply, and
the page then shows a short confirm step naming every file it is about to overwrite, with a
deliberate second click.

The reasoning put to the operator: the engine's own safety check compares the file list you
were shown against the files the change now resolves to, so listing them at the moment of
confirming makes the screen and the check say the same thing.

Both alternatives were offered on their merits and declined. **The click alone** would leave
the button that reads a change and the button that overwrites a live PLC file feeling the
same weight. **Type-to-confirm** — the GitHub delete-a-repository pattern — was judged
heavier than the risk warrants, because every original is copied into the tool's own folder
before anything is overwritten: this is a recoverable action, and a word typed every time
gets typed without being read.

### Q2 — when the comparison is fetched

*"Seeing the comparison ('what would change in my files') is not free — the tool has to redo
the whole change and save a verified copy in its own folder before it can show you anything.
When should that happen?"*

**Answered: when you ask for it.** After the answer appears, a button. Nothing happens on
disk until it is pressed.

The reasoning: it is honest about the cost, and it preserves the case where someone only
wanted to read what the model suggested — no work done, no file created anywhere. The
alternative (fetch automatically as soon as the answer arrives) reads as one smooth flow and
was declined because every generation would then silently trigger the full rebuild and write
a verified copy into the data directory, including for a user who was only curious.

### Q3 — what the page says after it has written

*"After the tool has written into your project, what should the page tell you?"*

**Answered: name the files, the backups, and the stale index.** Three plain sentences: which
files were overwritten; that every original was copied into the tool's own folder first, so
there is an undo even with no version control; and that the tool's picture of the project is
now out of date, so re-ingest before asking for another change to the same file.

The third sentence is the one that earns its place: without it, the refusal described in
decision 5 looks like a bug. Adding a **Re-ingest now** button in section 5 was offered and
declined — it would put a second place that starts an ingest into the largest
safety-critical block left. Saying only which files were written was also declined as leaving
the engineer to discover both the backups and the stale index alone.

### Q4 — applying a change whose comparison could not be displayed exactly

*"Some TwinCAT files use an older text encoding, and the tool can rewrite them correctly but
cannot always display them exactly — a few characters show as placeholder symbols in the
comparison. What should Apply do for those files?"*

**Answered: warn clearly, still allow it.** A container whose `text_is_lossy` is true carries
a visible warning saying some characters could not be displayed exactly and that the
placeholders are a display limit, not what will be written.

The reasoning: what gets written is proven byte for byte before the screen is ever drawn, and
the display is a separate best-effort read (`diff.py:80-83`, `0035` decision 4). Refusing to
offer Apply for those containers looks safer and would in practice make the tool unable to
change a whole class of ordinary industrial files it handles correctly, leaving the engineer
at a dead end.

## Decisions

### 1. "Explicit user confirmation" is a second step that names every file, and this is now the product's standard

Q1's answer, made binding. The gate has four properties, and each is a property a later
destructive action inherits:

1. **It names what will be destroyed, by name, at the moment of confirming** — not in help
   text, not in a paragraph read three minutes earlier.
2. **The names are the ones the engine will check.** The list rendered in the confirm step is
   `GeneratedDiff.containers[].file` exactly as the response gave it — not re-derived, not
   sorted, not deduplicated — and the same array is what goes into `ApplyRequest.files`.
   Screen and check therefore cannot disagree; if the project has moved underneath, the
   engine refuses (decision 2) rather than the screen quietly lying.
3. **It requires a second, deliberate act** on a control that did not exist a moment before.
4. **There is a way out that writes nothing.** A Cancel that returns to the comparison.

**Type-to-confirm is explicitly not the standard here**, and the reason is recorded so a
later block does not "upgrade" to it by taste: the action is recoverable by construction
(decision 6), and a phrase typed on every apply is typed without being read, which buys
ceremony rather than attention.

### 2. A partial apply is not offered, because it is not representable

`generate.py:603-614` computes `tuple(container.file for container in result.containers)` and
refuses any `request.files` that is not exactly that tuple, with
`ERR_APPLY_CONFIRMATION_MISMATCH`.

So **there is no per-file checkbox, and there must not be one.** A UI that appeared to let an
engineer apply two of three files would produce a refusal every single time it was used. That
is the same dead affordance `0042` decision 1 refused when it declined to ship a greyed-out
Apply, and it is worse here, because the refusal it produces is the one whose whole job is to
mean *"the project changed under you"* — an affordance that manufactures false alarms in the
one channel that must never cry wolf.

The confirm step is therefore all-or-nothing by construction, and the screen says so.

### 3. `P3-C`'s boundary pin is **replaced**, not weakened, and this is the record of it

`test_ui_generate.py::test_this_block_ships_no_apply_or_diff_affordance` (at `:421-439` in
`4acde4a`) asserted that no served element id contains `apply` or `diff`, that no button is
labelled Apply, and that the script contains neither templated path. **Its entire subject was
that `P3-C` shipped no such affordance one block early.** This block ships exactly that
affordance, so the test's subject has ceased to exist.

It is **deleted**, and its positive counterpart is written in `backend/tests/test_ui_apply.py`
— the affordance exists, is labelled, and the script calls exactly those two paths, held
whole.

**The order was red-first and is the point.** The new pin was written and watched fail
against a page that had no Apply *before* the old one was removed, so no window existed in
which neither test said anything. That window is exactly where a "this looked fine" mistake
lands.

This is recorded because **moving a pin and weakening a gate are indistinguishable in a
diff** — both show a deleted assertion — and `CLAUDE.md`'s never-weaken-a-gate rule is
absolute. A reader a year from now needs to see that the deletion was named in the brief
before the session started, was replaced by a stronger assertion in the same commit, and was
recorded here. **This is the only test deletion this block was permitted**, nothing was
given a `skip`, an `xfail`, a `noqa` or a `type: ignore`, and no other assertion in that file
was touched.

### 4. The observation drive never writes into the tracked corpus

`testdata/project` is **49 tracked files** and the test suite reads them:
`test_ingest_route.py:54` uses `testdata/project` as its projects root, and
`test_source_route.py:46` and `test_ui_browse.py:300` name paths inside it.

Every UI block so far — `P3-A`, `P3-B`, `P3-B2`, `P3-C` — pointed its probe backend at that
tree with `AUTOMATIONAI_PROJECTS_DIR=testdata`, and every one of them was safe **because none
of them wrote**. This block writes into whatever project it is pointed at. That is its entire
purpose.

**The rule, from here on: a block whose drive can write copies the corpus into the scratchpad
first and points `AUTOMATIONAI_PROJECTS_DIR` at the copy.** The proof is
`git status --porcelain -- testdata/` returning empty **with its exit code recorded**,
because an empty result is the evidence and an empty result is also what a broken command
produces (`CLAUDE.md`, Evidence integrity).

The generalisation worth carrying: **check what a block writes before reusing its
predecessor's probe configuration.** A habit is safe exactly until the first block that
breaks the assumption the habit was formed under, and nothing in the configuration itself
says which one that is.

### 5. The page explains the stale index, because the refusal that follows is correct and reads as a bug

After a successful apply the written file no longer matches the persisted line map, so a
second apply of the same job re-runs the pipeline, raises `StaleLineMapError`, and is refused
as `ERR_APPLY_NOT_PRODUCIBLE`. `0038` decision 2 states it outright: *"a second successful
apply of the same job cannot happen without re-ingesting"*.

That refusal is the tool protecting the engineer. Unexplained, it is a bug report. So Q3's
third sentence is not a nicety — it is the only place the product ever tells a user that the
index went stale the instant the write succeeded, and it names re-ingesting as the repair.

**The Compare and Apply controls disable themselves after a successful apply** (in-flight
item 5, extended from the brief's wording, which named Apply alone). Both would refuse if
pressed, and `ERR_DIFF_NOT_PRODUCIBLE`'s sentence — *"ask again for that member alone, or ask
for a smaller change"* — is good advice for the situation it was written for and misleading
advice for this one. A control that can only produce a misleading refusal is worth disabling;
the honest explanation is already on screen beside it. Both re-enable when a new generation
starts.

### 6. The page describes the backups honestly, and cannot name a path

`apply.py` backs up **all** files before **any** replace, into
`<data_dir>/backups/<job_id>/`, one file per original, named by `workspace_name(file)` — a
**digest-derived flat name**, not the original filename, because a stored path is guaranteed
relative and not guaranteed contained (`0038` decision 2).

Two consequences bind the wording, and they are the same honesty rule `0042` decision 7 set
for the provider notice:

- The page **must not promise a recognisable filename**, because there is not one.
- The page **cannot name the absolute directory**. `AUTOMATIONAI_DATA_DIR` is server-side and
  `/settings` is a 17-line stub that persists nothing, so the page has no way to read where
  the data directory actually is.

So the sentence names the tool's own data directory, the `backups/<job id>` subfolder inside
it, and the **variable** that selects the root. **No line on this page claims to know a live
path.**

### 7. A lossy container is warned about, beside itself, and stays appliable

Q4's answer. `text_is_lossy` is per container and is a **display** limit: `diff.py:80-83`
says so on its face — *"The diff is a view only: whatever is eventually written is the
produced bytes, which this never touches."* Both sides of the comparison are decoded
identically (`0035` decision 4), so the decode can neither manufacture a false difference nor
hide a real one, and the bytes that get written are produced by byte-level substitution
inside the serialization gate with no decode anywhere near them.

**The warning sits with the container it describes**, not in a footnote, and it says both
halves: some characters could not be displayed exactly, *and* the placeholders are not what
will be written.

### 8. The remembered job id is page state, and no user can type one

Both new calls are keyed by the generation's job id, which the page did not previously
remember (`readGeneratedCode` received it as an argument and kept nothing). This block
introduces **one module-level variable**, set when the answer is fetched and cleared when a
new generation starts.

**It is not stored in a browser storage** — the pinned set stays at exactly three keys
(`automationai.session-token`, `automationai.window-size`, `automationai.graph-view`). The
two storages are already awaiting reconciliation under an open candidate row and a fourth key
makes that record harder to write, not easier.

**There is no input element into which a user could type a job id**, and this is pinned. An
id typed by hand would let someone apply an answer they never reviewed — which is precisely
the thing decision 1 exists to prevent, reached by a side door.

### 9. A generation names the project the **parser stamped**, not the path the ingest walked

**This was not planned, and it is not an in-flight decision.** The brief's fact 5 said
`P3-C` had already done this work and that nothing here needed doing. Driving the page proved
otherwise, and `CLAUDE.md` makes a genuine plan-versus-reality contradiction a halt — so the
session stopped, put it to the operator in plain language with the alternatives, and
implemented the answer.

**What was wrong.** Section 2's field is the directory the ingest walks, relative to
`AUTOMATIONAI_PROJECTS_DIR`. `GenerateRequest.project` is something else: it filters
`nodes.project`, which the **parser** stamps from the PLC project a file belongs to.
`apply.py:425-427` states the distinction outright — *"stamped by the parser at parse time
and is **not** the `project` argument `index_file` was called with"*. For the bundled corpus
the two values are `project` and `PlantLine_PLC`.

The page sent the first. Every generation it submitted therefore answered perfectly well and
could **never** be compared or applied: `apply_generated_code` resolved the answer's edits
against a project holding no indexed containers and refused with `ERR_DIFF_NOT_PRODUCIBLE`.

**Why no gate caught it.** `0042` decision 5 pinned that the field is **present**
(`test_every_generation_names_a_project`, which counts `project:` against `return {`). It
could not pin that the value **resolves**, and `P3-C` had no comparison pane, so nothing in
that block could observe the difference between a correct value and a plausible one. This is
the second time this field has produced a defect invisible to the block that introduced it,
and the lesson generalises past this page: **a pin on the presence of a value is not a pin on
its meaning**, and a field consumed only by a later block is exactly where that gap hides.

**The fix**, and the reasoning the operator chose it on: the page reads the stamped name off
the code graph it already loaded — `loadGraph()` runs automatically after an ingest and every
node carries `project`. A selected node's own project wins; with nothing selected, the loaded
graph's single project is used.

**When the graph holds more than one PLC project and nothing is selected, the page refuses
and names them.** A TwinCAT solution routinely contains several, and guessing decides which
project's files get overwritten. The operator was offered "use the first one found" and
declined it for that reason: *first found* is not a reason a person would accept if asked, and
this is the one moment before the tool overwrites real files. **The bundled corpus has exactly
one PLC project, so this branch could not be observed** — `test_an_ambiguous_project_is
_refused_by_name` is the only thing watching it, and it asserts the refusal names the
candidates and that no branch selects one.

The alternative of a visible project chooser in section 4 was offered and declined as screen
furniture that would show one entry in the ordinary case.

## Decided in flight under §6.4, with the pin named

Reversible, adding no public contract. Listed so the boundary between this record and the
session's own latitude is legible later.

| Decided | Pin |
|---|---|
| Section id `review`, and the element ids `#diff-run`, `#diff`, `#diff-status`, `#diff-error`, `#apply-run`, `#apply-confirm`, `#apply-confirm-files`, `#apply-go`, `#apply-cancel`, `#apply-error`, `#applied` | a served-page test asserting every id the script reaches by `el(...)` exists **exactly once** in the document. Fact 19's trap: two elements may not share an id, and `#generate-run` exists because `P3-C` hit it |
| The remembered job id is one module-level variable, set where the answer is fetched, cleared when a generation starts | a test asserting the script holds **no input element** for a job id, and that both new calls substitute the stored value |
| Each container renders as a card: path, `+added / -removed` counts (ASCII — `app.js` is pinned pure-ASCII by `test_ui_browse.py:98`), the lossy warning when set, then the unified diff in a scrolling `<pre>` with added/removed/hunk lines coloured | a test asserting the renderer reads `file`, `lines_added`, `lines_removed`, `diff` and `text_is_lossy`, and that a lossy container produces visible warning text |
| The wording of the confirm step and of Q3's three sentences | tests asserting the confirm list is built from the diff response's own array, and that the after-write text names the backup location and the stale index. Wording is free; decision 6's honesty rules are not |
| Compare **and** Apply disable after a successful apply; both re-enable on a new generation (decision 5) | a named test asserting the applied path disables both controls and that `startGenerate` resets the section |
| CSS | none available — presentation. `textContent` throughout, never `innerHTML` |

**`textContent`, never `innerHTML`**, and here it is sharper than anywhere else on the page:
a unified diff is arbitrary bytes out of the engineer's own project, rendered line by line.
There is no sanitiser on this page and there must not need to be one.

## Consequences

- **The journey is clickable end to end.** `P4-A`'s `dep:P3-C2` is satisfied: ingest,
  browse, ask, compare, confirm, apply. `P4-A` owns the acceptance criterion *"the `.TcPOU`
  diff is one hunk with GUIDs intact"*; this block produces the first real sighting of it and
  records it **as a sighting**, not as the criterion.
- **`0038`'s early half is now whole.** The file-list echo is no longer a contract with a
  hypothetical caller.
- **The data directory gains a fourth producer.** Backups under `backups/<job_id>/` now
  accumulate one directory per apply, and nothing prunes them. `0038` decision 4 left a
  retention policy owed; this block makes it more owed, and does not discharge it.
- **`DEF-31` was not taken.** `generate.py:326` calls `resolve_provider()` outside the `try`
  at `:354-363` that maps its exception, so an unconfigured provider still reaches the user
  as the blanket `ERR_JOB_FAILED` rather than `ERR_GENERATE_NOT_CONFIGURED`. The fix is a
  two-line move that must ship with a test, `routes/generate.py` was on this block's
  do-not-write list, and taking it inside the block whose whole risk profile is writing to a
  user's disk is the wrong trade. It stays registered in
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and as a candidate row.
- **No real model was called.** `0042` Q2's answer carries: a local OpenAI-compatible
  stand-in only, so the evidence is reproducible and nothing left the machine. This block
  renders a diff the backend computes from the **stored** answer, so the model's own prose is
  not on this block's critical path at all. The gap recorded at `m2-p3c-journey.txt` §H — the
  model's own wording has never been rendered — stays open, and `P4-A`'s rehearsal is its
  natural place.
- **SWEEP-A wrote nothing new.** All three `ERR_DIFF_*` and all five `ERR_APPLY_*` sentences
  were already in the table (`app.js:294-330`), and the census re-ran at **32** before any
  edit. Because it is pinned equal in both directions, that remains true only while this
  block adds no backend code — and it added none.

## Alternatives considered

- **The click alone, with no second step** (Q1). Declined: it makes the button that reads a
  change and the button that overwrites a live PLC file feel identical.
- **Type-to-confirm** (Q1). Declined: heavier than a recoverable action warrants, and it
  trains the typing rather than the reading. Recorded in decision 1 so it is not adopted
  later by taste.
- **Fetching the comparison automatically when the answer arrives** (Q2). Declined: it would
  silently re-run the whole pipeline and write a verified copy into the data directory for
  every user who was merely curious.
- **A per-file selection of what to apply.** Declined — not a judgement call. It is not
  representable (decision 2).
- **A Re-ingest now button in section 5** (Q3). Declined: a second place that starts an
  ingest, added to the largest safety-critical block left.
- **Refusing Apply for a lossy container** (Q4). Declined: it looks safer and would make the
  tool unable to change a whole class of ordinary industrial files it handles correctly.
- **Fixing `DEF-31` while nearby.** Declined; see Consequences.
- **Re-using `testdata/` as the drive corpus, as four blocks before this one did.** Declined
  — decision 4. It was safe four times and would not have been the fifth.
