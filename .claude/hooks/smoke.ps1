# P0-A smoke hook — the smallest possible hook.
#
# Its ONLY job is to prove that the hook interpreter and the settings.json wiring
# work, BEFORE any blocking guard depends on them. It is deliberately trivial.
#
# Why this exists: `pwsh` is NOT installed on this machine (P0-A step 0.1 recorded
# `where.exe pwsh` -> exit 1, empty stdout). A hook whose interpreter is missing
# fails NON-BLOCKINGLY — the action proceeds and nothing is reported. Authoring a
# suite of guards against a missing interpreter would produce the appearance of
# protection with none of the substance. So: one trivial hook first, proven to
# fire, and only then the real guards (P0-C).
#
# Dialect: Windows PowerShell 5.1 ONLY. No `&&`, no `||`, no ternary, no `??`,
# no `?.`, no `ConvertFrom-Json -AsHashtable`.
#
# Contract: append one line, never block, always exit 0.

$ErrorActionPreference = 'Continue'

try {
    $logPath = Join-Path $PSScriptRoot '.smoke.log'
    $stamp = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    $line = "$stamp SMOKE-OK pid=$PID"
    Add-Content -Path $logPath -Value $line -Encoding utf8
}
catch {
    # A smoke hook must never be the reason a session fails to start.
    # Swallow everything; the absence of a log line is itself the signal.
}

exit 0
