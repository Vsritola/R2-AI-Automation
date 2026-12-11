# 0179 — `P17-C`'s record: the parser registry — one list of readers, dispatch by file ending, a loader that survives a reader's crash — and two new rows

- **Status:** accepted
- **Date:** 2026-09-16
- **Block:** `P17-C`, lane `L1`, `attended` — the dispatch seam `base.py`'s `Parser` docstring
  deferred (lines 172–174: *"A registry that dispatches across parsers is Wave 6's concern,
  once more than one parser exists to register"*) and `0175` decision 1 made Phase 17's first
  structural row. **Not an envelope row:** no path, operation, schema or warning code reaches
  `contracts/` (brief F12, `git grep WARN_ -- contracts/` exit 1).
- **Model:** Opus 5 (`claude-opus-5`) in both execution sessions — Q5's answer and `0175`
  decision 7's default. No frontier floor: the row touches no `run-block` section 5 surface.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-16 (Opus 5, solo), in
  five plain-language determinations Q1 to Q5, Q1 put twice; and once more in the first
  execution session, on how to split the block (decision 6). All binding; **none was
  re-put**. The brief's own derived determinations drew no objection before execution.
- **Helpers:** none in either execution session. This session's prompt forbade them —
  *"Solo, no helpers: no subagents, no Workflow, no skill fan-out, even if ultracode is on"*;
  ultracode was flagged on and the prompt governed. The brief records the first execution
  session as *"solo, with no helpers"*.
- **Executed in two sessions.** The first committed the code, `2fbf8d7`, and the hand-off, the
  brief's section *"Carried in from the first execution session"*, `aba26d1`. The second wrote
  this record, the board rows and the evidence, and closed. Both ran under `0176`'s LOCAL-ONLY
  pause: no push, no ledger entry, no CI watch.
- **Supersedes / amends:** **amends `0175` decision 1** — *"Four of Phase 17's rows are L1"*
  becomes **five**: `P17-Q` joins `P17-C`, `P17-H`, `P17-K` and `P17-M`. **Amends `0175`
  decision 8** — *"Phase 17, twenty-one rows"* becomes **twenty-three**: `P17-P` and `P17-Q`
  (decisions 1 and 4). **Amends `0010` decision 7** — its *"No parser registry is frozen: that
  is W6's concern, once more than one parser exists to register"* is discharged: the registry
  exists, and it is internal, not a frozen contract; and beside *"A parser that raises is a
  defect in that parser, not an expected path"*, which stands, the loader now also refuses to
  let one such defect fail a whole project (decision 3). **Supersedes `base.py` lines
  172–174's deferral** without editing it: `base.py` is the frozen parser contract and was
  forbidden to this row.

---

## Context — measured at execution

**The open.** The first session opened at `27eb731` (the brief's commit). `brief_check.py
validate` read VALID and `precheck.py` read 27 OK, 0 DRIFT; every load-bearing fact's output
was read against its claim's numbers. This session opened at `aba26d1`, `ahead 10`, clean,
with `git show --stat 2fbf8d7` listing exactly the four code files and `P17-C` still `todo`,
`proof:-`. It re-ran both tools: VALID, and **22 OK, 5 DRIFT** — F1 (the import is gone), F5
(`SOURCE_SUFFIXES` moved from line 59 to line 77, its six consumer lines unchanged), F8 (an
`except Exception` arm now exists at line 622), F10 (the reap calls are now lines 348/349 and
469/470) and F25 (the report lines moved to 620, 634 and 636). Each is this block's own commit,
and each `base:` column is the pre-block proof. The load-bearing F3, F4 and F6 read OK, and
their outputs match their claims' numbers. F19 put the highest record at `0178`, so this is
`0179`.

**Premise corrections made at authoring**, each measured before the question it bears on was
put, and restated so they are not rediscovered:

- the four placeholder readers declare all five protocol members and every member raises
  `NotImplementedError` (F3: 5 raises and 1 `def name` per file);
- `SOURCE_SUFFIXES` means *containers* to three consumers — SITL staging's deploy set,
  `measure_project.py`'s census and the frozen launcher's copy list (F5, F6);
- the TwinCAT reader already claims `.st` and `.exp` (F4);
- the installed product cannot bring a non-TwinCAT file in (F6);
- `P17-B`'s F18 was false (decision 7 below).

**Corrections found by this session's refutation read**, recorded here rather than patched
into a consumed brief:

1. **The brief's Q3 misquotes `0010` decision 7.** It gives *"a parser that raises is a defect
   in that parser, not an expected path for callers to handle"*. `0010` line 170 reads *"A
   parser that raises is a defect in that parser, not an expected path."* The substance is
   the same. This record quotes `0010`.
2. **F26 is narrower than the two frozen C# comments.** Both cite `project_walk.py:47` as the
   home of `SOURCE_SUFFIXES` (`MainWindow.xaml.cs` lines 497–498; `WorkspaceProjectsTests.cs`
   line 498). At `27eb731` line 47 held the reader import and `SOURCE_SUFFIXES` sat at line 59
   (F1's and F5's base outputs), so **that line cite was already stale before this row.** This
   row adds a second staleness: the test comment's trigger, *"If the walker's SOURCE_SUFFIXES
   ever changes"*, names a constant the walker no longer reads.
3. **Two "pinned by" claims in the hand-off are wider than their tests.** In-flight choice 2
   (an ending listed twice in one registration) has no test: a search of both new test files
   for a doubled ending exits 1. In-flight choice 3 (the table built *before the walk*) is
   pinned by `test_a_refused_table_fails_the_job_before_anything_is_read` only as *"a refused
   table fails the job and persists nothing"*. The test writes one file and cannot tell build
   before the walk from build after it; **the order rests on code position alone.** Both are
   recorded as applied below with that limit stated.
4. **The census pin's docstring commits `P17-Q` to adding a line.** It says each of `P17-D` to
   `P17-G` *and `P17-Q`* *"adds its own line to `REGISTRATIONS` and moves this pin"*. Q1's
   rider does not fix how `P17-Q` collects `.st`. Widening the TwinCAT reader's existing line
   would move the collected-set pin and leave the census at one reader. A second line naming
   the same reader is refused as *two readers sharing a name*. The committed code is
   unchanged, because no gate failed. `P17-Q`'s row is worded conditionally, and the question
   is listed under *Not decided here*.

---

## Decision 1 — Q1: the three TwinCAT types only; loose `.st` is a later 5.0.0 row

**Three separate things, never folded into one**, on `0030`'s precedent: its lines 10–13 record
answers that *"came back changed rather than chosen"*, and one answered against the executing
session's recommendation, *"on their merits, not as ratifications"*.

1. **The first answer.** The first put offered *"Only the three TwinCAT types
   (Recommended)"* against *"Also read loose .st and .exp"*. The second option's costs were
   stated as double-loading, two test projects changing size, and installed engineers still
   unable to bring the files in. **Answered: *"Also read loose .st and .exp"*.**
2. **The re-put.** Two costs had been understated, and both were measured before anything was
   written. A loose `.st` file would be **view-only**: apply writes only into files carrying a
   persisted line map, and only containers carry one (F15, `apply.py` line 283). And *"loads
   every block twice"* undersold the damage: a block present in a container **and** a loose
   copy makes every reference to it ambiguous, and an ambiguous reference emits **no edge**
   (F14, `builder.py` line 443). The question was re-put with both costs stated, and the
   operator was told their pick stood if they still wanted it. **Answered: *"Let's do the
   three twincat types, but for a later block in 5.0.0 we need to be able to view, edit and
   graph .st"*.**
3. **The rider**, binding, became row **`P17-Q`**: lane **L1**, because resolving a block
   present twice lives in `graph/builder.py`; **safety-critical**, because editing a loose
   `.st` file changes the apply/serialization gate — own record, `attended`, frontier floor.
   It carries the answer verbatim.

**Beside them, the split answer** — *"Split here (Recommended)"* — which is decision 6 and
bears on how this block ran, not on what it collects.

**As applied.** `REGISTRATIONS` registers `StructuredTextParser` for `.tcpou`, `.tcdut` and
`.tcgvl` only. The reader's own `suffixes` stays five, and `test_st_parser.py` is untouched.
Pinned by the **collected-set pin** `test_ingest_collects_exactly_the_container_endings` and by
`test_the_shipped_table_collects_the_containers_and_not_loose_st`, which ingests
`testdata/st`: four containers, no `Sample.st`. Drill D2, which adds `.st` to the TwinCAT line,
failed both and was caught.

## Decision 2 — Q2: one line in a single list

**Answered: *"One line in a single list (Recommended)"*.**

**As applied.** `REGISTRATIONS` in `backend/app/parsers/registry.py` names every reader ingest
uses, one `ParserRegistration` per reader. Each reader row adds its own line and moves the
**registry census pin**, `test_the_registry_census_names_exactly_one_reader`: exactly one
registration, reader names `["st"]`. Drill D1, a second registration, was caught. The cost
stated and accepted is that the four reader rows edit the same short list, one line each.
Declined: automatic discovery, because the installer packs only what an import reaches (F16:
`HIDDEN_IMPORTS` is ten `uvicorn` modules and nothing else); and listing all five modules now.
**A placeholder cannot be registered**: `test_a_placeholder_reader_is_refused` runs over all
four placeholder modules and asserts the refusal's cause is `NotImplementedError`.

## Decision 3 — Q3: a crashing reader costs its file, not the project

**Answered: *"Skip the file, warn, load the rest (Recommended)"*.**

**As applied.** In `ingest_project`'s per-file loop, after the existing `OSError` arm, an
`except Exception` arm records one `WARN_PARSER_RAISED` warning for the file, reports `skipped
NAME` and continues. `BaseException` subclasses outside `Exception` are not caught, so
cancellation still cancels. Pinned by `test_a_reader_that_raises_costs_its_file_not_the_project`
(watched failing first, decision 6), `test_cancellation_raised_by_a_reader_is_not_swallowed`
and `test_an_oserror_still_yields_the_unreadable_warning`. Drill D4, the arm removed, was
caught. **The duty stays the reader's** (`0010` D7): every reader row still proves its reader
never raises. The loader now also refuses to let one such defect take a whole project down.
Ruff runs its default rule set (F17), which has no broad-except rule, so the arm carries no
suppression comment.

**`WARN_PARSER_RAISED`, recorded as `base.py` lines 35–36 require of an added code** (*"every
added code must match `WARN_CODE_PATTERN` and be recorded in the owning wave's decision
entry"*):

- **Pattern.** It matches `^WARN_[A-Z0-9_]+$`, and `ParserWarning` validates that at
  construction, which the crash case exercises.
- **Declaration.** In `project_walk.py`, beside `WARN_WALK_PATH_UNREADABLE`; `ingest_project` is
  its only producer.
- **Fields.** `file` is the path in `as_posix()` form. `span` is `None`. `stage` is
  `DegradationStage.CHUNK_INDEX`, the ladder's floor, not a claim that chunking happened (the
  reading `_unreadable_warning`'s docstring gives).
- **Message.** One line: *"reader NAME VERSION raised and the file was skipped: TYPE: TEXT"*,
  with TEXT whitespace-collapsed.
- **The traceback** goes to the backend log (`_LOG.warning(..., exc_info=True)`), never to the
  store.
- **Reaping.** Each ingest reaps the code in both persistence paths (decision 5,
  determination 7).
- **Reach.** It reaches the findings list through `warnings_for_project`'s existing second arm
  (F11), with no read-path change. The crash case asserts it is returned with `span` `None`.
- **Wire.** No `WARN_` code appears under `contracts/` (F12).

## Decision 4 — Q4: a new row for bringing the new languages into the installed product

**Answered: *"A new row now, before the final drill (Recommended)"*.**

**As applied.** Row **`P17-P`**, lane L2, `dep:P17-C`, `spec:-`, placed after `P17-O` and
before the `P17-R*` rows. `P17-Y` gains it as a dependency. Its own gate decides how: reopen
the frozen launcher's copy list under a record (`0018`), or add an import step to the served
page (`backend/app/ui/`). It covers `P17-Q`'s loose `.st` files as well as the four new
languages. **Stated more exactly than the question put it:** the question said an installed
engineer *"still cannot bring"* these files in. The *product* cannot, but copying them into the
workspace folder by hand would reach ingest (F6). That is a workaround, not a product path, so
the answer's reasoning stands, and `P17-P`'s gate may weigh it. This block built nothing toward
it.

## Decision 5 — Q5: the executing model is Opus 5

**Answered: *"Opus 5 (Recommended)"*.** Fable 5.1 was put second, with its cost. Both
execution sessions ran on `claude-opus-5`. No gate failed before this record was written, so no
fix attempt was spent and *"recommend elevation to Fable 5"* was not reached. Preflight runs
after this record is committed, in the close. Its result is the close stanza's, not this
record's.

## Decision 6 — the split: *"Split here (Recommended)"*

The first execution session reached about 280k tokens with the code half done and this record
not yet written. The operator's prompt said to halt and split past 300k before the record.
Asked how, the operator answered ***"Split here (Recommended)"***: commit the finished code
locally (`2fbf8d7`, exactly the four code files, `staged-check` PASS on 4 paths), leave `P17-C`
`todo`, and let a fresh Opus 5 session write the record, the board rows and the evidence, then
close. The hand-off is the brief's last section (`aba26d1`).

**What the split costs the evidence, stated so no reader mistakes it:**

- **The watched-failing-first captures cannot be re-run.** They are intermediate states that no
  longer exist: before the guard, the crash case failed with `RuntimeError: reader fault`
  escaping; with the guard but before the reap calls, the two reaping cases failed (`2 == 1`,
  and the emptied tree kept its row). The evidence embeds them from
  `C:/Users/maddv/Projects/R2-AI-p17c-captures/`, labelled untracked and machine-local with
  their SHA-256. **Drills D4, D5a and D5b are the repeatable equivalent**: each removes the
  same code and is caught by the same test.
- **Every staged-set proof the brief writes against `git diff --cached`** (E2's walk, E6, E7,
  E9, `staged-check`) would pass vacuously over code that is already committed. The evidence
  runs each one as written **and** over the whole block (`27eb731` against this block's final
  index) and says which carries the proof.

---

## The shape, as applied

```
backend/app/parsers/registry.py                       (new)
  ParserFactory = Callable[[Path | None], Parser]
  @dataclass(frozen=True) class ParserRegistration: factory, suffixes
  REGISTRATIONS: Final = (ParserRegistration(StructuredTextParser, (".tcpou", ".tcdut", ".tcgvl")),)
  class ParserRegistryError(ValueError)
  collected_suffixes(registrations=REGISTRATIONS) -> frozenset[str]     builds no reader
  class ParserRegistry(by_suffix): suffixes; parser_for(path) -> Parser  case-folded; raises if unclaimed
  build_registry(project_root, registrations=REGISTRATIONS) -> ParserRegistry
    refuses, as ParserRegistryError naming the registration:
      reading name, version or suffixes raises (chained)   a registration naming no ending
      a malformed ending (^\.[a-z0-9]+$)                     an ending not among the reader's own suffixes
      an ending its can_parse refuses                       an ending already claimed
      two readers sharing a name

backend/app/graph/project_walk.py
  imports no reader module
  WARN_PARSER_RAISED = "WARN_PARSER_RAISED"
  walk_source_files(project_dir, *, registrations=REGISTRATIONS)
  collect_source_files(project_dir)                       signature unchanged (F9)
  ingest_project(store, project_dir, on_progress=None, *, registrations=REGISTRATIONS)
  SOURCE_SUFFIXES = (".TcPOU", ".TcDUT", ".TcGVL")        value, name and place unchanged; re-documented
  _SUFFIXES_FOLDED                                        removed (its only user was the walk)
```

## The brief's ten determinations, as applied

1. **The list lives in `backend/app/parsers/`**, so no reader row writes lane L1. No
   `parsers/` module imports the walker, builder, store or routes (F18, exit 1), so there is no
   cycle.
2. **The factory takes the walked root.** Pinned by
   `test_every_factory_receives_the_walked_root` and
   `test_the_shipped_reader_is_built_with_the_walked_root`.
3. **One table feeds both halves.** The walk collects `collected_suffixes(registrations)`, and
   the dispatch builds `build_registry(project_dir, registrations)`. `parser_for` raises rather
   than returning `None` (`test_parser_for_refuses_an_unclaimed_ending`). The lookup sits
   outside the `try`, so a registry fault fails the job. **No test drives an unclaimed
   collected file through ingest**, because one tuple feeding both halves makes that state
   unreachable. The fault path is pinned at `parser_for` itself.
4. **Validation is loud and happens at build.**
   - One test per refusal: `test_a_malformed_ending_is_refused`,
     `test_a_registration_naming_no_ending_is_refused`,
     `test_an_ending_the_reader_does_not_claim_is_refused`,
     `test_an_ending_the_readers_can_parse_refuses_is_refused`,
     `test_an_ending_claimed_by_two_registrations_is_refused`,
     `test_two_readers_sharing_a_name_are_refused` and `test_a_placeholder_reader_is_refused`.
   - `test_a_refusal_is_a_value_error`, and `test_the_shipped_table_builds`, which builds the
     shipped table with and without a root.
   - Drills D3a (the claimed-twice check disabled) and D3b (a shared ending in the shipped
     table) were both caught.
5. **`SOURCE_SUFFIXES` keeps its value, name and place** (line 77). Its comment now says it is
   the container endings, and that the walker collects what the registry claims. The
   collected-set pin compares the collection against it. `sitl/staging.py`,
   `measure_project.py` and the frozen launcher are untouched.
6. **The crash guard's warning** is as decision 3 records. Pinned by the crash case, which
   raises `RuntimeError("reader fault\non two lines")` and asserts four things:
   - one row, naming `projects/demo/boom.aaa`;
   - stage `chunk_index`;
   - `fake-a 0.1.0` and `RuntimeError: reader fault on two lines` in the message, with no
     newline;
   - the findings list returns it with `span` `None`.
7. **Reaping.** Both persistence paths call `reap_walk_warnings` for `WARN_PARSER_RAISED` beside
   the existing call; no store method was added (F10). Pinned by
   `test_a_second_ingest_leaves_exactly_one_raised_row` (`_persist`, drill D5a caught) and
   `test_a_tree_emptied_after_a_crash_sheds_its_raised_row` (`_persist_walk_only`, drill D5b
   caught). **Inherited and recorded, not fixed:** like the `OSError` arm, a skipped file keeps
   whatever a previous ingest indexed for it, and that ingest's per-file warnings.
8. **The reader's identity does not move.** No version bump (F23). Every `files` row in E5's
   eight projects reads `st 1.2.0`.
9. **Docstrings trued, nothing else.** `project_walk.py`'s module docstring, `SOURCE_SUFFIXES`'s
   comment, the walk's and `collect_source_files`' docstrings, the construction comment and the
   two persistence paths' reaping comments are trued. *"The ONLY place in application code that constructs a parser"* now describes
   `build_registry`, called once per ingest from `ingest_project`. `base.py` is not edited.
10. **Tests are new files.** They are `test_parser_registry.py` (24 tests) and
    `test_ingest_dispatch.py` (9). The dispatch cases drive `ingest_project` through
    `registrations` with fakes in `FakeParser`'s form. The only `monkeypatch` uses are `chdir`
    and the projects-root variable; the module table is never patched.

## The seven choices applied in flight, with what pins each

Each was reversible and added no public contract (`V1_SLICE_MASTER_PLAN.md` §6.4). Each was
made by the first execution session and is recorded here as applied.

1. **`build_registry` catches `Exception`**, not only `NotImplementedError`, at the one identity
   read, and chains it; the shape's refusal reads *"reading … raises"*. Pinned by
   `test_a_placeholder_reader_is_refused` over all four placeholder modules, which asserts the
   `__cause__`.
2. **An ending listed twice in ONE registration** is refused by the same `claimed_by` check as
   an ending claimed by two registrations. **No test pins the one-registration case** (Context,
   correction 3). Drill D3a disables the shared check and is caught by the two-registration
   test only.
3. **`build_registry` runs at the top of `ingest_project`, before the walk.** A refused table
   fails the job before anything is read. **The order rests on code position**:
   `test_a_refused_table_fails_the_job_before_anything_is_read` pins loud failure with no
   warning and no file row persisted, and cannot tell the order apart (correction 3).
4. **The exception text in the message is whitespace-collapsed**, keeping it on one line.
   Pinned by the crash case's `"RuntimeError: reader fault on two lines"` and no-newline
   assertions.
5. **`registry.py`'s docstring states only the measured `isinstance` fact.** On the 3.11 venv,
   `isinstance(CppParser(), Parser)` raised `NotImplementedError`; bare `python` (3.13) has no
   pydantic, so no other version was measured. Prose, so no test; this session re-measured it
   on 3.11.15, in the evidence.
6. **`project_walk.py`'s module docstring** carried two line cites that were already stale
   (`st_parser.py:807-808`, `store.py:311-325`); truing it replaced them with symbol names.
   Prose, so no test.
7. **The E5 baseline worktree is `C:/Users/maddv/Projects/R2-AI-p17c-base`** (detached at
   `27eb731`), not the scratchpad. From the scratchpad path, `atlanta-office-demos`' deepest
   file passed 260 characters and the script raised `FileNotFoundError` (the `DEF-59`
   trigger). This moves only where the worktree lives. It is pinned by the E5 runs' `TREE`
   lines in the evidence, and the worktree is removed after the evidence lands.

---

## The equivalence proof — E5, as run by this session

One scratch script (`e5_digests.py`, SHA-256
`365902719e224d70272bb23111aaed32d0db7eb0bec3c55cc4997018c0488548`) ingests eight committed test
projects into fresh stores. It prints a SHA-256 per project per table, over every row sorted,
with each column named `*_at` excluded: `created_at`, `updated_at`, `indexed_at`,
`computed_at`. It ran twice at this session's moment. The **baseline** ran from the base
worktree at `27eb731`, cwd and `PYTHONPATH` both the worktree, and its `TREE` line names the
worktree's `project_walk.py`. The **after** run came from the working tree at `aba26d1`, whose
code files equal their committed blobs, and its `TREE` line names the repository's.

**Every line but `CWD` and `TREE` is equal: 98 compared, 0 differing.** That covers 72 `DIGEST`
pairs (8 projects × 9 tables: the 8 schema tables plus `sqlite_sequence`), 8 `SRCBYTES`, 8
`SUMMARY` and 8 `PARSER` lines. **`aliases`, `node_scores` and `node_vectors` hold 0 rows in
every project in both runs, so their equality proves only that they are still empty.** The
after run's lines, verbatim:

```
SRCBYTES testdata/project/PlantLine files=47 sha256=a65f7adf007b7aec7d52d490fb92704864773a2e79e372c5c42d8187dd0b101f
SUMMARY testdata/project/PlantLine collected=45 indexed=45 warnings=0 project=PlantLine
DIGEST testdata/project/PlantLine aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine edges rows=112 excluded=- sha256=f97411f1420502ae6d638678b9bb8cff20b2293ca3b10097f9ea047ba463bdad
DIGEST testdata/project/PlantLine files rows=45 excluded=indexed_at sha256=f3a1a4ceaefe024d0557bc37663c9ae36d2af1a61adca7b6f061c9d473a2ed03
DIGEST testdata/project/PlantLine ingest_warnings rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/project/PlantLine nodes rows=95 excluded=- sha256=6cf4c0bf93db91372223fae14f29c2cd977323a1a3a09c8a6da7af81eafcd8cc
DIGEST testdata/project/PlantLine schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/project/PlantLine sqlite_sequence rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
PARSER testdata/project/PlantLine name=st version=1.2.0 files=45
SRCBYTES testdata/multiplc files=9 sha256=6877ec7db9a180b8a964843971a2ac52b86dcad22edc9ab611a155bd9afb303f
SUMMARY testdata/multiplc collected=6 indexed=6 warnings=0 project=multiplc
DIGEST testdata/multiplc aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc edges rows=9 excluded=- sha256=c6b64b388887514d56eef5643d9e3a43f7ed98773ec11bc1c9903e6adf93304a
DIGEST testdata/multiplc files rows=6 excluded=indexed_at sha256=c6e451a6541061c1ce8ae67da0356d776b70a22aff08d377df9d046316f68cf1
DIGEST testdata/multiplc ingest_warnings rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/multiplc nodes rows=10 excluded=- sha256=c8bf02811a4aca9bb277e5cb44e6804a305b2c942f8b30f30e6ed48c2fdeaba9
DIGEST testdata/multiplc schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/multiplc sqlite_sequence rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
PARSER testdata/multiplc name=st version=1.2.0 files=6
SRCBYTES testdata/public/atlanta-office-demos files=115 sha256=67cd90874c47a9fcd9a90fd3e75b3b7f014e69217b91f19a176429603a4e22b1
SUMMARY testdata/public/atlanta-office-demos collected=114 indexed=114 warnings=450 project=atlanta-office-demos
DIGEST testdata/public/atlanta-office-demos aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos edges rows=771 excluded=- sha256=5e9681df13ab7f99d16d50b61c11e80db5649c66b8ca28d052797d6d3534d624
DIGEST testdata/public/atlanta-office-demos files rows=114 excluded=indexed_at sha256=89c5d21eccad33b326a5568279d8ff299b95e57b36b997a23696ddc698dd69da
DIGEST testdata/public/atlanta-office-demos ingest_warnings rows=564 excluded=created_at sha256=baebcd88893d519dbe45cf8f88a3940ac262d17d61e4069024db3e5c15b78c57
DIGEST testdata/public/atlanta-office-demos node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/atlanta-office-demos nodes rows=642 excluded=- sha256=fc00e465bb7c5123a403e9ed884c953213517e464e5fa8bfbd19a43d33ee12f1
DIGEST testdata/public/atlanta-office-demos schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/public/atlanta-office-demos sqlite_sequence rows=1 excluded=- sha256=4e231d515a3d2b4b610d95adb46b83aefed864b8149b7e95b6c64d77c116aa16
PARSER testdata/public/atlanta-office-demos name=st version=1.2.0 files=114
SRCBYTES testdata/public/packml-plc-example files=22 sha256=33eae4c04fd24e01f56f601f6ef5c94d4f7819bf3e1cbd2ad73cd5671a192ca8
SUMMARY testdata/public/packml-plc-example collected=21 indexed=21 warnings=113 project=packml-plc-example
DIGEST testdata/public/packml-plc-example aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example edges rows=261 excluded=- sha256=957ff505486215c3e0d08944e76c7563840ddcd8a4b828ac31e3856939be8c7e
DIGEST testdata/public/packml-plc-example files rows=21 excluded=indexed_at sha256=7d139e5c163baa806ccd24836961d2cedf2a39e9f66e57949c3358dc2c4468a0
DIGEST testdata/public/packml-plc-example ingest_warnings rows=134 excluded=created_at sha256=25fd0035d78ad175bc3d2f1d4316112b604bf67a9e7208571caad9697e8d4462
DIGEST testdata/public/packml-plc-example node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/public/packml-plc-example nodes rows=169 excluded=- sha256=1bf6266d5dd4857e83c6d8a497bcb0d00861311b671316a16a2cc17729409098
DIGEST testdata/public/packml-plc-example schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/public/packml-plc-example sqlite_sequence rows=1 excluded=- sha256=a29d4d9367235781ac5b02f7693b6e8ffd88f29d56811d6bd58dd58304380a29
PARSER testdata/public/packml-plc-example name=st version=1.2.0 files=21
SRCBYTES testdata/st files=5 sha256=ae3683c0443a30c49a698ee6c3791c5f69b56e84a8f23acadc10a381d6f4d552
SUMMARY testdata/st collected=4 indexed=4 warnings=0 project=st
DIGEST testdata/st aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st edges rows=7 excluded=- sha256=7f79a3f4810d7155403a9bd3388773907a7a8243212c30ac63246a2f762ca48b
DIGEST testdata/st files rows=4 excluded=indexed_at sha256=53a9795fac33044ca6a813299c0a504a3445501634ac96a99582840fff1fbdde
DIGEST testdata/st ingest_warnings rows=4 excluded=created_at sha256=b739c4e075de1835ae25f4b419937ad4af07af6eabf39b8884e1cd57fd6707e9
DIGEST testdata/st node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/st nodes rows=11 excluded=- sha256=275e5b5a0498d80e6fd55070d18357a896649c561ac43c94ff1ffaab47ecfc54
DIGEST testdata/st schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/st sqlite_sequence rows=1 excluded=- sha256=393a3c2a8546a2d174959284a4d38159f6b3b03447193ea130222e59f34e8c2d
PARSER testdata/st name=st version=1.2.0 files=4
SRCBYTES testdata/malformed files=2 sha256=d201d6cc0b2e232c014c78525ce8939d1a2fcf9ebbfd8a5457571cd14797b8c5
SUMMARY testdata/malformed collected=1 indexed=1 warnings=0 project=malformed
DIGEST testdata/malformed aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed edges rows=1 excluded=- sha256=e8a728c30ca6c31bbb0dfb00e9b4a40661428b54a672bc3c3bcb9fe538c80d85
DIGEST testdata/malformed files rows=1 excluded=indexed_at sha256=d0770884de20866536450616e27e0c57743f5a9578b1edfa4ca49b820ae29486
DIGEST testdata/malformed ingest_warnings rows=3 excluded=created_at sha256=1f4b73f4cdc52bae62d1f153f0e22727040908d7601a9e71beea028df92d18bc
DIGEST testdata/malformed node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/malformed nodes rows=2 excluded=- sha256=616516c59ca150a203858cae190810db2302ceec8420ec5baf0902dcba03756c
DIGEST testdata/malformed schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/malformed sqlite_sequence rows=1 excluded=- sha256=4ff21ba131c7e2ce748e519904a236d029463549b2a3c4831230ecb29df5594b
PARSER testdata/malformed name=st version=1.2.0 files=1
SRCBYTES testdata/ambiguous files=2 sha256=69dfd73e6942bc51e64f54273502551c55fc99f80920de538f18e73b63d8e5a5
SUMMARY testdata/ambiguous collected=2 indexed=2 warnings=1 project=ambiguous
DIGEST testdata/ambiguous aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous edges rows=4 excluded=- sha256=d186213fb28ed61eabfa500e04c2de324d57d406d42ab7706d7940c5d02ac1d3
DIGEST testdata/ambiguous files rows=2 excluded=indexed_at sha256=a635cc2105564adc7cf0ed1bd0a727e7ca81dbdbd13bcc462dfc6c557ed70085
DIGEST testdata/ambiguous ingest_warnings rows=3 excluded=created_at sha256=c78883687a8e0f046955094662276d528be534861d334b8472ebdcf7a15e48b5
DIGEST testdata/ambiguous node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/ambiguous nodes rows=6 excluded=- sha256=6ea29bad4467656605aa0ffe88f03869b82f264587eb582a21e7d498628e2186
DIGEST testdata/ambiguous schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/ambiguous sqlite_sequence rows=1 excluded=- sha256=4ff21ba131c7e2ce748e519904a236d029463549b2a3c4831230ecb29df5594b
PARSER testdata/ambiguous name=st version=1.2.0 files=2
SRCBYTES testdata/lossy files=1 sha256=b81efdde8b282a4623c67ed190b6675fdfd8f281a46148cbc29a9da69c29e682
SUMMARY testdata/lossy collected=1 indexed=1 warnings=0 project=lossy
DIGEST testdata/lossy aliases rows=0 excluded=created_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy edges rows=1 excluded=- sha256=9d834498d83a6a6ea89c6aa664db3e5022277a63b9f84e27c8385b773cc2b103
DIGEST testdata/lossy files rows=1 excluded=indexed_at sha256=9302376b21d98450155a4b7d8659ef58a4616ef203a15d0e58b2b93c66b361e6
DIGEST testdata/lossy ingest_warnings rows=1 excluded=created_at sha256=85dc8fdcb59cab6aae50cdfcc29245c2cd23759bd66fa7633f2215cdaef6b2d5
DIGEST testdata/lossy node_scores rows=0 excluded=computed_at sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy node_vectors rows=0 excluded=- sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
DIGEST testdata/lossy nodes rows=2 excluded=- sha256=1453cedf7459b288e205b3a53b18d31bc242e1e1a08b231fc7e3c86669de5721
DIGEST testdata/lossy schema_meta rows=1 excluded=created_at,updated_at sha256=ff4b83cdfc5e277d988643b9935b1d3fe8292a650d2c1ae777f3b11ccf0ee06f
DIGEST testdata/lossy sqlite_sequence rows=1 excluded=- sha256=57404d0de0b985da97a386c2a7506776bc0fe43836f99b93999d242342158139
PARSER testdata/lossy name=st version=1.2.0 files=1
```

## The first session's measurements — these PRECEDED this session's re-runs

Real output, kept untracked in the captures folder (21 files plus `SHA256SUMS.txt`, all 21
verified OK by this session) and superseded as proof by this session's runs:

- **E5:** 72 pairs, all equal, every file row `st 1.2.0`. Its after run preceded that session's
  docstring-only refutation edits. This session's baseline and after outputs each equal that
  session's line for line, `CWD` and `TREE` aside.
- **Watched failing first:**
  - before the guard, the crash case run alone failed with `RuntimeError: reader fault`
    escaping `ingest_project`;
  - before the guard, the whole dispatch file failed 3 of 9 (the crash case and both reaping
    cases);
  - with the guard but not the reap calls, the two reaping cases failed and 7 passed.
- **Drills:** 8, all CAUGHT, each restored equal to its staged blob.
- **Tests:** the new tests passed, 33. E6's eleven suites passed, 171, before the docstring
  edits.
- **Linters:** the hand-off says `ruff check backend/` exited 0; the kept capture holds its
  output, which is empty, and not its exit code. `mypy` read *"no issues found in
  4 source files"*.
- **Full preflight was not run.**

This session re-ran, at its own moment: E5 (above), the 8 drills (all CAUGHT,
`escaped-or-unrestored=0`), E3 (24 passed), E4 (9 passed) and E6 (171 passed).

---

## The two rows, as written

- **`P17-P`** | todo | L2 | `dep:P17-C` | `spec:-` — bringing the new languages into the
  installed product (decision 4). Its text:
  - the launcher's copy list of three TwinCAT types is the only way into the workspace;
  - nothing under `backend/app` copies files;
  - the product cannot bring in the four new languages or `P17-Q`'s loose `.st`, short of
    copying by hand;
  - its gate chooses between reopening the launcher under a record and a served-page import
    step;
  - the operator's answer, verbatim.
- **`P17-Q`** | todo | **L1** | `dep:P17-C` | `spec:-` — loose `.st`: view, edit and graph it
  (decision 1's rider, verbatim). Its text names F14's lost edges and F15's missing line map,
  and says it collects `.st` through the registry. It moves the collected-set pin and, **if it
  adds a line**, the registry census pin (`0179`). **Safety-critical: own record, `attended`.**

`P17-Y`'s dependencies gain both, between `P17-O` and `P17-R1`. The Phase 17 header now reads
twenty-three rows, five of them lane L1, with `P17-Q` in the safety-critical list. `P17-D` to
`P17-G` each gain one sentence: the row registers its reader with one line in `registry.py`
and moves the registry census pin (`0179`); a row that is first to collect a non-TwinCAT
ending also owes F7's `KeyError`. `P17-D`'s sentence reads *"each reader it builds"*, because
that row names two readers (the QuickScript parser and the InTouch CSV tag dictionary reader). No status or
proof field of any other row moved; `P17-C`'s own proof field names its evidence file, for
`close-block.ps1` to complete.

## Decision 7 — `P17-B`'s F18 was false, and precheck could not see it

`P17-B`'s evidence records its F18 claim at line 275, that each placeholder parser has *"no
name, version or suffixes property (each count prints 0)"*. Directly beneath it, the live
output (lines 277–280) and the base output (lines 283–286) each print `:1` for all four
placeholder modules. **The count printed 1, not 0**: each placeholder declares all five
members, and each raises (F3). `precheck.py` reported that fact **OK**
because it compares the live output with the base output and never with the claim. **The
lesson, and the rule it gives every later block: precheck's OK means *did not change*, not
*is true*.** Each fact's output must be read against its claim's own numbers, as this block's
two sessions did. `P17-B`'s brief and evidence are closed and are not edited. This record is
the correction.

---

## Forwards — true now, false later, named so they are not rediscovered

- **F7, `backend/tools/measure_project.py` line 366** —
  `by_suffix[folded[path.suffix.casefold()]] += 1` raises `KeyError` on the first collected
  file whose ending is not a container ending. It is unreachable while the registry collects
  exactly the three containers. **Owed by the first reader row that collects a non-TwinCAT
  ending**, and each of `P17-D` to `P17-G`'s rows says so.
- **`CONTEXT.md` lines 99–101** — *"The three suffixes are `SOURCE_SUFFIXES` in
  `project_walk.py`, and `collect_source_files()` walks for exactly those."* It is still true
  in effect: the walk now collects what the registry claims, and that equals those three. **It
  becomes false at `P17-Q` or the first non-TwinCAT reader row**, whichever lands first.
  `CONTEXT.md` was forbidden to this row.
- **F26, the two frozen C# comments** — `frontend/AutomationAI/MainWindow.xaml.cs` lines 497–498
  and `frontend/AutomationAI.Tests/WorkspaceProjectsTests.cs` line 498. Their line cite has
  been stale since before this row (Context, correction 2). Since this row, the test comment's
  trigger names a constant the walker does not read. `frontend/**` is frozen (`0018`); `P17-P`
  is the row that may reopen the launcher.
- **`ROADMAP.md` line 53** — *"board Phase 17, twenty-one rows"* and *"Four rows are **lane
  L1**"*. Both are now two rows and one L1 row short. The roadmap's counts are
  derivation-dated (`0077`), so this is named, not edited.
- **`backend/app/parsers/st_parser.py` line 870** — *"`project_walk.py` is the only place in
  application code that passes it"* (the root). After this row, `build_registry` in
  `registry.py` passes it, called from `project_walk.py`'s `ingest_project`. `st_parser.py` was
  forbidden to this row, so the line stands stale.
- **The census pin's docstring** (`test_parser_registry.py` lines 6–7 and 102–105) names `P17-Q`
  as adding a line (correction 4). `P17-Q`'s gate decides; its brief corrects the docstring if
  it widens the TwinCAT line instead.

## Not decided here

- **How `P17-P` brings files in:** reopening the frozen launcher's copy list under a record, or
  an import step in the served page.
- **How `P17-Q` collects, disambiguates and edits loose `.st`:**
  - whether it adds its own line or widens the TwinCAT reader's — a second line naming reader
    `st` is refused, so its own line means a reader with its own name, and a new
    `parser_name` for those files;
  - how a block present in both a container and a loose copy resolves;
  - how a change is written back into a file with no persisted line map.

  Each is `P17-Q`'s, under its own record.
- **Whether `.exp` is ever collected.** Q1's first answer named `.st` and `.exp`; the rider
  names only `.st`.
- **Whether `measure_project.py` should count by reader** rather than by container ending,
  beyond F7's minimum.
- **Whether a file the guard skips should keep** the previous ingest's index and per-file
  warnings. Inherited from the `OSError` arm, recorded, not changed.
- **Whether the frozen C# comments are corrected**, which waits on `frontend/**` unfreezing.

## Consequences

- `P17-D`, `P17-E`, `P17-F` and `P17-G` switch their readers on in `backend/app/parsers/` and
  **never write lane L1**, the separation `0175` decision 1 was written to protect. A
  placeholder switched on by mistake is refused at every ingest, before anything is read.
- Lane L1 now holds five rows, strictly serial: `P17-C` (this), `P17-H`, `P17-K`, `P17-M` and
  `P17-Q`.
- `0085` decision 2's context-reset precondition is **not** met after this block: no later
  brief was authored here, so a fresh process, not a `/clear`, starts the next row.
