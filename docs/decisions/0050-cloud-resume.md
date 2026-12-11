# 0050 — Cloud pushes resume; local-only mode (`0019`) ends

- **Status:** Accepted
- **Date:** 2026-08-17
- **Decided by:** the operator, 2026-08-17, at this session's gate. Four answers,
  each put with options and consequences in plain language: direction — **"Push to
  GitHub"** (over fixing `DEF-38`, fixing `DEF-37`, and v1.1 scoping); session shape —
  **"One session, do it now"** (record-carried scope, the `P2R`/`P4R` pattern, over the
  author-then-execute-fresh precedent, which was named to them with its history);
  helpers — **"Solo"**; and **"Yes, fold it in"** to promoting the evidence-RESULT trap
  into `CLAUDE.md` (decision 8).
- **Block:** `P5-A`. The row runs `spec:-` deliberately; this record is the scope
  carrier, on the `P2R-A`/`P2R-B`/`P4R-A`/`P4R-B` pattern — the work is a list of named
  items a record can enumerate, which is that pattern's own test.
- **Scope:** `docs/verification/GITHUB_PAUSED.md` (deleted), `PROGRESS.md` (header
  note, Phase 5 section and `P5-A` row, post-close standing-obligation line),
  `START_HERE.md` (§3 prose, §4 rows P1/P5, §5 entries for RC-1…RC-4 / the ledger /
  CI, §7 rule 1), `docs/verification/PENDING_CI_RECORDS.md` (reinstatement note; the
  `P5-A push 1` entry via `close-block.ps1`; the `W5-D2 push 1` conversion),
  `MILESTONE_2_MASTER_OUTLINE.md` §7.10 (dated pointer),
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §5.3 and the §14 P0-G note (dated
  pointers), `CLAUDE.md` (evidence-integrity bullet; two stale nothing-pushes
  phrasings), `.claude/skills/run-block/SKILL.md` (one stale parenthetical),
  `docs/verification/evidence/m2-p5a-cloud-resume.txt` (machine-written).
- **Related:** `0019` (ended here; its terms for blocks already closed stay),
  `docs/verification/GITHUB_PAUSED.md` (the marker file this record deletes), `0036`
  decision on parking `W5-D2 push 1`, `0023` (the deleted `success`-conclusion rule —
  deliberately **not** resurrected by this record), `0022` (close-tooling ownership;
  its PUSH-path twin argument gets its first field test here), `0049`/`P4-C2` (the tag
  this record pushes).

## Context

`0019` rested on one operator-stated premise: GitHub Actions storage "is full and
will remain full throughout the duration of this project... until i add it back in."
Measured this session (2026-08-17, recorded in the evidence file):
`repos/Vsritola/R2-AI` holds **zero** Actions artifacts (`gh api
repos/Vsritola/R2-AI/actions/artifacts` → `total_count: 0`, summed size 0 bytes) and
**zero** cache bytes. The 2.5GB that filled the 500MB quota was deleted in the same
2026-08-12 session that paused pushes, and `retention-days: 3` has been on both
upload steps since. Account-level billing was not directly readable (the `gh` token
lacks the `user` scope), but the repository is the account's only repository per
`GITHUB_PAUSED.md`'s own record, and it measures empty.

The operator, shown that measurement, exercised the resume authority `0019` reserved
to them. The v1.0 slice is complete and tagged (`P4-C2`); at the gate, 182 commits
and the annotated `v1.0-slice` tag existed on this machine only — a single disk
failure from losing the project's entire recorded history since `P0-B`.

## Decisions

1. **Cloud pushes resume, now, and `docs/verification/GITHUB_PAUSED.md` is deleted**
   (`git rm`) in this block. Deleted rather than edited to `Mode: RESUMED`, because
   the two "sufficient signals" `0019` named do not behave the same:
   `close-block.ps1` **halts** on a present pause file without the `LOCAL-ONLY`
   marker (its own guard, preserved short-pause behavior), so a `Mode: RESUMED` edit
   would leave every future close unable to run. Absence is the one state every gate
   (`close-block.ps1`, brief patterns gating on `Test-Path`) treats as "push
   normally". `scripts/local-backup.ps1` references the file only in a comment and
   is unaffected; it remains available but cloud is again the offsite copy.

