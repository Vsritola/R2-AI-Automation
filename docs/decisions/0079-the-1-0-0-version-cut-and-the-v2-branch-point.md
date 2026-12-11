# 0079 — The 1.0.0 version cut, the tag that anchors it, and the v2 branch point

- **Date:** 2026-08-21
- **Status:** accepted
- **Block:** `P11-A` (brief-authoring session). Authors
  `docs/plans/v1-slice/P11-A.md`, opens Phase 11 and adds the row. Executes nothing.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md` §11.2 routes a PLAN brief to the planned
  block's lane; the operator answered Opus 5 at the gate.
- **Helper agents:** none. Put at the gate and declined — the **fifty-first** consecutive
  solo answer. Ultracode was ON and does not override it.
- **Supersedes / amends:** `0062` **decision 5** — *"no version number changes"* — by
  name and in full, for the package version only (decision 2). Nothing else frozen is
  touched. `0077` decision 6's two halt-grade boundaries are **restated, not amended**
  (decision 3).
- **Related:** `0077` (v1.0 declared complete; the version answers this record continues),
  `0078` (the field deployment package this record makes stale), `0049` (where the
  `v1.0-slice` tag points, and the after-the-close placement rule reused here), `0056`
  (installer publication, cut and untouched), `0055`/`0057`/`0058`/`0059`/`0062`/`0063`
  (six records that each named the version drift and each left it unowned).

## Context

`0077` declared v1.0 complete on 2026-08-21 and cut `## [1.0.0]` in `CHANGELOG.md`. The
board emptied. `0078` then built a field deployment package for off-machine testing, and
that package is on disk now.

The operator asked how v1.0 stays reachable and redeployable while `main` moves to v2 —
whether that is a fork — and asked that the finished version *"transition to 1.0.0 and no
longer be called a slice"*, with no discrepancy.

The survey behind this record found that **the discrepancy is not the word "slice."** It
is a version number:

| Where | Reads today |
|---|---|
| `CHANGELOG.md` | `1.0.0` — already correct, cut by `0077` |
| `installer/installer.iss:2` | **`0.1.0`** |
| The install folder it derives | **`app-v0.1.0`** |
| `backend/pyproject.toml:7` | **`0.1.0`** |
| `backend/app/__init__.py:3` | **`0.1.0`** |
| `backend/app/version.py` | `1.0.0` — the **IPC contract** version, which does not move |
| Git tag | `v1.0-slice`, at `bdb4df7`, 2026-08-17, on the remote |

A tester therefore installs a product every document calls 1.0.0 into a directory named
`app-v0.1.0`. Two documents currently *explain* that mismatch in prose
(`docs/getting-started.md:35`, `docs/deployment/01-INSTALL.md:52`), which is why the state
is documented rather than broken — and why closing it means deleting those paragraphs, not
only editing a number.

**This drift has been named and left unowned six times** — `0055:179`, `0057:111`,
`0058:251`, `0059:233`, `0062` decision 5, `0063:90` — plus the briefs of `P6-D`, `P6-E`,
`P6-F` and `P7R-B`, the last of which instructed *"Change no version numbers"* and
documented the difference instead. It was correct to defer while the product was still
moving. It is no longer deferrable, because the number is now the only thing still calling
the finished product unfinished.

## The gate — questions and answers, 2026-08-21, against `446faf1`

Four questions, all four answered. Recorded verbatim because this row carried no brief
when the session opened.

1. **How far should the 1.0.0 alignment go?** — *"Full alignment"*. The two cheaper
   options (tag plus wording only; tag only) were offered with their costs attached and
   declined.
2. **What happens to the already-built deployment package?** — *"Rebuild later, on
   demand"*. Rebuilding inside this work was this session's recommendation and was
   **declined**; shipping the current package and bumping afterwards was also declined.
   See decision 8, which carries the consequence that answer creates.
3. **How should the session run?** — *"Write the brief, execute next session"*. The
   **twenty-eighth** consecutive author-then-execute answer; the same-session
   counter-precedent (`P9-H3`, `P9-J`, `P9-K`) was named and not taken.
4. **Helper agents and model?** — *"Solo, Opus 5"*.

