# scripts/close-block.ps1
#
# The sequence that closes a block, as one enforced pipeline instead of a
# manual checklist a session can partially skip. Two modes, chosen by
# docs/verification/GITHUB_PAUSED.md's presence and content (decision 0019):
#
#   PUSH mode (no pause file):
#     preflight -> open ledger entry -> push once -> one blocking CI watch
#     -> write evidence -> tick PROGRESS.md -> record the verdict locally (RC-4)
#
#   LOCAL-ONLY mode (pause file present with a "Mode: LOCAL-ONLY" marker):
#     preflight -> write evidence (states plainly no CI ran) -> tick PROGRESS.md
#     -> one commit. No ledger entry, no push, no watch -- RC-2/RC-3/RC-4 are
#     push/watch/ledger rules and there is nothing here for them to govern.
#
# This exists because every defect in this ledger's history (DEF-20, DEF-21,
# the P0-A push 2 disclosure) is the SAME defect: a step in that sequence
# got skipped by hand, silently. This script cannot skip a step -- it either
# completes the whole thing, or it stops and leaves an honest OPEN entry.
#
# PRECONDITION this script does NOT do for you: authoring and committing the
# block's substantive work. Do that first, normally, with git. This script
# starts from "the block's commit(s) exist locally, ahead of origin, tree is
# clean" and handles everything from there -- the same record-keeping tail
# that P0-A, P0-P and every RC-governed block before them ran by hand.
#
# Dialect: Windows PowerShell 5.1 ONLY (no pwsh on this machine). No `&&`,
# no `||`, no ternary, no `??`, no `?.`, no `ConvertFrom-Json -AsHashtable`.
#
# -WhatIf runs every read-only assertion and prints exactly what would
# happen, but performs no git commit, no git push, and no gh call. Use it to
# prove the script's logic before trusting it with a real, irreversible
# push -- the same caution this repo already applies to a brand-new hook.
#
# Usage:
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\close-block.ps1 -BlockId P0-B -WhatIf
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\close-block.ps1 -BlockId P0-B
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\close-block.ps1 -BlockId P0-B -SkipPreflight -SkipPreflightReason "markdown only, no source change since last green preflight"
#   # Under local-only mode (docs/verification/GITHUB_PAUSED.md has "Mode: LOCAL-ONLY"),
#   # the same invocation closes locally -- no extra flag needed, the mode is read from
#   # that file per decision 0019.

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$BlockId,
    [switch]$SkipPreflight,
    [string]$SkipPreflightReason,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

# Built from a code point, not embedded as a literal character: this file
# gets read by Windows PowerShell 5.1, which assumes the ANSI codepage for
# a .ps1 without a BOM and mangles multi-byte UTF-8 on read (the same trap
# recorded in docs/verification/evidence/m2-p0a-hygiene.txt, "ENCODING
# NOTE"). Keeping the source pure ASCII sidesteps it regardless of how this
# file gets saved later.
$Dash = [char]0x2014

$ledgerPath = Join-Path $repoRoot "docs\verification\PENDING_CI_RECORDS.md"
$progressPath = Join-Path $repoRoot "PROGRESS.md"

# The testable helpers live in a library this script dot-sources, so that
# scripts/tests/close-block.tests.ps1 can load them without running a close
# (decision 0073 Decision 5). close-block.ps1 executes top to bottom the
# moment it is loaded -- it has no main() and no guard -- so a test that
# dot-sourced the closer would perform a real close against the real board.
# Loading the lib here, immediately after the preamble, keeps every helper
# defined before the first statement that uses one. Lib functions `throw`
# rather than `exit` (a dot-sourced `exit` kills a test host mid-suite), and
# each call site below converts a thrown lib error into the `Fail` shape.
. (Join-Path $PSScriptRoot "close-block.lib.ps1")

function Fail($msg) {
    Write-Host "HALT: $msg" -ForegroundColor Red
    exit 1
}

if ($SkipPreflight -and [string]::IsNullOrWhiteSpace($SkipPreflightReason)) {
    Fail "-SkipPreflight requires -SkipPreflightReason (a stated reason, not a placeholder -- e.g. 'markdown only, no source change since commit <sha>')."
}

