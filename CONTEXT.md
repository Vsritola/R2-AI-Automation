# CONTEXT.md — the product's nouns

The ubiquitous language of the thing being built: what a *project*, a *container*, a
*node*, an *edge*, a *span* actually are in this codebase. Written because three of these
words carry more than one meaning and nothing in the repository said so.

**This file is product nouns only.** The *process* vocabulary — Block, Wave, Lane, DEF-nn,
RC-1…RC-4, the ledger, evidence file, decision record, preflight, CI, frozen contract,
hook, subagent — lives in `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §10.4 and is **not
restated here**. A third overlapping glossary is the failure mode; `CLAUDE.md` already
forbids duplicating `START_HERE.md` for the same reason.

Every entry cites its site **by symbol**, not by line number alone — line numbers move
between sessions, and `0061` records three deliberately-wrong `project_walk.py:46`
citations elsewhere that must not be "fixed".

Authority for this file: decision `0065` (documentation half) and `0067` (the field names
were considered and left alone). Block `P8-B`.

---

## project — three different things wear this name

This is the entry the file exists for. A value produced under one sense and consumed under
another **fails silently**: the request succeeds and returns nothing.

| # | sense | set by | value on the bundled corpus |
|---|---|---|---|
| 1 | **source directory** — the folder the engineer pointed at | `ingest_project()`, `project = project_dir.name` (`backend/app/graph/project_walk.py`) | `PlantLine` |
| 2 | **workspace project** — the product's own copy of it | `ProjectImport.Copy` / `ProjectImport.ListProjects` (`frontend/AutomationAI/MainWindow.xaml.cs`), `0058` decision 3 | `<workspace>\projects\PlantLine` |
| 3 | **PLC project** — what the parser stamped on every node | `_derive_project()` (`backend/app/parsers/st_parser.py`): nearest `*.plcproj` ancestor, else nearest `*.tsproj`, else a fallback (`0012`, `0076` decision 5) | `PlantLine_PLC` |

**When no project file is found anywhere above a file, sense 3 falls back to the root of
the directory being ingested — one name for the whole tree — and the parser says so, once
per file, through `WARN_PROJECT_NOT_DERIVED`** (`0076` decisions 5 and 6; readable at
`GET /ingest/{project}/findings`). Before `P9-H2` the fallback was the file's *immediate
parent folder*, and because **Add project** withheld the two project files from the
workspace copy, that fallback fired for every file in the shipped product: one solution
reported as many PLC projects as it had container-holding subdirectories (`DEF-57`). A
parser constructed without a root — every construction outside `project_walk.py`, tests
included — still falls back to the parent folder, and still warns.

### Which sense each surface speaks

- **Sense 1 is what the product hands back.** `IngestSummary.project` (`project_walk.py`)
  carries it, and `GraphStore._execute_file_row_upsert` writes it into the **`files`
  table's `project` column**.
- **Sense 3 is what every query filters on.** `GraphNode.project` carries it;
  `GraphQuery.projects` (`backend/app/graph/store.py`) matches against it, and so, through
  it, do `GenerateRequest.project` (`backend/app/routes/generate.py`) →
  `select_context_sources` (`backend/app/context/sources.py`), and `apply.py`'s container
  enumeration.
- **`build_file(result, project)` and `GraphStore.index_file(result, project)` both
  receive sense 1 and stamp no node with it.** `build_file` discards it outright
  (`del project`, kept for signature parity per `0016` Q1); `index_file` passes it only to
  the `files` row. The node rows already carry sense 3 from the parser.

So **one ingest writes both senses into the same database, in different tables.**

### The consequence, measured

Re-derived this session against `testdata/project/PlantLine` by reading the rows back —
not by trusting a count:

```
IngestSummary.project           = 'PlantLine'        (sense 1)
DISTINCT files.project  (45)    = ['PlantLine']      (sense 1)
DISTINCT nodes.project  (95)    = ['PlantLine_PLC']  (sense 3)

