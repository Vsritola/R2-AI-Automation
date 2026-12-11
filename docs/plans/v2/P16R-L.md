# P16R-L — the LLM transport and the declaration: the installed CLI's flags verified first, every tool disallowed, the declaration delivered or nothing sent at every caller

```yaml
block: P16R-L
lane: L3                  # backend/app/llm/provider.py, requirements/formalize.py, routes/requirements.py, the eval harness; serial
dep: [P16-M]
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (the untrusted-content declaration, 0031 D5; a child-process argv, 0029 D3)
records: ["0161 D1", "0161 D5", "0161 D14", "0161 D18", "0161 D22", "0125 D1", "0125 D2", "0044 D7", "0031 D5", "0029 D3", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 2192, 2450]   # the answered sheet; the P16-M10 section whole -- it runs 2192 to 2450 (the coda naming what was not read); P16-M11 opens at 2451
  backend/app/llm/provider.py: all
  backend/app/requirements/formalize.py: [480, 536]             # formalize_requirements and its system contract
  backend/app/routes/requirements.py: [480, 540]                # the product caller that hands prompt_payload.system unread
  backend/eval/runner.py: [180, 240]
  backend/eval/formalize.py: [280, 340]
  backend/app/routes/generate.py: [590, 640]                    # THE 0125 D1 PATTERN: the fixed-section read-back at :617 and the ERR_BUDGET_TOO_SMALL raise at :622. [480,560] held result_path/_write_result/_read_result and generate_task's head -- not the pattern at all
  backend/tests/test_llm_provider.py: all                       # the argv pin at :590-613
  backend/tests/test_requirements_route.py: [1, 60, 110, 175, 671, 867]   # FakeProvider :118, use_provider :161, and the formalize block :671-867 where a budget test belongs (there is none today). [480,560] read six extraction-route tests
  backend/tests/test_generate_route.py: [480, 540]              # test_generate_route.py:508's pattern
  backend/tests/test_eval_formalize.py: [1, 60, 280, 355]
  backend/tests/test_eval_replay.py: [1, 60, 150, 200]          # run_suite's only drivers (:166, :483, :532) -- the one place the harness seam can be pinned end to end
  backend/tests/test_ui_generate.py: [40, 62, 370, 420]         # CODE_LITERAL :45, _backend_codes :56-61, the 113 census :377, every-code-has-a-sentence :388
  backend/tests/test_ui_sitl_replay.py: [1255, 1290]            # THE SECOND CENSUS: len(keys) == 113 at :1282, keys == backend_codes at :1283
  docs/decisions/0125-p15r-d-the-declaration-is-delivered-or-nothing-is-sent.md: all
write_set:
  - backend/app/llm/provider.py
  - backend/app/requirements/formalize.py
  - backend/app/routes/requirements.py
  - backend/eval/runner.py
  - backend/eval/formalize.py
  - backend/app/ui/app.js
  - backend/tests/test_llm_provider.py
  - backend/tests/test_requirements_route.py
  - backend/tests/test_eval_formalize.py
  - backend/tests/test_eval_replay.py       # run_suite's drivers; the harness seam's pin
  - backend/tests/test_ui_generate.py       # the backend ERR_ census at :377 moves +1
  - backend/tests/test_ui_sitl_replay.py    # the ERROR_HELP census at :1282 moves +1 with it
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-l-transport-and-declaration.txt
forbidden:
  - backend/app/routes/generate.py
  - backend/app/context/
  - backend/app/sitl/
  - backend/app/executor.py
  - backend/app/graph/
  - backend/app/parsers/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "build_argv emits --print --output-format json --model and nothing else: no tool or permission flag anywhere in provider.py, on the shipped default transport (P16M10-02; the passing form of the absence check is zero with exit 1)"
    at: 64e5148
    rederive: 'grep -c -e "disallowedTools\|allowedTools\|permission-mode" backend/app/llm/provider.py'
  - id: F2
    claim: "the system prompt is the head of the user turn on the default transport: stdin is the system text, a blank line, the prompt (P16M10-03; 0044 D7 observed-not-fixed)"
    at: 64e5148
    rederive: 'grep -n -e "stdin_text = f\"{system}" backend/app/llm/provider.py'
  - id: F3
    claim: "formalize_requirements sends whatever system it is handed and its product caller and the two harness callers hand it payload.system with no read of the bundle, so a budget that excludes the declaration sends the requirements and the code with none (P16M10-01)"
    at: 64e5148
    rederive: 'grep -n -e "reply = await provider.complete(attempt_prompt, system=system)" backend/app/requirements/formalize.py; grep -c -e "payload.system" backend/app/routes/requirements.py backend/eval/runner.py backend/eval/formalize.py'
  - id: F4
    claim: "the argv pin says adding anything to the argv is a test failure, so the flags land by extending the pin in place, never by loosening it"
    at: 64e5148
    rederive: 'grep -n -e "is a test failure rather than a quiet widening" backend/tests/test_llm_provider.py'
exit:
  - id: X1
    claim: "STEP ONE, before any edit (0161 D14, answer 13, and the operator's instruction that the flags are settled inside the wave): the installed Claude CLI's help output is captured into the evidence (the exact spellings of the tool-restriction flag and the system-prompt flag, or their absence), from a PowerShell invocation with no repository configuration loaded; the record states which flags exist. If no tool-restriction flag exists, the row HALTS here with the capture and guesses nothing"
    proof: the help capture and the flag table in the evidence, section 1
  - id: X2
    claim: "build_argv passes the verified tool-restriction flag so that every tool is disallowed (the repository's own --disallowedTools precedent) and, if the verified system-prompt flag exists, passes the system prompt through it with stdin carrying the prompt alone; the argv pin is extended in place to hold both, and the P15D-era transcript key still treats an empty system as none"
    proof: test_llm_provider.py's argv pin extended and green. It is an EXACT list -- test_the_prompt_is_never_an_argument (:586) asserts runner.argv == ['/fake/claude', '--print', '--output-format', 'json', '--model', 'opus'] -- so every flag added is named in it, and its two other assertions are KEPT and extended: the prompt text never appears in any argument, and stdin still carries the prompt. If the system prompt travels by flag, the same not-in-argv assertion covers the SYSTEM text too (0029 D3's reason is the process table, and the measured system prompt is ~7,000 characters). A probe with a fake claude on PATH records the argv and stdin it received; mutate-the-pin (drop each flag) recorded
  - id: X3
    claim: "0125 D1's rule at every caller: formalize_requirements (or its callers) read the bundle's fixed sections back before the call and fail typed (ERR_FORMALIZE_BUDGET_TOO_SMALL on RequirementsFailure's pattern, no envelope move) when agent_instructions or user_prompt is excluded; the route and both harness callers take the same read; a budget that cannot fit agent_instructions sends NOTHING, counted by calls. ERR_FORMALIZE_BUDGET_TOO_SMALL is a NEW code (it exists nowhere in the tree today; the siblings are ERR_GENERATE_/ERR_REPLAY_/ERR_SITL_CASES_BUDGET_TOO_SMALL), so 0125 D2's order applies: the ERROR_HELP sentence lands in app.js FIRST, then BOTH exact code censuses move +1 -- test_ui_generate.py:377 and test_ui_sitl_replay.py:1282 -- amended, never weakened, each message naming this row's +1. Each harness caller's failure shape is stated: what a FIXED-section exclusion raises, and which FailureStage runner.classify (:149) folds it into"
    proof: test_requirements_route.py on test_generate_route.py:502's pattern (test_a_budget_that_cannot_fit_the_declaration_sends_nothing -- a repository-owned fixture with FakeProvider.calls == [], NOT the P16-M10 probe's A4 store, which is a throwaway under another session's scratchpad and unreachable from here); a direct draft_for_fixture test with a fake provider in test_eval_formalize.py; run_suite in test_eval_replay.py for the runner arm; test_ui_generate.py:377 and test_ui_sitl_replay.py:1282 each moved by amendment; mutate-the-pin recorded for each of the three callers and each census
  - id: X4
    claim: "STEP TWO (0161 D5, answer 4): every site in routes/requirements.py, eval/runner.py and eval/formalize.py that assembles and sends the model's instructions is read before the fix and listed in the evidence with the verdict per site; a defect found there outside this row's entries is fixed here only if it is the same seam, else written as a candidate"
    proof: the site table in the evidence
  - id: X5
    claim: "The decision record (0020 D6; extends 0125's rule to the second product caller and the harness; takes what 0044 D7 deferred) quotes 0161 D14 and answer 13 verbatim, states the verified flags by their exact spellings, AND ANSWERS THE TWO FORKS 0161 D14 DID NOT: (i) replace versus append for the system prompt -- the installed tool documents BOTH (--system-prompt and --append-system-prompt, each with a -file sibling), and replace versus append decides whether the CLI's own agentic system prompt accompanies a read of untrusted code; (ii) the flag form versus the -file form, which decides whether ~7,000 characters sit in the process table that 0029 D3's pin exists to keep them out of. Both are safety-critical surfaces (0031 D5, 0029 D3), so run-block section 5 applies: the record states the choice and its reason BEFORE the argv edit, and if this row cannot settle it from 0125/0029/0031 it HALTS to the operator rather than picking"
    proof: the record's path and decision list in the evidence
evidence: v2-p16r-l-transport-and-declaration.txt
```

