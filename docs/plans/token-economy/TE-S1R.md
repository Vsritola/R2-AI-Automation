# TE-S1R -- roll back TE-S1: one edit back to the pre-S1 blob, proven by TE-S1's own measurement as a difference, both invocation routes, the parity suite around it, and a record of what an S1 rollback is

```yaml
block: TE-S1R
lane: L4                  # .claude/settings.json, one new decision record, PROGRESS.md and the evidence. No product file, no control script, no CLAUDE.md. Lane L1 is not entered and frontend/** is untouched
dep: [TE-S1]
autonomy: attended
model: opus-5             # 0166 D13's Opus 5 for TE rows (0080 D5's default). Check the session model FIRST and record it. This row wires no hook and edits no CLAUDE.md, which is what put S5-S8 on Fable 5. A halt after two exhausted fix attempts carries "recommend elevation to Fable 5" (0134 D5 point 4). HELPERS: the question is the operator's and is never assumed; the put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0172)
records: ["0166 D2", "0166 D5", "0166 D9", "0166 D10", "0166 D12", "0166 D13", "0166 SO-1", "0085 D2", "0085 D3", "0080 D1", "0080 D2", "0080 D5", "0060", "0020 D6", "0020 D7", "0132", "0161 D18"]
read_set:
  docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md: [211, 235]   # 5.1 Revert: revert, re-run the suite, record; 6 the S1 revert-proof row
  docs/verification/evidence/v2-te-s1-skilloverrides.txt: [114, 331, 467, 673, 879, 988]   # 2 the spawn shape and call-1's definition; 3.3 invocability on both routes; 3.4 the listing method; 3.7 THE NUMBERS; 3.9 the structural method; 3.10 parity and the DEF-24 check
  docs/verification/evidence/v2-te-s2-memory-consolidation.txt: [415, 498, 584, 622, 647, 658]   # 3.5-3.10: W2, W4, parity, the SyntaxError census, the verdict, the X8 path
  docs/decisions/0166-the-token-economy-gate-nine-answers-ten-stages-ordered-by-risk-and-burn-in-spent-only-where-quality-can-degrade.md: [95, 167, 226, 254, 308, 414]   # D2 burn-in, D5 (S7's revert ONLY), D9, D10, D13 routing and records, the standing obligations
  docs/decisions/0172-p16r-o-every-error-response-lists-the-codes-its-operation-can-answer-derived-by-a-census-held-in-both-directions.md: [1, 30]   # the header shape and Helper line the new record copies
  .claude/settings.json: all                                        # the write target, 97 lines: the $comment history and the two hook blocks a bad edit takes down
  scripts/tools/verify-functions.ps1: [355, 395, 440]               # the sandboxed staged-check step, the preflight step, the hooks step. READ-ONLY
  PROGRESS.md: [507, 512, 513, 514, 515]                            # the Phase TE header, TE-S1, this row, TE-SYN, TE-S2
write_set:
  - .claude/settings.json          # the whole change: ONE edit back to f85ca95^'s blob (F3)
  - docs/decisions/0173-*.md       # this row's own record, operator 2026-09-15 (F13). PROGRESS.md and the evidence need no entry -- STANDING_ALLOWLIST covers them (F12)
forbidden:
  - CLAUDE.md
  - .claude/skills/
  - .claude/hooks/
  - scripts/                       # every control this row runs, the parity suite included; it may not also change one
  - docs/decisions/0166-*          # 0166 is cited, never amended; the new record states what it adds (a glob that cannot match 0173, F12)
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - docs/plans/token-economy/TE-S0.md
  - docs/plans/token-economy/TE-S1.md
  - docs/plans/token-economy/TE-S2.md   # re-authored by its own authoring session (operator answer a), never edited here
  - docs/plans/token-economy/te-s2/
  - docs/plans/token-economy/audit/
  - docs/plans/v2/                 # P16R-L.md carries TE-S1's append; P16R-L is done (F11) and its brief is history
  - MILESTONE_2_MASTER_OUTLINE.md
  - backend/
  - frontend/
  - contracts/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists, so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row. The tree at authoring is ahead 3 on 38084db (TE-S2's halt) over b8a9a38 (TE-S2's brief) over a9c8e51 (the v4.0.0 tag push's RC-4 verdict), with origin/main at 99be698, and this brief's commit makes it ahead 4. NONE of them is pushed alone: this row's close pushes all of them"
    at: 38084db
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?'
  - id: F2
    claim: "the rollback target is unchanged since TE-S1 shipped it: no commit after f85ca95 touched .claude/settings.json, its keys are $comment, skillOverrides, hooks in that order, skillOverrides is exactly {claude-api: off}, $comment holds 67 strings, and user scope carries no skillOverrides key (exit 1)"
    at: 38084db
    rederive: 'git log --oneline f85ca95..HEAD -- .claude/settings.json; echo exit=$?; python -c ''import json;d=json.load(open(".claude/settings.json",encoding="utf-8"));print(list(d),d.get("skillOverrides"),len(d["$comment"]))''; grep -n -e skillOverrides ~/.claude/settings.json; echo exit=$?'
  - id: F3
    claim: "operator answer (c) is reachable exactly: the stored blob at HEAD (6,288 bytes) with its first 40 $comment strings and its hooks object, re-serialised by json.dumps(indent=2) plus one newline, is BYTE-IDENTICAL to f85ca95^'s blob (3,867 bytes, sha256 cbefa96c86f908ea8fe0c4c7790abde5e86ef4050819f24c19d153a2764c7ac7). The pre-S1 $comment is a prefix of today's and the hooks objects are equal. So the rollback's strongest proof is one blob digest, not a reading of the file"
    at: 38084db
    rederive: 'python -c ''import json,hashlib,subprocess as s;g=lambda r:s.run(["git","show",r+":.claude/settings.json"],capture_output=True).stdout;h=g("HEAD");p=g("f85ca95^");dh=json.loads(h);dp=json.loads(p);n=len(dp["$comment"]);r=(json.dumps({"$comment":dh["$comment"][:n],"hooks":dh["hooks"]},indent=2)+chr(10)).encode();print("HEAD blob",len(h),hashlib.sha256(h).hexdigest());print("f85ca95^ blob",len(p),hashlib.sha256(p).hexdigest());print("keys HEAD",list(dh),"pre-S1",list(dp));print("comment",n,"->",len(dh["$comment"]),"prefix",dh["$comment"][:n]==dp["$comment"],"hooks_equal",dh["hooks"]==dp["hooks"],"restored_equals_pre_S1",r==p)'''
  - id: F4
    claim: "the region the ONE edit replaces is contiguous: line 42 is the previous last $comment string carrying the comma f85ca95 added, lines 43-69 are the 27 strings it added, line 70 closes the array, and lines 71-73 are the skillOverrides object; f85ca95's numstat for the file is 31 added, 1 removed. The file is LF in the INDEX with no attribute (printed). Its working-copy ending is a property of the checkout, not of the commit: the live tree measured w/lf at authoring, while a fresh worktree under core.autocrlf=true checks it out w/crlf -- precheck's first run reported exactly that as DRIFT, so the rederive prints only the index column. Either way X4's digest is over the staged blob, and the byte census is taken on the file actually edited (CLAUDE.md: treat every editing tool as a flipper)"
    at: 38084db
    rederive: 'git diff --numstat f85ca95^ f85ca95 -- .claude/settings.json; git ls-files --eol .claude/settings.json | cut -c1-4; git check-attr -a .claude/settings.json; echo attr_lines_above_none; sed -n "42p;43p;69,74p" .claude/settings.json'
  - id: F5
    claim: "TE-S1's own method and numbers, which this row takes from the evidence and never recomputes: every spawn was claude -p with --settings pointing at a file and --output-format json, stdin redirected; call-1 context is input_tokens + cache_creation_input_tokens + cache_read_input_tokens of the session's first assistant record, read from its own transcript; the prompt was 'Reply with exactly: ok'; and the shipped key measured control mean 67,446.3 (min 67,360, max 67,638, spread 278) against override mean 66,986.8 (min 66,927, max 67,172, spread 245), a difference of 459.5 tok with worst within-arm spread 278 and COMPLETE separation"
    at: 38084db
    rederive: 'sed -n "124p;127,130p;594p;716,720p" docs/verification/evidence/v2-te-s1-skilloverrides.txt'
  - id: F6
    claim: "what each invocation route printed under the key and without it, in TE-S1's evidence: the Skill tool under off returns is_error=True 'Skill claude-api is disabled for model invocation in skillOverrides settings'; the slash route under off returns 'Skill \"claude-api\" is disabled via skillOverrides. Remove the override from your settings to run it.'; without off the Skill tool returns is_error=None 'Launching skill: claude-api' and the slash route's transcript carries the command-name block for /claude-api"
    at: 38084db
    rederive: 'grep -n -e "is_error=True content=" -e "is disabled via skillOverrides. Remove" -e "content=.Launching skill: claude-api." -e "command-name>/claude-api<" docs/verification/evidence/v2-te-s1-skilloverrides.txt | cut -c1-150'
  - id: F7
    claim: "Git-Bash rewrites a colon-free slash argument before a native executable sees it: /claude-api reaches python.exe as C:/Program Files/Git/claude-api, and MSYS_NO_PATHCONV=1 leaves it as /claude-api. So the slash-route arm run from Bash without that guard silently tests the wrong string and looks exactly like 'the skill did not load'"
    at: 38084db
    rederive: 'python -c ''import sys;print(sys.argv[1:])'' /claude-api; MSYS_NO_PATHCONV=1 python -c ''import sys;print(sys.argv[1:])'' /claude-api'
  - id: F8
    claim: "since TE-S1's evidence commit 7e1a722 the repo-controlled preamble has not moved -- no commit touched CLAUDE.md or anything under .claude/ -- and the harness is still 2.1.240, the version TE-S1 measured under. What HAS moved is outside the repository and unmeasured: the user-scope MEMORY.md (17,101 bytes at authoring; no earlier size is recorded) and the claude-mem SessionStart injection, which differs per session. Both land in call-1 context, which is why operator answer (b) measures the rollback as a DIFFERENCE inside one batch and prints the absolute gap from 67,446.3 as information only"
    at: 38084db
    rederive: 'git log --oneline 7e1a722..HEAD -- CLAUDE.md .claude/; echo exit=$?; claude --version < /dev/null 2>&1 | head -1'
  - id: F9
    claim: "DEPLOYMENT_AND_VERIFICATION.md 5.1's Revert is 'Revert the stage, re-run the suite to prove the revert restored the prior behaviour, and record what happened', and 6's S1 row is 'call-1 context returns to its pre-S1 value in a probe session'. The suite is the parity suite (verify-functions.ps1), so this row runs it before AND after the edit -- TE-S1's own parity reports were untracked scratchpad files and are gone, so the before has to be taken here"
    at: 38084db
    rederive: 'sed -n "220,223p;243p" docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md'
  - id: F10
    claim: "no control reads .claude/settings.json (exit 1), so a bad edit is silent to every gate and only a spawned session can see it (DEF-24). The parity suite's hooks step spawns one session and reports whether each repo hook log gained lines; its staged-check step runs in a SANDBOX repo, so staging this row's files does not change the report; its board-check and stop-check steps read PROGRESS.md, so PROGRESS.md must not change between the two runs"
    at: 38084db
    rederive: 'grep -rn -e "settings.json" scripts/preflight.ps1 scripts/board.ps1 scripts/close-block.ps1 scripts/close-block.lib.ps1 scripts/stop-check.ps1 scripts/tools/brief_check.py scripts/tools/precheck.py scripts/tools/verify-functions.ps1; echo exit=$?; grep -n -e "STEP hooks" -e "A sandbox git repo, not the live index" -e "STEP preflight" -e "STEP board-check" scripts/tools/verify-functions.ps1'
  - id: F11
    claim: "nothing live depends on the key. The only brief under docs/plans/v2/, scripts/ or .claude/skills/ that names claude-api is P16R-L.md (TE-S1's forward-append telling that row to re-enable the skill for itself), and P16R-L is done -- that append is history, not an instruction a future row will execute"
    at: 38084db
    rederive: 'grep -n -e "^- \[x\] P16R-L | done" PROGRESS.md | cut -c1-40; grep -rl -e "claude-api" docs/plans/v2/ scripts/ .claude/skills/ | sort'
  - id: F12
    claim: "brief_check.py's STANDING_ALLOWLIST covers PROGRESS.md, PENDING_CI_RECORDS.md and docs/verification/evidence/*; path_matches treats a trailing slash as a prefix and a * or ? pattern as fnmatch; and staged-check tests forbidden BEFORE write_set. So docs/decisions/0166-* in forbidden cannot catch docs/decisions/0173-<slug>.md, no path sits in both lists, and .claude/skills/ and .claude/hooks/ cannot catch .claude/settings.json"
    at: 38084db
    rederive: 'sed -n "51,56p;487,496p;573,584p" scripts/tools/brief_check.py'
  - id: F13
    claim: "the next record number is 0173: the highest at authoring is 0172 and no 0173 exists (count 0, exit 1). 0172's Helper line carries the put-and-declined run at 71. No test or gate enumerates docs/decisions/, so adding a record changes no gate. If 0173 is taken when this row executes, that is a HALT -- the write_set names 0173 and renumbering would leave it"
    at: 38084db
    rederive: 'ls docs/decisions | sort | tail -1 | cut -c1-5; ls docs/decisions | grep -c -e "^0173-"; echo exit=$?; grep -n -o -e "put-and-declined run stays at [0-9]*" docs/decisions/0172-*.md'
  - id: F14
    claim: "close-block.ps1 takes the evidence filename from the proof:ev: field ALREADY on the row and falls back to a close transcript when it is proof:- -- so the pointer is set in a commit BEFORE the close. From that commit until the close ticks the row, board.ps1 -Check reports reverse drift (a not-done row naming an existing evidence file); that window is expected and the Stop guard may spend its once-per-session block on it"
    at: 38084db
    rederive: 'sed -n "304,312p" scripts/close-block.lib.ps1'
  - id: F15
    claim: "preflight Gate 9's frozen C# test RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping fails at random under a whole-suite run -- 2 of 12 whole-suite runs at P16-L, 0 of 10 alone -- and the PROGRESS.md candidate bullet recording it is LIVE and unowned. This row runs preflight three times (twice in the parity suite, once in the close)"
    at: 38084db
    rederive: 'grep -c -e "still fails at random under a whole-suite run" PROGRESS.md'
  - id: F16
    claim: "the gate this row answers: TE-S2's W2 and W4 both tested TOO-HIGH on SyntaxError alone, after the dry-run proved the test fires, and all six W4 hits carry Python 3.11's f-string-backslash message, two each in 9a36a515, 2157425d and 1f053906. Whether the key caused them is NOT measured, and this row does not measure it -- TE-SYN owns that"
    at: 38084db
    rederive: 'sed -n "630,633p;641p;650,654p" docs/verification/evidence/v2-te-s2-memory-consolidation.txt'
  - id: F17
    claim: "no record says what an S1 rollback is: 0166 D5 covers S7's revert only (accepted as a loss, not re-cut), and D13 lists TE-S0..S4 as covered by 0166 and S5..S9 as taking their own record, naming no rollback row. That silence is read as undetermined, not permitted -- which is why this row writes its own record (operator, 2026-09-15) and puts the retry question at execution"
    at: 38084db
    rederive: 'sed -n "167,171p;317,321p" docs/decisions/0166-*.md'
exit:
  - id: X1
    claim: "the session model is checked and recorded BEFORE anything else, the helper line is written from the latest record's ordinal, and precheck.py is captured at session open before any edit, every fact's output read against its claim. git status -sb and git log --oneline origin/main..HEAD are captured verbatim, so the commits the close will push are named from the tree, not from F1"
    proof: "the model id, the helper line, precheck's summary line with each fact's OK/DRIFT and any DRIFT explained or halted on, and the two git outputs"
  - id: X2
    claim: "the parity suite runs ONCE BEFORE any edit: scripts/tools/verify-functions.ps1 via powershell.exe, detached, output to a file (it runs preflight and a full .NET build). This is 5.1's before"
    proof: "the run's exit code, the report's line count and SHA-256 (UNTRACKED, labelled so per 0060), and its hooks step's lines quoted"
  - id: X3
    claim: "the rollback is ONE edit: a single Edit call replacing lines 42-73 (F4) with line 42 minus its trailing comma followed by the array's closing line, so the $comment strings f85ca95 added and the skillOverrides key leave together, as operator answer (c) chose. The result is valid JSON; NO other key or hook entry changes -- every top-level key except skillOverrides and $comment is structurally equal to the pre-edit blob (git show HEAD:.claude/settings.json), and the key order is the pre-edit order minus skillOverrides; and $comment equals the pre-edit $comment's first 40 strings. The operator's structural diff is over 'every key but skillOverrides'; $comment is taken out of it and given its own exact check only because answer (c) deletes 27 of its strings"
    proof: "the Edit call's old/new line counts; python json.load exit 0; the structural comparison printed key by key against the pre-edit blob; the $comment equality; a CR/LF/non-ASCII byte census of the working copy"
  - id: X4
    claim: "the file IS the pre-S1 file: after git add (the blob does not exist until staged, 0060), git show :.claude/settings.json | sha256sum equals git show f85ca95^:.claude/settings.json | sha256sum = cbefa96c86f908ea8fe0c4c7790abde5e86ef4050819f24c19d153a2764c7ac7; git diff --cached --quiet f85ca95^ -- .claude/settings.json exits 0; and git diff --cached --numstat reads 1 added, 31 removed -- f85ca95's 31/1 inverted"
    proof: "both digest commands with their output, the quiet diff's exit code, and the numstat line"
  - id: X5
    claim: "the parity suite runs ONCE AFTER the edit, detached, with PROGRESS.md unchanged since X2 (F10), and diffs to nothing against X2's report. Its hooks step shows both repo logs gained lines -- DEF-24's shape, because this file carries a blocking Stop hook. A diff confined to the preflight step's Gate 9 line goes to X12's Gate 9 procedure; any other diff is a HALT"
    proof: "the after run's exit code and SHA-256, diff's exit code with its output (empty on pass), and the after run's hooks-step lines quoted"
  - id: X6
    claim: "call-1 context returns to its pre-S1 value by TE-S1's own method (F5), as operator answer (b) set it: ONE batch of 12 alternating spawns after the edit, 6 in arm R (the rolled-back tree, --settings a scratchpad file holding {}) and 6 in arm S (the same tree, --settings a file holding {skillOverrides: {claude-api: off}}, which merges -- the S1 state without touching the tracked file), prompt 'Reply with exactly: ok'. PASS only when BOTH hold: the arms do not overlap (min R above max S), and mean(R) - mean(S) lies in 459.5 +/- 278, i.e. 181.5 to 737.5 inclusive, both numbers read from TE-S1's evidence 3.7 (F5), never recomputed. Printed and labelled INFORMATION, not gating: mean(R) - 67,446.3 and mean(S) - 66,986.8, the drift since TE-S1 (F8). A fail is a HALT, never a second batch"
    proof: "every value in run order with its arm and session id, both means, mins, maxes and within-arm spreads, the difference, the separation line, the two bound checks each with True/False, and the two information lines"
  - id: X7
    claim: "claude-api is back in the skill listing: the listing is asked TWICE per arm (R and S) by TE-S1's X2 method (evidence 3.4) with the prompt recorded verbatim; it is a model-behaviour read (the transcript does not carry the listing) and is labelled so. PASS when claude-api is in both R listings and neither S listing, R minus S is exactly [claude-api], and S minus R is empty"
    proof: "each listing's count and session id, the repeat agreement per arm, and both set differences"
  - id: X8
    claim: "claude-api is INVOCABLE again on both routes, read deterministically from each spawn's own transcript (TE-S1 3.3's reading), and the test is seen to FIRE: four spawns. R-model, prompt 'Use the Skill tool to invoke the skill named claude-api. Then reply with the first line of the instructions that skill gave you, verbatim.': a Skill tool_use for claude-api whose tool_result is not is_error=True and reads 'Launching skill: claude-api'. R-slash, prompt /claude-api under MSYS_NO_PATHCONV=1 (F7) or from PowerShell: the command-name block for /claude-api and the skill body in the transcript, and no 'disabled via skillOverrides' text anywhere in the run. S-model and S-slash, the same two under arm S's settings file: the two refusal strings F6 quotes"
    proof: "per spawn: the exact command line, the session id, and the transcript records or result string that decide it"
  - id: X9
    claim: "both repo hook logs gain a line in every freshly spawned session after the edit: for each batch (X6, X7, X8) each log's line count before and after, gaining at least one line per spawn. Fewer is a HALT (a silent hook after a settings edit is DEF-24); more is allowed only with the concurrent session that wrote it named. Both logs are gitignored, so git status proves nothing about them"
    proof: "git check-ignore -v over both logs, then per batch: spawns, smoke before/after/gained, stop-check before/after/gained"
  - id: X10
    claim: "this row's decision record, docs/decisions/0173-<slug>.md, is written AFTER X3-X9 pass, in 0172's header shape (Status, Date, Block, Model, the Helper line with its derived ordinal, Operator). BEFORE it is written, the question no record answers is put to the operator in plain language with options, pros and cons: may S1 -- claude-api off, or any skillOverrides key -- ever be tried again, and on what condition. The record states: what an S1 rollback is (the one edit back to f85ca95^'s blob, and X3-X9 as its proof, with the numbers); the retry answer verbatim; the operator's rulings this brief records (option A; answers a, b, c, d; TE-SYN before TE-S2; TE-S2 re-authored without TE-S1's gate; this record at execution); and, because TE-SYN's brief does not exist (0085 D3), the facts TE-SYN needs: the rollback's measured gap and that the SyntaxError attribution is still unmeasured. It amends no text of 0166, and says what it adds to it (two rows beyond D1's ten)"
    proof: "the question as put and the answer verbatim; the record's path; its section headings listed by grep; and its Helper line quoted"
  - id: X11
    claim: "PROGRESS.md gains, in the commit BEFORE the close: this row's proof pointer proof:ev:v2-te-s1r-rollback.txt (F14), and one sentence on TE-SYN's row naming record 0173 and the rollback's measured difference. The staged set is asserted by DERIVATION and holds exactly .claude/settings.json, docs/decisions/0173-<slug>.md, PROGRESS.md and docs/verification/evidence/v2-te-s1r-rollback.txt -- no *.db, -wal or -shm, nothing missing. brief_check.py staged-check prints PASS"
    proof: "git status --porcelain and git diff --cached --name-only verbatim, the staged-check verdict lines and its PASS line, the TE-SYN sentence quoted, and board.ps1 -Check's result before the pointer commit"
  - id: X12
    claim: "the close follows the working shape: close-block.ps1 -WhatIf reports PUSH; the close runs detached from Bash with an OS-level redirect to a file and a close-exit marker; it pushes EVERY local commit (a9c8e51, b8a9a38, 38084db, this brief's commit, the pre-close commit); RC-2's one watch is the script's own; RC-4's terminal state is ahead 1. A red Gate 9 on F15's test -- in X2's run, X5's run or the close's preflight -- is NOT this row's failure and is NEVER re-run blind: the test is run alone ten times, detached, output to a file (P16-L S15's shape: dotnet test frontend/AutomationAI.sln --configuration Release with a FullyQualifiedName filter on the test's name, the filter's spelling checked against dotnet test --help in session), the pass count recorded, and the result put to the operator. Any other gate failure takes the ordinary two-fix budget"
    proof: "the -WhatIf mode line, the close's exit code and stanza, git ls-remote origin refs/heads/main against the pushed SHA, git status -sb; and, only if Gate 9 went red, the ten-run count and the operator's answer"
evidence: v2-te-s1r-rollback.txt
```

