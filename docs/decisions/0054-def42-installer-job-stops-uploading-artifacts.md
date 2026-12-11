# 0054 — the installer job stops uploading artifacts

- **Status:** Accepted
- **Date:** 2026-08-17
- **Decided by:** the operator, 2026-08-17, at the `P5-A` third-follow-on gate,
  presented in plain language with four routes out of DEF-42 — read the billing page
  first, stop uploading under a record, publish to a GitHub Release instead, or wait
  for the allowance to reset — and, after the billing page settled what was actually
  consuming the storage, choosing **stop uploading**: free, effective immediately, a
  small diff, and correct under either reading of the quota state (below). The
  Release-asset route was recommended first and then **withdrawn by this session**
  once its two costs were measured; see Decision 1. Same gate: helpers = solo (stated
  rather than asked, and not contested), model = Opus 5.
- **Block:** `P5-A` (third follow-on session; the row's own text names the DEF-42
  unblock as this session's work).
- **Scope:** `.github/workflows/ci.yml` (installer job only: two upload steps removed,
  one assertion step added), `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-42 status),
  `PROGRESS.md` (the `P5-A` row narrative and a new `P5-B` row),
  `docs/verification/evidence/m2-p5a-cloud-resume.txt` (§15).
- **Related:** `DEF-42` (the defect), `DEF-17b` (the deferred packaging risk that this
  run proved did not fire at the packaging level — still open), `0050` decision 4 (any
  non-DEF-19 red halts) and **decision 5** (the `v1.0-slice` tag push starts no
  workflow and owes no watch — the constraint that rules out the Release fork inside
  this block), `0049`/`P4-C2` (the tag), `0019` (the local-only interval during which
  the storage allowance was consumed unobserved).

## Context

Run `32085980973`, job "Release Installer & SHA-256 Manifest Generation", step "Upload
installer artifact":

```
##[error]Failed to CreateArtifact: Artifact storage quota has been hit.
Unable to upload any new artifacts. Usage is recalculated every 6-12 hours.
```

Every preceding step in that job succeeded — PyInstaller onedir bundle, C# Release
publish, ISCC compile, SHA-256 manifest generation — and "Upload SHA-256 manifest" was
skipped as a consequence. All four Tier-1 gates passed on the same run: the first fully
green Tier-1 sweep since pushes resumed. **Nothing in this repository is broken**, and
nothing in it caused the refusal.

Two measurements bound the decision:

- **There is nothing to prune.** `gh api repos/:owner/:repo/actions/artifacts` returns
  `total_count = 0` for this repository, and the same query across **all eleven
  repositories** owned by the account returns zero live artifacts in every one. The
  handoff's "prune artifacts in other repos" option had no target.
- **The allowance is fully consumed.** The operator's billing page, read at the gate:
  GitHub Free; **Actions storage 0.5 GB used / 0.5 GB included**, bar at 100%; Actions
  minutes 567.3 of 2,000; billable spend **$0** (gross metered $3.54, fully offset by
  included-usage discounts); "Included usage limits reset in 14 days"; and R2-AI is the
  only repository on the account with any Actions usage at all.

**An ambiguity this record states rather than resolves.** The error message describes a
figure recalculated every 6–12 hours, which reads as a stale counter that could fall on
its own once GitHub notices the artifacts expired. The billing page describes an
included allowance that resets in ~14 days, which reads as consumption tallied for the
August billing period and recoverable only at the period boundary. The billing page is
the more authoritative of the two, so the 14-day reading is the one to plan against —
but **the decision below does not depend on which is right**, and that is a large part
of why it was chosen. Waiting does depend on it, which is why waiting was declined.

`retention-days` was already `3` on both upload steps, so shortening it frees nothing
against an allowance that is already spent.

## Decision

1. **The installer job stops uploading artifacts.** Both `Upload installer artifact`
   and `Upload SHA-256 manifest` are removed from `installer-manifest-build`. The three
   alternatives were considered and each is rejected on a stated ground:
   - **`continue-on-error: true` on the upload steps** — rejected. It would still
     attempt the upload, and it would mask a *genuine* upload failure permanently.
     Turning a red step green by telling CI to ignore it is precisely the gate
     weakening `CLAUDE.md` prohibits.
   - **Lower `retention-days`** — rejected as ineffective, not as undesirable. It
     cannot refund an allowance already consumed. It is the right companion change when
     uploads are restored, and `P5-B` carries it.
   - **Publish to a GitHub Release instead** — the better *end state*, and deliberately
     **not done here**. It requires a tag trigger on `ci.yml`, and `0050` decision 5
     records that pushing `v1.0-slice` starts **no** workflow and owes **no** watch
     "so it is never misread as an unobserved push" — a premise this block's own
     closing chain executes against. Adding the trigger would make that tag push owe a
     blocking watch under RC-2 and would require amending `0050`. It also needs
     `contents: write` on a workflow that today declares no `permissions:` block at all
     and therefore runs read-only. Neither cost belongs in a block whose remaining work
     is to push two record commits and tick a row. It becomes `P5-B`.

2. **A compensating assertion replaces the upload's own existence signal, so the gate
   is not weakened.** A new step, `Assert installer and manifest were produced`, fails
   the job unless both `installer/Output/AutomationAI-Setup.exe` and
   `installer/manifest.json` exist and are non-empty, and prints each file's size plus
   the installer's SHA-256 into the run log. This is **strictly stronger** than what it
   replaces: the removed upload carried `if-no-files-found: warn`, which only warned.
   The removal is therefore a loss of an *artifact*, not of a *check* — and this record
   makes that claim checkable rather than asserted.

3. **What the job proves is otherwise unchanged.** PyInstaller onedir bundle, C#
   Release publish, Inno Setup compile via ISCC, and SHA-256 manifest generation all
   still run and still gate the job. The installer's SHA-256 remains visible in the run
   log, so the manifest's value can still be checked against a build by eye.

4. **No local gate covers this change, and no future session should read a green
   preflight as though one did.** Preflight's gates are the .NET SDK band assertion,
   `.venv` creation, the interpreter assertion, the hashed dependency install, ruff,
   mypy, pytest, `dotnet format`, `dotnet build` and `dotnet test`. **None of them reads
   `.github/workflows/**`.** The only proof this change works is the watched run that
   follows it, and the evidence file says so at §15.

5. **A correction to a claim carried through three session handoffs, recorded so it
   stops propagating.** The handoffs state that the installer job runs on every push
   "because `detect-changes` fails open at fetch-depth 2". That is wrong.
   `installer-manifest-build` declares `needs: [tier1-handoff-gate-backend,
   tier1-handoff-gate-frontend]` and an `if:` that references only those two results —
   it **never consults `detect-changes` at all**, and so runs on every push whose Tier-1
   gates do not fail, path-gated or not. `detect-changes` gates only
   `tier1-handoff-gate-frontend`. Path-gating the installer job is a real improvement
   and belongs to `P5-B`; it would **not** have saved this push either way, because the
   fix itself edits `ci.yml`, which is inside `detect-changes`' own match pattern, and
   because a multi-commit push leaves the base SHA unreachable at `fetch-depth: 2` and
   fails the job open regardless.

6. **Restoring publication is `P5-B`, not this block.** That row owns the Release-asset
   design, the `contents: write` question, the `0050` decision 5 amendment, path-gating
   the installer job, and `retention-days` if Actions artifacts are ever restored.

## Consequences

The installer job can go green on a storage-exhausted account, which unblocks `P5-A`'s
close without waiting on a billing state this repository does not control and cannot
observe. CI no longer produces a downloadable installer — the `.exe` is built locally
from the same scripts the job runs. Because the removed artifacts had `retention-days:
3`, what is actually lost is a file that deleted itself after 72 hours; `P5-B` replaces
it with something permanent.

This repository stops consuming Actions **storage** entirely. Actions **minutes**
(567.3 of 2,000 in August) are untouched and were never the constraint.

## Not decided here

- Nothing about paying for storage. A budget above $0 was offered at the gate and not
  taken; no payment method is configured, read, or required by this change.
- Nothing about `DEF-17b`. Its packaging risk did not fire at the packaging level on
  run `32085980973`, which is the first live evidence either way, but the bundle-import
  pass that the cut `W6-B.a` row owns still has not run. DEF-17b stays open.
- Nothing about the repository's visibility. All eleven repositories are private and
  stay private; the free-for-public-repos Actions allowance was named at the gate and
  declined as inapplicable.
- Nothing about `0050` decision 5, which stands unamended. `P5-B` is where amending it
  would be argued.
