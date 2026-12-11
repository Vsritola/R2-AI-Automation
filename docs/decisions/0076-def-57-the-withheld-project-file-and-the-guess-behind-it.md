# 0076 — `DEF-57`: the product withholds the file that names the PLC project, then guesses; both halves are fixed in one new row, and `P9-I` slides to `0077`

- **Block:** `P9-H`'s close gate, 2026-08-21, derived at `c52247b` (the board stood at
  **74 done / 15 cut / 1 todo**, `board.ps1 -Check` `PASS: 90 rows`, tree clean and
  `ahead 1` — `c52247b` being `P9-H`'s own RC-4 verdict commit). Written because `P9-H`
  registered `DEF-57` against the shipped artifact, which under `0074` decision 6 returns
  the completion question to the operator unprejudiced. It was returned, and the answer
  was **fix it first**.
- **Model:** Opus 5. §11.2 routes lane `L1` to **Opus** and PLAN work to the model of the
  lane being planned, so this record and `P9-H2`'s brief are both Opus and there is no
  deviation to declare. (`P9-G`'s brief recorded `Sonnet (L1, §11.2)`, which the table
  does not support. Noted here rather than acted on: that row is closed and spent.)
- **Helper agents:** none. Put at this session's gate and declined, the **49th**
  consecutive time. Ultracode was ON and does not override it.
- **Supersedes / amends:** amends `0059` decision 3's *"export and import move the same
  set"* property — after `P9-H2` they deliberately differ by two extensions (decision 4).
  Creates the **fifth** bounded `frontend/**` unfreeze (decision 3). Takes record number
  **`0076`**, so `P9-I`'s record becomes **`0077`** (decision 8). Adds row `P9-H2` and
  re-points `P9-I`'s `dep:` at it (decision 1). Does **not** amend `0058` decision 3
  requirement 3 — decision 2 explains why the opposite is true.
- **Related:** `0058` decision 3 (the import rule this record finds half-implemented) and
  decision 4 (the second bounded unfreeze); `0059` decisions 3 and 8 (the export parity
  property, and the third unfreeze); `0055` decision 2 and `0061` decision 1 (the first
  and fourth); `0012` (the `_derive_project` ancestor ladder); `0067` (the three senses of
  *project*, and the rename it declined); `0075` decisions 1, 6 and 8 (the refusal that
  makes this defect visible, the findings reader that will prove the fix, and the nine
  gaps left out); `0074` decisions 5 and 6 (the completion sequence and the
  return-to-operator rule that produced this record); `0024` Q3 (the `ingest_warnings`
  lifecycle that shapes decision 6); `0043` decision 9 (which project a change resolves
  against).

## Context — what `P9-H` measured, restated in one paragraph

The installed product's **Add project** copies only `.TcPOU`, `.TcDUT` and `.TcGVL`, so
`PlantLine.tsproj` and `PlantLine_PLC/PlantLine_PLC.plcproj` never reach the workspace —
the launcher says so in as many words, *"45 file(s) copied, 2 skipped"*. `_derive_project`
(`st_parser.py:480`) resolves the PLC project name from exactly those two file kinds and
otherwise falls back to the file's immediate parent folder. In the shipped product the
fallback therefore fires for **every** file: the same 45 containers stamp `PlantLine_PLC`
when ingested from the repository and nine different folder names — `Comms`, `Control`,
`DUTs`, `Devices`, `Functions`, `GVLs`, `POUs`, `PlantLine_PLC`, `Stations` — when
ingested through the product, and the page then tells the engineer their single solution
holds nine PLC projects. The value that *works* in a generate is a folder name; the value
the launcher tells them to type is not that value. `P9-G`'s guard refuses correctly. The
names behind the guard are wrong.

No automated gate saw it because every test ingests `testdata/project/PlantLine` directly,
where both project files are present, and nothing anywhere ingests a workspace copy that
**Add project** actually produced. That is `DEF-43`/`DEF-44`/`DEF-45`/`DEF-46`'s shape
exactly — *a check that does not execute the artifact proves nothing about it* — and it is
the fifth time this register has recorded it.

## Decision 1 — `DEF-57` is fixed before the declaration, in one new row `P9-H2`

`DEF-57` is owned by a new row **`P9-H2`**, lane `L1`, `dep:P9-H`, placed immediately
before `P9-I`; `P9-I`'s `dep:` moves from `P9-H` to `P9-H2`.

