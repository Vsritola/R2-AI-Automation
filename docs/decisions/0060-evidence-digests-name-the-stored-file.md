# 0060 — an evidence digest names the stored file, not the working copy

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, 2026-08-18, at the post-`P7-A` gate, with the board
  exhausted (`NEXT: none actionable`, 48 `done` / 15 `cut` / 0 `todo`) and nothing queued.
  Three routes were put in plain language — **(a)** change the convention so a digest is
  taken over the file as the repository stores it, publish the command that reproduces it,
  and carry a correction table in this record; **(b)** (a) plus a `.gitattributes` rule
  standardising the on-disk form of every evidence file; **(c)** record the finding and
  change nothing yet. The operator chose **(a)**. Two further answers at the same gate: the
  `ahead 1` RC-4 verdict commit `54582c8` **stays unpushed** (the second time that ruling
  has been put and given, on the reasoning in `0059`'s wake that a lone verdict push
  recreates the same state one commit later); and helpers = **solo**, the thirty-ninth
  consecutive time delegation has been offered and declined — **with ultracode ON**, whose
  standing instruction to fan out was overridden by the answer, exactly as at `P6-E` and
  `0059`. Briefs are authored now and executed in fresh sessions; that fork was put and
  answered the same way again.
- **Block:** none — authoring session at `54582c8`, no block open. Executed by `P7R-A` and
  `P7R-B`.
- **Scope of this record:** `docs/decisions/0060`, `docs/plans/v1-slice/P7R-A.md`,
  `docs/plans/v1-slice/P7R-B.md`, and two new `PROGRESS.md` rows. **No evidence file is
  rewritten, no `.gitattributes` rule is added, and no product code is written by this
  session.**
- **Related:** `0022` / `DEF-25` (the close **appends** to a pre-existing evidence file
  rather than overwriting it — the reason a stale digest cannot simply be patched out),
  `0041` (the vendored graph library, whose `.gitattributes` `-text` rule was added for
  precisely this failure one step further on), `0023` (which **deleted** a never-implemented
  evidence rule rather than deferring it — the precedent for changing an evidence
  convention by record), `run-block` §4 (evidence is a frozen surface: a finding against it
  is reported, never applied), `0059` (the record this one follows; its decision 6 and
  `DEF-47` are untouched here).

## Context

Everything below was measured at `54582c8` on the authoring machine, where
`core.autocrlf=true`.

`.gitattributes` already carries `-text` for `testdata/**`, the three TwinCAT container
suffixes, `*.exp`, and `backend/app/ui/vendor/**`. Its own comment on that last rule states
the requirement this record generalises: the digest must *agree on every clone rather than
only on the machine that vendored it*. **`docs/verification/evidence/**` is not covered** —
`git check-attr text -- docs/verification/evidence/p7a-backup.txt` reports `unspecified`,
so `core.autocrlf` governs those paths and nothing pins them.

The consequence, measured on one file:

| form | CR bytes | LF bytes | SHA-256 |
|---|---|---|---|
| `docs/verification/evidence/p7a-backup.txt`, working copy | 67 | 67 | `391a8735…a977b601` |
| the same path as the repository stores it | 0 | 67 | `0aec96d7…fb3e677c` |

Git converted CRLF to LF when the file was committed and converts back on checkout, so the
two forms are genuinely different byte sequences with genuinely different digests. Across
the directory, **87 of 101** evidence files have a working-copy digest that differs from
their stored digest.

Of the **96** distinct SHA-256 strings recorded *inside* those files:

- **44** reproduce from the stored blob — already portable, nothing owed;
- **13** reproduce **only** from the working copy on this machine;
- **39** match no tracked file at all. These are digests of external artifacts — installer
  output, a model reply, scratch files — for which no stored form exists.

The 13 are the exposure, and every one of them is the digest of a **sibling artifact**
inside `docs/verification/evidence/`, pinned by its block's main transcript. A reader who
clones this repository on a Linux runner, or on a Windows machine with
`core.autocrlf=false`, and runs `sha256sum` on the named artifact gets a number that does
not match the record. The record is not wrong about what happened; it is unverifiable by
anyone but the machine that wrote it, which in an evidence-integrity repository is the
failure that matters.

This was found, and deliberately left unboarded, by the `P7-A` session; agent memory
`autocrlf-breaks-hash-pinned-bytes` had prescribed the stored-blob form from `P3-C` while
`P6-E` and `P7-A` both recorded the working-copy form, so the convention contradicted
itself in practice with nothing in the repository to settle it.

## Decisions

**Decision 1 — an evidence digest names the file as the repository stores it.** For any
artifact under version control, the recorded SHA-256 is taken over the stored blob and is
reproduced by:

```
git show <ref>:<path> | sha256sum
```

A digest taken over the working copy is machine-local and is **not evidence**, because a
reader cannot reproduce it from the commit the record cites.