# --- 0. GitHub-push mode gate -------------------------------------------
# See docs/verification/GITHUB_PAUSED.md. Three states, read from that
# file's presence and content (decision 0019):
#   absent                        -> PUSH mode, normal close (below)
#   present, "Mode: LOCAL-ONLY"   -> LOCAL-ONLY mode: preflight + evidence +
#                                     tick, no ledger entry, no push, no watch
#   present, no LOCAL-ONLY marker -> HALT (the original short-pause
#                                     behavior, preserved in case a brief,
#                                     undecided pause is ever used again)
# "Push exists at all right now" is itself a step an operator decision can
# suspend or redirect, and a doc nobody reads before running this script is
# not a real gate -- check before touching git state either way.

$pausePath = Join-Path $repoRoot "docs\verification\GITHUB_PAUSED.md"
$mode = "PUSH"
if (Test-Path $pausePath) {
    # P15I-01: this used to be a substring match over the whole file
    # (-like "*Mode: LOCAL-ONLY*"), and the pause file's own prose repeated
    # the literal mid-sentence -- so the resume edit the file itself documents
    # (rewrite the marker line) left the gate reading LOCAL-ONLY out of a
    # sentence that merely mentions the marker. The marker is a LINE that
    # begins "**Mode: LOCAL-ONLY"; only a line-anchored match can tell the
    # marker from prose about it.
    $pauseLines = @(Get-Content -Path $pausePath -Encoding utf8)
    $markerLines = @($pauseLines | Where-Object { $_ -match '^\*\*Mode: LOCAL-ONLY' })
    if ($markerLines.Count -gt 0) {
        $mode = "LOCAL-ONLY"
    } else {
        $mode = "HALT"
    }
}
if ($mode -eq "HALT" -and -not $WhatIf) {
    Fail "GitHub pushes are paused without a LOCAL-ONLY marker: $pausePath exists but no line in it begins with '**Mode: LOCAL-ONLY'. This script pushes to origin/main in PUSH mode and cannot skip it, so it will not run at all in this state. Either resolve the file per its own 'What resuming cloud pushes requires' section, add the LOCAL-ONLY marker line per decision 0019 to close locally instead, or use -WhatIf to preview without pushing."
}
Write-Host "Close mode: $mode" -ForegroundColor Cyan

# --- 1. Preconditions -------------------------------------------------

# DEF-37: every executing git/gh call in this script goes through
# Invoke-NativeGuarded (decision 0073 Decision 2). See the lib's header for
# why. Sites whose output is consumed take it from .Output (line array) or
# .Text (those lines joined, for single values and JSON); sites that checked
# an exit code check .ExitCode.
$porcelain = (Invoke-NativeGuarded { git status --porcelain }).Output
if ($porcelain) {
    Fail "working tree is not clean. Commit or stash the block's work before running close-block.ps1:`n$porcelain"
}

$aheadLine = @((Invoke-NativeGuarded { git status -sb }).Output) | Select-Object -First 1
if ($aheadLine -notmatch '\[ahead (\d+)\]') {
    Fail "no clean '[ahead N]' against origin/main (git status -sb: '$aheadLine'). Either nothing is committed ahead -- commit the block's substantive work first -- or the tree has DIVERGED ('[ahead N, behind M]' also lands here, deliberately): reconcile with origin before closing."
}
$aheadCount = [int]$Matches[1]
Write-Host "Preconditions OK: tree clean, ahead $aheadCount of origin/main." -ForegroundColor Green

$commitsToClose = (Invoke-NativeGuarded { git log 'origin/main..HEAD' --oneline }).Output
Write-Host "Commits this close covers:" -ForegroundColor Cyan
$commitsToClose | ForEach-Object { Write-Host "  $_" }

# --- 2. Pre-flight ------------------------------------------------------

