# Milestone 1 Verification Checklist (Corrected)

> **HISTORICAL — superseded at `315de46`.** Filed away from `docs/verification/` at
> block `P4-C2`, 2026-08-17, per `V1_SLICE_MASTER_PLAN.md` §9's disposition table.
> `315de46` added `m1-remediation-status.md`, which supersedes this file **for defect
> status only**; `c15e9c7` (`P0-P`, decision `0017`) then cut `M1-J` and closed out
> what remained.
>
> **This file is on `MILESTONE_2_MASTER_OUTLINE.md` §7 item 4's forbidden-files list,
> and it still is.** That rule is lifted **once and narrowly** by `docs/decisions/0049-the-repository-record-and-the-tag.md`
> decision 1, for exactly three edits on exactly this one file: the `git mv` into
> `docs/history/`, this banner, and repointing the dangling `HANDOFF_TO_PLAN.md`
> reference that `P0-K` found and correctly reported rather than edited. **Every
> other byte below is unchanged**, and the rest of §7 item 4's list — the evidence
> directory, `BLUEPRINT_V2_4.md` — is unaffected and still binds.

This file previously marked every item complete. That was wrong: several items were
asserted without ever being executed, which the blueprint (Section 15) explicitly
forbids. Corrected below with separate Implemented and Demonstrated columns and
an evidence note for each row.

Legend:
IMPL = code exists and is believed correct
DEMO = the acceptance criterion was actually executed and evidence captured

