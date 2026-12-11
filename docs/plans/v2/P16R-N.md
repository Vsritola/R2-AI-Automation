# P16R-N — docs truing: the session procedure and the two top-level documents say what is true

```yaml
block: P16R-N
lane: L4                  # documentation only; serial
dep: [P16-M]
autonomy: ping
model: opus-5             # 0134 D5 point 2; prose
records: ["0161 D1", "0161 D18", "0161 D22", "0138 D2", "0129 D1", "0144 D12", "0134 D5", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400]         # the answered sheet; then P16M11-01, P16M11-02, P16M13-19 by id
  .claude/skills/run-block/SKILL.md: all                       # 227 lines. FOUR sentences are stale, not one: :23 (RC-2..RC-4 have nothing to govern), the mode-line paragraph :87-93, :100 (the unpushed count only grows) and :135 (nothing pushes). [60,110] reached only two of the four
  README.md: [1, 30]
  ROADMAP.md: [1, 40]
  backend/app/main.py: [150, 170]                              # the comment 0144 D12 quotes as 0138 D6
  docs/decisions/0138-p16-fs-gate-a-staged-folder-and-a-checklist-the-job-watches-the-target-come-up-the-deploy-record-has-an-address-and-opus-executes.md: [150, 165, 225, 242]   # D2 is at :225-242 and [1,60] held neither it nor D6 (:361); :150-165 carries the concurrency constants X3 needs
  docs/decisions/0129-the-pause-ends-a-push-costs-no-minutes-and-the-balance-could-not-be-read.md: [78, 95]   # D1: THE act that ended the 0095 pause, 2026-08-30. GITHUB_PAUSED.md deleted; RC-1 to RC-4 return to force; close-block.ps1 closes through PUSH again
  docs/decisions/0144-p16-gs-gate-a-run-executes-only-approved-cases-the-deploy-inventory-bounds-it-every-value-is-checked-before-the-first-write-and-opus-executes.md: [615, 630]   # where 0144 D12 quotes the main.py comment AS 0138 decision 6 -- the mis-citation X3 is about
write_set:
  - .claude/skills/run-block/SKILL.md
  - README.md
  - ROADMAP.md
  - backend/app/main.py
  - docs/verification/PENDING_CI_RECORDS.md   # header only; widened 2026-09-07, see the second carry-in
  - docs/verification/evidence/v2-p16r-n-docs-truing.txt
forbidden:
  - backend/app/sitl/
  - backend/app/routes/
  - backend/app/llm/
  - backend/app/verification/
  - backend/app/graph/
  - backend/app/parsers/
  - backend/tests/
  - contracts/
  - frontend/
  - scripts/
  - .github/
  - CLAUDE.md
  - docs/decisions/
facts:
  - id: F1
    claim: "run-block/SKILL.md still tells every session to expect LOCAL-ONLY while 0095 holds. THE PAUSE ENDED AT 0129 D1 ON 2026-08-30 (0129:4 dates it; :78 is *the pause ends; GITHUB_PAUSED.md is deleted*; :86-87 returns RC-1..RC-4 to force and close-block.ps1 to its PUSH path). 0138 D2 (2026-09-02, :225) only DECLINED to re-engage a pause that was already over -- *the closer keeps pushing; the local-only mode is not engaged*. The ledger entry P16M11-01 says 0138 D2 ended it and is wrong on that point; this row must not copy that sentence into the evidence (P16M11-01, corrected)"
    at: 64e5148
    rederive: 'grep -n -e "expect .LOCAL-ONLY. while .0095. holds" .claude/skills/run-block/SKILL.md'
  - id: F2
    claim: "README.md and ROADMAP.md call the release tag local; both tags are on origin since 0129 (P16M11-02)"
    at: 64e5148
    rederive: 'grep -n -e "a \*\*local\*\* tag until cloud pushes" README.md; grep -n -e "that tag is local" ROADMAP.md'
  - id: F3
    claim: "main.py carries a comment 0144 D12 quotes as 0138 decision 6; the comment cites 0138 where it paraphrases another record (P16M13-19)"
    at: 64e5148
    rederive: 'grep -n -e "0138 decision 6" backend/app/main.py'
  - id: F4
    claim: "PENDING_CI_RECORDS.md's HEADER carries the same defect as F1, in the same words: it still reads as suspended under 0095 and carries a **Reinstated** note for 0050 (:42) and NONE for 0129. Measured 2026-09-07 over lines 1-60: one Reinstated hit at :42, the live *Suspended again 2026-08-24* at :50, and ZERO hits for 0129. Not a review entry -- found at the f81e41b verdict push and dispositioned by the operator into this row. THE REDERIVE MUST STAY SCOPED TO LINES 1-60: the whole file matches 0129 fourteen times (the 0129 resume entry, and the f81e41b entry names the resumption explicitly), so an unscoped grep is falsified by the very records that prove the header wrong. It is an absence check -- capture the exit code, because 1 with empty output IS the finding"
    at: 3f58d70
    rederive: 'sed -n "1,60p" docs/verification/PENDING_CI_RECORDS.md | grep -n -e 0129'
exit:
  - id: X1
    claim: "ALL FOUR stale sentences in run-block/SKILL.md are trued, not one: :23 (*since then RC-2..RC-4 have nothing to govern*), the mode-line paragraph :87-93 (*expect LOCAL-ONLY while 0095 holds*), :100 (*the count only grows*) and :135 (*nothing pushes*). The close paragraph and the -WhatIf sentence describe the PUSH mode, with the history kept as history in ONE sentence and in the right order: 0019 paused, 0050 resumed (2026-08-17), 0095 re-paused (2026-08-24), **0129 D1 ended it (2026-08-30)**, 0138 D2 confirmed PUSH (2026-09-02). No sentence tells a session to expect LOCAL-ONLY"
    proof: a grep for 'expect .LOCAL-ONLY' exits 1 AND a grep over the file for `-e 0095 -e LOCAL-ONLY` returns only history-framed hits, each quoted before and after; the file's CR count taken before and after (`tr -cd '\r' | wc -c`) and recorded
  - id: X2
    claim: "README.md and ROADMAP.md say the tags are on origin (pushed at 0129, 2026-08-30) and neither calls a release tag local"
    proof: the two lines quoted before and after; git ls-remote --tags origin quoted beside them
  - id: X3
    claim: "The main.py comment (:157-167) cites the record it actually paraphrases. The target is NOT free-text: the READ-class reasoning it paraphrases is 0138 D6's own (`0138:444`, inside D6's span 361-502, *the task is READ class on generate's recorded reasoning*), and 0139:250-254 restates it as-applied, while the *two deploys can run at once ... recorded rather than prevented* half is 0144's (`:625`) quoting this very comment, and 0138's only concurrency text is its Context at `:158-159` (MAX_CONCURRENT_WRITE_JOBS = 1). So the comment's citation is not wholly wrong and the fix is to SPLIT it: the READ class to 0138 D6, the concurrency sentence to 0138's Context (or 0139), with 0144 D12's quoting of it named as the reason the mis-citation propagated. If no single record carries the whole paraphrase, say so in the evidence rather than inventing one"
    proof: the comment quoted before and after; each cited record's line grep'd and quoted beside it
  - id: X4
    claim: "PENDING_CI_RECORDS.md's header no longer reads as suspended. It gains a **Reinstated** note for `0129` D1 (2026-08-30) in the SAME form as the existing 0050 one at :42, placed after the 0095 paragraph. The 0019/0095 suspension paragraphs are NOT rewritten -- they are history, and this file's own convention is that a suspension's text is never touched; the 0050 note is the precedent for adding rather than editing. No entry below the header is altered, and the dating note at :56-60 is left as written"
    proof: "the header re-grep'd scoped to lines 1-60 and quoted -- `Reinstated` now hits twice (0050 and 0129) and `0129` no longer exits 1; `git diff --numstat` on the file shows insertions with ZERO deletions, which is the machine-checkable form of *added, not rewritten*; the file's CR count and BOM taken before and after (it is BOM-ful and LF-only, unlike every other file this row touches)"
evidence: v2-p16r-n-docs-truing.txt
```