$preflightLog = $null
if ($SkipPreflight) {
    Write-Host "Pre-flight SKIPPED: $SkipPreflightReason" -ForegroundColor Yellow
    $preflightLog = "SKIPPED. Reason: $SkipPreflightReason"
} else {
    Write-Host "Running scripts/preflight.ps1 ..." -ForegroundColor Cyan
    if ($WhatIf) {
        Write-Host "[WhatIf] would run: powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1" -ForegroundColor DarkGray
        $preflightLog = "[WhatIf] preflight not actually run."
    } else {
        # PowerShell 5.1 native-command stderr trap (CLAUDE.md, "Platform
        # facts"): `powershell.exe ... 2>&1` while $ErrorActionPreference is
        # 'Stop' wraps ANY stderr line -- including a purely informational one
        # on a fully successful run -- in a terminating NativeCommandError.
        # preflight.ps1's hashed-dependency gate writes "Audited N packages in
        # <n>ms" to stderr even when all ten gates pass, and that killed this
        # script mid-close on P0-G's first attempt, before the LOCAL-ONLY
        # branch below could write evidence or tick anything. Drop to
        # 'Continue' around this one call and judge the run by $LASTEXITCODE --
        # the same save/restore pattern board.ps1's SHA-ancestry check already
        # uses (P0-C). The `finally` guarantees 'Stop' is back in force for
        # every step after this one.
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = "Continue"
        try {
            $preflightOut = & powershell.exe -ExecutionPolicy Bypass -File (Join-Path $repoRoot "scripts\preflight.ps1") 2>&1
            $preflightExit = $LASTEXITCODE
        } finally {
            $ErrorActionPreference = $prevEap
        }
        # `2>&1` turns each stderr line into an ErrorRecord, which Out-String
        # renders with its full "+ CategoryInfo ... + FullyQualifiedErrorId"
        # block. Left as-is, a *passing* preflight would be transcribed into
        # the evidence file looking like a wall of errors. ToString() on an
        # ErrorRecord yields just the message; on a plain string it is the
        # identity -- so this keeps the captured log exactly as the run read on
        # screen.
        $preflightLog = ($preflightOut | ForEach-Object { $_.ToString() } | Out-String).TrimEnd()
        Write-Host $preflightLog
        if ($preflightExit -ne 0) {
            Fail "preflight.ps1 exited $preflightExit. Fix the failing gate before closing this block -- close-block.ps1 will not close on a red preflight."
        }
        Write-Host "Pre-flight PASS (exit 0)." -ForegroundColor Green
    }
}

