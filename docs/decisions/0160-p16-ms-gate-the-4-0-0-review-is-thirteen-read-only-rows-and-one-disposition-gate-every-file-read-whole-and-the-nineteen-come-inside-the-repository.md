# 0160 — `P16-M`'s gate: the 4.0.0 full-era review is thirteen read-only rows and one disposition gate, every in-scope file is read whole, and the nineteen come inside the repository

**Date:** 2026-09-05
**Status:** accepted
**Block:** `P16-M` (authoring session, Fable 5.1, `claude-fable-5-1` checked first; solo — the
prompt forbade helpers, so the question was prompt-settled and **this session does not
advance the put-and-declined run, which stands at 70** per `0158`'s derivation)
**Supersedes:** nothing. Re-applies `0121`'s shape to the 4.0.0 surface. `P16-M`'s board row
(`0128`, re-pointed at `0146` and `0152`) said *"the 3.0.0-era shape … run once more over the
4.0.0 surface"*; this record is what that sentence resolves to.

## What this record is

`P16-M` was one `spec:-` row whose text named a *shape*, not a plan: `0121`'s twelve lenses
and one disposition gate, run again over what Phase 15R and Phase 16 built. The operator's
order at this gate was *"complete P16-M, solo, no helpers, split into sections to keep the
context windows around 200k"*. Under `0121` decision 2 a 200k section **is** a review row —
the cap was the operator's number then and is the same number now — so the split is a set
of board rows, each with a brief, not one row executed in pieces. This record registers
the rows, the ledger, the intake, the read rule, the model, the autonomy, and the two gate
answers that conflicted with each other and had to be put again.

## Context — the surface, measured at `854667e`

The 4.0.0 era is `v3.0.0..HEAD`: **223 commits**, 131 of them after `P15R-N` closed. What it
touched, by `git diff --numstat v3.0.0..HEAD` grouped by directory:

| Surface | Measured at `854667e` |
|---|---|
| `backend/app/sitl/` (new) | 13 files, **6,688** lines — `replay.py` 1165, `run.py` 1150, `ams.py` 770, `cases.py` 725, `staging.py` 560, `deploy.py` 468, `ads_client.py` 421, `interlock.py` 379, `preflight.py` 316, `case_store.py` 272, `replay_store.py` 260, `run_store.py` 154, `__init__.py` 48 |
| `backend/app/routes/` | `sitl.py` 1437 (new); `verify.py` 1128, `generate.py` 1121, `config.py` 482, `jobs.py` 232 changed |
| app spine | `executor.py` 1031, `main.py` 385, `jobs.py` 343, `config_store.py` 239 changed |
| `backend/app/ui/` | `app.js` **8,738** (+4,389/−131), `index.html` **2,790** (+1,156/−6) |
| `backend/tools/ads_simulator/` (new) | 5 files, 1,604 lines; `measure_project.py` 759 changed |
| `backend/prompts/` | `sitl_cases.md` 168 and `telemetry_replay.md` 171 (new, the sixth and seventh agent prompts), `README.md` 20 |
| `contracts/` | `openapi.json` 2,599; 14 new and 3 changed schemas, 1,515 lines |
| Phase 15R / R1 / R2 product changes | `verification/` (smv 4151, engine 956, subset 1394, engine_binary 71, store 103), `context/` (sources 643, budget 366), `graph/` (store 1693, project_walk 528), `parsers/` (twincat_unwrap 359, serializer_twincat 427), `llm/` (provider 609, structured 484), `repair/` (coordinator 732, `__init__` 45), `requirements/` (formalize 536, `__init__` 128), `backend/eval/` (`__main__` 1434, transcript 259) |
| `backend/tests/` | **96** test modules (97 Python files with `conftest.py`), **62,527** lines; 17 new modules (17,062 lines), 30 modified (+5,000) |
| `frontend/AutomationAI.Tests/` (frozen) | 9 files, 2,092 lines, 68 `[Fact]`/`[Theory]` attributes; one file changed (`DEF-68`) |
| `docs/decisions/` | `0121`–`0159`, **39 records, 14,708 lines** |
| tooling | `scripts/close-block.ps1` 538, `.claude/skills/run-block/SKILL.md` 227, `.claude/settings.json` 67, `CLAUDE.md` 439; `.github/` unchanged |

Product code in scope read whole is about **46,300 lines**; records **14,708**; tests in scope
**44,842** of which the review reads whole only what is a block's own subject.

**The named input is larger than the row says.** The row names the nineteen confirmed
defects `P16-G`'s read-only review left (`0145` standing obligation 1, discharged 2026-09-04
by hand against `a9fccf3`: 40 candidates → 19 confirmed, 15 resolved, 3 refuted). Since then
eleven records handed this row more: `DEF-67` (`0152` decision 7), `DEF-69` (`0157` SO-1),
`DEF-64` (open, unowned on the register), `0149` SO-1 (re-examine the millisecond time model
and the sample-data egress), `0150` SO-3 (the accumulating-producer lesson for the gate
checklist) and SO-4 (the four-copy census pattern), `0151`'s two census instances, `0152`
decision 2's page-side renumbering, `0153` SO-2 (pin sweeps must search `== {` and
`re.findall`) and SO-3 (page-wide facts in panel-scoped modules), `0154` SO-1 (the frozen C#
suite has never been swept) and SO-3 (promote *forbidden beats write_set* into `CLAUDE.md`),
`0155` (a) the hand-written `innerHTML` tuple, (b) and (c), and `0155` SO-2, `0156`'s
token-versus-import evidence, and `0145` SO-2's stale prose in three SITL modules.
Decision 4 puts every one of them in one tracked file.