**Reason.** The operator was asked at this gate whether to fix or to declare with the
defect open, and chose to fix. `CLAUDE.md` and the defect entry both already said the
repair *"takes a record and a row of its own"*, so the row is not a scoping choice
either — the fix touches a frozen tree and lane `L1`, and neither may be entered in
flight.

The shape is the `P3-B`/`P3-B2`, `P3-C`/`P3-C2` and `P9-G`/`P9-G2` precedent: a sibling is
added, nothing is cut, and the one dependant is re-pointed rather than left dangling. Row
id `P9-H2` rather than `P9-J` because the row exists to finish what `P9-H` found, and
because `NEXT` lists in **file order** with no priority field — a row that must run before
`P9-I` has to sit above it in the file, which `P9-J` would make read as a contradiction.

## Decision 2 — both halves are fixed, and `0058` decision 3 requirement 3 is **not** amended

The defect has two independent halves and each leaves the other's case unfixed:

- **The product withholds the evidence.** Add project does not copy the two files that
  name the project.
- **The product then guesses badly.** With no project file anywhere above it, the parser
  falls back to the file's *immediate parent folder*, which in a nested tree is a
  different answer for every subdirectory.

Fixing only the first leaves an engineer who picks a sub-folder — or any tree that
genuinely has no project file — with the same nine-names failure. Fixing only the second
makes the product tell one **tidier** lie: the workspace folder name instead of the real
PLC project name. The operator was shown both singly and chose both. This record adopts
both, in one row, because they meet in the same three files and splitting them would mean
two installer drills for one defect.

**The first half is not a new rule.** `0058` decision 3 requirement 3 already reads:

> *"Copy only the three container extensions **plus whatever a project needs to be
> coherent**; do not blind-copy an arbitrary tree."*

`P6-E` implemented the first clause and dropped the second, and
`WorkspaceProjectsTests.Copy_TakesTheContainersAndReportsWhatItSkipped` then **pinned the
narrower behaviour by asserting that `PlantLine.tsproj` is skipped**
(`WorkspaceProjectsTests.cs:262`). So `0058` is not amended here and no requirement is
relaxed: requirement 3 is implemented as written for the first time, and a test that
pinned the shortfall is corrected to pin the requirement. A test may not be weakened to
make a change land — this one is not weakened, it is re-aimed at what the governing record
actually said, and `P9-H2`'s brief requires it to gain a positive assertion (the project
files **do** land) rather than merely losing a negative one.

## Decision 3 — `frontend/**` unfreezes, bounded to `P9-H2`, two files

`0018` froze `frontend/**` for the v1.0 slice. `0055` decision 2 (`P6-B`), `0058`
decision 4 (`P6-E`), `0059` decision 8 (`P7-A`) and `0061` decision 1 (`P7R-A`) each
created a bounded exception and all four are spent. This record creates the **fifth**,
**scoped to `P9-H2` alone**. `P9-H2` may edit:

- `frontend/AutomationAI/MainWindow.xaml.cs` — **only** `ProjectImport`'s suffix
  declarations and its private `Plan` walk, and only as decision 4 describes
- `frontend/AutomationAI.Tests/**` — may gain tests and may re-aim the two named in
  decision 4; **may not lose or weaken one**

Everything else under `frontend/**` stays frozen, including `MainWindow.xaml` itself,
`Services/BackendSupervisor.cs`, `Native/JobObject.cs`, `Services/BackendLog.cs`,
`App.xaml` and the ViewModels. The bound is as narrow as `0061`'s and narrower than
`0058`'s.

**This unfreeze does not reach gaps 8 and 18.** `0075` decision 8 names two real defects
inside `frontend/**` — the bare-`"python"` launch fallback, and `BackendSupervisor.cs`
forwarding four `AUTOMATIONAI_*` variables and neither the context budget nor the five
`AUTOMATIONAI_LLM_*` names — and records that taking them is an operator decision. It
still is. Widening this row to carry them would put a second, unrelated behaviour change
into the same installer drill, which is how a drill stops being able to say which change
caused what.

## Decision 4 — the import set gains the two project files; import and export deliberately diverge

`ProjectImport` gains a second, separate list — the TwinCAT **project files**, `.tsproj`
and `.plcproj` — and `Plan` copies a file whose extension is in **either** list.
`ProjectExport.Enumerate` keeps using `SourceSuffixes` and therefore continues to move
containers only.

