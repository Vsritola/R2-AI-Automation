# scripts/tools/verify-functions.ps1
#
# The FUNCTION PARITY SUITE (TE-S0; DEPLOYMENT_AND_VERIFICATION.md section 3.1).
#
# It executes every control this repository has and writes ONE comparable text
# report to stdout. Run it before a token-economy stage ships, after it ships,
# and after any rollback: two runs must diff to nothing when nothing changed.
# That is the whole design constraint, and everything odd below follows from it.
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\tools\verify-functions.ps1 > parity.txt
#
# WHAT "SORTED AND FREE OF TIMESTAMPS, PIDS AND PATHS" MEANS HERE.
# Section 3.1's wording is honoured as: steps appear in a FIXED order, and
# wherever a step emits a SET (gate lines, failure lists, row ids, refusal
# lines) that set is sorted, so ordering nondeterminism cannot produce a diff.
# The file is not globally alphabetised -- that would be stable and unreadable.
# Timestamps are stripped from every captured log line, no process id is ever
# emitted, and no filesystem path is emitted (sandbox roots carry a GUID, so
# printing one would diff on every run by construction).
#
# FIELDS DELIBERATELY EXCLUDED, each because it drifts for a reason that has
# nothing to do with a function changing:
#   - board.ps1 -Check WALL TIME. It grows with every close (TE-S0 F4; 0166 C11).
#   - close-block.ps1 -WhatIf EXIT CODE. It is a function of tree state -- clean
#     or dirty, ahead N or not -- not of the script.
#   - The ABSOLUTE line counts of the two hook logs. Any other session running
#     concurrently adds lines. The parity field is "did this log gain lines",
#     which is the question section 3.1 is actually asking.
#
# ASCII. The report is pure ASCII by construction: Ascii() rewrites any
# character above 126 as <U+XXXX> before it reaches the report, and the trailer
# reports how many characters that touched. This is not decoration -- a pure
# ASCII report is byte-identical under every encoding a caller might capture it
# with, which removes a whole class of false diffs (CLAUDE.md, Platform facts:
# Get-Content defaults to the ANSI codepage in 5.1, and a captured child stream
# may arrive in the OEM codepage).
#
# STREAMS. The report goes to STDOUT (Write-Output). Progress chatter goes to
# STDERR. Redirect stdout alone and you get the report and nothing else.
#
# -Only <names> is a DIAGNOSTIC. The default is every step. A scoped run is not
# a parity run and cannot be passed off as one: the header records exactly what
# was asked for, so a scoped report diffs against a full one on its third line.
#
# Dialect: Windows PowerShell 5.1 ONLY (no pwsh on this machine). No `&&`, no
# `||`, no ternary, no `??`, no `ConvertFrom-Json -AsHashtable`.

[CmdletBinding()]
param(
    [string[]]$Only = @()
)

# Native commands are invoked everywhere below and several of them write to
# stderr on a clean run. Under 'Stop' that is a terminating NativeCommandError
# even at exit 0 (CLAUDE.md, Platform facts). Judge by exit code instead.
$ErrorActionPreference = 'Continue'

$toolsDir = $PSScriptRoot
$scriptsDir = Split-Path -Parent $toolsDir
$repoRoot = Split-Path -Parent $scriptsDir

$script:Report = New-Object System.Collections.Generic.List[string]
$script:Sandboxes = New-Object System.Collections.Generic.List[string]
$script:Escaped = 0

function Ascii([string]$s) {
    if ($null -eq $s) { return '' }
    $sb = New-Object System.Text.StringBuilder
    foreach ($ch in $s.ToCharArray()) {
        $code = [int][char]$ch
        if ($code -eq 9) {
            [void]$sb.Append(' ')
        } elseif ($code -lt 32 -or $code -gt 126) {
            [void]$sb.Append(('<U+{0:X4}>' -f $code))
            $script:Escaped = $script:Escaped + 1
        } else {
            [void]$sb.Append($ch)
        }
    }
    return $sb.ToString()
}

function Emit([string]$line) { $script:Report.Add((Ascii $line)) | Out-Null }
function Note([string]$line) { [Console]::Error.WriteLine($line) }

function Strip-Stamp([string]$line) {
    # Every log line this suite reads begins with an ISO-8601 UTC stamp written
    # by the script that produced it. Drop it; keep everything after.
    return ($line -replace '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\s+', '')
}

