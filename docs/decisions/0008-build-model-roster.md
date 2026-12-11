# 0008 — Build-model roster

**Status:** Accepted
**Source:** Transcribed verbatim from `MILESTONE_2_MASTER_OUTLINE.md` §2, §2.1, §2.2 (2026-08-01), so future sessions do not re-derive it.
**Context:** Blueprint §15.1 declares model assignments *configuration — swappable without editing the blueprint*. This decision is that configuration for M2 onward. The two-tier structure is preserved; Tier 2 is split into a default lane and a frontier lane, and Tier 1 is reassigned from Kimi K2.6 to Haiku 4.5.

## §2 — Model roster & lane definitions (three-lane extension of §15.1)

| Lane | Model | §15.1 slot | Role | Context envelope |
|---|---|---|---|---|
| **Frontier** | Opus 5 (1M) | Tier 2 — escalation/flagship | Design authority: contracts, interfaces, schemas. Act on safety-critical and flagship subsystems only. Milestone-end review + acceptance drills. Evaluates completed work at wave boundaries. | Plan: up to 1M (full blueprint + contracts + code). Act: ≤150K per task. |
| **Architect** | Sonnet 5 (1M) | Tier 2 — default implementer | Default Tier-2 Act model for all parser/graph/UI logic. Default planner for every Scaffold lane brief and for execution-detail plans inside Opus-approved interfaces. | Plan: as needed (≤1M). Act: ≤150K per task. |
| **Scaffold** | Haiku 4.5 | Tier 1 | Mechanical, zero-design-ambiguity work: skeletons, stubs, transcription, config bumps, doc formatting. | **Single file + 50-turn max per task** (§15.1 rule 4). Receives the *Scaffold Brief only*, never the blueprint. |

## §2.1 — The three Plan/Act stages

| Stage | Plan | Act | Used for | Cline rules loaded (Act) |
|---|---|---|---|---|
| **S1** | Opus 5 (1M) | Opus 5 (1M) | Safety-critical rows of the §15.1 routing table; flagship subsystems (this milestone: the TwinCAT round-trip serializer); milestone-end review; anything Stage 2 halts on twice. | `Cline_Rules_Act_Mode_Architect.md` (Opus addendum §6 active) |
| **S2** | Opus 5 (1M) | Sonnet 5 (1M) | Complex T2 implementation inside Opus-frozen interfaces; Haiku escalations (a file that fails its Tier-1 gate twice). | `Cline_Rules_Act_Mode_Architect.md` |
| **S3** | Sonnet 5 (1M) | Haiku 4.5 | All Tier-1 scaffold work. Highest session count, lowest cost. | `Cline_Rules_Act_Mode.md` (existing, Haiku-tuned) |

Both planners load the existing `Cline_Rules_Plan_Mode.md`. Every `HANDOFF_TO_ACT.md` **must** fill the *Model Execution & Switching Directive* section with the required Act lane; the Architect Act rule verifies it at session start and halts on a mismatch for safety-critical steps.

## §2.2 — Escalation ladder

1. Haiku file fails its automated Tier-1 handoff gate **twice** → escalate that file to **S2** (Sonnet act), per §15.1 rule 4. Sonnet fixes root cause; the file leaves the Tier-1 envelope permanently.
2. Sonnet act hits the pre-flight fail-fast stop (two targeted fixes exhausted) or a plan/reality contradiction → hand off to Plan; the next plan session decides: re-plan at Opus, or promote the step to **S1** (Opus act).
3. Safety-critical routing rows (§15.1: interlock, auth/token, Job Object, path guards, **apply/serialization gate**, MCP exposure) never start below S1 and never de-escalate.

## Justification — why §15.1 is configuration, not a blueprint edit

Blueprint §15.1 explicitly frames model assignments as swappable configuration rather than fixed design. This roster substitutes Haiku 4.5 for Kimi K2.6 at Tier 1 and splits Tier 2 into an Architect default lane (Sonnet 5) and a Frontier escalation/flagship lane (Opus 5), while preserving every §15.1 rule (rule 3: gate-trusted Tier-1 output; rule 4: single-file/50-turn Tier-1 envelope and the two-strikes escalation; the safety-critical routing table). Because §15.1 designates this as configuration, no blueprint edit is required to adopt this roster — it is recorded here as a decision instead, so it is transcribed once and never re-derived by a later session.
