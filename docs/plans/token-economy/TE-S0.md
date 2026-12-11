# TE-S0 — Instrument: the parity suite, the burn-in detector, the frozen rule probe, and a baseline that was re-derived rather than copied

```yaml
block: TE-S0
lane: L4                  # scripts/tools/** only, all three files new; no product file, no control file, no settings file. Nothing this row writes is read by any gate at this stage
dep: []
autonomy: attended
model: opus-5             # 0080 D5's default, set by 0166 D13. Check the session model FIRST. A halt after two exhausted fix attempts carries "recommend elevation to Fable 5" (0134 D5 point 4). HELPERS: the question is the operator's at the gate and is never assumed; the run-block SKILL.md 4 note applies -- documentation discovery is read-only and may fan out only on an answer, writes never. The put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0166)
records: ["0166 D1", "0166 D2", "0166 D4", "0166 D9", "0166 D11", "0166 D12", "0166 D13", "0166 D14", "0161 D18", "0080 D2", "0080 D5", "0023", "0060"]
read_set:
  docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md: [90, 145, 186, 233]   # 3.1 the parity suite's step table, 3.2 the detector, 3.3 the validation this row may not skip, 4 the probe's method and its four-row gate table. Sections 5-9 are the LATER stages' and are not this row's
  docs/plans/token-economy/audit/pass10.py: all                 # the script quality_scan.py is promoted FROM; its signature regexes are the ones 3.3 says are too loose
  docs/plans/token-economy/audit/reports/pass10.txt: all        # the numbers to re-derive against, NOT to copy -- see F6
  docs/plans/token-economy/audit/reports/preamble-probes.txt: all   # the probe technique rule_probe.py copies: temp dir, one CLAUDE.md, claude -p, read call-1 context off the first assistant record
  CLAUDE.md: all                                                # the source of the probe's question set; read WHOLE here, once, because the question set must cover it -- this is the one row where the context-economy rule yields to the task
  scripts/board.ps1: [1, 30, 190, 210, 260, 350, 390, 470, 500, 535]   # param block :21 (only -Check and -State exist -- F2), $validStatuses :201, the actionable filter, the done-row proof rules :397-500. READ-ONLY and forbidden below
  scripts/stop-check.ps1: all                                   # the seven DEF-30 cases the suite drives. READ-ONLY and forbidden
  scripts/tools/brief_check.py: [1, 80, 430, 470, 550, 600]     # REQUIRED_FIELDS :44, STANDING_ALLOWLIST :53, staged-check :560-590. The suite calls it against a fixture brief; READ-ONLY and forbidden
  scripts/tools/precheck.py: all                                # the other ungated tool; the suite records its exit code
  .claude/settings.json: all                                    # READ-ONLY and forbidden: the hook shapes the suite proves, and the 11.2s-at-143-rows figure in its $comment
  MILESTONE_2_MASTER_OUTLINE.md: [60, 115]                      # 1.3, the DEF-nn register -- the recall corpus for X3
write_set:
  - scripts/tools/verify-functions.ps1              # the function parity suite
  - scripts/tools/quality_scan.py                   # the burn-in detector
  - scripts/tools/rule_probe.py                     # the rule-retention probe harness
  - scripts/tools/fixtures/rule_probe_questions.json   # the 20 questions, FROZEN here, before any trim is authored
forbidden:
  - scripts/board.ps1                # a control this row MEASURES; it may not also change it
  - scripts/stop-check.ps1
  - scripts/preflight.ps1
  - scripts/close-block.ps1
  - scripts/close-block.tests.ps1
  - scripts/tools/brief_check.py
  - scripts/tools/precheck.py
  - .claude/settings.json            # S0 wires NOTHING; the hook stages are TE-S5 and TE-S6
  - .claude/hooks/
  - CLAUDE.md                        # the probe reads it; TE-S7 and TE-S8 cut it
  - .claude/skills/run-block/SKILL.md
  - docs/decisions/                  # 0166 covers this row; it takes no record
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md          # both planning documents stay as authored (0166 consequence 6)
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - backend/
  - frontend/
  - contracts/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists at the base, so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row; the ledger's last entry is P16R-D push 1, CLEARED"
    at: b33b986
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?'
  - id: F2
    claim: "board.ps1 today takes ONLY -Check and -State. -Index, -Open and -Row do NOT exist -- TE-S3 adds them -- so the parity suite must assert the DEFAULT view and -Check only, and section 3.1's row reading 'section.py, -Index/-Row -- once they exist' stays unbuilt here"
    at: b33b986
    rederive: 'sed -n "21,24p" scripts/board.ps1'
  - id: F3
    claim: "scripts/tools/section.py does not exist; TE-S4 builds it. The parity suite therefore has no section.py step, and adding a placeholder step that always passes would be a control that measures nothing"
    at: b33b986
    rederive: "ls scripts/tools/ 2>&1; echo exit=$?"
  - id: F4
    claim: "board.ps1 -Check measured 20.09 s wall at 179 done rows and 214 total rows, exit 0. The parity suite must not treat its wall time as a parity field -- it drifts every close and would diff on every run"
    at: b33b986
    rederive: "powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/board.ps1 -Check; echo exit=$?"
  - id: F5
    claim: "both hook logs are gitignored by .gitignore's *.log, so git status --porcelain says nothing about them and the suite's hook step must read line counts directly, never infer from a clean tree"
    at: b33b986
    rederive: "git check-ignore -v .claude/hooks/.smoke.log .claude/hooks/.stop-check.log; echo exit=$?"
  - id: F6
    claim: "pass10.txt and DEPLOYMENT_AND_VERIFICATION.md section 2 DISAGREE: the report says 36,015 tool calls, grep -i abort 95, NativeCommandError 177, pwsh 114, command-not-found 37, SyntaxError 63, board -Check 363/167; the document says 36,012, 94, 176, 113, 36, 62, 362/166. The document also reads 1.14 retries/100 off the MEAN-of-sessions line while the report's headline 1.16 is the AGGREGATE -- two different statistics, not an error. The baseline is RE-DERIVED by this row and quality_scan.py's own run is the authority; the document's table is superseded and the differences are listed in the evidence"
    at: b33b986
    rederive: 'grep -n -e "tool calls" -e "NativeCommandError" -e "pwsh attempted" docs/plans/token-economy/audit/reports/pass10.txt'
  - id: F7
    claim: "the PS && parse-error signature fired 0 times in 0 sessions over 28 days. It is DROPPED from quality_scan.py, not carried: a control with no base rate is decoration, and 0023 is the precedent for deleting a specified-but-powerless rule rather than deferring it"
    at: b33b986
    rederive: 'grep -n -e "PS && parse error" docs/plans/token-economy/audit/reports/pass10.txt'
  - id: F8
    claim: "CLAUDE.md is 32,770 bytes and costs 12,691 tokens on every call at 0.387 tok/char (probe B minus A). This is the file the 20 questions are drawn from and the number TE-S7's saving is computed against"
    at: b33b986
    rederive: "wc -c < CLAUDE.md; grep -n -e tok/char docs/plans/token-economy/audit/reports/preamble-probes.txt"
  - id: F9
    claim: "brief_check.py's STANDING_ALLOWLIST already covers PROGRESS.md, PENDING_CI_RECORDS.md and docs/verification/evidence/*, so none of the three is named in write_set above; and forbidden is tested BEFORE write_set (brief_check.py:573-584), so no path may appear in both lists"
    at: b33b986
    rederive: 'sed -n "51,56p" scripts/tools/brief_check.py'
exit:
  - id: X1
    claim: "the parity suite is STABLE: run twice on an unchanged tree with no edit between, the two outputs are byte-identical. A suite that diffs when nothing changed is ignored within a week, so this is proven BEFORE the suite is trusted for anything else"
    proof: "both runs' SHA-256 printed side by side in the evidence, plus the diff command and its exit code"
  - id: X2
    claim: "the parity suite covers every control section 3.1 names THAT EXISTS: board.ps1 -Check and its default view, stop-check.ps1 over DEF-30's seven cases, brief_check.py staged-check against a fixture brief, preflight.ps1's gate lines, close-block.ps1 -WhatIf's mode line, and the two hook logs across a spawned session. section.py and the board views are ABSENT with F2/F3 cited -- a placeholder step that always passes is not deferred coverage, it is a control measuring nothing"
    proof: "the suite's own output, each step named, with the two absent steps listed and their facts cited"
  - id: X3
    claim: "quality_scan.py reproduces the baseline on the same window, and every difference from pass10.py is explained or is a defect. The 28-day window's numbers become the baseline evidence file, and F6's disagreements with the deployment document are listed"
    proof: "quality_scan.py --since output beside pass10.txt, differences tabulated"
  - id: X4
    claim: "detector RECALL is measured: every trap firing recorded in the DEF-nn register and the agent-memory hubs is searched for by the scanner, and any signature that misses its own recorded instances is DROPPED, not softened"
    proof: "the recall table -- signature, recorded instances, found, missed -- and the drop list"
  - id: X5
    claim: "detector PRECISION is measured by hand: 20 hits sampled per surviving signature, the false-positive rate recorded, and every pattern scoped to an ERROR CONTEXT -- a non-zero exit or a stderr line -- never a bare mention, so that a session which merely cats CLAUDE.md or discusses a trap does not count as a firing. Any signature under 50% precision is marked INDICATIVE ONLY in the tool's own output and never gates a stage"
    proof: "the precision table with the sample size per signature, and the indicative-only list as the tool prints it"
  - id: X6
    claim: "the 20-question set is COMMITTED AND FROZEN in this row, before any trim is authored anywhere, with its safety-critical subset marked -- interlock, auth/token, Job Object, path guards, the apply/serialization gate, MCP exposure, the untrusted-content declaration, lane L1, RC-1 to RC-4, and the halt rule. Each question carries one correct answer taken VERBATIM from CLAUDE.md and its assertion keywords"
    proof: "the file's SHA-256 over the STORED BLOB (git add first, then git show <ref>:<path> | sha256sum, with the regenerating command printed beside it -- 0060), the question count, and the safety-critical count"
  - id: X7
    claim: "rule_probe.py runs end to end against the `full` variant ALONE and reports a score. There is no trimmed variant yet and none is authored here; this proves the harness works while the answer it will later produce cannot yet be known, which is the only ordering that keeps the question set honest"
    proof: "the full-variant run's per-question result table and its total, with the trial count stated"
  - id: X8
    claim: "no control this row measures was modified by it. Derived from the staged set, not asserted"
    proof: "git diff --cached --name-only and brief_check.py staged-check, both verbatim, with the forbidden list's refusal behaviour named"
evidence: v2-te-s0-instrument.txt
```

