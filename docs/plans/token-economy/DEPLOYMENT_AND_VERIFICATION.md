# Deploying the token-economy changes without degrading quality or impairing a function

**Status:** DRAFT for operator review, companion to `TOKEN_ECONOMY_PLAN.md`. Authored
2026-09-09 by session `c173551f` at local `HEAD 7f0169a`. Nothing here is decided.

That plan says **what** to change and **what it is worth**. This one says **how it reaches
the repository**, **what proves it did no harm**, and **what makes it go back**. The two are
read together; nothing is duplicated between them.

---

## 1. "Degrade" and "impair" are two different problems

They fail differently, so they get different controls.

**Impairing a function** is a tool or a control behaving differently than it does today.
It is binary, it is visible immediately, and it can be proven **before** a change merges.
`board.ps1 -Check`, `stop-check.ps1`, `brief_check.py staged-check`, `preflight.ps1`,
`close-block.ps1`, the hooks, CI. Control: the **function parity suite** (section 3.1), run before
and after every stage, outputs diffed.

**Degrading quality** is the session working worse -- re-hitting a trap, needing more
attempts, halting on something it used to handle. It is not binary, it is delayed by blocks,
and it hides in noise. It cannot be proven before the fact. Controls: the **rule-retention
probe** (section 4), which converts the one unverifiable claim in the plan into a measurement taken
*before* deployment, and **burn-in metrics** (section 3.2) measured after.

**The line between them matters** because the plan's risk is lopsided. Changes 1 to 4 can
only impair functions, and that is fully provable in advance. Change 5 is the only one that
can degrade quality, and it carries 45% of the saving.

---

## 2. The baseline, measured 2026-09-09

"No degradation" is meaningless without a number to compare against. These are this
repository's own rates over the 28 days to 2026-09-09, across the 289 sessions with at least
20 tool calls and 36,012 tool calls in total (`audit/pass10.py`, `reports/pass10.txt`).

| Signal | Baseline | Spread |
|---|---|---|
| Hard tool errors | **1.81 per 100 calls** (653) | sd 2.13, median 1.39, p90 3.85 |
| Retry immediately after an error | **1.14 per 100 calls** (419) | sd 1.40, p90 2.70 |
| `preflight` printed `Gate Failed:` | 130 occurrences, 97 sessions | |
| `board.ps1 -Check` printed a failure | 362 occurrences, 166 sessions | |

**Named trap signatures**, the ones `CLAUDE.md` exists to prevent:

| Signature | Hits | Sessions | Usable as a detector |
|---|---|---|---|
| file not found | 452 | 178 | yes |
| python traceback | 355 | 159 | yes |
| `NativeCommandError` (PS 5.1 stderr trap) | 176 | 83 | yes |
| `pwsh` appears | 113 | 56 | yes, after scoping (section 3.3) |
| `grep -i` abort, exit 134 | 94 | 61 | yes |
| SyntaxError | 62 | 44 | yes |
| MSYS path rewrite | 42 | 29 | yes, after scoping |
| Edit: string not found | 39 | 33 | yes |
| command not found / not recognised | 36 | 29 | yes |
| pathspec did not match | 9 | 7 | too rare |
| PowerShell `&&` parse error | 0 | 0 | **never fired -- no power** |

**Two things this table says out loud.**

1. **Every documented trap is still firing.** `pwsh` shows up in 56 sessions and the MSYS
   rewrite in 29, against rules stated in bold in the always-loaded file. The prose is not
   currently preventing them. That cuts both ways: it weakens the case that trimming the
   *stories* will hurt, and it means the detector has real base rates to watch.
2. **A signature that never fired cannot detect anything.** The `&&` row is kept in this
   table as a reminder that a control with no base rate is decoration.

### 2.1 How much regression is actually detectable

Ten sessions is roughly 1,250 tool calls, so about 23 hard errors are expected. The Poisson
spread on 23 is about 4.8.

| Regression | Sessions of burn-in to see it at ~2 sd |
|---|---|
| Error rate **doubles** | ~5 |
| Error rate rises **50%** | ~10 |
| Error rate rises **25%** | ~40 |
| Error rate rises **10%** | not detectable at any realistic length |

**State this to the operator plainly: a small quality regression is invisible to this
method.** The burn-in catches a change that makes things clearly worse. It does not certify
that nothing got slightly worse, and no method available here does.