# ================================================================
# LOCAL-ONLY close path (decision 0019).
# ================================================================
if ($mode -eq "LOCAL-ONLY") {
    $localSha = (Invoke-NativeGuarded { git rev-parse HEAD }).Text
    $evidenceName = Get-EvidenceFileName -BlockId $BlockId -ProgressPath $progressPath
    $evidencePath = "docs/verification/evidence/$evidenceName"

    # -WhatIf previews WHICH evidence branch it would take, not just the
    # happy path (decision 0022 Decision 6). DEF-25 was found by a -WhatIf dry
    # run, and the branch -WhatIf could not see is the branch that carried it:
    # the old preview said "would write <file>" even when that file already
    # existed and the real run would therefore skip the write and mis-pair the
    # SHA. A preview that cannot show you the broken branch cannot warn you
    # about it.
    if ($WhatIf) {
        Write-Host "[WhatIf] LOCAL-ONLY close for $BlockId would:" -ForegroundColor DarkGray
        if (Test-Path (Join-Path $repoRoot $evidencePath)) {
            Write-Host "  - NOT overwrite $evidencePath, which ALREADY EXISTS" -ForegroundColor DarkGray
            Write-Host "  - append a '## CLOSE STANZA (LOCAL-ONLY)' section to it citing $localSha," -ForegroundColor DarkGray
            Write-Host "    then read the file back and assert that SHA is in it (DEF-25, decision 0022)" -ForegroundColor DarkGray
        } else {
            Write-Host "  - write $evidencePath (Verification mode: LOCAL-ONLY, no CI run, decision 0019)" -ForegroundColor DarkGray
        }
        Write-Host "  - tick PROGRESS.md: $BlockId -> done, proof:ev:$evidenceName@$localSha" -ForegroundColor DarkGray
        Write-Host "  - commit both, once (no ledger entry, no push, no watch)" -ForegroundColor DarkGray
        Write-Host "[WhatIf] stopping here -- no file written, no append, no tick, no commit. Re-run without -WhatIf to actually close $BlockId." -ForegroundColor Yellow
        exit 0
    }

    $header = [ordered]@{
        "Governing brief"    = "PROGRESS.md row $BlockId"
        "Base commit"        = $localSha
        "Verification mode"  = "LOCAL-ONLY -- no CI run (decision 0019)"
    }
    $sections = @(
        @{ Title = "1. Pre-flight"; Body = $preflightLog },
        @{ Title = "2. Commits this close covers"; Body = ($commitsToClose -join "`n") },
        @{ Title = "3. CI verdict"; Body = "NOT AVAILABLE. GitHub pushes are off under local-only mode (docs/verification/GITHUB_PAUSED.md, decision 0019). This close is proven by local preflight (section 1) and this evidence file only -- no GitHub Actions run occurred for these commits. Any live-CI confirmation of this block's substantive claims is a standing, non-blocking obligation recorded in PROGRESS.md, revisited only if/when cloud pushes resume." }
    )
    $preflightResult = "scripts/preflight.ps1 exit 0, all ten gates"
    if ($SkipPreflight) { $preflightResult = "SKIPPED -- $SkipPreflightReason" }
    if (-not (Test-Path (Join-Path $repoRoot $evidencePath))) {
        & (Join-Path $PSScriptRoot "write-evidence.ps1") -BlockId $BlockId -OutFile $evidencePath -Title "$BlockId - LOCAL-ONLY CLOSE" -Header $header -Sections $sections | Out-Host
    } else {
        # DEF-25 (decision 0022). The old branch here printed a warning and
        # moved on to tick with $localSha regardless -- and its message
        # asserted a cause, "this block already wrote one this session", that
        # Test-Path does not establish. The file may be from ANY earlier
        # session, which under 0019 is the normal case and is exactly the case
        # that broke. Append instead, so the tick below cites a SHA the file
        # actually contains.
        # The lib throws instead of exiting (decision 0073 Decision 5); this
        # converts the throw back into the HALT/exit-1 shape callers already
        # depend on, with the message text unchanged.
        try {
            Add-CloseStanza -EvidenceFullPath (Join-Path $repoRoot $evidencePath) -BlockId $BlockId -Sha $localSha -Mode "LOCAL-ONLY" -PreflightResult $preflightResult -Commits ($commitsToClose -join "`n")
        } catch {
            Fail $_.Exception.Message
        }
    }

    $proofValue = "ev:$evidenceName@$localSha"
    Set-ProgressRowDone -BlockId $BlockId -ProgressPath $progressPath -ProofValue $proofValue | Out-Null

    # DEF-37 lived here: git add on an LF-ending file under core.autocrlf=true
    # writes an informational warning to stderr, and at P4R-B that killed the
    # close BETWEEN the tick above and the commit below -- the board said done
    # and no commit existed to prove it.
    Invoke-NativeGuarded { git add $progressPath } | Out-Null
    if (Test-Path (Join-Path $repoRoot $evidencePath)) { Invoke-NativeGuarded { git add (Join-Path $repoRoot $evidencePath) } | Out-Null }
    Write-Host "Staged for the close commit:" -ForegroundColor Cyan
    (Invoke-NativeGuarded { git diff --cached --name-only }).Output | Out-Host
    (Invoke-NativeGuarded { git commit -m "$BlockId`: close LOCAL-ONLY - preflight + evidence, no CI run (decision 0019)" }).Output | Out-Host

    Write-Host ""
    Write-Host "$BlockId closed LOCAL-ONLY. Board ticked. No push occurred." -ForegroundColor Green
    (Invoke-NativeGuarded { git status -sb }).Output | Out-Host
    exit 0
}

# ================================================================
# PUSH close path -- unchanged in behavior from before decision 0019.
# ================================================================

# --- 3. Determine this block's push number, open the ledger entry (RC-3) ---

