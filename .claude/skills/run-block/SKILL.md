---
name: run-block
description: Run one R2-AI block from start to close — the gated session procedure. Use when starting, executing, or closing a block from PROGRESS.md, when writing an evidence file, or when deciding whether a change may be made in flight or must halt. Also use before invoking make-plan, do, learn-codebase, pathfinder, code-review or security-review in this repository, because each is adopted subject to a constraint recorded here.
---

# Running a block in R2-AI

**Authority:** `docs/decisions/0020-claude-code-skills-operating-model.md`. This file is
the in-repo successor to `Cline_Rules_Act_Mode_Architect.md` §4 and §5, which are
retired. Nothing outside this repository governs a session any more.

## What this file does not repeat

`CLAUDE.md` is always in context and **owns** these. They are not restated here, and a
future session that finds them duplicated should delete the copy, not reconcile it
(`0020` Decision 7):

- The halt rule and the §6.4 in-flight bar.
- Evidence integrity — the four rules.
- Lane L1 single-writer; `frontend/**` frozen.
- Preflight, the two-fix budget, the never-weaken-a-gate prohibition.
- Record rules RC-1…RC-4 (suspended under `0019` while pushes were off; live again
  from `0050`, 2026-08-17; suspended once more by `0095` on 2026-08-24 — **`0129`
  decision 1 ended that pause on 2026-08-30 and all four bind every session again**,
  `0138` decision 2 having confirmed on 2026-09-02 that the closer keeps pushing).
- PowerShell 5.1 platform facts.
- Context economy.

This file carries the **procedure**, and the three things that had no in-repo home
before `0020`: the `OBSERVED:` designation rule, the closure report, and the constraints
each adopted skill is subject to.

---

## 1. Open

1. Read `PROGRESS.md`. Take the first row that is not `[x]` and whose `dep:` ids are all
   `done` or `cut`. **That row and its `spec:` brief are the whole input.** Do not open
   `MILESTONE_2_MASTER_OUTLINE.md` or `BLUEPRINT_V2_4.md` to start a block.
2. Restate the goal in two sentences and **stop for the operator's yes.** This gate is
   not automated and is not skipped. **Amended for Phase 12 onward by `0080`
   decision 3:** for a row whose brief carries v2 front-matter, the operator's gate was
   brief approval; this step becomes item 4's precondition check, run first, and the
   session then proceeds under the brief's `autonomy` tier (§8) — `attended` unless the
   brief grants more. Rows through `P11-A` keep the original wording.
3. If the row is `spec:-`, the brief does not exist. Author it with `/make-plan` under
   §4 below, commit it, and **execute in a fresh session** — not this one. From
   Phase 12, briefs are batch-authored at a phase gate (`0080` decision 3); the
   fresh-session boundary between authoring and executing is unchanged.
4. Confirm the block's stated preconditions first-hand. Do not take them from the brief's
   own assertion that they held when it was written; reality moves between sessions.
   For a v2 brief this means re-running every `facts[].rederive` command and halting on
   load-bearing drift (`0080` decision 2, L2).

## 2. Work

- Derive state, never recall it. `git status -sb` over memory, `git ls-remote origin
  refs/heads/main` over `git rev-parse origin/main`.
- Narrow the test scope during the block. Test output to a file, tail into context. The
  full suite runs in preflight.
- Anything durable found mid-block — a new `DEF-nn`, a convention, a schedule change —
  is written into the outline or a decision record **in this same session**. A fact left
  only in conversation is a fact that does not survive the session boundary. From
  Phase 12, a durable fact the **next block** needs is forward-appended to that block's
  brief as a `## Carried in from <BLOCK>` section (`0080` decision 1) — this replaces
  the session-end handoff, which is retired. **If that brief does not exist, the fact goes
  into a decision record instead, and the evidence says so** (`0085` decision 3): a
  forward-append claim must name a path that exists **at the moment the claim is written**,
  because no command output sits beside such a claim and the structural read-back is blind
  to it by construction. `P12-C` wrote one that was false; that is what the rule closes.
- Out-of-scope work is named and left. It becomes a candidate row in `PROGRESS.md`, not
  this block's diff.

## 3. Close

Preflight, then `scripts/close-block.ps1 -BlockId <ID>`. **That script is the only
writer of a `done` tick and of a block's closing commit.** Never tick a row by hand;
never let a skill or subagent commit a status field.

Before the close commit, **assert the staged set by derivation** — `git status
--porcelain` and `git diff --cached --name-only`, compared against what the brief said
this block would touch. Halt on any unexpected path, any `*.db` / `-wal` / `-shm`, or
any expected file missing. For a v2 brief, `scripts/tools/brief_check.py staged-check`
runs this comparison against the brief's `write_set`/`forbidden` fields once `P12-A`
ships it; the tool advises, and this rule still binds when it is absent.

