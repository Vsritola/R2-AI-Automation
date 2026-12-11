# 0027 — W7-A: wiring `/ingest` and the graph reads, and the error half

- **Status:** Accepted
- **Date:** 2026-08-13
- **Block:** P1-F (lane `L1`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-13, at this block's B1 operator gate. Six questions,
  asked **one at a time**, six separate answers, recorded verbatim in
  `docs/verification/evidence/m2-criterion-1-ingest.txt` §B1. The first framing of the
  question set was **rejected by the operator** as unintelligible to a reader who guides
  this codebase rather than writes it; every question was re-asked in plain language with
  its costs stated before any answer was taken. The answers recorded here are therefore
  answers to the second, plain-language framing. This is recorded because
  `V1_SLICE_MASTER_PLAN.md` §11.4 makes these decisions human-gated precisely so the
  model does not grant itself the answer, and an answer to a question the operator could
  not parse would defeat that.
- **Scope:** `docs/decisions/` (this file only), `contracts/openapi.json`,
  `contracts/schemas/`, `backend/app/**` (lane `L1` plus `errors.py`, `main.py` and three
  route modules), and `backend/tests/`. `frontend/**` untouched (`0018`).
- **Amends:** `0026-http-envelope-freeze.md` decisions **1** and **8**. `0026` is **not**
  back-edited — the house convention `0024`, `0025` and `0026` itself all followed.
- **Discharges:** `0026` decision 8's error half, which named `P1-F` as its owner; and
  `0010` §13's `GraphResult.truncated` requirement, which `0026` decision 1 had
  inadvertently frozen out.
- **Related:** `0010` §13 line 268 and `0015` Q10 (the two records `0026` collided with),
  `0007` (why the queue sits behind `create_job_async`), `0015` Q12 (the store-boundary
  absolute-path refusal this record extends to the route boundary), `0017` (the ProcMon
  replacement obligation this record's decision 5 gives teeth), `0019` (why this block
  pushes nothing), `0023`/`DEF-29` (the failure shape: a control that exists in a document
  and not in the machine).

## Context

`P1-F` is the first block to give an HTTP surface real behaviour. Everything before it
built engine parts — parser, builder, store, executor — and wired none of them to a route.
Three of the six questions below existed because of that: a contract frozen against stubs
is only tested against stubs, and the moment a real implementation is put behind it the
disagreements surface all at once.

Two of the six were **not** in the block's brief. Question 6 was found at this block's B0
re-derivation. So was a factual error in the brief itself, recorded here because a pin was
about to be built on it:

> The brief's fact 10 states the corpus is `testdata/project/PlantLine`, **35** `.TcPOU`
> files, citing `find testdata -name "*.TcPOU" | wc -l` = 35. The command is real; the
> inference is not. `find testdata` walks the whole `testdata/` tree. The project holds
> **32** `.TcPOU`, **8** `.TcDUT` and **5** `.TcGVL` — 45 source files. The three extra
> `.TcPOU` are `testdata/malformed/Truncated.TcPOU`, `testdata/st/FB_Pump.TcPOU` and
> `testdata/st/Pragmas_DirectAddress.TcPOU`. Written as the brief specified, the walker's
> count pin would have asserted 35 and failed — or been "fixed" by pointing the walker at
> all of `testdata/`, deliberately-malformed fixture included.

Facts 1–9, 11 and 12 of the brief re-derived clean, line numbers included.

## Decision 1 — `GraphResult.truncated` is on the wire, and it is required

**Decision.** `contracts/schemas/GraphResult.schema.json` gains a `truncated` boolean in
`properties` **and** in `required`. Every graph read response therefore states whether its
list was capped.

**Reason.** Three frozen records disagreed and the disagreement was unpinned.
`0010` §13 line 268: "`GraphResult.truncated` makes a capped answer visibly partial. An
untyped query surface is how W7 would end up inventing the contract this freeze exists to
prevent." `0015`'s Q10 amendment (lines 289–303) binds `limit + 1`, sets `truncated` from
whether the extra row materialised, and calls it "an honest-partial-answer requirement
(§5 preview discipline)". `0026` decision 1 froze the wire schema with `nodes`/`edges`
only and `additionalProperties: false`. `store.GraphResult` (`store.py:157-168`) emits
`truncated` under `extra="forbid"`. Returning a real store result therefore emitted a body
the frozen schema rejected.

**Why it survived `0026`.** That record's scope line excluded `backend/app/**`; both graph
routes were stubs returning `{"nodes": [], "edges": []}`, which validates; and `0026`'s own
pin `non_empty_graph_result()` (`test_envelope_freeze.py:127-132`) **hand-builds** its
payload from `GraphNode`/`GraphEdge` dumps rather than constructing a `store.GraphResult`.
Nothing in 409 tests compared the model against the schema.

**Required rather than optional** was the operator's explicit choice over the weaker form.
An optional field cannot be relied on: absent, it is ambiguous between "the answer was
complete" and "the producer forgot", which is the same silent-wrong-answer failure the
field exists to prevent.

**This record explicitly authorises** adding `"truncated": False` to
`non_empty_graph_result()`. `0026`'s pins are frozen surface and the block brief marks
editing them a halt signal; that halt is discharged **here**, in a record, rather than by
a session quietly rewriting an assertion to make its own change pass.

**Pin — the one `0026` lacked.** A test that constructs a real `store.GraphResult`,
dumps it, and passes it through `graph_result_validator()`. Without it this collision can
silently re-open, which is precisely how it got here.

## Decision 2 — the missing `edges` on `/graph/query` is a wording defect, not a behaviour one

**Decision.** `GraphStore.query()` keeps returning `edges=[]`. The `edges` description in
`GraphResult.schema.json` is corrected to state that the field is populated by
`POST /graph/subgraph` and is always empty for `POST /graph/query`.

**Reason.** `store.py:1137-1141` returns `edges=[]` unconditionally; `store.py:1195`
returns real edges via `_fetch_edges_among`. The frozen schema described `edges` as "Edges
among the returned nodes; empty when the query matches nothing", which reads as a promise
the filter query never keeps. An empty array validates, so nothing failed — the defect is
that a `P1-G` developer building against the description would build a screen expecting
connections and receive none. Changing `query()` to populate edges was the alternative and
was declined: it alters shipped, tested behaviour in the strictly-serial lane, this block's
brief never named that work, and `subgraph` already answers the connection question.

**Consequence for this block's own exit criterion 3.** The brief requires "the two
previously-vacuous live tests assert against non-empty arrays". That is unachievable as
written for `/graph/query`'s `edges`. Restated: **non-empty `nodes` for both endpoints;
non-empty `edges` for `/graph/subgraph` only.** The `/graph/query` test additionally
asserts `edges == []` explicitly, so the emptiness is a pinned property rather than an
untested accident.

## Decision 3 — request bodies are typed, and the two graph shapes already existed

**Decision.** `POST /graph/query` takes `store.GraphQuery`; `POST /graph/subgraph` takes
`store.SubgraphRequest`; `POST /ingest` takes a new `IngestRequest`. All three gain a
`contracts/schemas/*.json` file and an `openapi.json` `requestBody` entry.

**Reason.** `0026`'s "Frozen and explicitly UNPINNED" paragraph named this as owed: all
five routes were `payload: dict` and "therefore constrained by nothing". Authoring fresh
public shapes for the two graph routes was considered and declined as duplication: the
existing models' own docstrings already declare their purpose — `store.py:121` "Filtered
node lookup — the shape behind `POST /graph/query`", `store.py:139` "Seeded traversal —
the shape behind `POST /graph/subgraph`". They were designed for this. Both are
`extra="forbid", frozen=True`, so an unknown key is rejected rather than ignored.

**The accepted cost, stated plainly:** the store's `Domain`, `NodeKind`, `EdgeKind` and
`TraversalDirection` enums and the two models' field sets are now **wire contract**. A
later block changing them changes a public surface and needs a record.

## Decision 4 — one process-wide graph store, reached through an accessor

**Decision.** A single `GraphStore` serves the process, reached via
`backend/app/graph/runtime.py`'s `get_graph_store()`. Reads keep using the store's own
per-read connection. The ingest task opens the writer connection when it starts and closes
it when it finishes.

**Reason.** The brief anticipated a hard question — an app-level store holding the database
file open would block `rebuild()`, since Windows refuses to unlink a file with a live
handle (`GraphRebuildBlockedError`, `store.py:248-253`). B0 showed the question is much
smaller than that: `query()` and `subgraph()` already wrap their work in
`_reader_connection()` (`store.py:1128`), a private connection opened and closed inside the
single read. **Only the writer is long-lived, and only for the duration of an ingest job.**
Nothing holds the file open between operations.

**Why an accessor module and not a module-level singleton in `store.py`.** `run-block`
§5 requires this block's brief to name any new public identifier added to
`backend/app/graph/store.py`, and it names none. Rather than halt over a variable, the
shared handle lives in a new module. `get_graph_store()` is also a FastAPI dependency, so
tests override it through `app.dependency_overrides` instead of needing a reset hook.

**Decided in flight** under `V1_SLICE_MASTER_PLAN.md` §6.4 (reversible, no public
contract), disclosed to the operator in the same message as Q4 with no objection: the
project walker lives in `backend/app/graph/project_walk.py`, and it collects `.TcPOU`,
`.TcDUT` and `.TcGVL`. Pin: a test asserting the collected count against the corpus's 45
files.

## Decision 5 — the route-boundary path guard: one configured root (SAFETY-CRITICAL)

**Decision.** An environment setting `AUTOMATIONAI_PROJECTS_DIR` names the single
directory under which ingestable projects live. `IngestRequest.project_path` is
**relative to that root**. The path is resolved and checked to be contained by the root
**before any file is read**; an absolute path, a `..` escape, a symlink escape, or an
unset root is refused with a `400` `ErrorEnvelope`. Ingest does not run at all until the
root is configured.

**Reason.** Path guards are on `run-block` §5's halt-and-record list however reversible
the edit looks, so this could not be decided in flight. `0015` Q12 already refuses a
non-repository-relative `source_file` inside `index_file`
(`AbsolutePathRejectedError`, `store.py:240-245`), but that guard protects the *rows*, not
the *filesystem*: a project root arriving over HTTP is necessarily absolute, and nothing
decided which absolute paths were legal.

**The implication that decided it**, surfaced to the operator before the answer was taken:
the server binds `127.0.0.1` and requires a token, so the realistic risk is not a remote
attacker. It is that ingested content becomes material the tool later feeds to an
**external LLM** through the context/generate path. A mistyped path or a UI defect that
aims ingest at a documents folder is therefore an off-machine disclosure, not merely wasted
indexing time. On a monitored corporate workstation — the environment `0017` descoped Bit9
for, not one that stopped existing — that is a real consequence.

**Bearing on a standing obligation.** `PROGRESS.md` carries `0017`'s owed replacement for
the ProcMon check: "a pytest asserting the backend writes nothing outside
`AUTOMATIONAI_DATA_DIR`". This block is the first to read a caller-supplied path off the
network. The containment guard is a precondition for that obligation being provable, and
this record does **not** discharge the obligation itself — see "Not decided here".

**Refusal is `400`, not `404`.** A `404` distinguishing "outside the root" from "does not
exist" would leak whether a path exists outside the permitted root. One refusal code, one
message.

**Constrained by decision 7 below**: the configured root must itself be inside the
backend's working directory. That constraint was not known when this question was put, and
is recorded separately rather than folded in silently.

## Decision 7 — the configured root must be inside the working directory (this slice only)

**Decision.** `AUTOMATIONAI_PROJECTS_DIR` must resolve to a directory contained by the
backend's current working directory. A root outside it is refused at ingest time with the
same `400` as a traversal escape. Supporting a project anywhere on the filesystem is
**explicitly deferred** and named below.

**Reason — a plan-versus-reality contradiction found during implementation, not in the
brief.** `StructuredTextParser.parse(path)` uses **one** `Path` for two different
purposes: it reads the bytes from it (`st_parser.py:808`) and it records
`source_file = path.as_posix()` (`st_parser.py:807`), which `derive_node_id` then folds
into **every node id**. `twincat_unwrap.unwrap(path)` does the same independently for
`line_map.container_file` (`twincat_unwrap.py:286`). Meanwhile
`_check_repository_relative` (`store.py:311-325`) refuses any `source_file` that is POSIX
absolute, drive-lettered, or contains a backslash at all.

Taken together: **a file can only be indexed if the path used to open it is already a
relative, forward-slash string** — which is true only when the file lies under the
process's working directory. A configured root at, say, `D:\Projects` would have every one
of its files refused. `git grep` over `backend/app` for `base_dir`, `relative_to`,
`project_root` and `root_dir` returns nothing: no mechanism separating read-location from
recorded identity exists anywhere in the application.

This is why it went unnoticed — every file the tool has ever parsed has lived inside the
repository, so the two purposes coincided and the coupling was invisible.

**The alternative was put to the operator and declined for this block.** An optional
"record it under this name" parameter on `parse()` and `unwrap()`, defaulting to today's
behaviour so no existing identity changes, is small in code — perhaps ten lines. It is
expensive in governance: it alters the parser's public interface and the *input to the
frozen identity ladder*, on a surface `0010` froze by name, which this block's brief never
named. It is the correct eventual answer and is recorded as owed, not as rejected.

**Consequence, stated plainly so it is not discovered by a user:** for the v1.0 slice, a
project must be copied or linked inside the tool's working area before it can be ingested.
The committed corpus at `testdata/project/PlantLine` already satisfies this, so the
journey's step one is real; an engineer's own project directory elsewhere on disk is not
yet ingestable.

## Decision 6 — the error half is declared and made true, everywhere

**Decision.** A `RequestValidationError` handler is registered app-wide, converting
FastAPI's default validation failure into the project's `ErrorEnvelope` under code
`ERR_REQUEST_VALIDATION`. `contracts/openapi.json` declares `422` on the **ten** routes
that accept a request body, `500` on every route, and `400` on `/ingest`. `0026`'s
`test_no_error_status_codes_are_declared_by_this_freeze` assertion is amended to the new
declared set.

**Reason.** `0026` decision 8 named `P1-F` as owner of the error half and declared none of
it, on the ground that declaring an undeliverable shape is the "control exists in a
document and not in the machine" failure this repo has hit three times. Every code declared
here is now deliverable: `422` from the new handler, `500` from
`unhandled_exception_handler` (`errors.py:56-77`, already app-wide), `400` from decision 5's
guard. **`400` is declared on `/ingest` only**, because no other route raises one — the
same honesty rule, applied to this record.

The ten body-taking routes were **derived, not listed from memory**, by introspecting
`app.routes` for a non-`None` `body_field`: `/settings` POST, `/ingest`, `/graph/query`,
`/graph/subgraph`, `/context/preview`, `/generate`, `/verify`, `/repair`, `/sitl/deploy`,
`/sitl/run`.

**Amending the tripwire.** `test_envelope_freeze.py:430-449` asserted the declared set was
exactly `{200, 202, 401, 404}` and that `400`/`422`/`500` appear nowhere. It was built as a
tripwire for this block and it fired as designed. It is amended **here, in a record** — not
edited into passing by the session that tripped it. The amended assertion keeps its
strictness: it pins the new set exactly, so the next block to add a code meets the same
tripwire.

**`401` is untouched.** Auth/token is on `run-block` §5's halt list. Nothing in this block
changes what `401` means, when it fires, or how the token is checked.

## Decision 8 — graph responses omit null optionals rather than sending them

**Decision.** Both `/graph/*` routes serialize with `response_model_exclude_none=True`.

**Reason.** Found by a failing test while wiring, not by inspection.
`GraphEdge.schema.json` types `network_details` as an object with no null branch, so an
ordinary `declares` edge must **omit** the field; FastAPI's default emits
`"network_details": null`, which the frozen schema rejects. `0026`'s own pins already
encoded this expectation — every one builds its payload with
`model_dump(mode="json", exclude_none=True)` — but nothing connected that to how a route
would serialize, because no route returned a model. Without this, every subgraph response
containing a non-network edge fails its own frozen schema.

Pinned by the live-route tests in `test_contracts.py`, which validate each returned edge
against `GraphEdge.schema.json` and now iterate over real rows rather than empty arrays.

## Consequences

- **`P1-G` (UI skeleton, `dep:P1-E`)** was told to build against `0026` alone. It must read
  this record too: graph responses now carry a required `truncated`; the three request
  bodies are typed and have schema files; `422`/`500` are declared everywhere and `400` on
  `/ingest`; and `/graph/query` never returns edges (decision 2).
- **`P2-B` (`dep:P1-F`)** consumes the graph reads this record wires and inherits the
  typed request models as its own input surface.
- **`P3-A` (`dep:P1-F`)** drives ingest from the UI and must send a **root-relative**
  project path, and must surface the `400` refusal as a configuration problem rather than a
  transient failure.
- **Any block changing `store.GraphQuery`, `store.SubgraphRequest`, or the four enums they
  reference** is changing a public contract as of this record, and needs its own.
- **Operations:** `AUTOMATIONAI_PROJECTS_DIR` must be set for ingest to function. It joins
  `AUTOMATIONAI_DATA_DIR`, `AUTOMATIONAI_IPC_TOKEN` and `AUTOMATIONAI_DEV_NO_AUTH` as a
  deployment-time setting, and is the first one whose absence disables a feature outright.

## Not decided here

- **Ingesting a project from an arbitrary filesystem location.** Decision 7 defers it. The
  route is known and costed: an optional identity override on `StructuredTextParser.parse`
  and `twincat_unwrap.unwrap`, defaulting to current behaviour, letting the walker record
  files under project-relative names. It changes the parser's public interface and the
  input to the frozen identity ladder, so it needs its own record and its own block. It is
  a **candidate row**, not this block's work, and `P3-A` should not assume it.
- **The ProcMon replacement obligation is not discharged.** Decision 5 makes the containment
  guard exist and pins it; it does not add the `0017` test asserting the backend writes
  nothing outside `AUTOMATIONAI_DATA_DIR`. Still owed, still unowned by any row.
- **Where `AUTOMATIONAI_PROJECTS_DIR` is configured from a UI.** `POST /settings`
  (`routes/settings.py`) is a stub that persists nothing. Setting the root through the API
  is not designed and not attempted here.
- **Whether `/graph/query` should ever return edges.** Decision 2 records the wording fix
  and declines the behaviour change. Whoever designs the graph screens owns the question of
  whether one call should answer both.
- **Pagination.** `truncated` tells a caller the answer was capped. Nothing tells it how to
  ask for the next page, and no cursor or offset is introduced here.
- **Two `contracts/openapi.json` drifts found while deriving the route table, reported and
  left unfixed** as out of scope (`CLAUDE.md`, Scope): the document declares
  `/jobs/{id}` and `/jobs/{id}/cancel` while the app serves `/jobs/{job_id}` and
  `/jobs/{job_id}/cancel`; and the app's root `GET /` is absent from the document
  entirely. Both are candidate rows, not this block's work.
