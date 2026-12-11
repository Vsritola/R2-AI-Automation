# TE-S2 — `MEMORY.md` consolidation, hub-first, with no gate in front of it: a dated copy proven restorable on the live path, frozen checkers so no fact leaves the directory unseen, and S2's own burn-in handed to `TE-S3`

```yaml
block: TE-S2
lane: L4                  # one PROGRESS.md edit plus the evidence file. The row's real work is OUTSIDE the repository (the user-scope memory directory), so git status says nothing about it either way. Lane L1 is not entered and frontend/** is untouched (0166 D13)
dep: [TE-SYN]
autonomy: attended
model: opus-5             # 0080 D5's default, set by 0166 D13; the row text says the same. Check the session model FIRST and record it. A halt after two exhausted fix attempts carries "recommend elevation to Fable 5" (0134 D5 point 4). HELPERS: the question is the operator's and is never assumed; the put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0174)
records: ["0166 D2", "0166 D11", "0166 D12", "0166 D13", "0166 SO-2", "0166 SO-3", "0173 D3", "0173 D5", "0174 D3", "0085 D2", "0085 D3", "0080 D1", "0080 D2", "0080 D5", "0060", "0020 D6", "0020 D7", "0161 D18"]
read_set:
  PROGRESS.md: [507, 515, 516]                                       # the Phase TE header, this row, and TE-S3's row (X8 appends to it)
  docs/decisions/0166-the-token-economy-gate-nine-answers-ten-stages-ordered-by-risk-and-burn-in-spent-only-where-quality-can-degrade.md: [95, 271, 308, 414]   # D2 the burn-in table (S2: 2 blocks), D11 the block unit and the own-block rule, D13 routing, the standing obligations
  docs/decisions/0173-te-s1r-an-s1-rollback-is-one-edit-back-to-the-pre-s1-file-proven-as-a-measured-difference-and-no-skill-list-change-returns-until-te-syn-clears-it.md: [147]   # D3: no skill-list change; this row makes none
  docs/decisions/0174-te-syn-a-known-trap-becomes-a-rule-where-every-session-sees-it-one-f-string-bullet-in-claude-md-and-0173-decision-3-stays-uncleared.md: [72]   # D3: nothing is cleared; the f-string rule is in CLAUDE.md
  docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md: [235]     # 6: the S2 rollback row
  docs/verification/evidence/v2-te-s2-memory-consolidation.txt: [1]  # the halted execution's gate record at 38084db. READ-ONLY, never overwritten (F10)
  docs/plans/token-economy/te-s2/te_s2_census.py: all
  docs/plans/token-economy/te-s2/te_s2_preserve.py: all
  docs/plans/token-economy/te-s2/te_s2_drill.py: all
write_set:
  - PROGRESS.md             # the proof pointer set BEFORE the close (F8), the TE-S3 note (X8), and a blocked status on a halt. Already on brief_check's standing allowlist (F7); named because brief_check refuses an empty write_set
forbidden:
  - .claude/                # settings.json above all: 0173 D3 and 0174 D3 -- no skill-list change of any kind (X11)
  - CLAUDE.md               # the f-string rule lives there now (TE-SYN); this row reads it and never edits it
  - scripts/                # every control this row reads
  - docs/plans/token-economy/te-s2/   # the four checkers are frozen at authoring so they cannot be tuned to the answer (0166 D4's principle); a checker that needs a fix is a halt. te_s2_gate.py is NOT run by this row and stays frozen for TE-S3 (X8)
  - docs/verification/evidence/v2-te-s2-memory-consolidation.txt   # the gate's record (38084db), cited by 0173 and by this row's text; this row's evidence has its own name (F10)
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - docs/plans/token-economy/TE-S0.md
  - docs/plans/token-economy/TE-S1.md
  - docs/plans/token-economy/TE-S1R.md
  - docs/plans/token-economy/TE-SYN.md
  - docs/plans/token-economy/audit/
  - docs/decisions/         # 0166 covers this row; it takes no record (0166 D13)
  - docs/plans/v2/
  - MILESTONE_2_MASTER_OUTLINE.md
  - backend/
  - frontend/
  - contracts/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists (exit 1), so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row. The tree at authoring is ahead 1 on 79d03e0 (the RC-4 verdict of the 081f773 verdict push, origin/main at 2c6347d) and becomes ahead 2 with this brief's commit; this row's close pushes BOTH. Do NOT push 79d03e0 alone -- ahead-1 is the designed resting state, not a debt"
    at: 79d03e0
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?'
  - id: F2
    claim: "the board: TE-SYN is done (proof ev:v2-te-syn-fstring-rule.txt@81d3dd7), this row depends on TE-SYN, and TE-S3 depends on this row -- so nothing else on main runs before this row, and S2's own 2-block window (F11) opens only after it closes. The status field is deliberately not printed: this row was blocked at 79d03e0 and is todo from this brief's commit"
    at: 79d03e0
    rederive: 'grep -n -e "^- \[x\] TE-SYN | done" -e "TE-S2 | [a-z]* | L4 | dep:TE-SYN" -e "TE-S3 | [a-z]* | L4 | dep:TE-S2" PROGRESS.md | cut -d"|" -f1,3,4'
  - id: F3
    claim: "the two user-scope f-string notes exist side by side in the memory directory (python-311-f-string-cannot-hold-a-backslash-in-its-expression.md and python-311-refuses-a-backslash-inside-an-fstring-expression.md), and CLAUDE.md line 294 opens the bullet TE-SYN inserted (The venv is Python 3.11: an f-string may not hold a backslash ...). TE-SYN's sentence on this row says the re-authored brief may treat the two notes as covered by CLAUDE.md: they are the one MERGE pair this brief expects (X4). NOT load-bearing -- the memory directory is live and outside the repository, so a drift here is recorded, not halted on"
    at: 79d03e0
    rederive: 'ls ~/.claude/projects/C--Users-maddv-Projects-R2-AI/memory | grep -e python-311; sed -n 294p CLAUDE.md | cut -c1-60'
  - id: F4
    claim: ".claude/settings.json at HEAD is f85ca95^'s blob (sha256 cbefa96c86f9...), carries no skillOverrides key (None), and user-scope settings carry none either (exit 1): 0173 D3's default is in force and 0174 D3 left it so. This row's forbidden .claude/ keeps it that way (X11)"
    at: 79d03e0
    rederive: 'git show HEAD:.claude/settings.json | sha256sum | cut -c1-16; python -c ''import json;print(json.load(open(".claude/settings.json",encoding="utf-8")).get("skillOverrides"))''; grep -n -e skillOverrides ~/.claude/settings.json; echo exit=$?'
  - id: F5
    claim: "the memory directory at authoring: 279 topic files, 134 index entries, 0 missing targets, 145 unindexed, MEMORY.md 18,519 bytes over 136 lines (est. ~7.2k tokens at 0166 C9's 0.387 tok/char -- an ESTIMATE, never a measurement, 0166 SO-2). Counts move with every session's memory write, this session's included; the load-bearing part is 0 missing. X3's census of the dated copy is the before of record, not these numbers"
    at: 79d03e0
    rederive: 'python -c ''import os,re;D=os.path.expanduser("~/.claude/projects/C--Users-maddv-Projects-R2-AI/memory");T=[f for f in os.listdir(D) if f!="MEMORY.md"];I=re.findall(r"(?m)^- \[[^\]]*\]\(([^)]+)\)",open(D+"/MEMORY.md",encoding="utf-8").read());print("topics",len(T),"index",len(I),"missing",sum(1 for t in I if not os.path.isfile(D+"/"+t)),"unindexed",len(set(T)-set(I)),"MEMORY.md bytes",os.path.getsize(D+"/MEMORY.md"))'''
  - id: F6
    claim: "the memory directory is under NO git repository (exit 128), so git status can never see it and the dated copy is the only rollback there is; the backup parent C:/Users/maddv/R2-AI-Backups exists (it holds the operator's repo bundles and TE-S1R's capture backup), and the longest memory filename is 91 characters, so <parent>/te-s2-memory-YYYYMMDD/drill-restored/<file> stays far under MAX_PATH -- unlike a copy under the scratchpad's long path"
    at: 79d03e0
    rederive: 'git -C ~/.claude/projects/C--Users-maddv-Projects-R2-AI/memory rev-parse --git-dir 2>&1; echo exit=$?; ls -d ~/R2-AI-Backups; python -c ''import os;print("longest memory filename",max(len(f) for f in os.listdir(os.path.expanduser("~/.claude/projects/C--Users-maddv-Projects-R2-AI/memory"))))'''
  - id: F7
    claim: "brief_check.py's STANDING_ALLOWLIST covers PROGRESS.md, PENDING_CI_RECORDS.md and docs/verification/evidence/*, and staged-check also allows the block's own brief; forbidden is tested BEFORE write_set, so no path may sit in both lists -- and the exact forbidden path docs/verification/evidence/v2-te-s2-memory-consolidation.txt refuses that one file even though the allowlist glob would admit it"
    at: 79d03e0
    rederive: 'sed -n "51,56p;563p" scripts/tools/brief_check.py'
  - id: F8
    claim: "close-block.ps1 takes the evidence filename from the proof:ev: field ALREADY on the row and falls back to a close transcript when it is proof:- -- so the row's proof pointer is set in a commit BEFORE the close (TE-S1 hit this and needed a repair commit; TE-SYN set it in its pointer commit)"
    at: 79d03e0
    rederive: 'sed -n "304,312p" scripts/close-block.lib.ps1'
  - id: F9
    claim: "preflight Gate 9's frozen C# test RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping fails at random under a whole-suite run -- 2 of 12 whole-suite runs at P16-L, 0 of 10 run alone -- and the PROGRESS.md candidate bullet recording it is LIVE and unowned (count 1). It did not fire on TE-SYN's close or on the two verdict pushes since"
    at: 79d03e0
    rederive: 'grep -c -e "still fails at random under a whole-suite run" PROGRESS.md'
  - id: F10
    claim: "the halted execution's gate record docs/verification/evidence/v2-te-s2-memory-consolidation.txt EXISTS (count 1; the Revert at 38084db, cited by 0173 and by this row's text) and this row's evidence file v2-te-s2-hub-first-index.txt does NOT (count 0, exit 1). Two names, so the gate record is never overwritten by close-block's append-or-create"
    at: 79d03e0
    rederive: 'ls docs/verification/evidence | grep -c -e "^v2-te-s2-memory-consolidation.txt$"; ls docs/verification/evidence | grep -c -e "^v2-te-s2-hub-first-index.txt$"; echo exit=$?'
  - id: F11
    claim: "0166 D2's table gives S2 a burn-in of 2 blocks (line 105), and D11 restates that a stage's own block does not count. S2's OWN gate therefore still exists and TE-S3 runs it (X8); only TE-S1's gate, which used to sit in front of this row, is gone (0173 D5: that window is spent)"
    at: 79d03e0
    rederive: 'grep -n -e "^| S2 " docs/decisions/0166-*.md; grep -n -e "own block does not count" docs/decisions/0166-*.md | cut -c1-80'
  - id: F12
    claim: "the four checkers under te-s2/ are the blobs b8a9a38 froze (census 19dd123367d415a6, preserve 294bd7f1b0d9d8d8, drill c125efe4ee5a5218, gate 94d8d310e93f833c; no later commit touched the directory). This row runs census, preserve and drill; te_s2_gate.py is the frozen luck test for S2's own gate and is NOT run here"
    at: 79d03e0
    rederive: 'for f in te_s2_census.py te_s2_preserve.py te_s2_drill.py te_s2_gate.py; do echo "$f $(git show HEAD:docs/plans/token-economy/te-s2/$f | sha256sum | cut -c1-16)"; done; git log --oneline -1 -- docs/plans/token-economy/te-s2/ | cut -c1-7'
  - id: F13
    claim: "0174 D3's heading says nothing is cleared (line 72), and 0173 D3's rule (from line 177) forbids any skill-list change until a future operator-approved row shows a cause and a normal rate. This row proposes none and cites both, as 0173 SO-1 requires of any brief that could touch the list"
    at: 79d03e0
    rederive: 'grep -n -o -e "nothing is cleared" docs/decisions/0174-*.md | head -1; sed -n "177,180p" docs/decisions/0173-*.md | cut -c1-90'
exit:
  - id: X1
    claim: "the session model is checked and recorded BEFORE anything else, and the helper line is written from the latest record's ordinal; precheck.py is captured at session open, before any edit, and every fact's output is read against its claim (F3 and F5 drift is recorded, not halted on); git status -sb and git log --oneline origin/main..HEAD are captured verbatim"
    proof: "the model id, the helper line, precheck's summary line with each fact's OK/DRIFT and any DRIFT explained or halted on, and the two git outputs"
  - id: X2
    claim: "the rollback exists BEFORE any memory edit: BK=C:/Users/maddv/R2-AI-Backups/te-s2-memory-<UTC YYYYMMDD> did not exist beforehand, the whole directory is copied to BK/pre, diff -r against the live directory exits 0, and sorted SHA-256 manifests of both are identical. Every digest here is of an UNTRACKED, out-of-repo artifact and is labelled so (0060)"
    proof: "the absence check's exit code, diff -r's exit code, cmp of the two manifests with its exit code, and the manifest's own SHA-256 taken over stdin"
  - id: X3
    claim: "the before of record is te_s2_census.py over BK/pre (not the live directory), and te_s2_drill.py is run over BK/pre with every case caught -- 12 of 12, or 11 of 11 with case J reported SKIPPED if no indexed leaf lacks an inbound link"
    proof: "the census's summary lines (every line not beginning UNINDEXED) and the DRILL-RESULT line"
  - id: X4
    claim: "the consolidation is HUB-FIRST, as the operator answered: every base index entry gets a disposition under 'The consolidation rules' below, recorded in BK/dispositions.json (written with the Write tool, never a heredoc), and applied. No file leaves the directory except a MERGE donor, which is MOVED to BK/merged/, never deleted. The two f-string notes (F3) are dispositioned by the same rules -- MERGE if one body already holds the other's facts, DEMOTE under a hub otherwise -- and the evidence says which and why. No memory body text and no index hook text enters the evidence -- filenames, dispositions and counts only, because the evidence is pushed and memory is not repository content"
    proof: "a table of every changed index entry: filename, disposition, hub or merge target; the count per disposition; the f-string pair's line; dispositions.json's SHA-256 (untracked)"
  - id: X5
    claim: "the ceiling in the operator's option is binding: the consolidated MEMORY.md is at most 50 lines and 5,500 bytes (the option said 'roughly 45 lines / ~5 KB'). Over either, the session STOPS before the proofs and puts it to the operator with the entries that push it over and the rule that kept each -- never a silent overrun"
    proof: "census-post's MEMORY_md line, and either the sentence that it is inside both bounds or the question and answer"
  - id: X6
    claim: "the pre-merge proof, by commands: (a) every index line resolves -- index_missing_targets 0, index_duplicate_targets 0, index_nonentry_lines 1 (the header); (b) every topic file is indexed or deliberately unindexed -- orphans 0, and every unindexed file is NAMED with the indexed file that reaches it (census UNINDEXED lines); (c) every [[link]] target is listed -- comm -13 of the pre and post DANGLING target sets is empty, so no new dangling link exists and each surviving one is named; (d) no fact lost -- te_s2_preserve.py PASS, and for every changed file the count of removed body lines, each non-zero count justified by its disposition's fix"
    proof: "each command with its output and exit code; the UNINDEXED and DANGLING lines are names and may be long -- they go in whole"
  - id: X7
    claim: "restoring the dated copy byte-matches it, proven ON THE LIVE PATH with renames only (no rm anywhere): the consolidated directory is manifested and moved to BK/post, BK/pre is copied into the live path and diff -r against BK/pre exits 0, the restored copy is moved to BK/drill-restored, BK/post is moved back, and a fresh manifest of the live path is identical to the consolidated one. All memory writes by this session happen BEFORE this drill"
    proof: "every step's exit code in order, the restore diff's exit code, and the final cmp's exit code"
  - id: X8
    claim: "S2's own 2-block burn-in gate (F11) is written where it can be found, because TE-S3's brief does not exist (0085 D3) and no record assigns it: TE-S3's row gains a note that its session runs S2's gate before shipping; that the luck test the operator answered at TE-S2's first authoring (too high for luck = chance below 0.05/12 against TE-S0's frozen baseline, Hold extends once, then Proceed or Revert) is the precedent its brief must adopt or re-put, with te_s2_gate.py as its frozen form; that a Revert there is the rollback command below; and that BK/pre is S2's only rollback, kept until that gate returns Proceed"
    proof: "the PROGRESS.md append quoted, and board.ps1 -Check passing after"
  - id: X9
    claim: "the staged set is asserted by DERIVATION and holds nothing but PROGRESS.md and docs/verification/evidence/v2-te-s2-hub-first-index.txt (plus the ledger close-block writes); the memory directory and BK are outside the repository and invisible to git by construction, which the evidence states rather than implying git proved it; brief_check.py staged-check prints PASS"
    proof: "git status --porcelain and git diff --cached --name-only verbatim, and the staged-check PASS line"
  - id: X10
    claim: "the close follows the working shape: proof pointer proof:ev:v2-te-s2-hub-first-index.txt set in a commit before the close (F8); close-block.ps1 -WhatIf reports PUSH; the close runs detached from Bash with an OS-level redirect to a file and a close-exit marker; it pushes EVERY local commit (79d03e0, this brief's commit, the pointer commit); RC-2's one watch is the script's own; RC-4's terminal state is ahead 1. A red preflight Gate 9 on F9's test is NOT this row's failure and is NEVER re-run blind: the test is run alone ten times, detached, the pass count recorded, and the result put to the operator. Any other gate failure takes the ordinary two-fix budget"
    proof: "the -WhatIf mode line, the close's exit code and stanza, git ls-remote origin refs/heads/main against the pushed SHA, git status -sb; and, only if Gate 9 went red, the ten-run count and the operator's answer"
  - id: X11
    claim: "no skill-list change and no CLAUDE.md edit: .claude/ and CLAUDE.md are forbidden, 0173 D3 and 0174 D3 are cited, and the evidence states that settings.json is still F4's blob at close. Every throwaway script this row writes -- the manifest helpers, the disposition applier, the assembler -- is written with the Write tool and compiled with .venv/Scripts/python.exe -m py_compile BEFORE it runs (CLAUDE.md's f-string bullet, the very trap that halted this row's first execution), with each compile exit captured"
    proof: "F4's rederive re-run at close, and the list of scripts with their py_compile exit codes"
evidence: v2-te-s2-hub-first-index.txt
```

