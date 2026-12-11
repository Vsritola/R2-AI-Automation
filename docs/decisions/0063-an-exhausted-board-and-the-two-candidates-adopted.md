# 0063 — an exhausted board, and the two candidates the operator adopted

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the operator, at the **board-exhausted gate** that opened this session.
  `scripts/board.ps1` printed `NEXT: none actionable` over **50 `done` / 15 `cut` / 0
  `todo`**, so `run-block` §1 had no input and the gate was the entire first move. Four
  routes were put in plain language — **(1)** correct `README.md`'s statement of which
  routes are served without a token; **(2)** close `DEF-48`'s residual gap by asserting that
  a built installer is not older than the tree it was built from; **(3)** leave the board at
  rest; **(4)** clear this machine's accumulated session detritus. The operator chose
  **(1) and (4)**.
- **Helpers:** solo. **This session is not counted as a forty-second consecutive decline**
  and the streak recorded at `0062` stands at 41. The question was not put separately here:
  this session's own system prompt independently forbids agent and workflow use unless
  requested, which *agrees* with the standing answer rather than conflicting with it, and
  the operator was told so and did not override it. Recorded this way deliberately, so a
  later session does not inflate a streak from a question that was never asked.
- **Block:** none — a planning session, the same shape as `9b437cd`. Base commit `055a090`.
- **Scope of this record:** this file, two `todo` rows in `PROGRESS.md`, and the two briefs
  `docs/plans/v1-slice/P7R-C.md` and `docs/plans/v1-slice/P7R-D.md`. **No product source is
  edited** — nothing under `backend/`, `frontend/`, `contracts/` or `installer/`. No row is
  ticked, no block is closed, nothing is deleted and nothing is pushed.
- **Related:** `0062` decision 6 (which **prescribes** `P7R-C`'s wording and is its
  authority), `0062` decision 7 (the `DEF-48` gap — offered here and **not** adopted),
  `0038` decision 4 (the deferred data-directory retention policy, which bounds `P7R-D`),
  `0038` decision 2 (the backups that bound it), `0060` (which created the `P7R-A` and
  `P7R-B` rows this pair follows), `0028` decision 1 (why the page is unauthenticated).

## Context

`0060` created the two `P7R` rows to carry Phase 7's wrap-up items. `P7R-A` and `P7R-B`
closed them, and the board returned to exactly the exhausted state it was in before — which
is why this gate, not a block, was the session's first move. Both candidates `P7R-B`
generated were still unowned, and the environment cleanup had been named in **eight
consecutive handoffs** without ever entering a lane.

An exhausted board is not a broken one. Nothing was halted, nothing was failing, CI was
green, and the repository could have sat here indefinitely. Option (3) was a real option and
was offered as such.

## Decisions

**Decision 1 — `README.md`'s auth sentence is corrected by a row of its own, `P7R-C`.** The
sentence claims the page and its assets are the entire unauthenticated surface. `GET /health`
is also served without a token, deliberately: `backend/app/main.py:92-93` registers the
health router with no `Depends(verify_bearer_token)` under the comment *"Health endpoint
(unprotected for ping/readiness checks)"*, while `settings`, `ingest`, `graph` and `source`
each carry `protected_dependency`.

**Decision 2 — `P7R-C` needs no new record, because `0062` decision 6 already is one.**
`run-block` §5 requires a block touching auth to take a decision record rather than decide in
flight. That record exists, was written for exactly this purpose, and **prescribes the
wording**: a later block *"should say precisely that the page, its assets and `/health` are
the unauthenticated surface."* `P7R-C` therefore **executes a prescribed correction rather
than deciding one**, and wording beyond the prescription is a halt. This record does not
re-open the question; it only names where the authority lives, so the executing session does
not halt unnecessarily on a §5 surface whose record it failed to find.

**Decision 3 — the two exemptions keep their two distinct reasons.** The page and its assets
are unauthenticated because a browser opening a URL cannot send an `Authorization` header
(`0028` decision 1); `/health` is unauthenticated because it is a ping/readiness probe that
something outside the product must be able to call before it holds a token at all. Merging
these into one clause yields a sentence that is newly complete and newly **wrong about why**
— a worse record than the one being replaced. Named here because it is the specific way this
small edit can go wrong.

