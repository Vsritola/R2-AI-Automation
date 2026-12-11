# 0095 — Cloud pushes pause again: the Actions-minutes limit, and what local-only means the second time

- **Status:** Accepted
- **Date:** 2026-08-24 (the instant is 2026-08-25T02:1xZ; the repository's dates are
  the operator's local day and this straddles UTC midnight, so both are stated once
  here rather than left to be reconciled later)
- **Decided by:** the operator, mid-session, at `P13-E`'s close. Their words, verbatim
  and unprompted: *"You're doing it locally right because we can't backup to github
  since i'm past my limit, local only."* Put back as a gate with three options and a
  named recommendation; answered **"Switch to local-only now"**, and the limit
  identified as **GitHub Actions minutes**.
- **Block:** none of its own. This record is written inside `P13-E`'s close because the
  decision arrived there and changes how that close finishes — and how every close
  after it finishes.
- **Model:** Opus 5. **Helper agents:** none; the fifty-sixth consecutive solo answer.
- **Supersedes, partially:** `0050` (cloud resume), which itself ended `0019`'s
  local-only interval on 2026-08-17. `0019`'s *machinery* is unchanged and is reused
  verbatim; only the switch position moves.

## Context — what was true when this was decided

`P13-E`'s close had already run. In order:

1. `scripts/preflight.ps1` passed all ten gates.
2. `close-block.ps1` opened ledger entry `P13-E push 1` (RC-3) and pushed. The push
   **failed at the transport** — `RPC failed; HTTP 408`, `send-pack: unexpected
   disconnect`. `git ls-remote origin refs/heads/main` confirmed the remote unmoved.
   The entry was superseded by hand with its text intact.
3. The close was re-run. `P13-E push 2` opened, and this push **succeeded**:
   `c60d24f..287dae2`, seven commits, including `a0514b4` — `P13-N`'s verdict commit
   held back by RC-4 — exactly as `P13-E`'s brief said it would.
4. CI run `32800113111` was triggered and **concluded `success`, all five jobs**.
5. The operator's message arrived. The close was stopped between the push and the
   tick. One blocking `gh run watch` had already been run for that push, so RC-2 was
   satisfied exactly once; the verdict was verified with `gh run view` and the ledger
   entry cleared by hand on `P12-B push 1`'s precedent.

**So this pause begins from an unusual position and the record says so plainly:
`P13-E`'s commits are on GitHub and have passed CI. It is the *tick* that had not
happened, not the verification.** Everything after this record is about closing that
gap without spending another Actions minute.

## Decision 1 — `docs/verification/GITHUB_PAUSED.md` is restored, `Mode: LOCAL-ONLY`

The file `0050` deleted at `a505085` comes back, carrying the same machine-checked
marker `close-block.ps1`'s gate 0 reads. Three states, unchanged from `0019`: absent is
PUSH, `Mode: LOCAL-ONLY` is a local close, present-without-the-marker is a halt.

Nothing in the tooling is modified to make this work. That is the point of having built
the switch: the second pause costs one file, not a change to a script that closes
blocks.

## Decision 2 — the reason is **Actions minutes**, and that is a different limit from `0019`'s

`0019` paused because the account's **500MB Actions+Packages storage** quota was at
100%, with 96 undeleted installer artifacts totalling 2.5GB behind it. That was a
*storage* problem, and its fix was deleting artifacts and adding `retention-days: 3`.

This one is **compute**: the account is out of Actions **minutes**. Recorded as its own
decision because the two limits have different shapes and a later session that reads
only `0019` would draw the wrong conclusion from it:

- A storage limit is refilled by deleting things. A minutes limit refills **on the
  billing cycle** and nothing in this repository can hurry it.
- **A push does not spend Actions minutes. The workflow run a push triggers does.**
  Under `0019` that distinction was worthless, because storage was consumed by the
  artifacts a run uploaded. Here it matters, and it opens an option `0019` never had —
  see decision 6.

## Decision 3 — RC-1 to RC-4 are not suspended; three of them simply have nothing to govern

Stated because `0019` had to state it and the wording was carried wrong afterwards for
a while. RC-2 (exactly one blocking watch per push), RC-3 (the ledger entry opened
before the push) and RC-4 (a verdict is not committed by the push that produced it) are
**rules about pushes**. With no push, there is no ledger entry to open, no run to watch,
and no verdict to hold back. They are neither weakened nor waived — they are unreached.

**RC-1 is untouched and still binds every session:** cite a block id and a commit SHA,
never a document path.

The evidence-integrity rules are likewise untouched. A locally-closed block is proven by
`preflight.ps1` plus a written evidence file, and that file is held to exactly the
standard it always was. `0019` decision 1's words apply unchanged: only the closing
mechanism changes.

