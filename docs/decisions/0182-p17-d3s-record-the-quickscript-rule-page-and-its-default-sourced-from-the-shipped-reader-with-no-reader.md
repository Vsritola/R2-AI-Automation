# 0182 — `P17-D3`'s record: the `quickscript` rule page and its default — the second page, sourced from the shipped reader, with no reader of its own

- **Status:** accepted
- **Date:** 2026-09-17
- **Block:** `P17-D3`, lane `L2`, `attended`. It adds the second rule page and the first for a
  language other than Structured Text, `backend/prompts/rules/quickscript_wonderware.md`, makes
  it the shipped default for `quickscript` in `DEFAULT_RULE_SETS`, and moves the pins that named
  one page and one default. **Not lane L1:** nothing under `backend/app/graph/` or
  `backend/app/routes/ingest.py` is in the block diff. **Not an envelope row:** a new default
  changes `/config/rules`' response values, not its schema, and `contracts/` is not edited.
  **No reader:** nothing puts the page into a prompt (`0181` decision 2, binding).
- **Model:** Opus 5 (`claude-opus-5`) — Q4's answer and `0175` decision 7's default. No
  frontier floor applies: no `run-block` section 5 surface is touched — no prompt, no
  untrusted-content declaration (brief F25), no contract. The brief was also authored on
  Opus 5, at `0f2723c`.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-17, in four
  plain-language determinations Q1 to Q4 (decisions 1 to 4), Q1 put alone and first. All four
  took the recommended option, all four are binding, and **none was re-put**. One more question
  was put and answered during execution: the split (decision 5).
- **Helpers:** none, and **the question was not put** — the session prompt read *"Execute
  P17-D3 from its brief solo no helpers"*. Ultracode was flagged on and the workflow-authoring
  reference was loaded in the same message; the prompt governed.
- **Executed in two sessions**, under `0176`'s LOCAL-ONLY pause: no push, no ledger entry, no
  CI watch. The first — this record's — ran the preconditions, the pins watched failing, the
  page, the default, the drills and the refutation read, and wrote this record and the board
  row. The second assembles the evidence and closes (decision 5). The block's opening commit is
  `OPEN=0f2723cfa23ba5d4f05f8467f711ce364de53475` in both.
- **Supersedes / amends:** **none superseded.** It **discharges `0178` standing obligation 1
  for `quickscript`** — a page on that record's shape and a default for the language in the
  same change — as `0181` decision 1 re-assigned that half of the obligation from `P17-D2` to
  this row. It does not touch the other half, the reader, which `0181` decision 2 gave to
  `P17-S`. `P17-E`, `P17-F` and `P17-G` keep adding their own pages and defaults.

---

## Decision 1 — Q1: one row, about 230k

**Answered at the authoring gate: *"One row, about 230k (Recommended)"*.** Put alone and
first, because the size by parts, with the session preamble counted, passed `0161` decision
18's 200k target and its options named this row.

**As applied:** one row, one record, one evidence file. The number was binding as the row's
estimate. It was exceeded: at the end of the code half the session measured about 260k tokens,
with the record, the evidence and the close still to come, and put a split (decision 5).
**Declined:** two rows, page first and then its default (about 190k and 150k); one row with a
planned hand-off (about 340k across two sessions).

## Decision 2 — Q2: the page says only what the reader does

**Answered: *"Only what the reader does (Recommended)"*.** Every statement on the page rests on
the shipped QuickScript reader — its code and docstring, its tests, its fixtures — or on a fact
the repository already states: the graph's case-folding note (`graph/models.py`) and the
blueprint's name for the scripts (`BLUEPRINT_V2_5.md` line 27). The page says once that its
syntax follows the vendor's 2007 guide as the reader does and that nothing on it has been
checked against a running InTouch.

**As applied:** the page holds the brief's twenty-five statements S1 to S25, none dropped and
none added (the section-by-section list below). The five points the option named are left off —
operator precedence, `DIM`'s default type, a local hiding a same-named tag, sixteen arguments,
string comparison — and listed under *Left off the page*. **The later cost, as put and
accepted:** once `P17-S` lands this page reaches the AI that writes scripts, and a thin page is
the price of every line being re-derivable. **Declined:** *"Also the guide's forms, marked
unverified"*.

