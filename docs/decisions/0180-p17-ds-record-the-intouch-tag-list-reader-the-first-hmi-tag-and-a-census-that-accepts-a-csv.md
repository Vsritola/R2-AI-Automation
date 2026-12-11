# 0180 — `P17-D`'s record: the InTouch tag-list reader — the first `hmi_tag` — and a measuring tool whose census accepts a `.csv`

- **Status:** accepted
- **Date:** 2026-09-16
- **Block:** `P17-D`, lane `L2`, `attended`. It builds one reader, for the CSV file InTouch's
  DBDump utility exports, and fixes `backend/tools/measure_project.py`'s census, which `0179`
  F7 said would raise on the first collected ending that is not a container. **Not an envelope
  row:** no path, operation, schema or warning code reaches `contracts/` (brief F22,
  `git grep WARN_ -- contracts/` exit 1). **Not lane L1:** nothing under `backend/app/graph/`
  is in the block diff (E8).
- **Model:** Opus 5 (`claude-opus-5`). That was Q5's answer and `0175` decision 7's default.
  No frontier floor applies: the row touches no `run-block` section 5 surface.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-16 (Opus 5, solo), in
  five plain-language determinations. Q1 was put alone and first; Q2 to Q5 followed, about
  this row only. All five are binding, and **none was re-put**. The brief's thirteen derived
  determinations drew no objection before execution. One more question was put during
  execution, about the board row's proof pointer, and answered (decision 6).
- **Helpers:** none. The session prompt forbade them: *"Solo, no helpers: no subagents, no
  Workflow, no skill fan-out, even if ultracode is on"*. Ultracode was flagged on, and the
  prompt governed.
- **Executed in one session**, under `0176`'s LOCAL-ONLY pause: no push, no ledger entry, no
  CI watch.
- **Supersedes / amends:** **amends `0175` decision 8** — its row count, twenty-one at `0175`
  and twenty-three after `0179`, becomes **twenty-four**, because `P17-D2` was split from
  `P17-D` (decision 1). The Phase 17 header on the board was changed at authoring, in
  `e17bbee`. **Amends `0178` standing obligation 1** — the `quickscript` rule page, its
  default in `DEFAULT_RULE_SETS`, and being that page's first reader move from `P17-D` to
  `P17-D2`. `P17-E`, `P17-F` and `P17-G` keep their parts of that obligation unchanged.

## Context — measured at execution

- **The open commit was `e17bbee`** (`OPEN`, recorded before anything else), with `main`
  `ahead 13` of `origin/main` and a clean tree. `P17-D` was `todo` with `dep:P17-B,P17-C`;
  `P17-D2` was `todo, spec:-`. The highest record was `0179`, so this record is `0180`
  (F18). `board.ps1 -Check` passed at open.
- **`brief_check.py validate` passed** (24 facts, 12 exit criteria, 13 `write_set`, 63
  `forbidden`). **`precheck.py` read 24 OK, 0 DRIFT.** Each fact's output was then read
  against its own claim's numbers, because OK means *did not change*, not *is true* (`0179`
  decision 7). Every one agreed:
  - F1: one registration line, at 77 and 78.
  - F2: the pins at 111, 112 and 126.
  - F3: the count reads 5.
  - F9, F11, F14 and F22: each absence exits 1.
  - F12: the eight projects hold 0 CSVs, and the repository tracks three Scope CSVs.
  - F16: both counts read 0.
  - F18: `0179`.
  - F19: both counts read 1.
- **Byte counts before the first edit:**
  - `registry.py`: CR 0, LF 218.
  - `test_parser_registry.py`: CR 0, LF 247.
  - `measure_project.py`: CR 762, LF 762. The working copy is CRLF. The file carries no
    `-text` rule, so git stores it LF under `core.autocrlf=true`.
  - `CONTEXT.md`: CR 0, LF 208.
  - `PROGRESS.md`: CR 0, LF 2248.

  After:
  - `registry.py`: CR 0, LF 220.
  - `test_parser_registry.py`: CR 0, LF 252.
  - `measure_project.py`: CR 776, LF 776. The fix was applied at byte level, so every
    added line is CRLF.
  - `CONTEXT.md`: CR 0, LF 209.

  No file changed its endings.

