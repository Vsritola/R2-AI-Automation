# Issue tracker: Other (in-repository, file-based)

**This repository has no issue tracker. It does not use GitHub Issues.**

Do **not** run `gh issue create`, `gh issue list`, `gh issue view`, `gh issue comment`,
`gh issue edit`, or `gh issue close` in this repository. There are zero issues in
`Vsritola/R2-AI` and none should ever be created. Work is tracked in files, described
below, and every one of them is version-controlled and reviewable in a diff.

`gh` itself is used heavily — for CI runs (`gh run view`, `gh run watch`, `gh run list`).
Only the *issue* subcommands are out of bounds.

## Where each thing lives

| Concept | Artifact |
|---|---|
| **Work item** ("issue", "ticket", "task") | A **block** row in `PROGRESS.md` — the only task-state file. Blocks have ids like `P0-A`, `P1-C`, `W5-F`. (`V1_SLICE_MASTER_PLAN.md` §14 is the schedule behind those rows, not the live board) |
| **Spec** for a work item | The block's brief under `docs/plans/`, named by the row's `spec:` field. A row reading `spec:-` has no brief yet |
| **Design decision** | An ADR under `docs/decisions/` (`0001`–`0020`). **Note the path: `docs/decisions/`, not `docs/adr/`** |
| **How a block is executed** | `.claude/skills/run-block/SKILL.md`. Skills are adopted subject to binding constraints — decision `0020` Decision 5 |
| **Defect / bug report** | A `DEF-nn` row in the register at `MILESTONE_2_MASTER_OUTLINE.md` §1.3 |
| **CI debt** (a push whose result is not yet recorded) | An entry in `docs/verification/PENDING_CI_RECORDS.md` |
| **Proof that a gate ran** | A machine-written file in `docs/verification/evidence/` |
| **Governance and conventions** | `MILESTONE_2_MASTER_OUTLINE.md` §7, including RC-1…RC-4 |

## When a skill says…

- **"publish to the issue tracker"** → write a block brief under
  `docs/plans/v1-slice/<BLOCK>.md`, and add its row to `PROGRESS.md`. Do not create a
  GitHub issue. This is also the binding form of `/make-plan`'s output: a plan that
  exists only in the conversation is not published (decision `0020` Decision 5).
- **"fetch the relevant ticket"** → read the block's brief at the `spec:` path on its
  `PROGRESS.md` row.
- **"find the originating issue/spec for this change"** (e.g. `/code-review`'s Spec
  axis) → the block brief named in the commit message, or the `spec:` field of the
  block's `PROGRESS.md` row. Commit messages cite **block ids and commit SHAs**, never
  `#123` — see RC-1.
- **"apply a triage label"** → there are no labels. Record the disposition in the
  `DEF-nn` register row instead.
- **"open a sub-issue / dependency edge"** → dependencies are the `dep:` field on the
  block row. There is no GitHub dependency graph in use.

## Skills this rules out entirely

**`/oh-my-issues` is not adopted** (decision `0020`). It is built end-to-end around
GitHub Issues — clustering a backlog by root cause, redirecting child issues with
standardized comments, bundling PRs that close clusters. Every one of those actions is a
`gh issue` subcommand this repository forbids, against a tracker that has zero issues by
design. It would need a full adapter, not a configuration.

**`/standup` is not adopted** either, for a different reason: it reconciles work
scattered across git worktrees, branches and open PRs. This repo is single-branch `main`,
lane L1 is strictly serial with one writer ever, and under decision `0019` there are no
pushes and no open PRs. Its own precondition — "zero or one candidate isn't a standup" —
fires immediately. It solves a coordination problem this repo deliberately designed away.

## Why it is set up this way

A block row carries an **exit gate** — the proof required before the block may be
called done. A GitHub issue does not. Adopting Issues would mean maintaining two
backlogs with one writer, and mirroring the RC-1…RC-4 record conventions into issue
comments where no diff can review them.

## Pull requests as a triage surface

**PRs as a request surface: no.** This is a single-writer repository with no external
contributors. Work lands by direct push to `main` under the push-ceiling and
watch-every-push rules, not by pull request.
