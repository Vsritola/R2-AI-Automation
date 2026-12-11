# Block

**P0-J — Flip the Stop guard from warn-only to blocking, with a two-valve loop safety.**

Lane: **L4 (infra)**. Dep: **P0-I** (0022 decides who maintains `stop-check.ps1`; P0-I
also retires the stale candidate text this block descends from). Authorized by: the
promoted `PROGRESS.md` candidate "Flip the `Stop` guard to blocking, with a loop-safety
valve", split out of P0-C. Its stated precondition — warn-only proven firing and running
cleanly across several real sessions — was **unmet at P0-C's close and is now met in
part**: `DEF-24` is closed, and `.stop-check.log` gained 8 clean hook-produced
`exit=0 PASS` lines across 2026-08-12 sessions (15:46:14Z–16:26:56Z). B0 re-derives and
the operator judges sufficiency; this brief does not.

Scope: `scripts/stop-check.ps1` changes its exit path from forward-the-code (0/1, never
blocks) to: pass → 0; fail → **2 with the board summary on stderr**, guarded by two
valves (below). `.claude/settings.json` is expected to need **no** change — assert, do
not assume. `CLAUDE.md`'s "Hooks in this repo" Stop bullet and `stop-check.ps1`'s own
header are updated to describe the new behavior (CLAUDE.md owns the hooks description —
update it there, restate it nowhere, per `0020` Decision 7).

**Negative scope: `.claude/hooks/smoke.ps1` and the `SessionStart` entry are untouched.
No file outside `scripts/stop-check.ps1`, `.claude/settings.json` (only if assertion
fails), `CLAUDE.md` (hooks section), `PROGRESS.md` (this row via close script),
`MILESTONE_2_MASTER_OUTLINE.md` §1.3 (only if a defect is found), and the block's
evidence file. No push (0019).**

# Why blocking, and why now

Warn-only means the only automated consumer of `board.ps1 -Check` cannot stop a session
from ending on an inconsistent board — it produces one log line nobody is required to
read. The flip was deferred from P0-C on a precondition that could not then be met
(warn-only had never run at all, `DEF-24`). It has now run clean repeatedly. The valve
is mandatory because a blocking Stop hook that fails deterministically would otherwise
re-block every stop attempt.

# The documented contract this design is built on

Source: Claude Code hooks reference (`code.claude.com/docs/en/hooks.md`), fetched at
plan time, 2026-08-12. **Re-verify each fact against the live page at execution before
editing; capture the verification in evidence.**

- **Exit semantics for Stop:** exit 0 = proceed; **exit 2 = blocking — the session does
  not end, and stderr becomes the blocking reason fed back to the model** (when no valid
  JSON is emitted on stdout); other non-zero = non-blocking, shown to the user only.
  This matches the contract summary already in `CLAUDE.md`.
