# 0021 — Preflight's .NET integration gate names its Python interpreter explicitly; the `frontend/**` freeze is lifted for test code only

- **Status:** Accepted
- **Date:** 2026-08-12
- **Decided by:** the user, 2026-08-12, presented with the alternatives and choosing
  "name it in tests" over pinning `PATH` in `preflight.ps1` or changing the shipped
  app's own resolution logic.
- **Block:** — (ad hoc, in the P0-C follow-up session that registered DEF-24…DEF-27.)
- **Scope:** `frontend/AutomationAI.Tests/BackendIntegrationTests.cs`,
  `frontend/AutomationAI.Tests/BackendSupervisorLifecycleTests.cs`,
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-27), `PROGRESS.md`
- **Related:** `0018-ui-substrate.md` (froze `frontend/**` for the v1.0 slice — this
  record lifts a sliver of that freeze and says exactly how wide the sliver is);
  `0019-local-only-verification.md` (made `preflight.ps1` the **only** verification
  oracle, which is what turns this from a nuisance into a blocker); DEF-09 (never fall
  through to a bare `python` on `PATH`); DEF-27 (the defect); DEF-19 (the same
  *shape* — a gate whose availability, not logic, is nondeterministic)

## Context

DEF-27: preflight **Gate 9** (`dotnet test`) contains four tests that launch a real
backend process. They call `supervisor.StartAsync(workingDirectory: repositoryRoot)`
without naming an interpreter, so `BackendSupervisor` falls through to
`executable = request.PythonExecutable ?? "python"` and Windows resolves `python`
from ambient `PATH`. This machine has three candidates:

| Candidate | Result |
|---|---|
| `.venv\Scripts\python.exe` | Python 3.11.15, `fastapi 0.109.2` — **what the repo pins** |
| `C:\Users\maddv\.local\bin\python.exe` (uv trampoline, first on `PATH`) | `ModuleNotFoundError: No module named 'fastapi'` |
| `C:\Users\maddv\anaconda3\python.exe` | Python **3.12.7**, `fastapi 0.136.3` |
| `…\WindowsApps\python.exe` | Microsoft Store stub, exit 9009 |

**Both observed outcomes were wrong.** At `08:25:21` the gate reported `Passed: 16`
with the log recording `Backend connected. attempt=1 port=58747 pid=31664` — a green
produced against a different minor version and a `fastapi` four minor releases ahead
of `backend/requirements.lock`. A false positive. From `08:36:24` the same gate went
red with `ModuleNotFoundError` across all five launch attempts, reproduced on an
immediate re-run. A false negative, on a repo whose own `.venv` is correct. Why
resolution changed between those runs is **not established** and no cause is asserted
here.

Two things make this worth a decision record rather than a quiet fix:

1. **`preflight.ps1` Gates 1–6 pin `.venv` explicitly**, and Gate 1 carries the
   comment *"Repo-local Python virtual environment (DEF-09) — never fall through to a
   bare `python` on PATH."* Gate 9 then discards that guarantee. This is DEF-09
   re-entering from the other side of the fence.
2. **Under `0019` there is no second opinion.** Push and CI are off for the project's
   duration, so preflight is the sole oracle. A gate that answers a question nobody
   asked is not a nuisance here; it is the whole verification story for four tests.

And it blocks everything: `close-block.ps1` refuses to close a block on a non-zero
preflight, so while Gate 9 is red **no block can close by the sanctioned path** —
P0-C and all of Phase 1 included.

The obstacle to the obvious fix is `0018`, which froze `frontend/**` for the v1.0
slice. The freeze exists because v1.0 ships no WPF client, so effort spent there is
waste — it is a *scope* decision, not a safety boundary.

## Decision

**1. The four real-backend tests name their interpreter explicitly.** Each computes
`<repositoryRoot>\.venv\Scripts\python.exe` — the same interpreter Gates 1–6 pin — and
passes it to `StartAsync`. If that file is absent the test fails naming the reason,
rather than falling back to `PATH` and reporting the downstream symptom
(*"Backend did not start"*).

The launched command is **unchanged**. `BackendSupervisor` already defaults
`arguments` to `-m backend.app.main` whenever an interpreter is supplied
(`arguments = $"-m {request.ModuleName ?? "backend.app.main"}"`), so the process
command line differs only in the interpreter path, and `IsFrozenBackend` stays `false`
exactly as before. No test assertion changes meaning.

