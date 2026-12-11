# 0078 — the field deployment package, and why it is not installer publication

- **Status:** Accepted
- **Date:** 2026-08-21
- **Decided by:** the operator, 2026-08-21, at this session's gate, in two interruptions
  carrying four questions, each put in plain language with pros, cons and a
  recommendation. **(1)** Rebuild the installer from `HEAD` or ship the one already in
  `installer/Output/` — chose **rebuild**. **(2)** Do the testing instructions live only
  on the removable media, or also in the repository — chose **repository and media**.
  **(3)** What the tested machine's `Generate` step will talk to — chose **a local
  OpenAI-compatible gateway**, making the `anthropic_cli` default the fallback rather
  than the primary path. **(4)** Session shape — chose **author the record, the brief and
  the row and then execute and close in the same session**, the `P9-B`/`P9-C`/`P9-D`
  shape rather than `run-block` §1.3's split.
- **Helpers:** not put, and this is **not** a decline to be counted. This session's own
  system prompt forbids calling the Agent tool or the Workflow tool unless the user asks,
  which *agrees* with the standing solo preference rather than conflicting with it. The
  `0063` precedent governs: a session whose own prompt settles the question says so and
  does not inflate the streak. Ultracode was ON and did not override it.
- **Block:** `P10-A`, which this record creates, in a new **Phase 10**. Stated exactly, so
  no later reader infers the `0056` shape where it does not apply: the operator answered
  every question above **before** any work began, but this record was **not** committed
  ahead of the block. It lands in `P10-A`'s first commit together with the brief and the
  row, and the installer rebuild (decision 2) ran in the same session *before* that
  commit — touching only gitignored build outputs, so the tree it committed into was the
  tree the session opened with. That ordering is a deliberate consequence of the operator
  choosing one session over `run-block` §1.3's split, and it is written down rather than
  smoothed over.
- **Scope:** `PROGRESS.md` (a new Phase 10 heading and one row), `docs/plans/v1-slice/P10-A.md`,
  `docs/deployment/**` (new), `installer/build_deployment_package.py` (new), one correction
  to `docs/runbooks/target-machine-setup.md` (decision 7), and one evidence file.
  **No file under `backend/`, `frontend/`, `contracts/` or `.github/` changes**, and the
  one file added under `installer/` is a new assembler that no existing tool imports —
  nothing that builds the product is touched, which is the point of decision 1.
  **Corrected in place during `P10-A`, original quoted rather than deleted:** this bullet
  read *"`scripts/build-deployment-package.ps1` (new)"* and *"No file under `backend/`,
  `frontend/`, `contracts/`, `installer/` or `.github/` changes"*. Decision 9 records why
  the assembler moved and what the move left behind.
- **Related:** `0056` (installer publication, cut — **not reopened**, see decision 1),
  `0050` decision 5 (the CI trigger constraint this record leaves untouched), `0055` (the
  installer is a launcher), `0058` (the workspace the product owns), `0059` (export, the
  round trip out), `0060` (the digest convention this record's untracked artifacts sit
  under), `0077` (v1.0 declared complete — the board this row is added *after*), `P9-H2`
  (the last real installer build) and `P9-H3` (the fix that build predates).

## Context

The operator asked for a deployment and testing package for the v1.0 slice — everything
needed to install and test the product, on removable media, for a machine that is not
this one.

Three facts shaped the answer, and all three were measured rather than assumed.

**The installer on disk is stale.** `installer/Output/AutomationAI-Setup.exe` is
68,600,571 bytes, `sha256 2f7c68b2e7ca446c8cc1a8ecdb3aa8c73958c62c318d0882ee7a212f8e4ce65f`
— byte-identical to the artifact `P9-H2` recorded at 15:04Z. `P9-H3` landed
`f14df07` afterwards and changed `backend/app/ui/index.html` and
`backend/app/ui/app.js` (`DEF-58`, the ingest findings gaining a reader in the page).
Those two files are `--add-data`'d into the PyInstaller bundle, and the copies inside
`backend/dist/AutomationAIBackend/_internal/ui/` still hash to the pre-fix bytes. So the
built setup is one defect-fix behind what `CHANGELOG.md`'s `[1.0.0]` entry declares, and
shipping it would hand a tester a product that cannot show the warnings `P9-H3` exists to
surface — inviting a bug report for something already fixed.

**Nothing in this repository knows how to hand the product to somebody else.** There is a
runbook for the admin visit and a getting-started page for the engineer, and both are
good. Neither is a *test plan*: there is no numbered list of what to try, what should
happen, and what to write down. `P9-H` and `P9-H2` each drove the installed product end
to end, but they drove it from a session with the repository, the toolchain and every
decision record to hand. A tester has a folder.

**The one step that will look like a broken product is `Generate`.** Everything else is
local and self-contained. `Generate` needs a provider, the shipped default resolves
`claude` by name off `PATH` (`provider.py:339`), and a clean machine has no such file —
which presents as a product that installs, starts, looks healthy and then does not work.
`0055` decision 5 and the runbook's section 5.2 both say this; nothing says it to a
tester at the moment they meet it.