- **`stop_hook_active`:** the Stop hook's stdin JSON includes a boolean
  `stop_hook_active`, documented as the loop guard — "prevents infinite loops when a
  hook triggers another turn." It is `true` when the stop being evaluated was itself
  caused by a Stop-hook block. **This is the documented valve**; the repo's earlier note
  that "the Stop contract does not document a guaranteed mechanism" is superseded on
  this point (correct `CLAUDE.md`'s hooks bullet accordingly).
- **The docs document no circuit-breaker beyond `stop_hook_active`** — no retry cap, no
  forced-stop override. Hence valve 2 below is belt-and-braces, not decoration.
- **Timeout:** Stop hooks default to 600s; this repo's Stop entry already carries
  `"timeout": 30` in `.claude/settings.json` — keep it.
- **JSON stdout alternative:** a JSON decision schema exists, but the plan-time
  discovery report of its exact shape was internally inconsistent. **Do not build on
  the JSON path.** Plain exit-2-plus-stderr is unambiguous, documented, and sufficient.
  If execution finds the live docs contradict this brief on exit semantics, that is a
  plan/reality contradiction: halt, per §6.4.
- **Config pickup:** hook-config edits are documented as picked up by a file watcher
  mid-session; the repo's `DEF-24` note ("a settings.json hook change may additionally
  need operator approval") stands anyway. **A hook you have not seen fire is not
  wired** — proof is a fresh session's log lines, nothing else.

# The design

`stop-check.ps1`, same single responsibility, new exit path:

1. Read stdin to end (`[Console]::In.ReadToEnd()`), `ConvertFrom-Json` into a
   `PSCustomObject` (PS 5.1 — no `-AsHashtable`, per `CLAUDE.md`). Malformed/empty
   stdin ⇒ treat as `stop_hook_active = $false` but **log it**; never crash into a
   block (a crash exits 1 = non-blocking by contract, which is the safe direction).
2. Run `board.ps1 -Check` exactly as today (child `powershell.exe`, merged output,
   `$LASTEXITCODE` captured).
3. Pass ⇒ log + exit 0. Unchanged.
4. Fail ⇒ consult the valves, in order:
   - **Valve 1 (documented):** stdin `stop_hook_active` is true ⇒ log
     `SKIP stop_hook_active` + exit 0. Never block a stop that a block already caused.
   - **Valve 2 (cap):** a session-scoped marker file
     `.claude/hooks/.stop-blocked-<session_id>` already exists ⇒ log `SKIP already-blocked`
     + exit 0. Otherwise create it. One block per session, ever. (`session_id` comes
     from the stdin JSON; if absent, valve 2 degrades to always-skip **after** one
     dated global marker — decide the degraded form at execution and record it.)
   - Both valves open ⇒ write the board summary line to **stderr**
     (`[Console]::Error.WriteLine`), log `BLOCK exit=2`, exit 2.
5. Marker files live under `.claude/hooks/` (already gitignored via `*.log`? **No** —
   marker is not a `.log`; verify with `git check-ignore -v` and if untracked-visible,
   name them `.stop-blocked-<id>.log` so the existing ignore rule covers them — cheap
   and honest, they are logs of a kind. `git status --porcelain` proves nothing about
   gitignored files; check first, per `CLAUDE.md`.)

# The pins (§6.4 obligation — no PS test harness exists)

Stdin-fed dry-run matrix, run by hand, captured verbatim into evidence — each case is
`<json> | powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\stop-check.ps1`
with `$LASTEXITCODE` recorded (use a here-file or `Set-Content`-then-`Get-Content -Raw |`
pipe; PS 5.1):

| Case | Board state | stdin | Expected |
|---|---|---|---|
| 1 | passing | `{"stop_hook_active":false,"session_id":"scratch1"}` | exit 0 |
| 2 | failing (doctored scratch row, restored after) | same as 1, fresh id | exit 2, summary on stderr, marker created |
| 3 | failing | `{"stop_hook_active":true,...}` | exit 0, `SKIP stop_hook_active` logged |
| 4 | failing | same id as case 2 | exit 0, `SKIP already-blocked` logged |
| 5 | failing | empty stdin | exit 0 or 2 per the decided degraded form — never a crash |

Board doctoring for cases 2–5: same pattern as P0-I's pins — edit `PROGRESS.md` to make
`-Check` fail, run the case, `git checkout -- PROGRESS.md`, prove the tree clean before
and after with `git status --porcelain` captured. **Restore before the session ends no
matter what — a failing board plus a now-blocking hook is exactly the loop the valves
exist for; the valves had better be proven first (cases run in the order above).**

Then the live pin: end the session normally (board passing) and confirm in the *next*
session that `.stop-check.log` gained the line — plus `.smoke.log` for `SessionStart`,
the `DEF-24` both-hooks lesson. The flip is not proven until a hook-produced line
post-dates the change.

# Execution steps

**B0.** Preconditions: clean tree; `board.ps1 -Check` 0; row `P0-J` todo, dep P0-I done;
evidence file absent; `-WhatIf` mode LOCAL-ONLY; **derive the log state fresh**
(`Get-Content .claude\hooks\.stop-check.log`) and put the tally to the operator:
proceed / wait for more warn-only history. **Operator gate — do not pass autonomously.**
**B1.** Edit `stop-check.ps1` per the design. Assert `.claude/settings.json` needs no
change (shape already matcher-group, timeout 30); if it does, that is a finding — record
it, make the minimal edit, and note the `DEF-24` approval caveat.
**B2.** Run the pin matrix. Commit locally + `scripts/local-backup.ps1`.
**B3.** Update `CLAUDE.md` hooks bullet (warn-only → blocking, valves, superseded
no-documented-mechanism claim) and the script header. Commit locally + backup.
**B4.** Close: preflight detached (600s rule), `close-block.ps1 -BlockId P0-J` `-WhatIf`
then real (detached), `board.ps1 -Check` 0, append pin transcripts to
`docs/verification/evidence/m2-p0j-stop-blocking.txt`, closure report. The live
next-session pin lands **after** this session by construction — name it in the closure
report as the standing check for the next session to perform in its first minutes.

# Failure protocol

Two targeted attempts per failure, then halt. Halt on: any hint the hooks object stopped
firing after an edit (revert first, then halt — `DEF-24` replay); live docs
contradicting the exit-semantics facts above; any need to touch `smoke.ps1`,
`SessionStart`, or any write-forbidden path; the operator declining the B0 gate (that is
a clean halt: set the row back per `run-block` §7 — the board renders `blocked` rows
now, P0-I fixed that). Never fabricate a hook firing; the logs are the only evidence
there is.

# Repo state at plan time (2026-08-12)

`HEAD = 5cfc93f`, clean, `ahead 31`. `stop-check.ps1` is 59 lines, warn-only, spawning
a child `powershell.exe` and forwarding 0/1; Stop entry in settings.json is
matcher-group shaped with `"timeout": 30`; `.stop-check.log` has 8 clean hook-produced
lines, `.smoke.log` 5 fresh lines. Re-derive at B0.

# Exit criteria

**Closes:** the flip (fail ⇒ exit 2 + stderr reason), both valves implemented and
pinned by the five-case matrix, `CLAUDE.md`/header corrected, marker files proven
gitignored.

**Does not close:** the live next-session firing pin (named standing check, first
minutes of the next session); any widening of what `board.ps1 -Check` checks; the
evidence-transcript auditor.
