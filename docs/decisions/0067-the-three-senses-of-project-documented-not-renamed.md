# 0067 — the three senses of "project": documented, and deliberately not renamed

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the operator, at block `P8-B`'s `run-block` §1.2 open gate. The fork was
  put in plain language with costs and a recommendation, exactly as `P8-B`'s brief
  requires ("**The fork the operator must decide — do not choose it in flight**"). Three
  options were offered — fix the wording only, rename the three fields, or do the wording
  now and leave the rename formally undecided. The operator chose **the first, the
  recommended one**: *"Wording only"*.
- **Helpers:** solo. **Not counted as a further consecutive decline** — the system prompt
  independently forbade agent and workflow use, and lane `L1` forbids write fan-out
  regardless, so the delegation question was never put. Same non-increment `0063`–`0066`
  and `P8R-A` recorded.
- **Arises from:** `PROGRESS.md` candidate [22]; block `P8-B`, authorised by `0065`.
- **Touches:** `0012` (the parser's project derivation), `0016` Q1 (the
  `build_file`/`index_file` signature pair), `0058` decision 3 (the workspace copy),
  `0020` Decision 6 and `run-block` §5 (frozen surfaces halt), `CONTEXT.md` (new at this
  block).

## Context

"Project" names **three different things** in this product, and until this block nothing
in the repository said so.

| # | sense | set by | on the bundled corpus |
|---|---|---|---|
| 1 | source directory | `ingest_project()`, `project = project_dir.name` | `PlantLine` |
| 2 | workspace project | `ProjectImport.Copy` (`frontend/**`), `0058` decision 3 | `<workspace>\projects\PlantLine` |
| 3 | PLC project | `_derive_project()` (`st_parser.py`), `0012` | `PlantLine_PLC` |

Sense 1 is what the product **hands back** (`IngestSummary.project`). Sense 3 is what
every query **filters on** (`GraphNode.project`, via `GraphQuery.projects`,
`GenerateRequest.project` and `apply.py`'s container enumeration).

### The measurement

Re-derived at this record's authoring by ingesting `testdata/project/PlantLine` into a
temporary store and **reading the rows back** — the count alone does not show it:

```
IngestSummary.project           = 'PlantLine'        (sense 1)
DISTINCT files.project  (45)    = ['PlantLine']      (sense 1)
DISTINCT nodes.project  (95)    = ['PlantLine_PLC']  (sense 3)

query(projects=('PlantLine',))      ->  0 nodes,  0 containers
query(projects=('PlantLine_PLC',))  -> 95 nodes, 45 containers
```

**One ingest writes both senses into the same database, in different tables.**
`_execute_file_row_upsert` keys the `files` row with sense 1; the node rows already carry
sense 3 from the parser. `build_file(result, project)` discards its `project` argument
outright (`del project`, kept for signature parity per `0016` Q1) and `index_file` passes
it only to the `files` row — so the sense-1 value is threaded through both and stamps no
node.

A caller who passes back the value the product just handed them gets **zero nodes and no
error**: the generation answers, and the diff resolves against a project holding no
indexed containers. It shipped that way at `P3-C`.

## Decision 1 — the three senses are documented in `CONTEXT.md`, which now exists

`CONTEXT.md` is created at the repository root, carrying **product nouns only** and
pointing at `V1_SLICE_MASTER_PLAN.md` §10.4 for process terms without restating any of
its fourteen. It had **never existed** (`git log --all -- CONTEXT.md` returned 0 commits)
while `docs/agents/domain.md:5` already asserted that it did.

Each of the three senses is named there and cited **by symbol**, and the two
backend-writable setting sites carry a comment pointing at it (`ingest_project`,
`_derive_project`, plus `resolve_projects_root` for the workspace sense).

## Decision 2 — the field names are NOT changed. Considered and declined.

Renaming to `source_directory` / `workspace_project` / `plc_project` was considered in
full and is **declined**.

**Why it is attractive:** it removes the trap at its source rather than documenting it.
A name that says which sense it carries cannot be confused for another sense, and no
amount of glossary reaches a caller who never reads one.

**Why it is declined:**

1. **It breaks a frozen HTTP envelope.** `IngestSummary`, `GraphQuery`, `GenerateRequest`
   and the diff and apply routes are surfaces others already build against. `CLAUDE.md`'s
   halt rule and `run-block` §5 place that outside `V1_SLICE_MASTER_PLAN.md` §6.4's
   in-flight latitude **however reversible the change looks** (`0020` Decision 6).
2. **`0065` authorises the documentation half only.** The rename would need its own
   authorising record and every consumer moved in the same block.
3. **The renaming does not by itself fix anything.** The defect is that sense 1 is handed
   back where sense 3 is expected. Renaming the *fields* makes that mismatch legible; it
   does not make the handed-back value usable. The fix that would — returning sense 3 in
   the ingest summary, or returning both — is a **behaviour** change to a frozen envelope,
   strictly larger than the rename and not authorised here either.

**This is a declination, not a deferral.** It is recorded so a later session does not
rediscover the fork as new.

### What would justify revisiting it

Any one of: a decision record authorising an envelope break for v1.1; a real user
reporting the zero-result symptom; or the ingest summary being changed for another reason
anyway, at which point the rename rides along at near-zero marginal cost.

### One thing a future session must not confuse with the rename

The sense-3 **value** is folded into `derive_node_id` (`models.py`). Renaming a *field*
leaves node ids untouched. Changing *which value is stamped* invalidates every stored node
id and is a migration, not an edit. The two are separate questions and only the first was
put at this gate.

## Decision 3 — the declared-versus-produced gap is stated, not closed

`CONTEXT.md` records which node and edge kinds v1.0 actually produces, re-derived this
session two ways (a static search for every `NodeKind.` / `EdgeKind.` reference under
`backend/app/`, and an actual ingest with the kind columns counted):

- **4 of 7 edge kinds** have a producer: `calls`, `declares`, `reads`, `writes`.
  `sql_touches`, `tag_bind` and `network_exchange` have an enum member, a JSON-schema
  clause, a model validator and a partial index and **no constructor anywhere**.
- **5 of 10 node kinds** have a producer: `file`, `pou`, `function`, `class`, `method`.
  `script`, `hmi_tag`, `db_table`, `db_column`, `db_routine` do not.
- **1 of 4 domains** is produced: every producer stamps `Domain.PLC`.

`reads` is recorded as the case that separates the two questions: it **has** a producer
and still counted **0** on the bundled corpus, which is not the same condition as the
three that have none. A glossary that blurred those two would be worse than none.

**This record does not disposition the unproduced kinds** — that is `P8-E`'s clause (2),
and nothing here discharges it.

## What this record does not do

- It does not discharge `DEF-38`, the data-directory retention policy (`0038` decision 4),
  `0064` decisions 4 and 5, `DEF-49`, `DEF-47` or `DEF-37`.
- It does not touch `frontend/**`, which is frozen for the slice (`0018`). Sense 2's
  setting site therefore carries **no comment**; it is documented in `CONTEXT.md` and
  cited by symbol instead. Stated as a limitation rather than left to be discovered.
- It does not change any behaviour. No wire field, no value, no query result moves.