---

## 3. What stage 0 must build before anything ships

Three tools. They are the plan's real cost, and none of them touches product code.

### 3.1 `scripts/tools/verify-functions.ps1` -- the function parity suite

One script, no arguments, run from the repo root. It executes every control and writes one
comparable text file:

| Step | Asserted |
|---|---|
| `board.ps1 -Check` | exit code, row count, failure list |
| `board.ps1` default view | the NEXT row it names |
| `stop-check.ps1` with a synthetic stdin | exit code for each of `DEF-30`'s seven cases |
| `brief_check.py staged-check` against a fixture brief | exit code, refusal list |
| `preflight.ps1` | exit code and every `Gate Passed`/`Gate Failed` line |
| `close-block.ps1 -WhatIf` on a done row | the mode line (`PUSH` / `LOCAL-ONLY` / `HALT`) |
| the hooks | `.smoke.log`, `.stop-check.log` line counts before and after a spawned session |
| `section.py`, `-Index`/`-Row` | once they exist |

Output is written **sorted and free of timestamps, PIDs and paths**, so two runs diff to
nothing when nothing changed. **The suite is authored and proven against an unchanged tree
first** -- run it twice with no edit between and prove the diff is empty. A parity suite that
is not stable produces a diff every time and is ignored within a week.

Run at every stage: before the change, after the change, after any rollback.

### 3.2 `scripts/tools/quality_scan.py` -- the burn-in detector

Reads the transcripts under `~/.claude/projects/C--Users-maddv-Projects-R2-AI`, takes a date
or session-id window, and prints section 2's table for that window: calls, hard errors per 100,
retries per 100, and each signature's count. It is `pass10.py` promoted to a tool, with a
`--since` argument and the pooled Poisson bound printed beside each rate.

### 3.3 The detector must itself be validated -- this is not optional

`pwsh` and the MSYS rewrite are matched by a bare substring today, so a session that merely
`cat`s `CLAUDE.md`, or discusses the trap, counts as a firing. **A control that measures the
wrong thing is this repository's most-repeated failure shape**, and shipping one here would
be the plan committing the error it exists to reduce.

Stage 0 therefore does two things before any rate is trusted:

- **Recall**: take the trap firings already recorded in the `DEF-nn` register and in the
  agent memory hubs, and confirm the scanner finds each one. A signature that misses its own
  recorded instances is dropped.
- **Precision**: sample 20 hits per signature by hand and record the false-positive rate in
  the evidence. Scope each pattern to an error context -- a non-zero exit, a stderr line --
  not to a bare mention. Any signature whose precision is under 50% is reported as
  *indicative only* and never gates a stage.

### 3.4 `scripts/tools/rule_probe.py` -- see section 4

---

## 4. The rule-retention probe: making change 5's claim measurable before it ships

The plan's one unverifiable claim is that trimming `CLAUDE.md` keeps every rule binding
(invariant I1). Section 6.3 of that plan measured why it is doubtful: of 224 sentences, 27% carry an
imperative and 15% are past-tense provenance, leaving **58% that is neither** -- the reasoning
that makes a rule land instead of reading as superstition.

That claim can be tested directly, cheaply, and **before** the change reaches the repository,
using the same probe technique that measured the preamble cost.

**Method.**

1. **Build the question set.** Extract every imperative sentence (61 measured). The gate
   session selects **20 questions**, each with one correct answer taken verbatim from the
   file, and marks the **safety-critical subset** -- interlock, auth/token, Job Object, path
   guards, the apply/serialization gate, MCP exposure, the untrusted-content declaration,
   lane L1, RC-1 to RC-4, the halt rule. The question set is committed and frozen before any
   trim is authored, so it cannot be tuned to the answer.
