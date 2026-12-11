# Block

**`P8-B` — `CONTEXT.md`, and the three senses of "project".** Adopted 2026-08-19 by
`0065` at the board-exhausted gate following `P7R-D`.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 8 |
| Lane | **`L1` — `backend/app/graph/**` is strictly serial, one writer, ever** |
| Dep | — (derivable from the code; needs no corpus) |
| Proof | `ev:m2-p8b-context-and-project-senses.txt` — row ships `proof:-`; set the pointer by hand before the close |
| Record | **`0065` authorises the documentation half only.** The rename half needs its own record — see below |

## The defect

"Project" carries **three live meanings** in this product, and nothing in the repository
distinguishes them.

| sense | set at | value on the bundled corpus |
|---|---|---|
| the folder the engineer points at | the picker | *(whatever was chosen)* |
| the **workspace copy** | `frontend/AutomationAI/MainWindow.xaml.cs`, `0058` §3 | `<workspace>\projects\<name>` |
| the **PLC project the parser stamped** | `GraphNode.project` | `PlantLine_PLC` |

`backend/app/graph/project_walk.py:207` sets `IngestSummary.project` from the **first**
sense — the literal line is `project = project_dir.name`. But `GraphQuery.projects`,
`GenerateRequest.project`, and through them the diff and apply routes, all filter on the
**third**.

**The consequence is the reason this is tier 1.** A caller who takes the value the
product just handed them and passes it back gets a request that **succeeds and is then
permanently unusable**: the generation answers, and the diff resolves against a project
holding no indexed containers. Nothing errors. This is `PROGRESS.md` candidate [22]; it
shipped that way for one block at `P3-C` and **nothing in the repository could have
caught it**.

Re-derive all three sites before touching anything — line numbers move, and `0061`
records three `project_walk.py:46` citations that are wrong on purpose and must not be
"fixed".

## The fork the operator must decide — do not choose it in flight

- **(a) Documentation only.** Name the three senses in `CONTEXT.md`, add a comment at each
  of the three sites, change no field name. Cheap, no envelope change, no migration. The
  trap still exists for anyone who does not read the file.
- **(b) Rename the fields** — `source_directory` / `workspace_project` / `plc_project` or
  similar. Removes the trap at its source. **Breaks a frozen HTTP envelope**, so it needs
  its own decision record to authorise, and every consumer moves in the same block.

**`0065` authorises (a) only.** Option (b) touches a frozen envelope, which
`CLAUDE.md`'s halt rule and `run-block` §5 place outside `V1_SLICE_MASTER_PLAN.md`
§6.4's in-flight latitude **however reversible the change looks** (`0020` Decision 6).
A block that decides to rename must halt first and take the record.

## `CONTEXT.md` — the other half, and why the two belong together

Writing the glossary is **how you decide** what, if anything, to rename. Do it first.

- **It has never existed.** `git log --all --oneline -- CONTEXT.md` returns **0 commits**
  (derived 2026-08-19).
- **A glossary already exists and is the wrong one.** `V1_SLICE_MASTER_PLAN.md` §10.4 —
  *"fourteen terms, for an automation engineer"* — and **all fourteen are process terms**
  (Block, Wave, Lane, S1/S2/S3, DEF-nn, RC-1…RC-4, ledger, evidence file, ADR, preflight,
  CI, frozen contract, hook, subagent). **Not one is a product noun.** Two are already
  stale: `S1/S2/S3` and `Wave` were retired with the stage machine by `0020`.
- **Skills already point at the missing file.** `docs/agents/domain.md:5` asserts *"This
  repo is single-context: one `CONTEXT.md` at the root"*, and `/wait-what` instructs an
  agent to use the project's ubiquitous language. The convention exists; the file does not.

**Contents — product nouns only:**

- the three senses of *project*, above all;
- *container* vs *file* — `.TcPOU` / `.TcDUT` / `.TcGVL` are XML wrappers holding ST;
- *POU*, *GVL*, *DUT*;
- *node* and *edge*, **with which kinds v1.0 actually produces**: 4 edge kinds of the 7
  declared. `sql_touches`, `tag_bind` and `network_exchange` have an enum
  (`backend/app/graph/models.py`), a JSON-schema clause, a validator and a partial index —
  and **no producer**. The only mentions outside the model and schema files are four
  comments, one of which (`builder.py:66`) says so outright: *"`tag_bind` has no harvest
  key in W5"*;
- *identity ladder* and *alias*;
- *span* / *line map* — `DEF-23`'s seam;
- *workspace* vs *data directory*.

**It must point at §10.4 for process terms and duplicate none of them.** `CLAUDE.md`
already forbids duplication with `START_HERE.md`; a third overlapping document is the
failure mode to avoid, and a glossary with no forcing function is precisely how
`S1/S2/S3` went stale.

## Exit criteria

1. `CONTEXT.md` exists at the repository root, carries product nouns only, and points at
   `V1_SLICE_MASTER_PLAN.md` §10.4 for process terms without restating any of them.
2. The three senses of "project" are named, each with its setting site cited by symbol
   (not by line number alone), and each site carries a comment pointing at `CONTEXT.md`.
3. The edge-kind and node-kind entries state **which kinds v1.0 actually produces**, with
   the producer-absence re-derived this session and its result recorded.
4. If the operator chose (b), a decision record authorises it and every consumer moved in
   this same block. If (a), the record says the rename was considered and declined, so a
   later session does not rediscover the fork as new.
5. Preflight exits 0; the row is ticked by `close-block.ps1`, not by hand.

## Halt conditions

- **Any rename of a field on a frozen envelope**, absent a record authorising it.
- **Any new public method on `backend/app/graph/store.py`** unless this brief names the
  identifier — the `W5-F` guard, `run-block` §5.
- **No skill or subagent fan-out may write `backend/app/graph/**`.** `/do`,
  `/pathfinder` and workflow fan-outs parallelise by design and know nothing about the
  serial lane, and preflight passes either way, so the failure is silent by construction.
  Reads may fan out; writes may not.

## Out of scope — named and left

- `DEF-38`, `0064` decisions 4 and 5, `DEF-47`, the retention policy (`0038` decision 4).
- Renaming anything under `frontend/**`, which is frozen for the slice.
