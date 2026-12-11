# TE-S3 -- S2's burn-in check over the next two release-line blocks, then the board views, the two section moves and change 4's two rules, every new word frozen here

```yaml
block: TE-S3
lane: L4                  # scripts/board.ps1 (three read-only views), one new hand-rolled test file, the parity suite's new step, one brief_check.py allowlist entry, two new files under docs/board/, PROGRESS.md's two sections replaced by a stub, and pointer wording in five live documents. Lane L1 is not entered and frontend/** is untouched (0166 D13)
dep: [TE-S2]
autonomy: attended
model: fable-5            # the operator at authoring, 2026-09-15, replacing 0166 D13's Opus 5 on TE-SYN's precedent (this row edits CLAUDE.md and the run-block skill). Check the session model FIRST and record its id: a session that is not a Fable 5 model STOPS and asks. A halt after two exhausted fix attempts is a halt. HELPERS: put at authoring and answered solo -- the 72nd put-and-declined answer, derived from 0174's and v2-te-s2-hub-first-index.txt's NOT PUT lines over 0167's 71; the executing session puts it again unless its own prompt forbids helpers, and derives any ordinal before writing it
records: ["0166 D2", "0166 D7", "0166 D8", "0166 D11", "0166 D12", "0166 D13", "0166 SO-2", "0166 SO-3", "0080 D1", "0080 D2", "0080 D3", "0080 D5", "0080 D6", "0085 D2", "0085 D3", "0060", "0073 D4", "0074 D7", "0022 D1", "0077", "0020 D6", "0020 D7", "0161 D18", "0173 D3", "0174 D3", "R1-0001 D2"]
read_set:
  PROGRESS.md: [507, 516, 548, 580, 958]                            # Phase TE header, this row, Known-partial (stays), the two sections that move
  docs/decisions/0166-the-token-economy-gate-nine-answers-ten-stages-ordered-by-risk-and-burn-in-spent-only-where-quality-can-degrade.md: [95, 187, 209, 271, 284, 308]   # D2 burn-in (S2: 2, S3: 0), D7 change 2A only, D8 the two rules, D11 block unit, D12 where the rules land, D13 routing
  docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md: [94, 198, 211, 225, 235]   # 3.1 parity suite (views listed "once they exist"), 5 the S3 row, 5.1 gate outcomes, 5.2 no overlap, 6 rollback proofs
  docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md: [223, 260, 275]  # 3.2 mechanism 2A, 3.4 tests, 3.5 risks
  docs/plans/token-economy/TE-S2.md: [227]                         # the rollback commands and BK's layout
  docs/plans/token-economy/te-s2/te_s2_gate.py: all                # the frozen luck test this row runs, unchanged
  scripts/tools/quality_scan.py: [459, 498, 651, 849]              # collect, block_denominator, cmd_scan, argument parser
  scripts/board.ps1: all                                           # the file the views go into
  scripts/tools/verify-functions.ps1: [184, 252, 353, 469]         # step names, board-id step, staged-check step, the ABSENT line naming TE-S3
  scripts/tools/brief_check.py: [51, 487, 550, 631]                # STANDING_ALLOWLIST, path_matches, staged-check, self-test
  scripts/tests/close-block.tests.ps1: [1, 45]                     # the hand-rolled harness style the new test file copies. READ-ONLY
  CLAUDE.md: [33, 436, 459]
  .claude/skills/run-block/SKILL.md: [35, 68]
  START_HERE.md: [30, 39, 64, 99]
  ROADMAP.md: [20, 104]
  README.md: [8]
write_set:
  - scripts/board.ps1
  - scripts/tests/board-views.tests.ps1
  - scripts/tools/verify-functions.ps1
  - scripts/tools/brief_check.py
  - docs/board/STANDING_OBLIGATIONS.md
  - docs/board/CANDIDATES.md
  - CLAUDE.md
  - .claude/skills/run-block/SKILL.md
  - START_HERE.md
  - ROADMAP.md
  - README.md                 # PROGRESS.md, the ledger and both evidence files need no entry: STANDING_ALLOWLIST covers them (F7)
forbidden:
  - .claude/settings.json     # 0173 D3 and 0174 D3: no skill-list change of any kind
  - .claude/settings.local.json
  - .claude/hooks/
  - scripts/close-block.ps1
  - scripts/close-block.lib.ps1
  - scripts/stop-check.ps1
  - scripts/preflight.ps1     # the new test file is NOT wired in as a gate (F18)
  - scripts/write-evidence.ps1
  - scripts/tests/close-block.tests.ps1
  - scripts/tools/quality_scan.py
  - scripts/tools/precheck.py
  - scripts/tools/rule_probe.py
  - scripts/tools/fixtures/
  - docs/plans/token-economy/te-s2/   # te_s2_gate.py is run, never tuned (0166 D4's principle)
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - docs/plans/token-economy/TE-S0.md
  - docs/plans/token-economy/TE-S1.md
  - docs/plans/token-economy/TE-S1R.md
  - docs/plans/token-economy/TE-SYN.md
  - docs/plans/token-economy/TE-S2.md
  - docs/plans/token-economy/audit/
  - docs/decisions/           # 0166 covers this row; it takes no record (0166 D13)
  - docs/verification/evidence/v2-te-s2-memory-consolidation.txt
  - docs/verification/evidence/v2-te-s2-hub-first-index.txt
  - docs/plans/v2/
  - MILESTONE_2_MASTER_OUTLINE.md
  - BLUEPRINT_V2_5.md
  - BLUEPRINT_V2_4.md
  - CHANGELOG.md
  - backend/
  - frontend/
  - contracts/
  - installer/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists (exit 1), so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row. At authoring the tree is ahead 1 on 783ba61 (TE-S2's RC-4 verdict) with origin/main at 655c894, and this brief's commit makes it ahead 2. Neither is pushed alone: this row's close pushes every local commit"
    at: 783ba61
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?'
  - id: F2
    claim: "the board: TE-S2 is done with proof ev:v2-te-s2-hub-first-index.txt@655c894, and the only todo rows on main are TE-S3 to TE-S9 (7 rows, each dep-chained on the one before). No ordinary block remains on main, which is why S2's window is the release line's (the operator's answer, and X2)"
    at: 783ba61
    rederive: 'grep -n -e "^- \[x\] TE-S2 | done" PROGRESS.md | cut -d"|" -f1,2,6; grep -c -e "^- \[ \] [^|]* | todo" PROGRESS.md; grep -e "^- \[ \] [^|]* | todo" PROGRESS.md | cut -d"|" -f1,4'
  - id: F3
    claim: "PROGRESS.md's STORED blob (read with git show HEAD:, because precheck's baseline worktree checks the file out CRLF under autocrlf, and the whole-file byte count -- 672,591 at 783ba61 -- is deliberately not printed, because any row-text edit moves it): UTF-8 BOM, LF only (CR 0), 2,199 lines. Its h2 headings sit at 26, 49, 526, 548, 580 and 958. Standing obligations is 580-957 (31,107 bytes) and Candidates is 958 to end of file at 2199 (139,579 bytes), the last two sections, in that order. Across the file there are 217 checkbox lines (216 rows plus the fenced template at line 29; fences at 28 and 30), the last at 544, and 0 partial lines -- so BOTH moved ranges hold 0 rows and 0 partial lines, and no row's line number moves"
    at: 783ba61
    rederive: 'git show HEAD:PROGRESS.md | python -c ''import re,sys;D=sys.stdin.buffer.read();L=D.split(b"\n")[:-1];H=[i+1 for i,x in enumerate(L) if x.startswith(b"## ")];R=[i+1 for i,x in enumerate(L) if re.match(rb"^\s*-\s*\[[ xX]\]",x)];P=[i+1 for i,x in enumerate(L) if re.match(rb"^\s*-\s*partial:",x)];F=[i+1 for i,x in enumerate(L) if re.match(rb"^\s*\x60\x60\x60",x)];S=H[-2];C=H[-1];so=b"\n".join(L[S-1:C-1])+b"\n";ca=b"\n".join(L[C-1:])+b"\n";print("LF",D.count(b"\n"),"CR",D.count(b"\r"),"BOM",D[:3]==bytes([239,187,191]));print("h2",H);print("checkbox_lines",len(R),"last",R[-1],"partial_lines",len(P),"fences",F);print("SO",S,C-1,len(so),"rows",sum(1 for r in R if S<=r<C),"partial",sum(1 for p in P if S<=p<C));print("CAND",C,len(L),len(ca),"rows",sum(1 for r in R if r>=C),"partial",sum(1 for p in P if p>=C));print("so_then_cand_to_eof",D.endswith(so+ca))'''
  - id: F4
    claim: "the two headings the stub keeps, verbatim: line 580 '## Standing obligations — not blocks, but not forgettable' and line 958 '## Candidates — named, not yet owned', each exactly once in the file. The Candidates intro says its bullets are deliberately not checkbox rows because board.ps1 parses any checkbox line as a board row -- still true of PROGRESS.md after the move, and the stub says so"
    at: 783ba61
    rederive: 'sed -n "580p;958,962p" PROGRESS.md; grep -c -e "^## Standing obligations" PROGRESS.md; grep -c -e "^## Candidates" PROGRESS.md'
  - id: F5
    claim: "board.ps1 at 783ba61 has three switches in its param block -- -Check, -State and -Id (string) -- and no -Index, -Open or -Row (Index and Open each count 0, exit 1). -Id prints the parsed row as Format-List. The row pattern is at line 200, the -Id block at 260-268, and -Check's partial scan at 510-513 reads EVERY line of the file. The stored blob is 26,967 bytes, CR 0, pure ASCII, no BOM"
    at: 783ba61
    rederive: 'sed -n "20,25p;200p;260,268p;510,513p" scripts/board.ps1; grep -c -e Index scripts/board.ps1; echo exit=$?; grep -c -e Open scripts/board.ps1; echo exit=$?; git show HEAD:scripts/board.ps1 | python -c "import sys;d=sys.stdin.buffer.read();print(len(d),d.count(bytes([13])),sum(1 for b in d if b>127),d[:3]==bytes([239,187,191]))"'
  - id: F6
    claim: "verify-functions.ps1 defines eight steps (lines 186-187) and prints at line 473 that board -Index/-Open/-Row are ABSENT and TE-S3 adds them. Its brief-check-staged step emits only the OK/REFUSED verdict lines and the final line, never staged-check's allowlist line -- so the allowlist entry this row adds is invisible to the parity report, and X15's before/after diff is expected to be EMPTY"
    at: 783ba61
    rederive: 'sed -n "186,187p;383,388p;473p" scripts/tools/verify-functions.ps1'
  - id: F7
    claim: "brief_check.py's STANDING_ALLOWLIST is three entries (PROGRESS.md, docs/verification/PENDING_CI_RECORDS.md, docs/verification/evidence/*); path_matches treats a trailing slash as a prefix and a * or ? pattern as fnmatch, whose * also crosses a slash; staged-check tests forbidden BEFORE write_set. No test or fixture names STANDING_ALLOWLIST (exit 1), so adding docs/board/* breaks no pin, and brief_check's own self-test is the check that must still pass"
    at: 783ba61
    rederive: 'sed -n "53,55p;487,496p;573,584p" scripts/tools/brief_check.py; git grep -n -e STANDING_ALLOWLIST -- scripts backend/tests ":!scripts/tools/brief_check.py"; echo exit=$?'
  - id: F8
    claim: "docs/board does not exist at 783ba61 (ls-tree prints nothing), is not gitignored (exit 1) and carries no attribute, so the two new files are ordinary LF text; and no brief under docs/plans names docs/board except the two planning documents and this brief (exit 1), so no live forbidden glob refuses the new paths"
    at: 783ba61
    rederive: 'git ls-tree HEAD -- docs/board; echo lstree_done; git check-ignore -v docs/board/CANDIDATES.md; echo ignore_exit=$?; git check-attr -a -- docs/board/CANDIDATES.md; echo attr_done; git grep -n -e docs/board -- docs/plans ":!docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md" ":!docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md" ":!docs/plans/token-economy/TE-S3.md"; echo grep_exit=$?'
  - id: F9
    claim: "no gate or CI step reads the five reworded documents or the moved headings: preflight's eight Run-Gate calls are dependency install, ruff, mypy, pytest, .NET format, build and tests, and the close-tooling tests (names printed); and no file under backend/tests, .github or scripts/tests names ROADMAP.md, START_HERE.md, run-block/SKILL.md or either moved heading (exit 1). The three README.md mentions under backend/tests are other READMEs (vendor/nusmv and the requirement templates)"
    at: 783ba61
    rederive: 'grep -n -e "^Run-Gate" scripts/preflight.ps1 | cut -d"{" -f1; git grep -n -e ROADMAP.md -e START_HERE.md -e run-block/SKILL.md -e "Standing obligations —" -e "Candidates —" -- backend/tests .github scripts/tests; echo exit=$?'
  - id: F10
    claim: "the pointer lines the frozen replacements below take as their OLD text, as they stand at 783ba61: CLAUDE.md 37, 455-457 (the end of Context economy) and 461-463 (Scope); run-block 37-38 and 71-72; START_HERE.md 32-33, 41, 74 and 103; ROADMAP.md 26, 33-34 and 110-111; README.md 12, 15 and 18. The executing session anchors on the OLD text, never on these numbers, and every OLD block must occur exactly once in its file"
    at: 783ba61
    rederive: 'sed -n "37p;455,457p;461,463p" CLAUDE.md; sed -n "37,38p;71,72p" .claude/skills/run-block/SKILL.md; sed -n "32,33p;41p;74p;103p" START_HERE.md; sed -n "26p;33,34p;110,111p" ROADMAP.md; sed -n "12p;15p;18p" README.md'
  - id: F11
    claim: "the premise of the operator's window answer, MEASURED at authoring: a fresh no-tool session started in the release worktree loads THIS project's memory index at startup. Probe ffce809e (cwd C:/Users/maddv/Projects/R2-AI-1.0.x, transcript under the -1-0-x project directory) answered the memory directory C--Users-maddv-Projects-R2-AI and the first line '# Memory Index', exactly as the control dc3b3724 (cwd main) did. R1-0001 decision 2's sentence that memory is keyed by the start directory is therefore not true under Claude Code 2.1.240 -- recorded here, not corrected (a release-line record). NOT load-bearing as a rederive (the corpus is live and outside the repository); X3 re-runs the probe at execution and THAT is load-bearing"
    at: 783ba61
    rederive: 'python -c ''import json,os;P=os.path.expanduser("~/.claude/projects");R=[("C--Users-maddv-Projects-R2-AI","dc3b3724-0155-4b98-8e17-fa3d3e98b212"),("C--Users-maddv-Projects-R2-AI-1-0-x","ffce809e-cc8a-4715-bf73-21ede36f5205")];[print(s[:8],sorted({o.get("cwd") for o in O if o.get("cwd")}),[c.get("text","").replace(chr(10)," | ") for o in O if o.get("type")=="assistant" for c in o["message"]["content"] if isinstance(c,dict) and c.get("type")=="text"]) for d,s in R for O in [[json.loads(x) for x in open(os.path.join(P,d,s+".jsonl"),encoding="utf-8") if x.strip()]]]'''
  - id: F12
    claim: "the window's inputs at authoring. T0 is 783ba61's committer time, 2026-09-15T09:11:12-07:00 (16:11:12Z), TE-S2's last commit. On release/1.0.x, R101-A, R101-B and R101-C are done (ticked 2026-09-10, before T0) and R101-D, E, F, G, H and Z are todo -- so ZERO window blocks have closed. EXPECTED TO DRIFT: the release board moving is how the window fills, so a drift here is read, never halted on"
    at: 783ba61
    rederive: 'git log -1 --format=%cI 783ba61; git show release/1.0.x:PROGRESS.md | grep -e "^- \[.\] R101" | cut -d"|" -f1,2'
  - id: F13
    claim: "quality_scan.py is unchanged since TE-S0's 4107aa5 (git log prints nothing; its exit=0 is git log's normal empty result, not a hit): collect() reads every *.jsonl in --project-dir, and with no --since or --until it filters nothing; cmd_scan exits 1 printing 'no sessions matched the window' on an empty directory; and the block denominator reads --repo-root's PROGRESS.md and counts to HEAD when no --until is given, so its 'blocks closed' line is NOT the window count"
    at: 783ba61
    rederive: 'git log --oneline 4107aa5..HEAD -- scripts/tools/quality_scan.py; echo exit=$?; sed -n "459,474p;651,664p" scripts/tools/quality_scan.py'
  - id: F14
    claim: "te_s2_gate.py is the blob b8a9a38 froze (sha256 prefix 94d8d310e93f833c; the last commit touching te-s2/ is b8a9a38 itself -- TE-S2's re-authoring at 535c0f7 touched only TE-S2.md). It expects 12 gating numbers with MSYS path rewrite as the one indicative signature, reads TE-S0's baseline from 4107aa5 lines 876-921, and imports quality_scan's own poisson_cdf; exit 0 means the table was computed and the GATE-TEST line carries the verdict, exit 2 or 3 is a halt"
    at: 783ba61
    rederive: 'git show HEAD:docs/plans/token-economy/te-s2/te_s2_gate.py | sha256sum | cut -c1-16; git log --oneline -1 -- docs/plans/token-economy/te-s2/ | cut -c1-7; sed -n "19,22p" docs/plans/token-economy/te-s2/te_s2_gate.py'
  - id: F15
    claim: "S2's only rollback, outside the repository and untracked: C:/Users/maddv/R2-AI-Backups/te-s2-memory-20260915 holds pre/ (the pre-consolidation copy) and manifest-post.txt (sorted sha256 of the consolidated directory, on-disk digest prefix 909d6e926fafc9aa). manifest-post.txt is the 'since TE-S2' reference X7's Revert list compares against. NOT load-bearing as a rederive -- the directory is live and outside git; X7 reads it at execution"
    at: 783ba61
    rederive: 'ls /c/Users/maddv/R2-AI-Backups/te-s2-memory-20260915; sha256sum < /c/Users/maddv/R2-AI-Backups/te-s2-memory-20260915/manifest-post.txt | cut -c1-16'
  - id: F16
    claim: "close-block.ps1 takes the evidence filename from the proof:ev: field ALREADY on the row and falls back to a close transcript when it is proof:- -- so the pointer proof:ev:v2-te-s3-board-views.txt is set in a commit BEFORE the close; from that commit until the tick board.ps1 -Check reports reverse drift, which is expected"
    at: 783ba61
    rederive: 'sed -n "304,312p" scripts/close-block.lib.ps1'
  - id: F17
    claim: "preflight Gate 9's frozen C# test RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping fails at random under a whole-suite run, and the candidate bullet recording it is LIVE in PROGRESS.md at 783ba61 (count 1). After X12's move it lives in docs/board/CANDIDATES.md, so this count reads 0 from then on -- by design. The close runs preflight once"
    at: 783ba61
    rederive: 'grep -c -e "still fails at random under a whole-suite run" PROGRESS.md'
  - id: F18
    claim: "scripts/tests holds only close-block.tests.ps1, which is preflight's Close-Tooling Tests gate; 0073 decision 4 bounded automated coverage to close-block.ps1, and 0074 decision 7 kept board.ps1 coverage a registered, unscheduled candidate. So board-views.tests.ps1 is NOT wired into preflight: it runs by hand in the evidence, and the parity suite's new board-views step exercises the views at every later stage"
    at: 783ba61
    rederive: 'ls scripts/tests; grep -n -e "Close-Tooling Tests" scripts/preflight.ps1 | cut -c1-40; grep -n -e "^## Decision 4" docs/decisions/0073-*.md | cut -c1-80; grep -n -e "^## Decision 7" docs/decisions/0074-*.md | cut -c1-80'
  - id: F19
    claim: "0166 decides this row's shape: D2 gives S3 a burn-in of 0 and S2 a burn-in of 2 (lines 105-106); D7 ships -Index/-Open/-Row and the two section moves and moves no row's prose, in this phase or as a follow-on (204-205); D12 puts change 4's two rule changes in S3's CLAUDE.md context-economy wording (302-304); D13's table gives S3 Opus 5 and no record of its own (384) -- the model the operator has replaced with Fable 5"
    at: 783ba61
    rederive: 'sed -n "105,106p;204,205p;302,304p;384p" docs/decisions/0166-*.md'
exit:
  - id: X1
    claim: "the session model is checked and recorded BEFORE anything else and is a Fable 5 model (otherwise STOP and ask); the helper question is put unless the session's own prompt forbids helpers, and any ordinal is derived before it is written; precheck.py is captured at session open before any edit and every fact's output is read against its claim -- F11, F12 and F15 drift is read, never halted on; git status -sb and git log --oneline origin/main..HEAD are captured verbatim"
    proof: "the model id, the helper line, precheck's summary line with each fact's OK/DRIFT and every DRIFT explained or halted on, and the two git outputs"
  - id: X2
    claim: "the window is FULL before anything else runs: T0 is 783ba61's committer epoch; for every R101 row that is done on release/1.0.x, its tick commit is the OLDEST commit whose diff changes the count of '- [x] <ID> | done' in PROGRESS.md (git log -S, tail -1), and the window blocks are the first two whose tick committer epoch is after T0, in tick order; T2 is the second one's. Fewer than two: STOP before any write, print the count, commit nothing -- the row already says it waits"
    proof: "T0, every R101 tick line (id, short SHA, committer time), the two window blocks, T2, and the count"
  - id: X3
    claim: "the premise is re-proven at execution, not carried: the same no-tool probe F11 ran is spawned in C:/Users/maddv/Projects/R2-AI-1.0.x (claude -p with every tool disallowed, stdin from /dev/null) and answers the memory directory C--Users-maddv-Projects-R2-AI and the first line '# Memory Index'; its transcript's cwd is the release worktree. Any other answer is a HALT that goes back to the operator, because their window answer rests on it. The probe starts after T2, so it is never in the window"
    proof: "the command, its exit code, its two answer lines verbatim, and its session id with the cwd read from its transcript"
  - id: X4
    claim: "the window's sessions are frozen by rule, not by judgement. IN: every *.jsonl in ~/.claude/projects/C--Users-maddv-Projects-R2-AI-1-0-x whose first timestamped record lies in (T0, T2], except the authoring probe ffce809e. Every *.jsonl in ~/.claude/projects/C--Users-maddv-Projects-R2-AI in the same interval is LISTED with its count of the string R2-AI-1.0.x and is OUT; fc264c30 (this brief's authoring session) and dc3b3724 (the control probe) are OUT by id; any OTHER main-directory session naming R2-AI-1.0.x 20 or more times is a release session started outside the worktree (against R1-0001 D2) and is a HALT that goes to the operator. Each IN file is COPIED (cp, never mv) to W/W2 with W=C:/Users/maddv/R2-AI-Backups/te-s3-s2-check, which did not exist beforehand, and a sorted sha256 manifest of the sources compares equal to one of the copies"
    proof: "the listing script's py_compile exit and its whole output (session id, directory, first timestamp, cwd, tool-call count, R2-AI-1.0.x count, IN/OUT and why), the absence check's exit code, and cmp's exit code over the two manifests"
  - id: X5
    claim: "the luck test, exactly as the operator answered it at TE-S2's first authoring: .venv/Scripts/python.exe scripts/tools/quality_scan.py --project-dir W/W2 --repo-root C:/Users/maddv/Projects/R2-AI-1.0.x scan exits 0 into W/w2_scan.txt; then, from the main repository root, .venv/Scripts/python.exe docs/plans/token-economy/te-s2/te_s2_gate.py W/w2_scan.txt exits 0 and prints its GATE-TEST line. CLEAR is PROCEED. TOO-HIGH is HOLD (X6). Exit 2 or 3 is a HALT. The report's 'blocks closed in this window' line is NOT the window count (F13). No parity element applies: S2 changed nothing in the repository"
    proof: "both commands with their exit codes, the scan report whole, the gate output whole, and the verdict sentence restating the GATE-TEST line"
  - id: X6
    claim: "a HOLD extends ONCE to four blocks and nothing ships meanwhile: the session writes the check record (X8) with W2's sections, puts one sentence on this row (HOLD on the named number(s), waiting for four release-line blocks), commits both locally, and stops. A later session repeats X1-X5 with the first FOUR R101 blocks closed after T0 (T4, W/W4, w4_scan.txt), W2's copies and report kept as they are. W4 CLEAR is PROCEED; W4 TOO-HIGH is REVERT (X7)"
    proof: "the row sentence quoted, the local commit's SHA and git status -sb; and at the resumption, W4's X2-X5 proofs"
  - id: X7
    claim: "a REVERT HALTS and restores NOTHING (operator, at authoring). The session lists every memory file whose sha256 differs from BK/manifest-post.txt, every file absent from it, and every entry of it absent from the live directory -- filenames and ADDED/CHANGED/REMOVED only, no memory text -- writes the list into the check record, sets this row to blocked with the reason, commits locally, and puts the list to the operator. The rollback command TE-S2 wrote is NOT run by this row"
    proof: "the live manifest command and its exit code, the comparison script's py_compile exit and its whole output, the row's blocked line quoted, and the local commit's SHA"
  - id: X8
    claim: "the check has its OWN record whatever the verdict: docs/verification/evidence/v2-te-s3-s2-check.txt, machine-written (header, X1-X5 and X6 or X7 when they apply, what the check does not establish, structural verification), committed locally in its own commit before any board, script or document edit. It states that BK/pre is S2's only rollback and is kept by this row whatever the outcome; that after a PROCEED the operator may delete it and this row never does; and that the probes and this session's own memory writes are not in the window"
    proof: "the record's section headings by grep, its first and last line, each RESULT line read against the output above it, and the commit's SHA"
  - id: X9
    claim: "the parity baseline P0 is taken on the untouched tree after the check commit and before any edit: verify-functions.ps1 (unmodified, every step) runs detached with stdout to a file and exits 0, and its report ends report-is-ascii: True"
    proof: "the launch command, the exit code, the report's line count and sha256 (untracked), and its trailer lines"
  - id: X10
    claim: "board.ps1 gains -Index, -Open and -Row exactly per 'The views contract' below and nothing else changes: -Check, -State, -Id and the default view are byte-for-byte the same code paths. The file stays pure ASCII, LF, BOM-free, and parses with zero errors under the PowerShell 5.1 parser BEFORE it is run"
    proof: "the parser's error count, the byte census (bytes, CR, bytes over 127, BOM), and git diff --cached --stat for the file"
  - id: X11
    claim: "scripts/tests/board-views.tests.ps1 is written per 'The test file' below, parses with zero errors, is pure ASCII and BOM-free, and exits 0 with every case passing; then the mutation drill: each of the three named mutants, applied to a SANDBOX copy of board.ps1 and passed with -BoardScript, makes the suite exit non-zero naming the case that caught it"
    proof: "the suite's summary line and exit code; for each mutant, its one-line description, the suite's exit code and the failing case names"
  - id: X12
    claim: "the section move is byte-exact and proven round-trip (invariant I3). A move script -- written with the Write tool, compiled first with .venv/Scripts/python.exe -m py_compile -- reads git show HEAD:PROGRESS.md as bytes, re-runs F3's census and halts unless both ranges hold 0 rows and 0 partial lines, takes the STUB, HDR-SO and HDR-C blocks from git show HEAD:docs/plans/token-economy/TE-S3.md (the lines strictly between their markers, never from a shell string), and writes PROGRESS.md = base[:k] + STUB, STANDING_OBLIGATIONS.md = HDR-SO + base[k:c], CANDIDATES.md = HDR-C + base[c:], where k and c are the byte offsets of the two heading lines. After git add of all three (the blobs do not exist until staged, 0060), a round-trip script reads the three STAGED blobs and asserts: each begins or ends with exactly its documented block, and stripping exactly those bytes and concatenating PROGRESS + STANDING_OBLIGATIONS + CANDIDATES reproduces the base blob byte for byte"
    proof: "both scripts' py_compile exits, the census lines, k and c, each part's byte length, the equality line, and git show :<path> | sha256sum for the three staged blobs beside the base blob's digest"
  - id: X13
    claim: "brief_check.py's STANDING_ALLOWLIST gains ONE entry, \"docs/board/*\", after the evidence entry; brief_check.py self-test exits 0 before and after; and a sandbox git repo proves it: staging docs/board/CANDIDATES.md and a stray path under a brief whose write_set names neither gives OK for the first via docs/board/* and REFUSED for the second"
    proof: "the one-hunk diff, both self-test summary lines with exit codes, and the sandbox staged-check verdict lines"
  - id: X14
    claim: "the wording is the frozen text and nothing else: a replace script (Write tool, py_compile first) takes every OLD/NEW pair below from git show HEAD:docs/plans/token-economy/TE-S3.md, asserts each OLD occurs EXACTLY once in its file's bytes, replaces it, and writes bytes back. Per file, after git add: numstat equals the pair's line delta, CR stays 0, the BOM state is unchanged, and the approved eleven rule lines appear once in CLAUDE.md. The old pointer strings are gone from the five files (each grep exits 1)"
    proof: "each file's numstat line, its census before and after, the eleven-line equality line, and each absence grep's exit code"
  - id: X15
    claim: "parity is proven in three steps. P1: the UNMODIFIED suite, after X10-X14 and before verify-functions.ps1 is touched, diffs EMPTY against P0 (F6). Then verify-functions.ps1 gains the board-views step per 'The parity step' below. P2: the full new suite exits 0 and diff P1 P2 shows exactly the expected change set -- the steps-defined header line, the new STEP board-views block, and the ABSENT board line removed from the absent-steps block -- and nothing else. P3: -Only board-views run twice gives identical output (stability)"
    proof: "diff P0 P1 with its exit code, diff P1 P2 whole with its exit code and the sentence matching it against the expected set, and diff of the two P3 runs with its exit code"
  - id: X16
    claim: "the views hold on the REAL board: -Index prints exactly -Check's row count of lines; -Open's ids are exactly the ids whose status is not done or cut in -Index's output; -Row <ID> for EVERY id -Index prints (a Python driver, py_compile first, one powershell.exe child per id, detached with output to a file) exits 0 and prints exactly one row line that byte-equals that row's line in PROGRESS.md, plus nothing when the row owns no partial line; -Row NO-SUCH-ROW exits 1 with one line"
    proof: "the -Check PASS line, -Index's line count, the -Open comparison line, the driver's summary (ids checked, byte-equal count, exit-code tally), and the unknown-id exit code and line"
  - id: X17
    claim: "the staged set is asserted by DERIVATION and holds exactly the eleven write_set paths, PROGRESS.md and docs/verification/evidence/v2-te-s3-board-views.txt (the check record was committed at X8); no *.db, -wal or -shm; nothing forbidden; brief_check.py staged-check prints PASS; .claude/settings.json is still the blob it was at 783ba61"
    proof: "git status --porcelain and git diff --cached --name-only verbatim, staged-check's verdict lines and PASS line, and git diff --quiet 783ba61 -- .claude/settings.json with its exit code"
  - id: X18
    claim: "every throwaway script this row writes -- the listing, the Revert list, the move, the round trip, the replace, the -Row driver, the assembler -- is written with the Write tool and compiled with .venv/Scripts/python.exe -m py_compile BEFORE it runs, and every .ps1 this row writes or edits is parsed with zero errors and censused pure ASCII and BOM-free BEFORE it runs (CLAUDE.md Platform facts)"
    proof: "the list of scripts with their py_compile or parser exit codes, and each .ps1 census line"
  - id: X19
    claim: "the close follows the working shape: proof pointer proof:ev:v2-te-s3-board-views.txt set in a commit before the close (F16); close-block.ps1 -WhatIf reports PUSH; the close runs detached with an OS-level redirect to a file and a close-exit marker; it pushes EVERY local commit (783ba61, this brief's commit, the check record's commit, and the pointer commit); RC-2's one watch is the script's own; RC-4's terminal state is ahead 1. A red Gate 9 on F17's test is NOT this row's failure and is NEVER re-run blind: it is run alone ten times, detached, the pass count recorded, and the result put to the operator. Any other gate failure takes the ordinary two-fix budget"
    proof: "the -WhatIf mode line, the close's exit code and stanza, git ls-remote origin refs/heads/main against the pushed SHA, git status -sb; and, only if Gate 9 went red, the ten-run count and the operator's answer"
evidence: v2-te-s3-board-views.txt
```

