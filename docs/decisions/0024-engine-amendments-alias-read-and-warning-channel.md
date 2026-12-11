# 0024 — Engine amendments to 0016: the alias-capture read, and the builder warning channel

- **Status:** Accepted
- **Date:** 2026-08-12
- **Block:** P1-A (lane `PLAN`), brief `docs/plans/v1-slice/P1-A.md`
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-12, at the brief's B2 gate, presented with one
  question per fork and the probe output below. Chose **new record 0024** over an
  in-place edit of `0016`; **Option A** (a narrow store write method) over
  warnings-to-the-job-layer-only; and **reuse of `ParserWarning`** over a fourth
  `DegradationStage` member or a builder-local warning type.
- **Scope:** `docs/decisions/` (this file only) and a scoped addendum to
  `docs/plans/w5/W5-F-builder-identity.md`. **No code changes.** This record
  *authorizes* two `GraphStore` methods and one builder type; it does not write them.
  `backend/**` is untouched by the block that authored it.
- **Amends:** `0016-engine-resolution-contract.md` (Q1's "no new store method" and its
  "Not changed" store surface) and `0010-graph-and-parser-contract-freeze.md` (the
  `GraphStore` interface freeze), each **narrowly and by name**, per the house
  convention that an amended record is never back-edited — the convention `0016`
  itself used on `0012` and `0015`, and `0020` used on `0008`.
- **Implemented by:** P1-C (`docs/plans/w5/W5-F-builder-identity.md`, Tasks 3–4) for
  both methods and `BuildResult`; **P1-F** for the ingest caller that invokes the sink.
- **Related:** `0015-graphstore-implementation.md` (Q12 path refusal, F-22 batch
  transactions, Q14 exception family), `0019-local-only-verification.md` (why this
  block pushes nothing), `0012-st-core-parse-model.md` (W3-D1's deferred `attrs`,
  the source of the unresolved references `BuildResult` carries).

## Context

`0016` decided the engine's two-phase resolution scheme and then, in two places,
decided a *behaviour* that its own freezes make unimplementable. Both were found by
reading `0016` against the code it governs, not by a failing test — no code exists to
fail yet, which is precisely why they had to be caught before P1-C rather than during
it.

**Item 1 — Q5's capture step has no authorized mechanism.** Q5 decides that "before
phase 1 deletes a file's nodes, the builder captures that file's alias rows (`alias`,
`domain`, `node_id`, `source`)". Q1 decides, in the same record, that "**No new store
method is added**", and the "Not changed" section enumerates the nine-method surface
the engine may compose. No member of that surface can enumerate a file's alias rows.
`lookup_by_alias` is a point lookup keyed `WHERE alias_normalized = ? AND domain = ?` —
it requires already knowing the alias text, which is the very thing the capture step is
trying to learn. No SQL anywhere in `store.py` joins `aliases` to `nodes`. The decided
behaviour is unimplementable against the surface the same record froze.

**Item 2 — Q5's and Q9's builder warnings have no channel.** `0016` registers
`WARN_ALIAS_TARGET_MISSING` (Q5) and `WARN_REFERENCE_AMBIGUOUS` (Q9) as ingest warnings
emitted by the *builder* — "the first non-parser producer of an ingest warning". The
only writer of `ingest_warnings` is `_execute_warning_inserts`, called only inside
`index_file`'s per-file `BEGIN IMMEDIATE` transaction, fed only by
`ParserResult.warnings`. Phase 2 runs strictly after every phase-1 transaction has
closed (Q1). A phase-2 warning therefore has no path to anything durable — and
`schema.py` states in as many words that this matters: "acceptance criteria 2 and 6 are
proven by *querying* these rows. A warning that exists only in a log file cannot be
asserted."

Neither item is a defect in `0016`'s reasoning. Both are seams between two of its own
determinations, owned by neither — the same shape as DEF-23, which `0016` itself
discovered between `0012` and `store.py`. They are recorded here as amendments, not as
defects, because the behaviour `0016` decided is right; only its authorized mechanism
was missing.

## Probe results — the four facts this record is built on

Every claim below about live behaviour was produced by an executed probe, run this
session from `%TEMP%` against `.venv\Scripts\python.exe` (Python 3.11.15, SQLite
3.50.4), outside the repository, and deleted immediately after its output was captured
— the discipline `0015` Q11 established and `0016` followed. All four exited 0 with
empty stderr. The verbatim output is reproduced in
`docs/verification/evidence/m2-p1a-close.txt` §3.

