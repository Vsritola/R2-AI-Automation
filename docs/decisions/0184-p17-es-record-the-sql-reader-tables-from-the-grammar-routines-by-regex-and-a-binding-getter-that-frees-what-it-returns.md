# 0184 — `P17-E`'s record: the SQL reader — tables and columns from the grammar's tree, routines by regex — and a getter in the pinned binding that frees what it returns

- **Status:** accepted
- **Date:** 2026-09-18
- **Block:** `P17-E`, lane `L2`, `attended`. It builds one reader: SQL files, `.sql`, on the
  already-pinned `tree-sitter-sql` 0.3.11 — the first reader in `backend/app/parsers/` built on
  a grammar. It is the first producer of `db_table` and `db_column` from a grammar's tree, and
  of `db_routine` by regex where the grammar has no rule. **Not an envelope row:** nothing
  under `contracts/` moves; the three kinds were already declared (brief F21). **Not lane
  L1:** nothing under `backend/app/graph/` is in the block diff (brief E9).
- **Model:** Opus 5 (`claude-opus-5`) in the execution sessions — Q6's answer and `0175`
  decision 7's default. No frontier floor applies: the row touches no `run-block` section 5
  surface; the credential path Q3 made safety-critical is `P17-E3`'s. The brief was authored
  on Fable 5.1 (`claude-fable-5-1`), the operator's session choice.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-18, in six
  plain-language determinations Q1 to Q6 (decisions 1 to 6): Q1 to Q3 in one call, Q4 alone,
  Q5 and Q6 together. All six are binding and none was re-put at execution. Decision 7 is an
  in-flight finding under `V1_SLICE_MASTER_PLAN.md` section 6.4 — reversible, no public
  contract, pinned by a named test — and is not a determination.
- **Helpers:** none. The execution prompt forbade them — *"Fresh process, Opus 5, solo: no
  helpers and no Workflow, and ultracode does not override that"* — and ultracode was flagged
  on for the turn; the prompt governed.
- **Executed in two sessions**, split at the evidence as Q4 priced it. The first — this
  record's — ran `Method` 1 to 11's first half and committed the code, the fixtures, the board
  row and this record in one commit. The second assembles
  `docs/verification/evidence/v2-p17e-sql-reader.txt` and closes. Both run under `0176`'s
  LOCAL-ONLY pause: no push, no ledger entry, no CI watch. The block's opening commit is
  `OPEN=c85d8cfdc26e15afb064def3760d5750cc55a323`.
- **Supersedes / amends:** **discharges `0179` F7 for `.sql`** — the `KeyError` it forwarded
  to *"the first reader row that collects a non-TwinCAT ending"* had already gone at `P17-D`
  (`0180`); this row owes no fix, and the census case added here is the mechanical proof.
  **Amends `0177` standing obligation 2**, which named `P17-E` for four things: the
  `/config/mysql` page control, the read-only session enforcement, parameterised queries, and
  a re-check of its own size at its gate. The size re-check was discharged at this brief's
  authoring gate (Q4, the split); the other three now live on `P17-E3`'s row (Q3, Q5). **Amends
  `0178` standing obligation 1 as amended by `0181` decision 2**: the `sql` rule page and its
  default are `P17-E2`'s, not this row's (Q4); `P17-S` stays the reader of every page.

---

## Context — measured at execution

- **Precheck:** `brief_check.py validate` — `VALID`, 24 facts, 15 exits, 13 `write_set`
  entries, 72 `forbidden`. `precheck.py` — all 24 facts `OK` against `d5a68fa`, exit 0. Every
  fact's live output was read against its claim's own numbers: the stub 42 lines with five
  `NotImplementedError` and blob `a44aa30`; three registrations at 79-83; the three pins at
  116, 117 and 134 and `SqlParser` at 235; the grammar pins in all five dependency files and
  the lock counts 1 and 1; no `tree_sitter` under `backend/app` (exit 1); the census's
  `KeyError` count 0 (exit 1); the highest record `0183`.
