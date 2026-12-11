# MILESTONE 1 TIER 2 (ARCHITECT) EXECUTION CHECKLIST

> **HISTORICAL — superseded at `c15e9c7`.** Filed away from the repository root at
> block `P4-C2`, 2026-08-17, per `V1_SLICE_MASTER_PLAN.md` §9's disposition table.
> Every item here is ticked. `c15e9c7` (`P0-P`) committed decisions `0017` and `0018`
> and the `PROGRESS.md` board: `0017` descoped Bit9 and cut `M1-J`, the sole
> outstanding M1 item, so this checklist stopped gating anything. Retained
> unmodified below this banner. Nothing here is current guidance.

## Phase 1: Backend IPC, Security, and Dynamic Port Handshake
- [x] Implement backend auth and token verification middleware in backend/app/auth.py
- [x] Implement ephemeral dynamic port binding and single-line JSON bootstrap stdout in backend/app/bootstrap.py
- [x] Update backend/app/main.py with auth middleware and bootstrap startup logic
- [x] Implement standard ErrorEnvelope exception handler in backend/app/errors.py

## Phase 2: Frontend Process Supervision and Job Object Lifecycle
- [x] Implement Win32 Job Object interop in frontend/AutomationAI/Native/JobObject.cs
- [x] Implement C# Backend Supervisor service in frontend/AutomationAI/Services/BackendSupervisor.cs
- [x] Implement C# IPC REST client in frontend/AutomationAI/Services/IpcClient.cs
- [x] Wire Backend Supervisor startup and shutdown in frontend/AutomationAI/App.xaml.cs

## Phase 3: Job Engine and Dummy Job Implementation
- [x] Implement Job Queue and SQLite WAL Job Store in backend/app/jobs.py
- [x] Update backend/app/routes/jobs.py with real Job store query and cancellation endpoints
- [x] Add async dummy job submission endpoint to demonstrate job execution, progress, and cancellation

## Phase 4: Integration Verification and Handoff Gate Drill
- [x] Add integration test backend/tests/test_ipc_auth.py for auth rejection and dynamic port startup
- [x] Add integration test backend/tests/test_jobs.py for job queue execution and cancellation
- [x] Add xUnit test in frontend/AutomationAI.Tests/JobObjectTests.cs for Win32 Job Object creation
- [x] Update CHANGELOG.md with Tier 2 milestone additions
