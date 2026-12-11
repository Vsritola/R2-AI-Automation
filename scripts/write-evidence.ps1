# scripts/write-evidence.ps1
#
# Assembles an evidence file under docs/verification/evidence/ from
# machine-captured facts the caller supplies. It does not go and gather
# those facts itself and it does not accept authored prose as a section
# body -- the caller (normally close-block.ps1, or a session following the
# same discipline by hand) passes in verbatim captured output: preflight
# gate lines, `git log` output, `gh run view --json` output, a jobs table.
#
# "Never hand-type an evidence file. A fabricated one looks exactly like a
# real one and nothing can detect it later." (START_HERE.md 7) -- this
# script's only defense of that rule is refusing to overwrite an existing
# file, so a session cannot quietly rewrite history it doesn't like.
#
# Dialect: Windows PowerShell 5.1 ONLY. No `&&`, no `||`, no ternary,
# no `??`, no `?.`, no `ConvertFrom-Json -AsHashtable`.
#
# Usage:
#   $sections = @(
#       @{ Title = "1. Pre-flight"; Body = $preflightLog },
#       @{ Title = "2. Push and CI"; Body = $pushAndCiText }
#   )
#   .\write-evidence.ps1 -BlockId P0-B -OutFile "docs/verification/evidence/m2-p0b-scripts.txt" `
#       -Title "P0-B - CLOSE-BLOCK AUTOMATION" -Header $header -Sections $sections

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$BlockId,
    [Parameter(Mandatory = $true)][string]$OutFile,
    [Parameter(Mandatory = $true)][string]$Title,
    [Parameter(Mandatory = $true)][hashtable]$Header,
    [Parameter(Mandatory = $true)][object[]]$Sections
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$outPath = Join-Path $repoRoot $OutFile

if (Test-Path $outPath) {
    throw "Evidence file already exists: $OutFile. This script never overwrites -- amend content in the caller and use a new -OutFile, or this is not the file you meant to write. Overwriting an existing evidence file is exactly how a fabricated one becomes indistinguishable from a real one."
}

$evidenceDir = Split-Path -Parent $outPath
if (-not (Test-Path $evidenceDir)) {
    New-Item -ItemType Directory -Path $evidenceDir -Force | Out-Null
}

$stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')

$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine($Title)
[void]$sb.AppendLine(('=' * $Title.Length))
[void]$sb.AppendLine()
[void]$sb.AppendLine("## Header")
[void]$sb.AppendLine()
[void]$sb.AppendLine("- Block id:            $BlockId")
[void]$sb.AppendLine("- Written (UTC):       $stamp")
foreach ($key in $Header.Keys) {
    $label = "$key`:"
    [void]$sb.AppendLine(("- {0,-22} {1}" -f $label, $Header[$key]))
}
[void]$sb.AppendLine()

foreach ($section in $Sections) {
    if (-not $section.ContainsKey('Title') -or -not $section.ContainsKey('Body')) {
        throw "Every element of -Sections must be a hashtable with 'Title' and 'Body' keys."
    }
    [void]$sb.AppendLine("## $($section.Title)")
    [void]$sb.AppendLine()
    [void]$sb.AppendLine($section.Body.TrimEnd())
    [void]$sb.AppendLine()
}

# UTF-8, matching the ledger's encoding convention (docs/verification/evidence/
# m2-p0a-hygiene.txt, "ENCODING NOTE") -- Windows PowerShell 5.1's default
# write encoding is the ANSI codepage, which would corrupt em-dashes and
# checkmarks in this content. `-Encoding utf8` under 5.1 (unlike pwsh 7)
# writes a BOM, matching every other UTF-8 file already in this repo
# (smoke.ps1's log line, PENDING_CI_RECORDS.md).
Set-Content -Path $outPath -Value $sb.ToString() -Encoding utf8 -NoNewline

Write-Host "Evidence written: $OutFile" -ForegroundColor Green
$outPath