## What this block is

The session procedure tells every session to expect a close mode that ended on **2026-08-30**
(`0129` D1); two top-level documents say the release tags are local when they have been on the
remote for over a week; the CI ledger's header says the same thing in the same words; one
comment's citation is split across records. An hour; no record; nothing safety-critical — but
`SKILL.md` is the file every session reads first, so a wrong sentence here is read by every
session until someone fixes it.

**Four documents, one defect.** F1 and F4 are the same error in two files: both still describe
`0095`'s pause as live, and the pause ended at `0129` D1 on **2026-08-30**. Fixing one and not
the other leaves a session free to read the other and reach the same wrong conclusion — which is
exactly how F1 survived, since the ledger header and `SKILL.md` corroborate each other.

## Method

1. Re-run F1–F4; halt on drift. **F4's grep must stay scoped to lines 1-60** — unscoped it
   matches fourteen times and reports the opposite of the truth. Read the three entries, **`0129` D1** and `0138` D2 — in that
   order, because `0129` D1 is the act and `0138` D2 only confirms it. **`P16M11-01`'s own
   sentence attributing the end of the pause to `0138` D2 is wrong; the correction is this
   row's and belongs in its evidence.**
2. X1, X2, X3, X4. `.claude/skills/run-block/SKILL.md` is the procedure every session reads:
   change only the sentences the entries name, and byte-count the file's endings before and
   after (`tr -cd '\r' | wc -c`). For X4, **append a Reinstated note; do not edit the 0095
   paragraph** — `git diff --numstat` on the ledger must show zero deletions. That file is
   BOM-ful and LF-only; append at byte level and re-check both, since it is the one file here
   whose byte form differs from the rest.