*(The history in one sentence, because this paragraph has now been carried forward false
in both directions: `0019` paused cloud pushes on 2026-08-12, `0050` resumed them on
2026-08-17, `0095` re-paused them on 2026-08-24, **`0129` decision 1 ended that pause on
2026-08-30** by deleting `docs/verification/GITHUB_PAUSED.md`, and `0138` decision 2
confirmed on 2026-09-02 that the closer keeps pushing. An earlier wording told sessions
to expect `PUSH` and stayed false until `P15R-L`; its replacement told them to expect
`LOCAL-ONLY` and stayed false until `P16R-N`. Take the mode from the script, never from
this file.)* **Expect `PUSH`.** The script's PUSH path runs preflight, opens the ledger
entry, pushes, watches exactly one run, writes evidence, ticks, and commits. `LOCAL-ONLY`
is the exception a pause file creates: gate 0 reads
`docs/verification/GITHUB_PAUSED.md` (`close-block.ps1:87-99`) and only a line beginning
`**Mode: LOCAL-ONLY` selects the local-only path — preflight, evidence, tick, one
commit, no ledger entry, no push, no CI watch; the file present *without* that marker is
`HALT`. Run `-WhatIf` first and read the mode line it prints; halt if it reports
`LOCAL-ONLY` or `HALT` when you expected `PUSH`.

### The closure report

At session end, state — derived, not remembered:

- **Working tree at close** — `git status --porcelain`, verbatim, or `(empty)`.
- **Unpushed local commits** — `git status -sb`, verbatim. With pushes live (`0129`
  decision 1) the designed terminal state is `ahead 1` — RC-4's verdict commit, which
  the next session pushes first. Any other count is a fact to state, not a target.
- **What this block did not close** — every exit criterion the brief named that did not
  land, and every standing obligation it touched but did not discharge.
- **Deviations** — every departure from the brief, or the single word `None`.

A count written into a closure report is stale the moment the next commit lands. Say
what `git status -sb` will show, and say that it should be re-derived.

## 4. Skills — adopted subject to constraint

Each constraint is binding, not advisory (`0020` Decision 5).

**`/make-plan`** — authors a block brief. Its output is a **file**:
`docs/plans/v1-slice/<BLOCK>.md`, plus the `PROGRESS.md` row. A plan that exists only in
conversation does not satisfy the durable-artifact rule. Its Phase 0 documentation
discovery and "Allowed APIs" citation discipline are exactly this repo's
halt-don't-improvise rule in different words — use them fully.

**Its Delegation Model mandates subagent fan-out, and here that mandate is *substantive*,
not *mechanical*.** The skill opens by requiring Phase 0 documentation discovery to be run
by "Documentation Discovery" subagents under a reporting contract it labels **MANDATORY**.
Every session in this repository has put the helper-agent question at its gate and the
operator has answered solo — **46 consecutive times as of `P9-F`** — so the skill has been
followed in substance and disobeyed in mechanism every single time, with nothing written
down saying that is the intended reading. It is. **Do the discovery; the fan-out is the
operator's call at the gate and is never assumed.** Note precisely what does *not* block it:
documentation discovery is read-only, and `CLAUDE.md`'s lane rule permits reads to fan out
while forbidding writes into `L1` — so a session that reads the mandate as prohibited by the
lane rule has misread it. The only thing standing between `/make-plan` and its subagents is
an answer nobody has given yet. Recorded at `P9-F`; raised 2026-08-15 at `P3-B2` and carried
unowned until then.

