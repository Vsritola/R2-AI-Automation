# 0019 — Local proof (preflight + evidence) is sufficient to close a block; GitHub push/CI is optional, not required

- **Status:** Accepted
- **Date:** 2026-08-12
- **Decided by:** the user, 2026-08-12 ("Github actions storage is full and will remain
  full throughout the duration of this project... There should be no requirements for
  backing up to github cloud until i add it back in.")
- **Block:** — (ad hoc Plan-level action; not a numbered `§14` row. Executed in the
  same session that authored `docs/plans/v1-slice/P0-G.md`.)
- **Scope:** `docs/verification/GITHUB_PAUSED.md`, `scripts/close-block.ps1`,
  `scripts/board.ps1`, `docs/verification/PENDING_CI_RECORDS.md`,
  `MILESTONE_2_MASTER_OUTLINE.md` §7.10, `PROGRESS.md`,
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §5.3 and §14 (P0-G row),
  `docs/plans/v1-slice/BLOCK_ROUTING.md` §5, `docs/plans/v1-slice/P0-G.md`
- **Related:** `0018-ui-substrate.md` (created P0-G and its "≥2 consecutive green
  runs" requirement); `MILESTONE_2_MASTER_OUTLINE.md` §7.10 (RC-1…RC-4);
  `docs/verification/GITHUB_PAUSED.md` (2026-08-12 pause record this decision
  reinterprets)

## Context

`docs/verification/GITHUB_PAUSED.md` records that the GitHub account (free tier,
private repo, 500MB Actions+Packages quota) hit 100% storage, root-caused to
`installer-manifest-build` uploading a ~64MB installer artifact on every push with no
retention limit. That session already fixed the root cause — deleted 96 stale
artifacts and added `retention-days: 3` — but the operator paused pushes entirely,
framed as pending their own confirmation of headroom.

The operator has now clarified the actual constraint: **the account's storage will
stay full for the duration of this project.** There is no headroom to wait for. Pushes
are off by decision, not by a short hold — and asked explicitly that nothing in this
repo's workflow keep stopping on that basis until cloud is deliberately re-added.

That reframing breaks three load-bearing assumptions in this repo's existing
machinery, all of which were built assuming push+CI is the verification oracle and
assuming any pause is brief:

1. `scripts/close-block.ps1` is the sole writer of a `done` tick. Its only pipeline is
   preflight → open ledger entry → **push** → **blocking CI watch** → evidence →
   tick, and it refuses to run at all while the pause file exists (by design, so it
   can never silently skip a step). Under an indefinite pause this makes every future
   block un-closeable, forever — not a safety property, a design assumption that
   stopped holding.
2. `scripts/board.ps1 -Check`'s SHA-integrity rule requires every `ev:` proof's cited
   commit to be a merged ancestor of `origin/main`. No commit made under an indefinite
   local-only regime will ever reach `origin/main`, so this check would fail every
   future `done` row permanently, not just during the pause.
3. **P0-G** — the block that fixes the CI flake DEF-19 — is defined in
   `V1_SLICE_MASTER_PLAN.md` §5.3 as "fix `ci.yml` root cause and path-gating, **prove
   it across ≥2 consecutive green GitHub Actions runs**." That proof mechanism cannot
   run at all without pushing. As scoped, P0-G is now an unsatisfiable contract, not
   just a delayed one.

## Decision

**While local-only mode is in effect, `scripts/preflight.ps1` (the nine local gates)
plus a written evidence file is sufficient to close any block. GitHub push and CI are
not required for `done` status on any row.** Cloud verification becomes optional and
opportunistic — resumed only by explicit operator action. This does not change who can
resume pushes: unchanged, only the operator does that, by editing or removing
`docs/verification/GITHUB_PAUSED.md` (repurposed by this decision, not deleted — see
Consequences).

This decision **overrides, where they disagree**, exactly the way `0017` and `0018`
already override `BLUEPRINT_V2_4.md` (a relationship `CLAUDE.md`'s own file table
documents): `V1_SLICE_MASTER_PLAN.md` §5.3/§14's "≥2 consecutive green runs"
requirement for P0-G, and `MILESTONE_2_MASTER_OUTLINE.md` §7.10's RC-1…RC-4, wherever
either assumes a push is happening. Neither document is rewritten wholesale; both get
a short dated pointer to this record at the relevant passage.

**What "local proof" means, concretely** — no weakening of what evidence is:
`scripts/preflight.ps1` exit 0 (all nine gates: .NET SDK band, venv/interpreter,
ruff, mypy, pytest, `dotnet build`, `dotnet format --verify-no-changes`, `dotnet
test`, and whatever gates are added later) plus a machine-written evidence file under
`docs/verification/evidence/`, exactly as evidence integrity already requires
elsewhere in this repo (real command output piped in, no hand-typed results). What
changes is only the closing *mechanism* (no ledger entry, no push, no CI watch) — not
the standard of honesty the evidence must meet.

**P0-G specifically.** The DEF-19 root-cause fix (the `dotnet format` PATH race) and
the path-gating still get written into `ci.yml` — it is a real, correctness bug
regardless of whether pushes are on. It is verified locally (YAML validity, `git
diff`-logic trace-through, `preflight.ps1` green) because the failure is a
GitHub-hosted-runner-only phenomenon that cannot be reproduced on this machine either
way. **The block closes now on that local proof.** The empirical "≥2 consecutive green
run" confirmation becomes a **standing, non-blocking obligation** in `PROGRESS.md` —
revisited opportunistically if and when cloud pushes ever resume, not a precondition
for P0-G's own closure. The `W5-D2 push 1` ledger entry it was scoped to clear stays
parked (see Consequences) rather than fabricated as cleared.

## Consequences

**`GITHUB_PAUSED.md` is repurposed, not deleted.** Its path is checked by name (`Test-
Path docs/verification/GITHUB_PAUSED.md`) in `CLAUDE.md`'s block-brief pattern,
`close-block.ps1`, `local-backup.ps1`, and `PROGRESS.md`'s header note. Deleting it
would silently flip every one of those gates back to "pushes are fine" — the opposite
of what's wanted. Instead its content changes: framed as structural for the project's
duration rather than pending confirmation, and it now carries a machine-checkable
`**Mode: LOCAL-ONLY**` marker line that `close-block.ps1` keys off of to choose its
closing path. The authority to resume is unchanged — operator-only, by editing or
removing that same file.

**`close-block.ps1` gains a third branch**, alongside its existing "no pause file"
(full push close) and its own preserved "pause file present, no `LOCAL-ONLY` marker"
(halt — kept intentionally, in case a genuine short pause is ever needed again): when
the marker is present, it runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens, because nothing
is being pushed for the ledger to track.

**`board.ps1 -Check`'s SHA-integrity rule gains a fallback.** It still rejects a
fabricated or nonexistent SHA. It no longer requires that SHA to have reached
`origin/main` — local `HEAD` ancestry is accepted when the stronger check fails. This
is strictly more permissive than before; nothing that used to pass can newly fail.

**`PENDING_CI_RECORDS.md` goes dormant, not empty.** No new entries open while
local-only mode holds. The one currently-OPEN entry, `W5-D2 push 1`, is not cleared
(clearing it would mean fabricating a superseding green run that didn't happen) — it
is annotated as parked, unowned by any active block, pending an eventual cloud
resume. This is the same honesty rule that produced DEF-19/DEF-20's own retroactive
disclosures: a gap gets disclosed, never silently absorbed.

**RC-1…RC-4 (`MILESTONE_2_MASTER_OUTLINE.md` §7.10) are suspended, not repealed.**
They are entirely push/watch/ledger rules; there is nothing for them to govern while
nothing pushes. They still apply in full the moment cloud pushes resume — this
decision does not touch their text, only adds a note that they're inactive under
local-only mode and points here.

**What this does not change.** The nine preflight gates are unchanged and unweakened.
Evidence-file integrity rules are unchanged. `frontend/**` remains frozen per `0018`.
The single-writer rule on `backend/app/graph/**` and `backend/app/routes/ingest.py`
(lane L1) is unaffected — this decision is entirely about the *closing* mechanism, not
about what any block is allowed to touch. `P0-F`'s row and its existing
"tick owed to first post-resume session" note are **not** touched by this record —
that note is now stale (the same local-only path this decision creates could close it)
but re-closing a different, already-`wip` block is not part of what this decision
does; it is left as a flagged candidate for its own session.

## Not decided here

- **Whether or when cloud pushes actually resume.** Purely an operator call, exercised
  the same way as before: edit or remove `GITHUB_PAUSED.md`.
- **Re-closing P0-F under the new local-only path.** P0-F's corpus is complete and
  verified; its row could close the same way P0-G now can. That is a separate block's
  worth of work and is not executed by this record.
- **Whether the `detect-changes` path-gating pattern P0-G introduces into `ci.yml`
  should also gate `installer-manifest-build`'s own trigger** (as opposed to only
  tolerating a skipped frontend dependency, which is what `0018` §5.3 actually scoped
  P0-G to do). Noted as a candidate, not decided or built here.
