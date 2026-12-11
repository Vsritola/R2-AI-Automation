# scripts/preflight.ps1
$ErrorActionPreference = "Stop"
$LASTEXITCODE = 0

$repoRoot = Split-Path -Parent $PSScriptRoot
$globalJsonPath = Join-Path $repoRoot "global.json"

function Run-Gate ($Name, $ScriptBlock) {
    Write-Host "Running Gate: $Name..." -ForegroundColor Cyan
    try {
        & $ScriptBlock
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Gate Failed: $Name (Exit Code: $LASTEXITCODE)" -ForegroundColor Red
            exit 1
        }
        Write-Host "Gate Passed: $Name`n" -ForegroundColor Green
    } catch {
        Write-Host "Gate Failed: $Name (Execution Error: $($_.Exception.Message))" -ForegroundColor Red
        exit 1
    }
}

# 0. .NET SDK band assertion (DEF-11) — hard stop, no warn-and-continue, no fallback to another major version.
Write-Host "Running Gate: .NET SDK Band Assertion..." -ForegroundColor Cyan
if (-not (Test-Path $globalJsonPath)) {
    Write-Host "Gate Failed: .NET SDK Band Assertion (global.json not found at $globalJsonPath)" -ForegroundColor Red
    exit 1
}
$globalJson = Get-Content $globalJsonPath -Raw | ConvertFrom-Json
$requiredBand = $globalJson.sdk.version
$requiredMajorMinor = ($requiredBand -split '\.')[0..1] -join '.'
$installedSdkLines = dotnet --list-sdks
$hasBand = $false
foreach ($line in $installedSdkLines) {
    $verToken = ($line -split '\s+')[0]
    if ($verToken -like "$requiredMajorMinor.*") { $hasBand = $true; break }
}
if (-not $hasBand) {
    Write-Host "Gate Failed: .NET SDK Band Assertion (no installed SDK in the $requiredMajorMinor.x band; global.json pins $requiredBand). Install the .NET $requiredMajorMinor SDK. There is no fallback to any other major version." -ForegroundColor Red
    exit 1
}
Write-Host "Gate Passed: .NET SDK Band Assertion`n" -ForegroundColor Green

# 1. Repo-local Python virtual environment (DEF-09) — never fall through to a bare `python` on PATH.
$venvPath = Join-Path $repoRoot ".venv"
if (-not (Test-Path $venvPath)) {
    Write-Host "Creating .venv (uv venv --python 3.11)..." -ForegroundColor Cyan
    uv venv --python 3.11 $venvPath
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Gate Failed: .venv Creation" -ForegroundColor Red
        exit 1
    }
}
$venvPython = Join-Path $venvPath "Scripts\python.exe"

# 2. Interpreter assertion — abort unless the .venv interpreter is 3.11.x.
Write-Host "Running Gate: Interpreter Assertion..." -ForegroundColor Cyan
if (-not (Test-Path $venvPython)) {
    Write-Host "Gate Failed: Interpreter Assertion (.venv interpreter not found at $venvPython)" -ForegroundColor Red
    exit 1
}
$pyVersionOutput = & $venvPython --version 2>&1
if ($pyVersionOutput -notmatch "Python 3\.11\.") {
    Write-Host "Gate Failed: Interpreter Assertion ($pyVersionOutput is not 3.11.x)" -ForegroundColor Red
    exit 1
}
Write-Host "Gate Passed: Interpreter Assertion ($pyVersionOutput)`n" -ForegroundColor Green

# 3. Hashed dependency install — fail loudly rather than silently resolving.
Run-Gate "Hashed Dependency Install" { uv pip install --python $venvPython --require-hashes -r backend/requirements.lock }

# 4. Python Linter
Run-Gate "Ruff Linter" { & $venvPython -m ruff check backend/ }

# 5. Python Type Checker
Run-Gate "Mypy Type Check" { & $venvPython -m mypy backend/ }

# 6. Python Tests
Run-Gate "Pytest Unit Tests" { & $venvPython -m pytest backend/tests }

# 7. .NET Format Verify (DEF-13, blueprint §11)
Run-Gate ".NET Format Verify" { dotnet format frontend/AutomationAI.sln --verify-no-changes }

# 8. .NET Build
Run-Gate ".NET Build" { dotnet build frontend/AutomationAI.sln --configuration Release -p:RestoreLockedMode=true }

# 9. .NET Tests
Run-Gate ".NET Tests" { dotnet test frontend/AutomationAI.sln --configuration Release -p:RestoreLockedMode=true }

# 10. Close-tooling tests (DEF-37, DEF-55; decision 0073 Decision 6) -- the
# first automated gate that has ever read scripts/close-block.ps1. It is
# blocking, because a gate that does not block is not a gate: a red harness
# stops a push, which is the entire point. Run as a child powershell.exe
# rather than dot-sourced, so the suite cannot exit this process.
#
# NO 2>&1 at this call site. Merging stderr here would recreate DEF-37 inside
# the gate that exists to prevent it: a caller that merges a script's streams
# makes native stderr terminating INSIDE that script, even where the script
# never redirects anything itself. Measured, not assumed.
Run-Gate "Close-Tooling Tests" { & powershell.exe -ExecutionPolicy Bypass -File (Join-Path $repoRoot "scripts\tests\close-block.tests.ps1") }

Write-Host "ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!" -ForegroundColor Green
exit 0
