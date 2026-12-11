# BLOCK_ROUTING — which model runs which block, and where the plan stages sit

**Derived view. Not authoritative and not a writer.** `PROGRESS.md` remains the only
place that says what is done and what is next; `scripts/close-block.ps1` remains the
only writer of a status field. This file re-presents the same rows as a table and adds
two things the board does not carry: the **model** each block runs at, and the
**plan-stage → act-stage** structure.

It is hand-derived at commit `3598483` and will drift. When a row changes on the board,
either regenerate this table or delete it — a stale routing table is worse than none.

> **The `Plan` / `Act` columns and the stage shorthand are retired — 2026-08-12,
> decision `0020`.** There is no plan-stage/act-stage structure any more: no `S1`/`S2`/`S3`,
> no Plan-model/Act-model pairing, no rules file. What survives from this file is the
> **`Type` column's distinction** (a `PLAN` row is decision work whose output is a record
> under `docs/decisions/`; an `ACT` row is a build session) and §1's model-per-job table,
> which is a copy of `V1_SLICE_MASTER_PLAN.md` §11.2 — now the **sole** model guidance in
> the repository. Read the `Plan`/`Act` cells as *"which model to run this at"*, singular,
> and ignore the pairing. The ✱-derived caveat below applies more strongly than ever.

Sources, in precedence order:

