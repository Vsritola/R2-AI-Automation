# Block

**`P7-A` — the round trip: get a changed project back out of the workspace and into a
folder the engineer chooses.** The product works on its own copy (`0058` decision 3), so
after Apply the changed `.TcPOU` sits in `<workspace>\projects\<name>` and not in the
directory the engineer opens in TwinCAT. This block closes that gap.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 7 |
| Lane | `L2` — UI. Launcher only. **No file under `backend/` changes** |
| Dep | `P6-E` — the workspace and **Add project** are what this exports out of |
| Proof | `ev:m2-p7a-export-round-trip.txt` — **the row ships `proof:-`; set the pointer by hand before the close** (see Close below) |
| Record | `0059` — created this row and this phase |
| Brief authored | 2026-08-18 (UTC), against `9118a5e`, in a planning session with no block executing |

**Execution is owed to a fresh session** per `run-block` §1.3.

## What this block is

`0058` decision 5 named the export path and deliberately did not build it. `0058`
decision 6 named the competing answer — working on the real directory in place, `0027`
decision 7's deferred parser change — and deliberately did not build that either,
instructing that the choice be made first. **`0059` made it: export.** Read `0059`
decisions 1–4 before starting; they fix the shape and this brief does not restate their
reasoning.

The block is small in code and unusually easy to get subtly wrong, because it is the
product's **first write outside its own directories**. Everything protective about it is
in the refusals and the confirmation, not in the copy loop.

## What ships

1. **An `Export project` action in the launcher.** Choose a workspace project, choose a
   destination folder, copy that project's container files out.
2. **The four refusals**, decided before anything is written:
   - the destination is inside the workspace projects root;
   - the destination is the project's own directory, or an ancestor of it;
   - the destination does not exist, or is not a directory;
   - no project is selected, or the workspace holds none.
3. **The overwrite gate.** Compute the set of destination files that would be replaced
   **before writing anything**; present the count and the project-relative names; write
   only after an explicit yes.
4. **The backup.** Every file about to be replaced is copied into a dated directory under
   the product's own data directory first, and that directory is named in the
   confirmation. This is the export's own backup — `apply.py:553-555`'s backup covers the
   workspace copy and does not reach a destination the backend has never seen
   (`0059` decision 4).
5. **Both halves reported** — copied, skipped, backed up — in one line on the launcher,
   the way `ProjectImportResult.Summary` already does (`MainWindow.xaml.cs:339-345`).
6. **xUnit tests** over every decidable part. The existing suite is the model:
   `WorkspaceProjectsTests.cs` reaches `ProjectImport`'s statics without an STA thread or
   a live WPF window, and the export's statics must be reachable the same way.

## The bounded unfreeze — the line, and where it is

`0059` decision 8. **Scoped to `P7-A` alone**, and narrower than `P6-E`'s was:

- `frontend/AutomationAI/MainWindow.xaml` and its code-behind — **may edit**
- `frontend/AutomationAI.Tests/**` — **may gain tests, may not lose or weaken one**

Everything else under `frontend/**` stays frozen, and that now includes
**`Services/BackendSupervisor.cs` entirely**. No exception is needed there: both resolvers
this block reads are already `public static` — `ResolveProjectsDirectory()` at `:265` and
`ResolveDataDirectory()` at `:208`. **Call them; do not touch that file.** `App.xaml`,
`Native/JobObject.cs`, `Services/BackendLog.cs` and the five stub ViewModels stay frozen.

The export code lives in `MainWindow.xaml.cs` beside `ProjectImport`, for the reason
`0058` decision 4 and `LauncherTests` already record for `FormatUiAddress`: this record
unfreezes that file **by name** and does not unfreeze the rest.

## Facts verified at authoring (2026-08-18, at `9118a5e`)

Re-derive every one of these in Phase 0. They were true at authoring; reality moves.

