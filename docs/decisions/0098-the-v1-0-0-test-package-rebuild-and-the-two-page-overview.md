# 0098 — the v1.0.0 test package rebuild, and why building it cannot disturb 2.0.0

- **Status:** Accepted
- **Date:** 2026-08-25
- **Decided by:** the operator, 2026-08-25, at this session's gate, in two interruptions
  carrying four questions, each put in plain language with pros, cons and a
  recommendation. **(1)** Where the new one-page overview lives — chose **commit it to
  the repository** and let the packaging script copy it, over media-only or a hand-copy
  hybrid. **(2)** Who the overview is for — the options offered were the customer's
  leadership *or* our own board *or* one page serving both; the operator **declined all
  three and specified a fourth**: one document of **two pages**, page 1 for the
  customer's leadership and page 2 for our own board. **(3)** Whether the upgrade install
  path is proven on this machine — chose **yes, prove it here**, accepting that the old
  `app-v0.1.0` install loses its uninstaller registration. **(4)** Session shape — chose
  **split**: author this record, the brief and the row now; execute after a context
  reset, per `run-block` §1.3 as `0085` decision 2 amends it.
- **Helpers:** not put, and this is **not** a decline to be counted. This session's own
  system prompt forbids calling the Agent tool or the Workflow tool unless the user asks,
  which *agrees* with the standing solo preference rather than conflicting with it. The
  `0063` precedent governs and `0078` applied it to this same work: a session whose own
  prompt settles the question says so and does not inflate the streak. Ultracode was ON
  and did not override it.
- **Block:** `P10-B`, which this record creates as a **second row in the existing Phase
  10**, not a new phase. `0078` opened *"Phase 10 — field deployment"* for exactly this
  concern and `P10-A` is `done`; a second field-deployment row belongs beside it.
