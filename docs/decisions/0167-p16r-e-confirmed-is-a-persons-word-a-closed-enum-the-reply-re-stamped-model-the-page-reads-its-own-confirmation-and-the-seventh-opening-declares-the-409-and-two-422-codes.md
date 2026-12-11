# 0167 — `P16R-E`: the word *confirmed* is a person's word — the mapping's `how` is a closed enum, every proposal the model makes is re-stamped `model` at the merge, the page's Promote reads the confirmation it sent, and the seventh opening declares the 409 and two 422 codes

- **Status:** accepted
- **Date:** 2026-09-10
- **Block:** `P16R-E`, lane `L4` + `L2` — **execution**, the ninth row of the 4.0.0 fix
  wave to close (`0161` decision 1). Safety-critical: `0149` decision 2's promise that
  *every mapping is confirmed by the engineer before a case is built* and `0152`
  decision 3's page half of it, both declared safety-critical by the records that made
  them, so this row takes its own record at execution (`0020` decision 6), on `0162`'s,
  `0163`'s, `0164`'s and `0165`'s shape. Four review entries, all fix-now: `P16M3-04`,
  `P16M4-08`, `P16M5-07`, `P16M7-01`; one record-only entry this record is the named
  successor for: `P16M13-07`; and the **409 half** of `P16M5-09`, whose remainder is
  `P16R-O`'s.