## What this row is for

Stage 2 of `0166`'s ten, **re-authored 2026-09-15 without the gate that used to sit in front
of it.** The first brief (`b8a9a38`) made this row run `TE-S1`'s 2-block burn-in gate before
consolidating; that gate returned **Revert** on one number at `38084db`, `TE-S1R` rolled `TE-S1`
back (`0173`), `TE-SYN` put the f-string rule into `CLAUDE.md` (`0174`), and the operator ruled
that this brief is re-authored **without** the gate. Its record stays where it is
(`v2-te-s2-memory-consolidation.txt`, F10) and is not this row's evidence.

What is left is the stage itself: **consolidate the user-scope memory index, hub-first.** By
estimate that index costs ~7.2k tokens every session (`0166` C9's rate, F5) — an estimate. This
is the only token-economy stage whose change lives outside git, so its rollback is a copy proven
by hand, not a revert.

**No repository file changes the product or a control.** The repo diff is `PROGRESS.md` and the
evidence.

## The three answers this brief is built on (operator, 2026-09-15, at the first authoring)

Each was put as a plain-language question and answered with the recommended option. **They are
not re-put.** What changed is what each one has left to bind:

| Question | Answer | Standing now |
|---|---|---|
| How aggressive is the consolidation? | **Hub-first index**: fix stale lines, merge true duplicates, index only hubs, working rules and live project state; leaf lessons leave the index but stay as files under a hub. **Roughly 45 lines / ~5 KB.** | **Binds this row** — X4, X5, the rules below |
| When is a number "too high" at the gate? | **Too high for luck**: chance below 0.05/12 from the baseline rate (one-sided exact Poisson, the scanner's own function). None → Proceed; any → Hold, extend **once** to four blocks → Proceed or Revert. | `TE-S1`'s gate no longer exists. The answer stands as **the precedent for S2's OWN gate**, which `TE-S3` runs (F11, X8); `te_s2_gate.py` is its frozen form and is not run here |
| How is "parity suite clean" proven? | **Settings + hooks**: no commit touched `.claude/settings.json` since TE-S1, and both hook logs kept gaining lines. No fresh parity run. | **No object left.** It described `TE-S1`'s parity; `settings.json` is the pre-S1 blob (F4). Recorded as spent, not re-decided |

Numbers written into an option the operator chose are binding. That is why X5 turns "roughly 45
lines / ~5 KB" into a **stop-and-ask above 50 lines or 5,500 bytes**: the answer did not
authorise a larger index, and a larger one is never a silent overrun.

## What the gate's removal leaves, stated so nothing is re-derived later

- **The Revert is on the record and stays there.** `38084db`'s evidence holds the W2 and W4 scans
  and the six `SyntaxError` hits; `0173` cites it; this row's text quotes its numbers. That file is
  `forbidden` here and `close-block` never touches it because this row's evidence has its own name.
- **The `SyntaxError`s were the f-string trap, and the rule is now in `CLAUDE.md`** (`0174`
  D1). This row applies it to itself: X11 compiles every throwaway script under the venv before it
  runs. That is the only thing this row does about the rise; `0173` D3 stays uncleared (F13) and
  this row makes no skill-list change.
- **S2's own burn-in is not gone.** `0166` D2 gives it 2 blocks and `TE-S3` runs it (X8). Only the
  window that used to gate *entry* to this row is spent (`0173` D5).

## The consolidation rules — hub-first

These determine every disposition. `te_s2_preserve.py` enforces the parts a machine can check.

- **KEEP-HUB.** The existing hubs (the index lines that say *hub*): `phase-16-review-closes`,
  `close-block-and-stop-guard-mechanics`, `evidence-assembly-traps`,
  `brief-authoring-and-precheck-traps`, `grep-and-absence-check-traps`, `shell-and-ps51-traps`,
  `line-endings-and-git-traps`, `installer-and-product-driving-notes`. Plus any hub this row
  creates (`NEW`). A new hub exists only to host demoted leaves that no existing hub fits, for
  example the many pin, mutation and fixture lessons. It is one file per theme, holding
  `- [[name]] <hook>` lines.
- **KEEP-RULE.** A memory that governs **how a session works with the operator or behaves in
  every block**: asking, routing, pausing, helper use, reading a gate answer, reporting.
  `feedback-operator-works-solo` and `numbers-in-a-gate-option-become-binding` are rules. **A trap
  about a tool, a test, a pin, a file format, a shell or the product is not a rule, whatever its
  frontmatter `type` says.** Most index entries typed `feedback` are traps. When a case is
  genuinely borderline, KEEP-RULE is the safe direction, and it counts against X5.
- **KEEP-LIVE.** A `project` memory that carries an **open** obligation or the **current** state
  of an open line of work. Each one is checked against a command whose output is in the
  evidence: `git status -sb`, the board row, `git ls-remote`. If the state has moved, the text is
  fixed (`fix` in the disposition) or the entry is DEMOTEd. Index lines that already say
  *consumed* or *history only* are not live by their own words.
- **DEMOTE.** Everything else. The entry leaves `MEMORY.md`, and a KEEP-HUB or NEW hub gains
  `- [[its-name]] <the removed hook's title and text>`. Carrying the hook text is what makes the
  token check pass: every backticked span, number and ALL-CAPS token of the removed line must
  survive in the file or its hub.
- **MERGE.** Only for a **true duplicate**. Every body line of the donor must already appear in
  the target (or be added to it first, as a `fix`), every `[[donor]]` link is repointed, and the
  donor **moves** to `BK/merged/`. **The one pair this brief expects is the two f-string notes**
  (F3): same trap, same fix, and `CLAUDE.md` now carries the rule they both state. If their bodies
  are not a containment, DEMOTE both under a hub instead, and say so.
- **Dangling links** may be repointed only when the intended target is unambiguous: it differs
  by a `feedback-` prefix or a `.md` suffix. That is never required, and a repoint must not
  create a new dangling link (X6(c)).
- **Body edits are limited to** hub link lines, KEEP-LIVE `fix` text, MERGE target additions,
  and link repoints. The removed-body-line count per changed file (X6(d)) is how that is shown.
- **Names and filenames do not change.** Links resolve by frontmatter `name`, and two files
  already differ from their stems (`feedback_missing_brief.md`,
  `grep-dash-L-exits-zero-on-an-empty-result.md`). Renaming either breaks links silently.
- **The session's own memory writes**, such as updating the token-economy memory with this
  row's outcome, obey these rules, appear in `dispositions.json`, and happen **before** X6's
  census and X7's drill.

**What no rule permits:** deleting any file; removing a fact that exists nowhere else; editing a
memory in `BK/pre`; quoting memory text into the evidence.

**A known limit, stated rather than fixed:** the harness tells every session to add one index
line per memory, so a hub-first index regrows unless new lessons land under hubs. This row does
not add a rule to counter that, because nobody asked for one. S2's own burn-in (X8) is where
regrowth can first be seen.

## The rollback, as commands

```bash
MEM=/c/Users/maddv/.claude/projects/C--Users-maddv-Projects-R2-AI/memory
BK=/c/Users/maddv/R2-AI-Backups/te-s2-memory-$(date -u +%Y%m%d)
test -e "$BK"; echo "bk_exists_exit=$? (1 = absent, required)"
mkdir -p "$BK" && cp -a "$MEM" "$BK/pre"; echo "copy_exit=$?"
diff -r "$MEM" "$BK/pre"; echo "diff_exit=$? (0 = identical)"
(cd "$MEM" && find . -type f | sort | xargs sha256sum) > "$BK/manifest-live-pre.txt"
(cd "$BK/pre" && find . -type f | sort | xargs sha256sum) > "$BK/manifest-copy-pre.txt"
cmp "$BK/manifest-live-pre.txt" "$BK/manifest-copy-pre.txt"; echo "cmp_exit=$?"
sha256sum < "$BK/manifest-copy-pre.txt"
```

**The restore drill (X7), after every memory write this session makes.** It uses renames only,
and every step's exit code is captured:

```bash
(cd "$MEM" && find . -type f | sort | xargs sha256sum) > "$BK/manifest-post.txt"
mv "$MEM" "$BK/post"; echo "mv_out_exit=$?"
cp -a "$BK/pre" "$MEM"; echo "restore_copy_exit=$?"
diff -r "$MEM" "$BK/pre"; echo "restore_diff_exit=$? (0 = the restore byte-matches the dated copy)"
mv "$MEM" "$BK/drill-restored"; echo "mv_aside_exit=$?"
mv "$BK/post" "$MEM"; echo "mv_back_exit=$?"
(cd "$MEM" && find . -type f | sort | xargs sha256sum) | cmp - "$BK/manifest-post.txt"; echo "reinstated_cmp_exit=$?"
```

**If any `mv` fails, stop.** Print which of `$MEM`, `$BK/post` and `$BK/drill-restored` exist,
and put the state to the operator. Improvising a recovery on a directory with no git history is
the one unrecoverable mistake available here. `BK/drill-restored` is a duplicate of `BK/pre`;
the operator may delete it, and this row never does.

**The rollback itself**, for `TE-S3`'s gate or the operator:

```bash
mv "$MEM" "$BK/reverted-$(date -u +%Y%m%dT%H%M%SZ)" && cp -a "$BK/pre" "$MEM" && diff -r "$MEM" "$BK/pre"
```

## The proofs, as commands (X3, X6)

Run everything from the repo root, with `T=docs/plans/token-economy/te-s2` and
`PY=./.venv/Scripts/python.exe`. Compile any script of this row's own under `$PY -m py_compile`
first (X11); the four frozen checkers were compiled and run at their authoring.

```bash
$PY $T/te_s2_census.py "$BK/pre" > "$BK/census-pre.txt"; echo "exit=$?"
$PY $T/te_s2_drill.py "$BK/pre" "$SCRATCH/te-s2-drill" $T | tail -1
# ... dispositions.json written with the Write tool; edits applied; this session's own memory writes done ...
$PY $T/te_s2_census.py "$MEM" > "$BK/census-post.txt"; echo "exit=$?"
grep -v -e "^UNINDEXED" "$BK/census-post.txt"
comm -13 <(grep -e "^DANGLING" "$BK/census-pre.txt" | cut -d" " -f2 | sort -u) <(grep -e "^DANGLING" "$BK/census-post.txt" | cut -d" " -f2 | sort -u); echo "new_dangling_exit=$? (empty output = none)"
$PY $T/te_s2_preserve.py "$BK/pre" "$MEM" "$BK/dispositions.json"; echo "preserve_exit=$?"
```

For each file in `te_s2_preserve.py`'s `files_changed` list:
`echo "$f removed=$(diff "$BK/pre/$f" "$MEM/$f" | grep -c -e '^<')"`.

## Evidence shape

`docs/verification/evidence/v2-te-s2-hub-first-index.txt` — **not** the gate record's name
(F10). It is machine-written: real output piped in, a hand header, and `RESULT` lines that
restate their own section's output; the assembler is compiled before it runs (X11).

**Sections:**
1. Header: model, helpers, base, the three answers and their standing.
2. Preconditions (precheck, git state).
3. The dated copy (X2).
4. Census-pre and the drill (X3).
5. Dispositions (X4).
6. Ceiling (X5).
7. Census-post and the pre-merge proof (X6).
8. The restore drill (X7).
9. The `TE-S3` note (X8).
10. Staged set (X9), settings at close and the compile list (X11).
11. Deviations.
12. What this row does not establish.
13. Structural verification.

Then close-block's stanza.

**Section 12 must say three things:**
- A hub-first index changes where a lesson is found, not whether it exists. Whether sessions
  recall a demoted lesson as well as before is exactly what S2's own burn-in at `TE-S3`, not this
  row, can show.
- The ~7.2k-token figure and any saving are estimates at 0.387 tok/char, not measurements
  (`0166` SO-2).
- `0173` D3 is **not** cleared by anything here. This row ran no study and changed no skill.

## Traps this row will meet

- **The f-string trap, again.** This row's first execution halted on six of them in other
  sessions' probes. `CLAUDE.md` Platform facts now carries the rule: bind the value first,
  `-m py_compile` under `.venv` before any script runs. Bare `python` here is 3.13 and passes the
  line the venv refuses.
- **The Bash tool drops backslashes from an unquoted path.** `.\scripts\preflight.ps1` reached
  `powershell.exe` as `.scriptspreflight.ps1` at the `081f773` verdict push and nothing ran. Use
  forward slashes for every path handed to a native executable from Bash.
- **`grep -i` with two or more `-e` patterns aborts with exit 134 and prints nothing.** Use one
  pattern per call or no `-i`, and always capture the exit code.
- **Every memory filename is long** (91 characters at most). `BK` sits under the short
  `R2-AI-Backups` path on purpose. A deep scratchpad copy of a tree has checked out incomplete
  here before, with git exiting 0.
- **The harness writes into the memory directory** whenever a session saves memory. That
  includes this session, and possibly another live session on this project. X7's final `cmp` is
  what would catch an interleaved write.
- **Write `dispositions.json` and any edit script with the Write tool.** A Bash heredoc halves
  backslash pairs.
- **A BOM-less file with an em-dash, redirected Python stdout and cp1252.** All four checkers
  reconfigure stdout, and all four are pure ASCII, censused at their authoring.
- **The `claude-mem` SessionStart injection may say to push `79d03e0` first.** It is not
  authoritative: the close pushes it with this row's work (F1).
- **`rm` is not used anywhere in this procedure.** Moves and copies only.
- **The reverse-drift window** runs from the pointer commit to the tick: `board.ps1 -Check` is
  taken before the evidence file exists on disk, and the assembler runs it before writing.

## Budget

**~120k estimated**, under `0161` D18's 200k target. With no gate, the cost is the disposition
pass over ~134 index entries. Read each entry's **index line and frontmatter description only**;
open a body only when its disposition needs it (KEEP-LIVE's state check, or a merge). Never read
the 279 files whole: they are ~1 MB, around 250k tokens.

**Named split point:** after X3. By then `BK/pre`, census-pre and the drill are on disk outside
the scratchpad. Append a `## Continuation from <session>` section to **this** brief (allowlisted
as the block's own), naming those paths and digests. Continue in a fresh context. Above the 300k
ceiling, halt and split there regardless.

## Halt conditions

- A checker needs changing: `te-s2/` is forbidden.
- X5's ceiling is crossed. This is a question for the operator, not a halt of the row.
- `te_s2_preserve.py` FAILs and the fix would mean dropping a fact, not restoring it.
- Any `mv` in X7 fails.
- Anything would touch `.claude/`, `CLAUDE.md` or the gate record: forbidden, and X11.
- Two targeted fix attempts are spent: halt with *"recommend elevation to Fable 5"*.