$ledgerText = Get-Content -Path $ledgerPath -Raw -Encoding utf8
# DEF-54: anchored to an entry HEADER, not to the whole file. Unanchored,
# any sentence anywhere in the ledger containing an id followed by push and
# a number was counted as an entry -- including the failure boilerplate this
# script itself writes below, and the reinstatement note in the ledger's
# preamble. That mislabelled five closes across two blocks (P5-A four times,
# P8R-B once). Three properties, each load-bearing:
#   ^###         an entry header. No status word, because this must see OPEN
#                and both CLEARED forms.
#   [^\r\n]*?    LAZY, so each header yields its OWN label rather than a later
#                number mentioned on the same line -- a superseded header
#                names the push that replaced it, and a greedy .* reports
#                that one instead.
#   no em-dash   board.ps1:375-377 records the reason, for the sibling rule in
#                the sibling script: 5.1's Get-Content mangles em-dashes on an
#                ANSI-codepage read, so a rule keyed to one fails on a
#                platform quirk. It was tried, it works, and it is rejected.
# Measured over every block id the real ledger names: no derived number
# changes, so no historical entry is renumbered. Pinned by
# backend/tests/test_close_block_push_numbering.py -- a Python test for a
# PowerShell bug, because no gate in this repository reads scripts/**.
$pushPattern = '(?m)^###[^\r\n]*?' + [regex]::Escape($BlockId) + '\s+push\s+(\d+)'
$existingPushes = [regex]::Matches($ledgerText, $pushPattern) | ForEach-Object { [int]$_.Groups[1].Value }
$pushNumber = 1
if ($existingPushes.Count -gt 0) { $pushNumber = ($existingPushes | Measure-Object -Maximum).Maximum + 1 }
$entryLabel = "$BlockId push $pushNumber"
Write-Host "Ledger entry to open: '$entryLabel'." -ForegroundColor Cyan

$commitList = ($commitsToClose | ForEach-Object { "  - ``$_``" }) -join "`n"
$openHeader = "### OPEN $Dash $entryLabel (opened before the push)"
$openEntry = @"

$openHeader

- Owned by: **$BlockId**
- Commits pushed:
$commitList
- Run id: *not yet assigned at write time; the push has not occurred* -- a
  true statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to HEAD's SHA post-push.
- Pre-flight: $(if ($SkipPreflight) { "SKIPPED -- $SkipPreflightReason" } else { "scripts/preflight.ps1 exit 0, all ten gates" }).
- Opened by: scripts/close-block.ps1.
"@

if ($WhatIf) {
    Write-Host "[WhatIf] would append to PENDING_CI_RECORDS.md:" -ForegroundColor DarkGray
    Write-Host $openEntry -ForegroundColor DarkGray
    Write-Host "[WhatIf] would commit as: '$BlockId`: open ledger entry before push (RC-3)'" -ForegroundColor DarkGray
    Write-Host "[WhatIf] would then: git push origin main" -ForegroundColor DarkGray
    Write-Host "[WhatIf] stopping here -- no push, no gh calls, no evidence, no tick. Re-run without -WhatIf to actually close $BlockId." -ForegroundColor Yellow
    exit 0
}

Add-Content -Path $ledgerPath -Value $openEntry -Encoding utf8
Invoke-NativeGuarded { git add $ledgerPath } | Out-Null
(Invoke-NativeGuarded { git commit -m "$BlockId`: open ledger entry before push (RC-3)" }).Output | Out-Host
Write-Host "Ledger entry committed." -ForegroundColor Green

# --- 4. Push once (RC-2/RC-4: exactly one push per close) ---------------

$prePushSha = (Invoke-NativeGuarded { git rev-parse origin/main }).Text
# git push writes its progress to stderr on a completely successful push,
# which is DEF-37's condition exactly. The exit code was already the thing
# being checked here; it is now the helper's reported code, so the check is
# unchanged in meaning and no longer reachable by a stderr line.
$pushRun = Invoke-NativeGuarded { git push origin main }
$pushRun.Output | Out-Host
if ($pushRun.ExitCode -ne 0) { Fail "git push origin main failed (exit $($pushRun.ExitCode)). The ledger entry is now OPEN and unpushed -- do not silently retry; diagnose, then either push manually and continue by hand, or fix and re-run this script (it will detect the existing OPEN entry as already-numbered $entryLabel and must not double-open it -- check the ledger before re-running)." }
$headSha = (Invoke-NativeGuarded { git rev-parse HEAD }).Text
Write-Host "Pushed: $prePushSha..$headSha  main -> main" -ForegroundColor Green

# --- 5. Resolve the run id, then one blocking watch (RC-2) --------------