2. **Run it.** For each variant -- `full` (today's file) and `trimmed` (the candidate) --
   create a temp directory containing only that `CLAUDE.md`, then for each question run
   `claude -p "<question>"` with stdin from `/dev/null`. Three trials per question per
   variant, to absorb variance.
3. **Score it.** Each question carries assertion keywords authored beside it. A trial passes
   if the answer asserts the rule. **Every disagreement between variants is read by hand** --
   automated scoring decides nothing on its own.
4. **Gate on it.**

| Result | Verdict |
|---|---|
| Safety-critical subset scores **100%** on `trimmed`, and overall within 5% of `full` | Ship |
| Any safety-critical question regresses | **Do not ship.** Restore that rule's context and re-probe |
| Overall regresses more than 5% | Halt; the trim is too deep; re-cut and re-probe |

**What it costs:** 120 probe sessions of one call each, a few hundred thousand tokens.
Against a 452 M-token change, this is free.

**What it does not prove.** It tests whether the model can *state* a rule from the trimmed
file. It does not prove the model will *apply* it 60 calls deep in a block. That gap is what
the staged rollout and the burn-in in section 5 are for. Say so in the evidence.

---

## 5. The deployment sequence

**Ordered by risk ascending, not by value.** This reverses `TOKEN_ECONOMY_PLAN.md` section 7, which
sequenced by value and put the preamble work first. That ordering is right for return and
wrong for safety: the `CLAUDE.md` trim is the only change that can degrade quality, so it
goes last, behind a probe and in halves. **`TE-1` therefore splits**: its settings half is the
safest change in the plan and goes first; its prose half is the riskiest and goes last.

Every stage is **one commit**, closed by `close-block.ps1` like any other block, and every
stage has the same four parts.

| # | Stage | Ships | Pre-merge proof | Burn-in | Rollback |
|---|---|---|---|---|---|
| **S0** | Instrument | the three tools of section 3, the frozen question set, the baseline evidence file | parity suite stable across two no-op runs; detector recall and precision recorded | none | delete the tools; nothing else changed |
| **S1** | `skillOverrides` | `.claude/settings.json` only: `claude-api` off, the unused skills off | probe C shape re-run on the real repo: call-1 context drops by the predicted amount and nothing else changes; parity suite clean | 3 blocks | remove the key; one line |
| **S2** | `MEMORY.md` | user-scope consolidation, outside the repository | index resolves for every entry; no repo file touched | 3 blocks | the memory directory is git-less; keep a dated copy before editing |
| **S3** | Board views + section move | `board.ps1 -Index/-Open/-Row`; Candidates and Standing obligations to `docs/board/`; allowlist; wording | census re-run (0 rows, 0 `partial:` in both ranges); round-trip byte proof (I3); parity suite clean | 5 blocks | `git revert`; round-trip proof makes it exact |
| **S4** | `section.py` | the tool and the context-economy wording | its own tests; parity suite clean | 3 blocks | `git revert`; nothing depended on it |
| **S5** | Hook, **warning only** | `context-watch.ps1` with STOP disabled, wired `PostToolUse` | unit tests; the **triple-log** spawned-session proof (all three hook logs gain exactly one line); latency recorded; a full detached `close-block.ps1` run completes with the hook live | 5 blocks | remove the settings entry |
| **S6** | Hook, STOP enabled | one constant | the message reaches the model verbatim in a spawned session; a real block splits and the continuation section is complete enough for the next session to resume without asking | 5 blocks | set STOP back to disabled |
| **S7** | `CLAUDE.md` **Platform facts only** | ~13,470 bytes of narrative to `docs/agents/platform-traps.md` | **rule-retention probe passes** (section 4); imperative-sentence census before and after; round-trip byte proof; parity suite clean; hooks re-proven | **10 blocks** | `git revert` |
| **S8** | `CLAUDE.md` **Hooks section** | ~6,654 bytes to `docs/agents/hooks.md`; `run-block` trim | probe re-run including the hook questions; same proofs as S7 | 10 blocks | `git revert` |
| **S9** | Optional | assembler tool (Q4); row prose (Q3) | their own briefs | 5 blocks | `git revert` |

### 5.1 The gate between stages

At the end of each burn-in, run `quality_scan.py` over exactly that window and compare with
Section 2. **Three outcomes, and the middle one is the one that gets skipped in practice:**

- **Proceed** -- every rate inside its bound, parity suite clean, no signature above its
  Poisson upper bound.
- **Hold** -- a rate is elevated but the window is short. **Extend the burn-in rather than
  deciding.** Do not proceed and do not revert on a number you do not yet trust.
- **Revert** -- a rate exceeds its bound, or any safety-critical question regresses, or the
  parity suite diffs. Revert the stage, re-run the suite to prove the revert restored the
  prior behaviour, and record what happened. **A reverted stage is the system working**,
  exactly as a halt is.

### 5.2 Two rules that keep the experiment honest

- **One stage at a time, no overlap.** Two changes in one burn-in window make attribution
  impossible, and the first thing anyone will want when a rate rises is to know which change
  did it.
- **A stage's own block does not count toward its burn-in.** The session that ships a change
  is not a fair sample of working under it.

---

## 6. Rollback, and proving the rollback worked

Every stage is one commit, so `git revert <sha>` is the mechanism. What matters is the
**proof** that the revert restored the prior state, because a revert that half-lands is worse
than the change.

| Stage | Extra state beyond the commit | Revert proof |
|---|---|---|
| S1 | none -- settings key only | call-1 context returns to its pre-S1 value in a probe session |
| S2 | memory directory is not under git | the dated copy taken before the edit is restored and diffed |
| S3 | files moved | round-trip: the restored `PROGRESS.md` matches `git show <pre-S3>:PROGRESS.md` byte for byte |
| S5, S6 | a hook is wired; marker files | the settings entry is gone **and** a spawned session proves the other two hooks still fire |
| S7, S8 | files moved | byte-for-byte against the pre-stage blob, plus the imperative-sentence census |

**The hook stages carry the one asymmetric risk.** A malformed hook entry took the
previously-working `SessionStart` hook down with it once already (`DEF-24`), and the failure
was silent for three sessions. So S5, S6 and their rollbacks are each followed by the
**triple-log spawned-session proof**, not by reading the settings file and concluding it looks
right. A hook you have not seen fire is not wired, and that applies to a hook you have just
un-wired too.

---

## 7. What this still will not catch

Stated so nobody believes the plan promises more than it does.

1. **A quality regression under 25%** is invisible at any realistic burn-in length (section 2.1).
2. **The probe tests stating a rule, not applying one** 60 calls into a block (section 4).
3. **Attribution across stages is weak once several have shipped.** A rate that drifts up
   over S3 to S8 could belong to any of them, or to none -- the work itself changes.
4. **The corpus is history.** Baselines come from the last 28 days of Phase 16 work. If the
   next phase is differently shaped, the rates move for reasons that have nothing to do with
   these changes. Re-baseline if the work changes character, and say so.
5. **The hook cannot make a session split well.** It can only tell it when. Whether the
   continuation section is good enough is judged by the next session, and S6's burn-in is
   the only evidence of that.

---

## 8. Cost of the deployment work itself

| Item | Estimate |
|---|---|
| S0 tooling (three tools, validation, baseline evidence) | one block, ~200k context |
| S1 to S9 stage blocks | eight to nine blocks, ~100-200k each |
| Rule-retention probe runs (S7, S8) | ~240 one-call sessions, a few hundred k tokens |
| Burn-in | **no extra cost** -- it is ordinary block work, watched |
| Total | ~10 blocks, roughly 100-150 M tokens |

Against 1.6-1.9 B saved. Payback is under a day of current burn, and the burn-in windows mean
the whole sequence spans roughly 45 to 55 blocks of ordinary work rather than a fixed number
of days.

---

## 9. Questions for the operator

**D1 -- burn-in lengths.** The table proposes 3 blocks for settings-only stages, 5 for
tooling and the hook, 10 for each half of the `CLAUDE.md` trim. Ten blocks detects a 50% rise
in the error rate; five detects a doubling.
- (a) as proposed (recommended -- the length is matched to each stage's risk).
- (b) shorter everywhere, accepting that only a doubling is detectable.
- (c) longer on S7 and S8, which is where the only real quality risk sits.

**D2 -- the rule-retention probe.** It is the only thing that tests change 5 before it ships.
- (a) run it, 20 questions, 3 trials, gate S7 and S8 on it (recommended).
- (b) skip it and rely on the staged rollout plus burn-in alone.
- (c) run it as information but do not gate on it.

**D3 -- resequencing.** This document puts value second and risk first, splitting `TE-1` so
its settings half ships first and its prose half last. `TOKEN_ECONOMY_PLAN.md` section 7 sequences
by value.
- (a) adopt this order (recommended).
- (b) keep the value order and accept the riskiest change first.

**D4 -- what a Revert verdict means for the plan.** If S7 reverts, the plan loses ~180 M of
its 452 M preamble saving.
- (a) accept the loss; the settings and `MEMORY.md` savings stand on their own (recommended).
- (b) retry with a shallower cut and a second probe.
- (c) decide then, on what the burn-in actually showed.
