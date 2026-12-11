# P16R-Z — the terminal close-out: every disposition re-derived, and the 4.0.0 finalization declaration

```yaml
block: P16R-Z
lane: PLAN
dep: [P16R-A, P16R-B, P16R-C, P16R-D, P16R-E, P16R-F, P16R-G, P16R-H, P16R-I, P16R-J, P16R-K, P16R-L, P16R-M, P16R-N, P16R-O]
autonomy: attended        # the declaration is the operator's order resolving; they should see it land (P15R-N's shape)
model: opus-5
records: ["0161", "0160 D5", "0122 D1", "0085 D2"]
read_set:
  docs/decisions/0161-p16-ms-gate-the-full-wave-the-cut-waits-on-it-and-sixteen-answers.md: all
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered dispositions section
  PROGRESS.md: [484, 508, 531, 562, 1860, 1861, 2053, 2115]   # the Phase 16R section with P16-L's row at :484; the Known-partial allowlist; the route-reader candidate at :1860; the thirty-one bullets 0161 D21 wrote. NOT `all`: the file is 618 kB, and nothing this row derives lives outside these four windows
  MILESTONE_2_MASTER_OUTLINE.md: [100, 105]                    # the THREE register lines this row re-derives: DEF-64 :100, DEF-67 :103, DEF-69 :105. [45,112] is 223 kB of register
  CLAUDE.md: [140, 175]                                        # the two sentences 0161 D10 wrote
write_set:
  - PROGRESS.md
  - docs/verification/evidence/v2-p16r-z-finalization.txt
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
    claim: "the answered dispositions table carries 82 fix-now rows in wave rows plus 4 executed at the gate, 5 DEF-nn, 56 candidate, 55 record-only (202)"
    at: 11171d4                # NOT 64e5148: the gate's own commit is what carries the answered sheet, and at 64e5148 these counts read 78/4/59/56
    rederive: 'sed -n 71,400p docs/verification/review-p16/FINDINGS.md > /tmp/p16r-z-sheet.txt; grep -c -e "| fix-now |" /tmp/p16r-z-sheet.txt; grep -c -e "| fix-now(gate) |" /tmp/p16r-z-sheet.txt; grep -c -e "| candidate |" /tmp/p16r-z-sheet.txt; grep -c -e "| record-only |" /tmp/p16r-z-sheet.txt; grep -c -e "| DEF-64 | " -e "| DEF-67 | " /tmp/p16r-z-sheet.txt'   # expect 82, 4, 56, 55, 5. The fifth command derives the DEF figure the claim asserts; a bare '| DEF-6' returns 12 because the wave table and the note column mention DEF-6x too
  - id: F2
    claim: "the board carries sixteen P16R rows and P16-L waits on P16R-Z"
    at: 11171d4                # NOT 64e5148: at that SHA both commands answer 0 with exit 1, because the board rows are the gate's own edit
    rederive: 'grep -c -e "^- \[.\] P16R-" PROGRESS.md; grep -c -e "dep:P16-K,P16-M,P16-R1,P16-R2,P16R-Z" PROGRESS.md'
  - id: F3
    claim: "no Phase 16R evidence file carries a finalization declaration: it does not exist until this block derives it (P16-M brief exit X1 line 69, and method step 8, which splits the phrase across two lines so a one-line grep never counts it; 0161 D1)"
    at: 64e5148              # stable here: P16-M.md and the evidence directory are unmodified by the gate
    rederive: 'grep -c -e "finalization declaration" docs/plans/v2/P16-M.md; grep -l -e "finalization declaration" docs/verification/evidence/*.txt | grep -c -e "v2-p16r-"'   # expect 1 (the exit criterion) and 0. The second pattern needs the trailing hyphen: v2-p16r1-*.txt and v2-p16r2-*.txt are P16-R1/R2 and would match a bare p16r
exit:
  - id: X1
    claim: "Re-derived, not asserted, with a command and output per line: every P16R row is done on the board with its proof pointer resolving to an evidence file carrying its SHA; **the 82 fix-now entries whose `where` names a P16R row map to a done row, and the 4 fix-now(gate) entries -- whose `where` reads gate-board or gate-claude, not a board row -- map to P16-M being done, with the CLAUDE.md sentences and the board edits shown present**; every DEF disposition's register line reads as 0161 answered it (DEF-64 closed by P16R-M, DEF-67 closed by P16R-D, DEF-69 closed by P16R-C); all thirty-one candidate bullets 0161 D21 wrote exist; the record-onlys are in 0161 D23; CLAUDE.md carries the two 0161 D10 sentences"
    proof: the per-item derivation transcript in the evidence
  - id: X2
    claim: "Preflight exits 0 on the final tree, run by this block, output captured"
    proof: the preflight tail and exit code in the evidence
  - id: X3
    claim: "The finalization declaration is derived and stated: the version stands reviewed and fixed -- 13 review rows, 202 findings, 86 fixed, 5 registered (three closed by the wave), 56 candidates, 55 record-only -- apart from the operator's standing exclusions (deployment, non-local backup, deployment docs; 0160 D1) and what 0161 accepted as record-only or candidate. Any P16R row that closed with a deviation, and any row P16R-L halted on (the installed tool's flags), is named in the declaration, or the declaration states there were none. P16-L's dep is untouched by this row: it already names P16R-Z"
    proof: the declaration in the evidence, each of its numbers restated from the derivations above it
evidence: v2-p16r-z-finalization.txt
```

