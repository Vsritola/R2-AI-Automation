# scripts/tests/close-block.tests.ps1
#
# The first automated gate that has ever read close-block.ps1.
#
# Runs as preflight gate 10 (decision 0073, Decision 6), which means it runs
# inside every close, which is why the three constraints below are hard:
#
#   1. Every fixture lives under a fresh temp directory below $env:TEMP,
#      removed in a finally. The suite ASSERTS its temp root is not under the
#      repository before it writes a byte.
#   2. It never reads or writes the real PROGRESS.md, the real
#      docs/verification/evidence/**, or the real ledger. Every board test
#      runs against a synthetic file.
#   3. Its git fixture sets core.autocrlf=true in the FIXTURE REPO'S OWN
#      config rather than inheriting this machine's. core.autocrlf is set in
#      the system gitconfig here, and a test that passes only because of an
#      ambient machine setting is a test that goes quietly green on the next
#      machine.
#
# Hand-rolled rather than Pester (decision 0073, Decision 3): PSScriptAnalyzer
# is not installed on this machine and the only Pester available is 3.4.0, the
# 2016 version Windows ships, whose `Should Be` dialect no current
# documentation teaches and whose faking support cannot express the case
# DEF-55 most needs -- a verdict fetch that fails the way a network failure
# fails. Installing Pester 5 from the Gallery would put the first unhashed
# dependency into the push gate, in a repository that pins Python packages by
# hash precisely so a gate cannot change underneath it. The precedent for
# hand-rolling is already here and load-bearing: board.ps1 -Check.
#
# Dialect: Windows PowerShell 5.1 ONLY. Pure ASCII, BOM-free (test 19).
#
# Usage:
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\tests\close-block.tests.ps1

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$scriptsDir = Split-Path -Parent $PSScriptRoot
$repoRoot   = Split-Path -Parent $scriptsDir
$libPath    = Join-Path $scriptsDir 'close-block.lib.ps1'
$closerPath = Join-Path $scriptsDir 'close-block.ps1'

# ---------------------------------------------------------------------------
# Assertion plumbing. Roughly thirty lines we maintain, named as a cost in
# 0073 Decision 3 rather than waved past.
# ---------------------------------------------------------------------------

$script:PassCount = 0
$script:FailCount = 0
$script:Failures  = @()

function Assert-True($Condition, $Message) {
    if (-not $Condition) { throw "assertion failed: $Message" }
}

function Assert-Equal($Expected, $Actual, $Message) {
    if ($Expected -ne $Actual) {
        throw "assertion failed: $Message (expected '$Expected', got '$Actual')"
    }
}

function Test-Case([string]$Name, [scriptblock]$Body) {
    try {
        & $Body
        $script:PassCount++
        Write-Host ("  PASS  " + $Name) -ForegroundColor Green
    } catch {
        $script:FailCount++
        $script:Failures += ($Name + " :: " + $_.Exception.Message)
        Write-Host ("  FAIL  " + $Name) -ForegroundColor Red
        Write-Host ("        " + $_.Exception.Message) -ForegroundColor DarkRed
    }
}

# Fixture plumbing only -- NOT the thing under test. Fixture setup has to run
# native git before the guard under test is known to exist (at red time it
# does not), and `git init` writes its default-branch hint to stderr, so this
# drops to 'Continue' locally and discards output. Assertions never use it.
function Invoke-FixtureGit {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $null = & git @args 2>&1
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $prev
    }
}

# ---------------------------------------------------------------------------
# Temp root, asserted outside the repository BEFORE anything is written.
# ---------------------------------------------------------------------------

