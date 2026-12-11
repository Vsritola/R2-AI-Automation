# 0188 -- `P17-F`'s record: the C++ reader -- classes, functions and methods with bodies from the grammar's tree, no call edge, MISSING tokens noted and two macro shapes skipped

- **Status:** accepted
- **Date:** 2026-09-19
- **Block:** `P17-F`, lane `L2`, `attended`. It builds one reader: C++ sources and headers,
  `.cpp .cc .cxx .hpp .hh .hxx .h`, on the already-pinned `tree-sitter-cpp` 0.23.4 -- the
  second reader in `backend/app/parsers/` built on a grammar, and the first producer of
  `class`, `function` and `method` nodes in domain `app`. **Not an envelope row:** nothing
  under `contracts/` moves; the three kinds and the domain were already declared (brief F21).
  **Not lane L1:** nothing under `backend/app/graph/` is in the block diff (brief E9).
- **Model:** Fable 5.1 (`claude-fable-5-1`) in the execution session -- Q7's answer, the
  operator's per-row override of `0175` decision 7's Opus 5 default, checked first and named
  before any read or edit. No frontier floor applies: the row touches no `run-block` section 5
  surface. The brief was authored in two sessions, Opus 5 then Fable 5.1.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-19, in plain-language
  determinations Q1 to Q9 (decisions 1 to 9; Q3 re-put five times, Q6 and Q8 settled by Q1),
  and once at execution (decision 10, the session split). All are binding. The in-flight
  choices under `V1_SLICE_MASTER_PLAN.md` section 6.4 are listed in their own section below --
  each reversible, adding no public contract, pinned by a named test -- and none is a
  determination.
- **Helpers:** none. The execution prompt forbade them -- *"Fresh process, solo: no helper
  agent and no Workflow, and ultracode does not override that"* -- and ultracode was flagged on
  for the turn; the prompt governed.
- **Executed in two sessions**, split at the evidence as Q1 priced it. The first -- this
  record's -- ran `Method` 1 to 11's first half and committed the code, the fixtures, the
  board row and this record in one commit. The second assembles
  `docs/verification/evidence/v2-p17f-cpp-reader.txt` and closes. Both run under `0176`'s
  LOCAL-ONLY pause: no push, no ledger entry, no CI watch. The block's opening commit is
  `OPEN=bcafe48913385c7345905dd90e27e4abfc598bb1`.
- **Supersedes / amends:** **discharges `0179` F7 for the seven C++ endings** -- the
  `KeyError` it forwarded to *"the first reader row that collects a non-TwinCAT ending"* had
  already gone at `P17-D` (`0180`), as `P17-E` found for `.sql` (`0184`); this row owes no
  fix, and the `.cpp` census case added here is the mechanical proof. **Amends `0175`
  decision 8**: the Phase 17 row count, twenty-one at `0175`, became **thirty-one** at this
  brief's authoring gate (`P17-F2` and `P17-F4` added; the header was edited on the board at
  the authoring commit `bcafe48`). **Amends `0178` standing obligation 1 as amended by `0181`
  decision 2**: the `cpp` rule page and its default are `P17-F2`'s, not this row's (Q1);
  `P17-S` stays the reader of every page.

---

## Context -- measured at execution

- **Precheck:** `brief_check.py validate` -- `VALID`, 25 facts, 15 exits, 13 `write_set`
  entries, 81 `forbidden`. `precheck.py` twice -- all 25 facts `OK` against `3b802f6`, exit
  0, the two outputs byte-identical. Every fact's live output was read against its claim's
  own numbers: the stub 42 lines with five `NotImplementedError` and blob `494be19`; four
  registrations at 81-84 and the imports at 45-49; the census pin at 116-117, the
  collected-set pin at 135, `_PLACEHOLDERS` at 233-234 and the `CppParser` import at 31; the
  grammar pins in all three dependency files and the lock counts 1 and 1; `tree_sitter` under
  `backend/app` in `sql_parser.py` alone (count 3); the frozen contract's lines 37, 45, 82,
  117, 169 and the ladder's 115, 143, 164, 186; `NAMESPACE` absent from `models.py` (exit 1)
  and `CASE_FOLDING_DOMAINS` `{PLC, SQL, HMI}`; the census's `KeyError` count 0 (exit 1);
  `brief_check`'s forbidden-before-write_set order at 574 and 579; the builder's `calls` key
  at 70 and `_harvest_references` at 187, with `"calls"` absent from the stub (exit 1); the
  highest record `0187`.
- **The grammar, re-run live** from `.venv`, twice -- the package's `f18_probe.py` and the
  brief's own heredoc -- both byte-identical to the reference captured at authoring:
  `kinds 543 namespace 430 qualified 485`; `header False 0 0 3 3`; `module False 0 0 6 0`;
  `macros True 1 3 4 2`; `cheader True 0 1 0 0`. Identical to F18. No drift.
- **The trial log** (`data/p17-r4-trials.log`, gitignored): 49 records, `"passed":false`
  count 0, exit 1 -- the passing result. `P17-R4`'s trigger did not fire.
- **The state at open:** `HEAD bcafe48`, tree clean, `main` ahead 59 of the local
  `origin/main` ref, three worktrees, board `PASS: 247 rows`, the package's three digests
  `OK`, the brief 844 lines and 82,351 bytes with no `## Carried in from P17-F's first
  execution session` heading (count 0, exit 1) and no evidence file -- session 1 by the
  prompt's own test.
