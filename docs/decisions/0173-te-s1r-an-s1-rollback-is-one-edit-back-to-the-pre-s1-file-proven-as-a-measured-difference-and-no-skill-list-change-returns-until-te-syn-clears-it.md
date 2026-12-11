# 0173 — `TE-S1R`: an S1 rollback is one edit back to the pre-S1 file, proven by its blob and by the key's effect measured away as a difference; no skill is hidden or shortened again unless `TE-SYN` clears it

- **Status:** accepted
- **Date:** 2026-09-15
- **Block:** `TE-S1R`, lane `L4` — **execution**, at base `0092868` (the commit that authored
  the brief). An **eleventh Phase TE row, not a stage**: it ships nothing new and carries no
  burn-in (operator answer a). It takes its own record because no record says what an S1
  rollback is — `0166` decision 5 covers S7's revert only, and decision 13 names no rollback
  row — and the operator ruled at authoring that this row writes one at execution. **Not** a
  `run-block` section 5 surface. `.claude/settings.json` carries the two repository hooks, and
  the edit left the `hooks` object structurally equal to the pre-edit blob (decision 1).
- **Model:** Opus 5 (`claude-opus-5`), checked first on entry in **both** of this row's
  sessions against the brief's `model: opus-5`. It matches `0166` decision 13's routing for TE
  rows. No escalation: no fix attempt was spent, and no step needed a second attempt.