$tempRoot = Join-Path $env:TEMP ("close-block-tests-" + [guid]::NewGuid().ToString('N').Substring(0, 12))
$repoFull = [System.IO.Path]::GetFullPath($repoRoot).TrimEnd('\')
$tempFull = [System.IO.Path]::GetFullPath($tempRoot).TrimEnd('\')
if ($tempFull.StartsWith($repoFull, [System.StringComparison]::OrdinalIgnoreCase)) {
    Write-Host "HALT: refusing to run. The fixture root '$tempFull' resolves INSIDE the repository at '$repoFull'." -ForegroundColor Red
    Write-Host "      These tests write git repositories and synthetic board files; inside the repo they would dirty the tree a close depends on being clean." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "close-block.ps1 tooling tests (preflight gate 10)" -ForegroundColor Cyan
Write-Host "  lib:     $libPath"
Write-Host "  fixture: $tempFull"
Write-Host ""

if (-not (Test-Path $libPath)) {
    Write-Host "HALT: $libPath not found. There is nothing to test." -ForegroundColor Red
    exit 1
}
. $libPath

New-Item -ItemType Directory -Path $tempRoot -Force | Out-Null

try {

    # =======================================================================
    # DEF-37 -- the guarded-native helper.
    #
    # The red half is PERMANENT, not a one-off scratch run: tests 01 and 04
    # execute the unguarded shape in-process every time this suite runs, so
    # preflight re-proves the defect on every close rather than taking a past
    # session's word for it.
    # =======================================================================

    Write-Host "DEF-37 -- native stderr must not read as failure" -ForegroundColor Cyan

    Test-Case '01  unguarded: merged stderr on a SUCCESSFUL native run throws NativeCommandError' {
        $prev = $ErrorActionPreference
        $threw = $false
        $fqid = ''
        try {
            $ErrorActionPreference = 'Stop'
            $null = & cmd.exe /c "echo informational 1>&2 & exit 0" 2>&1
        } catch {
            $threw = $true
            $fqid = [string]$_.FullyQualifiedErrorId
        } finally {
            $ErrorActionPreference = $prev
        }
        Assert-True $threw 'the unguarded shape must throw on a successful run -- this IS DEF-37, and if it stops throwing the guard below is no longer proven necessary'
        Assert-True ($fqid -like '*NativeCommandError*') "expected a NativeCommandError, got '$fqid'"
    }

    Test-Case '02  guarded: the same call does not throw and reports exit 0' {
        $prev = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Stop'
            $r = Invoke-NativeGuarded { cmd.exe /c "echo informational 1>&2 & exit 0" }
        } finally {
            $ErrorActionPreference = $prev
        }
        Assert-Equal 0 $r.ExitCode 'a successful native run must report exit 0 through the guard'
        Assert-True ($r.StdErr.Count -ge 1) 'the stderr line must be captured, not discarded -- otherwise this test would pass on a run that never produced the condition'
    }

    Test-Case '03  guarded: a genuinely NON-ZERO exit code is reported faithfully' {
        $prev = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Stop'
            $r = Invoke-NativeGuarded { cmd.exe /c "echo boom 1>&2 & exit 7" }
        } finally {
            $ErrorActionPreference = $prev
        }
        Assert-Equal 7 $r.ExitCode 'turning $ErrorActionPreference off must not turn FAILURES off -- this is the guard own risk and the test that matters most'
    }

    # The two halves get a fixture repo EACH, and the reason is itself a
    # measurement worth keeping: when the unguarded call throws, PowerShell's
    # terminating error unwinds while git is still mid-write, and git leaves
    # .git/index.lock behind. A second git add in the same repository then
    # fails with exit 128 -- "Another git process seems to be running" -- which
    # would look like the guard failing when it is nothing of the sort. It is
    # also a fact about DEF-37 in the field: the close it killed at P4R-B did
    # not merely stop, it stopped holding a lock.
    function New-Def37Fixture($Name) {
        $fx = Join-Path $tempRoot $Name
        New-Item -ItemType Directory -Path $fx -Force | Out-Null
        Push-Location $fx
        try {
            Assert-Equal 0 (Invoke-FixtureGit -c init.defaultBranch=main init -q .) 'git init in the fixture must succeed'
            Assert-Equal 0 (Invoke-FixtureGit config core.autocrlf true) 'the fixture must set autocrlf in its OWN config'
            $local = & git config --local --get core.autocrlf
            Assert-Equal 'true' ([string]$local).Trim() 'the fixture repo must carry core.autocrlf=true itself, not inherit it from this machine -- a test that passes only on an ambient system setting goes quietly green on the next machine'
            [System.IO.File]::WriteAllText((Join-Path $fx 'lf.txt'), "a`nb`nc`n")
        } finally {
            Pop-Location
        }
        return $fx
    }

    Test-Case '04  field reproduction: git add on an LF file under core.autocrlf=true' {
        $fxRed = New-Def37Fixture 'def37-unguarded'
        Push-Location $fxRed
        $prev = $ErrorActionPreference
        $threw = $false
        try {
            $ErrorActionPreference = 'Stop'
            $null = & git add lf.txt 2>&1
        } catch {
            $threw = $true
        } finally {
            $ErrorActionPreference = $prev
            Pop-Location
        }
        Assert-True $threw 'the unguarded git add must throw -- this is DEF-37 in the field, at the exact call shape that killed a close between the tick and its commit'

        $fxGreen = New-Def37Fixture 'def37-guarded'
        Push-Location $fxGreen
        try {
            $ErrorActionPreference = 'Stop'
            $r = Invoke-NativeGuarded { git add lf.txt }
        } finally {
            $ErrorActionPreference = $prev
            Pop-Location
        }
        # Deliberately NOT asserting git's warning text: a git version may
        # reword it. The throw and the exit code are the contract.
        Assert-Equal 0 $r.ExitCode 'the guarded git add must report exit 0'
        Assert-True ($r.StdErr.Count -ge 1) 'git must have written to stderr, or this run did not reproduce the condition at all and the guarded half proves nothing'
    }

    # =======================================================================
    # DEF-55 -- verdict resolution reports three states, not two.
    #
    # Resolve-CiVerdict takes the fetch as an injectable scriptblock plus
    # -Attempts/-DelaySeconds, so every case below runs against a fake: no
    # network, no sleeping, and the failure modes are reproducible rather
    # than waited for.
    # =======================================================================

    Write-Host ""
    Write-Host "DEF-55 -- an unfetchable verdict is not a red verdict" -ForegroundColor Cyan

    Test-Case '05  fetch throws on every attempt          -> Unavailable' {
        $r = Resolve-CiVerdict -Fetch { throw 'connection reset by peer' } -Attempts 3 -DelaySeconds 0
        Assert-Equal 'Unavailable' $r.State 'a fetch that never succeeds must not be reported as a failed run'
        Assert-Equal 3 $r.AttemptsMade 'all three attempts must be made before giving up'
    }

    Test-Case '06  conclusion is the empty string          -> Unavailable' {
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ conclusion = '' } } -Attempts 2 -DelaySeconds 0
        Assert-Equal 'Unavailable' $r.State 'an empty conclusion is DEF-55 literal artifact -- it rendered as Conclusion: ** for a run that had SUCCEEDED'
    }

    Test-Case '07  conclusion is null                      -> Unavailable' {
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ conclusion = $null } } -Attempts 2 -DelaySeconds 0
        Assert-Equal 'Unavailable' $r.State 'a null conclusion is not a red run'
    }

    Test-Case '08  conclusion is failure                   -> Failure' {
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ conclusion = 'failure' } } -Attempts 3 -DelaySeconds 0
        Assert-Equal 'Failure' $r.State 'a fetched non-success conclusion is a genuine failure and must still take the existing branch'
        Assert-Equal 'failure' $r.Conclusion 'the fetched conclusion must be carried through verbatim'
    }

    Test-Case '09  conclusion is success                   -> Success' {
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ conclusion = 'success' } } -Attempts 3 -DelaySeconds 0
        Assert-Equal 'Success' $r.State 'the happy path must be unchanged'
        Assert-Equal 1 $r.AttemptsMade 'a first-attempt success must not retry'
    }

    Test-Case '10  attempt 1 throws, attempt 2 succeeds    -> Success' {
        $script:fetchCalls = 0
        $fetch = {
            $script:fetchCalls++
            if ($script:fetchCalls -eq 1) { throw 'connection reset by peer' }
            return [pscustomobject]@{ conclusion = 'success' }
        }
        $r = Resolve-CiVerdict -Fetch $fetch -Attempts 3 -DelaySeconds 0
        Assert-Equal 'Success' $r.State 'the retry must actually retry'
        Assert-Equal 2 $r.AttemptsMade 'proves the retry ran, rather than the default merely being lucky'
    }

    Test-Case '11  the Unavailable ledger note carries NO Conclusion: line' {
        $note = New-VerdictUnavailableNote -EntryLabel 'T1-A push 1' -BlockId 'T1-A' -RunId 1234567 -HeadSha 'abcdef1234567890' -AttemptsMade 3 -WatchExit 1 -Detail 'attempt 3 threw: connection reset by peer'
        Assert-True ($note -notlike '*Conclusion:*') 'DEF-55 literal artifact was a Conclusion: line wrapped around an empty string; asserting its ABSENCE is what makes the fix a fix'
        Assert-True ($note -like '*verdict unavailable*') 'the note must say plainly that the verdict could not be fetched'
        Assert-True ($note -like '*1234567*') 'the note must name the run id, which is how the operator recovers the real state'
        Assert-True ($note -like '*gh run view*') 'the note must name the command that learns the truth'
        Assert-True ($note -like '*3*') 'the note must state how many attempts were made'
    }

    # =======================================================================
    # The moved helpers -- regression cover, i.e. do not break DEF-25 while
    # fixing DEF-37 and DEF-55. Every one of these runs against a synthetic
    # board and a fixture evidence file under the temp root; none of them can
    # see the real PROGRESS.md, the real evidence directory, or the ledger.
    # =======================================================================

    Write-Host ""
    Write-Host "Moved helpers -- DEF-25 and the board tick must not regress" -ForegroundColor Cyan

    # The real PROGRESS.md carries a UTF-8 BOM (Set-Content -Encoding utf8
    # under 5.1 writes one), so the fixture is written the same way. A
    # fixture that differed in encoding from the file the helper really
    # edits would prove something about a file that does not exist.
    $boardRows = @(
        '# SYNTHETIC BOARD -- fixture only',
        '',
        '- [ ] T1-A | todo | L4 | dep:- | spec:- | proof:ev:m2-t1a-thing.txt | scope for A',
        '- [ ] T1-B | todo | L4 | dep:T1-A | spec:docs/plans/T1-B.md | proof:- | scope for B | with an embedded pipe',
        '- [x] T1-C | done | L1 | dep:- | spec:- | proof:ev:m2-t1c.txt@deadbeef | scope for C',
        ''
    )
    function New-FixtureBoard($Path) {
        Set-Content -Path $Path -Value ($boardRows -join "`r`n") -Encoding utf8 -NoNewline
    }

    Test-Case '12  Get-EvidenceFileName returns the row own proof:ev: filename' {
        $p = Join-Path $tempRoot 'board12.md'
        New-FixtureBoard $p
        Assert-Equal 'm2-t1a-thing.txt' (Get-EvidenceFileName -BlockId 'T1-A' -ProgressPath $p) 'the row filename must win over an invented one -- inventing one is what left P0-B proof pointer aimed at a file that did not exist'
    }

    Test-Case '13  Get-EvidenceFileName falls back to m2-<id>-close.txt' {
        $p = Join-Path $tempRoot 'board13.md'
        New-FixtureBoard $p
        Assert-Equal 'm2-t1b-close.txt' (Get-EvidenceFileName -BlockId 'T1-B' -ProgressPath $p) 'a row with no proof:ev: field falls back'
        Assert-Equal 'm2-zz9-close.txt' (Get-EvidenceFileName -BlockId 'ZZ-9' -ProgressPath $p) 'an absent row falls back too'
    }

    Test-Case '14  Set-ProgressRowDone ticks, sets done, rewrites proof, changes nothing else' {
        $p = Join-Path $tempRoot 'board14.md'
        New-FixtureBoard $p
        $before = [System.IO.File]::ReadAllText($p)
        $ok = Set-ProgressRowDone -BlockId 'T1-B' -ProgressPath $p -ProofValue 'ev:m2-t1b.txt@0123456'
        Assert-True $ok 'the tick must report success'
        $after = [System.IO.File]::ReadAllText($p)

        $beforeLines = $before -split "`r`n"
        $afterLines  = $after  -split "`r`n"
        Assert-Equal $beforeLines.Count $afterLines.Count 'the tick must not add or remove lines'

        $expected = '- [x] T1-B | done | L4 | dep:T1-A | spec:docs/plans/T1-B.md | proof:ev:m2-t1b.txt@0123456 | scope for B | with an embedded pipe'
        Assert-Equal $expected $afterLines[3] 'checkbox, status and proof change; lane, dep, spec, the scope text and every separator survive byte-identical, including the pipe inside the scope'

        for ($i = 0; $i -lt $beforeLines.Count; $i++) {
            if ($i -eq 3) { continue }
            Assert-Equal $beforeLines[$i] $afterLines[$i] "line $i must be byte-identical -- the tick touches exactly one row"
        }
    }

    Test-Case '15  Set-ProgressRowDone returns false and warns when the row is absent' {
        $p = Join-Path $tempRoot 'board15.md'
        New-FixtureBoard $p
        $before = [System.IO.File]::ReadAllText($p)
        # Write-Host writes to the information stream in 5.1, so 6>&1 captures
        # the warning alongside the return value.
        $captured = @(Set-ProgressRowDone -BlockId 'NO-SUCH' -ProgressPath $p -ProofValue 'ev:x.txt@abc' 6>&1)
        $returned = @($captured | Where-Object { $_ -is [bool] })
        $messages = (@($captured | Where-Object { $_ -isnot [bool] }) | ForEach-Object { $_.ToString() }) -join "`n"
        Assert-Equal 1 $returned.Count 'exactly one boolean must come back'
        Assert-Equal $false $returned[0] 'an absent row returns false rather than throwing -- evidence is already written by then, and a throw would strand it'
        Assert-True ($messages -like '*WARNING*') 'the caller must be told, not silently given a false'
        Assert-Equal $before ([System.IO.File]::ReadAllText($p)) 'an absent row must leave the board untouched'
    }

    Test-Case '16  Add-CloseStanza appends, and the file then contains the cited SHA' {
        $f = Join-Path $tempRoot 'ev16.txt'
        Set-Content -Path $f -Value "# EXISTING EVIDENCE`r`n`r`nsection 1 body`r`n" -Encoding utf8 -NoNewline
        Add-CloseStanza -EvidenceFullPath $f -BlockId 'T1-A' -Sha 'cafebabe1234' -Mode 'LOCAL-ONLY' -PreflightResult 'exit 0' -Commits 'cafebabe1234 some commit' | Out-Null
        $after = [System.IO.File]::ReadAllText($f)
        Assert-True ($after -like '*cafebabe1234*') 'this is the DEF-25 guarantee board.ps1 -Check depends on: the file must contain the SHA its proof pointer will cite'
        Assert-True ($after -like '*CLOSE STANZA (LOCAL-ONLY)*') 'the stanza must be labelled with the close mode'
    }

    Test-Case '17  Add-CloseStanza THROWS when its read-back assertion fails' {
        $f = Join-Path $tempRoot 'ev17.txt'
        Set-Content -Path $f -Value "# EXISTING EVIDENCE`r`n" -Encoding utf8 -NoNewline
        $msg = $null
        try {
            Add-CloseStanza -EvidenceFullPath $f -BlockId 'T1-A' -Sha 'facefeed9999' -Mode 'PUSH' -PreflightResult 'exit 0' -Commits 'facefeed9999 c' -ReadBack { param($p) 'a read-back that does not contain the sha' } | Out-Null
        } catch {
            $msg = $_.Exception.Message
        }
        Assert-True ($null -ne $msg) 'the guard must fire -- it throws now rather than calling exit, so a dot-sourced test host survives to report it (0073 Decision 5)'
        Assert-True ($msg -like '*does not contain*') "the message must name the failure, got '$msg'"
        Assert-True ($msg -like '*DEF-25*') 'the message must still cite the defect it prevents'
    }

    Test-Case '18  Add-CloseStanza leaves prior content byte-for-byte intact' {
        $f = Join-Path $tempRoot 'ev18.txt'
        Set-Content -Path $f -Value "# EXISTING EVIDENCE`r`n`r`nline two`r`nline three`r`n" -Encoding utf8 -NoNewline
        $before = [System.IO.File]::ReadAllBytes($f)
        Add-CloseStanza -EvidenceFullPath $f -BlockId 'T1-A' -Sha 'beadfeed7777' -Mode 'LOCAL-ONLY' -PreflightResult 'exit 0' -Commits 'beadfeed7777 c' | Out-Null
        $after = [System.IO.File]::ReadAllBytes($f)
        Assert-True ($after.Length -gt $before.Length) 'the append must actually append'
        for ($i = 0; $i -lt $before.Length; $i++) {
            if ($after[$i] -ne $before[$i]) {
                throw "assertion failed: byte $i changed ($($before[$i]) -> $($after[$i])). write-evidence.ps1 never-rewrite guarantee (0022 Decision 5) says the append must not step around it."
            }
        }
    }

    # =======================================================================
    # DEF-56 -- a run that is STILL RUNNING has answered.
    #
    # close-block.ps1:373 already asks `gh run view` for `status` as well as
    # `conclusion`; the lib threw the status away. A run answering honestly
    # with "in progress, no conclusion yet" was therefore indistinguishable
    # from a fetch that FAILED, and burned DEF-55's three-attempt budget in
    # about ten seconds against a run with minutes left. Cost: a second push
    # and a second CI run over bookkeeping commits, twice in one four-close
    # sequence.
    #
    # Bounds named in record 0090 decision 8, not invented here: 10 minutes of
    # elapsed wall time in the in-progress state. Both the clock and the wait
    # are injectable, so every case below runs against fakes -- no network and
    # no sleeping, exactly as 05-11 already pin DEF-55.
    #
    # The rule the whole section exists to hold: an in-progress answer must
    # NOT consume one of the three fetch attempts. That budget governs the
    # fetch-FAILED path and nothing else.
    # =======================================================================

    Write-Host ""
    Write-Host "DEF-56 -- still running is an answer, not a failed attempt" -ForegroundColor Cyan

    # A fake clock that only moves when the code under test waits. Real
    # elapsed time then plays no part in any assertion below, which is what
    # makes a 10-minute cap testable in milliseconds.
    function New-FakeClock {
        $state = [pscustomobject]@{ Seconds = 0.0; Waits = 0 }
        $state | Add-Member -MemberType ScriptMethod -Name Elapsed -Value { $this.Seconds }
        $state | Add-Member -MemberType ScriptMethod -Name Advance -Value {
            param($s) $this.Seconds += [double]$s; $this.Waits++
        }
        return $state
    }

    Test-Case '20  in progress, then success            -> Success, and it cost NO attempt' {
        $clock = New-FakeClock
        $script:calls = 0
        $fetch = {
            $script:calls++
            if ($script:calls -lt 4) {
                return [pscustomobject]@{ status = 'in_progress'; conclusion = '' }
            }
            return [pscustomobject]@{ status = 'completed'; conclusion = 'success' }
        }
        $r = Resolve-CiVerdict -Fetch $fetch -Attempts 3 -DelaySeconds 0 `
            -InProgressPollSeconds 15 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Success' $r.State 'a run that was merely still running must resolve once it finishes'
        Assert-Equal 'success' $r.Conclusion 'the conclusion must be carried through verbatim'
        Assert-Equal 1 $r.AttemptsMade 'THE DEF-56 assertion: three in-progress answers must consume ZERO of the three fetch attempts, so the successful fetch is attempt 1'
        Assert-Equal 4 $script:calls 'the fetch must actually have been re-issued rather than the first answer being reused'
        Assert-Equal 3 $clock.Waits 'it must have waited between polls rather than spinning'
    }

    Test-Case '21  in progress forever                  -> Unavailable at the cap' {
        $clock = New-FakeClock
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ status = 'in_progress'; conclusion = '' } } `
            -Attempts 3 -DelaySeconds 0 -InProgressPollSeconds 60 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Unavailable' $r.State 'a wedged run must end the close rather than hang it -- and what you get is DEF-55 safe outcome, not a false verdict'
        Assert-Equal 0 $r.AttemptsMade 'no FETCH ever failed, so the fetch-attempt budget must read zero'
        Assert-True ($r.Detail -like '*600*') 'the detail must name the cap it hit, or the operator cannot tell a wedged run from a broken network'
        Assert-True ($clock.Elapsed() -ge 600) 'the cap is on ELAPSED TIME: it must not give up before the bound the record names'
        Assert-True ($clock.Elapsed() -lt 1200) 'nor may it wait indefinitely past it'
    }

    Test-Case '22  fetch throws three times             -> DEF-55 budget UNTOUCHED' {
        $clock = New-FakeClock
        $r = Resolve-CiVerdict -Fetch { throw 'connection reset by peer' } `
            -Attempts 3 -DelaySeconds 0 -InProgressPollSeconds 15 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Unavailable' $r.State 'DEF-55 outcome must be reachable exactly as before'
        Assert-Equal 3 $r.AttemptsMade 'a more patient closer must not become a less careful one: the three-attempt budget is 0073 decision 2 and this fix does not touch it'
    }

    Test-Case '23  a throw and an in-progress answer are counted DIFFERENTLY' {
        $clock = New-FakeClock
        $script:mixed = 0
        $fetch = {
            $script:mixed++
            if ($script:mixed -eq 1) { throw 'connection reset by peer' }
            if ($script:mixed -eq 2) { return [pscustomobject]@{ status = 'queued'; conclusion = '' } }
            return [pscustomobject]@{ status = 'completed'; conclusion = 'success' }
        }
        $r = Resolve-CiVerdict -Fetch $fetch -Attempts 3 -DelaySeconds 0 `
            -InProgressPollSeconds 15 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Success' $r.State 'the run finished, so the verdict is the run verdict'
        Assert-Equal 2 $r.AttemptsMade 'one throw and one success are two attempts; the queued answer between them is not an attempt at all'
    }

    Test-Case '24  empty conclusion on a FINISHED run   -> still DEF-55 Unavailable' {
        $clock = New-FakeClock
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ status = 'completed'; conclusion = '' } } `
            -Attempts 2 -DelaySeconds 0 -InProgressPollSeconds 15 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Unavailable' $r.State 'DEF-55 literal signature must not be reclassified as in-progress'
        Assert-Equal 2 $r.AttemptsMade 'it is a fetch that produced nothing usable, so it DOES consume the budget'
        Assert-Equal 0 $clock.Waits 'and it must not wait: the run is finished, so waiting for it to finish is waiting forever'
    }

    Test-Case '25  a result with NO status field at all -> DEF-55 Unavailable, unchanged' {
        $clock = New-FakeClock
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ conclusion = $null } } `
            -Attempts 2 -DelaySeconds 0 -InProgressPollSeconds 15 -InProgressCapSeconds 600 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Unavailable' $r.State 'the shape tests 06 and 07 pin must survive the fix untouched'
        Assert-Equal 0 $clock.Waits 'an absent status is not an in-progress status'
    }

    Test-Case '26  the DEFAULTS are the bounds record 0090 decision 8 names' {
        # Behavioural rather than introspective: the closer calls this with
        # neither bound supplied, so what matters is what happens when they
        # are omitted -- not what the parameter block says. A default changed
        # in the signature and not in the record fails here.
        $clock = New-FakeClock
        $r = Resolve-CiVerdict -Fetch { [pscustomobject]@{ status = 'in_progress'; conclusion = '' } } `
            -Attempts 3 -DelaySeconds 0 `
            -ElapsedSeconds { $clock.Elapsed() } -Wait { param($s) $clock.Advance($s) }

        Assert-Equal 'Unavailable' $r.State 'the default path must still terminate'
        Assert-True ($clock.Elapsed() -ge 600) 'the DEFAULT cap must be the 10 minutes the record names, measured by waiting that long'
        Assert-True ($clock.Elapsed() -lt 660) 'and it must not overshoot it by a whole poll interval more than once'
        Assert-Equal 40 $clock.Waits 'the DEFAULT poll interval must be 15s: 600 / 15 = 40 polls to reach the cap'
    }

    # =======================================================================
    # The files themselves.
    # =======================================================================

    Write-Host ""
    Write-Host "Source hygiene" -ForegroundColor Cyan

    Test-Case '19  close-block.lib.ps1 and close-block.tests.ps1 are pure ASCII and BOM-free' {
        foreach ($p in @($libPath, $PSCommandPath)) {
            Assert-True (Test-Path $p) "$p must exist"
            $bytes = [System.IO.File]::ReadAllBytes($p)
            $high = @($bytes | Where-Object { $_ -gt 127 })
            Assert-Equal 0 $high.Count "$p carries $($high.Count) non-ASCII byte(s). 5.1 decodes a BOM-less .ps1 as ANSI, so a non-ASCII literal arrives mangled in the RUNNING script -- and a script that generates prose then corrupts its own output silently."
        }
    }

} finally {
    if (Test-Path $tempRoot) {
        Remove-Item -Recurse -Force $tempRoot -ErrorAction SilentlyContinue
    }
}

Write-Host ""
$total = $script:PassCount + $script:FailCount
if ($script:FailCount -gt 0) {
    Write-Host "FAILED: $($script:FailCount) of $total close-block.ps1 tooling tests failed." -ForegroundColor Red
    foreach ($f in $script:Failures) { Write-Host "  - $f" -ForegroundColor DarkRed }
    exit 1
}
Write-Host "PASSED: $total of $total close-block.ps1 tooling tests." -ForegroundColor Green
exit 0
