# Block

**P0-A** — row 1 of `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §14, Phase 0.
**Lane: L4 (infra). Stage: S3-equivalent** — fully pre-planned, zero design latitude,
ambiguity is a halt.

Repository hygiene and record-landing only. **No source file under `backend/app/` or
`frontend/` is touched.** This block exists to (a) get the unpushed W5-F Tasks 1–2
commit onto `origin/main` where the record can see it, (b) close the tracker
misconfiguration before any skill acts on it, (c) close the `.gitignore` gaps that the
Phase-0 commit guards depend on, and (d) place — not yet prove — the first hook.

**Durable rules this brief operates under — read them, do not restate them here:**
outline **§7.10 RC-1…RC-4** (record conventions), **§7.11** (artifact hierarchy),
**§7.2** (evidence integrity), **§7.4** (forbidden files). Nothing in this file
survives the next Plan cycle; anything worth keeping goes to
`docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`.

# Cline Task Boundaries

One task, three blocks: B0, B1, B2.

| Artifact written | Next task reads |
|---|---|
| `docs/verification/evidence/m2-p0a-hygiene.txt`, `docs/verification/PENDING_CI_RECORDS.md` (one new entry, opened then cleared), `docs/agents/issue-tracker.md` (rewritten), `.gitignore`, `.claude/settings.json` + `.claude/hooks/smoke.ps1`, `CLAUDE.md` + `docs/agents/**` (newly tracked) | **P0-B**, whose step 1 is the deferred hook-firing verification (§B2.6) |

- **Context budget:** 60K. **Split point:** if 45K is crossed before B2 begins, run
  the Split Protocol and end the task. B2's push must never run in a near-full context.
- **Push ceiling: 1.** Carried by B2 step 2.6. Do not add a second under any
  circumstance; if work remains, halt.
- **Terminal state is `ahead 1`, working tree clean** — outline §7.10 **RC-4**.
  This is designed, not drift. Do not "fix" it.

# Target Files

| Path | State | Written by |
|---|---|---|
| `.gitignore` | Exists, tracked | B1 |
| `docs/agents/issue-tracker.md` | Exists, **untracked** | B1 |
| `.claude/settings.json` | To be created | B1 |
| `.claude/hooks/smoke.ps1` | To be created | B1 |
| `CLAUDE.md`, `docs/agents/domain.md`, `docs/agents/triage-labels.md` | Exist, **untracked** — staged unchanged | B2 |
| `docs/verification/PENDING_CI_RECORDS.md` | Exists, tracked — **EOF-append only** | B2 |
| `docs/verification/evidence/m2-p0a-hygiene.txt` | To be created | B0, B1, B2 |
| `HANDOFF_TO_PLAN.md` | Exists, tracked | B2 |

**Read-permitted / write-forbidden for this entire session:**
`BLUEPRINT_V2_4.md`, `MILESTONE_2_MASTER_OUTLINE.md`,
`docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`, `docs/decisions/**`,
`scripts/preflight.ps1`, `.github/workflows/ci.yml`,
`docs/verification/m1-tier2-checklist.md`, everything under
`docs/verification/evidence/` except this session's own new file, everything under
`backend/` and `frontend/`. **No history rewrite, ever.**

**The ledger is corrupted and this session does not repair it.** The
`### CLEARED — W5-E′ push 1` entry was appended at a stale anchor and split the
preceding `W5-E` entry in two — its tail text now appears both before and after the
`W5-E′` block, around lines 175–225. **Repair is P0-B's job.** This session appends
**at end-of-file only** and touches nothing above it. Editing the corrupted region is
a halt condition.

# Context Gathering (For Execution Agent)

**CONSTRAINT:** no file over 50 lines may be read whole. Locate by grep, never by a
line number quoted from this brief.

- `.gitignore` — read whole (it is short) to find the correct insertion point and to
  confirm none of the patterns in §B1.2 are already present.
- `docs/agents/issue-tracker.md` — read whole (it is the file being replaced).
- `docs/verification/PENDING_CI_RECORDS.md` — **the last 20 lines only**
  (`Get-Content ... -Tail 20`). Do not read the file whole; do not read the corrupted
  region. You need only the shape of a closing entry and the fact that EOF is where
  you append.
- `docs/verification/evidence/m2-w5e-prime-commit.txt` **lines 1–45 only** — the header
  shape your evidence file must copy.
- **Do not read** `MILESTONE_2_MASTER_OUTLINE.md`, `BLUEPRINT_V2_4.md`, or
  `V1_SLICE_MASTER_PLAN.md`. Everything this block needs is in this brief.

**Answer in writing, from a read, before B1 begins:** does `.gitignore` already ignore
any of `*.db`, `*-wal`, `*-shm`, `.ruff_cache/`, `.claude/settings.local.json`? Record
the answer in evidence §2. If any is already present, do not duplicate it.

# Execution Steps

## B0 — Preconditions

No file is edited in B0. Every command's output is machine-captured into evidence §1
by redirection, never retyped.

**0.1 Tooling.** Run and capture: `git --version`, `gh --version`, `gh auth status`,
`$PSVersionTable.PSVersion`, `where.exe pwsh`, `where.exe powershell`.
**Halt** if `gh` is not authenticated.
**Record explicitly:** `where.exe pwsh` is expected to exit **non-zero with empty
stdout** — that is the passing result and it is the finding this step exists to
capture. `pwsh` is **not installed on this machine**; only Windows PowerShell 5.1 is.
State this in evidence §1 so the record cannot later be misread as a gate failure.

**0.2 Single-writer check.** `git ls-remote origin refs/heads/main`
**Halt** if it is not `f22f848a850168f866cddd9eaf25f45f6549a164`.
Use `ls-remote`, never `git rev-parse origin/main` (which reads a stale local ref).

**0.3 Tree state.** `git status --porcelain` and `git status -sb`.
Expected exactly these four entries, and `## main...origin/main [ahead 1]`:

```
 M HANDOFF_TO_ACT.md
?? CLAUDE.md
?? docs/agents/
?? docs/plans/v1-slice/
```

`HANDOFF_TO_ACT.md` and `docs/plans/v1-slice/` are **this planning session's own
output** — the P0-A brief and the durable master plan. They are staged unchanged by
B2; do not edit either.
**Halt** on any other entry — an unexplained path is resolved before proceeding, never
at the push.

**0.4 The unpushed commit.** `git log origin/main..HEAD --oneline`
**Halt** unless it is exactly one commit, `3d8a379`. Record its subject verbatim.
This commit is W5-F Tasks 1–2 (the DEF-23 parser fix and `identity.py`); it rides this
block's push. **This block does not touch its content.**

**0.5 Pre-flight path resolution.** `git ls-files | Select-String -Pattern 'preflight\.ps1'`
Record the exact tracked path and casing; that is what B2 invokes.
**Halt** on zero or more than one match.

## B1 — Hygiene edits

**1.1 Rewrite `docs/agents/issue-tracker.md`.** It currently declares GitHub Issues in
`Vsritola/R2-AI`. There are zero issues in that repository, and every tracker-aware
skill acts on the declaration — `/code-review` hunts for `#123` in commit messages,
`to-spec` runs `gh issue create`. Replace the file entirely with an **"Other"** tracker
description carrying these facts and nothing more:

- Work items are **blocks** in `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §14.
  There is no issue tracker and no GitHub Issue is ever created.
- A block's **spec** is its brief under `docs/plans/`; the active one is copied into
  `HANDOFF_TO_ACT.md`.
- **CI records** are `docs/verification/PENDING_CI_RECORDS.md`.
- **Defects** are the `DEF-nn` register at `MILESTONE_2_MASTER_OUTLINE.md` §1.3.
- **Evidence** is `docs/verification/evidence/*.txt`, machine-written.
- When a skill says "publish to the issue tracker", write a brief under `docs/plans/`.
  When a skill says "fetch the relevant ticket", read the block's brief.
- Explicitly: **do not run `gh issue create`, `gh issue list`, or `gh issue comment`
  in this repository.**

**1.2 `.gitignore`.** Append a clearly-commented block with **only the patterns your
§Context Gathering read found to be absent**:

```
*.db
*.db-wal
*.db-shm
*.sqlite
*.sqlite-wal
*.sqlite-shm
.ruff_cache/
.claude/settings.local.json
*.orig
*.rej
```

**Before writing, assert no tracked file matches any pattern being added:**
`git ls-files | Select-String -Pattern '\.(db|sqlite)(-wal|-shm)?$|^\.ruff_cache/|^\.claude/settings\.local\.json$'`
An empty result with a non-zero exit is the passing case — record the exit code and
say so. **Halt** on any match: ignoring an already-tracked file is a silent no-op that
will be misread later as protection.

**1.3 `.claude/hooks/smoke.ps1`.** The smallest possible hook. Its only job is to prove
the interpreter and the wiring work before anything depends on them.

- It appends one line — an ISO-8601 UTC timestamp and the literal `SMOKE-OK` — to
  `.claude/hooks/.smoke.log`.
- It writes with `-Encoding utf8` explicitly.
- It exits 0 unconditionally. It must never block anything.
- **Windows PowerShell 5.1 dialect only:** no `&&`, no `||`, no ternary, no `??`, no
  `?.`, no `ConvertFrom-Json -AsHashtable`.

**1.4 `.claude/settings.json`.** Create it with a **`SessionStart` hook and nothing
else** — no `permissions`, no `PreToolUse`, no `Stop`. Blocking guards are P0-C's job
and adding one here would be untested and unproven.

The command **must** invoke `powershell.exe -NoProfile -ExecutionPolicy Bypass -File`,
**never `pwsh`** — per 0.1, `pwsh` does not exist on this machine, and a hook whose
interpreter is missing fails *non-blockingly*, which means you would believe you were
protected and be protected by nothing.

**Verify the file parses before committing it:**
`Get-Content .claude/settings.json -Raw | ConvertFrom-Json` — a parse error is a halt.

**1.5** Append `.claude/hooks/.smoke.log` to `.gitignore` (it is session output, not a
record).

## B2 — Ledger, pre-flight, push, observe, record

**2.1 Derive git facts.** `git status --porcelain`, `git status -sb`,
`git log origin/main --oneline -5`. Capture into evidence §5.

**2.2 Pre-flight.** Run the path resolved at 0.5:
`powershell -ExecutionPolicy Bypass -File <path from 0.5>`
Redirect to a scratch file outside the repository; capture the tail verbatim into
evidence §5.

This session changes **no** Python and **no** C#, so a failure here is either
pre-existing or environmental, and `preflight.ps1` and `ci.yml` are both
write-forbidden. Classify mechanically, do not deliberate:

| Tail contains | Record as | Then |
|---|---|---|
| `dotnet` and (`not found` or `not recognized` or `PATH`) | `FAILED (environment — local twin of DEF-19)` | Halt |
| exit code 0 | `PASS` | Continue to 2.3 |
| anything else, non-zero exit | `FAILED (pre-existing)` | Halt |

**Note:** if the script exits non-zero and printed **no** `Gate Failed:` line, it was
Gate 0 — that gate has no try/catch and dies silently. Record it as such rather than
as an unexplained failure.

**2.3 Assemble the commit set by derivation.** `git status --porcelain` must show
exactly: `CLAUDE.md`, `docs/agents/` (three files), `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`,
`HANDOFF_TO_ACT.md`, `.gitignore`, `.claude/settings.json`, `.claude/hooks/smoke.ps1`,
and the evidence file. **Halt** on any extra path, on any `.db`/`-wal`/`-shm`/probe
artifact, or on any expected file missing. Do not commit from a remembered file count —
assert the set.

**2.4 Open this session's ledger entry — BEFORE the push** (outline §7.10 RC-3).
**Append at end-of-file.** Do not use the `<!-- New open entries are appended below
this line. -->` sentinel — appending at a stale anchor is exactly what corrupted this
file once already.

`### OPEN — P0-A push 1 (opened in P0-A)`, with:
- `Owned by: **P0-A** (L4 infra)`
- `Commit pushed:` — the two commits this push carries: `3d8a379` (W5-F Tasks 1–2,
  authored in a prior session) and this session's hygiene commit.
- `Run id: not yet assigned at commit time; the push has not occurred. Resolved
  post-push in this session's commit 2.`
  That sentence is a true statement of write-time state and is explicitly **not** a
  placeholder under RC-3. A token like `<TBD>` or `XXXXXXX` is a hard failure.

**2.5 Commit 1.** The asserted set from 2.3 plus the 2.4 ledger edit, one commit.

**2.6 Push. This is push 1 of 1.**

**2.7 Derive the run id.** One bounded wait, never a loop:
`Start-Sleep -Seconds 15`, then
`gh run list --commit (git rev-parse HEAD) --limit 5 --json databaseId,headSha,workflowName,status`
If no run is registered, take **one** further `Start-Sleep -Seconds 30` and repeat the
list command **once**. If still empty, halt with the empty output recorded — the 2.4
OPEN entry already protects the record.

**2.8 Observe.** `gh run watch <derived run id> --exit-status` — one blocking call.
**Not optional; this is RC-2.** If the tool timeout truncates the call, continue
observation with repeated `gh run view <id> --json status,conclusion` until `status` is
`completed`, and **record that the truncation happened and how observation continued** —
that is the disclosed, sanctioned pattern already used at W5-E and W5-E′.

**2.9 If the conclusion is `failure`:** classify **before** doing anything else.
`gh run view <id> --log-failed` redirected to a scratch file; read the tail only.

- Failing job contains the frontend C# gate **and** the log line is
  `Unable to locate dotnet CLI. Ensure that it is on the PATH.` → this is **DEF-19**,
  a known ~25–29% intermittent flake, now on its own third-plus occurrence. Record it
  in the ledger entry as a DEF-19 occurrence, **leave the entry OPEN**, and **halt**.
  Do not push a fix. Do not rerun. `ci.yml` is write-forbidden this session and DEF-19
  is owned by W6-B.
- Anything else → **leave the entry OPEN**, record the failing job and step verbatim,
  and **halt**. A red run on a docs-and-config-only commit that is *not* the DEF-19
  signature is a new defect and needs a Plan session.

**2.10 Close the record** (only on `success`).
- Append the watch result plus `gh run view <id> --json conclusion,jobs` to evidence §6.
- Convert the 2.4 entry to `### CLEARED — P0-A push 1`, with derived run id, headSha
  and conclusion, and a per-job table.
- **Note the DEF-19 tally** in the entry: whether the frontend C# gate passed or
  failed on this run, and the running count. That tally is what W6-B needs.
- Write `HANDOFF_TO_PLAN.md` in the mandated structure, from **derived values only**.
  It must state: that `3d8a379` is now on `origin/main` and the W5-F Tasks 1–2 work is
  no longer unpushed; that the tracker misconfiguration is closed; that the ledger
  corruption at ~175–225 is **known, untouched, and owed to P0-B**; and that
  **P0-B's first step is the deferred hook-firing verification** described at 2.11.
  Name **P0-B** as the next block.

**2.11 The deferred verification — state it, do not attempt it.** The `SessionStart`
hook cannot fire in the session that authored it. Record in evidence §7 and in
`HANDOFF_TO_PLAN.md`, as an explicit carried obligation:

> P0-B step 1: open a fresh session, run one trivial command, then check that
> `.claude/hooks/.smoke.log` gained a `SMOKE-OK` line with a timestamp inside that
> session's window. **If it did not, the hook wiring is broken and no blocking guard
> may be authored until it is fixed** — a hook whose interpreter or wiring is wrong
> fails non-blockingly, so an unverified guard is worse than no guard.

**2.12 Commit 2 — LOCAL ONLY, do not push.** The files touched at 2.10. This commit
exists because a CI verdict cannot be committed by the push that produced it
(RC-4); the alternative is a second push, which the ceiling forbids and which does not
terminate.

**2.13 Final state assertion.** `git status --porcelain` → empty.
`git status -sb` → `## main...origin/main [ahead 1]`. Record both verbatim in
`HANDOFF_TO_PLAN.md`. Any other terminal state is a reportable deviation.

# Model Execution & Switching Directive

| Block | Lane | Model | Rules |
|---|---|---|---|
| B0–B2 | L4 (infra) | **Sonnet 5** | `Cline_Rules_Act_Mode_Architect.md` |

Uniform across all three blocks, so this is correctly one task.

The lane is S3-equivalent by envelope — fully pre-planned, zero design latitude,
ambiguity is a halt — but it is **run at Sonnet, not Haiku**, for one reason: the block
carries a push, a ledger entry and a CI verdict, and the Claude Code subagent roster
that would normally carry the S3 lane's guardrails does not exist yet (it is built in
P0-C). Until it does, the discipline lives in the model, not the harness. This is a
deliberate, temporary substitution and is recorded rather than silent.

**Per outline §2.2 rule 4, a session in this envelope that meets an open decision halts
and hands off — it never resolves the ambiguity itself.**

# Failure Protocol

- **Max retries:** 0 for pre-flight. Step 2.2 forbids fixing anything this session, so
  any failure is pre-existing or environmental and routes to Plan.
- **Halt conditions:**
  - `gh` not authenticated (0.1).
  - `origin/main` ≠ `f22f848a850168f866cddd9eaf25f45f6549a164` (0.2).
  - Working tree at 0.3 shows anything beyond `?? CLAUDE.md` and `?? docs/agents/`.
  - `git log origin/main..HEAD` is not exactly one commit, `3d8a379` (0.4).
  - Zero or multiple `preflight.ps1` matches (0.5).
  - A tracked file already matches a pattern being added to `.gitignore` (1.2).
  - `.claude/settings.json` fails to parse (1.4).
  - Any edit to a write-forbidden file.
  - **Any edit to `PENDING_CI_RECORDS.md` above end-of-file**, or any attempt to repair
    the ~175–225 corruption.
  - Any `pwsh` invocation authored into a hook or a settings file.
  - Any second push, for any reason, including a "fix" push after a red watch.
  - Commit set at 2.3 ≠ the asserted target set.
  - Any `.db`, `-wal`, `-shm`, or probe artifact present at 2.3.
- **Split Protocol** (45K crossed before B2, or a halt after B1 landed edits):
  - **S1.** Write evidence §5 and §6 as `BLOCKED: block B2 not executed. Reason: <reason>.`
  - **S2.** Leave the 2.4 OPEN entry **unwritten** — no push was attempted, so no entry
    is owed, and writing one would itself be a fabricated record.
  - **S3.** Commit B1's output **locally, unpushed**.
  - **S4.** `HANDOFF_TO_PLAN.md`: Execution Status `Blocked`, the terminal state, and
    that the push block is owed to **P0-A2**.
  - **S5.** Terminal assertion per 2.13.
- **An empty Act turn on the push block** is checked as a possible safeguard refusal
  before being debugged as a tool fault.
- **Never weaken a gate.** No step may skip, xfail, delete or loosen any test,
  assertion or lint rule.

# Repo State at Plan Time

Run in THIS planning session:

- `git status --porcelain`:

```
?? CLAUDE.md
?? docs/agents/
```

- `git status -sb` → `## main...origin/main [ahead 1]` — **one unpushed commit**
- `git log --oneline -5`:

```
3d8a379 W5-F (partial, Tasks 1-2): fix DEF-23 at the parser, implement identity ladder per 0016 Q9
f22f848 W5-E': finalize CI verdict and evidence (all four jobs success)
dcd8d99 W5-E': update ledger with CI run status, add evidence file
11d0f23 W5-E': open ledger entry before push, per RC-3
4d446ec W5-E: commit engine resolution contract + four W5-F/G/H/I handoffs + DEF-22/DEF-23 registration + roster narrowing to Anthropic-only
```

- `git ls-remote origin refs/heads/main` →
  `f22f848a850168f866cddd9eaf25f45f6549a164`

**Unpushed local commit:** `3d8a379`, carried by **B2 step 2.6**.

**Act-session precondition:** halt if `origin/main` HEAD differs from the SHA recorded
here — another lane has pushed (single-writer violation). Verify with
`git ls-remote origin refs/heads/main`, not `git rev-parse origin/main`.

# Pending CI Records

| Entry | Current state | Resolved by |
|---|---|---|
| `W5-D2 push 1` — run `31188140303`, headSha `c699f9e`, conclusion `failure`, DEF-19 signature | **OPEN**, owned by **W6-B** | Not this block. Cite the transfer; do not treat it as blocking |
| `P0-A push 1` — this session | Opened at 2.4, **before** the push | B2 steps 2.8–2.10, in-session |

**Ledger integrity note:** the file is structurally corrupted around lines 175–225 —
the `### CLEARED — W5-E′ push 1` entry was appended at a stale anchor and split the
preceding `W5-E` entry, whose tail text now appears both before and after it. **This
block does not repair it and must not edit that region.** Repair is **P0-B**.

# Exit criteria — what P0-A does and does not close

**Closes:** the unpushed-commit state; the GitHub-Issues tracker misconfiguration; the
`.gitignore` gaps that P0-C's commit guards depend on; the first hook placed on disk.

**Does not close:** the ledger corruption (P0-B); hook *firing* verification (P0-B
step 1); `close-block.ps1` and the board (P0-B/P0-C); the `0016` amendment that
unblocks W5-F (P1-A); DEF-19 (W6-B); the missing TwinCAT test corpus (P0-F).