- **The grammar, re-run live** from `.venv` with the brief's own probe, moved into a file (a
  probe holding backticked SQL is mangled in a `-c` string): `kinds 729 procedure-kind None`;
  `table` and `view` parse with no error; `proc`, `trigger`, `delimiter`, `use` and `lock`
  arrive as `ERROR`; `func` forms a `statement` holding an error; `cond` is `marginalia` then
  `ERROR`. Identical to F18. No drift.
- **The trial log** (`data/p17-r4-trials.log`, gitignored): 41 records, `"passed":false`
  count 0, exit 1 — the passing result. `P17-R4`'s trigger did not fire.

## Decision 1 — Q1: how a card attributes a prompt that changed under the same version

**Answered: *"Header field + v2.1 names (Recommended)"*.** Binding on **`P17-E2`**. As
applied there: `ScorecardHeader` gains one field, `rule_pages`, the ids and versions of the
pages rendered, written by the runner from the shipped defaults; `HARNESS_VERSION` stays 1
and the field defaults empty so the v1 cards still parse; only the generate arm builds that
header. The recordings go to `eval/transcripts-v2.1/` with cards `baseline-generate-st-v2.1`
and `golden-generate-st-v2.1`; `P17-F` and `P17-G` re-record as `v2.2` and `v2.3`. Priced at
the gate: 9 task runs, ceiling 27 model calls; the rendered prompt grows from 5,343 tokens to
about 7,000 on every generation request. **Nothing in this row moves a harness key**: no page
and no default changed, and E11's suites, the eval replay among them, passed unchanged:
321 tests.

## Decision 2 — Q2: the driver

**Answered: *"PyMySQL plus cryptography"*.** Binding on **`P17-E3`**: PyMySQL and
`cryptography`, exact pins in `backend/pyproject.toml` and both requirements lists, both
hashed locks regenerated with `0009`'s commands, the import proven in a throwaway venv, the
read-only proof carried by a recording fake driver because no MySQL server exists on this
machine; a live smoke is a standing obligation on that row, not its exit. **No dependency
file moves in this row** (E9).

## Decision 3 — Q3: is the credential path safety-critical

**Answered: *"Yes, the credential path is (Recommended)"*.** Binding on **`P17-E3`**, which
is safety-critical — own record, `attended`, frontier floor — and whose record examines how
the MySQL secret is loaded, held and sent. **This row is not safety-critical**: it reads bytes
from the workspace and writes graph rows through ingest; `backend/app/llm/` is `forbidden`
here and untouched (E9).

## Decision 4 — Q4: three rows

**Answered: *"Three rows (Recommended)"*.** As applied at the authoring commit `c85d8cf`:
`P17-E` is the reader alone; `P17-E2` the `sql_mysql` page, its default and the re-record;
`P17-E3` the introspection, the driver, the credential path and the page control. This row's
estimate, about 290k with the preamble split at the evidence, is the one this session ran
under.

## Decision 5 — Q5: the page control, re-put after the split

**Answered: *"With the introspection row, P17-E3 (Recommended)"*.** Binding on **`P17-E3`**.
`backend/app/ui/` is `forbidden` here and untouched (E9).

## Decision 6 — Q6: the executing model is Opus 5

**Answered: *"Opus 5 (Recommended)"*.** Applied: the execution session opened on
`claude-opus-5` and checked it before any read or edit. Fable 5 stays the recorded
escalation.

## Decision 7 — in flight: a `Point` is read by index, never through `.row` or `.column`

**Found by run 2** (the reader present, the registration line absent): the four modules'
run ended with a segmentation fault, exit 139. Run alone, the reader's module passed 19
tests and then died in the process's next file-system call, far from the defect.
**The cause, proven before the workaround:**

- bisected to the reader's fall-back loop over `ERROR` nodes, then to one accessor: over 40
  parses of `b"CREATE" * 50` (one `ERROR` node ending at column 300), reading
  `end_point.column` crashed 3 runs of 3, while reading `start_point.row` (value 0) and
  indexing both points passed 3 of 3;