## Decision 1 — Q1: split `P17-D` into two rows, tags first

**Answered at the authoring gate: *"Two rows, tags first (Recommended)"*.** Q1 was put alone and
first, because it changed which row every later answer applies to. It was put with an estimate
by parts of about 350k tokens for the whole row, against `0161` decision 18's 200k target and
300k ceiling.

**As applied**, at authoring in `e17bbee` and unchanged here:
- `P17-D` is the tag-list reader and the measuring-tool fix.
- `P17-D2` (`L2`, `dep:P17-B,P17-D`) carries:
  - the QuickScript parser;
  - the `quickscript` rule page and its default;
  - being that page's first reader;
  - what was measured for it.
- `P17-H` depends on both.
- The Phase 17 header reads twenty-four rows.

**Declined:** three rows now, scripts first, and one row as written.

## Decision 2 — Q2: a CSV that is not a tag list is skipped, with one note

**Answered: *"Skip it, note it (Recommended)"*.**

**As applied:** a file whose first non-blank row's first cell, stripped, does not begin with a
colon yields:
- zero nodes and zero edges;
- exactly one `WARN_INTOUCH_NOT_A_TAG_LIST` warning, with span `None` and stage `chunk_index`;
- result stage `chunk_index`.

An empty file is not a tag list. Through ingest, `warnings_for_project` returns that one note,
and a second ingest does not duplicate it: `index_file` wipes the file's warnings by path
(`0024` Q3), and the note names the parsed file itself (E4).

**Cost accepted:** one note per non-tag-list CSV on every load, and every such file is read in
full, because the content hash covers every byte.

## Decision 3 — Q3: a hand-written test file, plus a check-later note

**Answered: *"Hand-write it, plus a check-later note (Recommended)"*.**

**As applied:** `testdata/intouch/TagExport.csv` is written by hand, at byte level, with CRLF
endings:
- 542 bytes, 13 CR, 13 LF, 13 CRLF;
- `git check-attr text` reads `unset` under `testdata/** -text`;
- a `:mode=ask` row, then three sections (`:IODisc`, `:IOReal`, `:IOInt`) and nine tags;
- every section carries `Comment`, `AccessName` and `ItemName`, and `:IOReal` adds `EngUnits`;
- one quoted comment holds a comma.

`testdata/intouch/README.md` says the file is hand-written, names the web pages as unverified,
and points at the candidate. Nothing is vendored, so `THIRD-PARTY-NOTICES` is untouched. The
candidate note landed at authoring and is quoted below.

## Decision 4 — Q4: a tag's project is the loaded project folder

**Answered: *"The loaded project folder (Recommended)"*.**

**As applied:** every node the reader emits carries `project_root.name` when a root is
supplied, and the file's parent folder name when none is. The rule is the same for the file
node and the tag nodes.

`ingest_project` names the `files` row `project_dir.name` and hands `build_registry` the same
directory (F10), so through ingest `GraphNode.project` equals `files.project`. E4 asserts it,
including for a tag list one folder below the loaded folder (`projects/demo/hmi/`), whose tags
carry `demo`, not `hmi`.

**Binding on `P17-D2`:** the script reader follows the same rule. Its board row says so, as
written at authoring.

## Decision 5 — Q5: the executing model is Opus 5

**Answered: *"Opus 5 (Recommended)"*.** This session ran on Opus 5 (`claude-opus-5`), stated
before any work.

## Decision 6 — the proof pointer, put during execution: *"Point the row first (Recommended)"*

**The contradiction, measured before the evidence was assembled:**
- `Get-EvidenceFileName` in `scripts/close-block.lib.ps1` (line 304) reads the evidence
  file's name from a `proof:ev:<file>` pointer on the block's open row. With none, it falls
  back to `m2-<block>-close.txt`.