**This amends `0059` decision 3**, which reads *"Export and import therefore move the same
set, which is the property that makes a round trip mean anything."* After `P9-H2` they do
not move the same set, and the parity test that pins them
(`ProjectExportTests.Plan_EnumeratesExactlyWhatTheImporterWouldCopy`) is re-scoped to pin
the property that actually matters: **the container sets are identical; the project files
are import-only.**

**Reason, and it is a hazard rather than a preference.** A `.tsproj` or `.plcproj` in the
workspace is an **input the product never modifies** — it exists so the parser can read a
name. Export writes into a directory the engineer chooses and replaces what it finds
there. Copying a project file back out would overwrite the engineer's own project
descriptor, which they may have edited in TwinCAT at any point since the import, with a
stale copy the product has been sitting on. That is a destructive write of a file no
generation ever touched, and the round trip's meaning is unaffected by declining it:
`0059` decision 3's property is about the files a change can land in.

## Decision 5 — the fallback becomes the **ingest root**, delivered through the constructor, and the parser version bumps

`_derive_project`'s ladder keeps its two real rungs — nearest ancestor `*.plcproj`, else
nearest `*.tsproj` — and its final fallback changes from *the file's immediate parent
folder* to **the root of the directory being ingested**.

The root reaches the parser through a **constructor parameter** on
`StructuredTextParser`, defaulting to `None` for today's behaviour, and
`project_walk.py:247` — the single place in application code that constructs a parser —
passes the walked directory. `Parser.parse(self, path)`'s protocol signature
(`base.py:196`) is **not touched**: it is a declared contract with a conformance test and
a `FakeParser` standing on it, and changing it to carry a value only one caller can supply
would be a public-contract change for an implementation detail.

**`StructuredTextParser.version` bumps `1.1.0` → `1.2.0`.** That property's own docstring
is explicit that it is an index-invalidation contract and that it changes when extraction
behaviour changes in a way callers must not silently keep stale results for. This is such
a change. The repository corpus is unaffected in substance — `PlantLine_PLC.plcproj` is
present there, so the fallback never fires and every stored node id stays what it was —
but the version bump is owed by the contract, not by the blast radius.

**What this does not do.** It does not collapse genuine multi-project solutions: a
solution holding two PLC projects, imported whole, still stamps two names because both
`.plcproj` files are found on the ladder's real rungs. Only the fallback changes, and the
fallback is by definition the case where nothing knows the answer.

## Decision 6 — the fallback stops being silent: `WARN_PROJECT_NOT_DERIVED`, per file

When the ladder falls through to the root name, the parser emits
**`WARN_PROJECT_NOT_DERIVED`** through the existing `LadderTracker`, once per file, at the
stage the parse actually reached.

**Per file, not per ingest, and that is forced.** `index_file` owns
`DELETE FROM ingest_warnings WHERE file = ?` and `append_warnings` is called exactly once
per ingest after it (`0024` Q3). A warning whose `file` names something that is not an
indexed file therefore has nothing that will ever wipe it, and would accumulate a row per
ingest forever. `ParserWarning.file` is required and the per-file form regenerates
correctly, so the warning goes where the mechanism already works rather than where it
would read more tidily. The consequence is honest: a 45-file import with no project file
produces 45 warnings, and `IngestFindings` already documents that duplicates are real and
are not collapsed.

`DegradationStage` has exactly three rungs and no "unknown"; a clean structured parse that
merely could not name its project reports `structured`, which is accurate — nothing
degraded.

**Reason.** `DEF-34`'s principle is that the product refuses or says so rather than
guessing quietly, and after decision 5 the fallback is still a guess — a better-chosen
one. `P9-G2` built the reader and the address that make it visible
(`GET /ingest/{project}/findings`), so the warning has somewhere to be seen the moment it
is written; before that row closed, this decision would have written it to a table nobody
read.

## Decision 7 — what proves it: the real import, then the real ingest, then the real product

`P9-H2` proves the fix twice, and the operator chose this bar at the gate over tests alone
and over a full `P9-H` re-drill.

1. **An automated test that executes the real code paths end to end** — run
   `ProjectImport.Copy` over the committed `testdata/project/PlantLine`, then run the real
   ingest over the resulting workspace tree, then assert the stamped project. That test
   would have caught `DEF-57` and it is the gate that keeps it caught. Its absence is the
   whole reason the defect shipped: **nothing anywhere ingests a workspace copy that
   Add project produced.**
2. **A short re-drive of the installed product** — rebuild the installer from the CI
   locks, install, add the project through the launcher, ingest, and read
   `GET /ingest/{project}/findings`, which must report `stamped_projects` of exactly
   `("PlantLine_PLC",)` and no `WARN_PROJECT_NOT_DERIVED`. Then confirm a generation
   resolves with nothing selected, which is the user-visible symptom the page showed.

