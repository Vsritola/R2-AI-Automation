# W5-H — PageRank scoring + incremental re-indexing (S2-10)

**Row:** `MILESTONE_2_MASTER_OUTLINE.md` §4.1, **W5-H**. **Stage: S2**
(Opus plans / **Sonnet 5 (1M)** acts / `Cline_Rules_Act_Mode_Architect.md`).
**Batch:** drafted at W5-E with W5-F/G/I (§2.3). **Depends on:** W5-E′ (decision
`0016`) and W5-F (a graph with real edges to score and a builder to feed).

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

**Durable rules this brief operates under — read them, do not restate them:**
outline §7.10 (RC-1…RC-4), §7.11, §7.2, §7.4, §2.2.

# Read this before anything else: your scope was reduced at W5-E

§4.1's W5-H row says "**Closes F-24**" and its exit artifact says "re-index
preserves scores or recomputes them, proven." **Decision `0016` Q6 disposed of
`0015-F-24` as NOT A DEFECT**, on evidence, so this block's scope is smaller than
that row implies:

- **`node_scores` is a cache of one query-seeded scoring run, not a durable
  per-node attribute.** Blueprint §6: scoring is "seeded by the user's query or
  selection." `write_scores` already replaces the whole table; the `seed` column
  exists precisely because a score belongs to a seed.
- A cascade that clears a stale cache entry on re-index is therefore **correct**,
  and the absence of a `truncated`-style signal is also correct — a cache miss is
  not an error.
- **You do not need a schema change, a staleness column, or a
  `GRAPH_SCHEMA_VERSION` bump.** `0016` Q11 makes any of those a halt.
- The exit artifact is satisfied by the **recomputes** branch, chosen deliberately.

**What was genuinely missing, and is your real deliverable:** nothing calls
`write_scores`. `0016` Q7 fixes the trigger contract — read it.

# The trigger contract (`0016` Q7), restated only as constraints

- `pagerank.compute_scores(store, seed)` scores the current graph and calls
  `write_scores(scores, seed=seed)`.
- **Ingest does not trigger scoring.** At ingest time no seed exists, and an
  unseeded run contradicts §6. Wiring a scoring call into the ingest path is a
  **halt condition** for this block.
- The consumer is `/context/preview` (W7-B) and §7's Context Budget Manager (M3).
  **W5-H delivers the mechanism and its proof, not a live consumer.** Do not invent
  one.
- Cache validity is by **seed identity**: a caller wanting scores for seed *S*
  compares the stored `seed`; if it differs, it recomputes. `top_scored_nodes` is
  frozen and takes no seed — **the caller owns the check**, not the store.

# `incremental.py`'s role — strictly separated

It answers *which files need re-parsing*: `content_hash` plus parser identity, via
the frozen `changed_files` / `FileChange` / `FileChangeReason` / `FileIndexState`
surface. It has **no** role in scoring invalidation, because Q6 established there
is nothing durable to invalidate. Its output feeds the builder's ingest set `C`
(`0016` Q4).

`changed_files` already implements decision `0015` Q13's ordering — content is
compared first, so a file whose content *and* parser identity both changed reports
`CONTENT_CHANGED`, not `PARSER_CHANGED`. Consume that; do not re-derive it.

# Cline Task Boundaries

| # | Task | Artifact | Next reads |
|---|---|---|---|
| 1 | `incremental.py` + tests | `backend/app/graph/incremental.py`, `backend/tests/graph/test_incremental.py` | Task 2 |
| 2 | `pagerank.py` + tests | `backend/app/graph/pagerank.py`, `backend/tests/graph/test_pagerank.py` | Task 3 |
| 3 | Evidence, pre-flight, push, watch, record | `docs/verification/evidence/m2-w5h-scoring.txt`, ledger, `HANDOFF_TO_PLAN.md` | Plan |

- **Context budget:** 150K. **Split point:** 120K before Task 3.
- **Push ceiling: 1**, carried by Task 3. **Terminal state `ahead 1`, clean** (RC-4).
- **≤2 files per output.**

# Target Files

| Path | State | Written by |
|---|---|---|
| `backend/app/graph/incremental.py` | 18-line docstring stub | Task 1 |
| `backend/app/graph/pagerank.py` | 15-line docstring stub | Task 2 |
| `backend/tests/graph/test_incremental.py` | To be created | Task 1 |
| `backend/tests/graph/test_pagerank.py` | To be created | Task 2 |
| `docs/verification/evidence/m2-w5h-scoring.txt` | To be created | Task 3 |
| `docs/verification/PENDING_CI_RECORDS.md` | Exists, tracked | Task 3 |
| `HANDOFF_TO_PLAN.md` | Exists, tracked | Task 3 |

**Read-permitted / write-forbidden:** `store.py`, `schema.py`, `models.py`,
`base.py`, `line_map.py`, all of `backend/app/parsers/`, W5-F's `builder.py` and
`identity.py`, W5-G's `network_exchange.py`, `contracts/**`, `ci.yml`,
`preflight.ps1`, `BLUEPRINT_V2_4.md`, existing evidence files, and all of
`docs/decisions/` except `0016` may be **read**. No history rewrite.