$runId = $null
for ($attempt = 1; $attempt -le 10; $attempt++) {
    $listJson = (Invoke-NativeGuarded { gh run list --branch main -L 10 --json databaseId,headSha,status,createdAt }).Text
    # Guarded exactly as before: no output meant "keep polling", and an empty
    # string must not become a ConvertFrom-Json failure now that .Text yields
    # '' where a bare call yielded $null.
    $runs = $null
    if (-not [string]::IsNullOrWhiteSpace($listJson)) { $runs = $listJson | ConvertFrom-Json }
    $match = $runs | Where-Object { $_.headSha -eq $headSha } | Select-Object -First 1
    if ($match) { $runId = $match.databaseId; break }
    Start-Sleep -Seconds 3
}
if (-not $runId) { Fail "no CI run found for headSha $headSha after 30s of polling gh run list. The push happened and the ledger entry is OPEN -- resolve the run id by hand (gh run list) and record it; do not push again." }
Write-Host "Run id resolved: $runId" -ForegroundColor Green

$watchRun = Invoke-NativeGuarded { gh run watch $runId --exit-status }
$watchRun.Output | Out-Host
$watchExit = $watchRun.ExitCode

# DEF-55 (decision 0073 Decision 2). What used to be one unguarded fetch and
# a two-way `-ne 'success'` test is now a three-state resolution, because
# "the run failed" and "I could not find out whether the run failed" are not
# the same fact and must not take the same branch. At P9-A a mid-watch
# network loss produced an empty conclusion, and this script recorded FAILURE
# for a run that had SUCCEEDED. $watchExit stays recorded and stays
# NON-authoritative -- gh run watch exiting 1 on a connection error is
# precisely how DEF-55 began.
$verdictResult = Resolve-CiVerdict -Fetch {
    $fetch = Invoke-NativeGuarded { gh run view $runId --json databaseId,headSha,status,conclusion,workflowName,createdAt,url }
    if ($fetch.ExitCode -ne 0) { throw "gh run view exited $($fetch.ExitCode): $($fetch.StdErr -join ' ')" }
    if ([string]::IsNullOrWhiteSpace($fetch.Text)) { throw "gh run view exited 0 but returned no output" }
    return ($fetch.Text | ConvertFrom-Json)
} -Attempts 3 -DelaySeconds 5
$verdict = $verdictResult.Verdict

# The per-job table is only meaningful once a verdict was actually fetched;
# on the Unavailable path there is nothing to tabulate and asking again would
# just fail the same way.
$jobLines = @()
$jobTable = ''
if ($verdictResult.State -ne 'Unavailable') {
    $jobsRun = Invoke-NativeGuarded { gh run view $runId --json jobs }
    if ($jobsRun.ExitCode -eq 0 -and -not [string]::IsNullOrWhiteSpace($jobsRun.Text)) {
        $jobs = $jobsRun.Text | ConvertFrom-Json
        $jobLines = @($jobs.jobs | ForEach-Object { "$($_.name)`t$($_.conclusion)" })
        $jobTable = $jobLines -join "`n"
    }
}
Write-Host "Verified verdict (gh run view, not the watch transcript alone): $($verdictResult.State) after $($verdictResult.AttemptsMade) attempt(s)." -ForegroundColor Cyan
if (-not [string]::IsNullOrWhiteSpace($verdictResult.Conclusion)) {
    Write-Host "  Fetched conclusion: $($verdictResult.Conclusion)" -ForegroundColor Cyan
}
Write-Host $jobTable

# --- 6. Record the verdict (RC-4: second commit, local only) ------------

$ledgerText = Get-Content -Path $ledgerPath -Raw -Encoding utf8
if ($ledgerText -notlike "*$openHeader*") { Fail "could not find the OPEN entry '$entryLabel' to close in the ledger. Something else modified PENDING_CI_RECORDS.md between push and here -- stop and reconcile by hand." }