## Decision 1 — scope: the surfaces `v3.0.0..HEAD` touched, read as the tree stands

Same rule as `0121` decision 1. The commit range defines which **surfaces** are in scope;
each block reads those files as they stand at the block's own base commit, never
historical blobs. A file untouched since `v3.0.0` — `routes/ingest.py`, `st_parser.py`,
`apply.py`, `auth.py`, every parser stub — was read whole by Phase 15 and is **out of
scope** here; a block that needs one for context may read it and says so in Coverage.

**Excluded, carried from `0121` decision 1 unchanged:** deployment, non-local backup,
deployment documentation. `installer/`, `docs/deployment/`, `dist/` are not intake.
`P16-K` (the bench drill) is independent of this phase and neither waits for it nor is
waited on (`0158`).

## Decision 2 — thirteen read-only rows, carved by surface, each bounded at 200k

`P16-M1` through `P16-M13`, lane L4, each a board row with a brief authored at this gate,
each read-only over every product surface (its `write_set` is the ledger, forward-appends
to later `P16-M*` briefs, a new record only on a halt-grade fact, plus the standing
allowlist), each carrying **the 200k-token session cap** and, on exhausting it before its
surface, recording the remainder under Coverage — no silent truncation — as named intake
for the gate. The carve, with lines measured at `854667e`; "whole" means end to end, and
the test column names what is read whole because it is the block's own subject:

