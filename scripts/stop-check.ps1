# scripts/stop-check.ps1
#
# The Stop guard. Wired by P0-C (warn-only), flipped to BLOCKING at P0-J.
# Runs scripts/board.ps1 -Check at every session stop:
#   pass  -> exit 0 (session ends normally)
#   fail  -> exit 2 with the board failure on stderr. Per the Stop hook
#            contract, exit 2 prevents the stop and Claude receives the
#            stderr text as the explanation for why it should continue
#            (hooks.md "Stop decision control": "A hook that blocks by
#            exiting 2 routes the same way as `reason`: Claude receives the
#            stderr message as the explanation for why it should continue.")
#   crash -> exit 1, which the contract treats as a NON-blocking error --
#            the safe failure direction for a guard. A null $LASTEXITCODE
#            after the board invocation is a crash, not a failing board:
#            it means board.ps1 never ran as a native command at all
#            (DEF-36's live case -- the product's delegated CLI inherited
#            this repo as its cwd, and in that child's stripped environment
#            the board check produced no verdict; the guard then blocked on
#            the non-verdict, displacing every model answer).
#
# Two loop valves, consulted in order on a failing board, both pinned by the
# P0-J six-case sandbox matrix (evidence: m2-p0j-stop-blocking.txt):
#   1. stop_hook_active -- documented on Stop stdin (hooks.md, Stop input):
#      true when the stop being evaluated is itself the continuation a
#      Stop-hook block caused. Never block again. The platform additionally
#      overrides a Stop hook after 8 consecutive blocks without progress
#      (CLAUDE_CODE_STOP_HOOK_BLOCK_CAP raises that cap) -- a documented
#      circuit-breaker sitting above both valves.
#   2. one block per session, ever: marker file
#      .claude/hooks/.stop-blocked-<session_id>.log. The .log suffix is what
#      places it under .gitignore's *.log rule -- verified by check-ignore.
#   Degraded form (decided at P0-J): empty or malformed stdin, or stdin
#   without a usable session_id, NEVER blocks -- valve 2 cannot scope its
#   cap without a session, and a block without a cap is a loop risk. A
#   guard fails toward not blocking.
#
# History: DEF-24 -- the original flat-shaped wiring silenced the whole
# hooks object; see the register entry. DEF-30 -- the P0-J brief's two
# contract facts failed single-fetch re-verification (truncated page);
# resolved by a three-modality docs sweep (hooks.md line 2365: Stop input
# includes stop_hook_active; line 2435: exit-2 stderr routes to Claude;
# line 817: Stop can block) and by this script's own stdin probe, which
# captured the real harness JSON -- session_id and stop_hook_active both
# present -- at 2026-08-12T23:15:56Z (.claude/hooks/.stop-stdin-probe.log).
#
# Dialect: Windows PowerShell 5.1 ONLY (no pwsh on this machine). No `&&`,
# no `||`, no ternary, no `??`, no `?.`, no `ConvertFrom-Json -AsHashtable`.

$ErrorActionPreference = 'Continue'
$repoRoot = Split-Path -Parent $PSScriptRoot
$logPath = Join-Path $repoRoot ".claude\hooks\.stop-check.log"
$boardScript = Join-Path $repoRoot "scripts\board.ps1"

function Write-LogLine([string]$line) {
    try {
        Add-Content -Path $logPath -Value $line -Encoding utf8
    } catch {
        # A guard must never be the reason a session fails to stop. Swallow
        # a logging failure; the missing line is itself a diagnosable signal.
    }
}

$stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')

# --- stdin: read, capture, parse. The DEF-30 probe, kept as the ongoing
# diagnostic: one compact line per stop when parsing succeeds, the raw text
# when it does not (the raw text IS the diagnostic in that case).
# [Console]::IsInputRedirected guards the one hang risk -- a manual console
# run with no pipe would block in ReadToEnd; a hook's stdin is always
# redirected, so the hook path never skips the read.
$stdinRaw = $null
try {
    if ([Console]::IsInputRedirected) {
        $stdinRaw = [Console]::In.ReadToEnd()
    }
} catch {
    $stdinRaw = "READ-ERROR: $($_.Exception.Message)"
}

