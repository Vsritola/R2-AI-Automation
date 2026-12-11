# 0178 — `P17-B`'s gate record: the rule-library footing — a rules folder, its first page, a loader — and the 5.0.0 envelope opens for `/config/rules`

- **Status:** accepted
- **Date:** 2026-09-16
- **Block:** `P17-B`, lane `L2`, `attended` — the rule-library footing `0034` deferred,
  `0175` decision 8 scheduled, and `0177` decision 2 made an envelope-opening row by moving
  the library's listing and selection surface here from `P17-A`. It keeps the division of
  labour `0081` D4 → `0087`, `0128` D3 → `0131` and `0175` D4 → `0177` used: the frozen HTTP
  envelope is halt-grade under `CLAUDE.md`, so the exact delta takes its own record, written
  by the block that lands it, **against the contract rather than against prose**.
- **Model:** Fable 5.1 (`claude-fable-5-1`), the operator's per-row override under `0175`
  decision 7, answered at the brief's authoring gate (Q8 below). Opus 5, the recorded
  default, was put first. No frontier floor applies: after Q7 the row changes no prompt and
  builds no self-editing half.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-16 (Fable 5.1,
  solo), in nine plain-language determinations Q1 to Q9, one of them (Q1) put three times.
  Those answers are binding on the executing session and were **not re-put**. This record
  restates each **as applied**, with the eleven determinations the brief derived from records
  and listed so the operator could object before execution; no objection was raised. The
  executing session ran under `0176`'s LOCAL-ONLY pause: no push, no ledger entry, no CI
  watch.
- **Helpers:** none, and **the question was not put** — the session prompt read *"solo no
  helpers"*, `0132`'s prompt-forbids form, not a decline. Ultracode was on and the
  workflow-authoring reference was loaded in the same message; neither carries the answer.
- **Supersedes / amends:** **amends `0175` decision 4** — its *"rule-library surface —
  selection and listing, on the `/config/*` machinery"* line, which `0177` decision 2 moved to
  this row, is now discharged as exactly one path, two operations and two
  `components.schemas` entries, declared and served in one change (decision 10 below).
  **Amends `0034` decision 3** — the candidate bullet that record placed on the board is
  discharged by this block; two narrower candidates take its place (decisions 1 and 9), and
  `0034` decision 4's flag on the self-editing half stands untouched. `0031` decisions 5 and
  6, `0090` decisions 2 and 3, `0111` decisions 1 to 3, `0132` decisions 2, 3 and 6 and
  `0177` decisions 9 and 10 are the forms this record copies and does not change.

---

## Context — measured at execution, from `7de1019`

**The brief's twenty-four facts were re-derived at session open, before any edit, and all
twenty-four read OK** — `precheck: OK -- 24 fact(s): 24 OK, 0 DRIFT`. The five load-bearing
facts held: the served-equals-frozen pin holds both directions (F1); the `/config` prefix pin
listed exactly six paths (F2); the seam still drops every front-matter key but `id` and
`version` and still takes a `directory` keyword (F5); both censuses of `backend/prompts` glob
its top level only (F6); and the installer still packages the folder whole (F19). The
highest-numbered record was `0177`, so this record is `0178` as the brief predicted (F17). No
halt condition fired.

