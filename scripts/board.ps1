# scripts/board.ps1
#
# Reads PROGRESS.md -- "the only place that says what is done and what is
# next" -- and either reports the next actionable row(s), or (-Check)
# validates the board's internal consistency so a broken board is caught by
# machine rather than by someone eyeballing a 100-row table.
#
# Dialect: Windows PowerShell 5.1 ONLY (this machine has no pwsh). No `&&`,
# no `||`, no ternary, no `??`, no `?.`, no `ConvertFrom-Json -AsHashtable`.
#
# -Check is read-only. It is meant to be wired to a Stop hook by P0-C; until
# then it is a manual gate a session runs before declaring a block done.
#
# Usage:
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1            # next actionable row(s)
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -Check     # validate, exit 0/1
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -Id P0-B   # show one row's full detail
#   powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -State     # derived repo state, always exit 0

[CmdletBinding()]
param(
    [switch]$Check,
    [switch]$State,
    [string]$Id
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot

# --- -State (P0-K): the derived state view.
#
# This replaces the four sections HANDOFF_TO_PLAN.md used to carry by hand --
# Working Tree, Pushed, Unpushed, Pending CI -- each now read live from git and
# the ledger at the moment you ask. That file is exactly where DEF-20 and
# DEF-21 both hid, and they hid the same way: a number that was true when it
# was transcribed and false when it was read. Nothing below is cached,
# remembered, or defaulted.
#
# Three properties this view must keep, in priority order:
#   1. READ-ONLY. Every command here is a query. No fetch, no write, no config
#      mutation. A state view with a write path is a state view that can lie
#      by changing what it reports on.
#   2. ALWAYS exit 0. A read-only view must never hard-fail the board -- if it
#      could, a broken network would look like a broken repository.
#   3. An absent answer is LABELLED absent, never defaulted. UNAVAILABLE with a
#      reason beats a plausible number, which is the whole DEF-20/DEF-21 lesson.
#
# It runs BEFORE PROGRESS.md is read because none of the four sections comes
# from the board -- -State stays answerable while PROGRESS.md is mid-edit,
# malformed, or absent.
if ($State) {
    function Invoke-GitRead {
        param([Parameter(Mandatory = $true)][string[]]$GitArgs)
        # PowerShell 5.1: redirecting a native command's stderr with 2>&1 while
        # $ErrorActionPreference is 'Stop' wraps the output in a TERMINATING
        # NativeCommandError even on a clean run (CLAUDE.md; found writing this
        # script's own SHA-ancestry check at P0-C). Here we actively WANT the
        # stderr text -- it becomes the UNAVAILABLE reason string -- so drop EAP
        # for exactly this call and restore it immediately after.
        $prevEAP = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        $raw = $null
        $code = 0
        try {
            $raw = & git @GitArgs 2>&1
            $code = $LASTEXITCODE
        } catch {
            # git absent from PATH entirely, or the invocation itself failed.
            $raw = @("git could not be invoked: $($_.Exception.Message)")
            $code = 127
        }
        $ErrorActionPreference = $prevEAP
        $text = New-Object System.Collections.Generic.List[string]
        foreach ($item in @($raw)) {
            if ($null -ne $item) { $text.Add([string]$item) | Out-Null }
        }
        return [PSCustomObject]@{ Lines = @($text); Exit = $code }
    }

    Write-Host "DERIVED STATE -- scripts/board.ps1 -State" -ForegroundColor Cyan
    Write-Host "Read live at invocation. Nothing here is transcribed or remembered." -ForegroundColor DarkGray
    Write-Host ("-" * 70)

    # --- 1. Working Tree ---------------------------------------------------
    $wt = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'status', '--porcelain')
    Write-Host "Working Tree:" -ForegroundColor Yellow
    if ($wt.Exit -ne 0) {
        Write-Host "  UNAVAILABLE (git status exited $($wt.Exit)): $($wt.Lines -join '; ')" -ForegroundColor Red
    } elseif ($wt.Lines.Count -eq 0) {
        Write-Host "  (clean)"
    } else {
        foreach ($l in $wt.Lines) { Write-Host "  $l" }
        Write-Host "  -- $($wt.Lines.Count) path(s) reported." -ForegroundColor DarkGray
    }
    # Stated every time, not only when the tree is dirty: the caveat matters
    # most precisely when the tree looks clean (CLAUDE.md, evidence integrity).
    Write-Host "  NOTE: --porcelain proves nothing about a GITIGNORED path (e.g. .claude/hooks/*.log)." -ForegroundColor DarkGray
    Write-Host ""

    # --- 2. Pushed ---------------------------------------------------------
    # ls-remote, NEVER `git rev-parse origin/main` -- the local remote-tracking
    # ref is a cached answer that will happily confirm a SHA another lane
    # already superseded (CLAUDE.md). This is a network call by design.
    $ls = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'ls-remote', 'origin', 'refs/heads/main')
    $remoteSha = $null
    Write-Host "Pushed (origin/main, live via ls-remote):" -ForegroundColor Yellow
    foreach ($l in $ls.Lines) {
        $rm = [regex]::Match($l, '^([0-9a-fA-F]{40})\s+refs/heads/main\s*$')
        if ($rm.Success) { $remoteSha = $rm.Groups[1].Value }
    }
    if ($remoteSha) {
        Write-Host "  $remoteSha  refs/heads/main"
    } else {
        $reason = ($ls.Lines -join '; ').Trim()
        if ([string]::IsNullOrWhiteSpace($reason)) { $reason = "ls-remote returned no output" }
        Write-Host "  UNAVAILABLE (exit $($ls.Exit)): $reason" -ForegroundColor Red
        Write-Host "  An offline session is a normal state under decision 0019, not an error." -ForegroundColor DarkGray
    }
    Write-Host ""

    # --- 3. Unpushed -------------------------------------------------------
    $headRead = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'rev-parse', 'HEAD')
    $headSha = "UNKNOWN"
    if ($headRead.Exit -eq 0 -and $headRead.Lines.Count -gt 0) { $headSha = $headRead.Lines[0].Trim() }
    Write-Host "Unpushed (local HEAD $headSha):" -ForegroundColor Yellow
    if (-not $remoteSha) {
        # Honest degradation: without the remote head there is no answer. The
        # local-ref number is still printed because it is genuinely useful, but
        # it is labelled UNVERIFIED and told not to be cited -- labelling an
        # answer is not the same as defaulting to one.
        Write-Host "  UNAVAILABLE -- the remote head is unknown (see Pushed above), so this cannot be computed." -ForegroundColor Red
        $fb = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'log', '--oneline', 'origin/main..HEAD')
        if ($fb.Exit -eq 0) {
            Write-Host "  UNVERIFIED fallback vs the LOCAL origin/main ref, which may be stale: $($fb.Lines.Count) commit(s)." -ForegroundColor DarkYellow
            Write-Host "  Do not cite that number as pushed state. It is a cached ref, not the remote." -ForegroundColor DarkYellow
        }
    } else {
        $have = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'cat-file', '-e', "$remoteSha^{commit}")
        if ($have.Exit -ne 0) {
            Write-Host "  UNAVAILABLE -- remote head $remoteSha is not present in local history." -ForegroundColor Red
            Write-Host "  The remote is ahead or diverged. Fetch before trusting any local count." -ForegroundColor Red
        } else {
            $unp = Invoke-GitRead -GitArgs @('-C', $repoRoot, 'log', '--oneline', "$remoteSha..HEAD")
            if ($unp.Exit -ne 0) {
                Write-Host "  UNAVAILABLE (git log exited $($unp.Exit)): $($unp.Lines -join '; ')" -ForegroundColor Red
            } elseif ($unp.Lines.Count -eq 0) {
                Write-Host "  (none -- local HEAD equals the remote head)"
            } else {
                foreach ($l in $unp.Lines) { Write-Host "  $l" }
                Write-Host "  -- ahead $($unp.Lines.Count). Under decision 0019 this count only grows; it is not a target." -ForegroundColor DarkGray
            }
        }
    }
    Write-Host ""

    # --- 4. Pending CI -----------------------------------------------------
    # The ledger is the canonical record of pushes owing a verdict; the board
    # never duplicates a run id. An OPEN entry here is an obligation, and
    # RC-3 requires it to have been opened BEFORE its push.
    $ledgerPath = Join-Path $repoRoot "docs\verification\PENDING_CI_RECORDS.md"
    Write-Host "Pending CI (OPEN entries in docs/verification/PENDING_CI_RECORDS.md):" -ForegroundColor Yellow
    if (-not (Test-Path $ledgerPath)) {
        Write-Host "  UNAVAILABLE (ledger not found at $ledgerPath)" -ForegroundColor Red
    } else {
        # -Encoding utf8 on both read and write for docs/** (CLAUDE.md): 5.1's
        # Get-Content defaults to the ANSI codepage and mangles the em-dash in
        # these headers. Matching on '^### OPEN' rather than on the em-dash
        # keeps the rule independent of that hazard regardless.
        $ledgerLines = Get-Content -Path $ledgerPath -Encoding utf8
        $openEntries = New-Object System.Collections.Generic.List[string]
        for ($j = 0; $j -lt $ledgerLines.Count; $j++) {
            if ($ledgerLines[$j] -match '^###\s+OPEN\b') {
                $openEntries.Add(("  line {0}: {1}" -f ($j + 1), $ledgerLines[$j].Trim())) | Out-Null
            }
        }
        if ($openEntries.Count -eq 0) {
            Write-Host "  (none open)"
        } else {
            foreach ($o in $openEntries) { Write-Host $o -ForegroundColor Red }
            Write-Host "  -- $($openEntries.Count) OPEN entry/entries owing a verdict." -ForegroundColor DarkGray
        }
    }

    exit 0
}