**`/do`** — implements and verifies. **Its Branch/Sync and Commit subagents are
forbidden.** `/do` pushes to a working branch after each verified phase and commits on a
verification pass; here `close-block.ps1` owns the closing commit **and the push**, and
that constraint never depended on a pause being in force (`0019`'s no-push mode ended at
`0050`, and `0095`'s at `0129` decision 1). It may not push, may not commit a status field, may not close a block, and
**may not fan out parallel writers into lane L1**.

**`/learn-codebase`** — first-contact sessions only, never mid-block. It reads every
source file in full and calls that non-negotiable; `CLAUDE.md`'s context economy says the
opposite and **wins**. Mid-project, use `/smart-explore` — but note it has **no grammar
for Structured Text or for `.TcPOU`/`.TcDUT`/`.TcGVL` XML**, and a missing query compiles
to **zero symbols silently**. Treat any ST or XML result from it as unproven.

**`/pathfinder`** — audit only. It cannot freeze a contract and cannot author a decision
record; a frozen envelope changes only by a record under `docs/decisions/`. Its output
lands in `PATHFINDER-<date>/`, which `.gitignore` covers — confirm with `git
check-ignore -v` before claiming a clean tree, because `git status --porcelain` proves
nothing about a gitignored path.

**`/code-review`, `/security-review`** — read-only, between preflight and close. A
finding against a frozen surface (`docs/decisions/**`,
`docs/verification/evidence/**`, `CHANGELOG.md` history, `frontend/**`, the C# solution)
is **reported, never applied**.

**Not adopted:** `/oh-my-issues` and `/standup`. The first is built around GitHub Issues,
which this repo forbids; the second reconciles parallel worktrees and open PRs, which a
single-branch, strictly-serial, zero-PR repo does not have.

## 5. Safety-critical surfaces — halt, do not decide in flight

`V1_SLICE_MASTER_PLAN.md` §6.4 lets you decide in flight anything **reversible** that
**adds no public contract**, provided you name the test that pins it and record it.

That latitude **does not apply** to interlock, auth/token, Job Object, path guards, the
apply/serialization gate, MCP exposure, or the untrusted-content declaration in the
system prompt (prompt-injection hardening — `0031` decision 5 locked it as
safety-critical). A block touching any of those halts and takes
a decision record, however reversible the change looks (`0020` Decision 6). This is the
re-expression of `0008` §2.2 rule 3, whose old enforcement point — the Architect rules
file checking the switching directive at session start — no longer exists.

The guard against the obvious failure: W5-F's undetermined question was literally "may I
add a read-only store method," which reads as reversible and low-risk. Prose alone does
not hold that line. Any edit adding a new public method to `backend/app/graph/store.py`
requires the current block's brief to name that identifier.

## 6. Evidence — the `OBSERVED:` designation

Was `Cline_Rules_Act_Mode_Architect.md` §4's Hardware & UI Evidence Exception. It has no
other home, so it lives here.

A session may emit hand-written `OBSERVED:` lines **only** if its own governing brief
marks the block hardware-gated or UI-observed. **The designation is conferred by the
plan and is never self-declared by the executing session.** A note in an earlier block's
brief does not confer it.

A brief that confers it must additionally enumerate every artifact the tooling can
export — ProcMon PML/CSV, screenshots, application and test logs — each by filename and
SHA-256. A brief lacking that enumeration yields `OBSERVED:` lines with no artifact
backing, and the evidence is non-conforming.

Binding on the outstanding M1 Bit9 session (outline §1.1, J1–J3, block `M1-J`) and on
acceptance criteria 3 and 5 (block `W8-D`).

## 7. Halt

Halting is the system working. It fired correctly at W5-F and that was the right outcome.

State: what is undetermined, which record should have determined it, and what you did
**not** do. Commit nothing speculative. Set the row to `blocked` with the reason. Then
stop — do not offer a best guess in the same breath, because a guess lands in a frozen
surface and three later blocks build on it.

## 8. Phase 12 onward — the v2 brief and autonomy tiers

Authority: `0080`. Pointers only — that record owns the definitions; do not duplicate
them here (`0020` Decision 7's rule applied to this section too).

- **Brief format**: YAML front-matter per `0080` decision 2 — `docs/plans/v2/P12-A.md`
  is the canonical example. Briefs are optimized for density, never length-capped.
- **Autonomy tiers** — `attended` (default) / `ping` / `auto` — are **conferred by the
  brief, never self-declared**, exactly as §6 confers `OBSERVED:`. A brief without an
  `autonomy` field is `attended`. **Lane L1 is never `auto`.** A halt under any tier
  behaves per §7; under `ping`/`auto` it additionally reaches the operator's phone — **by
  an explicit `PushNotification` call at close and at halt** (`0085` decision 6). The
  *Push when actions required* toggle covers permission prompts and `AskUserQuestion`
  questions only; a halt is neither, so without that call a `ping` block's halt pushes
  nothing. `0085` decision 1 also replaces `0082` decision 2's drain model: several blocks
  in one session with a context reset between them, not a chain of sessions.
- **Model routing**: `0080` decision 5 — Opus 5 default; Fable 5 on the two-fix-budget
  escalation or the operator's call; frontier floor for safety-critical surfaces (§5's
  list, unchanged). `V1_SLICE_MASTER_PLAN.md` §11.2 still governs v1-era rows only.
- **The escalation wording**: a halt after two exhausted fix attempts, or a `DEF-nn`
  surviving closure attempts in two sessions, carries the sentence *"recommend
  elevation to Fable 5"* — a recommendation the operator answers, from the phone if
  away.