## Decision 3 — Q3: only forms no source disputes

**Answered: *"Only forms no source disputes (Recommended)"*.** The page steers toward forms that
stay valid whatever the open checks find.

**As applied:** each `IF` closed by its own `ENDIF`; a further condition written as a new `IF`
inside the `ELSE`, with its own `ENDIF`; `FOR ... NEXT` as the way to write a loop; the name
shape stated as the reader's. Nothing on the page claims that `ELSE IF` with one `ENDIF` or
`WHILE` is invalid, states the wider tag-name alphabet either way, mentions the printout or
`.txt`, or rests on X1 (the level a link is made at) or X2 (an `@ScriptType` outside the list).
Each is listed under *Left off the page* with the candidate that owns it. **Declined:**
*"Today's behaviour, marked under review"* and *"Leave them all off"*.

## Decision 4 — Q4: the executing model is Opus 5

**Answered: *"Opus 5 (Recommended)"*.** Both sessions run on Opus 5 (`claude-opus-5`).
**Declined:** *"Fable 5.1"*.

## Decision 5 — the split at execution: write the record, then split

**Put at execution, 2026-09-17, at about 260k tokens**, after the page, the default, the pins,
runs 1 to 3, ruff, mypy and the three drills, with everything staged and nothing committed:
finishing in one session projected about 330k, past the brief's 300k line. **Answered: *"Write
the record, then split (Recommended)"*.**

**As applied:** this session ran the refutation read, wrote this record and trued the board row
with its proof pointer, and commits them with the page and the code, LOCAL ONLY, then
forward-appends a hand-off to the brief. A fresh session assembles the evidence from this
session's captures, runs preflight and closes — the evidence commit, preflight and the close in
one turn, never split between. **Costs stated and accepted:** about 130k more tokens overall for
the second session's start-up, and this session still ends near 300k. **Declined:** *"Split
now"* (about 170k more, the record's sources re-read by a session that did not write the page)
and *"Finish here, about 330k"*.

---

## The page, as shipped

`backend/prompts/rules/quickscript_wonderware.md`, stored blob `124124c`: the five-field header
(`id: quickscript_wonderware`, `version: 1`, `language: quickscript`, `vendor: wonderware`,
`title: Wonderware InTouch QuickScript, one script per text file, as the QuickScript reader
reads it`), exactly four lines beginning with a hash and a space — the four sections in
`RULE_PAGE_SECTIONS`' order, and no fifth — 91 lines, 0 non-ASCII bytes, 0 NUL, 0 CR. The
vendor token `wonderware` is the row's, from the blueprint's own name for the scripts (brief
F15); it was not put to the gate.

## The page's sources, section by section

Each statement is the brief's entry of the same id, as worded on the page. Examples quoted on
the page are copied from a fixture under `testdata/quickscripts/` or from a test in
`backend/tests/parsers/test_quickscript_parser.py`, and from nowhere else.