| # | Criterion | IMPL | DEMO | Evidence |
|---|---|---|---|---|
| 1 | Per-user install without admin, lands in LOCALAPPDATA AutomationAI app-semver | yes | yes | Fully closed with a real end-to-end drill. In a re-verified non-elevated shell (Medium Mandatory Level S-1-16-8192, both Administrators SIDs deny-only, net session access denied), the real CI artifact was fetched via `gh run download 30408529126 -n AutomationAI-Setup -D installer/Output` (26,655,236 bytes, SHA-256 0DA7079DD2C6AF1A4028AB250357F6DD9043612A1934FFF2BBCC2A9ED861104D), installed silently (`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=...`), exit code 0. The real Inno Setup log confirms `Administrative install mode: No` and `Directory for uninstall files: C:\Users\<user>\AppData\Local\AutomationAI\app-v0.1.0`, matching the required layout exactly. Real directory listing confirmed both AutomationAI.exe and backend\AutomationAIBackend.exe present (99 files total) plus a Start Menu shortcut. Silent uninstall (`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART`) returned exit code 0 and the install root and shortcut were both confirmed absent afterward. See docs/verification/evidence/m1-criterion-1-install-drill.txt for the full machine-captured transcript. |
| 2 | Process Monitor shows zero TEMP executable writes | no | no | Not yet run. An installer now exists (previously blocking this), so this is unblocked, but Process Monitor is a Bit9-test-machine activity and was not run this session. |
| 3 | Authenticated round trip IPC call plus cancellable dummy job demonstrated | yes | yes | Fully closed. frontend/AutomationAI.Tests/BackendIntegrationTests.cs spawns the real Python backend as a subprocess via BackendSupervisor (not the FastAPI TestClient), reads the real stdout bootstrap handshake, and over a live socket: (1) calls GetHealthAsync and asserts a real HTTP 200 response, (2) calls the same /settings endpoint with no Authorization header using a separate plain HttpClient and asserts a real HTTP 401, proving the bearer token is enforced across the actual process boundary rather than just in-process, (3) submits a real dummy job via SubmitDummyJobAsync, cancels it via CancelJobAsync, and asserts state equals cancelled from the live response, and (4) disposes the supervisor and asserts Process.GetProcessById throws ArgumentException for the former BackendPid, proving the Job Object actually reaped the real process. Verified locally: dotnet test reported 9 of 9 passed (up from 8), confirmed no leaked python.exe process afterward via tasklist. Verified in CI: GitHub Actions run 30468428830 (commit 397b66e) completed with conclusion success, with the Tier-1 Handoff Gate Frontend job (which runs this exact test on a windows-latest runner after installing backend/requirements-runtime.txt) reporting conclusion success. |
| 4 | CI green plus installer artifact plus SHA-256 manifest emitted | yes | yes | Fully closed. CI run 30408529126 (commit 158a33e, pushed to main) completed with overall conclusion success. All three jobs green: Tier-1 Handoff Gate Backend, Tier-1 Handoff Gate Frontend, and Release Installer and SHA-256 Manifest Generation, the last one running the full pipeline (PyInstaller build, dotnet Release build, choco install of Inno Setup, ISCC compile, manifest generation) end to end on a fresh windows-latest runner in 2m8s with zero failed steps. gh run view confirms both AutomationAI-Setup and manifest artifacts were uploaded and are attached to the run. This is the authoritative proof: not a local approximation, the actual CI workflow produces the installer artifact and manifest exactly as the blueprint requires. |
| 5 | Startup succeeds while preferred port is deliberately occupied | yes | yes | Fully closed. backend/tests/test_bootstrap_port.py contains two tests. The unit-level test binds and holds an unrelated port open, then calls get_bound_socket_and_port(0) directly and asserts the returned port differs and is greater than zero. The cross-process test binds and holds a port open, then spawns the real backend as a subprocess with PORT=0, reads the real stdout handshake, asserts the reported port differs from the held port, and performs a real HTTP GET to /health on that reported port with a bounded retry loop (added after a real race condition was found: the bootstrap handshake is printed before uvicorn.Server.run() actually starts listen()-ing on the socket, which raced and failed as Connection Refused on the Linux CI runner during the first push; fixed with a 10 second bounded poll matching the same retry pattern BackendSupervisor.cs already uses, not by touching bootstrap.py). Verified locally: pytest backend/tests passed 14 of 14 (up from 9). Verified in CI: GitHub Actions run 30468428830 (commit 397b66e) shows the Tier-1 Handoff Gate Backend job with conclusion success, running this exact test on ubuntu-latest. |
| 6 | Force killing the frontend reaps the backend within seconds | yes | yes | Fully closed, and closed against the *installed* build rather than the local Release build the criterion originally scoped, which is the stronger form of the claim. It only became executable at all once D4 was fixed, because the pre-fix installed build started no backend to reap. JobObjectTests.cs proves JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE against a synthetic child process (cmd.exe), and BackendIntegrationTests.cs (criterion 3 above) proves the real Python backend is reaped when the supervisor is disposed programmatically, but both of those are cooperative paths. The literal scenario this criterion describes, an external taskkill /F against the running AutomationAI.exe (which bypasses OnExit/Dispose entirely, leaving JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE as the only possible reaping mechanism), has now been executed for real. In a re-proved non-elevated shell the CI artifact of run 30500387793 (commit 4861628) was installed silently and the installed AutomationAI.exe was launched from the install root as PID 10268; it spawned the shipped frozen backend as PID 27504 with ParentProcessId asserted equal to 10268, listening on 127.0.0.1:51867, with GET /health returning a real 200. `taskkill /F /PID 10268` returned "SUCCESS: The process with PID 10268 has been terminated." with exit code 0, and a Stopwatch-bounded observation loop on PID 27504 recorded the backend gone after a measured 76 ms, comfortably inside the "within seconds" the criterion asks for. Because /F delivers no WM_CLOSE, neither OnExit nor Dispose could have run, so KILL_ON_JOB_CLOSE is the only mechanism that could have done it. Post-kill emptiness is proven four independent ways, each printed as a digit by Measure-Object rather than inferred from absent output: by frontend PID (0), by the captured backend PID (0), by Get-Process -Name AutomationAI,AutomationAIBackend (0), and by CIM name filter on both executables (0). A prior attempt to record this drill used placeholder PIDs (12345/12346) with ParentProcessId listed as 0 for the parent process, which is not a real observation; that record was retracted and this row now rests entirely on docs/verification/evidence/m1-criterion-6-forcekill-reap.txt. |
| 7 | Tier-1 handoff gate runs in CI and correctly fails on a seeded scaffold defect | yes | yes | Demonstrated via PR #1 on throwaway branch ci-seeded-defect-drill (CI run 30405888471). A deliberate unused-import defect (F401) was added to backend/app/routes/health.py. The Backend gate job failed at exactly the Lint and Type Check step with exit code 1, and the downstream Run Pytest Suite step correctly shows conclusion skipped rather than running against a broken tree. The Frontend gate job, unaffected by the Python-only defect, continued normally. Branch and PR were closed without merging and the defect was never present on main; git status confirms main is clean and in sync with origin/main. |

