# GitHub pushes — local-only mode

**Mode: LOCAL-ONLY.** Do not `git push`. This is a durable, decided state — not a
short pause pending confirmation. See
`docs/decisions/0176-pushes-pause-a-third-time-the-actions-minutes-are-used-up-and-every-job-of-run-35117312574-was-refused.md`
for the full record, `docs/decisions/0095-cloud-pushes-pause-again-the-actions-minutes-limit.md`
for the previous pause on the same limit, and `docs/decisions/0019-local-only-verification.md`
for the machinery, which both reuse unchanged; this file is the machine-checked marker
`scripts/close-block.ps1`'s gate 0 reads (`close-block.ps1:87-116`, a line-anchored match
since `P15I-01`).

## Why

**The GitHub account's Actions minutes are used up.** Decided by the operator on
2026-09-16, mid-session, in their own words: *"GIThub actions are 100% used up, so for
what requires github actions we'll keep local until it's been reset or until i pay for
more actions."*

It is the same limit `0095` paused for on 2026-08-24 and `0129` resumed from on
2026-08-30, and this time it was **measured on two consecutive runs before the pause was
written**, not inferred:

| Run | Pushed tip | What GitHub did |
|---|---|---|
| `35111758132`, 2026-09-16T14:54Z | `bfdf5b1` | four of five jobs ran and passed; the installer job was **not started**, annotation: *"The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the 'Billing & plans' section in your settings"* |
| `35117312574`, 2026-09-16T15:43Z | `734c10a` | **no job started**: both backend jobs carry the same annotation verbatim, the ubuntu leg was cancelled because its matrix sibling "failed", the C# and installer jobs were skipped; `steps: []`, no runner, no log; the run concluded `failure` four seconds after creation |

Both verdicts are in `docs/verification/PENDING_CI_RECORDS.md` (`5c8e44d` and `0416076`).
The reset date and the paid option are the account owner's; nothing in this repository
reads the balance (`0129` decision 2: the billing API needs a `user` scope the token
lacks) and no session looks at or changes billing settings.

## What this changes

1. `close-block.ps1` reads the marker line this file opens with — an anchored
   line-match since `P15I-01`, and this sentence deliberately does not repeat the
   literal, so prose that mentions the marker can never *be* the marker — and
   closes blocks through preflight → evidence → tick: **no ledger entry, no
   push, no CI watch.** Run `-WhatIf` first and read the mode line it prints.
2. RC-2, RC-3 and RC-4 are **not suspended** — they are rules about pushes, and with no
   push they have nothing to govern. **RC-1 still binds every session**: cite a block id
   and a commit SHA, never a document path.
3. Nothing about a block's evidence-integrity standard changes. Local proof —
   `scripts/preflight.ps1` plus a written evidence file — closes a row, held to exactly
   the standard it always was.
4. **What is actually given up is the two-runner cross-check.** Preflight runs on this
   Windows machine only; CI ran the backend suite on `ubuntu-latest` *and*
   `windows-latest`. `DEF-39` — a Windows-only `ctypes.get_last_error` call that a
   Windows mypy could not see — is what that catches. A block whose diff could
   plausibly behave differently on Linux should say so in its evidence rather than let
   local green imply green everywhere.
5. The working copy stays **ahead** of `origin/main` and the count only grows. That is
   the designed resting state here, not a backlog to drive to zero. The RC-4 verdict
   commit `0416076` is the first commit in it and rides out on the resume push.

## Backup, while this holds

[`scripts/local-backup.ps1`](../../scripts/local-backup.ps1) — a full `git bundle --all`
into `%USERPROFILE%\R2-AI-Backups\`. Written for exactly this state at `0019`, used again
under `0095`, and it is the mechanism again. A bundle is one file and can be copied
anywhere off this machine. **Run it after every close, and before anything risky.**

## Where the repository stood when this pause began

`origin/main` is at `734c10a`, the RC-3 commit that pushed `P17-A`'s brief and the
`35111758132` verdict on 2026-09-16 — every commit through that one is on GitHub. Only
the `35117312574` verdict (`0416076`) and the records written after it are local.
`P17-A` is `todo` and **was not started**: its session prompt made the backlog push a
billing gate, the gate was red, and the session stopped there. `P17-A` executes in a fresh
session and closes through the LOCAL-ONLY path; `0176` decision 4 says what that changes.

## What resuming cloud pushes requires

- **Operator-only, unchanged.** Nothing in `0019`, `0095` or `0176` grants any session
  the authority to resume pushes. The operator named the two conditions: the quota resets,
  or they pay for more minutes.
- The operator deletes this file, or edits it to record `Mode: RESUMED` and a date.
  Either is a sufficient signal: `close-block.ps1` treats the file's *absence* as "push
  normally"; a present file **without** the `LOCAL-ONLY` marker is treated as a **halt**
  rather than as silent permission to push.
- Once resumed, the normal sequence applies unchanged: `preflight.ps1` → open ledger
  entry → push → `gh run watch --exit-status` → record, per RC-1…RC-4. The resume session
  pushes the local commits first, as `0129` did, and its run is the first evidence the
  balance is back.
- Blocks closed locally while `LOCAL-ONLY` held **stay closed**. Resuming does not
  retroactively require re-proving them via CI. `0019` recorded that explicitly, `0095`
  re-adopted it, and `0176` re-adopts it again.

## The option not taken

**Keep pushing, but stop the workflow from running** — a push spends no minutes, only the
run does, so narrowing `ci.yml`'s trigger would let every commit reach GitHub as an
offsite copy. It was put to the operator at `0095`'s gate and **not chosen** (`0095`
decision 6), and it was **not re-put** at `0176`: the operator's instruction was to keep
local, and the bundle above is the offsite copy. It remains the operator's call alone.
