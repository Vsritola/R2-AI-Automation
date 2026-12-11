# 0190 -- P17-G's record: the C# reader -- type declarations and members with bodies from the grammar's tree, every string literal kept on its node, no call edge

- **Status:** accepted, LOCAL-ONLY (`0176`): no push, no CI run.
- **Date:** authored 2026-09-20 (the brief and its gate, four commits `cf1d533` ..
  `7d87da3`); executed 2026-09-20/21 in two sessions split at the evidence.
- **Block:** `P17-G`, lane L2, `dep:P17-B,P17-C`; brief `docs/plans/v2/P17-G.md`, blob
  `a140528` at `7d87da3` (`OPEN=7d87da366a342e3a95485dc995f2b1b8e001e335`).
- **Model:** Fable 5.1 (`claude-fable-5-1`) for the authoring and for both execution
  sessions, checked before any read and named in each session's first line (Q4).
- **Solo:** no helper agent and no Workflow in any of the three sessions; the operator's
  instruction in terms, and ultracode's standing directive did not override it.
- **Evidence:** `docs/verification/evidence/v2-p17g-csharp-reader.txt`, written by session 2
  (Method 11's second half); `P17-G`'s board row points at it from session 1's commit with
  no SHA (`0180` D6). SHA-256 over the evidence file's staged blob at session 2's commit
  (`0060`): `c1eacf272fb534d51bbaab1b3b0b76cfe6a343393b31dab86c1978293ea75424`, reproducible as
  `git show <session 2's commit>:docs/verification/evidence/v2-p17g-csharp-reader.txt | sha256sum`,
  where session 2's commit is the one whose subject begins `P17-G: session 2`; the close
  appends its stanza to the file after that commit, so the blob at the close commit differs.

## Context

`0175` D1 put C# in 5.0.0 on the strength of the already-pinned `tree-sitter-c-sharp`
0.23.5; this row is where that grammar first parses a file. `backend/app/parsers/csharp_parser.py`
was the last Wave 6 stub in the tree -- 42 CRLF lines, five members each raising
`NotImplementedError`, blob `470bb52` -- and two tests leaned on it being a stub: the
placeholder refusal in `test_parser_registry.py` and the refused-table test in
`test_ingest_dispatch.py` (`0188` D11's forward). `P17-H`'s `sql_touches` needs the text of
every string literal in the C# code. The brief fixed the shape at its gate (five answers,
below) so that nothing was decided in flight beyond decision 7's reversible choices.

## Decision 1 -- Q1: two rows, reader first

**Answered at the authoring gate, 2026-09-20: *"Two rows, reader first (Recommended)"*.**
As put: *"P17-G becomes the C# reader alone: the reader, its registration line, the census
pin, the two placeholder tests re-pointed, a .cs census case, fixtures and tests. About 290k
tokens in two sessions split at the evidence file, the same shape and number as P17-F. A
new row P17-G2 (lane L3, deps P17-G and P17-S) takes the page, its default and the v2.3
re-record, about 300k for its first session and 150k for its close session, with its own
authoring gate for the vendor token, safety-critical status and model, as P17-F2 was."*
**Declined:** *"One row, split across sessions"* (about 590k).

**As applied.** This row is the reader alone, split at the evidence. `P17-G2` sits on the
board since the gate's commit (`L3`, `dep:P17-G,P17-S`, `spec:-`, `PROGRESS.md` line 563);
its own gate puts the vendor token, the safety-critical status and the model, none inherited
from `P17-F2` (`0188` D6's precedent). `0189`'s two forwards to `P17-G` -- the v2.3
re-record and the `claude auth status` check before the live run -- are `P17-G2`'s. `P17-H`
waits on this row, not on the page. `backend/prompts/` and `rule_library.py` were forbidden
and did not move; the comment at `rule_library.py` line 111 that names `P17-G` for the
`csharp` default is `P17-G2`'s to true (Forwards).

## Decision 2 -- Q2: the literals stay on the node

**Answered: *"Save them on the graph node (Recommended)"*.** As put: *"Each string literal is
written into a string_literals attribute on the innermost enclosing node (the method, else
the class, else the file node): its kind (plain, verbatim @"...", interpolated $"...", raw
"""..."""), its exact source text as written, and its start and end line. ... P17-H reads
the store and never re-parses a file; the shape is pinned by a test in P17-G."*
**Declined:** *"P17-H re-reads the files"*.

**As applied.** The facet under *The facet* below, key by key; present on every node the
reader emits; pinned by the eight `literal` tests in `test_csharp_parser.py` (E16) and by
the round trip through `attrs_json` in `test_ingest_csharp.py` (E7, F26: no new column, no
store method); drilled by drill 2. The key is `string_literals` and never `calls`, `reads`
or `writes` (F25; E2's grep exits 1).

## Decision 3 -- Q3: the endings -- `.cs`, and `.csx` later

**Answered: *"Let's do 1 but .csx needs to be added later"*** -- option 1 as put: *".cs only
(Recommended) -- The C# source ending and nothing else."* **Declined:** *".cs and .csx"* for
now.

**As applied.** `_SUFFIXES` is `(".cs",)`; the registration line is
`ParserRegistration(CSharpParser, (".cs",))`, last in `REGISTRATIONS`; the collected-set pin
asserts `.csx`, `.cshtml` and `.razor` uncollected; `can_parse` refuses `.csx`. **The
operator's remark is a forward, not this row's work** (Forwards): `.csx` is to be added by a
later row once it has been measured against this grammar with its own fixture (`#r` and
`#load` directives were not probed). No row was added for it.

## Decision 4 -- Q4: the executing model is Fable 5.1

**Answered: *"Fable 5.1"*** -- the operator's per-row override of `0175` D7's Opus 5
default, as at `P17-F`. **Declined:** *"Opus 5 (Recommended)"*. **As applied:** both
execution sessions opened on `claude-fable-5-1` and said so before any read; the escalation
tier being spent by default, a halt after two exhausted fix attempts would have gone straight
to the operator. None was needed.

## Decision 5 -- Q5: `P17-Y` gains `P17-G2`, and so `P17-G`

**Answered: *"P17-G2, and so P17-G (Recommended)"*.** Applied at the gate's commit:
`P17-Y`'s deps gain `P17-G2` after `P17-F2` (`PROGRESS.md` line 579), as `0188` D5 gave it
`P17-F2`. **Declined:** *"Neither"*.

## Decision 6 -- put at execution: the split at 334k, *"Finish in this session (Recommended)"*

**Put by session 1, 2026-09-20, after run 3.** The brief sizes the row at about 290k with the
preamble and tells session 1 to stop at the next safe point past 300k and put the split, that
question alone. The meter read 97,540 after the open, 223,460 after reading the brief and
the read_set (the brief forecast about 148k for the same point), and **333,755 after run 3**
-- the reader, its 30 test cases, the three ingest tests and the census case green, ruff and
mypy clean, nothing committed. The question put three options: finish in this session
(recommended: one commit as the brief shapes it, the code's author writing its record and
running its drills, about 100k more); commit the code now and let a fresh session write the
record and run the drills (two commits, about 120k of preamble added); stop without
committing (a dirty tree at the next open, a halt).

**Answered: *"Finish in this session (Recommended)"*.** Applied: the session continued to
the commit. The meter read 380,342 before this record was written; the number at the commit
is in the brief's hand-off section and on the board row. `0188` D10 is the precedent (314k at
the same point); `0161` D18's 300k ceiling is passed for this row by the operator's answer,
and the overrun is recorded rather than hidden. **Not a general amendment:** the ceiling
stands for every other row.

## Decision 7 -- in flight, under section 6.4: reversible choices, each pinned

Each adds no public contract, names the test that pins it, and is reversible in a later row.

1. **`missing_token_count` on the file node counts the `WARN_CSHARP_MISSING_TOKEN` notes**,
   the zero-width leaf among them (`broken.cs`: 3, from two MISSING tokens and one leaf),
   not the grammar's `is_missing` tokens alone (2). The brief lists the key and fixes the
   note shapes but not which the count follows; the note count is what an engineer sees in
   the warnings table. Pinned by `test_broken_lowers_for_its_error_region_and_notes_each_missing_token_and_the_zero_width_leaf`.
2. **The two moved pins were renamed to say what they now assert**:
   `test_the_registry_census_names_exactly_six_readers` and
   `test_ingest_collects_exactly_the_container_csv_script_sql_cpp_and_cs_endings`; the module
   docstring names both. `P17-F` renamed them the same way.
3. **The internal-error arm's file node carries `string_literals: []` and four `None`
   counts** (`definition_count`, `error_region_count`, `missing_token_count`,
   `string_literal_count`): the facet is present on every node the reader emits even when
   the pass did not run. Pinned by `test_a_walker_that_raises_takes_the_internal_error_arm`.
4. **The notes are emitted in document order after the fall-backs**: every `ERROR` region's
   `WARN_FALLBACK_REGEX` first, then the MISSING-token and zero-width notes by position.
   Pinned by the same `broken.cs` test (lines 5; then 11, 17, 23).
5. **`testdata/README.md` line 12 carries backticks around `P17-G`**, the `cpp/` line's
   form, where the brief's verbatim sentence had none; `P17-F` made the same choice for
   line 13. Pinned by E4's `sed -n 12p`.
6. **The literal-inside-an-`ERROR`-region pin is a `tmp_path` case**
   (`var s = "SELECT 1" "two";`, measured: the first literal sits inside an `ERROR` region
   within the method's body and the method is still a node), because `broken.cs`'s one
   literal sits in `After`'s body *beside* the `ERROR` region, not inside it -- E16's
   wording *"a literal inside broken.cs's ERROR region"* describes `After`'s literal loosely.
   Both are pinned: `test_a_literal_inside_an_error_region_lands_on_its_method` and
   `test_the_literal_after_the_damage_in_broken_lands_on_its_own_method`.
7. **The reader's test module imports the four codes at module level** on
   `test_cpp_parser.py`'s form, so run 1 fails at collection with `ImportError` rather than
   on `NotImplementedError` as the brief's Method 3 says; `0188`'s run 1 took the same shape.
   The `NotImplementedError` path was watched in run 1b instead: the census pin failing on
   the placeholder refusal.

## The four codes, recorded

On `0181`'s and `0188`'s form; each matches `WARN_CODE_PATTERN` (`base.py` 37), and
`base.py` is not edited. `WARN_PARSE_FALLBACK_REGEX` is the ladder's own code for an `ERROR`
region and is not this reader's.

| code | stage | when | count |
|---|---|---|---|
| `WARN_CSHARP_NOT_CSHARP` | `chunk_index` | zero bytes, a NUL byte anywhere, or a parse whose root has no named child | one, and no node |
| `WARN_CSHARP_LOSSY_DECODE` | unchanged | the bytes are not UTF-8 (a BOM is allowed); names and literal text decoded with replacement | one per file |
| `WARN_CSHARP_MISSING_TOKEN` | unchanged | a token the grammar inserted (`is_missing`), or a zero-width named leaf with `has_error` -- the message says *zero-width* | one per token |
| `WARN_CSHARP_INTERNAL_ERROR` | `chunk_index` | anything raised after the byte read; the file node alone is kept, its counts `None` | one |

## The facet -- `P17-H`'s contract (Q2)

`string_literals` is a list, possibly empty, present on **every** node this reader emits
(`file`, `class`, `method`, `function`). Each entry is a dict with exactly four keys:

| key | value |
|---|---|
| `kind` | `"plain"` for a `string_literal`; `"verbatim"` for a `verbatim_string_literal`; `"interpolated"` for an `interpolated_string_expression`, whatever its prefix (`$"`, `$@"`, `@$"`, `$"""`); `"raw"` for a `raw_string_literal` |
| `text` | the literal's exact source bytes, prefix and quotes included, decoded UTF-8 with replacement -- no unescaping, no hole substitution, no trimming; `P17-H` unwraps by kind |
| `start_line` | the literal node's first line, 1-based, by index |
| `end_line` | its last line, 1-based, by index |

Collected by one pass over every descendant of the root in document order, `ERROR` regions
and bodies included, `character_literal` excluded; a literal nested in an interpolation hole
is its own entry after the entry that holds it (measured: `$"a{"b"}c"` yields `interpolated`
then `plain`). Each literal is attached to the innermost ancestor tree node that produced a
`class`, `method` or `function` node in this file -- the harvest records each producing tree
node's `(start_byte, end_byte)`, and the pass walks `.parent` from the literal to the first
recorded range -- else to the file node. So a literal in a method body, in a lambda or local
function inside it, or in an `ERROR` region inside it, lands on the method; a field
initializer, a property initializer or an attribute argument on the type lands on the class;
a top-level statement's literal lands on the file. The file node's `string_literal_count` is
the count over the whole file. No cap (*Not decided here*). The store carries the list in
`attrs_json` with no new column (F26); `test_ingest_csharp.py` reads it back and compares it
with the reader's, node by node (38 nodes, 13 entries over the six fixtures).

Measured on the fixtures: `Conveyor.Log.cs`'s `Log` carries seven entries -- `plain` (line
9), `verbatim` (10-11, the line break inside the text), `interpolated` (12), `interpolated`
(13, the `$@` form), `raw` (14-16), `interpolated` (17-19, the raw interpolated form),
`interpolated` (21, the lambda's) -- and no `char`; `Conveyor.cs`'s class node carries the
attribute argument (7), the const (10) and the property initializer (18); `Program.cs`'s
file node carries the connection string (3) and `Helper` carries its `Sql` (11);
`broken.cs`'s `After` carries its one literal (6).

## The grammar's coverage, measured at authoring and re-run at execution

**The probe** (Method 1's heredoc, also the package's `f19_probe.py`): run at execution in
both forms from `.venv`, byte-identical to the authoring reference, six lines:

```
abi 15 kinds 533 fields 26
plain has_error False ERROR 0 MISSING 0 zero-width 0 types 6 bodied-members 8 literals ['plain']
strings has_error False ERROR 0 MISSING 0 zero-width 0 types 1 bodied-members 4 literals ['plain', 'verbatim', 'interpolated', 'interpolated', 'raw', 'interpolated', 'interpolated']
toplevel has_error False ERROR 0 MISSING 0 zero-width 0 types 1 bodied-members 0 literals ['plain', 'plain']
preproc has_error False ERROR 0 MISSING 0 zero-width 0 types 1 bodied-members 3 literals []
broken has_error True ERROR 1 MISSING 2 zero-width 1 types 4 bodied-members 7 literals ['plain']
```

**The fixture probe over each draft's own bytes** (`fixture_probe.py`), before any pin was
written; no draft needed re-laying:

| fixture | bytes / CR / LF | has_error | ERROR | MISSING | zero-width | types | bodied members (tree) | literals |
|---|---|---|---|---|---|---|---|---|
| `Conveyor.cs` | 1778 / 89 / 89 | False | 0 | 0 | 0 | 6 | 11 (`Two` twice, one node) | plain x3, all on the class |
| `Conveyor.Log.cs` | 1016 / 0 / 38 | False | 0 | 0 | 0 | 1 | 5, plus two local functions under a block | the seven kinds in order, all on `Log` |
| `Program.cs` | 258 / 0 / 12 | False | 0 | 0 | 0 | 1 | 0 (one `local_function_statement` under a `global_statement`) | plain x2: one under the `global_statement`, one under the class |
| `broken.cs` | 537 / 26 / 26 | True | 1 (`=`, line 5) | 2 (`;` line 11, `>` line 17) | 1 (`identifier` in `lambda_expression`, line 23) | 4 | 7 | plain x1 on `After` |
| `not_csharp.cs` | 25 / 0 / 1, 6 NULs | (the NUL check runs first) | | | | | | |
| `Empty.cs` | 0 | root has no named child | | | | | | |

**The one-class collapse, measured** (`samples/broken_one_class.cs`): the same four damage
shapes in one class yield four `ERROR` regions, no type, no MISSING token, and the members
after the damage read as `local_function_statement`s inside the outermost region. That is
why `broken.cs` holds one shape per class with a clean member after each, and why the probe
runs over the draft's bytes before a pin is written.

**Measured at execution for the `tmp_path` pins:** two adjacent literals (`"SELECT 1"
"two"`) put the first inside an `ERROR` region within the method's body while the method
stays a node; `$"a{"b"}c"` yields two literal nodes, the outer first; a file of one `using`
or of comments alone parses to a root with one named child (the file node alone, no note);
a BOM parses with the class at column 3; latin-1 bytes parse and the literal's text decodes
with replacement (`"caf` U+FFFD `"`).

**The limit, named:** a file whose `has_error` is true with neither an `ERROR` node, a
MISSING token nor a zero-width named leaf reports what its nodes say and no note. None of the
22 malformed candidates measured at authoring took that shape; nothing here says none exists.

## The shape as shipped, with blob ids

Staged blob ids (`git ls-files -s`) at session 1's commit; the record's, the board's and
the brief's own blobs are read from the commit (`git ls-tree <sha> -- <path>`).

| path | blob | note |
|---|---|---|
| `backend/app/parsers/csharp_parser.py` | `a975c1af4171` | the stub rewritten in place; was `470bb52` (CRLF, 42 lines); LF now, 667 lines, pure ASCII; the store normalises `backend/**` to LF so the stored blob is LF either way |
| `backend/app/parsers/registry.py` | `bc0981bc8f47` | one import (first in the block), one line (last in `REGISTRATIONS`), the docstring's *"the one Wave 6 module"* -> *"one whose name, version or suffixes raises, as the Wave 6 stubs did until P17-G"*; was `6b2e376` |
| `backend/tests/parsers/test_csharp_parser.py` | `aa23ed810924` | NEW -- 28 test functions, 30 cases (two parametrised); eight with `literal` in the name |
| `backend/tests/test_ingest_csharp.py` | `bf9abd099289` | NEW -- 3 tests through `ingest_project`, the facet round trip among them |
| `backend/tests/parsers/test_parser_registry.py` | `b2c7d5056a9d` | the census pin (six), the collected-set pin (`.cs`; `.csx`, `.cshtml`, `.razor` uncollected), `_Placeholder` beside `FakeReader`, `_PLACEHOLDERS = [_Placeholder]`, the import removed, three docstrings trued; was `45f96e3` |
| `backend/tests/test_ingest_dispatch.py` | `4d9d0a855923` | `_Placeholder` beside `FakeReader`, line 328's registration re-pointed, the import removed; nothing else; was `6d9ee77` |
| `backend/tests/test_measure_project_census.py` | `be99d70bd81e` | one case added, now 4; the module docstring names it; was `4fd4012` |
| `testdata/csharp/Conveyor.cs` | `23f6faa07de5` | 1,778 bytes, CR 89 LF 89 -- stored the same (`testdata/** -text`) |
| `testdata/csharp/Conveyor.Log.cs` | `1877488f74e9` | 1,016 bytes, CR 0 LF 38 |
| `testdata/csharp/Program.cs` | `826867c110cf` | 258 bytes, CR 0 LF 12 |
| `testdata/csharp/broken.cs` | `5a07847aa98a` | 537 bytes, CR 26 LF 26 |
| `testdata/csharp/not_csharp.cs` | `0b32d5300b61` | 25 bytes, 6 NULs |
| `testdata/csharp/Empty.cs` | `e69de29bb2d1` | 0 bytes |
| `testdata/csharp/README.md` | `8abef83c7be5` | NEW -- 68 lines, LF, in `testdata/cpp/README.md`'s words |
| `testdata/README.md` | `94aa9289e260` | line 12 trued at byte level, CRLF kept: CR 24 LF 24; was `68a7fc4` |
| `CONTEXT.md` | `42e7ae86016a` | 101-105 trued (F12) to name `.cs`; the passage grew by one line; was `bade38e` |
| `docs/decisions/0190-...md` | see the commit | this record, LF, pure ASCII |
| `PROGRESS.md` | see the commit | `P17-G`'s row trued and `proof:ev:v2-p17g-csharp-reader.txt`, no SHA, no tick; the BOM and the 5,242 non-ASCII bytes unchanged |
| `docs/plans/v2/P17-G.md` | see the commit | the hand-off section, forward-appended |

Nothing else under `backend/app/parsers/` moved: every other module's blob is F21's, and
E9's `git diff --cached --quiet` over the frozen and forbidden paths exits 0 beside the
control on `csharp_parser.py` exiting 1.

**What becomes a node, as shipped** (the dump over the fixtures, `20-nodes.txt`):
`Conveyor.cs` -- the file node; `class` `Plant.Control.Conveyor` (`class`, `partial`, 6
members), `.Conveyor.Nested` (declared by the file), `.Point` (`struct`), `.Reading`
(`record`, no body), `.Pair` (`record struct`), `.IRunnable` (`interface`); `method` nodes
`Conveyor` (the constructor), `Start`, `Clamp`, `Dispose`, `~Conveyor`, `Two` (once, the
`#if` branch), `Nested.M`, `Point.Get`, `Pair.Sum`, `IRunnable.Idle`; 16 `declares` edges;
no node for `Name`, `Id`, the indexer, `operator +`, `Started`, `TableName`, `_id`, `X`,
`Run`, `Mode` or `Handler`. `Conveyor.Log.cs` -- the file node, `Plant.Control.Conveyor`
(this file's id, `partial`, 4 members), `Log` (once), `Reset`, `reset`, `Conveyor` (the
static constructor); 5 edges; no node for `Twice`, `Local` or the lambda. `Program.cs` --
the file node, `function` `Add` (`namespace` `""`), `class` `Helper`; 2 edges. `broken.cs`
-- `regex_chunk`; `Broken.Region` with `M` and `After`, `Broken.Semi` with `N` and `After2`,
`Broken.Angle` with `After3`, `Broken.Lambda` with `L` and `After4`; 11 edges; one
`WARN_PARSE_FALLBACK_REGEX` at line 5 and three `WARN_CSHARP_MISSING_TOKEN` at 11, 17 and 23.
`not_csharp.cs` and `Empty.cs` -- no node, one `WARN_CSHARP_NOT_CSHARP` at `chunk_index`.

## The pins watched failing

| run | state | result |
|---|---|---|
| 1a | the stub registered (import and line added), `test_csharp_parser.py` alone | collection error, exit 2: `ImportError: cannot import name 'WARN_CSHARP_INTERNAL_ERROR'` from the stub (decision 7.7) |
| 1b | the stub registered, the other four modules | **12 failed, 25 passed**: the census pin, `test_the_shipped_table_builds`, `test_the_shipped_reader_is_built_with_the_walked_root`, `test_parser_for_refuses_an_unclaimed_ending`, the loose-`.st` pin, the three ingest tests and all four census cases, each on `build_registry`'s placeholder refusal (`ParserRegistryError`, `NotImplementedError` chained); the collected-set pin **passed** (it reads the table without building a reader, `0184`'s and `0188`'s precedent); the two re-pointed placeholder tests passed -- their watched moment is this run's refusal of the stub |
| -- | the line and the import removed again; `registry.py` byte-identical to `6b2e376` | |
| 2 | the reader present, the registry line absent | **7 failed, 60 passed**: the census pin, the collected-set pin, the three ingest tests and the `.cs` census case on five readers; and one pin's own error -- `names.count("Conveyor") == 3` where the file node is named `Conveyor.cs`, so the count is 2 (the class and the constructor); corrected to 2, not widened |
| 3 | the import, the line and the registry docstring | **67 passed** |
| 3b | after the lossy-decode pin's U+FFFD became `chr(0xFFFD)` (the Write tool had resolved the backslash-`ufffd` escape into the character; the module is pure ASCII again) and the registry docstring was reflowed | **67 passed** |
| E10 | `test_measure_project_census.py` alone | 4 passed |
| E11 | the twelve untouched suites | **376 passed** |
| E12 | `ruff check backend/` twice, `mypy backend/` twice | exit 0 each; `Success: no issues found in 238 source files` |

## The drills (E15)

Each mutation at byte level against the staged blob, the pins the brief names run, the
file restored byte for byte, `git hash-object` equal to the staged id (`a975c1af` for the
module, `bc0981bc` for the registry). Captures `drill-1.txt` .. `drill-6.txt` and
`28-drills-summary.txt` in the session-1 archive.

| # | mutation | pin that caught it | result |
|---|---|---|---|
| 1 | the `is_missing` branch made unreachable | `test_broken_lowers_for_its_error_region_and_notes_each_missing_token_and_the_zero_width_leaf` | CAUGHT (1 failed) |
| 2 | the literal pass dropped (`string_literal_count = 0`, every list empty) | the seven-entry pin on `Log`, the class-level, file-level, `After`, inside-`ERROR` and interpolation-hole pins, the lossy-decode literal, and the store round trip (`len(entries) == 13`) | CAUGHT (8 failed) |
| 3 | the registration line removed | the census pin, the collected-set pin and the three ingest tests | CAUGHT (5 failed) |
| 4 | the `body` check dropped | `test_conveyor_yields_one_node_per_type_and_per_member_with_a_body` (`Run` becomes a node) | CAUGHT (1 failed) |
| 5 | the `ERROR` fall-back made unreachable | the stage pin on `broken.cs` | CAUGHT (1 failed) |
| 6 | `.casefold()` added to the method's qualified name | `test_two_members_differing_only_in_case_are_two_nodes` | CAUGHT (1 failed) |

The drill runner's first launch crashed before its first pytest call (a relative interpreter
path under `CreateProcess`) with drill 1's mutation on disk; the mutation was reversed at byte
level, the working copy's `git hash-object` checked equal to the staged id, and the runner
rewritten with the absolute interpreter and a `try/finally` restore before the six ran.

## The refutation read (Method 9)

Read before the drills against every cited line: the module and its docstring, the four
test modules, the fixtures' README, the board row. Its mechanical half is
`27-refutation-checks.txt`: E2, E3, E4, E8, E9, E10, E12 and E14's own greps run on the
staged tree, every absence exiting 1 as the passing result, every fixture's stored blob
`cmp`-equal to its working copy, the stored module CR-free. What it changed: the registry
docstring's broken line was reflowed; the lossy-decode pin's literal replacement character
became an ASCII escape. It found no claim wider than its source: the README's counts, the
module docstring's *"the third reader in this package built on a grammar"* (the SQL and C++
readers before it), and every *parses* in the prose stand on the probe's output.

## Forwards -- true now, false later, named so they are not rediscovered

- **`.csx`** (Q3, the operator's remark): owed to a later row with its own probe and fixture
  (`#r` and `#load` were not measured). No row added here.
- **The bundle's collection of the grammars, now three** (F18; `0184` F17's and `0188`'s
  forward). `installer/build_backend.py` names ten `uvicorn` hidden imports and nothing else;
  `tree_sitter` is absent from it (exit 1). PyInstaller follows the module-level import, so
  `tree_sitter_c_sharp` should reach the bundle by construction, but no gate builds the
  bundle. **The proof is `P17-P`'s or `P17-Y`'s.**
- **`0184` D1, `0185` D10 and `0189`'s auth check** -- the v2.3 re-record, the
  refutation-read-before-the-live-run order and `claude auth status` before the live run --
  are `P17-G2`'s (decision 1).
- **`rule_library.py` line 111** says *"`csharp` stays `unset` until `P17-G` adds its own"*;
  the page is `P17-G2`'s (Q1), and that sentence is trued there. The file was forbidden here.
- **The one-class collapse** is a grammar limit, not a defect: a class holding several damage
  shapes reports one or more `ERROR` regions and loses its type; the reader reports what the
  tree says.
- **F12 is discharged here**, not forwarded: `CONTEXT.md` 101-105 names `.cs` and
  `testdata/README.md` line 12 is in the `cpp/` line's form.

## Not decided here

- **Call edges and call-site data** (`0188` D3 carried; `P17-F4`'s spike decides).
- **A cap on the facet**: the list is bounded by the source.
- **Arity in a name** (`Box<T>` beside `Box`), **overloads as one node**, **a constructor and
  a static constructor as one node**.
- **Cross-file identity of a partial class**: two `class` nodes, one qualified name, no edge.
- **Properties, indexers, operators, events, fields, enums and delegates as nodes**; **local
  functions inside methods and lambdas as nodes**.
- **`.csx`, `.cshtml` and `.razor`** (Q3).
- **A `namespace` node kind** -- `NodeKind` has none (F7); namespaces are path segments.
- **The unwrapping of literal text** -- `P17-H`'s: what a verbatim `""`, an escape or an
  interpolation hole means for SQL.
- **The vendor token, the safety-critical status and the model for the page** -- `P17-G2`'s
  gate.

## Supersedes / amends

- **Discharges** `0188` D11's Forward: both placeholder tests are re-pointed at a local
  `_Placeholder` class and neither test module imports `csharp_parser` (E3's count 0, exit 1).
- **Discharges** `0179` F7 for `.cs`: the `KeyError` was already gone since `P17-D`
  (`0180`); the fourth census case is the mechanical proof, and `measure_project.py` did not
  move (E10).
- **Amends** `0175` D8 (the row count: thirty-two after `P17-G`'s gate, edited on the board
  at authoring) and `0178` SO-1 as amended by `0181` D2 (the `csharp` page is `P17-G2`'s, by
  Q1).
- **Records an exception to** `0161` D18's 300k ceiling for this row alone (decision 6), on
  `0188` D10's precedent; the ceiling itself is not amended.
- **Carries** `0188` D3 (no call edge) and `0184` D7 (a `Point` read by index) into the third
  grammar-built reader unchanged.

## Traps met at execution, for the next reader row

- **The Write tool resolves a backslash-`ufffd` escape in a Python source string into the character
  itself**, so a file believed pure ASCII carried three non-ASCII bytes; the byte census found
  it. Write `chr(0xFFFD)`.
- **`subprocess.run` with a relative interpreter path** (`.venv/Scripts/python.exe`) fails
  under Windows `CreateProcess` with `FileNotFoundError`; use `sys.executable`. A drill runner
  must restore in `finally`, because that crash left the mutation on disk.
- **The collected-set pin cannot fail on a placeholder**: `collected_suffixes` reads the table
  without building a reader, so it passes in run 1 and fails in run 2; the brief's Method 3
  says otherwise, as `P17-F`'s did.
- **The fixture probe crashes printing U+FFFD to a cp1252 console** -- a print-encoding
  artifact, not a parse one; the reader's own test asserts the decoded text.
- **pytest exit 2 at collection stops every module in the run**: run 1 was split into 1a and
  1b so the other modules' failures were seen.