$progressPath = Join-Path $repoRoot "PROGRESS.md"

if (-not (Test-Path $progressPath)) {
    Write-Host "FAIL: PROGRESS.md not found at $progressPath" -ForegroundColor Red
    exit 1
}

# PROGRESS.md is UTF-8 (em-dashes, checkmarks). PowerShell 5.1's Get-Content
# defaults to the ANSI codepage and will mangle those bytes on read -- this
# is a READ artifact, not file corruption (see docs/verification/evidence/
# m2-p0a-hygiene.txt, "ENCODING NOTE"). Always pass -Encoding utf8.
$lines = Get-Content -Path $progressPath -Encoding utf8

$rowPattern = '^\s*-\s*\[([ xX])\]\s*(.+)$'
$validStatuses = @('todo', 'wip', 'blocked', 'done', 'cut')

function Parse-Row($checkbox, $rest, $lineNumber, $rawLine) {
    # Fields are ` | `-delimited: ID | status | lane | dep:... | spec:... | proof:... | scope
    # Split with a max count so a scope field that happens to contain a
    # literal "|" doesn't get truncated -- only the first 6 delimiters are
    # structural, everything after the 6th belongs to scope.
    $parts = $rest -split '\s*\|\s*', 7
    if ($parts.Count -lt 7) {
        return [PSCustomObject]@{
            Malformed  = $true
            LineNumber = $lineNumber
            RawLine    = $rawLine
        }
    }
    $depField = $parts[3]
    $deps = @()
    if ($depField -like 'dep:*') {
        $depVal = $depField.Substring(4)
        if ($depVal -ne '-') {
            $deps = $depVal -split ','
        }
    }
    [PSCustomObject]@{
        Malformed  = $false
        Checked    = ($checkbox -eq 'x' -or $checkbox -eq 'X')
        Id         = $parts[0].Trim()
        Status     = $parts[1].Trim()
        Lane       = $parts[2].Trim()
        Dep        = $deps
        Spec       = ($parts[4] -replace '^spec:', '').Trim()
        Proof      = ($parts[5] -replace '^proof:', '').Trim()
        Scope      = $parts[6].Trim()
        LineNumber = $lineNumber
        RawLine    = $rawLine
    }
}

