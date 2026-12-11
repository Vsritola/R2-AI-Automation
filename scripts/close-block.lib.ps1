# scripts/close-block.lib.ps1
#
# The testable half of close-block.ps1, extracted so a test can load it
# without running a close (decision 0073, Decision 5).
#
# close-block.ps1 executes top to bottom the moment it is loaded -- it has no
# main() and no guard -- so dot-sourcing it from a test would perform a real
# close against the real board. The pure helpers therefore live here, and
# close-block.ps1 dot-sources this file immediately after its preamble. The
# tests load THIS file and never the closer.
#
# ONE RULE THIS FILE MUST KEEP: no function here may call `exit`.
#
# close-block.ps1's `Fail` ends in `exit 1`, which is correct in a script and
# fatal in a dot-sourced library: under a test host `exit` kills the test run,
# and a harness that dies mid-suite reports green by never reaching a failure.
# So lib functions signal failure by `throw`, with their message text
# unchanged, and close-block.ps1 converts a thrown lib error back into the
# existing `HALT: <message>` / exit 1 shape at each call site. The tests then
# assert the throw, which is strictly more than the previous code allowed
# anyone to assert.
#
# Dialect: Windows PowerShell 5.1 ONLY (no pwsh on this machine). No `&&`,
# no `||`, no ternary, no `??`, no `?.`, no `ConvertFrom-Json -AsHashtable`.
#
# Pure ASCII and BOM-free, deliberately, like the closer it serves: 5.1
# assumes the ANSI codepage for a .ps1 without a BOM and mangles multi-byte
# UTF-8 on read, so a non-ASCII literal authored here would arrive corrupted
# in the RUNNING script. scripts/tests/close-block.tests.ps1 asserts this.

# --- DEF-37: one guarded shape for every native git/gh call --------------
#
# Windows PowerShell 5.1 turns a native command's stderr into ErrorRecords
# whenever its own stderr is a redirected pipe rather than a console, and
# under $ErrorActionPreference = 'Stop' those ErrorRecords are TERMINATING --
# on a completely successful run. git writes purely informational lines to
# stderr all the time; `warning: in the working copy of '<f>', LF will be
# replaced by CRLF` fires on every `git add` of an LF file while
# core.autocrlf is true, which it is on this machine (system gitconfig).
#
# At P4R-B that killed a close BETWEEN the tick and its commit: PROGRESS.md
# said done and no commit existed to prove it. That is the worst moment in
# the whole sequence to die, which is why this is a helper rather than three
# patched call sites -- DEF-37's own entry named only the git add/git commit
# sites, and routing just those would have left twenty-two identically shaped
# traps behind a fix claiming to have removed them.
#
# The guard is the one this file already used at its nested preflight call
# (b679cac): save the preference, drop to 'Continue', run, capture
# $LASTEXITCODE, restore in a finally. Turning 'Stop' off must not turn
# FAILURES off, so the exit code is returned and every caller that checked one
# before still checks one now (close-block.tests.ps1 test 03).
#
# stderr is merged deliberately and then PARTITIONED rather than left mixed:
# merging is what forces the DEF-37 condition to exist at all, so the guard is
# proven under it rather than around it, and partitioning is what keeps a
# stderr line out of `Output` -- a warning folded into the text handed to
# ConvertFrom-Json would trade this defect for a worse one.
#
# Returns: Output (stdout lines, always an array), Text (those lines joined,
# for the single-value and JSON call sites), StdErr (stderr lines as strings),
# ExitCode.
function Invoke-NativeGuarded {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)][scriptblock]$Command,
        [switch]$Quiet
    )

    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    # Cleared first so a stale code from an earlier command can never be
    # reported as this one's result.
    $global:LASTEXITCODE = 0
    $merged = $null
    $exitCode = 0
    try {
        $merged = & $Command 2>&1
        $exitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $prevEap
    }

    $stdout = New-Object System.Collections.ArrayList
    $stderr = New-Object System.Collections.ArrayList
    foreach ($item in @($merged)) {
        if ($null -eq $item) { continue }
        if ($item -is [System.Management.Automation.ErrorRecord]) {
            [void]$stderr.Add($item.ToString())
        } else {
            [void]$stdout.Add($item)
        }
    }

    # The native command's stderr still reaches the transcript -- it did
    # before this guard existed and suppressing it would hide the very
    # warnings that make a close auditable. It is written to the host rather
    # than the error stream so that re-merging it upstream cannot resurrect
    # the trap this helper exists to remove.
    if (-not $Quiet) {
        foreach ($line in $stderr) { Write-Host "  [native stderr] $line" -ForegroundColor DarkGray }
    }

    $outArray = @($stdout.ToArray())
    return [pscustomobject]@{
        Output   = $outArray
        Text     = ($outArray -join "`n")
        StdErr   = @($stderr.ToArray())
        ExitCode = $exitCode
    }
}

