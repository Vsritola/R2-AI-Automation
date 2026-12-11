# Milestone 1 Remediation Status

> **HISTORICAL — superseded at `c15e9c7`.** Filed away from `docs/verification/` at
> block `P4-C2`, 2026-08-17, per `V1_SLICE_MASTER_PLAN.md` §9's disposition table.
> `c15e9c7` (`P0-P`) committed decision `0017`, which descoped Bit9 and cut `M1-J` —
> the sole outstanding M1 item this document was tracking to closure. The defect
> register that is still authoritative is `MILESTONE_2_MASTER_OUTLINE.md` §1.3.
> Retained unmodified below this banner. Nothing here is current guidance.
>
> The file it supersedes for defect status now sits beside it, at
> `docs/history/m1-tier2-checklist.md`; the reference below is left as written.

This document supersedes `docs/verification/m1-tier2-checklist.md` for defect
*status* only. That file is deliberately left byte-for-byte intact as a
preserved evidence artifact: it cites commit SHAs (`4861628`, `dfef168`,
`158a33e`, `397b66e`, and others) whose resolvability is the basis of the
Milestone 1 verification record, and this project has a documented
fabrication-and-retraction history in that same record where evidence
integrity matters more than usual. Nothing in that file has been edited,
reformatted, or renumbered by this remediation pass.

This document was produced against `M1_VERIFICATION_REPORT_From_Fable.md`
(the Tier-2 architect audit) and records what that audit's remediation plan
(§7-8 of that report) actually closed in this session.

## Identifier mapping: defect ledger `D1`-`D5` -> `DEF-01`-`DEF-05`