$rows = New-Object System.Collections.Generic.List[object]
$inFence = $false
for ($i = 0; $i -lt $lines.Count; $i++) {
    $line = $lines[$i]
    if ($line -match '^\s*```') {
        $inFence = -not $inFence
        continue
    }
    if ($inFence) { continue }
    $m = [regex]::Match($line, $rowPattern)
    if ($m.Success) {
        $row = Parse-Row -checkbox $m.Groups[1].Value -rest $m.Groups[2].Value -lineNumber ($i + 1) -rawLine $line
        $rows.Add($row) | Out-Null
    }
}

if ($rows.Count -eq 0) {
    Write-Host "FAIL: no board rows matched the '- [ ] <ID> | ...' pattern. Has the format changed?" -ForegroundColor Red
    exit 1
}

if ($Id) {
    $row = $rows | Where-Object { $_.Id -eq $Id }
    if (-not $row) {
        Write-Host "No row with id '$Id'." -ForegroundColor Red
        exit 1
    }
    $row | Format-List
    exit 0
}

if (-not $Check) {
    # Default mode: what's next. A row is actionable if its status is
    # 'todo' and every dep is 'done' or 'cut'.
    $byId = @{}
    foreach ($r in $rows) {
        if (-not $r.Malformed) { $byId[$r.Id] = $r }
    }

    # @() is load-bearing (DEF-26). Where-Object returns a BARE PSCustomObject when
    # exactly one row matches, and PowerShell does not synthesize .Count onto a
    # PSCustomObject the way it does onto a value type -- $wip.Count evaluates to ''
    # and '' -gt 0 is $false, so the whole IN PROGRESS block silently vanished. It
    # only ever looked right because two rows happened to be wip at once; the
    # single-wip case is this repo's NORMAL state ("one block, one session"). The
    # array subexpression forces a one-element array so .Count is 1.
    $wip = @($rows | Where-Object { -not $_.Malformed -and $_.Status -eq 'wip' })
    if ($wip.Count -gt 0) {
        Write-Host "IN PROGRESS:" -ForegroundColor Yellow
        foreach ($r in $wip) {
            Write-Host ("  {0} | {1}" -f $r.Id, $r.Scope)
        }
        Write-Host ""
    }

    # BLOCKED section (DEF-28, added at P0-I). Until this landed, a 'blocked'
    # row rendered NOWHERE in the default view: the wip filter above matches
    # only 'wip', the actionable filter below requires 'todo', and the
    # "NEXT: none." message spoke only about todo rows and unmet deps. Those
    # are the view's only two render paths, so a halted block was invisible on
    # the board whose entire job is to say what is in flight.
    #
    # That is not a cosmetic gap. run-block/SKILL.md 7 tells a halting session
    # to "set the row to blocked with the reason" -- so the documented response
    # to the most important event in this repo's workflow wrote the row into a
    # field nothing displayed. PROGRESS.md carried an interim warning to prefer
    # 'wip' plus a named blocker over 'blocked' precisely because of this; that
    # workaround retires with this block.
    #
    # @() is load-bearing for the same reason as the $wip pipeline above
    # (DEF-26): a single match returns a bare PSCustomObject whose .Count is
    # '', and '' -gt 0 is $false. One blocked row is exactly the case that
    # matters, so the un-wrapped form would have failed in the only situation
    # anyone would ever need it.
    $blocked = @($rows | Where-Object { -not $_.Malformed -and $_.Status -eq 'blocked' })
    if ($blocked.Count -gt 0) {
        Write-Host "BLOCKED:" -ForegroundColor Red
        foreach ($r in $blocked) {
            Write-Host ("  {0} | {1}" -f $r.Id, $r.Scope)
        }
        Write-Host ""
    }

    $actionable = New-Object System.Collections.Generic.List[object]
    foreach ($r in $rows) {
        if ($r.Malformed) { continue }
        if ($r.Status -ne 'todo') { continue }
        $depsMet = $true
        foreach ($d in $r.Dep) {
            $depRow = $byId[$d]
            if (-not $depRow -or ($depRow.Status -ne 'done' -and $depRow.Status -ne 'cut')) {
                $depsMet = $false
                break
            }
        }
        if ($depsMet) { $actionable.Add($r) | Out-Null }
    }

    if ($actionable.Count -eq 0) {
        # DEF-28: the old wording was "NEXT: none. Every 'todo' row has an
        # unmet dependency, or there are no 'todo' rows left." -- which offers
        # two exhaustive-sounding explanations and omits the third. A reader
        # with a blocked row on the board was told, in effect, that it did not
        # exist. Name the blocked count here rather than leaving the omission
        # to be inferred from a section printed further up the screen.
        $noneMsg = "NEXT: none actionable. Every 'todo' row has an unmet dependency, or there are no 'todo' rows left."
        if ($blocked.Count -gt 0) {
            $noneMsg += " NOTE: $($blocked.Count) row(s) are 'blocked' (listed above) -- a blocked row is not a 'todo' row and will never appear here until someone clears its blocker."
        }
        Write-Host $noneMsg -ForegroundColor Cyan
    } else {
        Write-Host "NEXT (deps satisfied):" -ForegroundColor Green
        foreach ($r in $actionable) {
            Write-Host ("  {0} | {1} | {2}" -f $r.Id, $r.Lane, $r.Scope)
        }
    }
    exit 0
}