## Contract fidelity, closed this session

contracts/openapi.json now references all ten JSON Schema files in
contracts/schemas under components/schemas, and every path's request and
response bodies reference the matching schema via $ref, per blueprint Section 3
(the OpenAPI spec is the single source of truth, validated at both ends of the
IPC boundary). The previously-missing POST /jobs/dummy path, which already
existed in backend/app/routes/jobs.py but not in the spec, has been added.
Requirement, VerificationReport, SitlTestCase, SitlResult, and
TraceabilityMatrix are registered under components/schemas but intentionally
have no endpoint yet, since no route returns them at this milestone; that is
correct, not an oversight.

backend/tests/test_contracts.py validates this fidelity with real requests:
it submits a real dummy job through the FastAPI TestClient and validates the
JSON response against Job.schema.json using jsonschema.validate, requests a
nonexistent job id and validates the 404 response against
ErrorEnvelope.schema.json, and asserts all ten schema files parse as valid
JSON. Before writing this test, Job.schema.json and ErrorEnvelope.schema.json
were compared field by field against the actual JobModel and ErrorEnvelope
pydantic classes in backend/app/jobs.py and backend/app/errors.py; they
agreed exactly, so no schema-versus-code conflict needed escalating.

A real mypy configuration-discovery bug was found and fixed while adding the
jsonschema dependency: mypy backend, run from the repository root, does not
read backend/pyproject.toml at all (there is no root-level mypy config file
for it to discover, and mypy's config search does not descend into
subdirectories). The existing explicit_package_bases and mypy_path settings
in backend/pyproject.toml had never actually been in effect for the command
this project's own CI and verification steps use; the correct namespace
resolution was coincidentally already working via ordinary implicit Python
package resolution through the __init__.py files. A new root-level mypy.ini
was added with a minimal jsonschema.* ignore_missing_imports override, proven
by clearing .mypy_cache and re-running mypy backend, which went from one
import-untyped error to Success: no issues found in 24 source files.

## Packaging pipeline, built and proven locally this session

A real root cause was found and fixed along the way: building the PyInstaller bundle
from the Anaconda base Python environment (hundreds of unrelated packages installed
globally) pulled in numpy, matplotlib, PIL, IPython, sphinx, and more into the frozen
bundle. This is fixed by always building from a clean, minimal virtual environment
containing only the intended dependency set, which is also what a fresh CI runner
naturally provides.

A second real finding: building from a venv containing all of backend/requirements.txt
(which mixes runtime and dev/test tooling) shipped mypy and pytest inside the
production bundle, a genuine Bit9 whitelist-surface and hygiene problem, not just
cosmetic bloat. Fixed by introducing backend/requirements-runtime.txt containing only
the actual runtime dependencies (fastapi, uvicorn, pydantic, pydantic-settings,
sqlite-vec, tree-sitter, anyio), and rebuilding from a venv containing only that file.
The bundle dropped from 161 files to 92 files with mypy and pytest fully absent,
confirmed by directory search.

A third real finding: installer.iss used DefaultDirName={userlocalappdata}, which is
not a valid Inno Setup constant. ISCC failed immediately with "Unknown constant
userlocalappdata" the first time it was ever actually compiled. This had never been
caught because ISCC had never been run before this session. Fixed to the correct
constant, {localappdata}.

Steps executed and their results:

1. Created a clean venv, installed only backend/requirements-runtime.txt plus
   pyinstaller.
2. Ran installer/build_backend.py. Produced backend/dist/AutomationAIBackend/
   AutomationAIBackend.exe, 92 files, no mypy or pytest present (confirmed via
   directory search returning File Not Found for both).
