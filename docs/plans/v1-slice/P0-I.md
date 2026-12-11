# Block

**P0-I — Close-tooling integrity: fix DEF-25, decide close-tooling ownership (decision
0022), surface `blocked` rows on the board, correct the stale board lines.**

Lane: **L4 (infra)**. Authorized by: the 2026-08-12 Phase 0 review session (this brief's
plan session), promoting two `PROGRESS.md` candidates ("Decide where `close-block.ps1`
maintenance lives, and fix `DEF-25`" and "`board.ps1`'s default view appears to render a
`blocked` row nowhere") plus the stale-line findings of that review. Register authority:
`DEF-25` (outline §1.3, "open, unowned, due before the next block that closes on evidence
written in an earlier session"). P1-C is exactly that block — its proof file
`m2-w5f-builder.txt` already exists (see the reverse-drift allowlist) — so **P0-I lands
before P1-C or P1-C's close fails `board.ps1 -Check` by construction.**

Scope, in one paragraph: fix the DEF-25 seam in `scripts/close-block.ps1`; take the
operator's decision on where close-tooling maintenance lives and on the DEF-25 fix shape,
and record both as `docs/decisions/0022-close-tooling-ownership.md`; teach
`scripts/board.ps1`'s default view to render `blocked` rows and register that gap as a
defect; correct three stale lines in `PROGRESS.md` / the outline register (the
ledger-corruption obligation, and the two miscitations of `0020 §"Not decided here"`).

**Negative scope: no file under `backend/`, `frontend/`, `testdata/`, `contracts/`,
`.github/`, or `.claude/` is touched. `scripts/preflight.ps1` and
`scripts/write-evidence.ps1` are read-only. No push, ever, in this block (decision
`0019`).**

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt rule,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, closure report), decision `0019` (LOCAL-ONLY close), decision `0020`
(Decisions 5–7).

# Local-only mode governs this block

Pushes are off (decision `0019`, durable). Close via
`scripts/close-block.ps1 -BlockId P0-I`, `-WhatIf` first; the `-WhatIf` contract lives in
`close-block.ps1`'s header comment (line 30) and the P0-G §B3.1 gate pattern: confirm the
printed mode line reads `Close mode: LOCAL-ONLY` and the preview names
`docs/verification/evidence/m2-p0i-close-tooling.txt`. Halt on `PUSH` or `HALT`.
Note the recursion: this block **modifies** the close script and then closes itself with
the modified script — the same self-hosting P0-B performed on the script's first real
run. B2's scratch pins exist to catch a broken close *before* the real one runs.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 is the sole model guidance (decision `0020` Decision 3).
This is an L4 block; probes may go to the cheap tier. Nothing further here.

# Target files

| Path | State | Written by |
|---|---|---|
| `docs/decisions/0022-close-tooling-ownership.md` | new | B1 |
| `scripts/close-block.ps1` | modified (DEF-25 fix) | B2 |
| `scripts/board.ps1` | modified (BLOCKED section) | B3 |
| `PROGRESS.md` | modified (stale lines; the P0-I tick itself is written only by `close-block.ps1`) | B3 / close |
| `MILESTONE_2_MASTER_OUTLINE.md` §1.3 | modified (DEF-25 status, DEF-28 registration, one miscitation) | B3 |
| `docs/verification/evidence/m2-p0i-close-tooling.txt` | new | close script + B4 append |

**Read-permitted / write-forbidden for this entire session:** everything not in the
table is write-forbidden; `scripts/preflight.ps1`, `scripts/write-evidence.ps1`,
`.claude/settings.json`, `scripts/stop-check.ps1` (P0-J's file), `HANDOFF_TO_*.md`
(P0-K's files), and every existing file under `docs/verification/evidence/` are named
explicitly as read-only. **No history rewrite, ever. No push, ever, for any reason, in
this block.**

# Context gathering (for the executing session)

**CONSTRAINT:** no file over 50 lines is read whole where a smaller read suffices.

- `scripts/close-block.ps1` — lines 60–120 (`Get-EvidenceFileName`,
  `Set-ProgressRowDone`), 210–260 (LOCAL-ONLY path), 380–430 (PUSH-path twin seam),
  header 1–40 (`-WhatIf` contract).
- `scripts/board.ps1` — lines 40–76 (parser), 110–157 (default view), 195–281
  (`-Check` rules incl. the `@()` DEF-26 pattern at 118–124 to copy).
- `scripts/write-evidence.ps1` — lines 30–45 only (the never-overwrite throw).
- `PROGRESS.md` — whole (it is the board).
- `MILESTONE_2_MASTER_OUTLINE.md` — §1.3 only, grep `DEF-25` / `DEF-26` / `DEF-27` and
  read around hits; the file is 470+ lines, do not read whole.
- `docs/decisions/0021-integration-gate-interpreter-pin.md` — headings and Decision
  section only, as the 0022 template.
- `docs/verification/evidence/m2-p0-b-close.txt` — grep for `ledger` / `corrupt` to
  confirm the repair claim (task 3.3).
- **Do not read:** `BLUEPRINT_V2_4.md`, `store.py`, `st_parser.py`, anything under
  `backend/` or `frontend/`.

# Facts this brief already resolved — do not re-derive

| Fact | Consequence for this block |
|---|---|
| DEF-25 seam is `close-block.ps1` lines 242–249: the 242–246 branch skips writing when the evidence file pre-exists, then 248–249 builds `proof:ev:<file>@$localSha` from HEAD (line 219) unconditionally. The 244–246 message asserts a cause ("already wrote one this session") the `Test-Path` does not establish. | Fix lands between 246 and 248. Fix the message text in the same edit. |
| The same seam exists on the PUSH path, lines 387–391 / 424, paired with `$headSha`. | Fix both, or 0022 records the PUSH-path debt explicitly (that path is dead under `0019`). |
| `board.ps1 -Check`'s content rule (lines 214–217) is a raw `-notlike "*$sha*"` substring over the whole file; ancestry (223–240) accepts ancestor-of-`origin/main` **or** ancestor-of-`HEAD` (the `0019` fallback), with the PS 5.1 `$ErrorActionPreference` save/restore pattern already in place. | Any fix that puts the cited SHA *inside* the evidence file passes both rules. The append fix is symmetric with how fresh evidence already passes. |
| `write-evidence.ps1` hard-throws on an existing file (lines 39–41) — by design, never relax it. | The append must be implemented in `close-block.ps1` (e.g. `Add-Content -Encoding utf8`), not by weakening `write-evidence.ps1`. |
| `blocked` rows render nowhere in the default view — confirmed by exhaustive read, not inference: `wip` filter at line 125, `todo`-with-deps-met filter at line 137, and the only other output is the line-150 "NEXT: none." message, whose wording also omits `blocked`. | B3 adds a BLOCKED section and fixes the line-150 wording. Register as **DEF-28** (verify the number is still free at execution). Use the `@()` wrap with the DEF-26 call-site comment pattern. |
| **No preflight gate touches any `.ps1` file, and no PowerShell test harness exists anywhere in the repo** (no Pester, no PSScriptAnalyzer, no `tests/` for scripts — five independent searches at plan time). | The §6.4 "name the test that pins it" obligation is met by **scratch dry-runs captured verbatim in evidence** — the house pattern (`board.ps1`'s own SHA-ancestry check was pinned the same way). B2/B3 name the exact pins. |
| The ledger region ~160–219 of `PENDING_CI_RECORDS.md` read as coherent, well-formed entries at plan time; the standing obligation "Ledger corruption at roughly lines 175–225 … P0-B" is therefore *probably* discharged, **unverified past line 219**. | Task 3.3 verifies first-hand before touching the obligation line. |
| `PROGRESS.md`'s promoted candidate and DEF-25's register entry both cite `0020 §"Not decided here"` for the ownership question. **0020 contains no such bullet** — the nearest is about slash-command wrappers, a different question. The question's real homes are `HANDOFF_TO_PLAN.md` "Candidates for Plan" item 3 and the (now-promoted) `PROGRESS.md` candidate. | 0022 cites the real sources and notes the drift; task 3.4 corrects the register entry's citation when marking DEF-25 closed. |
| Row-parser sharp edges (board.ps1): `dep:` list is split on `,` with **no trim** — `dep:A, B` produces a dep named `" B"` that fails the dep-exists check; `Get-EvidenceFileName`'s row regex matches **unticked** rows only, so a re-run against a ticked row silently falls back to the synthesized `m2-<id>close.txt` name. | Constraints on any row/board edit this block makes. Neither is fixed here; both are named so they are not rediscovered. |

# The fix

## 0022 — operator-gated, two questions in one record

Present the operator with options and record the choices as
`docs/decisions/0022-close-tooling-ownership.md`, following 0021's skeleton (title as a
full-sentence claim; Status/Date/Decided-by/Block/Scope/Related bullets; Context /
Decision / Consequences / Not decided here; bold-numbered Decision bullets including
explicit negative decisions).

**Question 1 — where close-tooling maintenance lives.** The pattern to break: three
defects found in `close-block.ps1` by its own real use (`3598483` evidence-naming,
`b679cac` NativeCommandError, DEF-25), every one discovered mid-block in a path the
running block was forbidden to write. Options to present, operator may amend:

- **(a)** The four tooling scripts (`close-block.ps1`, `board.ps1`,
  `write-evidence.ps1`, `stop-check.ps1`) become a named maintenance surface with a
  standing allowance: a block MAY fix a close-tooling defect that blocks its own
  close/board path, recording it as an out-of-band change in its evidence plus a
  register entry — formalizing what `b679cac` already did informally.
- **(b)** Tooling fixes always take their own block: mid-block discovery gets a recorded
  workaround and a candidate row, never an in-block fix.

**Question 2 — the DEF-25 fix shape.** Recommended first, per house convention:

- **(A) Append-stanza (recommended).** When the evidence file pre-exists, `close-block.ps1`
  appends a machine-written `LOCAL-ONLY CLOSE` stanza to it — date, `$localSha`,
  preflight exit code, mode line — then ticks with `$localSha`. The file then genuinely
  contains the cited SHA; `-Check`'s content rule passes for the same reason it passes on
  a fresh write (evidence is written at pre-close-commit HEAD, then committed by the
  close commit). Precedent: the repo already appends machine-written sections to existing
  evidence (P0-F `91df9a6`, P0-C `5cfc93f`). Guard the PS 5.1 pipe-into-function trap:
  build the stanza in a variable, assert non-empty, then `Add-Content -Encoding utf8`.
- **(B) Refuse-and-instruct.** If the file pre-exists, halt with the DEF-25 workaround
  message (point `proof:ev:` at a fresh filename before closing). Simplest, but makes
  every multi-session block's close a manual board edit — the normal case under `0019`.
- **(C) Derive-from-file.** Tick with the SHA on the existing file's own `Base commit:`
  line (after verifying it is an ancestor). No file write, but the proof pointer then
  cites a commit older than the close, which weakens what a proof pointer means.

Apply the chosen shape to the LOCAL-ONLY path, and to the PUSH path or record the debt
(Question 2 rider). Extend `-WhatIf` so the pre-existing-file branch previews exactly
what it would do — that preview is pin (ii) below and is how DEF-25 itself was proven.

## B2 pins — the tests that pin the DEF-25 fix (§6.4 obligation)

1. **Scratch append pin.** Run the stanza-append logic against a scratch file under the
   session scratchpad; `Select-String` the SHA back out; capture both into evidence.
   Non-empty content asserted before write.
2. **Doctored `-WhatIf` pin.** Temporarily point a copy-row at an *existing* evidence
   file (edit `PROGRESS.md`, run `close-block.ps1 -BlockId <row> -WhatIf`, capture the
   preview showing the fixed pairing, then `git checkout -- PROGRESS.md`). Working tree
   must be clean before and after; capture `git status --porcelain` proving it.
3. **Field proof is deferred and named:** the first real pre-existing-evidence close is
   P1-C (`m2-w5f-builder.txt`). P0-I's own close does **not** exercise the fixed branch
   (its evidence file is fresh) — say so in the evidence, do not imply otherwise.

## B3 — BLOCKED section and the stale lines

1. `board.ps1`: after IN PROGRESS, render
   `$blocked = @($rows | Where-Object { -not $_.Malformed -and $_.Status -eq 'blocked' })`
   with id + scope; update the line-150 message so "none" no longer implies `blocked`
   rows don't exist. Pin: doctor a scratch copy of the board (set one row `blocked` in
   `PROGRESS.md`, run the default view, capture the BLOCKED section rendering, restore
   with `git checkout -- PROGRESS.md`, capture clean `git status --porcelain`).
2. Register **DEF-28** in outline §1.3: default view omitted `blocked` rows (predicted
   from code by the P0-C session's candidate, confirmed by read and by the pin's
   dry-run), fixed at P0-I. Then retire the now-satisfied candidate guidance by leaving
   `run-block/SKILL.md` §7 as-is — the view now conforms to it; record that resolution in
   the DEF-28 entry.
3. Ledger-corruption obligation: read `PENDING_CI_RECORDS.md` lines 150–240 in full and
   grep P0-B's close evidence for the repair; if confirmed discharged, rewrite the
   obligation line to the house "closed — discharged by P0-B" form (pattern: the DEF-27
   and P0-F entries). If NOT confirmed, leave the line and record what was actually
   found — that is a finding, not a failure.
4. DEF-25 register entry: status → closed at P0-I with the fix shape chosen; correct its
   `0020 §"Not decided here"` citation to the real sources (see facts table).

# Execution steps

**B0 — preconditions, each ending in a halt-if.** 0.1 `git status --porcelain` empty;
halt if not. 0.2 `powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -Check`
exits 0; halt if not. 0.3 Row `P0-I` present, `todo`, deps `done`; halt if not.
0.4 `Test-Path docs/verification/evidence/m2-p0i-close-tooling.txt` is False; halt if
not. 0.5 `close-block.ps1 -BlockId P0-I -WhatIf` prints `Close mode: LOCAL-ONLY`; halt
on `PUSH`/`HALT`. 0.6 The three script files are unchanged since plan time
(`git diff 5cfc93f --stat -- scripts/` empty); if not, re-read the changed regions
before editing — line numbers in this brief are pinned to `5cfc93f`.

**B1 — 0022.** Present both questions, take the operator's choice, write the record,
commit locally, run `scripts/local-backup.ps1`. **This is an operator gate; do not
proceed past it autonomously.**

**B2 — DEF-25 fix** per 0022. Run pins 1–2, capture into a scratch transcript for B4.
Commit locally + backup.

**B3 — BLOCKED section + stale lines** as specified. Run the B3 pin. Commit locally +
backup.

**B4 — close.** Preflight detached with output to a file (it outruns a 600s foreground
timeout — `Start-Process` pattern per `CLAUDE.md`), tail the result. Two targeted fix
attempts maximum; never weaken a gate. Assert the staged set by derivation. Then
`close-block.ps1 -BlockId P0-I -WhatIf`, read the mode line, then the real close —
detached, output redirected. After it returns: `board.ps1 -Check` exits 0, and append a
§ to `m2-p0i-close-tooling.txt` carrying the pin transcripts (machine-written; pipe real
output). Closure report per `run-block/SKILL.md` §3.

# Failure protocol

**Max retries:** two targeted attempts per failing gate, then halt (`CLAUDE.md`). **Halt
conditions:** any push; any edit to a write-forbidden path; any need to weaken
`write-evidence.ps1`'s throw or any preflight gate; `-WhatIf` reporting a mode other
than LOCAL-ONLY; a close-tooling defect discovered mid-block that 0022's just-decided
policy does not cover — halt and record rather than improvise on top of a fresh
decision. **Fabricating or implying a run that did not happen is the one unforgivable
failure; a captured failure is acceptable, `BLOCKED: <reason>` is acceptable.**
**Split point:** if context pressure hits before B3, close out B1+B2 as described, set
the row's scope note accordingly, and leave B3 for a fresh session under this same
brief — the board work and the script work are independently committable.

# Repo state at plan time (2026-08-12)

`HEAD = 5cfc93f`, branch `main`, `ahead 31` of `origin/main` (grows under `0019` — do
not treat as a target), working tree clean, `board.ps1 -Check` PASS 40 rows. Evidence
filenames `m2-p0i-*`/`m2-p0j-*`/`m2-p0k-*` verified absent from
`docs/verification/evidence/`. Both hooks proven firing the same day (`.smoke.log`,
`.stop-check.log`). Re-derive all of this at B0; trust none of it from here.

# Exit criteria

**Closes:** DEF-25 (fix landed on the LOCAL-ONLY path, both pins captured; PUSH path
fixed or debt recorded in 0022); decision 0022 exists and is cited by the register;
DEF-28 registered and fixed (BLOCKED section renders, pin captured); the
ledger-corruption obligation line resolved on first-hand verification; the two
miscitations corrected.

**Does not close:** field proof of the DEF-25 fix on a real pre-existing-evidence close
— that lands at **P1-C** and its evidence should say so; the Stop-guard flip (**P0-J**);
handoff retirement and the derived state view (**P0-K**); the evidence-transcript
auditor, `smart-explore` ST grammar, CI path-gating extension, and
`ResolveBackendLaunch` fallback removal (candidates, unchanged).
