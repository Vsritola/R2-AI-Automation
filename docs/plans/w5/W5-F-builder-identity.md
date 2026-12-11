# W5-F — Graph builder + identity resolution (S2-8)

**Row:** `MILESTONE_2_MASTER_OUTLINE.md` §4.1, **W5-F**. **Stage: S2**
(Opus plans / **Sonnet 5 (1M)** acts / `Cline_Rules_Act_Mode_Architect.md`).
**Batch:** drafted at W5-E with W5-G/H/I (§2.3). **Depends on:** W5-E′ (decision
`0016` committed and pushed green).

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

**Durable rules this brief operates under — read them, do not restate them:**
outline §7.10 (RC-1…RC-4), §7.11 (artifact hierarchy), §7.2 (evidence integrity),
§7.4 (forbidden files), §2.2 (escalation). Nothing in this file survives the next
Plan session; anything worth keeping goes to the outline or a decision record.

# The design is already decided — do not re-derive it

Every design question this block could raise is answered in
`docs/decisions/0016-engine-resolution-contract.md`. **Read `0016` in full before
writing code** (it is the one file in this session exempt from the 50-line read
limit, because it is this block's specification). If the implementation appears to
need a determination `0016` does not make, that is a **halt** per §2.2 — hand back
to Plan, do not decide it in place.

Answers you will need, by docket item:

| Need | `0016` |
|---|---|
| Two-phase pipeline, which store method each phase calls | Q1 |
| `attrs` must be JSON primitives (DEF-23) | Q2 |
| Phase-2 state is in-memory, no schema change | Q3 |
| Inbound edges: re-derive from the reference side | Q4 |
| Aliases: capture and re-point, warn on missing | Q5 |
| Absolute paths: builder refuses | Q8 |
| Identity ladder + the ambiguity rule | Q9 |
| Which `attrs` key becomes which edge kind | Q10 |
| Schema change is **not** authorized | Q11 |

# Cline Task Boundaries

Four tasks. Each ends with a working tree that builds and passes pre-flight; none
pushes except Task 4.

| # | Task | Artifact written | Next task reads |
|---|---|---|---|
| 1 | DEF-23 fix + seam test | `backend/app/parsers/st_parser.py`, `backend/tests/graph/test_builder_seam.py` | Task 2 |
| 2 | `identity.py` + its tests | `backend/app/graph/identity.py`, `backend/tests/graph/test_identity.py` | Task 3 |
| 3 | `builder.py` + its tests | `backend/app/graph/builder.py`, `backend/tests/graph/test_builder.py` | Task 4 |
| 4 | Evidence, pre-flight, push, watch, record | `docs/verification/evidence/m2-w5f-builder.txt`, ledger, `HANDOFF_TO_PLAN.md` | Plan |

- **Context budget:** 150K (§2 Architect envelope). **Split point:** if 120K is
  crossed before Task 4 begins, run the Split Protocol and end the task.
- **Push ceiling: 1**, carried by Task 4. A second push is a halt, for any reason,
  including a fix push after a red watch.
- **≤2 files per output** (§7.3). The task table above is already sized for it.
- **Terminal state is `ahead 1`, working tree clean** — RC-4. Designed, not drift.

# Target Files

| Path | State | Written by |
|---|---|---|
| `backend/app/graph/builder.py` | 18-line docstring stub | Task 3 |
| `backend/app/graph/identity.py` | 19-line docstring stub | Task 2 |
| `backend/app/parsers/st_parser.py` | Implemented (W3-D) — **narrow edit only**, see Task 1 | Task 1 |
| `backend/tests/graph/test_builder.py` | To be created | Task 3 |
| `backend/tests/graph/test_identity.py` | To be created | Task 2 |
| `backend/tests/graph/test_builder_seam.py` | To be created | Task 1 |
| `docs/verification/evidence/m2-w5f-builder.txt` | To be created | Task 4 |
| `docs/verification/PENDING_CI_RECORDS.md` | Exists, tracked | Task 4 |
| `HANDOFF_TO_PLAN.md` | Exists, tracked | Task 4 |

**Read-permitted / write-forbidden this session:** `backend/app/graph/store.py`,
`backend/app/graph/schema.py`, `backend/app/graph/models.py`,
`backend/app/parsers/base.py`, `backend/app/parsers/line_map.py`,
`backend/app/parsers/twincat_unwrap.py`, `backend/app/parsers/serializer_twincat.py`,
`contracts/**`, `.github/workflows/ci.yml`, `scripts/preflight.ps1`,
`BLUEPRINT_V2_4.md`, `docs/verification/m1-tier2-checklist.md`, every existing file
under `docs/verification/evidence/`, and all of `docs/decisions/` except that
`0016` may be **read**. No history rewrite, ever.

**Editing `store.py`, `schema.py` or `models.py` is a halt condition.** `0016` Q1
and Q11 are explicit: the engine composes the store's existing surface and no
schema change is authorized. If you believe one is required, halt.

**`pagerank.py`, `incremental.py`, `network_exchange.py` are out of scope** — they
are W5-G and W5-H. Leave the stubs untouched.

# Scope boundary — cross-domain routing is only partly exercisable at W5-F

§3.1's S2-8 row says "cross-domain routing: HMI→PLC via tag dictionaries,
script/app→SQL via literal extraction." **Two of those three legs have no producer
yet:**

| Leg | Producer | Wave |
|---|---|---|
| PLC internal (`calls`/`reads`/`writes` within and across ST files) | `st_parser.py` | **delivered, W3-D** |
| HMI tag → PLC symbol (`tag_bind`) | InTouch tag-dictionary/DBDump ingestion | **W6-C** |
| script/app → SQL (`sql_touches`) | tree-sitter C#/SQL wrappers | **W6-A** |

**W5-F builds the routing mechanism and proves it on the PLC leg.** The `tag_bind`
and `sql_touches` paths use the same Q9 ladder over the same reference-resolution
machinery, but **cannot be end-to-end tested this wave** — no HMI or SQL parser
exists to produce the nodes. That is not a gap in this block: acceptance criterion 3
(the full HMI→QuickScript→ST→SQL path) is §5's **W8-D** row, and criterion 7 is
**W5-I**.

**Do not** write a synthetic HMI or SQL parser to test those legs. **Do not** halt
on their untestability. Write the mechanism domain-agnostically, unit-test it with
hand-built `GraphNode`s in the `hmi`/`sql` domains — legitimate, since the builder's
input contract is `GraphNode`, not a parser — and record in evidence that the
end-to-end legs land at W6-A/W6-C.

# Context Gathering

**CONSTRAINT:** no file over 50 lines may be read whole, **except**
`docs/decisions/0016-engine-resolution-contract.md`, which is this block's
specification and must be read in full.

Locate by grep, never by a line number from this brief:

- `backend/app/graph/store.py` — the methods `0016` Q1 names: `Select-String -Path
  backend/app/graph/store.py -Pattern '^    def (index_file|upsert_edges|upsert_alias|lookup_by_alias|delete_file_rows|query)'`,
  then ±25 lines around each hit.
- `backend/app/graph/models.py` — `Select-String -Pattern 'CONFIDENCE_|^def (derive_node_id|fold_identifier|normalized_name|normalize_file_path)'`, ±20 lines.
- `backend/app/parsers/st_parser.py` — **only** the `_extract_*` helpers and
  `_resolve_all`: `Select-String -Pattern '^def _(extract|resolve_all|span_for)'`,
  ±15 lines. You are making a one-shape edit, not reading the parser.
- `backend/tests/graph/test_store.py` lines 60–130 only — the `node()` /
  `parser_result()` fixture helpers, whose style your tests should mirror.
- `backend/app/parsers/base.py` — `Select-String -Pattern 'WARN_CODE_PATTERN|class ParserWarning'`, ±12 lines.

# Execution Steps

## Task 1 — DEF-23: parsers emit JSON primitives, plus a seam test that proves it

`0016` Q2 is the specification. The defect, verbatim from W5-E's probe:

```
attrs['calls'][0] : {'text': 'tonRun', 'span': Span(start_line=31, ...)}
json.dumps(node.attrs) : TypeError -> Object of type Span is not JSON serializable
VERDICT DEF-23: index_file RAISED TypeError: Object of type Span is not JSON serializable
rows persisted for testdata/st/FB_Pump.TcPOU : 0
```

1.1 **Write the failing test first**, in `backend/tests/graph/test_builder_seam.py`:
parse a real fixture with `StructuredTextParser`, hand the result to a real
`GraphStore` (`tmp_path`-backed), assert rows persist. Confirm it fails with that
`TypeError` **before** fixing anything — a test that has never failed proves nothing.

1.2 **Fix the producer, not the store:** every `attrs` entry's `span` becomes
`span.model_dump()` (a plain dict). The natural single point is `_resolve_all` plus
the `_extract_*` helpers that build entries when no line map exists. Keep `Span`
construction where it is; only the *stored* form changes.

1.3 **Verify the golden prediction.** `0016` Q2 predicts the six golden JSON
fixtures are **unchanged**, because they are already `model_dump(mode="json")`
output. Run `pytest backend/tests/parsers/test_st_parser.py` and
`git diff --stat backend/tests/parsers/golden/`. **If any golden changes, halt** —
the prediction was wrong and `0016` must be amended by Plan, not the golden
regenerated by you.

1.4 `test_golden_results_are_location_independent` (DEF-18 / `0013`) must still pass
untouched.

## Task 2 — `identity.py`

`0016` Q9 is the specification: three rungs in order, first single candidate wins,
ambiguity emits no edge and warns `WARN_REFERENCE_AMBIGUOUS`.

2.1 Import the three constants from `models.py`. **Re-declaring or re-literalling
`1.0`/`0.8`/`0.6` anywhere is a defect** (§6 assumption (d); the stub docstring says
so explicitly).

2.2 Surface: a resolver taking reference text, domain, candidate node set, and the
store (for rung 3), returning either one `(node_id, confidence)` or an explicit
*ambiguous* / *unresolved* outcome. Model the three outcomes as a discriminated
result, **not** as `None` overloading — Q9 treats "no match" (silent) and "too many
matches" (warned) differently, and a caller must not be able to confuse them.

2.3 Tests: one per rung; rung-2 ambiguity via `Motor_Speed` vs `motorspeed` (which
`normalized_name` collides by design); `app`-domain case sensitivity vs `plc`
folding; and the forbidden fall-through — an ambiguous rung 2 must **not** reach
rung 3, even when an alias exists that would resolve.

## Task 3 — `builder.py`

`0016` Q1, Q4, Q5, Q8 and Q10 are the specification.

3.1 Phase 1: `ParserResult` → nodes + locally derivable edges + harvested
unresolved references. Refuse absolute `node.file` / `warning.file` (Q8) with the
frozen `AbsolutePathRejectedError`.

3.2 Phase 2: resolve references over `C ∪ dependents(C)` (Q4); emit
`calls`/`reads`/`writes`/`tag_bind` edges carrying the rung's confidence and an
`EvidenceRef` built from the reference's already-resolved span; write via
`upsert_edges`.

3.3 Alias capture-and-re-point (Q5), emitting `WARN_ALIAS_TARGET_MISSING` when the
target is gone.

3.4 Tests — the four **binding proof obligations** `0016` names. Each must fail
before the fix and pass after:

| Test | `0016` |
|---|---|
| Re-index `a.st` alone; `b.st`'s inbound edge survives | Q4 |
| User alias survives re-index; warns when its target vanishes | Q5 |
| Absolute `node.file` raises `AbsolutePathRejectedError` | Q8 |
| Real parser output persists through `index_file` | Q2 (Task 1) |

3.5 **Check Q10's falsifiable prediction:** `FB_Pump.TcPOU` ingested alone yields 5
`declares` edges and **zero** phase-2 edges. If the count differs, record the actual
number in evidence and **halt** — `0016` says the record is amended, not the test
loosened.

## Task 4 — Evidence, pre-flight, push, watch, record

4.1 Evidence per `docs/verification/EVIDENCE_TEMPLATE.md`, all nine sections,
machine-captured. §7 (Deviations) is `None` or an explicit list.

4.2 `scripts/preflight.ps1` **to completion** — do not kill it mid-run (that was
DEF-21's second half). Record the exit code; non-zero is a halt after at most two
targeted fixes (§2.2 rung 2).

4.3 Open the ledger entry **before** the push (RC-3), with "Run id: not yet assigned
at commit time; the push has not occurred."

4.4 Commit, push **once**, then exactly one `gh run watch <run-id> --exit-status`
(RC-2). If the 30-second tool timeout truncates the watch, continue with
`gh run view <id> --json status,conclusion` polling until `status` is `completed` —
an environment constraint, not a deferral. The observation gap must be zero.

4.5 Record the verdict in a **second, local-only commit** (RC-4). The session ends
`ahead 1`, clean.

4.6 `HANDOFF_TO_PLAN.md`: status, what landed, Q10's observed value, any deviation.
Do not restate `0016`.

# Model Execution & Switching Directive

**ACTION REQUIRED: set the Act model to Sonnet 5 (1M) and load
`Cline_Rules_Act_Mode_Architect.md`.** This is an S2 row — Opus planned it, Sonnet
implements inside the frozen interfaces. Do not run it at Haiku: it carries real
design latitude inside `0016`'s boundaries. Escalate to S1 (Opus act) only via §2.2
rung 2, after a pre-flight fail-fast stop or a plan/reality contradiction.

# Failure Protocol

- **Max retries:** 2 targeted fixes per failing gate, then hand off (§2.2 rung 2).
- **Halt conditions:**
  - Any edit to `store.py`, `schema.py`, `models.py`, `base.py` or `line_map.py`.
  - Any schema change or `GRAPH_SCHEMA_VERSION` bump (`0016` Q11).
  - Any golden JSON fixture changing (1.3).
  - Q10's prediction failing (3.5) — record the real number, halt.
  - A determination `0016` does not make. A decision record's silence is a halt,
    not an invitation.
  - Any second push.
  - A test weakened, skipped, xfailed or deleted to make a gate pass. **Never
    weaken a gate.**
  - A new `WARN_` code not registered in `0016` or this brief.
- **Split Protocol** (120K crossed before Task 4): write evidence §5/§6 as
  `BLOCKED: <task> not executed. Reason: <reason>.`; do **not** open a ledger entry
  (no push was attempted, so none is owed); commit completed tasks locally,
  unpushed; `HANDOFF_TO_PLAN.md` status `Blocked`, naming the owed work; assert the
  terminal state.

# W5 Exit Criteria — this block does not close the wave

W5-J closes it. W5-F satisfies the `builder.py`/`identity.py` half of §4's
"S2-8/S2-9/S2-10 are still stubs" bar; W5-G, W5-H and W5-I carry the rest.

# Addendum — P1-A / decision 0024 (2026-08-12)

Appended by block **P1-A**. Nothing above this line is altered. This addendum is
scoped to what `docs/decisions/0024-engine-amendments-alias-read-and-warning-channel.md`
determined, and to nothing else. Where it and the sections above disagree, **0024 and
this addendum win**, because they are later and because the disagreement is exactly what
P1-A was opened to resolve.

**Why this addendum exists.** `0016` Q5 decides that the builder captures a file's alias
rows before phase 1 deletes its nodes, while Q1 of the same record decides that no new
store method is added — and no member of the frozen surface can enumerate a file's
aliases. `0016` Q5/Q9 likewise register two builder-emitted warning codes with no path
into `ingest_warnings`. Executed as written, Task 3 below would halt at `run-block`
§5 — correctly, and uselessly. `0024` supplies the two missing mechanisms.

## 1. Store methods P1-C is authorized to add — named, per `run-block` §5

`0024` narrows `0010`'s `GraphStore` interface freeze by **exactly two additions**:

| Identifier | Kind | `0024` |
|---|---|---|
| `GraphStore.aliases_for_file(path: str) -> list[AliasRow]` | read-only | Q1 |
| `GraphStore.append_warnings(warnings: list[ParserWarning]) -> int` | **write** | Q3, Q4 |
| `AliasRow` | store-local frozen model (`SchemaCheck`'s precedent), fields `alias: str`, `domain: Domain`, `node_id: str`, `source: str` | Q1 |

Read `0024` Q1, Q3 and Q4 for each method's specified behaviour before writing either.
In summary, and not as a substitute for reading it:

- **`aliases_for_file`** — `normalize_file_path` the argument first (`line_map_for`'s
  pattern), read through `_reader_connection`, no writer lock and no transaction, wrap
  `sqlite3.Error` in `GraphOperationalError` (`lookup_by_alias`'s pattern), return `[]`
  for a file with no aliases *and* for a file never indexed. SQL, pinned index-served by
  P1-A probe 1: `SELECT a.alias, a.domain, a.node_id, a.source FROM aliases a JOIN nodes
  n ON a.node_id = n.id WHERE n.file = ?`. It deliberately does **not** return
  `created_at` — see §4.
- **`append_warnings`** — mirror `upsert_edges` exactly: return `0` on an empty list
  without opening a transaction; otherwise `_require_writer()`, one
  `BEGIN IMMEDIATE`/`COMMIT` under `_writer_lock`, `_safe_rollback` on failure,
  `IntegrityError` → `GraphIntegrityError`, `sqlite3.Error` → `GraphOperationalError`.
  Reuse `_execute_warning_inserts` for the row shape — do not write second SQL. It
  **appends and never deletes**, so it is not idempotent. Refuse an absolute
  `warning.file` with the frozen `AbsolutePathRejectedError` via
  `_check_repository_relative`, before opening the transaction (`0024` Q4).

**No other addition is authorized.** `GRAPH_SCHEMA_VERSION` stays `1`, no DDL, and the
`0015` Q14 exception family gains no member.

## 2. The line-82 halt condition, narrowed

The section above reads "**Editing `store.py`, `schema.py` or `models.py` is a halt
condition**", and the Failure Protocol repeats it as "Any edit to `store.py`,
`schema.py`, `models.py`, `base.py` or `line_map.py`." Both are narrowed to:

- **In scope for P1-C:** adding `aliases_for_file`, `append_warnings` and `AliasRow` to
  `backend/app/graph/store.py`, exactly as `0024` specifies them.
- **Still a halt, unchanged:** any *other* edit to `store.py` — including any change to
  an existing method's name, signature, return type or behaviour, `index_file`'s
  `source_file`-only path check among them — and **any** edit at all to `schema.py`,
  `models.py`, `base.py` or `line_map.py`. `INDEX_PURPOSE` is **not** edited;
  `idx_aliases_node` gaining a second consumer is recorded in `0024`'s prose.
- **Still a halt, unchanged:** any schema change or `GRAPH_SCHEMA_VERSION` bump. `0016`
  Q11 stands and `0024` explicitly does not lift it.

## 3. Task 3's return contract — `BuildResult`

Task 3 above says phase 1 returns "nodes + locally derivable edges + harvested
unresolved references". `0024` Q3 formalizes that as a builder-owned type in
`backend/app/graph/builder.py` — green field, not a frozen surface — with four required
fields:

| Field | Carries |
|---|---|
| `nodes` | `list[GraphNode]`, what phase 1 hands `index_file` |
| `edges` | `list[GraphEdge]` — **locally derivable only** (`declares`, parent→child). Phase-2 edges go through `upsert_edges`, not this field |
| `unresolved` | references harvested from `attrs` for phase 2. Element shape is **your latitude** — it crosses no store or HTTP boundary — but each element carries at minimum the reference text, its already-resolved `Span`, the referencing node's id, and the `EdgeKind` its `attrs` key maps to under `0016` Q10 |
| `warnings` | `list[ParserWarning]`, `stage = DegradationStage.STRUCTURED` (§4 below). Empty list, never `None` |

`BuildResult` is **not** persisted, is **not** a wire type, and must not appear in
`contracts/**`. A `warnings` field on the job envelope would be a frozen-contract change
(`Job.schema.json` is `additionalProperties:false`) owned by P1-B/P1-E.

## 4. The warnings handoff, as decided at P1-A's B2 gate

- **Value type:** `ParserWarning` with `stage = DegradationStage.STRUCTURED`. Do not add
  a fourth `DegradationStage` member — P1-A probe 2 shows `.rung` is
  `DEGRADATION_ORDER.index(self)`, so a member outside the order raises and a member
  inside it makes `lowest_stage` rank "builder" as lower-fidelity than chunk indexing.
  `0024` Q2 records why rung 0 is the honest value. **No new `WARN_` code** —
  `WARN_ALIAS_TARGET_MISSING` and `WARN_REFERENCE_AMBIGUOUS` are both already registered
  by `0016`, and the Failure Protocol's "a new `WARN_` code not registered in `0016` or
  this brief" halt is untouched.
- **Sink:** the builder *returns* warnings on `BuildResult`; the **ingest caller**
  persists them with `append_warnings` after phase 2. Writing them is **not P1-C's
  work** — `routes/ingest.py` today creates a bare queued job and discards its payload,
  and that caller is **P1-F's**. P1-C delivers the method and its tests.
- **Ordering:** `append_warnings` must run *after* `index_file` has run for every file
  its warnings name, or phase 1's `DELETE FROM ingest_warnings WHERE file = ?` erases
  them. `0016` Q1's phase ordering already satisfies this.
- **Lifecycle:** an appended builder warning is wiped by its file's next `index_file`
  (P1-A probe 3, observed 1 row → 0). That is correct regenerate-per-ingest behaviour;
  no expiry or staleness mechanism is authorized.
- **`created_at`:** a re-pointed alias gets a fresh `created_at` — the cascade removes
  the row before the re-point, so `upsert_alias`'s `ON CONFLICT` preservation never
  applies (P1-A probe 4, observed `created_at preserved by ON CONFLICT: True` but
  `original creation time survives the re-point: False`). `0024` Q1 accepts this as a
  named limitation. **Do not** try to preserve it: that means widening a frozen
  signature or a direct `UPDATE` against `aliases`, and both are halts.

## 5. Task 3.4's proof obligations, extended

`0024` Q5 adds seven obligations to the four already tabled in Task 3.4. All belong in
`backend/tests/graph/`:

1. `aliases_for_file` returns a file's alias rows and only that file's.
2. `aliases_for_file` canonicalizes its argument — `./plc/a.st` and `plc/a.st` agree.
3. The Q5 round trip end to end: capture → re-index → re-point → `lookup_by_alias`
   resolves again. This subsumes Task 3.4's existing alias row.
4. `append_warnings` persists rows queryable by `(file, code)`.
5. `append_warnings([])` writes nothing, opens no transaction, returns `0`.
6. `append_warnings` refuses an absolute `warning.file` before writing any row.
7. Wipe-on-reindex asserted, not assumed: append for `F`, re-index `F`, row is gone.

## 6. Context gathering — the grep pattern above is stale

The store grep in the Context Gathering section names only the methods `0016` Q1 named.
Use instead:

```
Select-String -Path backend/app/graph/store.py -Pattern '^    def (index_file|upsert_edges|upsert_alias|lookup_by_alias|delete_file_rows|query|line_map_for)|_reader_connection|_execute_warning_inserts|_check_repository_relative|class SchemaCheck'
```

`_execute_warning_inserts`, `_reader_connection`, `_check_repository_relative` and
`SchemaCheck` are the four things `0024` tells you to copy or reuse; `line_map_for` is
the canonicalization pattern `aliases_for_file` follows. Read `0024` in full — it is a
short record and it is this task's second specification alongside `0016`.

## 7. Governance — Task 4 is superseded while local-only mode holds

Task 4 above (4.3 open the ledger entry, 4.4 push once then `gh run watch`, 4.5 record
the verdict in a second commit) describes the pre-`0019` regime. Under decision
`0019-local-only-verification.md`, **nothing pushes**: no ledger entry opens, no CI run
occurs, and `scripts/close-block.ps1` is the sole writer of the `done` tick and of the
closing commit. Run it with `-WhatIf` first and halt unless the mode line reads
`LOCAL-ONLY`. Task 4.1 (evidence) and 4.2 (preflight to completion, exit code recorded)
stand unchanged.

The "Model Execution & Switching Directive" section above is likewise retired —
decision `0020` retired the Plan/Act/Architect model and `Cline_Rules_Act_Mode_Architect.md`
does not exist in this repository. Model routing is `V1_SLICE_MASTER_PLAN.md` §11.2.

# Addendum 2 — P1-A2 / decision 0025 (2026-08-13)

Appended by block **P1-A2**. Nothing above this line is altered, including Addendum 1.
This addendum is scoped to what
`docs/decisions/0025-engine-amendment-self-reference-exclusion.md` determined, and to
nothing else. Where it and anything above disagree, **0025 and this addendum win**,
because they are later and because the disagreement is what P1-A2 was opened to resolve.

**Why this addendum exists.** P1-C executed Tasks 3–4 and halted at 3.5, correctly:
`0016` Q10's falsifiable prediction failed on observation (5 `declares` + **1** phase-2
edge, `writes Run -> Run` at 0.8), and Q10 says such a record is amended by Plan, never
loosened by the executing session. `0025` supplies the missing rule. **Task 3.5's
expected counts do not change** — under the new rule the original prediction holds — so
what changes is the check's polarity: it now passes, and it is owed as a committed test.

## 1. Where the fresh session starts — read this before touching anything

`HEAD` is the halt commit `1de4f93` ("P1-C: HALT at brief 3.5 …"). Tasks 3 and 4's
implementation **already landed and is green**; do not rewrite it:

- `backend/app/graph/builder.py` — phase 1 (`build_file`) and phase 2
  (`resolve_references`), with `BuildResult`, `UnresolvedReference` and
  `ProjectTooLargeError`.
- `backend/app/graph/store.py` — the two `0024` methods and `AliasRow`; the public
  surface is 21 methods and **must stay 21**. `0025` authorizes no store change.
- `backend/tests/graph/test_builder.py` — **20** tests, all passing. **None may be
  weakened, skipped, xfailed or deleted.** If one fails under the new guard, that is a
  halt. (The halt record's §10.3 says 19; re-derived at P1-A2 the file holds 20 `def
  test_` functions. Corrected in `0025` Q5.)
- The full graph suite is 141 passed; mypy and ruff clean; nine-gate preflight exit 0.

Re-derive that state first-hand rather than trusting this paragraph — `git status -sb`
and a narrow `pytest backend/tests/graph -q` to a file — per `run-block` §1.4.

## 2. The only code change this block still owes

**One guard, in `backend/app/graph/builder.py`, inside `_merge`, before the
`(src, dst, kind)` key is built:** a resolution whose `node_id` equals the reference's
`src_node_id`, where the reference's `EdgeKind` is `READS` or `WRITES`, is discarded —
no edge, **no warning**, no `_PendingEdge` accumulator, no accumulated `EvidenceRef`.

`_merge` is named because it is the single point both phase-2 passes funnel through. Do
not put the guard at the two call sites, and do not put it in `_resolve_one` — resolution
is not what changes; emission is.

`CALLS`, `DECLARES` and `TAG_BIND` are **not** filtered. A `calls` self-edge is genuine
recursion and must survive. `declares` never reaches `_merge` at all.

Read `0025` Q1 and Q2 in full before writing the guard — it is a short record and it is
this task's third specification alongside `0016` and `0024`.

## 3. Task 3.5, superseded — the check now passes and is owed as a test

Task 3.5 above said: check Q10's prediction, record the real number, halt if it differs.
That halt has fired and been answered. Under `0025` the prediction is **unchanged and
now true**: `FB_Pump.TcPOU` ingested alone yields **5 `declares` edges and zero phase-2
edges**. Assert it as a committed test.

The halted session deliberately did **not** commit this test, because committing a
failing test and deleting a test to go green were both forbidden moves. Writing it now is
the discharge of that debt, not a new deliverable.

## 4. Proof obligations added by `0025` Q5

Four, all in `backend/tests/graph/test_builder.py`, alongside the 19 already there:

1. **Q10's prediction as a test** — real `StructuredTextParser` output for
   `testdata/st/FB_Pump.TcPOU` through the real two-phase pipeline: exactly 5 `declares`
   and 0 phase-2 edges. Not a hand-built `ParserResult` — the DEF-23 discipline Task 1
   established.
2. **The exclusion excludes, and emits no warning** — assert both an edge count and an
   `ingest_warnings` count. A test asserting only the absent edge would also pass if the
   reference had stopped resolving for an unrelated reason.
3. **A `calls` self-edge survives** — constructed, because no recursive call exists
   anywhere in `testdata/project` (`0025` probe 7). This is the test that stops a later
   session generalizing "self-edges are noise".
4. **`declares` stays at 5**, asserted in the same test as obligation 1, pinning the
   phase-1 path against a guard misplaced upstream of `_merge`.

## 5. Halt conditions — unchanged, and one narrowed

The Failure Protocol above stands in full. In particular: any edit to `store.py`,
`schema.py`, `models.py`, `base.py` or `line_map.py`; any schema change or
`GRAPH_SCHEMA_VERSION` bump; any golden JSON fixture changing; a new `WARN_` code; a test
weakened to make a gate pass.

**Narrowed:** "Q10's prediction failing (3.5)" no longer means halt-and-hand-back on
*first* observation — that halt has been taken and answered. It now means: if the
prediction fails **under the `0025` guard**, halt. The guard is wrong, or `0025` is, and
either way that is Plan's again.

## 6. Closing — this close is DEF-25's first field proof

`docs/verification/evidence/m2-w5f-builder.txt` **already exists**, which makes this the
first block to close against a pre-existing evidence file — the exact case `DEF-25` was
about and `P0-I` fixed by having `close-block.ps1` append a close stanza rather than cite
a SHA the file cannot contain. Check the seam behaves: run `-WhatIf` first, confirm the
mode line reads `LOCAL-ONLY`, and after the close read the file back and confirm the
appended stanza is there and the row's `proof:` field points at it.

In the same close, **remove the `- partial: m2-w5f-builder.txt | owner:P1-C | …` line**
from `PROGRESS.md`'s "Known-partial evidence" section. It is a reverse-drift exemption
that exists only while the row is unticked; an inert exemption is a stale record
(the precedent is P0-C's, removed for exactly that reason).
