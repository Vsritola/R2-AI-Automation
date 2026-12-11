# Block

**`P8R-A` — wire the resolver's warnings to their sink (`DEF-51`).** Adopted 2026-08-19 by
`0066` decisions 3–5, at the gate following `P8-A`'s measurement of a real TwinCAT project.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 8R |
| Lane | `L1` — `backend/app/graph/**`, strictly serial, single writer, **no fan-out** |
| Dep | — (`P8-B` carries `dep:P8R-A`, so this row runs first) |
| Proof | `ev:m2-p8r-a-warnings-sink.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None new.** Both questions `0066` decision 5 left open are settled below |

Every line number here was derived at `eac9b53`. **Re-derive before relying on one.**

## The gap

`resolve_references` returns a `list[ParserWarning]` and its own docstring names where they
go — *"Warnings are **returned**, not persisted: the ingest caller appends them exactly
once, after this function returns (`0024` Q3 — the sink is P1-F's `append_warnings`
call)"* (`builder.py:299-300`). **P1-F never wired it.**

| check | result |
|---|---|
| `grep -rn '\.append_warnings(' backend/app/` | **exit 1, empty output** — the call does not exist |
| `GraphStore.append_warnings` | `store.py:956`, public, returns `int` |
| its only callers | `backend/tests/graph/test_builder.py` |
| `resolve_references` callers in `backend/app/` | exactly one — `project_walk.py:185` |

`_persist` (`project_walk.py:163-193`) binds the list and returns `len(warnings)` at `:191`.
The count reaches `IngestSummary.warnings`; **the warnings themselves are dropped on the
floor.**

Measured on the operator's real project (`P8-A`, `m2-p8a-real-project-measurement.txt`):
**299** resolver warnings produced, **0** rows in `ingest_warnings`. Per
`resolve_references`' contract an ambiguous reference produces **no edge** — so the real
graph is missing those edges *and* every record of which they were.

## The fix

One statement, at `project_walk.py:191`, immediately above `return len(warnings)`, inside
the `try` while the writer is still open:

```python
        store.append_warnings(warnings)
        return len(warnings)
