# Triage Labels — not applicable to this repository

**This repository has no issue tracker and therefore no labels.** See
`docs/agents/issue-tracker.md`.

The five canonical triage roles the skills speak in — `needs-triage`, `needs-info`,
`ready-for-agent`, `ready-for-human`, `wontfix` — have no label string here, because
there is nothing to attach a label to. None of them exist in `Vsritola/R2-AI` and none
should be created.

## What to do instead

| Skill says | Do this |
|---|---|
| "apply the needs-triage label" | Nothing. Unreviewed work does not exist here — a block is either a row in `PROGRESS.md` or it is not work |
| "apply needs-info" | The block **halts**. Set its `PROGRESS.md` row to `blocked` with the reason — that is the durable record. The halt procedure is `.claude/skills/run-block/SKILL.md` §7 |
| "apply ready-for-agent" | A row in `PROGRESS.md` whose `dep:` list is satisfied and whose `spec:` points at a written brief **is** the ready state |
| "apply ready-for-human" | Lane `USER` in `PROGRESS.md` |
| "apply wontfix" | Status `cut` in `PROGRESS.md`, with the reason written into the row. Cut rows are never deleted |

## Defects

A defect is a `DEF-nn` row in the register at `MILESTONE_2_MASTER_OUTLINE.md` §1.3, not
a labelled issue. Its disposition — open, closed, due wave, owning block — is prose in
that row, and the row is amended rather than relabelled.

This file exists so that a tracker-aware skill reading it gets a definite answer
instead of inferring that labels are available.