1. **The launcher does not host the page.** `MainWindow.xaml.cs:259` —
   `Process.Start(new ProcessStartInfo(address) { UseShellExecute = true })`. It therefore
   cannot know which files an Apply changed, which is why the export is whole-project
   (`0059` decision 3). Do not try to narrow it by timestamp.
2. **Nothing records where a project came from.** `ProjectImport.Copy` takes
   `sourceDirectory` as a parameter (`:387`); `ProjectImportResult` (`:309-346`) records
   `ProjectName`, `Destination`, `Copied`, `Skipped` and never the source. A search of
   `frontend/**` source for `Properties.Settings`, `ApplicationData`, `WriteAllText`,
   `Registry` and isolated storage finds only three `LocalApplicationData` path
   resolutions — `BackendLog.cs:67`, `BackendSupervisor.cs:216`, `:246` — and no writer of
   any settings file. **The launcher persists nothing.** Keep it that way
   (`0059` decision 2).
3. **The pieces already exist.** `ProjectImport.ListProjects(projectsRoot)` at `:524`
   enumerates the workspace projects; `ProjectImport.IsSameOrBeneath(candidate, ancestor)`
   at `:514` decides containment. **Reuse both.** A second containment helper in the same
   file is how two subtly different answers get shipped.
4. **The suffix set is shared.** `ProjectImport.SourceSuffixes` at `:378` is
   `.TcPOU`/`.TcDUT`/`.TcGVL`, mirroring `SOURCE_SUFFIXES` at `project_walk.py:47`. Export
   the same set import moves — that shared set is what makes the round trip mean anything.
5. **The picker is `Microsoft.Win32.OpenFolderDialog`** (`:204-211`), the .NET 8 WPF
   folder picker. It needs no `UseWindowsForms` and no new `PackageReference`. `P6-E`
   established this by compiling against it, not by reading docs.
6. **The seam to copy.** `OnAddProject` at `:209` is the shape to mirror: a thin handler
   that opens the dialog and calls a static that does the deciding. The button is
   `MainWindow.xaml:164`, `Click="OnAddProject"`, inside a horizontal `StackPanel` beside
   the `WorkspaceProjectsText` block — the natural place for a sibling control.
7. **`WorkspaceProjectsText`** (`:122-133`) already calls
   `ProjectImport.ListProjects(BackendSupervisor.ResolveProjectsDirectory())`. The project
   selector reads from the same call; do not introduce a second source of that list.

## Phases

**Phase 0 — re-derive.** Every fact above, first-hand. Confirm the `frontend/**` unfreeze
is `0059` decision 8's and that no earlier exception is being leaned on: `0055` decision 2
(`P6-B`) and `0058` decision 4 (`P6-E`) are both **spent**.

**Phase 1 — the decidable core, tests first.** The static that, given a project directory
and a destination, returns what would be copied, what would be replaced, and which refusal
fires. **No file writes in this phase.** Every refusal in `What ships` item 2 gets a test
before it gets an implementation.

**Phase 2 — the write, with its backup.** The copy, the backup of every replaced original,
and the report. Test that a failure part-way leaves the backup complete and says so —
follow `write_into_project`'s honesty about best-effort rollback (`apply.py:531-536`),
do not claim a transaction.

**Phase 3 — the shell.** The XAML control, the handler, the confirmation. Keep the handler
thin; anything decidable belongs in the static from Phase 1.

**Phase 4 — drive it.** Build the launcher and **run it.** Unit tests do not discharge
this: `DEF-43`, `DEF-44` and `DEF-45` are one lesson three times — a check that does not
execute the artifact proves nothing. Export `PlantLine` from the workspace to a scratch
directory, then export it **again** over the same directory to exercise the overwrite
gate, the confirmation and the backup. Capture the five artifacts enumerated below.
A full installer build and install is **not** required: this block changes no packaging
input's structure. **If that turns out to be false, halt** — it is a
plan-versus-reality contradiction, not a detail.

**Phase 5 — records.** `0059`'s candidate promotion is already done in the record; this
phase writes the evidence file and any `DEF-nn` the drill turns up.

