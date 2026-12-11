# 0083 — Remote Control's `--permission-mode` for spawned sessions: `acceptEdits`, provisionally

- **Status:** Accepted
- **Date:** 2026-08-22
- **Decided by:** the operator, 2026-08-22, at `P12-C`'s brief-approval gate. This is the
  answer to the question `0082` decision 4 deferred to that gate and deliberately did not
  take itself.
- **Block:** `P12-C`. This record exists because `P12-C`'s brief requires it: *"The answer
  is recorded in the evidence and, if it is not `default`, in its own decision record — it
  changes what an unattended session may do without asking."* The answer is not `default`.
- **Model:** Opus 5 — `0080` decision 5's default, no escalation triggered.
- **Helper agents:** none. Not put at the gate this session: the operator's standing
  instruction for the session forbade subagent and workflow fan-out outright, which is a
  stronger form of the same answer given **fifty-three** consecutive times through `0082`.
  Ultracode was ON and does not override it.
- **Supersedes / amends:** discharges `0082` decision 4's deferral. Amends nothing else.
  `0080` decision 4 as corrected by `0082` stands in every other respect, `0082`
  decisions 1, 2, 3, 5 and 6 are untouched, and so is `0081`.
- **Related:** `0080` decision 3 (brief approval is the Phase 12 gate), `0080` decision 4
  item 2 (*Push when actions required* is what carries a prompt to the phone), `0082`
  decision 4 (the deferral), `0022`/`0073` (close-tooling ownership — unaffected),
  `run-block/SKILL.md` §5 (the safety-critical list, and why this is not on it).

## Context

`--permission-mode <mode>` sets the permission posture of sessions the Remote Control
**server** spawns. It takes `acceptEdits`, `auto`, `bypassPermissions`, `default`,
`dontAsk`, `plan`.

Two facts about it were measured this session and belong on the record before the choice:

- **It is undocumented.** `claude remote-control --help` on 2.1.226 lists it; the
  published flag table at `code.claude.com/docs/en/remote-control` does **not**. The
  divergence runs both ways — `--debug-file` is likewise local-help-only, while
  `--sandbox` / `--no-sandbox` appear in the docs and **not** in this binary's help. A
  later session that cannot find `--permission-mode` in the documentation has not found a
  removal; it has found the same gap.
- **`P12-C`'s brief recommended `default`.** The operator chose otherwise, with a reason,
  and the divergence is recorded here rather than smoothed over.
- **The flag does not bind a connected device.** Measured during `P12-C`'s first server
  run and recorded as decision 5 below. This was discovered *after* the choice was made,
  and it changes what the choice means.

## Decision 1 — the mode is `acceptEdits`, and it is **provisional**

Server-mode sessions are spawned with `--permission-mode acceptEdits`, **and the connected
device is set to `acceptEdits` too** — decision 5 records why the second half is not
optional, and it is the half a later session will forget.

The operator's reasoning, recorded in their own terms: *"let's do accept edit, with a note
that we will probably have to transition to bypass permissions, can be determined after
testing today."*

`acceptEdits` is the middle of the three real options. File edits proceed without asking.
Everything else — command execution, network access, anything outside an edit — still
raises a permission prompt, and under `0080` decision 4 item 2 that prompt is forwarded to
the phone by *Push when actions required*, where the documentation says it waits without
expiry rather than timing out.

Why not the brief's `default`: it prompts on edits too, and an unattended block that stops
on its first file write has not tested anything about unattended execution. Why not
`bypassPermissions`: it removes the last interactive brake before a single unattended block
has ever run, and this repository carries a **blocking** `Stop` hook, a strictly-serial
lane L1, and a close script that owns every push. `acceptEdits` is the option that lets a
block get far enough to produce evidence about which of the other two it actually needs.

## Decision 2 — what this admits, stated plainly, so nobody has to infer it later

Under `acceptEdits`, a session the server spawns **may** write to any file the session can
reach, with no prompt and no human in the loop at the moment of the write.

The controls that still stand, and which this record does **not** relax:

- **Lane L1 is never `auto`** (`0080` decision 3). `backend/app/graph/**` and
  `backend/app/routes/ingest.py` remain strictly serial and are not reached by an
  unattended tier at all.
- **`frontend/**` is frozen** in v1.0. No block writes to it.
- **`close-block.ps1` is the sole writer of a `done` tick and the sole owner of the push**
  (`0022`/`0073`). `acceptEdits` does not touch that, because the constraint is on *which
  script may act*, not on *whether a prompt appeared*.
