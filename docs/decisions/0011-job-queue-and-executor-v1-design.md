# 0011 — Job queue and executor v1 design (Milestone 2, O2)

**Status:** Accepted as design at W1-C; **implemented at W1-E** (S2-1, 2026-08-03)
**Date:** 2026-08-03
**Scope:** `backend/app/executor.py`, `backend/app/jobs.py` (additive), `backend/app/main.py` (lifespan), `backend/tests/test_executor_contract.py`, `backend/tests/test_executor_queue.py`, `backend/tests/test_executor_recovery.py`, `backend/tests/test_executor_lifespan.py`
**Related:** blueprint `BLUEPRINT_V2_4.md` §3 (job model, error model, concurrency, lifecycle), §5 (`Job`), §12 (schema versioning), §15; decisions `0007-job-queue-deferral.md`, `0010-graph-and-parser-contract-freeze.md`; `MILESTONE_2_MASTER_OUTLINE.md` §3.1 (O2), §3.2 (S2-1)

## Status is deliberately narrow

**Design frozen at W1-C (S1). Implemented at W1-E (S2-1).** Every
`JobExecutor` method body, the additive `jobs.db` migration's *application*,
and the concrete `JobContext` are now real, exactly as specified below — no
method signature, state, error code, or queue column changed from what W1-C
froze. The pure data/pure functions (the state machine, the job classes, the
task registry, the error codes, the migration constants, the lease constants)
were already real at W1-C and are unchanged.