**2. The `0018` freeze on `frontend/**` is lifted narrowly, and this is the whole of
the lift:** test code under `frontend/AutomationAI.Tests/`, for the purpose of naming
the backend interpreter at these four call sites. It is **not** lifted for
`frontend/AutomationAI/**` (the shipped app), for the XAML shells, for the generated
client, or for any other purpose. A later block wanting more takes its own record.

This follows the pattern this repo already uses rather than inventing one: `0020`
Decision 7 lifted outline §7 item 9's no-in-repo-rule-file prohibition for a single
artifact, with the argument written out where the prohibition lives. This repo lifts a
prohibition **explicitly and with argument**; it does not step around one.

**3. `ResolveBackendLaunch` is deliberately NOT changed.** Teaching the shipped app to
hunt for a repo `.venv` would put repository-layout knowledge into product code, and
it starts from `AppContext.BaseDirectory` — `bin\Release\net8.0-windows\win-x64\` —
so it would have to walk the tree guessing. The app's resolution stays "frozen exe if
present, else the dev fallback." Rejected on the merits, not deferred.

**4. `preflight.ps1` is not touched.** Prepending `.venv\Scripts` to `PATH` would fix
the four tests only when they run *through* preflight; a direct `dotnet test` would
resolve by coin flip again. Decision 1 holds however the tests are launched, which
makes the `PATH` pin redundant rather than complementary.

## Consequences

**Gate 9 becomes deterministic, and starts testing the toolchain the repo pins.** It
now exercises Python 3.11.15 with `fastapi 0.109.2` every run, on any machine, in any
`PATH` order — consistent with Gates 1–6 and with DEF-09's intent.

**A missing `.venv` now fails legibly.** Previously it surfaced as *"Backend did not
start"* plus a log path; it now names the absent interpreter and points at Gate 1.

**The production launch path is untouched.** `App.xaml.cs` still calls `StartAsync()`
with no arguments, still routes through `ResolveBackendLaunch(AppContext.BaseDirectory)`,
still prefers the frozen `AutomationAIBackend.exe`. Nothing about how the shipped
product starts its backend changes, which is what keeps the freeze lift honest.

**The bare-`"python"` fallback survives in the app**, where `BackendSupervisor`'s own
comment already calls it *"a sentinel waiting to break."* It broke — but nothing in
the verification gate depends on it any more. Removing it needs `frontend/**` open for
product code, so it is registered as a candidate, not done here.

**`close-block.ps1` is unblocked**, and with it P0-C and Phase 1 — subject to Gate 9
actually going green, which this record does not assert in advance. The verifying run
is recorded in the same commit's evidence, not here.

**Two test call sites keep an ambient interpreter, deliberately.**
`BackendSupervisorLifecycleTests` line 242 passes a knowingly-missing executable —
that is the point of the test — and line 307 passes bare `"python"` to launch a
**stub** module. Neither was among the four failures, because the stub needs only a
working stdlib interpreter and any of this machine's candidates provides that. The
stub site is therefore a smaller residual of the same `PATH` dependence: it would
break on a machine with no `python` at all, though not on a machine whose `python`
merely lacks `fastapi`. Left as-is to keep the lift narrow; recorded so it is not
mistaken for an oversight.

**The duplicated helper is deliberate.** Both test files already carry their own
verbatim copy of `FindRepositoryRoot()`; a private interpreter helper per file matches
that existing convention and adds no new file or public surface. Factoring both into a
shared fixture is a `frontend/**` refactor this lift does not authorise.

## Not decided here

- **Whether Gate 9 should test the frozen executable instead of a dev interpreter.**
  That is the packaging question DEF-17b / W6-B already owns, and it is the only route
  to a gate that matches production exactly. Untouched by this record.
- **Whether `ResolveBackendLaunch`'s bare-`"python"` fallback should be removed or
  replaced** once `frontend/**` reopens. Named as a candidate in `PROGRESS.md`.
- **Why `PATH` resolution changed mid-session on 2026-08-12.** Unexplained. The uv
  trampoline's timestamps rule out a rewrite, and nothing was installed or reordered
  by the session in between. Per-process `PATH` ordering is a suspicion, not a
  finding, and this record asserts no cause.
- **Whether `frontend/**` should be unfrozen more broadly.** Explicitly out of scope;
  `0018` stands except for the sliver in Decision 2.