3. Preflight; close.

## Budget

`0161` D18. Estimate ~60k (`SKILL.md` whole is 227 lines and is read whole now, plus two record
ranges), **re-estimated ~72k** when F4/X4 were added 2026-09-07: the ledger is 3748 lines but only
its 60-line header is read or written, so the widening is small. Still the smallest row in the
wave. The board row's `~60k` is superseded by this line and should be trued when the row closes.

## Halt conditions

- Any sentence whose true form needs a decision record's wording changed (`docs/decisions/`
  is forbidden here; quote and leave).
- Two failed mechanical attempts; then *"recommend elevation to Fable 5"*.

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **The pause ended at `0129` D1, not `0138` D2.** `0129`'s header dates it **2026-08-30**; `:78` is
  *the pause ends; `GITHUB_PAUSED.md` is deleted*. `0138`'s header dates it 2026-09-02 and its D2
  (`:225`) is *the closer keeps pushing; the local-only mode is not engaged* — a decision NOT to
  re-engage something already over. The brief said 2026-09-02 in three places and inherited that
  from `P16M11-01`, which says it too. **The ledger entry is left as the review wrote it; the
  correction lives here and in this row's evidence**, so the review record is not rewritten after
  the fact.
- **Four stale sentences, not one.** `grep -n -e 0095 .claude/skills/run-block/SKILL.md` hits `:23`,
  `:87-90`, `:100`, `:135`; `grep -n -e LOCAL-ONLY` hits `:88`, `:91`, `:93`. F1's pattern
  (`expect .LOCAL-ONLY. while .0095. holds`) matches `:88` alone, so rewriting that one line would
  make X1's grep exit 1 while `:23`, `:100` and `:135` stayed false — a recorded pass over three
  surviving errors. The read_set is now the whole file.
- **`0138`'s D2 is at `:225` and D6 at `:361`**, so the old `[1, 60]` range held neither; lines 1-60
  are the header and the one-line summaries.
- **This very session read the stale sentence.** `run-block/SKILL.md:88` told it to expect
  `LOCAL-ONLY`, while `P16-M`'s own carry-in says to expect `PUSH`. That is the live cost of the
  defect, and it is why this row is worth an hour.
- **`docs/plans/v2/P16R-N.md` is tracked and LF-only (CR=0) before and after this edit.**

## Carried in from the `f81e41b` verdict push (2026-09-07, measured at `3f58d70`)

Not a review entry. Found while pushing `P16-M`'s held RC-4 verdict, put to the operator at that
session's close, and dispositioned **into this row** — *"Add it to P16R-N's write_set"*. The row's
entry count is unchanged: still `P16M11-01`/`-02` plus `P16M13-19` riding along. F4 and X4 are a
fourth document carrying an already-dispositioned defect, not a fourth finding.

- **The measurement, at `3f58d70`.** Over `PENDING_CI_RECORDS.md` lines 1-60: `Reinstated` hits
  **once**, at `:42`, for `0050`; the live *Suspended again 2026-08-24* paragraph sits at `:50`;
  `0129` hits **zero times, exit 1 with empty output**. So the header states a pause that ended
  eight days before this measurement, and the record that ended it is named nowhere in it.
- **Why it survived the review.** It is the same sentence as F1 in a second file, and the two
  corroborate each other — a session that doubts `SKILL.md` can check the ledger header and be
  told the same wrong thing. `P16-M`'s thirteen review rows read the ledger's *entries* (`P16M13`
  counted 118 of them and confirmed none were open) and never audited its header.
- **The trap X4's proof is built around.** `0129` appears **14 times in the whole file** — the
  `0129 resume push 1` entry and, as of this session, the `f81e41b verdict push` entry that names
  the resumption explicitly. An unscoped `grep -e 0129` therefore returns hits and reads as *"the
  header is fine"*. The records that prove the header wrong are the ones that falsify the naive
  check for it. Scope to lines 1-60 and capture the exit code.
- **Add, do not rewrite.** The `0019` and `0095` suspension paragraphs are history and this file's
  own convention protects them (*"This suspension does not touch any entry's content, historical or
  otherwise"*). The `0050` **Reinstated** note at `:42` is the precedent: the fix is a second note
  in that form. X4's zero-deletions check is what makes that machine-checkable rather than a
  promise.
- **Byte form differs from the rest of this row's write_set.** The ledger is **BOM-ful** and
  LF-only (3748 lines, CR=0 at `3f58d70`). Every other file here is BOM-free. Append at byte level
  and re-census; do not let an editor normalise the BOM away.
- **`0129` D1 is already in this row's `records` and `read_set`** (`:78-95`), so the widening adds
  no new reading — it is the same act F1 already turns on.