# --- DEF-55: a verdict that could not be FETCHED is not a RED verdict ----
#
# The branch this replaces was `if ($verdict.conclusion -ne 'success')`, which
# is true both when CI failed and when the conclusion could not be fetched at
# all. At P9-A a mid-watch network loss produced an empty conclusion, and the
# closer wrote a ledger entry rendering `Conclusion: ****` for a run that had
# SUCCEEDED, then halted and cost a full re-close.
#
# Three states, not two. The fetch is injectable so the failure modes can be
# tested without a network and without waiting: close-block.tests.ps1 pins all
# of fetch-throws, empty, null, failure, success, and throw-then-success.
#
# Bounds are named here rather than invented at 2am (decision 0073 Decision 2):
# 3 attempts, 5 seconds apart.
#
# --- DEF-56: a run that is STILL RUNNING has ANSWERED --------------------
#
# close-block.ps1:373 already asks `gh run view` for `status` AS WELL AS
# `conclusion`. This function read only the conclusion, so a run answering
# honestly with "in progress, no conclusion yet" was indistinguishable from a
# fetch that FAILED -- and burned all three attempts, five seconds apart, in
# about ten seconds against a run with minutes left to go. That cost a second
# push and a second CI run over bookkeeping commits, twice in one four-close
# sequence.
#
# The correction is one distinction, not a new policy: still running is an
# ANSWER. `Unavailable` then means what it says -- the fetch genuinely failed,
# or the run is finished and carries no conclusion (DEF-55's actual
# signature, tests 06, 07 and 24).
#
# What does NOT change, and is pinned by tests 22, 24 and 25:
#   - The three-attempt fetch budget is 0073 Decision 2's and governs the
#     fetch-FAILED path only. An in-progress answer consumes none of it.
#   - The `Unavailable` outcome, `New-VerdictUnavailableNote`, the absent
#     `Conclusion:` line, the OPEN ledger entry and the halt are untouched.
#     A closer made more patient by being made less careful is not the fix.
#
# The bound is 10 minutes of elapsed wall time in the in-progress state,
# named by record 0090 decision 8 and measured rather than guessed: across the
# twelve most recent `main` runs, build was 4.8-6.8 minutes (median 5.4) with
# queue time ZERO on every one, and the wait begins only after `gh run watch`
# has already returned. A cap is still required because a wedged job or a
# GitHub incident would otherwise hold open the one script that writes a
# `done` tick, detached.
#
# The clock and the wait are injectable so the tests drive a ten-minute cap in
# milliseconds, with no network and no sleeping -- the same way 05-11 pin
# DEF-55.
$script:CiInProgressStates = @('queued', 'in_progress', 'waiting', 'requested', 'pending')

