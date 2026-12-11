# Block

**`P9-E` — the closer stops mistaking silence for failure: `DEF-37` and `DEF-55` fixed,
and `close-block.ps1` gets the first automated gate that has ever read it.**
Adopted 2026-08-20 by record `0073`, which settles every fork this block would
otherwise have to put: one row for both defects (decision 1), both fix shapes
(decision 2), a hand-rolled harness rather than Pester (decision 3), coverage
bounded to `close-block.ps1` (decision 4), the helpers extracted to a lib
(decision 5), a blocking tenth gate and the five gate-count sites (decision 6).
**Nothing in this brief is an invitation to redesign those.** The block stays
within `V1_SLICE_MASTER_PLAN.md` §6.4's bar — reversible, no public contract,
lane `L4`, every claim pinned by a named test — so no further record is owed
unless a halt line fires.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4` (`scripts/**`, `CLAUDE.md`). **Not `L1`.** No file under `backend/` or `frontend/` moves |
| Dep | — |
| Proof | `ev:m2-p9e-close-tooling-tested.txt` — row ships `proof:-`; set the pointer **by hand and last**, then hold the turn to the tick |
| Record | **`0073` governs.** Every design question is answered there; this brief is the execution order |
| Model | Sonnet (`L4`, §11.2). Record the actual model as a deviation in the evidence header if it differs (the `0070`/`0071` shape) |

Derived at `66d8bee`; **re-derive every line number before relying on it.**

## The two defects, one sentence each

**`DEF-37`** — `close-block.ps1`'s `git add` dies on git's `warning: LF will be
replaced by CRLF` when the caller merges stderr, because PowerShell 5.1 wraps
native stderr in a terminating `NativeCommandError` under
`$ErrorActionPreference = 'Stop'`; at `P4R-B` it killed the close **between the
tick and its commit**, which is the worst possible moment — the board said `done`
and no commit existed to prove it.

**`DEF-55`** — `close-block.ps1:460` tests `$verdict.conclusion -ne 'success'`,
which is true both when CI failed and when the conclusion could not be
**fetched**; at `P9-A` a mid-watch network loss produced an empty conclusion, and
the script committed a ledger entry rendering `Conclusion: ****` for a run that
had **succeeded**, then halted and cost a full re-close.

## Preconditions — confirm first-hand, do not inherit

1. `board.ps1 -Check` PASS; `P9-E` is the only `todo` row.
2. `git config --get core.autocrlf` is `true` (it is set in the **system**
   gitconfig, `C:/Program Files/Git/etc/gitconfig`). `DEF-37`'s reproduction
   depends on it — **and that is exactly why the harness must not inherit it**
   (Phase 2).
3. `scripts/close-block.lib.ps1` and `scripts/tests/` do **not** exist yet.
4. The tree is clean and `ahead 1` — `66d8bee`, `P9-D`'s RC-4 verdict commit,
   which this block's close carries out with it. **Do not push it alone.**

## Phase 1 — move the helpers, change nothing else

`scripts/close-block.lib.ps1`, new, dot-sourced by `close-block.ps1` immediately
after its `param()`/`$repoRoot` preamble. It receives, **verbatim except where
named below**, the three existing helpers: `Get-EvidenceFileName`,
`Set-ProgressRowDone`, `Add-CloseStanza` — comments included, because those
comments are the record of `DEF-25` and the PS 5.1 pipe-into-function trap.

The one substantive change, per `0073` decision 5: **the lib may not call `exit`.**
`Add-CloseStanza`'s two `Fail` calls become `throw` with their message text
**unchanged**; `close-block.ps1` wraps the `Add-CloseStanza` call sites so a
thrown lib error still prints `HALT: <message>` and exits 1. `Fail` itself stays
in `close-block.ps1`.

Both new `.ps1` files are **pure ASCII and BOM-free**, like the closer they join —
a BOM-less `.ps1` is decoded as ANSI by 5.1 and a non-ASCII literal arrives
mangled in the *running* script. Assert it, do not assume it:
`[System.IO.File]::ReadAllBytes($p) | Where-Object { $_ -gt 127 }` must be empty
for both, and that assertion is itself one of the harness's tests.

Prove the move is behaviour-preserving before going further: `close-block.ps1
-BlockId P9-E -WhatIf` runs every read-only assertion and must print the same
mode line and the same preview it prints today. Capture it.

## Phase 2 — the harness, and it is red before it is green

`scripts/tests/close-block.tests.ps1`. Hand-rolled per `0073` decision 3: a small
assertion helper, one line printed per test, a non-zero exit on any failure and
a final count. No framework, nothing installed.

**Three hard constraints, because this file runs inside every preflight, which
runs inside every close:**

- Every fixture lives under a fresh temp directory below `$env:TEMP`, removed in
  a `finally`. The harness **asserts** its temp root is not under the repository
  before writing a byte.
- It never reads or writes the real `PROGRESS.md`, the real
  `docs/verification/evidence/**`, or the real ledger. `Set-ProgressRowDone`'s
  tests run against a synthetic board file.
- Its git fixture sets `core.autocrlf=true` **in the fixture repo's own config**
  rather than inheriting the machine's. A test that passes only because of an
  ambient system setting is a test that goes quietly green on the next machine.

The suite, and it is the block's exit criteria:

**`DEF-37` — the guard (4).** The red half is permanent, not a one-off scratch
run: each of these executes *both* forms in-process, so preflight re-proves the
defect every time it passes.
1. Under `$ErrorActionPreference='Stop'`, a native command whose stderr is merged
   **throws `NativeCommandError` on a successful run** — the unguarded shape,
   asserted to throw.
2. The same call through the guarded helper **does not throw** and reports exit 0.
3. The helper reports a genuinely **non-zero** exit code faithfully. This is the
   guard's own risk — turning `Stop` off must not turn failures off — and it is
   the test that matters most.
4. Field reproduction: a fixture repo with `core.autocrlf=true` and an LF-ending
   file; `git add` emits the LF/CRLF warning to stderr and exits 0; unguarded
   throws, guarded returns 0. **Do not hard-code git's warning text** — assert on
   the throw and the exit code, not on a string a git version may reword.

**`DEF-55` — the verdict (7).** `Resolve-CiVerdict` takes the fetch as an
injectable scriptblock plus `-Attempts`/`-DelaySeconds`, so tests use fakes and
never sleep or touch the network.
5. Fetch throws every time → `Unavailable`.
6. Conclusion `''` → `Unavailable`.
7. Conclusion `$null` → `Unavailable`.
8. Conclusion `'failure'` → `Failure`.
9. Conclusion `'success'` → `Success`.
10. First attempt throws, second returns `success` → `Success` — proves the retry
    retries, rather than the default merely being lucky.
11. The `Unavailable` ledger note contains **no `Conclusion:` line at all**. This
    is `DEF-55`'s literal artifact — `Conclusion: ****` around an empty string —
    and asserting its absence is what makes the fix a fix.

**The moved helpers — regression, i.e. do not break `DEF-25` while fixing 37 and 55 (7).**
12. `Get-EvidenceFileName` returns the row's own `proof:ev:` filename.
13. …and falls back to `m2-<id>-close.txt` when the row has none.
14. `Set-ProgressRowDone` ticks `[ ]`→`[x]`, sets `done`, rewrites the proof
    field, and leaves every other field and its spacing byte-identical.
15. …and returns `$false` with a warning when the row is absent, rather than
    throwing.
16. `Add-CloseStanza` appends, and the file then contains the cited SHA — the
    `DEF-25` guarantee `board.ps1 -Check` depends on.
17. …and **throws** (Phase 1's change) when the read-back assertion fails.
18. …and leaves the file's prior content byte-for-byte intact —
    `write-evidence.ps1`'s never-rewrite guarantee, which `0022` decision 5 says
    the append must not step around.

**Plus 19:** both new `.ps1` files are pure ASCII (Phase 1).

Run the suite **before** Phases 3 and 4 exist. Tests 1 and 4 pass immediately
(they assert the defect); 2, 3 and 5–11 fail. **Capture that transcript** — it is
the red half of the evidence and it cannot be reconstructed later.

## Phase 3 — `DEF-37`'s fix

Re-take the call-site census **with PowerShell's own parser**, per `0073`
decision 2 — `[System.Management.Automation.Language.Parser]::ParseFile`,
`CommandAst` nodes whose `GetCommandName()` is `git` or `gh`. At `66d8bee` that is
**25** sites: 226, 231, 238, 294, 348, 349, 351, 352, 356, 420, 421, 426, 427,
429, 436, 445, 448, 449, 486, 487, 553, 554, 556, 557, 562. A text search returns
**39** lines; the 14-line difference is comments and quoted strings — including
the `-WhatIf` push preview and two operator-facing halt messages — and rewriting
any of them is a regression. Put both numbers in the evidence.

Every one of the 25 goes through the guarded helper. Sites whose **output** is
consumed (`$porcelain`, `$aheadLine`, `$commitsToClose`, `$localSha`,
`$prePushSha`, `$headSha`, `$listJson`, the two `gh run view` calls) must keep
returning exactly what they return today — the helper returns output *and* exit
code, and `$verdict`/`$jobs` still parse. Sites whose exit code is already checked
(`git push` at `:427`) keep that check against the helper's reported code.

## Phase 4 — `DEF-55`'s fix

`Resolve-CiVerdict` in the lib, three outcomes, defaults **3 attempts / 5 seconds**
(`0073` decision 2). `close-block.ps1:460`'s two-way branch becomes three:

- `Success` → the existing success path, unchanged.
- `Failure` → the existing failure path, unchanged, including its `### OPEN …
  (push failed, left OPEN)` note and its halt.
- `Unavailable` → a ledger note stating **verdict unavailable — network**, naming
  the run id and the attempts made, carrying **no `Conclusion:` line**, then halt
  with a message that says the run's real state is unknown and names
  `gh run view <id>` as the way to learn it. It must also point at `DEF-55`'s
  recovery precedent: derive the verdict once connectivity returns, convert the
  entry to `### CLEARED (superseded)` with its text intact, re-close.

`$watchExit` stays recorded and stays non-authoritative. `gh run watch` exiting 1
on a connection error is precisely how `DEF-55` began.

## Phase 5 — the tenth gate

`preflight.ps1` gains gate 10 via the existing `Run-Gate` helper, invoking the
suite as a child `powershell.exe -ExecutionPolicy Bypass -File`. **No `2>&1` at
that call site** — merging stderr there would recreate `DEF-37` in the gate that
exists to prevent it.

Then the five live gate-count sites, all of them, per `0073` decision 6:
`CLAUDE.md:146`; `close-block.ps1:330`, `:406`, `:504` (the `$preflightResult`
strings, machine-written into evidence and ledger entries) and `:259` (the
comment explaining the guard). **Nothing else.** `CHANGELOG.md`,
`PENDING_CI_RECORDS.md`'s past entries, older block briefs, `PROGRESS.md`'s closed
rows and `MILESTONE_2_MASTER_OUTLINE.md`'s narratives all say "nine" about a
period when there were nine, and are frozen.

`BLUEPRINT_V2_5.md` §11's nine-gate line goes stale and is **read-only**: record
it as drift in the evidence, do not edit it.

## Phase 6 — records

In the fix commit, and nowhere else:

- `DEF-37` and `DEF-55` each gain an appended closure — dated, citing `0073` and
  this block, last `Status:` reading **closed**. Append, never substitute.
- Two candidate bullets in `PROGRESS.md`'s "Candidates — named, not yet owned":
  the other three tooling scripts' coverage, and having `preflight.ps1` publish
  its own gate count instead of it being hand-copied into three strings. Both are
  `0073`'s "Not decided here"; neither is scheduled.
- No new decision record. `0073` already governs; a second one would only restate it.

## Phase 7 — verify, then close

1. The suite green, captured — the green half against Phase 2's red half.
2. `powershell.exe -File .\scripts\preflight.ps1` — **ten** gates, exit 0. Two
   targeted fix attempts maximum, then halt. Never weaken a gate: a failing
   tooling test is fixed in the tooling, never by deleting the assertion.
3. `board.ps1 -Check` PASS before and after.
4. Staged set **by derivation**: `scripts/close-block.ps1`,
   `scripts/close-block.lib.ps1`, `scripts/tests/close-block.tests.ps1`,
   `scripts/preflight.ps1`, `CLAUDE.md`, `MILESTONE_2_MASTER_OUTLINE.md`,
   `PROGRESS.md`, and the evidence file. Halt on any other path, any `*.db` /
   `-wal` / `-shm`, or any of these missing.
5. Evidence `m2-p9e-close-tooling-tested.txt`, written from real output — never a
   `RESULT` line drafted ahead of the command that produces it. Verify it
   **structurally** (section count, first and last line, every `RESULT` read
   against the output above it) and regenerate rather than patch on any
   disagreement.
6. Then the standing close procedure: `-WhatIf` **first and mandatory** for this
   block (`0073` decision 7 — it is where a regression in the moved helpers
   surfaces), Bash OS-level redirect, `EXITCODE=` marker, bounded wait loop, hold
   the turn to the tick. The close carries `66d8bee` out with it.

## Halt lines

- Any edit under `backend/**` or `frontend/**`. This block is `scripts/**` plus
  `CLAUDE.md` plus records.
- Any change to `preflight.ps1` beyond **adding** gate 10 — no gate reordered,
  relaxed, or removed. `0022` decision 2 puts preflight outside the close-tooling
  allowance and nothing here moves that line.
- Any change to `write-evidence.ps1`'s never-overwrite throw (`0022` decision 5).
- Any change to `board.ps1` — it is out of coverage by `0073` decision 4 and is a
  candidate, not this block's work.
- The harness writing anywhere inside the repository, or depending on an ambient
  machine setting rather than its own fixture config.
- A green suite that was never seen red. If Phase 2's red transcript was not
  captured before the fixes landed, the block cannot claim red-first — say so
  plainly in the evidence rather than implying a proof that was not performed.
- Any temptation to also fix `DEF-14`, `DEF-20`, or the other three tooling
  scripts. All three are explicitly out of scope in `0073`'s "Not decided here".