- **The meter:** 144,045 tokens after the open and the reading; **314,412 after run 3**,
  past the brief's 300k mark before the commit -- decision 10.

---

## Decision 1 -- Q1: two rows, reader first

**Answered at authoring: *"Two rows, reader first (Recommended)"*.** As put: *"P17-F becomes
the C++ reader alone, about 290k, split at the evidence. A new row P17-F2 (dep P17-F, P17-S)
takes the cpp rule page, its default and the v2.2 re-record, about 285k, and its own
authoring gate puts the page's questions (vendor token, safety-critical)."* **Declined:**
*"One row, split across sessions"* (about 485k, over `0161` D18's 300k ceiling).

**As applied:** this row is the reader alone. `P17-F2` (`L3`, `dep:P17-F,P17-S`, `spec:-`,
about 285k) sits on the board from `bcafe48` with its own gate, where `0185` D1's
safety-critical question is re-put, not inherited, and the vendor token is chosen; `0184`
D1's v2.2 re-record and `0185` D10's forward (the page's refutation read runs BEFORE the live
run) are `P17-F2`'s to carry. `backend/prompts/` and `rule_library.py` were `forbidden` here
and did not move (E9); the v2.1 cards still replay (E11, 349 tests).

## Decision 2 -- Q2: the endings

**Answered: *"Sources and all headers, .h included (Recommended)"*:** `.cpp .cc .cxx .hpp .hh
.hxx .h`. As put: *".h is shared with C, so plain C headers are read as C++ too (a C header's
extern "C" guard measured as one MISSING token, still read), and no C reader can claim .h
later without taking it off this one."* **Declined:** *"C++-only endings, no .h"*; *"Source
files only"*.

**As applied:** `_SUFFIXES` in the module and the registration line carry the seven; the
collected-set pin asserts them and asserts `.c`, `.inl`, `.ipp` and `.tpp` uncollected;
`can_parse` folds case (`.H`, `.CPP`) and reads nothing. `.c++` and `.h++` cannot be
registered (F2's `_SUFFIX_PATTERN`). The walker skips no directory (F9): a vendored SDK's
headers are parsed too.

## Decision 3 -- Q3: definitions only, no call edge; re-put five times

Session 1 of the authoring answered with a research request, verbatim: *"Let's explore the
state of the art solution, and how and if a call graph, calls,  should be integrated"*.
Session 2's research (`R2-AI-Backups/p17f-authoring-2/research.md`, eleven primary sources by
URL): precise C++ call graphs -- Sourcegraph's scip-clang, clangd, CodeQL with a build, Kythe
-- all need a compilation database or a compiler run the offline product does not have;
clangd's own document says that without one *"this will often fail to find #includes"*.
Name-based tools -- tree-sitter's tags queries, GitHub's and Sourcegraph's search-based
navigation, universal-ctags, aider's repo map -- index definitions and present references as
search candidates or ranking signals, never as asserted edges; the pinned grammar's own
`queries/tags.scm` captures definitions only; ctags shares this grammar's limit that a
`Class::member` scope cannot be told from a namespace. In this repository the unchanged
builder turns any `calls` list into edges through a ladder whose rung 2 folds case in every
domain at 0.8 (F25) while `app` must not fold (F6).

The re-puts, verbatim: put 1 (technical wording) -- *"Break this down into simple laymans
terms for better consideration"*; put 2 (plain terms) -- *"What about adding the compiler
function? We're going to be changing code and the best way for those changes to be checked
is with the compiler, it could also be saving tokens?"*; put 3 (with Q9 beside it) --
*"With the integration of the compiler wouldn't arrows, call names and definitions all be
able to be added?"*, then *"ask again"*; put 4 -- *"i'm still having a hard time deciding
between option 1 and 2"*; put 5 (the two options alone), **answered**:

> *"Let's do option 1. And we will move the C++ compiler into the final version. Also note
> that we may need a 2nd, more powerful version of this program that can be ran on a CUI
> approved company computer. Also not we will later explore the different dynamics, a
> employee using this in his company, a contractor that brings a specialized computer that
> runs the program that has to necessary hardware to run our custom trained LLM or just the
> LLM hardware is used with a CUI provided computer that can be used so the contractor
> doesn't full under CUI."*

Option 1 as put: *"Definitions only; the spike decides the call-names row (Recommended) --
P17-F reads every C++ class, method and function with a body into the graph, no arrows, no
guesses, at the agreed 290k. The spike row P17-F4 measures clang and the toolchain; its
record either opens the clang rows (exact arrows) or opens P17-F3 (call names as plain text)
as the fallback."* **Declined:** *"Definitions now, call names written down later (row added
today)"* (`P17-F3`, about 150k -- NOT added); across the earlier puts, *"Definitions plus
name-matched call edges"* (about 310k, and 0.8 case-folded edges in `app`).

**As applied:** the reader emits `declares` edges only and no attrs key named `calls`,
`reads` or `writes` on any node -- asserted over every node of the three fixtures that
yield nodes by `test_no_call_edge_and_no_harvest_key_though_the_module_is_full_of_calls`,
and by E2's grep
over the module (count 0, exit 1) -- though `plant.cpp` calls in every form (`obj->m()`,
`this->m()`, `ns::f()`, `helper()`, `make<int>()`, `new T()`, `m.id()`). `P17-F3` was not
added.

