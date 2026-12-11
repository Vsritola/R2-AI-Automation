# 0015 - GraphStore implementation (W5 / S2-7)

## Context

`backend/app/graph/store.py` is contract-only at the start of this wave: 314
lines, twenty methods, every one raising `NotImplementedError(_W5)`. The DDL
it applies is frozen in `backend/app/graph/schema.py` (decision 0010); the
node/edge/identity primitives it must consume are frozen in
`backend/app/graph/models.py`. This decision answers the fourteen questions
the implementing block (W5-B) needs settled before writing code, each from
evidence already present in the frozen contract, an already-executed probe,
or an existing house precedent — never from preference. Sessions 2 and 3
(`builder.py`, `identity.py`, `network_exchange.py`, `pagerank.py`,
`incremental.py`) were read, not modified, so this store's surface does not
mismatch what they will call.

## Design docket answers

**Q1 Connection ownership and thread affinity — one determination.**
"Sole writer, own readers" is enforced by two independent mechanisms, not by
convention:

1. **Structural non-exposure.** The writer connection is a private instance
   attribute (`self._writer_conn`). No method returns it, and every read
   method opens its **own** connection through a private helper
   (`self._reader_connection()`, a context manager) rather than accepting or
   reusing the writer's. A read path cannot "receive" the writer connection
   because no code path ever hands it out; there is no shared-connection
   branch to take by mistake. All writer-connection statements — including
   every statement inside `index_file`'s transaction — additionally pass
   through a single `threading.Lock` held for the statement's duration, so
   concurrent callers into the one writer connection serialize rather than
   interleave.
2. **`check_same_thread=True`** (sqlite3's default — the store does **not**
   pass `check_same_thread=False`) on every connection the store opens,
   writer and reader alike. This is the opposite of the house precedent in
   `backend/app/jobs.py` / `backend/app/executor.py`, which pass
   `check_same_thread=False` deliberately. The difference is intentional:
   those modules pre-date this store and accept cross-thread use as a known
   risk; `GraphStore`'s docstring freezes "no connection is shared across
   threads or event loops" as an invariant, and `check_same_thread=True`
   makes that invariant self-enforcing — any accidental cross-thread use
   raises `sqlite3.ProgrammingError` immediately at the point of misuse
   rather than silently corrupting state or being caught only by a review.
   Decision 0011 does not constrain this: `docs/decisions/0011-job-queue-and-
   executor-v1-design.md` contains no thread-affinity determination (grepped
   for "thread", zero matches), so it neither requires nor forbids
   `check_same_thread=True` here.

Interaction with the executor: `backend/app/executor.py`'s `JobExecutor` runs
its worker loop and every dispatched handler as `asyncio.create_task(...)` on
the single ASGI event loop — there is no `threading.Thread`,
`run_in_executor`, or `asyncio.to_thread` anywhere in `backend/app` (grepped,
zero matches beyond the two `check_same_thread=False` lines already
accounted for above). "The W1-E executor's worker thread" is therefore the
event-loop thread, the same thread every FastAPI route handler and every
`GraphStore` call in this milestone runs on. `check_same_thread=True` imposes
no cross-thread penalty under that model; it becomes load-bearing only if a
future wave moves work onto a real OS thread, at which point its failure
mode (an immediate, loud `ProgrammingError`) is exactly the signal that move
needs a connection-affinity fix, not a silent one.

**Q2 Per-connection pragma sequence and order — transcribed from 0010 §13,
not redesigned.** Two pragma classes, applied at different lifecycle points
because they differ in persistence:

- **`PERSISTENT_PRAGMAS` (`journal_mode=WAL`)** is stored in the database
  header and therefore only needs to be issued once, at schema creation. The
  store issues it inside `apply_schema()`, not on every `open()`/reader-
  connection call — issuing it redundantly on every connection would be
  harmless (SQLite no-ops a repeat `PRAGMA journal_mode=WAL` once the header
  already says WAL) but is not where the frozen module's own comment places
  it ("set once at creation"), so `apply_schema()` is the one call site.
- **`CONNECTION_PRAGMAS` (`foreign_keys=ON`, `busy_timeout=5000`,
  `synchronous=NORMAL`)** reset to SQLite's defaults on every new connection
  and are therefore reapplied, **in the tuple's own order**, on every
  connection the store opens: once in `open()` for the writer, and once
  inside `_reader_connection()` for every reader. The store never reorders
  or re-literals this tuple; it iterates `schema.CONNECTION_PRAGMAS` and
  executes each statement as given.

