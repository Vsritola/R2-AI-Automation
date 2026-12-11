# 0059 — getting a changed file back to the engineer

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-08-18 |
| Authored at | `9118a5e` (planning session; no block executing) |
| Arises from | `0058` decision 5's candidate row, and the board reaching **zero actionable rows** |
| Touches | `0018` (the `frontend/**` freeze), `0058` decisions 3–6, `0027` decision 7 (the deferred parser change), `0010` (the identity ladder) |

## Context

`P6-E` closed `DEF-45` and with it Phase 6's exit criterion: a tester who cannot use a
command line can install, launch and drive the product end to end. It was driven on a
compiled installer. The board then held **47 rows `done`, 13 `cut`, zero `todo`**, and
`board.ps1` printed `NEXT: none actionable` — re-derived at this record's authoring,
along with `PASS: 62 rows` and a ledger with **0 OPEN** entries.

The planned slice is finished. What is not finished is the journey a plant engineer would
recognise. `0058` decision 3 made the product work on **its own copy**: **Add project**
copies a chosen directory into `<workspace>\projects\<name>`, and the engineer's own
folder is never opened for writing. That is safe by construction and it is why `P6-E` was
cheap. Its cost is stated in `0058` decision 5 — after Apply, the changed `.TcPOU` sits in
the workspace, not in the directory the engineer actually opens in TwinCAT.

`0058` deliberately named two mutually exclusive answers and built neither, instructing
that the choice be made before either is started:

- **Decision 5** — an export path out of the workspace.
- **Decision 6** — `0027` decision 7's deferred parser change, working on the real
  directory in place, which removes the need for a return path rather than building one.

This record makes that choice. It was put to the operator on 2026-08-18 with both costs
derived first-hand rather than taken from the earlier records, because one of those
records carries an estimate this session found to be wrong (Decision 6 below).

**The operator's answers, taken 2026-08-18:** build the export step; choose the
destination each time rather than remembering it; replace an existing file only after a
named confirmation, keeping a backup of what was replaced.

## Decision 1 — the round trip is built as an export out of the workspace

The product keeps working on its own copy. A new **Export project** action in the
launcher copies a workspace project's container files out to a directory the engineer
chooses. `0058` decision 3 is undisturbed: the engineer's directory is still never opened
for writing by the *product's own edit path*, and the only writes outside the workspace
are the ones the engineer explicitly asks for, at a destination they explicitly name.

**Reason.** It completes the round trip at a fraction of the cost and risk of Decision 6,
and it forecloses nothing — `0027` decision 7 remains the correct eventual answer and this
record does not shorten or lengthen the path to it.

The asymmetry is much larger than `0058` implies, and it is the substance of the choice:

| | Export (this record) | In place (`0027` decision 7) |
|---|---|---|
| Backend files changed | **none** | parsers + two files in lane `L1` |
| Lane `L1` touched | no | **yes** — `project_walk.py`, `incremental.py:61` |
| Path guards reopened | no | **yes** — `resolve_projects_root` (`project_walk.py:77-105`) |
| Frozen identity ladder (`0010`) | untouched | **input changes** |
| Public contract changed | none | **`Parser` Protocol** (`base.py:168-196`) |
| Test surface | new tests only | **16** existing test files reference `.parse(` / `unwrap(` |

## Decision 2 — the destination is chosen each time; nothing is remembered

Every export opens a folder picker. The product stores no default, no last-used path and
no link back to where a project was imported from.

**Reason, and it is a fact about the code rather than a preference.** Nothing today
records where a project came from. `ProjectImport.Copy(sourceDirectory, projectsRoot)`
(`MainWindow.xaml.cs:387`) takes the source as a **parameter**;
`ProjectImportResult` (`:309-346`) records `ProjectName`, `Destination`, `Copied` and
`Skipped` and **never the source**. The launcher persists nothing at all — a search of
`frontend/**` source for `Properties.Settings`, `ApplicationData`, `WriteAllText`,
`Registry` and isolated storage returns only three `LocalApplicationData` *path
resolutions* (`BackendLog.cs:67`, `BackendSupervisor.cs:216`, `:246`), no writer of any
settings file.

So remembering the source would mean **introducing persistence the product does not
have**, to save one folder pick. It would also make the default destination the
engineer's original project — the one place a mistake is most expensive. Asking each time
is both the cheaper build and the safer default, and this record prefers it on both
counts rather than treating it as a compromise.

## Decision 3 — the export is whole-project, because the launcher cannot know which files changed

**Export project** copies every container file of the chosen workspace project, not only
the ones an Apply touched.