- **Scope of the block this record authorises:** `docs/deployment/OVERVIEW.md` (new),
  one row added to `docs/deployment/README.md`'s media table,
  `installer/build_deployment_package.py` (two changes, decision 3), one evidence file,
  and `PROGRESS.md` (the row's tick plus two standing obligations discharged).
  **No file under `backend/`, `frontend/`, `contracts/`, `.github/` or `scripts/`
  changes**, and no other file under `installer/` changes — in particular
  `installer/installer.iss` is **frozen** here, because the version it declares is the
  one the `v1.0.0` tag froze and this block ships that tag.
- **Related:** `0078` (the field deployment package, and the build sequence this record
  does not re-derive), `0079` decision 8 (*"rebuild later, on demand"* — the operator
  request that record deferred to has now been made), `0056` (installer publication,
  cut — **not reopened**, see decision 8), `0060` (the untracked-digest convention),
  `0095` (cloud pushes paused; this block closes LOCAL-ONLY), `0085` decision 2 (the
  context-reset boundary this record's answer 4 invokes), `P7R-D` (the disposition of
  `app-v0.1.0`, which decision 5 changes).

## Context

The operator asked for a deployment package for **v1.0.0**, to be tested on a machine
that is not this one, carrying everything the program needs to run, the instructions for
using it, and a board-quality overview of what it does. They then asked, before anything
was built, for proof that doing so cannot disturb the in-progress work toward 2.0.0.

That question is answered first, because it decides whether the rest is permissible.

### The nine vectors, measured at `d8dc079`

This is the record's central safety argument and it is measurement, not assurance.

1. **Source tree.** The build runs in a **detached `git worktree` at `v1.0.0`**
   (`ec19e478`). `main` is never checked out, no ref moves, and `git worktree list`
   showed a single entry before this block, so there is no stale worktree to collide
   with.
2. **Build outputs.** All are gitignored, proven with `git check-ignore -v` rather than
   asserted: `dist/` (`.gitignore:12`), `installer/Output/` (`:53`),
   `installer/manifest.json` (`:54`), `backend/dist` and `backend/build` (`:12`, `:10`),
   and `.venv_pkg/` / `.venv_verify/` (`:52`, `:51`). Inside a worktree they land under
   the worktree path regardless.
3. **Script rooting.** `installer/build_backend.py:30` and
   `installer/build_deployment_package.py:43` both derive `REPO_ROOT` from `__file__`, so
   the worktree's copies write into the worktree. `check_publish_tree.py` and
   `generate_manifest.py` take their paths on `argv` instead — **so those two must be
   passed worktree paths explicitly**, which is a discipline the brief carries as a step
   and not a property the tools enforce.
4. **Running the product.** `installer/verify_bundle.py:369-373` starts the packaged
   executable with `AUTOMATIONAI_DATA_DIR` set to a fresh `tempfile.TemporaryDirectory()`
   and `PORT=0`. It writes nothing under `%LOCALAPPDATA%\AutomationAI` and cannot collide
   with a development backend on a port. This is the only step that executes the product,
   and it isolates itself.
5. **Python environment.** A throwaway CPython 3.11 environment built from the tag's own
   locks. `.venv` is never touched, and must not be: `0078` decision 2 measured that the
   development environment yields a **164**-file bundle where the locks yield **96**.
6. **Lane L1.** `backend/app/graph/**` and `backend/app/routes/ingest.py` are written by
   nothing here. This is the vector that matters most, because **`P13-I` is an L1 row and
   is still ahead**; a packaging block that touched L1 would be the exact silent failure
   `CLAUDE.md`'s lane rule exists to prevent.
7. **CI.** Zero Actions minutes. Cloud pushes are paused under `0095` and this block
   closes LOCAL-ONLY; the local branch stays ahead of `origin/main` (`287dae2`) either
   way, which is the designed rest state and not a defect.
8. **Board.** `scripts/board.ps1 -Check` returned **PASS: 114 rows** at `d8dc079`. The
   row this record adds is additive; `P13-H` through `P13-M` are untouched.
9. **Documents.** Every file `build_deployment_package.py` copies onto the media is
   **byte-identical at `v1.0.0` and at `d8dc079`** except `THIRD-PARTY-NOTICES`, whose
   only delta is entries 18 and 19 — the two v2 test corpora, which the notices file
   itself labels *"never shipped"*. This is the finding that makes decision 1 cheap, and
   it was measured rather than hoped for.

### The three facts about the artifact itself

**The installer on disk is stale in three independent ways.**
`installer/Output/AutomationAI-Setup.exe` (68,600,255 bytes) was compiled 2026-08-21
11:47 from the tree at `5f0ce86`, which is **before** `P11-A`. It therefore declares
`0.1.0`, installs to `app-v0.1.0`, and carries no `UsePreviousAppDir` directive. Its
bundled `_internal/ui/app.js` and `index.html` hash differently from the repository's,
and its `_internal/backend/prompts/` holds 2 files where the tree now holds 5.

**The instructions already exist and do not need writing.** `docs/deployment/` is 1,219
lines across eight field documents, including a twenty-case test plan, plus three of the
product's own documents copied verbatim. What is stale is the built media, not the
prose.

**Only the overview is genuinely new**, and it cannot come from the tag, because the tag
is frozen. That is the whole of decision 1's difficulty.

## Decisions

1. **The payload comes from the `v1.0.0` tag; the paper comes from `main`.**

   The product binary must be exactly what `CHANGELOG.md`'s `[1.0.0]` entry declares, so
   the installer is compiled in a detached worktree at `ec19e478`. The documents are
   assembled from `main`, because that is the only branch anything can be written to and
   the new overview has to be written somewhere.

   **This is safe only because it was measured**, per the ninth vector above: the paper
   is byte-identical between the two refs apart from `THIRD-PARTY-NOTICES`. A later
   session must not generalise this into *"paper may always come from `main`"* — it is a
   licence granted by a measurement, and the measurement is re-run as fact `F2` at
   execution time. **If `F2` fails, the block halts** rather than shipping documents that
   describe a product other than the one in the box.

   `THIRD-PARTY-NOTICES` is the one file where `main` and the tag disagree, and `main`'s
   copy is taken. Its two extra entries describe test corpora under `testdata/public/`
   that are not in the package at all; carrying them is a harmless superset, and taking
   the tag's copy instead would mean the media disagreed with the repository it cites for
   no benefit. Recorded rather than smoothed over.

2. **`PACKAGE-INFO.txt` names both refs, and the assembler refuses to run without being
   told the installer's.**

   Today the file prints one commit. Under decision 1 that single number would say
   `main`'s SHA beside an installer compiled from a different tree — a statement that is
   true of the documents and false of the product, on the one file a tester consults to
   find out what they are holding. That is precisely the failure `CLAUDE.md`'s evidence
   rules exist to prevent, arriving on removable media instead of in an evidence file.

   `build_deployment_package.py` therefore gains a **required** `--installer-ref`
   argument, and prints the ref together with its resolved SHA. **Required, not
   optional**, on the script's own existing reasoning: its `FILE_COPIES` docstring already
   refuses to assemble around a missing input because *"the absence is the interesting
   case."* An optional flag that is forgotten reverts silently to the misleading form,
   which is the same shape of harm one level quieter.

3. **The overview is one document of two pages, committed at
   `docs/deployment/OVERVIEW.md`.**

   Page 1 addresses the customer's leadership: the problem their engineers have, what the
   tool does about it, what it explicitly does not do, and what happens to their source
   code — which is nothing, until a human presses Apply, and with a backup written first.
   Page 2 addresses our own board: what was built, what has been measured, and what
   2.0.0 adds.

   **The operator specified this shape after declining all three options offered**, which
   is recorded because the offered options included the argument that a single page
   serving both readers usually convinces neither. Two pages in one document is not that
   compromise — it is two documents that travel together — and the objection does not
   apply to it.

   **Page 2 is internal-facing and the media goes to a customer site.** The mitigation is
   in what page 2 may contain, not in a warning: it carries capability, measurement and
   roadmap, and it carries **no commercial term, price, cost, schedule commitment or
   customer name**. The brief makes that a `forbidden` content rule with an exit
   criterion behind it, so it is checked rather than remembered. Whether page 2 ships at
   all remains the operator's to settle at brief approval, and the block must not decide
   it by default.

4. **The upgrade install path is proven on this machine, by a deliberate variant of T1
   that does not uninstall first.**

   The standing obligation at `PROGRESS.md` requires T1 run on a machine that already
   carries `0.1.0`. **T1 as written cannot discharge it**, and this is a finding about
   the test plan rather than about the machine: T1's first instruction is *"If this
   machine already has an older AutomationAI, uninstall it first"*, which removes the
   very condition `UsePreviousAppDir=no` exists to handle. That instruction is correct
   for a tester — it produces a clean, interpretable result — so it is **not** changed.

   The drill here therefore runs a deliberate variant: install **over** the existing
   `app-v0.1.0` without uninstalling, and record which folder the new files land in. The
   evidence must state in those terms that it was a variant of T1 and not T1, and must
   state what the variant does **not** prove — it is a silent install
   (`/VERYSILENT /SUPPRESSMSGBOXES`), so it exercises directory resolution and not the
   installer's user interface. Choosing silent is not evasion of the AMSI constraint that
   governs synthetic input; it is the absence of any need for synthetic input.

5. **The orphaned `app-v0.1.0` is the operator's to delete, and `P7R-D`'s disposition of
   it is superseded.**

   Installing 1.0.0 moves the uninstaller registration off 0.1.0, leaving that folder on
   disk with nothing to remove it. `P7R-D` recommended keeping `app-v0.1.0` on the ground
   that it was *"the only artifact `docs/getting-started.md`'s installed route can be
   re-run against."* After this block that is false: `app-v1.0.0` is that artifact, and a
   better one. The recommendation is therefore superseded **by name**, and the folder
   becomes deletable.

   **The block does not delete it.** `P7R-D` established that deletions on this machine
   are the operator's to run, an agent cannot undo a hard delete, and
   `%LOCALAPPDATA%\AutomationAI\data\` and `workspace\` sit beside it and are product
   state — `0038` decision 2's recovery path. The block reports the orphan and prepares
   the command; touching `data\` or `workspace\` is a **halt**, not a tidy.

6. **The row is `P10-B` in Phase 10, and it becomes the next row ahead of `P13-H`.**

   `PROGRESS.md` has no priority field and NEXT resolves in file order, so a row added to
   Phase 10 sorts ahead of Phase 13's six open rows. **That is the intended effect and is
   stated rather than left to be discovered**: the operator asked for this now. Phase 13
   is not reordered, renumbered or otherwise touched, and `P13-H` is next again the
   moment `P10-B` closes.

7. **The brief uses the v2 front-matter format even though the row sits in a v1-era
   phase.**

   `0080` decision 2's format postdates Phase 10, so nothing required this. It is chosen
   because `scripts/tools/brief_check.py` can validate it and cannot validate the older
   prose form, and because `facts[].rederive` is exactly the mechanism decision 1 needs
   to re-check its licence at execution time. Decided under `V1_SLICE_MASTER_PLAN.md`
   §6.4 — reversible, adds no public contract — and the test that pins it is
   `brief_check.py validate` over the brief itself, named as exit criterion `E0`.

8. **This is not installer publication, and `0056` is not reopened.** The artifact is
   built locally and carried by hand. No tag trigger is added to `ci.yml`, no
   `contents: write` grant appears, `P5-B` stays `cut`. `0078` decision 1 argued this at
   length and its argument is incorporated by reference rather than restated — including
   its warning that *"we now ship the installer to people"* is the easiest sentence in
   this repository to mistake for *"publication is back on."*

9. **The session splits: this record, the brief and the row are committed now; the build
   runs after a context reset.**

   The operator chose this over the one-session shape `0078` used for the same work. The
   binding precondition in `0085` decision 2 is satisfied by construction — the brief is
   on disk before the reset, which is the only surviving state across it.

## Consequences

- Phase 10 gains a second row and the board re-opens ahead of Phase 13. `P13-H` through
  `P13-M` are unchanged; nothing about 2.0.0's content or sequence moves.
- Two standing obligations are discharged by `P10-B`'s execution and by nothing else:
  the stale-media bullet and the unproven-`app-v1.0.0`-path bullet, both opened by
  `P11-A` under `0079`. A record is discharged by the block that does the work.
- `installer/Output/AutomationAI-Setup.exe` and `installer/manifest.json` on `main` are
  **replaced** by a tag-built artifact. Both are gitignored, so `git status --porcelain`
  will not mention it; the evidence records the superseded digest beside the new one
  rather than letting the old number vanish, as `0078` did.
- `build_deployment_package.py`'s CLI gains a required argument, so any command line
  written down before today is now incomplete. The script has exactly one caller — a
  human — and `0078`'s usage docstring is updated in the same change.
- The tester's machine still shows a SmartScreen warning on an unsigned installer.
  Documented, not fixed, unchanged since `0078` decision 6.

## What this does not decide

Nothing about installer **publication**, a release **tag**, or a GitHub Release asset —
decision 8; `P5-B` stays `cut` and `0056` governs. Nothing about **Authenticode
signing**, still deferred. Nothing about **Bit9 approval** on the target machine, which
`docs/runbooks/target-machine-setup.md` §2 owns and which no artifact on removable media
can discharge. Nothing about whether **page 2 ships** — decision 3 leaves that to brief
approval and forbids the block from deciding it by default. Nothing about the **retention
policy for the data directory** (`0038` decision 4), still deferred and still unowned.
Nothing about `DEF-20`. Nothing about **v2's content, schedule or first block** — this
record adds nothing to `ROADMAP.md`, because handing a finished v1.0.0 to a tester is not
scheduled v2 work.

**Residual, carried forward from `0078` decision 9 and half-discharged.** That record
owed two cleanups: delete `scripts/build-deployment-package.ps1` after a reboot, then
delete the block appended to `.git/info/exclude`. Re-derived this session at `d8dc079`:
the **file is gone** — `ls` reports it does not exist, where `0079` recorded `ls`
succeeding and `head` refused — so a reboot has cleared it. The **exclude block remains**,
at `.git/info/exclude:28-32`. It is inert and invisible to `git status` by design, which
is exactly why it is written here rather than left to be noticed. It is **not** in
`P10-B`'s scope; it becomes a candidate row.