## What this row is for

TE-S2's session ran TE-S1's 2-block burn-in gate and it returned **Revert**: `SyntaxError`
tested too high for luck in W2 and again in W4 (F16). TE-S2's brief forbade `.claude/`, so
it halted and put the rollback to the operator. **The operator ruled option A: roll back
TE-S1.** This row carries out that ruling. It removes the one key TE-S1 shipped (and the
comment lines added with it), proves the file is the pre-S1 file, and measures that the key's
effect is gone. It then writes the record no earlier record supplies: what an S1 rollback
is, and whether S1 may be tried again.

It is an **eleventh Phase TE row, not a stage**. It ships nothing new, and the operator
assigned it no burn-in (answer a).

## The operator's rulings this brief is built on (2026-09-15, at authoring)

Put as plain-language questions with options, pros and cons. Every answer below is binding
and is not re-put. Numbers inside a chosen option bind too.

| Question | Answer | Where it binds |
|---|---|---|
| TE-S2's gate returned Revert. What now? | **Option A: roll back TE-S1** (ruled before this session; not re-put) | the whole row |
| (a) After the rollback, what does TE-S2 do? | **Re-author TE-S2's brief without TE-S1's gate**, and *"We also need to resolve SyntaxErrors, even if it's a dedicated session"* | PROGRESS.md: TE-S2's `dep` and note; no burn-in here |
| (a, follow-up) Where does the SyntaxError work go? | **Its own row, `TE-SYN`, after TE-S1R and before TE-S2** (TE-S2 waits for it) | PROGRESS.md: the TE-SYN row; X10's carry |
| (b) How big is the proof, and what counts as returned? | **6+6 alternating spawns as a difference.** No overlap between the arms, the gap within **459.5 ± 278** of TE-S1's measurement, `claude-api` back in the listing; the absolute gap from 67,446.3 printed as information only | X6, X7 |
| (c) The 27 comment lines f85ca95 added | **Remove them all.** The file goes back byte for byte to its pre-TE-S1 form | X3, X4 |
| (d) The SyntaxError census as a candidate bullet | **Yes, now.** The follow-up answer placed those facts in `TE-SYN`'s row text instead, because a row is ownership and a candidate bullet is not | PROGRESS.md: the TE-SYN row |
| Does this row take its own decision record? | **Its own record, written at execution.** It says what an S1 rollback is and whether S1 may be retried, asking the operator if needed | X10; `docs/decisions/0173-*.md` in `write_set` |