- **Identifier rules.**
  - S1, keywords matched whatever their case, and the nineteen **the reader reads**:
    `_KEYWORDS`, folded in `_tokens`; `test_keywords_are_not_references_and_system_tags_are`
    writes `if`, `and`, `not`, `mod`, `then` and `endif` in lower case.
  - S2, tag names matched whatever their case: `graph/models.py` line 99 (*"HMI tag
    dictionaries are case-insensitive"*) and line 104 (`hmi` in `CASE_FOLDING_DOMAINS`).
    Nothing about link confidence.
  - S3, the name shape, stated as the reader's form and not the vendor's rule: `_IDENTIFIER`.
  - S4, `Tag.Dotfield` and the tag before the first `.`: `_References.reference`;
    `test_a_dotfield_keeps_its_tag_name_as_the_reference`; `Overview_OnShow.vbi`'s
    `HighLevelAlarm.Alarm`.
  - S5, `AccessName:Item` as a remote reference: `_TOKEN_RE`'s `remote` group;
    `test_the_data_change_script_keeps_remote_references_and_literals_apart`;
    `BatchCount_DataChange.vbi`'s `PLC1:Motor_Run`.
  - S6, `DIM Name AS Type;` and the four types **the reader reads**: `_TYPE_NAMES` and the
    `dim` arm of `_read`; `test_locals_are_excluded_from_every_reference_key_after_their_dim`.
  - S7, a QuickFunction's parameters as names inside it: `_read_header`'s `params`;
    `test_a_quickfunction_reads_neither_its_parameters_nor_its_locals`; `ScaleFlow.vi`.
- **Container formats.**
  - S8, no container, `.vbi` or `.vi` in any case: `suffixes` and `can_parse`;
    `test_the_reader_is_a_parser_and_can_parse_reads_nothing` (`SCALE.VI`); `0181` decision 3.
  - S9, binary files by the vendor's own list, and the community convention: the reader's
    docstring, lines 11 to 20.
  - S10, the header — the first comment opening `{>`, one `@Field value` line per field,
    closed by `{<}`; a later `{>` comment is ordinary; the eight `@ScriptType` values in any
    case and the three community spellings; `@Name`; one `@Param` line per parameter, shown as
    `ScaleFlow.vi` writes it; other fields kept as written; a repeated field other than
    `@Param` keeping its first value: `_read_header`, `_SCRIPT_TYPES`, `_SCRIPT_TYPE_ALIASES`;
    `test_the_header_names_the_script_and_its_type`,
    `test_a_repeated_header_field_keeps_its_first_value_with_a_warning`,
    `test_the_community_spellings_fold_to_the_script_types`,
    `test_a_header_that_is_not_the_first_comment_is_an_ordinary_comment`; the three headed
    fixtures. Nothing about an `@ScriptType` outside the list.
  - S11, no header, named by the stem: `quickscript_parser.py` line 677; `Startup.vi`. The
    no-header case alone.
  - S12, recognition: lines 577 to 590 and `_RECOGNISED_START_RE`;
    `test_a_file_that_is_not_a_script_yields_no_node_and_one_note`,
    `test_comments_and_strings_do_not_make_a_file_a_script`.
  - S13, the decode ladder and CRLF: `_decode_text`;
    `test_the_decode_ladder_matches_the_st_readers`, `test_crlf_and_lf_files_give_the_same_spans`.
- **Idiom and naming conventions.**
  - S14, `{ ... }` comments that span lines and do not nest, `"..."` strings, braces never
    blocks: the docstring line 30 and `_mask`;
    `test_comments_and_strings_do_not_make_a_file_a_script`.
  - S15, `;` and several statements on a line: `_pieces`;
    `test_statements_split_at_then_and_else_and_after_a_for_line`.
  - S16, `Name = expression;`, `==`, and the tokens read as operators: the assignment arm of
    `_read`; `_TOKEN_RE`'s `op` group; `Overview_OnShow.vbi`'s `IF PumpRunning == 1 THEN`. No
    precedence and no meaning beyond `=` and `==`.
  - S17, numbers: `_TOKEN_RE`'s `number` group; `60` from `Overview_OnShow.vbi`, `100.0` from
    `ScaleFlow.vi`, `0x0F` and `1E-3` from the keyword test.
  - S18, the branch, every `IF` with its own `ENDIF`, the nested form, and the unbalanced
    report: the balance arms of `_read`; the nested example is
    `test_statements_split_at_then_and_else_and_after_a_for_line`'s first line;
    `test_an_unbalanced_block_warns_lowers_the_stage_and_still_reads` (`no_endif`, `stray`).
  - S19, the loop on its own line, `STEP` optional, `NEXT;`, `EXIT FOR;`, the loop writing
    its name: `_pieces`' FOR line and the FOR arm of `_read`; the keyword and split tests;
    `BatchCount_DataChange.vbi`.
  - S20, `CALL` in a statement or an expression, and a name before `(` without `CALL` as a
    standard function: `scan`'s `call` arm;
    `test_only_a_call_statement_or_expression_yields_calls`; `Overview_OnShow.vbi` and
    `BatchCount_DataChange.vbi`.
  - S21, `RETURN value;`: `_KEYWORDS`; `ScaleFlow.vi`.
- **Vendor quirks.**
  - S22, which scripts the page covers, and ArchestrA / System Platform object scripting not
    described: `BLUEPRINT_V2_5.md` line 27; `_SCRIPT_TYPES`.
  - S23, the 2007 guide, and nothing checked against a running InTouch: the reader's
    docstring, lines 11 to 22; `testdata/quickscripts/README.md`.
  - S24, `$Second` and `$Minute` read like any tag: the keyword test; the fixtures' README
    (*the system tag `$Second`*). Not that every `$` name is a system tag.
  - S25, one argument after a space: the one-token arm of `_read`; `Overview_OnShow.vbi`'s
    `Show "Overview Trend";`.

**Worded narrower than the brief's entry, each because the source is narrower:**

- **S12** says the first non-blank character outside comments and strings *is a letter, `_` or
  `$`*, not that the first token *is a name*: `_RECOGNISED_START_RE` is `\s*[A-Za-z_$]`, which a
  keyword such as `IF` also meets.
- **S15** says *a* statement ends with `;`, not *every* statement: the `IF ... THEN` line, the
  `ELSE` line and the `FOR` line carry none in the fixtures. A first draft added *"The `FOR`
  line below is the one line written without it"*; it was false for the same reason and was
  removed before the page was first loaded.
- **S10** shows `@Param RawFlow Real` rather than stating an order `@Param Name Type`: the
  reader takes the first word that is not a type name
  (`test_a_quickfunction_parameter_name_is_the_first_word_not_a_type`).
- **S22** says ArchestrA / System Platform object scripting *is not described here*, not that
  it *is a different language*: the blueprint names it beside the scripts and says nothing
  more of it.

## What the refutation read changed

The read (brief Method 11) opened each cited line against the page as first written, stored as
blob `e0e8835`, looking for a claim wider than its source. Five sentences changed; no heading,
no statement id and no byte class moved, and the result is blob `124124c`:

1. **S1** — *"The keywords are ..."* became *"The keywords the QuickScript reader reads are
   ..."*. As first written it stated the reader's list as the language's, which says `WHILE` is
   not a keyword — a Q3 point.
2. **S6** — *"The types are ..."* became *"The types the reader reads are ..."*, for the same
   reason.
3. **S3** — *"not a list of every character a tag name may hold"* became *"not the vendor's
   rule for tag names"*. The first wording implied the wider alphabet exists, which Q3 leaves
   off in both directions.
4. **S9** — the binary-files statement now says it rests on the vendor's own list of an
   application's files (the reader's docstring, lines 15 and 16), not on the 2007 guide.