## Decision 1 — the package version becomes `1.0.0`, in three files, and the install path follows

`installer/installer.iss:2`, `backend/pyproject.toml:7` and `backend/app/__init__.py:3`
each declare `0.1.0`. All three move to `1.0.0`.

`installer.iss:10` derives `DefaultDirName={localappdata}\{#MyAppName}\app-v{#MyAppVersion}`
from that constant, so the install root becomes `app-v1.0.0` **subject to decision 7**,
which is not a formality.

**`backend/tests/parsers/test_parser_contract.py` is not affected and must not be edited.**
Its ten `0.1.0` occurrences are a *fake parser's* declared version in test fixtures
(`parser_version="0.1.0"`), an unrelated field. A sweep that treats the string as one
concept breaks seven assertions for nothing. Named here because the next session will run
exactly that sweep.

## Decision 2 — `0062` decision 5 is superseded by name, and only for the package version

`0062` decision 5 reads *"**no version number changes.** `installer.iss` still declares
`0.1.0`, the package still installs to `app-v0.1.0` … and the tag is still `v1.0-slice`."*

That is a live, frozen record pointing the opposite way from decision 1. It is superseded
here **in full and by name**, and the supersession is bounded to the *package* version and
the tag. Its reasoning was sound in its own moment — it was written to stop a rebuild block
from drifting into a release decision it had no mandate for. This record has that mandate:
the operator's gate answer 1.

The five other records that named the drift (`0055`, `0057`, `0058`, `0059`, `0063`) each
described it as unowned rather than deciding it. They are **discharged, not amended** — an
observation that something is unowned stops being true when someone owns it.

## Decision 3 — `API_VERSION` does not move, and this record does not weaken that

`0077` decision 6 made this halt-grade and `ROADMAP.md` restates it. Repeated here because
this is the first block since that could plausibly be read as licence to "finish the job":

`backend/app/version.py`'s `API_VERSION` is the **IPC contract version** — its own
docstring says so — pinned to `info.version` in `contracts/openapi.json` and to the
bootstrap handshake. It reads `1.0.0` today by coincidence. After this record it will
*match* the package version, and **that coincidence is not a coupling.** It moves only when
the HTTP contract breaks, and moving it is a halt.

The practical risk this creates, stated so it is not discovered later: once the two numbers
agree, the next person to change one will be tempted to change both. `P11-A` must leave a
sentence in `backend/app/version.py`'s vicinity or in `ROADMAP.md` saying they agree by
accident.

## Decision 4 — an annotated `v1.0.0` tag, placed after the close, pushed