| Row | Lens | Read whole (code) | Tests whole | Approx. lines |
|---|---|---|---|---|
| `P16-M1` | the run executor and its guards — the controller-write path; **re-derives the nineteen and `DEF-67`** | `sitl/run.py` 1150, `interlock.py` 379, `preflight.py` 316, `case_store.py` 272, `run_store.py` 154, `__init__.py` 48 | `test_sitl_run.py` 1645, `test_sitl_interlock.py` 1055, `test_sitl_run_route.py` 489 | 5,508 |
| `P16-M2` | the wire — ADS client, AMS framing, `PlcType`, the simulator | `sitl/ads_client.py` 421, `ams.py` 770, `tools/ads_simulator/` 1604 | `test_sitl_ads_client.py` 1780, `test_ads_simulator.py` 1776 | 6,351 |
| `P16-M3` | deploy, staging, cases, replay, the two new prompts; **`DEF-69`, `0149` SO-1** | `sitl/deploy.py` 468, `staging.py` 560, `cases.py` 725, `replay.py` 1165, `replay_store.py` 260; `prompts/sitl_cases.md`, `telemetry_replay.md`, `README.md` | `test_sitl_deploy.py` 1698, `test_sitl_cases.py` 1109, `test_sitl_replay.py` 989 | 7,333 |
| `P16-M4` | routes — SITL, config, the jobs cancel, verify and generate as changed | `routes/sitl.py` 1437, `verify.py` 1128, `generate.py` 1121, `config.py` 482, `jobs.py` 232 | `test_sitl_route.py` 344, `test_sitl_cases_route.py` 742, `test_sitl_replay_route.py` 792, `test_jobs.py` 388, `test_executor_recovery.py` 533; `test_verify_route.py` and `test_generate_route.py` at their 4.0.0 hunks | 7,199 + hunks |
| `P16-M5` | the app spine and the contract | `executor.py` 1031, `main.py` 385, `jobs.py` 343, `config_store.py` 239; `contracts/openapi.json` 2599; the 17 touched schemas 1515 | `test_contracts.py` 381; `test_envelope_freeze.py` at its 4.0.0 hunks (+1,176) | 6,493 + hunks |
| `P16-M6` | the page, first half — `app.js` lines 1–4955 (everything before the SITL section) and `index.html` whole | `app.js` 1–4955, `index.html` 2790 | `test_ui_skeleton.py` 368; `test_ui_generate.py`, `test_ui_apply.py`, `test_ui_workspace.py` at their 4.0.0 hunks | 8,113 + hunks |
| `P16-M7` | the page, second half — the SITL panels, `app.js` lines 4956–8738 (`setSitlStatus` through `start()`) | `app.js` 4956–8738 (3,783) | `test_ui_sitl.py` 699, `test_ui_sitl_cases.py` 1004, `test_ui_sitl_deploy.py` 706, `test_ui_sitl_replay.py` 1319 | 7,511 |
| `P16-M8` | the verification stack as Phase 15R left it — smv, engine, engine_binary, store | `verification/smv.py` 4151, `engine.py` 956, `engine_binary.py` 71, `store.py` 103 | `test_smv_translation.py`, `test_engine_run.py`, `test_verification.py`, `test_verify_route.py` at their 4.0.0 hunks | 5,281 + hunks |
| `P16-M9` | the L1 lane, context and the subset — the R-rows and the 15R fixes; the serialization gate | `graph/store.py` 1693, `project_walk.py` 528, `context/sources.py` 643, `budget.py` 366, `__init__.py` 15, `parsers/twincat_unwrap.py` 359, `serializer_twincat.py` 427, `verification/subset.py` 1394 | `test_context_staleness.py` 568, `test_context_pool_batches.py` 347; `graph/test_store.py`, the two parser tests, `test_walk_degradation.py`, the three context route/budget tests, `test_verifiable_subset.py` at hunks | 6,340 + hunks |
| `P16-M10` | LLM transport, repair, requirements, the eval harness and tools as changed | `llm/provider.py` 609, `structured.py` 484, `repair/coordinator.py` 732, `__init__.py` 45, `requirements/formalize.py` 536, `__init__.py` 128, `backend/eval/__main__.py` 1434, `transcript.py` 259, `tools/measure_project.py` 759, `eval/README.md` 231, `testdata/scope/*.csv` 32 | `test_llm_provider.py`, `test_repair.py`, `test_formalize.py`, `test_eval_replay.py`, `test_eval_defects.py`, `test_eval_task.py`, `test_requirements.py`, `test_repair_trace_route.py`, `test_apply_route.py`, `test_findings_route.py` at hunks | 5,249 + hunks |
| `P16-M11` | tests quality (census-driven over all 96 test modules), **the frozen C# suite swept** (`0154` SO-1), the tooling, the board's obligations and candidates, the top-level docs | `frontend/AutomationAI.Tests/*.cs` 2092, `scripts/close-block.ps1` 538, `run-block/SKILL.md` 227, `.claude/settings.json` 67, `CLAUDE.md` 439, `README.md` 198, `ROADMAP.md` 122, `docs/getting-started.md` 188, `PROGRESS.md` obligations (348 lines) and candidates (1,139), the register §1.3 | censuses over 96 modules by command; 8–10 files sampled | 5,358 + censuses |
| `P16-M12` | records versus reality, `0121`–`0139` | 19 records, 6,970 lines, each whole and re-derived | — | 6,970 |
| `P16-M13` | records versus reality, `0140`–`0159`, plus `CHANGELOG.md`'s head and `PENDING_CI_RECORDS.md` structurally | 20 records, 7,738 lines, each whole and re-derived | — | 7,738 |