W1-E's three narrowly-scoped additive exceptions are recorded in
*Implementation notes* below. Still not this block's work, per its own
scope fence: touching the five job routes (`submit` is reached only through
the registry), and registering a real production task (`ingest` is W7's).


## Context — the gap this closes

Decision `0007-job-queue-deferral.md` recorded the honest state of M1 and named
what M2 owes. The sentence this design exists to close:

> `POST /jobs/{id}/cancel` transitions the row to `cancelled`. It is a state
> change on a row, not the interruption of running work, because there is no
> running work to interrupt.

0007 also states the obligation directly: *"M2 must implement the
queue/executor before `/ingest` performs real indexing work; until then,
`queued` is a terminal state in practice"*, and the consequence that makes this
cheap: *"the M2 queue can be introduced behind `create_job_async` without
revisiting the five route modules again."*

Blueprint §3 supplies the requirements: every job is cancellable; *"a job queue
with a single writer — one ingest/index job at a time; read-oriented jobs may
run in parallel up to a configurable limit"*; the backend is one supervised
process; every failure carries a stable machine-readable code.

## Decisions

### 1. State machine as a frozen transition table

`JobState` is exactly `Job.schema.json`'s five states. `TRANSITIONS` is a data
structure — not scattered `if`s — so the legal graph can be asserted whole:

| From | To | When |
|---|---|---|
| `queued` | `running` | a worker took the lease |
| `queued` | `cancelled` | immediate; no lease exists to interrupt |
| `queued` | `failed` | unknown task name, or attempts exhausted |
| `running` | `succeeded` \| `failed` | the handler returned or raised |
| `running` | `cancelled` | cooperative: the task observed the flag and **stopped** |
| `running` | `queued` | crash recovery reclaimed an expired lease |

Terminal states (`succeeded`, `failed`, `cancelled`) have **no** outgoing
transitions. That is what makes the shipped rejection of a late cancel correct,
and this design is a strict **superset** of shipped behaviour: `can_cancel()`
admits exactly `queued` and `running`, and
`backend/tests/test_executor_contract.py` asserts the terminal set equals
`backend/app/routes/jobs.py`'s existing `TERMINAL_STATES`, so the
`ERR_JOB_TERMINAL` / HTTP 409 behaviour cannot drift.

### 2. Cancellation means work actually stopped

* From `queued`: immediate. There is nothing running.
* From `running`: **cooperative**. `request_cancel` sets
  `cancel_requested`; the running task observes it at a checkpoint
  (`await ctx.checkpoint()`, which raises `JobCancelled`), stops, and the row
  moves to `cancelled` **only then**.

**Frozen meaning: `cancelled` asserts that work stopped, not that a flag was
written.** This is the whole point of O2 and the exact gap 0007 named. Two
consequences W1-E and W7 must obey:

1. Long-running ingest work is structured around checkpoints — between files,
   between blocks — so cancellation latency is bounded by one unit of work.
2. A handler may catch `JobCancelled` to release resources but **must
   re-raise**; swallowing it would report `succeeded` for cancelled work.

A task that never checkpoints cannot be cancelled while running. That is a
defect in the task, not a property of the queue.

### 3. Job classes: write-class serializes, read-class parallelizes

`JobClass.WRITE` / `JobClass.READ` is part of a task's registration.
`MAX_CONCURRENT_WRITE_JOBS = 1` (not configurable — it is §3's requirement, not
a tuning knob); `DEFAULT_MAX_CONCURRENT_READ_JOBS = 2` is the configurable
limit §3 mentions.

§3's rule is specifically about the ingest/index class. Globally serializing
*every* job type would be a different, worse system: a read-oriented job would
queue behind an ingest for no reason the blueprint asks for.

### 4. Lease mechanics and crash recovery

`LEASE_DURATION_SECONDS = 300`, renewed every `LEASE_RENEW_INTERVAL_SECONDS = 60`
while a handler runs. A lease records its owner and expiry on the job row.

**Recovery happens at startup, not through a reaper.** The backend is a single
supervised process (§3 lifecycle: the C# shell spawns it, health-checks it,
restarts it with backoff, and a Job Object kills it if the shell dies), so a
`running` row with an expired lease means *the previous process died*. At
startup, `reclaim_expired_leases()` returns such rows to `queued` with
`attempt` incremented; past `MAX_ATTEMPTS = 3` the row becomes `failed` with
`ERR_JOB_ATTEMPTS_EXHAUSTED`. A distributed reaper would be architecture this
system does not have.

The bound is what stops a job that crashes the worker from crashing it forever.

### 5. Task registry is the only entrance

`TaskRegistry` maps name → handler, job class and payload model. `submit`
validates the name and the payload **before any row is written**, so an
unrunnable job never becomes a queued row nothing will ever run — which is
precisely the shape of 0007's *"nothing ever moves them out of `queued`"*.

An unknown name raises `UnknownTaskError` (code `ERR_JOB_UNKNOWN_TASK`), never
a bare `KeyError`. Re-registering a name raises: two handlers behind one name
would make dispatch ambiguous.

`JobContext` is a deliberately narrow Protocol — `job_id`, `attempt`,
`checkpoint()`, `report_progress()`. A task reports progress and observes
cancellation; it does not otherwise reach into the queue.

### 6. Error codes (blueprint §3 error model)

| Code | Raised when | Status |
|---|---|---|
| `ERR_JOB_NOT_FOUND` | no such job | **already ships** — preserved verbatim |
| `ERR_JOB_TERMINAL` | cancel (or any transition) from a terminal state | **already ships** — preserved verbatim |
| `ERR_JOB_UNKNOWN_TASK` | submit names an unregistered task | new |
| `ERR_JOB_CANCELLED` | work stopped in response to a cancel request | new |
| `ERR_JOB_LEASE_LOST` | the lease expired or was reclaimed mid-run | new |
| `ERR_JOB_ATTEMPTS_EXHAUSTED` | reclaimed `MAX_ATTEMPTS` times without completing | new |

Every executor exception carries its `code` as a class attribute, so a failure
always maps to something the UI can act on. **Cross-reference:** this is the
set DEF-12's future UI mapping consumes — `frontend/` currently contains zero
`ERR_`/`ErrorEnvelope` references, and closing DEF-12 in the §3 conformance
sweep means mapping exactly these codes to actionable messages.

Illegal internal transitions raise `InvalidTransition` (code
`ERR_JOB_TERMINAL`). No separate public code was invented for it: the only
user-driven transition is cancel, and an inadmissible cancel already has a
shipped code.

### 7. Additive `jobs.db` migration with its own stamp

The delta to the `jobs` table `backend/app/jobs.py` creates today:

| Column | Definition | Purpose |
|---|---|---|
| `task_name` | `TEXT` | which registered task to run |
| `payload_json` | `TEXT` | the submitted payload |
| `cancel_requested` | `INTEGER NOT NULL DEFAULT 0` | the cooperative cancel flag |
| `lease_owner` | `TEXT` | who holds the lease |
| `lease_expires_at` | `TEXT` | when it expires |
| `attempt` | `INTEGER NOT NULL DEFAULT 0` | crash-recovery attempt counter |

Nothing else — no priority column, no scheduling window; §15 forbids
unrequested configurability, and the tests assert this exact set.

Every added column is nullable or defaulted, which is what makes **migrate**
genuinely safe here rather than nominally offered (§12's migrate-or-rebuild):
`ALTER TABLE jobs ADD COLUMN ...` only, no `DROP`, no `RENAME`, no rewrite of
any column M1 ships — also asserted by test. `jobs.db` gets its own
`schema_meta` stamp (`JOBS_SCHEMA_VERSION = 1`, component `jobs`); an
unrecognised or newer stamp **rebuilds**. Worth stating plainly: **the only
`jobs.db` files in existence are on dev machines**, so neither path risks user
data.

One index, `idx_jobs_state_created (state, created_at)`, serves the lease-next
scan (oldest eligible job, FIFO). Without it that scan is a full table scan on
every poll.

### 8. The queue sits behind `create_job_async`

Per 0007's Consequences, `submit` is reached through the existing writer-locked
creation path, so **the five route modules are not revisited**. Binding
`start()`/`stop()` to the FastAPI lifespan is W1-E's edit to `main.py`.

## What this design deliberately does **not** decide

None of the following is a §3 requirement, so none is invented here:

- **Progress streaming transport.** §3 permits "SSE/WebSocket or polling";
  `report_progress` writes to the job row and polling already works. Choosing a
  streaming transport is not M2's problem.
- **Retry/backoff policy** beyond the `MAX_ATTEMPTS` bound. There is no
  exponential backoff, no dead-letter queue, no retry classification.
- **Multi-worker or multi-process scaling.** The backend is one supervised
  process; leases exist for crash recovery, not for a cluster.
- **Priorities or scheduling windows.** Explicitly excluded from the column
  set above.

## Consequences

- W1-E (S2-1, Sonnet) implements this interface exactly, adds the lifespan
  binding, applies the migration, and lands the tests that prove one-at-a-time
  lease, real cancellation and the state machine — the W1 exit gate's evidence.
- W7's real `/ingest` pipeline must structure indexing around
  `ctx.checkpoint()` or its jobs will not be cancellable in practice.
- The §3 conformance sweep maps this code set in `frontend/` (DEF-12).
- `graph.db` and `jobs.db` stay separate files and coordinate through the
  write-class lease, never through a shared transaction (decision 0010 §8).

## Implementation notes (W1-E, S2-1, 2026-08-03)

Three narrowly-scoped additive exceptions were authorized on top of the
frozen interface, and nowhere else:

- **Exception A — `backend/app/jobs.py`.** `create_job_async` gained two
  keyword-only parameters, `task_name: str | None = None` and
  `payload: dict[str, Any] | None = None`, both defaulting to `None`. When
  `task_name is None` the emitted SQL is byte-identical to the pre-W1-E
  `INSERT`; all six existing call sites (the five job-submitting routes plus
  the dummy path) are unaffected. When `task_name` is not `None`, one
  additional `UPDATE jobs SET task_name = ?, payload_json = ? WHERE id = ?`
  runs inside the same `with self._get_connection() as conn:` block, before
  `commit()`. `_init_db()` was **not** touched — `JobExecutor.migrate()`
  remains the sole owner of the six additive columns.
- **Exception B — `backend/app/main.py`.** An `asynccontextmanager` lifespan
  now calls `await job_executor.start()` on ASGI startup and
  `await job_executor.stop()` on shutdown, passed to `FastAPI(lifespan=...)`.
  No route registration changed, and no production task is registered: the
  registry is empty at runtime and the worker loop idles, which is correct —
  a stub `ingest` handler would have been a fake feature. `job_executor` is
  instantiated directly in `main.py`, not as a new singleton inside
  `executor.py`, to keep Exception C's count of additive symbols exact.
- **Exception C — three additive symbols in `backend/app/executor.py`.**
  1. `JobExecutor.__init__`'s keyword-only `store: JobStore | None = None`,
     defaulting to the module-level `job_store` singleton — lets every test
     run against an isolated temporary `jobs.db` instead of contending for
     the shared one.
  2. `WORKER_POLL_INTERVAL_SECONDS = 0.05` — the worker loop's idle poll
     cadence when nothing is eligible to lease.
  3. `STOP_DRAIN_TIMEOUT_SECONDS = 5.0` — the bound on `stop()`'s drain, so a
     handler that never checkpoints cannot hang shutdown forever.

**The dummy-path invariant held throughout.** `lease_next`'s candidate scan
carries `state = 'queued' AND task_name IS NOT NULL` from its first line, so
every job the six shipped routes create (`dummy_simulation`, `ingest`,
`generate`, `verify`, `repair`, `sitl_run` — all created with no `task_name`)
is structurally invisible to the worker loop; it is skipped, never leased,
never failed. `backend/app/routes/jobs.py` was read for confirmation and not
modified: `POST /jobs/{id}/cancel` still writes `state="cancelled"` directly
for the route-simulated dummy job, exactly as it did before this block. No
`ingest` handler is registered anywhere in this block — the registry is
empty at runtime, by design, and W7 owns registering the real one.

`ERR_JOB_FAILED` (the code an unrecognised handler exception maps to in
`run()`) is used as a bare inline string literal rather than a new named
module constant, so as not to add a fourth symbol beyond Exception C's three.

## Evidence

`backend/tests/test_executor_contract.py` (state machine, cancel admissibility,
code set, registry classification, migration additivity — unchanged, still
green); `backend/tests/test_executor_queue.py` (one-at-a-time write lease,
read-class parallelism, the configurable read-concurrency cap, and real
cancellation that interrupts live work — exit-gate evidence 1 and 2);
`backend/tests/test_executor_recovery.py` (migration idempotence and rebuild,
crash recovery and attempt exhaustion, lease loss detected at a checkpoint,
and terminal-row immutability against a live `jobs.db` — exit-gate evidence
3, 4 and 5); `backend/tests/test_executor_lifespan.py` (the ASGI lifespan
actually starts and stops the executor — exit-gate evidence 6); and
`docs/verification/evidence/m2-w1e-executor.txt`.


