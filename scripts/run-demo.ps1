<#
.SYNOPSIS
One-command R2-AI Capstone Demo launcher:
Starts the built-in Loopback Beckhoff ADS PLC Digital Twin (127.0.0.1:48898 -> AMS 127.0.0.1.1.1:851),
starts the FastAPI backend + Web UI (/ui), pre-registers loopback-ads in SITL,
ingests testdata/project/PlantLine, ingests all 4 redistributable manuals with cross-domain links,
and serves http://127.0.0.1:8000/ui.
#>
[CmdletBinding()]
param(
    [int]$Port = 8000,
    [int]$AdsPort = 48898,
    [switch]$NoBrowser,
    [switch]$Daemon
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$PythonExe = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    throw "Python virtualenv not found at $PythonExe"
}

if (-not $env:AUTOMATIONAI_IPC_TOKEN) {
    $env:AUTOMATIONAI_IPC_TOKEN = "r2ai-capstone-demo-token"
}
if (-not $env:AUTOMATIONAI_PROJECTS_DIR) {
    $env:AUTOMATIONAI_PROJECTS_DIR = "testdata\project"
}
if (-not $env:AUTOMATIONAI_DATA_DIR) {
    $DemoDataDir = Join-Path $RepoRoot "data\demo"
    New-Item -ItemType Directory -Force -Path $DemoDataDir | Out-Null
    $env:AUTOMATIONAI_DATA_DIR = $DemoDataDir
}

# Clean up any prior detached demo listeners on $Port or $AdsPort before starting fresh.
foreach ($CheckPort in @($Port, $AdsPort)) {
    $Existing = Get-NetTCPConnection -LocalPort $CheckPort -State Listen -ErrorAction SilentlyContinue
    foreach ($Conn in $Existing) {
        if ($Conn.OwningProcess -gt 4) {
            Stop-Process -Id $Conn.OwningProcess -Force -ErrorAction SilentlyContinue
        }
    }
}
Start-Sleep -Milliseconds 300
if ($DemoDataDir -and (Test-Path $DemoDataDir)) {
    Remove-Item -Path (Join-Path $DemoDataDir "*.db*") -Force -ErrorAction SilentlyContinue
}

$Token = $env:AUTOMATIONAI_IPC_TOKEN
$Headers = @{
    "Authorization" = "Bearer $Token"
    "Content-Type"  = "application/json"
}
$SymbolsPath = Join-Path $RepoRoot "testdata\manuals\plantline_ads_symbols.json"

Write-Host "[1/5] Starting Loopback Beckhoff ADS PLC Digital Twin on 127.0.0.1:$AdsPort (AMS 127.0.0.1.1.1:851)..." -ForegroundColor Cyan
$AdsProc = Start-Process -FilePath $PythonExe `
    -ArgumentList @("-m", "backend.tools.ads_simulator", "--tcp-port", "$AdsPort", "--symbols", $SymbolsPath) `
    -WorkingDirectory $RepoRoot -PassThru -WindowStyle Hidden

Write-Host "[2/5] Starting R2-AI Backend & Web UI on http://127.0.0.1:$Port/ui ..." -ForegroundColor Cyan
$ApiProc = Start-Process -FilePath $PythonExe `
    -ArgumentList @("-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "$Port") `
    -WorkingDirectory $RepoRoot -PassThru -WindowStyle Hidden

try {
    $BaseUrl = "http://127.0.0.1:$Port"
    $Ready = $false
    for ($i = 0; $i -lt 50; $i++) {
        try {
            $Health = Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 2
            if ($Health.status -eq "ok") {
                $Ready = $true
                break
            }
        } catch {
            Start-Sleep -Milliseconds 300
        }
    }
    if (-not $Ready) {
        throw "Backend failed to become healthy on $BaseUrl/health"
    }

    Write-Host "[3/5] Registering Loopback Twin target (loopback-ads @ 127.0.0.1:851)..." -ForegroundColor Cyan
    $SitlBody = @{
        targets = @(
            @{
                transport = "ads"
                id = "loopback-ads"
                ams_net_id = "127.0.0.1.1.1"
                port = 851
                host = "127.0.0.1"
            }
        )
    } | ConvertTo-Json -Depth 4
    Invoke-RestMethod -Method Post -Uri "$BaseUrl/config/sitl" -Headers $Headers -Body $SitlBody | Out-Null

    Write-Host "[4/5] Ingesting PlantLine TwinCAT PLC workspace + 4 redistributable manuals..." -ForegroundColor Cyan
    $IngestBody = @{ project_path = "PlantLine" } | ConvertTo-Json
    $IngestJob = Invoke-RestMethod -Method Post -Uri "$BaseUrl/ingest" -Headers $Headers -Body $IngestBody
    for ($j = 0; $j -lt 120; $j++) {
        $JobState = Invoke-RestMethod -Uri "$BaseUrl/jobs/$($IngestJob.id)" -Headers $Headers
        if ($JobState.state -in @("succeeded", "failed", "cancelled")) {
            Write-Host ("  + PlantLine PLC workspace ingest: {0} ({1})" -f $JobState.state, $JobState.phase_text) -ForegroundColor Green
            break
        }
        Start-Sleep -Milliseconds 250
    }

    $ManualPaths = @(
        "testdata/manuals/FANUC_R30iB_Alarm_Troubleshooting_Ref.pdf",
        "testdata/manuals/PlantLine_Conveyor_Functional_Spec.pdf",
        "testdata/manuals/Beckhoff_TwinCAT3_ADS_Drive_Manual.pdf",
        "testdata/manuals/InTouch_MES_SQL_Tag_Spec.md"
    )
    foreach ($ManPath in $ManualPaths) {
        $Body = @{ path = $ManPath } | ConvertTo-Json
        $Res = Invoke-RestMethod -Method Post -Uri "$BaseUrl/manuals/ingest" -Headers $Headers -Body $Body
        Write-Host ("  + Ingested {0} ({1} sections, {2} cross-domain links)" -f $Res.manual.title, $Res.manual.section_count, $Res.cross_domain_links) -ForegroundColor Green
    }

    Write-Host ""
    Write-Host "[5/5] R2-AI Capstone Demo LIVE!" -ForegroundColor Green
    Write-Host "  Web UI : $BaseUrl/ui"
    Write-Host "  Token  : $Token"
    Write-Host "  ADS Twin PID: $($AdsProc.Id) | API PID: $($ApiProc.Id)"

    if (-not $NoBrowser -and -not $Daemon) {
        Start-Process "$BaseUrl/ui" | Out-Null
    }
    if ($Daemon -or [Console]::IsInputRedirected) {
        Write-Host "  Running in daemon keep-alive mode..." -ForegroundColor DarkGray
        while (-not $ApiProc.HasExited -and -not $AdsProc.HasExited) {
            Start-Sleep -Seconds 2
        }
    } else {
        Write-Host "  Press ENTER to shut down both servers cleanly." -ForegroundColor Yellow
        Read-Host | Out-Null
    }
} finally {
    if ($ApiProc -and -not $ApiProc.HasExited) { Stop-Process -Id $ApiProc.Id -Force -ErrorAction SilentlyContinue }
    if ($AdsProc -and -not $AdsProc.HasExited) { Stop-Process -Id $AdsProc.Id -Force -ErrorAction SilentlyContinue }
}