**The order the brief fixed was followed, and each pin was watched failing before it moved**
(`P17-B`'s evidence, sections 6 to 8). The scanner was factored out first and the three
template suites ran green and unchanged — 213 tests — before anything else was written. After
the handlers existed and before the contract moved, the served-equals-frozen pin failed
naming exactly `/config/rules` as served-not-frozen, with the `API_VERSION` pin green in the
same run. After the contract moved and before any pin edit, exactly two pins failed: the prefix
pin naming `/config/rules` at index 4 against `/config/sitl`, and the operations count at
`assert 50 == 48` — the two the brief's E5 and F10 named. After the amendments, the freeze
test, the contract test, the ERROR_HELP census and the two new test files pass together (247
tests), and nineteen mutation drills are all caught with every mutated file restored
byte-for-byte.

**Two things the brief did not predict, neither a halt.** First, the working copy of
`llm/structured.py` came back CRLF from a `git checkout --` restore under `core.autocrlf=true`
(the session had to restore it once, after a scratch script carried real CR bytes into the
splice); the stored blob is LF either way and no gate reads `backend/**`'s endings, so the
refactor was applied preserving whatever ending the file had and the evidence records both
counts. Second, the brief's determination 8 counts *"three wire models"* in `routes/config.py`;
as applied there are four classes there and one in `config_store.py`, because the selection
shape must be shared by the request and the file model for the same library check to run in
both (determination 5) — `MysqlConnection`'s precedent, recorded as applied in decision 11.

---

## Decision 1 — Q1: a rule set is a written page with a header; the data-file profile is a recorded later upgrade

**Put three times.** The first form was answered *"I need a simple breakdown of the
choices"* and was re-put in plain terms. The plain form was answered *"Is there any big
advantages to the  data file?"*, and the honest answer was given before the third put: the
data file is the only shape under which adding a vendor never means editing Python, and its
lists can be machine-checked where a page's prose cannot; but that pays off only once the
parsers are rewritten to read it, which is not this row, so in this row it would buy
validated lists that nothing reads. **Answered: *"Lets do a written. Page, but document the
data file option as something that later we might need to upgrade to"*.**

**Applied.** A rule set is one Markdown file, `backend/prompts/rules/<id>.md`: a `---` fenced
`key: value` header of exactly five fields — `id`, `version`, `language`, `vendor`, `title` —
and a body that opens with four level-one sections in blueprint section 17.6's own words and
order, `# Identifier rules`, `# Container formats`, `# Idiom and naming conventions`,
`# Vendor quirks`, each non-empty, with further sections permitted after the fourth. Text
before the first heading is refused, so a page *is* its four sections. The data-file profile
is **not designed here**: it is named in *Not decided here* and as a candidate bullet on the
board carrying this record's number, in the operator's own words. The header can gain
machine-readable lines by a later record without changing the file format; the parser rewrite
that would read them is its own row when wanted.

## Decision 2 — Q2: the pages live in `backend/prompts/rules/`

**Answered: *"A rules/ subfolder inside the shipped prompts folder (Recommended)"*.**

**Applied.** `rule_library.RULES_DIR` is `PROMPTS_DIR / "rules"`. The installer packages
`backend/prompts` whole as one `--add-data` directory and its bundle check witnesses the
folder by finding `generate_st.md` anywhere in it (F19), so the subfolder ships with no change
under `installer/`, which was `forbidden` and is not in the staged set. Both censuses of the
folder — `test_repair.py`'s exact eight-name list and `test_verification.py`'s — glob the top
level only (F6), so neither moved and `test_rule_library.py` counts the page instead. The
README gains one section saying so. **Only files reviewed in this repository can ever reach a
prompt:** the user-writable location and the shipped-plus-overlay shape were each put with
their cost — once any reader exists, whoever can write that folder can write the AI's
instructions, the join `0034` decision 4 and `0031` decision 5 flag — and each halts for its
own record. Adding a page is a release.

## Decision 3 — Q3: one active page per language

**Answered: *"One active page per language (Recommended)"*.**

**Applied.** The selection is a five-slot table, language → page id, over the five language
tokens `st`, `quickscript`, `sql`, `cpp`, `csharp` (determination 3). A second vendor for one
language is a second page; switching is one slot. Two vendors cannot be active for one
language at once, and nothing today can tell a file's vendor, so nothing could act on it if
they could.

## Decision 4 — Q4: one new address, `/config/rules`

**Answered: *"One new address, /config/rules (Recommended)"*.**

**Applied.** `GET /config/rules` returns the listing — every page's `id`, `version`,
`language`, `vendor`, `title` — and the selection in `/config/llm`'s and `/config/rag`'s
three-part form, `effective`, `sources`, `saved`. `POST /config/rules` replaces the selection
whole (`0090` decision 2). The cost stated at the gate is the cost paid: the prefix pin 6 → 7,
the pair tuple 22 → 24, `ALL_SCHEMA_FILES` 38 → 40, the operations count 48 → 50, a seventh
fixed-key file, and this record (decision 10). The two-address shape and the
fields-on-`/config/llm` shape were each put with their cost; the latter changes an existing
schema, which the census counts as a halt, not an addition.

## Decision 5 — Q5: a version number on every page, shown in the listing

**Answered: *"A version number on every page, shown in the listing (Recommended)"*.**

**Applied.** Each page carries `version: N`, a positive integer, the same stamp and the same
check the templates carry (`0031` decision 6) — the seam's own check, reached through the
page loader. The listing shows it. **The update mechanism stays where `0034` left it**:
undecided. This row lays the number a later mechanism can compare; there is no way to select
an older version and two versions of one page cannot coexist.

## Decision 6 — Q6: the seven templates stay where they are, untouched

**Answered: *"Stay where they are, untouched (Recommended)"*.**

**Applied.** Not edited, not moved, not listed. The seven template paths were `forbidden`;
none is in the staged set (E8, an absence with exit 1), and each staged blob id equals the id
F6 printed at the base, so the untrusted-content declaration in each did not move (`0031`
decision 5), the version pin did not move (F7), and no evaluation-harness gate is triggered
(`0031` decision 6). A rule page is knowledge; a template is an instruction set. The README's
new section explains the two sibling folders.

## Decision 7 — Q7: footing only; the parser rows are the first readers

**Answered: *"Footing only; the parser rows are the first readers (Recommended)"*.**

**Applied.** Nothing reads the selection in this row: no parser, no prompt, no adapter.
`parsers/`, `repair/`, `requirements/`, `verification/`, `sitl/` and the route modules that
render templates were `forbidden` and are not in the staged set (E10). `P17-D`, `P17-E`,
`P17-F` and `P17-G` each add their language's page and are its first readers — the
`/config/rag` → `P17-K` and `/config/mysql` → `P17-E` precedent (`0177` SO-1, SO-2). **The
cost is carried into the view's description**, in the generated schema and the contract:
*until a reader lands, changing the selection changes nothing an engineer can see.* The
alternative — appending the active page to the generation prompt — was put with its cost (a
default-prompt change under the harness gate, F7's pin rewritten, the prefix-cached system
prompt changed, the safety-critical prompt surface pulled into this row) and declined.

## Decision 8 — Q8: the executing model is Fable 5.1

**Answered: *"Fable 5.1, as P17-A ran"*.** The operator's per-row override under `0175`
decision 7; Opus 5 was put first. Cost stated: no escalation tier sits above it, so a double
halt on one gate goes to the operator rather than to a model. No such halt occurred.

## Decision 9 — Q9: the `/config/rules` page control has no owner yet

**Answered: *"No owner yet: a named candidate line, revisited when a reader lands
(Recommended)"*.** The selection is set by posting to the route until then, as
`/config/mysql`'s is today. The board gains one candidate bullet naming this record. `P17-L`
and this row were each put as the owner with their cost; neither was chosen.
`backend/app/ui/` was `forbidden` and is not in the staged set.

---

## The shapes, as applied

| Shape | Where | Fields |
|---|---|---|
| Rule page | `backend/prompts/rules/<id>.md` | header `id` (`^[a-z][a-z0-9_]*$`, equal to the filename), `version` (positive integer), `language` (one of the five), `vendor` (`^[a-z][a-z0-9_]*$`), `title` (non-empty, one line); body: the four sections in order, each non-empty, further sections after the fourth permitted, no text before the first |
| `RuleSetSummary` | `routes/config.py`, a `$def` of the view | `id` string pattern, `version` integer ≥ 1, `language` the five-member literal, `vendor` string pattern, `title` string minLength 1; `additionalProperties: false`; **the body is not served** |
| `RulesSelection` | `config_store.py`, a `$def` of both files | `st`, `quickscript`, `sql`, `cpp`, `csharp`: string \| null, each optional, blank or whitespace → null; `additionalProperties: false` |
| `RulesSelectionSources` | `routes/config.py`, a `$def` of the view | the same five keys, each `"saved" \| "default" \| "unset"` |
| `RulesConfigRequest` | `routes/config.py`, generated | `selection: RulesSelection`, required; `additionalProperties: false`; validated against the library (determination 5) |
| `RulesConfigView` | `routes/config.py`, generated | `library: RuleSetSummary[]` sorted by id, `effective: RulesSelection`, `sources: RulesSelectionSources`, `saved: RulesSelection`; all four required; `additionalProperties: false` |
| `rules-config.json` | `config_store.py`, `RulesConfigFile` | `selection: RulesSelection` defaulting to the empty table; `extra="ignore"` at the top level only; validated against the library on read, fail-closed to empty |

## The eleven determinations, as applied

1. **The seam is reused, not copied.** `load_rule_set(rule_id, *, directory=None)` calls
   `load_template(rule_id, directory=RULES_DIR)` first, so the bare-id check, the
   missing-file refusal, the front-matter checks, the empty-body refusal and the
   id-equals-filename refusal are the seam's own; it then calls `parse_front_matter()` on the
   file — a second read, the cost of reuse over a copy — for `language`, `vendor` and
   `title`, and refuses any key outside the five. Templates keep their permissive scanner:
   `test_rule_library.py` shows one file with an unknown key loading as a template and
   refused as a page.
2. **`parse_front_matter(text, *, source)` returns `(fields, body)`** with exactly the
   scanning `parse_template()` did — the fence, `key: value` lines, blank lines skipped, a
   later duplicate key overwriting, the never-closed and not-`key: value` refusals with the
   same messages — and `parse_template()` is now a caller of it that reads `id` and
   `version` and refuses an empty body as before. `test_structured_output.py`,
   `test_repair.py` and `test_verification.py` — all three `forbidden` — pass **unchanged**:
   213 tests, captured before anything else was written.
3. **The five language tokens are named after the parser modules**, `st` being
   `StructuredTextParser.name` (F18); `RULE_LANGUAGES` is a `Final` tuple in
   `rule_library.py`; the wire literal `RuleLanguage` in `routes/config.py` is written out
   and pinned equal to it, and the selection's and the sources' field names are pinned equal
   to it too, by `test_rules_config_route.py`.
4. **A shipped default per language.** `DEFAULT_RULE_SETS: Final = {"st": "st_twincat"}` in
   `rule_library.py`; `resolve_rules_selection()` in `config_store.py` reads saved (source
   `saved`), else the default if the map names one (`default`), else `unset`.
   `test_rule_library.py` pins that every default names a page in the library whose language
   is its key, so a default can never point at a page that is not there. The other four
   languages are `unset` until their rows add a page **and** a default in the same map.
5. **Validation on POST, `0132` decision 2's form:** every non-null id must name a page in
   the library and that page's `language` must equal its slot; either failure is a `422`.
   **The file model runs the same function** (`require_selection_in_library`, public because
   the route calls it), so a saved file naming an id the library no longer holds, or a
   mismatched slot, reads as the **empty** selection and the defaults apply —
   `read_stored`'s every-failure-reads-as-empty rule, fail-closed to the shipped default. The
   library is read only when a slot is set, so the module-level empty value is built with no
   import-time I/O.
6. **The listing is read from disk on every request**, top level only, sorted by id, and a
   page that fails to load fails the whole listing with a `500` — `TemplateError` is not an
   `APIException`, so it reaches the app-wide unhandled handler, whose code is already one of
   the four the pair declares. The cost, one disk read per `GET`, is trivial at one page.
7. **The first page's statements are sourced, not invented** — the section-by-section list
   is below. No new claim about the language is made.
8. **Where the code lives, `0177` decision 10's layout** — decision 11 below, with the one
   as-applied difference from the brief's count.
9. **`RulesConfigSource` is one literal of three** — `saved`, `default`, `unset` — shared
   across the five slots. No `environment` member; `test_rules_config_route.py` sets two
   `AUTOMATIONAI_RULES*` variables and shows nothing moves.
10. **Request and view stay two models**: the view already carries `library`, which the
    request must never grow.
11. **The README section** says the three things determination 11 asked for: `rules/` holds
    rule pages, not templates; a page's header carries three fields a template's does not;
    the two censuses do not descend into it, so `test_rule_library.py` counts the page. The
    `PROMPTS_DIR` comment in `structured.py` was not edited.

---

## Decision 10 — the envelope delta as applied, the arithmetic, `API_VERSION`, and the pins amended

**Added, and only this** — the seventh path under the `/config` prefix, by addition only
(`0175` decision 4):

- `GET /config/rules` → `200` `RulesConfigView`, `401`, `500`;
- `POST /config/rules` → `200` `RulesConfigView`, `401`, `422`, `500`, with a `required`
  `requestBody` of `RulesConfigRequest`;
- **`/config/verification`'s declaration key for key** — copied from `/config/mysql`'s block
  with the prose re-worded, every `401`, `422` and `500` object byte-for-byte the sibling's —
  and pinned by comparison to it rather than to a copied literal;
- `components.schemas.RulesConfigRequest` and `.RulesConfigView`, each a `$ref` to a sibling
  file **generated from its model** in `backend/app/routes/config.py` (`0090` decision 2's
  shape), the view carrying three `$defs` and the request one.

**The error codes on the two operations are exactly the four a config pair already declares**
— `ERR_INTERNAL_SERVER_ERROR`, `ERR_NO_SESSION_TOKEN`, `ERR_REQUEST_VALIDATION`,
`ERR_UNAUTHORIZED` — so no code was coined, the ERROR_HELP census stays at `119`, `with_400`
stays at `8`, and the product-derived census pin (`0172` decisions 1 and 2) agrees that the
two operations answer exactly what they declare.

**The additive-only arithmetic, re-derived by machine census over the base commit's stored
blob (`git show 7de1019:contracts/openapi.json`) and the working tree, both printed side by
side in the evidence:**

| counter | base | after | delta |
|---|---|---|---|
| paths | 39 | 40 | +1 |
| `components.schemas` | 51 | 53 | +2 |
| operations | 48 | 50 | +2 |
| declared response codes | 191 | 198 | +7 |
| operations with a body | 24 | 25 | +1 |
| `with_400` | 8 | 8 | 0 |
| schema files under `contracts/schemas/` | 51 | 53 | +2 |
| existing operations whose declaration changed | — | 0 | — |
| existing `components.schemas` entries changed | — | 0 | — |
| existing schema files changed | — | 0 | — |
| every removed counter (paths, operations, schemas, response codes, files) | — | 0 | — |
| `info.version` | `1.0.0` | `1.0.0` | same |

Every number matches the brief's E3 prediction. **`API_VERSION` does not move.** It is the
IPC contract version, halt-grade per `0077` decision 6; additive change does not touch it;
`backend/app/version.py` was `forbidden` and is not in the staged set (E4, an absence with
exit 1); `test_api_version_did_not_move_when_the_envelope_opened` holds `info.version` to it.
It is **re-derived against the contract at `P17-Z`**, a derivation and not a citation, as
`0175` decision 4 requires.

**Pins amended — four — each named so the edit cannot be mistaken for a weakening, each
watched failing before it moved (Context above, evidence sections 6 to 8):**

- `test_the_only_config_path_is_the_one_the_record_authorises`: **six → seven**, with an
  *"amended, not weakened"* paragraph naming this record, `RULES_CONFIG_PATH` defined on
  `MYSQL_CONFIG_PATH`'s form, the verb assertion repeated a seventh time rather than looped,
  and the tripwire moved to an **eighth** path on a copy.
- the generated-pair tuple in
  `test_request_schemas_still_match_the_models_they_were_generated_from`: **twenty-two →
  twenty-four**, with a dated paragraph. Both files join the tuple rather than taking a
  local both-direction pin, because since `P16R-M` the loop compares the whole dictionary in
  both directions and so holds the `$defs` (F8). The paragraph states the test was green
  with the two files on disk and absent from the tuple: adding the entries is what creates
  the tripwire.
- `ALL_SCHEMA_FILES` in `test_contracts.py`: **38 → 40**, which is what creates the
  parse-and-title check for the two new files (drill M19 truncates one to prove it).
- `test_every_operation_declares_exactly_the_codes_it_can_answer`: the operation count
  **48 → 50**, with a comment naming this record. It fired at `assert 50 == 48` with the two
  operations served and declared before it moved.

**Pins added — two**, on the two forms F23 names: one
`test_rules_config_is_declared_in_the_verification_config_shape`, through the shared helper
so its failure names its own path, and one
`test_rules_config_is_answered_by_this_repositorys_code_not_a_default_404`, driving both
operations live with `AUTOMATIONAI_DATA_DIR` redirected, reaching the declared `422` two ways
(a page the library does not hold, a page for another language), showing the shipped default
in force with `sources` saying so, contrasting an undeclared sibling segment against
FastAPI's default `404`, and showing both operations refuse without the token — the config
router is mounted protected and `main.py` was `forbidden`, so the new path inherits
bearer-token protection with no edit (F13).

**The mutation drill — nineteen mutations, all caught, every file restored to its SHA-256:**
a sixth language in the wire literal; the request's `additionalProperties` dropped; the view
losing `sources`; the resolver preferring the default over a saved id; the shipped default
naming a page that is not there; the library check ignoring the slot's language; the file
model skipping the library check; the selection's `additionalProperties` dropped; the loader
accepting an unknown header key; the loader ignoring section order; the loader accepting a
sixth language; the first page's version stamp set to `0`; the first page losing its fourth
section; `/config/rules` removed from the contract; the `422` description on the new `POST`
changed; a `$ref` misspelled; a `required` list dropped from a schema file;
`additionalProperties` flipped in a schema file; a schema file truncated to invalid JSON. The
transcript is embedded in the evidence. **One boundary of the declaration-comparison pin was
met and is stated rather than smoothed:** the drill's first form of the `422` mutation added a
key to the `200` response object instead, and was **not** caught — the shared helper compares
every `401`, `422` and `500` object byte-for-byte to `/config/verification`'s and holds the
`200` only by its schema `$ref`, because the `200` prose differs per pair by design. The
`200`'s shape is held by that `$ref` and by the generated-pair tuple, so this is the helper's
intended boundary and not a weakening; the mutation was re-aimed at the `422` and is caught.

**Nothing regenerates `contracts/openapi.json` from the app** (`0028` decision 4), so the
agreement between the document and the code is kept by hand and E2 checks it: the served
path set equals the frozen one in both directions.

---

## Decision 11 — where the code lives, and the fixed-key-file answer for the seventh file

**`0090`/`0111`'s layout, not `0132` decision 7's**, applied as the brief's determination 8
with one as-applied difference, stated rather than smoothed:

| File | Holds |
|---|---|
| `backend/app/rule_library.py` (new, top level beside `config_store.py`) | `RULES_DIR`, the five `RULE_LANGUAGE_*` tokens and `RULE_LANGUAGES`, `RULE_PAGE_FIELDS`, `RULE_PAGE_SECTIONS`, `DEFAULT_RULE_SETS`, `RuleSet`, `load_rule_set()`, `list_rule_sets()` — importable by a parser row (lane L2) and by the store without reaching into `routes/` or `llm/`; F15 showed the import acyclic and the app imports clean |
| `backend/app/llm/structured.py` | `parse_front_matter()` factored out; `parse_template()` a caller of it; nothing else moved |
| `backend/app/config_store.py` | `RULES_CONFIG_FILENAME`, the three `RULES_SOURCE_*` constants, **`RulesSelection`** (the shared shape — the brief placed it with the wire models; it lives here because the file model and the request must run the same library check through one function, `MysqlConnection`'s precedent, and the generated schemas' descriptions name only the two top-level models' module), `require_selection_in_library()`, `RulesConfigFile`, `EMPTY_RULES_CONFIG`, `read_rules_config()`, `write_rules_config()`, `ResolvedRulesSelection`, `resolve_rules_selection()`; the module docstring gains its paragraph answering the fixed-key-file question for the seventh file |
| `backend/app/routes/config.py` | the two literals (`RulesConfigSource`, `RuleLanguage`), four wire classes (`RuleSetSummary`, `RulesSelectionSources`, `RulesConfigRequest`, `RulesConfigView`), `_rules_view()`, two thin handlers on the existing form; the module docstring trued from six paths to seven |
| `backend/prompts/rules/st_twincat.md` (new) | the first page, version 1 |
| `backend/prompts/README.md` | one section on the `rules/` subfolder |
| `contracts/schemas/RulesConfigRequest.schema.json`, `RulesConfigView.schema.json` (new) | generated from the models, `$schema` added, a description naming the model's module and this record |
| `contracts/openapi.json` | one path, two operations, two `components.schemas` entries — nothing else |
| `backend/tests/test_rule_library.py`, `test_rules_config_route.py` (new); `test_envelope_freeze.py`, `test_contracts.py` (amended) | the pins above |

**The fixed-key-file answer.** `config_store.py`'s docstring asks, for each new fixed-key
file, whether the store has started to grow. `rules-config.json` is the seventh: five slots,
each a page id or nothing, rewritten in place through the one atomic write, bounded by the
five languages the library knows. The store has still not started to grow, and the six
`*_CONFIG_FILENAME` constants under `backend/app` become seven. Its reader reuses the
every-failure-reads-as-empty rule unchanged and its file model runs the same library check the
request does, so a bad slot on disk reads as the empty selection with the shipped default
applying — not first-wins, not last-wins, and never a page that is not there.

---

## The first page's sources, section by section

`backend/prompts/rules/st_twincat.md` says only what the repository already records about
TwinCAT Structured Text. The record lists the source of each statement so a refutation read
has something to refute against:

- **Identifier rules.** Case-insensitive matching and the `plc` fold: blueprint section 6
  (*"IEC identifiers are matched case-insensitively"*) and `graph/models.py`'s
  `CASE_FOLDING_DOMAINS` comment. The identifier shape and the `.`/`^` joins:
  `st_parser.py`'s `_ASSIGN_RE` (`[A-Za-z_][\w.^]*`) and `_CALL_RE` (`\w+(?:\^\.\w+)?`), and
  blueprint section 6's degradation ladder (`SUPER^`, `THIS^`, `ptr^`). The unit keywords:
  `_UNIT_KEYWORD_RE` (`FUNCTION_BLOCK|PROGRAM|FUNCTION|TYPE`); `TYPE` for struct, enum and
  alias, and members addressed by dotted path with `.Get`/`.Set`: `st_parser.py`'s module
  docstring, *Node/kind mapping*. The `VAR` declaration line and the optional `AT %…`:
  `_VAR_DECL_RE` and `_DIRECT_ADDRESS_RE`; *all `VAR*` sections, arrays, structs, enums*:
  blueprint section 6. Pragmas in braces, tolerated and preserved: blueprint section 6 and
  `st_parser.py`'s W3-D2 paragraph; the example pragma is `test_structured_output.py`'s.
- **Container formats.** The three container suffixes and what each holds:
  `st_parser.py`'s `_CONTAINER_SUFFIXES` and docstring; plain `.st`/`.exp` exports: the same
  docstring's first paragraph. `<Declaration>`/`<Implementation>`, direct CDATA for
  declarations, the `<ST>`-wrapped implementation TwinCAT writes, and the two other admitted
  forms: `twincat_unwrap.py`'s docstring (record `0170` decision 1) and its `_TAG_RE`
  comment. `<Method>`, `<Action>`, `<Property>` with `<Get>`/`<Set>`: the same `_TAG_RE`
  comment. A `.TcGVL`'s bare declaration list: `st_parser.py`'s docstring, *GVL bodies*. The
  decode ladder: `twincat_unwrap.py`'s docstring. ASCII only, no NUL, never `]]>`, endings
  normalised to the original: `generate_st.md`'s *Rules the `code` text must satisfy*.
- **Idiom and naming conventions.** Nested `(* *)`, `//`, the two string quotes:
  `st_parser.py`'s docstring, *Comment/string masking*. `$` escapes: `structured.py`'s
  `_PLACEHOLDER` comment. `:=` and `;`: `_ASSIGN_RE`. The call shape: `_CALL_RE`. The
  control structures and their `END_` partners: blueprint section 6 and
  `_CONTROL_TOKEN_RE`/`_CLOSE_MAP`; unbalanced keywords as a degradation:
  `WARN_ST_UNBALANCED_BLOCK` and the *never raises* contract in the docstring. The five
  standard FBs: blueprint section 6 and `_STD_FB_RE`. Change only what was asked, keep
  indentation and naming: `generate_st.md`'s *Rules* and *How to work*.
- **Vendor quirks.** *TwinCAT 3 / Beckhoff first* and one page per vendor: blueprint
  section 1 and `0034`. The direct-address form with an optional `*`: blueprint section 6
  and `_DIRECT_ADDRESS_RE`. `SUPER^`/`THIS^`: blueprint section 6. Network Variables,
  `ADSREAD`/`ADSWRITE`/`ADSRDWRT`, EtherCAT bridge and I/O mappings: blueprint section 6,
  *Multi-PLC topology*. Windows-1252 exports and the two implementation forms:
  `twincat_unwrap.py`'s docstring.

---

## What this record does NOT decide

- **The self-editing half** — *"have the AI create and edit the libraries"*. `0034`
  decision 4 flagged it safety-critical and did not pre-approve it; `0175` line 593 keeps it
  undecided. This row builds no write path under the library, no request field that carries
  page text (`RulesConfigRequest` declares exactly one property, whose values are ids), no
  LLM call in the library, and no user-writable location. A block that ever builds any of
  them halts for its own record, on a frontier model (`0175` decision 7).
- **A user-writable library or an overlay** (Q2). Adding a page is a release.
- **The update mechanism** for *"when new updates are created for a programming language"*
  (Q5). The version number is the footing; the mechanism is `0034`'s hardest open item.
- **The data-file profile** (Q1) — a candidate bullet names it, in the operator's words.
- **Any reader** (Q7). `P17-D` to `P17-G`, each for its own page.
- **The `/config/rules` page control** (Q9) — a candidate bullet names it.
- **A migration of the seven templates** into the library (Q6), or any change to a rendered
  prompt.
- **Machine-readable language facts.** Suffixes, keywords and case folding stay in code; a
  page describes them.
- **An environment variable** for the pair. Adding one later widens a literal and edits no
  shape.
- **The `v5.0.0` tag, the changelog and `API_VERSION`'s re-derivation.** `P17-Z`.
- **The context-reset precondition.** `0085` decision 2's precondition is **not met** after
  this block: no later brief is authored here, so none of `P17-C`, `P17-D`, `P17-K`, `P17-M`,
  `P17-N` exists at close. A fresh process is always available; a `/clear` inside a live
  session is not, until the next row's brief is on disk. For the same reason nothing was
  forward-appended to any brief — the facts the next rows need are the standing obligations
  below, which is where `0085` decision 3 puts them when the brief does not exist.

---

## Standing obligations

1. **`P17-D`, `P17-E`, `P17-F` and `P17-G`** each add `backend/prompts/rules/<language>_
   <vendor>.md` on this record's shape — `quickscript`, `sql`, `cpp`, `csharp` respectively,
   the vendor token the row's own choice — **and** a default for that language in
   `DEFAULT_RULE_SETS` in the same change, and each is the first reader of its own rule page.
   Their board rows say so. A page whose statements are not sourced from the repository or
   from the row's own measured findings is the shape determination 7 refuses.
2. **`P17-Z`** re-derives `API_VERSION` against the contract and records the seven config
   paths in the 5.0.0 declaration list.
3. **The two candidates** — the data-file profile and the page control — are revisited when
   the first reader lands, because until then neither changes anything an engineer can see.
4. **The two-runner cross-check is the one thing a local close gives up.** The diff is pure
   Python, Markdown and JSON with no platform-specific path; the first push after the pause
   lifts is the measurement.

---

## Consequences

- The rule library exists as a footing: one folder, one page, one loader, one listing, one
  settings pair — and the four parser rows that depend on this one can start against a
  pinned shape rather than inventing a library and halting on it.
- The envelope is open by exactly one path, two operations and two components, all served,
  and every later Phase 17 row lands against a pinned envelope: seven paths under the prefix,
  twenty-four generated pairs, forty listed schema files, fifty operations.
- The seven templates and every rendered prompt are byte-identical to the base; the
  untrusted-content declaration did not move.
- `0034`'s candidate bullet is discharged; two narrower candidates name this record.
- The main branch is one commit further ahead of `origin/main` and nothing is pushed
  (`0176`).