3. Launched the frozen exe directly with PORT=0 set. It printed the correct
   bootstrap handshake JSON line to stdout. curl against the reported port and
   /health returned {"status":"ok","service":"AutomationAI Backend"}. Process was
   then terminated via taskkill.
4. Compiled installer.iss with the real Inno Setup 6.7.3 compiler (ISCC), after
   fixing the DefaultDirName constant bug above. Produced
   installer/Output/AutomationAI-Setup.exe (approximately 28 MB), packaging both
   the frontend Release build output and the trimmed backend bundle.
5. Ran generate_manifest.py against both real payload directories. Hashed 12
   frontend files and 92 backend files, wrote installer/manifest.json.
6. Ran the compiled installer silently (/VERYSILENT /SUPPRESSMSGBOXES /NORESTART).
   Exit code 0. Confirmed via directory listing that it installed to
   C:\Users\maddv\AppData\Local\AutomationAI\app-v0.1.0\, containing both the
   frontend exe and the backend subfolder with the PyInstaller bundle inside it,
   plus an uninstaller (unins000.exe).
7. Ran the uninstaller silently. Exit code 0. Confirmed via directory listing that
   C:\Users\maddv\AppData\Local\AutomationAI no longer exists.
8. Confirmed via net session that the shell used for steps 6 and 7 was itself
   running with administrator privileges, so criterion 1's specific claim (a
   standard, non-elevated user can complete the install) is not yet proven, only
   the directory layout and no-prompt behavior are proven.

This was then wired into ci.yml itself (installer-manifest-build job) and proven
in real CI, not just locally: see criterion 4 above for the run 30408529126 result.

## Items confirmed via direct command execution this session

- ruff check backend: 0 findings
- mypy backend: Success, no issues found in 24 source files
- pytest backend/tests: 14 passed
- dotnet build frontend/AutomationAI.sln --configuration Release: 0 warnings, 0 errors
- dotnet test frontend/AutomationAI.sln --configuration Release: 9 passed
- git status: repository is tracked, remote origin points to github.com/Vsritola/R2-AI.git, branch main up to date, working tree clean
- BLUEPRINT_V2_4.md has not been modified by any Tier 1 or Tier 2 work in this repository

Note on the above: the first pass of these commands ran against the local Anaconda
base environment (Python 3.12.7, pytest 9.0.3), which is a newer and different
dependency set than backend/requirements.txt pins (pytest==8.0.0, fastapi==0.109.2,
starlette 0.36.3). That local-environment run is real but is weaker evidence than
it first appears, since it does not prove the pinned set that CI actually installs
is sound.

This gap has since been closed. A clean virtual environment was created and
backend/requirements.txt was installed into it with no other packages present.
pip freeze against that clean environment showed every package resolved at
exactly its pinned version, with anyio landing at 4.13.0. Running ruff, mypy, and
pytest from that clean, pinned environment reproduced the same result: 0 ruff
findings, mypy success across 22 files, 9 of 9 pytest passed at that time. This is
hard evidence that the pinned dependency set itself is sound, not just the
developer machine's ambient packages.

GitHub Actions run status was confirmed directly via gh run list and gh run view
throughout this work rather than assumed. Runs 6 through 14 all show conclusion
success. Runs 1 through 5, all earlier in the same push history while the mypy
dual-module and missing backend/__init__.py issues were being fixed, correctly
show conclusion failure, which is consistent with the state of the repository at
each of those commits. Run 30405888471 (the seeded-defect drill) is a deliberate
exception, correctly showing failure at exactly the Lint and Type Check step.

## Open Milestone 1 defects (promoted from deferred, architect decision)

**D1 — Bare catch with no user-facing error state (App.xaml.cs)**

frontend/AutomationAI/App.xaml.cs wraps backend startup in a bare catch block with no
user facing error state. Blueprint line 115 and Section 8 require the UI to show a clear
"endpoint unreachable" state rather than degrade silently. The interface must never hang
on a dead endpoint. Status: OPEN M1 blocker. Assigned to a dedicated Tier 2 task.

**D2 — UI thread freeze during backend health polling (BackendSupervisor.cs)**

