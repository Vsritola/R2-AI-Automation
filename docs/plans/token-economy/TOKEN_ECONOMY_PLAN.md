# Token economy plan -- five changes, their cost, their reward, and the quality invariants they must keep

**Status:** DRAFT for operator review. Nothing here is decided. Authored 2026-09-09 by session
`c173551f` against local `HEAD 0e889a5` (whose parent `56804dc` is on `origin/main`), from the
28-day transcript audit run by session `6a582f2a` on 2026-09-09 (scripts and reports preserved
verbatim under `audit/` beside this file, so every number below can be regenerated).

**What this plan is for.** The operator asked for five changes to be explored -- split long
sessions at 400k, thin out `PROGRESS.md`, stop reading whole briefs and records, keep scratch
scripts out of long sessions, trim `CLAUDE.md` and the `claude-api` trigger -- with two
conditions: the cost and reward of each is known, and session quality is not reduced. This
document answers both per change, names the decisions only the operator can make, and
proposes the blocks. A fresh session reviews it; a gate session turns the accepted parts into
briefs; the blocks run solo under `run-block` like any other.

**Not in scope of this document:** authoring the briefs, adding board rows, or making any of
the changes. It records no decision; the records it proposes are numbered by whoever writes
them. **How these changes reach the repository, what proves they did no harm, and what makes
them go back is the companion document `DEPLOYMENT_AND_VERIFICATION.md`** -- baselines, the
stage sequence, the rule-retention probe, and the rollback proofs.

---

## 0. The cost model, in five lines

1. Every API call re-reads the whole context. Over 28 days: **29,555 calls, 7.29 B billed
   input tokens, mean depth 247k tokens per call, 98% of it cache reads** (audit `rep3.txt`).
2. Content added at call *i* is re-read on every later call, so its true cost is
   `size x calls-remaining` -- the audit calls that *carry*. Content carry was 5.23 B; the
   fixed session preamble (system prompt, tools, skills list, `CLAUDE.md`, `MEMORY.md`,
   ~72k tokens) re-billed on every call was 2.16 B (`rep4.txt`).
3. Therefore **two levers only**: fewer calls per unit of work, and less content per call.
   At 250k depth one avoided tool call is worth 250k tokens -- more than most files.
4. Depth is what makes the tail expensive: 58.8% of calls ran above 200k context and cost
   76.8% of the bill; 11.9% of calls ran above 400k and cost 24.3% (`rep3.txt` histogram).
5. Dollar weighting does not change the ranking: at these depths the cache read of the
   accumulated context is roughly 70% of a call's price even at cache-read rates. Whether a
   long-context premium applies above 200k for the models in use is **not established here**
   -- it is a pricing-page fact, to be read from the page in the block that needs it, never
   from memory. If it applies, everything below about depth is understated.

**Quality, defined so it can be tested.** Three invariants every block in this plan must
prove, not assert:

- **I1 -- every rule that binds a session today still binds it.** Text may move; the
  imperative sentence and a pointer stay in the always-loaded file.