function Resolve-CiVerdict {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)][scriptblock]$Fetch,
        [int]$Attempts = 3,
        [int]$DelaySeconds = 5,
        [int]$InProgressCapSeconds = 600,
        [int]$InProgressPollSeconds = 15,
        [scriptblock]$ElapsedSeconds = $null,
        [scriptblock]$Wait = $null
    )

    $attemptsMade = 0
    $detail = 'no attempt was made'
    $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    $inProgressSeconds = 0.0

    while ($true) {
        $fetched = $null
        $fetchThrew = $false

        try {
            $fetched = & $Fetch
        } catch {
            $fetchThrew = $true
            $attemptsMade++
            $detail = "attempt $attemptsMade threw: $($_.Exception.Message)"
        }

        if (-not $fetchThrew) {
            # `[string]$null` is the empty string, so both stay safe to call
            # .ToLowerInvariant() on when the fetch returned nothing at all.
            $conclusion = ''
            $status = ''
            if ($null -ne $fetched) {
                $conclusion = [string]$fetched.conclusion
                $status     = [string]$fetched.status
            }

            if (-not [string]::IsNullOrWhiteSpace($conclusion)) {
                $attemptsMade++
                $state = 'Failure'
                if ($conclusion -eq 'success') { $state = 'Success' }
                return [pscustomobject]@{
                    State        = $state
                    Conclusion   = $conclusion
                    Verdict      = $fetched
                    AttemptsMade = $attemptsMade
                    Detail       = $null
                }
            }

            if ($script:CiInProgressStates -contains $status.ToLowerInvariant()) {
                # DEF-56. Deliberately BEFORE the attempt counter: this is an
                # answer, and answers do not consume the retry budget.
                if ($inProgressSeconds -ge $InProgressCapSeconds) {
                    $detail = "the run still reported status '$status' after $([int]$inProgressSeconds)s of waiting, which is the $InProgressCapSeconds second cap (record 0090 decision 8). No conclusion was ever published, so the run's real state is UNKNOWN to this session -- exactly as it would be after a failed fetch."
                    break
                }

                $before = if ($null -ne $ElapsedSeconds) { [double](& $ElapsedSeconds) } else { $stopwatch.Elapsed.TotalSeconds }
                if ($null -ne $Wait) { & $Wait $InProgressPollSeconds } else { Start-Sleep -Seconds $InProgressPollSeconds }
                $after = if ($null -ne $ElapsedSeconds) { [double](& $ElapsedSeconds) } else { $stopwatch.Elapsed.TotalSeconds }
                $inProgressSeconds += ($after - $before)

                $detail = "the run reported status '$status' with no conclusion yet, after $([int]$inProgressSeconds)s of waiting"
                continue
            }

            $attemptsMade++
            $detail = "attempt $attemptsMade fetched a result carrying no conclusion (null or empty) -- this is DEF-55's literal signature"
        }

        if ($attemptsMade -ge $Attempts) { break }
        if ($DelaySeconds -gt 0) {
            if ($null -ne $Wait) { & $Wait $DelaySeconds } else { Start-Sleep -Seconds $DelaySeconds }
        }
    }

    return [pscustomobject]@{
        State        = 'Unavailable'
        Conclusion   = $null
        Verdict      = $null
        AttemptsMade = $attemptsMade
        Detail       = $detail
    }
}

# --- DEF-55: the ledger note for an unfetchable verdict ------------------
#
# This note must never carry a verdict field for the run, because there is no
# verdict to carry -- writing one is precisely what DEF-55 did. The test that
# matters asserts an ABSENCE (close-block.tests.ps1 test 11), so keep the
# string `Conclusion:` out of this function entirely, including inside any
# example command line quoted below.
function New-VerdictUnavailableNote {
    [CmdletBinding()]
    param(
        [string]$EntryLabel,
        [string]$BlockId,
        $RunId,
        [string]$HeadSha,
        [int]$AttemptsMade,
        $WatchExit,
        [string]$Detail,
        [string]$Dash = ([string][char]0x2014)
    )

    $note = @"
### OPEN $Dash $EntryLabel (verdict unavailable $Dash network, left OPEN)

- Owned by: **$BlockId**
- Run id: $RunId
- headSha: ``$HeadSha``
- Verdict: **unavailable** $Dash the run's state could not be fetched after
  $AttemptsMade attempt(s). This entry deliberately records NO verdict value
  for the run. An unfetchable verdict is not a failed run, and recording one
  as though it were is DEF-55 exactly: at P9-A that produced a FAILURE entry
  for a run that had SUCCEEDED.
- Last attempt: $Detail
- Watch: ``gh run watch $RunId --exit-status`` exited $WatchExit. Recorded,
  and NOT authoritative $Dash a connection error during the watch is exactly
  how DEF-55 began.
- The real state of this run is UNKNOWN to the session that wrote this entry.
  Learn it with ``gh run view $RunId``.
- Recovery, per DEF-55's own precedent: once connectivity returns, derive the
  verdict once, convert this entry to ``### CLEARED (superseded)`` with its
  text left intact, and close $BlockId again.
- Opened by: scripts/close-block.ps1.
"@
    return $note.TrimEnd()
}

