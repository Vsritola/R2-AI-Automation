# 0121 — the full-era review: twelve read-only blocks, one disposition gate, Fable only, no helpers

Date: 2026-08-28. Session: the P15 gate session, immediately after `P14-K`'s close
(HEAD `56147ff` at authoring time). Operator present and answering.

## What this record is

The operator ordered a full review of completed work on 2026-08-27 and re-issued the
order on 2026-08-28 with new constraints. The 2026-08-27 attempt never produced a
single reviewed dimension: three parallel 12-agent waves died on usage limits with
roughly 5.5M tokens spent and zero findings banked (dead workflow run
`wf_ea7f74e0-eb4`), and the serial fallback plan was written into session memory but
never executed — its findings ledger, in a session-scoped scratchpad, still reads
PENDING on all twelve dimensions. Nothing from that attempt is in this repository;
this record is the first durable registration of the review. The scratchpad ledger is
superseded by the tracked one this record creates and is not carried forward.

## Decision 1 — the phase exists, and its scope is the whole era

Phase 15 is added to `PROGRESS.md`: a review of everything between `v1.0.0` and the
tree as it stands after `P14-K` — 173 commits, 591 files changed, roughly 151k
inserted lines, spanning Phase 12, Phase 13 (the 2.0.0 cut) and Phase 14 (the 3.0.0
cut). The operator chose this over the 2026-08-27 order's literal scope
(`v1.0.0..v2.0.0`) at the 2026-08-28 gate, because 3.0.0 has since been built and
cut: reviewing the v2.0.0 slice alone would audit code Phase 14 has already changed
and would leave the newest, least-reviewed code — the 7,284-line formal-verification
stack — uncovered. The review reads the tree as it stands, not historical diffs; the
commit range defines which *surfaces* are in scope, not which blob versions.

**Excluded, by the operator's standing exclusion (2026-08-27, re-confirmed
2026-08-28):** deployment, non-local backup, and deployment documentation. The
`dist/` staleness and the 566/96 installed-file counts stay with their standing
obligations and are NOT intake for this phase. Pushing anything to the remote remains
operator-only (`GITHUB_PAUSED.md`) and no Phase 15 block pushes.

## Decision 2 — twelve read-only review blocks, carved by subsystem, each bounded

The review runs as twelve blocks, `P15-A` through `P15-L`, each a board row with a
brief authored at this gate. Each block:

- is **read-only over every product surface** — its `write_set` is the findings
  ledger (Decision 4), forward-appends to later P15 briefs, a new decision record
  only if a halt-grade fact appears, plus the standing allowlist (board, evidence);
- carries a **hard session budget of 200k tokens** (the operator's number,
  2026-08-28) and a derived reading budget inside it;
- on exhausting its budget before exhausting its surface, records what was and was
  not covered in its ledger section — **no silent truncation** — and the remainder
  becomes named intake for `P15-M`, never a quiet omission;
- closes normally: preflight, `close-block.ps1`, its own evidence file.

The carve, with measured surfaces (lines, at `56147ff`):

| Block | Dimension | Primary read surface |
|---|---|---|
| P15-A | graph, parsers, ingest (L1 read) | `graph/` 4626, `st_parser` 986, `twincat_unwrap` 326, `degradation` 211, `base` 203, `routes/ingest.py` 127 |
| P15-B | HTTP routes, contracts, config | `routes/` 4150, `contracts/openapi.json` 1857, `config_store` 225, `errors` 157 |
| P15-C | app spine and safety surfaces | `executor` 995, `apply` 685, `jobs` 331, `main` 296, `external_assets` 249, `auth` 81, `bootstrap` 42, `diff` 146, `serializer_twincat` 424, `line_map` 276 |
| P15-D | LLM, prompts, requirements, repair loop | `llm/` 1392, `requirements/` (less `formalize`) 693, `repair/` 1440, `prompts/` 775 |
| P15-E | verifiable subset and ST-to-SMV translation | `smv.py` 3927, `subset.py` 1394, `spans.py` 293 |
| P15-F | engine, formalizer, prover-in-loop | `engine` 877, `engine_binary` 69, `models` 369, `verify` 213, `store` 91, `requirements/formalize.py` 516 |
| P15-G | UI | `app.js` 4480, `index.html` 1640, fixtures |
| P15-H | eval harness and corpus | `backend/eval/` 5761, `eval/` tree structure, `testdata/` spot checks |
| P15-I | tooling, hooks, CI | `scripts/` 1869 ps1 + `tools/` 1228 py, `close-block.tests.ps1`, `.claude/hooks/`, `.github/workflows/ci.yml` |
| P15-J | tests quality | `backend/tests/` — 79 files, census-driven, sampled |
| P15-K | records vs reality, Phase 12-13 | decisions `0080`-`0106` against the tree |
| P15-L | records vs reality, Phase 14, cuts and board | decisions `0107`-`0120`, `CHANGELOG.md`, `README`/`ROADMAP`/`getting-started`, standing obligations, candidates section |

