# 0086 — The `/clear`-from-phone drill: it works, and a context reset does not reset the context

- **Status:** Accepted
- **Date:** 2026-08-23
- **Decided by:** the operator, 2026-08-23, at a four-question gate. The drill itself was
  chosen over three alternatives (working around the gap, accepting compaction as the
  answer, or running `P13-A` with the deviation logged) on the ground that it was the only
  option that settles the question rather than routing around it. Recording it as its own
  record, rather than folding it into `P13-A`'s gate record, was the operator's answer to a
  fourth question raised by the numbering collision below.
- **Block:** none — a drill run inside the `P13-B` authoring session. Executes no block,
  ticks nothing, writes no evidence file. Its artifacts are this record and two memory
  entries.
- **Model:** Opus 5 — `0080` decision 5's default, no escalation triggered.
- **Helper agents:** none. Not put at the gate: the session's standing instruction forbids
  subagent and workflow fan-out, the same answer given fifty-three consecutive times
  through `0083`. Ultracode was ON and does not override it (`0083` precedent).
- **Supersedes / amends:**
  - **Discharges `0085` decision 2's owed drill** — *"Owed: a drill that issues `/clear`
    from a connected device and records whether the reset happens. Until that drill runs,
    no record may assert that a block boundary can be crossed without someone at the
    machine."* The drill has now run. Decision 1 states the result.
  - **Amends neither `CLAUDE.md`'s Context economy rule nor `0085` decision 2.** Both stand
    exactly as written; decision 2 below records why, after this record's first draft
    claimed otherwise and was corrected at the operator's challenge before the push.
  - **Extends `CLAUDE.md`'s hooks section**, which records claude-mem's hooks as verified
    non-interfering with the repo's blocking `Stop` hook. That verification covered `Stop`.
    Nobody had measured what its `SessionStart` **injects**. Decision 2.