**The operator's three remarks in the answer are recorded here and decided nowhere:** (1)
*the C++ compiler moves into the final version* -- the compiler feature is the final
version's product work; `P17-F4` (Q9) is the spike that measures it first; (2) *a second,
more powerful variant that can run on a CUI-approved company computer may be needed*; (3)
*the deployment dynamics to explore later* -- an employee on company hardware, a contractor
bringing specialised hardware for a custom-trained LLM, or LLM hardware joined to a
CUI-provided computer so the contractor does not fall under CUI. None is this row's work;
each is carried in memory as well.

## Decision 4 -- Q4: ERROR lowers, MISSING notes, two macro shapes skipped

Session 1 of the authoring put it and received *"We can go with 1. if it's the state of the
art solution"*. Session 2's review found the first draft's misparse detector wrong (a
definition *"with no function declarator"* would also flag a legitimate out-of-line
conversion operator, `ns::Motor::operator int() const`, whose declarator path is one
`qualified_identifier` -- confirmed by this session's tree probe of `plant.cpp` line 14) and
re-put it corrected. **Answered: *"ERROR lowers, MISSING notes, two macro shapes skipped
(Recommended)"*** -- *"Each ERROR region is one WARN_FALLBACK_REGEX and the file reports
regex_chunk, as the SQL reader does. Each MISSING token is one non-degrading
WARN_CPP_MISSING_TOKEN note naming its line. The two measured macro shapes -- a definition
whose type is a bodiless class or struct with a bare identifier declarator, and a top-level
or namespace-level definition with no type and an unqualified name -- are each one
WARN_FALLBACK_REGEX region: nothing inside them is read and the file reports regex_chunk.
Everything outside is read."* **Declined:** *"Any grammar error lowers"*; *"Recommended,
plus a regex harvest"* (about 25k more, over the bound).

**As applied:** `_read` collects every `ERROR` node and every `is_missing` node over all
descendants, in document order; each `ERROR` is one `tracker.fall_back_to_regex` whose reason
names the region's first line, truncated at 60 characters; each MISSING token is one
`tracker.note(WARN_CPP_MISSING_TOKEN, ...)` naming the token (`';'`, `'#endif'`) and its line.
The two shapes are tested in `_read_function` before a node is made -- see *The two macro
shapes* below. On `macros.cpp`: three notes at lines 1, 2 and 3; three fall-backs at lines 5
(shape a), 9 (shape b) and 16 (the `ERROR` region, `CALLCONV`); the stage `regex_chunk`; no
node named `Motor`, `EXPORT_API`, `spin`, `DECLARE_THING`, `Foo` or `m`; the class `Belt`
with the macro member and its out-of-line `Belt::Plain` still read (E6).

## Decision 5 -- Q5: `P17-Y` gains `P17-F2`, and so `P17-F`

**Answered: *"P17-F2, and so P17-F (Recommended)"*.** Applied at the authoring commit:
`P17-Y`'s deps gain `P17-F2`, as `P17-E3`'s authoring gave it `P17-E2`. **Declined:** *"P17-F
only"*; *"Neither"*. `P17-F4` is not a `P17-Y` dep. Nothing here moves it.

## Decision 6 -- Q6: moved to `P17-F2`'s gate by Q1

The vendor token and the safety-critical question are `P17-F2`'s, put at its own authoring
gate; `0185` D1's answer was about `P17-E2` and is not inherited.

## Decision 7 -- Q7: the executing model is Fable 5.1

**Answered: *"Fable 5.1"*** -- the operator's per-row override that `0175` D7 invites.
**Declined:** *"Opus 5 (Recommended)"*. Applied: the execution session opened on
`claude-fable-5-1` and named it in its first line, before any read or edit.

## Decision 8 -- Q8: size

Settled by Q1's binding 290k; the review confirmed the arithmetic (the brief's *Sizing*).
**Measured at execution:** the session passed 300k before its commit -- decision 10.

## Decision 9 -- Q9: the compiler path starts with a spike row

Put after the operator's Q3 remarks, with the facts that the product ships no compiler, that
`BLUEPRINT_V2_5.md` line 95 says the target machine *"cannot be assumed to have a C
toolchain"*, and that the backend has two child-process sites, each under a record, so a
third is a change to what the product may execute. First put: *"[No preference]"*, then *"ask
again"*. **Answered: *"A spike row first, off the drill's path (Recommended)"*** -- *"A new
Phase 17 row P17-F4 (L4, dep P17-A, spec:-, todo, not a P17-Y dep so 5.0.0 does not wait): a
throwaway under docs/spikes/ that measures three things on a real TwinCAT C++ project: can
the engineer's Visual Studio and TwinCAT SDK be found and MSBuild run as a build check; can a
clang front end fed the .vcxproj's include paths give resolved calls for such a module; and
what each costs (size, dependency, installer). Its record then opens the real rows (the build
check, the index, the L1 row that feeds exact arrows into the graph)."* **Declined:** *"Two
product rows now, no spike"*; *"Name it in the record only"*. Applied at the authoring
commit: `P17-F4` added, `L4`, `dep:P17-A`, `spec:-`, `todo`. Nothing here moves it, and
`docs/spikes/` was `forbidden` and did not move.