# -Check: internal consistency, exit 0 pass / 1 fail.
$failures = New-Object System.Collections.Generic.List[string]
$byId = @{}
$seenIds = New-Object System.Collections.Generic.HashSet[string]

# --- OPEN-ledger rule (decision 0023 Decision 1, block P0-L). The spec
# (V1_SLICE_MASTER_PLAN.md section 9) required "the block owns no OPEN ledger
# entry" from the day -Check was written, and -Check never implemented it: an
# OPEN entry sat at PENDING_CI_RECORDS.md line 115 while this gate exited 0
# with PASS. Read the ledger ONCE here, not per row.
#
# BLOCK-SCOPED on purpose (0023 Decision 4). CLAUDE.md used to describe this
# flatly as "no OPEN ledger entry"; that broader form fires on W5-D2 push 1 --
# a deliberate, legitimate open record owned by the DEF-19 obligation and by a
# wave block that is not a row on this board -- and would hold the whole board
# red until an unrelated obligation was discharged.
#
# Match '^### OPEN' and never the em-dash that follows it: 5.1's Get-Content
# mangles em-dashes on an ANSI-codepage read, so a rule keyed to one fails on a
# platform quirk. Same pattern, and same -Encoding utf8, as -State above.
$ledgerPath = Join-Path $repoRoot "docs\verification\PENDING_CI_RECORDS.md"
$openLedgerHeaders = New-Object System.Collections.Generic.List[object]
if (-not (Test-Path $ledgerPath)) {
    # 0023 Decision 7: a gate that passes when its own input has vanished is
    # protection in appearance only -- that is DEF-24's shape, and this repo
    # has paid for it once already. A missing ledger fails, it does not pass.
    $failures.Add("Ledger not found at docs/verification/PENDING_CI_RECORDS.md -- the OPEN-ledger rule cannot be evaluated, and a missing input is a failure, not a pass (decision 0023).") | Out-Null
} else {
    $ledgerLines = Get-Content -Path $ledgerPath -Encoding utf8
    for ($j = 0; $j -lt $ledgerLines.Count; $j++) {
        if ($ledgerLines[$j] -match '^###\s+OPEN\b') {
            $openLedgerHeaders.Add([PSCustomObject]@{
                LineNumber = $j + 1
                Text       = $ledgerLines[$j].Trim()
            }) | Out-Null
        }
    }
}

