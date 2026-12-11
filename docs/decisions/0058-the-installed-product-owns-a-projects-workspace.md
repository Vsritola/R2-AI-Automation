# 0058 — the installed product owns a projects workspace

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-08-18 |
| Authored at | `8f3afe1` (planning session; no block executing) |
| Arises from | `DEF-45`, `DEF-46`, `DEF-47` — the three findings of block `P6-D` |
| Touches | `0018` (the `frontend/**` freeze), `0055` decision 2 (the spent exception), `0027` decision 7 (the containment rule), `0010` (the identity ladder) |

## Context

`P6-D` installed the real ISCC-compiled product, launched it from its Start Menu
shortcut, and drove the v1.0 journey through it. **The journey stopped at step one.**
`AUTOMATIONAI_PROJECTS_DIR` is unset in an installed product, `project_walk.py:85-89`
refuses ingest outright when it is unset, and no C# source under `frontend/**` names a
projects root — `grep -rn 'PROJECTS_DIR\|ProjectsDir' frontend/ --include=*.cs
--include=*.xaml` exits 1 with empty output, re-derived at this record's authoring.

Phase 6's exit criterion is *"a tester who cannot use a command line can install, launch
and drive the product end to end."* `DEF-45` means the shipped artifact does not meet it.
The board is simultaneously exhausted — 45 rows `done`, 15 `cut`, zero `todo`. Those two
facts are in direct tension and no row existed to resolve it. This record resolves it.

The operator's answer, taken 2026-08-18: **fix it in the product**; the product keeps its
own copy of a project rather than working on the engineer's folder in place; getting a
changed file back out is named, not built.

## Decision 1 — the backend's working directory moves to a writable per-user workspace

The launcher starts the backend with its working directory set to
`%LOCALAPPDATA%\AutomationAI\workspace`, a **sibling of the existing `data\`**, and sets
`AUTOMATIONAI_PROJECTS_DIR` to `<workspace>\projects`. Both directories are created if
absent.

**Reason — the working directory was never pinned, and almost nothing depends on it.**
`DEF-45`'s register entry asserted that `0027` decision 7's containment rule forces the
projects root into `{app}\backend`, "the read-only install payload". That premise is
false and decision 7 correct; see Decision 7 below. Measured at this record's authoring:

- `BackendSupervisor.BuildStartInfo` resolves the working directory from
  `request.WorkingDirectory` and only **falls back** to the executable's own folder when
  that is empty *and* the backend is frozen (`BackendSupervisor.cs:737`, `:746-749`).
  `StartAsync` has taken a `workingDirectory` parameter all along
  (`BackendSupervisor.cs:235-238`), and three existing xUnit tests already pass one.
  The seam exists and is exercised; nothing new is being invented.
- **Exactly three call sites in the whole backend read the working directory**, and all
  three are the projects-path logic itself: `project_walk.py:92` (the containment check),
  `project_walk.py:148` (`relative_to`, producing the form the store requires), and
  `context/sources.py:138` (resolving a stored relative source path). `grep -rn
  'Path.cwd()\|os.getcwd()\|os.chdir' backend/app/` returns those three lines and nothing
  else.
- Everything else the bundled backend needs resolves from its own module file, so it
  lives inside PyInstaller's `_internal` and is indifferent to the working directory:
  `UI_DIR = Path(__file__).resolve().parent / "ui"` (`main.py:126`) and
  `PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"`
  (`llm/structured.py:45`). The data directory is already an environment variable
  (`BackendSupervisor.cs:776`). There are no relative path literals — a grep for
  `Path("…")` and `open("…")` with a relative argument returns nothing — and the
  Structured Text parser is hand-written, so there is **no grammar file to locate**
  (`W6-A`, the tree-sitter wrappers, was cut).

**Consequence, stated so it is not rediscovered.** With the working directory at
`<workspace>`, a project imported as `PlantLine` is recorded with `source_file` values of
the form `projects/PlantLine/…` — relative, forward-slash, and therefore accepted by
`_check_repository_relative` (`store.py:311-325`) unchanged. Node identities under an
installed product will differ from those built from the source tree's
`testdata/project/PlantLine`. That is already true of any two different roots and is not
a new property; it is written down because it is the kind of thing a later session
notices and mistakes for a defect.

## Decision 2 — the workspace is a sibling of the data directory, not inside it

`<workspace>` is **not** placed under `AUTOMATIONAI_DATA_DIR`.

**Reason.** `P6-C` built the write-containment pytest — the one obligation the board
gated on shipping — as the assertion that the backend writes nothing outside the **union**
of the data directory and the project directory under test. Nesting projects inside the
data directory would collapse that union into a single term and the test would keep
passing while asserting materially less. A containment test that cannot fail is the
failure shape this repository has now hit three times (`DEF-43`, `DEF-44`, `DEF-45`: the
artefact nobody executed, the gate that passes either way). The two halves stay distinct.