## Decision 10 -- put at execution: the session split

**Put** after run 3, with the meter at 314,412 tokens of a 1,000,000 window -- the brief's
halt: *"If session 1 passes 300k before its commit, stop at the next safe point and put a
split to the operator -- that question alone."* The next safe point was there: every gate
run to that moment passed (run 3 46 passed; E11 349 passed; ruff and mypy exit 0; the census
case 3 passed) and nothing was half-edited. Three options were put in plain language, the
recommended first: finish in this session (about 90k more, ending near 400k, one commit as
the brief shapes it); split now with an interim LOCAL-ONLY commit (two commits where the
brief says one, a new execution prompt, about 90k of extra preamble); stop with nothing
committed (no session could open cleanly on the dirty tree).

**Answered: *"Finish in this session (Recommended)"*.** Binding: one commit; the row's actual
spend is recorded above its 290k estimate (the number is in the hand-off and the board row).
The same choice the authoring session made at its own split point (the brief's *Carried in
from the authoring sessions*). **Declined:** *"Split now with an interim commit"*; *"Stop
here, commit nothing"*.

---

## Decision 11 -- put at execution: the placeholder test outside the write_set

**Put by the second execution session, 2026-09-19, at preflight.** The first full-suite run
since the reader landed failed one test of 3,000:
`backend/tests/test_ingest_dispatch.py::test_a_refused_table_fails_the_job_before_anything_is_read`
(written at `P17-C`, `2fbf8d7`). It registers `CppParser()` as a *placeholder* reader for
`.aaa` and expects `ParserRegistryError` matching `"placeholder"`; since `5b1f90b` made
`CppParser` real, `build_registry` reads its name and refuses on the ending instead
(*"the ending '.aaa' is not among the reader's own suffixes"*) and the match fails. Run
alone it failed 5 of 5 -- deterministic, not `DEF-68`'s shape. The first session's E11
suites did not include the module and no preflight ran before the split, so it was not
seen. The file is outside the brief's `write_set` and outside `forbidden`, so the brief does
not settle it, and the question went to the operator with four options: swap the
placeholder (recommended: two lines, `CSharpParser`, the one Wave 6 stub left, whose `name`
still raises), give the test its own local fake, halt and leave the block open, halt and
revert the session's commit.

**Answered: *"Swap the placeholder (Recommended)"*.** Binding: the write_set gains
`backend/tests/test_ingest_dispatch.py` (the `P16R-A` shape, a one-line widening under
section 6.4, this time asked first); the test's import and its lambda change from
`CppParser` to `CSharpParser` and nothing else; the pin is the test itself, watched failing
in preflight and 5 of 5 alone before the edit and passing after; the evidence file is
regenerated so its section 19 (E8) names the fifth moved pin; about 50k tokens more. The
Forward below: `P17-G` breaks the same test again when `CSharpParser` becomes real.
**Declined:** *"Give the test its own fake"*; *"Halt, leave the block open"*; *"Halt and
revert session 2's commit"*.

---

## The shape, as applied

