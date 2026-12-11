# MILESTONE 1 SCAFFOLD CHECKLIST

> **HISTORICAL — superseded at `c15e9c7`.** Filed away from the repository root at
> block `P4-C2`, 2026-08-17, per `V1_SLICE_MASTER_PLAN.md` §9's disposition table.
> Every item here is ticked. `c15e9c7` (`P0-P`) committed decisions `0017` and `0018`
> and the `PROGRESS.md` board: `0017` descoped Bit9 and cut `M1-J`, the sole
> outstanding M1 item, so this checklist stopped gating anything. Retained
> unmodified below this banner. Nothing here is current guidance.

## Phase 0: Project Setup and Documentation
- [x] Create CHECKLIST_M1.md
- [x] Create CHANGELOG.md
- [x] Create README.md
- [x] Create THIRD-PARTY-NOTICES
- [x] Create .gitignore
- [x] Create .editorconfig
- [x] Create docs/decisions/0001-ui-framework.md
- [x] Create docs/decisions/0002-ipc-transport.md
- [x] Create docs/decisions/0003-python-packaging.md
- [x] Create testdata/README.md
- [x] Create eval/README.md

## Phase 1: Contracts and Schemas
- [x] Create contracts/schemas/ErrorEnvelope.schema.json
- [x] Create contracts/schemas/Job.schema.json
- [x] Create contracts/schemas/GraphNode.schema.json
- [x] Create contracts/schemas/GraphEdge.schema.json
- [x] Create contracts/schemas/Requirement.schema.json
- [x] Create contracts/schemas/VerificationReport.schema.json
- [x] Create contracts/schemas/SitlTestCase.schema.json
- [x] Create contracts/schemas/SitlResult.schema.json
- [x] Create contracts/schemas/ContextBundle.schema.json
- [x] Create contracts/schemas/TraceabilityMatrix.schema.json
- [x] Create contracts/openapi.json

## Phase 2: Python Backend Scaffolding
- [x] Create backend/pyproject.toml
- [x] Create backend/requirements.txt
- [x] Create backend/app/__init__.py
- [x] Create backend/app/main.py
- [x] Create backend/app/routes/health.py
- [x] Create backend/app/routes/settings.py
- [x] Create backend/app/routes/ingest.py
- [x] Create backend/app/routes/graph.py
- [x] Create backend/app/routes/context.py
- [x] Create backend/app/routes/generate.py
- [x] Create backend/app/routes/verify.py
- [x] Create backend/app/routes/repair.py
- [x] Create backend/app/routes/sitl.py
- [x] Create backend/app/routes/jobs.py
- [x] Create backend/app/mock_llm.py
- [x] Create backend/tests/test_health.py

## Phase 3: Frontend C# Scaffolding
- [x] Create frontend/AutomationAI.sln
- [x] Create frontend/AutomationAI/AutomationAI.csproj
- [x] Create frontend/AutomationAI/App.xaml
- [x] Create frontend/AutomationAI/App.xaml.cs
- [x] Create frontend/AutomationAI/MainWindow.xaml
- [x] Create frontend/AutomationAI/MainWindow.xaml.cs
- [x] Create frontend/AutomationAI/ViewModels/MainViewModel.cs
- [x] Create frontend/AutomationAI/ViewModels/DashboardViewModel.cs
- [x] Create frontend/AutomationAI/ViewModels/CodeReviewViewModel.cs
- [x] Create frontend/AutomationAI/ViewModels/GraphViewModel.cs
- [x] Create frontend/AutomationAI/ViewModels/WorkspaceViewModel.cs
- [x] Create frontend/AutomationAI/ViewModels/SettingsViewModel.cs
- [x] Create frontend/AutomationAI/Views/DashboardView.xaml
- [x] Create frontend/AutomationAI/Views/CodeReviewView.xaml
- [x] Create frontend/AutomationAI/Views/GraphView.xaml
- [x] Create frontend/AutomationAI/Views/WorkspaceView.xaml
- [x] Create frontend/AutomationAI/Views/SettingsView.xaml
- [x] Create frontend/AutomationAI.Tests/AutomationAI.Tests.csproj
- [x] Create frontend/AutomationAI.Tests/ViewModelTests.cs

## Phase 4: CI and Installer Scaffolding
- [x] Create .github/workflows/ci.yml
- [x] Create installer/installer.iss
- [x] Create installer/generate_manifest.py