5. **S23** — *"The forms on this page follow the vendor's guide"* became *"The syntax on this
   page follows ..."* with *"Nothing on this page has been checked against a running
   InTouch"*: the endings and the header on the page follow the community extension, not the
   guide.

A second wording fix was made before the first load: S2's *"`hmi` tag dictionaries"* became
*"HMI tag dictionaries"*, as `graph/models.py` line 99 writes it. Step 5's pins were re-run
after the read (102 passed; 2 passed, 88 deselected) and drills 2 and 3 were run again on blob
`124124c`, each caught.

---

## Left off the page

| Point | Why left off | Owner |
|---|---|---|
| Operator precedence; `DIM`'s default type; a local hiding a same-named tag; sixteen arguments; case-insensitive string comparison | the 2007 guide only, no reader behaviour behind them; named in Q2's option | none — a later row, once checked |
| Booleans as `0` and `1`; QuickFunction calls not nesting; indentation having no meaning; no subroutines inside a script; a statement spanning lines | the 2007 guide only (`0181`'s *What was read on the web*), no test behind them (Q2) | none |
| `ELSE IF` with one `ENDIF`; `WHILE`; the wider tag-name alphabet; the printout; `.txt` | disputed or undescribed (Q3) | the candidate *Check the QuickScript reader against a real script and a real printout* |
| X1 — the level a link is made at | under review, and graph behaviour rather than language (Q3) | the candidate *Review `P17-D2`'s three execution-time corrections* |
| X2 — an `@ScriptType` outside the list | under review (Q3) | the same review candidate |
| Changing only what a request calls for; keeping indentation and naming | `st_twincat.md` took this from `generate_st.md`, the ST template; no QuickScript source exists | none — `P17-S`'s gate, if wanted |
| How a script is written back into a file | no source: no path writes a QuickScript back | none |
| Which graph node kind a script becomes; the reader's warning codes | product behaviour, not the language | none |

---

## The code and the pins

- **`backend/app/rule_library.py`:** `DEFAULT_RULE_SETS` is
  `{RULE_LANGUAGE_ST: "st_twincat", RULE_LANGUAGE_QUICKSCRIPT: "quickscript_wonderware"}`. Its
  comment says `quickscript`'s entry came from `P17-D3`, not its parser row (`0181` decision 1),
  and that `sql`, `cpp` and `csharp` stay `unset` until `P17-E`, `P17-F` and `P17-G` each add
  theirs. The module docstring's *"nothing consumes it before the parser rows land (Q7)"* now
  names `P17-S`, the reader of every page (`0181` decision 2). Nothing else in the module moved.
- **`backend/tests/test_rule_library.py`:** the folder pin lists both files and asserts neither
  is among the top-level files; a load test for `quickscript_wonderware` beside `st_twincat`'s;
  the sections pin and the ASCII pin are parametrized over `PAGES`, every page on disk at
  collection, so a later page is checked by both with no pin edit — measured, the loader
  enforces sections but not ASCII; the listing test is renamed
  `test_the_listing_is_exactly_the_two_pages`; the default-map pin expects both entries.
- **`backend/tests/test_rules_config_route.py`:** `SHIPPED` reads `quickscript` as
  `quickscript_wonderware` with source `default`; the resolver docstring says three languages
  have no page; the default-map assertion expects both entries; the saved-`st` test expects
  `quickscript` `default` and asserts `sql` `unset`, so the unset case is still pinned; the
  library lists both pages; the POST response's `effective` is compared with `SHIPPED`'s; and
  **the mirror wrong-language case** `{"st": "quickscript_wonderware"}` joins the three existing
  wrong-language cases — the file model, the shared validator, and the `422`.
- **`backend/tests/test_envelope_freeze.py`:** the `/config/rules` producer test's library ids
  and `sources.quickscript` move as `SHIPPED` does, edited at byte level because the file is
  CRLF (CR=LF=4099 before, 4102 after). Its docstring stays true.
- **`backend/prompts/README.md`:** line 27 names `st_twincat.md` first and
  `quickscript_wonderware.md` second, edited at byte level (CRLF, CR=LF=34 before and after).

**Watched failing.** Run 1, with the pins edited and neither the page nor the default present:
`test_rule_library.py` 4 failed, 58 passed (the folder listing, the new load test, the listing
ids, the default map); `test_rules_config_route.py` 9 failed, 29 passed (every test compared
against `SHIPPED`, the saved-`st` test and the POST test); the freeze module's rules tests 1
failed, 1 passed, on the library ids. Run 2, after the page and before the default:
`test_rule_library.py` 1 failed, 63 passed (the default map alone); the route module 9 failed,
29 passed as before; the freeze test 1 failed, now on `sources`. Run 3, after the default: 102
passed, and 2 passed with 88 deselected.

**What could not fail first, stated rather than hidden:**

- **The two widened pins** see only `st_twincat` until the page exists, so no run could show
  them failing for it. Drills 2 and 3 are their watched failures.
- **The mirror wrong-language cases** pass before the page exists, because `quickscript_wonderware`
  is then an unknown id. Once the page exists they are wrong-language refusals, captured
  directly: the `quickscript` slot accepts the page and the `st` slot refuses it with *"st: rule
  page 'quickscript_wonderware' is for language 'quickscript', not 'st'"*.
- **The POST test's `effective` line** was written as `dict(SHIPPED["effective"],
  st="st_twincat")` in runs 1 and 2. `mypy backend/` refused it (one `call-overload` error,
  `SHIPPED`'s values inferring as `object`) — fix attempt 1 of 2 — and it became the equal
  comparison with `SHIPPED["effective"]`, since saving `st_twincat` leaves the effective map
  unchanged. Runs 1 and 2 watched the earlier spelling fail; drill 1 watched the final
  spelling fail.

**The other suites, unchanged:** `test_structured_output.py`, `test_repair.py`,
`test_verification.py`, `test_contracts.py` and `test_quickscript_parser.py`, 251 passed.
`ruff check backend/` exit 0; `mypy backend/` exit 0 after the fix, 218 source files.

## The three drills

Each file was staged first, broken, run, restored from saved bytes, and its `git hash-object`
compared with the staged blob id.

1. **The default map** — `quickscript`'s value set to `"st_twincat"` in `rule_library.py`:
   `test_every_shipped_default_names_a_page_of_its_own_language` failed, and the route module 8
   failed, 30 passed. Restored to blob `39b14e9`.
2. **The section check** — the page's `# Container formats` and
   `# Idiom and naming conventions` headings swapped: the loader refused the page, and the load
   test, the sections pin for `quickscript_wonderware`, the listing and the default map failed,
   4 failed, 60 passed. Run on blob `e0e8835` and again on `124124c`, each restored.