- a reference count, read directly: the column value 300 held count 3; after one
  `point[1]` read, 3; **after one `point.column` read, 2**. The getter returns a reference it
  does not own, so every read lowers the count by one and the integer is freed while still
  in use. `end_byte` and `child_count` do not lose a count. Values the interpreter caches
  (up to 256) survive only because their counts are enormous — which is why `.row` looked
  safe on a short file and would not on one past line 256.

**Applied:** `_span` indexes the point (`start[0] + 1`, `start[1]`, ...). The values are the
ones the brief fixed — lines 1-based, columns 0-based byte offsets — only the accessor
differs. **Pinned by** `test_points_past_the_cached_integers_are_read_safely`: a table at line
301, column 300, and an `ERROR` region ending at column 360, parsed 25 times; read through the
getters it ends the process. Reversible, no public contract, not a safety-critical surface —
section 6.4's latitude. **Forward:** `P17-F` (C++) and `P17-G` (C#) read the same binding,
`tree-sitter` 0.26.0; their briefs do not exist, so this record carries it (`0085` decision
3), and a grammar consumer that reads `.row` or `.column` is the defect.

---

## The shape, as applied

`backend/app/parsers/sql_parser.py`, the stub rewritten in place — blob `53aa786f203c`.
Module level: `import tree_sitter_sql`; `from tree_sitter import Language, Node, Parser`
(`Node` for annotations, beside the brief's two); `_LANGUAGE: Final =
Language(tree_sitter_sql.language())`, built once; a `Parser` per `parse` call.

- `SqlParser(project_root=None)`; `name` `sql`, `version` `1.0.0`, `suffixes` `(".sql",)`;
  `can_parse` folds case and reads nothing; `parse` lets only the `OSError` from reading the
  bytes propagate.
- **Not SQL** — zero bytes, a NUL byte, or a tree holding no `statement` and no `ERROR` node
  anywhere: no node, one `WARN_SQL_NOT_SQL` at `chunk_index`.
- **Decode** — `utf-8-sig`, so a BOM is allowed without a note; a decode error adds one
  `WARN_SQL_LOSSY_DECODE` and the walk goes on over the bytes; names are decoded with
  replacement. The grammar parses the bytes, BOM included — measured: a BOM file parses with
  no error, so nothing is stripped.
- **The ladder** — every `ERROR` node at any depth is one `fall_back_to_regex`, the reason
  naming the region's line and its first word, recorded before any harvest, so every
  later note carries the lowered stage.
- **The walk** — the root's children once, in file order: a `statement` is harvested by its
  first named child's kind (`create_table`, `create_view`, `create_function`); a top-level
  `ERROR` region is searched with the routine regex. Any other statement adds nothing.
- **Nodes** — `domain` `sql`; `project` the root's name or the file's parent folder (`0180`
  Q4); `file` `path.as_posix()`; names unquoted; a qualified name `schema.table`,
  `schema.table.column`, `schema.routine` when a qualifier is present. A table's attrs:
  `object` `table`, `schema`, `column_count`, `if_not_exists`; a column's: `table` (the
  table's qualified name), `data_type` (the type node's text), `nullable` (`false` for
  `NOT NULL`, else `null`), `position` (1-based); a view's: `object` `view`, `schema`; a
  routine's: `routine_type`, `source` (`grammar` or `regex`). One `file` node, attrs
  `statement_count` (top-level statements) and `error_region_count` (`ERROR` nodes at any
  depth), declares every table, view and routine; a table declares its columns.
- **The internal-error arm** — anything raised after the byte read returns the file node
  alone, its two counts `null` because the walk did not finish, with one
  `WARN_SQL_INTERNAL_ERROR` at `chunk_index` naming the exception's type. The QuickScript and
  InTouch arms return no node; the brief fixed *"the file node alone"* for this one.

`backend/app/parsers/registry.py` — blob `20413c7daaa9`: one import in the alphabetical
block, one line last in `REGISTRATIONS`, `ParserRegistration(SqlParser, (".sql",))`, and the
docstring's *"three Wave 6 modules"* trued to *"two"*.

The tests: `backend/tests/parsers/test_sql_parser.py` (new, 21 test functions, 22 cases) —
blob
`f4172ab1e537`; `backend/tests/test_ingest_sql.py` (new, 2 tests) — blob
`efc1a6780bea`; `backend/tests/parsers/test_parser_registry.py` — blob
`231564d52142`; `backend/tests/test_measure_project_census.py` (one case added,
now 2) — blob `08f9ce998b12`.

The fixtures, `testdata/sql/`, hand-written, `testdata/** -text`:

| File | Endings, byte-counted | Blob |
|---|---|---|
| `schema.sql` | 868 bytes, CR 27, LF 27 (CRLF) | `8184aea50ff0` |
| `routines.sql` | 686 bytes, CR 0, LF 27 (LF) | `6830404f4dc3` |
| `dump_header.sql` | 781 bytes, CR 28, LF 28 (CRLF) | `0691c1093bac` |
| `not_sql.sql` | 23 bytes, one NUL | `607d4573f327` |
| `empty.sql` | 0 bytes | `e69de29bb2d1` |
| `README.md` | 35 lines, LF | `cbd71053eccb` |

## The four `WARN_SQL_` codes

Recorded here, as `base.py` requires of an added code. Each matches `WARN_CODE_PATTERN`
(`^WARN_[A-Z0-9_]+$`). None is on the wire, and none is in `contracts/`.

| Code | When | Stage and effect |
|---|---|---|
| `WARN_SQL_NOT_SQL` | zero bytes, a NUL byte, or a parse holding no statement and no `ERROR` region | span `None`, stage `chunk_index`; no node |
| `WARN_SQL_LOSSY_DECODE` | the bytes are not valid UTF-8; names decoded with replacement | non-degrading note, span `None`; the walk continues |
| `WARN_SQL_ROUTINE_BY_REGEX` | each routine-regex hit in a top-level `ERROR` region; a hit on a routine already read in the file adds the note and no node | non-degrading note, span from `CREATE` to the end of the name; the region's own `WARN_FALLBACK_REGEX` already lowered the stage |
| `WARN_SQL_INTERNAL_ERROR` | anything raised after the byte read | stage `chunk_index`; the file node alone; one line naming the exception type |

## The grammar's coverage — measured at authoring, re-run at execution

`tree-sitter-sql` 0.3.11 on `tree-sitter` 0.26.0: 729 node kinds, no `create_procedure`.

| Input | Authoring (F18) | Execution, 2026-09-18 |
|---|---|---|
| MySQL `CREATE TABLE` (backticks, `AUTO_INCREMENT`, `COMMENT`, `PRIMARY KEY`, `KEY`, `ENGINE`, `CHARSET`) | clean | clean |
| `CREATE VIEW` | clean | clean |
| `CREATE PROCEDURE`, `CREATE TRIGGER`, `DELIMITER` lines, `USE`, `LOCK TABLES` | `ERROR` | `ERROR` |
| MySQL `CREATE FUNCTION ... DETERMINISTIC` | a `create_function` holding an `ERROR` | the same |
| `/*!40101 ... */;` | the semicolon an `ERROR` | `marginalia` then `ERROR` |

Measured on the fixtures at execution: `schema.sql` no `ERROR`; `routines.sql` five `ERROR`
nodes, three top-level (lines 3-18, 18, 19-27), the three `CREATE` lines before the trigger
inside the first and the trigger inside the third, and the `BEGIN ... END` bodies as
top-level `block` nodes; `dump_header.sql` three, at lines 6, 25 and 28, the `CREATE TABLE`
between them a clean statement. A three-part name parses as `database`, `schema` and `name`
fields; the qualifier is the first two joined by a dot.

## The choices applied in flight, with what pins each

1. **The fixtures were written before run 1** (`Method` 4 lists them after the reader), so no
   run-1 failure is a missing file. Pinned by the run captures themselves.
2. **A second statement naming a table already read in the file is skipped whole**, columns
   included — the first is kept, as the InTouch reader keeps its first tag, and with no
   warning because no fifth code may be added. Pinned by
   `test_two_tables_differing_only_in_case_are_one_node`.
3. **The routine regex's name is two groups** (first identifier, optional second), not one
   dotted group, so a backticked name holding a dot is not split. The same language as the
   brief's pattern. Pinned by
   `test_a_schema_qualified_routine_found_by_regex_keeps_its_schema` (`` `plant`.`sp.dotted` ``
   is schema `plant`, name `sp.dotted`), added by the refutation read below.
4. **A routine's span runs from `CREATE` to the end of its name**; its start line is the
   `CREATE` line the brief fixed. Pinned by the routine test's start lines 5, 10, 15, 21.
5. **A view's attrs are `object` and `schema` only**: a view has columns this row does not
   read, so a `column_count` of 0 would be false. Pinned by the schema test.
6. **The internal-error arm's two file-node counts are `null`.** Pinned by
   `test_a_walker_that_raises_takes_the_internal_error_arm`.
7. **The two moved pins were renamed with their counts**:
   `test_the_registry_census_names_exactly_four_readers` and
   `test_ingest_collects_exactly_the_container_csv_script_and_sql_endings`, and the module
   docstring names them so.
8. **Decision 7**, the point accessor.

## The pins, watched failing

Captured to the session's scratchpad and carried to the evidence by digest.

- **Run 1** — the registration line added, the stub unchanged. The first attempt aborted at
  collection: `test_sql_parser.py` cannot import the four codes from a stub that has none.
  Re-run with `--continue-on-collection-errors`: **8 failed, 18 passed, 1 error**. The census
  pin, the shipped-table build, the walked-root build, the unclaimed-ending refusal, both
  ingest tests and both census cases failed. **The exception differs from the brief's
  prediction:** `TypeError: SqlParser() takes no arguments` at the registry's
  `factory(project_root)` call, not a placeholder `ParserRegistryError` — the stub had no
  factory-form constructor, so the refusal was never reached. **The collected-set pin passed
  in run 1**: `collected_suffixes()` reads the table, not the built registry. It failed in
  run 2.
- **Run 2** — the reader present, the line absent. The first attempt ended in the
  segmentation fault of decision 7. After the fix: **5 failed, 42 passed** — the census pin
  (`assert 3 == 4`), the collected-set pin (`.sql` missing), both ingest tests (`(0, 0) ==
  (5, 5)` and `(1, 1) == (6, 6)`) and the `.sql` census case; every one of the reader's own
  pins passed.
- **The placeholder list** — the reader present and `SqlParser` put back in `_PLACEHOLDERS`
  for one run: `test_a_placeholder_reader_is_refused[SqlParser]` failed; the file was
  restored with `git hash-object` equal before and after.
- **Run 3** — everything present: **47 passed**. `mypy backend/` ran first: `Success: no
  issues found in 222 source files`, exit 0.

## The refutation read — before the drills, and what it changed

The module, the four test modules, both READMEs, the board row and this record were read
against the sources each names, before any drill, so the drills ran on the blobs that ship.
It changed:

- **the module's prose**, four places: *"parses MySQL's `CREATE TABLE` forms"* narrowed to
  the forms measured; *"each hit is one `db_routine`"* corrected — a hit on a routine already
  read adds its note and no node; *"a file it read whole"* restated as a file holding no
  `ERROR` node, since a lossy file with none is `structured`; *"adds nothing"* corrected to
  *"adds no node"*. The parameter of the three harvesters and of `_object_name`, named
  `statement` while it receives the `create_*` node, was renamed `created`;
- **`testdata/README.md`'s new line** said *"three read by the grammar"*; `routines.sql`'s
  routines come by regex, so the line now names what the five files are;
- **`testdata/sql/README.md`** said the grammar leaves *"the semicolon after the first
  conditional comment"* as a region; the region runs from that semicolon through the second
  comment and its semicolon;
- **a node the tests passed without**: no test reached the routine regex's schema group; one
  was added (choice 3). The reader's module is 22 cases from then on; run 3's capture, 47,
  predates it;
- **this record**: `0177` standing obligation 2 has four parts, not the brief's three — the
  fourth, the size re-check, was discharged by Q4; decision 7's account of which reads
  passed; E11's count, which is the whole set and not the replay alone; the codes table's
  routine row.

## Mutation drills

Each run against the staged blob of the file it mutates, over the four modules the pins live
in; each restored from the bytes read before the mutation, with `git hash-object` equal to
the staged id afterwards. Captures carried to the evidence by digest.

| # | Mutation | File | Caught by | Result |
|---|---|---|---|---|
| 1 | `TRIGGER` dropped from the routine regex | `sql_parser.py` | the routines pin; both ingest tests (four routines counted) | 3 failed, 45 passed |
| 2 | the table-to-column `declares` edge dropped | `sql_parser.py` | the schema pin and the dump-header pin (`declared(...)`) | 2 failed, 46 passed |
| 3 | the registration line removed | `registry.py` | the census pin, the collected-set pin, both ingest tests, the `.sql` census case | 5 failed, 43 passed |
| 4 | identifier unquoting dropped | `sql_parser.py` | the no-backtick pin, the double-quote pin, and eight more that compare names | 10 failed, 38 passed |
| 5 | the `ERROR` fall-back removed, so the stage stays `structured` | `sql_parser.py` | the stage pins on `routines.sql`, `dump_header.sql` and the grammar function, the far-points pin, the stage map through ingest | 5 failed, 43 passed |

**The first attempt at the drills crashed before its first restore**: the drill script
could not start the interpreter by its relative path, after writing drill 1's mutation. The
module was restored from the staged blob (`git show :backend/app/parsers/sql_parser.py`,
20,862 bytes, CR 0, LF 606), `git hash-object` read equal to the staged id `53aa786f203c`,
and the script was rerun from the start with `sys.executable` and a `finally` around each
restore. No drill result comes from the crashed attempt.

## Forwards — true now, false later, named so they are not rediscovered

- **The bundle's collection of the grammar** (brief F17). `installer/build_backend.py` names
  ten `uvicorn` modules as hidden imports and nothing else; `tree_sitter` is absent from it.
  PyInstaller follows module-level imports, so `tree_sitter_sql` should reach the bundle by
  construction, but no gate builds the bundle. **The proof that the installed backend loads
  the grammar is owed by `P17-P` or `P17-Y`.**
- **`Point.row` and `Point.column`** in `tree-sitter` 0.26.0 (decision 7) — owed attention by
  `P17-F` and `P17-G`, the next grammar consumers.
- **`testdata/README.md` names `mysql/: MySQL DDL and script fixtures.`**, a directory that
  does not exist; the brief allowed one added line and nothing else, so the stale line stands
  beside the new `sql/` line.
- **`CONTEXT.md` 99-102 was trued here** (F11): it now names `.csv`, `.vbi`, `.vi` and `.sql`
  as the collected endings that are not containers. A row that collects another ending owes
  the same sentence.

## Not decided here

- **`ALTER TABLE ... ADD COLUMN`** — no node: its table may live in another file, and a node
  id is per file.
- **References from a routine body or a query to a table** (`reads` / `writes` edges), and
  from a script's string literal to a table (`P17-H`).
- **The `.ddl` and `.mysql` endings.**
- **Whether a view's columns are read from its query.**
- **Cross-file table identity** — the same table created in two files is two nodes.
- **`MISSING` nodes** — a token the grammar inserted is not an `ERROR` node and lowers
  nothing; only `ERROR` nodes are counted, as the brief fixed.
- **Statements below the top level** — a `CREATE TABLE` inside a `BEGIN ... END` block, or a
  routine whose `ERROR` region is nested inside a statement, is not harvested.
- **A comment inside an `ERROR` region** is searched by the routine regex with the rest of
  the region's text.

## Consequences

- `db_table`, `db_column` and `db_routine` now have a producer, in domain `sql`.
- A `.sql` file in a walked folder is ingested through `ingest_project` on the shipped table;
  a file the grammar only partly read says so in its warnings and its stage. **The installed
  product cannot bring one in yet** (`P17-P`), and nothing links a script to a table yet
  (`P17-H`).
- `P17-E2` and `P17-E3` are `spec:-`; `0085` decision 2's context-reset precondition is
  **not** met after this block: a fresh process authors the next row.
