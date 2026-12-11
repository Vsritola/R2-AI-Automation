# 0082 — Remote Control: five corrections to `0080` decision 4, and the cloud-session boundary

- **Status:** Accepted
- **Date:** 2026-08-22
- **Decided by:** the operator, 2026-08-22, at the session gate that opened Phase 12's
  brief-authoring pass. The corrections below are **measurements**, not preferences:
  each was taken first-hand this session against Claude Code `2.1.226` on this machine
  and against the live documentation, and each contradicts or extends something `0080`
  decision 4 asserted from a documentation read alone.
- **Block:** none — an authoring session in the `0079`/`0080` shape. Authors this
  record, `docs/plans/v2/P12-B.md`, `docs/plans/v2/P12-C.md`, and the `PROGRESS.md`
  edits those imply. **Executes nothing, ticks nothing**, pushes once under
  RC-2/RC-3/RC-4.
- **Model:** Opus 5 — `0080` decision 5's default, no escalation triggered.
- **Helper agents:** none. Put at the gate and declined — the **fifty-third**
  consecutive solo answer. Ultracode was ON and does not override it.
- **Supersedes / amends:** `0080` **decision 4 only**, in the five specific respects
  below. `0080` decisions 1, 2, 3, 5, 6, 7, 8 and 9 are untouched, as is `0081`
  entirely. The autonomy tiers, the lane-L1-never-`auto` rule and the Fable consent
  precondition all stand exactly as written.
- **Related:** `0080` (the model this corrects), `0079` (`P11-A`, whose standing
  obligation decision 6 discharges), `0022`/`0073` (close-tooling ownership —
  untouched), RC-1…RC-4 in `MILESTONE_2_MASTER_OUTLINE.md` §7 (decision 5 turns on
  them).

## Context

`0080` decision 4 was written from a single documentation fetch during the nine-round
interview of 2026-08-21. Nothing in it had been executed. This session ran the checks
before authoring `P12-C`'s brief, on the principle that a brief's facts must trace to
something read first-hand, and five of them came back different.

Measured this session, on Claude Code **2.1.226** (native install,
`C:\Users\maddv\.local\bin\claude.exe`, commit `e140b328`):

- `claude remote-control --help` **exits 0** and prints its full 45-line flag table
  with `ANTHROPIC_BASE_URL=https://api.anthropic.com` set in the environment. The
  documentation states eligibility is checked *before* help prints, so an ineligible
  account gets an error in place of that table.
- `claude doctor`, run by the operator in a shell with the same variable **explicitly
  set**, reported the Remote Control section with **no failed check** and
  `No installation issues found`. The documentation states doctor names each failed
  eligibility check individually, environment-variable conflicts included.
- `~/.claude/settings.json` carries **no `remoteControlAtStartup` key**. It does carry
  `inputNeededNotifEnabled: true` and `agentPushNotifEnabled: true`.
- `CLAUDE_CLIENT_PRESENCE_FILE` is **unset**.
- `ANTHROPIC_BASE_URL` is set at **Process scope only** — `User` and `Machine` scope
  both return empty. Something in the launch path injects it.
- `Vsritola/R2-AI` carries **one pull request in its entire history**: `#1 CI seeded-defect
  drill (do not merge)`, branch `ci-seeded-defect-drill`, **CLOSED** 2026-07-28. None open.

## Decision 1 — `ANTHROPIC_BASE_URL` set to `api.anthropic.com` does **not** block Remote Control

`0080` decision 4's setup line reads "`ANTHROPIC_BASE_URL` unset". That is **stricter
than the requirement**. The documented condition is narrower: Remote Control is
unavailable when the variable points *"at a host other than `api.anthropic.com`, such
as an LLM gateway or proxy"*. Pointed at `api.anthropic.com` itself, it is inert.

Two independent probes agree, and both are recorded above: the `--help` exit-0 with the
full flag table, and the operator's `claude doctor` run with the variable deliberately
set. **The setup step is deleted, not merely relaxed** — there is nothing to do.

This matters beyond tidiness. The variable is **Process-scope** here, injected by the
launcher rather than set by the operator, so had the stricter reading been carried into
`P12-C` unexamined, the block would have opened by hunting for an injector to satisfy a
requirement that does not exist. **Precondition before remedy** is the rule that saved
it, and it is the same rule `run-block` §1.4 already states.