Probe 4's observed values are quoted below as its own **assertion lines**, not as
its wall-clock timestamps: the timestamps are fresh on every run, so a record
quoting them would stop matching its own evidence the next time the probe is
executed. Every string in the table below appears verbatim in §3 of the evidence.

| Probe | Assertion | Observed |
|---|---|---|
| 1 | Is Q1's proposed capture SQL index-served, or a table scan? | **Index-served, both sides.** `SEARCH n USING INDEX idx_nodes_file (file=?)` then `SEARCH a USING INDEX idx_aliases_node (node_id=?)`. Returned `('MotorSpeed', 'plc', 'a1', 'user')`, 1 row. |
| 2 | Does `DegradationStage` have a member that honestly describes a *builder* event? | **No — and a fourth member is structurally impossible.** Exactly three members (`structured`/`regex_chunk`/`chunk_index`), all naming parser fallback rungs. `.rung` is `DEGRADATION_ORDER.index(self)`. |
| 3 | Does a builder warning appended for file `F` survive `F`'s next `index_file`? | **No.** 1 row appended → 0 rows after re-index. `index_file` opens with `DELETE FROM ingest_warnings WHERE file = ?`. |
| 4 | Does an alias's original `created_at` survive Q5's re-point? | **No.** `created_at preserved by ON CONFLICT: True`, but `alias rows surviving the cascade: 0`, so the re-point is a fresh INSERT: `original creation time survives the re-point: False`. |

**No probe contradicts any finding `0016`'s own probes 1–5 pinned.** Probe 4's third
step independently reproduces `0016` probe 2 — a user alias does not survive a re-index
of its target's file — which is the behaviour Q5 exists to repair.

## Design docket answers

### Q1 — The alias-capture read: `GraphStore.aliases_for_file`

**Decision. `store.py` gains exactly one new read-only public method,
`aliases_for_file`**, and `0016` Q1's "No new store method is added" is amended to
"exactly two, named in `0024`" (the second is Q3's).

The identifier is fixed here, by name, so that P1-C's session satisfies
`run-block/SKILL.md` §5 — "any edit adding a new public method to
`backend/app/graph/store.py` requires the current block's brief to name that
identifier." The W5-F addendum this block also writes names it a second time, in the
brief P1-C actually reads.

**Signature.**

```python
def aliases_for_file(self, path: str) -> list[AliasRow]:
```

**Behaviour, specified against existing precedent rather than invented:**

- Canonicalize `path` with `normalize_file_path` before the lookup, exactly as
  `line_map_for` does, so the argument matches the normalized key `index_file` wrote
  (review finding F-02).
- Read through `_reader_connection`. **No writer lock, no transaction** — this is a
  read, and `_reader_connection` already applies `schema.CONNECTION_PRAGMAS` and
  maintains the open-reader count `rebuild()` refuses against.
- Wrap `sqlite3.Error` in `GraphOperationalError`, exactly as `lookup_by_alias` does.
  The `0015` Q14 exception family gains no member.
- A file with no aliases, or a file that was never indexed, returns `[]`. There is no
  "unknown file" error: absence of aliases and absence of the file are the same answer
  to this question, and the caller — Q5's capture step — treats them identically.

**SQL, pinned by probe 1:**

```sql
SELECT a.alias, a.domain, a.node_id, a.source
FROM aliases a JOIN nodes n ON a.node_id = n.id
WHERE n.file = ?
```

The four selected columns are exactly the four fields Q5 names, in the order Q5 names
them. Probe 1 confirms SQLite serves this from `idx_nodes_file` and `idx_aliases_node`
— the latter's `INDEX_PURPOSE` entry already reads "reverse alias lookup (which aliases
point at this node)", so this read is the consumer that entry was written for.
`idx_aliases_node` gaining a second consumer is recorded **here, in prose**, and
`INDEX_PURPOSE` is *not* edited: `schema.py` is frozen and a prose entry is not a
contract statement about who may read.

**Return container: a store-local frozen model, `AliasRow`.** Fields `alias: str`,
`domain: Domain`, `node_id: str`, `source: str`, with
`model_config = ConfigDict(extra="forbid", frozen=True)` — the shape `SchemaCheck`
already establishes as the in-file precedent for a store-local structure. `models.py`
is frozen and gains nothing.

