# Block

**`P6-D` — drive the whole v1.0 journey through the **installed** product. Everything this
slice has ever proven, it proved running from source. Phase 6 says a tester must be able to
"install, launch and **drive** the product end to end"; `P6-A` proved it starts, `P6-B`
proved it launches, and nothing has ever driven it.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L4` — `docs/**` only. Touches no `L1` path, no `backend/**`, no `frontend/**`, no `installer/**` |
| Dep | `P6-B` — `[x] done` (which itself deps `P6-A`) |
| Proof | `ev:m2-p6d-installed-journey.txt` |
| Record | **`0057` is owed by this block** — see "It halts by default" below |
| Register | `MILESTONE_2_MASTER_OUTLINE.md` §1.3, from `DEF-45` onward |
| Brief authored | 2026-08-18 (UTC), against `3e52044`, row created by this same session |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked at the
2026-08-18 post-`P6-B` gate and chose author-now/build-later — the **twenty-seventh**
consecutive time that fork has been put and answered the same way. That gate answered
**solo** for the authoring session; the executing session runs its own per-session gate and
inherits nothing.

## What this block is

Phase 6's own exit criterion, quoted from `PROGRESS.md:149`:

> *a tester who cannot use a command line can install, launch and drive the product end to
> end on the target machine*

Three rows are `[x] done` under that heading and **none of them drives it**:

- `P6-A` proved the packaged backend survives import, binds a port, serves `/ui`, and can
  find its prompt template (`DEF-43`).
- `P6-B` proved the shortcut opens a window, shows a token, and answers `401`/`200` on
  `GET /settings` (`DEF-44`).
- `P6-C` is the write-containment pytest — a source-side gate, not an installed one.

I verified this rather than assuming it: `grep -i -E 'ingest|/generate|apply'` over both
`m2-p6a-bundle-executes.txt` and `m2-p6b-launcher.txt` returns **two hits each, and every
one is a filename or a lane-compliance sentence** — no ingest, no generation, no apply, in
either file.

So the installed product has been proven to *start*, twice, and never to *work*. That is the
same shape as `DEF-43` and `DEF-44` one layer up, and both of those were found the same way:
by executing the artefact nobody had executed.

**This block executes the journey. Its deliverable is the drill and its evidence, not a
fix.** See "Findings policy" — the likely outcome is one or more new `DEF-nn`, and that is
success, not failure.

## What it deliberately does NOT prove

Say this in the evidence file, in these terms, so no later reader over-reads the result.

The drill runs against a **real install on the development machine**, not on the target
machine. A development machine has Python, the `claude` CLI, the .NET runtime and a build
toolchain on `PATH`; a customer machine has none of them, and has Bit9 besides. A green run
here therefore proves the *product* works when installed. It does **not** prove the *target
machine* will run it.

That gap is the reason Phase 3 exists: the drill must not merely succeed, it must **measure
which host dependencies the installed product reaches for outside its own folder**. That
measurement is the part that predicts the site visit, and it is worth more than the pass.

## It halts by default and owes decision record `0057`

The journey's fourth step is a real model call. `0044` authorised exactly that — **for
`P4-A` only**. Its own Scope section enumerates `P4-A`'s files and nothing else, so it does
not reach this block, and a session that treats it as blanket authorisation is wrong.

Three of `run-block` §5's safety-critical surfaces are touched the moment a real call happens
**from the frozen executable**, which is a transport nothing has ever exercised:

- **auth/token** — the packaged backend hands the delegated CLI an environment. Under
  `P4-A` that backend was a Python process started from a clone; here it is a PyInstaller
  bundle with a different `sys.path`, a different working directory and a different parent
  process (the WPF launcher, not a shell).
- **Job Object** — `provider.py:356-360` deliberately sets no `CREATE_BREAKAWAY_FROM_JOB` so
  the child dies with the backend. The parent is now `AutomationAI.exe`, not a terminal.
- **the untrusted-content declaration in the system prompt** (`0031` decision 5) — the
  prompt template is now loaded from inside the bundle (`P6-A`'s second `--add-data`). That
  it *resolves* was proven; that what it resolves to is byte-identical to the source
  template was not.

**`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude does not reach any of these.** The
executing session puts the questions below at its gate, transcribes the answers into
`docs/decisions/0057-*.md`, and does not re-ask them later:

- **Q1 — may the drill make a real model call from the installed product, and on whose
  credentials?** Recommended: **yes**, because a journey that stops before generation does
  not test the thing the product exists for, and the installed transport is precisely what
  is unproven. The cost is one real call, the same order as `P4-A`'s.
- **Q2 — what is the credential route on the installed machine?** This is the runbook's open
  finding and it lands here first. `credentials.py:328` is a `__main__` module and
  `build_backend.py:31` freezes exactly one entry point (`backend/app/main.py`), so **an
  installed copy cannot store a key**. Three routes exist and the drill must record which one
  it used: (a) the gateway accepts unauthenticated localhost calls and
  `AUTOMATIONAI_LLM_CREDENTIAL` stays unset — cheapest, and the runbook §5.0 recommendation;
  (b) a DPAPI entry already written on this machine by an earlier source-side session, which
  the installed backend then reads — **note this is a development-machine artefact and does
  not exist on a clean target**; (c) environment variable. **Whichever is used, say so, and
  say what a clean machine would have had instead.**
- **Q3 — if the drill cannot reach a model at all, does the block still close?** Recommended:
  **yes** — with the generation leg recorded as `BLOCKED: <reason>` and a `DEF-nn` raised.
  Nine-tenths of the journey and the whole dependency measurement still land, and a blocked
  leg honestly recorded is worth more than a drill deferred indefinitely.

## `OBSERVED:` is conferred, narrowly, and its artifacts are enumerated here

`run-block` §6 requires the designation to come from the plan and never from the executing
session. **It is conferred**, on the same grounds `0044` recorded for `P4-A`: no test in this
repository can prove what a page does at runtime, there is no JS runner (`0018` constraint
3), and the browser tooling in this environment **cannot export a screenshot**.

It is conferred **only** for what a human reads on the page. Every claim about what the
*backend* did must come from a machine-written artifact, and §6 requires those enumerated by
filename here, each to be recorded with its SHA-256 in the evidence file:

| Artifact | What it backs |
|---|---|
| `docs/verification/evidence/m2-p6d-installed-journey.txt` | the assembled transcript |
| `docs/verification/evidence/p6d-backend.txt` | the installed backend's own log — every request the page caused |
| `docs/verification/evidence/p6d-readback.txt` | job-store readback: ingest job state, node counts, the applied write |
| `docs/verification/evidence/p6d-sent.txt` | the exact prompt sent to the model, and the response received |
| `docs/verification/evidence/p6d-deps.txt` | Phase 3's host-dependency measurement |

An `OBSERVED:` line with no corresponding backend-log line is non-conforming. Prefer the log
line and drop the `OBSERVED:`.

## Facts verified at authoring (2026-08-18, at `3e52044`)

Re-derive every one of these in Phase 0. **Do not cite this brief as evidence for any of
them.**

1. `installer.iss:21-22` lays down two trees: the WPF publish output into `{app}`, and
   `backend/dist/AutomationAIBackend/*` into `{app}\backend`, both `recursesubdirs`.
   `installer.iss:26` creates exactly one shortcut, to `{app}\AutomationAI.exe`.
   `PrivilegesRequired=lowest` (`:16`), so `{app}` resolves under the user profile.
2. **Ingest is containment-gated.** `project_walk.py:42` reads `AUTOMATIONAI_PROJECTS_DIR`;
   `ingest.py:43` takes `project_path` **relative to it**, rejecting absolute paths and `..`.
   The directory must resolve **inside the backend process's working directory**. For an
   installed backend that working directory is `{app}\backend`, so **the project must be
   copied inside the install folder before ingest will accept it** (`0027` decision 7). This
   is a recorded v1.0 limitation, not a defect to fix here — but it is a step the drill must
   perform and the runbook must state.
3. **The delegated CLI is resolved by name on `PATH`.** `provider.py:73`
   `CLI_EXECUTABLE_NAME = "claude"`, `provider.py:339` `shutil.which(...)`. This is `DEF-38`'s
   unbuilt seam 3 — the fallback used as the only step — and it is the single most likely
   thing to fail on a clean machine. **Measure it in Phase 3; do not fix it here.**
4. **`supports_json_mode` defaults `False`** (`provider.py:135`) and `generate.py` never sets
   it, so `response_format` is never sent and structured output goes through
   prompt-plus-validate-and-retry (`0055` decision 5). If generation misbehaves, this is the
   first suspect — **record the observation, do not change the default.**
5. `testdata/project/PlantLine` holds **32 `.TcPOU`** files plus `.TcDUT`/`.TcGVL`
   containers. It is the corpus `P4-A` drove and the natural one here.
6. The board is `PASS` at 59 rows with `NEXT: none actionable` before this row is added;
   HEAD is `3e52044`, one commit ahead of `origin/main` (`f2bdbc2`) — the `P6-B` CI verdict,
   left deliberately unpushed per RC-4. **Your close will carry it out.** That is expected;
   do not treat it as drift.

## The work, in order

### Phase 0 — re-derive preconditions

1. `git status -sb`, `git log --oneline -3`, `git ls-remote origin refs/heads/main`.
2. `powershell.exe -ExecutionPolicy Bypass -File ./scripts/board.ps1 -Check` — note the
   forward slashes; **bash eats the backslashes in `.\scripts\...` and the script silently
   never runs while the wrapper still reports success.**
3. Re-derive facts 1-5 with your own commands, recording exit codes for any absence claim.
4. Confirm a build of the current tree exists, or build it. The installer is compiled by the
   same scripts CI runs; do not invent a new build path.

### Phase 1 — install the product as a user would

Run the compiled installer, or assemble `{app}` exactly as `installer.iss:21-22` lays it
down. **Do not run the backend from the repository.** The whole point is that the paths,
the working directory and the parent process differ.

Record the install location and the full file tree. State plainly which of the two — a real
`ISCC`-compiled setup or a hand-assembled layout — you used, because they are not the same
claim.

### Phase 2 — drive the journey end to end

Launch from **the shortcut**, not from a command line. Then, through the page the launcher
opens:

1. **Ingest** `PlantLine`, having first copied it inside the install folder per fact 2.
   Record the job reaching a terminal state from the job store, not from the page.
2. **Browse** the graph and click a POU. Record the resulting `/graph/query` and
   `/graph/subgraph` requests from the backend log — those *are* the click, and they are
   machine-written where a screenshot is not.
3. **Land on the true line** in the original `.TcPOU`. Compare the line the product reports
   against the file on disk.
4. **Type a change request in English** and let the backend assemble context and call the
   model, subject to `0057` Q1/Q2. Capture the prompt sent and the response.
5. **Review the diff**, then **Apply**.
6. **Prove the write is surgical** — one hunk, every `Id="{...}"` byte-identical before and
   after, on the installed copy of the file. `git diff --no-index --numstat` against a
   pre-drill copy is the measurement `P4-A` used; reuse it.

### Phase 3 — measure what the installed product reaches for

This is the phase that predicts the site visit, and it is the one most likely to be skipped.

Record, for the running installed backend:

- **Every executable it invoked outside `{app}`** — above all whether `shutil.which("claude")`
  resolved, and to what path. If it resolved to something under a developer tool directory,
  **say so explicitly**: that path does not exist on a clean machine.
- **Whether a credential was read, and from where** — DPAPI store, environment, or not at
  all (`0057` Q2).
- **Every filesystem path it touched outside `{app}`.**
- **Whether the .NET runtime was self-contained or framework-dependent** — i.e. whether the
  publish output carries its own runtime or expects one installed.

Write this to `p6d-deps.txt`. Each line is a fact about what a target machine must provide.

### Phase 4 — register, correct the runbook, and close

1. **Register every finding** as `DEF-45` onward in `MILESTONE_2_MASTER_OUTLINE.md` §1.3,
   whether or not it is fixed here. A finding left only in the evidence file does not survive
   the session boundary.
2. **Correct `docs/runbooks/target-machine-setup.md`** wherever the drill contradicts it.
   The runbook was written from reasoning; this block is the first time any of it is tested.
   That is a `docs/**` write and inside this block's lane.
3. Write `0057` with the Q1-Q3 answers as given at the gate.
4. Preflight, assert the staged set by derivation, then `close-block.ps1 -BlockId P6-D`.
   Mode is **PUSH**; run `-WhatIf` first and read the mode line. RC-2/RC-3/RC-4 are
   implemented by that script — **do not hand-roll any of them.**

## Findings policy — what this block may and may not fix

The drill will probably find something. That is the point, and the discipline is what keeps
the finding from becoming three sessions of improvised repair.

**Always:** register it as `DEF-nn` with cause, why no gate saw it, and what a fix would
touch.

**Fix in-block only if** the fix is confined to this block's lane — `docs/**` — which in
practice means the runbook and the registers. Anything else is a new row.

**Halt, per `run-block` §7,** and do not fix, if the finding lands in:

- `backend/app/graph/**` or `routes/ingest.py` — lane `L1`, strictly serial;
- `frontend/**` — **frozen again**; `0055` decision 2's exception was scoped to `P6-B` and is
  spent;
- `installer/**` or `.github/workflows/**` — a packaging or CI change is its own row, and
  `P6-A` is the precedent for how much one costs;
- any frozen HTTP envelope, `contracts/openapi.json`, or `contracts/schemas/**`;
- any `run-block` §5 safety-critical surface.

A halt here is a **successful** outcome for this block: the journey was driven, the defect
was found and registered, and nothing was guessed into a frozen surface.

## Anti-patterns

- **Do not run the backend from the repository** and call it an installed run. The working
  directory is load-bearing (fact 2), and this is the single easiest way to produce a green
  drill that proves nothing.
- **Do not "fix" `PATH` for the drill.** If `claude` resolves only because this machine is a
  development machine, that **is** the finding. Record it; do not paper over it.
- **Do not set `supports_json_mode`** to make generation behave. Fact 4 — record, do not
  change.
- **Do not fabricate a result.** If a leg cannot run, write `BLOCKED: <reason>`. A captured
  failure is acceptable; a fabricated pass is not.
- **Do not claim a screenshot.** The tooling cannot export one. Drive the page anyway and
  back every claim with the backend log and the job-store readback.
- **`$?` after a pipeline reports the last stage**, so `... | tail` then `$?` reports the
  tail. Measure exit codes on their own command.
- **`curl` in PowerShell 5.1 is `Invoke-WebRequest`.** Use `curl.exe` when you mean curl.
- **A `RESULT` line must restate output its own command produced at its own moment.** A live
  check re-run at assembly time answers about the wrong moment. Verify the assembled file
  structurally, and **regenerate rather than patch**.

## What is deliberately NOT owed here

- **The version drift** (`API_VERSION = "1.0.0"` vs `0.1.0` in `installer.iss:2` and
  `backend/pyproject.toml:7`) and **the `/settings` stub** (`settings.py:17` echoes its input
  and stores nothing). Both are named in `0055`/`0056` as undecided and both want their own
  rows.
- **`DEF-38`'s seam 3** — `resolve_external_binary()`. Phase 3 **measures** the consequence;
  building the seam is not this block's work and `0048` leaves its version to a later call.
- **`DEF-17b`** and **`DEF-37`**. Untouched.
- **A `supports_json_mode` toggle.** `0055` decision 5 makes it in-flight eligible but
  unowned; it is a candidate row, not a fold-in.
- **Anything on the target machine.** No Bit9, no site visit, no clean-machine claim. This
  block's whole contribution to that trip is Phase 3's measurement and the runbook
  corrections in Phase 4.
