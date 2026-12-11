# 0176 — Pushes pause a third time: the Actions minutes are used up, and every job of run 35117312574 was refused

- **Status:** accepted
- **Date:** 2026-09-16
- **Block:** none — a pause session in `0095`'s shape, written inside the session that
  was to execute `P17-A`. Authors this record, restores
  `docs/verification/GITHUB_PAUSED.md`, trues `PROGRESS.md`'s push header, and
  forward-appends the state to `docs/plans/v2/P17-A.md`. **Executes nothing, ticks
  nothing, closes nothing.** `P17-A` was not started (decision 4). It ends with local
  commits on `main` and one bundle.
- **Model:** Fable 5.1 (`claude-fable-5-1`). The session opened on Opus 5, recorded it
  against the brief's `opus-5` line, and the operator switched it with `/model` before
  Step 1 ran — the per-row override `0175` decision 7 and the brief's own front-matter
  allow. Push and CI state is `L4` infra, not a safety-critical surface.
- **Decided by:** the operator, mid-session on 2026-09-16, as a direction rather than as
  an answer to a gate, verbatim: *"Carry forward through this session into the rest of
  the sessions - GIThub actions are 100% used up, so for what requires github actions
  we'll keep local until it's been reset or until i pay for more actions"*. It arrived
  after the session had watched run `35117312574` fail with no job started and before it
  reported. This is the authority `0095` decision 7 reserves to the operator and to
  nobody else, and it is recorded that way rather than dressed up as a gate answer.
- **Helper agents:** none, and **the question was not put** — the session prompt forbade
  the Agent tool, the Workflow tool and every subagent in terms, `0132`'s
  **prompt-FORBIDS** form, not a decline. Ultracode was ON and the harness carried a
  standing Workflow directive; neither overrides the prompt (`0107`, `0128`, `0175`).
  **No ordinal is cited**: the put-and-declined run ended at 71 on 2026-09-15 (`0175`'s
  Helper line) and is no longer a running count.
- **Supersedes / amends:** **`0129`**, whose resume this ends — the switch position moves
  and the machinery is again untouched, exactly as `0129` did to `0095`, `0095` to
  `0050` and `0050` to `0019`. **Re-adopts `0095` decisions 2 to 7** as the record of
  what local-only means: the limit is Actions **minutes**, RC-1 binds and RC-2 to RC-4
  have nothing to govern, blocks closed locally stay closed, `scripts/local-backup.ps1`
  is the backup, the keep-pushing-without-a-run option stands not taken, and resuming is
  operator-only. **Amends `docs/plans/v2/P17-A.md`'s *Carried in* section and the
  operator's Step 1 instruction for that row** by forward-append (decision 4): the row's
  backlog push happened, and the row closes through the LOCAL-ONLY path. **Takes the
  record number `P17-A`'s brief expected** — F17 said `0176` *"re-derived at execution"*,
  on `P13-A` decision 6's precedent, and the re-derivation now reads `0177`.
- **Related:** `0019` (the machinery), `0050` and `0129` (the two resumes), `0095` (the
  previous pause on this limit — this record is its second edition), `0138` decision 2
  (the last time *"keep it local"* was put and the operator kept pushing, because that
  line was about backup and a push is the two-OS test run; decision 2 below says why this
  time is different), `0175` (the 5.0.0 gate; decision 4 assigned `P17-A`'s envelope
  work, decision 7 the model routing), `0060` (digests).

## Context — measured this session, not carried forward

- **Run `35111758132`** (pushed tip `bfdf5b1`, created 2026-09-16T14:54:46Z): four of
  five jobs ran and passed; `Release Installer & SHA-256 Manifest Generation` (job
  `104848834887`) was **not started** — `steps: []`, `runner_name: ""`, `log not found`,
  one annotation: *"The job was not started because recent account payments have failed
  or your spending limit needs to be increased. Please check the 'Billing & plans' section
  in your settings"*. Verdict recorded at `5c8e44d`.
