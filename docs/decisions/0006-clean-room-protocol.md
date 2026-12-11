# Decision 0006: Clean-Room Protocol for the M2 Graph Engine

- **Status:** Approved
- **Date:** 2026-07-31

## Decision

The vendored `repowise-main/` reference tree has been removed from the repository
going forward (see commit `6997f52`, "chore(repo): remove vendored AGPL RepoWise
reference tree (F-01)"). The only authorised design input for the Milestone 2 code
graphing engine is **blueprint section 6 ("Core Code Graphing Engine — Clean-Room
RepoWise Replica") and nothing else**. Milestone 2 implementers work from the
blueprint text; they do not read RepoWise source, in this repository's history or
anywhere else.

## Disclosure

> The maintainer reviewed RepoWise solely as an evaluation reference prior to M1 to
> inform high-level system requirements (Blueprint §6). No original source code was
> copied, referenced during implementation, or incorporated into the replica.

## On Git History

History is **deliberately not rewritten**. `repowise-main/` entered the repository
in a single commit and is removed in a single forward commit; no `git filter-repo`,
`git filter-branch`, BFG Repo-Cleaner, interactive rebase, commit amend, or force-push
has been or will be used to purge it retroactively.

The reasoning is explicit, because it is the point of this decision rather than an
oversight: this project's own verification record documents a prior
fabrication-and-retraction incident (see `HANDOFF_TO_PLAN.md` and
`docs/verification/m1-tier2-checklist.md`), and the credibility of the Milestone 1
evidence trail rests on every cited commit SHA remaining resolvable — including
`4861628`, `dfef168`, `158a33e`, and `397b66e`. Rewriting history to reclaim roughly
20 MiB of object storage would invalidate every one of those citations and every
commit reachable from them, substituting doubt for a clean, timestamped, auditable
governance action. A transparent forward deletion plus this record demonstrates
active governance to a compliance or legal reviewer; a rewritten history conceals
rather than documents.

## Consequences

- The AGPL-3.0 blobs remain reachable in historical commits of this private
  repository. They are not deleted from git's object store.
- Nothing from RepoWise is tracked at `HEAD`, ships in any build or installer
  artifact, or appears in any CI checkout: `actions/checkout@v4` defaults to
  `fetch-depth: 1`, so every runner checkout stops fetching those 3,314 files as of
  the removal commit.
- `THIRD-PARTY-NOTICES` carries no RepoWise entry, since nothing from it is
  distributed in any shipped artifact.

## Enforcement

`repowise-main/` is listed in `.gitignore` under `# Vendored reference material —
never re-add`. Re-introducing any part of the RepoWise source tree into this
repository requires superseding this decision record.

## Open

No purge decision is pending. This record closes the F-01 finding from
`M1_VERIFICATION_REPORT_From_Fable.md` in full: the working tree and index removal
is complete (Block 0 of `HANDOFF_TO_ACT.md`), and the history-preservation choice
above is final, not provisional.