- `P17-D`'s row carried `proof:-`.
- Both the brief's Method 14 and the session prompt said *no status or proof field moves*.

Taken literally, the close would have written a second file, `m2-p17d-close.txt`, and ticked
the row to it, leaving the brief's `evidence` file `v2-p17d-intouch-tag-list.txt` outside the
board's proof. `P17-C` had set its own pointer before closing (`c9f1347` changed `proof:-` to
`proof:ev:v2-p17c-parser-registry.txt`, and the close `8a111d4` appended the SHA).

**Put to the operator** as a plain-language choice, and **answered *"Point the row first
(Recommended)"***. As applied: this block's pre-close commit sets `P17-D`'s proof field to
`ev:v2-p17d-intouch-tag-list.txt`, and nothing else in that field. `close-block.ps1` appends
its close stanza to that file and writes the SHA and the tick. Stated with the option: in the
gap between that commit and the close, `board.ps1 -Check` reports reverse drift for `P17-D` by
its own rule. **Declined:** leaving `proof:-` and letting the close write a second file, and
stopping before the commit. This amends the brief's Method 14 for this block only. E11 is
unaffected, because it constrains every *other* row's status and proof fields.

## The shape, as applied

```
backend/app/parsers/intouch_tags_parser.py
  WARN_INTOUCH_NOT_A_TAG_LIST, WARN_INTOUCH_ROW_OUTSIDE_SECTION, WARN_INTOUCH_ROW_MALFORMED,
  WARN_INTOUCH_DUPLICATE_TAG, WARN_INTOUCH_INTERNAL_ERROR
  class InTouchTagListParser
    __init__(self, project_root: Path | None = None)
    name "intouch_tags", version "1.0.0", suffixes (".csv",)
    can_parse(path) -> path.suffix.casefold() in self.suffixes   (reads nothing)
    parse(path) -> ParserResult                                  (only OSError from the read propagates)

backend/app/parsers/registry.py
  REGISTRATIONS = (
      ParserRegistration(StructuredTextParser, (".tcpou", ".tcdut", ".tcgvl")),
      ParserRegistration(InTouchTagListParser, (".csv",)),
  )
```

The registry diff against `OPEN` is exactly two added lines, the import and the registration
(E2).

## The five `WARN_INTOUCH_` codes

Recorded here, as `base.py` requires of an added code. Each matches `WARN_CODE_PATTERN`.

| Code | When | Stage and effect |
|---|---|---|
| `WARN_INTOUCH_NOT_A_TAG_LIST` | the first non-blank row's first cell does not begin with `:`, or the file has no non-blank row | span `None`, stage `chunk_index`; no node; any lossy-decode note already held is kept beside it |
| `WARN_INTOUCH_ROW_OUTSIDE_SECTION` | a tag row before any section header | non-degrading note, span the row; row skipped |
| `WARN_INTOUCH_ROW_MALFORMED` | an empty tag name beside a non-empty cell, or more cells than the section's columns | non-degrading note, span the row; row skipped |
| `WARN_INTOUCH_DUPLICATE_TAG` | a tag name already seen in this file once `hmi` case folding is applied | non-degrading note, span the repeat; names both line numbers; first kept |
| `WARN_INTOUCH_INTERNAL_ERROR` | any exception after the byte read | the only warning; one line, exception type and text; zero nodes; stage `chunk_index` |

None is on the wire, and none is in `contracts/` (F22).

## The thirteen determinations, as applied

1. **A `Parser`, registered like any other.** `isinstance(InTouchTagListParser(), Parser)` holds.
   The module is named `intouch_tags_parser.py`. The placeholder test is untouched, and the
   QuickScript placeholder still raises from all five members (E8, count 5).
2. **Decoding mirrors the ST ladder**, as a module-private `_decode_text`: `utf-8-sig`, then
   `cp1252`, then lossy `utf-8`. The lossy rung notes `WARN_ENCODING_REPLACED` and calls
   `fall_back_to_regex`, and the tags are still read. The parity test compares against
   `st_parser._decode_text`: the returned string on the `0x92` byte, and on four more probes
   the string, the warning codes and the stage.
