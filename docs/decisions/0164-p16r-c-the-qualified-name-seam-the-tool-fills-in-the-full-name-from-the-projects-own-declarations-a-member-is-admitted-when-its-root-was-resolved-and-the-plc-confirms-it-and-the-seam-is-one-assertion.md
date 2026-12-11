# 0164 — `P16R-C`, the qualified-name seam: the tool fills in the full name from the project's own declarations, a member is admitted only when its root was resolved and the PLC confirms it, and the seam is one assertion

- **Status:** accepted
- **Date:** 2026-09-09
- **Block:** `P16R-C`, lane `L4` — **execution**, the third row of the 4.0.0 fix wave
  (`0161` decision 1). Safety-critical: the row widens what a run may write (a member
  such as `MAIN.fbPump.Q` becomes admissible under decision 5 below) and rewrites the
  names a person approves, so it takes its own record at execution (`0020` decision 6),
  on `0162`'s and `0163`'s shape. Four review entries: `P16M3-01`, `P16M3-02`, `P16M3-03`,
  `P16M3-16`; register entry `DEF-69`.
- **Model:** Fable 5.1 (`claude-fable-5-1`), checked **first** on entry. The brief's
  `model: fable-5` and `0161` decision 22 route this row to Fable 5; a point release is
  the tier (`0131`'s reading), so the routing is honoured and nothing is owed. The
  session before this one (2026-09-09, Opus 5) read the same row, found the routing did
  not match, and halted with the tree clean rather than decide a safety-critical design
  question below routing — the precedent `0161`'s header set, applied in the direction
  it was written for.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening
  line read, verbatim, *"Complete all tasks for P16R-C"*, followed one message later by
  *"solo no helpers"* — the prompt-FORBIDS form (`0132`'s ruling, `0160`'s header), so
  the question is settled before it is asked and is **not** a decline. **The
  put-and-declined run stays at 71** (`0162`'s header, derived there); the 72nd is
  unearned and must be DERIVED before it is written. No Agent, Workflow or subagent call
  was made at any point.
- **Operator:** present. The brief's `autonomy: ping` tier (`0085` decision 6) applies:
  a `PushNotification` at close. **One gate question was put and answered**, the one the
  brief's first halt condition names; decision 1 carries it verbatim.
- **Supersedes / amends:** nothing frozen. **Executes `0161` decision 6** (the operator's
  answer 5) **and `0161` decision 7** (answer 6), and `0161` decision 1's carve for this
  row. **Discharges `0161` decision 20's `DEF-69` line** (the entry closes here). **Trues
  the `test_sitl_cases.py:894` docstring** `0162` decision 8 named and this brief carried
  in. Moves no error-code census: no new `ERR_` literal is minted (decision 3).
- **Related:** `0161` D1/D6/D7/D18/D20/D22, `0162` D8, `0157` D2 (the register entry),
  `0149` D2 (the candidate list and the identifier check), `0144` D6 (every check before
  the first write) and D8 row 4 (the run's order), `0138` D5 (the inventory is scanned
  from declarations), `0113` D5 (the segment rule), `0142` D4/D5, `0085` D6, `0080`
  D2/D3/D5, `0020` D6.

---

## Context — measured this session at the block base `da3ce3a`, not carried from the brief

The brief pins its four facts at `64e5148`; `precheck.py` at session open, before any
edit, reported **F1 OK, F2 DRIFT, F3 OK, F4 DRIFT**, both drifts a line number and
neither a claim: `staging.py`'s `name=f"{prefix}.{name}"` had moved from `:399` to
`:405` and `test_deterministic_mapping_binds_columns_that_are_symbol_paths` from `:415`
to `:416`, each with its text unchanged, and F4's load-bearing half — the count of test
files holding both `check_names` and `inventory_from_staged` — still printed `0` on both
columns. Treated as a reasoned exception under `precheck`'s own wording, recorded here
and in the evidence rather than halted on: the brief's claims held, only two pointers
had moved.

`probe_pipeline.py` — the `P16-M3` review's scratch script, still on disk at its recorded
digest `d87f88cf…7eecf7` — re-run against the base tree before any edit prints the same
section A the review pasted: `code_identifiers(PROGRAM MAIN …)` still holds `BOOL`,
`END_IF`, `END_VAR`, `IF`, `INT`, `PROGRAM`, `THEN`, `TRUE`, `VAR` beside `nCount`,
`bRunning`, `fbPump` and `Q` (A1, A5); `_unseen_segments` accepts `nCount`, `MAIN.nCount`,
`MAIN.fbPump.Q`, `fbPump.Q` and `BOOL` alike (A3); `check_names` accepts `MAIN.nCount`
and refuses `nCount`, `MAIN.fbPump.Q` and `fbPump.Q` as *"declares no such variable"*
(A6); the replay case built from a two-column log carries setup `[('nCount', 1),
('MAIN.bRunning', False)]` and is refused at `nCount` (A7, A8); and `check_case` passes a
drafted case naming `nCount` bare and `fbPump.Q` nested with `[]` problems (A9). All four
entries reproduce at this base.

**The inventory-source gap is real, and it is the question decision 1 answers.**
`SitlReplayRequest` (`routes/sitl.py:1177-1223`) carries `log_path, project, node_ids,
strategy, budget, time_unit, window_start_ms, window_end_ms, deadband, mapping`;
`SitlCasesGenerateRequest` (`:447-474`) carries `project, node_ids, strategy, budget,
replace`. Neither names a target or a deploy, and both are in the frozen generated-pair
tuple (`test_envelope_freeze.py:761`, `:764`), so a new field would open `contracts/`,
which is `forbidden` to this row. `deploy_for` (`run.py:519`) needs a target;
`inventory_from_staged` (`staging.py:411`) reads `containers_dir(job_id)`, so it is a
deploy-scoped scan. `project` may be omitted on both requests ("ignored when `node_ids`
is given"), but the served page sends it on both (`app.js:3210`, `:7747`), so the
no-project case is reachable from the API alone.

**The PLC confirmation `0161` decision 7 asks for already exists.** `resolve_types`
(`run.py:745-775`) calls `connection.symbol_info(name)` for every variable the batch
names and raises `ERR_SITL_RUN_FAILED` for one it cannot look up; the task calls it at
`:1190`, before `check_batch` at `:1191` and before the first write, under `0144`
decision 6. **The order forbids putting that half inside `check_names`**: `check_names`
runs at `:1178` and the connection is opened at `:1186-1188`, eight lines later.

## Decision 1 — the inventory a bare name is qualified against is the project's own declarations, read by the deploy's own scanner

**The question, as put** (one `AskUserQuestion`, four options, plain language, the
recommendation first): *"When the tool fills in a variable's full program name during a
recording import or a test-case draft, where should it look the program names up?"*
The prose before it said what does **not** depend on the answer: the run's own check
against the deployed PLC stays exactly as it is, an ambiguous short name is refused with
every spelling shown and never guessed, a name the tool cannot find at all is left as
typed with a warning, and the member rule is decision 5's and was already made.

1. *Read the project's own code (Recommended)* — the tool scans the project's program
   and global-list declarations itself, with the deploy step's own scanner, so it works
   whether or not a deploy exists yet (drafting normally precedes deploying). Cost: a
   project changed after deploying may yield a filled-in name the PLC never received;
   the run still refuses it, so nothing unsafe runs, but the engineer learns it at run
   time rather than at import.
2. *Read the latest verified deploy of that project* — the variable list the PLC
   confirmed during the most recent verified deploy. Cost: deploy before draft or
   import, or names stay as typed with a warning; two PLCs deployed from one project
   take whichever was verified most recently, and the run may bind the other.
3. *Ask which deploy on each request* — a new field on two frozen request shapes, so
   the row waits on the row that next opens them (`P16R-E`) and the wave is
   re-ordered; the field would still be optional, so option 2's no-deploy behaviour is
   needed anyway.
4. *Fill in the names at run time instead* — moves `0161` decision 6's *"at import and
   at draft time … shown in the review table"*; the person would approve `nCount` and
   the tool would write `MAIN.nCount`. Not recommended.

**Operator's answer, verbatim: *"Read the project's own code (Recommended)"*.**

**What that decides.** A bare name is qualified against **the declarations of the
project whose code was shown**, scanned by the SAME grammar the deploy uses:
`staging.inventory_from_project(store, project, projects_root)` is a new public function
that resolves every container `staged_containers` lists through
`resolve_readable_source` and runs `_declaration_text`, `_sections` and `_entries` over
the originals — the three functions `inventory_from_staged` runs over the staged copies,
factored into one shared scan so the two cannot drift. Because a staged copy is the
original byte for byte (`test_staging_copies_every_container_byte_for_byte`), for the
project state that was deployed the two scans are the deploy inventory and the same
inventory; what differs is only the moment of the read. **That equality is pinned**, not
asserted in prose: the seam test (decision 7) scans the same small project both ways and
compares the name sets.

**Scope, following `select_pool`'s own precedence** (`sources.py:350-364`): with
`node_ids`, the projects of every node the same seeded traversal returns; else the named
`project`; else every ingested project. Two projects' entries merge by name — an entry
carries no project — so a name declared in both at the same path is one spelling and a
name declared at two paths is an ambiguity the person settles. A store that caps the
container list raises `StagingFailure` exactly as staging does, because a partial
inventory could manufacture a false unique match; the job fails with
`ERR_SITL_STAGING_FAILED` and staging's own sentence, and the cap is `MAX_QUERY_LIMIT`
(5000 files per project), which no corpus in this repository approaches.

**Why the recommendation and not option 2.** Drafting is text work over the graph
store that an engineer does before there is anything to deploy; under option 2 every
draft made in that order would carry bare names and be refused at run — `DEF-69`'s exact
symptom, preserved for the ordinary workflow. Under option 1 the names are right whenever
the project on disk is the project that was deployed, and when it is not, `check_names`
refuses as it does today, which is the safe direction. Neither option moves what a run
may write: that is decision 5's and `resolve_types`'.

## Decision 2 — the qualification rule: one root, three outcomes, applied to the tool's, the model's and the engineer's names alike

**Operator's answer (5), `0161` decision 6: *"The tool fills in the full name
(Recommended)"*** — *qualified against the deploy inventory at import and at draft time,
and the rewritten name is shown in the review table so a person sees what the tool did; an
ambiguous short name is refused with both spellings shown, and never guessed.* This
decision is how that answer is executed; decision 1 is where the inventory comes from.

One function, `cases.qualify_name(name, inventory)`, shared by both paths:

- **Already qualified — unchanged, silently.** A name whose first two segments spell an
  inventory entry is carried as written: `MAIN.nCount` (the entry itself) and
  `MAIN.fbPump.Q` (a member of the entry `MAIN.fbPump`, decision 5's form).
- **Exactly one entry ends in the root — rewritten.** The root is the first segment;
  `nCount` becomes `MAIN.nCount`, and a member spelled from its instance, `fbPump.Q`,
  becomes `MAIN.fbPump.Q` with its tail untouched. The rewrite is **shown**: the import's
  mapping carries the full spelling in `var`, which is what the review table renders, and
  a drafted case's `var` carries it; a warning names each rewrite (*"`nCount` was
  written as `MAIN.nCount`, the name project `SmallPLC` declares"*), on `0161` decision
  6's *"so a person sees what the tool did"*.
- **Two or more entries end in the root — refused, every spelling shown, never guessed.**
  The message lists them sorted (*"`nCount` is declared in more than one place:
  `MAIN.nCount`, `PRG_Other.nCount`"*) and says what to type.
- **No entry ends in the root — left as typed, and said so.** One warning per import or
  draft lists every such name and the reason: the project declares no program-scope or
  global variable of that name, so the run will refuse it until it is named through the
  program or instance that holds it. Nothing is written by an import or a draft, and the
  run's guard is unchanged, so this is not a widening; it is the existing behaviour with
  the reason attached at the moment the engineer can act on it. Refusing here instead was
  considered and not taken: a selection made of function blocks alone declares nothing
  addressable, and refusing every such import would refuse the corpora the suite is
  built on for a defect the run already reports.

**Where it runs.** At import, over the FINAL mapping — the deterministic arms, the
model's proposals and the engineer's confirmations together — after `check_mappings` has
vouched every name against the code that was sent and before `build_case`, so what
vouches for a name is still exactly what was sent (`0149` decision 2) and the case is
built from full spellings. At draft, over every `var` of every case in the reply, after
`_check_reply` and before `promote`, so the ids the tool assigns land on qualified cases.
ST reserved words are removed from both identifier sets first (decision 4), so a keyword
never reaches the qualifier.

## Decision 3 — the refusal answers with codes that exist; no code is minted

`0161` decision 6 says *"the refusal names an error code"*. **At import** the ambiguity
refusal is `ERR_REPLAY_UNKNOWN_VARIABLE` (`replay.py:199`), the code `check_mappings`
already raises for a name the code did not show (`:826`) — the same family of answer,
*this binding cannot be carried as spelled*, with a message that says which spellings
would be. **At draft** it is a `CaseShapeError`, a `ValueError`, so it feeds the bounded
retry through `format_validation_error` and `build_retry_prompt` exactly as an unseen
signal does (`cases.py:705-712`): the model is told every spelling and may answer with
the one the code it was shown declares, which is the model **reading**, not the tool
guessing, and the person reviews the full spelling in the table. A budget spent without
a usable reply is the existing `ERR_SITL_CASES_INVALID_DRAFT`.

**Why no new code.** A new `ERR_` literal moves two exact censuses —
`test_ui_generate.py` and `test_ui_sitl_replay.py` — and wants a sentence in `app.js`,
none of which this row's `write_set` holds, and `contracts/` is `forbidden` here; the
brief's X1 makes minting one a halt, and nothing here needed it.

## Decision 4 — ST reserved words leave both identifier sets

`cases.ST_RESERVED_WORDS` names the IEC 61131-3 keywords — the statement, section, unit,
access and operator words and the elementary type names — and
`cases.drop_reserved_words` removes them from an identifier set case-insensitively, as
Structured Text reads them. `identifiers_for` (`replay.py:1093`) applies it, so `BOOL`,
`TRUE`, `IF` and `VAR` leave the candidate list the model is shown (`P16M3-01`) and can
no longer be vouched for by `check_mappings`; `generate_cases` (`cases.py:696`) applies it
to the set `check_case` vouches against, so a drafted `var` spelled as a keyword is
refused as *not in the code* and retried. A keyword cannot name a variable in Structured
Text, so nothing legitimate is lost; `Q` is not a keyword and stays, because `tonDebounce.Q`
is a member a case may name. The list is this row's own rather than an import of
`verification/subset.py`'s private `_RESERVED`: a safety module reaching for another
package's private name is the shape `0132` refused, and the two lists serve different
grammars.

## Decision 5 — a member is admitted when its root was resolved, and the PLC confirms the member at run start; no new PLC read

**Operator's answer (6), `0161` decision 7: *"Only members a person approved, confirmed
on the PLC (Recommended)"*.** `check_names` (`run.py:573`) gains one arm, **behind** the
existing one: a name in `resolved` passes as it always has, whatever its depth — the
fixture that resolves the runtime's own three-segment
`TwinCAT_SystemInfoVarList._TaskInfo[1].CycleCount` as itself is the case that made this
ordering explicit, because a first draft tested the root first and refused it. Only a name
the record does not hold is then tested by its **root** — the first two segments, the shape
every scanned entry has — and is accepted when that root is in the record's `resolved` set.
`resolved`, not merely `inventory`: `resolved` is the subset the runtime answered for at
the deploy, and it implies declared; a root in `missing` is an instance the PLC did not
know, and it cannot know the instance's members either. A name whose root is not resolved
is refused with the existing `ERR_SITL_RUN_VAR_NOT_DEPLOYED`, the message naming the member,
its root and which of the three existing whys applies, and saying that the member itself
is confirmed by the target at run start.

**The PLC half is the existing lookup and adds nothing.** `resolve_types` already asks
`connection.symbol_info` for every variable the batch names (`run.py:758-760`) and
refuses `ERR_SITL_RUN_FAILED` for one the target cannot look up (`:761-766`), before
`check_batch` and before the first write (`0144` decision 6). A member whose root passed
`check_names` and whose exact path the PLC does not hold is therefore refused there, by
the code that exists, with the message that exists. **It cannot live inside `check_names`**:
the connection is opened eight lines after `check_names` returns (`:1178` against
`:1186-1188`), and the run's order is the safety argument (`0144` decision 8 row 4). So
the writable set grows by exactly the approved names whose root a person's deploy
resolved and whose path the PLC confirmed — both, not either — and by nothing the
inventory implies.

## Decision 6 — the prompts teach qualified names

`sitl_cases.md`'s rule stops teaching *"exactly as the code spells it"* as the whole
story and teaches the addressable form: `<PROGRAM>.<var>` for a program's variable,
`<GVL>.<var>` for a global, `<PROGRAM>.<instance>.<member>` for a member; it says the
tool fills in the program name when a bare name is declared in exactly one place and
refuses it when it is not; its examples name `MAIN.fbVfd.bEnable` beside
`GVL_Plant.bEStopActive`. `telemetry_replay.md`'s candidate example and field rule say
the same for the mapping. `P16M3-02` and `P16M3-03`'s prompt halves close here.

## Decision 7 — the seam is one assertion

One test stages the two-container small project the deploy tests already use, builds
its inventory with `inventory_from_staged`, a verified record whose `resolved` set is
that inventory, and then drives **both** paths through the product's own functions — a
log with bare columns through `match_columns`, `check_mappings`, `qualify_mappings` and
`build_case`; a drafted reply with bare names through `_check_reply`, `qualify_reply` and
`promote` — and asserts that `check_names` accepts both cases against that record. It
would have failed at `0157`. It also asserts `inventory_from_project` over the same
project names exactly the set `inventory_from_staged` names (decision 1's pin). F4's
load-bearing count moves from `0` to `1`: that is the fix, and the evidence says so.

## Decision 8 — what closes and what is trued

- **`DEF-69` closes at this row**, its register line naming this record and the fix
  commit. `P16M3-01`, `-02`, `-03` and `-16` are executed as `0161` dispositioned them.
- **`test_sitl_cases.py:894`'s docstring is trued** (`0162` decision 8): since `P16R-A`
  the executor reads `case_store.load_approved_document()`; `load_approved()` is that
  read narrowed to the cases and has no product caller; both share
  `load_approved_document_at`'s refusal. A sibling pin over `load_approved_document`
  refusing an unapproved set is added beside it, so the consuming read's own name is in
  the module that guards it. The package docstring at `backend/app/sitl/__init__.py:46`
  says the same stale thing and is **not** in this row's `write_set`; it stays a
  candidate (`PROGRESS.md`, group `bullet-load-approved-prose`).
- **Not done here, by scope**: `_unseen_segments` stays private and `stale_notes_from`
  stays a copy (`P16M3-19`, a candidate); the replay module's comment that `cases.py` is
  `forbidden` describes the block that wrote it and is left as history.

## Consequences

- An engineer who accepts the model's proposal for a Scope column named `nCount` gets a
  case naming `MAIN.nCount`, sees that spelling in the review table, and the run accepts
  it — the happy path `0157` measured broken.
- A member such as `MAIN.fbPump.Q` runs when a person approved it, the deploy resolved
  `MAIN.fbPump`, and the PLC answered for the exact path at run start.
- Nothing about an import or a draft reaches a target; the inventory read is file work
  over the project the selection already opened.

## Standing obligations this record opens or leaves standing

- **SO-1.** `backend/app/sitl/__init__.py:46` still names `load_approved` as the run's
  consuming read (candidate `bullet-load-approved-prose`); the module is outside this
  row's `write_set`.
- **SO-2.** The qualification scope for a request that names neither `project` nor
  `node_ids` is every ingested project (decision 1). The served page always sends
  `project`; if a later page or client stops doing so, a bare name declared identically
  in two projects qualifies to one spelling that is right for one of them, and only the
  run's `check_names` tells them apart. Named so a later row does not rediscover it.
- **SO-3, handed to `P16R-H`.** That row owns `P16M3-09`, the refusal of two columns bound
  to one variable in `check_mappings`. This row's rewrite can CREATE that collision from
  two distinct spellings: a log with a column `nCount` and a column `MAIN.nCount` binds
  both, and after `qualify_mappings` both name `MAIN.nCount`, so a uniqueness check made
  where `check_mappings` runs today — before the rewrite — cannot see it. **`P16R-H`'s
  refusal must run over the QUALIFIED mapping** (after `qualify_mappings` in the import
  task, or inside it), or the defect it closes stays open for exactly this pair.
  `docs/plans/v2/P16R-H.md` is outside this row's `write_set`, so the forward-append
  `0080` decision 1 asks for is written here and as a sentence on the `P16R-H` row of the
  board, which the staged-check's standing allowlist admits (`0085` decision 3's shape:
  the fact goes where this row may write, and the evidence says so).