## What this row is for

Stage 3 of `0166`'s ten, and it carries two jobs in a fixed order.

1. **S2's own 2-block burn-in check.** `TE-S2` consolidated the user-scope memory index on
   2026-09-15. `0166` D2 gives that change a 2-block window, and `TE-S2`'s row handed the
   check to this one. **It runs first, and nothing ships until it returns Proceed.**
2. **The stage itself.** It ships `board.ps1 -Index/-Open/-Row`, moves the Candidates and
   Standing-obligations sections out of `PROGRESS.md` verbatim, adds the `brief_check.py`
   allowlist entry and the parity step, and lands change 4's two rules in `CLAUDE.md`.
   Pointer wording follows in the five live documents that name the moved sections.

`0166` D7 is why this is worth a stage. The value is **the views, not the move**: once
`-Row` exists, a session stops paying for a 672 KB file just to read one line. The move takes
25.4% of the file's bytes out of every whole-file read that still happens. **No row's prose
moves, in this phase or as a follow-on.**

## The operator's answers at authoring (2026-09-15) -- binding, not re-put

Six questions were put in two rounds, and each came back on the option shown. The model answer
went against the recommendation, and it is marked.

| # | Question | Answer |
|---|---|---|
| 1 | Helpers for writing this brief? | **Solo** -- the 72nd put-and-declined answer |
| 2 | Main has no ordinary block left. Which blocks does S2's check measure? | **The next two release-line (`R101`) blocks.** They share this memory directory, see the S2 change, and see none of this row's |
| 3 | Which model executes TE-S3? | **Fable 5** -- against the recommendation (`0166` D13's Opus 5), on `TE-SYN`'s precedent for `CLAUDE.md` edits |
| 4 | How wide does the pointer rewording go? | **All five live files**: `CLAUDE.md`, the run-block skill, `START_HERE.md`, `ROADMAP.md`, `README.md` |
| 5 | The two rule lines | **"Use this wording"** -- frozen verbatim below |
| 6 | What happens on a Revert? | **Halt and bring the operator the list** of memory files added or changed since `TE-S2`. Restore nothing |

**The precedent this row adopts rather than re-puts.** The luck test is the operator's answer at
`TE-S2`'s first authoring:
- A number counts only when it is **too high for luck**: one-sided exact Poisson chance below
  0.05/12 against `TE-S0`'s frozen baseline, computed with the scanner's own function.
- None too high → **Proceed**. Any too high → **Hold**, extended **once** to four blocks, then
  Proceed or Revert.

`te_s2_gate.py` is that rule's frozen form, and this row runs it unchanged (F14).

**Why answer 2 needed a measurement.** It rests on release-worktree sessions loading this
project's memory index. `R1-0001` decision 2 says they do not, so the session probed it before
writing this brief (F11): a fresh session in the worktree reported this memory directory and
its `# Memory Index` line, the same answer as the control. **X3 repeats the probe at execution,
because the answer rests on it.**

**Determined by this brief, not by the operator.** Each is reversible, adds no public contract,
and is named here so it can be objected to:
- the exact view output format;
- the test file is not a preflight gate (F18);
- the session classification rule (X4);
- the check's own record (X8);
- the pointer texts other than the two rule lines;
- the parity step.

## What the check measures, and what it cannot

**The window.** The first two `R101` blocks whose `done` tick lands on `release/1.0.x` after T0.
T0 is 783ba61's commit time, `TE-S2`'s last commit. Only sessions that **started** after T0 count,
so `R101-D`'s part-1 session on 2026-09-11 is out, though the block itself can be in.

**Why the release line and not `TE-S3`/`TE-S4`.** `DEPLOYMENT_AND_VERIFICATION.md` 5.2 allows one
stage at a time, with no overlap. Release-line sessions run under S2's consolidated index and
under none of this row's changes, because this row lands on `main` only. A block on main during
the window would break that rule.

**What it cannot show.** It still cannot prove whether a demoted lesson is recalled as well as
before. It can only say whether error and retry rates rose further than luck explains.

Three limits the check record must state:
- **The release worktree runs an older `CLAUDE.md`.** It lacks the f-string bullet `TE-SYN` added
  to main. The number that tripped `TE-S1`'s gate could rise there for reasons unrelated to
  memory.
- **Two blocks is a small window.** `DEPLOYMENT_AND_VERIFICATION.md` 2.1 says a short window only
  detects a large rise.
- **Clear is not proof.** A CLEAR result means "not too high for luck", never "no effect".

## The S2 check, as commands

Run from the repository root with `PY=./.venv/Scripts/python.exe`,
`W=/c/Users/maddv/R2-AI-Backups/te-s3-s2-check`, `MEM=/c/Users/maddv/.claude/projects/C--Users-maddv-Projects-R2-AI/memory`
and `BK=/c/Users/maddv/R2-AI-Backups/te-s2-memory-20260915`.

```bash
T0=$(git log -1 --format=%ct 783ba61); echo "T0=$T0 $(git log -1 --format=%cI 783ba61)"
for id in $(git show release/1.0.x:PROGRESS.md | grep -o -e "^- \[x\] R101-[A-Z0-9]*" | cut -c7-); do
  git log release/1.0.x --format="%ct $id %h %cI" -S"- [x] $id | done" -- PROGRESS.md | tail -1
done | sort -n > "$SCRATCH/ticks.txt"; cat "$SCRATCH/ticks.txt"
awk -v t0="$T0" '$1 > t0' "$SCRATCH/ticks.txt" | head -2      # the two window blocks; T2 = the second's epoch
```

**The probe (X3).** It is the F11 shape and runs from the release worktree:

```bash
cd /c/Users/maddv/Projects/R2-AI-1.0.x && claude -p "Do not use any tool. Answer only from your system prompt and the context you were given at startup, in exactly two lines. Line 1: the exact directory path your instructions give for your persistent file-based memory, or NONE. Line 2: the first line of any MEMORY.md contents loaded into your context at startup, verbatim, or NONE." --disallowed-tools Bash PowerShell Read Write Edit Glob Grep Agent Skill WebFetch WebSearch < /dev/null; echo "probe_exit=$?"
```

**The listing (X4)** is a Python script written with the Write tool and compiled first. For each
`*.jsonl` in both project directories, it takes the first timestamped record (the scanner's own
start rule) and keeps files in (T0, T2]. For each kept file it prints:
- the id;
- the directory;
- the first timestamp;
- the cwd set;
- the tool_use count;
- the `R2-AI-1.0.x` count;
- IN or OUT, and the rule that decided it.

Then the copies are made:

```bash
test -e "$W/W2"; echo "w2_exists_exit=$? (1 = absent, required)"
mkdir -p "$W/W2" && cp <each IN file> "$W/W2/"; echo "copy_exit=$?"
(cd <source dir> && sha256sum <IN files> | sort) > "$W/manifest-w2-src.txt"; (cd "$W/W2" && sha256sum * | sort) > "$W/manifest-w2-copy.txt"
cmp "$W/manifest-w2-src.txt" "$W/manifest-w2-copy.txt"; echo "cmp_exit=$?"
$PY scripts/tools/quality_scan.py --project-dir "$W/W2" --repo-root C:/Users/maddv/Projects/R2-AI-1.0.x scan > "$W/w2_scan.txt"; echo "scan_exit=$?"
$PY docs/plans/token-economy/te-s2/te_s2_gate.py "$W/w2_scan.txt"; echo "gate_exit=$?"
```

On a HOLD the four-block run is identical, with `W4` and `T4`. If the source directory holds
sessions for more than one file set, copy each file by its full path, never by glob.

**On a REVERT (X7)**, before anything else:

```bash
(cd "$MEM" && find . -type f | sort | xargs sha256sum) > "$W/manifest-live-at-check.txt"; echo "manifest_exit=$?"
```

A compiled Python script compares that manifest with `$BK/manifest-post.txt` and prints
`ADDED`, `CHANGED` and `REMOVED` filenames. This session's own memory writes, and any written by
`R101` sessions after `TE-S2`, will appear there by design. That is exactly why the operator
answered **halt rather than restore**.

## The views contract

`board.ps1` gains three parameters: `[switch]$Index`, `[switch]$Open` and `[string]$Row`.

- **Exclusive.** Immediately after the `param` block, if more than one of -Index, -Open and -Row
  is given, or any of them with -Check, -State or -Id, the script writes one line and exits 2.
  The line reads: `board.ps1: -Index, -Open and -Row are separate views; give one, and not with
  -Check, -State or -Id.`
  No existing combination of the old switches changes behaviour.
- **Placement.** The three views run after the row parse and after the `$rows.Count -eq 0`
  failure, before the `-Id` block. They use the rows the parser already built, with the same
  pattern and the same fence skipping, and add no rule.
- **Output bytes.** Every view line is written as UTF-8 bytes plus one LF, straight to
  `[Console]::OpenStandardOutput()`. `Write-Output` and `Write-Host` are not used. A redirected
  PowerShell 5.1 child otherwise encodes text in the console's OEM codepage, and a scope field's
  em-dash reaches the reader as a different byte. The source stays pure ASCII; non-ASCII only
  ever arrives from `PROGRESS.md` at run time.
- **`-Index`**: one line per parsed row, in file order.
  - A well-formed row prints as its first six ` | `-separated fields, trimmed and rejoined with
    ` | `: `<ID> | <status> | <lane> | dep:... | spec:... | proof:...`.
  - A malformed row prints `MALFORMED line <n>`.
  - There is no header and no summary, so the line count equals -Check's row count. Exit 0.
- **`-Open`**: the same lines, filtered to rows whose status is neither `done` nor `cut`.
  Malformed rows are included. An empty result prints nothing. Exit 0.
- **`-Row <ID>`**:
  - **Row exists:** every parsed row whose Id equals the argument prints as its raw line, exactly
    as read. After those rows, every line of the file matching
    `^\s*-\s*partial:\s*\S+\s*\|\s*owner:<ID>\s*(\||$)` prints, with the id regex-escaped.
    Exit 0.
  - **No such row:** print `No row with id '<ID>'.` and exit 1.
- **Usage header.** The comment block at the top gains three usage lines in the existing style.
  Nothing else in the file changes.

## The test file

`scripts/tests/board-views.tests.ps1` copies `close-block.tests.ps1`'s shape: hand-rolled, with
a temp root outside the repository that is asserted before any write and removed in a `finally`.
It never touches the real `PROGRESS.md`. It is pure ASCII and BOM-free, and it prints a
`PASS`/`FAIL` line per case, a summary line, and exit 0 only when every case passes.

It takes `-BoardScript <path>`, defaulting to `..\board.ps1` beside it. Each case copies the
script into a fixture root holding a synthetic `PROGRESS.md` and an empty
`docs/verification/PENDING_CI_RECORDS.md`. It runs the script with `powershell.exe -File` via
`Start-Process`, redirected to files, and reads the output as **bytes**.

**The fixture board** holds:
- a fenced template row;
- four rows: `todo`, `done` (proof `file:PROGRESS.md`), `cut` and `blocked`. The `todo` row's
  scope carries an em-dash written from a code point, never a literal;
- one `- partial: x.txt | owner:<todo id> | reason:fixture` line.

**Cases:**
1. `-Index` gives exactly the four expected lines, byte-exact, in order.
2. `-Open` gives exactly the `todo` and `blocked` lines, in that order.
3. `-Row <todo id>` gives exactly two lines. The first byte-equals the fixture's row line as
   UTF-8, em-dash included; the second is the partial line. Exit 0.
4. `-Row NOPE` exits 1 with exactly one line.
5. `-Index -Open` exits 2, and `-Row <id> -Check` exits 2.
6. The old views still work:
   - -Check exits 0 and prints `PASS: 4 rows`, the same count as case 1's line count;
   - -Id prints a line beginning `Id`.
7. The script under test and the test file itself are pure ASCII and BOM-free.

**The mutation drill (X11)** runs against sandbox copies only. Each mutant must fail the suite:
- **M1:** -Open keeps `done` rows.
- **M2:** -Row prints no partial line.
- **M3:** the byte writer is replaced by `Write-Output`. Case 3's em-dash check catches it.

## The parity step

`verify-functions.ps1` gains a step, `board-views`. It is appended to `$stepNames` and runs
immediately after `board-id`, in fixed order. The step:
- Runs `-Check` and captures its `PASS: N rows` count.
- Runs `-Index`, then emits `exit`, `index-lines` and `index-lines-equal-check-rows`.
- Runs `-Open` and emits `exit` and `open-count`, then the sorted ids (first field per line).
  Open ids move when the board moves: a real change, not noise.
- Runs `-Row TE-S0` and emits `exit`, `row-lines`, and whether the first line begins with
  `- [x] TE-S0 | done`.
- Runs `-Row NO-SUCH-ROW` and emits `exit` and `row-lines`.
- Runs `-Index -Open` and emits `exit`.

In the absent-steps block, the `board -Index/-Open/-Row: ABSENT` line is removed. The
`section.py` line and the placeholder sentence stay, since `TE-S4` builds `section.py`.

The suite's `suite-version` stays 1, because the report format is unchanged and one step is
added. The file stays pure ASCII.

## The frozen text

Every block below is extracted from the **committed** brief as the lines strictly between its
two marker lines, each LF-terminated. Nothing is retyped, and nothing passes through a heredoc or
a double-quoted shell string: several blocks carry backticks, and one carries backslashes.

### The stub that replaces `PROGRESS.md` from the Standing-obligations heading to end of file

```text
<!-- TE-S3 BEGIN STUB -->
## Standing obligations — not blocks, but not forgettable

**Moved to [`docs/board/STANDING_OBLIGATIONS.md`](docs/board/STANDING_OBLIGATIONS.md)** by
`TE-S3`, verbatim (record `0166` decision 7). Obligations bind conduct; they are not task
state, and `board.ps1` reads no line of that file.

## Candidates — named, not yet owned

**Moved to [`docs/board/CANDIDATES.md`](docs/board/CANDIDATES.md)** by `TE-S3`, verbatim.
Append a new candidate there, as a bullet, and never here: `board.ps1` parses every checkbox
line in this file as a board row.
<!-- TE-S3 END STUB -->
```

### The first two lines of each new file

```text
<!-- TE-S3 BEGIN HDR-SO -->
<!-- Moved verbatim out of PROGRESS.md by TE-S3 (record 0166 decision 7). The section as it stood is PROGRESS.md at the parent of the commit that added this file. Obligations bind conduct; they are not task state, and board.ps1 reads no line of this file. -->

<!-- TE-S3 END HDR-SO -->
```

```text
<!-- TE-S3 BEGIN HDR-C -->
<!-- Moved verbatim out of PROGRESS.md by TE-S3 (record 0166 decision 7). The section as it stood is PROGRESS.md at the parent of the commit that added this file. Append a new candidate here as a bullet; board.ps1 reads no line of this file. -->

<!-- TE-S3 END HDR-C -->
```

### `CLAUDE.md`

```text
<!-- TE-S3 BEGIN OLD CLAUDE-1 -->
| **What to do next** | `PROGRESS.md` — the only task-state file |
<!-- TE-S3 END OLD CLAUDE-1 -->
<!-- TE-S3 BEGIN NEW CLAUDE-1 -->
| **What to do next** | `PROGRESS.md` — the only task-state file; read it with `scripts/board.ps1 -Open` and `-Row <ID>`, never whole |
| Candidates and standing obligations | `docs/board/CANDIDATES.md` and `docs/board/STANDING_OBLIGATIONS.md` — moved out of `PROGRESS.md` by `TE-S3`; not task state |
<!-- TE-S3 END NEW CLAUDE-1 -->
```

The two rule lines are the operator's approved wording, answer 5. They are appended after the
last bullet of Context economy.

```text
<!-- TE-S3 BEGIN OLD CLAUDE-2 -->
  Mid-project, `/smart-explore` is the sanctioned route — but it has **no grammar for
  Structured Text or `.TcPOU`/`.TcDUT`/`.TcGVL` XML**, and a missing query compiles to
  **zero symbols silently**. Treat any ST or XML result from it as unproven.
<!-- TE-S3 END OLD CLAUDE-2 -->
<!-- TE-S3 BEGIN NEW CLAUDE-2 -->
  Mid-project, `/smart-explore` is the sanctioned route — but it has **no grammar for
  Structured Text or `.TcPOU`/`.TcDUT`/`.TcGVL` XML**, and a missing query compiles to
  **zero symbols silently**. Treat any ST or XML result from it as unproven.
- **Change an existing file with `Edit`, never a whole-file
  `Write`.** A rewrite re-sends every byte as input the session
  then carries on every later call. Two exceptions: a generated
  artifact is **regenerated by its script**, never patched
  (Evidence integrity), and a scratch file written fresh for one
  use, such as a commit-message file, is a new file. `Edit` can
  still flip line endings, so byte-count what you edited.
- **Analysis the brief does not name runs in its own short
  session.** An audit, a census or a what-if study inside a block
  carries its scripts and output on every later call of that
  block; run it separately and bring back the file it wrote.
<!-- TE-S3 END NEW CLAUDE-2 -->
```

```text
<!-- TE-S3 BEGIN OLD CLAUDE-3 -->
it becomes a candidate row in `PROGRESS.md`, not this block's work.
<!-- TE-S3 END OLD CLAUDE-3 -->
<!-- TE-S3 BEGIN NEW CLAUDE-3 -->
it becomes a candidate bullet in `docs/board/CANDIDATES.md`, not this block's work.
<!-- TE-S3 END NEW CLAUDE-3 -->
```

### `.claude/skills/run-block/SKILL.md`

```text
<!-- TE-S3 BEGIN OLD RUNBLOCK-1 -->
1. Read `PROGRESS.md`. Take the first row that is not `[x]` and whose `dep:` ids are all
   `done` or `cut`. **That row and its `spec:` brief are the whole input.** Do not open
<!-- TE-S3 END OLD RUNBLOCK-1 -->
<!-- TE-S3 BEGIN NEW RUNBLOCK-1 -->
1. Run `scripts/board.ps1 -Open` and take the first row whose `dep:` ids are all `done` or
   `cut`; `scripts/board.ps1 -Row <ID>` then prints that row whole. Never `cat`, `Read` or
   `grep` the whole of `PROGRESS.md`. **That row and its `spec:` brief are the whole input.** Do not open
<!-- TE-S3 END NEW RUNBLOCK-1 -->
```

```text
<!-- TE-S3 BEGIN OLD RUNBLOCK-2 -->
- Out-of-scope work is named and left. It becomes a candidate row in `PROGRESS.md`, not
  this block's diff.
<!-- TE-S3 END OLD RUNBLOCK-2 -->
<!-- TE-S3 BEGIN NEW RUNBLOCK-2 -->
- Out-of-scope work is named and left. It becomes a candidate bullet in
  `docs/board/CANDIDATES.md`, not this block's diff.
<!-- TE-S3 END NEW RUNBLOCK-2 -->
```

### `START_HERE.md`

```text
<!-- TE-S3 BEGIN OLD STARTHERE-1 -->
- What is next: the first unticked row in `PROGRESS.md` whose `dep:` ids are all
  `done` or `cut`.
<!-- TE-S3 END OLD STARTHERE-1 -->
<!-- TE-S3 BEGIN NEW STARTHERE-1 -->
- What is next: the first unticked row in `PROGRESS.md` whose `dep:` ids are all
  `done` or `cut`. `board.ps1 -Open` lists the open rows and `-Row <ID>` prints one.
<!-- TE-S3 END NEW STARTHERE-1 -->
```

```text
<!-- TE-S3 BEGIN OLD STARTHERE-2 -->
2. Open PROGRESS.md. Find the first row that is not [x] and whose deps are done.
<!-- TE-S3 END OLD STARTHERE-2 -->
<!-- TE-S3 BEGIN NEW STARTHERE-2 -->
2. Run .\scripts\board.ps1 -Open (or open PROGRESS.md). Take the first row whose deps are done.
<!-- TE-S3 END NEW STARTHERE-2 -->
```

```text
<!-- TE-S3 BEGIN OLD STARTHERE-3 -->
| **P7** | It proposes work the brief did not name | Say: **"Out of scope. Add it to PROGRESS.md as a candidate row and continue."** There is no automatic check for this. **It is your job**, and scope creep is the biggest schedule risk you have |
<!-- TE-S3 END OLD STARTHERE-3 -->
<!-- TE-S3 BEGIN NEW STARTHERE-3 -->
| **P7** | It proposes work the brief did not name | Say: **"Out of scope. Add it to docs/board/CANDIDATES.md as a candidate and continue."** There is no automatic check for this. **It is your job**, and scope creep is the biggest schedule risk you have |
<!-- TE-S3 END NEW STARTHERE-3 -->
```

```text
<!-- TE-S3 BEGIN OLD STARTHERE-4 -->
| What do I do next? | **`PROGRESS.md`** — the only task-state file |
<!-- TE-S3 END OLD STARTHERE-4 -->
<!-- TE-S3 BEGIN NEW STARTHERE-4 -->
| What do I do next? | **`PROGRESS.md`** — the only task-state file |
| What is named but not owned, and what binds conduct? | `docs/board/CANDIDATES.md` and `docs/board/STANDING_OBLIGATIONS.md` — moved out of `PROGRESS.md` by `TE-S3` |
<!-- TE-S3 END NEW STARTHERE-4 -->
```

### `ROADMAP.md`

The counts column is derivation-dated under `0077` and is not touched; only the homes change.

```text
<!-- TE-S3 BEGIN OLD ROADMAP-1 -->
decision 1 unblocked, and `PROGRESS.md`'s two tag obligations carry that push as
<!-- TE-S3 END OLD ROADMAP-1 -->
<!-- TE-S3 BEGIN NEW ROADMAP-1 -->
decision 1 unblocked, and the two tag obligations in `docs/board/STANDING_OBLIGATIONS.md` carry that push as
<!-- TE-S3 END NEW ROADMAP-1 -->
```

```text
<!-- TE-S3 BEGIN OLD ROADMAP-2 -->
travels only with a later hand push run with `--follow-tags`; `PROGRESS.md`'s `v4.0.0`
tag obligation records whether that has happened, and this file does not.
<!-- TE-S3 END OLD ROADMAP-2 -->
<!-- TE-S3 BEGIN NEW ROADMAP-2 -->
travels only with a later hand push run with `--follow-tags`; the `v4.0.0` tag obligation in
`docs/board/STANDING_OBLIGATIONS.md` records whether that has happened, and this file does not.
<!-- TE-S3 END NEW ROADMAP-2 -->
```

```text
<!-- TE-S3 BEGIN OLD ROADMAP-3 -->
| 3 | Candidates | `PROGRESS.md` "Candidates — named, not yet owned" | 29 bullets — the `P9-F`-audited set with its verdicts, plus later gate additions |
| 4 | Standing obligations | `PROGRESS.md` "Standing obligations — not blocks, but not forgettable" | 13 bullets |
<!-- TE-S3 END OLD ROADMAP-3 -->
<!-- TE-S3 BEGIN NEW ROADMAP-3 -->
| 3 | Candidates | `docs/board/CANDIDATES.md` "Candidates — named, not yet owned" (moved out of `PROGRESS.md` by `TE-S3`) | 29 bullets — the `P9-F`-audited set with its verdicts, plus later gate additions |
| 4 | Standing obligations | `docs/board/STANDING_OBLIGATIONS.md` "Standing obligations — not blocks, but not forgettable" (moved out of `PROGRESS.md` by `TE-S3`) | 13 bullets |
<!-- TE-S3 END NEW ROADMAP-3 -->
```

### `README.md`

```text
<!-- TE-S3 BEGIN OLD README-1 -->
it has reached `origin` is recorded by `PROGRESS.md`'s `v4.0.0` tag obligation, not by
<!-- TE-S3 END OLD README-1 -->
<!-- TE-S3 BEGIN NEW README-1 -->
it has reached `origin` is recorded by the `v4.0.0` tag obligation in
[`docs/board/STANDING_OBLIGATIONS.md`](docs/board/STANDING_OBLIGATIONS.md), not by
<!-- TE-S3 END NEW README-1 -->
```

```text
<!-- TE-S3 BEGIN OLD README-2 -->
main --follow-tags` carried both (`PROGRESS.md`'s two tag obligations carry that push as
<!-- TE-S3 END OLD README-2 -->
<!-- TE-S3 BEGIN NEW README-2 -->
main --follow-tags` carried both (the two tag obligations in `docs/board/STANDING_OBLIGATIONS.md` carry that push as
<!-- TE-S3 END NEW README-2 -->
```

```text
<!-- TE-S3 BEGIN OLD README-3 -->
bringing them forward is a candidate row on [`PROGRESS.md`](PROGRESS.md). They are
<!-- TE-S3 END OLD README-3 -->
<!-- TE-S3 BEGIN NEW README-3 -->
bringing them forward is a candidate in [`docs/board/CANDIDATES.md`](docs/board/CANDIDATES.md). They are
<!-- TE-S3 END NEW README-3 -->
```

**Left as written, deliberately.** Decision records, evidence files, `CHANGELOG.md` history,
the CI ledger and `MILESTONE_2_MASTER_OUTLINE.md`'s register entries keep their "candidate in
`PROGRESS.md`" wording. They are frozen or historical, and the stub and the new files' headers
are what lead a reader from the old location to the new one.

## Method, in order

1. **Open** (X1). Model, helpers, precheck, git state. Nothing is edited before step 8.
2. **Window** (X2). Fewer than two blocks: stop, commit nothing.
3. **Probe** (X3).
4. **Sessions and copies** (X4).
5. **Scan and gate** (X5). On HOLD go to X6 and stop; on REVERT go to X7 and stop.
6. **The check record** (X8), committed locally on its own. This is the **named split point**.
7. **P0** (X9), detached.
8. **Views** (X10), then **the test file and the drill** (X11).
9. **The move and the round trip** (X12).
10. **The allowlist** (X13).
11. **The wording** (X14).
12. **P1, the parity step, P2, P3** (X15), then **the real-board checks** (X16).
13. **Evidence, the pointer commit, the staged set** (X17). Then `-WhatIf` and the detached
    close (X19). X18 applies to every script from step 4 on.

## Evidence shape

**`docs/verification/evidence/v2-te-s3-s2-check.txt`** is the check's record (X8), committed
before anything ships.

**`docs/verification/evidence/v2-te-s3-board-views.txt`** is the block's evidence. It is
machine-written: real output piped in, a hand header, and `RESULT` lines that restate their own
section's output. **Sections:**
1. Header: model, helpers, base, the six answers, and the check record's commit SHA and verdict.
2. Preconditions.
3. P0.
4. Views (X10).
5. Tests and drill (X11).
6. Move and round trip (X12).
7. Allowlist (X13).
8. Wording (X14).
9. Parity P1/P2/P3 (X15).
10. Real board (X16).
11. Staged set and settings (X17).
12. Scripts compiled (X18).
13. Deviations.
14. What this row does not establish.
15. Structural verification.

Then close-block's stanza.

**Section 14 must say four things:**
- The views change what a session **can** read cheaply, not what it **does** read. Whether
  sessions adopt `-Row` shows only in a later audit, and `0166` D2 gives this stage no window
  because burn-in cannot see a function-only change.
- The 25.4% byte share and any saving are measurements of the file, not of the bill.
- The check's verdict covers the release-line sessions it scanned, under that line's own
  `CLAUDE.md`.
- `0173` D3 is **not** touched: no skill-list change.

## Traps this row will meet

- **The f-string trap.** Any census or round-trip script that counts `b"\r"` inside f-string
  braces dies at compile time under the venv. Bind first, and `py_compile` before every launch
  (X18).
- **A redirected PowerShell child writes text in the OEM codepage.** That is why the views write
  bytes, and why the tests read bytes. `git diff` and a console read both hide it.
- **`Get-Content` defaults to ANSI in 5.1.** `board.ps1` already passes `-Encoding utf8`, and the
  tests' fixture writer must write bytes too, with the em-dash built from a code point.
- **A BOM-less `.ps1` with a literal non-ASCII character is corruption.** `board.ps1`, the test
  file and `verify-functions.ps1` stay pure ASCII, censused before each run.
- **A native command's embedded double quotes are mangled by 5.1.** Pass `-Row` ids and switches
  as plain tokens.
- **The Bash tool drops backslashes from an unquoted path.** Use forward slashes for every path
  handed to a native executable from Bash.
- **`grep -i` with two or more `-e` patterns aborts with exit 134 and prints nothing.** Always
  capture the exit code.
- **The transcript corpus is live.** Copy the window's files once, and scan the copies.
- **The claude-mem SessionStart injection names block ids.** That is why X4 classifies by
  directory and cwd, not by id counts.
- **The Edit tool can flip line endings.** Every file here is LF with CR 0, so byte-count after
  each edit (X14) and never trust `git diff`'s silence.
- **`fnmatch`'s `*` crosses a slash.** `docs/board/*` also admits a nested path under
  `docs/board/`. That is intended, and X13's sandbox shows it.
- **The digest is over the staged blob** (`0060`), so run `git add` first.
- **The close runs preflight.** Launch it detached with output to a file.
- **The reverse-drift window** runs from the pointer commit to the tick (F16).

## Budget

**~230k estimated.** The check is ~40k, views and tests with the drill ~70k, move and round trip
~25k, wording ~25k, parity ~15k, evidence ~40k and close ~15k. That sits inside `0161` D18's
200-300k ceiling and above its 200k target.

**The named split point is step 6.** The check record is committed there and every input sits
outside the scratchpad (`W`, `BK`). Append a `## Continuation from <session>` section to
**this** brief, which is allowlisted as the block's own, naming the verdict, the record's SHA
and `W`'s manifests. Continue in a fresh context. **Above 300k, split there regardless.** After
step 6, a split point is taken only at a clean staged state with the continuation section naming
every staged path and its blob digest.

## Halt conditions

- The session is not a Fable 5 model: stop and ask.
- Load-bearing precheck drift, meaning any fact other than F11, F12 and F15.
- The window is not full (X2): stop, not a halt; commit nothing.
- The probe does not report this project's memory index (X3).
- A main-directory session drove the release worktree (X4).
- The gate exits 2 or 3 (X5).
- HOLD (X6) or REVERT (X7): the designed stops.
- F3's census finds a row or a partial line in either range at execution (X12).
- Any OLD block occurs other than exactly once (X14). Never widen the match.
- The round trip fails after one clean redo. The redo is `git checkout --` on the three files,
  then the script again. Never patch.
- P0 against P1 is not empty, or P1 against P2 differs beyond the expected set (X15).
- Anything would touch a forbidden path, above all `.claude/settings.json` (`0173` D3).
- Two targeted fix attempts are spent.