Plain 4-tuples were the alternative and are rejected on two specific grounds, not on
taste:

1. **All four values are strings, and two of them are interchangeable by type.** The
   consumer is Q5's re-point loop, which calls `upsert_alias(alias, domain, node_id,
   source)`. A transposition of `alias` and `node_id` in a tuple unpack type-checks,
   runs, and silently re-points the wrong alias — a silent-wrong-answer defect in the
   exact code path Q5 exists to make visible.
2. **`domain` is persisted as `domain.value`, a bare string, but every consumer needs
   a `Domain`.** `upsert_alias` and `lookup_by_alias` both take `domain: Domain` and
   call `fold_identifier(alias, domain)`. A tuple hands the caller a `str` and pushes
   the `Domain(...)` reconstruction — and its failure mode on an unknown value — to
   every call site. The model does it once, at the boundary, and validates.

The field order is deliberately `upsert_alias`'s parameter order, so the re-point reads
as a direct hand-off.

**The lift, stated at its exact width.** One read-only method on `GraphStore`. No DDL,
no new index, no `schema.py` edit, no `models.py` edit, and **`GRAPH_SCHEMA_VERSION`
stays `1`**. `0016` Q11's protocol ("halt and hand off to Plan" if DDL is needed) is
**not** triggered, and this record explicitly does not authorize a schema change; a
later session that finds it needs one still halts.

**The `created_at` fidelity limitation, recorded as deliberate.** Probe 4 confirms it
empirically: `upsert_alias`'s `ON CONFLICT` clause preserves `created_at`, but Q5's
re-point runs *after* the cascade has already deleted the alias row, so the re-point is
a fresh INSERT with a fresh timestamp — and `upsert_alias`'s frozen signature accepts
no timestamp to restore the old one. **The original creation time of every re-pointed
alias is lost on every re-index of its target's file.** This is accepted, not fixed.
Restoring it would mean either widening a frozen signature or a direct `UPDATE` against
`aliases` from the builder, and the value being preserved is provenance metadata that
nothing in the v1.0 slice reads. `aliases_for_file` deliberately does **not** return
`created_at`: returning a field the re-point cannot restore would invite exactly the
attempt this paragraph forbids. If M3+ ever surfaces alias provenance in the UI, this
is the decision to revisit, and the revisit costs a widened `upsert_alias` — that is
the price being deferred, named here so a future session does not think it was free.

### Q2 — The builder warning value type: `ParserWarning`, `stage = STRUCTURED`

**Decision. Builder warnings are `ParserWarning` instances with
`stage = DegradationStage.STRUCTURED`.** No new type, no new enum member, no edit to
`parsers/base.py`, which `0010` freezes.

`ingest_warnings.stage` is `NOT NULL`, so a value is not optional. Probe 2 establishes
what is available: exactly three members, all naming rungs of blueprint §6's
*parser* degradation ladder, and the enum's own docstring says "There is no fourth rung
and no 'unknown'".

**Why `STRUCTURED` is the honest value and not a fudge.** `DegradationStage` records
*how much fidelity was lost reaching this content*. Rung 0 means none was. The builder
consumes phase-1 output and performs no fallback of its own — there is no degraded
builder, only a resolution that succeeded or a reference that did not resolve. Rung 0 is
therefore the only truthful answer to "what fidelity was lost", and this record states
that meaning explicitly so a later reader does not mistake it for a default.

**Why this does not blur the acceptance drill.** Criteria 2 and 6 count and name
warnings **by code**, not by stage — `schema.py`'s own `INDEX_PURPOSE` entry for
`idx_ingest_warnings_file_code` reads "acceptance criteria 2 and 6: count and name the
warnings a file produced", and the index is on `(file, code)`. `WARN_ALIAS_TARGET_MISSING`
and `WARN_REFERENCE_AMBIGUOUS` are distinct codes registered by `0016`, so parser and
builder warnings remain fully separable by the column the criteria actually use.

**Rejected alternatives.**

| Option | Disposition |
|---|---|
| A fourth `DegradationStage` member (e.g. `RESOLUTION`) | **Rejected — structurally incoherent, not merely expensive.** Probe 2 shows `.rung` is `DEGRADATION_ORDER.index(self)`: a member left out of `DEGRADATION_ORDER` raises `ValueError` on `.rung`, and a member added to it makes `lowest_stage` rank "builder" as *lower fidelity than chunk indexing* — so a file with one builder warning would report a degraded parse it never had. It is also a frozen-enum change in `parsers/base.py`, which this record would have to lift `0010` for by name, to buy a strictly worse model. |
| A builder-local warning type mapped at the sink | **Rejected.** The mapping must still produce a `NOT NULL` stage value, so it relocates this question rather than answering it, and adds a type plus a translation layer to do so. `ParserWarning` is already the exact shape `_execute_warning_inserts` consumes. |
| **Reuse `ParserWarning`, `stage = STRUCTURED`, meaning recorded** | **Chosen.** Zero frozen surface touched; the discriminator (`code`) is the one the acceptance criteria use; the value is truthful under the ladder's own definition. |

**A consequence, stated rather than discovered later.** `ParserWarning` is
`extra="forbid"`, so a builder warning carries no field naming its producer. That is
accepted: `code` identifies it, and `0016` already noted that `ingest_warnings` "is
keyed by `file`, not by parser". `ParserWarning`'s class docstring describes a parser
event; this record widens its authorized producers to include the builder, without
editing it.

### Q3 — The warning channel: `BuildResult`, and the sink `GraphStore.append_warnings`

**Decision, two halves.** The builder *returns* its warnings on a
`BuildResult`; the ingest caller *persists* them through one narrow new store write
method. Option B — warnings that ride `BuildResult` to the job layer and are never
durable in the graph — was put to the operator and rejected.

#### `BuildResult` — the builder's return contract

A builder-owned type in `backend/app/graph/builder.py`. That file is a docstring-only
stub and `BuildResult` exists nowhere in `backend/` today, so this is green field, not
a frozen surface: it is P1-C's own deliverable, and this record fixes only what a
*caller* must be able to rely on. Required fields:

| Field | Carries |
|---|---|
| `nodes` | `list[GraphNode]` — what phase 1 hands `index_file` (`0016` Q1). |
| `edges` | `list[GraphEdge]` — the **locally derivable** edges only: `declares` and parent→child, per `0016` Q1. Phase-2 edges are written by `upsert_edges`, not carried here. |
| `unresolved` | The references harvested from `attrs` for phase 2 (`0016` Q1, Q10). Element shape is **P1-C's latitude** — it is builder-internal, crosses no store or HTTP boundary — but each element must carry at minimum the reference text, its already-resolved `Span`, the referencing node's id, and the `EdgeKind` its `attrs` key maps to under `0016` Q10's table. |
| `warnings` | `list[ParserWarning]` — Q2's shape. Empty list, never `None`. |

`BuildResult` formalizes what `0016` Q1 already made the builder return; it adds no
behaviour. It is **not** persisted, is **not** a wire type, and must not appear in
`contracts/**` — a `warnings` field on the job envelope would be a frozen-contract
change (`Job.schema.json` is `additionalProperties:false`) owned by P1-B/P1-E, and
`0024` does not authorize one.

#### `GraphStore.append_warnings` — the sink

```python
def append_warnings(self, warnings: list[ParserWarning]) -> int:
```

**Grounds for a durable sink at all.** `schema.py`: acceptance criteria 2 and 6 "are
proven by *querying* these rows. A warning that exists only in a log file cannot be
asserted." A `WARN_ALIAS_TARGET_MISSING` that never reaches `ingest_warnings` is
invisible to the acceptance drill, which makes `0016` Q5's "reported, not silently
dropped" false in practice.

**Grounds for it being a decision record and not an in-flight call.** `CLAUDE.md`
places the graph store's **write** surface in the halt-always class, alongside path
guards — "those halt and take a decision record however reversible the change looks".
This record is that instrument, and the B2 operator gate is that halt being resolved
in band rather than skipped.

**Behaviour, mirroring `upsert_edges` exactly:**

- Return `0` immediately on an empty list, writing nothing and opening no transaction.
- `_require_writer()`, then the whole batch inside one `BEGIN IMMEDIATE`/`COMMIT` held
  under `_writer_lock`, with `_safe_rollback` on failure (review finding F-22).
- `sqlite3.IntegrityError` → `GraphIntegrityError`; `sqlite3.Error` →
  `GraphOperationalError`; any other exception rolls back and re-raises. The `0015` Q14
  family gains no member.
- The row shape is `_execute_warning_inserts`' existing one, reused unchanged — this
  method is a transaction wrapper around a helper that already exists, not a second
  writer with its own SQL. There remains exactly one place that builds an
  `ingest_warnings` row.
- Return the number of rows written.

**It appends. It never deletes.** `index_file` owns the per-file
`DELETE FROM ingest_warnings WHERE file = ?`, and `append_warnings` deliberately does
not repeat it: the whole point is to add phase-2 rows *after* phase 1 has already
cleared and rewritten that file's set. The consequence is that the method is **not
idempotent** — calling it twice for one phase-2 run writes the rows twice. The caller
(P1-F) calls it **exactly once per ingest, after phase 2 completes.**

**Ordering is not optional, and it is the inverse of Q1's.** `append_warnings` must run
*after* `index_file` has run for every file its warnings name. Called earlier, phase 1's
`DELETE` silently erases them. `0016` Q1 already orders phase 2 strictly after every
phase-1 transaction has closed, so the constraint is satisfied by the existing pipeline
shape — it is stated here so a later reorganization cannot break it silently.

**Lifecycle: regenerate-per-ingest, pinned by probe 3.** An appended builder warning for
file `F` is deleted by `F`'s next `index_file`. This is **correct**, not a leak: an
alias-target-missing warning is a fact about one resolution run over one version of `F`,
and re-indexing `F` re-runs that resolution and re-derives it. It matches how `0016` Q3
already treats the graph — "a derived index that can be rebuilt from source; it is never
the system of record" — and it means no warning-expiry or staleness mechanism is
needed, and none is authorized.

### Q4 — Path refusal at the new write entry point

**Decision. `append_warnings` refuses an absolute `warning.file` before opening its
transaction**, raising the frozen `AbsolutePathRejectedError` via the existing
module-level `_check_repository_relative`, for every warning in the batch.

`_execute_warning_inserts` applies `normalize_file_path` to `warning.file`, and
normalization is separator-only — it cannot make `C:/Users/maddv/...`
repository-relative, so an absolute path would be stored verbatim as a key. That is the
class of defect DEF-18 was, and `0016` Q8 exists to close it.

Q8 put the refusal at the builder, on the grounds that the producer owes the shape and
that "deepening the store's refusal would be a behaviour change to a module frozen by
`0010`". Both still hold, and neither is contradicted here: **no existing method's
behaviour changes.** `index_file` keeps its `source_file`-only check exactly as it is.
What changes is that a *new* write entry point into a `file`-keyed table is being
defined, and its contract includes what it refuses. `index_file`'s incidental
`source_file` backstop does not cover a caller that hands warnings straight to the
store, and CLAUDE.md places path guards in the halt-always class — so the guard is
specified at the door, in the record that creates the door, rather than left to be
noticed later.

Cost: one loop over a list the method is about to iterate anyway. The builder's Q8
refusal remains the primary guard; this is the backstop, in the same relationship Q8
already describes between builder and store.

### Q5 — What P1-C must prove

Binding proof obligations, in the same form `0016` uses. Each belongs in
`backend/tests/graph/`.

1. **`aliases_for_file` returns a file's alias rows and only that file's.** Index two
   files, alias into each, assert the read returns exactly the one. Assert `[]` for a
   file with no aliases and for a file never indexed.
2. **`aliases_for_file` canonicalizes its argument.** `./plc/a.st` and `plc/a.st`
   return the same rows — the `line_map_for` / F-02 property, at the new method.
3. **The Q5 round trip, end to end.** Capture with `aliases_for_file`, re-index the
   file, re-point with `upsert_alias`, assert `lookup_by_alias` resolves again. This
   subsumes `0016` Q5's existing obligation and is the test that proves the capture
   mechanism this record authorizes actually closes the gap it was authorized for.
4. **`append_warnings` persists, and the rows are queryable by `(file, code)`** — the
   shape criteria 2 and 6 count.
5. **`append_warnings([])` writes nothing and opens no transaction**, returning `0`.
6. **`append_warnings` refuses an absolute `warning.file`** with
   `AbsolutePathRejectedError`, before any row is written (Q4).
7. **Wipe-on-reindex is asserted, not assumed** — probe 3's scenario as a test:
   append a builder warning for `F`, re-index `F`, assert the row is gone. This pins
   the lifecycle Q3 states, so a future change that made warnings survive a re-index
   would fail loudly rather than quietly diverge from this record.

**Not obligations of P1-C:** the ingest caller. `routes/ingest.py` today creates a bare
queued job and discards its payload, with no `task_name` set, so the executor can never
claim it; `executor.py` says in as many words that "ingest is W7's". The caller that
invokes `append_warnings` after phase 2 is **P1-F's** code. This record defines the seam
it must honor; nothing in P1-A or P1-C writes it.

## Disposition summary

| Item | Disposition | Closed by |
|---|---|---|
| `0016` Q5 capture step has no authorized mechanism | Decided: read-only `GraphStore.aliases_for_file`, `AliasRow` return, index-served SQL (Q1) | P1-C |
| `0016` Q5/Q9 builder warnings have no channel | Decided: `BuildResult.warnings` → `GraphStore.append_warnings` (Q3) | P1-C (methods), P1-F (caller) |
| Builder warning value type undetermined | Decided: `ParserWarning`, `stage = STRUCTURED` (Q2) | this record |
| Absolute `warning.file` at a new write entry point | Decided: refuse with `AbsolutePathRejectedError` (Q4) | P1-C |
| Alias `created_at` lost on re-point | **Accepted limitation**, named and evidenced (Q1) | this record; revisit costs a widened `upsert_alias` |

**No new warning code is registered by this record.** `WARN_ALIAS_TARGET_MISSING` and
`WARN_REFERENCE_AMBIGUOUS` were both registered by `0016`; this record gives them a
channel, not an identity.

## Not changed

`GRAPH_SCHEMA_VERSION` stays `1`. No DDL statement, index, table or column is added,
removed or altered. `graph/schema.py` is not edited — including `INDEX_PURPOSE`, whose
`idx_aliases_node` entry already describes the read this record authorizes.
`graph/models.py` is not edited: no confidence constant, `NodeKind`, `EdgeKind`,
`derive_node_id`, `fold_identifier`, `normalized_name` or `normalize_file_path`
changes. `parsers/base.py` is not edited: `DegradationStage` keeps exactly three
members, `DEGRADATION_ORDER` and `lowest_stage` are untouched, `WARN_CODE_PATTERN` is
untouched, and `ParserWarning`/`ParserResult`/`Parser` keep every field and signature.
`parsers/line_map.py` is untouched. Nothing under `contracts/**` changes, and no
existing `GraphStore` method's name, signature, return type or behaviour changes —
`index_file` in particular keeps its `source_file`-only path refusal.

`0016` Q11's determination stands: **no schema change is authorized.** A later session
that finds it needs DDL halts and hands back, exactly as before.

`0016`'s Q2, Q3, Q4, Q6, Q7, Q8, Q9, Q10 and Q12 are unaffected. Q5's and Q9's decided
*behaviour* is unchanged; only the mechanism they lacked is supplied.

## Records amended in writing, not silently

Neither target file is edited, per the house convention — `0016` amended `0012` and
`0015` this way and left no note in either; `0020` supersedes `0008` in part the same
way; `0017`/`0018` override the blueprint without touching it.

1. **`0016-engine-resolution-contract.md`** — Q1's "**No new store method is added**"
   becomes "exactly two are added, both named in `0024`: `aliases_for_file` (read) and
   `append_warnings` (write)". The "Not changed" section's nine-method list —
   `index_file`, `upsert_edges`, `upsert_alias`, `lookup_by_alias`, `changed_files`,
   `write_scores`, `top_scored_nodes`, `query`, `subgraph` — becomes eleven with those
   two. Every other sentence of `0016` stands, including its own "no schema change"
   determination.
2. **`0010-graph-and-parser-contract-freeze.md`** — the `GraphStore` interface freeze
   is narrowed by **exactly those two additions and nothing else**. `0010`'s freeze of
   `schema.py`, `models.py`, `parsers/base.py` and every existing store signature is
   **not** touched, and this record does not lift it for anything else. Both additions
   are strict additions: no existing member of the frozen surface changes.

## Evidence

`docs/verification/evidence/m2-p1a-close.txt` — the verbatim probe scripts and their
unabridged output (probes 1–4), the recorded exit codes, the environment versions, and
this block's close stanza. The probes ran from `%TEMP%`, outside the repository, against
`.venv\Scripts\python.exe` (Python 3.11.15, SQLite 3.50.4), and their directory was
deleted immediately after capture. **No number, plan row, timestamp or enum member in
this record was typed from memory.**