3. **Recognition** is exactly as decision 2 states. It is decided at the first non-blank row,
   and the reader returns there if that row is not a colon row.
4. **The layout read:**
   - a `:mode=` row (stripped, case-folded) is ignored;
   - any other colon row opens a section, whose type is the text after the colon, stripped,
     and whose column names are the row's cells;
   - each following non-blank row is one tag, named by its stripped first cell;
   - blank rows (every cell empty after stripping) are skipped silently.

   The single-table layout warns `WARN_INTOUCH_ROW_OUTSIDE_SECTION` on every row and yields no
   tag, pinned by `test_the_single_table_layout_warns_on_every_row_and_yields_no_tag`.
5. **What a tag becomes.**
   - One `hmi_tag` node:
     - domain `hmi`;
     - `name` the tag name, and the id derived with `qualified_name` the tag name;
     - `file` the path in `as_posix()` form;
     - span from the record's first line to its last, `start_col` 0, `end_col` the last line's
       length without its ending;
     - `attrs` = `{"tag_type": ..., "fields": {...}}`.
   - One `file` node:
     - domain `hmi`;
     - id qualified by the file path, and `name` the file's name;
     - span `1:0` to `len(text.split("\n")):0`, the ST reader's plain-file form;
     - `attrs` = `{"tag_count": N}`.
   - One `declares` edge per tag, with confidence 1.0 and evidence the tag's span.

   No node carries `calls`, `reads` or `writes`. A tag list with no tags yields the file node
   alone. A CRLF file and its LF copy give identical spans.
6. **The project:** see decision 4.
7. **Refusals:** the three row codes are non-degrading `note`s at the tracker's stage. Each
   names the parsed file, so `index_file` wipes it on the next ingest.
8. **Never raises.** The body after the byte read and the content hash runs inside `except
   Exception`, with no suppression comment; ruff and mypy both pass. `OSError` from
   `read_bytes()` propagates, pinned by `test_an_unreadable_path_raises_oserror`.
9. **Registration and the pins.**
   - The census pin is renamed `test_the_registry_census_names_exactly_two_readers`: length 2,
     names `["intouch_tags", "st"]`, and its docstring names `P17-D2`, `P17-E`, `P17-F`,
     `P17-G` and `P17-Q` as the rows still to move it.
   - The collected-set pin is renamed
     `test_ingest_collects_exactly_the_container_endings_and_csv`: the containers casefolded
     plus `.csv`, with `.st` and `.exp` still absent.
   - Both were edited first and watched failing against the one-line table: `assert 1 == 2`,
     and `.csv` extra on the right. Both pass once the line is added.
10. **The measuring tool.**
    - `containers` is now the collected files whose ending is a container ending.
    - Directly after the three container lines, one line per other collected ending, in sorted
      order, reads `  <ending> (collected, not a container)`. The ending is the case-folded
      suffix.
    - `FILES_NOT_CONTAINERS` keeps its formula.

    The census test was watched failing first, with `KeyError: '.csv'` at
    `measure_project.py:366`.
11. **The test file:** see decision 3.
12. **The tests are new files:** `test_intouch_tags_parser.py` (21 cases),
    `test_ingest_intouch.py` (2) and `test_measure_project_census.py` (1).
13. **`CONTEXT.md`**: the container entry now says that `collect_source_files()` walks for the
    endings `backend/app/parsers/registry.py` registers, which since `P17-D` include `.csv`, an
    ending that is not a container. `SOURCE_SUFFIXES` stays the three container suffixes.
    Nothing else in the file moved (3 insertions, 2 deletions).

## Choices applied in flight, with what pins each

`V1_SLICE_MASTER_PLAN.md` section 6.4: each is reversible and adds no public contract.

1. **A row with fewer cells than columns maps only the cells present.** No empty value is
   invented. Pinned by `test_a_row_with_fewer_cells_maps_only_the_cells_present`.
