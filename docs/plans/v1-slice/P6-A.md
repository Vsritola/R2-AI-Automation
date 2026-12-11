# Block

**`P6-A` — `DEF-43`: the packaged backend has never contained the files it needs to
start. Add the two missing `--add-data` arguments, and add a check that **executes** the
bundle, because every check that exists passes on a bundle that cannot run.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L4` — `installer/**` and `.github/workflows/ci.yml`. Touches no `L1` path |
| Dep | `P5-A` — `[x] done` |
| Proof | `ev:m2-p6a-bundle-executes.txt` |
| Register | `MILESTONE_2_MASTER_OUTLINE.md` §1.3, `DEF-43` (**this block registers it**) |
| Record | `0055` decision 6 |
| Brief authored | 2026-08-18 (UTC), against `c9601a4`, row was created by `0055` |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked at
the `0055` gate and chose author-now/build-later — the twenty-sixth consecutive time
that fork has been put and answered the same way. That gate answered **solo** and
**Opus 5** for the authoring session; the executing session runs its own per-session
gate and inherits nothing.

## What this block is

`installer/build_backend.py` passes **zero** `--add-data` arguments. It extends the
PyInstaller command with `--hidden-import` only (`:78`). Two directories the backend
reads at runtime are therefore missing from every bundle ever built:

- **`backend/app/ui/`** — `UI_DIR` at `main.py:126`, mounted at `main.py:165` by
  `_DeterministicStaticFiles(directory=UI_DIR)`. `StaticFiles` validates the directory
  **at import**, so the process dies before it binds a port, emits the handshake, or
  serves a byte.
- **`backend/prompts/`** — `PROMPTS_DIR` at `structured.py:45`, resolved as
  `Path(__file__).resolve().parents[2] / "prompts"`.

Fixing only the first produces a backend that starts and then fails at the one thing the
product exists to do. Both are needed and the second has no symptom until the first is
fixed — which is why the test in Phase 1 must reach generation, not just startup.

## The reason this survived to v1.0

Every gate passes either way.

- **Preflight** never reads `installer/**`. Not one of the nine gates.
- **CI's `installer-manifest-build`** runs `build_backend.py`, which **succeeds** — the
  bundle builds correctly, it is simply incomplete. `0054` then replaced the upload steps
  with an assertion that both outputs exist and are non-empty. **The broken exe is
  8.1 MB and the assertion passes.**
- Nothing anywhere executes the packaged backend.

So the fix is not the two arguments. The fix is the two arguments **plus a check that
runs the thing**, and a session that lands only the arguments has not closed `DEF-43`.

## Facts verified at authoring (2026-08-18, at `c9601a4`)

Re-derive all of these in Phase 0. Do not cite them as this block's evidence.

1. `grep -c -e add-data installer/build_backend.py` → **0**. The only `command.extend`
   in the loop is `--hidden-import` at `:78`.
2. `main.py:126` `UI_DIR`; `main.py:165` mounts it. `StaticFiles` validates at import —
   this is why the failure is instant and total rather than a 404 at request time.
3. `structured.py:45` `PROMPTS_DIR` → `backend/prompts`.
4. **The bundle is `--onedir` deliberately.** `build_backend.py:1-6` records why:
   `--onefile` extracts itself into `%TEMP%` at runtime and "would be immediately blocked
   and killed under default-deny application whitelisting" — the Bit9 premise the whole
   product is shaped around. **Do not switch to `--onefile` to make anything easier.**
5. `0054` replaced the two `upload-artifact` steps with an existence/non-empty assertion.
   The installer job **never consults `detect-changes`** and runs on every push whose
   Tier-1 gates pass (`0054` decision 5).
6. The audit reproduced the crash by executing the built bundle. The exact text is in
   `0055`'s Context section. **Reproduce it yourself in Phase 1** — a brief's quotation
   is not evidence.

## The work, in order

### Phase 0 — re-derive preconditions

1. `git status -sb`, `git log --oneline -3`, `git ls-remote origin refs/heads/main`.
2. `powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -Check`.
3. Re-derive facts 1–3 above with your own commands. Record the exit code of the
   `add-data` search: **a search that finds nothing exits non-zero with empty stdout,
   and that is the passing result** — say so explicitly in the evidence so it cannot be
   misread later.
4. Confirm PyInstaller is available. It is **not** a runtime dependency; it comes from
   `backend/requirements-build.lock`, the same hashed set CI installs:
   `uv pip install --python .venv/Scripts/python.exe --require-hashes -r backend/requirements-build.lock`.
   `pip` is absent from the venv by design — preflight uses `uv`.

### Phase 1 — red first, by executing the bundle

Build the bundle **before** the fix and run it. Capture the crash. This is the block's
red, and it must be a real captured failure, not a quotation from this brief.

Then write the check that will hold the fix. **Where it runs is a decision this block
takes, and the recommendation is CI's installer job** — it already builds the bundle, so
adding an execute-and-assert step there is nearly free and needs no bundle to exist
locally. That choice is reversible and adds no public contract, so it is inside
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight bar **provided the brief names the check** —
it does, below.

The check must assert, against a **running** packaged backend:

- the process **stays alive** past import and binds a port;
- it emits the bootstrap handshake line — one JSON object carrying `port`, `pid`,
  `api_version` (`backend/app/bootstrap.py`, `emit_bootstrap_handshake`);
- `GET /ui` returns 200 and non-empty HTML — this is the `--add-data` for `ui/`;
- the prompt template is present — this is the `--add-data` for `prompts/`. Assert it
  **without a model call**: a filesystem check for `generate_st.md` inside the bundle, or
  an authenticated request whose failure mode distinguishes "template missing" from
  "provider not configured". Do **not** make a real model call here; `P4-D`/`0046` shows
  what a real call costs in authorisation, and this block has none.

Then shut it down cleanly via `/shutdown`.

### Phase 2 — the fix

Add the two `--add-data` arguments to `installer/build_backend.py`.

**The trap:** PyInstaller's `--add-data` separator is **`;` on Windows**, not `:`. A
POSIX-style separator silently produces a differently-shaped bundle rather than an error.
Assert the built tree, not the command string.

### Phase 3 — green

Rebuild and re-run Phase 1's check. All four assertions pass. Pipe real output into the
evidence file — machine-written, per `CLAUDE.md`.

### Phase 4 — register and close

1. Register **`DEF-43`** in `MILESTONE_2_MASTER_OUTLINE.md` §1.3: the defect, its cause,
   why no gate saw it, the fix, and the check that now covers it. Note explicitly that
   **`DEF-17b` is not closed by this** — it reserved the bundle worry for tree-sitter
   grammar imports and stays open.
2. Preflight, assert the staged set by derivation, then `close-block.ps1 -BlockId P6-A`.

**If the check landed in `ci.yml`:** no local gate covers a workflow change — none of
preflight's nine gates reads `.github/workflows/**` — so **the watched run is the only
proof**, and RC-2 gives you exactly one blocking `gh run watch <id> --exit-status`.
Open the ledger entry before the push (RC-3) and commit the verdict local-only (RC-4).

## Anti-patterns

- **Do not switch to `--onefile`.** Fact 4. It defeats the Bit9 premise.
- **Do not assert that a file exists and is non-empty.** That is `0054`'s assertion and
  it already passes on a bundle that cannot start. The check must **run** the exe.
- **Do not add a slow PyInstaller build into preflight's pytest suite** without deciding
  the cost. Preflight already runs 816 tests, mypy, ruff, a full .NET build and 16 xUnit
  tests, and `close-block.ps1` already outruns a 600s foreground timeout.
- **Do not use `pytest.mark.skip` or `xfail` to handle "no bundle present."** Never
  weaken a gate. If the check cannot run somewhere, put it where it can — that is the
  reason for the CI recommendation.
- **Do not fabricate a result.** If something cannot run, write `BLOCKED: <reason>`.
- **`$?` after a pipeline reports the last stage.** `... | tail` then `$?` reports the
  tail's success, not the build's. Measure the exit code on its own command.
- **Bash mangles `.\scripts\board.ps1`** — backslashes are eaten, the script silently
  never runs, and the wrapper still reports success. Use the PowerShell tool or forward
  slashes.

## What is deliberately NOT owed here

- **The launcher.** That is `P6-B`, and it depends on this block.
- **`DEF-17b`**, **`DEF-38`**, **`P5-B`**, the version drift, and the `/settings` stub.
  All named in `0055` as not decided.
- **Any change under `frontend/**`.** `0055` decision 2 unfreezes it for `P6-B` only.
- **Any change under `backend/app/graph/**` or `routes/ingest.py`** — lane `L1`, strictly
  serial. If the fix appears to need one, halt.
