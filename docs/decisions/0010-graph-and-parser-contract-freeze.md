# 0010 — Graph and parser contract freeze (Milestone 2, O1)

**Status:** Accepted (pending user interface sign-off at the W1 exit gate)
**Date:** 2026-08-03
**Scope:** `backend/app/graph/{__init__,models,schema,store}.py`, `backend/app/parsers/{__init__,line_map,base}.py`, `backend/tests/graph/*`, `backend/tests/parsers/*`
**Related:** blueprint `BLUEPRINT_V2_4.md` §5, §6, §12, §15; decisions `0006-clean-room-protocol.md`, `0007-job-queue-deferral.md`, `0009-toolchain-and-supply-chain-hardening.md`, `0011-job-queue-and-executor-v1-design.md`; `MILESTONE_2_MASTER_OUTLINE.md` §3.1 (O1), §6

## Context

`MILESTONE_2_MASTER_OUTLINE.md` §3.1 states O1's stakes plainly: *"Everything
downstream sits on these; a wrong schema is a milestone-wide rewrite."* This
record freezes the graph models, the graph DDL, the `GraphStore` interface, the
TwinCAT line-map structure and the parser protocol, and states the reasoning
for each choice so a later wave inherits the argument rather than re-deriving
it.

Clean-room (decision 0006, verbatim): *the only authorized design input for the
graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else.* The only
inputs used were blueprint §3 (lines 39, 41), §5, §6, §12 and the four JSON
Schemas in `contracts/schemas/`.

**Nothing frozen here is implemented here** except pure data and pure
functions. `GraphStore`'s methods raise `NotImplementedError("implemented at
W5, S2-7")`; the parser protocol has no concrete implementation; no
`tree_sitter` import exists anywhere in this block.

## Decisions

### 1. Models mirror the schemas exactly, and are proven to

`backend/app/graph/models.py` mirrors `GraphNode.schema.json` and
`GraphEdge.schema.json` field-for-field, with `extra="forbid"` wherever the
schema declares `additionalProperties: false`.
`backend/tests/graph/test_models_contract_parity.py` drives its assertions
from the schema files themselves — field names, `required` arrays and every
`enum` array are compared as sets in both directions, and a model-built
instance is validated against its schema with `jsonschema`. Editing a schema
without editing the model now fails a test instead of surviving into a later
wave (the failure mode that let DEF-10 live across two files at W1-G).

**Enum mechanism:** `enum.StrEnum`, uniformly. One mechanism, so the parity
test can enumerate members generically.

**Wire serialization rule:** optional fields are *absent*, never `null`.
Producers dump with `exclude_none=True`; a JSON `null` fails the schemas'
declared property types (`network_details` is typed `object`, not
`["object","null"]`).

### 2. Two stricter-producer asymmetries, recorded rather than hidden

| Shape | Schema says | Model says | Why |
|---|---|---|---|
| `EvidenceRef` (`GraphEdge.evidence[]`) | no `additionalProperties: false` | `extra="forbid"` | A stricter producer against a permissive contract is always safe; a silent divergence is not. |
| `NetworkDetails` | no `required` array | all three fields required | An impact query that cannot name the protocol, the direction or the peer project is not usable evidence (criterion 7). |

The parity test encodes the second as an explicit `STRICTER_REQUIRED` table and
asserts it is a *strict superset* of the schema's requirement, so the asymmetry
cannot drift unnoticed.

### 3. `network_details` if and only if `kind == network_exchange`

Blueprint §5 says `network_exchange` edges "additionally carry"
`{protocol, direction, peer_project}`. JSON Schema draft-07 as authored cannot
express the biconditional, so a `model_validator` does: a `network_exchange`
edge without details is rejected, and details on any other kind are rejected.
This is what makes criterion 7's impact query trustworthy — every
`network_exchange` edge can name its remote reader. The DDL carries the same
rule as a `CHECK` (§7 below), so neither layer can be bypassed by the other.

### 4. Node identity: pure, deterministic, per-domain case folding

`derive_node_id(kind, domain, project, file, qualified_name)` is a pure
function returning `"{domain}:{kind}:{sha256_hex[:32]}"` over the unit-separated
payload `(NODE_ID_SCHEME_VERSION, domain, kind, folded project,
separator-normalized file, folded qualified_name)`.