query(projects=('PlantLine',))      ->  0 nodes,  0 containers
query(projects=('PlantLine_PLC',))  -> 95 nodes, 45 containers
```

**A caller who passes back the value the product just handed them gets zero.** Nothing
errors: the generation answers, and the diff resolves against a project holding no
indexed containers. This shipped that way at `P3-C` and nothing in the repository could
have caught it — it is `PROGRESS.md` candidate [22].

`resolve_references` (`backend/app/graph/builder.py`) is the one place that already
guarded against this, by deriving its project scope from the nodes being resolved rather
than accepting a parameter. Its docstring names the same trap.

### The field names were not changed

Renaming to `source_directory` / `workspace_project` / `plc_project` breaks a frozen HTTP
envelope. It was considered and declined in `0067`; that record carries the reasoning and
the conditions under which it should be revisited. **Do not rediscover this as a new
question.**

Note also that the sense-3 *value* is folded into `derive_node_id` (`models.py`). Changing
which value is stamped — as opposed to renaming a field — invalidates every stored node
id and is a migration, not an edit.

---

## container vs file

- A **container** is one `.TcPOU`, `.TcDUT`, or `.TcGVL` — a TwinCAT **XML wrapper** whose
  `<Declaration>` and `<Implementation>` elements hold the Structured Text. The three
  suffixes are `SOURCE_SUFFIXES` in `project_walk.py`. `collect_source_files()` walks for
  the endings `backend/app/parsers/registry.py` registers, which since `P17-D` include
  endings that are not containers: `.csv`, the InTouch tag list (`P17-D`); `.vbi` and
  `.vi`, QuickScripts (`P17-D2`); `.sql` (`P17-E`); the seven C++ endings `.cpp`,
  `.cc`, `.cxx`, `.hpp`, `.hh`, `.hxx` and `.h`, plain C headers included (`P17-F`);
  and `.cs`, the C# sources (`P17-G`).
- **File** is the storage key: a repository-relative, separator-normalized path
  (`normalize_file_path`), one row in the `files` table, one `file`-kind node.

In v1.0 they are one-to-one, so the words get used interchangeably. They are not the same
idea: the container is the *format* the bytes are in, which is why apply writes back into
XML rather than over a text file, and why a span must be resolved through the line map
before anyone can point at a line.

## POU, GVL, DUT

What the TwinCAT container types hold, and what the parser makes of each:

- **POU** — Program Organization Unit; a `PROGRAM`, `FUNCTION_BLOCK`, or `FUNCTION`. In a
  `.TcPOU`. `_TOP_LEVEL_UNIT_RE` matches the keyword; `PROGRAM` and `FUNCTION_BLOCK`
  become node kind `pou`, `FUNCTION` becomes `function`, and a `METHOD` inside one becomes
  `method`.
- **GVL** — Global Variable List; a `.TcGVL`. Declaration only, no body — `line_map.py`
  notes a `.TcGVL` may carry a `<Declaration>` alone.
- **DUT** — Data Unit Type; a `.TcDUT` holding a `TYPE` (struct, enum, alias). `TYPE`
  becomes node kind `class`.

## node and edge — and which kinds v1.0 actually produces

A **node** is one addressable thing in the code; an **edge** is one relationship between
two. Both are declared in `backend/app/graph/models.py` and mirrored by the JSON schemas.

**The declared set is wider than the produced set.** Re-derived this session two ways —
a static search for every `NodeKind.` / `EdgeKind.` reference under `backend/app/`, and an
actual ingest of `testdata/project/PlantLine` with the kind columns counted:

| edge kind | producer | on the bundled corpus |
|---|---|---|
| `calls` | yes — `builder.py` harvest map | 56 |
| `declares` | yes — `st_parser.py` | 50 |
| `writes` | yes — `builder.py` harvest map | 6 |
| `reads` | **yes** — `builder.py` harvest map | **0** |
| `sql_touches` | **none** | 0 |
| `tag_bind` | **none** | 0 |
| `network_exchange` | **none** | 0 |

| node kind | producer | on the bundled corpus |
|---|---|---|
| `file` | yes — `_file_node()` | 45 |
| `pou` | yes | 27 |
| `method` | yes | 10 |
| `class` | yes | 8 |
| `function` | yes | 5 |
| `script`, `hmi_tag`, `db_table`, `db_column`, `db_routine` | **none** | 0 |

**Read the two columns separately.** `reads` is the entry that shows why: it *has* a
producer and still counted 0, because this corpus does not exercise it. That is not the
same condition as `sql_touches`, `tag_bind` and `network_exchange`, which have an enum
member, a JSON-schema clause, a model validator and a partial index and **no code
anywhere that constructs one**. The only references to those three under `backend/app/`
are their own enum members and the `network_exchange` validator in `models.py`;
`builder.py` says so outright — *"`tag_bind` has no harvest key in W5"*.

So: **4 of 7 edge kinds and 5 of 10 node kinds have a producer.** Likewise **1 of 4
domains** — every producer stamps `Domain.PLC`; the one other `Domain.` reference is the
case-folding set in `models.py`, not a producer. A tester reading the contract will expect
the rest to work. They are contract surface for the cut cross-domain parsers (`W6-A`,
`W6-C`), not features.

## identity ladder and alias

The **identity ladder** is how a reference in one file is matched to the node it names —
three rungs, tried in order, in `backend/app/graph/identity.py` (`Rung`), frozen by
`0016` Q9:

1. **exact** — the qualified name matches;
2. **normalized** — the folded/normalized form matches, at a lower confidence;
3. **alias** — a user-maintained mapping matches.

Descending past a rung that came back **ambiguous** is forbidden, and an ambiguous
reference **produces no edge** — it produces a `WARN_REFERENCE_AMBIGUOUS` warning instead,
persisted to `ingest_warnings` (wired at `P8R-A`, `DEF-51`).

An **alias** is the third rung's entry: a row in the `aliases` table binding a name the
engineer knows to a node id. User-maintained, which is what makes it the last rung rather
than the first.

## span and line map

- A **span** is a source range — `Span` in `models.py`. **Always in original source-file
  coordinates**, never in the coordinates of the unwrapped ST.
- The **line map** (`backend/app/parsers/line_map.py`) is what makes that true: it anchors
  each extracted `<Declaration>` / `<Implementation>` block by byte range back to its
  position in the container as TwinCAT XAE shows it, and records the observed line ending.

A span is resolved **through** the line map before a node is constructed, never patched
afterwards. `LineMapResolutionError` is raised rather than clamping to the nearest line,
because a clamped resolve is a wrong jump target that looks like a working feature. This
seam is `DEF-23`'s.

## workspace vs data directory

Two per-user directories, deliberate **siblings**, not nested (`0058` decision 2):

- **workspace** — `%LOCALAPPDATA%\AutomationAI\workspace`. The backend's working
  directory. `AUTOMATIONAI_PROJECTS_DIR` points at `<workspace>\projects`, and an imported
  project is **copied** to `<workspace>\projects\<name>` (sense 2 above). This is where an
  applied change lands — not in the engineer's original folder.
- **data directory** — `%LOCALAPPDATA%\AutomationAI\data`, via `resolve_data_dir()`
  (`backend/app/jobs.py`). Runtime state: the graph database and the jobs database.

Kept apart so mutable state stays out of the hash-manifested, read-only install payload —
writing into that payload breaks its SHA-256 manifest the moment the app is used.
