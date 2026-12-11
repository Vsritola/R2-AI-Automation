# Running Claude Code unattended, and watching it from your phone

Companion to `V1_SLICE_MASTER_PLAN.md`. Written 2026-08-11.

**Read this first:** every mechanism below was checked against official documentation,
but Claude Code ships fast and feature availability varies by plan. **Verify each one
against your installed version before you depend on it.** Where the docs were silent
or third-party sources disagreed, this file says UNVERIFIED rather than guessing.

---

## 1. The honest headline

**"Code 24/7" is not achievable here, and chasing it would make your 20 days worse.**
Two reasons, one economic and one structural.

**Economic.** On a Claude subscription, Claude Code, Claude chat, and any scheduled or
cloud runs draw from **one shared usage pool**. A night job that burns your weekly cap
costs you the attended window it was supposed to serve. That is a net loss, because
attended hours are the only ones that can push.

**Structural.** This project's throughput is gated on **pushes**, and every push
requires a human by your own rules: the ledger entry opens before the push (RC-3),
exactly one blocking `gh run watch` follows it (RC-2), and the verdict lands in a
second local-only commit (RC-4). More agent-hours do not raise that ceiling.

**The version worth building instead:** *the night shift buys back attended minutes.*
Every minute you spend at the keyboard on reconnaissance, test scaffolding, dependency
archaeology or plan-drafting is a minute not spent on the irreducible attended work —
deciding, writing the ingest lane, pushing, watching, recording. A one-shot nightly job
that lands a branch you review in ten minutes plausibly reclaims **30–60 minutes of
your window per day**. Over 20 days that is roughly 10–20 attended hours. Real, and
worth building.

What it will not do is ship code while you sleep. Any design that tries will eventually
push unwatched or fabricate an evidence file.

---

## 2. What actually exists

| Mechanism | Runs when your PC is off? | Can reach local files? | Use it for |
|---|---|---|---|
| **Cloud routines** — scheduled or triggered sessions on Anthropic infrastructure. Configured at `claude.ai/code/routines` or via `/schedule` | **Yes** | No — GitHub clone only | Scheduled reviews, PR-triggered work |
| **Local scheduled tasks** — Desktop → Routines → Local, or `/schedule`. Stored under `~/.claude/scheduled-tasks/<name>/` | No — needs the app open | **Yes** | The night shift (§4) |
| **Claude Code on the web** — `claude.ai/code`. Cloud VM, work continues with the browser closed | **Yes** | No | Starting work from anywhere |
| **Remote Control** — `claude remote-control`, or `/remote-control` in a session. A **local** session you drive from the web or phone | No — the local process must stay alive | **Yes** | Watching and steering a real session from your phone |
| **Claude mobile app** (iOS/Android) | n/a — it is a client | No | Monitoring, answering prompts, dispatching to Desktop |
| **GitHub Action** — `anthropics/claude-code-action`, installed with `/install-github-app` | **Yes** | No | `@claude` on issues/PRs, scheduled CI jobs |
| **Headless CLI** — `claude -p "prompt"`, with `--output-format json`, `--allowedTools` | Only if something starts it | **Yes** | The script the night shift actually runs |

**The phone answer, specifically.** Install the Claude app and use **Remote Control**.
It syncs the conversation across devices, lets you answer permission prompts and
questions from your phone, and can send **push notifications** — toggled in `/config`,
with separate switches for "push when Claude decides" and "push when action is
required". Caveats that matter: the local process must stay alive, prompts expire after
about 5 minutes, and terminal-only commands do not work from mobile.

**For unattended runs, Remote Control push is the wrong tool** — it assumes a human
will answer within minutes. Use a hook that calls a notification service instead (§5).

---

## 3. The limits that decide everything

- **The 5-hour window is a rolling gate**, not a clock reset. It starts when you first
  interact and closes 5 hours later.
- **It is shared across Claude Code, Claude chat, and cloud/scheduled runs.** This is
  the single most important fact in this document.
- **A weekly cap sits above it**, on a rolling 7-day window. Switching models does not
  restore access once it is hit.
- Exact hour counts per plan are **not published**. Widely-cited third-party numbers
  exist; treat them as UNVERIFIED.

**The one lever that genuinely decouples the night shift from your day.** Run unattended
work on a separate `ANTHROPIC_API_KEY` (Console billing) instead of your subscription
login. That removes the 5-hour window and the weekly cap for that process, and bills
per token instead. A one-shot nightly Sonnet job on this repo is roughly **$1–3 a
night** — cheap insurance that your night shift cannot eat tomorrow's attended window.

**Do not leave a session open all night.** Idle sessions re-send context on every turn
and lose the prompt cache after an hour. A left-open session is the most expensive way
to do nothing.

---

## 4. The night shift — a design that is actually safe here

The rule that generates everything below: **unattended work produces a reviewable
branch that is never pushed.** Nothing else.

### Safe to run unattended

- Read-only research and probes into a findings file.
- Test authoring **against a contract frozen for at least three commits**.
- Documentation and CHANGELOG drafting; decision-record gap analysis.
- `ruff --fix` / formatting limited to `backend/**` Python.
- Dependency inventory and `THIRD-PARTY-NOTICES` drift checks.
- Running the suites and capturing raw output — behind a hard timeout.
- Drafting a plan into `docs/plans/DRAFT-*.md` for you to read in the morning.

Every one of those is either read-only or writes to a branch nobody else consumes.