2. **A `:mode=` row in the middle of a section neither opens nor closes it**, the literal
   reading of *ignored*. Pinned by `test_the_directive_row_is_ignored_and_does_not_close_a_section`.
3. **The row-level warnings carry the row's span.** The not-a-tag-list note's span is `None`, as
   the brief fixes. Pinned by the malformed, outside-section and duplicate cases.
4. **The project is `project_root.name`, not `project_root.resolve().name`.** The ST reader
   resolves, but ingest's `files` row uses the unresolved `.name` (F10), and a symlinked root
   would otherwise break Q4's equality. Pinned by
   `test_the_project_is_the_loaded_folder_when_a_root_is_supplied` and by E4.
5. **The duplicate key is `fold_identifier(name, Domain.HMI)`**, the same folding
   `derive_node_id` applies, so a refused repeat is exactly a node-id collision within the file.
   Pinned by the duplicate case, which also asserts that every node id in the result is
   distinct.
6. **The internal-error result carries only its own warning.** Warnings the tracker held
   before the exception are dropped, as the ST reader's arm drops them. Pinned by
   `test_garbage_bytes_never_raise_and_take_the_internal_error_arm`.
7. **The collected-set pin's last assertion is re-expressed.** It was *the TwinCAT reader's
   suffixes strictly contain the collection*, and is now *strictly contain the three
   containers*. Under the old table the two are the same assertion; with `.csv` collected, the
   old form would compare the TwinCAT reader with another reader's ending. Nothing is
   weakened.

## Mutation drills, as run

Each drill was run against the staged blobs and restored byte for byte. Every restored file
equalled its pre-drill bytes, and its `git hash-object` equalled the staged blob id, a check
that also holds for `measure_project.py`'s CRLF working copy.

| Drill | Test | Failed with |
|---|---|---|
| D1 the registration line removed | the census pin and the collected-set pin | both FAILED; the census pin with `assert 1 == 2` |
| D2 the colon recognition removed | the not-a-tag-list case | a file node where none was expected |
| D3 the not-a-tag-list note dropped | the not-a-tag-list case | `[] == ['WARN_INTOUCH_NOT_A_TAG_LIST']` |
| D4 the duplicate check removed | the duplicate case | `['Tank1', 'Pump', 'TANK1']` |
| D5 the project taken from the parent folder | the project case | `{'exports'} == {'LoadedFolder'}` |
| D6 spans made 0-based | the span case | `KeyError: 'FillValveOpen'` |
| D7 the census fix reverted | the census test | `KeyError: '.csv'` |
| D8 the `except Exception` arm removed | the garbage case | `_csv.Error: new-line character seen in unquoted field` |

All eight were caught, with 0 escaped or unrestored. **D6 is caught indirectly:** `Span`
refuses line 0 (`ge=1`), so a 0-based span sends the whole file to the internal-error arm, and
the span test then finds no tag. It is still caught, but not by a column comparison.

## The equivalence proof — E5

The digest script is `0179`'s, copied from `C:/Users/maddv/Projects/R2-AI-p17c-captures/`. Its
SHA-256 read `365902719e224d70272bb23111aaed32d0db7eb0bec3c55cc4997018c0488548`, the value
`0179` records. It was compiled with `.venv`'s interpreter (Python 3.11.15) and run twice:
- **base:** from a worktree detached at `e17bbee`, at `C:/Users/maddv/Projects/R2-AI-p17d-base`,
  outside the scratchpad because of `DEF-59`'s path length;
- **after:** from the working tree.

Both runs exited 0 with empty stderr.

The comparison, `CWD` and `TREE` aside: 98 lines each, with 8 SRCBYTES, 8 SUMMARY, 72 DIGEST
and 8 PARSER pairs, **0 differing**. Every PARSER line reads `st 1.2.0`, and **RESULT-E5
ALL-EQUAL**. With `CWD` and `TREE` removed, both outputs digest to
`f32647a80493239ad8cd29fd6fb96037c4c7e124447cd159af9344463e5c5e6c`, and the base output is
identical to `P17-C`'s own base capture (diff exit 0).