function Read-Lines([string]$path) {
    if (-not (Test-Path $path)) { return @() }
    return @(Get-Content -Path $path -Encoding utf8)
}

function Line-Count([string]$path) {
    # NOT Measure-Object -Line: it does not count blank lines and disagrees with
    # Select-String's LineNumber (CLAUDE.md, Platform facts).
    return @(Read-Lines $path).Count
}

function New-Sandbox([string]$tag) {
    $p = Join-Path $env:TEMP ('r2ai-parity-' + $tag + '-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $p -Force | Out-Null
    $script:Sandboxes.Add($p) | Out-Null
    return $p
}

function Count-Markers([string]$dir) {
    $m = @(Get-ChildItem -Path $dir -Filter '.stop-blocked-*.log' -Force -ErrorAction SilentlyContinue)
    return $m.Count
}

# -File passes every argument as a LITERAL string, so `-Only a,b` arrives as the
# single element 'a,b' rather than a two-element array -- and a Want() that
# tested the raw array would silently match nothing and skip every step while
# still exiting 0. Split on commas here, once.
$script:OnlySteps = @()
foreach ($o in $Only) {
    foreach ($piece in ($o -split ',')) {
        $t = $piece.Trim()
        if ($t.Length -gt 0) { $script:OnlySteps += $t }
    }
}

function Want([string]$step) {
    if ($script:OnlySteps.Count -eq 0) { return $true }
    return ($script:OnlySteps -contains $step)
}

function Run-Child([string]$exe, [string[]]$argList, [string]$workDir, [string]$stdinFile) {
    # Start-Process rather than the call operator, because several steps need a
    # redirected stdin with a real EOF -- the shape a Stop hook firing actually
    # has -- and because a redirected child keeps a long gate's stdout out of
    # the transcript entirely.
    #
    # NOT -Wait. Start-Process -Wait waits for the process AND EVERY DESCENDANT,
    # and preflight's .NET gates leave an MSBuild worker node running with
    # /nodeReuse:true. The node never exits, so -Wait never returns: measured
    # here, once, as a suite run that sat for 43 minutes after its preflight
    # child had already exited, with the node idle at 3.7 seconds of CPU. This
    # is the same family as the dotnet-build-server pipe trap CLAUDE.md records
    # for close-block.ps1, one level further in. WaitForExit() on the process
    # object waits for THAT process only, which is the question being asked.
    $io = New-Sandbox 'io'
    $outF = Join-Path $io 'out.txt'
    $errF = Join-Path $io 'err.txt'
    $splat = @{
        FilePath               = $exe
        ArgumentList           = $argList
        RedirectStandardOutput = $outF
        RedirectStandardError  = $errF
        NoNewWindow            = $true
        PassThru               = $true
    }
    if ($workDir) { $splat['WorkingDirectory'] = $workDir }
    if ($stdinFile) { $splat['RedirectStandardInput'] = $stdinFile }
    $proc = Start-Process @splat
    # Touching .Handle CACHES the process handle. Without -Wait, PowerShell does
    # not retain one, and .ExitCode then returns $null -- which printed as a
    # blank `exit:` field: a parity report quietly asserting nothing about the
    # exit code of every control it runs. Caught by reading the report back, not
    # by the script failing, because nothing failed.
    $null = $proc.Handle
    $proc.WaitForExit()
    $code = $proc.ExitCode
    if ($null -eq $code) { $code = 'UNKNOWN (no exit code available)' }
    return [PSCustomObject]@{
        ExitCode = $code
        Out      = @(Read-Lines $outF)
        Err      = @(Read-Lines $errF)
    }
}

$psExe = 'powershell.exe'
$psBase = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File')

$venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'
$pythonExe = 'python'
$pythonKind = 'PATH'
if (Test-Path $venvPython) { $pythonExe = $venvPython; $pythonKind = 'repo .venv' }

# ---------------------------------------------------------------- header ----

$stepNames = @('board-check', 'board-default', 'board-id', 'stop-check',
               'brief-check-staged', 'preflight', 'close-block-whatif', 'hooks')
$asked = 'ALL'
if ($script:OnlySteps.Count -gt 0) { $asked = (($script:OnlySteps | Sort-Object) -join ',') }
$unknown = @($script:OnlySteps | Where-Object { $stepNames -notcontains $_ } | Sort-Object)

Emit '=== verify-functions.ps1 -- R2-AI function parity suite ==='
Emit 'suite-version: 1'
Emit ('steps-run: ' + $asked)
Emit ('steps-defined: ' + ($stepNames -join ','))
Emit ('python-interpreter: ' + $pythonKind)
Emit 'excluded-by-design: board-check wall time; close-block -WhatIf exit code; absolute hook-log line counts'
if ($unknown.Count -gt 0) { Emit ('UNKNOWN-STEPS-REQUESTED: ' + ($unknown -join ',') + ' -- these matched no step and ran nothing') }
Emit ''

# ------------------------------------------------------------ board-check ---

if (Want 'board-check') {
    Note 'step: board-check'
    Emit '--- STEP board-check ---'
    $r = Run-Child $psExe ($psBase + @((Join-Path $scriptsDir 'board.ps1'), '-Check')) $repoRoot $null
    Emit ('exit: ' + $r.ExitCode)
    $verdict = @($r.Out | Where-Object { $_ -match '^(PASS|FAIL):' })
    if ($verdict.Count -eq 0) {
        Emit 'verdict: NONE -- board.ps1 -Check printed no PASS:/FAIL: line'
    } else {
        foreach ($v in $verdict) { Emit ('verdict: ' + $v) }
    }
    $fails = @($r.Out | Where-Object { $_ -match '^\s+-\s' } | Sort-Object)
    Emit ('failure-lines: ' + $fails.Count)
    foreach ($f in $fails) { Emit ('  ' + $f.Trim()) }
    Emit ''
}

# ---------------------------------------------------------- board-default ---

if (Want 'board-default') {
    Note 'step: board-default'
    Emit '--- STEP board-default ---'
    $r = Run-Child $psExe ($psBase + @((Join-Path $scriptsDir 'board.ps1'))) $repoRoot $null
    Emit ('exit: ' + $r.ExitCode)
    # Row ids only. The Scope field is the whole row prose: long, em-dashed, and
    # rewritten by every board edit. The parity field section 3.1 names is "the
    # NEXT row it names", which is the id.
    $section = 'NONE'
    $buckets = @{ 'IN PROGRESS' = (New-Object System.Collections.Generic.List[string]);
                  'BLOCKED'     = (New-Object System.Collections.Generic.List[string]);
                  'NEXT'        = (New-Object System.Collections.Generic.List[string]) }
    $noneMsg = ''
    foreach ($line in $r.Out) {
        if ($line -match '^IN PROGRESS:') { $section = 'IN PROGRESS'; continue }
        if ($line -match '^BLOCKED:') { $section = 'BLOCKED'; continue }
        if ($line -match '^NEXT \(deps satisfied\):') { $section = 'NEXT'; continue }
        if ($line -match '^NEXT: none actionable') { $noneMsg = $line; $section = 'NONE'; continue }
        if ($section -eq 'NONE') { continue }
        if ($line -match '^\s+(\S+)\s*\|') { $buckets[$section].Add($Matches[1]) | Out-Null }
    }
    foreach ($k in @('IN PROGRESS', 'BLOCKED', 'NEXT')) {
        $ids = @($buckets[$k] | Sort-Object)
        Emit ($k.ToLower().Replace(' ', '-') + '-count: ' + $ids.Count)
        foreach ($i in $ids) { Emit ('  ' + $i) }
    }
    if ($noneMsg) { Emit ('none-message: ' + $noneMsg) }
    Emit ''
}

# --------------------------------------------------------------- board-id ---

if (Want 'board-id') {
    Note 'step: board-id'
    Emit '--- STEP board-id ---'
    # -Id is the THIRD board view and it exists today. TE-S0 fact F2 records
    # only -Check and -State, which is incomplete -- see the drift note in this
    # block's evidence. It is covered because TE-S3 rewrites the same param
    # block and the same row-rendering code that -Id runs through, so leaving it
    # out would leave a regression path open in the one file that stage edits.
    $r = Run-Child $psExe ($psBase + @((Join-Path $scriptsDir 'board.ps1'), '-Id', 'P0-C')) $repoRoot $null
    Emit ('exit: ' + $r.ExitCode)
    $fields = @($r.Out | Where-Object { $_ -match '^(Id|Status|Lane|Checked|Malformed)\s*:' } | ForEach-Object { $_.Trim() } | Sort-Object)
    Emit ('field-lines: ' + $fields.Count)
    foreach ($f in $fields) { Emit ('  ' + $f) }
    Emit ''
}

# ------------------------------------------------------------- stop-check ---

if (Want 'stop-check') {
    Note 'step: stop-check (seven DEF-30 cases)'
    Emit '--- STEP stop-check (DEF-30 seven-case matrix) ---'

    $sb = New-Sandbox 'stopcheck'
    New-Item -ItemType Directory -Path (Join-Path $sb 'scripts') -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $sb 'docs\verification') -Force | Out-Null
    New-Item -ItemType Directory -Path (Join-Path $sb '.claude\hooks') -Force | Out-Null

    # Doctored COPIES only, in a sandbox outside the repository, exactly as the
    # P0-J pin did it (evidence: m2-p0j-stop-blocking.txt section 5.3). The live
    # board is never touched and the real hooks directory must gain no marker --
    # asserted at the end of this step, not assumed.
    $identical = $true
    foreach ($f in @('stop-check.ps1', 'board.ps1')) {
        $src = Join-Path $scriptsDir $f
        $dst = Join-Path $sb ('scripts\' + $f)
        Copy-Item -Path $src -Destination $dst -Force
        $h1 = (Get-FileHash -Path $src -Algorithm SHA256).Hash
        $h2 = (Get-FileHash -Path $dst -Algorithm SHA256).Hash
        $same = ($h1 -eq $h2)
        if (-not $same) { $identical = $false }
        Emit ('copy-identical ' + $f + ': ' + $same)
    }

    $passBoard = @(
        '- [ ] TEST-1 | todo | L4 | dep:- | spec:- | proof:- | parity fixture row',
        '- [ ] TEST-2 | todo | L4 | dep:TEST-1 | spec:- | proof:- | parity fixture row'
    )
    $failBoard = @(
        '- [ ] TEST-1 | done | L4 | dep:- | spec:- | proof:file:PROGRESS.md | parity fixture row',
        '- [ ] TEST-2 | todo | L4 | dep:TEST-1 | spec:- | proof:- | parity fixture row'
    )
    $progress = Join-Path $sb 'PROGRESS.md'
    Set-Content -Path (Join-Path $sb 'docs\verification\PENDING_CI_RECORDS.md') -Value '# ledger (parity fixture): no OPEN entries' -Encoding utf8

    $markerDir = Join-Path $repoRoot '.claude\hooks'
    $markersBefore = Count-Markers $markerDir

    $cases = @(
        @{ Name = '1-pass';       Board = 'pass'; Stdin = '{"session_id":"pin-s1","hook_event_name":"Stop","stop_hook_active":false}'; Expect = 0 },
        @{ Name = '2-block';      Board = 'fail'; Stdin = '{"session_id":"pin-s2","hook_event_name":"Stop","stop_hook_active":false}'; Expect = 2 },
        @{ Name = '3-active';     Board = 'fail'; Stdin = '{"session_id":"pin-s3","hook_event_name":"Stop","stop_hook_active":true}';  Expect = 0 },
        @{ Name = '4-repeat';     Board = 'fail'; Stdin = '{"session_id":"pin-s2","hook_event_name":"Stop","stop_hook_active":false}'; Expect = 0 },
        @{ Name = '5-empty';      Board = 'fail'; Stdin = '';                                                                          Expect = 0 },
        @{ Name = '5b-malformed'; Board = 'fail'; Stdin = 'this is not json {{{ pin-malformed';                                        Expect = 0 },
        @{ Name = '6-recover';    Board = 'pass'; Stdin = '{"session_id":"pin-s2","hook_event_name":"Stop","stop_hook_active":false}'; Expect = 0 }
    )

    $sbLogPath = Join-Path $sb '.claude\hooks\.stop-check.log'
    $allMatch = $true
    foreach ($c in $cases) {
        if ($c.Board -eq 'pass') {
            Set-Content -Path $progress -Value $passBoard -Encoding utf8
        } else {
            Set-Content -Path $progress -Value $failBoard -Encoding utf8
        }
        $inF = Join-Path $sb ('stdin-' + $c.Name + '.json')
        Set-Content -Path $inF -Value $c.Stdin -Encoding ascii -NoNewline
        $r = Run-Child $psExe ($psBase + @((Join-Path $sb 'scripts\stop-check.ps1'))) $sb $inF
        $ok = ($r.ExitCode -eq $c.Expect)
        if (-not $ok) { $allMatch = $false }
        $last = ''
        $sbLog = @(Read-Lines $sbLogPath)
        if ($sbLog.Count -gt 0) { $last = Strip-Stamp $sbLog[$sbLog.Count - 1] }
        $errFirst = ''
        if ($r.Err.Count -gt 0) { $errFirst = $r.Err[0] }
        Emit ('case ' + $c.Name + ': expected=' + $c.Expect + ' actual=' + $r.ExitCode + ' match=' + $ok)
        Emit ('  log: ' + $last)
        Emit ('  stderr-first-line: ' + $errFirst)
    }
    Emit ('all-seven-cases-match: ' + $allMatch)
    Emit ('scripts-under-test-identical-to-repo: ' + $identical)

    $sbMarkerNames = @(Get-ChildItem -Path (Join-Path $sb '.claude\hooks') -Filter '.stop-blocked-*.log' -Force -ErrorAction SilentlyContinue | ForEach-Object { $_.Name } | Sort-Object)
    Emit ('sandbox-markers: ' + ($sbMarkerNames -join ','))
    $markersAfter = Count-Markers $markerDir
    Emit ('real-repo-marker-delta: ' + ($markersAfter - $markersBefore))
    Emit ''
}

# ------------------------------------------------------ brief-check-staged ---

if (Want 'brief-check-staged') {
    Note 'step: brief-check-staged'
    Emit '--- STEP brief-check-staged ---'

    # A sandbox git repo, not the live index. staged-check reads
    # `git diff --cached --name-only`, so running it against the working
    # repository would report whatever this session happens to have staged --
    # a parity field that changes every few minutes and asserts nothing about
    # the tool. The sandbox stages a fixed set that provokes all three verdicts:
    # inside write_set, matched by a forbidden glob, and outside both.
    $sb = New-Sandbox 'briefcheck'
    foreach ($d in @('allowed', 'forbidden', 'stray')) {
        New-Item -ItemType Directory -Path (Join-Path $sb ('scripts\tools\fixtures\' + $d)) -Force | Out-Null
    }
    Copy-Item (Join-Path $toolsDir 'brief_check.py') (Join-Path $sb 'scripts\tools\brief_check.py') -Force
    Copy-Item (Join-Path $toolsDir 'fixtures\staged-check-brief.md') (Join-Path $sb 'scripts\tools\fixtures\staged-check-brief.md') -Force
    foreach ($d in @('allowed', 'forbidden', 'stray')) {
        Set-Content -Path (Join-Path $sb ('scripts\tools\fixtures\' + $d + '\probe.txt')) -Value 'probe' -Encoding ascii
    }

    Push-Location $sb
    & git init -q 2>$null | Out-Null
    & git -c user.email=parity@example.invalid -c user.name=parity commit -q --allow-empty -m base 2>$null | Out-Null
    & git add scripts/tools/fixtures/allowed/probe.txt scripts/tools/fixtures/forbidden/probe.txt scripts/tools/fixtures/stray/probe.txt 2>$null | Out-Null
    Pop-Location

    $r = Run-Child $pythonExe @((Join-Path $sb 'scripts\tools\brief_check.py'), 'staged-check', 'scripts/tools/fixtures/staged-check-brief.md') $sb $null
    Emit ('exit: ' + $r.ExitCode)
    $verdicts = @($r.Out | Where-Object { $_ -match '^\s+(OK|REFUSED)\s' } | ForEach-Object { $_.Trim() } | Sort-Object)
    Emit ('verdict-lines: ' + $verdicts.Count)
    foreach ($v in $verdicts) { Emit ('  ' + $v) }
    $final = @($r.Out | Where-Object { $_ -match '^staged-check: (PASS|FAIL)' })
    if ($final.Count -gt 0) {
        foreach ($f in $final) { Emit ('final: ' + $f) }
    } else {
        Emit 'final: NONE -- staged-check printed no PASS/FAIL verdict'
    }
    Emit ''
}

# -------------------------------------------------------------- preflight ---

if (Want 'preflight') {
    Note 'step: preflight (ten gates; this is the slow one)'
    Emit '--- STEP preflight ---'
    $r = Run-Child $psExe ($psBase + @((Join-Path $scriptsDir 'preflight.ps1'))) $repoRoot $null
    Emit ('exit: ' + $r.ExitCode)
    $gates = @($r.Out | Where-Object { $_ -match '^Gate (Passed|Failed):' } | Sort-Object)
    Emit ('gate-lines: ' + $gates.Count)
    foreach ($g in $gates) { Emit ('  ' + $g) }
    $final = @($r.Out | Where-Object { $_ -match '^ALL PRE-FLIGHT GATES PASSED' })
    if ($final.Count -gt 0) {
        Emit ('final: ' + $final[0])
    } else {
        Emit 'final: NONE -- preflight printed no all-gates-passed line'
    }
    # CLAUDE.md, Platform facts: a detached run can hang because a dotnet build
    # server holds the redirected pipe. Release it before this script returns.
    & dotnet build-server shutdown 2>&1 | Out-Null
    Emit ''
}

# ----------------------------------------------------- close-block-whatif ---

if (Want 'close-block-whatif') {
    Note 'step: close-block-whatif'
    Emit '--- STEP close-block-whatif ---'
    # -WhatIf performs no commit, no push and no gh call: in PUSH mode it stops
    # before the first gh call, and in LOCAL-ONLY mode before the first write.
    # The mode line is printed BEFORE the preconditions are evaluated, so it is
    # emitted whatever state the tree is in -- which is exactly why the exit code
    # is not a parity field here and the mode line is.
    $r = Run-Child $psExe ($psBase + @((Join-Path $scriptsDir 'close-block.ps1'), '-BlockId', 'P0-C', '-WhatIf')) $repoRoot $null
    $mode = @($r.Out | Where-Object { $_ -match '^Close mode: ' })
    if ($mode.Count -gt 0) {
        Emit ('mode-line: ' + $mode[0])
    } else {
        Emit 'mode-line: NONE -- close-block.ps1 printed no mode line'
    }
    Emit 'exit-code: not a parity field (a function of tree state, not of the script)'
    Emit ''
}

# ------------------------------------------------------------------ hooks ---

if (Want 'hooks') {
    Note 'step: hooks (spawns one fresh session)'
    Emit '--- STEP hooks ---'
    # A hook you have not seen fire is not wired. Both logs are gitignored, so
    # `git status --porcelain` says nothing about them (TE-S0 fact F5) -- the
    # counts are read directly. The parity field is "did it gain lines", never
    # the count: any other session running at the same moment adds lines too.
    $smoke = Join-Path $repoRoot '.claude\hooks\.smoke.log'
    $stopl = Join-Path $repoRoot '.claude\hooks\.stop-check.log'
    $b1 = Line-Count $smoke
    $b2 = Line-Count $stopl
    $sb = New-Sandbox 'spawn'
    $inF = Join-Path $sb 'in.txt'
    Set-Content -Path $inF -Value '' -Encoding ascii -NoNewline
    $r = Run-Child 'claude' @('-p', 'Reply with exactly: ok') $repoRoot $inF
    $a1 = Line-Count $smoke
    $a2 = Line-Count $stopl
    Emit ('spawn-exit: ' + $r.ExitCode)
    Emit ('smoke-log-gained: ' + ($a1 -gt $b1))
    Emit ('stop-check-log-gained: ' + ($a2 -gt $b2))
    $lastStop = ''
    $stopLines = @(Read-Lines $stopl)
    if ($stopLines.Count -gt 0) { $lastStop = Strip-Stamp $stopLines[$stopLines.Count - 1] }
    # The stop guard's own verdict, stamp removed. It names the row count, which
    # moves when the board moves -- a real change, not noise.
    Emit ('stop-check-last-line: ' + $lastStop)
    Emit ''
}

# --------------------------------------------------------- absent controls ---

Emit '--- STEPS ABSENT, AND WHY ---'
Emit 'section.py: ABSENT. scripts/tools/section.py does not exist; TE-S4 builds it (TE-S0 fact F3).'
Emit 'board -Index/-Open/-Row: ABSENT. TE-S3 adds them (TE-S0 fact F2). The board views that DO exist -- -Check, the default view and -Id -- are covered above.'
Emit 'A placeholder step that always passes is not deferred coverage. It is a control that measures nothing, and it would report green on the day the thing it names is broken.'
Emit ''

# ----------------------------------------------------------------- trailer ---

$nonAscii = @($script:Report | Where-Object { $_ -match '[^\x20-\x7E]' })
Emit ('non-ascii-characters-escaped: ' + $script:Escaped)
Emit ('report-is-ascii: ' + ($nonAscii.Count -eq 0))
Emit '=== end of report ==='

foreach ($s in $script:Sandboxes) {
    Remove-Item -Path $s -Recurse -Force -ErrorAction SilentlyContinue
}

foreach ($line in $script:Report) { Write-Output $line }
exit 0