**Reason — this is forced by the architecture, not chosen.** The launcher does not host
the UI. It hands the address to the user's default browser:
`Process.Start(new ProcessStartInfo(address) { UseShellExecute = true })`
(`MainWindow.xaml.cs:259`). The generate/apply conversation happens between that browser
and the backend; **no launcher code observes it**, and `AppliedCode`'s `files` list
(`routes/generate.py:551-640`) is returned to the page, never to the launcher.

The alternatives were considered and are worse for this slice. Having the backend export
would put a write **outside** `resolve_projects_root`'s containment (`project_walk.py:96`)
— a path guard, and a `run-block` §5 safety-critical surface — to obtain what a
launcher-side copy obtains without touching it. Having the launcher infer the changed set
from file timestamps is a guess presented as a fact, which is the failure shape this
repository keeps registering.

The set copied is `ProjectImport.SourceSuffixes` — `.TcPOU`, `.TcDUT`, `.TcGVL`
(`MainWindow.xaml.cs:378`), mirroring `SOURCE_SUFFIXES` at `project_walk.py:46`. Export
and import therefore move the same set, which is the property that makes a round trip
mean anything.

## Decision 4 — an existing file is replaced only after a named confirmation, and what it replaced is backed up first

Exporting into a directory that already holds files of the same name is the **normal**
case, because the useful destination is the engineer's own project folder. The export
therefore:

1. Computes the overwrite set **before writing anything**, and presents it — the count
   and the project-relative names — for an explicit yes. No file is replaced silently.
2. Copies every file it is about to replace into a dated backup directory under the
   product's own data directory first, and names that directory in the confirmation.
3. Writes only after the yes, and reports what was written, what was backed up, and what
   was skipped — both halves, per `0058` decision 3 requirement 4.
4. Refuses a destination that is inside the workspace projects root, or that is the
   project's own directory or an ancestor of it. `ProjectImport.IsSameOrBeneath`
   (`MainWindow.xaml.cs:514`) already decides exactly this and is reused rather than
   reimplemented.

**Reason.** Refusing on any existing file — the rule the *import* side uses
(`0058` decision 3 requirement 1) — is safe but defeats the purpose: saving back into
their own project would always fail. Overwriting silently is not acceptable for an
engineer's working files. The confirmation plus a backup is the only shape that serves
the use case without a silent destructive path.

**The backend's existing backup does not cover this.** `write_into_project` copies every
original under `<data dir>/backups/<job id>` before replacing (`apply.py:553-555`), with a
best-effort rollback. That protects the **workspace copy**. An export writes to a
destination the backend has never seen, so the export must take its own backup; the two
mechanisms are siblings, not one reused.

## Decision 5 — it ships entirely in the launcher; no backend file changes

`P7-A` changes **no file under `backend/`**. A block that finds it needs one has found a
plan-versus-reality contradiction and **halts** per `run-block` §7. In particular
`project_walk.py`'s guards are path guards and are not in this row's lane at any size.

## Decision 6 — `0027` decision 7's cost estimate is corrected, and in-place stays deferred

`0027` decision 7 costed its own deferred alternative as *"small in code — perhaps ten
lines."* `0058` decision 6 carried that forward unexamined. **The estimate understates the
change**, and this record corrects it in place of a later session rediscovering it at the
worst moment. Re-derived at this record's authoring:

- `parse` is not a function on one parser. It is declared on
  **`@runtime_checkable class Parser(Protocol)`** (`base.py:168-169`), with the method at
  `base.py:196`, and implemented **five** times — `st_parser.py:822`, `cpp_parser.py:41`,
  `csharp_parser.py:41`, `quickscript_parser.py:41`, `sql_parser.py:41`. Because
  conformance is structural, every implementation must keep matching the Protocol under
  mypy, including the four that **nothing outside `backend/app/parsers/` references**.
- The Protocol is typed into lane `L1`: `incremental.py:61` takes `parser: Parser`.
- `unwrap` (`twincat_unwrap.py:212`) has four call sites — `apply.py:333`, `:378`,
  `serializer_twincat.py:334`, `st_parser.py:837`.
- **16** test files under `backend/tests` reference `.parse(` or `unwrap(`.
- The reason the change is needed at all is unchanged and still exactly as `0027` states
  it: `_check_repository_relative` (`store.py:311-325`) refuses a `source_file` that is
  POSIX-absolute, drive-lettered, or contains a backslash at all, and `derive_node_id`
  (`models.py:153-178`) folds `file` into every node id.

None of this makes in-place wrong. It remains the correct eventual answer, exactly as
`0027` decision 7 and `0058` decision 6 record. It makes the sequencing obvious: it is a
block of its own, in a serial lane, against a frozen contract, and it should not be
started on a ten-line estimate.

## Decision 7 — board disposition: a new phase, one row