- **I2 -- every drift control reads what it reads today.** `board.ps1 -Check`,
  `stop-check.ps1`, `brief_check.py staged-check`, `close-block.ps1` keep their behaviour;
  each block runs them before and after and records parity (`0080` decision 6: changing what
  a drift control reads "risks silently disabling one, which is the `DEF-24`/`0023` failure
  shape, twice recorded").
- **I3 -- no record is lost.** Every move of text is round-tripped: moved text concatenated
  with what stayed reproduces the pre-block file byte for byte against
  `git show <base>:<path>`.

---

## 1. Summary

**Changes 2 to 5 are measured, not estimated** -- every access in the corpus re-costed under
the proposed change (section 11), with the preamble settled by a controlled experiment rather
than a character count. Change 1 remains an estimate, because no counterfactual can say what a
session that was never split would have done. The derivation for each sits in its section.
They overlap: change 1 shrinks the carry multiplier changes 2 to 4 are measured against, so
the combined figure is **less than the sum** -- see section 11.

| # | Change | Mechanism in one line | Est. saving / 28 d | Share of bill | Quality risk | Block size | Record? | Operator question? |
|---|---|---|---|---|---|---|---|---|
| 1 | Split at 400k | A third hook (`PostToolUse`) reads the session's own transcript tail, warns at 300k, and at 400k tells the model to stop at the next safe point and write a continuation section into the block's own brief | 0.9-1.2 B | 12-17% | Medium: a split in the wrong place; a hook that breaks the other two (`DEF-24` shape) | ~150k ctx | Yes | Q1 (thresholds), Q2 (warning tier) |
| 2 | Thin `PROGRESS.md` | 2A: read-only views on `board.ps1` (`-Index`, `-Row`, `-Open`) and the two non-state sections moved out; no row rewritten. 2B (optional, gated): row prose moved to per-row files | **2A: 208 M measured**; 2B adds ~50-80 M | 2.9% (+1%) | 2A low; 2B medium (contradicts `0080` Q27a) | 2A ~150k ctx; 2B ~200k | Yes | Q3 (2B yes/no/partial) |
| 3 | Read by section | `scripts/tools/section.py` prints one heading's section of a record or brief in one call, with the record's heading list above it; wording change in `CLAUDE.md` context economy | **140 M measured** | 1.9% | Low; a partial read can miss a superseding decision -- mitigated by printing the heading list | ~100k ctx | Folded into 2's record | none |
| 4 | Scratch scripts | Not the heredoc (neutral, see 5.4). Three real levers: never `Write` an existing file; analysis work in its own short session; the per-block evidence assembler becomes a tracked tool driven by a small spec | **200 M measured** | 2.7% | Low for the first two; medium for the assembler tool (touches evidence integrity -- its own record) | rule change ~0; assembler tool ~200k ctx | Assembler: yes | Q4 (build the assembler tool now or later) |
| 5 | Trim the preamble | `CLAUDE.md` 32 KB -> ~15 KB (stories move, rules stay); `run-block` 15 KB -> ~9 KB; `claude-api` skill off for this repo via `skillOverrides`; `MEMORY.md` consolidated; unused plugin skills hidden | **452 M measured** | 6.2% | Low-medium: a trap whose story moved is a trap a session may re-hit -- mitigated by keeping every imperative sentence and checking the list after the edit | ~120k ctx | Yes | Q5 (which skills to hide) |
| | **Non-split subtotal (2-5)** | | **1.00 B measured** | **13.7%** | | | | |
| | **Combined with change 1** | | **1.6-1.9 B** | **22-26%** | | **~5 blocks, ~60-100 M tokens one-off** | | |

Payback: the one-off cost is under half a day of the current 262 M/day burn.

---

## 2. Change 1 -- split long sessions at 400k

### 2.1 The numbers

| Fact | Value | Source |
|---|---|---|
| Calls above 400k context | 3,509 (11.9% of calls), 1.77 B tokens (24.3% of bill), mean depth 504k | `rep3.txt` histogram |
| Calls above 300k | 7,960 (26.9%), 3.30 B (45.2%) | same |
| Median depth by call ordinal | #1 72k, #25 150k, #50 206k, #100 282k, #150 345k, #200 433k | `rep3.txt` |
| Session length | p50 82 calls, p75 131, p90 186, p99 294, max 494 | `rep6.txt` |
| Sessions that compacted | 1 of 322 | `rep.txt` |
| Outliers | depth 465k by call #10 and 713k by call #25 exist -- single pastes, not growth (see 6.3) | `rep3.txt`, `rep4.txt` |
| What a hook can see | no hook receives context size; every hook receives `session_id` and `transcript_path`; the transcript "is written asynchronously and may lag" | hooks.md, quoted by the guide agent 2026-09-09 |
| Transcript shape (observed, not documented) | assistant records carry `message.usage` with `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`; the sum is the depth of that call; the `tool_result` record that follows carries none | this session's own transcript and `6a582f2a`'s, read 2026-09-09 |
| Channel to the model | `PostToolUse` exit 2: "Shows stderr to Claude; the tool already ran" | hooks.md exit-code table, quoted 2026-09-09 |
| Hook latency floor | `powershell.exe -NoProfile` start 215-230 ms; `Get-Content -Tail 40` on a 6 MB transcript 160 ms (1.1 s once, cold) | measured 2026-09-09 |
| Auto-compaction as an alternative | no `autoCompact*` setting found in settings.md | quoted 2026-09-09 |

### 2.2 Mechanism

**Hook.** `.claude/hooks/context-watch.ps1`, wired under `PostToolUse` with `"matcher": "*"`
in the same three-level shape the two existing hooks use (event -> matcher group -> hooks
array). Pure ASCII, BOM-free, `powershell.exe` never `pwsh`, PS 5.1 dialect. Contract:

- Read stdin JSON; take `session_id` and `transcript_path`. Any parse failure: exit 0, silent.
- Open the transcript with a `FileStream`, seek to the last 256 KB, read to the end. Take the
  last line containing `"cache_read_input_tokens"`; regex the three usage integers; depth is
  their sum. No match, or a shape that does not parse: exit 0, silent. **The transcript's
  shape is observed, not a contract; the hook fails open on any surprise.**
- Thresholds at the top of the script: `WARN = 300000`, `STOP = 400000`, `REPEAT = 50000`,
  each overridable by an environment variable so the unit test and the fresh-session proof
  can fire it at a small number.
- Marker `.claude/hooks/.context-watch-<session_id>.log` (gitignored by `*.log`, the same
  device the Stop guard uses) records the depth at the last fire.
- `depth >= STOP` and (no marker, or `depth - last_fire >= REPEAT`): write marker, print the
  STOP message on stderr, **exit 2**. `depth >= WARN` and no marker: write marker, print the
  WARN message, exit 2. Otherwise exit 0. **The hook never blocks anything** -- on
  `PostToolUse` the tool has already run; exit 2 only delivers the text.

**The message** (fixed text, so a session can quote it and a test can grep it):

```
CONTEXT-WATCH STOP: context is <N> tokens (limit 400000). Stop at the next safe point
per run-block section 2 "Context pause": finish the step in flight and start no other;
commit nothing speculative; append "## Continuation from session <id>" to this block's
own brief; end the turn with the line PAUSED FOR CONTEXT. The operator starts a fresh
session on the brief.
```

The WARN text is the same with `WARN` and "plan the next safe point; do not open a new
step that cannot close inside ~100k tokens".

**Procedure.** `run-block` gains a section 2 paragraph, "Context pause", with three
sentences: what a safe point is; what the continuation section holds; what the session says
when it stops. A safe point is the operator's own ruling of 2026-09-09 ("the step in flight,
never the whole opening instruction"): the current edit-and-test cycle committed or left
uncommitted and described; never between opening a ledger entry and the push (RC-3);
never during a detached close; never mid-assembly of an evidence file. The continuation
section is the closure report's shape, derived not remembered: SHAs landed (or "nothing
committed"), `git status --porcelain` verbatim, the next step verbatim from the brief's
step list, every measurement taken so far with the command that produced it. The block's
own brief is already in `brief_check`'s allowlist (`brief_check.py:563` adds `brief_rel`),
so this append needs no tool change. Under a `ping`/`auto` brief the pause pushes a
notification exactly as a halt does (`0085` decision 6).

**The transition itself is the operator's.** No documented hook or tool starts a new
session; `/clear` and session starts are user-initiated. The operator already does this by
hand (`/handoff` appears 106 times in 28 days of transcripts; `/clear` 26 times). The hook
makes the moment deterministic and the handoff complete; it does not press the button.

### 2.3 What changes and what stays

| Changes | Stays |
|---|---|
| `.claude/settings.json`: one new `PostToolUse` entry, same shape as the other two | Both existing hooks, byte for byte |
| `.claude/hooks/context-watch.ps1` (new) | `stop-check.ps1`, `board.ps1`, `close-block.ps1` |
| `scripts/tests/context-watch.tests.ps1` (new, hand-rolled like `close-block.tests.ps1`, wired as a preflight gate only if the operator wants a gate -- default: run by the block and by the fresh-session proof) | `brief_check.py` |
| `run-block` section 2: "Context pause" | `CLAUDE.md` hook section gains one bullet naming the third hook |
| A decision record: the hook, the numbers, the procedure | |

### 2.4 Tests that pin it

1. **Unit** (`context-watch.tests.ps1`, fixtures in a temp dir, never the real transcript
   store): below WARN exits 0 with empty stderr; at WARN exits 2 once and 0 on the next call;
   at STOP exits 2, then 0 until depth grows by REPEAT; empty stdin, malformed JSON, missing
   `transcript_path`, a transcript with no usage line, a transcript whose usage line is the
   last 300 KB of one record -- all exit 0 silent (fail-open); the marker is written under
   `.claude/hooks/` and matches `*.log`; the script's bytes are all < 128.
2. **Wiring** (the `DEF-24` rule, "a hook you have not seen fire is not wired"): spawn
   `claude -p` with tools allowed for one `echo` and the STOP threshold overridden to a small
   number; assert `.smoke.log`, `.stop-check.log` **and** the new marker each gain exactly one
   line from that session, and that the reply quotes the `CONTEXT-WATCH` text verbatim --
   that last assertion is the only proof the model received the message.
3. **Latency**: 30 consecutive calls with and without the hook, wall-clock difference
   recorded; the record states the per-call cost. Ceiling to record against: 500 ms.
4. **Parity** (I2): `board.ps1 -Check` PASS before and after; the Stop guard fires as before
   in the spawned session.

### 2.5 Quality risks and mitigations

| Risk | Mitigation |
|---|---|
| The split lands in a bad place (mid-close, between ledger and push) | The procedure names the forbidden places; the message says "next safe point", not "now"; the hook is advisory by construction |
| The next session lacks state | The continuation section is derived, not remembered, and `run-block` 1.4 already re-derives every `facts[].rederive` on open |
| A malformed entry takes down the existing hooks (`DEF-24`) | Same-shape rule; the spawned-session proof checks all three logs, not just the new one |
| A paste-driven spike (505k in one message) fires STOP at call #10 | Change 5 turns the paste source off; the message prints the depth so the session can see the spike is not growth |
| Latency on every call | Measured, ceiling recorded, fail-open; seek-based read, not `Get-Content` line enumeration |
| The transcript lags the in-memory conversation | Accepted: one call stale at a 400k threshold is noise |
| Compaction summary as the alternative | Declined: a compaction summary is a claim with no command output beside it, which this repository's evidence rules do not accept; the continuation section carries its commands |

### 2.6 Savings derivation

Every call above the threshold would instead have run in a continuation session at roughly
(72k preamble + ~60k re-open + its own growth), i.e. the observed ~200k median at call #50.

- Hard stop at 400k: `3,509 x (504k - 200k) ~ 1.07 B`, minus re-open cost (about 45
  sessions crossed 400k, ~20-30 orientation calls at ~100k each, ~100-150 M) -> **~0.9-1.0 B**.
- If the 300k warning makes sessions split around 350k on average: calls above 350k are
  5,281 at mean 460k -> `5,281 x 260k - 150 M ~ 1.2 B`.
- Range **0.9-1.2 B / 28 d, 12-17%.** The single largest item in this plan.

---

## 3. Change 2 -- thin `PROGRESS.md`

### 3.1 The numbers

| Fact | Value | Source |
|---|---|---|
| File | 625,433 bytes, 2,121 lines | measured 2026-09-09 |
| Board rows | 205 rows; 449 KB, of which the scope field is 420 KB and the six machine fields (id, status, lane, dep, spec, proof) are 29 KB | measured |
| Row length | mean 2,191 chars; 83 rows > 2 KB, 36 > 4 KB, 5 > 8 KB; max `P16-I3` at 11,132 | measured |
| Other sections | Candidates 123 KB (lines 911-2121); Standing obligations 28 KB (563-910); Known-partial 2 KB; Cut 2 KB; header 2.6 KB | measured |
| Access | 1,164 shell reads, 373 shell greps, 176 `Read` calls; 317 M carry tokens (7.6% of content carry, 4.3% of bill) | `rep5.txt`, `rep6.txt` |
| Worst single accesses | `grep -n "P14-I" PROGRESS.md \| head -50` returned 28.5k chars and cost 4.3 M carry; `grep -n "P14" ... \| head -60` 29k chars | `rep5.txt` |
| What reads it by machine | `board.ps1` parses `- [ ] ID \| ... ` rows (seven fields) and `- partial:` lines, nothing else (`board.ps1:200-262, 511`); `close-block.lib.ps1:318-340` rewrites one row line; `brief_check.py:53` allowlists the path | read 2026-09-09 |
| What the design says | a board row is "*What and where* ... **one-sentence scope** ~30 words" (`0080` decision 1); "New rows are ~30-word pointers ... The 94 existing rows are not rewritten (Q27a): closed rows are records" (`0080` decision 6) | `0080` |

The design is already the thin form. The drift is that rows written since `0080` carry
authoring notes, gate answers, estimates and review applications in the scope field --
`P16R-E`, a `todo` row, is 1.9 KB.

### 3.2 Mechanism -- 2A (recommended, no row rewritten)

- **`board.ps1` gains three read-only views.** `-Index` prints every row as its six machine
  fields on one line (~29 KB for the whole board, one line per row). `-Open` is `-Index`
  filtered to rows not `done`/`cut`. `-Row <ID>` prints that one row's full line plus any
  `- partial:` line naming it. The parser is the one `-Check` already uses; the views add no
  rule and change no exit code.
- **The two non-state sections move out, verbatim:** Candidates to `docs/board/CANDIDATES.md`,
  Standing obligations to `docs/board/STANDING_OBLIGATIONS.md`. Neither contains a row or a
  `- partial:` line (the block censuses both ranges: zero `^\s*-\s*\[[ xX]\]`, zero
  `partial:`), so nothing a drift control reads moves. `PROGRESS.md` keeps the header, the
  rows, Cut, and Known-partial -- it "remains the only task-state file" (`0080` decision 6
  Q8a) because candidates and obligations are not task state.
- **`brief_check.py` `STANDING_ALLOWLIST` gains `docs/board/*`** so a block can append a
  candidate the way it appends to `PROGRESS.md` today. `forbidden` beats `write_set`
  (`CLAUDE.md` "Before any push" 4) -- the block checks no live brief lists `docs/board/**`
  as forbidden.
- **Wording.** `run-block` 1.1 becomes "run `board.ps1 -Open`; then `-Row <ID>`; never
  `cat`, `Read` or `grep` the whole file". `CLAUDE.md` "Where things live" and "Scope" point
  candidates at the new file. `START_HERE.md` lines 41, 71, 74, 103 likewise.
- **Optional guard, warning only:** `-Check` prints (does not fail on) any row whose scope
  exceeds 400 characters, so the `0080` decision 6 form is visible at every Stop. Per
  `settings.json`'s own rule, guards are added one at a time and proven against legitimate
  work; a warning cannot block, so it is safe to add with the views.

### 3.3 Mechanism -- 2B (gated on Q3)

Each row's scope text moves verbatim to `docs/board/rows/<ID>.md`; the scope field becomes
the row's first sentence, cut at 30 words. Lossless by construction: the block's round-trip
script rebuilds the pre-block file from index rows plus row files and diffs it against
`git show <base>:PROGRESS.md` (I3). `board.ps1 -Row` then prints the row file too.

2B contradicts `0080` decision 6 Q27a as written ("existing rows are not rewritten"). Its
extra saving over 2A is modest (greps on the file itself stop returning prose; `-Row` reads
drop from 2-11 KB to ~200 chars when the prose is not wanted). It is here because the
operator asked for the thin index; it is gated because the operator also decided Q27a.

### 3.4 Tests that pin it

1. `-Index` row count equals `-Check`'s row count (205 at authoring); `-Row` for every id
   returns exactly one row line; unknown id exits non-zero with a one-line message.
2. Round trip (I3): `PROGRESS.md` after the move, concatenated with the two new files in
   the recorded order, equals `git show <base>:PROGRESS.md` byte for byte (after the header
   and section-heading lines the block documents as the only intentional differences).
3. Parity (I2): `board.ps1 -Check` PASS before and after with the same row count and the
   same four `partial:` lines; `stop-check.ps1` exit 0; `brief_check.py staged-check` on the
   block's own staged set.
4. The hand-rolled test file for `board.ps1` views lives in `scripts/tests/` in the
   `close-block.tests.ps1` style (temp-dir fixtures, never the real board).
5. Grep the live briefs for `forbidden` globs that would refuse `docs/board/**`; expect
   zero, record the exit code.

### 3.5 Quality risks and mitigations

**The census was run 2026-09-09, before the block exists** (this is the one check that
decides whether the move can break a drift control): the Standing-obligations range holds
**0** board rows and **0** `partial:` lines, and the Candidates range holds **0** and **0**.
`board.ps1` matches exactly two patterns against this file -- the row pattern
(`board.ps1:248`) and `^\s*-\s*partial:` (`board.ps1:511`) -- and nothing else. The two
sections are therefore invisible to every drift control, and no script reads them by name
(the only hits are an error string and a comment, both about Known-partial, which stays).
**Change 2 cannot break `-Check`.** The block re-runs the census anyway, because the file
moves between now and then.

| Risk | Mitigation |
|---|---|
| A row or a `partial:` line moves with a section | Censused above (0 and 0); re-censused by the block; parity after |
| A citation says "candidate row in `PROGRESS.md`" and a session cannot find it | Live instructions change; frozen records keep their wording, and `docs/board/CANDIDATES.md` opens with one line saying where it came from and at which SHA |
| Sessions keep grepping the whole file | The `run-block` wording, plus the fact that the whole-file grep now returns fewer stray hits |
| 2B loses text | Round-trip diff; the block halts on any byte difference beyond the documented ones |

### 3.6 Savings derivation

**Measured, not estimated** (appendix, M2). All 4,267 accesses to the board in the corpus
were re-costed under the smallest sufficient view -- `-Row <ID>` (2,200 chars) where the access
named exactly one block id, `-Open` (4,200 chars) otherwise, and never more than the access
actually returned:

| | carry tokens |
|---|---|
| actual | 358.4 M |
| under the views | 150.0 M |
| **saving** | **208.4 M / 28 d, 2.9% of the bill** |

- 2B on top: **~50-80 M** (estimate), mostly from greps that stop returning prose.

---

## 4. Change 3 -- read records and briefs by section

### 4.1 The numbers

| Fact | Value | Source |
|---|---|---|
| Block briefs | 1,084 touches, 365 M carry (8.8% of content carry) | `rep6.txt` |
| Decision records | 754 touches, 189 M carry (4.5%) | `rep6.txt` |
| Worst single reads | `P14-J.md` 25k tokens x 291 later calls = 7.4 M; `P14-I.md` 7.0 M; record `0115` 8.5 M over 2 reads; `0117` 6.6 M | `rep4.txt` |
| Sizes | briefs 8-27 KB typical, `P16-R1` 52 KB, `P16-R2` 63 KB; records average 21 KB (165 files, 3.5 MB) | measured |
| The two-step idiom | `grep -n '^## ' file` then `sed -n 'a,bp' file` -- two calls at full depth to read one section | `CLAUDE.md` context economy, as written today |

### 4.2 Mechanism

- **`scripts/tools/section.py <path-or-record-number> <heading-regex>`** prints the file's
  title line, the list of all headings at the requested level (so a reader sees what else
  the record decides -- ~300 chars), then the one section that matches. A record number
  (`0113`) resolves to `docs/decisions/0113-*.md`. One call instead of two; 1-3 KB instead of
  20-28 KB. Pure stdlib; a pytest under `backend/tests` is the wrong home (mypy and ruff
  gates cover `backend/` only), so its test lives beside `brief_check.py`'s in
  `scripts/tools/` and runs in the block.
- **Wording** in `CLAUDE.md` context economy replaces "grep for the symbol first, then read
  around the hit" with: a record is read by decision, another block's brief by section,
  `section.py` is the one-call way; the executing block's own brief is read whole, once, and
  thereafter grepped. The 200-300k row ceiling (operator, 2026-09) already bounds brief size
  at authoring.

### 4.3 Tests and risks

- Tests: heading match by regex, unknown heading exits non-zero with the heading list on
  stdout, record-number resolution, CRLF and LF inputs, a heading inside a fenced block is
  not a heading.
- Risk: a section read misses a later decision in the same record that supersedes it.
  Mitigation: the heading list is always printed above the section. Risk: the tool becomes
  a new way to read a brief in pieces. Mitigation: the wording keeps "own brief, whole,
  once".

### 4.4 Savings derivation

**Measured** (appendix, M3). Every read over 4,000 chars of a decision record or a brief was
re-costed at one section plus the heading list (2,800 chars). Reads of the session's **own**
brief -- the brief path that session touched most -- were left at full cost and excluded:

| | accesses | carry tokens |
|---|---|---|
| own-brief reads, left alone | 224 | 178.9 M (untouched) |
| decision records | 388 | saving **92.2 M** |
| other blocks' briefs | 166 | saving **48.0 M** |
| **total saving** | 554 | **140.2 M / 28 d, 1.9%** |

Its value falls, not rises, after change 1: this is carry, and shorter sessions carry less.

---

## 5. Change 4 -- scratch scripts

### 5.1 The numbers

| Fact | Value | Source |
|---|---|---|
| Tool inputs authored by the model (`Write`) | 2,649 calls, 12.2 M raw tokens, 717 M carry (13.7% of content carry) | `rep4.txt` |
| Of which | product source 385 M, tests 145 M, decision records 106 M, briefs 65 M, scratchpad temp files 150 M | `rep6.txt` |
| Scratchpad reads | 639 touches, 55 M carry | `rep6.txt` |
| Whole-file rewrites | `test_sitl_deploy.py` written twice in one session (32k tokens x 141 + 32k x 142 = 9 M); `smv.py` 61k tokens x 214 = 13 M | `rep4.txt` |
| Assemblers | `assemble_p9g.sh` 15k tokens x 384 later calls = 5.9 M; the P16R-D session's assembler patch failed three times and re-pasted each time (claude-mem observations 11496-11508) | `rep4.txt`; session record |

### 5.2 What the heredoc suggestion does and does not do

A script written by `Write` and a script written by a `Bash` heredoc are both tool inputs of
the same size in the same transcript; the carry is identical. The heredoc is also the shape
this repository has already recorded as unreliable (memory `OBSERVED: the Bash tool mangles
heredoc text`; `CLAUDE.md`'s "do not generate prose from a script at all if the Write tool
will do"). **The plan does not adopt it.** The three levers that do move the number:

1. **Never `Write` an existing file; `Edit` it.** A rule sentence in `CLAUDE.md` context
   economy. The two `test_sitl_deploy.py` writes above alone were 9 M.
2. **Analysis and exploration run in their own short session**, never inside a block
   session. The audit behind this plan was written in a session of its own; the rule makes
   that the norm. A helper subagent would do the same at lower cost, but the operator's
   standing ruling is solo (asked and answered 71 consecutive times), so the plan assumes
   separate sessions and lists the subagent form under Q4 only.
3. **The per-block evidence assembler becomes a tracked tool.** Every block today writes
   a 400-600 line script (15-25k tokens, carried for the rest of the session, revised in
   place when a pattern misses) and then verifies its output structurally against a list of
   thirteen known failure shapes (memory hub `evidence-assembly-traps`).
   `scripts/tools/evidence_assemble.py` takes a small spec (sections, commands, the RESULT
   line each restates) and produces the file, the structural self-check, and the exit codes,
   so the per-block authored text is a 2-4k-token spec. This touches evidence integrity and
   takes its own record. It is the substantive form of change 4 and the only part that is a
   build.

### 5.3 Tests and risks

- Rule sentences: none to pin; the audit's `toolINPUT:Write` line is the measurement.
- Assembler tool: fixtures reproducing each of the thirteen recorded failure shapes (empty
  probe section under a confident RESULT, an unquoted RESULT, a quote that matches from
  elsewhere in the section, a `grep -c` with no token, a command that never ran, ...) each
  made to fail the self-check; a golden run against one recent evidence file's commands
  reproduces its sections.
- Risk: the tool hides a command that did not run behind a green summary. Mitigation: the
  tool prints every command and its exit code verbatim into the section, and the RESULT
  grammar is unchanged -- it restates a value present above it or the self-check fails.

### 5.4 Savings derivation

**Measured** (appendix, M4):

| Lever | accesses | saving |
|---|---|---|
| evidence assembler becomes a spec-driven tool (151 scripts over 8k chars, re-costed at a 3k spec) | 151 | **81.3 M** |
| other analysis scripts over 8k chars, if that work moves to its own session | 156 | **92.5 M** |
| rewriting a file already written in the same session, as an Edit instead | 61 | **25.7 M** |
| **total** | | **199.5 M / 28 d, 2.7%** |

The middle row is the one to read carefully: it is the **whole** carry of those scripts, so it
assumes every one of them moves out of the block session. A realistic half is ~46 M.
One idea in the original ask does **not** appear here because it measured as worth nothing:
a session that `cat`s the run-block skill file after the Skill tool already loaded it happened
**once** in 28 days (97,735 carry tokens). Sessions do one or the other, never both.

---

## 6. Change 5 -- trim the preamble and the `claude-api` trigger

### 6.1 The numbers

| Fact | Value | Source |
|---|---|---|
| Preamble | median 71.8k tokens at call #1; re-billed 2.16 B over 28 d (30% of bill); grew 60.5k -> 84.6k over 29 days | `rep4.txt`; observation 11533 |
| Harness floor, no repo docs, no project settings | **43,244 tokens** (probe A) | measured by experiment 2026-09-09 |
| Repo-controlled part of this repo's 71,861-token call-1 context | **28,617 tokens (40%)**, of which `CLAUDE.md` is **12,691** (probe B minus A); `MEMORY.md` 19,930 bytes; the run-block skill 14,777 bytes loaded once per session | measured by experiment 2026-09-09 |
| `CLAUDE.md` by section | Platform facts 13,470 bytes (42%); Hooks 6,654 (21%); Evidence integrity 2,544; Before any push 1,717; everything else under 1.5 KB each | measured |
| `claude-api` skill | loaded by the model's own `Skill` call in 3 sessions (`5b1e5087`, `bb869cd3`, `6edd82ec`); each load is one user-role text of 937,971 chars (~505k tokens at the audit's 0.539 tok/char); carry 54 M + 39 M + 6.5 M = ~100 M; the first two pushed their sessions past 500k depth at once | transcripts, read 2026-09-09; `rep4.txt` |
| Why it fires here | its trigger is "the prompt names Claude/Anthropic in any form"; every brief and record here names Opus 5 or Fable 5 as session routing (`0080` decision 5); the product ships no Anthropic SDK -- `AnthropicCliProvider` delegates to the installed CLI (`0029` decision 3) | `provider.py:491-495`; the skill's own description |
| The mechanism that exists | `skillOverrides` in settings: `{"skillOverrides": {"deploy": "off", "legacy-context": "name-only"}}` | settings.md, quoted 2026-09-09 |
| Skill use in 28 days | `run-block` 199 sessions; `karpathy-guidelines` 14; `make-plan` 9; `claude-api` 3; `grilling` 2; everything else 0-1 | transcripts, counted 2026-09-09 |

### 6.2 Mechanism

- **`CLAUDE.md`: stories move, rules stay.** "Platform facts" keeps one imperative sentence
  per trap (~3 KB) and moves the provenance and history to `docs/agents/platform-traps.md`.
  "Hooks in this repo" keeps the shape rule, the two-hook (soon three-hook) list, and the
  fresh-session verification command (~1.5 KB) and moves `DEF-24`'s history to
  `docs/agents/hooks.md`. Target 32 KB -> ~15 KB. The block writes the list of every
  imperative sentence before the edit and greps for each after it (I1); `0020` decision 7's
  no-duplication rule is kept by moving, never copying. The `writing-for-agents` skill is
  loaded for the edit.
- **`run-block`**: the LOCAL-ONLY history paragraph and the `/make-plan` mandate essay move
  to the decision records they narrate (pointer stays). Target 15 KB -> ~9 KB.
- **`claude-api` off for this repository**: `.claude/settings.json` gains
  `"skillOverrides": {"claude-api": "off"}` and `CLAUDE.md` gains one sentence saying why
  (routing names are not API work; the provider holds no SDK). The block verifies the
  override is honoured at project scope by spawning a session that asks for the skill.
- **`MEMORY.md`** (user scope, outside the repository): consolidated with the
  `consolidate-memory` skill in a short session of its own; 130 entries with 14 hub entries
  is the shape to keep. Not a block.
- **Unused plugin skills hidden for this project** (Q5): each hidden skill removes its
  description from every call's preamble.

### 6.3 Tests and risks

- The imperative-sentence list: every sentence present after the edit (grep, exit codes
  recorded). `board.ps1 -Check` parity. A spawned session confirms the three hooks still
  fire (the hook section is being edited).
- `skillOverrides`: a spawned `claude -p "invoke the claude-api skill and say what happened"`
  must not load 938k chars; the transcript's largest user-role record in that session is
  measured and recorded.
- **Risk: a moved trap is re-hit. This is the one risk in the plan that cannot be verified
  before the fact, and it belongs to the plan's largest saving.** "Stories move, rules stay"
  assumes the file separates cleanly into the two. Measured 2026-09-09, it does not: of
  `CLAUDE.md`'s 224 sentences, **27% carry an imperative** and **15% are past-tense
  provenance** -- leaving **58% that is neither**, and that 58% is where the judgement lives.
  The line-ending section is the clearest case: two contradictory measurements are
  deliberately "left standing against each other rather than reconciled", and *that* is what
  makes the rule "byte-count the file you actually edited" land instead of reading as
  superstition. Cutting to 17,000 bytes means cutting into the 58%, and whether a session
  still obeys a rule shorn of its reason is a question about model behaviour that no
  pre-check answers.
  **Three mitigations, in order of strength.** (1) The traps that matter most are already
  enforced by tools, not prose -- preflight's .NET format gate, `brief_check`'s E4 guard, the
  hook-shape rule that `settings.json` carries its own copy of -- and those are untouched.
  (2) The change is **one commit that only moves text**, with I3's round-trip proof behind
  it, so `git revert` restores the file exactly; this is the cheapest reversibility in the
  plan. (3) **Stage it**: cut "Platform facts" alone (13,470 bytes, the largest and most
  purely narrative section, ~5,200 tok/call on its own), run the next five to ten blocks, and
  only then cut "Hooks in this repo". If a recorded trap is re-hit in that window, revert and
  say so. **Do not do the whole trim in one block.**
- Risk: the `claude-api` skill is wanted for real one day (a provider that speaks HTTP to
  Anthropic). Then the override is removed by the block that needs it -- a one-line, recorded
  change.

### 6.4 Savings derivation

**Measured by experiment** (appendix, M1), not by counting characters. Three probe sessions
were run in empty temp directories on 2026-09-09 and their call-1 context compared:

| Probe | Contents | call-1 context |
|---|---|---|
| A | empty directory | 43,244 |
| B | A plus this repo's `CLAUDE.md` (32,770 bytes) | 55,935 |
| C | A plus `skillOverrides` turning 40 skills off | 41,903 |

So **`CLAUDE.md` costs 12,691 tokens on every single call** -- 0.387 tok/char, or 2.58 chars
per token. That is far denser than prose (~4 chars/token) because the file is built out of
backticked identifiers, SHAs, paths and record numbers, all of which tokenise badly. B-minus-A
is a controlled measurement: one file, nothing else different.

`skillOverrides` at **project** scope works and is worth **33 tokens per hidden skill per call**.

Applying the measured 0.387 tok/char to the rest, against 29,624 calls in 28 days:

| Item | per call | 28 days |
|---|---|---|
| `CLAUDE.md` 32,770 -> ~17,000 bytes (the realistic target; see below) | -6,103 | **180.8 M** |
| `MEMORY.md` 19,930 -> ~12,000 bytes | -3,069 | **90.9 M** |
| `run-block` 14,777 -> ~9,000 bytes (loaded once per session, ~88 calls of carry, 199 sessions) | | **40.6 M** |
| 40 unused skills hidden | -1,341 | **39.7 M** |
| `claude-api` off (3 loads, 938k chars each, measured carry) | | **100.1 M** |
| **total** | | **452.1 M / 28 d, 6.2%** |

Why ~17,000 and not the 15,000 in the summary: "Platform facts" (13,470 bytes) and "Hooks in
this repo" (6,654) are 62% of the file and mostly narrative provenance; one imperative sentence
per trap plus the hook rules is ~4,500 bytes, which lands the file at ~16,800. A 15,000-byte
result would save 203.8 M instead of 180.8 M.

**A correction to the record.** A claim reached this plan's first draft, from a memory
observation, that the 72k-token preamble is "99% harness-side". It is not. Probe A puts the
harness floor at **43,244 tokens**; this repo's median call-1 context is 71,861. **28,617
tokens -- 40% of the preamble -- is repo-controlled**, and this change reaches most of it.

---

## 7. Sequencing and proposed rows

**Superseded in part by `DEPLOYMENT_AND_VERIFICATION.md` §5**, written 2026-09-09 after this
section. That document sequences by **risk ascending** rather than by value, which splits
`TE-1`: its `skillOverrides` half is the safest change in the plan and ships first, its
`CLAUDE.md` prose half is the only change that can degrade quality and ships last, in two
halves, behind a rule-retention probe. It also adds a stage 0 that builds the measurement
tools, a burn-in window and an explicit gate between every stage, and rollback proofs. The
row list below still stands; the **order** is that document's. Operator question D3 there
settles which ordering governs.

Order by risk and by what each unlocks. Ids and lanes are provisional; the gate session that
accepts this plan assigns them through the normal path and authors the briefs. Routing per
the operator's standing pattern: briefs by Fable, execution by Opus 5, review by Fable;
block 3 (a hook beside a blocking guard, `DEF-24` shape) recommended for Fable execution.

| Order | Row | Lane | Dep | Scope (one sentence) | Record |
|---|---|---|---|---|---|
| 1 | `TE-1` | PLAN | - | `claude-api` off via `skillOverrides`; `CLAUDE.md` and `run-block` trimmed by moving stories to `docs/agents/`; Edit-not-Write and own-session-for-analysis rules added | yes |
| 2 | `TE-2` | L4 | TE-1 | `board.ps1 -Index/-Open/-Row`; Candidates and Standing obligations moved to `docs/board/`; allowlist; wording; scope-length warning | yes |
| 3 | `TE-3` | L4 | TE-1 | `context-watch.ps1` hook, its tests, the fresh-session triple-log proof, `run-block` "Context pause" | yes |
| 4 | `TE-4` | L4 | TE-2 | `section.py` and the context-economy wording | folded into TE-2's |
| 5 | `TE-5` | L4 | TE-2 | evidence assembler tool (only if Q4 says now) | yes |
| 6 | `TE-6` | L4 | TE-2, Q3 | row prose to `docs/board/rows/` with round-trip proof (only if Q3 says yes or partial) | yes |
| - | not a row | - | - | `MEMORY.md` consolidation; the 14-day re-measurement (section 9) | - |

One-off cost: five to six blocks at 100-200k context and 60-120 calls each, ~60-100 M
tokens in total -- under half a day of the current burn.

---

## 8. Questions only the operator can answer

Plain language; the recommended option is first in each list. A number in an accepted option
is binding on the block that implements it.

**Q1 -- the stop threshold.** The ask says 400k. Keep it?
- (a) 400k stop (recommended, as asked; ~0.9-1.0 B saved).
- (b) 350k stop (~1.1-1.2 B; more splits, more re-open cost, still above the 200-300k row
  ceiling so a well-sized row never meets it).
- (c) 300k stop (~1.4 B; a row at the top of its own ceiling would be split routinely --
  quality cost).

**Q2 -- the warning tier.** A warning at 300k costs one message and lets the session choose
its safe point early. Include it?
- (a) yes, at 300k (recommended).
- (b) no warning, stop only.
- (c) a different number.

**Q3 -- row prose (2B).** `0080` decision 6 says existing rows are not rewritten because
closed rows are records. Moving each row's prose verbatim into its own file keeps every
word and changes where it lives.
- (a) do not move row prose; take the views and the section moves only (recommended: the
  extra saving is ~1% and the conflict with your own earlier decision is real).
- (b) move prose only for rows from Phase 12 on -- the rows that were meant to be 30-word
  pointers and are not.
- (c) move all rows.

**Q4 -- the evidence assembler tool.** It is the only build in change 4 and the one that
touches evidence integrity.
- (a) later: put it on the board as a candidate, take the two rule changes now
  (recommended -- the rules are free; the tool deserves its own gate).
- (b) now, as `TE-5`.
- (c) not at all.
- Also, separately: may analysis-type work use a helper subagent instead of a separate
  session? Your standing answer is solo; this plan assumes solo unless you say otherwise.

**Q5 -- hide unused skills for this project.** Every listed skill's description is in every
call. Over 28 days the sessions used `run-block`, `karpathy-guidelines`, `make-plan`,
`claude-api` (now to be off), `grilling`, and a handful of one-offs.
- (a) hide the plugin skills with zero uses in 28 days (recommended; ~2k tokens per call;
  reversible in one line).
- (b) hide nothing.
- (c) you name the list.

---

## 9. How the plan is judged

The audit is the test. `audit/` beside this file holds the seven scripts and the six reports
of 2026-09-09 exactly as the analysing session left them (paths resolve under
`~/.claude/projects/C--Users-maddv-Projects-R2-AI`, this machine's transcript store). Fourteen
days after the last accepted block closes, a short session re-runs `analyze.py`,
`pass3.py` and `pass4.py` over the sessions since that close and records, beside the
2026-09-09 baseline:

| Metric | Baseline (28 d to 2026-09-09) | Target |
|---|---|---|
| Billed input tokens per active day | 262 M | under 200 M |
| Mean context depth per call | 247k | under 200k |
| Share of calls above 400k | 11.9% | under 2% |
| `PROGRESS.md` carry per 28 d | 317 M | under 130 M |
| Median calls to first non-scratch edit | 32 | under 20 |
| Hook wiring | 2 hooks firing | 3 hooks firing, all three logs gaining lines per session |

A metric that moves the wrong way is a finding, recorded and put back to the operator, not
an argument for the next change.

---

## 10. Declined alternatives, so they are not re-proposed

- **Auto-compaction as the split mechanism.** No documented setting controls it, and a
  compaction summary carries numbers with no command beside them.
- **Heredocs instead of `Write` for scripts.** Same tokens; a recorded mangling trap.
- **A generated, tracked `PROGRESS.index.md`.** It drifts; the `-Index` view is derived from
  the file every time and cannot.
- **Restructuring the row grammar.** Every drift control parses it; `0080` decision 6 kept it
  on purpose; the views make it unnecessary.
- **Deleting `CLAUDE.md` traps.** They exist because sessions hit them. Stories move; rules
  stay.
- **Helper fan-out to cut session length.** The operator's ruling is solo; offered under Q4,
  not assumed.

---

## 11. Measurement appendix

Added 2026-09-09 after the operator asked what the four non-split changes are actually worth.
Every number in sections 3.6, 4.4, 5.4 and 6.4 comes from here. Scripts and outputs are in
`audit/` beside this file: `pass8.py`, `pass9.py`, `reports/pass8.txt`, `reports/pass9.txt`,
`reports/preamble-probes.txt`.

**The counterfactual model.** For each real access in the corpus (317 sessions, 29,624 API
calls -- one session larger than the audit's 316/29,555, which was taken a few hours earlier),
the same access is re-costed at what the proposed change would have returned, and the
difference is taken in **carry** -- `tokens x calls remaining in that session` -- using pass4's
calibration of 1.855 chars per token. A counterfactual is never charged more than the access
actually returned, so an access already smaller than its view saves nothing. This is the same
carry model the rest of the plan uses; the numbers are therefore comparable to it.

**M1, the preamble, is a controlled experiment rather than a counterfactual.** Three sessions
were spawned with `claude -p "Reply with exactly: ok"` in empty temp directories, and the
first assistant record's `usage` fields summed to give call-1 context. A and B differ by one
file; A and C differ by one settings key. Probe C also serves as the proof that
`skillOverrides` is honoured at project scope, which Q5 depends on.

**What the numbers do not say.**

1. **They overlap with change 1.** M2, M3 and M4 are carry, and carry is
   `size x calls-remaining`. Splitting sessions shortens the tail, so doing change 1 first
   would cut those three by roughly 35-45%, from 548 M to about 330 M. **Change 5 does not
   overlap**: it is a per-call cost that scales with the number of calls, and splitting does
   not reduce calls. Sequencing the whole plan therefore gives about **1.6-1.9 B**, not the
   sum of the parts.
2. **M4's middle row is a ceiling**, not a forecast -- it assumes every analysis script leaves
   the block session.
3. **The corpus is history.** It measures what the last 28 days would have cost under these
   changes, not what the next 28 will.

**The ranking this produced, which the first draft got wrong.** Change 5 was estimated at
0.3-0.4 B and measures at 0.45 B; it is also the cheapest to build -- three markdown edits and
one settings key, no new code, no drift control touched. It should be done first whatever
happens to the rest, and section 7 already sequences it that way.
