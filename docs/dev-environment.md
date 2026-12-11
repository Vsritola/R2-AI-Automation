# Development Environment — R2-AI

Canonical pre-flight gate: **`./scripts/preflight.ps1`** (lowercase `scripts/`). The
directory was renamed from `Scripts/` during Milestone 2 Wave 1 (DEF-13).

**U7 is closed as moot — 2026-08-12, decision `0020`.** It was a manual text update owed
to three Cline rule files outside this repository (`Cline_Rules_Act_Mode.md`,
`Cline_Rules_Plan_Mode.md`, `Cline_Rules_Act_Mode_Architect.md`, in
`C:/Users/maddv/OneDrive/Documents/Cline/Rules`), which still referenced the old
`./Scripts/preflight.ps1` casing and which no session could reach. Those files are
retired and no session loads them, so the stale path in them governs nothing. **U7 is
not satisfied — it no longer exists.** The in-repo successor is
`.claude/skills/run-block/SKILL.md`, which cites the correct lowercase path and, being
version-controlled, cannot drift out of the repository's sight again.

## Why the gate is stricter than "run pytest"

**DEF-09.** The dev machine's bare `python` resolved to Anaconda 3.12.7
(`C:\Users\maddv\anaconda3\python.exe`), while CI pins **3.11**. Installed package
versions had drifted from the pinned set (fastapi 0.136.3 vs pinned 0.109.2, pydantic
2.12.5 vs 2.6.1, pydantic-settings 2.13.1 vs 2.1.0, uvicorn 0.42.0 vs 0.27.1, httpx
0.28.1 vs 0.26.0, pytest 9.0.3 vs 8.0.0, mypy 1.11.2 vs 1.8.0), and `sqlite_vec` /
`tree_sitter` were not installed at all (`ModuleNotFoundError` on both). Five
consecutive Wave-0 "green" pre-flight runs were reporting success against an
environment that could not have run the actual test suite's imports correctly.
§15.1 rule 3 makes this automated gate the substitute for frontier review, so a
gate that can report green wrongly is a first-class defect, not a formatting nit.

**The fix:** the gate now creates and uses a **repo-local `.venv`** (`uv venv
--python 3.11` at the repo root; `.gitignore` already reserves `.venv/`), asserts the
resolved interpreter reports `3.11.x` before running anything, and installs from
`backend/requirements.lock` with `--require-hashes`. It never falls through to
whatever `python` happens to be first on `PATH`.

## .NET SDK requirement

The gate hard-stops if no installed SDK matches the `major.minor` band pinned in
**`global.json`** at the repo root (read from `dotnet --list-sdks` at execution
time — the script does not hardcode a version). This is a hard stop, not a
warning: there is no warn-and-continue path, and no silent fallback to a
different major version if the pinned band is absent. `global.json` uses
`"rollForward": "latestPatch"`, and CI's `setup-dotnet` step reads the same file
via `global-json-file: global.json`, so one file governs both sides (U4).

## Lock-file regeneration commands

**Python** — regenerate all three from their respective inputs (`--universal`
is required because CI runs the backend job on both `ubuntu-latest` and
`windows-latest` from the same lock):

```
uv pip compile backend/requirements.txt --generate-hashes --universal --python-version 3.11 --output-file backend/requirements.lock
uv pip compile backend/requirements-runtime.txt --generate-hashes --universal --python-version 3.11 --output-file backend/requirements-runtime.lock
uv pip compile backend/requirements-build.txt --generate-hashes --universal --python-version 3.11 --output-file backend/requirements-build.lock
```

After regenerating, grep each lock for `.tar.gz` entries — `--require-hashes`
against a source distribution forces a local compile at install time, which
breaks reproducibility. Then prove the result by **import**, not by resolver
success: `import tree_sitter`, construct a `Language` from each pinned grammar
module, parse a trivial snippet, and `import sqlite_vec` — all inside `.venv`.

**.NET** — regenerating `packages.lock.json` after a `RuntimeIdentifier` change
must happen in this exact order, because setting the RID invalidates the
existing lock and `RestoreLockedMode=true` fails until it is regenerated:

```
dotnet restore frontend/AutomationAI.sln --force-evaluate
dotnet build frontend/AutomationAI.sln --configuration Release -p:RestoreLockedMode=true
```

The restore step must **not** carry `-p:RestoreLockedMode=true` — that is the
"restore unlocked" phase that rewrites both `packages.lock.json` files. Locked
mode resumes automatically on the next command that passes the flag.

## Never hand-edit a lock file

If a lock comes out wrong, fix the input file and regenerate. Every `.lock` /
`packages.lock.json` in this repository is machine-generated.
