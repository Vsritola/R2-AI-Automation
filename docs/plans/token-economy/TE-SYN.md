# TE-SYN -- resolve the `SyntaxError` rise with a rule, not a study: one approved sentence in `CLAUDE.md` Platform facts, the rule proven true on this machine, and a short record of what that leaves of `0173`'s retry condition

```yaml
block: TE-SYN
lane: L4                  # CLAUDE.md (one inserted bullet), one new decision record, PROGRESS.md and the evidence. No product file, no control script, no settings file, no memory note. Lane L1 is not entered and frontend/** is untouched
dep: [TE-S1R]
autonomy: attended
model: fable-5            # the operator at authoring, 2026-09-15, on 0166 D13's routing of CLAUDE.md edits to Fable 5 (that file carries the halt rule and the safety-critical list). Check the session model FIRST and record its id: a session that is not a Fable 5 model STOPS and asks, and does not proceed on another model. A halt after two exhausted fix attempts is a halt. HELPERS: the question is the operator's and is never assumed; the put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0173)
records: ["0173 D3", "0173 D5", "0173 SO-1", "0173 SO-2", "0166 D2", "0166 D12", "0166 D13", "0085 D2", "0085 D3", "0080 D1", "0080 D2", "0060", "0020 D6", "0020 D7"]
read_set:
  CLAUDE.md: [256, 286, 294]                                        # Platform facts heading; the Python-literal bullet this one follows; the CRLF bullet it precedes
  docs/decisions/0173-te-s1r-an-s1-rollback-is-one-edit-back-to-the-pre-s1-file-proven-as-a-measured-difference-and-no-skill-list-change-returns-until-te-syn-clears-it.md: [1, 147, 211, 230, 260]   # header shape the new record copies; D3 the retry rule; D5; the carry for TE-SYN; the standing obligations
  docs/decisions/0166-the-token-economy-gate-nine-answers-ten-stages-ordered-by-risk-and-burn-in-spent-only-where-quality-can-degrade.md: [95, 308, 414]   # D2 burn-in; D13 routing and records; the standing obligations
  docs/verification/evidence/v2-te-s2-memory-consolidation.txt: [622]   # 3.8: the six W4 hits, their message, their sessions
  PROGRESS.md: [507, 514, 515]                                      # the Phase TE header, this row, TE-S2
  scripts/close-block.lib.ps1: [304]                                # the proof-pointer read. READ-ONLY
write_set:
  - CLAUDE.md                      # the whole change: ONE inserted bullet, the sentence below, verbatim (F2)
  - docs/decisions/0174-*.md       # this row's short record, operator 2026-09-15 (F7). PROGRESS.md and the evidence need no entry -- STANDING_ALLOWLIST covers them (F12)
forbidden:
  - .claude/                       # settings.json and every skill: no skill-list change of any kind (0173 D3, SO-1)
  - scripts/                       # every control this row runs; it may not also change one
  - docs/decisions/0166-*          # cited, never amended (a glob that cannot match 0174, F12)
  - docs/decisions/0173-*          # cited, never amended; 0174 says what it leaves of D3
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - docs/plans/token-economy/TE-S0.md
  - docs/plans/token-economy/TE-S1.md
  - docs/plans/token-economy/TE-S1R.md
  - docs/plans/token-economy/TE-S2.md   # re-authored by its own authoring session; the carry goes on its PROGRESS.md row (X6)
  - docs/plans/token-economy/te-s2/
  - docs/plans/token-economy/audit/
  - docs/plans/v2/
  - MILESTONE_2_MASTER_OUTLINE.md
  - backend/
  - frontend/
  - contracts/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists (exit 1), so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row. The tree at authoring is ahead 1 on 9446874 (the RC-4 verdict of the 3050775 verdict push) with origin/main at d50781c; this brief's commit makes it ahead 2. Neither is pushed alone: this row's close pushes all local commits"
    at: 9446874
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?'
  - id: F2
    claim: "the insertion point: no commit after 9446874 touched CLAUDE.md; line 286 opens the Python-literal bullet, line 293 closes it ('been sitting in PROGRESS.md since P6-B; P7R-A removed it.'), and line 294 opens the CRLF bullet. The file is LF in the index with no attribute, and the stored blob at 9446874 is 32,770 bytes, CR 0, LF 452. So the new bullet goes between 293 and 294, and after it the blob holds LF 463 and CR 0"
    at: 9446874
    rederive: 'git log --oneline 9446874..HEAD -- CLAUDE.md; echo exit=$?; sed -n "286p;293p;294p" CLAUDE.md | cut -c1-80; git ls-files --eol CLAUDE.md | cut -c1-4; git check-attr -a CLAUDE.md; echo attr_lines_above_none; git show 9446874:CLAUDE.md | python -c "import sys;d=sys.stdin.buffer.read();print(chr(98)+chr(108)+chr(111)+chr(98),len(d),chr(67)+chr(82),d.count(bytes([13])),chr(76)+chr(70),d.count(bytes([10])))"'
  - id: F3
    claim: "the rule is TRUE on this machine: a two-line file whose second line is print(f\"CR={d.count(b'\\r')}\") fails to compile under the repo venv (Python 3.11.15) with 'SyntaxError: f-string expression part cannot include a backslash', exit 1, and compiles under bare python (Python 3.13.12), exit 0. Bare python is C:/Users/maddv/.local/bin/python.exe in both Bash and PowerShell (measured at authoring, not printed here), and 3.13 cannot import the backend's packages (No module named 'fastapi', measured at authoring) -- which is why the sentence tells sessions to compile with the interpreter that will run the script, not to switch interpreters"
    at: 9446874
    rederive: 'T=$(mktemp --suffix=.py); python -c ''import sys;q=chr(39);open(sys.argv[1],"w").write("d = b"+q+"a"+q+chr(10)+"print(f"+chr(34)+"CR={d.count(b"+q+chr(92)+"r"+q+")}"+chr(34)+")"+chr(10))'' "$T"; sed -n 2p "$T"; /c/Users/maddv/Projects/R2-AI/.venv/Scripts/python.exe -c ''import sys;compile(open(sys.argv[1]).read(),"fixture","exec")'' "$T" 2>&1 | tail -1; echo venv_exit=${PIPESTATUS[0]}; python -c ''import sys;compile(open(sys.argv[1]).read(),"fixture","exec")'' "$T"; echo bare_exit=$?; /c/Users/maddv/Projects/R2-AI/.venv/Scripts/python.exe --version; python --version; rm -f "$T"'
  - id: F4
    claim: "INFORMATION, NOT A CLEARANCE: the mistake predates TE-S1. A raw text scan of the main transcript corpus -- every session whose first timestamp precedes f85ca95 (2026-09-10T04:19:05Z), counting JSONL lines that carry both the message and tool_result -- finds 12 sessions and 14 lines, the first at 2026-08-14T13:24:48 (5b1e5087) and the last in bc742339 (2026-09-09, P16R-B's session). This is NOT quality_scan.py's scoped rule and NOT a rate test, so it clears nothing under 0173 D3; it is also NOT load-bearing -- the corpus is live and outside the repository, so a drift here is recorded, never halted on"
    at: 9446874
    rederive: 'python -c ''import glob,os,re;D=os.path.expanduser("~/.claude/projects/C--Users-maddv-Projects-R2-AI");E="2026-09-10T04:19:05";P="f-string expression part cannot include a backslash";Q=chr(34);RX=re.compile(Q+"timestamp"+Q+":"+Q+"([^"+Q+"]{19})");F=lambda p:next((m.group(1) for L in open(p,encoding="utf-8",errors="replace") for m in [RX.search(L)] if m),"");H=sorted((t,os.path.basename(p)[:8],n) for p in glob.glob(D+"/*.jsonl") for t in [F(p)] if t and t<E for n in [sum(1 for L in open(p,encoding="utf-8",errors="replace") if P in L and "tool_result" in L)] if n);[print(*h) for h in H];print("sessions",len(H),"lines",sum(h[2] for h in H),"first",H[0][0] if H else "-")'''
  - id: F5
    claim: "0173 D3's rule, which this row's brief must carry (0173 SO-2): no row changes the AI's skill list, off or name-only alike, unless BOTH TE-SYN has found a cause for the SyntaxError rise other than the skill-list change AND the rate is back to normal; even then a new approved row with a 2-block watch; if TE-SYN cannot tell either way, the answer is no until the operator decides again. SO-1: a brief proposing any skill-list change cites D3 and shows TE-SYN's clearance, or its session halts"
    at: 9446874
    rederive: 'sed -n "177,186p;262,266p" docs/decisions/0173-*.md'
  - id: F6
    claim: "0166 D13 routes the two CLAUDE.md-editing stages (S7, S8) to Fable 5 because they edit the file that carries the halt rule and the safety-critical list, and says that puts them inside 0020 decision 6 whatever the diff looks like; it gives S5-S9 their own records. That reasoning, not a rule naming TE-SYN, is why the operator chose Fable 5 and a record for this row"
    at: 9446874
    rederive: 'sed -n "310,321p" docs/decisions/0166-*.md'
  - id: F7
    claim: "the next record number is 0174: the highest at authoring is 0173 and no 0174 exists (count 0, exit 1). 0173's Helper line carries the put-and-declined run at 71. If 0174 is taken when this row executes, that is a HALT -- the write_set names 0174"
    at: 9446874
    rederive: 'ls docs/decisions | sort | tail -1 | cut -c1-5; ls docs/decisions | grep -c -e "^0174-"; echo exit=$?; grep -n -o -e "put-and-declined run stays at [0-9]*" docs/decisions/0173-*.md'
  - id: F8
    claim: "no gate reads CLAUDE.md's content: preflight.ps1 does not name it (exit 1), and every mention under backend/tests is prose in a comment or docstring (six lines, printed). So the inserted bullet changes no preflight result; the close's own preflight is the proof"
    at: 9446874
    rederive: 'git grep -n -e CLAUDE.md -- scripts/preflight.ps1; echo exit=$?; git grep -n -e CLAUDE.md -- backend/tests | cut -c1-90'
  - id: F9
    claim: "the board: TE-S1R is done, this row is todo on dep TE-S1R, and TE-S2 is blocked on dep TE-SYN -- so nothing on main can run before this row closes, and no burn-in window after it could fill before TE-S2 (the reason this row takes none)"
    at: 9446874
    rederive: 'grep -n -e "^- \[x\] TE-S1R | done" -e "^- \[ \] TE-SYN | todo" -e "^- \[ \] TE-S2 | blocked" PROGRESS.md | cut -d"|" -f1-4'
  - id: F10
    claim: "close-block.ps1 takes the evidence filename from the proof:ev: field ALREADY on the row and falls back to a close transcript when it is proof:- -- so the pointer is set in a commit BEFORE the close; from that commit until the tick, board.ps1 -Check reports reverse drift, which is expected"
    at: 9446874
    rederive: 'sed -n "304,312p" scripts/close-block.lib.ps1'
  - id: F11
    claim: "preflight Gate 9's frozen C# test RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping fails at random under a whole-suite run, and the PROGRESS.md candidate bullet recording it is LIVE (count printed). The close runs preflight once"
    at: 9446874
    rederive: 'grep -c -e "still fails at random under a whole-suite run" PROGRESS.md'
  - id: F12
    claim: "brief_check.py's STANDING_ALLOWLIST covers PROGRESS.md, PENDING_CI_RECORDS.md and docs/verification/evidence/*; a * pattern is fnmatch and a trailing slash a prefix; staged-check tests forbidden BEFORE write_set. So 0166-* and 0173-* cannot catch 0174-<slug>.md, .claude/ cannot catch CLAUDE.md, and no path sits in both lists"
    at: 9446874
    rederive: 'sed -n "51,56p;487,496p;573,584p" scripts/tools/brief_check.py'
exit:
  - id: X1
    claim: "the session model is checked and recorded BEFORE anything else and is a Fable 5 model (otherwise STOP and ask); the helper line is written from the latest record's ordinal; precheck.py is captured at session open before any edit, every fact's output read against its claim (F4 drift is recorded, not halted on); git status -sb and git log --oneline origin/main..HEAD are captured verbatim"
    proof: "the model id, the helper line, precheck's summary line with each fact's OK/DRIFT and any DRIFT explained or halted on, and the two git outputs"
  - id: X2
    claim: "the rule is proven true IN SESSION with the literal command the sentence names: a scratchpad fixture written with the Write tool, whose second line is the sentence's own example print(f\"CR={data.count(b'\\r')}\") after data = b'a', gives .venv/Scripts/python.exe -m py_compile <fixture> a non-zero exit with 'f-string expression part cannot include a backslash', and python -m py_compile <fixture> (bare, 3.13) exit 0"
    proof: "both command lines, both exit codes, the venv run's last line, and both --version lines"
  - id: X3
    claim: "the insert script is written with the Write tool and compiled FIRST with .venv/Scripts/python.exe -m py_compile (exit 0 captured) -- the rule applied to its own edit. It reads CLAUDE.md as BYTES, asserts line 293 ends with 'removed it.' and line 294 begins '- **Three ways to silently convert', takes the sentence from git show HEAD:docs/plans/token-economy/TE-SYN.md (the lines strictly between this brief's two SENTENCE markers, never from a shell string or heredoc), inserts those bytes after line 293 with LF endings, and writes bytes back. One run; no other change"
    proof: "the py_compile command and exit code, the script's sha256 (UNTRACKED, labelled), and its printed anchor checks and byte counts"
  - id: X4
    claim: "the edit IS the sentence and nothing else: after git add CLAUDE.md (the blob does not exist until staged, 0060), git diff --cached --numstat reads 11 added 0 removed; git diff --cached -U0 shows exactly one hunk, @@ -293,0 +294,11 @@; lines 294-304 of git show :CLAUDE.md are byte-equal to the brief's 11 sentence lines; the staged blob census is CR 0 and LF 463 with bytes = 32,770 plus the sentence's byte length; and the working copy's census matches the blob's"
    proof: "the numstat line, the hunk headers, the equality line True/False, both censuses, and git show :CLAUDE.md | sha256sum with its output"
  - id: X5
    claim: "record docs/decisions/0174-<slug>.md is written after X2-X4 pass, SHORT (at most ~120 lines), in 0173's header shape (Status, Date, Block, Model, the Helper line with its derived ordinal, Operator). It states: the operator's rulings at authoring, verbatim (the scope ruling in free text, then the three chosen options); what shipped (the one bullet) and X2's measurement; what this leaves of 0173 D3 -- no cause-and-rate study ran, so neither condition is shown and D3's default holds: no skill-list change until an operator-approved future row runs such a study, and 0173 SO-1 stands unchanged; F4 as INFORMATION that the mistake predates TE-S1, explicitly not a clearance; why no burn-in (F9, and 0166 D2's where-quality-can-degrade rule for one additive sentence); that 0173 SO-2 is discharged by this brief; and that it amends no text of 0166 or 0173"
    proof: "the record's path, its section headings listed by grep, its line count, and its Helper line quoted"
  - id: X6
    claim: "PROGRESS.md gains, in the commit BEFORE the close: this row's proof pointer proof:ev:v2-te-syn-fstring-rule.txt (F10), and one sentence on TE-S2's row: TE-SYN closed with the f-string rule in CLAUDE.md Platform facts and record 0174, no memory note was edited, and the re-authored TE-S2 brief may treat the two f-string memory notes as covered by CLAUDE.md. board.ps1 -Check is taken before that commit. The staged set is asserted by DERIVATION and holds exactly CLAUDE.md, docs/decisions/0174-<slug>.md, PROGRESS.md and docs/verification/evidence/v2-te-syn-fstring-rule.txt -- no *.db, -wal or -shm, nothing missing; brief_check.py staged-check prints PASS"
    proof: "git status --porcelain and git diff --cached --name-only verbatim, the staged-check verdict lines and its PASS line, the TE-S2 sentence quoted, and board.ps1 -Check's result"
  - id: X7
    claim: "the close follows the working shape: close-block.ps1 -WhatIf reports PUSH; the close runs detached from Bash with an OS-level redirect to a file and a close-exit marker; it pushes EVERY local commit (9446874, this brief's commit, the pre-close commit); RC-2's one watch is the script's own; RC-4's terminal state is ahead 1. A red Gate 9 on F11's test is NOT this row's failure and is NEVER re-run blind: the test is run alone ten times, detached, output to a file (dotnet test frontend/AutomationAI.sln --configuration Release with a FullyQualifiedName filter on its name, the filter spelling checked against dotnet test --help in session), the pass count recorded, and the result put to the operator. Any other gate failure takes the ordinary two-fix budget"
    proof: "the -WhatIf mode line, the close's exit code and stanza, git ls-remote origin refs/heads/main against the pushed SHA, git status -sb; and, only if Gate 9 went red, the ten-run count and the operator's answer"
evidence: v2-te-syn-fstring-rule.txt
```