*Practical consequence, stated here rather than left to be rediscovered:* a stored blob
does not exist until the artifact is staged, so **the artifact must be added before the
digest that pins it can be taken**. The order is: produce the artifact → `git add` it →
`git show :<path> | sha256sum` (the index) or commit it first and read `HEAD:<path>` →
write that number into the evidence file → let `close-block.ps1` commit the evidence. This
is the order `P7-A` already happened to follow — its five artifacts rode the work commit
`e853220` and its evidence was finalised in `767d902` — so the convention costs no new
step, but a session that digests an artifact before staging it will silently record the
working-copy number again.

**Decision 2 — the reproduction command is published beside the digest.** A bare
64-character number does not say which of the two forms produced it, and the next session
to meet one will guess. Every recorded digest carries the command that regenerates it.

**Decision 3 — an untracked artifact keeps its on-disk digest, and the record says so.**
The 39 external digests have no stored form and cannot be made portable. The record names
the artifact as untracked and states that the digest is over the file as produced,
reproducible only alongside the artifact itself. This is a limitation to be labelled, not
a defect to be fixed — the same discipline `CLAUDE.md` already applies to
`git status --porcelain` and gitignored paths.

**Decision 4 — no committed evidence file is rewritten.** `docs/verification/evidence/**`
is a frozen surface (`run-block` §4). The 13 stale digests stay exactly where they are.
This record carries the correction table below and is the pointer to it: a reader who
cannot reproduce one of the 13 finds the portable value here. Rewriting them would mean
editing six machine-written transcripts after the fact, which is the single thing an
evidence-integrity repository must not do, and `0022` / `DEF-25` already settled that the
close appends rather than overwrites.

**Decision 5 — `.gitattributes` is not changed.** Route (b) was offered with its cost and
declined. Adding `-text` (or `text eol=lf`) for `docs/verification/evidence/**` alters how
all 101 files are written out on checkout; applied without a one-time refresh it presents
every one of them as modified, and the next `git add` would rewrite the stored form of all
87. Decision 1 is portable without touching a single stored byte, which is why it suffices
alone. A later block wanting the tidier end state — where the on-disk and stored forms are
identical and either yields the same number — takes **its own record and its own refresh
procedure**; this record does not authorise it in passing.

**Decision 6 — the convention is written where a session will actually read it.**
`CLAUDE.md`'s evidence-integrity section and `docs/verification/EVIDENCE_TEMPLATE.md`.
`P7R-A` owns both edits. A convention that lives only in a decision record is one a future
session must already know to go looking for, which is the failure mode `0023` and `DEF-29`
both record: **the harm in each case was a session believing a control existed.**

**Decision 7 — this is recorded here, not as a `DEF-nn`.** It is a flaw in a convention,
not in a shipped artifact, and the two homes `CLAUDE.md` sanctions for a durable mid-block
finding are the outline and a decision record. **`DEF-48` remains the next free defect
number** — a later session must not renumber around a `DEF` that was never opened.

**Decision 8 — two rows, not one.** `P7R-A` makes the record say what is true — the
convention edits of decision 6, plus the cosmetic backlog that has been carried unowned
across five handoffs. `P7R-B` writes the concise install / test / use guide the operator
asked for, and corrects the two places `README.md` is now materially false. They are
separated because they share no file and no reasoning, and because the guide is a
substantial piece of writing that should not be the tired second half of a session.
Reversible, adds no public contract, named here per `V1_SLICE_MASTER_PLAN.md` §6.4.

They go under a new **Phase 7R — record and documentation wrap-up**, not under Phase 7, and
are numbered `P7R-A` / `P7R-B` to match. Phase 7's exit criterion is the round trip and
`P7-A` already met it; hanging a records row and a documentation row off it would leave the
phase's own exit statement no longer describing its contents. The precedent is exact and
twice-used — **Phase 2R** (carried-item disposition, rows added by the post-`P2-F` wrap-up)
and **Phase 4R** (carried-defect fixes, rows added by the post-`P4-A` session), both of
which took carried items out of a phase whose exit had been met. Both of these rows are
carried items in that sense: `P7R-A`'s backlog has survived five handoffs unowned, and
`P7R-B`'s version-drift sentence was deferred by `0059` while `README.md` fell out of date
across Phases 6 and 7.

## The correction table

The portable value for each of the 13. Derived at `54582c8` by
`git show HEAD:<path> | sha256sum`; the stored blob is unchanged by any commit in this
record, so any later `<ref>` containing the path yields the same number.

**`m2-criterion-5-linemap.txt`** (block `P3-B`)

- `docs/verification/evidence/p3b-backend.txt`
  - recorded (working copy): `0fdc245bc56bda56f147465dc4d4bccc8a2cb0c84e7dcd4ded4abd98e2866443`
  - portable (stored blob): `c27e22abfef5191de26f5895cc0dc701c893e8fbd7a432e52552b40d855267ce`