Blocks are independent of each other and run strictly serially in any order the
sessions find convenient; the briefs carry no cross-dependencies except that all
twelve precede `P15-M`. One block, one context (`0085` decision 2) — several blocks
per session with a reset between them is fine, and every brief already exists on
disk at this gate, so the reset precondition holds for the whole phase.

## Decision 3 — Fable only, and no helpers of any kind

Both are the operator's explicit words at the 2026-08-28 gate.

- **Model:** every Phase 15 block runs on Fable 5 (`model: fable-5` in every brief).
  This is the operator's-call route of `0080` decision 5, exercised phase-wide; the
  Opus-default routing resumes after Phase 15 unless a later record says otherwise.
- **No helpers:** no subagent, no workflow fan-out, no delegated read — nothing.
  This is **narrower than `CLAUDE.md`'s lane rule**, which permits read fan-out; the
  operator forbids it for this phase after the 2026-08-27 parallel attempt lost
  ~5.5M tokens with nothing banked. The main context does its own reading, within
  its budget. A brief's reading plan is written for that.

## Decision 4 — the ledger: one tracked file, one entry format

`docs/verification/review-p15/FINDINGS.md`, created at this gate, tracked. Each
review block appends its own section and flips its own row in the status table; no
block edits another block's section. Entry format, severities and the dedupe key are
defined in the ledger's own header so the twelve blocks converge without
re-negotiating format. The ledger is a working document, not evidence: each block's
evidence file still proves what its session actually ran, and the ledger cites
finding locations as `file:line` against `56147ff` or a later named commit.

## Decision 5 — findings are dispositioned once, at P15-M, and fixes are their own wave

`P15-M` (lane PLAN, attended) runs after all twelve: it dedupes the ledger, re-reads
enough to verify every finding it will present, folds in the **known-items intake**
(next paragraph), and puts one disposition gate to the operator: for each finding —
fix now, register as `DEF-nn`, candidate row, or record-only. It then authors the fix
wave: Phase 15R rows and briefs, each fix block bounded by the same 200k budget, fixes
to lane-L1 surfaces strictly serial, safety-critical surfaces taking a decision
record per `0020` decision 6 regardless of apparent reversibility. Fix briefs cannot
be authored before findings exist; that is why this gate authors thirteen briefs and
not the fix wave's.

**Known-items intake, fixed at this gate (operator: fold them in):** `P14R-A` (the
qualified-path defect, `0119` D1 / `0120` D5), `DEF-60` (flaky engine-test
`PermissionError`, open, unowned), `0119` D3 (CLI provider discards stdout on
non-zero exit), `0116` D3/D6/D7/D8 residue, `DEF-20` (the never-formally-closed
process defect), and the `0110` corpus-sweep standing obligation. Each leaves
`P15-M` with an owner or a written disposition; none may be silently dropped.

**`P14R-A` is resequenced by this record:** its `dep:` moves from `P14-K` to
`P15-M`, and its brief is authored by `P15-M` at the disposition gate, where the
review's formalizer findings (`P15-F`) can inform it. `0120` decision 5's bound —
owned before anyone opens 4.0.0 — is unchanged and is now discharged through this
phase.

## Decision 6 — what a review block does when it finds something

- A finding is **written, not fixed**. No review block edits a product surface, a
  test, a script, a contract, or a frozen document — including for a one-character
  typo. The never-weaken-a-gate rule needs no exception here because review blocks
  cannot reach the gates at all.
- A finding on a **safety-critical surface** (interlock, auth/token, Job Object,
  path guards, apply/serialization gate, MCP exposure, prompt-injection declaration)
  is recorded in the ledger with severity and the exact line cited, and flagged
  `safety-critical: yes` so `P15-M` routes its fix through a decision record.
- A finding that a **record's claim about the machine is false** cites both the
  record line and the machine state that contradicts it, with the rederive command
  inline in the ledger entry.
- A halt-grade contradiction — plan versus reality, a frozen surface that must move
  to state the truth — halts the block per `run-block` section 7, as always.

## Decision 7 — autonomy

`P15-A`..`P15-L` carry `autonomy: ping`: the operator's gate for the whole phase was
this record's gate, the blocks are read-only over the product, and each pushes a
`PushNotification` at close and at halt per `0085` decision 6. `P15-M` is
`attended` — its entire purpose is a gate the operator answers. Lane for the twelve
is L4 (their writes are documentation); none of this touches lane L1's write
surface, and nothing in this phase relaxes the L1 single-writer rule for the fix
wave that follows.
