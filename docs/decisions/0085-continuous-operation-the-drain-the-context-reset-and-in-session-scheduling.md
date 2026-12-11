# 0085 — Continuous operation: the drain becomes one long session, the context reset carries through the brief, and scheduling stays in-session

- **Status:** Accepted
- **Date:** 2026-08-22
- **Decided by:** the operator, 2026-08-22, at a four-question gate opened at the start of
  this session. Every question was put with options, plain-language consequences and a
  recommendation; two were answered with a refinement rather than a bare choice, and both
  refinements are load-bearing below (decisions 2 and 5). The verbatim refinements are
  quoted where they decide something.
- **Block:** none — an authoring session in the `0079`/`0080` shape: authors this record
  and `docs/plans/v2/P13-A.md`, sets one `spec:` field, amends two rule files, executes
  nothing, ticks nothing, pushes once under RC-2/RC-3/RC-4.
- **Model:** Opus 5 — `0080` decision 5's default, no escalation triggered.
- **Helper agents:** none. **Not put at the gate this session**: the operator's standing
  instruction for the session forbade subagent and workflow fan-out outright, which is a
  stronger form of the same answer given fifty-three consecutive times through `0083`.
  Ultracode was ON and does not override it — the `0083` precedent, followed.
- **Supersedes / amends:**
  - **Retires `0082` decision 2's drain model** — serial sessions started and ended from
    the phone — as unreachable, and replaces it (decision 1). `0082` decisions 1, 3 and 6
    are untouched; decision 5 stands as `0084` left it.
  - **Discharges `0080`'s "Not decided here" item on headless scheduled execution**
    (decision 4), which that record said "returns as its own question if wanted."
  - **Amends `CLAUDE.md`'s Context economy rule** *"One block, one session. Fresh session
    at every block boundary"* (decision 2), and **deletes the verbatim duplicate of that
    sentence** at `.claude/skills/run-block/SKILL.md` §2 under `0020` decision 7.
  - **Extends `0080` decision 1** with the missing case: what a forward-append does when
    the next block has no brief (decision 3).
  - **Names the mechanism `0080` decision 3's `ping` tier left unnamed** (decision 6).