## What no record decides, and this brief does not decide either

- **Whether S1 may ever be retried.** `0166` D5's "accepted as a loss, not re-cut" covers
  S7 only (F17). That applies to `claude-api: off` and to the untaken `name-only` branch
  TE-S1's candidate bullet describes. **X10 puts this to the operator. It is not assumed in
  either direction.**
- **Whether the key caused the SyntaxErrors.** The six hits are Python 3.11's f-string
  backslash error, and nothing links them to a skill listing by construction. This row
  measures context and invocability, not that rate. `TE-SYN` owns the question.

## Method, in order (the order is load-bearing)

1. **Model, helpers, precheck, git state** (X1). Nothing is edited before step 4.
2. **Parity suite, run #1** (X2). Launch it detached:
   `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/tools/verify-functions.ps1`,
   redirected to a scratchpad file. Read its own header for arguments before running it;
   do not supply flags from memory.
3. **Write the two probe settings files** into the scratchpad with the Write tool:
   `r.json` = `{}` and `s.json` = `{"skillOverrides": {"claude-api": "off"}}`.
4. **The ONE edit** (X3). Then the structural checks, `git add .claude/settings.json`, and
   the blob digest (X4).
5. **Parity suite, run #2** (X5), with PROGRESS.md untouched since run #1, then `diff`.
6. **The probe batches after the edit.** Record the hook-log counts around each batch (X9):
   - listing, 2 per arm (X7);
   - context, 12 alternating R,S,R,S... (X6);
   - invocability, 4 spawns (X8).