foreach ($r in $rows) {
    if ($r.Malformed) {
        $failures.Add("Line $($r.LineNumber): does not match the documented row format: $($r.RawLine)") | Out-Null
        continue
    }
    if (-not $seenIds.Add($r.Id)) {
        $failures.Add("Line $($r.LineNumber): duplicate id '$($r.Id)'.") | Out-Null
    }
    $byId[$r.Id] = $r
}

foreach ($r in $rows) {
    if ($r.Malformed) { continue }

    if ($validStatuses -notcontains $r.Status) {
        $failures.Add("Line $($r.LineNumber) [$($r.Id)]: status '$($r.Status)' is not one of $($validStatuses -join ', ').") | Out-Null
    }

    $shouldBeChecked = ($r.Status -eq 'done')
    if ($r.Checked -ne $shouldBeChecked) {
        $failures.Add("Line $($r.LineNumber) [$($r.Id)]: checkbox is '[$(if ($r.Checked) {'x'} else {' '})]' but status is '$($r.Status)' -- box must be [x] iff status is 'done'.") | Out-Null
    }

    foreach ($d in $r.Dep) {
        if (-not $byId.ContainsKey($d)) {
            $failures.Add("Line $($r.LineNumber) [$($r.Id)]: dep '$d' does not match any row id on the board.") | Out-Null
        }
    }

    if ($r.Status -eq 'done') {
        if ($r.Proof -eq '-' -or [string]::IsNullOrWhiteSpace($r.Proof)) {
            $failures.Add("Line $($r.LineNumber) [$($r.Id)]: status is 'done' but proof is '-'. No row is ticked without proof.") | Out-Null
        } elseif ($r.Proof -like 'ev:*') {
            $proofVal = $r.Proof.Substring(3)
            $shaSplit = $proofVal -split '@', 2
            $evFile = $shaSplit[0]
            $evPath = Join-Path $repoRoot (Join-Path "docs\verification\evidence" $evFile)
            $evExists = Test-Path $evPath
            if (-not $evExists) {
                $failures.Add("Line $($r.LineNumber) [$($r.Id)]: proof references evidence file '$evFile', which does not exist at docs/verification/evidence/.") | Out-Null
            }
            if ($shaSplit.Count -lt 2 -or [string]::IsNullOrWhiteSpace($shaSplit[1])) {
                $failures.Add("Line $($r.LineNumber) [$($r.Id)]: 'ev:' proof has no '@<sha>' -- a file existing is not proof a block shipped.") | Out-Null
            } elseif ($evExists) {
                # SHA-integrity (P0-C): a bare existence check would pass on a stray
                # evidence file even if it never matched this SHA or never actually
                # landed. Require the file to name its own SHA and that SHA to be a
                # real, merged ancestor of origin/main.
                $sha = $shaSplit[1].Trim()
                $evContent = Get-Content -Path $evPath -Raw -Encoding utf8
                if ($evContent -notlike "*$sha*") {
                    $failures.Add("Line $($r.LineNumber) [$($r.Id)]: evidence file '$evFile' does not contain the SHA '$sha' its own proof field cites -- pointer and file have drifted apart.") | Out-Null
                }
                # PowerShell 5.1: redirecting a native command's stderr with 2>&1 while
                # $ErrorActionPreference is 'Stop' wraps it in a terminating
                # NativeCommandError even on a clean non-zero exit. Drop EAP to
                # 'Continue' for just this call so a missing/unmerged SHA is a plain
                # non-zero $LASTEXITCODE, not a thrown exception.
                $prevEAP = $ErrorActionPreference
                $ErrorActionPreference = 'Continue'
                git -C $repoRoot merge-base --is-ancestor $sha origin/main 2>$null | Out-Null
                $mergeBaseExitOrigin = $LASTEXITCODE
                # decision 0019: under local-only mode no new commit ever reaches
                # origin/main, so failing the check above doesn't mean the SHA is
                # fake -- fall back to proving it's real, committed local history
                # instead. Strictly more permissive than before: nothing that used
                # to pass the origin/main check can newly fail this one.
                $mergeBaseExitHead = 0
                if ($mergeBaseExitOrigin -ne 0) {
                    git -C $repoRoot merge-base --is-ancestor $sha HEAD 2>$null | Out-Null
                    $mergeBaseExitHead = $LASTEXITCODE
                }
                $ErrorActionPreference = $prevEAP
                if ($mergeBaseExitOrigin -ne 0 -and $mergeBaseExitHead -ne 0) {
                    $failures.Add("Line $($r.LineNumber) [$($r.Id)]: SHA '$sha' is not an ancestor of origin/main (exit $mergeBaseExitOrigin) or of local HEAD (exit $mergeBaseExitHead) -- proof cites a commit that isn't real, committed history either way.") | Out-Null
                }
            }
        } elseif ($r.Proof -like 'file:*') {
            $fileVal = $r.Proof.Substring(5)
            $filePath = Join-Path $repoRoot $fileVal
            if (-not (Test-Path $filePath)) {
                $failures.Add("Line $($r.LineNumber) [$($r.Id)]: proof references '$fileVal', which does not exist.") | Out-Null
            }
        } else {
            $failures.Add("Line $($r.LineNumber) [$($r.Id)]: proof '$($r.Proof)' is neither 'ev:...' nor 'file:...' nor '-'.") | Out-Null
        }

        foreach ($d in $r.Dep) {
            $depRow = $byId[$d]
            if ($depRow -and $depRow.Status -ne 'done' -and $depRow.Status -ne 'cut') {
                $failures.Add("Line $($r.LineNumber) [$($r.Id)]: status is 'done' but dep '$d' is '$($depRow.Status)', not done/cut.") | Out-Null
            }
        }

        # 0023 Decision 1: a 'done' row must not still own an OPEN ledger entry.
        # RC-4 says a block owes a watched verdict before it is closed, so a
        # ticked row still owing one is the state worth catching. A 'todo' row
        # owning an entry is the normal mid-flight state and is NOT an error --
        # that is why this lives inside the 'done' branch and not outside it.
        foreach ($o in $openLedgerHeaders) {
            if ($o.Text -match ('\b' + [regex]::Escape($r.Id) + '\b')) {
                $failures.Add("Line $($r.LineNumber) [$($r.Id)]: status is 'done' but PENDING_CI_RECORDS.md line $($o.LineNumber) still carries an OPEN ledger entry naming this block -- '$($o.Text)'. Record the verdict and close the entry before the row is ticked (RC-4).") | Out-Null
            }
        }
    }
}