3. **The ASCII check** — one `U+00A7` written into the page body at byte level: the ASCII pin
   failed for `quickscript_wonderware` alone, 1 failed, 63 passed, while the load test and the
   sections pin passed — the loader does not read a page's bytes, which is why the pin is
   needed. Run on both blobs, each restored.

---

## Forwards — true now, false later, named so they are not rediscovered

- **The frozen contract prose *(st: st_twincat)*** — one hit each in `contracts/openapi.json`
  (line 3206) and `contracts/schemas/RulesConfigView.schema.json` (line 4) — names one shipped
  default; there are two from this block. The freeze test pops `title` and `description` before
  comparing, so it cannot see the prose. An edit under `contracts/` takes its own record.
- **The contract prose *"Nothing reads the selection before the parser rows P17-D to P17-G,
  each the first reader of its own page (0178 Q7)"*** (`contracts/openapi.json` line 3206) is
  stale since `0181` decision 2: the reader of every page is `P17-S`.
- **`backend/app/config_store.py` line 744** (*"the parser rows are its first readers outside
  that route"*), **line 758** (*"until its parser row adds a page and a default in the same
  change"*) and **`backend/app/routes/config.py` line 755** (*"no adapter consumes it before
  `P17-D` to `P17-G`, each the first reader of its own page"*) carry the same stale wording.
  Both files were forbidden here. The same wording in `rule_library.py`, lines 49 and 105 at
  the brief's baseline, was trued by this block.
- **No row owns these four.** They are named, not assigned.

## Not decided here

- **Any reader of the page, and any prompt change** — `P17-S` (`0181` decision 2).
- **The `/config/rules` page control** — `0178` Q9's candidate.
- **The points left off the page** — the table above, each with its owner or none.
- **Whether the page's steering changes once the open checks land** — for example, whether
  `ELSE IF` with one `ENDIF` becomes a form the page may show. That is the check-later
  candidate's to find and a later row's to write.
- **An edit to the contract prose** — its own record.

## Consequences

- `GET /config/rules` lists two pages, and `quickscript` reads `quickscript_wonderware` with
  source `default` instead of null and `unset`. The installer packs `backend/prompts` whole, so
  the installed product carries the page with no installer change (brief F8).
- **Nothing an engineer sees changes otherwise:** no ingest path, prompt, or context builder
  imports the library (brief F7), and the AI does not see the page until `P17-S`.
- A later page for `sql`, `cpp` or `csharp` is checked by the sections pin and the ASCII pin
  with no pin edit.
- `0085` decision 2's context-reset precondition is **not** met after this block: `P17-S` is
  `spec:-`, so a fresh process starts the next row.