**A second consequence, unlooked-for and worth stating.** The runbook's current layout
puts project source inside `{app}`, and `docs/runbooks/target-machine-setup.md` §6 already
records what that costs: `installer/manifest.json` describes `{app}`, so *"expect the
manifest to stop matching `{app}` once a project is copied in, and do not treat that as
tampering."* The runbook was right to warn, and the warning was a symptom. Decision 1
removes the cause — project source leaves the manifested payload entirely, and the
manifest keeps describing `{app}` for the life of the install. On a Bit9 machine, where
the manifest is the story, that is not a side benefit.

## Decision 3 — the product works on its own copy; the engineer's directory is never opened for writing

The launcher gains an **Add project** action: a native folder picker, whose chosen
directory is **copied** into `<workspace>\projects\<name>`. The product then reads and
writes only that copy. The engineer's original directory is never opened for writing at
any point.

**Reason.** It is the honest description of what the product can do today, and it is
safe by construction — `P6-D` already worked this way by hand, and the repository's own
`testdata/project/PlantLine` was verifiably untouched by a drill that applied a real
model-authored change. The cost is that a changed file ends up in the workspace rather
than in the engineer's project; see Decision 5.

**The copy is a new path-handling surface and carries named requirements**, because a
folder picker's output is user-supplied input:

1. Refuse a target name that already exists under `<workspace>\projects` rather than
   merging or overwriting; require an explicit replace.
2. Do not follow directory symlinks or NTFS junctions out of the chosen tree.
3. Copy only the three container extensions plus whatever a project needs to be
   coherent; do not blind-copy an arbitrary tree. `SOURCE_SUFFIXES` is
   `.TcPOU`/`.TcDUT`/`.TcGVL` (`project_walk.py:46`).
4. Report what was copied and what was skipped. A silent partial copy would present as
   an ingest that finds fewer files than the engineer expects.

These are requirements on the block, not decisions deferred to it.

## Decision 4 — `frontend/**` unfreezes, bounded to block `P6-E`

`0018` froze `frontend/**` for the v1.0 slice. `0055` decision 2 created a bounded
exception **scoped to `P6-B`**, and that exception is spent. This record creates a second
bounded exception, **scoped to `P6-E` alone**. `P6-E` may edit:

- `frontend/AutomationAI/MainWindow.xaml` and its code-behind
- `frontend/AutomationAI/App.xaml` and its code-behind
- `frontend/AutomationAI/ViewModels/ConnectionStatusViewModel.cs`
- `frontend/AutomationAI/Services/BackendSupervisor.cs`, **limited to `BuildStartInfo`
  and a new workspace/projects resolver written as a sibling of the existing
  `ResolveDataDirectory()` (`:203-221`)**
- `frontend/AutomationAI.Tests/**` — may gain tests, **may not lose or weaken one**

Everything else under `frontend/**` stays frozen. In particular `Native/JobObject.cs`,
`Services/BackendLog.cs`, and — inside `BackendSupervisor.cs` — the lifecycle loop, the
retry and backoff behaviour, the Job Object wiring and the handshake parser **stay
frozen**. `provider.py:364-367` documents the backend depending on the supervisor's Job
Object `KILL_ON_JOB_CLOSE` (`JobObject.cs:66`); that dependency is why `0055` decision 2
drew the line where it did and it is undisturbed here.

**Why the supervisor is unfrozen at all, when a cheaper route exists.** The environment
variable would inherit into the child without touching the supervisor: `UseShellExecute`
is `false`, so `startInfo.EnvironmentVariables` begins as a copy of the launcher's own
environment, and `0055` decision 5 already relies on exactly that for the LiteLLM
variables. Setting it in `App.xaml.cs` would work and would keep `BackendSupervisor.cs`
frozen. **It is refused because it hides the mechanism.** `BuildStartInfo` is the one
place that declares what environment the backend runs under; a reader who finds three
variables there and a fourth arriving invisibly by inheritance is the reader who wrote
`DEF-45`'s register entry. The projects root is now load-bearing for whether the product
functions at all, and it belongs beside the other three.

## Decision 5 — getting a changed file back out is named, not built

After Apply, the changed container sits in `<workspace>\projects\<name>`. Returning it to
the engineer's own directory is **out of scope for `P6-E`** and becomes a candidate row.

**Reason.** The exit criterion is install, launch and drive end to end; Apply into the
workspace satisfies it literally. Adding an export path in the same block roughly doubles
it and mixes a new user-facing feature into a defect fix. Recorded rather than assumed so
that the next session reads a decision, not an omission.

## Decision 6 — working on a project in place remains deferred

`0027` decision 7's alternative — an optional "record it under this name" parameter on
`parse()` and `unwrap()`, separating read-location from recorded identity — **stands
unbuilt and owed**, exactly as `0027` recorded it. It is the correct eventual answer and
this record does not shorten the path to it.

It is not taken now because it alters the parser's public interface and the input to the
frozen identity ladder (`0010`), in lane `L1`, for a benefit Decision 3 obtains without
touching any of them.

## Decision 7 — `DEF-45`'s register entry carried a false premise, corrected here