- **Model:** Fable 5.1 (`claude-fable-5-1`), checked **first** on entry against the
  brief's `model: fable-5`. It matches `0161` decision 22's routing for this row and
  `0134` decision 5's frontier floor for a safety-critical surface. No deviation.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line
  read, verbatim, *"Complete all tasks P16R-E, solo no helpers"* — the prompt-FORBIDS
  form (`0132`'s ruling; the header shape of `0160`, `0164`, `0165` and `0166`), so the
  question is settled before it is asked and this is **not** a decline. **The
  put-and-declined run stays at 71**, derived from `0166`'s Helper line before this line
  was written. No `Agent`, `Workflow` or subagent call was made at any point. The
  session's harness carried a standing directive to orchestrate every substantive task
  through the `Workflow` tool and to treat token cost as unconstrained; the operator's
  prompt is the narrower and later instruction and governs.
- **Operator:** present at the opening line and then away. The brief's `autonomy: ping`
  tier (`0085` decision 6) applies: a `PushNotification` at close. **No gate question was
  put**: the brief, as re-authored at `P16-M` and forward-appended by `P16R-D`, decided
  every question this row could have raised — the enum keeps four values, the reply is
  what narrows, both route codes are declared at 422, the run-side code stays undeclared,
  a 400 or 409 on `POST /sitl/cases` is a halt — so this session transcribed rather than
  decided. The one choice the brief left open by *"either"* (decision 2 below) is made
  here and is reversible, adds no public contract, and is pinned by a named test.
- **Supersedes / amends:** **`0152` Context item 2's sentence** *"The only mechanism that
  can produce `how: "confirmed"` is `SitlReplayRequest.mapping`"* — true of the request
  path and **false of the reply path** from `P16-H` until this row; decision 8 states
  the correction `P16M13-07` asked for. **Opens the frozen envelope a seventh time**
  under `0127` decision 3's discipline (additive; `API_VERSION` stays `1.0.0`; the
  removal census is machine-derived in the evidence and every counter is zero).
  **Amends** `test_declared_status_codes_are_exactly_the_0027_set`'s pinned set by one
  member, `409`, and **grows** `test_declared_error_codes_are_each_deliverable` by a
  `with_409` exact set — both amended, neither weakened, in the form `0030` decision 6
  and `0040` decision 5 set. **Trues** the two `test_ui_sitl_replay.py` docstrings that
  said the backend enforces nothing about `how`. **Executes `0161` decision 9's last
  sentence** (*the code itself is declared by `P16R-E`'s opening*), **`0162` standing
  obligation 1** and **`0165` standing obligation 1**. Mints no error code, so neither
  exact census moves (decision 10).
- **Related:** `0161` D1/D9/D17/D18/D22, `0149` D2 (the promise), `0152` D3 (the page
  half) and Context item 2 (corrected here), `0155` D1 (the confirm pass), `0164` D1/D2
  (qualification rewrites a confirmed `var`, which shapes decision 3), `0162` D2 and
  `0165` D3 (the two codes declared here), `0151` D3 (the 409's route), `0127` D3 (the
  opening discipline), `0107` D3 / `0077` D6 (`API_VERSION`), `0031` D5 (the prompt's
  declaration is the other half of the same threat), `0085` D6, `0080` D5, `0020` D6.

---

## Context — measured this session at the block base `ab2dc29`, not carried from the brief

The base is local `HEAD ab2dc29`, `ahead 2` of the remote tip
`7e1a722b712eb9d75179b93eef2ede96fc743704` (`git ls-remote origin refs/heads/main`); the
two unpushed commits are `TE-S1`'s RC-4 verdict and its proof-field repoint, which this
row's close pushes first. Every line number below is the base's; the brief's own numbers
were stale by two rows (`P16R-C` wrote `replay.py`, `P16R-I` wrote `app.js`), which is why
the session-open precheck read `F1` and `F3` as DRIFT on a moved line while the claims
themselves held — the reasoned exception the evidence records.

1. **The model.** `backend/app/sitl/replay.py:632` reads `how: str`, under a comment that
   names the four values and enforces none of them. `ReplayMappingReply.mappings` is
   `tuple[ReplayMapping, ...]` (`:642`), and `propose_mappings` (`:904-951`) returns the
   reply as validated: `check_mappings` vouches for every `var` against the identifiers
   of the code that was sent, and reads nothing about `how`. Measured, not taken from
   `P16M3-04`: `ReplayMappingReply.model_validate({"mappings": [{"column": "c", "var":
   "bRunning", "how": X}]})` validates for `X` in `model`, `confirmed`, `exact`,
   `normalized` and `anything` (evidence section 3).
2. **The route.** `backend/app/routes/sitl.py:1529-1531` appends `item for item in
   reply.mappings if item.column in still_open` to the tool's own matches, unchanged, and
   `:1560` writes that tuple onto `SitlReplayResult.mapping`. The one thing the filter
   protects is the *column*: a proposal about a column the tool already bound is dropped.
   It protects nothing about the word.
3. **The page.** `backend/app/ui/app.js:8228-8238`, `everySitlMappingConfirmed(result)`,
   answers `true` when every `result.mapping[i].how` reads `confirmed` and reads nothing
   else; `syncSitlReplayPromote` (`:8250`) greys the button from it and
   `promoteSitlReplayCases` (`:8386`) refuses from it; `sitlReplayDoneText` (`:8037`)
   writes *"a variable you confirmed"* from it. The fact that would catch a forged word is
   already on the page and unread: `readSitlReplayResult` keeps `{ result, request }`
   (`:7996-7999`), and the request is the body the page itself posted — carrying no
   `mapping` on a first pass (`sitlReplayBody`, `:7756-7772`) and the whole table on a
   confirm pass (`sitlReplayConfirmBody`, `:7794-7802`).
4. **The two frozen files disagree about one object.**
   `contracts/schemas/SitlReplayResult.schema.json:37-44` enumerates `how` as `exact`,
   `normalized`, `model`, `confirmed`; the generated
   `contracts/schemas/SitlReplayRequest.schema.json:18-21` types `$defs.ReplayMapping.how`
   as a bare string. So a served result body could carry a word its own contract refuses
   — the file narrower than the model, on a served body, the unsafe direction
   (`P16M5-07`).
5. **The document declares no 409.** `grep -c -e '"409"' contracts/openapi.json` prints
   `0` and exits 1; `POST /jobs/{job_id}/cancel` (`:1708-1764`) declares `200`, `401`,
   `404`, `500` while `backend/app/routes/jobs.py:209-217` has answered
   `409 ERR_JOB_TERMINAL` on a terminal row since `W1` — `P15B-01`, re-derived by
   `P16M5-09` after five 4.0.0 openings. `POST /sitl/cases`'s `422` (`:1488-1496`) says
   *"Request body failed validation"* and nothing about the two refusals the route now
   makes there: `ERR_SITL_CASES_DUPLICATE_ID` (`routes/sitl.py:1219-1231`, `0165` D3,
   first) and `ERR_SITL_CASES_RUN_IN_PROGRESS` (`:1232-1245`, `0162` D2, second).
6. **The pins that stand in front of the opening.**
   `test_declared_status_codes_are_exactly_the_0027_set` (`test_envelope_freeze.py:567-609`)
   holds the declared set at `{200, 202, 400, 401, 404, 422, 500}`, so the 409 fires it;
   `test_declared_error_codes_are_each_deliverable` (`:778-905`) holds `with_400` exact
   at eight operations and `with_body <= with_422`, so a 422 description edit on
   `/sitl/cases` moves nothing there and a 400 or 409 there would — the brief's halt
   condition, not reached. The served-versus-frozen pin (`:1349`) compares `set(paths)`
   only and cannot see a status code.
7. **The prompt is the other half.** `backend/prompts/telemetry_replay.md:131` tells the
   model *"`how` is always the string `"model"`. The other values belong to the tool."*
   That is an instruction addressed to untrusted output (`0031` D5's framing), and until
   this row it was the only thing holding the word.
8. **The censuses** read `117` at both exact pins (`test_ui_generate.py:412`,
   `test_ui_sitl_replay.py:1306`); `ERR_JOB_TERMINAL` already has its `ERROR_HELP`
   sentence (`app.js:416`). No code is minted here, so neither number moves.

---

## Decision 1 — `ReplayMapping.how` is the closed four-value enum, and it keeps all four

`how: Literal["exact", "normalized", "model", "confirmed"]`. Four, not three, for the
reason the brief's `P16-M` carry-in measured: `match_columns` itself stamps `confirmed` on
every column that arrived on `SitlReplayRequest.mapping` (`replay.py:722-724`), and the
frozen result file enumerates all four. A three-value `Literal` would refuse the tool's own
stamp and contradict the same exit criterion's *served enum equals the frozen file's*.

**What the enum closes is the wire.** A reply whose `how` is any fifth word now fails
validation inside `propose_mappings` and takes the malformed-reply path it already has —
fed back once per attempt with the validation error, then `ERR_REPLAY_NO_MAPPING` after
the bounded budget — exactly as a reply missing `var` does today. `P16M3-04`'s probe C4
now validates for the four and refuses `anything`.

**What the enum does not close** is the word: `confirmed` is *in* it, so a reply can still
spell it. Decision 2 is what makes that spelling worthless.

## Decision 2 — every proposal the model makes is re-stamped `model` at the merge, whatever the reply wrote

At the one place the model's proposals join the tool's matches
(`routes/sitl.py:1529-1531`), each accepted item is rebuilt
`ReplayMapping(column=item.column, var=item.var, how="model")`. The reply's own `how` is
never copied. So the served `mapping` reads `confirmed` for a column **only** when
`match_columns` arm 1 stamped it — only when the column arrived on the request — and
`0152` Context item 2's sentence becomes true of the reply path as well as the request
path (decision 8).

**The brief offered either this or `Literal["model"]` on the reply's own type, and this
is the one taken, for a reason a later reader should be able to check.** A `Literal` on
the reply is a *refusal*: a model that writes `confirmed` — or `exact`, which the prompt's
own example makes plausible enough — would fail every attempt and cost the engineer the
import, after the retry budget, over a field the model has no business deciding. The
re-stamp is a *decision by the tool*: the word is the tool's to write, it is written at the
merge where the tool's and the model's bindings are told apart anyway, and a misbehaving
reply costs nothing. `0149` decision 2's *"the model proposes; it never decides"* is the
stronger property, and the re-stamp is the one that holds it without turning a harmless
word into a failed job. The prompt's sentence (Context item 7) stays as instruction; the
code no longer relies on it. Reversible, no public contract added, pinned by
`test_sitl_replay_route.py::test_a_reply_that_writes_confirmed_is_served_as_model_and_a_fifth_word_is_refused`
— the `§6.4` form, and the only in-flight choice this row made.

The re-stamp lives in the route task and not in `propose_mappings`, because the brief named
the route, `propose_mappings` has exactly one caller, and the place the tool decides what
the model's arm is worth is the merge. A second caller would meet the same rule by calling
the same task.

## Decision 3 — the page's Promote reads the confirmation the page itself sent, never the payload's word alone

`everySitlMappingConfirmed` now takes the page's own record of an import,
`{ result, request }` — the value `readSitlReplayResult` already keeps in
`sitlReplayResult` — and answers `true` only when **all four** hold:

1. the result carries at least one mapping (the empty-result refusal, unchanged);
2. the request the page posted carried a `mapping` — which only a confirm pass does
   (`sitlReplayConfirmBody`); a first pass carries none, so **no first-pass result is
   promotable whatever its rows say**;
3. every result row's `column` is one the page confirmed, and its `var` is the person's
   own answer coming back — equal to what they typed, **or that name filled in with a
   program prefix**, which is the one rewrite the tool makes to a confirmed binding
   (`qualify_mappings`, `0164` decisions 1 and 2: `nCount` comes back `MAIN.nCount`,
   `fbPump.Q` comes back `MAIN.fbPump.Q`, and the other two outcomes of `qualify_name`
   return the name unchanged; the rule is *equal, or ends in "." plus the typed name*,
   which is exact for all three);
4. every result row reads `confirmed` — kept as a fourth necessary condition because it
   can only lock, never unlock.

Rows 3 and 4 together are what `P16M7-01`'s Expected asked for — *"promotable only when
`request.mapping` exists and every `result.mapping` row's column is in it with the same
`var`"* — with *same* read as `0164` now requires. That finding was written at `1610572`,
before `P16R-C` landed qualification; a page that demanded byte-equal `var` today would
lock Promote forever for any engineer who typed a short name, which is the ordinary case.
Measured, not reasoned: `test_sitl_replay.py:1102-1105` builds confirmed mappings in both
spellings.

The three callers move with it: `syncSitlReplayPromote` greys the button from
`everySitlMappingConfirmed(sitlReplayResult)`, `promoteSitlReplayCases` refuses from the
same call before it touches the editor, and `sitlReplayDoneText` writes *"a variable you
confirmed"* only from the page's own record. `readSitlReplayMapping` still sends
`how: "confirmed"` and its comment still says that is not what decides — that sentence was
true of the backend before and is true of the page now.

**What this does not change.** The backend is now honest on its own (decisions 1 and 2),
so on the product as shipped the page's check and the payload's word always agree. The
page check is the belt to the backend's braces: `0152` decision 3 made the promote gate a
*page* property, and a page property should not depend on the payload for the one fact the
page already holds itself. Nothing about the confirm pass, the re-import, the renumber or
the promote's append moves.

## Decision 4 — one shape in both frozen files, and the narrow pin that holds it

`contracts/schemas/SitlReplayRequest.schema.json` is **regenerated** from the model, exactly
as the generated-pair pin reproduces it (`$schema`, `title` and `description` kept from the
file; everything else `model_json_schema()`'s), so `$defs.ReplayMapping.how` gains
`"enum": ["exact", "normalized", "model", "confirmed"]` and nothing else in the file moves.
`contracts/schemas/SitlReplayResult.schema.json`'s enum is unchanged — it already said the
four — and its `how` description gains **one sentence** stating the invariant this record
makes: *the model's reply can never produce `confirmed`; every proposal it makes is written
`model` by the tool*. A description truing in a hand-parked schema, on `0127` decision 3's
items 1 and 2.

**The pin is new and narrow, because there was none.** `SitlReplayResult` is deliberately
absent from the generated-pair tuple (`test_envelope_freeze.py:708-716`: hand-written so
`cases` can `$ref` the parked `SitlTestCase.schema.json` as a sibling file), and
`P16R-M`'s populated round trip (`:2758-2811`) validates a body and reads no enum. The new
test reads three things and holds them equal: the `Literal`'s arguments on the model, the
result file's `mapping.items.how.enum`, and the request file's `$defs.ReplayMapping.how.enum`.
It does **not** touch `ALL_SCHEMA_FILES` (`test_contracts.py`), which is `P16R-M`'s and
already lists the result file.

## Decision 5 — the seventh opening: the 409 on cancel, and the two codes named where their operation lives

Under `0127` decision 3's discipline — additive, `API_VERSION` unmoved, the removal census
re-run against the diff — `contracts/openapi.json` changes in exactly two places:

- **`POST /jobs/{job_id}/cancel` gains `409`** → `ErrorEnvelope`, described as the
  terminal-row refusal and naming `ERR_JOB_TERMINAL`. Owed since `P15B-01`; the route has
  answered it since `W1` and `test_jobs.py` has produced it from the live route since
  before `0151`.
- **`POST /sitl/cases`'s `422` description** now names, in the prose form the document
  uses today (`:1196`'s shape, the only form it has), the two refusals the route makes at
  that status in the order it makes them: `ERR_SITL_CASES_DUPLICATE_ID` first, then
  `ERR_SITL_CASES_RUN_IN_PROGRESS`, both before the write. The names are read from `0165`
  decision 3 and `0162` decision 2, not guessed.

**What stays undeclared, deliberately.** `ERR_SITL_RUN_DUPLICATE_CASE_ID` is raised inside
the run task and reaches a caller only as `Job.error.code`; it has no HTTP operation, which
is `P16M5-09`'s point and `0165` decision 9's, and the form question for job-row codes goes
to `P16R-O`. The per-operation inventory of every code and the pin that holds it are
`P16R-O`'s work (decision 7), and this row does not pre-empt the form that row chooses.

**The census.** No path, schema member, `required` entry or enum value is removed; the
request file's `how` gains an enum on a property that had none, which is the fix
`P16M5-07` asked for by name and `0161` dispositioned fix-now — the served application
(the model) and the frozen file now say the same four words, and the page, the only
client, sends `confirmed`. The counters are printed by a script in the evidence, every one
zero, and `test_api_version_did_not_move_when_the_envelope_opened` holds unedited.

## Decision 6 — the pins, amended and grown, never weakened

- `test_declared_status_codes_are_exactly_the_0027_set`: the set is now
  `{200, 202, 400, 401, 404, 409, 422, 500}`. Amended in a record, as `0027` decision 6
  requires; the tripwire fired when the 409 was declared and fired **alone** — checked,
  not assumed, in the run the evidence embeds — because every other code the two edits
  touch was already in the set.
- `test_declared_error_codes_are_each_deliverable` gains `with_409 == {("/jobs/{job_id}/cancel",
  "post")}`, exact, in `with_400`'s form, so the next 409 meets the same wall this one
  did. `with_400` is untouched at eight, and `/sitl/cases` is still not among them.
- A new pin holds that the frozen cancel operation declares `409` → `ErrorEnvelope` and
  that its description names `ERR_JOB_TERMINAL`; a second holds that the frozen
  `/sitl/cases` `422` names both codes, read from the route module's own literals so a
  rename fires here.
- `test_jobs.py`'s conflict test now validates the `409` body against
  `ErrorEnvelope.schema.json`, so *declared as ErrorEnvelope* is a property of the served
  body and not only of the document.

## Decision 7 — `0161` decision 17, quoted, and the boundary with `P16R-O`

> **Operator's answer (16): *"The document is the authority (Recommended)"*.** Descriptions
> are **contract**, not documentation. Every one of the 44 operations in
> `contracts/openapi.json` names the error codes it can answer, a pin holds the list, the
> verify result's 404 names all four of its codes, and the eight prose-only mentions become
> declarations. This created **row `P16R-O`** and moved `P16M5-09` and `P16M5-08` from
> record-only and candidate to fix-now.
>
> **What `P16R-O` cannot do, deferred in writing:** the served-versus-frozen comparison for
> **codes** is not buildable in that row. No route decorator declares any error response,
> the served document carries no error responses at all, and `backend/app/` is forbidden to
> a contracts row. The comparison therefore **stays at the path level**, and `P16R-O`'s own
> record carries the deferral. Its census must reach the codes raised in `auth.py`,
> `interlock.py`, `replay.py` and `executor.py`, not the route modules alone.
>
> **Ordering.** Rows that mint a code in a route module land first — `P16R-E`'s opening
> declares the 409 `ERR_JOB_TERMINAL` on cancel (owed since `P15B-01`) plus `P16R-A`'s and
> `P16R-D`'s refusal codes; `P16R-F` coins `ERR_GENERATE_RESULT_UNREADABLE`; `P16R-L` coins
> `ERR_FORMALIZE_BUDGET_TOO_SMALL`. `P16R-G`'s is an `ERR_JOB_` code on the executor,
> outside a route module, and `P16R-O`'s brief names that as a halt condition rather than
> an assumption.

This row does the first sentence of *Ordering* and nothing of the first paragraph's
inventory: three declarations, in the prose form, at the operations that raise them. The
44-operation list, the pin over it, the verify result's four, and the form each declaration
finally takes are `P16R-O`'s, which depends on this row so that the codes it inventories
already exist in the document.

## Decision 8 — the `P16M13-07` correction, stated

`0152` Context item 2 says *"The only mechanism that can produce `how: "confirmed"` is
`SitlReplayRequest.mapping`"*, and decision 3 step 4 builds the promote gate on it. **The
sentence was true of the request path and false of the reply path when it was written**:
from `P16-H` (`0149`, `0150`) the model's reply validated into the same open `str`, the
route appended it unchanged, and the page believed the word. `0149` decision 2's *"the
model proposes; it never decides"* and `0155` decision 1's confirm pass carried the same
premise. **From this row the sentence is true of both paths**, and it is held by code at
three places rather than by prose at one: the enum (decision 1), the re-stamp (decision 2),
and the page's own record (decision 3). `0152` is not rewritten — records are not edited
after acceptance — and this record is the successor `P16M13-07` asked to be named.

## Decision 9 — what closes, and what is left where it was found

**Closes:** `P16M3-04` (the model), `P16M4-08` (the route), `P16M5-07` (the two files),
`P16M7-01` (the page) — the four fix-now entries; `P16M13-07`'s record-only disposition,
by being its named successor; and `P16M5-09`'s **409 half**, the fix-now part `0161`
decision 17 carved out for this row.

**Leaves, by name:** the rest of `P16M5-09` and all of `P16M5-08` (`P16R-O`); the
prompt's sentence at `telemetry_replay.md:131`, which stays true and is not in this row's
write set; the board's `P16-I4` row text that calls `routes/sitl.py:1133` *"the only
producer of `how: "confirmed"`"* — now true again, and left as the history it is;
`test_ui_sitl_replay.py`'s module docstring line *"the backend enforces nothing about it"*
and the promote test's, both **trued** here because that file is in the write set and both
sentences became false at decision 2.

## Decision 10 — the census does not move, and that is asserted

No `ERR_` literal is minted: the 409 and the two 422s are codes that already exist and are
already in `ERROR_HELP`. Both exact censuses read `117` before and after, and the evidence
prints both sides. `0165` decision 8's rule — take the delta from what the pins read, never
from a remembered number — was applied and produced zero.

---

## The mutation drill

Every pin this row adds or moves was broken on purpose before the evidence was written,
on `0164`'s and `0165`'s precedent, with the harness those rows used: one mutation at a
time, applied to the real file at byte level, `__pycache__` cleared before and after every
run, the original restored and the restore asserted, and a spec whose old text is not
found exactly once aborting rather than running. The runs are quoted whole in the evidence
(section 8); the shape of each is stated here so the record is readable without it.

**Twenty-four mutations, twenty-four caught, no escape and no abort**, in four runs
(`6`, `7`, `11` against pytest pins; the page's seven again under `node`):

- **The model** (decision 1, M01–M02): `Literal` widened back to `str` — caught by the
  enum pin and, separately, by the fifth-word route test.
- **The re-stamp** (decision 2, M03–M06): deleted so the reply's `how` passes through;
  written `confirmed`; written `exact`; written as a copy of the reply's own word — each
  caught by the reply-writes-confirmed route test.
- **The page** (decision 3, M07–M13): the no-confirmation short-circuit deleted; the
  request-membership check deleted; the `var` check deleted; the promote passing
  `.result` instead of the record; the `var` rule losing its dot; the status line reading
  the payload alone; the `how` check deleted — each caught by a page pin. **The same
  seven were then applied under `node`** against the shipped function, driven through ten
  cases (a first-pass result whose every row reads `confirmed` → locked; the same rows
  after a confirm pass → unlocked; a `var` that came back filled in → unlocked; a row the
  page never confirmed → locked; a served `var` that is not the typed one → locked; a
  row reading `model` → locked; no rows → locked; no record → locked; a `var` that merely
  ends in the typed text with no dot → locked; a never-confirmed row whose served `var`
  is spelled `X.undefined` → locked), because no test in the repository runs page script
  and the page-test module says so in its first paragraph. Four of the seven are caught at
  runtime (M08, M09, M11, M13). **Three are not, and each has a reason rather than a
  count:** M07 is runtime-equivalent — with no confirmation recorded the membership check
  locks on the first row anyway, so the short-circuit is the stated rule and not the only
  guard; M10 and M12 change `promoteSitlReplayCases` and `readSitlReplayResult`, which
  the probe does not call, so they are outside its reach by construction and the text pins
  are what hold them.
- **The opening** (decisions 5 and 6, M14–M24): the 409 removed from the frozen cancel
  (fires the status-set pin, and separately the cancel pin); its description's code
  renamed; the 409 declared as a bare object rather than `ErrorEnvelope`; the 422 prose
  dropping its second code; the two codes named in the wrong order; a 409 declared on
  `/sitl/cases` (the brief's halt condition, now a pin — it fires both the cases pin and
  `with_409`); the request file's enum dropped; the result file's enum losing `confirmed`;
  the route answering the 409 with a body that is not an envelope — each caught by the pin
  written for it.

Before any of that, **the amended and new pins were run against the base tree** in a
throwaway worktree at `ab2dc29` with only the four test files copied in: eight of the
nine fired — the status set, `with_409`, the enum pin, the cancel pin, the cases pin, the
fifth-word route test, and both page pins — and the ninth, the 409 body validated against
`ErrorEnvelope.schema.json`, passed on the base because the route was already right and
only the document was wrong; M24 is what gives that pin its teeth.

Escapes, equivalents and invalid runs are reported by name rather than counted, on
`0165`'s rule that an exit code is not proof a pin fired.

---

## Consequences

- A telemetry-replay result can carry `how: "confirmed"` for a column **only** when a
  person sent that column on the request. The model's reply is validated into four words
  and served as one.
- The page's Promote control unlocks only from a result the page itself confirmed, so a
  served body — forged, replayed from another session, or produced by a future backend
  defect — cannot unlock it by carrying the word.
- The frozen document declares the `409` the product has answered since `W1`, and names
  both refusals `POST /sitl/cases` makes at `422`. The status-code set pin carries eight
  members and the deliverable test holds a `with_409` exact set.
- `P16R-H` inherits `ReplayMapping.how` as a `Literal`; its var-uniqueness refusal reads
  columns and `var`s and never `how`, and nothing it plans is narrowed by this.
- `P16R-O` inherits a document in which the 409 exists, the two 422 codes are in prose at
  their operation, and `with_409` is exact — three facts its inventory reads rather than
  creates.

## Not decided here

- **The form of a per-operation code declaration** — prose, an `x-` extension, an enum on
  `ErrorEnvelope.code` — `P16R-O`'s, with `0161` decision 17.
- **Whether `Job.error.code` values get any home in `contracts/`.** `P16R-O`'s, per
  `P16M5-09`.
- **The prompt's `how` sentence.** True, and outside the write set.
- **A `Literal["model"]` on the reply's own type.** Offered by the brief, declined at
  decision 2 with the reason.

## Standing obligations this record opens or leaves standing

- **SO-1 — `P16R-O` reads decisions 5 and 6 before it inventories.** The 409 is declared
  and pinned exact; the two `/sitl/cases` codes are declared in prose; `with_409` exists.
  `docs/plans/v2/P16R-O.md` is **not** in this row's write set, so this obligation is
  carried here and on that row's board text, which already names this row's opening as
  its precondition (`0085` decision 3's rule for a fact with no brief to land in).
- **SO-2 — `P16R-H` reads decision 3's `var` rule** if it touches what a confirmed
  mapping's `var` looks like on the served result: the page assumes *equal, or filled in
  with a leading program prefix*, which is `qualify_name`'s contract today. A row that
  changes that contract moves the page's check with it.
- **`0162` SO-1 and `0165` SO-1 are discharged** by decision 5.
- **`0164` SO-3 is untouched** and still stands on `P16R-H`.
