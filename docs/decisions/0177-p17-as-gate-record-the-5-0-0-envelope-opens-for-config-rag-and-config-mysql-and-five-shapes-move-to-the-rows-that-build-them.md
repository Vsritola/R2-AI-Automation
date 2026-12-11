# 0177 — `P17-A`'s gate record: the 5.0.0 envelope opens for `/config/rag` and `/config/mysql`, and five of `0175` D4's shapes move to the rows that build them

- **Status:** accepted
- **Date:** 2026-09-16
- **Block:** `P17-A`, lane `PLAN`, `attended` — the 5.0.0 envelope record `0175` decision 4
  promised, and the root of Phase 17's dependency graph (six direct dependents, sixteen
  transitive). It keeps the division of labour `0081` D4 → `0087`, `0107` D3 → `0108` and
  `0128` D3 → `0131` used at each earlier release: the frozen HTTP envelope is halt-grade
  under `CLAUDE.md`, so the exact delta takes its own record, written by the block that lands
  it, **against the contract rather than against prose**.
- **Model:** Fable 5.1 (`claude-fable-5-1`), the operator's session choice. The brief's
  front-matter reads `opus-5`; `0175` decision 7 lets the operator override at the row's
  gate, and `0176`'s header records the same override for the session before this one. The
  row is not safety-critical after decision 1 below, so no floor applies.
- **Decided by:** the operator, at the brief's authoring gate on 2026-09-16 (Opus 5, solo),
  in eight plain-language determinations D-1 to D-8, three of them re-put as corrections
  (D-3 twice, D-4 once) and one (D-8) answered after the brief's first commit. Those answers
  are binding on the executing session and were **not re-put**. This record restates each
  **as applied**, with the nine determinations the brief derived from records and listed so
  the operator could object before execution; no objection was raised. The executing session
  ran under `0176`'s LOCAL-ONLY pause: no push, no ledger entry, no CI watch.
- **Helpers:** none, and **the question was not put** — the session prompt read *"solo no
  helpers"*, `0132`'s prompt-forbids form, not a decline. Ultracode was on and the
  workflow-authoring reference was loaded in the same message; neither carries the answer.
- **Supersedes / amends:** **amends `0175` decision 4.** Its list of five additions for
  `P17-A` becomes: two kept (one of them only in part), three moved to the rows that build
  what serves or reads them, and one sub-item not declared at all — decisions 1 to 3 below,
  on `0130` decision 1's precedent, which amended `0128` decision 3 the same way and for the
  same reason. `0175` decisions 2, 3, 5 and 7 are applied unchanged. `0090` decisions 2 and 3,
  `0111` decisions 1 to 3 and `0132` decisions 2, 3 and 6 are the forms this record copies and
  are not amended. The pins this record amends are named in decision 9, each with its reason.

---

## Context — measured at execution, from `edd0a0b`

**The brief's seventeen facts were re-derived at session open, before any edit.** Sixteen
read OK. F17 read DRIFT, and the drift is the one the brief itself predicted: the
highest-numbered record was `0176`, taken by the pause record, so this record is `0177` — the
brief's Step-1 carry-in section already said so. F1, F2 and F5, the three load-bearing facts,
all held: the served-equals-frozen pin holds both directions, the `/config` prefix pin listed
exactly four paths, and the interlock's seam comment still describes OPC-UA joining as one
unit. No halt condition fired.

**The one thing the brief did not predict** is that a second pin fires when the contract
moves: `test_every_operation_declares_exactly_the_codes_it_can_answer` holds the operation
count at `44`, and the four new operations take it to `48`. The brief's E5 lists the prefix
pin, the generated-pair tuple and `ALL_SCHEMA_FILES`; it does not list this one. It is a pure
count on the same additive arithmetic E3 predicts, reversible and contract-free, so it is
amended here under `V1_SLICE_MASTER_PLAN.md` §6.4 with its test named and the failure watched
first (decision 9), the shape `0150` decision 3 used when a brief's list was short.