## What this row is for

`TE-S2`'s run of `TE-S1`'s burn-in gate returned Revert on one number, `SyntaxError`: all six
W4 hits were Python 3.11's *f-string expression part cannot include a backslash*, in throwaway
byte-count scripts. `TE-S1R` rolled `TE-S1` back (`0173`). The operator had asked for the
errors to be resolved, *"even if it's a dedicated session"*, and this row was minted for it.

**The operator narrowed it at authoring.** The mistake is a known trap: two memory notes
already describe it, and it recurred anyway, back to 2026-08-14 (F4). So the delivery is **a
rule where every session sees it**, plus a one-second check, and **not** a statistical study of
whether the hidden skill caused the rise.

## The operator's rulings at authoring (2026-09-15) -- binding, not re-put

The first round of questions (scope, clearance test, "back to normal", record) was **dismissed
unanswered**, and the operator replied in free text instead. Those questions are void. They are
not put again.

| # | Question | Answer, verbatim |
|---|---|---|
| 1 | (operator's own) *"This block has run a long time over a simple issue. Shouldn't the delivery be a new rule that the formatting line is not used that isn't allowed in 3.11? Would consolidation prevent future issues?"* | The session answered: a rule is right but prose has not stopped it, so it goes in `CLAUDE.md` with the `py_compile` habit; consolidation would not prevent it; skip the cause-finding study and let `0173`'s default stand. The operator: *"Yes i agree with those let's do it"* |
| 2 | The rule sentence, as previewed | *"Use this wording (Recommended)"* -- frozen below |
| 3 | Which model executes TE-SYN? | *"Fable 5 (Recommended)"* |
| 4 | A short decision record at execution? | *"Yes, a short one (Recommended)"* |

**Determined by this brief, not by the operator** (reversible, no public contract, named here so
it can be objected to): **burn-in none.** The change is one additive sentence (`0166` D2 spends
burn-in only where quality can degrade), and nothing on main can run before this row closes
(F9). The re-authored `TE-S2` keeps its own watch.

## `0173` decision 3 and its carry, as `0173` SO-2 requires

- **The condition** (F5): no skill-list change unless `TE-SYN` finds a cause other than the
  skill-list change **and** the rate is back to normal; if `TE-SYN` cannot tell, the answer is no.
- **What this row does to it:** nothing to the text. By ruling 1 no cause-and-rate study runs,
  so **neither condition is shown and the default, no, stands.** A future retry needs a new row
  the operator approves, which runs that study. `0173` SO-1 is unchanged. F4 is printed in the
  record as information that the trap predates `TE-S1`, and **explicitly not as a clearance.**
- **The carry items:** the key's whole call-1 effect was **450.0 tok**, and the `SyntaxError`
  attribution is still unmeasured, now by decision. `0173` decision 2's hook-log reading
  (SessionStart-only in zero-turn sessions) does not bite, because this row spawns no session.

## The sentence, exactly

The eleven lines strictly between the two marker lines below are the insertion, byte for byte,
LF-terminated. X3 extracts them from the **committed** brief. Never retype them, and never pass
them through a heredoc or a double-quoted shell string: they carry backslashes.

<!-- TE-SYN SENTENCE BEGIN -->
- **The venv is Python 3.11: an f-string may not hold a backslash
  inside its braces.** `f"CR={data.count(b'\r')}"` raises
  `SyntaxError: f-string expression part cannot include a backslash`
  when the file is **compiled**, so the script dies before its first
  line and every guard in it is dead. Bare `python` here is 3.13,
  which allows the line, so it passes there and fails under `.venv`.
  Bind the value first (`cr = data.count(b"\r")`, then `f"CR={cr}"`)
  and run `-m py_compile` with the interpreter that will run the
  script before any probe, patch or assembler launches. It recurred at
  `TE-S2`'s gate (`38084db`: six in three sessions) while two memory
  notes already said so.
<!-- TE-SYN SENTENCE END -->

## Method, in order

1. **Model, helpers, precheck, git state** (X1). Nothing is edited before step 3.
2. **The rule, in session** (X2). Write the fixture with the Write tool into the scratchpad:
   `data = b'a'` on line 1, the sentence's own example `print(f"CR={data.count(b'\r')}")` on
   line 2. Run `.venv/Scripts/python.exe -m py_compile`, then bare `python -m py_compile`.
3. **The insert** (X3). Write the script with the Write tool. Run `py_compile` on it under the
   venv **before** running it. Run it once.
4. **Stage and prove** (X4). Run `git add CLAUDE.md`, then the numstat, the hunk, the equality,
   both censuses and the blob digest.
5. **Record `0174`** (X5).
6. **Evidence, pointer, the `TE-S2` sentence, the staged set** (X6). Commit with `git commit -F`
   from a BOM-free message file. Then `-WhatIf`, then the detached close (X7).

**No memory note is edited by this row.** The two f-string notes and `MEMORY.md` are `TE-S2`'s
ground. Both live outside the repository, where `forbidden` cannot reach, so this sentence is the
control.

## Evidence shape

`docs/verification/evidence/v2-te-syn-fstring-rule.txt`. It is machine-written: real output piped
in, a hand header, and `RESULT` lines that restate their own section's output.

**Sections:**
1. Header: model, helpers, base, the rulings.
2. Preconditions (precheck, git state).
3. The rule in session (X2).
4. The insert script (X3).
5. The staged edit and its blob (X4).
6. Record `0174` (X5).
7. Board and staged set (X6).
8. Deviations.
9. What this row does not establish.
10. Structural verification.

Then close-block's stanza.

**Section 9 must say three things:**
- A rule in `CLAUDE.md` is not proof the mistake stops. Only a later window could show that,
  and this row runs none.
- F4 is a raw text scan, not the scanner's scoped rule and not a rate.
- `0173` D3 is **not** cleared.

## Traps this row will meet

- **The trap itself.** Any assembler or insert script that counts bytes in an f-string with
  `b'\r'` inside the braces dies at compile time under the venv. Bind the count first, and
  `py_compile` before every launch (X3).
- **The sentence carries backslashes.** A Bash-tool heredoc halves backslash pairs, and a
  double-quoted PowerShell string treats a backtick as an escape. Write scripts with the Write
  tool, and take the sentence from `git show HEAD:<brief>` in Python.
- **Edit is a line-ending flipper.** `CLAUDE.md` is LF, so a flip costs nothing on commit.
  The insert is byte-level regardless, and X4's census is the proof, not `git diff`.
- **The digest is over the staged blob** (`0060`). `git add` comes first.
- **Python's stdout is cp1252 when redirected.** Call `sys.stdout.reconfigure(encoding="utf-8",
  errors="replace")` before printing anything read from `CLAUDE.md`, which carries em-dashes.
- **`grep -i` with two or more `-e` patterns aborts with exit 134 and prints nothing.** Use one
  pattern per call or no `-i`, and always capture the exit code.
- **The close runs preflight.** Launch it detached with output to a file; a foreground run
  outruns 600 s.
- **The reverse-drift window** runs from the pointer commit to the tick (F10).
- **The `claude-mem` SessionStart injection may say what to push first.** It is not
  authoritative: the close pushes all local commits (F1).

## Budget

**~70k estimated.** No split point: the row is one sentence, one check, one short record and a
close.

## Halt conditions

- **The model:** the session is not a Fable 5 model. Stop and ask.
- **Pre-edit:** load-bearing precheck drift (F2, F3, F7 or F12). F4's drift is recorded, not
  halted on.
- **The edit:** X4 fails after one clean redo. The redo is `git checkout -- CLAUDE.md`, then the
  script again; never patch a near-miss.
- **Preflight:** a failure other than F11's test, after two fix attempts.
- **Gate 9:** red on F11's test. Run X7's ten-run procedure and put the result to the operator.