- **The `Stop` hook still blocks** on a failing board (`DEF-30`'s two valves).
- **Preflight's ten gates still run before any push**, and the never-weaken-a-gate
  prohibition is unchanged.
- **The safety-critical surfaces still halt** (`run-block` §5, `0020` decision 6):
  interlock, auth/token, Job Object, path guards, the apply/serialization gate, MCP
  exposure, the untrusted-content declaration. A permission mode does not confer authority
  to decide any of those in flight; it only removes a prompt.

**The real exposure this buys**, named rather than left implicit: a wrong edit now lands
silently and is caught by preflight, the board check, or review — not by a human refusing
it at the moment it happens. That is the trade being accepted, and it is accepted
knowingly and reversibly.

## Decision 3 — the revisit is scheduled, not open-ended

This is provisional by the operator's own framing. The revisit trigger:

**Reconsider after `P12-C`'s drills and the first `ping`-tier block**, on evidence of one
of two shapes:

1. **A prompt that `acceptEdits` still raised stalled an otherwise-sound unattended run.**
   That is the case for moving to `bypassPermissions` — and it is a *measured* case, which
   is exactly what `0082` said `0080` decision 4 lacked.
2. **An unattended edit landed that a human would have refused.** That is the case for
   moving back to `default`, and it outranks case 1.

Absent either, `acceptEdits` stands. **A move to `bypassPermissions` takes its own decision
record** — it is a further reduction in what an unattended session must ask about, and the
same reasoning that made this question gate-worthy makes that one gate-worthy too. It is
not a settings tweak a later session may make in flight.

## Decision 4 — this record's own path is added to `P12-C`'s `write_set`

`P12-C`'s brief mandates this record in its prose and omits `docs/decisions/` from its
`write_set`. That is an internal inconsistency in the brief, not a contradiction between
plan and reality: the prose is unambiguous and the omission is clerical.

The brief is itself in its own `write_set`, so the reconciliation is made **in the brief**,
by adding this record's path — the brief brought into agreement with itself. It is recorded
here so that `scripts/tools/brief_check.py staged-check`, which compares the staged set
against `write_set`, reads the amended field rather than flagging a path the brief already
required. No frozen surface moves; `0080` decision 2's field set is unchanged.

## Decision 5 — `--permission-mode` is a **starting default, not a floor**; the device must be set to match

This is a measurement, not a preference, and it was taken during `P12-C`'s first server run.

The server was started with `--permission-mode acceptEdits`. Both the server process
(`PID 23236`) and the session it spawned (`PID 3224`) carry the flag on their command
lines — derived from `Win32_Process`, not assumed. Then, at `2026-08-22T18:15:15.320Z`,
**two seconds after the session spawned and five seconds before its first `init` event**,
the connected device sent an unprompted control request:

```json
{"request":{"mode":"auto","subtype":"set_permission_mode"}, ...}
```

Every one of the four subsequent `system/init` events in that run reports
`"permissionMode":"auto"`. The operator had typed nothing at that point; the device set it
on connect.

**`auto` is materially more permissive than `acceptEdits`.** The published definitions:
`acceptEdits` *"Automatically accepts file edits and common filesystem commands such as
`mkdir`, `touch`, `mv`, and `cp`"*; `auto` *"Auto-approves tool calls with background
safety checks that verify actions align with your request"*. `acceptEdits` auto-approves
**edits and a named set of filesystem commands**; `auto` auto-approves **every tool call**,
arbitrary shell and network included, with a classifier standing in for the operator.

**The decision, taken at the gate once the finding was put:** keep
`--permission-mode acceptEdits` on the server **and set the connected device to
`acceptEdits` as well**, so the posture the flag names is the posture that actually runs.

**The limitation, recorded so no later session assumes otherwise:**

- **A connected device can raise or lower the permission mode of a session at any time**,
  and does so on connect without being asked. The server flag governs a session only while
  no device has set one.
- **Therefore `--permission-mode` alone is not a control.** A record, a brief, or a review
  that cites the flag as evidence of what an unattended session may do is citing a default
  that something else has probably already overridden. Check the session's `init` event in
  the `--debug-file`, which reports the effective mode — that is the only place this run
  could be checked from.
- **Nothing in the documentation states this.** `--permission-mode` is absent from the
  published Remote Control flag table entirely (see Context), so neither the flag nor its
  override semantics are documented. This record is the only place either is written down.
- **It is not a defect to be fixed here.** It is a property of the product surface, and
  `P12-C` may not change product behaviour. It is a fact to design around.

## Consequences

- Server-mode invocations in `P12-C`'s drills and afterwards carry
  `--permission-mode acceptEdits`. The flag is **not** optional or defaulted — an
  invocation without it inherits `default` and behaves differently.
- **Starting a drain is now a two-step setup, not one.** Pass the flag *and* confirm the
  device's mode. A session started correctly on this machine and then picked up on a phone
  that is set to something else runs in the phone's mode, silently. Decision 5.
- The `ping` tier keeps its meaning: questions and non-edit permission prompts still reach
  the phone and wait there. Only edits stopped asking.
- `auto`-tier blocks become possible for lanes that are not L1, with the exposure in
  decision 2 accepted.
- This repository now records a permission posture as a governed decision rather than as a
  command-line habit, which is the point: the flag is undocumented, so nothing outside this
  record would have preserved either the choice or its reasoning.

## Not decided here

- **Whether to move to `bypassPermissions`.** Decision 3 sets the trigger and requires a
  separate record.
- **The other three modes** — `auto`, `dontAsk`, `plan` — were not evaluated. They were not
  the fork the brief posed and no block needs them.
- **Anything about interactive sessions.** `--permission-mode` governs sessions the
  *server* spawns. A session started with `claude` or `claude --remote-control` at the desk
  is unaffected.
