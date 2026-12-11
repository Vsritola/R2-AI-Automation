# Block

**`P6-C` — discharge the one obligation the board explicitly gates on shipping: a pytest
proving the backend writes nothing outside `AUTOMATIONAI_DATA_DIR` and the project it was
asked to edit. It replaced a dropped ProcMon check in `0017` and was never built.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L4` — test-only. Adds no product code |
| Dep | `-` — **independent of `P6-A` and `P6-B`; it may run first** |
| Proof | `ev:m2-p6c-write-containment.txt` |
| Obligation | `PROGRESS.md:287` — *"a pytest asserting the backend writes nothing outside `AUTOMATIONAI_DATA_DIR`. Owed before v1.0 ships."* |
| Record | `0055` (created the row); the obligation itself is `0017`'s |
| Brief authored | 2026-08-18 (UTC), against `c9601a4`, row was created by `0055` |

**Execution is owed to a fresh session** per `run-block` §1.3.

## What this block is

`0017` bought the Bit9 descope by dropping a ProcMon drill and promising a pytest in its
place. `PROGRESS.md:287` has carried that promise as *"Owed before v1.0 ships"* ever
since. The 2026-08-18 audit searched all 44 test files: **it does not exist.** The two
near-matches are unrelated — `test_context_read_boundary.py` covers *read* containment,
and `test_store.py`'s `test_write_*` are graph-store tests.

This is the only standing obligation the board itself gates on shipping, and the slice is
otherwise at a tag. It is also the cheapest of the three Phase 6 blocks and depends on
nothing, so it can go first.

## Why the property matters, in the product's own words

`resolve_data_dir` (`backend/app/jobs.py:18-31`) states the stake directly: it never
returns a CWD-relative path, because that is what keeps mutable runtime state "out of the
hash-manifested, read-only install payload: writing into that payload breaks the SHA-256
manifest the moment the app is used and leaves uninstall dirty".

So the test is not hygiene. A stray write into the install payload invalidates the
manifest that the Bit9 story depends on, and it does so **silently, on first use**.

## The subtlety that makes this a block and not a one-liner

The backend is *supposed* to write in two places, and the test must permit exactly those
and nothing else:

1. **Under `AUTOMATIONAI_DATA_DIR`** — the jobs database, generation results
   (`generate.py`'s `result_path`), credentials (`credentials_dir()`), and apply backups.
2. **Into the project file it was asked to edit** — this is the product. `apply.py`
   performs the lossless writeback into the real `.TcPOU`/`.TcDUT`/`.TcGVL` container.

So the assertion is not "writes nothing." It is **"writes nothing outside the union of
the data directory and the project directory under test"** — and getting that boundary
right is the block's actual work. A test that asserts too little passes forever and
proves nothing; a test that asserts too much fails on the product working correctly.

## Facts verified at authoring (2026-08-18, at `c9601a4`)

Re-derive in Phase 0.

1. **44** test files under `backend/`, none covering write containment.
   `test_context_read_boundary.py` covers reads.
2. `resolve_data_dir` — `backend/app/jobs.py:18`. Resolution order: `AUTOMATIONAI_DATA_DIR`,
   then `%LOCALAPPDATA%\AutomationAI\data`, then `~/AppData/Local/...`.
3. `backend/app/apply.py` owns the writeback and the backup.
4. `backend/tests/conftest.py` already sets `AUTOMATIONAI_DATA_DIR` at import time —
   and `credentials_dir()`'s docstring records exactly why a module-level constant would
   bind the wrong value. Read that before designing fixtures.

## The work, in order

### Phase 0 — re-derive, and enumerate the real write surface

State derivation as `P6-A` Phase 0.1–0.2, then re-derive facts 1–4.

Then **enumerate every path the backend writes**, by reading rather than by assuming:
the jobs database, generation results, credentials, apply backups, apply writeback, and
any log. The test is only as good as this list, and a surface missed here is a surface
the test will never cover. Record the enumeration in the evidence.

### Phase 1 — red first

Write the test so that it **fails** against a deliberately introduced stray write, and
capture that failure. A containment test that has never failed is a containment test
nobody has proven works — and this repository has been bitten twice by gates that pass
either way (`DEF-43`, and `0023`'s deleted "success" rule). Remove the stray write before
Phase 2.

### Phase 2 — the test

Snapshot the filesystem tree before and after a real journey — ingest, a **stubbed**
generation, diff, apply — and assert every created or modified path falls inside the
permitted union.

Design constraints, each of which has already cost a session somewhere in this repo:

- **Snapshot the tree; do not mock the filesystem.** A mock proves the mock.
- **`sqlite3`'s `with conn` manages the transaction, not the handle.** On Windows the
  leaked handle kills `TemporaryDirectory` teardown. Use `contextlib.closing`.
- **Do not make a real model call.** This block has no authorisation for one — `0046`
  shows what that costs — and generation is stubbed in the existing suite already
  (`CliRunner` is injected precisely so no test spawns a process or hits the network,
  `provider.py:329-331`).
- **Do not let the test's own scaffolding count as a violation**, and do not widen the
  permitted set to make that easy. Put pytest's `tmp_path` inside the permitted union
  deliberately, or keep it out of the snapshot root entirely.

### Phase 3 — evidence and close

Pipe real output in. Record the **exit code** of any check whose absence of output is the
evidence, and say explicitly that an empty result is the passing one. Then preflight,
assert the staged set by derivation, `close-block.ps1 -BlockId P6-C`.

Update `PROGRESS.md:287` so the obligation reads discharged, naming this block and its
evidence file. **Do not delete the line** — it records why the test exists, and `0017`'s
descope bargain is the reason.

## Anti-patterns

- **Do not weaken the assertion to make it pass.** If the backend genuinely writes
  somewhere unexpected, that is the test working: record it, halt, and put it to the
  operator. Two targeted fix attempts maximum.
- **No `pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`.**
- **Do not assert against a hardcoded absolute path.** `resolve_data_dir` has three
  resolution branches; a test pinned to one of them is green on one machine.
- **Remember preflight's mypy gate covers `backend/` including tests** — `mypy backend/app`
  reports success while the gate fails.
- **`Measure-Object -Line` does not count blank lines** and disagrees with
  `Select-String`'s `LineNumber`. Do not use it to assert a file's length in evidence.

## What is deliberately NOT owed here

- **The bundle fix and the launcher.** `P6-A` and `P6-B`. This block is independent of
  both and must not wait on either.
- **A read-containment test.** `test_context_read_boundary.py` already covers reads.
- **ProcMon, or any hardware-gated observation.** `0017` dropped that and `M1-J` is `cut`.
  This brief confers no `OBSERVED:` designation (`run-block` §6).
- **Any change under `backend/app/graph/**` or `routes/ingest.py`** — lane `L1`. A test
  may read them; this block writes no product code at all.