# --- Shared: evidence filename lookup ------------------------------------
# Prefer the filename PROGRESS.md's row already commits to (its proof field,
# e.g. "ev:m2-p0b-scripts.txt", authored when the row was written) over
# inventing a new one -- close-block.ps1's own first real run (P0-B push 1)
# got this wrong: it always wrote "m2-<id>-close.txt", leaving the board's
# pre-existing proof pointer stale and pointing at a file that didn't exist.
# board.ps1 -Check caught it. Shared by both the PUSH and LOCAL-ONLY paths so
# they can never drift into two different naming schemes.
function Get-EvidenceFileName($BlockId, $ProgressPath) {
    $progressText = Get-Content -Path $ProgressPath -Raw -Encoding utf8
    $rowLineMatch = [regex]::Match($progressText, '(?m)^- \[ \] ' + [regex]::Escape($BlockId) + ' \|.*$')
    if ($rowLineMatch.Success) {
        $proofMatch = [regex]::Match($rowLineMatch.Value, 'proof:ev:([^\s|@]+)')
        if ($proofMatch.Success) { return $proofMatch.Groups[1].Value }
    }
    return "m2-$($BlockId.ToLower() -replace '-', '')-close.txt"
}

# --- Shared: tick PROGRESS.md's row to done -------------------------------
# Field-aware, not a prefix-only replace: rewrites the proof field to
# whatever the caller resolved (ev:<file>@<sha>), so the pointer is never
# left stale. Shared by both closing paths for the same reason as above.
function Set-ProgressRowDone($BlockId, $ProgressPath, $ProofValue) {
    $progressText = Get-Content -Path $ProgressPath -Raw -Encoding utf8
    $rowLineMatch = [regex]::Match($progressText, '(?m)^- \[ \] ' + [regex]::Escape($BlockId) + ' \|.*$')
    if (-not $rowLineMatch.Success) {
        Write-Host "WARNING: could not find an open '- [ ] $BlockId | ...' row in PROGRESS.md to tick. Evidence is written; tick the board by hand." -ForegroundColor Yellow
        return $false
    }
    # The "\s*\|\s*" delimiter consumes whitespace on both sides of each
    # pipe, so every field comes out already trimmed -- rejoining with
    # ' | ' reproduces the original spacing exactly, for fields left as-is.
    $oldLine = $rowLineMatch.Value
    $fields = $oldLine -split '\s*\|\s*', 7
    $fields[0] = "- [x] $BlockId"
    $fields[1] = "done"
    for ($i = 0; $i -lt $fields.Count; $i++) {
        if ($fields[$i] -like 'proof:*') { $fields[$i] = "proof:$ProofValue" }
    }
    $newLine = ($fields -join ' | ')
    $newProgressText = $progressText.Substring(0, $rowLineMatch.Index) + $newLine + $progressText.Substring($rowLineMatch.Index + $oldLine.Length)
    Set-Content -Path $ProgressPath -Value $newProgressText -Encoding utf8 -NoNewline
    Write-Host "PROGRESS.md: $BlockId ticked done, proof -> $ProofValue." -ForegroundColor Green
    return $true
}