## Decisions

1. **A field deployment package is created, and it is *not* installer publication.**
   `0056` cut publication and its cut stands untouched. What `0056` refused is a specific
   mechanism with two specific costs: a **tag trigger** on `ci.yml`, which contradicts
   `0050` decision 5, and a **`contents: write`** grant on a workflow that declares no
   `permissions:` block at all. This record adds neither. It builds locally, from the same
   scripts the CI job runs, and the artifact is carried on removable media by hand — which
   is precisely the path `0056` decision 4 named as *retained* when it wrote that "the
   installer `.exe` builds locally from the same scripts CI runs" and that "what is lost
   is a download link, not a proof."

   **A later session must not read this record as permitting a tag trigger, nor as
   refusing one, nor as reopening `P5-B`.** That row stays `cut`, `0050` decision 5 stays
   unamended, and if CI publication is ever wanted the question returns exactly as `P5-B`
   states it and still takes its own record. This paragraph exists because "we now ship
   the installer to people" is the easiest sentence in this repository to mistake for
   "publication is back on."

2. **The package is rebuilt from `HEAD`, never assembled around the artifact on disk.**
   The sequence is the one `P9-H2` proved and is not re-derived: a throwaway CPython 3.11
   virtual environment built from `backend/requirements-runtime.lock` **and**
   `backend/requirements-build.lock`, both under `--require-hashes`; then
   `installer/build_backend.py`; then `installer/verify_bundle.py`, which starts the
   packaged executable and is the only check that can tell a built bundle from a working
   one; then a **deleted** publish tree before `dotnet publish`, because it never cleans
   its own output; then `installer/check_publish_tree.py`; then ISCC; then
   `installer/generate_manifest.py` over both labels.

   **Never `.venv`.** `build_backend.py` invokes PyInstaller as `sys.executable`, so the
   interpreter that runs it decides what the bundle contains: a dev venv produces 164
   files where the locks produce 96. Every local drill before `P9-H` packaged the dev venv
   and therefore installed and drove a different artifact than the one that ships. The
   bundle's file count is an assertion in this block's evidence, not a note.

3. **The instructions are committed under `docs/deployment/` and copied onto the media by
   a script**, rather than authored into the output folder and lost with it. The operator
   chose this at the gate. The regeneration cost for the next drive is then one command.

   **They are not a fourth copy of `README.md`, `docs/getting-started.md` and the
   runbook.** `ROADMAP.md` opens by naming a seventh copy of the backlog as this
   repository's documented failure mode and `CLAUDE.md` forbids duplicating
   `START_HERE.md`; the same discipline applies here. The new documents carry only what no
   existing document carries — a numbered test plan with expected results and a place to
   record what happened, a prerequisites check to run *before* the visit, a symptom-first
   troubleshooting table, and a results form that comes back. The three existing documents
   are **copied verbatim onto the media** and pointed at, never restated.

4. **The gateway is the primary provider path in the package; `anthropic_cli` is the
   documented fallback.** The operator chose this at the gate on the ground that the
   target is not the development machine. The runbook's section 3 variable table is the
   authority and is not restated — the package's provider page carries the decision box,
   the order of operations, and the two failure signatures, and cites the runbook for the
   values. The test plan marks every case downstream of `Generate` as **blocked until the
   provider is configured**, so a tester never sits on a step that cannot pass.

5. **The assembled package is a build output, not a tracked artifact.** It lands under
   `dist/`, which `.gitignore` already covers, alongside `installer/Output/` and
   `installer/manifest.json` which it also already covers. Its digests are therefore
   **on-disk digests**, reproducible only alongside the artifact itself — a limitation
   stated under `0060`'s untracked clause rather than a defect to be fixed. The
   *instructions* are tracked and their digests are blob digests; the *payload* is not and
   its are not, and the evidence says which is which for every number it records.

6. **What the package deliberately does not contain, stated so nobody adds it on site.**
   No API key and no credential of any kind — `credentials.py` stores at DPAPI current-user
   scope by design and a key that travels on removable media is a key stored for the wrong
   account at best. No Python interpreter, so the runbook's section 5.1 key-storage command
   is unavailable from the media alone and section 5.0 remains by far the cheapest outcome.
   No code signature: the executable is unsigned, Authenticode is deferred, and SmartScreen
   will say so — which the package's install page states in advance rather than leaving as
   a surprise that reads like a compromise. No repository, no `.venv`, no source.

7. **One stale paragraph in the runbook is corrected, because the package ships that
   file.** `docs/runbooks/target-machine-setup.md` section 6 still reads *"Getting a
   changed file back out is a manual copy for this release — `0058` decision 5 names it
   and deliberately does not build it."* That was true when it was written and stopped
   being true at `0059`, which `P7-A` shipped as **Export project** (`e853220`);
   `README.md` and `docs/getting-started.md` §4 both describe the built feature. Shipping
   a document that tells a tester to hand-copy files out of a workspace, when the product
   has a button for it, is the kind of error the evidence rules exist to prevent. The
   correction is reversible, adds no public contract, and is pinned by the two documents
   that already disagree with it — the §6.4 in-flight bar, met and recorded here rather
   than exercised silently.