7. **The retry question, then record 0173** (X10).
8. **Evidence, pointer, and the TE-SYN sentence** (X11). Commit, then `-WhatIf`, then the
   detached close (X12).

**The spawn, exactly as TE-S1 ran it (F5).** Run from the repo root:

```bash
claude -p "Reply with exactly: ok" --settings "$SCRATCH/r.json" --output-format json < /dev/null > "$SCRATCH/ctx-r-1.json"
```

- Read `session_id` from that JSON. The transcript is
  `~/.claude/projects/C--Users-maddv-Projects-R2-AI/<session_id>.jsonl`.
- **Call-1** is `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` of
  its first `assistant` record's `usage`.
- Write the batch harness with the **Write tool**, never a heredoc (a heredoc halves
  backslash pairs). Keep its Python free of f-strings that hold a backslash: that is the
  very error this gate counted.

**The slash arm** (F7):

```bash
MSYS_NO_PATHCONV=1 claude -p "/claude-api" --settings "$SCRATCH/r.json" --output-format json < /dev/null
```

## The edit, exactly

`Edit` on `.claude/settings.json`, one call:

- **`old_string`**: from line 42, `    "work teaches the operator to disable the whole suite.",`,
  through line 73, `  },` (the `skillOverrides` object's close).
- **`new_string`**: two lines: `    "work teaches the operator to disable the whole suite."`
  and `  ],`.

The line after the edit region must still read `  "hooks": {`. F3 proves this result is
`f85ca95^`'s blob. **X4's digest is the proof. A visual read of the file is not.** If the
digest differs, restore the working copy from HEAD (`git checkout -- .claude/settings.json`)
and redo the one edit. Never patch a near-miss.

## Evidence shape

`docs/verification/evidence/v2-te-s1r-rollback.txt`. It is machine-written: real output
piped in, a hand header, and `RESULT` lines that restate their own section's output.

**Sections:**
1. Header: model, helpers, base, the rulings.
2. Preconditions (precheck, git state).
3. Parity #1.
4. The edit and the structure.
5. The blob digest.
6. Parity #2 and the diff.
7. Listing.
8. Context.
9. Invocability.
10. Hook logs.
11. The retry question and record 0173.
12. Board and staged set.
13. Deviations.
14. What this row does not establish.
15. Structural verification.

Then close-block's stanza.

**Section 14 must say three things:**
- The difference measurement proves the key's **effect** is gone under today's preamble.
  It does not prove today's call-1 equals 10 September's, because the memory index and the
  claude-mem injection moved (F8).
- The listing is a model-behaviour read.
- Whether the SyntaxError rise was caused by the key is **not** established. That is
  `TE-SYN`'s.

No transcript excerpt beyond the decisive records X8 names, and no memory text, enters the
evidence.

## Traps this row will meet

- **`/claude-api` from Git-Bash tests the wrong string** unless `MSYS_NO_PATHCONV=1` is set
  (F7).
- **`grep -i` with two or more `-e` patterns aborts with exit 134 and prints nothing.** Use
  one pattern per call or no `-i`, and always capture the exit code.
- **Edit is a line-ending flipper by default** (CLAUDE.md). This file is LF, so a flip is
  harmless, but the byte census is taken regardless.
- **The digest must be taken over the staged blob**, not the working copy (`0060`).
  `git add` comes first.
- **Each spawn waits on stdin** unless it is redirected from `/dev/null`.
- **Python's stdout is cp1252 when redirected.** Call `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`
  before printing any transcript text.
- **Invoking `claude-api` loads a large skill.** TE-S1's p7/p8 arms did it inside a `-p`
  session without trouble. Keep its prompt exactly, and do not ask the model to explore.
- **The parity suite and the close each run preflight.** Launch them detached with output
  to a file; a foreground run outruns 600 s.
- **The reverse-drift window** between the pointer commit and the tick (F14).
- **The `claude-mem` SessionStart injection may say what to push first.** It is not
  authoritative: the close pushes all local commits (F1).

## Budget

**~150k estimated**, under `0161` D18's 200k target. The two parity runs and ~22 spawns cost
wall time (~40-60 minutes), not context: each returns a handful of numbers.

**Named split point:** after step 6. At that point the edit is staged and every probe result
exists. Copy the captures out of the scratchpad to
`C:/Users/maddv/R2-AI-Backups/te-s1r-<UTC YYYYMMDD>/` and record their SHA-256 (untracked,
labelled). Then append a `## Continuation from <session>` section to **this** brief (it is
allowlisted as the block's own), naming those paths and digests, and continue in a fresh
context in the same working tree. Above the 300k ceiling, halt and split there regardless.

## Halt conditions

- **Pre-edit:** load-bearing precheck drift (F2 or F3 changed); record number 0173 is taken
  (F13).
- **The edit:** X3's structure or X4's digest fails after one clean redo.
- **The two runs:** the parity diff is non-empty outside the Gate 9 procedure (X5). Or a
  hook log gains fewer lines than spawns (X9).
- **The measurements:** X6 fails either bound (never a second batch); X7's listing
  difference is anything but exactly `claude-api`; or X8's R arms do not load the skill, or
  its S arms do not refuse.
- **`--settings` stops merging:** arm S does not refuse. Then the measurement design is
  void.
- **Two targeted fix attempts are spent:** halt with *"recommend elevation to Fable 5"*.

## Continuation from session 3cc74635-53b9-4720-ab9b-d2710a12c28d (2026-09-15, Opus 5, solo)

Written at this brief's **named split point** (Budget, after Method step 6), on the operator's
ruling below. A fresh Opus 5 context continues **in the same working tree from Method step 7**.
Nothing above step 7 is re-run: no second parity run, no second probe batch.

**Model and helpers.** `claude-opus-5`, checked and recorded first. Helpers: the operator's
opening line forbade them (*"Solo no helpers"*, the prompt-FORBIDS form); none used; the
put-and-declined run stays at 71.

**Operator rulings AT EXECUTION, verbatim answers (AskUserQuestion, 2026-09-15).** Both bind
and are not re-put. Record 0173 carries them beside the authoring rulings.

1. **X9's halt** -- answer: *"Prove it, then decide (Recommended)"*. The option as put: run ONE
   extra zero-turn session on the rolled-back file; if stop-check again gains 0 while the
   startup log gains 1, record the cause as measured and carry on; if stop-check gains 1, the
   halt stands.
2. **The split** -- answer: *"Split at the named point (Recommended)"*: back up the captures,
   write this section, finish (the retry question, record 0173, evidence, close) in a fresh
   session.

**State of the tree at the split -- re-derive it, do not trust this text.** `## main...origin/main
[ahead 4]`, HEAD `0092868`, origin/main `99be698`. `.claude/settings.json` is **STAGED** (the one
edit) and this brief is modified by this section (unstaged). `PROGRESS.md` is untouched: its
working-copy sha256 was `f1f687c03ce2...` at both parity runs and at the edit. No commit, no
ledger entry, no push.

**Captures: `C:/Users/maddv/R2-AI-Backups/te-s1r-20260915/`** -- 78 files; `MANIFEST.sha256` (77
entries) digests to `8c43225c494f8ee738617a7ebae38d4f12c787563bf1d994f4bfd2934af0026a`. All
UNTRACKED (`0060`): reproducible only alongside the files. The scratchpad originals are
session-local and will not survive. Assemble the evidence from the backup copies.

| capture | sha256 | proves |
|---|---|---|
| `precheck.txt` | `ef60a49819a5286c90f0f29e22739109f26bffdc02867c9e1421bb4b69ef4526` | X1 |
| `parity1.txt` | `508547de5ea6ad0f940b38ec1754055a6bc87e5c109f2e8f754b9543b4d68c28` | X2 |
| `x3x4.txt` | `9ff0d5ee86bdf61caca96f9189ea11bb439b7a823a9f7c7ccd177da6a33096ea` | X3, X4 |
| `parity2.txt` | `508547de5ea6ad0f940b38ec1754055a6bc87e5c109f2e8f754b9543b4d68c28` | X5 |
| `x5-parity.txt` | `989a81cfe8d1b2180ec4c9bd32cc553ecc1b0849269cceaf67dd017c57f08244` | X5 |
| `x7-listing.txt` | `3a8c397a1c13e427d1c4da3b316ac2d07ad5642b10f7078d7f43338e9819a740` | X7, X9 |
| `x6-context.txt` | `4aaaf7f0d643ba08f4a475f08e8b55c2a8da8034eb2116c46ba5b6f1525d3c22` | X6, X9 |
| `x8-invoke.txt` | `af69526977c0dd93c6599627028841ce1829f26fd67704c829bb84eacf65f4c2` | X8, X9 |
| `x9-diagnostic.txt` | `21a0be79e69976268bc80441cb55611896cca0a3dde67fb3104306803b8d5f09` | X9 ruling 1 |
| `probes.sh` | `dfaffef8db0710a32865f8f4161c05ca2e9a81ec7919d765590868cbbe21c510` | the harness |
| `analyze.py` | `4d2f5f780b0514e05020dc3e3086ff35e541930f57af657ce3c223e700fb6bad` | the analyzer |

Also in the backup: `x1-git.txt`, `x3-pre-census.txt`, `settings-pre-edit-HEAD.json`,
`parity{1,2}.{start,exit,err}`, `probe-settings.txt`, `r.json`, `s.json`, `batch-*.log`,
`x9-logtail.txt`, and `probes/` (every spawn's JSON, stderr, `runs-*.tsv`, `hooks-*.txt`).

**Results, each read from its capture.**

- **X1.** precheck `17 OK, 0 DRIFT`, exit 0, every output read against its claim (F17's `A-circumflex`
  mojibake is precheck's cp1252 display of an em-dash, not drift). **A precheck re-run now WOULD
  DRIFT on F2 and F4**, because the edit sits in the working tree: the session-open capture is
  X1's proof; do not re-run it as a gate.
- **X2.** Parity #1: exit 0, 99 lines, sha256 `508547de...`; preflight 10 of 10 gates passed
  (Gate 9 `.NET Tests` green); hooks step `True`/`True`; mode line `Close mode: PUSH`.
- **X3.** `json.load` ok; keys `['$comment', 'hooks']` = the pre-edit order minus `skillOverrides`;
  `hooks` structurally equal to the pre-edit blob; `$comment` 67 -> 40 and equal to the pre-edit
  first 40. Working copy `bytes=3867 CR=0 LF=67 nonascii=0` (pre-edit `6288`, `CR=0`, `LF=97`).
  The Edit call replaced 32 lines with 2.
- **X4.** `git show :.claude/settings.json | sha256sum` = `git show f85ca95^:.claude/settings.json |
  sha256sum` = `cbefa96c86f908ea8fe0c4c7790abde5e86ef4050819f24c19d153a2764c7ac7`; both 3,867
  bytes; `git diff --cached --quiet f85ca95^` exit 0; numstat `1 31`.
- **X5.** Parity #2: exit 0, sha256 `508547de...` (identical), `diff_exit=0` with empty output;
  hooks step `True`/`True`; Gate 9 green. No Gate 9 procedure was needed.
- **X7** (batch 1 of 3). R `47` names twice, S `46` twice; repeat agreement complete in both arms;
  R minus S `['claude-api']`, S minus R `[]`. PASS.
- **X6** (batch 2). R n=6 mean `67822.0` (min 67780, max 67865, spread 85); S n=6 mean `67372.0`
  (min 67316, max 67402, spread 86); **difference `450.0` tok**; separation COMPLETE; both bounds
  True. PASS. Information only: `+375.7` (R vs 67,446.3) and `+385.2` (S vs 66,986.8).
- **X8** (batch 3). 4 of 4 PASS: R-model `Launching skill: claude-api` (`is_error=None`); R-slash
  the `/claude-api` command-name block and the skill body, no `disabled via skillOverrides` text;
  S-model `is_error=True` with the model refusal; S-slash the slash refusal at `num_turns=0`.
- **X9.** `git check-ignore -v`: `.gitignore:73` for `.smoke.log`, `.gitignore:41` (`*.log`) for
  `.stop-check.log`. Batches: listing smoke +4 / stop +4 (4 spawns); context +12 / +12 (12);
  invoke +4 / **+3** (4). The missing stop line is `inv-S-slash`: `num_turns=0`, 0 assistant
  records, the refusal handled as a `local_command` system record -- **the brief's HALT fired and
  was put to the operator (ruling 1).** The diagnostic, ONE spawn:
  `MSYS_NO_PATHCONV=1 claude -p "/te-s1r-no-such-skill" --settings <scratchpad>/r.json` ->
  `Unknown command: /te-s1r-no-such-skill`, `num_turns=0`, 0 assistant records, **smoke_gained=1,
  stopcheck_gained=0**. So, measured: **a session that never reaches the model fires SessionStart
  but not Stop, with or without the key.** Totals: SessionStart fired in all 21 fresh spawns
  (20 batch + the diagnostic) and in parity #2's hooks-step spawn; Stop fired in all 19 batch
  spawns that reached the model and in parity #2's; it fired in neither zero-turn spawn.

**Deviations so far -- carry them into the evidence's section 13.**

1. **The listing prompt** is not in TE-S1's evidence; it was taken verbatim from TE-S1's own
   session transcript (`20f79c48`): *List every skill available to you, by exact name, one per
   line, with no other text and no commentary.*
2. **The model-route X8 spawns carry `--allowedTools Skill`**, as TE-S1's `p5` did (same
   transcript). X8's text names only the prompt.
3. **One diagnostic spawn beyond the three batches**, on operator ruling 1.
4. **X9 as worded** ("at least one line per spawn") did not hold for the zero-turn S-slash arm;
   disposed by ruling 1 on the measured cause. Record 0173 should say what X9 actually proves.
5. **The split, and this section** -- so the staged set gains a FIFTH path, this brief (the
   block's own brief is on brief_check's allowlist), beyond X11's four.

**What remains, in the brief's order.**

- **Step 7.** Re-check that `0173` is free. Put the retry question (X10) in plain language with
  options, pros and cons, and record the answer verbatim. Then write
  `docs/decisions/0173-<slug>.md` in `0172`'s header shape, with the Helper line in the
  prompt-FORBIDS form at 71. It must carry: what an S1 rollback is (the one edit, X3-X9 with the
  numbers above, and the zero-turn Stop finding); the retry answer; the authoring rulings (option
  A; answers a, b, c, d; TE-SYN before TE-S2; TE-S2 re-authored without the gate; this record at
  execution); the two execution rulings above; and the facts TE-SYN needs (the measured gap of
  450.0 tok, and that the SyntaxError attribution is still unmeasured). It amends no text of
  0166 and says what it adds (two rows beyond D1's ten).
- **Step 8.** Build the evidence file `docs/verification/evidence/v2-te-s1r-rollback.txt` from
  the backed-up captures (the brief's 15 sections).
  - Take `board.ps1 -Check` BEFORE the pointer edit.
  - `PROGRESS.md`: add `proof:ev:v2-te-s1r-rollback.txt` to TE-S1R's row and one sentence to
    TE-SYN's row naming record 0173 and the measured 450.0 tok.
  - Stage exactly five paths: the settings file, 0173, `PROGRESS.md`, the evidence file and this
    brief. `staged-check` must print PASS.
  - Commit with `git commit -F` from a BOM-free message file.
  - `-WhatIf` must report PUSH.
  - Run the close detached from Bash with a close-exit marker. The terminal state is ahead 1.
  - A red Gate 9 goes to X12's ten-run procedure.
- **After the close.** Update the token-economy memory and its `MEMORY.md` line.

**Observed, information only -- never cite it as evidence.** The instant the edit landed, this
interactive session's harness re-listed `claude-api` among the available skills. That was a
harness reminder, not a capture.
