# Block

**`P7R-B` — a concise guide to installing the product, checking it works, and using it.**
Requested by the operator on 2026-08-18 at the post-`P7-A` gate. The repository can prove
in forensic detail that every gate ran, and cannot tell a new person how to install the
thing and drive it once. This block writes that page, and corrects the two places
`README.md` is now materially false.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 7 |
| Lane | `L4` — documentation. **No file under `backend/`, `frontend/`, `contracts/` or `installer/` changes** |
| Dep | `P7-A` — export is the last step of the journey this guide describes, and the step no user-facing document mentions |
| Proof | `ev:m2-p7r-b-getting-started.txt` — **the row ships `proof:-`; set the pointer by hand before the close** (`close-block.ps1:79-87`, `DEF-25`'s shape by filename) |
| Record | `0060` — created this row; decision 8 separates it from `P7R-A` |

## What this block is

Three user-facing documents exist and none of them answers "I have this repository, or this
installer — what do I do?"

- `README.md` (146 lines) — what the product is, what it deliberately is not, and a
  from-source run recipe. **Two of its statements are now false** (below).
- `docs/runbooks/target-machine-setup.md` (334 lines) — a *deployment* runbook for taking
  the product to a locked-down target machine: approval, environment variables, the data
  directory, the API key, a first-run verification. Correct and thorough, and far too heavy
  to be the first thing anyone reads.
- `START_HERE.md` — for someone working **on** the repository, not using the product.

The gap is a short, task-ordered page for the person who just wants it running: install,
prove it works, use it end to end. **It must not restate the runbook** — `CLAUDE.md`'s
standing rule against duplicating `START_HERE.md` and `CLAUDE.md` is the same principle, and
a second copy of the environment-variable table will drift from the first within one block.

## What ships

**1. `docs/getting-started.md`** — new file, the block's main deliverable. Placement and
name decided at authoring (reversible, no public contract, named per
`V1_SLICE_MASTER_PLAN.md` §6.4): `docs/` uses lowercase-kebab filenames
(`dev-environment.md`, `runbooks/target-machine-setup.md`), and the root is reserved for
the eight governance documents already there.

Sections, in this order, because it is the order a person actually needs them:

1. **What you need.** Windows; and then either the installer, or Python 3.11 plus this
   repository. Say which route suits which reader in one sentence each.
2. **Install.** Two routes, both real:
   - **The installed product** — Phase 6 shipped it. The WPF shell is a *launcher*
     (`0055`): it starts the backend, mints the session token and opens the page. Name the
     shortcut, and name where it lands (`%LOCALAPPDATA%\AutomationAI\app-v<version>`).
   - **From source** — the recipe already in `README.md`, which was executed twice and
     filed as `P4-C2` evidence. Reuse it; do not reinvent it.
3. **Check it works.** A short end-to-end verification a reader can do in a few minutes:
   the backend's one-line JSON handshake, the page at `/ui` (**no trailing slash** —
   `/ui/` returns 404), pasting the token, ingesting the committed `testdata` corpus, and
   seeing the graph. For someone working on the repository, add the one-line preflight
   command and say plainly what it covers.
4. **Use it.** The journey, end to end and in order: add a project → ingest → browse the
   tree or the diagram → select what to change → describe the change → read the diff →
   confirm the apply → **export the changed project back out**. The export step is the one
   no existing document mentions at all.
5. **Where your files actually are.** The workspace the product owns
   (`%LOCALAPPDATA%\AutomationAI\workspace\projects\<name>`, `0058` decision 3), why the
   product works on its own copy, the dated backups an apply and an export each write, and
   how to get a changed project back to the folder TwinCAT opens.
6. **What leaves your machine.** Short, plain and unsoftened — see Halt conditions.
7. **What it deliberately does not do**, as a pointer to `README.md`'s table rather than a
   second copy of it, plus links onward to the runbook, `README.md` and `docs/decisions/`.

**Concise means concise.** Target roughly 120–180 lines. If it is heading for 300 it has
become a second runbook and the scope is wrong.

**2. `README.md` — three corrections, each verified at authoring.**

- **The installer row is false.** It reads *"**A packaged installer** | `DEF-17b` / block
  `W6-B` deferred. You run it from source"* in the *What v1.0 does not do* table. Phase 6
  built and shipped one (`P6-A`…`P6-F`, record `0055`); `installer/Output` exists and the
  product is installed on the authoring machine at `%LOCALAPPDATA%\AutomationAI\app-v0.1.0`.
  What actually left the slice is **publication** — uploading the installer as a release
  artifact — by `0056`, which cut `P5-B`. Correct the row to say that precisely. Do not
  simply delete it: `DEF-17b` is still open and the distinction between *built* and
  *published* is the whole content of `0056`.
- **The capability list stops before Phase 6.** *What v1.0 does* describes ingest through
  apply and never mentions that the installed product owns a projects workspace (`0058`,
  `P6-E`) or that a changed project can be exported back out (`0059`, `P7-A`). **`export`
  appears zero times in `README.md` and zero times in the runbook** — verified by count at
  authoring. Add the two capabilities in the list's existing register.
- **The version drift gets its sentence.** `installer/installer.iss:2` declares
  `MyAppVersion "0.1.0"` and installs to `app-v0.1.0`, while `contracts/openapi.json`'s
  `info.version`, `backend/app/version.py`'s `API_VERSION` and the startup handshake all
  say `1.0.0`, and the tag is `v1.0-slice`. **This is documentation, not a defect**, and
  the reason is already in the code: `version.py`'s docstring states that `API_VERSION`
  *"represents the IPC contract version, not a release/package version."* `0059` recorded
  the same disposition and `0060` restates it. One clear sentence — in the guide where a
  reader meets `app-v0.1.0`, and in `README.md` if it fits naturally. **Change no version
  number anywhere.**