8. **The proof is the drill, because no gate covers any of this.** Preflight's eleven
   gates read `backend/`, `frontend/` and `scripts/tests/`; **none reads `docs/**`,
   `installer/**` or `dist/**`**, so preflight passing says nothing whatever about this
   block's deliverable. The evidence file therefore carries the build transcript with its
   per-step exit codes, the bundle file count against the 96 that says the locks were
   used, the six `verify_bundle` assertions against the **running** executable, the
   before-and-after digests of the two UI files that prove `P9-H3`'s fix reached the
   bundle, and the assembled package's own inventory. A green preflight is a precondition
   here, not evidence.

9. **The assembler is Python under `installer/`, not PowerShell under `scripts/`, and the
   move was forced rather than chosen.** Two reasons, the second discovered during
   `P10-A`.

   The first is design: every other packaging tool in this repository is Python under
   `installer/` — `build_backend.py`, `verify_bundle.py`, `check_publish_tree.py`,
   `generate_manifest.py` — and assembling a package is the same concern. Python also
   retires the reason the PowerShell form needed a self-inspecting ASCII assertion at all:
   `CLAUDE.md`'s BOM-and-backtick traps are properties of `.ps1` decoding and none of them
   applies to a `.py`.

   The second is a measurement. `scripts/build-deployment-package.ps1` was written, and
   then **every access to it was refused and stayed refused**: read, `Copy-Item`,
   `Rename-Item`, `Remove-Item`, `cmd del`, `Test-Path` and even `icacls` all return
   *Access is denied*, while `git status` still stats it at 13,123 bytes. In the same
   directory, `preflight.ps1` reports normal ACLs, and two probe scripts carrying the
   patterns most likely to trip a heuristic — a script reading **its own** bytes, and one
   combining `Get-FileHash`, `WriteAllText` and a `git` shell-out — were written and read
   back without incident. So it is one specific file, held by something outside this
   repository, and not the directory, not PowerShell, and not those patterns.

   **Nothing was evaded to get past it.** No antivirus setting was changed, no exclusion
   was requested, and no attempt was made to take ownership of the file. The tool moved to
   where its siblings already live, which is where it should have been.

   **Residual, and it is a live obligation rather than a note.** That file remains on disk,
   untracked and inaccessible, and `close-block.ps1:122` fails on **any** non-empty
   `git status --porcelain`, untracked entries included — so it blocks every future block's
   close, not only this one. **The operator attempted the deletion from an elevated
   administrator PowerShell and was refused there too**, which puts it beyond what either
   party can clear without a reboot.

   It is therefore excluded **locally**, in `.git/info/exclude`, and deliberately **not**
   in the tracked `.gitignore`. The distinction is the whole point: `.git/info/exclude` is
   per-clone and never committed, so the workaround cannot outlive the problem, cannot
   reach another machine, and cannot be mistaken by a later reader for a considered
   repository rule. Measured rather than asserted: `git ls-files --error-unmatch
   .git/info/exclude` exits **1** (not tracked) and `git check-ignore -v` names
   `.git/info/exclude:32` as the rule's source, not `.gitignore`.

   **Owed:** delete `scripts/build-deployment-package.ps1` after a reboot, then delete the
   block that was appended to `.git/info/exclude`. Neither is a repository change and
   neither shows in a diff, which is exactly why it is written down here.

   **This is disclosure, not concealment.** The file is hidden from `git status` and from
   nothing else: it is named in this record, in the `P10-A` row, in the brief, in the
   block's evidence file and in its closure report.

## Consequences

- The board gains a **Phase 10** and re-opens after `0077` declared v1.0 complete. That is
  intended and is not a contradiction: `0077` declared the *product* complete against a
  six-criterion set and `ROADMAP.md` indexes what v2 holds. Handing the finished product
  to a tester is neither a v1.0 acceptance criterion nor a v2 feature — it is the work of
  getting the thing that is finished into somebody's hands. `ROADMAP.md` needs no change,
  and this record deliberately does not add a line to it, because nothing here is
  scheduled work.
- `installer/Output/AutomationAI-Setup.exe` and `installer/manifest.json` are **replaced**
  by this block. Both are gitignored, so `git status --porcelain` will not mention it;
  the evidence records the superseded digest beside the new one rather than letting the
  old number vanish.
- The tester's machine will show a SmartScreen warning on an unsigned installer. This is
  documented, not fixed.

## What this does not decide

Nothing about installer **publication**, a release **tag**, or a GitHub Release asset —
see decision 1; `P5-B` stays `cut` and `0056` governs. Nothing about **Authenticode
signing**, which stays deferred and now has a named user-visible consequence. Nothing
about **Bit9 approval** on the target machine, which the runbook's section 2 owns and
which no artifact on removable media can discharge. Nothing about `DEF-56` or `DEF-20`,
both open and unowned. Nothing about the `api_version` / `installer.iss` / `pyproject.toml`
version drift, still registered and still unfixed. Nothing about **v2**.