```
SUMMARY testdata/project/PlantLine collected=45 indexed=45 warnings=0 project=PlantLine
SUMMARY testdata/multiplc collected=6 indexed=6 warnings=0 project=multiplc
SUMMARY testdata/public/atlanta-office-demos collected=114 indexed=114 warnings=450 project=atlanta-office-demos
SUMMARY testdata/public/packml-plc-example collected=21 indexed=21 warnings=113 project=packml-plc-example
SUMMARY testdata/st collected=4 indexed=4 warnings=0 project=st
SUMMARY testdata/malformed collected=1 indexed=1 warnings=0 project=malformed
SUMMARY testdata/ambiguous collected=2 indexed=2 warnings=1 project=ambiguous
SUMMARY testdata/lossy collected=1 indexed=1 warnings=0 project=lossy
```

All 98 lines of both runs are in this block's evidence.

## What was read on the web — unverified

None of this can be re-derived from the repository. The authoring session read it on
2026-09-16 from secondary pages, and the reader's layout rests on it:

- **The tag list:**
  - DBDump writes the Tagname Dictionary to a comma-delimited CSV.
  - The first row is a directive whose first cell reads `:mode=...`.
  - Each tag type opens a section with a colon row naming the columns, and each following row
    is one tag, its name first.
  - `Comment`, `AccessName` and `ItemName` are reported columns, and no page read names
    `Group`.

  Fetched and read: Industrial Monitor Direct's *DB Dump* and *DBLoad* pages. Seen only as
  search-result summaries: WIN911's *InTouch Import* and an Awz Tech page. Two further pages
  refused the fetch (403).
- **The two disagreements:**
  - one source describes a single table with a `Type` column instead of per-type sections;
  - one says tag names are case-insensitive in older builds and case-sensitive from 2014.

  The frozen `hmi` folding policy is unchanged, and the check-later candidate carries both.
- **QuickScripts, for `P17-D2`:** the one text export found is WindowMaker's *File > Print* with
  *Send output to Text File*: one file for the whole application, with no import back. Its
  layout and file ending were not found.

This session met no real InTouch export, so there is nothing to record against the candidate.

## `P17-D2`'s row, as written at authoring (`e17bbee`)

> - [ ] P17-D2 | todo | L2 | dep:P17-B,P17-D | spec:- | proof:- | QuickScript parser -- hand-rolled regex/chunking, no grammar exists -- **split from `P17-D`** at its authoring gate, 2026-09-16 (*"Two rows, tags first (Recommended)"*). **First producer of `script`.** Adds `backend/prompts/rules/quickscript_wonderware.md` on `0178`'s shape and a default for `quickscript` in `DEFAULT_RULE_SETS`, and is the first reader of its own rule page (`0178`, moved here from `P17-D` by the split). Registers its reader with one line in `backend/app/parsers/registry.py` naming the endings it collects, and moves the registry census pin (`0179`) and the placeholder refusal test in `backend/tests/parsers/test_parser_registry.py`, which lists `QuickScriptParser` among four placeholders. **Bound by `P17-D`'s gate:** a script's project name is the loaded project folder's, the rule the tag-list reader follows, so scripts and tags loaded together share a name (*"The loaded project folder (Recommended)"*). **Measured at `P17-D`'s authoring and left to this row's own gate:** (1) *reader* of a rule page is defined nowhere -- `0178` Q7 declined appending the page to the generation prompt, the untrusted-content prompt surface under the evaluation-harness gate (`0031` D5, D6), and nothing else consumes a page; (2) the repository holds no QuickScript on disk, and the one text export found on the web is WindowMaker's Print with *Send output to Text File* -- one file for the whole application, no import back, layout and file ending not found; (3) the one page and the one default are pinned in `test_rule_library.py`, `test_rules_config_route.py` and `test_envelope_freeze.py`, and the frozen contract prose of `RulesConfigView` names the default *(st: st_twincat)*, prose no test compares; (4) about 290k tokens by parts before its reader is decided, so its gate re-checks its size against `0161` D18