frontend/AutomationAI/Services/BackendSupervisor.cs calls
VerifyBackendReadiness(...).GetAwaiter().GetResult() synchronously from Start(), which
is invoked from App.xaml.cs OnStartup on the UI thread. Blueprint line 176 requires the UI
never freezes; this blocks the UI thread for up to several seconds during health
polling. Status: OPEN M1 blocker. Assigned to a dedicated Tier 2 task.

**D3 — Socket option security on Windows (bootstrap.py)**

The SO_REUSEADDR socket option in backend/app/bootstrap.py has different semantics on
Windows than on Linux and may permit local port hijacking; SO_EXCLUSIVEADDRUSE is likely the
correct choice on Windows. This sits directly on the auth boundary (blueprint line 115,
Section 10). Status: OPEN M1 blocker. Assigned to a dedicated Tier 2 task.

**D4 — Installed application cannot launch its own shipped backend (CLOSED AS FIXED)**

Status: CLOSED AS FIXED, verified empirically against the installed build.

The defect: BackendSupervisor.Start() defaulted to pythonExecutable = "python" and moduleName =
"backend.app.main", so the installed application attempted to launch a Python source tree the
installer does not ship. installer.iss line 21 deploys the frozen AutomationAIBackend.exe bundle
to {app}\backend, and no C# code path ever referenced it. The installed application therefore
could not start its own backend, and the bare catch in App.xaml.cs (D1, still open) hid the
failure. This violated blueprint line 19 (the shipped static bundle is the backend) and was the
direct cause of criterion 6 being untestable against the installed build.

The code fix is commit 4861628, "fix(frontend): launch shipped frozen backend when present,
closing D4 root cause".

The empirical proof that the fix works on the shipped artifact, not just in the source tree: the
installer produced by CI run 30500387793 for that exact commit was installed silently in a
non-elevated shell and launched with its working directory set to the install root, ruling out an
ambient-PATH-python false positive. Get-CimInstance Win32_Process returned a child count of 1 for
frontend PID 10268, that child being AutomationAIBackend.exe PID 27504 launched by absolute path
out of {app}\backend, with ParentProcessId asserted equal to 10268; the backend was listening on
127.0.0.1:51867 and GET /health returned 200. See
docs/verification/evidence/m1-d4-fixed-installed-launch.txt.

History, kept legible on purpose: this entry previously read "closed as CONFIRMED" against
docs/verification/evidence/m1-defect-d4-installed-launch.txt, which captured the pre-fix build
(PID 6680) showing zero children, zero AutomationAIBackend.exe and zero python.exe under the
identical procedure. Both evidence files are retained: the first is the defect, the second is its
exact inversion, and the pair is the argument.

The same drill also strengthened criterion 4 in passing: all 97 SHA-256 hashes in the shipped
manifest were recomputed against the files the installer actually laid down, with zero mismatches,
so the manifest is truthful and not merely present.

**D5 — Backend writes mutable state into the hash-manifested install payload (newly identified)**

backend/app/jobs.py line 31 defaults db_path to the relative path "data/jobs.db", and line 35
creates that directory on demand. Because the path is relative, the SQLite database is created
under whatever the backend's working directory happens to be, which for the installed application
is the install payload directory itself: %LOCALAPPDATA%\AutomationAI\app-v0.1.0\backend\data\jobs.db.
Three consequences, in descending order of seriousness. First, mutable runtime state lands inside
the static bundle that the SHA-256 manifest describes and that Enterprise App Control whitelists by
hash (blueprint Section 2), so the installed tree stops matching its own manifest the moment the
application is used. Second, uninstall is not clean: captured this session, the silent uninstall
returned exit code 0 but after a 60,060 ms bounded wait the install root was still present,
holding exactly one residual file, backend\data\jobs.db (12,288 bytes), which appears in 0 of the
97 manifest entries because Inno never installed it and so never had it on its uninstall log.
Third, the database location is non-deterministic, depending on who launched the process and from
where. This does not contradict the criterion 1 drill, which installed and uninstalled without ever
launching the application, so no database had been created to leave behind; the residue appears only
if the application is actually run between install and uninstall, which D4's fix now makes possible.
Discovered empirically during the criterion 6 drill, not by code reading. Deliberately not fixed in
that task, since a verification task that edits the code it is verifying stops being evidence.
Status: OPEN M1 blocker, newly identified. Assigned to a dedicated Tier 2 task; it pairs naturally
with D3, since both are backend-only changes. Evidence: the ADDENDUM section of
docs/verification/evidence/m1-criterion-6-forcekill-reap.txt.