`P15-K` read 27 records and 8,057 lines whole in one block and closed DONE; `P15-C` read
8,197 lines of code and tests whole; those are the densities the carve is held under. The
thirteen carry no cross-dependencies except that all precede `P16-M`; they run strictly
serially in any order, one block per context (`0085` decision 2), and every brief exists on
disk at this record's commit, so the reset precondition holds phase-wide.

Their `dep:` is `P16-J,P16-R2` — the last executed rows before the review, both `done`,
which covers `P16-H` and `P16-I4` transitively and names the tree the review reads.

## Decision 3 — Fable 5.1 only, and no helpers of any kind

`0134` decision 5 point 3, the operator's own line: *"Review once 4.0.0 is completed will
be done with Fable as well."* Every `P16-M*` brief reads `model: fable-5`. No subagent, no
workflow fan-out, no delegated read — `0121` decision 3's rule, which is narrower than
`CLAUDE.md`'s lane rule and is the operator's standing order for a review phase. The
authoring session's prompt read *"Solo no helpers"*, the prompt-forbids form that settles
the question without putting it; the run of put-and-declined answers therefore **stays at
70** (`0158`), and an executing `P16-M*` session whose prompt does not forbid helpers puts
the question at its own gate as every session does.

## Decision 4 — the ledger and the intake are two tracked files

- **`docs/verification/review-p16/FINDINGS.md`** — the ledger, created at this gate. Same
  entry format, severities and dedupe key as `review-p15/FINDINGS.md`; ids are
  `P16Mn-nn` (`P16M1-01`, `P16M11-03`), numbering restarts per block; cites are
  `file:line@854667e` or a later named commit. Each block appends its own section and
  flips its own status row; no block edits another's. A working document, not evidence.
- **`docs/verification/review-p16/INTAKE.md`** — the nineteen confirmed defects **verbatim**
  from `p16g-review-dispositions.md` (SHA-256
  `e9fe70780178bf52fb3309c04f6935bb02b31091ab5afe6d5f658ace99ae8a34`, 377 lines, beside
  `p16g-review-findings.md` `be733e71…480e64`, both at the path `0145` decision 8 names),
  followed by the hand-off register: every item the Context section lists, each with the
  block that owns it. The operator chose this over citing the scratchpad file by path
  because a brief fact over an untracked file reports DRIFT under `precheck.py` and a new
  machine could not run the review. **INTAKE is input, not findings**: a block re-derives
  its intake against the tree and writes the result into the ledger with a fresh cite
  (decision 6); nothing in INTAKE is dispositioned by being listed there.

## Decision 5 — `P16-M` is the disposition gate; a fix wave is its own rows

`P16-M` keeps its id and becomes what `P15-M` was (`0121` decision 5): lane `PLAN`,
`attended`, `dep:` the thirteen. It dedupes the ledger, re-reads enough to verify every
finding it presents, folds in the intake, puts **one** plain-language disposition gate to
the operator — fix now, `DEF-nn`, candidate, record-only — and, **only if the gate finds a
fix wave is owed**, authors it as separate rows (Phase 16R, by the `P15R-*` precedent, each
bounded at 200k, L1 fixes strictly serial, safety-critical fixes each taking a decision
record per `0020` decision 6) and re-points `P16-L`'s `dep:` at the wave's terminal row.
That separation is the row's own sentence — *"what keeps the version cut from being
committed in advance to a review's outcome"* — and is unchanged. `P16-L`'s `dep:` on
`P16-M` is untouched by this record.

## Decision 6 — what a review row does when it finds something

`0121` decision 6, re-expressed for this phase and binding:

- A finding is **written, never fixed** — not a one-character typo, not a docstring the
  block has just proved false. Review rows cannot reach the gates, so the never-weaken rule
  needs no exception.
- A finding on a **safety-critical surface** (`run-block` §5: interlock, auth/token, Job
  Object, path guards, the apply/serialization gate, MCP exposure, the untrusted-content
  declaration) is flagged `safety-critical: yes` so the gate routes its fix through a
  record. `P16-M1`, `P16-M2`, `P16-M3` and `P16-M9` read such surfaces end to end.
- **An intake item is re-derived, not transcribed.** The nineteen were confirmed against
  `a9fccf3`; four rows have landed since. A block that owns one reproduces it against its
  own base commit and writes it into the ledger as a `P16Mn-nn` entry with a fresh cite —
  or writes that it no longer reproduces, with the command that shows it. Copying the
  scratchpad text into the ledger is not a finding.