# --- Reverse-drift rule (P0-C): the board can lie in two directions -- a
# 'done' row with fabricated proof (caught above), or real evidence sitting
# on disk for a row that was never actually closed. The filesystem is ahead
# of the board and nobody would notice without this. A row exempts itself by
# being listed in PROGRESS.md's "Known-partial evidence" allowlist.
$partialAllowlist = New-Object System.Collections.Generic.HashSet[string]
foreach ($line in $lines) {
    $pm = [regex]::Match($line, '^\s*-\s*partial:\s*(\S+)')
    if ($pm.Success) { $partialAllowlist.Add($pm.Groups[1].Value) | Out-Null }
}
foreach ($r in $rows) {
    if ($r.Malformed) { continue }
    if ($r.Status -eq 'done' -or $r.Status -eq 'cut') { continue }
    $em = [regex]::Match($r.Proof, '^ev:([^@\s]+)')
    if (-not $em.Success) { continue }
    $evFile = $em.Groups[1].Value
    $evPath = Join-Path $repoRoot (Join-Path "docs\verification\evidence" $evFile)
    if (-not (Test-Path $evPath)) { continue }
    if ($partialAllowlist.Contains($evFile)) { continue }
    $failures.Add("Line $($r.LineNumber) [$($r.Id)]: evidence file '$evFile' exists on disk but the row's status is '$($r.Status)', not done -- reverse drift. Either close the block for real, or add '- partial: $evFile | owner:$($r.Id) | reason:<why>' under PROGRESS.md's Known-partial evidence section.") | Out-Null
}

if ($failures.Count -eq 0) {
    Write-Host "PASS: $($rows.Count) rows, board is internally consistent." -ForegroundColor Green
    exit 0
} else {
    Write-Host "FAIL: $($failures.Count) issue(s) found:" -ForegroundColor Red
    foreach ($f in $failures) { Write-Host "  - $f" -ForegroundColor Red }
    exit 1
}
