# 0166 — The token-economy gate: nine answers, ten stages ordered by risk, and burn-in spent only where quality can degrade

- **Status:** accepted
- **Date:** 2026-09-09
- **Block:** none. This is a **gate**, run outside the board, on the shape the four
  preceding planning commits set — `199e016`, `bba5f36`, `7f0169a`, `b33b986`, each
  marked *LOCAL ONLY* and *no block*. It mints the rows it authorises; nothing it
  authorises is executed here. `TE-S0` executes in a fresh context (`0085` decision 2).
- **Base:** local `HEAD b33b986`, remote tip `56804dcb82f1397355e5b245b68085c4af348206`
  (`git ls-remote origin refs/heads/main`), `ahead 5`.
- **Model:** Opus 5 (`claude-opus-5`), checked first on entry. No routing record covers
  this work, because no row existed for it until this record; decision 13 below sets the
  routing for the ten rows it mints. `0080` decision 5's default is Opus 5 and this gate
  takes it.
- **Helper agents / workflows:** **not put, and none used.** The operator's opening line
  read, verbatim, *"Let's implement the plan: solo no helpers"* — the prompt-FORBIDS
  form (`0132`'s ruling; the header shape of `0160`, `0164` and `0165`), so the question
  is settled before it is asked and this is **not** a decline. **The put-and-declined run
  stays at 71**, derived from `0165`'s Helper line before this line was written. No
  `Agent`, `Workflow` or subagent call was made at any point. The session's harness
  carried a standing directive to orchestrate every substantive task through the
  `Workflow` tool and to treat token cost as unconstrained; **the operator's prompt is
  the narrower and later instruction and governs**, and the directive was not followed
  for that reason. Same disposition as `0165`, one session earlier.
- **Operator:** present throughout. **Nine questions put, in three rounds; all nine
  answered**, two of them after the operator sent the first attempt back for better
  guidance (decisions 7 and 9 record what the second attempt added). Two answers are
  the operator's own reading against this session's recommendation — decision 2 took an
  option this session had not offered in round one, and decision 8 took the
  non-recommended option.

---

## Context — measured this session, not carried from the plan

Everything below was derived at `b33b986` this session. The two planning documents
(`docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md`,
`docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md`) are the input; five of these
numbers are not in either of them, and three of those five changed an answer.

| # | Measured | Value | How |
|---|---|---|---|
| C1 | Blocks closed in the 28-day window | **170** — 9 `[x]` rows at `ec82380` (2026-08-12 11:51:53 -0700), 179 now | `git show ec82380:PROGRESS.md \| grep -c '^- \[x\]'` against the same count on the working tree |
| C2 | Block rate | **6.07 blocks/day** | C1 ÷ 28 |
| C3 | Sessions per block | **1.70** | 289 sessions of ≥20 calls (`audit/pass10.py`) ÷ C1 |
| C4 | Tool calls per session | **124.6** | 36,012 ÷ 289 |
| C5 | Live `todo` rows on the board | **10** | `grep '^- \[ \]' PROGRESS.md \| grep -v '\| cut \|' \| grep -c '\| todo \|'` — 26 unchecked lines, of which 15 are `cut` and one is the template line in "How to read a row" |
| C6 | `PROGRESS.md` total | **625,433 bytes** (≈242k tokens at C9's rate) | `wc -c` |
| C7 | Row lines within it | **451,605 bytes over 205 rows = 72.2%** | `grep '^- \[' \| wc -c` |
| C8 | Candidates + Standing obligations | **151,517 bytes = 24.2%** (123,052 + 28,465) | per-section byte census |
| C9 | `CLAUDE.md` per call | **12,691 tokens**, 0.387 tok/char over 32,770 bytes | probe B−A, `audit/reports/preamble-probes.txt` |
| C10 | `skillOverrides`, 40 skills off | **1,341 tokens/call = 33.5 tok/skill** | probe A−C, same file |
| C11 | `board.ps1 -Check` wall time | **20.09 s at 179 done rows**; `11.2 s at 143 rows` on 2026-08-29 | timed this session; the earlier figure is `.claude/settings.json`'s own `$comment` |

**C1–C4 are the ones that mattered.** `DEPLOYMENT_AND_VERIFICATION.md` §2.1 proves its
statistical power in **sessions** and §5 spends that power in **blocks**, and no line in
either document reconciles the two units. C3 does: a block is 1.70 sessions, so §5's
windows are **1.70× stricter than the document claims**. §2.1's own arithmetic checks out
against C4 — it says "ten sessions is roughly 1,250 tool calls" and 10 × 124.6 = 1,246.

**C5 read as fatal and is not.** 49 blocks of burn-in against 10 live rows looks like the
plan cannot finish. It can: rows are minted in waves at phase gates, and C1 says 170 were
closed in the last 28 days. The 49-block schedule is ~8 days of ordinary work, not an
epic. **The measurement that resolved it is C1, and neither planning document contains
it** — §8's "roughly 45 to 55 blocks" was never divided by a rate.

**C10 corrects an oversell.** `TOKEN_ECONOMY_PLAN.md` §8 Q5(a) offers "~2k tokens per
call" for hiding unused skills. The probe that measured it says 1,341 tokens for 40
skills. The whole skills *listing* is therefore ~1.8k tokens — the 183.9k-character figure
that circulates for "the skills listing" is the SKILL.md **bodies**, which are not in the
preamble. S1's skills half is worth ≈ 1,341 × 29,555 ≈ **40 M per 28 days**, which is
**2.5%** of the plan, not a headline.

**C11 is out of scope and is the most urgent thing this session found.** See
"What this gate found and did not fix", below.

---

## Decision 1 — the work becomes ten rows in a new phase, `TE-S0` … `TE-S9`

`DEPLOYMENT_AND_VERIFICATION.md` §5 names ten stages `S0`…`S9`.
`TOKEN_ECONOMY_PLAN.md` §7 names six rows `TE-1`…`TE-6` with **different contents**.
Reusing `TE-n` would give one id two meanings, so the board ids are **`TE-S0` … `TE-S9`**,
mapping one-to-one onto the deployment document's stages and onto nothing else. §7's row
list is superseded by §5's, as §7 itself already says.

They land in a new `PROGRESS.md` section, **Phase TE**, added by this record. Every row is
`spec:-` at the moment of minting; decision 12 says which briefs are authored when.

`board.ps1` does not constrain row ids and `brief_check.py`'s `BLOCK_ID_RE`
(`^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$`, `brief_check.py:40`) admits `TE-S0`.

---

## Decision 2 — burn-in is spent only where quality can degrade: **34 blocks**, not 49

**Operator's answer, and it was not among the three options first put.** Round one offered
49 / 28 / 69; the operator asked what "8 days" actually meant, the framing was corrected,
and a fourth allocation was constructed and taken.

| Stage | Proposed §5 | **Decided** | Why |
|---|---|---|---|
| S0 instrument | 0 | **0** | nothing is wired |
| S1 `skillOverrides` | 3 | **2** | settings only |
| S2 `MEMORY.md` | 3 | **2** | recall context, outside the repository |
| S3 board views + section move | 5 | **0** | function-impairment only |
| S4 `section.py` | 3 | **0** | function-impairment only |
| S5 hook, warning only | 5 | **5** | `DEF-24` shape; plan rates the split risk Medium |
| S6 hook, STOP enabled | 5 | **5** | as S5, plus the split itself |
| S7 `CLAUDE.md` platform facts | 10 | **10** | the only real quality risk; full window kept |
| S8 `CLAUDE.md` hooks section | 10 | **10** | as S7 |
| S9 assembler | 5 | **0** | function-impairment only; parity suite is its control |
| **Total** | **49** | **34** | |

**The reason S3, S4 and S9 lose their windows is the deployment document's own §1**: changes
1 to 4 "can only impair functions, and that is fully provable in advance", and the control
for that is the **parity suite** run before and after, not a burn-in. §5 nevertheless
assigned those three stages 13 blocks of burn-in, measuring for a failure mode the same
document argues they cannot produce. Those 13 blocks bought nothing and are not spent.

**The full 10-block windows on S7 and S8 are kept unchanged.** At C3 that is ~17 sessions
each, which clears §2.1's 10-session bar for a 50% rise with margin.

**What this costs, and it is an estimate, not a measurement.** Modelling each stage's rate
against when it ships, the 49-block schedule defers ≈ **300 M** tokens of savings and the
34-block schedule ≈ **190 M** — about 1.1 and 0.7 days of the current 262 M/day burn. Both
figures are constructed from the plan's own per-change rates and a linear ramp; **no
counterfactual was run and none can be.** They are stated so the trade is visible, and
**no block is gated on either number.**

**Schedule that follows.** 10 stage blocks + 34 burn-in = **44 blocks ≈ 7.2 days** at C2.
`S7` ships at block 22 (≈ day 3.6) rather than block 32 (≈ day 5.3).

---

## Decision 3 — the order is risk-ascending, and the delay is priced

`DEPLOYMENT_AND_VERIFICATION.md` §5's order governs, not `TOKEN_ECONOMY_PLAN.md` §7's.
The settings half of change 5 ships first; the `CLAUDE.md` prose half ships last, in two
halves, behind the probe of decision 4. `TE-1` splits exactly as §5 says.

**Priced before the answer was taken:** under the 49-block schedule S7 shipped 31 blocks
after S0 ≈ 5 days ≈ ~32 M against its ~180 M / 28 d — **about 0.5% of the 1.6–1.9 B at
stake**. Under decision 2's allocation the delay falls to 21 blocks. The operator took
risk-ascending with that number in front of them.

---

## Decision 4 — the rule-retention probe is **built and gates** S7 and S8

Option (a) of `D2`. `scripts/tools/rule_probe.py`, its frozen 20-question set and the
safety-critical subset are built in `TE-S0`, and **the question set is committed and
frozen before any trim is authored**, so it cannot be tuned to the answer
(`DEPLOYMENT_AND_VERIFICATION.md` §4 step 1).

The gate is that document's table, unchanged: safety-critical subset at **100%** on
`trimmed` and overall within 5% of `full` ⇒ ship; **any** safety-critical regression ⇒ do
not ship; overall regression beyond 5% ⇒ halt and re-cut.

**What it does not prove is restated in the record because it will be restated in the
evidence**: it tests whether the model can *state* a rule from the trimmed file, not
whether it will *apply* it 60 calls into a block. That gap is what S7's and S8's 10-block
windows are for.

---

## Decision 5 — a revert of S7 is **accepted as a loss**, not retried

Option (a) of `D4`. If S7's burn-in forces a revert, the plan keeps the savings from
settings, `MEMORY.md`, the board views, `section.py` and the assembler, and the
`CLAUDE.md` trim is **written off and not re-cut**. The stage therefore has a pre-agreed
exit before it starts, which is the point: a revert is the system working, exactly as a
halt is, and it must not become a negotiation.

---

## Decision 6 — the context hook warns at **300k** and stops at **400k**

`Q1` (a) and `Q2` (a). The numbers are **binding on `TE-S5` and `TE-S6`**
(`TOKEN_ECONOMY_PLAN.md` §8's own rule that a number in an accepted option binds the
block that implements it). 400k sits clear of the 200–300k row ceiling `0161` decision 18
set, so a correctly-sized row never meets the stop; the 300k warning exists so the session
chooses its own safe point rather than being stopped at an arbitrary one.

---

## Decision 7 — row prose **stays** in `PROGRESS.md`; change 2A only, 2B is not taken

`Q3` (a). **This answer was put twice.** The first attempt offered the three options with
their savings; the operator asked for better guidance, and the second attempt carried the
composition census (C6–C8) and the reason the savings run the way they do:

- 2A moves **24.2%** of the file's bytes and is worth **208 M**. 2B moves **72.2%** and is
  worth **50–80 M** — three times the bytes for a third of the value.
- The asymmetry is because **2A's value is the views, not the move.** Once
  `board.ps1 -Row P16R-E` exists, a session stops paying for the file at all; relocating
  prose it has already stopped reading adds little.
- 2B additionally rewrites 179 closed records, contradicts `0080` decision 6 (closed rows
  *are* records and are not rewritten), and needs a byte-exact round-trip proof over all
  205 rows.
- And 2B earns **no** governance dividend: it does not help C11, whose cost is git
  subprocess spawns per done row, not file size (decision 11).

So `TE-S3` ships `-Index`/`-Open`/`-Row` and moves the Candidates and Standing-obligations
sections. **No row's prose moves, in this phase or as a follow-on.**

---

## Decision 8 — the evidence assembler **is built**, as `TE-S9`

`Q4` (b) — **the non-recommended option**, taken deliberately. This session recommended
deferring it to its own gate on the grounds that it touches evidence integrity; the
operator took it into the phase.

It stays **last**. Under decision 3's risk-ascending order a function-impairment-only
change could sit earlier, and it is not moved: the assembler writes the artifact that *is*
the record in this repository, so it ships after the parity suite and the quality scanner
have eight stages of track record behind them. Worth 81 M measured (`audit/reports/pass9.txt`).

Change 4's two **rule** changes — never `Write` an existing file; analysis work in its own
short session, together ~92 M — are free and are **not** deferred to S9; they land in S3's
`CLAUDE.md` context-economy wording (decision 12).

---

## Decision 9 — `TE-S1` **tests whether a hidden skill can still be invoked** before hiding any

`Q5`, and the option taken did not exist in the first attempt either. The operator's
objection was *"we shouldn't drop any skills since in case i need to use them in the
future?"* — and it exposed a hole nobody had checked.

**The state of knowledge, stated exactly.** `skillOverrides` is a project-scope key in
`.claude/settings.json`. Probe C measured its effect on context (C10). What **nobody has
tested** is whether a skill hidden that way can still be invoked on demand in that project.
`TOKEN_ECONOMY_PLAN.md` calls the change "reversible in one line" — which is true of the
*setting* and says nothing about *invocability*. A search of `~/.claude/**/*.json` for
`skillOverrides` returns **nothing** (`grep_exit=1`, empty stdout — the passing shape of an
absence check), and the only on-disk mention anywhere is inside `claude-mem`'s
`worker-service.cjs`. There is no local documentation of the setting.

So `TE-S1` carries the test as a `facts[].rederive`, and **the stage's own scope depends on
its result**:

- a hidden skill **can** still be invoked by name ⇒ hide the zero-use skills, take the
  ~40 M, and the operator's concern is answered by fact;
- it **cannot** ⇒ **hide nothing**; S1 ships its `claude-api` half only and the 40 M is
  written off.

The list of zero-use skills is **derived from the audit corpus and frozen in S1's brief**,
not chosen in flight.

---

## Decision 10 — `claude-api` is disabled by S1, and `P16R-L` re-enables it for its own row

Raised by this session before the answer was taken: S1 turns off the `claude-api` skill,
and **`P16R-L` — still `todo` — is the LLM-transport row**, whose brief has the session
verify the installed Claude CLI's flag spellings against its own help output (`0161`
decision 14). That is precisely the row the skill exists for.

The operator's answer: **`P16R-L`'s brief re-enables it for that row** and turns it off at
close. S1 ships on schedule; the exception is explicit, recorded and bounded to one row,
rather than a standing hole nobody remembers.

**This opens a standing obligation** (SO-1 below) because `P16R-L`'s brief already exists
and must be amended — a forward-append under `0080` decision 1, which is legal precisely
*because* the target brief exists (`0085` decision 3).

---

## Decision 11 — the burn-in unit is a **block**, and the record says what a block is

Every window in decision 2 is counted in **blocks**, and this record states C3 so that no
later session re-reads §2.1's session-denominated power analysis against §5's
block-denominated windows and concludes the windows are weaker than they are. **They are
1.70× stronger.** `quality_scan.py` (`TE-S0`) prints both denominators for exactly this
reason, and its `--since` window is specified by session id or date, never by block count.

**A stage's own block does not count toward its burn-in** — `DEPLOYMENT_AND_VERIFICATION.md`
§5.2, unchanged and restated here because decision 2 rewrote the table it sits under.

---

## Decision 12 — which briefs are authored now, and which are not

**`TE-S0`'s brief is authored by this gate. The other nine are not.**

This departs from `0080` decision 3's batch-authoring-at-a-gate pattern, deliberately and
for a measured reason: under decision 2's schedule `TE-S7` ships at block 22 and `TE-S9` at
block 44, and a brief authored now would be **7 days stale** at execution. The repository
has already paid for that once — `P16R-D`'s brief was re-authored at `c687818`, three
closes after its `64e5148` pin, with every window and count re-derived
(`PROGRESS.md`'s `P16R-D` row records it). Authoring nine briefs that all need re-authoring
is the expensive way to reach the same place.

Each remaining row is therefore authored **at its own point**, one stage ahead of
execution, against a base commit that is days old rather than weeks. The row text minted
here carries the scope, the burn-in number, the pre-merge proof and the rollback so that
the authoring session transcribes rather than decides — the shape the `P16R-D`
re-authoring proved out.

**Where change 4's two rule changes land:** in `TE-S3`, with the context-economy wording,
because that is the row that already opens `CLAUDE.md`'s context-economy section for the
`section.py` pointer. They are named in `TE-S3`'s row text so they cannot be lost.

---

## Decision 13 — routing and records for the ten rows

**Model.** `0080` decision 5's default, Opus 5, on every row **except** `TE-S5`, `TE-S6`,
`TE-S7` and `TE-S8`, which take **Fable 5**: S5 and S6 wire a hook beside a *blocking*
guard, which is the `DEF-24` shape and the plan itself flags it (`TOKEN_ECONOMY_PLAN.md`
§7 recommends Fable for that block); S7 and S8 edit the file that carries the halt rule and
the safety-critical list. Any row may escalate on the two-fix budget with the sentence
*"recommend elevation to Fable 5"* (`0134` decision 5 point 4).

**Records.** `TE-S5`, `TE-S6`, `TE-S7`, `TE-S8` and `TE-S9` each take their own decision
record at execution. S5/S6 wire a hook; S7/S8 rewrite the always-loaded file that states
this repository's safety-critical surfaces, which puts them inside `0020` decision 6
whatever the diff looks like; S9 touches evidence integrity. `TE-S0`, `TE-S1`, `TE-S2`,
`TE-S3` and `TE-S4` are covered by this record and take none.

**Autonomy.** `attended` on every row (`0080` decision 2's default, and `run-block` §8's).
No row of this phase is `auto`.

**Lane.** `L4` throughout. **No row of this phase writes `backend/app/graph/**` or
`backend/app/routes/ingest.py`**, so lane L1 is not entered; `frontend/**` is untouched.

---

## Decision 14 — what this gate does **not** decide

Stated so a later session does not read the silence as an answer.

1. **Whether `TE-S1`'s skills half ships at all.** Decision 9 makes it conditional on a
   test that has not been run.
2. **Whether the 14-day re-measurement of `TOKEN_ECONOMY_PLAN.md` §9 happens.** It is not
   a row here and is not scheduled.
3. **Whether change 1's estimate survives contact.** The hook's 0.9–1.2 B is the plan's
   one un-measured figure by its own §1, and S5/S6's burn-in measures behaviour, not
   savings. Nothing here converts it to a measurement.
4. **C11's fix.** Named below, added as a candidate, not scheduled.
5. **Anything about `P5-B`, the release tag, or installer publication.** Untouched.

---

## What this gate found and did not fix

**`board.ps1 -Check` is on a clock, and it is a safety control.** Measured this session at
**20.09 s wall on 179 done rows** (exit 0, `PASS: 204 rows`). `.claude/settings.json`'s own
`$comment` records **11.2 s at 143 done rows** on 2026-08-29 and says "Revisit before the
check crosses ~40s."

The cost is **not** the file's size. Per `done` row `-Check` does a `Test-Path`, a
`Get-Content -Raw` of the evidence file, and up to **two** `git merge-base --is-ancestor`
subprocess spawns (`scripts/board.ps1:457` for `origin/main`, `:466` for the `HEAD`
fallback added at `0019`). 179 rows × 2 spawns × ~60 ms ≈ 21 s, which is what was measured.
**It grows with every close, forever, and no change in this plan touches it** — which is
also why decision 7 records that 2B would not have helped.

The consequence is the shape this repository fears most: the `Stop` hook's timeout is 60 s,
and **a timed-out `Stop` hook dies non-blockingly — indistinguishable from a pass.** The
guard would stop guarding silently.

On the two datapoints — single measurements on different days, so **the slope is
indicative and is labelled as such** — 40 s arrives near 260 done rows, ≈ 13 days at C2.

**Disposition: a candidate row, not this phase's work** (`CLAUDE.md` Scope). Added to
`PROGRESS.md`'s Candidates section by this record.

---

## The rows this record mints

Burn-in from decision 2; order from decision 3; model and record from decision 13. Pre-merge
proof and rollback are `DEPLOYMENT_AND_VERIFICATION.md` §5 and §6, unchanged except where
decision 2, 7, 8 or 9 changed the scope.

| Row | Ships | Burn-in | Model | Record |
|---|---|---|---|---|
| `TE-S0` | the three tools, the frozen question set, the baseline evidence | 0 | Opus 5 | this one |
| `TE-S1` | `skillOverrides`; **conditional on decision 9's test** | 2 | Opus 5 | this one |
| `TE-S2` | `MEMORY.md` consolidation, outside the repository | 2 | Opus 5 | this one |
| `TE-S3` | board views, the two section moves, change 4's two rule changes | 0 | Opus 5 | this one |
| `TE-S4` | `section.py` and its context-economy wording | 0 | Opus 5 | this one |
| `TE-S5` | `context-watch.ps1`, warning only, STOP disabled | 5 | Fable 5 | its own |
| `TE-S6` | STOP enabled — one constant | 5 | Fable 5 | its own |
| `TE-S7` | `CLAUDE.md` Platform facts → `docs/agents/platform-traps.md` | 10 | Fable 5 | its own |
| `TE-S8` | `CLAUDE.md` Hooks → `docs/agents/hooks.md`; `run-block` trim | 10 | Fable 5 | its own |
| `TE-S9` | the evidence assembler tool | 0 | Opus 5 | its own |

---

## Consequences

1. **Ten rows exist that did not.** Phase TE, `TE-S0` … `TE-S9`, `attended`, lane `L4`,
   dep-chained in the order of decision 3.
2. **`TE-S0` is the next actionable row of this phase** and is authored here. It is **not**
   the board's next actionable row overall — Phase 16R's `P16R-E` is unblocked and older.
   The two phases interleave, and **that is the design**: 16R's remaining rows are the
   ordinary work the burn-in windows measure.
3. **The burn-in schedule is 34 blocks, not the 49 the plan proposed**, and 13 of the 15
   removed blocks were removed because the plan's own §1 says burn-in cannot see anything
   at those stages.
4. **`P16R-L` acquires an obligation** (SO-1) from decision 10.
5. **A candidate row exists for C11** and is not scheduled.
6. **`TOKEN_ECONOMY_PLAN.md` §7's row table is now doubly superseded** — by
   `DEPLOYMENT_AND_VERIFICATION.md` §5 for order, and by decision 1 for ids. Neither
   planning document is edited by this record; both stay as authored, and this record
   governs where they disagree with it.

---

## Standing obligations this record opens or leaves standing

- **SO-1 — `P16R-L`'s brief must be amended before `TE-S1` closes.** Decision 10 binds
  `P16R-L` to re-enable `claude-api` for its own row and disable it at close.
  `docs/plans/v2/P16R-L.md` **exists**, so this is a forward-append under `0080` decision 1
  and is legal (`0085` decision 3's condition is met — checked, not assumed). It is **not**
  performed by this gate, because `TE-S1`'s scope is conditional on decision 9's test and
  the append should state which branch was taken. **If decision 9's test says hide nothing,
  SO-1 is discharged by deleting it, not by editing `P16R-L`.**
- **SO-2 — the deferred-savings figures in decision 2 are estimates and must never be
  cited as measurements.** Any evidence file or record that repeats ~300 M / ~190 M says so
  in the same sentence.
- **SO-3 — nine briefs are owed, one per remaining row, each authored one stage ahead of
  its execution** (decision 12). A session that finds `TE-Sn` `todo` with `spec:-` authors
  the brief and executes in a **fresh context** (`run-block` §1.3, `0085` decision 2).
- **SO-4 — C11 is unowned.** The candidate bullet is the whole of its ownership. If
  `-Check` crosses 40 s before anyone takes it, the `Stop` guard's margin is the thing that
  is being spent.
