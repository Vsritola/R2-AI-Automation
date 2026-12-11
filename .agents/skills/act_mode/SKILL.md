# Act Mode — retired

**This file is a tombstone. Act mode no longer exists in this repository.**

Superseded by `docs/decisions/0020-claude-code-skills-operating-model.md` (2026-08-12,
block `P0-H`). The live authority for a block session is
**`.claude/skills/run-block/SKILL.md`**.

The three rules files this pointer used to name —
`Cline_Rules_Act_Mode_Architect.md`, `Cline_Rules_Act_Mode.md` and
`Cline_Rules_Plan_Mode.md`, in `C:/Users/maddv/OneDrive/Documents/Cline/Rules` — are
retired. No session loads them. They are outside this repository and are not this
project's artifacts to delete; they are simply never referenced again.

What moved where:

| Was | Now |
|---|---|
| Evidence Integrity (`Architect` §4) | `CLAUDE.md` "Evidence integrity" — the rules |
| The Hardware & UI Evidence Exception | `.claude/skills/run-block/SKILL.md` §6 |
| Handoff / closure-report structure (§5) | `.claude/skills/run-block/SKILL.md` §3 |
| The S1/S2/S3 stage → rules-file mapping | Retired. `0020` Decision 2 |
| Model routing | `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §11.2, the sole surviving table |

**Why this file still exists.** `MILESTONE_2_MASTER_OUTLINE.md` §7 item 2, §7 item 9 and
§2.4 point 2 all cite this path. Deleting it would leave three durable records pointing
at nothing. It is kept so every existing citation lands somewhere that explains itself,
and it is deliberately inert.

**`.agents/skills/` is not a path Claude Code loads** — `.claude/skills/` is. That was
true while this file carried a pointer, which is part of why the pointer was worth
replacing rather than repairing.