- **Run `35117312574`** (pushed tip `734c10a`, created 15:43:56Z, updated 15:44:00Z):
  conclusion `failure`, **0 of 5 jobs executed a step**. `Detect changed paths`
  (`104865902467`) and the windows backend leg (`104865902578`) each carry the annotation
  above verbatim; the ubuntu backend leg (`104865902579`) was `cancelled` with *'The
  strategy configuration was canceled because "tier1-handoff-gate-backend.windows-latest"
  failed'*; the C# and installer jobs were `skipped` with no annotation. All three
  non-skipped jobs: `steps: []`, `runner_name: ""`, started 15:43:57Z, completed 15:43:59Z;
  both failed jobs' logs answered `log not found`. One blocking watch, `WATCH_EXITCODE=1`,
  started 15:44:17Z — the run had already completed. Verdict recorded at `0416076`, local
  per RC-4. Read from `gh api repos/Vsritola/R2-AI/actions/jobs/<id>`,
  `.../check-runs/<id>/annotations` and `gh run view --job <id> --log`, saved in the
  session scratchpad.
- **What that push carried:** `5c8e44d` (a ledger verdict), `15558fa`, `f2a7373` and
  `044409d` (`P17-A`'s brief and two `PROGRESS.md` row edits), and `734c10a` (the RC-3
  entry). Nothing under `backend/**` or `frontend/**`; the red says nothing about the
  tree. Local preflight on the pushed tree, before the push: exit 0, 10 of 10 gates,
  2526 passed, 1 skipped, 86 of 86 xUnit.
- **The balance was not read, by instruction.** The session prompt forbade looking at or
  changing billing; `0129` decision 2 already established the token cannot read it. The
  two runs above are the measurement.
- **Board and tree at the time of writing:** `board.ps1 -Check` reads `PASS: 237 rows`;
  `origin/main` is `734c10a`; `main` is `ahead 1` (`0416076`) with a clean tree before
  this record's commit; `docs/verification/PENDING_CI_RECORDS.md` has zero live `### OPEN`
  headings; `P17-A` is `todo` at `PROGRESS.md:537` with its brief on disk; `P17-R4` is
  `blocked`, and its trial log's last line reads `"passed":true` from this session's
  preflight.
- **`GITHUB_PAUSED.md` was absent** (`0129` decision 1 deleted it at `8de4439`), so
  `close-block.ps1` was in PUSH mode; its gate 0 (`close-block.ps1:87-116`) matches a line
  beginning with the LOCAL-ONLY marker, anchored since `P15I-01`.

## Decision 1 — `docs/verification/GITHUB_PAUSED.md` is restored, `Mode: LOCAL-ONLY`