**For `P17-D2`, which has no brief** (`0085` decision 3), this block measured two things.
Both are here and on no brief:
- The registry census pin that `P17-D2` moves is now named
  `test_the_registry_census_names_exactly_two_readers`, and asserts two readers.
- A QuickScript reader registered for a `.csv` ending would be refused by `build_registry`,
  because `.csv` is claimed.

## The candidate note, as written at authoring (`e17bbee`)

> - **Check the InTouch tag-list reader against a real InTouch export** -- `P17-D`'s authoring gate, 2026-09-16: the reader's test file is hand-written from web descriptions of the DBDump layout, because the repository holds no InTouch material and vendor demo applications are not assumed redistributable (the case `0093` decision 1 excluded for Beckhoff's samples). Operator's answer: *"Hand-write it, plus a check-later note (Recommended)"*. The input is a real export from an application the operator owns, holding nothing confidential. What it checks: column order, quoting, the opening `:mode=` row, and the two points the web sources disagree on -- per-type sections against one table with a `Type` column, and whether tag names are case-insensitive, which the frozen `hmi` folding policy assumes and one unverified page says stopped being true in 2014. [LIVE -- raised 2026-09-16 at `P17-D`'s authoring gate; no owner; recorded by `P17-D`'s record.]

## Forwards — true now, false later, named so they are not rediscovered

- **`backend/app/parsers/quickscript_parser.py`'s docstring** (*"Implementation lands in Wave 6,
  deliverable S2-5"*) and **`BLUEPRINT_V2_5.md` line 27** (*"`quickscript_parser.py` is a 42-line
  stub"*) both describe a stub. They stay true until `P17-D2`.
- **`ROADMAP.md`'s Phase 17 row count** now trails the board by three rows: `0179`'s
  `P17-P` and `P17-Q`, and this record's `P17-D2`. The roadmap is derivation-dated (`0077`), so
  this is named, not edited.
- **The frozen contract prose of `RulesConfigView`**
  (`contracts/schemas/RulesConfigView.schema.json`) names the one default *(st: st_twincat)*.
  It is `P17-D2`'s when a `quickscript` default lands.
- **`testdata/README.md`** lists each fixture folder and does not list `testdata/intouch/`. It
  was outside this block's `write_set`. The folder's own README describes it.
- **`measure_project.py`'s `SECONDS_PER_CONTAINER`** divides the ingest time by
  `files_indexed`, which since this row counts a collected tag list as well as the containers.
  The census counts containers only, but that one figure is per indexed file. Counting by
  reader stays undecided.
- **`backend/app/parsers/st_parser.py` line 870** still says `project_walk.py` is the only place
  in application code that passes the root. That has been stale since `0179`, and `st_parser.py`
  was forbidden again here.

## Not decided here

- **How `P17-D2` reads scripts, and what reads its rule page.** *Reader* of a page is defined
  nowhere (its row, item 1).
- **How `P17-H` binds a tag**, including whether it reads `ItemName`.
- **Whether `hmi` should stop folding case** if real exports prove case-sensitive.
- **Whether a CSV that is not a tag list should be read in full.** Today every byte is read and
  hashed, and CSV parsing stops at its first non-blank row.
- **Counting by reader in the measuring tool** (`0179`'s *Not decided here*, carried forward).

## Consequences

- `hmi_tag` now has a producer. Six of the seven kinds that had none at `4287409` still have
  none.
- A folder holding an InTouch tag list ingests it through `ingest_project` on the shipped table.
  **The installed product cannot bring one in yet**: the frozen launcher copies only the three
  TwinCAT types, and `P17-P` owns that.
- `P17-D2` is next among the reader rows that move the census pin. Its brief does not exist, so
  `0085` decision 2's context-reset precondition is **not** met: a fresh process starts it.
