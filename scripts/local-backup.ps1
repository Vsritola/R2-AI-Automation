# Full git bundle backup. Added while GitHub pushes were paused (decision 0019,
# ended by 0050 on 2026-08-17); still useful as a local belt-and-braces bundle.
param(
    [string]$BackupDir = "$HOME\R2-AI-Backups"
)

if (-not (Test-Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$bundlePath = Join-Path $BackupDir "R2-AI-$timestamp.bundle"

git bundle create $bundlePath --all
if ($LASTEXITCODE -ne 0) {
    Write-Error "git bundle create failed with exit code $LASTEXITCODE"
    exit 1
}

git bundle verify $bundlePath
if ($LASTEXITCODE -ne 0) {
    Write-Error "git bundle verify failed with exit code $LASTEXITCODE"
    exit 1
}

Write-Host "Backup OK: $bundlePath"
Get-Item $bundlePath | Select-Object Name, Length, LastWriteTime