## Decision 4 — `P13-E` is ticked through the LOCAL-ONLY path, and its evidence says why

This is the one thing here that could mislead a later reader, so it is written down
rather than left in a diff.

`close-block.ps1`'s LOCAL-ONLY path appends a close stanza reading **`Close mode:
LOCAL-ONLY`** to the block's evidence file. On `P13-E` that label is true of the
*close* and false of the *block*: this block's commits were pushed and were verified
green by run `32800113111`. A reader who sees only the stanza would conclude the block
never reached CI, which is the opposite of what happened.

Therefore `P13-E`'s evidence file carries an addendum section, appended **before** the
close stanza and clearly labelled as an addendum, recording the push, the failed first
attempt, the green run, and the operator's stop. The stanza then lands after it. No
section of the original evidence is rewritten — `0022`/`DEF-25`'s append discipline is
what makes this legal, and committed evidence is still never edited in place.

**Blocks closed under this pause are closed.** Resuming does not retroactively require
re-proving them through CI. `0019` recorded that explicitly and it is re-adopted here.

## Decision 5 — `scripts/local-backup.ps1` is the backup mechanism again

The operator's message named backup as the thing they were losing: *"we can't backup to
github"*. Under this pause that is true of GitHub and need not be true of backup.
`scripts/local-backup.ps1` — a full `git bundle --all` into
`%USERPROFILE%\R2-AI-Backups\` — already exists, was written for exactly this state at
`0019`, and survived `0050`'s resume unedited. It is the mechanism again, and a bundle
is a single file that can be copied anywhere off this machine.

Run it after every close, and before anything risky.

## Decision 6 — the option NOT taken, recorded so it is not rediscovered as an argument

Because the limit is minutes rather than storage, a third position exists that `0019`
could not offer: **keep pushing, but stop the workflow from running.** `ci.yml` triggers
on `push` to `main`/`dev`; disabling the workflow (or narrowing that trigger) would let
every commit reach GitHub — preserving the off-machine copy the operator said they were
losing — while spending no minutes at all.

It was put to the operator as part of the same gate and **not chosen**; local-only was.
This record does not reopen it. It is written here because it is a real option with a
real benefit, it becomes relevant the moment backup matters more than it did today, and
a future session should find it already reasoned rather than argue it from scratch.

**It is the operator's call, and only theirs** — decision 7 below is unchanged on that
point.

## Decision 7 — what resuming requires: the operator, and nobody else

Re-adopted verbatim from `0019`, because the whole value of the rule is that it does not
drift:

- **Operator-only.** Nothing in this record grants any session authority to resume
  pushes.
- The operator deletes `docs/verification/GITHUB_PAUSED.md`, or edits it to record
  `Mode: RESUMED` with a date. Absence means push normally; a present file without the
  `LOCAL-ONLY` marker is a **halt**, not silent permission.
- Once resumed, the full sequence applies again unchanged: preflight, open the ledger
  entry, push, one blocking `gh run watch --exit-status`, record — RC-1 to RC-4.

## Consequences

- Every row from `P13-E`'s tick onward closes locally: preflight, evidence, tick, one
  commit. `P13-I`, `P13-K` and `P13-P` are the next three and are affected.
- **What is actually given up is the two-runner cross-check**, and it is worth naming
  precisely rather than waving at. Preflight runs on this Windows machine only; CI runs
  the backend suite on `ubuntu-latest` **and** `windows-latest`. Platform-specific
  defects that preflight cannot see are exactly what CI caught at `P5-A` — `DEF-39` was
  a `ctypes.get_last_error` call invisible to a Windows-only mypy. A block whose diff
  could plausibly behave differently on Linux should say so in its evidence rather than
  imply local green means green.
- The session ends `ahead` of `origin/main` and stays there. Under this pause that count
  only grows, and it is **not** a target to drive to zero — the same wording `0019`
  needed.
- `PENDING_CI_RECORDS.md` gains no new entries while this holds. The last two are
  `P13-E push 1` (superseded, the transport failure) and `P13-E push 2` (cleared, green).

## Determined by the records — carried, not re-litigated

- `0019` — the local-only machinery, the three-state gate, the backup script, and the
  rule that locally-closed blocks stay closed. Reused whole.
- `0050` — the resume this record reverses. Its reasoning is not disputed; the
  circumstance changed.
- `0022` / `DEF-25` — the append-a-close-stanza discipline that lets decision 4 add an
  addendum without rewriting committed evidence.
- `run-block` §3 — `close-block.ps1` is the sole writer of a `done` tick, in either
  mode. Nothing here changes that, and nothing here ticks a row by hand.