- **Related:** `0080` D1 (forward-append), D3 (autonomy tiers), D4 (Remote Control setup),
  D5 (model routing); `0081` (the roadmap this exists to build); `0082` D2 (the retired
  drain model) and D5 (the cloud boundary, as `0084` left it); `0083` (the permission
  mode, and decision 7 below); `0084` (Remote Control's GitHub App dependency);
  `0022`/`0073` (close-tooling ownership — untouched); `run-block/SKILL.md` §1.3
  (author-then-execute — untouched, and decision 2 says why that is not the rule it
  amends).

## Context — what was measured, and by whom

Three of the four facts this record turns on were measured by `P12-C` yesterday and are
in `docs/verification/evidence/v2-p12c-remote-control.txt`. The fourth was measured this
session. None is an inference.

1. **`/exit` does not work from mobile, though it is documented as working.** The `P12-C`
   run-1 debug log carries the attempt from `client_platform android` at
   `2026-08-22T18:52:25Z` and four replies reading *"isn't available in this
   environment"*. Catalogued as divergence 2 of the four in that file's section 13.
2. **At `--capacity=1` there is therefore no way to end a session from the phone**, so
   the slot cannot be freed and a next session cannot be created. `P12-C`'s section 8
   states the consequence in its own words: *"A drain therefore needs someone at the
   machine between blocks, which is the opposite of what the drain was for."*
3. **`0082` decision 2 chose `--capacity=1` precisely to make blocks serial** — *"session
   N finishes and session N+1 begins, serially — which is what running block after block
   unattended actually is."* The finishing half has no phone-side control. The model is
   unreachable as designed, not merely inconvenient.
4. **The documented mobile/web command list is not evidence.** Fetched this session from
   `code.claude.com/docs/en/remote-control`, the list of commands that work from mobile
   and web reads, verbatim: *"Text-output commands: `/compact`, `/clear`, `/context`,
   `/usage`, `/exit`, `/usage-credits` (prints the billing URL instead of opening a
   browser), `/recap`, `/reload-plugins`"*. **`/exit` is in that list**, and fact 1 is
   that `/exit` is refused. So membership of that list tells us nothing about `/clear`.
   This matters because decision 2 leans on `/clear`.

One further product surface was read this session and had not been read before: the
`PushNotification` tool, which the model itself may call and which — in its own words —
*"sends a desktop notification in the user's terminal. If Remote Control is connected, it
also pushes to their phone."* Decision 6 is about it.

## Decision 1 — the drain is one long session running several blocks

`0082` decision 2's serial-sessions drain is retired. In its place:

**One Remote Control session runs several blocks in sequence. No session has to end for
the next block to start, so the missing phone-side session-end stops being on the critical
path at all.**

The operator's answer at the gate, and the reason it is not a novel practice: this is
already what happens. Two closes in one session at `P8R-E`; three at `P8R-C`/`D`/`F`;
three full author-execute-close cycles at `P9-B`/`C`/`D`. The drain was designed around a
session boundary the project had already stopped needing.

**`--spawn=same-dir --capacity=1` is kept, and its justification changes.** It is no
longer the mechanism that makes blocks serial — decision 1 makes them serial by running
them in one session. It remains a **concurrency ceiling**: the server refuses a second
concurrent session in this directory, which is what keeps lane L1's one-writer rule
mechanical rather than behavioural. `0080` decision 4 item 4's *"never `--spawn=worktree`"*
is unchanged and is now the more important half of that line.

**Why raising `--capacity` was rejected**, recorded because it is the obvious repair and
it is wrong: `--capacity <N>` is *concurrency*, not a queue — `claude remote-control
--help` on this binary reads *"Max concurrent sessions in worktree or same-dir mode
(default: 32)"*. Two same-dir sessions run **at the same time in one working tree**: two
preflights, two `close-block.ps1` invocations, two pushes, one index. That breaks RC-2,
RC-3 and the close pipeline, not merely lane L1. The default being 32 is not permission to
use it here.

## Decision 2 — the block boundary becomes a **context reset**, and the brief is what carries across it

The operator's refinement, verbatim, because it is the decision and not a gloss on it:

> *"I'm fine with #1 but we need to ensure that compression and clear are used properly to
> essentially 'restart' the session and clear the context. Whatever we worked out for the
> information handoff to the next session should be used with the clear/compression so
> that important information carries forward."*

**`CLAUDE.md`'s Context economy rule is amended** from *"One block, one session. Fresh
session at every block boundary"* to **one block, one context** — satisfied by a fresh
process **or** by a context reset inside a live session. The rule's purpose was never
process isolation; it was that block N+1 does not start with block N's context still
loaded. A reset achieves that.

**What makes the reset safe is that the handoff is already on disk.** `0080` decision 1
retired the session-end handoff in favour of forward-appending a durable fact into the
*next block's brief* as a `## Carried in from <BLOCK>` section. That was justified as
removing a duplicated document. It is now **load-bearing for a different reason**: after a
reset, the brief file is the only surviving state, so the forward-append is the mechanism
that makes clearing context lossless rather than a convenience.

Three consequences, in force:

- **Binding precondition — do not reset if the next block has no brief.** A reset at a
  boundary where the next row is `spec:-` destroys context that has nowhere to be written.
  Author the brief first, or do not reset. This is the operational half of decision 3.
- **`/clear` is the intended instrument and is UNPROVEN from the phone.** It appears in
  the documented mobile/web list — the same list that carries `/exit`, which is refused
  (Context fact 4). **Owed: a drill that issues `/clear` from a connected device and
  records whether the reset happens.** Until that drill runs, no record may assert that a
  block boundary can be crossed without someone at the machine.
- **Automatic compaction is the floor, and it needs nothing from the phone.** Claude Code
  compacts on its own as the window fills, and the documentation states connected devices
  see the compaction and where it happened. So the worst case if `/clear` is not issuable
  remotely is a *lossier* reset, not a stalled one — and the brief still carries the
  durable facts. `/autocompact <size>` and `/compact` are in the same documented list and
  inherit the same caveat.

`run-block/SKILL.md` §1.3's author-then-execute split is **not** the rule being amended
and is unchanged: a brief is still authored in one context and executed in another. That
rule is about not executing your own fresh reasoning; this one is about context economy.
The two were stated in nearly identical words and have been conflated before.

## Decision 3 — the forward-append gap is closed, and a false line in evidence is recorded rather than edited

**The gap.** `0080` decision 1 tells a block to forward-append a durable fact into the
next block's brief. It does not say what to do when that brief **does not exist** — which
is the normal state, because briefs are batch-authored at a phase gate (`0080` decision 3)
and every Phase 13 row stood at `spec:-` until this session.

**What that gap produced.** `P12-C`'s evidence file states, of its largest finding:

> `Forward-appended to P13-A's brief per 0080 decision 1.`

**No such brief existed when that line was written.** The claim was false at the moment of
writing. It is worth naming precisely why nothing caught it: this repository's defence
against a fabricated `RESULT` is the structural read-back — every `RESULT` line read
against the command output above it — and **a forward-append claim has no command output
beside it**, so the read-back is blind to it by construction. This is the same family as
`git status --porcelain` on a gitignored path and `git diff` on a line-ending flip: the
clean-looking check is the one blind to the question.

**The rule, in force from this record:**

1. A forward-append claim in an evidence file must name a path that **exists at the moment
   the claim is written**. Write the claim after the append, never before.
2. If the next block's brief does not exist, the durable fact goes into a **decision
   record** instead, and the evidence says that is where it went. A fact with nowhere to
   go is a reason to author a record, not a reason to write a claim that is not yet true.
3. `scripts/tools/brief_check.py` is **not** extended to check this. The claim lives in an
   evidence file, which that tool does not read, and `0080` decision 2's field set is
   closed. Stated so a later session does not go looking for a gate that is not there.

**Disposition of the `P12-C` line.** `docs/verification/evidence/**` is a frozen surface
and the line is **not edited**. `docs/plans/v2/P13-A.md` now exists and carries a
`## Carried in from P12-C` section holding that finding, so the sentence is true today.
That it was false when written is recorded here and nowhere else — which is the only
mitigation the frozen-surface rule permits, and the same one `0084` used for `0082`
decision 5's struck bullet.

## Decision 4 — headless scheduled execution: **not adopted**; in-session self-pacing: **adopted**

`0080` left this open — *"Returns as its own question if wanted."* It was wanted, it was
put, and it is answered. Three routes were considered separately, because they fail
differently.

**(a) Cloud-scheduled routines — already forbidden, restated not re-decided.** The
claude.ai routines API schedules *cloud* sessions. `0082` decision 5's first bullet, which
`0084` explicitly kept, is *"Never run `claude --cloud` from this repository"*: a cloud
session clones `origin/main`, and **every RC-4 rest state leaves the remote one commit
behind local `HEAD`**, so a cloud run works from a tree that is stale by construction, not
by accident. No new decision is needed; this records that the question was asked and
answered by an existing constraint.

**(b) Windows Task Scheduler + `claude -p` — not adopted.** `0080`'s two objections stand
unchanged (it bypasses the operator gate; its interaction with the blocking `Stop` hook
and `close-block.ps1` is unproven). A third is added, and it is decisive under the v2
model: **a headless run has no Remote Control connection, so a halt or a gated question
reaches nobody.** The `ping` tier's entire contract is that a halt reaches the phone
(`0080` decision 3). A timer-started run cannot honour it, so adopting headless scheduling
would create runs that are *less* observable than the attended ones it was meant to
replace — silent stalls discovered whenever someone next looked.

**(c) In-session self-pacing — ADOPTED.** A session that is **already running** may
schedule its own continuation: wake after an interval, resume when a long job finishes,
continue at a named time. The distinction that makes this the acceptable one:

| | starts a run | needs the operator's gate | survives session end |
|---|---|---|---|
| Cloud routine | yes | no — bypasses it | yes |
| Task Scheduler + `claude -p` | yes | no — bypasses it | yes |
| **In-session self-pacing** | **no** | **yes — the session was gate-started** | **no** |

Nothing is installed, nothing starts work that a human did not start, and the schedule
dies with the session. It adds endurance without moving the gate, which is the only
property that made the other two unacceptable.

## Decision 5 — usage-window exhaustion is a scheduled resume, not a stall

The operator's refinement, verbatim:

> *"Let's do #2, but we should integrate something for when context limit has been reached
> for the 5-hour sessions, so it can continue as soon as the session limit has been
> reset."*

**Two different limits are named in that sentence and the design must separate them**,
because they have different remedies and conflating them produces a mechanism that fixes
neither:

- **The context window filling** — the conversation grows past what fits. Remedy:
  decision 2's reset (automatic compaction as the floor, `/clear` at a block boundary).
  This is not a stall; work continues either way.
- **The 5-hour usage window exhausting** — the account's rolling limit is reached and the
  session cannot make requests until it resets. Remedy: **decision 4(c)'s in-session
  scheduling.** On exhaustion, the session schedules its own continuation for the reset
  time and resumes there, rather than sitting idle until someone notices.

**Limits of the mechanism, stated so no later session assumes more than was adopted:**

- An in-session schedule **fires only while the session is idle**, is **lost when the
  session ends**, and **expires after 7 days**. It is endurance within a session, not
  persistence across one.
- **Whether a scheduled continuation fires correctly out of a rate-limited state is
  UNPROVEN.** It has not been measured, here or anywhere in this repository. **Owed:
  measure it on the first real drain and record the result** — including what the reset
  time was derived from, since a wrong reset time produces a wake that immediately
  re-exhausts.
- A resume across a usage-window reset crosses a boundary the operator is not present
  for. Decision 2's precondition therefore binds twice over: **the next block's brief must
  exist before a drain begins**, or the resume has nothing to work from.

## Decision 6 — `PushNotification` is the `ping` tier's mechanism, and this record names it

`0080` decision 3 defines `ping` as *"runs unattended, pushes a notification at close or
halt"* and **names no mechanism for it**. `0080` decision 4 item 2 supplies only the
account-level *Push when actions required* toggle, which the documentation ties to
**permission prompts and `AskUserQuestion` questions** — those *"stay open until you
answer them"*, with no expiry.

**A halt is neither of those, and neither is a close.** A block that halts under §7 states
its finding and stops; a block that closes writes evidence and ticks. Neither raises a
permission prompt nor asks a question, so **neither would have pushed anything to the
phone under `0080` as written.** The `ping` tier had a contract and no instrument.

**The instrument is the `PushNotification` tool**, which the model calls directly and
which pushes to the phone when Remote Control is connected. In force:

- **A `ping`-tier block calls it at close and at halt.** A halt's message names the block
  and what is undetermined; a close's names the block and the verdict. Under 200
  characters, one line, no markdown — the tool's own constraint.
- **It does not replace the toggle.** Permission prompts and gated questions still reach
  the phone by `0080` decision 4 item 2. The tool covers the two events the toggle does
  not.
- **Two suppressors now point the same way and have never been measured against each
  other.** `CLAUDE_CLIENT_PRESENCE_FILE` suppresses pushes while the desk is unlocked
  (`0080` decision 4 item 3, verified both directions at `P12-C` E3), and the tool
  independently skips a notification when the operator is active at the terminal. Both are
  correct in isolation. **Owed on the first `ping` block: confirm a halt notification
  actually arrives on the phone with the desk locked** — a `ping` tier whose halts are
  silently suppressed is strictly worse than `attended`, because it looks like it is
  working.

## Decision 7 — `acceptEdits` stands; `0083` decision 3's trigger has **not** fired

Recorded rather than left implicit, because *"reconsider after the first `ping`-tier
block"* reads as a scheduled action and is in fact a **conditional** one.

`0083` decision 3 admits exactly two evidence shapes: (1) a prompt `acceptEdits` still
raised stalled an otherwise-sound unattended run — the case for `bypassPermissions`; or
(2) an unattended edit landed that a human would have refused — the case for `default`,
which outranks (1). **No `ping`-tier block has run**, so neither shape exists and there is
nothing to weigh. `acceptEdits` stands unchanged, on both the server flag and the
connected device (`0083` decision 5's second half, which is the half a later session
forgets).

The trigger becomes live after the first `ping` block. A move to `bypassPermissions` still
takes its own decision record; this record does not pre-authorise it.

## Consequences

- **`P13-A` gets a brief this session** (`docs/plans/v2/P13-A.md`), carrying the `P12-C`
  drain finding as `## Carried in from P12-C`. It is `attended`: it is a gate-record block
  touching the frozen HTTP envelope, and `0081` decision 4 bounds it.
- **The first drain is not this session and is not `P13-A`.** Three things are owed before
  any block runs unattended overnight: the `/clear`-from-phone drill (decision 2), the
  scheduled-resume measurement (decision 5), and the halt-notification confirmation
  (decision 6). Two are one-line observations; none is a block of its own yet.
- **`CLAUDE.md` line 343 is amended** and **`run-block/SKILL.md` §2's verbatim duplicate
  of it is deleted**, per `0020` decision 7's standing instruction to delete rather than
  reconcile a duplicated rule. Amending one copy and leaving the other is exactly how the
  `DEF-24` family of failures starts.
- **The board gains no row from this record, and the three owed items are made binding
  instead.** They are preconditions of a tier, not free-floating work, so **the first brief
  that confers `ping` must discharge all three in its own exit criteria**: the
  `/clear`-from-phone drill (decision 2), the scheduled-resume measurement (decision 5),
  and the halt-notification confirmation (decision 6). A brief conferring `ping` without
  them is non-conforming in the same way a brief conferring `OBSERVED:` without
  enumerating its artifacts is (`run-block` §6). This is enforced by reading, not by
  `brief_check.py` — `0080` decision 2's field set is closed and gains no `ping`
  precondition field.
- **`P13-A`'s approval gate surfaced a second contradiction, recorded here so it is
  findable from the decisions index rather than only from a brief.** `0075` decision 2
  ordered `/settings` retired and the route deleted; **the retirement was never executed**,
  and `0081` decision 3 then scheduled `/settings` *persistence* without mentioning `0075`
  anywhere. The operator's answer at the gate: the two records are about **different
  things** — `0075` retired a page-settings store that duplicated browser storage, `0081`
  wants in-product provider configuration, which has no other home. Both stand; `P13-A`
  adjudicates, `P13-B` executes. The full reasoning, including the credential halt it
  creates, is in `docs/plans/v2/P13-A.md` Q-A and belongs to `P13-A`'s gate record.

## Not decided here

- **Which block is the first `ping`-tier block.** It is not `P13-A`. The tier is conferred
  by a brief (`0080` decision 3) and no later brief exists yet.
- **Whether `/clear` works from the phone.** Decision 2 names the drill; this record
  deliberately records the question rather than an assumption, because the one list that
  would answer it is known to be wrong about `/exit`.
- **Anything about `bypassPermissions`.** Decision 7; `0083` decision 3 still governs and
  still requires its own record.
- **Whether an in-session schedule survives a rate-limited state.** Decision 5 names it as
  unproven and owed.
- **`DEF-56`'s fix.** Unchanged — `0081` decision 3 schedules it at `P13-B`, close tooling
  remains `0022`/`0073`-gated.