- `docs/verification/evidence/p3b-readback.txt`
  - recorded (working copy): `940aaa615800ac7309cb3466b7c2b2f83a2600480eddd776cd5ee28986a082cb`
  - portable (stored blob): `6d6a5fc07166513730f6736604db9848dba183d1b2de72434013a6dd78b01f3e`

**`m2-p3b2-graphview.txt`** (block `P3-B2`)

- `docs/verification/evidence/p3b2-readback.txt`
  - recorded (working copy): `33e2c491c5ee067a3cddb5d45fddbbe81bd947a30115dfd6b6e6f01a07fed71a`
  - portable (stored blob): `0a9c4d6d8813b06d90ed1e83c79a0f9e39da38c266ab4f1fe87522ec74db3194`
- `docs/verification/evidence/p3b2-backend.txt`
  - recorded (working copy): `5cc954b0668fc8769b30a1f34de2de7ae41a1968fab94efb4c039287c7726e90`
  - portable (stored blob): `f0c1398b215e15c0dc577a99f7462b8958699d6bf59da5114f139d81e025436c`

**`m2-p3c2-apply.txt`** (block `P3-C2`)

- `docs/verification/evidence/p3c2-backend.txt`
  - recorded (working copy): `e4bd5ed079882602e037c70a7d35ff954607e20ce22f01ac7556159be3ce82a8`
  - portable (stored blob): `16abb187156a458d1fea4c102e419d88acca9cec421c20c0fc3ac075344c0396`

**`m2-p4a-rehearsal.txt`** (block `P4-A`)

- `docs/verification/evidence/p4a-sent.txt`
  - recorded (working copy): `f962535f19863196df8e4a07450f22b5c9cd1730102376dd6cd1b51af83977f7`
  - portable (stored blob): `837a5ab55439ace92fb87bc8a424863af7766f1f49208482cc3d9cad3fb7cb96`

**`m2-p6e-installed-ingest.txt`** (block `P6-E`)

- `docs/verification/evidence/p6e-readback.txt`
  - recorded (working copy): `b12b41f39c13c022966fad53831dbb4d4664574309044357a1f3d7f63b0ebc48`
  - portable (stored blob): `7e5a7a1a58fdf8b9a50ea280492afc4f120c2cecb12016934ab2977ff02b0636`
- `docs/verification/evidence/p6e-workspace.txt`
  - recorded (working copy): `b7df59d79cab33e26dfd3f795282f5d6370710ba5ce180c265cfc7427e3a50ae`
  - portable (stored blob): `67ec09027f047ee285cbf6207f6b94b5b68fc05c2a224953cd34b018ef987524`

**`m2-p7a-export-round-trip.txt`** (block `P7-A`)

- `docs/verification/evidence/p7a-refusals.txt`
  - recorded (working copy): `11d0a720b1b3102184a6377864f9bd3b9b9ad7d5617ddc88706ed8a48b31cb36`
  - portable (stored blob): `4a3abc547be509b6b704fdb1781ba30c0fc0a0aee6e7dd9d1b77d304fc916378`
- `docs/verification/evidence/p7a-backup.txt`
  - recorded (working copy): `391a8735a0a5d9383d8497a765725cad12f2a9a23299db39a5cdfe99a977b601`
  - portable (stored blob): `0aec96d7e361794192445575c25243e745fd187ed438096d243d530ffb3e677c`
- `docs/verification/evidence/p7a-dialog.txt`
  - recorded (working copy): `4788a4cc615bf4bcb81698e8ca529a4c0fc970bd6de7bb0f06896fa454645092`
  - portable (stored blob): `2afb71c827d357c1124a44ecbe023476e3e6b9eebe17458a896484d06447203e`
- `docs/verification/evidence/p7a-export-before.txt`
  - recorded (working copy): `68555a076348e3770336417217fdafa4e43c992c6c58a1c16f5b25eaf047808c`
  - portable (stored blob): `809701c0b45a3ed4aaed9db74affc2e950b72145f700ce2149700d9e2963804a`
- `docs/verification/evidence/p7a-export-after.txt`
  - recorded (working copy): `9943fa038da97799781f77c63169f4e59c536648221b05b5b06727ab12e97a3c`
  - portable (stored blob): `343b248b4b497f883fed4b777dc33a5daa20ff49c38dec4f0250d87c76304059`

## What this record does not do

- It does not renormalise, rewrite, or re-checkout any file. The working tree is unchanged
  by it except for the four files named in its scope.
- It does not close `DEF-47`, revisit `0059` decision 6 (working on a project in place), or
  touch the deferred version drift, which `P7R-B` picks up as documentation.
- It does not make the 39 external-artifact digests portable. Nothing can; decision 3
  requires them to be labelled instead.
- It does not authorise a `.gitattributes` change now or later without a record of its own
  (decision 5).
