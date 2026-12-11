# P15R-N — the terminal close-out: every disposition re-derived, and the finalization declaration

```yaml
block: P15R-N
lane: L4
dep: [P15R-A, P15R-B, P15R-C, P15R-D, P15R-E, P15R-F, P15R-G, P15R-H, P15R-I, P15R-J, P15R-K, P15R-L, P15R-M]
autonomy: attended        # the declaration is the operator's order resolving; they should see it land
model: opus-5
records: ["0122", "0121 D5", "0077 D2"]
read_set:
  docs/decisions/0122-the-phase-15-disposition-gate-a-fourteen-row-fix-wave-and-the-p14r-a-fork-answered.md: all
  docs/verification/review-p15/FINDINGS.md: [61, 200]      # the dispositions table
  PROGRESS.md: all
  MILESTONE_2_MASTER_OUTLINE.md: [45, 105]
write_set:
  - PROGRESS.md
  - docs/verification/evidence/v2-p15r-n-finalization.txt
forbidden:
  - backend/
  - contracts/
  - frontend/
  - scripts/
  - eval/
  - docs/decisions/
  - CHANGELOG.md
facts:
  - id: F1
    claim: "the dispositions table carries 72 fix-now rows (76 entries — four merged pairs share a row) mapped to rows P15R-A..P15R-M and P14R-A"
    at: 3ceda9f
    rederive: 'grep -c -e "| fix-now |" docs/verification/review-p15/FINDINGS.md'
  - id: F2
    claim: "the finalization declaration does not exist until a block derives it (P15-M brief, method step 8b; 0122 D1)"
    at: 3ceda9f
    rederive: 'grep -c -e "finalization declaration" docs/plans/v2/P15-M.md'
exit:
  - id: X1
    claim: "Re-derived, not asserted, with a command and output per line: every 15R row and P14R-A is done on the board with its proof pointer resolving; every fix-now entry in the dispositions table maps to a done row; every DEF disposition's register line reads as 0122 answered it (DEF-20 closed, DEF-60 closed-by-P15R-K, DEF-61/62 open registered); all 17 candidate bullets exist; the record-onlys are in 0122"
    proof: the per-item derivation transcript in the evidence
  - id: X2
    claim: "Preflight exits 0 on the final tree, run by this block, output captured"
    proof: the preflight tail and exit code in the evidence
  - id: X3
    claim: "The finalization declaration is derived and stated: the version stands reviewed and fixed — 12 review blocks, 131 findings, 76 fixed, 2 registered, 38 candidates, 15 record-only — apart from the operator's standing exclusions (deployment, non-local backup, deployment docs) and what 0122 accepted as record-only or candidate. Any 15R row that closed with a deviation is named in the declaration, or the declaration states there were none"
    proof: the declaration in the evidence, each of its numbers restated from the derivations above it
evidence: v2-p15r-n-finalization.txt
```

## What this block is

The fix wave's terminal row (`0122` D1): the block that turns "the fixes all
closed" from a claim into a derivation, and derives the finalization
declaration the operator's "finalizing the version" order resolves to. It
writes no fixes — an unexecuted disposition found here is a halt back to the
board, not work to absorb.

## Method

1. Re-run F1–F2; halt on drift. Confirm all thirteen dep rows done first-hand
   (board -Check plus a proof-pointer read per row).
2. Walk the dispositions table: fix-now → row done; DEF → register line;
   candidate → bullet exists; record-only → 0122 section. Every check is a
   command into the evidence.
3. Preflight (X2). Then write the declaration (X3) restating only numbers
   derived above it in the same file.
4. Close. The closure report states what, if anything, the declaration
   excludes beyond the standing exclusions.

## Halt conditions

- Any disposition not executed as answered — halt; the board is the fix, not
  this block's diff.
- Preflight non-green.
- Two failed mechanical attempts at any step.