- A record claim the machine contradicts cites both the record line and the machine
  state, with the rederive inline. A halt-grade contradiction halts per `run-block` §7.

## Decision 7 — autonomy

`P16-M1`–`P16-M13` carry `autonomy: ping`, as Phase 15's twelve did (`0121` decision 7):
the operator's gate for the phase was this record's gate, the rows are read-only over the
product, and each pushes a `PushNotification` at close and at halt (`0085` decision 6).
`P16-M` is `attended`. `0128` decision 4's *no Phase 16 row is `auto`* holds — `ping` is
not `auto`. The operator chose `ping` at this gate with the alternative (attended, ten more
gates to sit) on the table.

## Decision 8 — the read rule: whole files

The operator chose this **over the recommendation** (the 4.0.0 hunk regions at HEAD) and
the record says so. Every in-scope product file is read end to end, as Phase 15 read
them; a pre-existing bug beside a 4.0.0 edit is hunted, not assumed reviewed. Two
consequences the carve absorbs:

1. **`app.js` is split at a function boundary across two rows.** Lines 1–4955 end with
   `saveVerificationSettings()`; line 4956 opens `setSitlStatus()`, the first of 121
   SITL-named functions, and nothing after it belongs to an earlier phase except
   `start()` at 8269, which `P16-M7` reads because it wires the panels. Both halves are
   whole in aggregate; a finding cites the line, so the split costs nothing.
2. **Tests are read whole only where they are the block's own subject** — the eleven new
   SITL test modules and the two new context modules — and otherwise at their 4.0.0
   hunks. This is Phase 15's own rule (*"tests after code, targeted"*), stated here so it
   is not mistaken for a narrowing. `P16-M11`'s censuses cover every test file by
   command.

## Decision 9 — two answers conflicted, and the count was put again

The gate's first round returned *"10 review rows"* and *"whole files again"* in the same
answer, after the whole-file option's own text had said it needed about fourteen rows.
Numbers in a gate option are binding, so the session did not pick: it measured every
in-scope file whole (Context), found that ten rows and whole files cannot both hold
(the page alone is 8,738 lines), and put one question with three costed options —
thirteen rows whole, ten rows with the hunk rule, ten rows with PARTIAL closes allowed.
The operator chose **thirteen rows, whole files**. That is the carve in decision 2, and the
option's own numbers (no block above 8,200 lines whole; fourteen sessions with the gate)
are what the briefs are held to.

## What this record does NOT decide

- **Any disposition.** Nothing in INTAKE, nothing a row finds, is fixed, registered or
  cut until `P16-M`'s gate answers it.
- **Whether a fix wave exists.** Decision 5 makes it conditional on the gate.
- **`P16-K`'s shape or timing.** Independent (`0158`).
- **Anything about `P16-L`** beyond leaving its `dep:` as it is.
- **The seventh prompt's declaration re-read as a set** — `0149` SO-2 stays `P16-L`'s;
  `P16-M3` reads the two new prompts as code and flags, it does not discharge SO-2.

## Standing obligations this record opens or leaves standing

1. **Every hand-off in Context is owned by a row named in INTAKE.** A later record that
   hands `P16-M` something new appends it to INTAKE's register with an owner, or to the
   gate's own brief, rather than to a record alone.
2. **`0154` SO-3 is discharged at the gate, not by a review row.** Promoting *forbidden
   beats write_set* into `CLAUDE.md` is an edit; `P16-M11` writes the finding, `P16-M`
   executes it if the operator approves.
3. **The 200k cap is a coverage rule, not a speed rule.** A block that closes PARTIAL has
   done its job if the remainder is named; the gate decides whether the remainder earns a
   row. What it may not do is close DONE with unread surface.
4. **Left standing, untouched:** every obligation `0145`–`0159` left open, including
   `0149` SO-2 (`P16-L`), `0157` SO-3 (`P16-K`), and `0158`'s.

## Consequences

- Thirteen rows and one re-pointed row on the board, fourteen briefs on disk, two new
  tracked files under `docs/verification/review-p16/`, all in this record's commit or the
  commits immediately after it and pushed together with the held `P16-R2` verdict
  (`854667e`) riding out per RC-4.
- The next session opens `P16-M1` with a fresh context and its brief as the only input.