**One exit proof in the brief cannot pass as written, and the evidence says so rather than
working around it silently.** E9's command searches both modules for the pattern
`llm.credentials`, whose dot is a regex wildcard, so it matches the slash in the two
pre-existing docstring sentences that name `backend/app/llm/credentials.py` as the file each
module does **not** import — prose about the token, present at the base commit — and exits 0.
The claim is the import, and the fixed-string form of the same search, the import-line search
and the existing structural pin in `test_config_route.py` each answer it with the passing
absence. The evidence runs all four side by side. This is the family `CLAUDE.md` and the
evidence-assembly notes already name — an absence check that matches its own prose — met in a
brief's proof field rather than in an assembler, and a later brief that copies E9's form
should anchor the pattern or use `-F`.

**The order the brief fixed was followed, and each pin was watched failing before it moved**
(`P17-A`'s evidence, section 5). After the handlers existed and before the contract moved,
the served-equals-frozen pin failed naming exactly `/config/mysql` and `/config/rag` as
served-not-frozen, with the `API_VERSION` pin green in the same run. After the contract moved
and before any pin edit, exactly two pins failed: the prefix pin naming `/config/mysql` at
index 1 against `/config/replay`, and the operations count at `assert 48 == 44`. After the
amendments, the freeze test, the contract test and the ERROR_HELP census pass together
(148 tests), the two new route-test files pass (103 tests), and fifteen mutation drills are
all caught with every mutated file restored byte-for-byte.

---

## Decision 1 — D-1: the OPC-UA entry shape is `P17-N`'s, and the MCP opt-in surface is `P17-O`'s

**Answered at the gate: *"Move both to their safety rows (Recommended)"*.** Applied: this
block edits nothing under `backend/app/sitl/`, declares no second `oneOf` member on
`SitlConfigRequest`, and declares no MCP setting of any kind. `backend/app/sitl/` and the two
SITL config schema files were `forbidden` to the block, so the move is mechanical rather than
promised; the evidence's E8 shows nothing staged under either.

**Why the OPC-UA shape could not stay.** The interlock's own seam comment (F5) says OPC-UA
joins as **one** unit — a second union member, a second `match` arm in
`require_simulation_target`, its own address key in `_require_unique_targets`, a second
`oneOf` entry in the generated schemas, and a record. `SitlConfigRequest` is generated from
that module, so the wire case cannot be added without editing the write guard, and under
`0175` decision 2 OPC-UA does not write, so the new arm has to **refuse** a write: a new
refusal inside the guard. That is `P17-N`'s safety-critical act, by `0175` decision 2's own
sentence — *"It registers a transport on the interlock's allowlist"*.

**Why the MCP switch could not stay.** It controls MCP exposure, which `CLAUDE.md` and `0175`
decision 3 make safety-critical, and nothing could read it before `P17-O` exists — declaring
it here would be the declared-but-producerless surface `0081` decision 4 forbids and F1 makes
a test failure.

**The precedent is `0130` decision 1, applied unchanged.** Splitting one safety-critical
surface across two blocks, two records and two reviews is *"the shape that produces a guard
that only looks wired"*. The contract opens again inside `P17-N` and inside `P17-O`, each of
which already owes its own record (`0175` decisions 2 and 3), so **no record is added** by
this move. `PROGRESS.md`'s two rows now say so in their own text.

---

## Decision 2 — D-2: `P17-A` builds `/config/rag` and `/config/mysql`; the rule-library listing is `P17-B`'s; the rebuild action is `P17-K`'s

**Answered at the gate: *"Build RAG + MySQL settings; library moves (Recommended)"*.**
Applied: two settings pairs are declared and served in this change, and nothing else under
the prefix is.

- **The rule-library listing and selection surface is `P17-B`'s.** `0034` leaves open what
  a library is, its storage format and its location, and `0175`'s table gives *"storage
  format, selection and listing"* to `P17-B`. Declaring the listing shape here would decide
  `P17-B`'s design before `P17-B` exists — the guess the halt rule forbids. **Consequence,
  stated to the operator and now on the row:** `P17-B` opens the envelope itself, takes its
  own record, and runs `attended`.
- **Any "rebuild the index now" action is `P17-K`'s.** Nothing can rebuild an index that does
  not exist, and F1 forbids declaring an action nothing answers.
- **`/config/rag` here is the embedding endpoint only** — decision 3 narrows it further.

---

## Decision 3 — D-3: chunking is `P17-K`'s, and vector-store selection is not declared

**Put three times, and the third answer stands: *"Keep: chunking moves to P17-K
(Recommended)"*.** The corrections are recorded as corrections rather than smoothed:

1. D-2's option text said both settings designs *"follow specs that already exist"*.
   Measured afterwards, that was **overstated**: `BLUEPRINT_V2_5.md` §4 panel 3 says only
   *"chunking parameters"*, with no list. The question was re-put as a correction.
2. That re-put told the operator the only chunk idea in the code was one whole piece of
   code, never split. The refutation read of the brief found that **false**:
   `backend/app/context/budget.py`'s `Chunk` is one graph node's span, but
   `backend/app/parsers/degradation.py` already has a plain line-bounded chunker,
   `chunk_text`, `CHUNK_MAX_LINES = 120`, used by the parser's rung-3 fallback and not by
   RAG. The question was re-put a third time with that stated, offering one max-lines
   setting modelled on it as the alternative. The operator kept chunking at `P17-K`.

Applied: `RagConfigRequest` carries no chunking field; a body carrying `chunk_max_lines` is
an unknown key and a `422` (pinned in `test_rag_config_route.py`). `P17-K`, which builds the
chunker, opens the envelope for whatever parameters the chunker turns out to need, under its
own record, `attended` (lane L1, never `auto`). **The vector store has one choice** — `0175`
decision 5 keeps SQLite-Vec on its own merits — and a menu of one that no code reads is not
declared; a body carrying `vector_store` is likewise a `422`. A second store, if one is ever
chosen, is an addition with its own record.

---

## Decision 4 — D-4: the embedding providers are `openai_compatible`, `litellm`, `openrouter` and `voyage`

**Answered in two turns, the second a correction.** The operator first typed *"LiteLLM,
openrouter, anthropic, and openAI compatible"*. The authoring session then checked
Anthropic's documentation, which says verbatim *"Anthropic does not offer its own embedding
model"* and recommends Voyage AI (`platform.claude.com/docs/en/build-with-claude/embeddings`,
read 2026-09-16), and re-put the list. The operator answered *"1. and obviously ollama and
other local options still work?"* — option 1 being the four above.