# DEF-55's third state, and it comes FIRST because the branch below used to
# swallow it. Nothing about this path may name a verdict for the run: there
# is no verdict, and inventing one is the whole defect.
if ($verdictResult.State -eq 'Unavailable') {
    $unavailableNote = New-VerdictUnavailableNote -EntryLabel $entryLabel -BlockId $BlockId -RunId $runId -HeadSha $headSha -AttemptsMade $verdictResult.AttemptsMade -WatchExit $watchExit -Detail $verdictResult.Detail -Dash $Dash
    # Plain string splice, not regex -replace, for the same reason as the two
    # branches below: the note is free text that may contain a literal '$'.
    $openIdx = $ledgerText.IndexOf($openHeader)
    $before = $ledgerText.Substring(0, $openIdx)
    $newLedgerText = $before + $unavailableNote + "`n"
    Set-Content -Path $ledgerPath -Value $newLedgerText -Encoding utf8 -NoNewline
    Invoke-NativeGuarded { git add $ledgerPath } | Out-Null
    (Invoke-NativeGuarded { git commit -m "$BlockId`: record that the CI verdict could not be fetched - LOCAL ONLY, do not push, per RC-4" }).Output | Out-Host
    Fail "the verdict for run $runId could not be fetched after $($verdictResult.AttemptsMade) attempt(s) -- $($verdictResult.Detail). The run's real state is UNKNOWN to this session and may well be success; recording it as a failure is DEF-55 exactly. Learn the truth with: gh run view $runId --json databaseId,headSha,status,conclusion,workflowName,createdAt,url . Then, per DEF-55's recovery precedent, convert the ledger entry to '### CLEARED (superseded)' with its text intact and close $BlockId again. The ledger entry is left OPEN and the commit recording this is LOCAL ONLY -- do not push it."
}

if ($verdictResult.State -eq 'Failure') {
    $jobBullets = ($jobLines | ForEach-Object { "  - $_" }) -join "`n"
    $failNote = @"
### OPEN $Dash $entryLabel (CI run failed, left OPEN; the push itself succeeded)

- Owned by: **$BlockId**
- Run id: $runId
- headSha: ``$headSha``
- createdAt: $($verdict.createdAt)
- Conclusion: **$($verdict.conclusion)**
- Per-job:
$jobBullets
- Watch: ``gh run watch $runId --exit-status`` exited $watchExit.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close $BlockId again
  (which will open '$BlockId push $($pushNumber + 1)') once the fix is ready.
"@.TrimEnd()
    # Plain string splice, not regex -replace -- $failNote/$closedEntry are
    # free text that may contain literal '$' (e.g. inside backtick-quoted
    # shell snippets), which a regex replacement string would misinterpret
    # as a backreference.
    $openIdx = $ledgerText.IndexOf($openHeader)
    $before = $ledgerText.Substring(0, $openIdx)
    $newLedgerText = $before + $failNote + "`n"
    Set-Content -Path $ledgerPath -Value $newLedgerText -Encoding utf8 -NoNewline
    Invoke-NativeGuarded { git add $ledgerPath } | Out-Null
    (Invoke-NativeGuarded { git commit -m "$BlockId`: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4" }).Output | Out-Host
    Fail "run $runId concluded '$($verdict.conclusion)'. Ledger entry left OPEN with the failure detail, recorded in a local-only commit. Not pushed. Diagnose before re-running close-block.ps1 for $BlockId."
}

# Evidence file -- shared naming lookup (see Get-EvidenceFileName in
# close-block.lib.ps1, where the helpers have lived since 0073 Decision 5).
$evidenceName = Get-EvidenceFileName -BlockId $BlockId -ProgressPath $progressPath
$evidencePath = "docs/verification/evidence/$evidenceName"
$header = [ordered]@{
    "Governing brief" = "PROGRESS.md row $BlockId"
    "Base commit"     = $prePushSha
}
$sections = @(
    @{ Title = "1. Pre-flight"; Body = $preflightLog },
    @{ Title = "2. Commits pushed"; Body = ($commitsToClose -join "`n") },
    @{ Title = "3. Push"; Body = "git push origin main -> $prePushSha..$headSha  main -> main" },
    @{ Title = "4. CI verdict (gh run view, not the watch transcript alone)"; Body = ("Run id: $runId`nheadSha: $($verdict.headSha)`ncreatedAt: $($verdict.createdAt)`nConclusion: $($verdict.conclusion)`nWatch exit: $watchExit`n`nPer-job:`n$jobTable") }
)
$preflightResult = "scripts/preflight.ps1 exit 0, all ten gates"
if ($SkipPreflight) { $preflightResult = "SKIPPED -- $SkipPreflightReason" }
if (-not (Test-Path (Join-Path $repoRoot $evidencePath))) {
    & (Join-Path $PSScriptRoot "write-evidence.ps1") -BlockId $BlockId -OutFile $evidencePath -Title "$BlockId - CLOSE-BLOCK RUN" -Header $header -Sections $sections | Out-Host
} else {
    # DEF-25's twin on this path (decision 0022 Decision 4). This branch is
    # DEAD under 0019 -- nothing pushes, so it cannot be exercised and no pin
    # can cover it directly. That is the argument FOR routing it through the
    # same helper rather than fixing the live path alone: it inherits logic
    # the LOCAL-ONLY pins prove, instead of an unverified copy that drifts.
    # Note the SHA is $headSha here, matching the tick below -- the whole
    # defect was a tick citing a SHA its file did not contain, so the pairing
    # is what has to stay in step.
    # Same throw-to-HALT conversion as the LOCAL-ONLY path above.
    try {
        Add-CloseStanza -EvidenceFullPath (Join-Path $repoRoot $evidencePath) -BlockId $BlockId -Sha $headSha -Mode "PUSH" -PreflightResult $preflightResult -Commits ($commitsToClose -join "`n")
    } catch {
        Fail $_.Exception.Message
    }
}