`backend/app/parsers/cpp_parser.py`, the stub rewritten in place -- 712 lines, LF where the
stub was CRLF (the Write tool emits LF; git normalises `backend/**` on commit and no gate
reads it; brief Method 2). Module level: `import tree_sitter_cpp`; `from tree_sitter import
Language, Node, Parser` (`Node` for annotations, beside the brief's two, as `0184` did);
`_LANGUAGE: Final = Language(tree_sitter_cpp.language())` built once at import; a `Parser`
per `parse` call. The docstring keeps the stub's behavioural contract sentence and says why
there is no call edge (Q3, F25) and that the grammar's coverage is the recorded, re-run
measurement (F18).

| path | staged blob | note |
|---|---|---|
| `backend/app/parsers/cpp_parser.py` | `847cef616b95` | the stub rewritten in place; was `494be19` (CRLF, 42 lines); LF now, 712 lines |
| `backend/app/parsers/registry.py` | `6b2e37615423` | one import (first in the alphabetical block), one line (last in `REGISTRATIONS`), the docstring's *"two Wave 6 modules"* -> *"one Wave 6 module"* |
| `backend/tests/parsers/test_cpp_parser.py` | `ece3c02ae39b` | NEW -- 19 test functions, 21 cases (18 and 20 at run 3, blob `2da4b48`; the function-try-block test added after drill 4, section 6.4) |
| `backend/tests/test_ingest_cpp.py` | `aedc06e5a766` | NEW -- 2 tests through `ingest_project` |
| `backend/tests/parsers/test_parser_registry.py` | `45f96e30b94a` | the census pin (five; names gain `cpp`), the collected-set pin (the seven endings; `.c`, `.inl`, `.ipp`, `.tpp` asserted uncollected), `_PLACEHOLDERS` = `[CSharpParser]`, the `CppParser` import removed, the docstrings trued |
| `backend/tests/test_measure_project_census.py` | `4fd4012e2014` | one case added, now 3 |
| `testdata/cpp/plant.h` | `4e0b21e5062a` | 717 bytes, CR 37 LF 37 -- stored blob CR 37 LF 37 |
| `testdata/cpp/plant.cpp` | `fb59ef4819c4` | 1,183 bytes, CR 0 LF 83 -- stored the same |
| `testdata/cpp/macros.cpp` | `e44dbfd0cb28` | 434 bytes, CR 26 LF 26 -- stored the same |
| `testdata/cpp/not_cpp.cpp` | `91eb31a6543c` | 23 bytes, 11 NULs |
| `testdata/cpp/empty.h` | `e69de29bb2d1` | 0 bytes |
| `testdata/cpp/README.md` | `e87ee208995a` | 45 lines, LF: hand-written, no vendor file copied, `macros.cpp` imitates no product's macro table |
| `testdata/README.md` | `68a7fc443b81` | line 13 trued to the `sql/` line's form, CRLF kept: CR 24 LF 24 |
| `CONTEXT.md` | `bade38e6989d` | 99-102 trued (F11) to name the seven endings; the passage is 99-103 now |
| `docs/decisions/0188-...md` | see the commit | this record |
| `PROGRESS.md` | see the commit | `P17-F`'s row trued, `proof:ev:v2-p17f-cpp-reader.txt`, **no SHA, no tick** |

`backend/app/parsers/` otherwise moved nowhere: every other module's blob is F20's, and E9's
`git diff --cached --quiet` over the frozen and forbidden surfaces is the mechanical proof.

**The read.** Bytes in, `content_hash_bytes(raw)`. Zero bytes, a NUL byte anywhere, or a
parse whose root has no named child (a whitespace-only file) is not C++: no node, one
`WARN_CPP_NOT_CPP` at `chunk_index`. A file holding only `#pragma once` or only comments has
a named child: the file node alone, `structured`, no warning. A UTF-8 BOM is allowed (the
grammar skips it as whitespace: the first definition's column is 3) and a decode error
decodes with replacement under one `WARN_CPP_LOSSY_DECODE` note. Every `Span` indexes the
points (`0184` D7); E2's grep for the two getters is count 0, exit 1.

**The walk** descends exactly `namespace_definition` -> its `declaration_list` (a name
pushed per segment; `nested_namespace_specifier` yields each `namespace_identifier`; an
anonymous namespace pushes nothing), `linkage_specification` -> its body (a
`declaration_list`, or the single declaration the grammar allows), `template_declaration`
(marking the class it wraps `template: true`), `preproc_ifdef`, `preproc_if`, `preproc_else`
and `preproc_elif` (both branches stay: `speed` defined in both is one node, the first kept),
and `class_specifier` / `struct_specifier` -> its `field_declaration_list` (the class name
pushed). A `compound_statement` and an `ERROR` node are never descended; everything else is
passed over.

**What becomes a node**, each in domain `app`, its id derived from the dotted path of the
pushed names plus the declarator's own qualified path, template arguments dropped: a
`class`/`struct` with a body (`attrs`: `kind`, `template`, `member_count`); a
`function_definition` with a `compound_statement` body -- a **`method`** when the declarator
path crossed a `qualified_identifier` (out-of-line; `attrs`: `scope` the dotted qualifier,
`out_of_line: true`) or the nearest container is a class body (`out_of_line: false`,
declared by its class), a **`function`** otherwise (`attrs`: `namespace`, the dotted
namespace path or `""`). No node for a forward declaration, a declared-only member, `=
default`, `= delete`, a `typedef`, a `using`, an `enum`, a `union`, a function-try-block
body, an anonymous class or struct, or anything inside a body, an `ERROR` region or a skipped
shape.

**The name** follows the `declarator` field through `function_declarator`,
`pointer_declarator`, `reference_declarator` and `parenthesized_declarator` (the first named
child where a wrapper has no field: `std::ostream& operator<<` nests its
`function_declarator` under a `reference_declarator` with none), and through a
`template_function` or `template_method` to its `name`; the leaf is an `identifier` or
`field_identifier`, a `destructor_name` (`~Motor`), an `operator_name` (`operator<<`, one
space kept only before a word operator), an `operator_cast` (its text up to its parameter
list, whitespace collapsed: `operator int`), or a `qualified_identifier` whose `name` is
recursed and whose `scope` -- a `namespace_identifier`, or a `template_type` with its
arguments dropped -- is prepended. Measured on `plant.cpp`: `ns.Motor.Motor` (no `type`
field, qualified), `ns.Motor.~Motor`, `ns.Motor.operator int` (the declarator IS the
`qualified_identifier`; no `function_declarator` anywhere), `ns.operator<<`,
`ns.Motor.clone` (`Motor*`), `ns.Box` (`template: true`), `ns.Box.take`, `ns.Box.put` once
(the primary at line 38 kept, the `Box<int>` specialisation at 43 dropped), `a.b.f`,
`hidden`, `c_entry`, `speed` once, `Run` and `run` -- 14 definitions, 15 nodes, 14 edges.

**Edges.** The file node (`attrs`: `definition_count`, `error_region_count`,
`missing_token_count`, `skipped_shape_count`) declares every `class`, every `function` and
every out-of-line `method`; a class declares each method defined in its body; a nested class
is declared by the file (the brief's rule). No other edge kind (E2, E5; and E7: in the
project holding only C++ files, the store's `edges` table holds `declares` alone after
ingest).

**A walker that raises** for anything but `OSError` is caught once around the whole read:
the file node alone with its four counts `null` and one `WARN_CPP_INTERNAL_ERROR` at
`chunk_index`, the exception's type in a one-line message.

## The four codes, recorded

Each matches `WARN_CODE_PATTERN` (F5). None is on the wire and none is in `contracts/`.
`base.py` is not edited (E9). On `0181`'s form:

| Code | When | Stage and effect |
|---|---|---|
| `WARN_CPP_NOT_CPP` | zero bytes, a NUL byte, or a parse whose root has no named child | span `None`, `chunk_index`; no node |
| `WARN_CPP_LOSSY_DECODE` | the bytes are not valid UTF-8; names decoded with replacement | non-degrading note, span `None`; the walk continues |
| `WARN_CPP_MISSING_TOKEN` | a node the grammar inserted (`is_missing`), one per token | non-degrading note, span the token's point; the stage is untouched |
| `WARN_CPP_INTERNAL_ERROR` | the walk raised (not `OSError`) | `chunk_index`; the file node alone |

The frozen `WARN_FALLBACK_REGEX` carries every `ERROR` region and each skipped macro shape,
its reason text telling the three apart (*"the grammar left an ERROR region beginning ..."*;
*"... the export-macro class head ..."*; *"... the declare-macro class head ..."*).

## The two macro shapes

Both measured at authoring (F18: `macros True 1 3 4 2` -- four `function_definition` nodes
where two are macro heads) and confirmed by this session's tree probe of `macros.cpp`.

- **(a) the export-macro class head** -- `class EXPORT_API Motor { ... };` -- the grammar
  forms a `function_definition` whose `type` is a `class_specifier` named `EXPORT_API` with
  no body, whose `declarator` is the bare `identifier` `Motor`, and whose `body` is the
  class body as a `compound_statement`, `has_error` false. The rule: a definition whose `type`
  is a `class_specifier` or `struct_specifier` with no `body` field and whose name leaf is
  an unqualified `identifier`. One fall-back naming the shape; nothing under it is read
  (`spin` is not a node). **Note for a fixture author:** with `public:` inside that
  compound statement the grammar parses the next member as a declaration with an initializer
  and the closing brace as an `ERROR`, and the body then swallows the rest of the file --
  found by the grammar probe on this session's first draft of `macros.cpp`, which was
  rewritten to F18's measured shape before any pin ran.
- **(b) the declare-macro head** -- `DECLARE_THING(Foo) { ... };` -- a `function_definition`
  with no `type` field, a `function_declarator` named `DECLARE_THING` with `Foo` as its one
  parameter, and a `compound_statement` body, `has_error` false. The rule: no `type` field,
  an unqualified `identifier` leaf, and the nearest container a file, a namespace or an
  `extern "C"` block. An in-class constructor also has no type but sits in a class body, and
  an out-of-line one is qualified, so neither matches (`ns.Motor.Motor` is a method).

A `class TCOM_EXPORT Bar : public Base { ... }` shape gives an ordinary `ERROR` region and
needs no rule (the brief's measurement, not re-probed here).

## The grammar's coverage -- measured at authoring, re-run at execution

`tree-sitter-cpp` 0.23.4 under `tree-sitter` 0.26.0: 543 node kinds; `namespace_definition`
kind 430; `qualified_identifier` kind 485. On the four in-memory samples (has_error, ERROR
count, MISSING count, `function_definition` count, class-or-struct count): `header False 0 0
3 3`; `module False 0 0 6 0`; `macros True 1 3 4 2`; `cheader True 0 1 0 0`. Both live runs
(the package's file and the brief's heredoc) matched the authoring reference byte for byte.
On the committed fixtures, by the tree probe: `plant.h` `has_error` False, 5 named children;
`plant.cpp` `has_error` False, 12 named children; `macros.cpp` `has_error` True, 10 named
children, one `ERROR` (`CALLCONV`, line 16 columns 16-24), three MISSING `;` at 1:14, 2:19
and 3:9. A `MISSING` token sets `has_error` on the root without an `ERROR` node (`cheader`),
which is why the stage is decided on `ERROR` nodes and the shapes, never on `has_error`.

## The pins, watched failing

- **Run 1** -- the import and the registration line added, the stub unchanged, all four test
  modules: pytest aborted at collection, exit 2 -- `ImportError: cannot import name
  'WARN_CPP_INTERNAL_ERROR' from 'backend.app.parsers.cpp_parser'` (the stub has no codes),
  the same shape `0184` recorded for `P17-E`.
- **Run 1b** -- the same state, the three modules that could collect: **9 failed, 17
  passed**, every failure `TypeError: CppParser() takes no arguments` at the registry's
  `factory(project_root)` call -- the stub has no factory-form constructor, so the refusal
  never reaches the placeholder arm (`0184`'s finding again, not a `ParserRegistryError`).
  Failed: `test_the_shipped_table_builds`, the census pin,
  `test_the_shipped_reader_is_built_with_the_walked_root`,
  `test_parser_for_refuses_an_unclaimed_ending`, both ingest tests, and all three census cases
  (the tool's `FILES_INDEXED` builds the registry). **The collected-set pin passed** in this
  run: it reads the table, not the built registry.
- **Run 2** -- the reader present, the registration line absent: **5 failed, 41 passed**.
  The reader's own 20 cases all passed. Failed on four readers: the census pin (`4 == 5`),
  the collected-set pin (the seven endings missing from the set), both ingest tests
  (`(0, 0) == (5, 5)`; `(1, 1) == (6, 6)`), and the `.cpp` census case (the fourth pair
  `FILES_NOT_CONTAINERS` where `.cpp (collected, not a container)` was expected).
- **Run 3** -- the import, the line and the docstring: **46 passed**, exit 0. After the
  refutation read and drill 4's added test: **47 passed**.
- `mypy backend/`: `Success: no issues found in 236 source files`, exit 0 (before run 3 and
  again after). `ruff check backend/`: exit 0, no output (before run 3 and again after).
  E11's ten suites: **349 passed**. The census module: **3 passed**.

## Mutation drills

Run at Method 10 against the staged blob `847cef6` (and `6b2e376` for drill 3), after the
refutation read, by a script that saves the bytes, applies one byte-level mutation asserted
to match once, compiles, runs the four test modules with the venv interpreter into a capture,
restores the bytes in a `finally`, and compares `git hash-object` of the restored file with
`git ls-files -s`. Every restore was equal to its staged id. Eight runs -- seven mutations, drill 4's first one run twice -- for six drills (this sentence read "seven runs" at 5b1f90b; session 2 corrected it to match the table's eight rows):

| drill | mutation | result | the pins that caught it |
|---|---|---|---|
| 1 | the `is_missing` check dropped (`elif False:`) | **caught**, 1 failed, 45 passed | the macro test (three missing notes expected, none found) |
| 2 | shape (a)'s rule dropped (`and False` for the class-type test) | **caught**, 2 failed, 44 passed | the macro test (a node named `Motor`; the fall-back count) and the C++-only ingest test (the kind counts) |
| 3 | the registration line and its import removed | **caught**, 5 failed, 41 passed | the census pin, the collected-set pin, both ingest tests, the `.cpp` census case -- run 2's five |
| 4, first attempt | the `compound_statement` type test dropped, `if body is None:` kept | **not caught**, 46 passed -- see *Deviations* | none: the mutation was a no-op on the fixtures, since `= default` and `= delete` sit outside the `body` field |
| 4, after the try-block test | the same mutation | **caught**, 1 failed, 46 passed | `test_a_function_try_block_body_adds_no_node` |
| 4b | the whole body check dropped (`if False:`) | **caught**, 4 failed, 43 passed | the header test (`copy` and the defaulted constructor become nodes; `definition_count`), the spans test, the try-block test, the C++-only ingest test |
| 5 | the `ERROR` fall-back loop emptied (`errors[:0]`) | **caught**, 2 failed, 44 passed | the macro test (fall-back lines `[5, 9, 16]`, the count of three) and the far-point test (its `ERROR` region's fall-back and the `regex_chunk` stage) |
| 6 | `.casefold()` added to the qualified name in `_Harvest.node_id` | **caught**, 6 failed, 40 passed | the case-pair pin (`Run`/`run` one id), the header, module, collapse and macro tests (every id derived from the unfolded name), the C++-only ingest test |

On drill 5 the stage pin on `macros.cpp` alone would not have fired -- the two skipped
shapes still lower the file to `regex_chunk` -- and the drill was caught by the fall-back
count and lines and by the far-point test's stage instead; the brief's naming of *"the stage
pin on macros.cpp"* is wider than what fires, and is said so here.

## In-flight choices under section 6.4 -- reversible, no public contract, each pinned

- **`member_count` counts the methods the class declares** (the class-declares-method
  edges made while its body was walked), not nested classes, which the file declares. Pinned
  by the header test (`Motor` 1, `Reading` 0) and the module test (`Box` 1).
- **An anonymous class or struct adds no node** and its body is not walked: it has no name
  to derive an id from. Not in the fixtures; named under *Not decided here*.
- **`linkage_specification` with a single declaration as its body** (`extern "C" int f()
  {}`) is visited as that declaration; the fixture uses the block form, which the ingest and
  reader tests pin (`c_entry`).
- **`template_function` / `template_method` name nodes** are followed to their `name`
  field, arguments dropped, on the same rule as a `template_type` scope. Not in the
  fixtures.
- **The MISSING note's message** names the token by its grammar type (`';'`, `'#endif'`),
  since an inserted token has no text of its own; pinned by the macro test (`"';'"` in each
  message).
- **The three fall-back reasons** carry a distinguishing phrase each (*"ERROR region"*,
  *"export-macro class head"*, *"declare-macro class head"*); pinned by the macro test.
- **The `-k` words of E6** (`macro`, `missing`, `not_cpp`, `empty`, `lossy`, `internal`,
  `past`, `byte`) are in the test names, so E6's selection is non-empty.
- **A function-try-block test was added after drill 4's first attempt**
  (`test_a_function_try_block_body_adds_no_node`, a `tmp_path` case): the grammar forms
  `int f() try { ... } catch (...) { ... }` as a `function_definition` whose `body` field
  is a `try_statement`, measured by the tree probe, and the module's
  `body.type != "compound_statement"` test is what refuses it a node. No committed fixture
  exercised that test, which is why drill 4's first mutation passed unseen (below). The
  in-class form (`K() try : a_(1) {} catch (...) {}`) puts the `try_statement` outside the
  `body` field and adds no node by the `= default` rule.

## Deviations from the brief and the execution prompt, each named here

- **Run 1's exception** was an `ImportError` at collection, then `TypeError` at the factory
  call, not the placeholder `ParserRegistryError` the brief and the prompt expected; the
  collected-set pin passed in run 1b and was watched failing in run 2 (`0184`'s precedent).
- **The fixtures were written before run 1**, at byte level, so the grammar could be probed
  on them and the pins written from their construction (line numbers, columns) rather than
  from the reader's output; the reader did not exist yet. `0184`'s precedent.
- **The first draft of `macros.cpp`** carried `public:` inside the export-macro shape and a
  comment line after the three macro lines; the grammar probe showed the body swallowing the
  rest of the file and the third MISSING token placed after the comment (line 5). Both were
  corrected to F18's measured shape before any pin ran; the comment now closes the file.
- **The module is LF** where the stub was CRLF (Method 2; the Write tool).
- **`Node` is imported** beside `Language` and `Parser`, for annotations (`0184`'s form).
- **The internal-error arm keeps the file node** with its four counts `null` (the brief fixed
  the file node; the counts are this session's reading of *"the file node alone"*).
- **`CONTEXT.md`'s passage grew by one line** (99-102 became 99-103).
- **`testdata/README.md` line 13** carries backticks around `P17-F`, the `sql/` line's form,
  where the brief's rendering could not show them.
- **The session passed 300k before its commit** -- decision 10; the meter is on the board
  row and in the hand-off.
- **The precheck was run twice** and the two outputs compared byte-identical, on the prompt's
  instruction; the brief asked for one run.
- **Drill 4 took two mutations.** The first dropped the `compound_statement` type test
  alone (`if body is None:` kept) and was **not caught**: 46 passed. The cause, from the
  tree probe, not inferred: the pinned grammar puts `= default` and `= delete` under a
  `default_method_clause` / `delete_method_clause` child that is **not** the `body` field,
  so `child_by_field_name("body")` is already `None` for both and the type test never
  decides them; it decides a function-try-block, which no committed fixture held. Two
  things followed, both recorded above: the function-try-block test was added (section 6.4),
  after which the same mutation is caught; and a second mutation, the whole check dropped
  (`if False:`), which is the brief's reading -- *"the compound_statement body check
  dropped so a defaulted member gets a node"* -- was run as drill 4b and caught by the
  header pin. No pin was widened; the module did not change.
- **A fifth pin moved, outside the write_set** (decision 11): `test_ingest_dispatch.py`'s
  placeholder test, re-pointed from `CppParser` to `CSharpParser` in two lines after the
  second session's preflight caught it -- the one test of 3,000 this block broke without
  naming it. The write_set was widened by one path on the operator's answer; no pin was
  weakened; the module did not change.

## Forwards -- true now, false later, named so they are not rediscovered

- **The bundle's collection of the grammars** (brief F17; `0184`'s forward, now two
  grammars). `installer/build_backend.py` names ten `uvicorn` modules as hidden imports and
  nothing else; `tree_sitter` is absent from it (exit 1). PyInstaller follows module-level
  imports, so `tree_sitter_cpp` should reach the bundle by construction, but no gate builds
  the bundle. **The proof that the installed backend loads both grammars is owed by `P17-P`
  or `P17-Y`.**
- **`0184` D1 and `0185` D10** -- the v2.2 re-record and the refutation-read-before-the-live-
  run order -- are `P17-F2`'s (decision 1).
- **The compiler path** is `P17-F4`'s spike first (decision 9) and the final version's
  product work (decision 3's first remark); `P17-F3` (call names as plain text) is not on the
  board and is the spike record's to open or not.
- **The two product-direction remarks** (decision 3's second and third) are recorded, not
  decided: a second CUI-approved variant; the deployment dynamics.
- **`testdata/README.md` line 12** names `csharp/`, a directory that does not exist --
  `P17-G`'s, left as the brief instructed.
- **`ROADMAP.md` line 53's row count** is stale by design (`0077` D8); not edited.
- **The registry's docstring** now says *"one Wave 6 module"*; `P17-G` trues it to none.
- **`test_parser_registry.py`'s module docstring** names `P17-G` and `P17-Q` as the rows
  still to move the census pin.
- **`test_ingest_dispatch.py::test_a_refused_table_fails_the_job_before_anything_is_read`**
  now leans on `CSharpParser` being a placeholder whose `name` raises. **`P17-G` breaks it
  the moment the C# reader is real** and must move it (a local fake, or
  `test_parser_registry.py`'s `_PLACEHOLDERS` form) -- decision 11.

## Not decided here

- **Call edges and call-site data** -- `P17-F3` not added; `P17-F4`'s spike decides between
  exact arrows (clang) and plain-text call names.
- **Declared-only members, forward declarations, defaulted and deleted members, typedefs,
  aliases, enums, unions** as nodes.
- **Recovery of a class behind an export macro** (Q4's declined third option): the shape is
  skipped and named at its line.
- **`.inl`, `.ipp`, `.tpp`, `.c`, `.c++`, `.h++`** (Q2; F2).
- **A `namespace` node kind** -- `NodeKind` has none (F6); namespaces are path segments only.
- **Cross-file class identity** -- a method's class is usually defined in another file, and
  a node id is per file; no edge joins them.
- **Whether every qualified definition stays a `method`** once a corpus exists (the grammar
  cannot tell `ns::f` from `A::m`).
- **Anonymous classes and structs; friend definitions in a class body; local classes and
  lambdas; function-try-block bodies** -- none is a node.
- **`member_count` including nested classes** -- it counts declared methods (section 6.4
  above).