Applied, as `RagProviderKind = Literal["openai_compatible", "litellm", "openrouter", "voyage"]`
in `backend/app/routes/config.py`, pinned to `config_store.RAG_PROVIDERS` by
`test_the_provider_literal_cannot_drift_from_the_constants`, and constrained on the **saved**
layer only (there is no other layer — decision 5):

- **`openai_compatible`**: any server with an OpenAI-compatible embeddings address, local or
  cloud. **Ollama is confirmed** — its documentation lists `POST
  http://localhost:11434/v1/embeddings` on its OpenAI-compatible layer
  (`docs.ollama.com/api/openai-compatibility`, read 2026-09-16) — and the route test uses
  that address as its worked example.
- **`litellm`**: a LiteLLM **proxy** address, which serves an OpenAI-compatible `/embeddings`
  (`docs.litellm.ai`, read 2026-09-16). **No LiteLLM library is added to the product.**
- **`openrouter`**: OpenRouter's OpenAI-compatible embeddings endpoint.
- **`voyage`**: Voyage AI's own API, per Anthropic's page above.
- **`anthropic` is refused**, deliberately, as a `422`: a member nobody could serve.

**Cost, stated to the operator and now a standing obligation on `P17-K`:** two clients — one
shared by the three OpenAI-compatible choices, one for Voyage.

---

## Decision 5 — D-5: two published addresses fill a blank endpoint, and the view shows what is in force

**Answered at the gate: *"Fill them in by default (Recommended)"*.** Leave the address blank
with OpenRouter or Voyage chosen and the product uses the published base address; the view
shows what is in force and which layer it came from — `/config/llm`'s three-part shape, which
is this brief's reading of `0175` decision 5's *"the same shape"* as the panel-2 provider
settings, put to the operator on those words.