**Excluded even though it looks safe:** `dotnet format` fixes. That step is the DEF-19
flake site; reformatting C# unattended changes the exact surface whose CI signal you
cannot currently trust.

### Never unattended — and why, mechanically

1. **Anything that pushes.** Three separate invariants break. The ledger entry must
   open *before* the push, so a process that dies between the two leaves a state the
   next session cannot distinguish from fraud. Exactly one blocking `gh run watch` must
   follow, and a headless process that dies mid-watch produces an unwatched push that
   is **not repairable after the fact**. And the push ceiling is a *human* budget an
   unattended job cannot observe.
2. **Anything writing `docs/verification/evidence/**`.** An unattended agent that
   cannot obtain a real `gh run view` record, while under instruction to finish, will
   synthesize a plausible file. **A fabricated evidence file is byte-indistinguishable
   from a real one.** There is no post-hoc detector. Deny this at the permission layer,
   not by instruction.
3. **Anything near the halt boundary.** Halting is a judgment that *the record
   under-determines the work*. An agent optimising for completion resolves that by
   guessing, and the guess lands in `contracts/` where three later sessions build on
   it. This rule has already fired correctly once — which is evidence it will fire
   again, at 3am, with nobody to hand back to.
4. **Safety-critical rows** (§10 of the blueprint). "Unattended" *is* a reduced tier,
   because the review step is missing.
5. **The single-writer lane** — `backend/app/graph/**` and `routes/ingest.py`. A night
   job editing it silently becomes a second writer against tomorrow's session.

### Setup, once

```bash
git worktree add C:\Users\maddv\Projects\R2-AI-night
```

Night work never runs in your primary checkout. In **that worktree's**
`.claude/settings.local.json`, deny:

```
Bash(git push:*)          Bash(gh run rerun:*)      Bash(gh run watch:*)
Bash(gh pr:*)             Write(docs/verification/**)   Edit(docs/verification/**)
Write(backend/app/graph/**)   Edit(backend/app/graph/**)
Write(backend/app/routes/ingest.py)   Edit(backend/app/routes/ingest.py)
```

Then a Windows Task Scheduler entry running
`powershell.exe -ExecutionPolicy Bypass -File scripts\night-shift.ps1`, which invokes
`claude -p` **once** — not a loop — on Sonnet, with a **60-minute wall-clock timeout**
and `--output-format json` logged into the worktree.

### The queue

At the end of each attended session you write `docs/plans/NIGHT_QUEUE.md`: **one** task,
chosen from the safe list, with its frozen inputs named by path. **No queue file, no
run** — the job exits immediately if the file is missing or older than 24 hours. That
single rule prevents the most likely failure, which is a stale instruction executed
against a moved codebase.

### Stopping conditions — any one ends the run

Queue file missing or stale · the task needs a decision record that under-determines it
· the task would touch the single-writer lane, `docs/verification/**`, or a
safety-critical row · a test fails for a reason not in the queue's expected set ·
60 minutes elapsed · a denied permission fires.

### Red CI overnight

The real danger is not misclassification. It is that a ~29% red rate makes **"re-run and
see"** the statistically rewarded strategy — and a re-run mints a second run id against
the same `headSha`, destroying the one-run-per-push ledger correspondence.

So: the night shift may **read** run records and may never run `gh run rerun`,
`gh run watch`, or `git push`. On a red run it writes one classification *proposal* and
stops. **"Unclassified" is the default**, and the agent may not reason its way from
unclassified to "DEF-19 flake". Clearing a ledger entry is a governance act, not a
diagnosis, and it happens when you are at the machine.

### Your morning, in order

1. `git diff main..night/<slug>` — **the diff is ground truth, the findings file is a
   narrative.** Read them in that order, always.
2. Cherry-pick or discard.
3. The night branch is never merged unreviewed and never pushed.

---

## 5. Notifications — and notification fatigue

Wire a hook to a push service you already carry — `ntfy.sh` with a private topic is the
simplest, needs no account, and works from a one-line `curl`. **Verify the hook event
names against your installed version**; `SessionStart`, `PreToolUse`, `PostToolUse` and
`Stop` were confirmed, others were not.

| Trigger | Severity |
|---|---|
| Night shift hit a halt boundary (under-determined record) | **P1 — wake me** |
| Job attempted a denied action (push, evidence write, lane write) | **P1** — implies a prompt bug, not a near miss |
| Job died without writing a findings file | **P2 — banner** |
| Suite failure not in the queue's expected set | **P2** |
| Weekly usage crossed 70% | **P2** — protects tomorrow's attended window |
| Night branch ready, N files changed | **P3 — silent, morning digest** |
| Red CI observed, classified unclassified | **P3** — you cannot act until you are at the machine |
| Queue file missing or stale, no-op | **P3** |

**Never notify:** per-tool-call progress, successful test runs, commits on the night
branch, or DEF-19 candidates. A notification you learn to ignore is worse than none,
because it trains you past the P1s as well.

---

## 6. Where this fits the 20 days

**Do not build this in Phase 0.** Phase 0 is already 7 sessions and it is the only
thing standing between you and the plan working at all.

Build the night shift **at the start of Phase 1**, once `close-block.ps1` and the hooks
exist and you have watched them behave for a few real blocks. It is one session, it
pays back over the remaining ~15 days, and — this is the point — it is **the only part
of the "24/7" idea that survives contact with your own governance rules.**

If you build only one piece of it, build the queue file and the deny-list. Those are
what make the difference between an overnight helper and an overnight liability.