**3. The runbook gains a pointer, not a rewrite.** One line near its top saying that
`docs/getting-started.md` is the short path and this file is the target-machine deployment
procedure. Nothing else in it changes.

## Run what you publish

`P4-C2` set this bar and it holds here: the executing session **runs the commands the guide
publishes** and captures the transcript into the evidence file. A getting-started guide
that was never followed is exactly the artifact this repository exists to distrust.

At minimum, actually execute: the from-source launch, the handshake line, `/ui` reachable
and `/ui/` returning 404, an ingest of `testdata`, and the preflight command. Where a step
genuinely cannot be run in-session, write `BLOCKED: <reason>` rather than describing it as
though it ran.

## `OBSERVED:` — conferred narrowly, for launcher and page behaviour only

Conferred by this brief per `run-block` §6, and **only** for what can be seen and not
exported: the launcher window's own behaviour and the page's rendered state. Everything
else here — file listings, HTTP status codes, exit codes, JSON handshake lines, ingest
counts — is exportable to a file and **may not** be written as an observation line.

Artifacts, enumerated by filename as `run-block` §6 requires; each is pinned in the
evidence by SHA-256 **taken over the stored blob per `0060` decision 1**, which makes this
block the first to apply that convention:

- `p7rb-handshake.txt` — the backend's one-line JSON handshake, captured verbatim
- `p7rb-ui-probe.txt` — the `/ui` and `/ui/` responses with status codes
- `p7rb-ingest.txt` — the ingest result for the `testdata` corpus
- `p7rb-preflight.txt` — the preflight run the guide tells a contributor to use

Stage the artifacts before digesting them (`0060` decision 1's ordering note); a digest
taken before `git add` records the working-copy number and silently reintroduces the very
defect `0060` was written to close. **Screenshots cannot be exported by the available
tooling** — drive the page anyway, and back every claim with the backend log and a readback
rather than an unbacked observation line.

## Facts verified at authoring (2026-08-18, at `54582c8`)

- `README.md` is 146 lines; `docs/runbooks/target-machine-setup.md` is 334 lines with nine
  numbered sections.
- `export` occurs **0** times in each of them.
- `installer/Output` exists; `%LOCALAPPDATA%\AutomationAI` contains `app-v0.1.0`, `data`,
  `workspace`, `logs`.
- `installer/installer.iss:2` — `#define MyAppVersion "0.1.0"`;
  `contracts/openapi.json` `info.version` — `1.0.0`; `backend/app/version.py:8` —
  `API_VERSION = "1.0.0"`; `git tag --list` — `v1.0-slice`.
- `docs/` filenames are lowercase-kebab throughout.

## Exit criteria

1. `docs/getting-started.md` exists, covers install / verify / use in that order, includes
   the export step, and is within the length target.
2. Every command it publishes was executed this session and appears in the evidence with
   its exit code, or is marked `BLOCKED:` with a reason.
3. `README.md`'s installer row states *built, not published*, and cites `0056`.
4. `README.md` names the workspace and the export capability.
5. The `0.1.0` / `1.0.0` difference is explained in prose, with no version number changed.
6. The runbook carries a pointer to the new guide and is otherwise unmodified.
7. Preflight exits 0; the row is ticked by `close-block.ps1`, not by hand.

## Out of scope — named and left

- **Changing any version number**, in `installer.iss`, `openapi.json`, `version.py` or the
  tag. The disposition is a sentence (`0059`, `0060`).
- **Rewriting the runbook.** One pointer line only.
- **`P7R-A`'s scope** — the digest convention, the two stale line citations, the `U+0008`
  byte. Do not pre-empt them.
- **Environment cleanup.** `p6d-orphaned-project\`, `data.pre-p6d\`, the
  `export-backups\PlantLine-20260818-201018` folder `P7-A`'s drill created, the local
  installer output and the installed product. Named in six consecutive handoffs and still
  in no block's lane; this block does not adopt it. The workspace at
  `%LOCALAPPDATA%\AutomationAI\workspace\projects\PlantLine` is **product state — leave
  it.**
- `DEF-47`, working in place (`0059` decision 6), the `/settings` stub,
  `supports_json_mode`, the five stub ViewModels, the `0003-python-packaging.md` addendum.

## Halt conditions

- **Auth is a `run-block` §5 safety-critical surface.** The guide documents the
  authenticated `AUTOMATIONAI_IPC_TOKEN` path. It may mention `AUTOMATIONAI_DEV_NO_AUTH=1`
  only as the explicit local-development opt-out it is, and **must never present it as the
  normal way to start** — the bar `P4-C2` set. Softening this is a halt, not an editorial
  choice.
- **What leaves the machine must be stated plainly.** `README.md` records, per `0044`
  decision 6, that the shipped default for **Generate** is a *real* model call delegating
  to the Claude Code CLI on the machine. **Verify that this is still true before restating
  it** — do not copy the claim forward — and if it has changed, halt and record the
  contradiction rather than writing whichever version reads better.
- **If a published step does not work, that is a finding, not a wording problem.** Register
  it (`DEF-48` is the next free number, kept free by `0060` decision 7) and halt if it
  touches a §5 surface. Do not adjust the guide until the documented path is one that runs.
- **`frontend/**` is frozen** and this block has no reason to touch it. `0059` decision 8's
  exception was scoped to `P7-A` and is spent.