**Applied, with the three determinations the brief derived rather than put:**

1. **`sources` is one literal of three for all four RAG fields** — `saved`, `default`,
   `unset` — as `RagConfigSource` in `routes/config.py`. No `environment` member: no
   `AUTOMATIONAI_RAG*` variable exists and none is added, so the machine cannot produce it
   (`0111` decision 2's reasoning); `test_no_environment_variable_reaches_the_resolver` sets
   two such names and shows nothing moves. One literal shared across fields rather than one
   per field is `0090` decision 3's own form.
2. **Only `endpoint` has a default, and only for two providers.** `config_store.py`'s
   `RAG_DEFAULT_ENDPOINTS` maps `openrouter` → `https://openrouter.ai/api/v1` and `voyage` →
   `https://api.voyageai.com/v1` — each the published embeddings URL with `/embeddings`
   removed, matching `LlmConfigRequest.endpoint`'s *"Base URL"* meaning. `provider`, `model`
   and `credential_name` have no default: search is inert until configured (`0175`
   decision 5). A saved endpoint always wins over the published one, and a blank saved
   endpoint is treated as absent (both pinned; the drill's M04 and M05 break each).
3. **`endpoint` is not URL-validated**, on `LlmConfigRequest.endpoint`'s precedent: a wrong
   address surfaces at first use in the consumer, as a wrong credential name does today.

**The resolver, `resolve_rag_settings()`, lives in `config_store.py`** (decision 10) and
returns a frozen `ResolvedRagSettings` on `ResolvedLlmSettings`'s form: the four values and a
`sources` dictionary. `RagConfigView` is `effective` / `sources` / `saved`, with **one**
nullable value class for both `effective` and `saved` — `LlmConfigView`'s form and not
`VerificationConfigView`'s, because three of the four values have no constant, so a null
`effective` is a real, reachable state. An empty store reads all four `unset` (pinned).

---

## Decision 6 — D-6: the MySQL address is `/config/mysql`

**Answered at the gate: *"/config/mysql (Recommended)"*.** It names what it holds, on `0111`
decision 1's naming-by-accuracy precedent — `/config/verification` rather than
`/config/engine`. A second database product later takes its own address and its own record.
Applied as `MYSQL_CONFIG_PATH = "/config/mysql"` in the freeze test and the two handlers in
`routes/config.py`; an undeclared sibling segment (`/config/database`) answers FastAPI's
default `404`, which the default-404 pin contrasts against.

---

## Decision 7 — D-7: `/config/mysql` holds a list of named connections, and the entry shape is fixed here

**Answered at the gate: *"A list of named connections (Recommended)"*.** It starts empty.
Which connection a project introspects is `P17-E`'s to design, and the operator was told so.

**The entry, as applied** — `MysqlConnection` in `backend/app/config_store.py`, the `$defs`
entry of both generated schemas:

```
MysqlConnection                       every field required, none defaulted
  name             string  ^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$   (AdsTarget.id's pattern)
  host             string  1-253 characters; no whitespace (a validator, not a pattern)
  port             integer 1-65535, STRICT: a JSON integer only, never a numeric string
  database         string  1-64 characters
  user             string  1-32 characters
  credential_name  string  minLength 1; a NAME only
  additionalProperties: false

MysqlConfigRequest   { connections: MysqlConnection[] }   required; may be empty; replaced whole
MysqlConfigView      { connections: MysqlConnection[] }   required; one layer, the list alone
```

**With the four determinations the brief derived rather than put, applied:**

4. **`/config/mysql` has one layer**, on `0132` decision 3's reasoning: no environment
   variable, and no documented constant — an entry is explicit, so `3306` is a form prefill
   for `P17-E`'s page (`0132` decision 2), never a contract default. The view therefore
   carries no `effective` or `sources`; a later record adding a layer adds `sources` beside
   the list, an addition. A body carrying `mode` or an entry carrying `read_only` is a `422`.
5. **Uniqueness, on `0132` decision 2's form:** within one list, `name` is unique and
   `(host, port, database)` is unique. Comparison is exact — a case difference is a different
   address, pinned. A duplicate of either is a `422` when posted, and **the file model runs
   the same check** through one shared base, `MysqlConnectionList`, so a duplicate that
   reaches disk another way reads as the empty list — `read_stored`'s
   every-failure-reads-as-empty rule reused unchanged. Pinned both ways, and the drill's M06
   breaks the address key to show the pin has teeth.
6. **Length limits are MySQL's own**: 64 for a database name (MySQL 8.4 reference manual,
   *Identifier Length Limits*) and 32 for a user name (its *Grant Table Scope Column
   Properties* table), both read 2026-09-16; `host`'s 253 is DNS's. **None of the three
   carries a character pattern**, because MySQL permits quoted identifiers wider than any
   pattern this row could justify — a database named `my schema` and a user named `web app`
   are accepted, pinned — and `P17-E` must parameterise rather than interpolate. `host`'s
   no-whitespace rule is a validator so that the schema stays pattern-free, on
   `AdsTarget.ams_net_id`'s precedent.
7. **"Read-only by construction" (`0175` decision 4, blueprint §10) holds at this surface by
   what it leaves out.** It carries connection details and a credential name only — no mode,
   no write flag, no DDL or DML switch. Enforcing a read-only session is `P17-E`'s.

`port` is strict so a numeric string is a `422` rather than a silent coercion, and so a
string port that reached the file reads as the empty list; `0136` decision 5's reasoning for
`AdsTarget.port`, applied here for the same reason (the drill's M07 flips it and five tests
fail). A password under any spelling — `password`, `api_key`, `credential_value`, `secret`,
`token` — is an unknown key inside an entry, refused by `extra="forbid"`, and never reaches
the disk or the response (pinned).

---

## Decision 8 — D-8: the `/config/mysql` page control is `P17-E`'s

**Answered after the brief's first commit, in the same authoring session: *"Assign the MySQL
page control to P17-E"*, and confirmed with the precedent stated: *"Keep it on P17-E, don't
split it out"*.** `PROGRESS.md`'s `P17-E` row carried the assignment from that commit and is
**not edited by this block** — the obligation lives on that row, and `backend/app/ui/` was
`forbidden` here so that building the control was a mechanical staged-set failure rather than
a temptation. **The assignment departs from the 4.0.0 precedent by the operator's choice**:
`/config/replay`'s folder editor was built by a separate page row, `P16-I4` (`3509b76`), not
by `P16-H`, which built its reader. Whether the whole `P17-E` row — parser, introspection and
page control — needs splitting for size is its own gate's question under `0161` decision 18,
and the row says so. Until `P17-E` closes, an engineer registers a connection by posting to
the route; the `/config/rag` panel is `P17-L`'s by its row.

---

## What moves, and where — the table the brief carried, as applied

| `0175` D4 addition | Went to | Why | Its row now says |
|---|---|---|---|
| Rule-library selection and listing | `P17-B` | decision 2; `0034` leaves the design open | opens the envelope: own record, `attended` |
| `/config/rag` embedding endpoint | **`P17-A`** | decisions 2, 4, 5 | — (shipped here) |
| `/config/rag` chunking parameters | `P17-K` | decision 3; no spec, and the chunker decides them | opens the envelope: own record, `attended` (L1, never `auto`) |
| `/config/rag` vector-store selection | not declared | decision 3; one store (`0175` D5) | an addition, if a second store is ever chosen |
| `/config/rag` index rebuild action | `P17-K` | decision 2; nothing to rebuild before the index | as above |
| OPC-UA entry shape on `/config/sitl` | `P17-N` | decision 1; F5 | already safety-critical: own record, `attended` |
| MySQL introspection configuration | **`P17-A`**, as `/config/mysql` | decisions 2, 6, 7 | — (shipped here) |
| MCP server opt-in surface | `P17-O` | decision 1 | already safety-critical: own record, `attended` |
| *(not a `0175` D4 line)* the `/config/mysql` page control | `P17-E` | decision 8 | page work only; no contract opening |
| Retrieval route for cross-domain rendering | `P17-I`, only if needed | `0175` D4 already said so | unchanged |

Each of `P17-B`, `P17-K`, `P17-N` and `P17-O` gained one sentence on the board carrying the
phrase *"moved here by `P17-A`"* and this record's decision number, so the evidence's E8 count
reads exactly four. No candidate line was added and no status field was touched.

---

## Decision 9 — the envelope delta as applied, the arithmetic, `API_VERSION`, and the pins amended

**Added, and only this** — the fifth and sixth paths under the `/config` prefix, by addition
only (`0175` decision 4):

- `GET /config/rag` → `200` `RagConfigView`, `401`, `500`;
- `POST /config/rag` → `200` `RagConfigView`, `401`, `422`, `500`, with a `required`
  `requestBody` of `RagConfigRequest`;
- `GET /config/mysql` → `200` `MysqlConfigView`, `401`, `500`;
- `POST /config/mysql` → `200` `MysqlConfigView`, `401`, `422`, `500`, with a `required`
  `requestBody` of `MysqlConfigRequest`;
- each pair **`/config/verification`'s declaration key for key** — the same response keys in
  the same order, every `401`, `422` and `500` object byte-for-byte the sibling's — and pinned
  by comparison to it rather than to a copied literal;
- `components.schemas.RagConfigRequest`, `.RagConfigView`, `.MysqlConfigRequest` and
  `.MysqlConfigView`, each a `$ref` to a sibling file **generated from its model** in
  `backend/app/routes/config.py` (`0090` decision 2's shape), the views and the MySQL request
  carrying `$defs`.

**The error codes on the four operations are exactly the four a config pair already declares**
— `ERR_INTERNAL_SERVER_ERROR`, `ERR_NO_SESSION_TOKEN`, `ERR_REQUEST_VALIDATION`,
`ERR_UNAUTHORIZED` — so no code was coined, the ERROR_HELP census stays at `119`, and
`with_400` stays at `8`. The product-derived census pin (`0172` decisions 1 and 2) agrees:
the four operations answer exactly what they declare.

**The additive-only arithmetic, re-derived by machine census over the base commit's stored
blob (`git show edd0a0b:contracts/openapi.json`) and the working tree, both printed side by
side in the evidence:**

| counter | base | after | delta |
|---|---|---|---|
| paths | 37 | 39 | +2 |
| `components.schemas` | 47 | 51 | +4 |
| operations | 44 | 48 | +4 |
| declared response codes | 177 | 191 | +14 |
| operations with a body | 22 | 24 | +2 |
| `with_400` | 8 | 8 | 0 |
| schema files under `contracts/schemas/` | 47 | 51 | +4 |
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
watched failing before it moved (Context above, evidence section 5):**

- `test_the_only_config_path_is_the_one_the_record_authorises`: **four → six**, with an
  *"amended, not weakened"* paragraph naming this record, the verb assertion repeated a fifth
  and a sixth time rather than looped, and the tripwire moved to a **seventh** path on a
  copy. The paragraph also states, rather than leaves to be rediscovered, that `P16-H`'s
  three → four step left no paragraph in that docstring.
- the generated-pair tuple in
  `test_request_schemas_still_match_the_models_they_were_generated_from`: **eighteen →
  twenty-two**, with a dated paragraph. All four new files join the tuple rather than taking
  a local both-direction pin, because since `P16R-M` (`DEF-64` closed) the loop compares the
  whole dictionary in both directions and so holds a `$defs` entry — the brief's F9. The
  paragraph states the test was green with the four files on disk and absent from the tuple:
  adding the entries is what creates the tripwire.
- `ALL_SCHEMA_FILES` in `test_contracts.py`: **34 → 38**, which is what *creates* the
  parse-and-title check for the four new files (the drill's M15 truncates one to prove it).
- `test_every_operation_declares_exactly_the_codes_it_can_answer`: the operation count
  **44 → 48**, with a comment naming this record. **The brief did not list this pin**; it is
  the §6.4 amendment the Context records, and it fired at `assert 48 == 44` with the four
  operations served and declared before it moved.

**Pins added — four**, on the two forms the brief's F8 names: one
`..._is_declared_in_the_verification_config_shape` pin per path, through a shared helper so
that each failure names its own path, and one `..._answered_by_this_repositorys_code_not_a_
default_404` pin per path, driving both operations live with `AUTOMATIONAI_DATA_DIR`
redirected, reaching the declared `422`, contrasting an undeclared sibling segment against
FastAPI's default `404`, and showing both operations refuse without the token — the config
router is mounted protected and `main.py` was `forbidden`, so the new paths inherit
bearer-token protection with no edit (F13).

**The mutation drill — fifteen mutations, all caught, every file restored to its SHA-256:**
a fifth provider in the literal; `additionalProperties` dropped from the MySQL request; the
view losing `sources`; the resolver preferring the published address over a saved one; a
changed published address; the address-uniqueness key loosened; `port` un-stricted; the host
whitespace validator disabled; the file model refusing unknown top-level keys; `/config/rag`
removed from the contract; a `422` description changed; a `$ref` misspelled; a `required`
list dropped from a schema file; `additionalProperties` flipped in a schema file; a schema
file truncated to invalid JSON. The transcript is embedded in the evidence.

**Nothing regenerates `contracts/openapi.json` from the app** (`0028` decision 4), so the
agreement between the document and the code is kept by hand and E2 checks it: the served path
set equals the frozen one in both directions.

---

## Decision 10 — where the code lives, and the fixed-key-file answer for both files

**`0090`/`0111`'s layout, not `0132` decision 7's**, applied as the brief's determinations 8
and 9:

| File | Holds |
|---|---|
| `backend/app/routes/config.py` | the four wire models (`RagConfigRequest`, `RagConfigView` with `RagConfigValues` and `RagConfigSources`; `MysqlConfigRequest`, `MysqlConfigView`), the two literals (`RagConfigSource`, `RagProviderKind`), four thin handlers on the existing form, and a module docstring trued from *"three paths"* to six |
| `backend/app/config_store.py` | the two file models (`RagConfigFile`, `MysqlConfigFile`), the entry `MysqlConnection` and the shared uniqueness base `MysqlConnectionList`, `RAG_CONFIG_FILENAME = "rag-config.json"`, `MYSQL_CONFIG_FILENAME = "mysql-config.json"`, the four read/write functions over `read_stored`/`write_stored`, the provider constants, `RAG_DEFAULT_ENDPOINTS`, the three source constants, `ResolvedRagSettings` and `resolve_rag_settings()`; the module docstring gains the paragraph answering its own fixed-key-file question |
| `contracts/schemas/{Rag,Mysql}Config{Request,View}.schema.json` | generated, `$schema` added, a description naming the model's module and this record |
| `backend/tests/test_rag_config_route.py`, `test_mysql_config_route.py` | new: the store, the resolver, the route and the credential boundary for each pair |
| `backend/app/main.py`, `backend/app/version.py`, `backend/app/sitl/`, `backend/app/llm/`, `backend/app/graph/`, `backend/app/context/`, `backend/app/ui/`, `backend/prompts/` | **untouched and `forbidden`**, so each "no edit needed" is mechanical |

`0132` decision 7's departure existed because the entry shape *is* a safety guard's state.
Neither of these is one, and neither has a consuming component yet for `0132` decision 7's
rule (*"the entry shape belongs to the component whose state it is"*) to point at. **The entry
`MysqlConnection` and the uniqueness base sit in the store module and not the route module**
for a mechanical reason the brief's determination 5 forces: the file model must run the same
uniqueness check the request does, `config_store.py` cannot import from `routes/`, and one
validator shared through one base is how `interlock.py` keeps the request and the file from
disagreeing about what a duplicate is. The base is public because the route module
subclasses it — a module reaching for another's private name is the smell `0132` decision 3
named — and is not itself on the wire. The resolver sits in the store so that `P17-K` (lane
L1) can import it without reaching into `routes/`; moving it later is reversible and changes
no contract. **The wire models' location is NOT free to move**: each generated schema's
description names its model's module. **Request and view stay two models each** (`0132`
decision 6's reasoning): the view may grow and the request must not grow with it.

**The fixed-key-file question, answered for both files.** `config_store.py`'s docstring said
a further fixed-key file *"would want its own record for the same reason this one did — the
question is always whether the store has started to grow."* This record is that record for
`rag-config.json` and `mysql-config.json`. Each is a fixed name rewritten in place through
the store's one atomic write, so neither accumulates: the RAG file holds four values and the
MySQL file holds what an engineer typed, connection by connection, bounded by that act. The
store has not started to grow, the four `*_CONFIG_FILENAME` constants under `backend/app`
become six, and `0087` decision 7's bound and `0038` decision 4's deferred retention policy
are untouched. Each file's writer touches no sibling file (pinned for both).

**The Pydantic docstring trap applied.** Every wire-visible docstring describes the contract;
the reasoning is in a `#` comment above the class, because a model's docstring is copied into
its generated schema file.

---

## What this record does NOT decide

- **Any consumer.** No embedding client, chunker, vector index or rebuild action (`P17-K`,
  `P17-L`); no MySQL client, introspection or read-only session enforcement (`P17-E`); no
  OPC-UA entry (`P17-N`); no MCP surface (`P17-O`); no rule-library surface (`P17-B`); no
  page work (`P17-L` for `/config/rag`, `P17-E` for `/config/mysql`).
- **Any environment variable** for either pair. Adding one later widens a literal and edits
  no shape.
- **Any credential decision.** Both surfaces carry a credential by **name** only (`0029`
  decision 1, `0087` decision 6, `0090` decision 5); neither module imports the credential
  store (E9), and `backend/app/llm/` was `forbidden`.
- **The `v5.0.0` tag, the changelog and `API_VERSION`'s re-derivation.** `P17-Z`.
- **Whether `P17-E` splits for size.** Its own gate's question.
- **The context-reset precondition.** `0085` decision 2's precondition is **not met** after
  this block: no later brief is authored here, so none of `P17-B`, `P17-C`, `P17-K`, `P17-M`,
  `P17-N` exists at close. A fresh process is always available; a `/clear` inside a live
  session is not, until the next row's brief is on disk. For the same reason nothing was
  forward-appended to any brief — the facts the next rows need are the standing obligations
  below, which is where `0085` decision 3 puts them when the brief does not exist.

---

## Standing obligations

1. **`P17-K`** is the first reader of `/config/rag`'s settings, through
   `config_store.resolve_rag_settings()`, and owes two embedding clients — one shared by
   `openai_compatible`, `litellm` and `openrouter`, one for `voyage` (decision 4) — plus
   whatever chunking parameters and rebuild action its design needs, declared under its own
   record (decisions 2 and 3). It reads `effective`, never `saved`, so that a blank address
   with OpenRouter or Voyage chosen resolves to the published one.
2. **`P17-E`** owes the `/config/mysql` page control (decision 8), the read-only session
   enforcement decision 7's determination 7 leaves to it, parameterised queries — never
   interpolated identifiers — because the entry carries no character pattern (determination
   6), and a re-check of its own size at its gate.
3. **`P17-B`, `P17-N` and `P17-O`** each open the envelope for the surface moved to them,
   under their own record, `attended`; their rows say so.
4. **`P17-L`** owes the `/config/rag` panel and, in it, the display of `sources` — the panel
   is where a blank address and a working search get their explanation.
5. **`P17-Z`** re-derives `API_VERSION` against the contract, a derivation and not a
   citation, and records the six config paths in the 5.0.0 declaration list.
6. **The two-runner cross-check is the one thing a local close gives up.** The diff is two
   config pairs on the siblings' form, pure Python and JSON with no platform-specific path,
   and is expected to behave identically on the Linux runner; the first push after the pause
   lifts is the measurement.

---

## Consequences

- The envelope is open by exactly two paths, four operations and four components, all served,
  and every Phase 17 row that depends on `P17-A` lands against a pinned envelope: six paths
  under the prefix, twenty-two generated pairs, thirty-eight listed schema files, forty-eight
  operations.
- `P17-B`, `P17-K`, `P17-N` and `P17-O` each carry a surface they must declare themselves,
  and each now knows it from its own row text rather than from this record alone.
- Search and introspection each have a settings shape their first consumer reads instead of
  invents, which is what this row existed to provide.