## What this block is

Two safety-critical seams `P16-M10` found from the transport side: the delegated CLI runs with
whatever tools its print mode has by default while reading untrusted code, and the formalize
route can send the requirements and the code with no declaration at all. The review started
no provider process, so the installed tool's flags are unmeasured; the operator's instruction
was that they are settled inside the wave, which is why this brief's first step is the
measurement and its halt condition is the measurement failing.

**Ordering against `P16R-O`.** This row coins a code in `routes/requirements.py` while
`contracts/` is forbidden here, and `P16R-O` holds each operation's declared code list equal to
an AST census of what its route module raises. `P16R-O` therefore runs **after** this row —
its `dep` names `P16R-L` for that reason. (Rows A and D are already covered: `O` depends on `E`,
which depends on both.)

## Method

1. Re-run F1–F4; halt on drift. **X1 first**: capture the installed CLI's help from
   PowerShell (`claude --help`, and the print-mode help if the tool has one), record the
   spellings; halt if no tool-restriction flag exists.
2. **X4's read second** (`0161` D5, answer 4; the board says so in terms: *answer 4's targeted
   read is its second step*) — the site table, before anything is written. Then X2 (the argv)
   and X3 (the three callers), mutating each pin. **X5 last**: the record carries what the read
   and the capture found, which it cannot do if it is written first.