The second is not ceremony. Both halves of this fix live in code that only *runs* inside a
packaged artifact plus a workspace the packaged artifact created, and the register records
five times that a check which does not execute the artifact proves nothing about it. The
drill is bounded to the ingest-and-naming leg: `P9-H2` does not re-run the model call, the
apply or the container diff.

**`OBSERVED:` is NOT conferred**, on `0074` decision 4's reasoning — the browser tooling
here cannot export a screenshot, so a designation whose central artifact cannot be
produced would yield lines with nothing behind them. Every claim is backed by an artifact
that can be exported: the launcher's own summary line, a directory listing of the
workspace copy, the findings response body, and the backend log from the launch line
onward.

## Decision 8 — this record takes `0076`; `P9-I`'s record becomes `0077`

`P9-I`'s row said it would author `0076`. This record takes that number, exactly as `0075`
took the number `P9-I`'s row previously named at `P9-F`'s close gate, and `P9-I` slides to
**`0077`**. Records are numbered in the order they are written; a fix authored today
cannot sit above a declaration not yet written, and the declaration will cite this record.

`PROGRESS.md`'s row for `P9-I` and `docs/plans/v1-slice/P9-I.md` are both updated. The
brief additionally carried a **stale** number — it still said `0075`, having never been
updated when `0075` itself was taken — so it is corrected once, to `0077`, rather than
twice.

**Three references in `0075` are left standing and are wrong.** Decision records are a
frozen surface: they are amended by later records, never edited. The three are:

- `0075` header, *"`P9-I`'s row is edited to author record **`0076`**"* (line 15)
- `0075` decision 8, *"`P9-I`'s record — now **`0076`** — must name them"* (line 271)
- `0075` "Not decided here", *"`P9-I` owns it and `0076` states it"* (line 299)

All three now resolve to `0077`. A reader who follows them lands here instead and finds
this paragraph, which is the intended behaviour of an append-only record set.

## Decision 9 — what `P9-H`'s drill still proves, and what `P9-I` must therefore say

`P9-H` drilled the product as it stood **before** this fix. `P9-H2` changes what
Add project copies and what the parser does when no project file is found. Neither touches
the generate, apply, serialization or diff path, so:

- Acceptance criterion 8's evidence — one hunk, GUIDs unchanged, no edit touching a CDATA
  delimiter, CRLF preserved, on a `frozen=True` backend — **stands unchanged** on
  `P9-H`'s drill.
- The ingest-and-naming leg of that drill is **superseded** by `P9-H2`'s re-drive, which
  runs on the rebuilt artifact.

`P9-I` states both, and cites both evidence files. It may not present `P9-H`'s drill as if
it had been run against the shipped artifact in its final form, and it may not quietly
drop `P9-H`'s drill either. `0074` decision 6's bar — no declaration over a partial
drill — is met by the pair, not by either alone.

## Consequences

- `CONTEXT.md`'s *"project — three different things wear this name"* entry shows
  `PlantLine_PLC` as sense 3's value without saying that in the shipped product the
  fallback always fires. After `P9-H2` the entry becomes true as written for the normal
  path, and it gains one sentence naming the fallback and its warning. `P9-H2` owns that
  edit.
- A workspace project added **before** the fix keeps its incomplete copy: `0058`
  decision 3 requirement 1 refuses to merge into or overwrite an existing project, and
  that refusal is correct and stays. Re-adding the project is the answer, and it costs the
  engineer nothing that a re-ingest does not already cost. No migration is written, and
  none is owed — v1.0 has not been released to anyone.
- The three senses of *project* survive. `0067` declined the rename and this record does
  not revisit it; what changes is that in the shipped product senses 2 and 3 stop being
  *silently* different for a reason nobody could see.

## Not decided here

- **Whether `frontend/**` unfreezes for gaps 8 and 18.** `0075` decision 8; still the
  operator's, and decision 3 above is deliberately too narrow to reach them.
- **Any migration of an existing workspace project.** See Consequences; the answer is
  re-add, and nothing automated is authorized.
- **Renaming any `project` field, or reconciling senses 1 and 3.** `0067` settled it and
  `0075` decision 1 declined the alias a second time.
- **Criteria 3 and 7's disposition.** `0074` decision 5; `P9-I` owns it and `0077` states
  it.