$stopHookActive = $false
$sessionId = $null
$probeVal = "EMPTY (redirected, no content)"
if ($null -eq $stdinRaw) {
    $probeVal = "NO-STDIN (console not redirected)"
} elseif ($stdinRaw.Trim().Length -gt 0) {
    try {
        $stdinJson = $stdinRaw | ConvertFrom-Json
        if ($null -ne $stdinJson) {
            if ($stdinJson.PSObject.Properties['stop_hook_active'] -and $stdinJson.stop_hook_active -eq $true) {
                $stopHookActive = $true
            }
            if ($stdinJson.PSObject.Properties['session_id']) {
                # Sanitized for use in a filename; a UUID passes unchanged.
                $sid = ([string]$stdinJson.session_id) -replace '[^A-Za-z0-9\-_.]', '_'
                if ($sid.Length -gt 0) { $sessionId = $sid }
            }
        }
        $probeVal = "PARSED len=$($stdinRaw.Length) event=$($stdinJson.hook_event_name) session=$sessionId stop_hook_active=$stopHookActive"
    } catch {
        # Malformed stdin: stop_hook_active stays false and session stays
        # null, so the degraded form below applies -- never a crash, never
        # a block.
        $probeVal = "PARSE-FAILED len=$($stdinRaw.Length) " + ($stdinRaw -replace '\r?\n', ' ')
    }
}
try {
    Add-Content -Path (Join-Path $repoRoot ".claude\hooks\.stop-stdin-probe.log") -Value "$stamp STDIN-PROBE $probeVal" -Encoding utf8
} catch { }

try {
    $checkOutput = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $boardScript -Check 2>&1
    $checkExit = $LASTEXITCODE
    $checkLines = @($checkOutput | ForEach-Object { "$_" })
    $summary = ($checkLines | Select-Object -Last 1) -join ' '

    if ($null -eq $checkExit) {
        # DEF-36 (0047): $LASTEXITCODE is only ever set by a native command,
        # so null here means the board check never ran at all. "Did not run"
        # is not "failed" -- blocking on a non-verdict is what displaced
        # every model answer inside the product's delegated CLI calls.
        # Route it to the crash path: exit 1, non-blocking, the direction
        # the header promises.
        Write-LogLine "$stamp STOP-CHECK exit=1 NO-VERDICT $summary"
        exit 1
    }

    if ($checkExit -eq 0) {
        Write-LogLine "$stamp STOP-CHECK exit=0 $summary"
        exit 0
    }

    # Board FAILED. Valves, in order (P0-J design; see header):
    if ($stopHookActive) {
        Write-LogLine "$stamp STOP-CHECK SKIP stop_hook_active board-exit=$checkExit"
        exit 0
    }
    if ($null -eq $sessionId) {
        # Degraded form: no session to scope the one-block cap to, so never
        # block. Should not occur on a real firing -- the 23:15:56Z capture
        # shows session_id present -- which is why it is logged loudly.
        Write-LogLine "$stamp STOP-CHECK SKIP no-session-id board-exit=$checkExit"
        exit 0
    }
    $markerPath = Join-Path $repoRoot ".claude\hooks\.stop-blocked-$sessionId.log"
    if (Test-Path $markerPath) {
        Write-LogLine "$stamp STOP-CHECK SKIP already-blocked session=$sessionId board-exit=$checkExit"
        exit 0
    }
    try {
        Add-Content -Path $markerPath -Value "$stamp blocked once (board-exit=$checkExit)" -Encoding utf8
    } catch {
        # If the marker cannot be written, valve 2 cannot guarantee its cap.
        # Do not block without the cap: fail toward not blocking.
        Write-LogLine "$stamp STOP-CHECK SKIP marker-unwritable session=$sessionId $($_.Exception.Message)"
        exit 0
    }

    $failDetail = ($checkLines | Where-Object { $_ -match '^FAIL' -or $_ -match '^\s*-\s' }) -join [Environment]::NewLine
    if ([string]::IsNullOrWhiteSpace($failDetail)) { $failDetail = $summary }
    $reason = "PROGRESS.md failed its consistency gate (scripts/board.ps1 -Check, exit $checkExit):" + [Environment]::NewLine + $failDetail + [Environment]::NewLine + "Fix the board (or its evidence pointers) before ending the session. This guard blocks at most once per session."
    [Console]::Error.WriteLine($reason)
    Write-LogLine "$stamp STOP-CHECK BLOCK exit=2 session=$sessionId board-exit=$checkExit $summary"
    exit 2
} catch {
    Write-LogLine "$stamp STOP-CHECK exit=1 EXCEPTION: $($_.Exception.Message)"
    exit 1
}