The repository's own defect ledger (in `docs/verification/m1-tier2-checklist.md`,
"Open Milestone 1 defects") uses identifiers `D1` through `D5`. This collides
with the blueprint's own Decision register, which independently uses `D1`
through `D8` for unrelated architectural decisions (e.g. blueprint `D1` is
"UI framework", while the ledger's `D1` is "bare catch with no user-facing
error state" -- two entirely different things sharing one identifier).

To kill this ambiguity going forward, every citation in this document and in
all future sessions uses the `DEF-nn` form. The mapping is exact and
one-to-one:

| Original ledger ID | New ID | Subject |
|---|---|---|
| D1 | DEF-01 | Bare catch with no user-facing error state (`App.xaml.cs`) |
| D2 | DEF-02 | UI thread freeze during backend health polling (`BackendSupervisor.cs`) |
| D3 | DEF-03 | Socket option security on Windows (`bootstrap.py`) |
| D4 | DEF-04 | Installed application could not launch its own shipped backend (closed as fixed prior to this session, commit `4861628`) |
| D5 | DEF-05 | Backend writes mutable state into the hash-manifested install payload (`jobs.py`) |

The blueprint's Decision register (`D1`-`D8`) is unaffected and retains sole
ownership of the `D` namespace in all blueprint-referencing documents. Use
`DEF-nn` for the repository's own defect ledger in every future citation.

## Closures from this remediation session

**DEF-03 (Windows socket hardening) -- CLOSED.**
`backend/app/bootstrap.py` now sets `SO_EXCLUSIVEADDRUSE` on `sys.platform ==
"win32"` (guarded by `hasattr`, so the module still imports on POSIX, where
`SO_REUSEADDR` remains unchanged). Proven by
`test_bound_socket_sets_correct_option_for_current_platform` in
`backend/tests/test_bootstrap_port.py`, which asserts the real socket option
via `getsockopt` rather than inspecting source. Landed in the commit titled
"feat(backend): fail-closed auth, version single-source, Windows socket
hardening (F-02, F-06, F-18)".

**DEF-05 (mutable state in the hash-manifested payload) -- CLOSED.**
`backend/app/jobs.py` now resolves the SQLite database path via
`resolve_data_dir()`, which never returns a CWD-relative path: it honours
`AUTOMATIONAI_DATA_DIR` if set, else defaults to
`%LOCALAPPDATA%\AutomationAI\data` on Windows (with a `Path.home()` fallback
if `LOCALAPPDATA` is unset), else `~/.local/share/AutomationAI/data` on other
platforms. `JobStore` no longer performs filesystem work at `__init__` time;
the schema is created lazily on first real use. Proven by three new tests in
`backend/tests/test_jobs.py`: the env override is honoured, the default path
is absolute and not under the CWD, and constructing a `JobStore` creates no
directory until the first `create_job` call. Landed in the commit titled
"fix(backend): resolve data directory outside install payload, lazy JobStore
init (F-03, F-19; DEF-05)".

**DEF-01 (startup failures swallowed by a bare `catch { }`) -- CLOSED.**
Commit `9f1eff3` ("Block G: async backend supervisor lifecycle, honest failure
state, graceful shutdown"). `App.OnStartup` no longer contains a bare `catch`;
the window is shown first, backend startup is awaited, and every failure path
publishes a `ConnectionStatus.Failed` carrying a message, the log file path,
and Retry/Exit affordances that `MainWindow.xaml` renders as a banner (the
status bar's hardcoded "AutomationAI Ready" is gone, replaced by a binding to
the live connection state). Proven by
`BackendSupervisorLifecycleTests.UnlaunchableBackend_ReachesFailedState_WithoutHangingOrThrowing`,
which points the supervisor at a nonexistent executable and asserts it reaches
`Failed` with a non-empty message, a non-empty failure detail, a log path, the
observed `Connecting -> Retrying -> Failed` transition sequence, and no hang.

**DEF-02 (blocking `Start()` / sync-over-async on the UI thread) -- CLOSED.**
Same commit `9f1eff3`. `BackendSupervisor.StartAsync(CancellationToken)`
replaces the blocking `Start()`; there is no `.GetAwaiter().GetResult()`
anywhere in the supervisor. Proven by
`BackendSupervisorLifecycleTests.StartAsync_NeverBlocksTheCallingThread_WhileTheBackendLaunches`,
which drives startup from a single-threaded pumping `SynchronizationContext`
standing in for the WPF dispatcher and asserts the longest gap between pumped
messages stays under 250 ms while the real backend launches -- a dispatcher
latency measurement, not an "it eventually connected" assertion.

Also landed in Block G, in the same commit:

- **F-08:** stderr is drained via `BeginErrorReadLine` from the instant the
  process starts and stdout via a background `ReadLineAsync` loop after the
  handshake line, so a full OS pipe buffer can no longer block the backend
  mid-write and be misdiagnosed as a hang.
- **F-09:** `JobObject.AddProcess` returning false is now fatal -- the
  just-spawned child is killed and a `JobObjectAssignmentException` carrying
  `Marshal.GetLastWin32Error()` is thrown, so a silently lost
  `KILL_ON_JOB_CLOSE` can never void acceptance criterion 6 while still
  appearing to work. `Native/JobObject.cs` itself was not modified.
- **F-04/F-05/F-10:** `EnableRaisingEvents` plus `Exited` monitoring with a
  bounded-backoff restart (5 attempts, 250 ms doubling to 4 s), a fresh token
  and fresh handshake per attempt, and a rebuilt `IpcClient`; after the cap it
  lands in a terminal `Failed` state rather than looping forever. Proven by
  `BackendKilledExternally_IsRestarted_AndReconnectsUnderANewPid`, which kills
  the backend by pid and asserts reconnection under a different pid with a
  different bearer token.
- **Graceful-then-kill shutdown:** `StopAsync` attempts `POST /shutdown` with a
  ~3 s deadline, then `Kill(entireProcessTree: true)`, then waits. The Job
  Object remains the backstop, never the primary mechanism. Proven by
  `StopAsync_ExitsViaShutdownEndpoint_WhenTheBackendIsHealthy` and
  `StopAsync_FallsBackToKill_WhenShutdownEndpointIsUnavailable`.
- **DEF-05 completion:** the supervisor now sets `AUTOMATIONAI_DATA_DIR`
  explicitly in the child environment rather than relying on the backend's own
  fallback.

**Criterion 6 was not regressed.** The reap assertion in
`BackendIntegrationTests.RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping`
is unchanged in substance -- only the launch call moved from `Start(...)` to
`await StartAsync(...)` -- and it passes in the same run as the new lifecycle
tests. Both suites share a `DisableParallelization` xUnit collection because
they contend for the same named Job Object.

## Contract addition: `POST /shutdown`

Blueprint §3 describes its endpoint list as the *minimum* surface, so this is
an addition rather than a deviation, recorded here explicitly. `POST /shutdown`
sits behind the same `verify_bearer_token` dependency as every other protected
route, returns 202 immediately, and signals a graceful uvicorn shutdown by
setting `server.should_exit` -- it does not call `os._exit`. The path is
declared in `contracts/openapi.json` with the standard 401 `ErrorEnvelope`, and
`backend/tests/test_shutdown.py` asserts both the 401 and 202 contracts plus
the shutdown flag/server binding, without actually stopping the test server.

## F-16 and the deliberate M2 job-queue deferral

Commit `6089548` ("Block H: route every job write through the async writer
lock"). `/ingest`, `/generate`, `/verify`, `/repair`, and `/sitl/run` all called
the synchronous `job_store.create_job` from inside `async def` handlers,
bypassing the writer lock that `/jobs/dummy` used. All five now `await
create_job_async`. `docs/decisions/0007-job-queue-deferral.md` records the
honest limit of that fix: the true single-writer queue/executor implied by §3
is deliberately M2 work, and today two `POST /ingest` calls create two rows
that stay `queued` forever. Known and accepted, not an oversight.

## F-11: lockfiles landed

Commit `af47d8f` ("Block I: hash-locked backend dependency chain and locked
NuGet restore"). `backend/requirements.lock` is a generated, fully-transitive,
per-artifact-SHA-256 lock produced by:

```
uv pip compile backend/requirements.txt --generate-hashes --universal \
    --python-version 3.11 --output-file backend/requirements.lock
```

The backend CI gate installs from it with `pip install --require-hashes -r
backend/requirements.lock`; `backend/requirements.txt` remains the human-facing
pin list and carries the regeneration command. Both frontend build steps now
pass `-p:RestoreLockedMode=true` against the existing `packages.lock.json`
files. CI run `30667776153` on commit `af47d8f` was green across all four jobs,
including the hosted-runner locked restore.

## Acceptance criterion 2 -- still OPEN (BLOCKED on hardware)

The Bit9/AppLocker machine was not available during this session, so the
criterion-2 Process Monitor drill was **not run** and no evidence file was
produced. Nothing about it is recorded as passing. Still outstanding, to be run
in one non-elevated session against the installer artifact from CI run
`30667776153` (the first artifact containing both the DEF-05 data-dir fix and
the rewritten supervisor):

1. **Criterion 2:** install per-user, launch, exercise a real session with
   ProcMon filtered to the app's pids; capture zero executable-format writes to
   `%TEMP%` or anywhere on disk, and no unlisted binaries loaded.
2. **DEF-05 regression proof, same capture:** zero writes under the install
   root, the jobs database present in `%LOCALAPPDATA%\AutomationAI\data`, then
   uninstall and confirm the install root is absent.
3. **Re-verify criteria 1 and 6 against this artifact:** criterion 1 because
   `installer.iss` changed (admin override removed,
   `ArchitecturesInstallIn64BitMode` added), criterion 6 because Block G
   rewrote the entire reaping path. Same procedure as the archived drills, with
   post-kill zero proven by counted output rather than absent output.

Evidence is to be archived as
`docs/verification/evidence/m1-criterion-2-procmon.txt` and companions.
Criteria 1 and 6 remain accepted on their archived evidence in the meantime,
but that evidence predates the Block G rewrite of the reaping path.

## Correction to the "Correctly deferred to Milestone 5" section

`docs/verification/m1-tier2-checklist.md` states that dependency
pinning/lockfiles and license review were "correctly deferred to Milestone
5". That text is left unedited in that file (per the preservation rule
above), but it is **incorrect** and is corrected here:

- Blueprint §2 requires deterministic builds with all dependencies pinned via
  lockfiles at M1, not M5. Blueprint §11 requires license review of every
  dependency **at each milestone**, not deferred wholesale to a single pass.
- What is genuinely M5-scoped, per blueprint §15, is the *verification* that
  two independent rebuilds produce matching manifests -- a reproducibility
  proof, not the initial act of pinning -- and the final consolidated notices
  deliverable.

This session closed the M1-scope portion of that gap: `backend/requirements.txt`
was already pinned; `backend/pyproject.toml`'s `>=` ranges now match those
exact pins; `backend/requirements-build.txt` pins PyInstaller exactly
(`pyinstaller==6.21.0`, confirmed as the current latest via `pip index
versions pyinstaller`); both frontend `.csproj` files now generate and commit
`packages.lock.json` via `RestorePackagesWithLockFile`; and
`THIRD-PARTY-NOTICES` was rewritten this session to reflect the actual
shipped dependency set with explicit copyleft flags, rather than the prior
three-line template.

Two items were left open by that earlier session and are now both closed by
the Block I work recorded above:
- The transitive Python hash-locked lockfile (`--generate-hashes`) was
  deferred to the follow-up session; it now exists as
  `backend/requirements.lock` and is consumed by CI with
  `pip install --require-hashes`.
- `RestoreLockedMode` was deliberately withheld from CI until the
  `packages.lock.json` files had proven stable across at least one green CI
  run; that condition was met (run `30658849625`), so both frontend build
  steps now pass `-p:RestoreLockedMode=true`.

Nothing from F-11 remains open at M1 scope. What is still M5-scoped is the
two-rebuild byte-comparison *verification* of reproducibility, per blueprint
§15 -- the pinning itself is done.

## Outstanding acceptance criterion

Acceptance criterion 2 (Process Monitor evidence of zero `%TEMP%` executable
writes) remains the sole outstanding Milestone 1 criterion. It requires the
Enterprise App Control (Bit9) test machine and is user-scheduled hardware
work; see the BLOCKED section above for the exact drill sequence and the
artifact it must be run against.
