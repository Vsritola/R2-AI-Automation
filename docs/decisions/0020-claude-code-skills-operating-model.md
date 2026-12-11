# 0020 — Claude Code skills replace the Cline Plan/Act/Architect operating model

- **Status:** Accepted
- **Date:** 2026-08-12
- **Decided by:** the user, 2026-08-12 ("supersede Act, Plan, Architect Cline Rules to
  instead use make-plan, learn-codebase, pathfinder and similar"), and on the two
  scoping questions put to them in the same session: **full replacement** (retire the
  stage table, the Plan-model/Act-model pairing, and the escalation ladder, not merely
  the rules-file mechanism), executed **in this session** rather than deferred to a
  brief.
- **Block:** `P0-H`
- **Scope:** `docs/decisions/0008-build-model-roster.md` (superseded in part — see
  Decision 2), `.claude/skills/run-block/SKILL.md` (new),
  `.agents/skills/act_mode/SKILL.md` (tombstoned), `MILESTONE_2_MASTER_OUTLINE.md`
  (§ header line, §2, §2.1, §2.2, §7 items 2/3/9, §7.11), `CLAUDE.md`,
  `START_HERE.md`, `docs/dev-environment.md`, `docs/verification/EVIDENCE_TEMPLATE.md`,
  `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`,
  `docs/plans/v1-slice/BLOCK_ROUTING.md`, `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`
  §8 (pointer note only — §7.3, §11.2 and §6.4 are unchanged and still authoritative),
  `.gitignore`, `PROGRESS.md`
- **Related:** `0008-build-model-roster.md` (the record this supersedes in part);
  `0019-local-only-verification.md` (local-only closing mode, which constrains what an
  execution skill may do); `0018-ui-substrate.md` (`frontend/**` frozen);
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §7.3 (which already scoped this
  migration) and §8 (the adoption set this record revises), §11.2 (model per lane,
  which survives), §6.4 (the halt bar, which survives)

## Context

This repository's operating model was Cline's Plan/Act mode split. Three rules files
governed it, and **none of them is in this repository** — they live at
`C:/Users/maddv/OneDrive/Documents/Cline/Rules`:

- `Cline_Rules_Plan_Mode.md` — loaded by both planners.
- `Cline_Rules_Act_Mode_Architect.md` — S1/S2 sessions. Owned Evidence Integrity (§4,
  including the Hardware & UI Evidence Exception) and the closure-report structure (§5).
- `Cline_Rules_Act_Mode.md` — S3 (Tier-1 scaffold) sessions.

`0008` §2.1 pinned each stage to a *(Plan model / Act model / Act rules file)* triple.
`MILESTONE_2_MASTER_OUTLINE.md` §7.11 step 3 made the human's job "switch the Act model
and rules file to the Stage's pair." `.agents/skills/act_mode/SKILL.md` existed solely
to point at the two Act files and to declare itself non-normative.

Four facts make this untenable now, and they compound:

1. **The harness changed.** Work happens in Claude Code, which does not swap models by
   rules file mid-loop. There is no Act lane to declare at session start and no mismatch
   for the Architect rule to halt on. §7.11 step 3 is already a no-op in practice.
2. **The governing authority was off-repo and uncitable.** RC-1 exists because "a
   handoff path resolves to different text within a week." The rules files were worse
   than a handoff path: unversioned, outside every diff, invisible to CI, and mutable
   without a commit. `EVIDENCE_TEMPLATE.md`'s `Governing rules revision:` field —
   "filename + full SHA-256 + LastWriteTime of each rules file this session loaded" —
   was the repo's own admission that it could not otherwise pin what governed a session.
3. **The pointer was inert.** `.agents/skills/` is **not** a path Claude Code loads;
   `.claude/skills/` is. Verified this session: `.claude/` contains `hooks/`,
   `settings.json` and `settings.local.json`, and no `skills/`. So
   `.agents/skills/act_mode/SKILL.md` has been read by humans and by greps, and by no
   harness. Its own history records it drifting out of agreement with §2.1 once already
   (corrected at W5-E, outline §2.4 point 2).
4. **The plan already called for this.** `V1_SLICE_MASTER_PLAN.md` §7.3 ("What replaces
   the plan/act handoff round-trip") scoped the migration before this record existed.
   This decision executes it and revises §8's adoption set to the skills the operator
   actually named.

**The cost rationale is also gone.** `0008` §2.3 justified three tiers on credit
economy — Haiku for scaffold, "the gate replaces frontier review," "passing Haiku
scaffold is trusted; nobody re-reads it." The stage machine was a *cost* control wearing
a *safety* costume. Two of its properties were genuinely about blast radius rather than
cost (the single-file/50-turn Tier-1 envelope, and the Tier-1 blueprint withholding),
and this record does not pretend otherwise — see Consequences.

## Decision

**1. The three `Cline_Rules_*.md` files are retired.** No session loads any of them. The
files are outside this repository and are not this project's artifacts to delete
(the same posture outline §2.4 point 1 already took toward `Cline_Rules_Act_Mode_Flash.md`);
they are simply never referenced again. The **U7** obligation in `docs/dev-environment.md`
— a manual text update owed to those files, which no session could reach — dies with
them, unsatisfied and no longer owed.

**2. `0008` is superseded in part.** Specifically:

| `0008` section | Disposition |
|---|---|
| §2 roster table — the *Frontier / Architect / Scaffold* lanes as a **routing mechanism** | **Retired.** Model selection is a Claude Code concern (`/model`), not a plan variable and not a contract. |
| §2.1 — the three Plan/Act stages, the S1/S2/S3 shorthand, the rules-file column | **Retired in full.** The notation `S1`/`S2`/`S3` is dead. It stays readable in historical records; it is never written again. |
| §2.2 — the escalation ladder, rules 1, 2 and 4 | **Retired.** They are stage-transition rules and there are no stages. Their substance — *two failed attempts is a halt, ambiguity is never resolved in place* — survives as the preflight two-fix budget and the halt rule, which are unchanged and now carried in-repo (Decision 4). |
| §2.2 rule 3 — safety-critical routing rows never de-escalate | **Substance preserved, mechanism retired.** See Decision 6. This is the one place where "retire the ladder" would otherwise lose a real guarantee. |
| §2.3 — credit-economy rules | **Retired** where it names stages, batched Opus plan sessions, or the 150K Act envelope. The surviving guidance ("probe before a block whose brief contains an unverified assumption"; "one block, one session") is already in `CLAUDE.md` and §11.2/§11.3. |
| Justification section — §15.1 is configuration, not a blueprint edit | **Unchanged and still load-bearing.** It is what permits this record to re-specify model routing without a blueprint edit. This decision relies on it exactly as `0008` did. |

`0008` is **not edited**. It stays as written, Accepted, and true of the period it
governed. Every evidence file, brief and ledger entry that cites a stage remains
readable against it.

**3. Model routing collapses to one surviving table.**
`V1_SLICE_MASTER_PLAN.md` §11.2 ("Model per lane") becomes the **sole** model guidance
in this repository. It is already the right shape — it routes by *lane and job*
(L1 → Opus, L2/L3/L4 → Sonnet, reviewer → Opus, probes → Haiku, evidence → script) rather
than by stage, and it needs no amendment to survive this record. `BLOCK_ROUTING.md`'s
duplicate copy is a derived view and is annotated, not re-derived.

**4. A repo-local skill becomes the in-repo authority for a block session:
`.claude/skills/run-block/SKILL.md`.** It carries what
`Cline_Rules_Act_Mode_Architect.md` §4 and §5 carried — evidence integrity, the halt
bar, the preflight budget, staged-set derivation, lane discipline, and the closure
report — plus the per-skill constraints in Decision 5. It is **normative**, unlike the
pointer it replaces, and it is version-controlled and citable by SHA, which is the whole
point.

**5. Adopted skills, each with its constraint.** Pinned at the versions installed and
read at this record's authoring: **`claude-mem` 13.15.0**
(`~/.claude/plugins/cache/thedotmack/claude-mem/13.15.0/skills/`), plus the
Claude Code built-ins `/code-review` and `/security-review`. A skill is adopted *subject
to* its constraint; the constraint is not advisory.

| Skill | Replaces | Constraint — binding |
|---|---|---|
| **`/make-plan`** | Plan mode; the authoring half of Architect | Its output is a **block brief written to `docs/plans/v1-slice/<BLOCK>.md`**, plus a `PROGRESS.md` row. A plan that exists only in conversation does not satisfy the durable-artifact rule (outline §7.11). Its Phase 0 "Documentation Discovery" and "Allowed APIs" discipline is adopted gladly — it is this repo's halt rule wearing different words. |
| **`/do`** | Act mode; the implementing half of Architect | **Its Branch/Sync and Commit subagents are forbidden.** `/do`'s protocol pushes to a working branch after each verified phase and commits on a verification pass. Under `0019` nothing pushes at all, and `scripts/close-block.ps1` is the **only** writer of a `done` tick and of a block's closing commit. `/do` may implement and verify; it may not push, may not commit a status field, and may not close a block. **It may not fan out parallel writers into lane L1.** |
| **`/learn-codebase`** | Cline's 1M plan-session priming read | **First-contact sessions only, never mid-block.** The skill instructs reading every source file in full, "no matter how many there are," and calls this non-negotiable. `CLAUDE.md`'s Context economy section says the opposite in four places and **wins**: `store.py` is 1316 lines, `st_parser.py` 861, and grep-then-read-around-the-hit is the standing rule. Where a structural map is wanted mid-project, `/smart-explore` is the sanctioned route — with the caveat that it has **no tree-sitter grammar for Structured Text or for `.TcPOU`/`.TcDUT`/`.TcGVL` XML**, and its own docs warn that a missing query compiles to **zero symbols silently**. A silent zero is the worst failure shape in an evidence-integrity repo; treat any ST/XML result from it as unproven. |
| **`/pathfinder`** | The design-authority half of Frontier | **Audit-only, and its output path is pinned.** It writes `PATHFINDER-<YYYY-MM-DD>/` at the repo root, which would surface as unexplained untracked files and trip the staged-set derivation rule and `START_HERE.md` row P6. `.gitignore` now covers it. Pathfinder **cannot freeze a contract and cannot author a decision record** — a frozen envelope changes only by a record under `docs/decisions/`. Its unification proposals are input to a decision, never a decision. |
| **`/code-review`** (built-in) and **`/security-review`** (built-in) | The review half of Frontier | Read-only, run between preflight and close. Neither may edit a frozen surface: `docs/decisions/**`, `docs/verification/evidence/**`, `CHANGELOG.md` history, `frontend/**` and the C# solution (`0018`). A finding against a frozen surface is reported, never applied. |

**6. §15.1's safety-critical routing survives as a halt rule, not a stage rule.** Its
enforcement point was the Architect rules file verifying the *Model Execution &
Switching Directive* at session start. That mechanism is gone. Rather than let the
guarantee decay into an unenforced comment, it is re-expressed: **a block touching
interlock, auth/token, Job Object, path guards, the apply/serialization gate, or MCP
exposure may not be decided in flight under `V1_SLICE_MASTER_PLAN.md` §6.4** — it halts
and takes a decision record, regardless of how reversible the change looks. This is
carried in `.claude/skills/run-block/SKILL.md` and in `CLAUDE.md`.

**7. Outline §7 item 9's prohibition on an in-repo rule file is lifted — deliberately,
and only for this.** That item ends: *"This item creates no new authority and no in-repo
rule file … and no future session may recreate that artifact class to satisfy this
item."* Decision 4 creates exactly that artifact class, so the prohibition is addressed
head-on rather than stepped around.

The prohibition was **correct for its premise and the premise has inverted.** Wave 0
removed a duplicate in-repo rule set because it had drifted out of agreement with the
off-repo originals on the fail-fast retry budget and the handoff structure — two
authorities, one of them stale, and no way to tell which a session had read. The rule
protected a real property: *exactly one authority exists.*

That property is now **preserved by the opposite action.** After Decision 1 there is no
off-repo authority left to duplicate. Writing the rules into `.claude/skills/run-block/SKILL.md`
does not create a second authority; it re-homes the only one, from a location no diff
could see into one every diff must. The count stays at one. What changes is that the one
is now version-controlled, SHA-citable under RC-1, and reviewable — which is what Wave 0
actually wanted and could not have while the originals lived in OneDrive.

**The prohibition is lifted for this record's artifact only.** It remains in force
against re-creating a *duplicate* of any rule that has an authority elsewhere. The test
is unchanged and is the one Wave 0 applied: **two documents must never state the same
rule.** If a future session finds `run-block/SKILL.md` restating something `CLAUDE.md`,
this record, or the outline already owns, that is the drift the prohibition exists to
stop — delete the copy, keep the pointer.

## Consequences

**What the Cline model did that no skill does.** These are the migration's real exposure,
recorded so nothing is lost by silence. Each is re-homed in
`.claude/skills/run-block/SKILL.md` or `CLAUDE.md`, or is consciously dropped:

| Job | Where it lands |
|---|---|
| RC-1…RC-4, the push/ledger/watch protocol | **Unchanged**, outline §7.10, suspended under `0019`. `/do` actively contradicts RC-2/RC-3 — hence its constraint above. **Highest-risk item in this migration.** |
| Evidence integrity — machine-written transcripts, `BLOCKED:` over invention, exit codes where absence-of-output is the proof, `git check-ignore -v` before trusting `git status --porcelain` | **Re-homed** to `run-block/SKILL.md` (this is the payload of Decision 7). Was `Cline_Rules_Act_Mode_Architect.md` §4. |
| Preflight discipline — nine gates, the Gate 0 silent-death signature, **two** targeted fix attempts then halt, never weaken a gate | **Re-homed.** Already partly in `CLAUDE.md`; the skill carries the session-level procedure. |
| Staged-set assertion by derivation before commit | **Re-homed.** `/do` commits on a verification pass with no such step; this is why its Commit subagent is forbidden. |
| Halt-do-not-improvise and the §6.4 bar | **Unchanged** in `CLAUDE.md` and §6.4. No skill encodes a halt condition; `/do`'s only stop rule is "if an API seems missing, STOP and verify," which is far narrower. |
| Lane L1 single-writer | **Unchanged**, and now stated against fan-out explicitly. `/do`, `/pathfinder` and `/standup` all fan out parallel subagents by design, and `CLAUDE.md` already warns preflight passes either way — so this failure is silent by construction. |
| The handoff round-trip as a **forcing function** — durable facts pushed out of a transient file because it will be overwritten | **Partly lost, partly mechanised.** `close-block.ps1` and `board.ps1 -Check` already enforce the `PROGRESS.md` end. `/make-plan`'s file-output constraint (Decision 5) restores the rest: a brief that is a tracked file is a brief that can be cited by SHA. |
| Wave-boundary review that reads **evidence, not diffs** (`0008` §2.3) | **Gap, disclosed.** Every review skill available reviews a diff. Nothing audits an evidence transcript for a result recorded from a command nobody ran. Recorded as a standing obligation in `PROGRESS.md`, not solved here. |
| The Tier-1 envelope — single file, 50-turn cap, blueprint withheld | **Dropped, knowingly.** Its cost rationale is gone with the tier. Its blast-radius value is not replaced. The compensating controls are lane discipline, the brief's write-forbidden list, and preflight. |
| The *Model Execution & Switching Directive* | **Already gone in practice.** The current `HANDOFF_TO_ACT.md` carries no such section, and the phrase survives only in prose describing it. This record states that rather than pretending to remove something still in force. |

**`HANDOFF_TO_ACT.md` / `HANDOFF_TO_PLAN.md`.** Not deleted by this record.
`V1_SLICE_MASTER_PLAN.md` §7.3 already scoped `HANDOFF_TO_ACT.md`'s promotion from
transient to durable (one brief per block under `docs/plans/`, citable by SHA) and
`HANDOFF_TO_PLAN.md`'s deletion. Decision 5's `/make-plan` constraint implements the
first half. The second half — deleting `HANDOFF_TO_PLAN.md`, whose four sections are all
derivable from git and which is *precisely where DEF-20 and DEF-21 hid* — is left to its
own block, because it needs `board.ps1`/`close-block.ps1` to grow the derivation first.

**`.agents/skills/act_mode/SKILL.md` is tombstoned, not deleted.** It is rewritten to
point here. Deleting it would leave outline §7 item 9 and §2.4 point 2 citing a path
that resolves to nothing; a tombstone keeps every existing citation landing somewhere
that explains itself.

**Evidence files that name a stage or a rules-file hash stay as written.** This includes
`m2-gov-1-record-hygiene.txt`, `m2-gov-2-residue.txt` and `m2-w4-serializer.txt`, already
protected by outline §2.4 point 3, and every other transcript whose header carries
`Act model + mode:`. They record what really governed those sessions. Rewriting them
would falsify the record — the same rule that kept the `S4` labels on W5-D and W5-D2.

**Closed block briefs keep their `Cline Task Boundaries` sections and stage headers.**
`docs/plans/w5/*` and the closed `P0-*` briefs are historical records of what a block was
told to do. Only briefs governing rows that are still `todo`/`wip` are live, and none of
those carries a stage header that survives this record's §11.2 collapse.

**What this does not change.** The nine preflight gates. Evidence-file integrity — the
standard rises here, it does not move. `0019`'s local-only closing path and
`close-block.ps1` as the sole writer of a `done` tick. `frontend/**` frozen (`0018`).
Lane L1 single-writer. `PROGRESS.md` as the only task-state file. RC-1…RC-4 (suspended by
`0019`, not by this record). The `docs/decisions/` path, **not `docs/adr/`**. The
prohibition on GitHub Issues and every `gh issue` subcommand — which additionally
**excludes `/oh-my-issues`** from adoption, since it is built entirely around an issue
tracker this repo does not have.

**PowerShell 5.1 facts stay in `CLAUDE.md`.** Every skill adopted here emits bash. The
platform section — `powershell.exe` not `pwsh`, no `&&`/`||`/ternary/`??`, the
native-command stderr trap under `$ErrorActionPreference = 'Stop'`, `Get-Content`'s ANSI
default, `git ls-remote` over `git rev-parse origin/main` — is load-bearing precisely
because no skill knows any of it. This migration is an argument for keeping that section,
not for trimming it.

## Not decided here

- **Whether `/do` is used at all for L1 blocks.** Its constraints make it usable for
  L2/L3/L4; whether the lane-L1 serial rule leaves it any room is a judgement for the
  first L1 block that tries it. Nothing forces its use.
- **Deleting `HANDOFF_TO_PLAN.md`** and teaching `board.ps1` to derive its four sections.
  Scoped by §7.3, not built here.
- **The bespoke `/block`, `/close`, `/halt`, `/determination` skills** sketched in
  `V1_SLICE_MASTER_PLAN.md` §7.1. This record creates one skill, `run-block`, carrying
  the rules. Whether the lifecycle also gets slash-command wrappers over
  `close-block.ps1` is a separate block's work.
- **An evidence-transcript auditor** to replace the wave-boundary evidence review. Named
  as a gap above and recorded as a standing obligation; not designed here.
- **Whether `/smart-explore` gets a Structured Text tree-sitter grammar** registered in
  `.claude-mem.json`. Its silent-zero failure mode makes this worth doing before anyone
  relies on it; it is not this record's work.
- **The remaining Matt Pocock adoption set** in `V1_SLICE_MASTER_PLAN.md` §8
  (`tdd`, `diagnosing-bugs`, `codebase-design`, `research`, `grilling`). Unaffected by
  this record; §8's own reasoning stands, including its instruction to pin `research`
  output to `docs/research/` and never into `docs/verification/evidence/`.