- **Related:** `0085` D1 (the one-long-session drain), D2 (the context reset), D3 (the
  forward-append that makes a reset lossless); `0082` D2 (the retired drain model);
  `0084` (Remote Control's GitHub App dependency, which shaped confound 2);
  `0080` D1 (forward-append), D3 (autonomy tiers).

## Context — what was owed, and why it mattered

`0085` decision 2 amended context economy from *"one block, one session"* to **one block,
one context**, satisfied by a fresh process **or** a context reset inside a live session.
That amendment exists because `P12-C` found there is no way to end a session from the
phone at `--capacity=1`, so the drain could not be serial sessions. The reset became the
boundary instead.

But the instrument was never proven. `0085` decision 2 said so plainly: `/clear` appears in
the documented mobile list — the same list carrying `/exit`, which **is** refused — and
until a drill ran, no record could assert a boundary was crossable without someone at the
machine. Three sessions have since planned around an unproven mechanism.

## Decision 1 — `/clear` issued from the phone works, and it starts a NEW session id

**Measured, not reported.** The subject's own testimony is corroborating detail; the
finding rests on the post-clear transcript.

| Measurement | Value |
|---|---|
| Subject session | `65688e40-e2a9-56be-8d14-2052542fc0d2`, cwd `C:\Users\maddv\Projects\R2-AI` |
| Subject transcript before | 22 lines, 2 user turns, sha256 `b25182c5…`, mtime `18:11:06 -0700` |
| Subject's pre-clear injection | 14,540 bytes, sha256 `5dcc0a02…`, **marker count 0** |
| Post-clear turns landed in | **`ac0d22c8-7829-4342-aefe-1a7f8504ce6b`** — a different session |
| New injection in the SUBJECT's directory | **none** — one file, hash unchanged |
| `standing by for drill three` in post-clear context | **0** |
| `remember this marker` in post-clear context | **0** |

The post-clear session's context holds the `/clear` command record, the question, and the
answer — and **neither pre-clear user turn**. That is positive evidence the conversation
context was reset, independent of what the model said about itself. It also explains the
apparent anomaly that the subject's own folder gained nothing: **`/clear` starts a new
session id**, so the post-clear conversation is recorded elsewhere. A later session looking
for evidence of a reset in the *original* session's transcript will find none, and must not
read that absence as the reset having failed.

**`0085` decision 2's third bullet is discharged.** A block boundary can be crossed from
the phone.

## Decision 2 — claude-mem re-seeds every boundary, including a fresh process — and that does **not** defeat the rule

**This decision was rewritten at the operator's challenge, before this record was pushed,
and the original is quoted below rather than deleted.** The first draft's heading read:

> *"the reset is re-seeded immediately, so "block N+1 does not start with block N's context
> loaded" is FALSE as implemented"*

That was wrong, and wrong in a specific, already-documented way. See the correction at the
end of this decision.

`/clear` resets the conversation. It does not produce an empty context.

claude-mem's `SessionStart` hook injects a *"[R2-AI] recent context"* block into every new
session in this repository — **13,477 bytes** in the post-clear session, 14,540 in the
subject, 12,700 in two earlier ones — summarising the work just done, **including verbatim
strings from the conversations it observed**. In the post-clear session that injection
carried the drill marker **twice**, and the two occurrences have different origins:

- line 128 — claude-mem's summary of the **subject session's own request**;
- line 137 — claude-mem's summary of the **observer session's audit commands**.

**This is the load-bearing half.** The drill was designed with the operator inventing the
marker and never telling the observer, precisely so the value could not reach claude-mem
through the planning conversation. Line 128 proves that was **necessary but not
sufficient**: claude-mem observes the subject session too, so the marker returns regardless.
Only disabling the injection produces a clean slate.

The measurement survived only because the subject **volunteered its source** rather than
answering the question — it reported that it did not have the marker from conversation
memory and named the injection. Had it simply answered correctly, the trial would have
scored a working reset as a failed one.

**It fires on `startup` too, so this was never a `/clear` problem.** The matcher is
`startup|clear|compact`. A fresh process — `0085` decision 2's *other* satisfying option,
and the whole of the original *"one block, one session"* rule — receives the same
injection. Every session boundary in this repository has carried a summary of prior work
since `bun` was installed on 2026-08-22, this record's own authoring session included.
No reset instrument avoids it; only changing the hook would.

**What this means for the rule: nothing. The rule is satisfied.** `CLAUDE.md`'s
*"one block, one context"* lives under **Context economy**, beside *grep for the symbol
first*, *test output to a file*, and *delegate the cheap lookup* — the section is about
**token and window pressure**, and *"block N+1 does not start with block N's context
loaded"* means the window, not the reasoning. Measured against that purpose the reset
works: a long session goes to zero conversation history and comes back with roughly 3–4k
tokens of summary. That is negligible against the window, and it is state a session would
otherwise have to re-derive. **The injection helps the rule's purpose; it does not
frustrate it.**

**The anti-contamination rule is a different one, and it is untouched.** `run-block` §1.3's
author-then-execute split is what guards against block N's reasoning biasing block N+1, and
`0085` decision 2 says in terms that §1.3 is *"not the rule being amended"* and is *"a
different rule stated in nearly identical words."* `CLAUDE.md`'s own bullet ends with the
same warning. §1.3 turns on **who authored the brief**, which an auto-generated summary
cannot change.

**THE CORRECTION, recorded because the error is instructive.** This record's first draft
argued the injection defeated the rule, on the reasoning that an unreviewed summary of
block N reinstates the session-end handoff `0080` decision 1 retired. **That imported
§1.3's concern into the economy rule — the exact conflation both `0085` decision 2 and
`CLAUDE.md` warn about, in the sentence immediately following the rule.** The operator
caught it by asking what the rule was for. Two lessons, and the second is the durable one:
a warning that a rule *"has been conflated before"* is a live hazard, not history; and the
authoring session read that warning aloud into this very record's Context section and
conflated the rules anyway. Cite the rule's own purpose before reasoning from its words.

**What the injection DOES affect, and it is not the rule.** Measurement integrity: a value
spoken in any observed session returns automatically, which is what voided two drill
attempts here and would void any future one. And it is **invisible to the repository** —
user-scope, nothing in `.claude/settings.json`, silent in `git status`. `CLAUDE.md` records
claude-mem's hooks as verified against the repo's blocking `Stop` hook on 2026-08-22 — a
real verification, of a different hook. Verified behaviour of one hook is not verified
behaviour of a plugin.

## Method — three confounds, all in the same direction, all caught before the phone acted

Recorded because the pattern is the finding: **every confound pushed toward wrongly
concluding that phone resets do not work**, which is the expensive direction — it would
have retired a mechanism that works.

1. **The marker leaked into the session title.** Attempt 1 titled the subject
   `Marker DRILL-0085-D2-MARKER-VELVETCROWBAR`. A title is metadata and survives a clear, so
   a cleared session could read the marker off its own title. Cause: Claude Code auto-titles
   from the **first** message. Fix: a neutral opener claims the title, the marker goes in a
   second message.
2. **Wrong working directory.** Attempt 1 ran in `Projects\Nutritional Program`. `0084`
   records that Remote Control requires the Claude GitHub App to include the repository,
   surfacing only as a 400 — so the session might have been unreachable from the phone, and
   `/clear` would have appeared to fail for an unrelated reason.
3. **claude-mem re-injected the secret.** Attempt 2's marker was in the subject's startup
   context at `00:59:47Z`, **63 seconds before the operator typed it at `01:00:50Z`**.
   Fix: operator-invented marker, plus a contamination check made part of the protocol —
   grep the post-clear injection for the value; present means the trial is void.

A fourth slip is recorded rather than hidden: identifying the attempt-3 subject, the
observer printed the first four user turns instead of the title line, putting the marker
into the observer's context ~90 seconds before the clear. It did not change the outcome —
line 128 shows contamination was arriving independently — and the built-in check is what
made the trial survivable either way. **The drill was only interpretable because
contamination was a checked condition rather than an assumed one.**

## Consequences

- The phone can cross a block boundary. `0085` decision 1's one-long-session drain is
  operable as designed, and the desk is not required between blocks.
- **A reset carries a ~3–4k-token summary of prior work forward, at every boundary,
  including a fresh process.** Against the rule's actual purpose this is a benefit, not a
  cost: it is state the next session would otherwise re-derive, bought at a negligible
  fraction of the window. **No change is made and none is owed.**
- **Any value spoken in an R2-AI session reaches later sessions automatically.** Not a
  security finding — the injection is local — but a measurement-integrity one: no future
  drill in this repository may use a secret that has been typed into an observed session,
  and no drill may treat contamination as absent without checking.
- `0085` decision 2's remaining caveat about `/autocompact` and `/compact` is **untouched**.
  This drill exercised `/clear` only.

## Not decided here

- **Whether the injection helps or harms a drain in practice.** Decision 2 settles that it
  does not defeat the rule; it does not establish that the summary is *accurate*. One drill
  is not a sample, and no block has yet been executed across a phone-issued reset. Three
  dispositions stay available if practice shows a problem — leave it, narrow the matcher
  from `startup|clear|compact` to `startup`, or bound the injection's size — and **none is
  taken here**, because nothing measured warrants one.
- **Whether `/compact` and `/autocompact` behave the same way from the phone.** Untested;
  `0085` decision 2's caveat on them stands as written.
- **Whether the three session directories created at `18:13:36`–`18:13:57` are all
  claude-mem bookkeeping.** Observed, not explained; only `ac0d22c8` carried the
  conversation.