# --- Shared: append a close stanza to a pre-existing evidence file --------
# DEF-25, fixed per decision 0022 (Decisions 3 and 4).
#
# Both close paths resolve the evidence filename from the row's own
# `proof:ev:` field, and when that file already exists neither may overwrite
# it -- write-evidence.ps1 hard-throws on an existing file, deliberately, so
# a session cannot quietly rewrite evidence it doesn't like. Both paths then
# ticked the row with HEAD's SHA anyway, producing `proof:ev:<file>@<sha>`
# whose file cannot contain the SHA it cites. board.ps1 -Check's
# SHA-integrity rule requires exactly that SHA to appear INSIDE the file, so
# a block that closed with every gate green would fail the very next -Check.
# Under decision 0019 a block routinely spans sessions and its substantive
# evidence pre-dates its close, so the pairing was wrong precisely in the
# case 0019 made normal.
#
# The fix appends a dated, machine-written stanza naming the SHA about to be
# cited. The file then genuinely contains it, and -Check passes for the same
# reason it passes on a fresh write: the rule is SATISFIED, not relaxed.
# Prior content is untouched -- this appends, it never rewrites, so
# write-evidence.ps1's guarantee is intact and the change is auditable in
# `git diff` in a way an overwrite would not be.
#
# Shared by both paths for the same reason Get-EvidenceFileName and
# Set-ProgressRowDone are shared: those exist because the two paths had
# already drifted into two behaviors once. The PUSH path is dead under 0019
# and cannot be exercised, so it inherits proven logic rather than an
# unverified copy.
#
# PS 5.1 trap (CLAUDE.md, "Platform facts"): piping into a *function* does
# not bind its parameter -- a function with no `process` block silently
# receives $null and writes an empty line, and an empty line in an evidence
# file is a claim with nothing behind it. The stanza is built into a
# variable, asserted non-empty, and only then written.
#
# P9-E: the two `Fail` calls became `throw` with their message text
# unchanged (decision 0073 Decision 5 -- see the header of this file). The
# `-ReadBack` parameter is a test seam and nothing else: production callers
# pass nothing and get the real Get-Content read below. It exists because the
# read-back assertion is a defensive branch that correct inputs can never
# reach -- the stanza always contains the SHA it just wrote -- so without an
# injectable read there is no honest way to prove the guard fires at all,
# and an unprovable guard is indistinguishable from an absent one.
function Add-CloseStanza($EvidenceFullPath, $BlockId, $Sha, $Mode, $PreflightResult, $Commits, $ReadBack) {
    $stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')

    $sb = New-Object System.Text.StringBuilder
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("## CLOSE STANZA ($Mode) -- appended by close-block.ps1")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("This file already existed when $BlockId closed, so the close did not")
    [void]$sb.AppendLine("rewrite it -- every section above is unchanged. This stanza is appended")
    [void]$sb.AppendLine("by the close itself so the file names the commit its board proof")
    [void]$sb.AppendLine("pointer cites (DEF-25, decision 0022).")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("- Block id:            $BlockId")
    [void]$sb.AppendLine("- Appended (UTC):      $stamp")
    [void]$sb.AppendLine("- Close mode:          $Mode")
    [void]$sb.AppendLine("- Cited commit:        $Sha")
    [void]$sb.AppendLine("- Pre-flight:          $PreflightResult")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("Commits this close covers:")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine($Commits)
    $stanza = $sb.ToString().TrimEnd()

    if ([string]::IsNullOrWhiteSpace($stanza)) {
        throw "refusing to append an empty close stanza to $EvidenceFullPath. The stanza built to nothing, which is the PS 5.1 pipe-into-function trap's signature -- an empty append would leave the proof pointer citing a SHA the file still does not contain."
    }

    Add-Content -Path $EvidenceFullPath -Value $stanza -Encoding utf8

    # Read back and prove the SHA actually landed, using the same test
    # board.ps1 -Check applies (`-notlike "*$sha*"`). Without this the fix
    # would be asserted rather than verified, and the failure it prevents is
    # silent by construction -- it surfaces only at the next -Check, in a
    # later session, on a block that already closed.
    if ($null -eq $ReadBack) {
        $after = Get-Content -Path $EvidenceFullPath -Raw -Encoding utf8
    } else {
        $after = & $ReadBack $EvidenceFullPath
    }
    if ($after -notlike "*$Sha*") {
        throw "appended a close stanza to $EvidenceFullPath but the file still does not contain '$Sha'. Do not tick the board -- board.ps1 -Check would fail on this row (DEF-25)."
    }
    Write-Host "Evidence file already existed: appended a $Mode close stanza citing $Sha (DEF-25, decision 0022)." -ForegroundColor Green
    Write-Host "  Verified: the file now contains the SHA its proof pointer will cite." -ForegroundColor DarkGray
}