```

**The call site is already correct** and needs no restructuring. `append_warnings`' own
contract (`store.py:966-970`) demands it be invoked *"exactly once per ingest, strictly
after `index_file` has run for every file its warnings name, or phase 1's delete silently
erases them"*. `_persist` satisfies both clauses as written: the `index_file` loop at
`:183-184` completes before `resolve_references` at `:185`, and `_persist` is the only
caller of `resolve_references` in `backend/app/`. The writer is opened at `:174` and closed
in `finally` at `:192-193`, so the new call is inside an open writer connection —
`append_warnings` calls `_require_writer()` and would raise otherwise.

The flooding pinned by `test_dependents_pass_appends_no_warnings_for_unchanged_files`
(`test_builder.py:444`) **does not arise here.** That test pins the *dependents pass*
emitting no warnings, which is upstream of this call and untouched.

## Question 1 — is persisting the whole fix? **Settled: yes for this block. Surfacing is deferred.**

`0066` decision 5 left this open because surfacing *which* references were ambiguous **adds
a public contract**. Derived this session:

- **No HTTP route touches `ingest_warnings`.** `grep -rn "warnings" backend/app/routes/*.py`
  returns **empty**.
- **The count does not reach HTTP either.** `ingest_task` returns `summary.project_dir`
  (`routes/ingest.py:90`), and the job envelope carries a single string slot,
  `JobModel.result_ref` (`jobs.py:55`). `IngestSummary` says of itself *"Not a wire type and
  not persisted."*
- **`GraphStore` has no public reader for `ingest_warnings`** — only `append_warnings`
  (`:956`) and the private `_execute_warning_inserts` (`:679`).

So the table is the only place these warnings can go without touching a frozen envelope.
**Persist only.** The other half — a route, a store reader, a count in the job envelope, a
UI pane — adds a public contract, which `run-block` §5 and `0020` Decision 6 send to a
decision record. **A session concluding surfacing is required halts and takes that record.
It does not add a route.**

Surfacing was **considered and deferred**, on the record, for three reasons:

1. The persist half is not speculative. It is the contract two docstrings already state,
   and the code today violates its own documented design.
2. `append_warnings`' docstring: *"acceptance criteria 2 and 6 are proven by querying these
   rows."* Without the call those criteria are **unprovable on a real ingest** — the rows
   do not exist.
3. Surfacing needs a shape decision nobody has taken, and the envelope it would most
   naturally use is frozen.

**State plainly in the evidence what this block does not do:** after it, an engineer still
cannot *see* the 299. It stops them being destroyed. That is the whole claim.

## Question 2 — what proves it? **Settled: a new committed corpus. Not a `.gitattributes` question.**

**Measured this session, not inherited from the row.** `ingest_project` over
`testdata/project/PlantLine`: `files_collected 45, files_indexed 45, warnings 0,
ingest_warnings rows 0`. **The shipped corpus cannot demonstrate the fix** — a passing test
against it is indistinguishable from the bug.

**The fixture:**

- **Form: TwinCAT XML containers.** `collect_source_files` accepts `.TcPOU` / `.TcDUT` /
  `.TcGVL` **only** (`project_walk.py:47`), which is why `testdata/st/Sample.st` is never
  collected. A bare `.st` file will not work.
- **Shape:** the by-design rung-2 collision already pinned at unit level by
  `test_ambiguous_reference_emits_no_edge_and_warns_with_count` (`test_builder.py:412`) —
  two nodes whose names normalize to one key (`Motor_Speed` / `motorspeed`), and a
  reference to that key from a second file. Reproduce that in containers.
- **Location: a new sibling directory under `testdata/`.** **Not** inside
  `testdata/project/PlantLine` — that is `P8-A`'s measured baseline and `_corpus_count()`
  derives from it at run time. **Not** inside `testdata/st` — several route tests resolve
  that project by name. Confirm first-hand that no test walks `testdata/` as a whole
  before committing it.
- **`.gitattributes`: no rule, and this is not `P8-D`'s question.** The assertion is a
  *count* of `(file, code)` rows, and both the count and `span.start_line` are invariant
  under CRLF↔LF normalization. Only a **byte**-pinned assertion — `P8-D`'s deliberately
  non-UTF-8 container, or a recorded SHA — needs a `-text` rule. **Do not inherit `P8-D`'s
  answer; this brief gives its own.**

**The test:**

- **Home:** `backend/tests/test_ingest_route.py`, beside the existing walker pins
  (`:259`, `:287`). There is no `test_project_walk.py` and this block does not create one.
- It drives **`ingest_project`**, not the builder helper, and reads rows back **directly** —
  `sqlite3.connect(store.db_path)` inside `contextlib.closing`, the shape `warning_rows`
  already uses (`test_builder.py:198-206`). `with conn` manages the transaction, **not**
  closure; on Windows the leaked handle breaks `TemporaryDirectory` teardown.
- **Red first.** The test must be *seen failing* against the unpatched `_persist`, and that
  failure captured into the evidence. A test written after the fix cannot show the bug was
  ever there.
- **Assert both halves:** `summary.warnings == N` **and** that `ingest_warnings` holds N
  rows with the expected `(file, code)`. The count alone passes today, against the bug.

## No new public method on `store.py`

The `W5-F` guard. `append_warnings` already exists and is public; the test reads rows
directly. **This brief names no new `store.py` identifier, and the executing session may
not add one.** If it concludes a public reader is required, it halts.

## The test helper that looks like the seam — considered, left alone

`test_builder.py:162-180` defines `ingest()`, documented as *"the seam P1-F's ingest caller
will wire; tests drive it directly."* It is a parallel implementation of `_persist` and it
**also** lacks the `append_warnings` call. **Leave it.** It exists to exercise
`resolve_references`' return value, which remains the contract, and the builder tests
depend on its current behaviour. Named here only because a session grepping for the seam
will find it and be tempted.

## A behaviour change worth naming

`append_warnings` raises `GraphIntegrityError` / `GraphOperationalError` on a write failure
and `_persist` does not catch them — so **an ingest that previously succeeded can now fail**
if the warning write fails. **Let it propagate.** `index_file` and `upsert_edges` already
do, and swallowing it would recreate the exact silent drop this block exists to remove.
Do not wrap the new call in `try/except`.

## Exit criteria

1. `grep -rn '\.append_warnings(' backend/app/` **finds the call** — the inverse of the
   exit-1 that opened the row. Record the exit code **before and after**.
2. The new test is captured **failing** against unpatched `_persist`, then passing.
3. Rows are asserted by reading `ingest_warnings` back, not by the count alone.
4. `testdata/project/PlantLine` still yields **0** warnings and **0** rows — proof the
   fixture did not leak into the measured baseline.
5. Preflight exits 0. The row is ticked by `close-block.ps1`, never by hand.
6. `proof:` is set **by hand and last**, and the turn is **not** ended between setting it
   and the tick — that window is reverse-drift.

## Halt conditions

- Any conclusion that **surfacing** is required → halt and take a record. Do not add a
  route, a store reader, or a UI element.
- Any new public method on `store.py` → halt (`W5-F`).
- Any need to change `IngestSummary`, `JobModel` or `routes/ingest.py` → frozen envelope,
  halt.
- If the fixture cannot be made to warn without editing `PlantLine` → halt and say so. Do
  not edit the measured baseline.
- **No fan-out.** `/do`, `/make-plan`, `/pathfinder` and workflows may not write
  `backend/app/graph/**`. Preflight passes either way, so that failure is silent by
  construction.

## Out of scope — named and left

- Surfacing the warnings anywhere a user can see them. Deferred above; needs a record.
- `DEF-52` and the token budget — that is `P8R-B`.
- `DEF-50`, the missing `limit` on `app.js`'s two `/graph/query` calls — folded into
  `P8-C` by `0066` decision 6.
- The `ingest()` test helper's divergence, above.
- `P8-B`'s three senses of *project*. It edits `project_walk.py:207`, this row edits
  `:191`; either order rebases cleanly, and `dep:P8R-A` sequences them because both are
  lane `L1`.