# Context Gathering

**CONSTRAINT:** no file over 50 lines read whole, except
`docs/decisions/0016-engine-resolution-contract.md` — **Q6 and Q7 are this block's
specification** and change its scope; read them before writing anything.

- `backend/app/graph/store.py` — `Select-String -Pattern '^    def (write_scores|top_scored_nodes|changed_files|query)|^class (FileChange|FileIndexState|FileChangeReason)'`, ±25 lines.
- `backend/app/graph/schema.py` — `Select-String -Pattern 'node_scores|idx_node_scores_score'`, ±10 lines.
- `backend/app/parsers/base.py` — `Select-String -Pattern 'def content_hash'`, ±12 lines.
- `backend/tests/graph/test_store.py` — the existing `changed_files` tests:
  `Select-String -Pattern 'changed_files'`, ±15 lines. Do not duplicate them; this
  block tests `incremental.py`'s composition, not the store's method.

# Execution Steps

## Task 1 — `incremental.py`

1.1 Compose `content_hash_file` (frozen, `parsers/base.py`) plus parser identity
into `FileIndexState` candidates, hand them to `changed_files`, and return the set
of files needing re-parse. **Do not re-implement the comparison** — the store owns
it and `0015` Q13 froze its ordering.

1.2 A parser-version bump must invalidate that parser's rows even when content is
unchanged — the stub docstring names this, and `FileChangeReason.PARSER_CHANGED`
already expresses it.

1.3 Tests: new file → `NEW`; content changed → `CONTENT_CHANGED`; parser version
bumped with identical content → `PARSER_CHANGED`; both changed → `CONTENT_CHANGED`
(the `0015` Q13 precedence); unchanged → absent from the result.

## Task 2 — `pagerank.py`

2.1 `compute_scores(store, seed)`: read the graph's edges, run the scoring pass,
call `write_scores(scores, seed=seed)`. Seeded by the query/selection per §6 —
seeding is not optional and there is no unseeded entry point.

2.2 Read the graph through the store's existing read surface. **Do not open your own
SQLite connection**: `0010` §13 and `0015` Q1 make the store the sole owner of
connections, and a second connection outside it would bypass the pragma set that
makes `foreign_keys` and `busy_timeout` correct.

2.3 Determinism: the same graph and the same seed must produce the same scores. A
scoring pass whose output depends on dict iteration order is a defect — it would
make every downstream context bundle irreproducible, and blueprint §7 requires
"deterministic, auditable context assembly."

2.4 Tests:
- A known small graph produces a known ordering (hub node outranks a leaf).
- Determinism: two runs over the same graph and seed produce identical scores.
- `write_scores` replaces rather than accumulates — score twice, assert one row per
  node and the `seed` column reflecting the latest run.
- **The Q6 branch, proven rather than assumed:** score, re-index the scored node's
  file, observe the cache entry gone, recompute, observe it restored. This is the
  §4.1 exit artifact's "recomputes them, proven" — and it is a *correctness* test of
  the cache contract, not a regression test for a defect.
- `top_scored_nodes(limit)` bounds: `0` and a negative value raise `ValueError`
  (`0015-F-04`'s fix — assert the existing behaviour holds, do not change it).

## Task 3 — Evidence, pre-flight, push, watch, record

Same structure as W5-F Task 4: nine-section evidence per
`docs/verification/EVIDENCE_TEMPLATE.md`; `scripts/preflight.ps1` **to completion**
(never killed mid-run — DEF-21); ledger entry opened **before** the push (RC-3); one
push; exactly one blocking `gh run watch --exit-status` (RC-2, continuing with
`gh run view` polling if the 30-second tool timeout truncates it, zero observation
gap); verdict in a **local-only** commit (RC-4); `HANDOFF_TO_PLAN.md`.

**In evidence, record explicitly that `0015-F-24` was closed by `0016` Q6 as not a
defect**, and that this block proved the recompute branch. A future reader of §4.1's
"Closes F-24" wording needs that pointer, or they will look for a fix that was
correctly never written.

# Model Execution & Switching Directive

**ACTION REQUIRED: set the Act model to Sonnet 5 (1M) and load
`Cline_Rules_Act_Mode_Architect.md`.** S2 row.

# Failure Protocol

- **Max retries:** 2 targeted fixes per failing gate, then hand off (§2.2 rung 2).
- **Halt conditions:**
  - Any edit to a frozen module, or to W5-F/W5-G's modules.
  - **Any schema change, staleness column, or `GRAPH_SCHEMA_VERSION` bump**
    (`0016` Q11).
  - Wiring a scoring call into the ingest path (`0016` Q7).
  - Opening a SQLite connection outside the store (2.2).
  - Any second push; weakening any gate; a determination `0016` does not make.
- **Split Protocol:** as W5-F.

# W5 Exit Criteria — this block does not close the wave

W5-J closes it. W5-H delivers S2-10 and records F-24's true disposition.
