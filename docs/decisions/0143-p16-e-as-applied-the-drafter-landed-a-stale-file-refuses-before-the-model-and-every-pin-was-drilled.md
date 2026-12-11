# 0143 — `P16-E` as applied: the drafter landed, a stale file refuses before the model, and every pin was drilled

- **Status:** accepted
- **Date:** 2026-09-03 (the session's local date; the machine-written captures in the
  evidence carry UTC)
- **Block:** `P16-E`, lane `L3`, executing `docs/plans/v2/P16-E.md` as authored at
  `c35c928` and cited at `75123c4` under `0142` (facts pinned at `318bcb0`). This is the
  record `0142` names the executing session as owing, in `0141`'s as-applied shape: the
  diff **as applied**, the arithmetic with both sides printed, the pins as they fired, the
  mutation drill, the points decided in flight, the deviations, and the hand-offs `0142`
  decision 7 lists. **`0142` gained decisions 10 and 11 during this session**, both
  from halts this session put to the operator rather than decided in flight.
- **Model:** **Opus 5** (`claude-opus-5`) — checked **first** on entry, before the
  preconditions, and recorded in the evidence header. `0134` decision 5 routes execution
  for the rest of 4.0.0 to Opus 5, and `0142`'s Context records that the per-row override
  to Fable was stated as available and **not** recommended. No fix budget was exhausted
  and no gate failed twice, so the *"recommend elevation to Fable 5"* sentence
  (`0134` decision 5 point 4) is **not owed** and is not carried. The session did halt
  once, and not for a fix budget — see decision 6.
- **Helper agents:** the operator was asked at the gate and answered **"alone, plus
  read-only checks along the way"**. Every file in this block was written by this session
  by hand. Three **read-only** review agents were run over the finished tree — safety,
  correctness, and brief conformance — requested on Opus 5 because the account's Fable
  credit is exhausted (`0134` decision 5 point 1's standing helper authorisation covers
  brief *authoring*, not execution, which is why the question was put rather than
  assumed). No agent wrote, staged, or committed anything. What they found is in
  decision 7.
- **Safety-critical:** **yes**, on two counts, and both were the reason `0142` exists:
  the block adds the product's **sixth** agent system prompt (`0031` decision 5), and the
  task it drives sends untrusted controller code to a model. `run-block` §5's list is
  otherwise untouched — the interlock is not called, no path guard moves, nothing reaches
  a target.
- **Cites:** `0142` (all ten decisions), `0141`, `0140` D2 and D5, `0138` D7, `0134` D5,
  `0130` D2, `0128` D3/D5/D6, `0125` D1 and D2, `0113` D1/D4, `0101` D3/D4/D5, `0097`,
  `0094` D5, `0087` D3/D7, `0080` D2/D3/D5, `0069` D6, `0060`, `0042` D2/D3, `0035` D5,
  `0032` D1/D3, `0031` D5/D6, `0030` D1, `0027` D3/D7, `0026` D5/D8, `0020` D6.

---

## Context — measured at `75123c4`, before the first edit

`precheck.py docs/plans/v2/P16-E.md` ran before any edit: **28 facts, 28 OK, 0 DRIFT, 0
BASELINE-UNAVAILABLE, 0 TIMEOUT**, every `live` byte-identical to its `base` at `318bcb0`.
Each `live` block was read against its claim rather than only its verdict. The tool's own
`LIMIT` note is carried into the evidence verbatim: a rederive that reads state outside
the working tree answers the same in both runs for reasons that have nothing to do with
the tree, so `OK` there means *did not change*, not *was verified*. No fact in this brief
is of that kind — all 28 read the tree.

The byte census before the first edit found **three CRLF files** among the ones this block
edits — `backend/app/routes/sitl.py` (CR 561 = LF 561), `backend/prompts/README.md`
(19 = 19) and `backend/tests/test_envelope_freeze.py` (2769 = 2769) — with everything else
LF. `test_repair.py`, which entered the write set mid-block (decision 10 of `0142`), is
also CRLF at 2193 = 2193. All four were edited at **byte level** and all four are still
balanced CRLF after the last edit; the census is printed both sides in the evidence.
`DEF-65`'s rule was met a fourth time: no test in this block asserts anything about what a
checkout did to a file.