**Residual, stated rather than hidden:** the documentation words the pre-help gate as
covering *"signed in with an eligible account"* and does not say whether the
API-endpoint condition is evaluated at that point or later, at connect time. Login and
plan eligibility are therefore **proven**; the base-URL case is **proven by `doctor`'s
per-check output and indicated by `--help`**, which is the strongest evidence available
without connecting. `P12-C` connects, and settles it by construction.

## Decision 2 — server mode stays `--spawn=same-dir --capacity=1`; `--spawn=session` is rejected, and the reason is now on the record

`0080` decision 4 chose `--capacity=1` without naming the alternative, because the
alternative was not in the fetched page. The local binary's own help carries a third
spawn mode:

> `--spawn <mode>` … `session`: single-session mode. Serves exactly one session and
> rejects additional connections. Set at startup only.

and, in the description block, *"or `--spawn=session` for the classic single-session
mode (**exits when that session ends**)"*. `--capacity` is documented as
*"Max concurrent sessions in worktree or same-dir mode"* and **cannot be combined with
`--spawn=session`**.

`0080`'s choice is **confirmed, on a reason it did not state**: `--spawn=session` ends
the *server* when the session ends, so a drain period would need a server restart
between every block. `--capacity=1` lets session N finish and session N+1 begin,
serially — which is what running block after block unattended actually is — while still
having the server itself refuse a second concurrent session, so lane L1's one-writer
rule stays mechanical rather than disciplinary.

**Recorded so it is not re-litigated:** a later session that discovers `--spawn=session`
and reads it as the more correct single-writer setting is reading it wrong. It is more
restrictive in the wrong dimension — it bounds the server's lifetime, not concurrency.
`--spawn=worktree` remains prohibited outright, for the reason `0080` gave.

## Decision 3 — `P12-C` verifies **two** mechanisms, not one

`0080`'s "Not decided here" names a single open question: *"whether server mode's
phone-initiated session creation works"*. Since v2.1.200 the CLI also carries
`-c`/`--continue` (*"Resume the last session in this directory"*) and
`--session-id <id>`, both for bringing sessions back **after the server stops**. This
machine is on 2.1.226, so both are present — confirmed in the local help table.

These are different mechanisms with different failure modes, and conflating them would
let one pass stand in for both. `P12-C` verifies each separately and records each
separately:

1. **Creating a new session on demand from the phone**, against a running server.
2. **Resuming after the server process has stopped**, via `--continue` and via
   `--session-id`.

`0080`'s fallback — decision 3's shape, sessions started at the machine, everything else
unchanged — applies if **(1)** fails. If **(2)** fails the consequence is narrower: a
server restart loses the thread, which costs a session but breaks no governance rule.

## Decision 4 — `--permission-mode` is part of the setup, and the choice is **deferred to `P12-C`'s brief-approval gate**

`0080` decision 4 does not mention it. The local help does:

> `--permission-mode <mode>` — Permission mode for spawned sessions
> (`acceptEdits`, `auto`, `bypassPermissions`, `default`, `dontAsk`, `plan`)

This is load-bearing for unattended execution and nothing has decided it. It sets
whether a session spawned by the server stalls on a permission prompt or proceeds
without asking, and it therefore interacts directly with the `ping`/`auto` tiers:
`0080`'s design leans on *Push when actions required* forwarding prompts to the phone,
which is coherent for `ping` and insufficient for `auto`, where a prompt at 03:00 means
the block simply does not run.

**This record does not choose it.** The choice is a genuine fork with a real safety
dimension — `bypassPermissions` in a repository carrying a **blocking** `Stop` hook, a
strictly-serial lane L1 and a close script that owns every push is not a default to
inherit silently — and `0080` decision 3 already makes **brief approval** the gate for
Phase 12 onward. `P12-C`'s brief therefore **poses it, with options and a
recommendation**, and the executing session does not self-declare it. Recorded here so
that the omission is a known gap rather than a discovery.

## Decision 5 — the cloud-session boundary: `--cloud` is not `--remote-control`, and this repository does not use it

The operator enabled four account-level settings this session — *Create pull request
automatically*, *Create as draft*, *Autofix pull request*, and auto-archive after PR
merge or close. The documentation is explicit that these govern a **different product
surface**:

> `--cloud` creates cloud sessions. `--remote-control` is unrelated: it exposes a local
> CLI session for monitoring from the web.

**They therefore change nothing about `P12-C`, and nothing about how a local session
commits or pushes.** `close-block.ps1` remains the sole owner of the push and the sole
writer of a `done` tick. No part of `0080` decision 4 is affected. The settings are
account-wide, serve the operator's other repositories, and are **not** disabled.

**What is decided is a constraint on this repository**, because three properties line
up badly if a cloud session is ever started here:

1. **A cloud session clones the GitHub remote at the current branch, not the local
   checkout.** Under RC-4 this repository's designed resting state is `ahead 1` with the
   verdict commit deliberately unpushed — at the time of writing, `origin/main` is
   `400717f` while `179c4af` is local-only. A cloud session started in that state reads
   a `PROGRESS.md` whose most recent row still says `todo`. **Every RC-4 rest state is a
   cloud-session trap by construction**, which is a property of the interaction, not a
   defect in either mechanism.
2. **Automatic PR creation routes around `close-block.ps1`**, which `0022`/`0073` make
   the sole owner of the push and the only writer of a status field.
3. **Auto-fix is incompatible with RC-2 and RC-3 as written.** It *"pushes a fix if one
   is clear"* in response to CI failures and review comments. Here every push owes a
   ledger entry opened **before** it (RC-3) and exactly one blocking
   `gh run watch --exit-status` after it (RC-2). An autonomous push satisfies neither —
   mechanically, not as a matter of judgement. The documentation additionally warns that
   auto-fix may reply to PR threads **using the operator's own GitHub account**.

**The constraint, binding from this record:**

- **Do not run `claude --cloud` from this repository.** `--teleport` and
  `--remote-control` are unaffected and remain available; they are different mechanisms.
- **The Claude GitHub App must not be installed on `Vsritola/R2-AI`.** Auto-fix requires
  it, and is a per-PR toggle that additionally requires a PR to exist — this repository
  has one PR in its history and it is closed, so nothing can fire today.
- **If a cloud session is ever genuinely wanted here**, the RC-4 verdict commit is pushed
  **first**, or the session begins from a knowingly stale tree.

**Unverified, and labelled rather than assumed:** whether the Claude GitHub App is
currently installed on `Vsritola/R2-AI` could **not** be determined this session.
`gh api user/installations` returns **HTTP 403** — *"You must authenticate with an access
token authorized to a GitHub App in order to list installations"* — which is a limit of
the CLI token's scope and **is not evidence of absence**. It is visible to the operator
at `github.com/settings/installations`. `P12-C` re-derives it or records that it could
not.

## Decision 6 — `P11-A`'s tag obligation is discharged; the `PROGRESS.md` bullet is corrected in place

The `v1.0.0` tag **is on the remote**, derived this session with
`git ls-remote --tags origin`: `refs/tags/v1.0.0` dereferences to
`ec19e4786bc5492d2af2254baf023fa230cc6de4`, and `refs/tags/v1.0-slice` is unmoved at
`bdb4df7213350dd617530e0437762d7479fce8b7`. The obligation `P11-A` opened under `0079`
decision 4 is therefore **discharged**.

The Standing-obligations bullet in `PROGRESS.md` still asserts the opposite — *"exists
locally and is NOT on the remote"* — and has read false since the tag went up. It was
left deliberately, not overlooked: `P12-A`'s brief fenced `PROGRESS.md` to *"only via
close-block.ps1's tick; no hand edit"*, and that block had already closed when the tag
was pushed.

**The bullet is rewritten to record the discharge, and kept.** It is not deleted: it
carries the reasoning about why `0049` decision 5 and `0079` decision 4 come apart in
PUSH mode, which the next release cut needs. `0079` decision 4's prohibition stands
unchanged and is restated in the rewritten bullet: **a later session must not re-point
`v1.0.0` at the pushed close commit `20a2ad2`**, whose tree reads `todo`.

The other two `P11-A` obligations — the stale `dist/` package and the unproven
`app-v1.0.0` install path — are **not** touched and remain open as written.

## Consequences

- `P12-C`'s brief is written against measured facts rather than a documentation read,
  and carries one genuine open fork (decision 4) to the operator instead of burying it.
- The setup checklist shortens by one item (decision 1) and gains one (decision 4).
- This repository acquires its first standing constraint that is about a **Claude Code
  product surface** rather than about its own code. It belongs in a record because
  nothing in the repository can enforce it.
- The pattern that produced all five corrections is worth naming: `0080` decision 4 was
  a documentation read, and every one of its errors survived because nothing had been
  run. `0080` decision 2's L2 exists to make exactly that failure expensive to repeat.

## Not decided here

- **The permission mode itself** — decision 4 defers it to `P12-C`'s brief gate.
- **Whether to disable the four cloud PR settings globally.** They are account-wide and
  serve other repositories; decision 5 constrains this repository instead.
- **Anything in `0080` other than decision 4**, and nothing in `0081`.
