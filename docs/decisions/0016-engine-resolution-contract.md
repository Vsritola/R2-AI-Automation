# 0016 — Engine resolution contract (W5-E / O7)

Date: 2026-08-07 · Status: Accepted · Wave: W5-E · Model: Opus 5 (1M), S1

Governing outline: `MILESTONE_2_MASTER_OUTLINE.md` §2.3, §3.1 (O7), §4 (W5), §4.1
(W5-E row), §4.2, §5 (criteria 3, 7), §6, §7. Consumes and amends
`docs/decisions/0010-graph-and-parser-contract-freeze.md` (§13 store rules, the
graph DDL), `0012-st-core-parse-model.md` (Decision W3-D1's deferred `attrs`),
`0013-golden-fixture-path-independence.md` (the forward obligation binding on
W5's plan), and `0015-graphstore-implementation.md` (findings F-07, F-14, F-24,
routed here by name).

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

## Context

`store.py` landed at W5 (S2-7, decision 0015) and closed 19 of its 22 review
findings. Three were routed forward by name rather than guessed at, because each
needs a contract spanning `builder.py`, `incremental.py` and `pagerank.py` —
modules that are still docstring-only stubs:

- **`0015-F-07`** — re-indexing one file destroys user-maintained aliases and
  other files' inbound edges, through `DELETE FROM nodes WHERE file = ?` plus
  `ON DELETE CASCADE`.
- **`0015-F-24`** — re-indexing one file discards PageRank scores with no
  recomputation trigger and no staleness signal.
- **`0015-F-14`** (deeper half) — only `ParserResult.source_file` is checked for
  repository-relativity; `node.file` and `warning.file` are normalized but never
  refused.

This record decides those three, the two-phase edge-resolution scheme they all
depend on, the identity ladder's ambiguity rule, and one defect this session
discovered while probing them (DEF-23). It is the last contract W5-F/G/H/I sit
on; §4.2 states plainly why it comes first — "do not start the builder before
the F-07/F-24/F-14 scheme is decided, or the delete-then-cascade defect gets
written a third time."

**Every claim below about live behaviour was produced by an executed probe**, run
this session from `%TEMP%` against `.venv\Scripts\python.exe` (Python 3.11.15,
SQLite 3.50.4), outside the repository, and deleted immediately after its output
was captured — the same discipline decision 0015 Q11 used. No line number from
`0015` is cited as proof of anything; `0015`'s own line references have already
moved once. The verbatim probe output is reproduced in
`docs/verification/evidence/m2-w5e-engine-contract.txt` §3.

## Probe results — the four facts this record is built on

| Probe | Assertion | Observed |
|---|---|---|
| 1 | Re-index `plc/a.st`; does `b1 -> a1` (an edge owned by `plc/b.st`) survive? | **No.** `[('b1','a1','calls')]` → `[]`. `plc/b.st`'s own node row is untouched. |
| 2 | Re-index `plc/a.st`; does a user alias `MotorSpeed -> a1` survive? | **No.** `[('MotorSpeed','a1','user')]` → `[]`; `lookup_by_alias` then returns `None`. |
| 3 | Re-index `plc/a.st`; does `node_scores` for `a1` survive? | **No.** `[('a1',0.75,'query:pump')]` → `[]`; `top_scored_nodes(5)` goes `['a1']` → `[]`, with no signal. |
| 4 | `index_file(StructuredTextParser().parse('testdata/st/FB_Pump.TcPOU'))` | **Raises** `TypeError: Object of type Span is not JSON serializable`; 0 rows persisted (the transaction rolled back correctly). |

Probe 4 is a new defect, **DEF-23**, registered in outline §1.3 by this session.
It is not a variant of F-07/F-14/F-24 and nobody had recorded it: `0012` froze
each deferred `attrs` entry as `{"text": ..., "span": <Span>}` — an in-memory
pydantic model — while `store._execute_node_upserts` persists `attrs` with
`json.dumps`. Both records are internally consistent; the seam between them was
owned by neither. It survived W3 and W5 because `test_store.py` only ever passes
`attrs={}` and `test_st_parser.py` compares `model_dump(mode="json")`, which
converts `Span` to a dict before the comparison. W5-F is the first code that
would cross the seam, so the first symptom would otherwise have been a builder
session failing on its own fixture.

## Design docket answers

### Q1 — Pipeline shape: two phases, two different store entry points

**Decision.** Ingest is two phases over one project, and they use *different*
store methods, because they have different atomicity units:

- **Phase 1, per file.** `builder.build_file(result, project)` returns the nodes
  and the *locally derivable* edges only (what `0012` W3-D1 already emits:
  `declares`, parent→child). The caller hands that to `index_file(result,
  project)` — unchanged, one transaction per file, still the sole writer of the
  `files` row, the serialized line map and the warnings. Phase 1 also returns a
  list of **unresolved references** harvested from `attrs`.
- **Phase 2, per project, after every file in the ingest set has completed phase
  1.** `builder.resolve_references(...)` turns unresolved references into real
  `calls`/`reads`/`writes`/`tag_bind` edges and writes them with
  `upsert_edges(edges)` — which decision 0015 F-22 already made a single
  `BEGIN IMMEDIATE` batch.

**Why not fold phase 2 into `index_file`.** A cross-file edge has no owning file.
`index_file` opens with `DELETE FROM nodes WHERE file = ?` and is documented as
"replaces that file's nodes and edges" — an all-or-nothing per-file unit. An edge
from `plc/b.st` to a node in `plc/a.st` belongs to neither file's transaction: put
it in `b.st`'s and re-indexing `a.st` silently deletes it (probe 1); put it in
`a.st`'s and `a.st` cannot know `b.st` exists yet. Phase 2 is therefore its own
pass, and `upsert_edges` — which touches no `files` row and deletes nothing — is
the correct entry point for it.

**Ordering is not optional.** `edges.src`/`edges.dst` both declare `REFERENCES
nodes(id)`, and probe 5 confirmed `PRAGMA foreign_keys = 1` is live on every
connection, so writing a phase-2 edge before both endpoint nodes exist raises
`GraphIntegrityError`. Phase 2 runs strictly after phase 1 completes for the
whole ingest set.

**No new store method is added.** This is deliberate: `store.py` is frozen by
`0010` and implemented and reviewed under `0015`; the engine composes its existing
surface rather than growing it.

### Q2 — The `attrs` serialization contract (DEF-23)

**Decision. The parser side changes: every `attrs` value a parser emits must be
JSON-primitive** — `dict`, `list`, `str`, `int`, `float`, `bool`, `None`. A
deferred-reference entry becomes `{"text": str, "span": {"start_line": int,
"start_col": int, "end_line": int, "end_col": int}}`, i.e. `span.model_dump()`
rather than the `Span` instance itself. `builder.py` reads that dict shape and may
reconstruct `Span(**entry["span"])` when it needs a model.

**Why the parser and not the store.** Three options were live:

| Option | Why rejected / chosen |
|---|---|
| Store gains a pydantic-aware JSON encoder | Rejected. It makes `attrs` a channel for arbitrary pydantic models, so what round-trips through SQLite stops matching what came out — `json.dumps` would accept a `Span` and `json.loads` would return a `dict`, and `_node_from_row` would hand callers a different shape than `index_file` received. A store that silently changes a caller's data type is worse than one that refuses. |
| Builder normalizes at the seam | Rejected as *the* fix, kept as defence. It leaves `st_parser` emitting a shape that `index_file` cannot persist, so the next parser (W6-A/W6-C, three more of them) reproduces the same defect, and any future direct `index_file` call still raises. |
| **Parser emits primitives** | **Chosen.** `GraphNode.attrs` is typed `dict[str, Any]` and its schema says `"type": "object"` with no `additionalProperties` constraint — the wire contract was *always* JSON. `attrs` is persisted as `attrs_json` and crosses the IPC boundary to a C# client that has no pydantic. The parser is the producer; the producer owes the declared shape. |

**Consequences, stated rather than discovered later.** `st_parser.py` changes at
W5-F (one call site: `_resolve_all`, plus the `_extract_*` helpers' return shape),
its **six golden JSON fixtures are unaffected** — they are already
`model_dump(mode="json")` output, which is exactly the new in-memory shape, and
this record predicts the goldens do not change; W5-F must verify that prediction
rather than assume it. `0012`'s Decision W3-D1 wording is amended by this record:
the entry's `span` is a JSON object, not a `Span` instance.

**Binding proof obligation on W5-F.** A test that hands **real parser output**
(not a hand-built `ParserResult`) to `index_file` and asserts rows persist. Its
absence is what let DEF-23 live; a fix without that test is not a fix. It belongs
in `backend/tests/graph/` — a store-seam test, not a parser test.

### Q3 — Where phase-2 state lives: derived from the graph, not persisted

**Decision. No new table. No schema change. No `GRAPH_SCHEMA_VERSION` bump.**
Unresolved references live in memory for the duration of one ingest job, and the
authoritative copy of every reference is already durable: it is in
`nodes.attrs_json`, written by phase 1.

This is the record's central determination, so the reasoning is stated in full.
A persisted pending-reference table was the alternative. It would let a phase 2
interrupted by a crash resume without re-reading phase 1's output, and it is what
"restartable ingest" would want. It was rejected for three reasons, in order of
weight:

1. **The state is already durable, so the table would be a cache of `attrs`, not
   a new fact.** `0012`'s W3-D1 architecture put every unresolved reference on the
   declaring node's `attrs` precisely so a later pass could resolve it "without
   re-parsing ST text." A pending table would duplicate that, and two copies of
   one fact diverge — the failure mode DEF-21 and the outline's §7.11 artifact
   hierarchy both exist to prevent.
2. **Recovery is already correct without it.** If phase 2 never runs, the graph
   holds phase 1's nodes and `declares` edges, and every unresolved reference is
   still readable from `attrs`. That is a *degraded but honest* index, exactly the
   posture blueprint §6 demands ("ingest never aborts on a bad file and never
   discards codebase context"). Re-running ingest re-derives the edges. Nothing is
   lost that a rebuild cannot restore, and `schema.py` already classes the graph
   this way in as many words: "the graph is a derived index that can be rebuilt
   from source; it is never the system of record."
3. **It would reopen a frozen module for a benefit W5 cannot measure.** A new
   table means `schema.py` (frozen at W1-C by `0010`), a `GRAPH_SCHEMA_VERSION`
   1→2 bump, and §12's migrate-or-rebuild path exercised for the first time — a
   contract change needing its own green-run proof, inside a wave whose §4.1 rows
   are already sized for the engine modules. Cheapest-first (§15) says do not buy
   restartability until something demands it.

**Recorded as a deliberate limitation, not an oversight:** a crash between phase 1
and phase 2 leaves cross-file edges unwritten until the next ingest of that
project. If M3+ ever needs resumable ingest, this is the decision to revisit, and
the revisit costs a schema version — that is the price being deferred, named here
so a future session does not think it was free.

**Memory bound.** Phase 2 holds one project's unresolved references, not one
repository's. `FB_Pump.TcPOU` yields 4 calls + 10 reads + 10 writes across 6 nodes;
these are short `{text, span}` dicts. Single-writer discipline (§4.2) means one
ingest job at a time, so exactly one such set is live at any moment. W5-F carries
no perf assertion for it — fixture-level perf is W7-C's row and the real
measurement is routed to M5 (§6 assumption (g)).

### Q4 — `0015-F-07a`: other files' inbound edges, re-derived by the owner

**Confirmed by probe 1, not assumed:** re-indexing `plc/a.st` deleted the
`b1 -> a1` edge that `plc/b.st` owns, while leaving `plc/b.st`'s node row intact.
The graph silently lost a true fact about an unmodified file.

**Decision. Phase 2's resolution set is the changed files *plus* every file
holding an unresolved reference that could resolve into a changed file.** For an
ingest set `C`, phase 2 resolves references from `C ∪ dependents(C)`, where
`dependents(C)` is **derived, not stored**: nodes whose `attrs` reference a name
that now resolves to a node in `C`.

| Option | Disposition |
|---|---|
| Re-resolve the whole project on every ingest | Rejected for the steady state, **retained as the correctness floor.** Unambiguously correct, and what a full ingest does anyway; as an *incremental* strategy it contradicts §6's "re-parse only what changed." |
| Relax `edges.src`'s cascade so inbound edges survive | **Rejected — it would create orphans.** `edges.dst` must cascade or a deleted node leaves an edge pointing at nothing; the FK is the referential guarantee. The edge is not the problem; *silently not re-deriving it* is. |
| **Re-derive from the reference side** | **Chosen.** The edge is a derived fact whose evidence lives in the referencing node's `attrs`. Deleting and re-deriving is correct; the defect was only ever the missing re-derivation. |

**The scan is honest about its cost.** `dependents(C)` examines candidate nodes'
`attrs`. W5 implements it as a **project-scoped scan** — read the project's nodes,
match reference text against the changed files' node names via the Q9 ladder. No
index exists for "which nodes reference name X" and this record deliberately does
not add one: an index over JSON-extracted text is a schema change (Q3's rejected
class). **If W7-C's perf smoke shows this scan dominating, the answer is a
reverse-reference index and a schema bump — a W7 or M5 decision, recorded here as
the known escalation path rather than left to be rediscovered.**

**Binding proof obligation on W5-F.** Probe 1's exact scenario as a test: index
`a.st`, index `b.st` with an edge into `a.st`, re-index `a.st` alone, assert the
edge is present afterwards. It must fail against today's code and pass after.

### Q5 — `0015-F-07b`: user aliases outlive the nodes they point at

**Confirmed by probe 2:** a `source="user"` alias `MotorSpeed -> a1` vanished when
`plc/a.st` was re-indexed, and `lookup_by_alias` then returned `None`. This is
categorically worse than Q4: an alias is **not** derived from source. It is the
user's own input — §6's third identity rung, "user-maintained alias table" — and
no re-ingest can reconstruct it.

**Decision. Phase 2 re-points user aliases; the cascade stays.** Before phase 1
deletes a file's nodes, the builder captures that file's alias rows (`alias`,
`domain`, `node_id`, `source`); after phase 1 writes the new node set, phase 2
re-points each captured alias by resolving its `alias` text through the Q9 ladder
against the new nodes and calling `upsert_alias` with the new `node_id`. An alias
whose target no longer exists is **reported, not silently dropped** — it becomes a
`WARN_ALIAS_TARGET_MISSING` ingest warning carrying the alias text, so the user can
see that a tag they maintained no longer binds.

**Why not relax `aliases.node_id`'s cascade.** `ON DELETE SET NULL` would preserve
the row but leave the table holding entries resolving to nothing, and
`lookup_by_alias` would return `None` for rows that *look* present — a silent-wrong
answer instead of a visible absence. It is also a schema change (Q3).
Capture-and-re-point keeps the referential guarantee and surfaces the failure.

**New warning code, registered here as required.** `WARN_ALIAS_TARGET_MISSING`
matches `base.py`'s frozen `WARN_CODE_PATTERN` (`^WARN_[A-Z0-9_]+$`). `base.py`
states: "Parsers may add codes; every added code must match `WARN_CODE_PATTERN` and
be recorded in the owning wave's decision entry." This code is emitted by the
*builder*, not a parser — the first non-parser producer of an ingest warning, which
is consistent: `ingest_warnings` is keyed by `file`, not by parser, and criteria
2/6 count warnings by code.

**Binding proof obligation on W5-F.** Probe 2's scenario, both branches: the alias
survives a re-index that keeps the target; the alias yields
`WARN_ALIAS_TARGET_MISSING` when the target is gone.

### Q6 — `0015-F-24`: scores are a query-seeded cache, and F-24 is therefore *not* a defect

**Decision. `node_scores` is a cache of one query-seeded scoring run, not a
durable per-node attribute.** `0015-F-24` is disposed of as **NOT A DEFECT — the
described behaviour is correct**, with one real gap extracted from it and answered
in Q7 (the trigger contract).

The evidence is textual and structural, and it agrees:

1. **Blueprint §6 defines the scores as query-relative:** "PageRank-style code
   scoring, **seeded by the user's query or selection**, to feed the AI optimal,
   high-leverage context." A score seeded by query *X* has no meaning for query
   *Y*. There is no such thing as "the" PageRank score of a node in this design.
2. **`write_scores` already replaces the entire table** — `DELETE FROM
   node_scores` with no `WHERE`, then insert. Probe 3 confirmed the observable
   behaviour end to end. A durable per-node artifact would never have been given a
   whole-table-replace writer; a cache would, and was.
3. **The `seed` column exists and is nullable.** A table storing "the" score has no
   use for a seed. A table storing "the scores from the run seeded by *this*" needs
   exactly that column.
4. **`0010` says so in the DDL comment:** `node_scores` is "kept out of `nodes` so
   a re-scoring run never rewrites node rows." Re-scoring is expected to happen
   often — that is a cache's lifecycle, not an attribute's.

So a cascade that clears a stale cache entry when its node is replaced is
**correct**, and the "no `truncated`-style signal" that `0015-F-24` objected to is
also correct: a cache miss is not an error, and `top_scored_nodes` returning fewer
rows after a re-index is a truthful report that the cache no longer covers those
nodes.

**What was genuinely missing** — and this is the part `0015` was right to route
forward — is that *nothing calls `write_scores`*. There is no trigger. That is Q7.

**Consequence for W5-H's scope, and it is a reduction:** W5-H does not need to
preserve scores across re-index, does not need a staleness column, and therefore
**does not need a schema change or a `GRAPH_SCHEMA_VERSION` bump.** Its §4.1 exit
artifact wording ("re-index preserves scores or recomputes them, proven") is
satisfied by the *recomputes* branch, deliberately chosen.

### Q7 — The re-scoring trigger contract

**Decision. Scoring is computed on demand at query time, not on ingest.**

- `pagerank.compute_scores(store, seed)` runs the scoring pass over the current
  graph and calls `write_scores(scores, seed=seed)`.
- The **caller** is the context-assembly path (§7's Context Budget Manager, which
  is M3) or `/context/preview` (W7-B) — whoever knows the user's query or
  selection. Ingest does **not** trigger scoring: at ingest time no seed exists,
  and computing an unseeded score would contradict §6.
- **Cache validity is by seed identity only.** A caller that needs scores for seed
  *S* checks whether the current run's `seed` equals *S*; if not, it recomputes.
  `top_scored_nodes` deliberately does not take a seed parameter — it is frozen,
  and it reports whatever the last run produced; **the caller owns the check.**
- **A re-index invalidates nothing extra.** Whatever survives is a subset of a
  previous run for a previous seed; the next query recomputes anyway.

**W5-H therefore delivers the mechanism and its proof, not a live consumer.** The
consumer is W7-B/M3. This is stated so W5-H does not invent one: a scoring call
wired into ingest would be a §6 contradiction and an unseeded run.

**`incremental.py`'s role, separated cleanly.** It answers *which files need
re-parsing* — `content_hash` + parser identity, via the frozen `changed_files` /
`FileChange` / `FileChangeReason` surface. It has **no** role in scoring
invalidation, because Q6 established there is nothing durable to invalidate. Its
output feeds Q4's ingest set `C`. Keeping these separate is the point: `0015-F-24`
read as if incremental indexing owed scoring a signal, and it does not.

### Q8 — `0015-F-14` deeper half: refuse absolute paths everywhere, uniformly

**Decision. `builder.py` refuses any absolute path in `node.file` or
`warning.file`, the same way `index_file` already refuses
`ParserResult.source_file`** — raising before any write, not normalizing.

`store.py` currently checks `source_file` via `_check_repository_relative` and
merely *normalizes* `node.file` / `warning.file` via `normalize_file_path`
(`0015-F-02`'s fix). Normalization is separator-only: it cannot make
`C:/Users/maddv/...` repository-relative, so an absolute node path would be stored
verbatim as a key — the exact class of defect DEF-18 was, where machine-dependent
absolute paths reached a persisted artifact and only CI could see it.

**Why the builder and not the store.** Deepening the store's refusal would be a
behaviour change to a module frozen by `0010` and already reviewed under `0015`,
and it would be checking data it did not produce. The builder *is* the producer of
the node set handed to `index_file`; the producer is the correct place to refuse.
The store keeps its existing `source_file` refusal as the backstop.

**This discharges `0013`'s forward obligation explicitly** — "W5's builder (S2-8)
MUST hand parsers repository-relative paths at ingest" — and closes the deeper half
of `0015-F-14`. The frozen `normalize_file_path` docstring already names
repository-relative as canonical; this makes it enforced at the producer.

**Binding proof obligation on W5-F.** A test that hands the builder an absolute
`node.file` and asserts a named refusal (`AbsolutePathRejectedError`, already a
member of the frozen `GraphStoreError` family from `0015` Q14), plus the
location-independence guard pattern `0013` established for goldens.

### Q9 — The identity ladder, and what an *ambiguous* match means

The three constants are frozen in `models.py` and imported, never re-littered
(`0010`, §6 assumption (d)). This record fixes which rung each names and what
happens when a rung yields more than one candidate.

| Rung | Constant | Match rule | Store support |
|---|---|---|---|
| 1 | `CONFIDENCE_EXACT` = 1.0 | `derive_node_id` equality — the full qualification (scheme, domain, kind, project, file, folded qualified name) | primary key on `nodes.id` |
| 2 | `CONFIDENCE_NORMALIZED` = 0.8 | `normalized_name(name)` equality (case- and underscore-insensitive) within the same domain | `idx_nodes_name_normalized` |
| 3 | `CONFIDENCE_ALIAS` = 0.6 | `lookup_by_alias(text, domain)` | `aliases(alias_normalized, domain)` |

**Rungs are tried in order; the first that yields exactly one candidate wins.**

**Decision on ambiguity — the part that was never specified.** If a rung yields
**two or more** candidates, the builder emits **no edge** for that reference and
records `WARN_REFERENCE_AMBIGUOUS` (matches `WARN_CODE_PATTERN`, registered here)
naming the reference text and the candidate count. It does **not**:

- pick the first candidate — arbitrary, and unstable across ingest order;
- emit an edge to every candidate — fabricates call-graph edges that do not exist,
  and a downstream impact query would name innocent readers, the precise harm §6's
  multi-PLC clause exists to prevent;
- lower the confidence and emit anyway — confidence is *how the match was made*
  per the frozen ladder, not *how sure we are it is right*; overloading it would
  make 0.8 mean two different things.

**Rung 1 cannot be ambiguous** (`nodes.id` is a primary key). Rung 2 frequently
can: `normalized_name` folds case *and* strips underscores, so `Motor_Speed` and
`motorspeed` collide by design. Rung 3 cannot (`aliases` primary key).

**Descending after an ambiguous rung is forbidden.** If rung 2 finds three
candidates, the builder does not fall through to rung 3 hoping for one answer — a
0.6 alias hit would silently override a genuine 0.8 ambiguity. Ambiguity stops
that reference.

**Cross-domain routing is confidence-carrying by construction.** §6 requires
cross-domain edges to carry `confidence` and `evidence`; every phase-2 edge takes
the rung's constant as its confidence and an `EvidenceRef` built from the
reference's already-resolved span. This is why `0012` resolved spans at parse
time: the evidence span is in original source coordinates before the builder sees
it.

### Q10 — Resolving W3-D1's deferred `attrs` into edges

Live inputs, from probe 4 on `testdata/st/FB_Pump.TcPOU` (6 nodes, 5 `declares`
edges): the POU node carries `calls: ['tonRun', 'tonRun', 'rtrigStart',
'SUPER^.Init']`, 10 reads and 10 writes; each method carries 1 read and 1 write.

| `attrs` key | Becomes | Rule |
|---|---|---|
| `calls` | `EdgeKind.CALLS` | Resolve the text through Q9. Duplicate entries (`tonRun` twice) resolve to the **same** edge — `edges` is keyed `(src, dst, kind)` and `upsert_edges` upserts, so the second occurrence updates rather than duplicates. Both spans are retained in the edge's `evidence` list. |
| `reads` | `EdgeKind.READS` | Resolve only if the entry's text is a **single identifier or dotted path**. `0012` records that the RHS is captured as a whole expression string; a multi-token expression yields no edge and no warning — it was never a reference claim. |
| `writes` | `EdgeKind.WRITES` | Same rule as `reads`. |
| `direct_addresses` | *no edge* | `%I*`/`%Q*`/`%M*` are hardware addresses, not graph nodes. Preserved in `attrs` per criterion 6; W5 does not invent a `NodeKind` member for them (that would be a frozen-enum change). |
| `pragmas` | *no edge* | Same reasoning; criterion 6 requires them preserved verbatim, which `attrs` already does. |
| `std_fb_instances` | *no edge, but it informs `calls`* | How `tonRun` is known to be a timer instance rather than an unresolvable name. See rule 2 below. |
| `vars` | *no edge* | `NodeKind` has no `variable` member — `0012` states this explicitly. A read/write target that is a local variable resolves to nothing and is dropped silently. |

**Three ST-specific rules, decided here rather than left to the implementer:**

1. **`SUPER^.Init` / `THIS^.x` — strip the dereference, resolve the member.**
   `SUPER^`/`THIS^` are pointer syntax, not identifiers. W5 resolves the trailing
   member path (`Init`) within the current file's node set first, then the project.
   If it does not resolve — as with a base FB in a file outside the ingest set — the
   reference is dropped **silently, no warning**. Deliberate: unresolvable
   references are the *expected majority* in a partial ingest, and a warning per
   unresolved local variable would flood `ingest_warnings` and make criteria 2/6
   (which count warnings) unfalsifiable — the same argument `0012`'s W3-D2 made for
   pragmas.
2. **FB instances resolve to their *type*, not the instance.** `tonRun : TON;`
   makes `tonRun` an instance; `tonRun(...)` calls `TON`'s body. No node exists for
   a variable, and `TON` is a standard-library FB with no node either, so this
   yields **no edge** in W5 — `std_fb_instances` and `attrs` preserve the fact.
   Stated explicitly because "calls: tonRun" *looks* resolvable and is not: W5-F
   must not fabricate a node for `TON`.
3. **Case-insensitivity is the domain policy, not a special case.** §6 mandates
   case-insensitive IEC identifiers; `fold_identifier` already folds `plc`, `sql`,
   `hmi` and deliberately does not fold `app`. The builder calls the frozen helpers
   and adds no folding of its own.

**Falsifiable prediction W5-F must check:** `FB_Pump.TcPOU` ingested **alone**
yields its 5 `declares` edges and **zero** phase-2 edges — every reference in it is
a local variable, a standard FB instance, or a `SUPER^` member outside the file.
Cross-file edges require the two-project fixture, which is W5-I's deliverable. If
W5-F observes a different count, **this record is amended; the test is not
loosened.**

### Q11 — Schema-change protocol: not triggered, and why that matters

**No schema change is authorized by this record.** Q3, Q5 and Q6 each independently
declined one, so `GRAPH_SCHEMA_VERSION` stays `1`, `schema.py` and `models.py` stay
exactly as `0010` froze them, and §12's migrate-or-rebuild path is not exercised in
W5. `0010`'s freeze is **not** amended by this record — the one amendment here is to
`0012`'s W3-D1 `attrs` entry shape (Q2), which is a parser record, not the schema.

This is recorded as a positive determination rather than silence, because "no
schema change" is exactly the kind of fact a later session assumes it may quietly
break. The protocol, if any W5-F…W5-I session finds it needs DDL: **halt and hand
off to Plan.** It does not bump the version in place. A schema change is a contract
change, it needs its own green-run proof (§4.2's standing rule for W6-B applies
equally here), and it must amend `0010` in writing.

### Q12 — Namespace disambiguation (DEF-22)

**Decision. Findings from a decision record's own review are cited as
`<record>-F-nn` — `0015-F-07`, never bare `F-07`.** Bare `F-nn` is reserved for
`M1_VERIFICATION_REPORT_From_Fable.md`, per outline §7.5.

This is a real collision, not a hypothetical:

| ID | M1 audit (`F-nn`, outline §7.5) | Decision `0015` review |
|---|---|---|
| F-07 | Criterion 2 not demonstrated — Bit9 ProcMon drill, hardware-gated | Re-index destroys user aliases and other files' inbound edges |
| F-14 | No C# lint/format gate in CI | Only `source_file` path-checked, not `nodes.file`/`warnings.file` |
| F-24 | **does not exist** — the audit ends at F-23 | Re-index silently discards PageRank scores |

Every citation of "F-07/F-24/F-14" in outline §3.1 (O7), §4.1 (W5-E), §4.2 and §6
was therefore ambiguous, and F-07's two readings are both *live obligations in
different waves* — M1-J's hardware drill and this record. The M1 audit itself
raised this exact hazard as its own finding F-22d (ID collision between namespaces).
This session corrects those citations in the outline and registers **DEF-22**;
`0015`'s own tables keep their bare IDs, since within that document the namespace is
unambiguous by definition.

## Disposition summary

| Finding / defect | Disposition | Closed by |
|---|---|---|
| `0015-F-07a` — inbound edges cascaded away | Decided: re-derive from the reference side (Q4) | W5-F |
| `0015-F-07b` — user aliases cascaded away | Decided: capture and re-point, warn on missing target (Q5) | W5-F |
| `0015-F-14` (deeper half) — paths unrefused | Decided: builder refuses absolute paths (Q8) | W5-F |
| `0015-F-24` — scores cascaded away | **NOT A DEFECT** — scores are a query-seeded cache (Q6); the real gap was the missing trigger (Q7) | closed here for the defect half; trigger proven at W5-H |
| **DEF-22** — `F-nn` namespace collision | Decided: `<record>-F-nn` citation form (Q12) | closed by this session's outline correction |
| **DEF-23** — `attrs`/`json.dumps` seam | Decided: parsers emit JSON primitives (Q2) | W5-F |

Two new warning codes are registered by this record: `WARN_ALIAS_TARGET_MISSING`
(Q5) and `WARN_REFERENCE_AMBIGUOUS` (Q9). Both match `base.py`'s frozen
`WARN_CODE_PATTERN`.

## Not changed

No frozen signature, field, enum member or DDL statement is altered by this
decision. Specifically unchanged: `graph/models.py` (including the three
confidence constants, `NodeKind`, `EdgeKind`, `derive_node_id`, `fold_identifier`,
`normalized_name`, `normalize_file_path`), `graph/schema.py` (all eight tables,
nine indices, `GRAPH_SCHEMA_VERSION = 1`), `graph/store.py`'s entire public
surface, `parsers/base.py`'s `ParserResult`/`ParserWarning`/`Parser` protocol, and
`parsers/line_map.py`.

Two records are amended in writing, not silently:

1. **`0012`** — Decision W3-D1's deferred-`attrs` entry shape: the entry's `span`
   is a JSON object (`{"start_line": …}`), not a `Span` instance (Q2).
2. **`0015`** — F-24's disposition changes from "OPEN, routed to the engine wave"
   to "not a defect; the described behaviour is correct" (Q6), and F-07/F-14's
   routed halves are answered (Q4, Q5, Q8).

`store.py` gains no new method. The engine composes the existing surface:
`index_file`, `upsert_edges`, `upsert_alias`, `lookup_by_alias`, `changed_files`,
`write_scores`, `top_scored_nodes`, `query`, `subgraph`.

## Evidence

`docs/verification/evidence/m2-w5e-engine-contract.txt` — the verbatim probe
script and its unabridged output (probes 1–5), the environment versions, the CI
run for this session's push, and the record-hygiene section. The probe ran from
`%TEMP%`, outside the repository, against `.venv\Scripts\python.exe`
(Python 3.11.15, SQLite 3.50.4), and both the script and its temporary database
directory were deleted immediately after capture — the discipline `0015` Q11
established. **No number, count, verdict or error string in this record was typed
from memory.**
