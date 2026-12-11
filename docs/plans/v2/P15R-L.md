# P15R-L — guards and docs truing: the prose the machine contradicts, corrected at every site the review dated

```yaml
block: P15R-L
lane: L4
dep: [P15-M]
autonomy: ping
model: opus-5
records: ["0122 D1", "0119 D7", "0116 D4", "0095", "0060", "0023"]
read_set:
  docs/verification/review-p15/FINDINGS.md: [2142, 2250, 2492, 2510, 2570, 2635]  # P15I-01/02/03/06/11; P15K-02; P15L-03..06/09/10; P15D-07..10 at 838-885
  scripts/close-block.ps1: [100, 130, 420, 460, 505, 520]
  .claude/settings.json: all
  .claude/skills/run-block/SKILL.md: all
  docs/verification/GITHUB_PAUSED.md: all
  README.md: [60, 75, 180, 190]
  CLAUDE.md: [45, 55, 120, 130, 405, 415]
  docs/getting-started.md: [95, 105]
  docs/verification/PENDING_CI_RECORDS.md: [1, 30]
  backend/prompts/README.md: all
  backend/app/repair/__init__.py: all
  backend/app/requirements/__init__.py: all
write_set:
  - scripts/close-block.ps1
  - .claude/settings.json
  - .claude/skills/run-block/SKILL.md
  - docs/verification/GITHUB_PAUSED.md
  - README.md
  - CLAUDE.md
  - docs/getting-started.md
  - docs/verification/PENDING_CI_RECORDS.md
  - backend/prompts/README.md
  - backend/app/repair/__init__.py
  - backend/app/requirements/__init__.py
  - backend/app/llm/provider.py
  - backend/app/llm/structured.py
  - docs/verification/evidence/v2-p15r-l-guards-and-docs.txt
forbidden:
  - backend/app/graph/
  - backend/app/routes/
  - backend/app/verification/
  - backend/tests/
  - contracts/
  - frontend/
  - eval/
  - .github/
facts:
  - id: F1
    claim: "close-block's mode gate substring-matches the whole pause file and GITHUB_PAUSED.md carries the literal twice, so the documented resume edit leaves the gate in LOCAL-ONLY (P15I-01)"
    at: 3ceda9f
    rederive: 'grep -c -e "Mode: LOCAL-ONLY" docs/verification/GITHUB_PAUSED.md'
  - id: F2
    claim: "settings.json still describes stop-check as warn-only and never-fired, false since P0-J/DEF-30 (P15I-02), and its Stop timeout is 30s against a measured 11.2s board check that grows per done row (P15I-06)"
    at: 3ceda9f
    rederive: 'grep -c -e "stays WARN-ONLY" .claude/settings.json'
  - id: F3
    claim: "run-block SKILL.md says expect PUSH now (line 87) plus three more 0019/0050-era clauses 0095 falsified (P15K-02, P15L-09)"
    at: 3ceda9f
    rederive: 'grep -c -e "expect .PUSH. now" .claude/skills/run-block/SKILL.md'
  - id: F4
    claim: "README:68 still cites DEF-38 seams as not built (closed 2026-08-20) and :186 calls the installer not exercised by v1.0 (contradicting :72); CLAUDE.md's numerics are stale (1316/861; 354/304/546; 87-of-101 undated); getting-started says nine gates (P15L-03/04/05/06)"
    at: 3ceda9f
    rederive: 'grep -c -e "1316 lines" CLAUDE.md'
  - id: F5
    claim: "the prompts README says the directory is intentionally empty beside five prompts, and the repair/requirements package faces deny their own routes; both llm module docstrings claim no route reaches them (P15D-07/08/09/10)"
    at: 3ceda9f
    rederive: 'grep -c -e "intentionally empty" backend/prompts/README.md'
exit:
  - id: X1
    claim: "close-block reads the mode from an anchored line-match AND GITHUB_PAUSED.md:29's prose stops carrying the literal (both halves of P15I-01); the four P15I-11 wording drifts corrected; the -Check timing headroom addressed (timeout raised to 60 with the growth noted, per P15I-06)"
    proof: the anchored match quoted; a scratch pause-file matrix (marker present / edited / absent) driven through -WhatIf showing LOCAL-ONLY / HALT / PUSH correctly
  - id: X2
    claim: "The settings.json comment describes the blocking guard truthfully; hook wiring SHAPE untouched; and both repo hooks are PROVEN to still fire after the edit — a fresh spawned session gains exactly one line in each gitignored log (the DEF-24 discipline: a hook you have not seen fire is not wired)"
    proof: before/after line counts of .smoke.log and .stop-check.log across one spawned session, in the evidence
  - id: X3
    claim: "run-block SKILL.md's four 0019/0050-era clauses name 0095's regime; README's two lines, CLAUDE.md's numerals (with an as-of-0060 qualifier on the 87-of-101), getting-started's ten, and PENDING_CI's header annotation are all true of the machine at this block's commit — each re-measured, never copied from the ledger"
    proof: each edited line quoted beside its fresh re-measurement command
  - id: X4
    claim: "The four backend prose faces tell the truth (prompts README, repair/__init__, requirements/__init__, the two llm docstrings — era framing to past tense); and CLAUDE.md's platform facts gain the MSYS path-conversion bullet 0119 D7 named (any native .exe, the installer case cited)"
    proof: the edited faces quoted; a grep for each retired false sentence flips to zero matches, exit 1
evidence: v2-p15r-l-guards-and-docs.txt
```

## What this block is

Every stale-prose site the review dated, fixed in one sweep (`0122` D1) — the
carried-forward-false class CLAUDE.md keeps a whole section about, plus the one
real guard defect in the set (P15I-01: the resume procedure the pause file
documents does not actually resume).

## Method

1. Re-run F1–F5; halt on drift. Read every cited ledger entry whole.
2. The guard fix first (X1) with its scratch matrix; then the hook comment +
   timeout (X2) with the mandatory fresh-session firing proof; then the doc
   sweep (X3, X4) — re-measure every number at this block's own commit before
   writing it (a count copied from the ledger is the defect this block fixes).
3. Encoding discipline: docs/** reads and writes pass -Encoding utf8; the .ps1
   edit is ASCII-asserted; every edited file's line endings byte-counted.
4. Preflight; close.

## Halt conditions

- Any hook wiring SHAPE change (matcher structure, event nesting) — comment
  and timeout values only; DEF-24 is the cautionary tale.
- A doc "fix" that cannot be re-derived true at this block's commit.
- Two failed mechanical attempts at any step.