* **No `hash()`, no `uuid`, no timestamp.** §6's hash-based incremental
  re-index and every cross-domain edge break if two ingests of unchanged
  content mint different ids. Determinism is a hard requirement, and `hash()`
  is salted per process.
* **Qualification** includes domain, kind, project, file and the dotted member
  path, because one repository may contain several PLC/HMI/app projects with
  identically named members, and one file may hold two methods named `Run`.
* **`NODE_ID_SCHEME_VERSION = "n1"`** is mixed in so a future scheme change is
  detectable instead of silently producing two colliding id namespaces.
* **Per-domain case folding** (`CASE_FOLDING_DOMAINS`): `plc` folds because
  §6 states *"IEC identifiers are matched case-insensitively"*; `sql` folds
  because the dialects in scope are case-insensitive for identifiers; `hmi`
  folds because InTouch tag dictionaries are case-insensitive and a tag that
  does not fold cannot bind to a PLC symbol at all; **`app` (C#/C++) does not
  fold** — folding would merge two genuinely distinct symbols into one node.
  The `hmi` decision is the one the handoff left open and is called out for
  sign-off.
* **File paths are separator-normalized only** (backslashes to `/`, leading
  `./` stripped), never case-folded: a path is not an identifier, and folding
  it would merge distinct files on a case-sensitive filesystem.

**`normalized_name(name)`** is a *separate*, looser derivation — case-folded
and underscore-stripped, in every domain — because it only ever backs a
`CONFIDENCE_NORMALIZED` (0.8) match, never an exact one. It is exposed as
`GraphNode.name_normalized`, a property rather than a field, so the wire shape
stays exactly the schema's while the store still has a column to index.

### 5. Confidence constants are defined once

`CONFIDENCE_EXACT = 1.0`, `CONFIDENCE_NORMALIZED = 0.8`,
`CONFIDENCE_ALIAS = 0.6` (§6's exact → normalized → alias ladder; outline §6
assumption (d)). These live only in `graph/models.py`. W5's identity resolution
imports them and never re-literals them.

### 6. The line map, and why it carries **bytes**

`backend/app/parsers/line_map.py` freezes `LineMapBlock` / `LineMap`:

| Field group | Frozen shape | Reason |
|---|---|---|
| Block identity | `member_path` + `block_kind` (`declaration` \| `implementation`) | A `.TcPOU` holds many Declaration/Implementation pairs — the POU body plus one per `<Method>`/`<Action>`/property accessor. A map keyed only by kind cannot address them. `.TcGVL` may carry a Declaration alone. |
| Line mapping | `extracted_start_line`, `extracted_line_count`, `container_start_line` | §6's `extracted_line → container line` index. |
| Column fidelity | `container_first_line_col_offset` (default 0) | Non-zero only when the extracted text begins on the same container line as the opening tag. Without it a first-line span lands on the right line at the wrong column. |
| **Byte anchoring** | `container_start_byte`, `container_end_byte`, half-open, covering the block's **text only** (excluding element and CDATA markers) | **The single most consequential freeze in this block.** W4's O3 must substitute one block's text and leave every other byte — GUIDs, `ObjectId`s, attribute order, whitespace — identical. A line-number-only map cannot express "replace exactly these bytes", so the gap would surface at W4, *after* W3's unwrap and W5's persisted maps had already been built on the shape, and would force a redesign of both. Frozen now, at S1, for that reason alone. |
| Byte-faithfulness facts | `line_ending` (`crlf` \| `lf`, with `.sequence` giving the literal characters), `cdata_wrapped` | Neither is recoverable from extracted text; both are required to reproduce the container byte-for-byte. |
| Container identity | `container_file`, `container_hash` (64-hex) | A stale map is *detectable* (`matches_container`) rather than trusted. |

**Invariants enforced by validators:** block keys are unique; byte ranges are
ordered and non-overlapping (overlapping ranges cannot both be substituted, so
a rewrap would be undefined); `container_end_byte >= container_start_byte`.

**Resolution never clamps.** `resolve`, `resolve_span`, `block_for` and
`block_for_extracted_line` raise `LineMapResolutionError` on out-of-range or
unknown input. A clamped resolve is a wrong jump target that looks like a
working feature — exactly what acceptance criterion 5 exists to catch.

**Member lookup folds case**, consistent with §4's `plc` policy: a line map only
ever describes a TwinCAT container.

The map is a pydantic model and round-trips through JSON unchanged, because it
is persisted in `files.line_map_json` so W8's click-through never re-parses XML.

### 7. Parser contract

* **`DegradationStage`** — exactly §6's three rungs: `structured`,
  `regex_chunk`, `chunk_index`. No fourth rung, no `unknown`; a file that
  reached no rung produced no `ParserResult`. `lowest_stage()` computes the
  rung a file reports (the worst any of its content needed), so one degraded
  region stays visible.
* **`ParserWarning`** — stable machine-readable `code` matching
  `^WARN_[A-Z0-9_]+$` (validated, so free text is rejected), `message`, `file`,
  optional `span`, and the `stage` at which the fallback happened. Criteria 2
  and 6 are proven by counting and naming warnings, so the codes are contract,
  not log text. Two codes exist from day one:
  `WARN_PARSE_FALLBACK_REGEX`, `WARN_PARSE_FALLBACK_CHUNK`.
* **`content_hash` = SHA-256 over the file's raw bytes, lowercase hex**
  (`content_hash_bytes`). Over bytes, not decoded text: a line-ending or
  encoding change rewrites the file and must invalidate the index.
* **Parser identity invalidation.** `ParserResult` carries `parser_name` and
  `parser_version`. Content-only invalidation is insufficient — when a parser
  improves, unchanged files must be re-parsed, and without a recorded version
  the index silently keeps the previous milestone's output forever.
  `GraphStore.changed_files` therefore reports `new`, `content_changed` **or**
  `parser_changed`.
* **A result carrying a line map must agree with itself**: the map's
  `container_file` and `container_hash` must equal the result's `source_file`
  and `content_hash`, or the result is rejected. A disagreeing pair would send
  every jump for that file to the wrong place, silently.
* **`Parser` is a `runtime_checkable` Protocol** (`name`, `version`,
  `suffixes`, `can_parse`, `parse`). The hard behavioural contract from §6:
  **`parse` never raises on malformed input** — it returns a degraded result
  with warnings; ingest never aborts on a bad file and never discards context.
  A parser that raises is a defect in that parser, not an expected path.
  No parser registry is frozen: that is W6's concern, once more than one
  parser exists to register.

### 8. Graph database identity, and the no-`ATTACH` rule

One SQLite file, `graph.db`, in the data directory resolved by
**`backend.app.jobs.resolve_data_dir`** — imported and reused, never
re-implemented, because a second resolver is how mutable state ends up written
into the hash-manifested read-only install payload (the M1 defect class).

It is deliberately a **separate file from `jobs.db`**, and `ATTACH` is
forbidden: **SQLite transactions are not atomic across attached databases**, so
attaching the queue to the graph would produce a transaction that appears
atomic and is not. The two stores coordinate through the executor's
single-writer lease (decision 0011), never through a shared transaction.

### 9. Version stamping and the mismatch policy (§12)

`schema_meta(component, version, dimension, created_at, updated_at)` with
`GRAPH_SCHEMA_VERSION = 1` stamped for the `graph` component at creation.
`SchemaMismatchPolicy` has two members and
`DEFAULT_SCHEMA_MISMATCH_POLICY = REBUILD`, per §12's *"default: rebuild the
index; never silently corrupt"*. Migrate is opt-in and only offered for a
version the code recognises; an unrecognised or **newer** stamp is never opened
for writing.

### 10. Tables — the minimum §6 requires

| Table | Why it exists |
|---|---|
| `schema_meta` | §12 version stamps, one row per component. |
| `files` | §6 incremental indexing: `content_hash`, parser name/version, project, degradation stage, `indexed_at`, and the persisted `line_map_json`. |
| `nodes` | `GraphNode` flattened (span as four integers) plus the indexed `name_normalized`. |
| `edges` | `(src, dst, kind)` primary key = the natural key, so re-ingest upserts instead of duplicating; `confidence` `CHECK` 0..1; `evidence_json`; three nullable `network_*` columns; FKs to `nodes(id)` with `ON DELETE CASCADE`; and the `CHECK` mirroring §3's iff-rule. |
| `aliases` | §6's third identity rung, keyed `(alias_normalized, domain)` with the alias's source recorded. |
| `node_scores` | §6 PageRank output, kept out of `nodes` so a re-scoring run never rewrites node rows or invalidates an unrelated read. The seed that produced the run is recorded. |
| `ingest_warnings` | The `ParserWarning` stream, persisted. Criteria 2 and 6 are proven by *querying* warnings; a warning that lives only in a log file cannot be asserted in a test. |
| `node_vectors` | `node_id ↔ vec_rowid` mapping. `vec0` is rowid-keyed at the pinned version, and the vector table is dimension-bound and lazily created, so keeping the mapping in a plain table means node ids survive a vector-index rebuild. |

Nothing else. No priority columns, no soft-delete, no audit table: §15 forbids
unrequested configurability.

### 11. Indices, each with the query it serves

`INDEX_PURPOSE` in `graph/schema.py` maps every index name to the query shape
it serves, and the DDL test asserts each one exists. An unexplained index is
one nobody dares delete later.

| Index | Query |
|---|---|
| `idx_nodes_domain_kind` | `/graph/query` filtered lookup; the UI's domain filter bar. |
| `idx_nodes_project` | per-project filter and impact scope. |
| `idx_nodes_file` | per-file re-index delete; file → nodes for the code view. |
| `idx_nodes_name_normalized` | identity ladder rung 2 and cross-domain name resolution. |
| `idx_edges_dst` (`dst, kind`) | inbound traversal — impact queries walk edges *backwards*. |
| `idx_edges_network_peer` (partial, `kind = 'network_exchange'`) | criterion 7: "which remote project reads this symbol". |
| `idx_node_scores_score` | PageRank top-N for context assembly. |
| `idx_ingest_warnings_file_code` | criteria 2 and 6: count and name a file's warnings. |
| `idx_aliases_node` | reverse alias lookup for the inspection panel. |

Outbound traversal is served by the `edges` primary-key index
(`sqlite_autoindex` over `src, dst, kind`); no separate `idx_edges_src` is
created, deliberately.

These exist against §12's *p95 < 500 ms* graph-query target; the target itself
is measured on real data at M5 (outline §6 assumption (g)).

### 12. Pragmas: persistent versus per-connection

* **Persistent (set once at creation):** `journal_mode=WAL` (§6 storage).
* **Per-connection, reapplied on every connection the store opens:**
  `foreign_keys=ON` — **off by default in SQLite, so every cascade in §10 is
  inert without it**; `busy_timeout=5000` for writer contention;
  `synchronous=NORMAL` — the WAL-appropriate setting, durable across a process
  crash with a small window in which an OS crash or power loss can lose the
  most recent commits. That tradeoff is acceptable **because the graph is a
  derived index that can be rebuilt from source; it is never the system of
  record.**

The DDL test asserts `foreign_keys` is actually *doing work* (a dangling edge
raises `IntegrityError`, and deleting a node removes its edges), not merely
that the pragma was issued.

### 13. Connection ownership (outline §6 assumption (c), now implemented in contract)

`GraphStore` owns **exactly one writer connection**, serialized by an explicit
lock; **read paths use their own connections**. WAL's
readers-don't-block-writers property holds *only across separate connections*,
so a store that shares one connection for reads and writes silently serializes
everything and then presents in M5 as a performance problem rather than as the
design error it is. Also frozen: no connection is shared across threads or
event loops, and **each file's rows are written in one transaction per file**,
so a crash mid-ingest can never leave a half-indexed file — the executor's
single-writer lease is the outer guarantee, this is the inner one.

Query parameters travel as typed frozen models (`GraphQuery`,
`SubgraphRequest`), never `dict[str, Any]`, and `SubgraphRequest` carries hard
caps (`depth ≤ 6`, `max_nodes ≤ 2000`); `GraphResult.truncated` makes a capped
answer visibly partial. An untyped query surface is how W7 would end up
inventing the contract this freeze exists to prevent.

### 14. D5 — SQLite-Vec, confirmed on evidence; vector table lazily bound

`vec0` fixes its dimension at `CREATE` time and no embedding model is chosen
until M3 (blueprint §8 is an M3 fence). Therefore:

* the static graph DDL contains **no** vector table;
* `vector_table_ddl(dimension)` is a parameterized template, created lazily on
  the first embedding, with the dimension stamped in `schema_meta`'s `vector`
  row (absent until then — asserted by the DDL test);
* a dimension change is a **rebuild** of the vector index, never an in-place
  migration (§12's default).

**M2 may ship with the vector table never created.** D5 is therefore confirmed
by a loadability + `vec0` + KNN probe, not by a populated index. Probe re-run
in this session on `.venv\Scripts\python.exe` (3.11.15):

```
has_enable_load_extension True
sqlite_version 3.50.4
vec_version v0.1.1
vec0_created True
knn [(1, 0.0)]
```

The same proof runs as a strict test (`test_sqlite_vec_loads_and_serves_knn`),
against the real on-disk graph database with the frozen DDL applied. **D5's
formal ratification stays at W9** (outline §7.6).

**Finding for W5, discovered while writing that test.** A KNN query written
directly as a JOIN fails:

```
sqlite3.OperationalError: A LIMIT or 'k = ?' constraint is required on vec0 knn queries.
```

`vec0` must see the constraint on its own scan. The frozen form is therefore a
CTE that performs the MATCH with an explicit `k`, then joins `node_vectors`:

```sql
WITH knn AS (
  SELECT rowid AS vec_rowid, distance FROM vec_nodes
  WHERE embedding MATCH ? AND k = 1
) SELECT node_vectors.node_id, knn.distance FROM knn
  JOIN node_vectors USING (vec_rowid)
```

### 15. Outline §6 assumption (f), discharged

`/context/preview` v0 uses the **chars/3.5** token heuristic until M3's §8
tokenizer rules land. Confirmed here, at the contract freeze, exactly as the
outline required. No embedding model, tokenizer or budget-manager behaviour is
decided in M2 beyond that heuristic.

## Findings recorded, not fixed

### DEF-16 — `mypy.ini` shadows `backend/pyproject.toml`'s `[tool.mypy]`

Measured in this session:

* `mypy.ini` (repository root, 4 lines) contains only an empty `[mypy]` section
  plus a `[mypy-jsonschema.*] ignore_missing_imports = True` override.
* `backend/pyproject.toml` `[tool.mypy]` sets `python_version = "3.11"`,
  `explicit_package_bases = true`, `mypy_path = "backend"`,
  `namespace_packages = true`.

mypy reads `mypy.ini` first, so all four of those settings are **inert**: both
gates type-check with mypy defaults while the repository appears to configure
otherwise.

**Not fixed here on purpose:** it is a toolchain-config defect, not a contract,
and changing the type-check surface underneath the very files being frozen is
the wrong order of operations. Routed to the §3 conformance sweep alongside
DEF-12 and DEF-14. Consequences accepted for this block: the new sub-packages
carry real `__init__.py` files (which is why `graph/` and `parsers/` are
explicit packages), and the one untyped third-party import needed by the DDL
test is handled with a file-local
`import sqlite_vec  # type: ignore[import-untyped]` — **never** an edit to
`mypy.ini` or `pyproject.toml`.

### Residual — HTTP request/response envelopes deferred to the §3 sweep

The envelopes for `/graph/query`, `/graph/subgraph`, `/context/preview` and
`/ingest`, together with the matching `contracts/openapi.json` expansion, are
**not** frozen here. This is a decision, not an omission: they are not on the
critical path for W1-E (the executor) or W5 (the store, whose own interface
carries the query parameters), and their natural home is the §3 conformance
sweep, which already owns `openapi.json`, the generated-client question
(DEF-14) and the error-code mapping (DEF-12).

**Hard constraint: the envelope half must land before W7**, which is earlier
than the sweep's other deadline of "before W9". W7 wires the routes and cannot
proceed without it.

## Consequences

- W2's Haiku scaffold blitz must not recreate `backend/app/graph/__init__.py`,
  `graph/models.py`, `parsers/__init__.py`, or the three test modules authored
  here (outline §3.3, amended).
- W3's unwrap (S2-3) populates the frozen `LineMap`; it does not redesign it.
- W4's O3 rewrap is expressible because byte anchoring, line endings and CDATA
  wrapping are recorded per block.
- W5 (S2-7) implements `GraphStore` inside this interface and imports the
  confidence constants rather than re-declaring them.
- W9 ratifies D5 and re-checks that no M2 artifact references RepoWise
  internals (outline §7.1).

## Evidence

`docs/verification/evidence/m2-w1c-contract-freeze.txt` — the re-run
sqlite-vec probe, `pytest backend/tests`, `ruff`, `mypy`, both gating
pre-flight runs, `git diff --stat` and the CI run.