**Close.** Preflight, then `scripts/close-block.ps1 -BlockId P7-A`. Run `-WhatIf` first and
read the mode line. **Set the row's `proof:` pointer to
`ev:m2-p7a-export-round-trip.txt` by hand before the close** — the row ships `proof:-` and
the script would otherwise derive `m2-p7a-close.txt`; `P6-E` and `P6-F` both had to do
this. Hold the turn from the moment that evidence file exists on disk until the row is
ticked, or the Stop guard trips reverse-drift.

## `OBSERVED:` is conferred, narrowly, and its artifacts are enumerated here

Conferred by this brief per `run-block` §6, for **UI behaviour only** — that the
confirmation appeared and named the right files. Everything else in Phase 4 is
machine-capturable and **may not** be written as an `OBSERVED:` line: filesystem listings
and SHA-256 comparisons are exportable, so export them.

Five artifacts, each recorded in the main evidence file by **SHA-256**, as `P6-E` did:

1. `p7a-export-before.txt` — destination listing with a SHA-256 per file, before export.
2. `p7a-export-after.txt` — the same listing after, proving each exported file's digest
   equals the workspace file's.
3. `p7a-backup.txt` — the backup directory listing with a SHA-256 per file, proving every
   replaced original is recoverable and matches the pre-export digest in artifact 1.
4. `p7a-dialog.txt` — the confirmation's text **read via UI Automation**, not transcribed.
   The tooling cannot export a screenshot (this is settled); it can read the window.
5. `p7a-refusals.txt` — each of the four refusals exercised, with the message each
   produced.

## Exit criteria

1. A project can be exported from the workspace to a chosen folder, and each exported
   file's SHA-256 equals the workspace file's — shown in the evidence, not asserted.
2. Exporting over an existing copy replaces files **only** after a confirmation that named
   them, and every replaced original is recoverable from the backup with a matching digest.
3. All four refusals fire, each with its own test and each exercised in the drill.
4. The export was driven through a **running launcher**, not only through xUnit.
5. `BackendSupervisor.cs` is unchanged — `git diff --stat` proves it — and no file under
   `backend/` changed.
6. Preflight exits 0. The xUnit count went up and no existing test was weakened or removed.

## Out of scope — named and left

- **Working on the project in place.** `0059` decision 6 — still deferred, still `0027`
  decision 7's parser change, in lane `L1` against the frozen identity ladder, and
  **materially bigger than `0027`'s "perhaps ten lines"**. Not this block at any size.
- **Exporting only the files an Apply changed.** `0059` decision 3 — the launcher cannot
  know them. Do not infer them from timestamps.
- **Remembering the destination, the import source, or any other setting.** `0059`
  decision 2. Adding persistence to the launcher is a separate decision.
- **`DEF-47`** — registered and deliberately unowned (`0058` decision 8, restated at
  `0059`). It sits on the apply/serialisation gate.
- **The version drift.** `0059` records that `version.py`'s docstring says `API_VERSION` is
  the IPC contract version and not a release version, so the likely answer is a line of
  documentation and not a changed number. Either way, unowned. **Do not touch it here.**
- **The `/settings` stub, `supports_json_mode`, the five stub ViewModels.**
- **Environment cleanup** on the authoring machine. Named in three handoffs, in no lane.

## Halt conditions

- Any change appears necessary under `backend/` (`0059` decision 5), or anywhere in
  `frontend/**` outside `MainWindow.xaml`, its code-behind, and the test project
  (`0059` decision 8).
- The export cannot be built without adding persistence to the launcher — that
  contradicts `0059` decision 2 and is a record, not an in-flight call.
- A containment case appears that `IsSameOrBeneath` decides differently from what this
  brief assumes. **Do not write a second helper.** That is a real finding about a path
  decision and it halts.
- Driving the built launcher turns out to require a full installer build after all,
  contrary to Phase 4.
