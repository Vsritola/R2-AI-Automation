# Block

**`P6-E` — close `DEF-45`: give the installed product a projects folder of its own, so a
tester who cannot use a command line can get past step one.** The launcher starts the
backend in a writable per-user workspace and gains an **Add project** action. No backend
file changes.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L2` — UI. **Not `L1`.** No file under `backend/app/graph/**` or `routes/ingest.py` is touched |
| Dep | `P6-D` — this block exists because `P6-D` drove the installed product and found `DEF-45` |
| Proof | `ev:m2-p6e-installed-ingest.txt` |
| Defect | `DEF-45`, `MILESTONE_2_MASTER_OUTLINE.md` §1.3 |
| Record | `0058` — created this row, authorised the bounded `frontend/**` unfreeze, and fixed the design |
| Brief authored | 2026-08-18 (UTC), against `8f3afe1`, in a planning session with no block executing |

**Execution is owed to a fresh session** per `run-block` §1.3.

## What this block is

`P6-D` installed the real product, launched it from its Start Menu shortcut, and the
journey stopped at step one: `AUTOMATIONAI_PROJECTS_DIR` is unset in an installed
product, ingest is refused outright when it is unset, and no in-product surface can set
it. Phase 6's exit criterion — *"a tester who cannot use a command line can install,
launch and drive the product end to end"* — is not met by the shipped artifact.

`0058` decides the fix. The short version: **the working directory was never pinned.**
`BuildStartInfo` only falls back to the frozen executable's own folder when the launch
request names no working directory, and exactly three call sites in the entire backend
read the working directory — all three being the projects-path logic itself. So the
launcher can point the backend at a writable workspace, put projects inside it, and
`0027` decision 7's containment rule is **satisfied rather than reopened**.

Read `0058` in full before Phase 1. It is 9 decisions and every one of them constrains
this block.

## What ships

1. A workspace resolver on `BackendSupervisor`, written as a sibling of the existing
   `ResolveDataDirectory()` (`:203-221`) and resolving the same way: an
   `AUTOMATIONAI_WORKSPACE_DIR` override if set and non-blank, else
   `%LOCALAPPDATA%\AutomationAI\workspace`, else the `UserProfile\AppData\Local`
   reconstruction that method already falls back to. Projects live at
   `<workspace>\projects`. Both directories are created if absent.
2. `BuildStartInfo` sets the child's working directory to `<workspace>` and adds
   `AUTOMATIONAI_PROJECTS_DIR` as a **fourth** declared variable beside the three it
   already sets (`:774-776`). Both are set **unconditionally**, overriding anything
   already in the environment — `0058` decision 9, and the reason is in there.
3. An **Add project** action in the launcher window: a native folder picker whose chosen
   directory is copied into `<workspace>\projects\<name>`, honouring the four
   requirements in `0058` decision 3 — refuse an existing name rather than merge or
   overwrite, do not follow symlinks or junctions out of the chosen tree, copy the
   `.TcPOU`/`.TcDUT`/`.TcGVL` containers rather than blind-copying an arbitrary tree, and
   report what was copied and what was skipped.
4. The launcher shows which projects are present in the workspace, so the tester knows
   what to type into the page's project field. The page takes a path **relative to the
   root**, forward-slashed — a project copied in as `MyPlant` is entered as `MyPlant`.
   This is a **should**, not a must: if it costs more than a list box, drop it and say so.
5. `docs/runbooks/target-machine-setup.md` §6 rewritten — `0058` decision 9 requires it in
   this same block. It stops prescribing the manual variable and the
   `<INSTALL>\backend\projects` layout, describes **Add project**, and states plainly that
   a previously-set user-scope `AUTOMATIONAI_PROJECTS_DIR` is now ignored.
6. `DEF-45` closed in the register, with `0058` decision 7's correction of its false
   premise recorded there rather than silently rewritten.

## The bounded unfreeze — the line, and where it is

`0018` froze `frontend/**`. `0055` decision 2's exception was scoped to `P6-B` and is
spent. `0058` decision 4 creates a second one, **scoped to this block alone**:

**May edit:** `MainWindow.xaml` and its code-behind; `App.xaml` and its code-behind;
`ViewModels/ConnectionStatusViewModel.cs`; `Services/BackendSupervisor.cs` **limited to
`BuildStartInfo` and the new resolver**; `frontend/AutomationAI.Tests/**` — may gain
tests, **may not lose or weaken one**; `docs/**`.

**Stays frozen, and touching it halts:** `Native/JobObject.cs`; `Services/BackendLog.cs`;
and inside `BackendSupervisor.cs` the lifecycle loop, the retry and backoff behaviour, the
Job Object wiring and the handshake parser. `provider.py:364-367` documents the backend
depending on the supervisor's Job Object `KILL_ON_JOB_CLOSE` (`JobObject.cs:66`), which is
why the line sits where it does.

**No backend file changes.** If this block finds it needs one, that is a
plan-versus-reality contradiction and it **halts** per `run-block` §7. `project_walk.py`'s
guards are path guards — a `run-block` §5 safety-critical surface — and are not in this
block's lane at any size.

## `OBSERVED:` is conferred, narrowly, and its artifacts are enumerated here

`run-block` §6 requires the designation to come from the plan and never from the executing
session. **It is conferred**, on the same grounds `0044` recorded for `P4-A` and `P6-D`'s
brief for `P6-D`: no test in this repository can prove what an installed product does at
runtime, and the browser tooling in this environment **cannot export a screenshot**.

It is conferred **only** for what a human reads on the launcher window and the page.
Every claim about what the *backend* did must come from a machine-written artifact, and
§6 requires those enumerated by filename here, each to be recorded with its SHA-256 in the
evidence file:

| Artifact | What it backs |
|---|---|
| `docs/verification/evidence/m2-p6e-installed-ingest.txt` | the assembled transcript — the row's proof file |
| `docs/verification/evidence/p6e-backend.txt` | the installed backend's own log — every request the page caused, and the absence of `ERR_INGEST_PATH_REJECTED` |
| `docs/verification/evidence/p6e-workspace.txt` | the workspace tree before and after **Add project**, and the `{app}` manifest comparison |
| `docs/verification/evidence/p6e-readback.txt` | a graph-store readback showing `source_file` values of the form `projects/<name>/…` |

An `OBSERVED:` line with no corresponding backend-log line is non-conforming. Prefer the
log line and drop the `OBSERVED:`.

The launcher window is readable via UI Automation — `ProcessIdProperty` to the window,
`ControlType::Edit` for the token field, `ControlType::Text` for prose. That is how
`P6-B` and `P6-D` backed their launcher claims and it is the route here.

## Facts verified at authoring (2026-08-18, at `8f3afe1`)

Re-derive every one of these in Phase 0. **Do not cite this brief as evidence for any of
them.**

1. `BackendSupervisor.BuildStartInfo` reads `request.WorkingDirectory` (`:737`) and falls
   back to `Path.GetDirectoryName(executable)` **only** when that is empty and the backend
   is frozen (`:746-749`). It sets exactly three environment variables (`:774-776`).
2. `StartAsync` already exposes `workingDirectory` as a public optional parameter
   (`:235-238`); `App.xaml.cs:70` calls `StartAsync()` with none. Three existing xUnit
   tests already pass one — `BackendIntegrationTests.cs:61`,
   `BackendSupervisorLifecycleTests.cs:134`, `:184`, `:270`.
3. **Exactly three backend call sites read the working directory**, all projects-path
   logic: `project_walk.py:92`, `:148`, `context/sources.py:138`. `grep -rn
   'Path.cwd()\|os.getcwd()\|os.chdir' backend/app/` returns those and nothing else.
4. The bundled backend's other resources are module-file-relative and therefore live in
   PyInstaller's `_internal`, indifferent to the working directory: `main.py:126`
   (`UI_DIR`) and `llm/structured.py:45` (`PROMPTS_DIR`). There are no relative path
   literals in `backend/app/`, and the Structured Text parser is hand-written, so there is
   **no grammar file to locate** — `W6-A` cut the tree-sitter wrappers.
5. `ResolveDataDirectory()` (`:203-221`) is the shape the new resolver copies: env
   override, then `LocalApplicationData`, then a `UserProfile\AppData\Local`
   reconstruction.
6. **No C# source names a projects root.** `grep -rn 'PROJECTS_DIR\|ProjectsDir'
   frontend/ --include=*.cs --include=*.xaml` exits **1** with empty output. That is the
   passing form of an absence check and it is what `DEF-45` rests on.
7. `frontend/AutomationAI/Views/` **does not exist** — `P6-B` deleted it. Five stub
   ViewModels remain (`CodeReviewViewModel.cs` 7 lines, `DashboardViewModel.cs` 8,
   `GraphViewModel.cs` 8, `SettingsViewModel.cs` 9, `WorkspaceViewModel.cs` 8). **Leave
   them alone** — see Out of scope.
8. `net8.0-windows`, `UseWPF`, `RuntimeIdentifier=win-x64` (`AutomationAI.csproj:5,8,11`).
   .NET 8 ships `Microsoft.Win32.OpenFolderDialog` for WPF — **verify this first-hand in
   Phase 1 before designing around it.** If it is absent, the fallbacks are
   `UseWindowsForms` with `FolderBrowserDialog`, or `IFileOpenDialog` with
   `FOS_PICKFOLDERS`. Choosing among them is reversible and adds no public contract, so
   §6.4 covers it — name the test that pins it and record it.
9. **30 xUnit tests** across 7 files (23 `[Fact]`/`[Theory]` attributes; the difference is
   `[InlineData]`). Re-derive the count from a run, not from this line.

## Phases

**Phase 0 — re-derive.** Every fact above. Confirm `git status -sb`, the board, and that
`DEF-45` is still open. Confirm the previous session's RC-4 verdict commit is still
unpushed and will ride out with this block's close.

**Phase 1 — the resolver and `BuildStartInfo`.** Items 1 and 2 of *What ships*. Verify
`OpenFolderDialog`'s availability here, before Phase 2 depends on it.

**Phase 2 — Add project.** Item 3, with all four requirements of `0058` decision 3. Item
4 if it stays cheap.

**Phase 3 — tests.** The resolver's three branches; that `BuildStartInfo` sets four
variables and a working directory; that a pre-existing `AUTOMATIONAI_PROJECTS_DIR` is
overridden; and the copy's refusals — existing name, junction escape, unexpected
extension. Tests may only be added.

**Phase 4 — drive the installed product.** This is the phase that matters and it is not
optional. `DEF-43`, `DEF-44` and `DEF-45` are one lesson three times over: **a check that
does not execute the artifact proves nothing.** Build the installer, install it as a user
would, launch from the **Start Menu shortcut**, use **Add project** to bring in a copy of
`PlantLine`, and ingest it through the product's own page with no environment variable set
by hand anywhere. Then confirm the manifest still describes `{app}` — the win `0058`
decision 2 claims.

Take the journey as far as browse-to-a-POU. **A real model call is not authorised by this
block** — `0057`'s Scope is `P6-D` alone, exactly as `0044`'s was `P4-A` alone, and that
misreading is why `0057` had to exist. Generation and Apply are `P6-D`'s proof, not this
block's; if you want them again, that is a new record.

**Phase 5 — records.** Runbook §6 (item 5), `DEF-45` closed with `0058` decision 7's
correction (item 6), evidence assembled.

**Close.** Preflight, then `scripts/close-block.ps1 -BlockId P6-E`. Run `-WhatIf` first
and read the mode line.

## Exit criteria

1. A user who has never opened a terminal can install the product, launch it from the
   shortcut, add a project through the window, and ingest it through the page. **Driven,
   not inferred.**
2. No environment variable is set by hand at any point in criterion 1.
3. `{app}`'s manifest still describes `{app}` after a project has been added.
4. `source_file` values read back from the store are relative and forward-slashed.
5. Test count rises; none removed or weakened. Preflight exits 0.
6. Runbook §6 describes the shipped mechanism, not the retired one.
7. No backend file is modified. `git diff --cached --name-only` proves it at close.

## Out of scope — named and left

- **Getting a changed file back out of the workspace.** `0058` decision 5 defers it to a
  candidate row. Do not build an export path here.
- **Working on the engineer's project directory in place.** `0058` decision 6; still
  `0027` decision 7's deferred parser change, still lane `L1`, still frozen identity
  ladder.
- **The five stub ViewModels.** Dead but harmless. Deleting them is not this block's work.
- **The version drift** (`API_VERSION = "1.0.0"` vs `0.1.0` in `installer.iss:2` and
  `backend/pyproject.toml:7`), **the `/settings` stub**, **`supports_json_mode`**. All
  unowned; `0058` explicitly does not decide them. `/settings` in particular does **not**
  gain persistence here — the projects root is deployment configuration set by the
  launcher, not a runtime setting.
- **`DEF-46`** — that is `P6-F`. **`DEF-47`** — registered and deliberately unowned.

## Halt conditions

Halting is a successful outcome. Halt and hand back if:

- Any backend file needs to change.
- Any frozen part of `BackendSupervisor.cs` needs to change.
- The workspace move breaks something Phase 0's facts said it would not — that is a
  genuine plan-versus-reality contradiction and `0058` decision 1 is wrong, which is
  worth knowing immediately.
- `Add project` cannot satisfy `0058` decision 3's four requirements without a design this
  brief did not name.