## Decision 1 — the drafter as landed

`backend/app/sitl/cases.py` is **pure**: it opens no file, reaches no network, touches no
target, and imports nothing from `backend.app.sitl.ads_client`, `backend.app.sitl.ams`,
`backend.app.routes` or `subprocess`. The hygiene pin asserts that **by AST** over both new
modules and not by text — the text form was written first and **failed**, because
`cases.py`'s own docstring documents the rule it was being checked against. That is the
same shape as the evidence self-check matching its own prose, met in a test this time, and
the pin now carries a non-vacuity assertion (`seen >= 10`) so it cannot pass by walking no
imports at all.

The four wire models `P16-A` declared moved here **verbatim** from `routes/sitl.py:148-230`
with `_no_explicit_null`, and are re-exported from the route module in the
`sitl_deploy_task` form so that every importer resolves unchanged — proved by running the
four importing test modules, three of them `forbidden`, **before** anything else was
written: 252 passed, no edit to any of them.

The tool assigns every id (`CASE-001` onward, positionally), refuses the whole reply when
any case has any problem, and reports in `warnings` — the tool's own sentence, not the
model's — every approved requirement no case traces to. `check_case` reuses
`code_identifiers(code_shown(prompt))` from `formalize.py` by **import**; `def
code_identifiers` still exists in exactly one module in the tree.

## Decision 2 — the refusals as landed, and their order

Ten codes, all quoted literals in `routes/sitl.py` (the census reads them). **Eight of the
ten can never have reached a model**: two are the read route's (`NOT_FOUND`,
`UNREADABLE`), and six are the task's refusals made before the provider is called. Only
`PROVIDER_UNAVAILABLE` and `INVALID_DRAFT` can arise after a call. The order in `sitl_cases_generate_task` is the
design and each route test proves the refusal with a provider that raises if it is
reached:

1. an approved set stored and `replace` false → `ERR_SITL_CASES_APPROVED_EXISTS`
2. no / unreadable / unapproved / empty approved requirements → one code,
   `ERR_SITL_CASES_NO_APPROVED_REQUIREMENTS`
3. no provider → `ERR_SITL_CASES_NOT_CONFIGURED`
4. **the budget could not fit a FIXED section** → `ERR_SITL_CASES_BUDGET_TOO_SMALL`
5. **a selected file changed after it was indexed** → `ERR_SITL_CASES_STALE_INDEX`
6. no code reached the prompt → `ERR_SITL_CASES_NO_CODE`, **read off the bundle and not
   off the prompt text** (decision 11 of `0142`, and decision 8 below)

Steps 4 and 5 are the safety-critical pair. Step 4 is `0125` decision 1's form —
`0142` decision 9 — and reads the **bundle**, never `prompt_payload.system == ""`: the
bundle distinguishes *the caller passed none* from *the budget dropped them*, and the
empty-string test cannot. Its message names the resolved budget, the section that did not
fit and the request's own `budget` field, and **never** the environment variable
(`0069` decision 6); the page's own `test_the_page_never_names_the_context_budget_variable`
ran green in the same `-k` selection. Step 5 raises with the boundary's notes joined by
`; ` — verbatim, because they already name the stored path and the remedy and a sentence
written in the route could name neither.

## Decision 3 — the store as landed, and the one thing the brief did not foresee

`backend/app/sitl/case_store.py` is `requirements/review.py` copied exactly, names changed:
`sitl-cases.json` is the **fifth** fixed-key, self-overwriting file under the data dir and
therefore **not** a new accumulating producer (`0087` decision 7). `write_draft` refuses an
approved set; `write_reviewed` accepts either state and has **one caller**, `POST
/sitl/cases`, asserted by file and by count across the four sitl and route modules;
`load_approved` is the consuming read and has **no caller until `P16-G`**.