3. Narrow scope: `pytest backend/tests/test_llm_provider.py backend/tests/test_requirements_route.py
   backend/tests/test_eval_formalize.py backend/tests/test_eval_replay.py
   backend/tests/test_ui_generate.py backend/tests/test_ui_sitl_replay.py -q` to a file.
   (`test_eval_task_arm.py` left the set: it is `P13-L`'s golden-task scoring adapter and holds
   no runner, budget or prompt token at all.) Preflight; close.

## Budget

`0161` D18. Estimate ~115k (reading ~45-50k: the read_set as written measures ~172 kB ≈ 43k
tokens before the range corrections above, which add to it). Inside the band.

## Halt conditions

- No tool-restriction flag in the installed tool's help (X1): halt with the capture; the
  finding goes back to the board and the row is re-briefed.
- **More than one candidate flag for the same job** — and there ARE two for the system prompt.
  X1 records every spelling it finds; X5 chooses and says why; a choice made silently at the
  argv is the halt this line exists to prevent.
- A caller whose declaration cannot be read back without changing `build_prompt_payload`'s
  contract (`backend/app/context/`, forbidden here).
- Two failed mechanical attempts at any step (no elevation sentence: Fable 5).

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **`ERR_FORMALIZE_BUDGET_TOO_SMALL` does not exist anywhere.** `grep -rn` over `backend/`,
  `contracts/` and `docs/decisions/` for `*.py`, `*.js`, `*.json`, `*.md` exits **1** with no output
  — the passing shape of an absence check. The siblings that do exist are
  `ERR_GENERATE_BUDGET_TOO_SMALL`, `ERR_REPLAY_BUDGET_TOO_SMALL` and
  `ERR_SITL_CASES_BUDGET_TOO_SMALL`; `ERR_BUDGET_TOO_SMALL` at `routes/generate.py:125` is a
  constant NAME whose value is the generate spelling, not a generic code. So this row mints one code.
