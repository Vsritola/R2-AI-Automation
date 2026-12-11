# 0084 — Remote Control requires the Claude GitHub App on this repository; `0082` decision 5's second bullet is replaced

- **Status:** Accepted
- **Date:** 2026-08-22
- **Decided by:** the operator, 2026-08-22, at `P12-C`'s gate, after the contradiction was
  measured rather than predicted. The measurement is below and it is not ambiguous.
- **Block:** `P12-C`. Discovered *while executing* it, by carrying out `0082` decision 5's
  own instruction.
- **Model:** Opus 5 — `0080` decision 5's default, no escalation triggered.
- **Helper agents:** none. The operator's standing instruction for this session forbade
  subagent and workflow fan-out; see `0083`.
- **Supersedes / amends:** replaces the **second bullet only** of `0082` decision 5's
  binding constraint. That decision's first and third bullets stand unchanged, as does
  everything else in `0082`, `0083`, `0080` and `0081`.
- **Related:** `0082` D5 (the constraint this replaces), `0080` D4 (the Remote Control
  design this protects), `0083` (the permission-mode record from the same block),
  `0022`/`0073` (close-tooling ownership — untouched and still the real control).

## Context — what was measured

`0082` decision 5 recorded, as binding: *"The Claude GitHub App must not be installed on
`Vsritola/R2-AI`."* It also recorded that the app's actual installation state **could not
be determined** — `gh api user/installations` returns HTTP 403 by token scope — and left
`P12-C` to derive it or say it could not.

`P12-C` derived it: the app was installed at **All repositories**, which includes this one.
The operator, following the constraint as written, narrowed the selection to exclude
`Vsritola/R2-AI`. Remote Control stopped working in this directory within minutes.

The evidence, from the two server runs of `P12-C`, same machine, same directory, same
command apart from `--create-session-in-dir`:

| | Run 1, 18:07–18:50Z | Run 2, 19:09Z |
|---|---|---|
| Claude GitHub App scope | All repositories | R2-AI excluded |
| On-demand session creation | **succeeded** (18:15:13Z) | **failed** |
| `repository access check failed` in debug log | **0** | **1** |
| Server capacity gauge | `1/1` after creation | `0/1`, no session |

The server registers itself with the repository's remote URL — from run 2's debug log:

```
[bridge:api] >>> {"machine_name":"...","directory":"C:\\Users\\maddv\\Projects\\R2-AI",
"branch":"main","git_repo_url":"https://github.com/Vsritola/R2-AI.git","max_sessions":1,...}
```

and the service answered:

```
[bridge] Session creation failed with status 400: GitHub repository access check failed.
Either you don't have access to this repository, it isn't included in the Claude GitHub
App's repository selection, or your GitHub connection has expired.
```

The error names the cause itself. This is not an inference from correlation.

## Decision 1 — the dependency is real, and it was not knowable from the documentation

**Remote Control performs a GitHub repository access check when creating a session in a
directory whose git remote points at GitHub, and refuses if the Claude GitHub App's
repository selection does not include that repository.**

Nothing in the Remote Control documentation says so. Its stated prerequisites are an
eligible account, workspace trust, and — for `--spawn=worktree` only — a git repository.
The dependency surfaces only in the 400's message text.

**`0082` decision 5 asserted the opposite in passing**, and that sentence is now known to
be wrong in one specific respect:

> `--teleport` and `--remote-control` are unaffected and remain available; they are
> different mechanisms.

They *are* different mechanisms from `--cloud`, and that half stands. But Remote Control is
**not** independent of the Claude GitHub App. `0082` reasoned about the app solely as
auto-fix's prerequisite and did not know it was also Remote Control's.

## Decision 2 — the constraint is replaced, not merely relaxed

`0082` decision 5's second bullet — *"The Claude GitHub App must not be installed on
`Vsritola/R2-AI`"* — is **unsatisfiable alongside `0080` decision 4**, which makes Remote
Control the operating model for Phase 12 onward. One of the two had to give, and the
operator chose to keep Remote Control.

**`Vsritola/R2-AI` is included in the Claude GitHub App's repository selection.** The
second bullet is struck and replaced by the three controls below, which address the risk
`0082` was actually reasoning about:

1. **Never run `claude --cloud` from this repository.** Unchanged — this is `0082`
   decision 5's first bullet and it was never the problem. Cloud sessions clone
   `origin/main`, and every RC-4 rest state makes that a stale tree.
2. **Never enable auto-fix on a pull request in this repository.** Auto-fix is a **per-PR
   toggle** and requires a PR to exist. It is incompatible with RC-2 and RC-3 for the
   reason `0082` gave: it pushes autonomously, and every push here owes a ledger entry
   opened before it and exactly one blocking `gh run watch` after it.
3. **This repository has no pull-request workflow, and acquiring one is a decision, not a
   drift.** One PR in its entire history, closed 2026-07-28. Single branch, strictly
   serial, `close-block.ps1` the sole owner of every push. A session that finds itself
   about to open a PR here has left the operating model and should halt.

## Decision 3 — why this is a weaker guard, said plainly rather than glossed

`0082` decision 5's second bullet was a **structural** control: with the app absent,
auto-fix could not fire whatever anyone did. The replacement is **behavioural**: it depends
on nobody enabling a toggle on a PR that nobody creates.

That is a real reduction and it is accepted knowingly. Three things bound it:

- **Auto-fix needs an open PR**, and creating one here is a visible, deliberate act that
  control 3 forbids outright.
- **`close-block.ps1` remains the sole owner of the push and the sole writer of a `done`
  tick** (`0022`/`0073`). An auto-fix push would not tick a row, would not write evidence,
  and would fail `board.ps1 -Check` on the next session — so it is detectable rather than
  silent.
- **The alternative cost the whole operating model.** `0080` decision 4, the `ping` and
  `auto` autonomy tiers, and every unattended block Phase 12 exists to enable all rest on
  Remote Control working in this directory.

**What would reverse this:** this repository adopting a PR workflow, or auto-fix becoming
something other than a per-PR opt-in. Either makes the structural control worth restoring,
at the cost of Remote Control — and that trade would need its own record.

## Consequences

- The `P12-C` drills that were blocked by the 400 can proceed once the selection is
  restored.
- `0082` decision 5's *"could not be determined"* residual is discharged: the state was
  All repositories, and it is now an explicit selection that includes this repository.
- **A later session reading `0082` decision 5 in isolation will act on a struck bullet.**
  That record is not rewritten — `docs/decisions/**` is a frozen surface — so this one has
  to be found. It is cited from `P12-C`'s brief and its evidence file.
- The repository gains a second standing constraint about a **Claude Code product surface**
  rather than its own code, for the same reason as the first: nothing here can enforce it.

## Not decided here

- **Whether the GitHub access check applies to non-GitHub remotes or to directories with
  no remote.** Not tested. The check named the remote URL, so a repository without a GitHub
  remote plausibly never reaches it — but that is an inference and is labelled as one.
- **Anything about `--teleport`**, which was never exercised.
- **Whether to disable the four account-level cloud PR settings.** Unchanged from `0082`:
  they are account-wide and serve the operator's other repositories.