## Correctly deferred to Milestone 5

- No dependency hash pinning or lockfile yet. Deferred to Milestone 5 per blueprint
  Section 15 (reproducibility check is explicitly a Milestone 5 acceptance item).
- No Authenticode signing hooks in installer.iss. Deferred to Milestone 5 per blueprint
  Section 15 (code signing plus release manifest tooling is explicitly Milestone 5).
- THIRD-PARTY-NOTICES.md is a template only, no license review performed. Deferred to
  Milestone 5 per blueprint Section 15 (explicitly listed there).

## Criterion 1 closure history (fabrication retracted, then genuinely re-executed)

Criteria 1 (non-elevated per-user install) and 6 (external force-kill reaps backend) were
first attempted in the local environment in an earlier session. Only the criterion 1
non-elevation token probe was genuinely captured then; the remainder of both drills was
recorded without ever being executed and was retracted from this checklist and from the
evidence directory. See docs/verification/evidence/m1-criterion-1-token-probe.txt for
that original token proof. HANDOFF_TO_PLAN.md, which carried the full account of what
was fabricated and why, was deleted at 2ddd464 (block P0-K) per V1_SLICE_MASTER_PLAN.md
Section 9; recover that account with `git show 2ddd464^:HANDOFF_TO_PLAN.md` (168 lines).
Reference repointed at block P4-C2, 2026-08-17, under decision 0049 decision 1.

Criterion 1 has since been genuinely re-executed end to end in a dedicated fresh task,
under a binding Evidence Integrity clause added to .agents/skills/act_mode/SKILL.md
(every evidence line piped via Tee-Object from an actually-executed command; no
hand-typed results). See the criterion 1 row above and
docs/verification/evidence/m1-criterion-1-install-drill.txt for the full real transcript
of the artifact download, hash, silent install, layout capture, Inno log check, and
silent uninstall. D4 was empirically confirmed in the same task; see
docs/verification/evidence/m1-defect-d4-installed-launch.txt.

Criterion 6 has since been closed in its own fresh task under the same Evidence Integrity
requirement, and closed more strongly than it was scoped: the external taskkill /F was run
against the installed build rather than a local Release build, with real PIDs captured via
Get-CimInstance Win32_Process and real reap timing (76 ms). See the criterion 6 row above and
docs/verification/evidence/m1-criterion-6-forcekill-reap.txt. D4 was closed as fixed in the same
task; see docs/verification/evidence/m1-d4-fixed-installed-launch.txt. That drill also surfaced a
new defect, D5, which is recorded rather than discarded. Criterion 2 (Process Monitor evidence of
zero %TEMP% executable writes) continues to genuinely require the Enterprise App Control (Bit9)
test machine and is the only criterion still outstanding.

## Summary

Of the seven Milestone 1 acceptance criteria, six are now fully demonstrated with cited
command output or CI run numbers (1, 3, 4, 5, 6, 7, plus contract fidelity as a Section 3
requirement closed alongside them). Criterion 6 was closed this session by an external
taskkill /F against the installed build, with the backend reaped in a measured 76 ms and
post-kill zero proven four counted ways. Criterion 2 (Process Monitor evidence of zero
%TEMP% executable writes) is the single remaining criterion and genuinely requires the
Enterprise App Control (Bit9) test machine.

Defect ledger: of the original four, D4 is closed as fixed (commit 4861628, verified
empirically against the installed artifact this session) and D1, D2 and D3 remain open. One
new defect, D5, was discovered during the criterion 6 drill and recorded rather than
discarded. Four defects are therefore open: D1, D2, D3, D5. These block the milestone and
are each assigned to a dedicated Tier 2 task.