- **Two exact code censuses move, not one**: `test_ui_generate.py:377` (`ERR_` literals under
  `backend/app/**/*.py`; an independent count with the test's own regex returns 113 today) and
  `test_ui_sitl_replay.py:1282` (the `ERROR_HELP` keys), with `keys == backend_codes` at `:1283`.
  `grep -rn "== 113" backend/tests/*.py` returns exactly those two lines.
- **The refusal needs no HTTP status decision.** Its sibling `ERR_GENERATE_BUDGET_TOO_SMALL` is
  raised inside the task (`routes/generate.py:617-626`, after `ctx.checkpoint()`), so it lands as a
  job failure, not a 4xx. `/requirements/formalize` declares `202, 401, 422, 500` and needs no move.
- **The argv pin is an exact list**: `test_llm_provider.py:604-611` asserts
  `runner.argv == ['/fake/claude', '--print', '--output-format', 'json', '--model', 'opus']`, then
  that the prompt text is in no argument and that stdin carries it. Its docstring says the vector is
  restated by hand *so that adding anything to it is a test failure rather than a quiet widening*.
  Every flag this row adds moves that list — which is the pin working, not a pin to loosen.
- **`test_eval_task_arm.py` has nothing to do with this row** — `grep -n -E
  "runner|run_task|build_prompt_payload|budget"` over it exits 1. It is `P13-L`/`0105`'s golden-task
  scoring adapter. `run_suite`'s only test drivers are `test_eval_replay.py:166,:483,:532`.
- **The A4 store is unreachable from here**: `probes_m10.py` is untracked under session
  `71910fd4-…`'s scratchpad and the evidence itself says it is *reproducible only beside that file*.
  The repository owns an equivalent pin already: `test_generate_route.py:502`.
- **The lane is L3 and the ledger's wave table is the thing that is wrong.** `0044` D7 puts
  `backend/app/llm/**` in L3; `PROGRESS.md:501` says L3; `FINDINGS.md:124` says *L4 (llm/, serial)*.
  The `P16-M` session corrected the ledger cell, not this brief.
- **`docs/plans/v2/P16R-L.md` is tracked and LF-only (CR=0) before and after this edit.**

## Carried in from `TE-S1` (the `skillOverrides` stage, 2026-09-10)

Discharges `0166` SO-1. Every claim below was measured in `TE-S1`'s own session, not taken
from the gate; the transcripts are named in `ev:v2-te-s1-skilloverrides.txt`.

- **`0166` decision 9's test was run before anything was hidden, and the answer is NO.** A
  skill hidden by `skillOverrides: "off"` is **not** invocable, on either route, and the
  refusal is explicit rather than a silent no-op. Model route: a `Skill` tool_use for
  `claude-api` returns `tool_result is_error=True` carrying
  `<tool_use_error>Skill claude-api is disabled for model invocation in skillOverrides
  settings</tool_use_error>`. Operator route: `/claude-api` returns `Skill "claude-api" is
  disabled via skillOverrides. Remove the override from your settings to run it.` So `TE-S1`
  took decision 9's **second** branch -- **hide nothing** -- and shipped the `claude-api`
  half alone.
- **`.claude/settings.json` therefore carries exactly one override:** `"claude-api": "off"`.
  It is the only key in the `skillOverrides` object.
- **This row re-enables it at its start and turns it off again before its close** (`0166`
  decision 10). The mechanism, stated so it is not re-derived: edit `.claude/settings.json`
  at session start and delete the `"claude-api": "off"` entry from the `skillOverrides`
  object; do the row's work with the skill available; then **restore the file before
  preflight**, so it is byte-identical to its committed form by the time anything is staged.
  **The skill is genuinely unavailable until you do this** -- it is not merely hidden from
  the listing, and this row is the one that verifies the installed CLI's flag spellings
  (`0161` decision 14), which is precisely what that skill exists for.
- **The expected staged set for this row contains NO `.claude/settings.json`, and that
  absence is the detector.** `.claude/settings.json` is in neither this brief's `write_set`
  nor its `forbidden` list -- checked at `TE-S1`, not assumed: a grep of the `forbidden`
  block for `claude` exits **1** with no output, the passing shape of an absence check. So a
  missed restore leaves the file modified, `brief_check.py staged-check` finds a staged path
  outside `write_set`, and the close refuses. **Add no `write_set` entry and remove no
  `forbidden` entry** -- either one disarms the detector.
- **If a restore is missed and caught after the fact**, restore the entry and re-run the
  parity suite (`scripts/tools/verify-functions.ps1`) before re-staging. A settings edit is
  the shape `DEF-24` came in, and the parity suite's hooks step is this repository's check
  for it.
- **`docs/plans/v2/P16R-L.md` is tracked and LF-only (CR=0) before and after this append.**