`DEF-45` closes with: *"note that `0027` decision 7's containment rule additionally
requires the chosen root to sit inside the backend's working directory (`{app}\backend`),
which is the read-only install payload."*

The rule is stated correctly; **the parenthetical is not a consequence of it.**
`{app}\backend` is only where the working directory lands *by fallback* when nobody sets
one. Decision 1 sets one. The containment rule is then **satisfied** — the projects root
genuinely is inside the working directory — rather than reopened, and nothing is written
into the hash-manifested payload.

The register entry is amended in place with a dated correction rather than rewritten, per
this repository's practice of not silently restating a superseded conclusion. The
correction matters because the false premise steered toward the expensive fix: it implies
either reopening a path guard or taking `0027`'s deferred parser change, and neither is
needed.

## Decision 8 — board disposition of the three `P6-D` findings

| Finding | Disposition |
|---|---|
| `DEF-45` | Row **`P6-E`**, lane `L2`, dep `P6-D`. Brief `docs/plans/v1-slice/P6-E.md` |
| `DEF-46` | Row **`P6-F`**, lane `L4`, dep `-`. Brief `docs/plans/v1-slice/P6-F.md` |
| `DEF-47` | **Registered, deliberately unowned.** No row |

`DEF-47` — the trailing newline dropped from inside the `<Implementation>` CDATA — is not
promoted. It is the smallest of the three and it sits on the apply/serialisation gate, a
`run-block` §5 safety-critical surface, so it owes a decision record whatever its size;
and `P6-D` could not establish whether TwinCAT minds, because no TwinCAT installation was
available. Promoting it would mean building a fix to a frozen surface without being able
to state what the fix is worth. It stays open in the register with that reasoning
attached.

## Decision 9 — the launcher sets the working directory and the projects root as a matched pair, and overrides any pre-existing value

The workspace resolves exactly as the data directory already does
(`BackendSupervisor.cs:203-221`): an `AUTOMATIONAI_WORKSPACE_DIR` environment variable if
set and non-blank, otherwise `%LOCALAPPDATA%\AutomationAI\workspace`, otherwise the
`UserProfile\AppData\Local` reconstruction the existing method already falls back to. The
override exists for the same reason `AUTOMATIONAI_DATA_DIR`'s does — it is what makes the
xUnit tests able to run against a temporary directory instead of the developer's real
profile.

The launcher then sets `AUTOMATIONAI_PROJECTS_DIR` **unconditionally**, overriding any
value already present in the environment.

**Reason — and this is the trap this decision exists to close.** The two values are only
meaningful together: `resolve_projects_root` refuses a root that is not inside the
working directory (`project_walk.py:96-100`).
`docs/runbooks/target-machine-setup.md` **§6** — *"Put a project where the product can
read it"*, the section that actually carries this, not §3 — instructs the commissioning
engineer to create `<INSTALL>\backend\projects\`, copy the project in, and set
`AUTOMATIONAI_PROJECTS_DIR` to **either** the relative `projects` **or** the full
`<INSTALL>\backend\projects` path, calling both equivalent (`:176-177`). They are
equivalent only while the working directory is `{app}\backend`. After Decision 1 they
diverge: the relative form silently keeps working, because
`(cwd / root).resolve()` re-anchors it to the new workspace and lands exactly where the
launcher puts projects — while the absolute form points outside the new working
directory and is refused, turning a documented, working setup into a `400` at ingest.

**A pre-existing value cannot be honoured safely, because the launcher cannot tell which
of the two shapes the engineer used**, and one of them is now wrong. Only the launcher
can guarantee the pair is consistent, so only the launcher sets either.

**`P6-E` must update the runbook in the same block.** §6 stops prescribing the manual
variable and the `<INSTALL>\backend\projects` layout, and describes **Add project**
instead; it must state plainly that a previously-set user-scope value is now ignored. A
runbook left describing the retired mechanism is a worse outcome than the defect being
fixed.

## What this record does not decide

- **Whether `P6-E` may change any backend file.** It may not. The whole point of
  Decision 1 is that no backend change is required; a block that finds it needs one has
  found a plan-versus-reality contradiction and **halts** per `run-block` §7. In
  particular `project_walk.py`'s guards are path guards — a `run-block` §5
  safety-critical surface — and are not in `P6-E`'s lane at any size.
- **The version drift.** `API_VERSION = "1.0.0"` against `0.1.0` in `installer.iss:2` and
  `backend/pyproject.toml:7`, observed live at `P6-D` as `API 1.0.0` on an install rooted
  at `app-v0.1.0`. Still unowned.
- **The `/settings` stub.** `routes/settings.py:15-17` echoes its input and stores
  nothing. `P6-E` does **not** make it persist anything; the projects root is deployment
  configuration set by the launcher, not a runtime setting. Still unowned.
- **`supports_json_mode`.** Unowned.
- **A settings surface for relocating the workspace.** Decision 9 fixes how the
  workspace resolves; exposing that in `/settings` or in the launcher window is not in
  scope.
