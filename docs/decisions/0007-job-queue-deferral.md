# 0007 — Writer-lock consistency now, single-writer job queue deferred to M2

- **Status:** Accepted
- **Date:** 2026-07-31
- **Scope:** `backend/app/jobs.py`, `backend/app/routes/{ingest,generate,verify,repair,sitl}.py`
- **Related:** finding F-16; decision `0005-accepted-m1-deviations.md`

## Context

`JobStore` exposes two creation paths: the synchronous `create_job` and the
asynchronous `create_job_async`, which takes the store's `asyncio` writer lock
before touching SQLite. `/jobs/dummy` used the async path. The five real job
endpoints — `/ingest`, `/generate`, `/verify`, `/repair`, `/sitl/run` — all
called the synchronous one from inside `async def` handlers, so they bypassed
the writer lock entirely and did their SQLite write directly on the event loop
thread.

That is harmless in the M1 skeleton, where each handler performs exactly one
short row insert. It stops being harmless the moment `/ingest` does real work,
because at that point two concurrent requests can interleave writes with no
single-writer discipline, and the very lock that exists to prevent this would be
sitting unused.

## Decision

Two separate things, deliberately separated:

1. **Fixed now (F-16).** All five endpoints now `await
   job_store.create_job_async(...)`. Every write to the jobs database goes
   through the writer lock, on every route, with no exceptions. This is a
   consistency fix, not a feature: the observable API behaviour is unchanged.

2. **Deferred to M2.** The blueprint §3 language "one ingest/index job at a
   time" implies a true single-writer **queue and executor** — a durable queue,
   a worker that leases one job at a time, state transitions from `queued` to
   `running` to `succeeded`/`failed`, and cancellation that interrupts real
   work. None of that exists in M1 and none of it is being added here.

## What this honestly means today

Stated plainly, so nobody reads the green test suite as more than it is:

- Two `POST /ingest` calls create **two rows**, both in state `queued`.
- Nothing ever moves them out of `queued`. There is no worker. They stay
  `queued` until they are cancelled or the database is discarded.
- `POST /jobs/{id}/cancel` transitions the row to `cancelled`. It is a state
  change on a row, not the interruption of running work, because there is no
  running work to interrupt.
- The writer lock therefore currently serialises row inserts, which is not the
  same thing as serialising ingest jobs.

This is a known, accepted M1 skeleton limitation, recorded here on purpose. It
is not an oversight and it is not a bug report: the M1 acceptance criteria cover
the *contract* and *process lifecycle* surfaces, and the job model is explicitly
a skeleton until M2 gives it real work to do.

## Consequences

- The lock is now the single, uniform path to a job write, so the M2 queue can
  be introduced behind `create_job_async` without revisiting the five route
  modules again.
- `create_job` remains for synchronous callers (tests and non-async contexts).
  It is no longer reachable from any HTTP handler.
- M2 must implement the queue/executor before `/ingest` performs real
  indexing work; until then, `queued` is a terminal state in practice, and any
  UI that renders job state has to be honest about that.