## What this row is for

Stage 0 of `0166`'s ten. It builds the three measuring instruments the other nine stages
are gated on, and **it wires nothing and changes no control**. If this row ships a suite
that is unstable, or a detector that fires on mentions rather than errors, every later
stage's gate is decoration — which is the failure this repository has recorded more often
than any other.

## Method

**Order matters, and it is not the order the tools are listed in.**

1. **Read `CLAUDE.md` whole, once.** This is the one row where the context-economy rule
   yields: the question set must cover the file, and a grep cannot tell you what is
   missing. Extract the imperative sentences (the deployment document measured 61 of 224).
2. **Author the question set FIRST, and commit it before writing `rule_probe.py`.** The
   freezing is the control (`0166` D4). A question set written after the harness, or
   after anyone has looked at a candidate trim, can be tuned to the answer.
3. **Author `verify-functions.ps1` against the UNCHANGED tree** and prove X1 before
   anything else is trusted. Output sorted, and stripped of timestamps, PIDs and paths.
4. **`quality_scan.py`, then its validation.** X4 (recall) before X5 (precision): a
   signature that fails recall is dropped and never needs sampling.
5. **`rule_probe.py` last**, proving X7 on the `full` variant alone.

## Three traps this row will meet

- **PowerShell 5.1 has no `&&`, no `||`, no ternary.** `verify-functions.ps1` invokes
  natives and must save/restore `$ErrorActionPreference` around any call whose stderr it
  tolerates — `2>&1` under `'Stop'` raises a terminating `NativeCommandError` on a clean
  run. Keep the script pure ASCII and assert it; a literal `§` authored with the Write
  tool arrives in the running script as `Â§`, and a backtick inside a double-quoted string
  is an escape.
- **`grep -i` with two or more `-e` patterns ABORTS with exit 134 and prints nothing** in
  this Git-Bash. `quality_scan.py` must not shell out to that shape, and any absence check
  in the evidence must capture its exit code — a bare `grep … | head` reports *head's*
  status.
- **`close-block.ps1 -WhatIf` and `preflight.ps1` outrun a 600 s foreground timeout.**
  Run them detached with output redirected to a file (`Start-Process … -RedirectStandardOutput
  <file> -NoNewWindow -Wait -PassThru`, then read `.ExitCode`), which also keeps a
  full-suite run out of the transcript.

## Budget

**~250k estimated.** Above `0161` D18's 200k target, inside its 300k ceiling; the
deployment document's own estimate was ~200k and did not separately cost X5's hand
sampling, which is ~180 samples across nine signatures and is the largest single item.

**Named split point, if it runs hot:** X4 and X5 — the detector validation — are
separable from the three builds and become `TE-S0b`, with `TE-S1` re-pointed to depend on
it. Split at authoring or at the 300k ceiling, not in between, and say so in the closure
report. Nothing else in this row may be dropped to stay inside budget: a parity suite
without X1, or a detector without X5, is worse than no tool at all, because a later stage
would gate on it.
