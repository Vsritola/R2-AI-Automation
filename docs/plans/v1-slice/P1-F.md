# Block

**P1-F — W7-A: drive `POST /ingest` through the executor, and wire `/graph/query` and
`/graph/subgraph` to the store.** Lane `L1` · dep `P1-E` (done) · board row proof field
`ev:m2-criterion-1-ingest.txt`.

Authorized by the `PROGRESS.md` row. The row's own words: "W7-A: real /ingest through the
executor; wire /graph/* to the store (today it returns a hardcoded empty result)."

**This is the first block that makes the journey's step one real.** Everything before it
built engine parts — parser, builder, store, executor — and wired none of them to an HTTP
surface. `P2-B` carries `dep:P1-F`; `P3-A` carries it too. It is also the block
`0026` names as owner of the error half, and the block `backend/app/main.py:33` has been
pointing at since W1-E: *"a real `ingest` handler is W7's work."*

**Scope:** register the first production task on the executor's registry, give `/ingest`
a real handler that walks the committed corpus into the graph store, replace the two
hardcoded `/graph/*` returns with store-backed reads, and discharge whichever of the
five questions below the operator answers. Nothing else.

**Lane L1 is strictly serial and this block holds it.** `backend/app/graph/**` and
`backend/app/routes/ingest.py` are the lane. **No skill and no subagent fan-out writes
anything here** — `/do` may not fan out parallel writers into L1, and `/pathfinder` is
audit-only. Reads may fan out; writes may not. Preflight passes either way, so this
failure is silent by construction (`CLAUDE.md`, Lanes).

**Not OBSERVED-designated** (run-block §6): not hardware-gated, not UI-observed. No
hand-written `OBSERVED:` line is permitted in its evidence.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §4 skill constraints, §5 safety-critical surfaces, §7 halt form), decision
`0019` (local-only closes), decision `0026` (the frozen envelopes this block must emit),
decisions `0010` and `0015` (what the graph surface already froze), decision `0007`
(why the queue sits behind `create_job_async`).

# Local-only mode governs this block

Per `0019`, `close-block.ps1` runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens; nothing is pushed.
The session ends with a clean tree and a larger `ahead` count. Do not present that count
as a target.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 line 898 routes **L1 ingest → Opus**, with the reason
"Frontier logic; the halt-prone lane". Unlike `P1-E`, this block **is** routed by the
table; no routing gap to record. Delegate "where is X / does Y exist" lookups to cheap
read-only probes (§11.3 rule 6) — but never a writer.

# Target files

| Path | Access |
|---|---|
| `backend/app/routes/ingest.py` | **lane L1.** Give the route a real body. Today it discards `payload` |
| `backend/app/routes/graph.py` | replace both hardcoded returns with store-backed reads |
| `backend/app/graph/**` | **lane L1.** The project-walk driver lands here if the method below is followed |
| `backend/app/main.py` | register the `ingest` task on `job_executor.registry`; store lifecycle if Q4 says so |
| `contracts/openapi.json`, `contracts/schemas/**` | **only** if a question below is answered in a direction that changes a contract, and **only** behind a new decision record |
| `docs/decisions/0027-*.md` | the record for whichever questions get answered. Confirm `0027` is still the next free number at B0 |
| `backend/tests/**` | new pins, plus making the two vacuous `/graph/*` tests real |
| `docs/verification/evidence/m2-criterion-1-ingest.txt` | machine-written transcripts + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |

**Write-forbidden for this entire session:** `frontend/**` (frozen by `0018`),
`docs/decisions/0001`–`0026` (frozen records are never back-edited; the house convention
is a **new** record), every existing file under `docs/verification/evidence/`,
`backend/app/llm/**` and `routes/generate.py` / `routes/context.py` (lane L3), and
`backend/app/ui/**` (lane L2).

**`backend/tests/test_envelope_freeze.py` is not write-forbidden, but editing it is a
halt signal.** Its pins encode `0026`. If one fails, the answer is a new decision record
amending `0026`, not a rewritten assertion. See Q2.

# Facts this brief already resolved — do not re-derive

Each was verified first-hand while authoring, on 2026-08-13 at `b6e61a1`. Re-derive only
if you have reason to think the file moved under you.

1. **`/graph/query` and `/graph/subgraph` return literals.**
   `backend/app/routes/graph.py:10` and `:15` both `return {"nodes": [], "edges": []}`.
   The module imports nothing from `backend.app.graph`.
2. **`/ingest` accepts and discards its payload.** `backend/app/routes/ingest.py:11-14`
   creates a job via `job_store.create_job_async(job_type="ingest")` and returns it. The
   `payload: dict` parameter is never read.
3. **The executor's registry is empty at runtime, by design and with a note naming this
   block.** `backend/app/main.py:31-34`: *"No production task is registered here -- the
   registry is empty at runtime and the worker loop idles; a real `ingest` handler is
   W7's work."* `job_executor.start()` / `.stop()` are already bound to the ASGI lifespan
   at `main.py:37-41`.
4. **The executor is not a second job system.** `JobExecutor` docstring
   (`executor.py:383-388`): "Durable single-writer queue behind
   `JobStore.create_job_async`. Per decision 0007's Consequences, the queue sits *behind*
   `create_job_async`, so the five route modules are not revisited."
   `submit()` (`executor.py:533-548`) calls `self._store.create_job_async(...)` and
   returns `job.id`. **The frozen `Job` envelope therefore survives untouched** — it is
   still `JobStore` that mints the row.
5. **`create_job_async` already accepts the queue fields.** `jobs.py:157-163` takes
   `task_name` and `payload` as keyword-only additive parameters (W1-E, Exception A).
   No change is needed there.
6. **`TaskRegistry.register(name, handler, job_class, payload_model)`**
   (`executor.py:340-357`) is the only way work enters the queue; `submit` validates the
   payload against `payload_model` **before** a row is written. Re-registering a name
   raises `ValueError`.
7. **The store already exposes both reads this block needs, returning the right type.**
   `GraphStore.query(request: GraphQuery) -> GraphResult` (`store.py:1098`) and
   `GraphStore.subgraph(request: SubgraphRequest) -> GraphResult` (`store.py:1143`).
   **P1-F therefore needs no new public method on `store.py`** — which matters, because
   run-block §5 requires a brief to name any such identifier and this brief names none.
   `GraphQuery` (`store.py:120-135`) and `SubgraphRequest` (`store.py:138-154`) are
   `extra="forbid", frozen=True` models; `SubgraphRequest.seed_ids` has `min_length=1`,
   so an empty request is a validation error, not an empty result.
8. **The absolute-path guard already exists at the store boundary.**
   `AbsolutePathRejectedError` (`store.py:240-245`): "`index_file` was given a
   non-repository-relative `source_file`. Raised before any write. `index_file` verifies
   and refuses; it never normalizes an absolute path on the caller's behalf (decision
   0015, Q12)." What is **not** built is the guard at the *route* boundary — see Q5.
9. **Nothing walks a project directory.** `git grep` over `backend/app` for
   `parse_project|def ingest|rglob|iterdir|walk` returns only unrelated hits
   (`st_parser.py:466`'s project-file locator, and prose). The per-file pieces exist —
   `build_file(result, project) -> BuildResult` (`builder.py:154`),
   `resolve_references(...)` (`builder.py:247`), `store.index_file(result, project)`
   (`store.py:743`) — but **the driver that walks a project and sequences them does not.**
   That is the bulk of this block's new code.
10. **The corpus is `testdata/project/PlantLine`, 35 `.TcPOU` files** (P0-F's committed
    TwinCAT project; `find testdata -name "*.TcPOU" | wc -l` = 35).
11. **The two `/graph/*` live tests are vacuous exactly as `0026` says**, and their line
    numbers in `0026` are each **one line early**. The loops are
    `test_contracts.py:104-107` and `:127-130` — `0026` cites `103-106` and `126-129`,
    which start on the `edge_schema = load_schema(...)` line above each loop. A trivial
    drift, recorded so the next reader does not think the file moved.
12. **`0026`'s own `GraphResult` pin never passes a real store result through the
    schema.** `non_empty_graph_result()` (`test_envelope_freeze.py:127-132`) hand-builds
    `{"nodes": [...], "edges": [...]}` from `GraphNode`/`GraphEdge` model dumps. It does
    not construct a `store.GraphResult`. This is why Q1 below was not caught by `0026`'s
    own tests, and why preflight is green today at 409 tests.

# The five questions

**This brief decides none of them.** `CLAUDE.md` halts for "anything touching a frozen
HTTP envelope, the graph store's *write* surface, or a genuine plan-versus-reality
contradiction", and run-block §5 puts path guards on the halt-and-record list however
reversible an edit looks. `V1_SLICE_MASTER_PLAN.md` §11.4 lists "auto-amending a decision
record when the model hits an undetermined question" as **must stay human-gated**,
because "that is the model granting itself the answer it was supposed to be given".

Put each to the operator **one at a time**, each with its own options and its own
recorded answer. Do not collapse them into a single "shall I proceed". Record all five
answers verbatim in the evidence file, attributed.

## Q1 — `GraphResult.truncated` collides with the envelope frozen yesterday

**This is the block's first halt, and it must be settled before any `/graph/*` code is
written.**

Three frozen records disagree:

- **`0010` §13 line 268** (frozen): "`GraphResult.truncated` makes a capped answer
  visibly partial. An untyped query surface is how W7 would end up inventing the contract
  this freeze exists to prevent." — `0010` names **W7**, which is this block.
- **`0015` Q10 amendment, lines 289–303** (frozen): `query()` binds `limit + 1`, sets
  `truncated` from whether the extra row materialised, and the record calls `truncated`
  "a field the frozen `GraphResult` already declares and which would otherwise be
  permanently `False` — an honest-partial-answer requirement (§5 preview discipline)".
- **`0026` decision 1** (frozen 2026-08-13): `contracts/schemas/GraphResult.schema.json`
  declares `required: ["nodes", "edges"]`, properties `nodes` and `edges` **only**, and
  `"additionalProperties": false`. **`truncated` appears nowhere in the file or in the
  decision text.**

Meanwhile `store.GraphResult` (`store.py:157-168`) is
`{nodes, edges, truncated: bool = False}` with `extra="forbid"`.

**Therefore: returning a real `store.GraphResult` from `/graph/query` emits a body the
frozen wire schema rejects.** The collision is live and unpinned — `0026`'s scope line
excluded `backend/app/**`, the routes were stubs returning `{"nodes": [], "edges": []}`
(which validates), and fact 12 above shows the pin hand-builds its payload, so nothing
in the suite compares the model against the schema.

Options, none of them free:

- **(a) Amend `0026` decision 1 by a new record `0027`** — add `truncated` to
  `GraphResult.schema.json` as an optional boolean (or required, which is a stronger
  claim). Keeps the `0010`/`0015` honest-partial guarantee on the wire. House convention:
  a **new** record; `0026` is not back-edited. Cost: `P1-G` was told to build against
  `0026` alone and would need the amendment.
- **(b) Strip `truncated` at the route boundary** — the store keeps it internally, the
  wire stays exactly as `0026` froze it. Cost: this decides that the HTTP surface is
  **silent about capping**, which is the thing `0010` line 268 and `0015`'s §5 preview
  discipline exist to prevent. It still needs a record, because deciding the wire may lie
  by omission is a contract decision, not an implementation detail.
- **(c) Something else the operator names.**

Whichever is chosen, the record must also **add the missing pin**: a test that passes a
real `store.GraphResult` through `graph_result_validator()`, so this cannot silently
re-open. That pin is the whole reason the collision survived `0026`.

## Q2 — the error half (`0026` decision 8), and a pin designed to fail

`0026` decision 8 names **`P1-F` as owner of the error half**. Today `openapi.json`
declares only `200`, `202`, `401` and `404`; there is no `400`, `422` or `500` anywhere.
All five journey routes take `payload: dict`, so FastAPI's default `422` is reachable on
every one of them, and **its body is not `ErrorEnvelope`-shaped**.

`test_envelope_freeze.py:430-445` asserts the declared code set is **exactly**
`{200, 202, 401, 404}`. It will fail the moment this block declares an error code. That
is deliberate — it routes the author back to `0026` for an amendment. **Do not edit the
assertion to make it pass.** Never weakening a gate is `CLAUDE.md`'s rule and this
particular gate was built as a tripwire for this block.

Note the interaction with Q3: giving `/ingest` a typed request model makes `422`
*more* reachable, not less, because FastAPI then validates the body.

Options: declare the error half now behind `0027` (and amend the pin in the same record);
declare only what this block can actually make true and record the rest as still owed; or
leave the error half entirely to a later block and record that `P1-G` still may not
assume it. `0026` decision 8's reasoning — that declaring an undeliverable shape is the
"control exists in a document and not in the machine" failure this repo has hit three
times — applies with equal force to whatever is chosen here.

**⚠ `401` is untouched.** Auth/token is on run-block §5's halt-and-record list. Nothing
in this block changes what `401` means, when it fires, or how the token is checked.

## Q3 — request bodies are constrained by nothing

`0026`'s "Frozen and explicitly UNPINNED" paragraph states it plainly: the request bodies
"are `payload: dict` on all five routes and therefore constrained by nothing", named as
owed rather than left silent.

`/ingest` cannot do real work without a project path, so this block must read *something*
out of that dict. Introducing a typed request model is **adding a public contract** and
therefore above the §6.4 in-flight bar.

Options: a Pydantic request model in `backend/app/` only, with no schema file (weakest
contract claim, smallest blast radius); a request model **plus** a
`contracts/schemas/IngestRequest.schema.json` and an `openapi.json` requestBody entry
(strongest, and what `P1-G` would prefer to build against); or keep `payload: dict` and
read the key defensively (no contract, but then nothing stops a caller sending anything).

## Q4 — where the project-walk driver lives, and the store's lifecycle

Fact 9: no project walker exists. Fact 7: `/graph/*` needs a `GraphStore` instance, and
there is no module-level store singleton anywhere in the app — unlike `job_store` and
`job_executor`, both of which are module-level in their own modules and bound to the
lifespan at `main.py:37-41`.

Two coupled sub-questions:

- **The walker's home.** `backend/app/graph/` is the natural place and is lane L1. It
  must respect `builder.py:85`'s `ProjectTooLargeError` and `0025`'s ratified rule that
  resolving against a silently truncated candidate enumeration is an error, not a
  degradation (`0025` line 223).
- **The store's lifecycle.** A long-lived app-level `GraphStore` is a real design
  question, not a detail: `0015` froze the connection discipline ("no connection is
  shared across threads or event loops"), and `GraphRebuildBlockedError`
  (`store.py:248-253`) exists because unlinking a file with a live reader handle fails
  outright on Windows. An app-level store that stays open changes what `rebuild()` can
  do.

The walker's internal shape is reversible and adds no public contract, so it sits
**below** the §6.4 bar and may be decided in flight if the operator prefers. The store
lifecycle does not obviously sit below it. Put both, and let the operator split them.

## Q5 — the path guard at the route boundary (safety-critical)

**Path guards are on run-block §5's halt-and-record list. This one halts however
reversible it looks.**

Fact 8: the store already refuses a non-repository-relative `source_file` inside
`index_file`. That guard protects the *rows*. It does not protect the *filesystem*: a
project root arriving over HTTP is necessarily an absolute path, and nothing today
decides which absolute paths are legal, what stops `..` traversal, or what stops an
ingest reading outside a permitted root.

There is also a standing obligation this touches directly — `PROGRESS.md`, Standing
obligations: *"Replacement for the ProcMon check (decision `0017`): a pytest asserting
the backend writes nothing outside `AUTOMATIONAI_DATA_DIR`. Owed before v1.0 ships."*
This block is the first one that reads a caller-supplied path from the network, so it is
the first block where that obligation has teeth.

Options span "reject absolute paths outright and require a path relative to a configured
root", "allow any absolute path and rely on the process's own permissions", and
"allowlist a configured project root with traversal rejection". **Whichever is chosen
takes a decision record**, per run-block §5.

# Decidable in flight (§6.4), with the pin named

Everything below is reversible and adds no public contract. `V1_SLICE_MASTER_PLAN.md`
§6.4 permits deciding these in flight **provided the pin is named and the decision is
recorded in the evidence**. They are listed so the executing session does not burn an
operator round-trip on them.

| Decision | Pin that must exist before it counts as decided |
|---|---|
| The task name string registered on the registry (`"ingest"` or otherwise) | a test asserting `"<name>" in job_executor.registry` after import of `main` |
| `JobClass` for the ingest task (read vs write) | a test asserting `registry.job_class_for("<name>")`, plus the lease-concurrency consequence it implies |
| Progress/phase-text granularity reported via `JobContext.report_progress` | a test that runs the handler and asserts progress is non-decreasing and ends at 1.0 |
| Which file extensions the walker collects (`.TcPOU` / `.TcDUT` / `.TcGVL`) | a test asserting the collected count against the corpus (fact 10: 35 `.TcPOU`) |
| Whether phase-2 `resolve_references` runs per-project after all files are indexed | a test asserting a cross-file edge the per-file pass alone cannot produce |

# The method

1. **B0 — re-derive, do not trust this brief.** Confirm facts 1–12 still hold. The
   handoff culture here exists because transcribed numbers go stale; four facts in P1-E's
   own brief failed re-derivation at its B0. Confirm `0027` is the next free decision
   number. Record every correction in the evidence.
2. **B1 — the questions.** Put Q1 through Q5 to the operator, one at a time, each with
   its own options. Record verbatim. **Q1 gates all `/graph/*` work; Q5 gates all
   `/ingest` work.** If the operator defers one, that half of the block does not proceed —
   say so and stop, per run-block §7.
3. **B2 — the record.** Write `0027` covering whichever questions were answered, in the
   `0026` house shape: decision / reason / citation per numbered item, a Consequences
   section naming the blocks affected, and an explicit statement of what is **not**
   decided.
4. **B3 — ingest.** Payload model, walker, task handler, registration on `main.py`'s
   `job_executor.registry`. `/ingest` validates, submits, and returns the `Job` the store
   mints — the frozen `202`/`Job` envelope is emitted unchanged (fact 4).
5. **B4 — graph reads.** Both routes build their typed request model, call the store, and
   return a body that validates against `GraphResult.schema.json` as Q1 settled it. Then
   **make the two vacuous tests real** (`0026` Consequences): they must assert against a
   store containing real rows, so that the item loops actually execute.
6. **B5 — pins.** The `store.GraphResult`-through-the-schema pin from Q1. The direct
   `/ingest` pin `0026` says is owed (no test posts `/ingest` today; the `Job` envelope is
   proven only at `POST /jobs/dummy`). The path-guard pin from Q5.
7. **B6 — evidence, preflight, close.** Assemble the evidence file **in Python**, not
   PowerShell (read parts as `utf-8-sig`, write UTF-8 LF without BOM). Do **not** author a
   `## CLOSE STANZA` header — `close-block.ps1:155` writes its own and you will get two.

# Execution steps

Narrow the test scope during the block and send output to a file; the full suite runs in
preflight (`CLAUDE.md`, context economy). `./.venv/Scripts/python.exe` — a bare `python`
on PATH has no pytest. This repo's ruff prints nothing on success; the exit code is the
verdict.

Before the close commit, assert the staged set by derivation (`git status --porcelain`,
`git diff --cached --name-only`) against the Target files table. Halt on any unexpected
path, any `*.db` / `-wal` / `-shm`, or any expected file missing. An ingest that runs will
create databases — **they must not be staged.**

`close-block.ps1` outruns a 600s timeout and its own `-WhatIf` prints `HALT` *after* the
mode line; read the mode line, not the halt. Run it detached, watch `git rev-parse HEAD`
against the pre-close SHA rather than grepping its stdout (which replays `git log`), then
`dotnet build-server shutdown` to release the pipe.

# Failure protocol

Two targeted fix attempts on any preflight gate, then halt. **Never weaken a gate** — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
That prohibition covers `test_envelope_freeze.py` with particular force: those 21 pins are
`0026` expressed as code, and a failing one is a message, not an obstacle.

If a question in this brief turns out to be underdetermined in a way the operator's answer
does not settle, halt per run-block §7: state what is undetermined, which record should
have determined it, and what you did **not** do. Set the row to `blocked` with the reason.
Commit nothing speculative, and do not offer a best guess in the same breath.

**This block is large.** Real ingest and real graph reads are two substantial pieces of
work joined only by the row's wording, and Q1/Q5 could each independently halt one half.
If the operator wants it split, the natural seam is `/ingest` (needs Q3, Q4, Q5) versus
`/graph/*` (needs Q1, Q4) — the second half is what `P2-B` actually depends on. Raise the
split at B1 rather than discovering it at hour six.

# Repo state at authoring time (2026-08-13)

Derived, not remembered — and stale the moment the next commit lands. Re-derive with
`git status -sb` and `scripts/board.ps1 -State`.

- `HEAD` = `b6e61a15c7686635081ee1499188bf88a02e90f0`, tree clean, `ahead 75`.
- `origin/main` (live `ls-remote`) = `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`.
- `scripts/board.ps1 -Check` PASS at 45 rows.
- One OPEN ledger entry, `W5-D2 push 1` — a **different** block, so the block-scoped rule
  legitimately passes. Not a defect.
- Preflight last observed green at nine gates with **409** pytest tests.

# Exit criteria

1. `POST /ingest` submits a registered task through `job_executor`, the handler runs, and
   the corpus at `testdata/project/PlantLine` reaches the graph store — proven by a test
   that reads rows back, not by the job reaching `succeeded`.
2. `POST /graph/query` and `POST /graph/subgraph` return store-backed results that
   validate against `GraphResult.schema.json` as Q1 settled it, with a pin that passes a
   real `store.GraphResult` through the validator.
3. The two previously-vacuous live tests assert against non-empty arrays.
4. The direct `/ingest` pin `0026` says is owed exists.
5. Decision `0027` records every question the operator answered, and states plainly which
   remain owed and by whom.
6. Whatever `MILESTONE_2_MASTER_OUTLINE.md` §5 defines as **acceptance criterion 1** is
   satisfied, or the gap is recorded. Grep §5 for the criterion text; do not read the file
   whole, and do not assume the proof filename `m2-criterion-1-ingest.txt` implies more
   than it says.
7. Preflight nine gates exit 0; `close-block.ps1` writes the evidence and ticks the row.