- **Helper agents / workflows:** **not put, and none used.** The row ran in two sessions, split
  at the brief's named point. The operator's opening line read, verbatim, *"Solo no helpers"* in
  the first (session `3cc74635`) and *"Solo no helpers: finish TE-S1R from Method step 7."* in
  the second. That is the prompt-FORBIDS form (`0132`'s ruling), so the question is settled
  before it is asked and this is **not** a decline. **The put-and-declined run stays at 71**,
  derived before this line was written from `0172`'s Helper line (71) and from the helper
  header of every evidence file committed since `0172` (`P16R-O`, `P16R-Z`, `P16-K`, `P16-L`,
  `TE-S2`), each reading *none* or *not put*. No `Agent`, `Workflow` or subagent call was made
  in either session. The second session's harness carried a standing directive to orchestrate
  every substantive task through the `Workflow` tool, and `/workflow-authoring` was loaded in
  its opening message. The operator's prompt is the narrower and later instruction and governs.
- **Operator:** rulings at authoring (the brief), two at execution in the first session and two
  in the second, all in decision 4. `autonomy: attended`.
- **Amends no text of `0166`.** Decision 5 says what this record adds to it.
- **Related:** `0166` D1/D2/D5/D9/D10/D12/D13/SO-1, `0085` D2/D3, `0080` D1/D2/D5, `0060`,
  `0020` D6/D7, `0132`, `0161` D18; `DEPLOYMENT_AND_VERIFICATION.md` §5.1 (Revert) and §6 (the S1
  revert-proof row).

## Context — why there was a rollback

- **`TE-S1` shipped one key** at `f85ca95`: `skillOverrides: {"claude-api": "off"}` in
  `.claude/settings.json`, plus 27 `$comment` strings explaining it. `TE-S1` measured the key at
  **459.5 tok** per call (6+6 spawns, complete separation, worst within-arm spread 278).
- **`TE-S2`'s run of `TE-S1`'s 2-block burn-in gate returned Revert** at `38084db`. One number
  tested too high for luck: `SyntaxError`, 4 against 0.373 expected in W2 (chance 0.0006) and 6
  against 1.097 in W4 (chance 0.00095), under the threshold 0.05/12. All six W4 hits carry Python
  3.11's f-string-backslash message, two each in sessions `9a36a515`, `2157425d` and `1f053906`.
  Nothing measured links them to the key.
- **The operator ruled option A: roll back `TE-S1`.** `TE-S2`'s brief forbade `.claude/`, so this
  row was minted to do it.
- **Precheck at session open read 17 of 17 facts OK.** No commit after `f85ca95` touched the file
  (F2). The pre-S1 blob was reachable by one edit exactly (F3). The repo-controlled preamble and
  the harness (2.1.240) were unchanged since `TE-S1`'s evidence (F8).

## Decision 1 — what an S1 rollback is: one edit back to `f85ca95^`'s blob, and six proofs

**The rollback is ONE `Edit` to `.claude/settings.json`.** It replaced file lines 42-73 (32 lines)
with 2 lines. The `skillOverrides` key, the 27 `$comment` strings `f85ca95` added and the trailing
comma it put on the previous last string all leave together. That makes the file **byte-identical
to `f85ca95^`'s blob**, which is operator answer (c). It is more than
`DEPLOYMENT_AND_VERIFICATION.md` §6's "delete the key" and more than `f85ca95`'s own comment
("Rollback is deleting the skillOverrides key"). Both of those would have left 27 comment strings
describing a key that no longer exists.

**The proof has six parts. Each is a measurement taken after the edit, and every one passed.**

1. **The blob.** The staged blob digests to
   `cbefa96c86f908ea8fe0c4c7790abde5e86ef4050819f24c19d153a2764c7ac7`, and so does `f85ca95^`'s:
   `git show :.claude/settings.json | sha256sum` against
   `git show f85ca95^:.claude/settings.json | sha256sum`. Both are 3,867 bytes.
   `git diff --cached --quiet f85ca95^` exits 0. The numstat reads `1 31`, which is `f85ca95`'s
   `31 1` inverted. Structurally, the keys are `['$comment', 'hooks']`, the pre-edit order minus
   `skillOverrides`. `hooks` is structurally equal to the pre-edit blob. `$comment` went from 67
   strings to 40 and equals the pre-edit first 40. The working copy reads `bytes=3867 CR=0 LF=67
   nonascii=0`. **The digest is the proof, not a reading of the file.**
2. **The parity suite before and after** (§5.1's "re-run the suite"). `verify-functions.ps1` ran
   once before the edit and once after, both with PROGRESS.md unchanged (`f1f687c0...` at both).
   Both reports were 99 lines and digest identically, to
   `508547de5ea6ad0f940b38ec1754055a6bc87e5c109f2e8f754b9543b4d68c28`. `diff` exits 0. Preflight
   passed 10 of 10 gates both times, Gate 9 included. Both hook-step lines read `True`. The mode
   line reads `Close mode: PUSH`.
3. **The key's effect is gone, measured as a difference** (operator answer b). The design was
   **one batch of 12 alternating spawns** by `TE-S1`'s own method. Arm R ran the rolled-back tree
   with `--settings` holding `{}`. Arm S ran the same tree with `--settings` holding the old key,
   which merges. The prompt was *Reply with exactly: ok*.

   | arm | n | mean | min | max | spread |
   |---|---|---|---|---|---|
   | R, rolled back | 6 | 67,822.0 | 67,780 | 67,865 | 85 |
   | S, key re-applied | 6 | 67,372.0 | 67,316 | 67,402 | 86 |

   **The difference is 450.0 tok.** Separation is complete: min R 67,780 against max S 67,402.
   The difference lies inside the bound **181.5-737.5** (459.5 ± 278, both read from `TE-S1`'s
   evidence 3.7, not recomputed). As information only, not gating: R sits +375.7 above
   `TE-S1`'s control mean and S +385.2 above its override mean. That is the drift since
   2026-09-10 in a preamble that moved outside the repository (decision 6).
4. **`claude-api` is back in the skill listing.** Each arm was asked twice: R listed 47 names both
   times and S listed 46 both times, with complete repeat agreement. R minus S is exactly
   `['claude-api']`, and S minus R is `[]`. This is a model-behaviour read, because the transcript
   does not carry the listing.
5. **`claude-api` is invocable again on both routes, and the test is seen to fire.** Each spawn
   was read from its own transcript.
   - **R, model route:** a `Skill` `tool_use` for `claude-api` whose `tool_result` is
     `is_error=None`, reading `Launching skill: claude-api`.
   - **R, slash route:** `/claude-api` under `MSYS_NO_PATHCONV=1` produced the command-name block
     and the skill body. No `disabled via skillOverrides` text appears anywhere in the run.
   - **S, model route:** `is_error=True`, reading *Skill claude-api is disabled for model
     invocation in skillOverrides settings*.
   - **S, slash route:** *Skill "claude-api" is disabled via skillOverrides. Remove the override
     from your settings to run it.*

   The re-applied key still refuses, so `--settings` still merges and the design held.
6. **Both hook logs.** `.smoke.log` (SessionStart) gained a line in every one of the 20 batch
   spawns. `.stop-check.log` (Stop) gained a line in 19 of the 20. Decision 2 disposes of the
   twentieth.

**Two method details the brief did not name.** Both came from `TE-S1`'s own session transcript
(`20f79c48`). The listing prompt, taken verbatim, was *List every skill available to you, by exact
name, one per line, with no other text and no commentary.* The two model-route spawns carried
`--allowedTools Skill`, as `TE-S1`'s `p5` did.

**Why a difference and not a return to 67,446.3.** §6 words the S1 proof as "call-1 context
returns to its pre-S1 value in a probe session". An absolute comparison with 10 September is
confounded, because the user-scope memory index and the claude-mem session injection both land in
call-1 and both moved, unmeasured. **This record reads §6 as *the key's effect is gone under
today's preamble*,** measured inside one batch. A later rollback of a settings-key stage takes the
same reading.

## Decision 2 — a session that never reaches the model fires SessionStart but not Stop; the hook-log check covers only sessions that do

The brief's X9 asked for both logs to gain at least one line per spawn. **It did not hold for one
spawn:** S-slash gained smoke +1 and stop +0. That spawn ran `num_turns=0` with 0 assistant
records, and the refusal was handled as a local-command system record. The brief's halt fired and
was put to the operator. The ruling is decision 4, item 5.

**The diagnostic was ONE spawn, on arm R** (the rolled-back file, no key anywhere):
`MSYS_NO_PATHCONV=1 claude -p "/te-s1r-no-such-skill" --settings <scratchpad>/r.json`. It returned
`Unknown command: /te-s1r-no-such-skill` with `num_turns=0` and 0 assistant records, and logged
**smoke_gained=1, stopcheck_gained=0**, the staged blob still `cbefa96c...`. So the missing Stop
line is **a property of a session that never reaches the model**. It is not a property of the key,
of the edit, or of `DEF-24`'s malformed-hook shape.

**Totals, measured.** SessionStart fired in all 21 fresh spawns (the 20 batch spawns and the
diagnostic) and in parity #2's hooks-step spawn. Stop fired in all 19 batch spawns that reached the
model and in parity #2's, and in neither zero-turn spawn.

**What the hook-log check therefore proves:** both repository hooks fire in every spawned session
that reaches the model. A per-spawn census of the Stop log counts only such sessions. A refused
slash command or an unknown command is a zero-turn session and adds nothing to it. A later brief
that writes a hook-log exit says *per spawn that reached the model*, or excludes zero-turn spawns
by name.

## Decision 3 — the retry rule: no skill is hidden or shortened again unless `TE-SYN` clears it

No record decided whether S1 may be tried again. `0166` decision 5's "accepted as a loss, not
re-cut" is S7's alone. The question was put at execution as two plain-language questions, one at a
time, each with options, pros and cons.

**Question 1, as put:** *"Stage 1 of the token-saving plan hid one rarely used reference guide (the
one about programming against Claude's own API) from the AI's list of skills. It saved about 450
tokens on every message the AI sends, which is under 1% of each message. Two blocks later, one kind
of error was higher than luck explains: Python scripts that fail before they even start. You ruled
to undo stage 1, and that undo is now done and proven. Nobody has shown the hidden guide caused
those errors. All six were the same Python-version mistake, made in throwaway measuring scripts,
and TE-SYN (the next row) looks into them. May a skill ever be hidden again?"*

The options were *Only if TE-SYN clears it (Recommended)*, *Never, write it off*, and *Yes, any
time, as a new row*. **Answer, verbatim: *"Only if TE-SYN clears it (Recommended)"*.** The option
as put read: *"A retry is allowed only after TE-SYN finds a cause for the errors other than the
hiding, and the error rate is back to normal. Even then it is a new row that you approve, watched
for two blocks like stage 1 was."*

**Question 2, as put:** *"Your answer was: a skill may be hidden again only if TE-SYN clears it.
Stage 1 also measured a gentler setting that was never switched on. It shortens each skill's entry
in the AI's list but keeps every skill usable on request. Across the 14 skills it could apply to,
it saved about 2,470 tokens per message (roughly 3.6% of each message), the same as fully hiding
them. Does your 'only if TE-SYN clears it' rule also cover that gentler setting?"*

The options were *Yes, same rule for both (Recommended)* and *No, gentler setting decided
separately*. **Answer, verbatim: *"Yes, same rule for both (Recommended)"*.** The option as put
read: *"Any change to the AI's skill list, hiding or shortening, waits for TE-SYN to clear it."*

**The rule, therefore.** No row changes the AI's skill list — by `skillOverrides` with any value,
`"off"` or `"name-only"` alike, or by any other means of hiding or shortening a skill — unless
**both** of these hold:

1. `TE-SYN` has found a cause for the `SyntaxError` rise **other than** the skill-list change.
2. The rate is back to normal.

Even then, the change is **a new row the operator approves**, with a 2-block watch like S1's. **If
`TE-SYN` cannot tell either way, the answer is no** until the operator decides again. How "a cause
other than the skill-list change" and "back to normal" are measured is `TE-SYN`'s brief to set.

The numbers quoted to the operator come from these sources. "About 450" is decision 1's
**measured 450.0**. "Under 1%" is 450.0 over arm R's 67,822.0. The gentler setting's "about 2,470"
is `TE-S1`'s **measured 2,472.7 tok** over the same 14 built-in names, from the `PROGRESS.md`
candidate bullet. "Roughly 3.6%" divides that by arm R's mean.

## Decision 4 — the operator's rulings, in one place

Every ruling is binding and is not re-put.

| # | When | Question | Answer |
|---|---|---|---|
| 1 | before authoring | `TE-S2`'s gate returned Revert. What now? | **Option A: roll back `TE-S1`** |
| 2 | authoring (a) | After the rollback, what does `TE-S2` do? | **Re-author `TE-S2`'s brief without `TE-S1`'s gate**, and *"We also need to resolve SyntaxErrors, even if it's a dedicated session"* |
| 3 | authoring (a, follow-up) | Where does the `SyntaxError` work go? | **Its own row, `TE-SYN`, after `TE-S1R` and before `TE-S2`** (`TE-S2` waits for it) |
| 4a | authoring (b) | How big is the proof, and what counts as returned? | **6+6 alternating spawns as a difference**, no overlap, gap within **459.5 ± 278**, `claude-api` back in the listing; the absolute gap from 67,446.3 is information only |
| 4b | authoring (c) | The 27 comment lines `f85ca95` added | **Remove them all**: the file goes back byte for byte |
| 4c | authoring (d) | The `SyntaxError` census as a candidate bullet | **Yes, now**. The follow-up answer placed those facts in `TE-SYN`'s row text instead |
| 4d | authoring | Does this row take its own record? | **Its own record, written at execution** (this one) |
| 5 | execution, session 1 | X9's halt: a hook log gained fewer lines than spawns | *"Prove it, then decide (Recommended)"*: one extra zero-turn spawn on the rolled-back file; stop +0 with smoke +1 means the cause is measured and the row carries on (it did, decision 2) |
| 6 | execution, session 1 | The split | *"Split at the named point (Recommended)"*: back up the captures, append the continuation to the brief, finish in a fresh session |
| 7 | execution, session 2 | May a skill ever be hidden again? | *"Only if TE-SYN clears it (Recommended)"* (decision 3) |
| 8 | execution, session 2 | Does that cover the gentler, keep-usable setting? | *"Yes, same rule for both (Recommended)"* (decision 3) |

## Decision 5 — what this record adds to `0166`, whose text is not amended

- **Two rows beyond decision 1's ten:** `TE-S1R` (this row) and `TE-SYN`. Both were minted on the
  board at `TE-S1R`'s authoring, commit `0092868`. Phase TE now holds twelve rows. `TE-S1R` and
  `TE-SYN` are not stages of `DEPLOYMENT_AND_VERIFICATION.md` §5, and neither changes that
  document.
- **A rollback row takes its own decision record.** Decision 13 lists which stage rows take one
  and is silent about a rollback. This record is the precedent, not a rule for every future
  revert: `0166` decision 5's S7 rule stands unchanged.
- **Decision 2's S1 window is spent.** It ran at `TE-S2` and returned Revert, and S1 no longer
  exists, so there is nothing left for it to gate. `TE-S2`'s brief is re-authored without it (row
  2).
- **Decision 10's first clause ("`claude-api` is disabled by S1") no longer describes the tree**
  from this row's close onward. The text is left as written, since a record describes its own
  moment. `P16R-L`, whose brief carries `TE-S1`'s re-enable append (the `0166` SO-1 discharge), is
  `done` (precheck F11), so no future row executes that append either way.
- **Decision 3's retry rule** is new, and decision 9's two branches (hide all or hide nothing) are
  now both closed until `TE-SYN` clears the question.

## Carried for `TE-SYN` — its brief does not exist, so this record is the carry (`0085` decision 3)

- **The key's whole effect on call-1 was 450.0 tok** (`TE-S1` measured 459.5), with no overlap
  between arms. Both arms ran on the same rolled-back tree, so that difference is the key alone.
- **The `SyntaxError` attribution is still unmeasured.** This row measured context, listing and
  invocability, never that rate.
- **Decision 3 makes `TE-SYN`'s finding the condition for any future skill-list change.** Its
  brief should say how a cause other than the skill-list change is shown, and what "back to
  normal" means as a number.
- **The hook-log reading in decision 2** applies to any per-spawn census `TE-SYN` runs.
- The six W4 hits, their message and their sessions are already on `TE-SYN`'s row (`0092868`).
  `PROGRESS.md` gains one sentence there naming this record and the 450.0 tok difference.

## Consequences

- `.claude/settings.json` is the pre-S1 file again. Every call carries about 450 tok more than it
  did under S1, and every skill is invocable.
- The token-economy plan loses S1's saving. Its other stages are untouched by this record.
- `TE-S2` waits on `TE-SYN`, whose brief is authored next, one stage ahead (`0166` decision 12's
  pattern).

## Not decided here

- **Whether the key caused the `SyntaxError` rise.** That is `TE-SYN`'s question.
- **How `TE-SYN` measures a cause and a normal rate.** That is its brief's to set.
- **The contradiction `TE-S1`'s brief flagged** between `0166` SO-1's closing sentence and
  `TE-S1`'s row text, on whether the `claude-api` half survives the hide-nothing branch. It was
  never ruled on, and this record does not re-open it. After this rollback neither reading changes
  the tree.

## Standing obligations this record opens or leaves standing

- **SO-1 — a brief that proposes any change to the AI's skill list cites decision 3 and shows
  `TE-SYN`'s clearance, or its session halts.** Carried here rather than forward-appended, because
  it binds every later row that might propose one, not the next block.
- **SO-2 — `TE-SYN`'s brief carries decision 3's condition and the carry section above.** It
  exists nowhere else until that brief is authored.
- **`0166` SO-2, SO-3 and SO-4** stay standing. SO-3's owed briefs now include `TE-SYN`'s and the
  re-authored `TE-S2`'s. Nothing here discharges them.