**One thing in that copy was wrong, and the test found it rather than production.** A plain
`model_dump(mode="json")` — what `review.py` does — writes `"cycles": null` for a wait step
that carries `ms`, and `_no_explicit_null` then **refuses that document on the way back
in**: the store could not read the file it had just written. The parked
`SitlTestCase.schema.json` types those optional fields `string`, `integer` and `number`
with no null, so an absent optional must be **omitted**, not sent as null. `review.py` does
not meet this because `Requirement`'s only optional field is genuinely nullable in its
schema.

`exclude_none=True` — the form `test_envelope_freeze.py`'s populated round trip already
uses for `SitlRunRequest` — is **not** the fix, and the difference matters: the file types
`value` and `expected_value` as `{}`, which keeps accepting null, and both are
**required**, so `exclude_none` drops a required field and writes a document neither the
schema nor the model will read. That pin never meets the case because `_populated_case()`
carries no null and a *request* is never read back; a *store* is read back every time.

What ships is `case_store.stored_form()`, `model_dump(mode="json", exclude_unset=True)`:
exact in both directions, and it **cannot** drop a required field, because a required field
is by construction always in `model_fields_set` — it had to be supplied for the model to
validate at all. Decided in flight under `run-block` §6.4 (reversible; the wire is the
route's `response_model`, not this), and pinned by
`test_case_store_round_trips_every_optional_shape`, which carries all three distinguishing
shapes in one set: a `wait` with `cycles` and no `ms`, an expectation with neither
`tolerance` nor `within_ms`, and an expectation whose `expected_value` is explicitly null.
`test_envelope_freeze.py`'s new round-trip pin serialises through `stored_form` for the
same reason — it holds the **stored document** to the contract, not a shape assembled only
in a test.

## Decision 4 — the envelope as landed, and the arithmetic with both sides printed

| | before | after |
|---|---|---|
| `contracts/openapi.json` paths | 32 | **34** |
| `contracts/openapi.json` schemas | 41 | **43** |
| `/sitl` paths | 5 | **7** |
| `ALL_SCHEMA_FILES` entries | 28 | **30** |
| generated request pairs | 14 | **15** |
| `ERROR_HELP` census | 74 | **84** |
| agent system prompts | 5 | **6** |
| job registrations | 7 | **8** |
| fixed-key store files | 4 | **5** |
| `require_simulation_target(` in `routes/sitl.py` | 3 | **3** |
| `API_VERSION` | `1.0.0` | `1.0.0` |

The sorted `/sitl` paths are `['/sitl/cases', '/sitl/cases/generate', '/sitl/deploy',
'/sitl/deploy/{job_id}/result', '/sitl/preflight', '/sitl/run', '/sitl/{job_id}/result']`.
**Additions only**: the cached diff over `openapi.json` removes **zero** lines, which is
why the two path entries were inserted before the last key rather than appended after it.
The freeze passed **whole**, 75 tests, and **no pin needed a removal**.

`SitlCaseSet.schema.json` is hand-written so `cases` can `$ref` the parked
`SitlTestCase.schema.json` as a sibling **file** (`0101` decision 3) — which is what
finally gives that file a **producer** as well as a consumer, four years of this list's
`DORMANT_SCHEMA_FILES` comment notwithstanding; the comment is trued in place, fourth
instance, and both files stay in the list because the property it pins is still true of
each. `SitlCasesGenerateRequest.schema.json` is generated and joins the pair tuple.

## Decision 5 — the mutation drill: eighteen mutations, eighteen caught

Every new pin was broken once, its own `-k` run went **red**, and the file was restored by
**SHA-256** comparison against the digest taken before the mutation. `__pycache__` was
cleared between mutations. Each needle was built in the file's **own** line ending — an LF
needle misses a CRLF file — asserted to occur exactly once, and confirmed to have landed by
**re-reading the bytes**, never by assuming the write.

```
M01 CAUGHT   the stale-file check skipped
M02 CAUGHT   the unknown requirement id refusal dropped
M03 CAUGHT   the duplicate req_id check dropped
M04 CAUGHT   the no-expectation check dropped
M05 CAUGHT   a write carrying cycles accepted
M06 CAUGHT   a wait with neither cycles nor ms accepted
M07 CAUGHT   a null setup value accepted
M08 CAUGHT   a var the code never showed accepted
M09 CAUGHT   a model-supplied case id kept
M10 CAUGHT   promote yielding APPROVED
M11 CAUGHT   write_draft accepting an approved set
M12 CAUGHT   the requirements digest made order-insensitive
M13 CAUGHT   a declaration marker dropped from the sixth prompt
M14 CAUGHT   the no-code check skipped
M15 CAUGHT   the fixed-section budget check skipped (0142 decision 9)
M16 CAUGHT   the no-code guard reading the prompt text instead of the bundle
M17 CAUGHT   a non-finite value accepted and silently stored as null
M18 CAUGHT   the served body allowed to carry nulls its own schema forbids
```

`M15` and `M16` are the two worth naming twice. `M15` would send untrusted controller
code to a model with the untrusted-content declaration missing; `M16` would let
untrusted requirement text pretend to **be** the controller code. Both go red.

**`M07` and `M14`'s needles went stale** when decision 11's fix rewrote the lines they
targeted, and the harness reported them as needle-count failures rather than passing
them in silence. That is why it asserts `count == 1` and re-reads the bytes after
writing instead of trusting `bytes.replace`: a drill that skips a mutation and says
nothing is worse than no drill, because it publishes a number that is not true.

## Decision 6 — the halt, and what it cost

**The session halted once, and it was the system working.** Adding the sixth prompt
falsified `test_the_prompt_version_census_is_one_one_two_one_one`
(`backend/tests/test_repair.py:1973`), a **file** census over `PROMPTS_DIR` in a module the
brief listed as `forbidden` — the second instance of the shape `0142` decision 8 handled
one module over, and one the read-only review of `0142` decision 1 did not find because
`F3` had already accounted for that file on the strength of a *different* pin in it.

The session stopped, stated what was undetermined and which record should have determined
it, put the choice to the operator with the by-the-book alternative beside it (block the
row and hand back), and did **not** improvise. The operator's answer was to extend decision
8's treatment. That is `0142` **decision 10**, written into the gate record rather than
here, because it is decision 8's second half and splitting one problem across two records
leaves a later reader holding half of it.

Two things about the mechanism are worth recording. `staged-check` **refused** `0142`'s own
path when the amendment was first staged — the brief authorised writing `0143` and not
`0142` — so the brief's `write_set` had to say out loud that this block amends its own gate
record. That is the tool working. And the pin that fired was not wrong: its own comment
says it exists *"so a sixth agent prompt cannot be added without deciding what its version
is"*, and the thing it demanded be decided is now decided — `sitl_cases` ships at
`version: 1`.

## Decision 7 — the points decided in flight, each with the test that pins it

`run-block` §6.4: reversible, no public contract moved, each named with its test. None
touches §5's safety-critical list.

1. **`stored_form`'s `exclude_unset`** (decision 3 above) —
   `test_case_store_round_trips_every_optional_shape`.
2. **`promote` takes an `asked` keyword the brief's signature omitted.** `S3` specified
   `promote(reply, *, source, requirements_digest)` **and** that its `warnings` are the
   reply's *plus the declined ones*. Those two cannot both hold: the reply cannot say what
   it left out, so the asked set has to be passed. Pinned by
   `test_case_identity_promote_names_a_requirement_no_case_traces_to` and
   `test_drafting_loop_names_a_requirement_that_got_no_case`.
3. **The wire-visible `NOTE` comment stays in `routes/sitl.py` as well as moving.** `S2`
   said the comment block `:143-165` moves verbatim; taken literally that removes the
   `NOTE: every class docstring below is wire-visible` header from a module that still has
   five model classes in it — and that `S5` adds a sixth to, whose docstring **is**
   wire-visible. Only `:148-165`, which is specifically about the four moving models,
   moved; the `NOTE` is carried into `cases.py` and kept. Nothing pins a comment, and
   `E9`'s pins (the five definitions absent from one file, present once each in the other)
   are unaffected and green.
4. **The route test module does not redirect `AUTOMATIONAI_DATA_DIR`.** `S9` said "data dir
   at `tmp_path`" *in `test_requirements_route.py`'s image*, and that module deliberately
   does **not** redirect it: `JobStore` latches its initialisation, so moving the directory
   mid-session leaves the executor writing into a database whose schema was never created.
   The image is what was followed — both stored files are unlinked before and after
   instead. `AUTOMATIONAI_PROJECTS_DIR` **is** moved with a `chdir` beside it, per `0027`
   decision 7. The unit module, which touches no `JobStore`, does redirect it.

## Decision 8 — what the read-only review found, and what was done about each

Three read-only agents were run over the **finished** tree — safety, correctness, brief
conformance — after the suite was already green at 2175. **Nothing was taken on a
reviewer's word**: every finding was re-derived by hand, and the two that mattered were
*reproduced* before they were believed.

**Acted on.** The forged code section, the non-finite values and the served body carrying
nulls its own schema forbids — all three are `0142` decision 11, above and in that record.
Beside them, five test defects the correctness reviewer found, each real and each fixed:
the AST import pin missed `from backend.app.sitl import ads_client` (it compared
`node.module` only, so the pin had a one-line bypass); *"stores nothing"* was in a test
name and not in its body; a round-trip test validated the literal the test had just written
rather than the server's response — **fixing that is what exposed the schema violation**;
one test name claimed nine where the assertion counted six; and one claimed atomicity it
could not observe. Five prompt/checker disagreements were closed by correcting the
**prompt**, which is the half this block owns: the three case arrays are required (a model
following the old wording would have burned an attempt), names inside comments and string
literals do not vouch, a `write` carries neither `cycles` nor `ms`, values must be finite,
and the *one behaviour per case* rule no longer contradicts `req_ids` being plural.

**Considered and not acted on, each with its reason.** `_unseen_segments` duplicates the
segment-split rule that sits inline in `formalize.py:276` — the brief **specifies** that
copy (`S3`, *"formalize.py:276's check, the same split"*), because `check_property` never
exported it; the two functions that *are* exported are imported. `generate_cases` has no
empty-requirements guard of its own — the route refuses that state before the task reaches
it, and adding an unpinned second guard is scope this block does not have. A rendered
system prompt that was empty would leave `agent_instructions` with nothing excluded and
slip the budget check — true, inherited verbatim from `generate.py`, and unreachable while
`load_template` raises on a missing template. The requirements digest covers
`Requirement.source`, a job locator, so re-extracting byte-identical text under a new job
id moves the digest — a real observation, recorded below as a hand-off to `P16-G` rather
than changed here, because what the digest should cover is `P16-G`'s question to answer
when it starts comparing it.

**What the review's own shape says.** The conformance reviewer read a tree that was still
moving under it and said so. The safety reviewer found the one thing that mattered most and
also reported two non-findings as findings. The correctness reviewer found five real test
defects that the passing suite could not. None of the three would have been worth much
without re-derivation, and the two that changed the product were both **reproduced with a
script before a line was edited**.

## Deviations from the brief, each with its reason

- **`test_repair.py` edited** — `0142` decision 10, above. The only halt.
- **`0142` amended** and added to `write_set` — same decision, and `staged-check` is what
  forced it to be said out loud.
- **`promote`'s signature** and **the `NOTE` comment** — decision 7 items 2 and 3.
- **The data-dir fixture** — decision 7 item 4.
- **The no-code guard, non-finite values and `response_model_exclude_unset`** — `0142`
  decision 11 and decision 8 above. A safety-critical surface, so it halted rather than
  being decided in flight, and the operator answered.
- **Five prompt corrections and five test corrections** — decision 8. The prompt now
  states the rules the checker actually enforces; before, a compliant model would have
  been refused for following it.
- **`E8`'s proof inverted.** It asserted `test_repair.py` is **not** in the staged set,
  which decision 10 makes false. It now asserts the module **is** staged and that the
  renamed census is present, and `E11` bounds its diff (22 added, 3 removed, one test
  function, no import added).
- **`E12`'s census is seventeen files, not sixteen** — `test_repair.py` joined it.
- **Four extra tests beyond the brief's enumeration**: the store round-trip pin
  (decision 3), the non-finite refusal, the un-forgeable-bundle pin, and the forged-section
  route test (decision 11 of `0142`). Everything else is the brief's own list.

Nothing else. No feature, file, endpoint, dependency or refactor the brief did not name.

## What this record hands the rows that follow, as facts

**To `P16-G`** (the run executor): `case_store.load_approved()` is its consuming read and
has no caller until it — it refuses a set that is not approved, and that refusal is what
stands between a model's reply and a controller write. `SitlCaseSet.requirements_digest`
is stored and **nothing compares it**; comparing it at run time is `P16-G`'s, and `0142`
decision 7 already says so. `check_case` refuses a null value and a variable name the
selected code does not spell, and checks **nothing** about a value's type against the
variable's declaration — the candidate row `0142` decision 7 opened stands, and is best
taken after `P16-G` shows what the engine actually refuses.

**To `P16-I`** (the page): the **ten** `ERROR_HELP` sentences are in place, the three
routes are served and behind the token, and `GET /sitl/cases` answers `404` with
`ERR_SITL_CASES_NOT_FOUND` in the ordinary opening state — which the pane must render as
"nothing drafted yet" and not as an error. Approval is a `POST` of the reviewed document
with `approval: approved`; there is **no approve route** and none is owed
(`0101` decision 3). Until the pane exists, approval is a hand `POST`.

**The suite**: **2178 passed, 0 failed** — 2092 at the base, plus 82 new tests across
the two new modules, plus 4 in the freeze. `ruff` and `mypy` both exit 0 over 191
source files.

**To `P16-L`** (the release): the census is **84**, the prompt count is **six**, the
envelope is 34 paths and 43 schemas, and `API_VERSION` is unmoved at `1.0.0`.

**To whoever writes the next brief that adds a prompt**: the prompts directory is a global
singleton censused **by filename** in `test_repair.py`, a module no prompt-adding brief
would naturally list. Re-derive, as a fact, every pin that globs `backend/prompts/` — not
merely the ones that count templates. `0142` decision 10 carries the long form.

## What this record does NOT decide

- **A file deleted or moved after ingest** is classed `unreadable` *before* the hash
  comparison and is therefore silently left out rather than refused — `0142`'s own *Not
  decided here* limitation, unchanged. Closing it needs `CodeChunks` and the context
  package, both `forbidden` here.
- **Type-checking case values against declared ST types** — the candidate row, unmoved.
- **Anything about the page.** No control, no pane, no selector; `P16-I`'s.
- **Whether the drafted cases are any good.** This block pins that a reply is *well
  formed and names only signals that were on screen*. Whether the cases test the
  requirement is what the human review step is for, and no test here claims otherwise.

## Standing obligations this record opens or leaves standing

1. **`P16-G` must compare `requirements_digest` at run time**, or say in its own record why
   not. A digest stored and never read is a claim with nothing behind it.
2. **`P16-I` owes the cases pane** and must not introduce an approve route while doing it.
3. **`code_shown` reads the rendered prompt, which untrusted content is part of.** This
   block closed it for the case drafter by reading the bundle instead; the same reading
   still backs `formalize_requirements`, whose module is `forbidden` here. Closing it at
   source is the context package's, and it needs a way for the boundary to say *this
   section was really emitted*. Whoever opens `backend/app/context/` next owes this a look.
4. **`P16-G` should decide what the requirements digest ought to cover.** It currently
   covers `Requirement.source`, a job locator, so re-extracting byte-identical requirement
   text under a new job id moves the digest — which will read as *the requirements moved*
   when only the job id did. Harmless while nothing compares it; `P16-G` is what starts.
5. **A third forbidden module needing an edit is a halt with no in-flight answer** — the
   brief's halt conditions now say so. Twice is a pattern; a third means the `forbidden`
   list is being drawn from the wrong evidence, and that is a gate's question.