Phase 6's exit criterion is met, so this is not a Phase 6 row. Following the precedent
that a decision record opens a phase — Phase 5 by `0050`, Phase 6 by `0055` —
`PROGRESS.md` gains **Phase 7 — The round trip**, with a single row:

- **`P7-A`**, lane `L2`, `dep:P6-E`, `spec:docs/plans/v1-slice/P7-A.md`, `proof:-`.

This is a reversible bookkeeping choice that adds no public contract, decided in flight
under `V1_SLICE_MASTER_PLAN.md` §6.4 and recorded here; `board.ps1 -Check` is the test
that pins it.

The candidate at `PROGRESS.md`'s *Candidates — named, not yet owned* — *"Getting a
changed file back out of the product's workspace"* — is **promoted by this record** and
its text is replaced by a pointer to the row, per that section's own instruction.

## Decision 8 — `frontend/**` unfreezes, bounded to block `P7-A`, and more narrowly than `P6-E`'s

`0018` froze `frontend/**`. `0055` decision 2's exception was scoped to `P6-B` and is
spent; `0058` decision 4's was scoped to `P6-E` and is now spent likewise. This record
creates a third bounded exception, **scoped to `P7-A` alone**. `P7-A` may edit:

- `frontend/AutomationAI/MainWindow.xaml` and its code-behind
- `frontend/AutomationAI.Tests/**` — may gain tests, **may not lose or weaken one**

Everything else under `frontend/**` stays frozen — and unlike `P6-E`, that includes
**`Services/BackendSupervisor.cs` entirely**. No exception is needed there:
`ResolveProjectsDirectory()` is already `public static` (`BackendSupervisor.cs:265`), so
the export reads the workspace root by **calling** it. `Native/JobObject.cs`,
`Services/BackendLog.cs`, `App.xaml` and the five stub ViewModels stay frozen.

The importer precedent governs placement: the export code lives in `MainWindow.xaml.cs`
beside `ProjectImport`, because this record unfreezes that file by name and does not
unfreeze the rest. Its decidable parts are `static` so the tests reach them without an STA
thread or a live WPF window, exactly as `ProjectImport` and `FormatUiAddress` already are.

## Consequences

- The round trip a plant engineer would ask for is complete at v1.0: import a project,
  drive it, apply a change, take the changed project back to a folder of their choosing.
- Two copies of a project can exist and drift. That is inherent to Decision 1 and is the
  price of not taking Decision 6 now. The export's confirmation — which names what it is
  about to replace — is what keeps the drift visible at the moment it matters.
- The product gains its first write outside its own directories. It is gated on an
  explicit destination, an explicit confirmation and a backup, and it is in the launcher
  where the engineer can see it, not in the backend behind an HTTP call.

## What this record does not decide

- **Exporting only the files an Apply changed.** Decision 3 explains why the launcher
  cannot know them. Making it possible would mean either the backend exporting (a path
  guard) or the launcher observing the page's traffic (it does not host the page).
  Unowned, and not a candidate until something makes it cheap.
- **Remembering the destination or the import source.** Decision 2 refuses it for `P7-A`.
  If a later block adds launcher persistence for another reason, this becomes cheap and
  can be revisited then.
- **`DEF-47`** — the trailing newline dropped inside the `<Implementation>` CDATA. Its
  `0058` decision 8 disposition stands unchanged: registered, deliberately unowned,
  because it sits on the apply/serialisation gate — a `run-block` §5 safety-critical
  surface — so it owes a decision record whatever its size, and no TwinCAT installation
  was available to establish whether TwinCAT minds. Do not renumber around it.
- **The version drift**, and a correction to how it has been described. `API_VERSION =
  "1.0.0"` against `0.1.0` in `installer.iss:2` and `backend/pyproject.toml:7` has been
  carried as a defect-shaped candidate since `P6-D`. **`version.py`'s own docstring says
  they are different things** — *"the IPC contract version, not a release/package
  version"* — and requires `API_VERSION` to equal `info.version` in
  `contracts/openapi.json` and the `api_version` of the bootstrap handshake. The open
  question is therefore whether anything is wrong at all, and the likely disposition is a
  line of documentation rather than a changed number. Still unowned; recorded here so the
  next session does not open it as a defect.
- **The `/settings` stub, `supports_json_mode`, the five stub ViewModels, and the
  `0003-python-packaging.md` addendum.** All unowned, unchanged by this record.
- **`PROGRESS.md`'s `P6-B` row carrying a literal `U+0008`.** Unowned; correcting it
  rewrites a closed `done` row and stays the operator's call.
- **Environment cleanup** on the authoring machine — `p6d-orphaned-project\`,
  `data.pre-p6d\`, the local installer output and the installed product. Named in three
  consecutive handoffs, never in any block's lane, and not put in one here.