- **Annotated**, not lightweight, matching `v1.0-slice`. Its message names the record and
  the block, and is written **BOM-free** (`git commit -F`'s constraint, same cause).
- **Placed after `close-block.ps1` has ticked and committed**, on `0049` decision 5's
  reasoning verbatim: a tag placed before the close points at a tree whose own
  `PROGRESS.md` still shows the row as `todo`, so anyone checking it out reads v1.0 as
  unfinished.
- **Its proof is committed after it**, in one small post-close commit — RC-4's shape one
  level down, the `ec82380`-on-`b9a1452` precedent.
- **Pushed.** `0049` made `v1.0-slice` local because `0019` had suspended pushes; `0050`
  resumed them 2026-08-17 and that tag is now on the remote. A tag that exists only on this
  machine cannot anchor a redeploy after a disk failure, which is the whole point of it.

**`v1.0-slice` is not deleted, not moved, and not renamed.** It is on the remote, it is
cited by `README.md` and `docs/getting-started.md`, and `0077` decision 1 says it stands
untouched. It records where the development slice was cut, 2026-08-17. `v1.0.0` records
what shipped. Both are true, and the second does not overwrite the first.

## Decision 5 — the branch is deferred; the tag is the anchor until a fix is real

The operator's question was whether this is a fork. It is not. A fork is a separate
repository with separate ownership; nothing here needs that.

**`main` becomes v2 the moment the tag exists.** No branch is created by this block. A
`release/v1.0` branch is created **only when v1.0 actually needs a change**, cut from the
tag at that moment:

```
git switch -c release/v1.0 v1.0.0
```

This is deferred rather than pre-created because a branch that exists and receives no
commits is indistinguishable from the tag it was cut from, while still appearing in every
`git branch` listing as though work is happening on it. Cutting it later costs nothing and
loses nothing — the tag preserves the exact commit either way.

**The trap that belongs in the user-facing instructions, not just here:** `dist/`,
`installer/Output/` and `.venv/` are gitignored, so **they do not change when you switch
branches**. The built installer on disk is whatever was last built, on whichever branch.
This is the same shape as `git status --porcelain` saying nothing about a gitignored path,
and `P10-A` was bitten by its sibling — the setup on disk was one defect-fix behind what
`CHANGELOG.md` declared. Any switch must be followed by a rebuild before anything is
tested.

## Decision 6 — what "no longer called a slice" means, enumerated

The word is **not** removed from the repository. It is removed from the places that
describe the *product as it is now*, and kept everywhere it describes *history*.

**Changes** — these call the finished product a slice, in the present tense:

- `README.md:9`, `:64`, `:67`, `:112-113` — including the *"Three different numbers, none
  of them wrong"* paragraph, which becomes false the moment decision 1 lands.
- `docs/getting-started.md:29`, `:35-42` (the whole *"Why `app-v0.1.0`"* block), `:172`.
- `docs/deployment/01-INSTALL.md:45`, `:52-56`; `03-TEST-PLAN.md:37`, `:43-44`;
  `05-UNINSTALL-AND-DATA.md:17`, `:25`, `:54`.
- `CLAUDE.md:12`, `:143` — *"frozen for the v1.0 slice"* becomes frozen for v1.0.
- `ROADMAP.md:20` — *"No git tag exists"* stops being true at decision 4.

**Does not change** — this is the historical record, and it is supposed to say slice:

- **`docs/decisions/**`** — frozen. Every record describing the slice keeps describing it.
- **`CHANGELOG.md`'s `[1.0.0-slice]` heading** and all history below it — frozen surface
  per `run-block` §4; `0049` decision 3 made that entry a pure insertion for this reason.
- **The `docs/plans/v1-slice/` directory name** — roughly eighty `spec:` fields in
  `PROGRESS.md` cite paths under it, as do the decision records, which cannot be repointed.
  This is `0049` decision 2's reasoning for leaving `BLUEPRINT_V2_4.md` at the root,
  applied to a directory: a `git mv` converts dozens of live citations into dead ones and
  buys tidiness. **`V1_SLICE_MASTER_PLAN.md` keeps its name for the same reason.**
- **The `v1.0-slice` tag** — decision 4.
- **`START_HERE.md:105`, `:111` and `CONTEXT.md:9`**, which cite paths under
  `docs/plans/v1-slice/` and are correct as written.

## Decision 7 — the install path is **not assumed to follow**, and this is the block's one real risk

`installer.iss` declares `AppId={{D1A2B3C4-…}` and **sets no `UsePreviousAppDir`**, so that
directive takes Inno Setup's default. If that default reuses the previously recorded
install directory — which is this session's expectation and is **not verified here** — then
running the 1.0.0 installer over an existing 0.1.0 install lands 1.0.0's files inside a
folder still named `app-v0.1.0`, and the change produces a *worse* discrepancy than the one
it was meant to close, on precisely the machines that already have the product.

**`P11-A` must resolve this against Inno Setup's own documentation before it touches
`DefaultDirName`, and record the answer with its source.** Both branches are in scope: if
the previous directory is reused, either `UsePreviousAppDir=no` is set — a real installer
behaviour change, so it takes its own line in the block's evidence — or the documents
instruct a tester to uninstall first, and say why. Deciding which is `P11-A`'s, under
`V1_SLICE_MASTER_PLAN.md` §6.4, provided it names the test that pins it.

**What may not happen is the third option**: changing the number, assuming the path follows,
and writing a document that says `app-v1.0.0` because the template says so. `P11-A` cannot
build (decision 8), so **the path change is unproven at close by construction** and the
evidence file must say exactly that rather than implying a drill occurred. This is
`CLAUDE.md`'s never-record-a-result-from-a-command-you-did-not-run rule, in the one place
this block is most likely to break it.

## Decision 8 — no rebuild in this block; `dist/` goes stale on commit and is labelled

Operator answer 2 was *"rebuild later, on demand"*. Therefore:

- **`P11-A` builds nothing.** No `build_backend.py`, no `dotnet publish`, no ISCC, no
  `build_deployment_package.py`. Preflight still runs, as the gate before any push.
- **`dist/AutomationAI-v1.0-deployment/` becomes stale at the moment `P11-A` commits.** Its
  `PACKAGE-INFO.txt` pins commit `c207f58`; its installer still declares `0.1.0`; its
  `03-TEST-PLAN.md` asserts a `566`-file install at `app-v0.1.0`. The **committed**
  `docs/deployment/` sources will say `1.0.0` while the **built media** says `0.1.0`. That
  is a genuine inconsistency, deliberately accepted, and its only acceptable form is a
  labelled one.
- **The label is a tracked note**, not a comment in a gitignored tree — `dist/` is ignored
  (`.gitignore:12`), so anything written there is invisible to `git status` and cannot be
  reviewed. `P11-A` records the staleness in `PROGRESS.md`'s standing obligations, naming
  the package, the commit it was built at, and what must be re-run before it is handed to
  anyone.
- **The obligation:** the next rebuild proves the install path (decision 7) and refreshes
  the package. Until it runs, **the package on disk must not be given to a tester**, because
  its documents would then disagree with the repository they cite.

## Decision 9 — Phase 11, block `P11-A`, one row

The board is empty of `todo` rows; `P10-A` is `done`. This record opens **`### Phase 11 —
the 1.0.0 version cut and the v2 branch point`** and adds one row, `P11-A`, `dep:P10-A`,
lane `L4`, `spec:docs/plans/v1-slice/P11-A.md`, with its `proof:` field set at authoring to
`proof:ev:m2-p11a-version-cut.txt` — `0049` decision 7's strengthening, because
`close-block.ps1:79-87` falls through to a generated filename on a bare `proof:` field and
reintroduces `DEF-25` by filename.

A single row rather than two. The version numbers, the documents that quote them and the
tag that anchors them are one change: shipping any one without the others leaves the
repository in a state no document describes.

## Consequences

- Four of the six records that named the version drift are discharged by `P11-A`'s
  execution. A record is discharged by the block that does the work, not by this one.
- `MILESTONE_2_MASTER_OUTLINE.md` §7 item 4's forbidden-file list is **not** touched. No
  file on it is edited by `P11-A`.
- After `P11-A` closes and the tag is pushed, `main` is v2 and `v1.0.0` is the anchor.
  `ROADMAP.md`'s claim that no git tag exists must land in the same block that makes it
  false.
- `DEF-56` and `DEF-20` stay open and unowned. `DEF-56` will likely fire at this block's
  close, as it did twice in the `P9-G` sequence; the recovery is routine and costs a second
  push.
- **The stuck file `scripts/build-deployment-package.ps1` is still on disk, still
  unreadable** — re-derived this session: `ls` succeeds, `head -c 40` returns
  *"Permission denied"*. `.git/info/exclude:32` still hides it and `git status --porcelain`
  is still empty because of that line. `0078` decision 9's owed cleanup — delete after a
  reboot, then delete the exclude block — is **not** discharged here.

## Not decided here

- **Whether `UsePreviousAppDir` is set.** Decision 7 hands it to `P11-A` with both branches
  in scope and requires the documented default be read first.
- **When the deployment package is rebuilt.** On demand, by operator request; the
  obligation is registered, not scheduled.
- **Anything about v2's content, schedule or first block.** `ROADMAP.md` indexes what v2
  holds and commits to nothing; this record adds nothing to it.
- **Installer publication.** `P5-B` stays `cut` and `0056` decision 2 stands verbatim.
  Minting a tag is not publication, and this record adds no tag trigger to `ci.yml` — the
  specific mechanism `0056` cut and `0078` declined to reintroduce.
- **Whether `2.0.0` work needs a branch of its own.** It does not, today: `main` is v2.