**Decision 4 — the environment cleanup becomes `P7R-D`, lane `USER`.** The lane is `USER`
because **the deletions are the operator's to run**. The block derives the inventory, states
a disposition and a reason for every path, and prepares the exact commands; the operator
executes them and the evidence transcribes what they reported plus an independently
re-derived after-state. An agent cannot undo a hard delete, and two of the paths in question
are backups.

**Decision 5 — `P7R-D` is a one-off manual tidy and is explicitly not the deferred retention
policy.** A retention policy for the data directory was deferred by `0038` decision 4 — the
operator's explicit Q4 answer at `P2-G` — on the reasoning that *"a cleanup rule is itself a
deletion feature, and writing one before anyone has seen real usage risks deleting the
backups `0038` decision 2 exists to provide."* `P7R-D` writes no rule, ships no code and adds
no automatic deletion. The obligation stays in `PROGRESS.md`, unowned and **not** marked
discharged. A tidy that starts to look like a rule is a halt.

**Decision 6 — `data\backups\` and `data\export-backups\` are recovery paths, not detritus,
and eight handoffs' shorthand is corrected here.** Those handoffs listed *"`export-backups\`
entries"* among the cleanup candidates. `data\backups\job-541463a2\` is `0038` decision 2's
recovery path for the product's only write into a user's codebase, and the export backups are
the same family. Touching either requires the operator's explicit yes.

**Decision 7 — the installed product is recommended kept; the installer output is the
operator's call.** `%LOCALAPPDATA%\AutomationAI\app-v0.1.0\` (213M) is the package `P7R-B`
rebuilt, and it is the only artifact `docs/getting-started.md`'s installed route can be
re-run against; `DEF-48` was staleness rather than absence, so deleting it does not reopen
the defect, but a rebuild costs a full packaging pass.
`installer\Output\AutomationAI-Setup.exe` (69,455,423 B) and `installer\manifest.json` are
regenerable and gitignored (`.gitignore:53-54`) — the largest disk saving available and a
free choice.

**Decision 8 — `DEF-48`'s residual gap was offered and declined, and stays registered and
unowned.** Nothing asserts that a shipped package is not older than the tree it was built
from; preflight never reads `installer/**` and CI rebuilds every run, so neither can observe
a stale one. `0062` decision 7 named this deliberately rather than quietly scheduling it, and
that is still its state. It is **not** silently folded into `P7R-D` — deleting the installer
output does not address it and must not be presented as doing so.

**Decision 9 — the `ahead 1` RC-4 verdict commit stays unpushed, and this session adds a
second unpushed commit.** `055a090` is `P7R-B`'s verdict; pushing a lone verdict commit
restarts CI and recreates `ahead 1` one commit later, which is why the standing ruling —
given twice on an exhausted board — is that it rests. This planning commit lands on top, so
the session ends **`ahead 2`** with a clean tree, and **`P7R-C`'s close carries both**. That
is the designed flow, not a debt.

**Decision 10 — a stale line count carried by two records is corrected.** `README.md` is
**163 lines** at `055a090`. `0062` and the incoming handoff both cite **146**, a figure that
predates `P7R-B`'s own edits to that file. Neither is rewritten (evidence and accepted
records are frozen); the correct figure is recorded here and in `P7R-C`'s brief, which is
where the next session will read it.

## What this record does not do

- It does not correct `README.md`. That is `P7R-C`'s work, and doing it here would be the
  in-flight edit to a §5 surface that `0062` decision 6 exists to prevent.
- It does not delete anything, and does not authorise deletion. `P7R-D` prepares; the
  operator executes.
- It does not discharge the retention-policy obligation (`0038` decision 4), close
  `DEF-48`'s residual gap, or renumber around either.
- It does not tick a row, close a block, or push. `close-block.ps1` remains the only writer
  of a `done` tick.
- It does not revisit `DEF-47`, working in place (`0059` decision 6), the `/settings` stub,
  `supports_json_mode`, the five stub ViewModels, or the `0003-python-packaging.md` addendum.