## What this block is

The fix wave's terminal row (`0161` D1; `P15R-N`'s shape): the block that turns "the fixes all
closed" from a claim into a derivation, and derives the finalization declaration the operator's
answer 2 (*the whole wave*) resolves to. It writes no fixes; an unexecuted disposition found
here is a halt back to the board, not work to absorb.

## Method

1. Re-run F1–F3; halt on drift. Confirm all fifteen dep rows done first-hand (board `-Check`
   plus a proof-pointer read per row).
2. Walk the answered table: fix-now -> row done; DEF -> register line; candidate -> bullet;
   record-only -> `0161` D23. Every line a command and its output.
3. Preflight on the final tree (X2). Derive the declaration (X3). Close.

## Budget

`0161` D18. Estimate ~120k (reading ~30k: record `0161` whole, the answered section
(`FINDINGS.md` [71,400] = 46,944 B), the four `PROGRESS.md` windows (15,495 + 2,064 + 11,616 B),
the three register lines (19,551 B) and `CLAUDE.md` [140,175] (2,234 B) — about 98 kB before the
record, against the 890 kB the read_set asked for when it said `PROGRESS.md: all`). Inside the
band, and now honestly so.

## Halt conditions

- Any dep row not `done`, any proof pointer that does not resolve, any disposition whose
  executed form differs from the answer (halt and name it; do not absorb).
- Two failed mechanical attempts; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **F1 and F2 could not have passed at `64e5148`.** At that SHA the sheet reads 78/4/59/56 and the
  board carries zero `P16R-` rows — the answered sheet and the Phase 16R section are the gate's own
  edit. Both facts are now pinned at **`11171d4`**, the gate half's work commit, where
  `git show 11171d4:...` gives **82 / 4 / 56 / 55** and **16 / 1**, identical to the live tree after
  this session's brief-fix board edits. `precheck` materialises `at` in a worktree and calls any
  difference DRIFT, so a `64e5148` pin would have halted this row at method step 1.
- **The read_set asked for 890 kB.** `PROGRESS.md` alone is **618,094 bytes** and
  `MILESTONE_2_MASTER_OUTLINE.md [45,112]` is **222,816** — roughly 180-220k tokens of reading
  against a stated ~48k, which would have put the row past `0161` D18's 300k ceiling for prose
  nothing in the exits needs. The four windows that hold everything the exits derive total 29 kB.
- **The `0161` slug is load-bearing and unchecked.** `read_set` names
  `docs/decisions/0161-p16-ms-gate-the-full-wave-the-cut-waits-on-it-and-sixteen-answers.md` and
  `brief_check validate` never resolves a `read_set` path against disk — it printed VALID with the
  file absent. When `0161` is written, `ls docs/decisions/0161-*` must print exactly that name.
- **`v2-p16r1-stale-excerpts.txt` and `v2-p16r2-seed-cap.txt` already exist** under
  `docs/verification/evidence/`, so F3's absence pattern needs the trailing hyphen (`v2-p16r-`) or
  it matches `P16-R1`/`P16-R2` and answers the wrong question.
- **`docs/plans/v2/P16R-Z.md` is tracked and LF-only (CR=0) before and after this edit.**