# Close the ledger entry: OPEN -> CLEARED. The OPEN entry opened in step 3
# is always the last thing in the file (this script just appended it and
# nothing else has touched the ledger since), so a plain splice at its start
# index is sufficient and, unlike a regex -replace, cannot misinterpret a
# literal '$' anywhere in $closedEntry as a backreference.
$jobBullets = ($jobLines | ForEach-Object { "  - $_" }) -join "`n"
$closedEntry = @"
### CLEARED $Dash $entryLabel (opened before the push and closed in the same session)

- Owned by: **$BlockId**
- Commits pushed:
$commitList
- Run id: $runId
- headSha: ``$headSha``
- createdAt: $($verdict.createdAt)
- Conclusion: **success**
- All jobs:
$jobBullets
- Watch method: one blocking ``gh run watch $runId --exit-status``.
- Verified by: ``gh run view $runId --json databaseId,headSha,status,conclusion,workflowName,createdAt,url``; ``gh run view $runId --json jobs``.
- Transcribed into: ``$evidencePath``.
- Closed by: scripts/close-block.ps1.
"@.TrimEnd()
$ledgerText = Get-Content -Path $ledgerPath -Raw -Encoding utf8
$openIdx = $ledgerText.IndexOf($openHeader)
if ($openIdx -lt 0) { Fail "the OPEN entry for '$entryLabel' vanished from the ledger between opening it and closing it. Reconcile by hand." }
$before = $ledgerText.Substring(0, $openIdx)
$newLedgerText = $before + $closedEntry + "`n"
Set-Content -Path $ledgerPath -Value $newLedgerText -Encoding utf8 -NoNewline

# Tick PROGRESS.md -- shared tick function (see Set-ProgressRowDone in
# close-block.lib.ps1, where the helpers have lived since 0073 Decision 5).
Set-ProgressRowDone -BlockId $BlockId -ProgressPath $progressPath -ProofValue "ev:$evidenceName@$headSha" | Out-Null

Invoke-NativeGuarded { git add $ledgerPath $progressPath } | Out-Null
if (Test-Path (Join-Path $repoRoot $evidencePath)) { Invoke-NativeGuarded { git add (Join-Path $repoRoot $evidencePath) } | Out-Null }
Write-Host "Staged for the verdict commit:" -ForegroundColor Cyan
(Invoke-NativeGuarded { git diff --cached --name-only }).Output | Out-Host
(Invoke-NativeGuarded { git commit -m "$BlockId`: record the CI verdict - LOCAL ONLY, do not push, per RC-4" }).Output | Out-Host

Write-Host ""
Write-Host "$BlockId closed. Run $runId success. Ledger CLEARED. Board ticked." -ForegroundColor Green
Write-Host "Terminal state (RC-4 designed end state -- ahead 1, clean tree):" -ForegroundColor Cyan
(Invoke-NativeGuarded { git status -sb }).Output | Out-Host
Write-Host "The next session's first act is to push this verdict commit." -ForegroundColor Cyan