| Fact | Source |
|---|---|
| Rows, status, lane, deps, proof | `PROGRESS.md` |
| Act model per lane (the slice) | `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §11.2 |
| Block size in sessions | same file, §14 (`S` = 1 session, `M` = 2–3, `L` = 4+) |
| Stage shorthand S1/S2/S3, Plan-only rows | `MILESTONE_2_MASTER_OUTLINE.md` §2.1 |
| Who authors a brief | same file, §2.3 (*"Sonnet plans by default; Opus plans only where design concentrates"*) |

---

## 1. Model per kind of task

This is §11.2 verbatim. Read it before the block table — most of your token spend is in
rows 6 and 7, not row 1.

| Task | Model | Why |
|---|---|---|
| L1 ingest work | **Opus 5** | Frontier logic; the halt-prone lane |
| L2 UI (the HTML page) | **Sonnet 5** | Mechanical, against a frozen envelope |
| L3 LLM layer | **Sonnet 5** (Opus for budget-manager *design* only) | Greenfield but well specified by §7/§8 |
| L4 infra | **Sonnet 5** | Bounded and testable |
| Review of a finished block | **Opus 5** | Must catch what the implementer missed, and must never edit |
| Probe — "where is X / does Y exist" | **Haiku 4.5** | 3–5% the cost of a block (~3–8k tokens vs 80–200k) |
| Evidence, status, ledger | **script, no model** | Zero tokens, zero fabrication risk |

**Always probe at Haiku before a block whose brief contains an unverified assumption.**
That is the control that would have saved the W5-F session.

Stage shorthand, **retained only to decode older records** — never write it again
(decision `0020`): **S1** = Opus plan / Opus act · **S2** = Opus plan / Sonnet act ·
**S3** = Sonnet plan / Haiku act. S4 was retired at W5-E; S1–S3 are retired now.

---

## 2. Live blocks — 25 rows, 4 of them plan stages

`Type`: **PLAN** = a plan stage, produces no act session, output is a decision record
(outline §2.1). **ACT** = a build session.

`Plan` = who authors the brief. `Act` = who executes it. Cells marked ✱ are **derived**,
not stated in a source: §11.2 assigns act models by lane and says nothing about who
writes the brief, so the plan column applies §2.3's default (Opus where the block
touches a frozen contract or the L1 seam, Sonnet elsewhere). Treat a ✱ as a
recommendation, not a frozen answer.

### Phase 0 — Unblock and de-ritualize
*Exit: one block closed end to end by script on a green run; a real TwinCAT corpus in the repo; DEF-19 fixed across ≥2 consecutive green runs.*

| Block | Type | Lane | Size | Plan | Act | Deps | Status |
|---|---|---|---|---|---|---|---|
| P0-A | ACT | L4 | S | Sonnet ✱ | **Sonnet 5** | — | done |
| **P0-P** | **PLAN** | PLAN | S | **Opus 5** | *(none — plan-only)* | P0-A | done |
| P0-B | ACT | L4 | M | Sonnet ✱ | **Sonnet 5** | P0-P | done |
| P0-C | ACT | L4 | M | Sonnet ✱ | **Sonnet 5** | P0-B | **todo** |
| P0-F | ACT | L4 | S | Sonnet ✱ | **Sonnet 5** | P0-A | **todo** |
| P0-G | ACT | L4 | S | Sonnet ✱ | **Sonnet 5** | P0-B | **todo** |

Remaining: 3 blocks, ~4–5 sessions. P0-C and P0-F are both actionable now.
**P0-F is never cut** — step one of the journey has nothing to point at without it.

### Phase 1 — Ingest is real
*Exit: `POST /ingest` on the real corpus completes as a job; `/graph/query` returns store-backed nodes for a 20+ POU project.*

| Block | Type | Lane | Size | Plan | Act | Deps | Status |
|---|---|---|---|---|---|---|---|
| **P1-A** | **PLAN** | PLAN | S | **Opus 5** — amends decision `0016` | *(none — plan-only)* | P0-P | todo |
| P1-B | ACT | L1 | S | Opus ✱ | **Opus 5** | P0-P | todo |
| P1-C | ACT | L1 | M | Opus ✱ | **Opus 5** | P1-A | todo |
| P1-D | ACT | L1 | S | Opus ✱ | **Opus 5** | P1-C | todo |
| **P1-E** | **PLAN** | PLAN | M | **Opus 5** — **KEYSTONE**, envelope freeze | *(none — plan-only)* | P1-C, P1-B | todo |
| P1-F | ACT | L1 | M | Opus ✱ | **Opus 5** | P1-E | todo |
| P1-G | ACT | L2 | S | Sonnet ✱ | **Sonnet 5** | P1-E | todo |

7 blocks, ~10–13 sessions. Run a Haiku probe fan-out before P1-A — the plan says so
explicitly, and P1-A is deciding two items that `0016` left undetermined.

### Phase 2 — Context and LLM
*Exit: a scripted call produces schema-valid ST from a graph-selected context, and a one-hunk `.TcPOU` rewrap with GUIDs intact — proven by test, no UI involved.*

| Block | Type | Lane | Size | Plan | Act | Deps | Status |
|---|---|---|---|---|---|---|---|
| P2-A | ACT | L3 | M | Sonnet ✱ | **Sonnet 5** | P1-E | todo |
| P2-B | ACT | L1 | M | **Opus 5** — budget-manager design is the named Opus exception in §11.2 | **Opus 5** | P1-F | todo |
| P2-C | ACT | L3 | S | Sonnet ✱ | **Sonnet 5** | P2-A | todo |
| P2-D | ACT | L3 | M | Sonnet ✱ | **Sonnet 5** | P2-B, P2-C | todo |
| P2-E | ACT | L1 | M | Opus ✱ | **Opus 5** | P2-D | todo |
| P2-F | ACT | L1 | S | Opus ✱ | **Opus 5** | P2-E | todo |

6 blocks, ~10–14 sessions. No plan stage in this phase — everything here is built
inside the envelope P1-E froze. **P2-E is the phase gate and the most under-estimated
block in the plan**; "Apply already works from W4" is false.

### Phase 3 — The driveable surface
*Exit: a human clicks through the whole journey.*

| Block | Type | Lane | Size | Plan | Act | Deps | Status |
|---|---|---|---|---|---|---|---|
| P3-A | ACT | L2 | S | Sonnet ✱ | **Sonnet 5** | P1-G, P1-F | todo |
| P3-B | ACT | L2 | M | Sonnet ✱ | **Sonnet 5** | P3-A | todo |
| P3-C | ACT | L2 | S | Sonnet ✱ | **Sonnet 5** | P3-B, P2-F | todo |

3 blocks, ~4–5 sessions. Entirely Sonnet; no plan stage. `frontend/**` stays frozen —
this is the FastAPI-served HTML page, no bundler, no npm, every asset vendored.

### Phase 4 — Demo and record
*Exit: the journey runs twice on a clean clone; V2.5 and the decisions committed; `v1.0-slice` tagged.*

| Block | Type | Lane | Size | Plan | Act | Deps | Status |
|---|---|---|---|---|---|---|---|
| P4-A | ACT | L4 | S | Sonnet ✱ | **Sonnet 5** | P3-C | todo |
| P4-B | ACT | L4 | S | Sonnet ✱ | **Sonnet 5** | P4-A | todo |
| **P4-C** | **PLAN** | PLAN | M | **Sonnet 5** ✱ — record and transcription work, not new design | *(none — plan-only)* | P4-B | todo |

3 blocks, ~4–5 sessions. P4-C is the only plan stage that is Sonnet-plannable under
§2.3; it authors Blueprint V2.5 and tags `v1.0-slice`, but decides nothing new.

**Total remaining: 22 blocks, roughly 32–42 sessions.** §14's per-phase headline counts
("Phase 4 — 1 session" against three blocks) predate the P0-D/P0-E merge into P0-P and
do not reconcile with the size letters; the size letters are the better estimate.

---

## 3. The four plan stages and the act stages they gate

This is the answer to "where are the plan stages and how many act stages hang off
them." Downstream counts are transitive through the `dep:` graph and count **act rows
only** — the nested plan rows are listed separately.

| Plan stage | Phase | Status | What it decides | Directly unblocks | Act blocks downstream | Plan blocks downstream |
|---|---|---|---|---|---|---|
| **P0-P** | 0 | done | Decisions `0017` + `0018`, the board, `CLAUDE.md` | P0-B, P1-A, P1-B | **19 of 21** — everything except P0-A and P0-F | P1-A, P1-E, P4-C |
| **P1-A** | 1 | todo | Amends `0016` — the two items it left undetermined | P1-C | **15** — P1-C/D/F/G, all 6 of Phase 2, all 3 of Phase 3, P4-A/B | P1-E, P4-C |
| **P1-E** | 1 | todo | **KEYSTONE.** Freezes the HTTP envelopes for `/ingest`, `/graph/query`, `/graph/subgraph`, `/context/preview`, `/generate` | P1-F, P1-G, P2-A | **13** — P1-F/G, all of Phase 2, all of Phase 3, P4-A/B | P4-C |
| **P4-C** | 4 | todo | Blueprint V2.5, outline split, tag `v1.0-slice` | *(nothing — terminal)* | **0** | — |

Reading of the shape:

- **Two plan stages sit back to back in Phase 1 and gate almost the entire remaining
  build.** P1-A unblocks P1-C, which is itself an input to P1-E. So the real critical
  path is P1-A → P1-C → P1-E → *everything*. Fifteen act blocks are waiting behind one
  undetermined decision record.
- **Phases 2 and 3 contain no plan stage at all.** Nineteen consecutive act blocks run
  against contracts frozen upstream. That is the intent — lanes 2 and 3 harden against
  P1-E — and it is also why P1-E is worth spending Opus and a full 2–3 sessions on. A
  wrong envelope frozen there is discovered in Phase 3.
- **Only 2 of the 4 plan stages are still design work.** P0-P is done; P4-C is
  record-keeping. Opus planning is genuinely needed twice more in this slice.

---

## 4. Cut rows — recorded, not deleted

No model applies; these produce no session. Re-add paths are in decisions `0017` and
`0018`.

| Block | Lane | Reason cut |
|---|---|---|
| W5-G | L1 | network_exchange NetVar/ADS/EtherCAT — no v1.0 journey step needs it |
| W5-H.b | L1 | pagerank — degree ordering is enough for v1 context selection |
| W5-I | L1 | Two-project NetVar fixture, criterion 7 drill |
| W6-A | L1 | tree-sitter C++/C#/SQL — v1.0 is Structured Text only |
| W6-B.a | L4 | DEF-17b PyInstaller bundle — **deferred, not cancelled**; fires on first grammar import |
| W6-C | L1 | QuickScript chunker + InTouch CSV ingestion |
| W6-D | L1 | Malformed fixtures for the standard languages |
| W7-C | L4 | CI perf smoke gate |
| W8-A | PLAN | SkiaSharp canvas architecture — superseded by decision `0018` |
| W8-B | L2 | SkiaSharp canvas implementation — the single largest saving in the slice |
| W8-C | L2 | XAML shells — no WPF client in v1.0 |
| SWEEP-B | L2 | Generated OpenAPI C# client — nothing consumes it in v1.0 |
| M1-J | USER | Bit9 ProcMon drill — dropped with the descope; unblocks M1 acceptance |
| W9-A | PLAN | Full 8-criterion drill — replaced by the P4-A demo drill |

---

## 5. Standing obligations — not blocks, so no lane and no model

| Obligation | Owed by | Kind |
|---|---|---|
| GitHub pushes were **LOCAL-ONLY** 2026-08-12 → 2026-08-17 (decision `0019`; ended by `0050`, which deleted `GITHUB_PAUSED.md`) | — | Resumed. `close-block.ps1` closes through its full PUSH path again; RC-1…RC-4 live |
| The SessionStart hook is placed but unproven | P0-B step 1 (done) | No blocking guard until a fresh session shows a new `SMOKE-OK` line |
| Ledger corruption, ~lines 175–225 of `PENDING_CI_RECORDS.md` | P0-B (done) | Repair |
| DEF-19 open — 2 failures / 9 passes over the last 11 runs | P0-G | Closes on local proof per `0019`; ≥2 consecutive green runs is now a standing, non-blocking confirmation |
| DEF-20 clean-interval clock — one clean interval on it | ongoing | `P0-P push 1` was the first clean push |
| `CONTEXT.md` does not exist — nothing pins POU, GVL, alias, identity ladder | unscheduled | Worth one Haiku/Sonnet session if slack survives Phase 1 |
| ProcMon replacement — a pytest asserting no writes outside `AUTOMATIONAI_DATA_DIR` | before v1.0 ships | Decision `0017` |