Why each matters, per §13: `foreign_keys` is **off by default** in SQLite, so
every `ON DELETE CASCADE` in §10's DDL (edges→nodes, aliases→nodes,
node_scores→nodes, node_vectors→nodes) is inert on any connection that
forgets it — this is the mechanism Q5's re-index answer and
`test_edge_cascade_on_node_delete` both depend on. `busy_timeout=5000` is
what lets a reader opened while the writer holds an open `BEGIN IMMEDIATE`
wait up to 5 seconds for the writer's lock instead of raising `database is
locked` immediately — the mechanism `test_reader_sees_committed_writes_
during_open_write` proves. `synchronous=NORMAL` is the WAL-appropriate
durability setting: durable across a process crash, with a small window in
which an OS-level crash or power loss can lose the most recent commit —
acceptable per §12 because the graph is a rebuildable derived index, never
the system of record.

**Q3 `index_file` transaction boundary.** The writer connection is opened
with `isolation_level=None`, which fully disables Python's implicit
transaction management — the only transaction boundaries that exist are the
ones the store issues itself as literal SQL (`BEGIN IMMEDIATE`, `COMMIT`,
`ROLLBACK`). `index_file` issues exactly one `BEGIN IMMEDIATE` per call,
before any write, and either one `COMMIT` (all statements succeeded) or one
`ROLLBACK` (any statement raised) before returning or re-raising. **The
entire per-file write is inside that one transaction** — the `files` row
(content hash, parser identity, degradation stage, serialized line map), the
node upserts, the edge upserts, the alias writes this call makes, and the
`ingest_warnings` appends — not merely the node/edge loops; a failure in the
line-map serialization or the warnings insert rolls back the node and edge
writes that already ran in the same call, exactly as it rolls back an edge
FK violation. `BEGIN IMMEDIATE` rather than `DEFERRED`: the store already
knows every `index_file` call intends to write, so acquiring the write lock
immediately fails fast against `busy_timeout` rather than deferring lock
acquisition to the first write statement and risking a lock-upgrade failure
after some statements in the transaction have already executed. Why explicit
statements over Python's implicit handling: `isolation_level=""` (the
sqlite3 default) ties transaction boundaries to heuristics keyed on
statement type, which is exactly the ambiguity a store required to prove
"one transaction per file" as a literal, auditable fact cannot tolerate.

**Q4 Upsert semantics and the meaning of the returned count.** Nodes upsert
by `id` (`INSERT ... ON CONFLICT(id) DO UPDATE ...`); edges upsert by the
`(src, dst, kind)` natural key already declared as the table's primary key.
The returned count means **rows attempted**, defined as `len(nodes)` /
`len(edges)` — the size of the caller's input batch — and not a value read
from `Cursor.rowcount` or an `ON CONFLICT` change-count. This sidesteps both
named traps rather than choosing between them: `Cursor.rowcount` is
unreliable after `executemany` in Python's `sqlite3`, and a `DO UPDATE` that
writes identical values still counts as a changed row under
`total_changes`/`rowcount`, so neither actually measures "rows that changed
in value." "Rows attempted" is trivially accurate rather than merely
convenient: `index_file`'s transaction is all-or-nothing (Q3), so within one
successful call every attempted row is, by construction, the row now on
disk — there is no partial-success case in which "attempted" and "written"
diverge. This is also the store's own documented position on the value's
reliability: `test_reindex_same_file_is_idempotent` asserts row counts
queried from the table, explicitly **not** the method's return value,
because — per this determination — the return value is a batch-size echo,
not a change-detection signal, and was never meant to be one.

**Q5 Re-index of an existing file: delete-then-insert.** `delete_file_rows`
deletes that file's rows from `nodes` (`WHERE file = ?`) and from
`ingest_warnings` (`WHERE file = ?`); it issues no direct `DELETE` against
`edges`, `aliases`, `node_scores`, or `node_vectors` at all. Every one of
those four tables declares its foreign key `REFERENCES nodes(id) ON DELETE
CASCADE` (schema.py `CREATE_TABLES`), so deleting a node row is what removes
its edges (both as `src` and as `dst`), its aliases, its score row, and its
vector mapping — proof that no orphan edge (or alias, or score, or vector
row) can survive is exactly Q2's `foreign_keys=ON` mechanism, machine-
checked by `test_edge_cascade_on_node_delete`. Upsert-and-sweep was rejected
because it requires diffing the previous parse's node/edge set against the
new one to compute what to sweep — strictly more bookkeeping than deleting
by `file` and letting cascade do the rest, for no correctness gain, since
cascade already guarantees completeness.

**Q5 amendment (W5-C, review findings F-08 and F-22).** The determination
above is correct about the four cascade-governed tables and is unchanged.
It was silent about a fifth table that does **not** cascade: `files` has no
foreign key to `nodes`, so `delete_file_rows` left its `files` row standing.
`changed_files` reads exactly that row, so a deleted file was reported
`CONTENT_CHANGED` or not at all rather than `NEW`, and could never be
re-detected as absent from the index (F-08). `delete_file_rows` therefore
also issues `DELETE FROM files WHERE path = ?`. `index_file` is unaffected:
it inlines its own `DELETE FROM nodes` / `DELETE FROM ingest_warnings` and
then upserts the `files` row within the same transaction, and it does not
call `delete_file_rows`; deleting the `files` row there would only be
re-inserted three statements later. Separately, `delete_file_rows`' three
statements now execute inside one `BEGIN IMMEDIATE` / `COMMIT` with
`_safe_rollback` on failure, mirroring `index_file` and `write_scores`: on
an `isolation_level=None` connection each bare statement autocommits, so a
failure between the first and second `DELETE` previously left a file's nodes
removed while its warnings survived, referencing a file the index no longer
knows (F-22).

**Q6 `check_schema_version` / rebuild semantics.** `check_schema_version`
reads the `schema_meta` row for `component = 'graph'` via
`schema.SELECT_SCHEMA_META_SQL`. Three distinct outcomes, all representable
because `SchemaCheck.found_version: int | None`:

- **No row at all** (a database that was never `apply_schema()`'d, or was
  rebuilt without re-stamping) → `found_version=None`. `matches` is `False`
  (`None == expected_version` is `False`), but this is reported as a
  distinct condition from a version mismatch — a missing row means "run
  `apply_schema()`", not "the graph must be rebuilt from a wrong version" —
  so `check_schema_version` never conflates the two. `test_schema_check_on_
  missing_meta_row` asserts this distinctly.
- **Row present, `version == GRAPH_SCHEMA_VERSION`** → `matches` is `True`,
  `action=None`. Nothing to do.
- **Row present, `version != GRAPH_SCHEMA_VERSION`** → `matches` is `False`,
  `action` is the policy the caller must take: `SchemaMismatchPolicy.REBUILD`
  by default (§12's mandated default — never silently migrate or open for
  writing against an unrecognised or newer stamp), or `MIGRATE` only if the
  caller explicitly requested it **and** the found version names a migration
  path this code recognises. M2 ships exactly one schema version
  (`GRAPH_SCHEMA_VERSION = 1`); no prior version therefore has a registered
  migration, so `MIGRATE` is accepted as a request but currently has no
  version for which it can actually apply — `rebuild(policy=MIGRATE)`
  against an unrecognised version still rebuilds rather than guessing, per
  §12's "unrecognised or newer stamp is never opened for writing."

**Q7 `rebuild` and the filesystem — enforced, not merely detected.** The
store maintains an internal open-reader count, incremented when
`_reader_connection()` opens a connection and decremented when that
context manager closes it. `rebuild()` checks this count before doing
anything destructive: if it is nonzero, `rebuild()` raises
`GraphRebuildBlockedError` (Q14) and touches no file. This is a real
refusal, not a race-prone detection, because the store is the sole creator
of every reader connection in this process — there is no reader it did not
open and therefore cannot see. The choice is deliberate given the platform
constraint the question names: on Windows, unlinking a file with a live
reader handle fails outright, so *detecting* an open reader after starting
teardown is already too late; refusing before starting is the only design
that cannot leave the database half-deleted. On a clean rebuild (count is
zero and the writer connection, if open, is closed first), the store
explicitly unlinks `graph.db`, `graph.db-wal`, and `graph.db-shm` — checking
existence of each rather than assuming the sidecars are present — before
recreating the file and reapplying the schema. Explicit sidecar deletion is
required because a `-wal` or `-shm` file surviving a rebuild is a silent
corruption path: a fresh `graph.db` paired with a stale `-wal` from the
discarded database is not the empty, freshly-schemed database `rebuild()`
promises.

**Q8 `line_map_for` persistence.** The serialized map lives in
`files.line_map_json` (`TEXT`, nullable). `index_file` writes
`result.line_map.model_dump_json()` into that column when
`result.line_map` is not `None`, and writes SQL `NULL` when it is (the
non-TwinCAT case). `line_map_for(path)` selects that column for `path` and
returns `LineMap.model_validate_json(raw)` if the value is not `NULL`, else
`None`. The round trip is lossless because every offset `LineMap` /
`LineMapBlock` carries is a plain Python `int`, and JSON integers round-trip
through `pydantic`'s `model_dump_json` / `model_validate_json` exactly — no
float coercion, no re-derivation from re-parsed text, no encoding-dependent
reinterpretation. `container_file` and `container_hash` (both plain strings)
and the `BlockKind` / `LineEnding` enum members (serialized by `.value`)
round-trip the same way, so `line_map.matches_container(new_hash)` after a
round trip behaves identically to the pre-serialization object.

**Q9 Subgraph traversal — iterative BFS with an explicit visited set, not a
recursive CTE.** A `WITH RECURSIVE ... UNION ALL` with only a depth guard
re-expands every cycle on each iteration because `UNION ALL` does not
deduplicate — a 3-node cycle (`A→B→C→A`) would be re-walked once per
remaining depth level, and nothing in a depth-only guard stops it from
exceeding `max_nodes` on a graph that is otherwise tiny. `subgraph` therefore
performs the traversal level-by-level in Python: one SQL query per depth
level over the current frontier's outbound/inbound/both edges (per
`TraversalDirection`), filtered through a `set[str]` of node ids already
added to the result. A node reachable by more than one path — including
every node on a cycle — is added to that set (and the result) the first time
it is reached and is never queried as a frontier member again; this is what
makes `A→B→C→A` terminate after exactly 3 nodes rather than looping.

Depth and `max_nodes` are enforced as two independent stopping conditions:
traversal stops expanding once the current level equals `request.depth`
levels from the seeds, and stops adding new nodes once the result reaches
`request.max_nodes`, truncating the current level's candidate set if it
would overshoot. **`truncated` is set `True` if and only if `max_nodes` cut
off nodes the traversal would otherwise have reached within the requested
depth and filters** — i.e., the frontier still had unvisited, in-scope
candidates when the cap stopped further additions.
`request.depth` reaching its limit in the ordinary course of a traversal
does **not** set `truncated`: depth is part of what the caller asked for,
not a resource ceiling the store imposed on top of the request, so a
traversal that exactly satisfies a `depth=3` request is a **complete**
answer to that request, not a partial one. This is why
`test_subgraph_depth_cap` asserts only the honoured depth (not
`truncated`), while `test_subgraph_node_cap_sets_truncated` and
`test_subgraph_complete_result_not_truncated` are the two tests that
actually exercise the flag: a fan-out that overflows `max_nodes` sets it,
and a traversal that fits inside both caps leaves it `False`. A flag that is
always `True` would pass the first of those and fail the second; that
asymmetry is the whole point of testing both.

**Q10 Cap enforcement is layered.** `GraphQuery.limit`, `SubgraphRequest.
depth`, and `SubgraphRequest.max_nodes` are `Field(..., ge=1, le=MAX_...)`
on frozen `pydantic` models — an out-of-range value raises
`pydantic.ValidationError` at construction, before any request object
carrying it can exist, let alone reach the store. The store therefore
performs **no defensive re-clamping** of these three values: there is no
code path by which `query()` or `subgraph()` could ever observe
`request.limit > MAX_QUERY_LIMIT` or `request.depth > MAX_TRAVERSAL_DEPTH`,
and a clamp written to guard against an unreachable input is dead code that
cannot be honestly tested (per the halt-condition note against writing a
clamp and testing it as though it could fire). What the store *does* do with
the in-range values it receives is different from re-validating them: it
uses `request.limit` directly as SQL `LIMIT ?`, and uses `request.depth` /
`request.max_nodes` as the two live stopping conditions inside the Q9
traversal loop — enforcing the request's own already-valid cap **during**
a computation that could otherwise overrun it, which is not the same
operation as guarding against an invalid request.

**Q10 amendment (W5-C, review finding F-03) — `limit + 1` is ratified.**
`query()` binds `request.limit + 1` as the SQL `LIMIT`, fetches at most one
row beyond the caller's cap, sets `GraphResult.truncated` from whether that
extra row materialised, and slices back to `request.limit` before returning.
The review flagged this as contradicting Q10's word "directly". Q10's intent
was that the store performs no defensive re-clamping of an already-validated
field — it does not, and `MAX_QUERY_LIMIT` remains enforced solely by the
pydantic field. Binding `limit + 1` is not a re-clamp: it is the only way to
distinguish "exactly `limit` rows exist" from "more than `limit` rows exist"
in one round trip, and `truncated` is a field the frozen `GraphResult`
already declares and which would otherwise be permanently `False` — an
honest-partial-answer requirement (§5 preview discipline) that a literal
`LIMIT ?` cannot satisfy. The caller never observes more than
`request.limit` nodes. Q10's "directly" is hereby read as "without
re-validation", not as "as the literal bound parameter". No code change.

**Q11 sqlite-vec determination — from the executed probe.** Run against
`.venv\Scripts\python.exe`, Python 3.11.15 (the interpreter named in the
handoff), from a scratch directory outside the repository:

    python_version= 3.11.15 (main, Mar  3 2026, 14:55:34) [MSC v.1944 64 bit (AMD64)]
    sqlite3.sqlite_version= 3.50.4
    has_enable_load_extension= True
    enable_load_extension(True)=SUCCESS
    sqlite_vec_import=SUCCESS
    sqlite_vec_version= 0.1.1
    sqlite_vec.load(conn)=SUCCESS
    CREATE_VIRTUAL_TABLE_vec0=SUCCESS
    vec_version()= ('v0.1.1',)

Every step succeeded locally: extension loading is not compiled out of this
interpreter's `sqlite3`, `sqlite_vec` 0.1.1 loads, and a `vec0` table can be
created and queried. This local result is not baked into the code as an
unconditional guarantee, because the handoff's own reasoning holds
regardless of how favourable the local result was: this machine is Windows,
CI's Linux job runs on `ubuntu-latest`, and a design that only works because
it happened to work here is not proven to work there. The design is
therefore:

- `ensure_vector_table(dimension)` performs the full capability sequence
  itself at call time — `enable_load_extension(True)`, `sqlite_vec.load`,
  then `vector_table_ddl(dimension)` (schema.py, unchanged) — inside a
  `try`/`except`. Any failure at any of the three steps (`AttributeError` or
  `sqlite3.NotSupportedError` from `enable_load_extension`; `ImportError`
  from `sqlite_vec` itself; any exception from `sqlite_vec.load` or the
  `CREATE VIRTUAL TABLE`) is caught and re-raised as the named
  `VectorExtensionUnavailableError` (Q14) — never swallowed, never given a
  silent fallback vector implementation.
- `vector_dimension()` returns `None` whenever the `vector` `schema_meta` row
  does not exist — which is also the state of any database on which
  `ensure_vector_table` never successfully ran, so a platform where loading
  fails is indistinguishable, from `vector_dimension`'s caller's point of
  view, from "no embeddings have been created yet." No separate capability
  check is needed inside `vector_dimension` itself.
- The test suite's vector tests are gated on a **fixture that executes the
  same three-step probe** at test-collection/setup time and calls
  `pytest.skip(...)`, naming the runtime check, if any step fails — never on
  `sys.platform` and never on this file's recorded local observation. If
  CI's `ubuntu-latest` resolves the probe differently than this Windows
  machine did, the fixture's own predicate absorbs that without any code
  change; W5-D records CI's real result as a second, independent
  observation under its own evidence file, and does not defend the local
  finding above if the two disagree.

No DEF is opened for sqlite-vec itself, because the local probe did not fail;
the only anticipated vector-related gap remains the W7 embedding-dimension
question already on record, which this decision does not reopen.

**Q12 Path discipline — verify-and-refuse, not normalize.** `index_file`
checks `result.source_file` (`ParserResult.source_file`) before writing
anything: if the value is an absolute path (platform-checked: a POSIX
leading `/`, or a Windows drive-letter prefix / UNC form) or contains a
backslash, `index_file` raises `AbsolutePathRejectedError` (Q14) and writes
no row for that call — it does **not** call `normalize_file_path` on an
absolute input and store the normalized result. This is deliberate: silently
normalizing an absolute path would make the store the place that quietly
absorbs a caller's contract violation, which is exactly what decision 0013's
forward obligation exists to prevent — Session 2's `builder.py` must itself
honour "hand parsers repository-relative paths, never absolute," and a store
that papers over an absolute path one layer down hides the defect's true
location instead of surfacing it at the boundary where it was introduced.
`normalize_file_path` (models.py) still runs on values the store accepts —
its separator normalization (`\` → `/`, stripping a leading `./`) applies to
already-relative paths that merely need that canonicalization, consistent
with its own docstring naming repository-relative the canonical form; it is
never asked to rescue an absolute one.

**Q13 `changed_files` reasons.** For each `FileIndexState` candidate
(`path`, `content_hash`, `parser_name`, `parser_version`), `changed_files`
looks up that `path`'s row in `files` and classifies:

| Stored row | Comparison | `FileChangeReason` |
| --- | --- | --- |
| none exists | — | `NEW` |
| exists | `content_hash` differs from the candidate's | `CONTENT_CHANGED` |
| exists | `content_hash` matches, but `parser_name` or `parser_version` differs | `PARSER_CHANGED` |
| exists | `content_hash`, `parser_name`, and `parser_version` all match | *(omitted — not returned)* |

Content is compared first: if both content and parser identity differ,
the file is reported `CONTENT_CHANGED`, because content change always
requires re-parsing regardless of parser version, while a parser-version
bump alone (§6's forward-looking case) only requires re-parsing when content
is otherwise unchanged. `content_hash` itself is frozen to mean
`content_hash_bytes` / `content_hash_file` (base.py) — SHA-256 over raw
bytes, never over decoded text — so `changed_files` never computes or
compares a hash itself; it only compares the two hash strings byte-for-byte,
inheriting base.py's frozen guarantee that a line-ending or encoding-only
rewrite already shows up as a content change before this method ever runs.
`parser_version` is compared as an opaque string equality, per the `Parser`
protocol's `version` property being the frozen source of truth for "this
parser's output changed."

**Q14 Exception taxonomy and its base class.** A module-local
`GraphStoreError(Exception)` base is added inside `store.py`, per the W4
house precedent (`SerializerError` in `serializer_twincat.py`) of a
narrowly-scoped, module-local exception family rather than reusing
`backend/app/errors.py`'s `APIException`. `APIException` carries an
HTTP-facing error code consumed by a `JSONResponse` handler; inheriting it
from the storage layer would bind persistence to transport, and the
HTTP-facing mapping (which `ERR_` code a given storage failure becomes) is
explicitly W7's job, not this wave's. Adding this family is an addition to
`store.py`'s surface — no existing method's name, signature, or return type
changes — so it is not a contract break.

| Condition | Trigger | Raised | Proven by |
| --- | --- | --- | --- |
| Edge references a node id that does not exist | `sqlite3.IntegrityError` (FK violation) inside `index_file`'s transaction | `GraphIntegrityError` | `test_index_file_is_one_transaction`, `test_index_file_raises_named_error_not_sqlite3` |
| Any other failure after the node/edge loops succeed (alias write, line-map write) | caller-injected exception via monkeypatch, or a real failure at that step | propagated (rollback first; not re-wrapped, since it is not a store-recognised condition) | `test_index_file_rolls_back_on_late_failure` |
| `index_file` receives an absolute `source_file` | path check before any write (Q12) | `AbsolutePathRejectedError` | `test_store_paths_are_repository_relative` |
| `rebuild()` called while a store-opened reader connection is still open | internal open-reader count is nonzero (Q7) | `GraphRebuildBlockedError` | `test_rebuild_with_open_reader` |
| `ensure_vector_table` capability probe fails at runtime | `enable_load_extension` / `sqlite_vec.load` / `CREATE VIRTUAL TABLE` failure (Q11) | `VectorExtensionUnavailableError` | gated on the Q11 fixture predicate; not exercised on this machine, where the probe succeeds |
| A write or read statement raises `sqlite3.OperationalError` (e.g. a busy-timeout expiry) | lock contention beyond `busy_timeout` | `GraphOperationalError` | defensive wrap only — not naturally reachable at this suite's scale under WAL + `busy_timeout=5000`; no dedicated test, so this row is documentation of intent, not a claimed proof |
| Any write or lifecycle method called before `open()` | `self._writer_conn is None` at method entry, checked by `_require_writer()` | `GraphStoreNotOpenError` | `test_write_before_open_raises_named_error` (review finding F-23) |
| `rebuild()` cannot remove a database file during teardown | `OSError` (Windows `PermissionError` on a held handle; any platform on a permission or I/O failure) from `Path.unlink()` | `GraphRebuildFailedError` | `test_rebuild_wraps_unlink_oserror`, `test_rebuild_blocked_by_held_wal_handle` (Windows-only) (review finding F-10) |
| Any other `sqlite3.Error` crosses a store boundary — notably `sqlite3.DatabaseError` on a file that is not a database | corrupt or truncated `graph.db`, engine misuse, or a driver-level failure that is neither an integrity nor an operational error | `GraphOperationalError` | `test_corrupt_database_file_raises_named_error` (review finding F-19) |

Raw `sqlite3.Error` of **any** subclass reaching a caller outside `store.py`
is a defect under this taxonomy, not a behaviour. The original wording named
only `IntegrityError` and `OperationalError`, which left `DatabaseError`,
`ProgrammingError`, `NotSupportedError` and `InterfaceError` outside the
family; a `graph.db` containing garbage bytes therefore raised
`sqlite3.DatabaseError: file is not a database` straight through the store's
public surface (review finding F-19). Every write and read path now catches
`sqlite3.IntegrityError` first — it is a subclass of `sqlite3.DatabaseError`
and must be matched before any broader clause — and then `sqlite3.Error` as
the family catch-all, mapping to `GraphIntegrityError` and
`GraphOperationalError` respectively. `AssertionError` is likewise not a
member of this taxonomy and is no longer how the store reports an unopened
connection (F-23): `assert` is elided under `python -O`, which would turn a
named refusal into an `AttributeError` on `None` in exactly the packaged
build the installer ships.
`ValueError` raised by `schema.vector_table_ddl` for an out-of-range
dimension is **not** wrapped — it originates from the frozen `schema.py`
contract, not from a sqlite-level condition the store itself is
translating, and re-wrapping an already-named, already-documented
`ValueError` in a new type would only be indirection.

## Review findings and disposition (W5-B Task 2R / 2F, W5-C)

The Opus review of `store.py` produced 22 findings across three severities.
F-01…F-21 below are reproduced verbatim from the review record carried in
`HANDOFF_TO_PLAN.md` §3, which is the only surviving copy — the scratch
files `.cline_review_w5b.md` and `.cline_state_w5.md` were deleted under the
plan's own hygiene rule after being read in full. F-22, F-23 and F-24 were
authored in the 2026-08-06 planning session from direct reads of `store.py`
and `schema.py`; they are new findings, not recovered text, and are marked
as such. F-25 is retired as a duplicate of F-22 with its original text
preserved.

**MAJOR findings (7):**

| ID | Issue | Disposition | Detail |
|---|---|---|---|
| F-01 | `index_file`'s bare `ROLLBACK` can itself raise, masking the real error | FIXED | Added `_safe_rollback(conn)` helper; wired into all 3 except branches |
| F-02 | Q12's normalize-accepted-values half unimplemented (`./src/a.st` vs `src/a.st` key divergence) | FIXED | `normalize_file_path` applied to source_file (post-refusal-check), node.file, warning.file, delete_file_rows/line_map_for/changed_files lookup keys |
| F-03 | `query()` binds `limit + 1` contradicting Q10's "directly" | RATIFIED — Q10 amendment, W5-C | No code change; the amendment above records why `limit + 1` is not a re-clamp |
| F-04 | `top_scored_nodes(limit)` unvalidated; negative = unlimited in SQLite | FIXED | Added `1 <= limit <= MAX_QUERY_LIMIT` check, raises ValueError |
| F-05 | `ensure_vector_table`'s schema_meta stamp outside `try` | FIXED | Moved UPSERT inside try block |
| F-06 | dimension range-checked but never type-checked (float/bool pass through) | FIXED | Added `isinstance(dimension, int) and not isinstance(dimension, bool)` check before `schema.vector_table_ddl(dimension)` |
| F-07 | Re-indexing destroys user aliases + other files' inbound edges via cascade | OPEN — routed to the engine wave | Review explicitly said do NOT invent a scheme; the repair needs a two-phase edge-resolution pass and may change the W6 `builder.py` contract. Not fixable inside the store alone. |

**MINOR findings (9):**

| ID | Issue | Disposition |
|---|---|---|
| F-08 | `delete_file_rows` leaves `files` row, `changed_files` never re-detects | FIXED at W5-C — Q5 amendment above; `DELETE FROM files WHERE path = ?` added inside the new transaction |
| F-09 | `_reader_connection` leaks conn if pragma fails | FIXED — conn closed in except before re-raise |
| F-10 | `rebuild()`: check-then-act race, unwrapped OSError, post-call open state | FIXED at W5-C — see the Q14 rows and the lock-order note below |
| F-11 | `check_schema_version`/`close()` touch writer conn without lock | FIXED — both now under `with self._writer_lock:` |
| F-12 | `write_scores` delete-then-insert has no transaction | FIXED — wrapped in BEGIN IMMEDIATE/COMMIT/_safe_rollback |
| F-13 | `subgraph` seed ids unvalidated, consume max_nodes capacity | FIXED at W5-C — nonexistent seeds are dropped before traversal and never consume capacity |
| F-14 | only source_file path-checked, not nodes.file/warnings.file | PARTIALLY FIXED (cheap part folded into F-02 above); deeper refusal question OPEN — routed to the engine wave |
| F-15 | `_execute_warning_inserts` typed `list[Any]` | FIXED — changed to `list[ParserWarning]` |
| F-16 | `upsert_alias` overwrites `created_at` on conflict | FIXED — removed from `DO UPDATE` clause |

**OBSERVATION findings (6), none required code changes:**
- F-17: `apply_schema` not transactional — correct by construction, no action.
- F-18: `GraphQuery.projects`/`.files` uncapped — would require a frozen-model change; out of scope for this block.
- F-19: `sqlite3.DatabaseError` escapes raw in at least one path — Q14 taxonomy scope gap. **FIXED at W5-C**; see the Q14 amendment.
- F-20: `%PROBE_DIR%/` and scratch files — the directory was found still present and removed on 2026-08-05; the remaining scratch files are removed at W5-D.
- F-21: the deleted state file's own entry-count was off by one — now moot, file deleted.

**Findings authored 2026-08-06 from direct code reads (not review output):**

| ID | Issue | Disposition |
|---|---|---|
| F-22 | Multi-statement and bulk writes on the writer connection are not atomic. `delete_file_rows` (`store.py` 729–748) issues two bare `DELETE`s, and `upsert_nodes`/`upsert_edges` (697–727) reach `executemany` with no surrounding `BEGIN`. The writer connection is opened `isolation_level=None` (380), which disables Python's implicit transaction management entirely, so every statement and every row of an `executemany` autocommits independently. A mid-sequence failure leaves warnings referencing deleted nodes, or a partially-written batch. Identical defect class to F-12. | FIXED at W5-C |
| F-23 | Nine write and lifecycle methods guard the writer connection with a bare `assert self._writer_conn is not None` (394, 421, 668, 701, 719, 738, 760, 797, 1135). `assert` is elided under `python -O` — the PyInstaller-packaged build's own condition — turning a named refusal into an `AttributeError: 'NoneType' object has no attribute 'execute'`; un-elided it raises `AssertionError`, which is not a member of the Q14 family either. | FIXED at W5-C |
| F-24 | Re-indexing a file silently discards its PageRank scores. `index_file` inlines `DELETE FROM nodes WHERE file = ?` (673) and `node_scores.node_id` declares `REFERENCES nodes(id) ON DELETE CASCADE` (`schema.py` 173), so every score row for that file's nodes is cascaded away and never recomputed. `top_scored_nodes` then returns a set silently missing them, with no `truncated`-style signal, until a full re-scoring run happens to occur. Same delete-then-insert root cause as F-07 and F-08, and like F-07 it cannot be repaired inside the store: deciding whether a re-index invalidates the whole scoring run or only its own rows is a `pagerank.py`/`incremental.py` contract question. | OPEN — routed to the engine wave, together with F-07 |
| F-25 | *(retired — duplicate of F-22, text preserved)* "`upsert_nodes`/`upsert_edges` (lines 697–727) call `executemany` on an `isolation_level=None` connection with **no `BEGIN`** — each row commits independently, so a mid-batch failure leaves a partial batch. The bulk edge write *is* the resolution pass's commit point; it must be atomic. Same defect class as F-12 and F-22." | RETIRED — subsumed by F-22, which names the same mechanism and takes the same fix. The ID is not reused. |

**Four Task-2 → 2R → 2F ambiguities:**
1. `delete_file_rows` vs `index_file` lock reentrancy (inlined DELETEs) — agreed correct, no fix required.
2. `subgraph` seed ids not verified to exist — agreed, elevated to F-13, fixed at W5-C.
3. `top_scored_nodes(limit)` no bounds validation — agreed, elevated to MAJOR F-04, fixed.
4. `rebuild()`'s `policy` accepted but not differentiated — agreed, matches Q6 exactly; not a deviation.

**Lock order, stated once and globally (W5-C, F-10).** `_reader_count_lock` is
acquired **outside** `_writer_lock`, never the reverse. `rebuild()` holds
`_reader_count_lock` across the whole check-and-teardown sequence — the
check-then-act window the review named — and `close()`/`open()`/
`apply_schema()`, which it calls, take `_writer_lock` beneath it.
`_reader_connection` acquires `_reader_count_lock` before `sqlite3.connect`
and holds it across connect, pragmas and increment, so no reader handle can
exist that the count does not know about. No path takes `_writer_lock`
first and then `_reader_count_lock`; that ordering is prohibited.

**Two findings remain OPEN at this wave's exit: F-07 and F-24** (plus F-14's
deeper half). Each requires a designed re-resolution scheme across
`builder.py`/`incremental.py`/`pagerank.py` and is explicitly deferred to
the engine wave, not left undecided by omission.

## Not changed

No frozen signature, return type, or field in `store.py`, `schema.py`, or
`models.py` is altered by this decision. The `GraphStoreError` family is an
addition, per Q14, explicitly permitted by the handoff's halt-condition
carve-out. `builder.py`, `identity.py`, `pagerank.py`, `incremental.py`, and
`network_exchange.py` were read in full (each under the 50-line threshold)
and are unmodified; nothing in the answers above requires a signature this
store exposes to differ from what those five stub docstrings already commit
to consuming.

## Evidence

The sqlite-vec probe (Q11) was executed this session from
`%TEMP%\w5_sqlitevec_probe`, outside the repository, against
`.venv\Scripts\python.exe` (Python 3.11.15), and the probe directory was
deleted immediately after capturing its output. The verbatim output is
reproduced in Q11 above and nowhere else; no number in this document was
typed from memory.