The file `0129` deleted comes back, carrying the same machine-checked marker on its first
prose line. Three states, unchanged from `0019`: absent is PUSH, the marker line is a
local close, present-without-the-marker is a halt. Nothing in the tooling is modified.
Proof: `close-block.ps1 -BlockId P17-A -WhatIf` run after the file was written and before
this commit printed `Close mode: LOCAL-ONLY` (the session's evidence-free proof; the next
close's evidence file carries its own).

## Decision 2 — the limit is Actions minutes again, and this time it is measured, not inferred

`0095` paused on the operator's word and one green run; `0129` resumed on an unconfirmed
balance because a push costs no minutes. This pause rests on **two consecutive runs refused
by GitHub with the billing annotation**, the second refusing every job. The operator's
condition for resuming is stated in their own words — *"until it's been reset or until i
pay for more actions"* — and nothing here can hurry either.

**Why this is not `0138` decision 2 again.** On 2026-09-02 *"keep it local"* was put back
as a question, the push was shown to be the two-OS test run rather than a backup, and the
operator chose to keep pushing. That distinction does not apply here: with the run refused
at creation there is no two-OS run to keep, so a push buys only the offsite copy, and the
operator has named the offsite mechanism's cost (Actions) as the thing that is used up.
The question was therefore not re-put.

## Decision 3 — RC-1 binds; RC-2 to RC-4 have nothing to govern; `0416076` waits for the resume

Re-adopted from `0095` decision 3. With no push there is no ledger entry to open, no run
to watch and no verdict to commit locally. The one outstanding RC-4 verdict commit,
`0416076`, stays local and rides out on the resume push, exactly as `P16-D`'s did under
`0138`. Every block closed under this pause closes by local proof — `scripts/preflight.ps1`
plus its evidence file — at the standard it always had, and its evidence says
`Close mode: LOCAL-ONLY`. What is given up is the `ubuntu-latest` cross-check, and a block
whose diff could behave differently on Linux says so in its evidence.

## Decision 4 — `P17-A` executes in a fresh session and closes through the LOCAL-ONLY path

`P17-A` was not started: the operator's session prompt made the backlog push a billing
gate — *"If it concludes anything else … STOP, and report to me. Do NOT start Step 2"* —
and the gate was red. Starting the block after that in the same session would also have
run past `0161` decision 18's 300k ceiling, which the brief's own halt condition names.

What changes for the executing session, forward-appended to the brief under `0080`
decision 1 because the brief exists:

- **Step 1 is done.** The four-commit backlog is on GitHub at `734c10a`. There is nothing
  to push first, and pushing is not permitted while this pause holds.
- **`close-block.ps1 -WhatIf` must read `Close mode: LOCAL-ONLY`**, not `PUSH`. The
  prompt's *"Expect PUSH; halt on LOCAL-ONLY"* is inverted by this record: LOCAL-ONLY is the
  expected line, and `PUSH` or `HALT` is the halt.
- **The record number is `0177`** by F17's own re-derivation rule; this record took `0176`.
  The brief's prose, the schema descriptions and the pins the executing session writes cite
  `0177`.
- **Everything else in the brief stands**: D-1 to D-8, the nine determinations, Method 1
  to 11, the census numbers, E1 to E10. The close runs preflight, writes evidence, ticks and
  commits once — no ledger entry, no push, no watch.
- The model is the operator's call at that session's gate; `0175` decision 7's default is
  Opus 5, and this session ran on Fable 5.1 by override.

## Decision 5 — the offsite copy is the bundle, and the keep-pushing option stays not taken

`scripts/local-backup.ps1` is the backup mechanism again (`0095` decision 5). This session
runs it once after its commits, and every LOCAL-ONLY close runs it after the tick. The
option `0095` decision 6 recorded — keep pushing with the workflow trigger narrowed, so
commits reach GitHub at zero minutes — was not re-put, for decision 2's reason, and remains
the operator's alone to take.

## Decision 6 — what resuming requires: the operator, and nobody else

Re-adopted verbatim from `0095` decision 7 and `0129`: the operator deletes
`GITHUB_PAUSED.md` or edits it to `Mode: RESUMED` with a date; absence is push, a present
file without the marker is a halt. The resume session pushes the local commits first, opens
its ledger entry before the push, watches once, and records — RC-1 to RC-4 unchanged. Its
run is the first evidence the balance is back; **a run that is refused again is recorded
and the pause is restored, never re-run.**

## Consequences

- `PROGRESS.md`'s push header is trued in the same change to say PAUSED, with the whole
  chain `0019` → `0050` → `0095` → `0129` → `0176`, so the next resume attaches to
  something true (`0129` decision 4's reason).
- `main` ends this session `ahead 2` or more of `origin/main` with a clean tree, and the
  count grows with every local close until the resume.
- `.claude/skills/run-block/SKILL.md` §3 still says *"Expect `PUSH`"*. It is **not
  edited**: its own paragraph records that this expectation has been carried forward false
  in both directions and says *"take the mode from the script, never from this file"*.
  Editing it to say LOCAL-ONLY would repeat the error it describes. `-WhatIf`'s mode line
  is the authority.
- `CLAUDE.md`'s *Before any push* section and RC-1 to RC-4 are unchanged; they bind
  whenever a push next happens.

## Not decided here

- When the minutes reset, or whether the operator pays for more. Operator-only.
- Whether `P17-A` runs on Opus 5 or Fable 5 — that session's gate.
- Anything in `P17-A`'s brief. D-1 to D-8 stand as answered on 2026-09-16 and are not
  re-put; the only forward-append is the four bullets of decision 4.