2. **RC-1…RC-4 are back in force from this block onward.** The suspension notes in
   `MILESTONE_2_MASTER_OUTLINE.md` §7.10 and `V1_SLICE_MASTER_PLAN.md` §5.3/§14 each
   gain a short dated pointer to this record, mirroring how `0019` added them; their
   text is otherwise untouched, exactly as `0019` promised ("apply again in full,
   unchanged, the moment cloud pushes resume"). Blocks closed locally under `0019`
   stay closed and are not re-proven — `0019`'s own term, unchanged. `START_HERE.md`
   §7 rule 1 returns to its original form word-for-word, as its `P4-C2` re-expression
   predicted, and §4 rows P1/P5 lose their "Cannot happen today" suspensions.

3. **The backlog goes out as one push via `close-block.ps1`'s PUSH path** — that
   path's second live run ever and its first since `0019` (P0-B's close was the
   first), and the first exercise of its pre-existing-evidence branch (`0022`
   decision 4's twin of the `DEF-25` fix, dead code under `0019` by its own comment).
   The sequence is the script's, not this session's: nested preflight (the one
   full-suite run) → ledger entry committed before the push (RC-3) → `git push
   origin main` → one blocking `gh run watch --exit-status` (RC-2) → verdict in a
   local-only commit (RC-4). Roughly 186 commits ride the one push; RC-2 counts
   **pushes**, not commits — one entry, one watch.

4. **The red-verdict path is decided in advance, not improvised at a red screen.**
   The known `DEF-19` signature (frontend C# job, `dotnet format`, "Unable to locate
   dotnet CLI") gets exactly one `gh run rerun` — a rerun is not a push; reinstated
   START_HERE P1 says classify before re-running. Any other failure, or a second
   red: the session stops where `close-block.ps1` stops — FAILURE recorded
   local-only, ledger entry left OPEN, row unticked — and the fix is the next
   block's work. Known exposure, stated rather than discovered: the 182-commit base
   is unreachable in the runner's fetch-depth-2 clone, so `detect-changes` fails
   open and the **installer job runs**; it has not run since before the slice's
   parser and vendored-UI work, and `DEF-17b`'s deferred packaging risk lives
   exactly there. A red there is a plausible, recordable outcome, not an emergency.

5. **The `v1.0-slice` tag is pushed after a green verdict** (`git push origin
   v1.0-slice`). `ci.yml` triggers on branch pushes and pull requests only, so the
   tag push starts **no** workflow run and owes **no** watch — recorded here so it
   is never misread as an unobserved push. On a red verdict the tag push is
   deferred and travels with the fix.

6. **`W5-D2 push 1` converts OPEN → CLEARED (superseded) on this push's green.**
   `0036` parked it because clearing requires "a superseding green run"; a green
   post-resume run through the same frontend C# gate is that run. Its nominal owner
   `W6-B` is `cut`, so this session acts as the explicit follow-on record session
   the entry itself names. The conversion **preserves the original failure text
   intact** and appends a dated supersession note — disclosure style, nothing
   rewritten. On red it stays OPEN, untouched.

7. **One post-close record commit is authorized** on top of `close-block.ps1`'s
   RC-4 verdict commit, mirroring `P4-C2`'s post-close append (`b4a2c07`): the CI
   verdict transcribed into the evidence file, the tag-push transcript, the
   `W5-D2 push 1` conversion (decision 6), and the P0-G tally line (decision 9).
   The session therefore ends **`ahead 2`, clean tree** — the same designed
   direction as RC-4's `ahead 1`, stated in advance so the count is not misread as
   a violation. The next session's first act is pushing those two commits.

8. **`CLAUDE.md`'s evidence-integrity section gains the evidence-RESULT trap**,
   promoted from session memory where `P4-C2` recorded it after being bitten twice:
   a `RESULT` line must restate output its own command produced **at its own
   moment** — a live filesystem check re-run at assembly time answers about the
   wrong moment, because the block itself changed the tree; ask the pre-block state
   (`git ls-tree <base> -- <path>`) instead, verify the assembled file structurally,
   and regenerate rather than patch. The same commit retires the now-false
   "nothing pushes" phrasings in `CLAUDE.md` (`/do` constraint clause; the
   `board.ps1 -Check` ancestry parenthetical; the `0023` explanation's present
   tense) and `run-block/SKILL.md`'s "(suspended under `0019`...)" parenthetical.
   `0023`'s deletion of the `success`-conclusion rule **stands** — pushes resuming
   does not resurrect a rule deleted for independent reasons (30 of 38 evidence
   files false-positive a token search).

9. **P0-G's ≥2-consecutive-green standing obligation goes live again.** A green on
   this push counts as run 1 of 2, recorded as a dated line on the `PROGRESS.md`
   standing obligation. It completes only when the next push also watches green —
   deliberately **not** this block's exit criterion, and no second push is made to
   hurry it.

10. **`board.ps1 -Check`'s local-HEAD ancestry fallback (added at `0019`) stays.**
    It is strictly more permissive than the `origin/main` rule and harmless once
    commits reach the remote; removing it is script work with sandbox-matrix
    obligations (`0022`) that no row owns. Named a candidate, not scope.

## Exit criteria

1. `GITHUB_PAUSED.md` is deleted; the documents in Scope carry their reinstatement
   edits; `board.ps1 -Check` passes.
2. `git ls-remote origin refs/heads/main` equals the pushed HEAD — the backlog and
   this block's commits are on the remote.
3. One CI run was watched blocking to completion and its verdict is recorded: green
   → the RC-4 chain above; red → the FAILURE record, entry OPEN, block **not**
   closed. A recorded red is compliant output for the session, not a failure of it.
4. On green only: the tag resolves on the remote (`git ls-remote origin
   refs/tags/v1.0-slice`).

## Not decided here

- **`DEF-38`** (migration seams 3/4, the `provider.py:339` bypass), **`DEF-37`**
  (close-tooling crash path; the Bash OS-level redirect workaround is used again by
  this very block), **v1.1 scope**, and **`W6-B`/`DEF-17b` packaging** — all keep
  their existing owners and dispositions. The operator chose among these at this
  session's gate; choosing "push first" ranks it, it does not disposition them.
- **Extending CI path-gating to `installer-manifest-build`'s trigger** — the
  standing candidate; if the installer job reds on this push, that candidate is the
  likely vehicle.
- **Whether `local-backup.ps1` keeps its after-every-commit cadence** now that cloud
  is back — operator preference, zero risk either way.
