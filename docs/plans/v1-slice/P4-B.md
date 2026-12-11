# Block

**`P4-B` — the licence pass: true up `THIRD-PARTY-NOTICES` for everything the LLM layer
and the page added, prove it with an offline licence census of the shipped dependency
closure, and record the delegated-CLI answer so it stops being a question.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 4, line 118 |
| Lane | `L4` (infra: root notices file, `docs/**`) |
| Dep | `P4-A` — `[x] done`, verified in the file at `332d45ca` |
| Proof | `ev:m2-p4b-licence.txt` — **strengthened at authoring** from `file:THIRD-PARTY-NOTICES`, see fact 8 |
| Plan anchor | `V1_SLICE_MASTER_PLAN.md:994` (§13 item 9: *"license pass for anything the LLM layer and the UI added"*) and `:1075` (§14: *"Licence pass; `THIRD-PARTY-NOTICES` \| NOTICES current"*) |
| Brief authored | 2026-08-17 (UTC), against `332d45ca`, row was `spec:-` |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked and
chose author-now/build-later — the **twenty-fourth** consecutive time that fork has been
put and answered the same way. The same gate answered **fully solo** for the authoring
session (twenty-sixth consecutive); the executing session runs its own per-session gate
(helpers, model) and inherits nothing from this one.

## What this block is

`THIRD-PARTY-NOTICES` opens by promising that it is *"reviewed and updated at each
milestone … not deferred to a single final pass"* (`THIRD-PARTY-NOTICES:3-7`). Since the
file was last trued up, the slice added an LLM layer, a served page, and a vendored
graph library. The page's half is already discharged — Cytoscape.js landed as entry 16
at `P3-B2`, with the licence text vendored byte-for-byte and both files pinned by
SHA-256 (fact 2). The LLM layer's half is not:

1. **`httpx==0.26.0` is a direct declared runtime dependency with no notices entry.**
   `backend/requirements-runtime.txt:11` declares it; `git log -S httpx --
   backend/requirements-runtime.txt` resolves to exactly one commit, `e410b39` — *"P2-A:
   the LLM provider layer, both transports, and the DPAPI store"*. It is imported at
   `backend/app/llm/provider.py:34` and drives the OpenAI-compatible transport's
   `AsyncClient` at `:273`. The runtime section of the notices file lists entries 1–7
   (FastAPI, uvicorn, pydantic, pydantic-settings, sqlite-vec, the four tree-sitter
   packages, anyio) and stops. This is the measured gap the row exists to close.
2. **The delegated-CLI question**, answered in this brief (fact 3) and recorded durably
   by the executing session.
3. **The closing claim must be re-proven, not re-asserted.** `THIRD-PARTY-NOTICES:130`
   states *"No other copyleft-licensed component is currently vendored, built, or
   shipped."* That is a claim about the whole shipped closure, and the closure changed.
   The census (Phase 2) is what makes the sentence honest again — with one expected
   amendment (fact 6).

This block edits **no product code, no contract, no test, no dependency file**. It
touches the root `THIRD-PARTY-NOTICES`, `docs/verification/evidence/`, and `PROGRESS.md`
(via `close-block.ps1` only).

## No decision record is owed — and the conditions that would change that

Nothing here touches a frozen HTTP envelope, the graph store, `frontend/**`, or any
`run-block` §5 safety-critical surface. Every edit is to a notices file whose own
opening sentence creates the obligation, and the delegated-CLI answer *follows from* the
already-frozen `0029` decision 3 rather than deciding anything new. §6.4's in-flight
latitude covers all of it; the pin is the census in the evidence file plus the
numbering-continuity assertion (Phase 4).

**Halt anyway, and put it to the operator, if any of these fires:**

- The census finds a **GPL/AGPL/LGPL or any other copyleft licence in the shipped
  closure** beyond the two flags the file already carries (NuSMV, PyInstaller) and the
  one this brief predicts (certifi, fact 6). That contradicts the closing claim and may
  need a product decision, not a paperwork edit.
- Any shipped package's licence is **undeterminable after the four-step extraction**
  (Phase 2). Write `BLOCKED: <package> <what each step returned>` in the evidence and
  halt — a guessed licence in a notices file is exactly the fabricated-pass evidence
  rule forbids.
- The **two closure derivations disagree** (Phase 1). Record both lists and the
  difference; do not hand-pick a winner.

## Facts verified at authoring (2026-08-17, at `332d45ca`)

1. **The lock pins 40 distributions; 39 install on this platform.** Both numbers are
   true: `uvloop==0.22.1` carries `sys_platform != 'win32'` and is marker-excluded on
   Windows. `m2-p4a-rehearsal.txt:85-86` and `:146` recorded *"39 packages"* on both
   rehearsal clones. The evidence must state this reconciliation explicitly so the two
   numbers stop reading as a contradiction.
2. **Cytoscape is done and is verification here, not work.** Entry 16
   (`THIRD-PARTY-NOTICES:97-121`) records licence, source URL, both SHA-256 pins, and
   the three embedded MIT components. `backend/app/ui/vendor/` holds exactly
   `cytoscape.min.js` and `cytoscape-LICENSE.txt`. The `P3-B2` row says in as many
   words: *"`THIRD-PARTY-NOTICES` is updated here, not deferred to `P4-B`."*
3. **The delegated-CLI answer.** `0029` decision 3 (`:117-124`, SAFETY-CRITICAL there
   for reasons that do not recur here): the Anthropic provider *"does **not** speak HTTP
   to `api.anthropic.com`, does not vendor the `anthropic` SDK, and holds no Anthropic
   credential"* — it invokes the separately installed, separately authenticated Claude
   Code CLI as a child process. Nothing Anthropic-owned is vendored, shipped, built, or
   linked by this repository. Under the notices file's own scope sentence (*"what is
   actually shipped or built"*, `:5-7`), **no licence entry is owed for the CLI**. The
   review itself is recorded as a note in the closing block (Phase 3 step 3), on the
   precedent of the RepoWise paragraph (`:131-134`) — the answer must live in the
   artifact, not in a handoff.
4. **The runtime section's scope is the direct declared list.** Its own header says so
   (`:9`: *"per backend/requirements-runtime.txt"*), and the file has never listed a
   transitive — starlette has no entry and never had one; anyio only gained entry 7
   when it became a direct declared dependency (`P2R-B`). Convention preserved in Phase
   3: **direct deps get numbered entries; transitives are census-checked and appear
   only in the Copyleft flags section if they carry a copyleft licence.**
5. **The census can run fully offline.** Preflight builds and asserts a repo-root
   `.venv` (`scripts/preflight.ps1:44-54`) installed `--require-hashes` from the lock
   (`:70`), so every shipped wheel's `dist-info` metadata is already on disk.
   `.venv\Scripts\python.exe` is the interpreter; no network is needed anywhere in this
   block.
6. **certifi is the expected copyleft-flags amendment.** `certifi==2026.7.22` is in the
   shipped closure (via httpx → httpcore/certifi, per the lock's own via-comments) and
   is historically MPL-2.0 — weak, file-level copyleft. **Verify from wheel metadata,
   never from this sentence.** If confirmed, the Copyleft flags section gains a certifi
   line (unmodified use, consumed as an installed dependency; wording in Phase 3 step
   2) and the closing claim stays true as written because it says "no *other*".
7. **Authoring-time prediction of the shipped set** — a cross-check for Phase 1, not an
   answer to copy. 27 packages on win32: annotated-types, anyio, certifi, click,
   colorama, fastapi, h11, httpcore, httptools, httpx, idna, pydantic, pydantic-core,
   pydantic-settings, python-dotenv, pyyaml, sniffio, sqlite-vec, starlette,
   tree-sitter, tree-sitter-c-sharp, tree-sitter-cpp, tree-sitter-sql,
   typing-extensions, uvicorn, watchfiles, websockets. Dev-tier remainder, 12: attrs,
   iniconfig, jsonschema, jsonschema-specifications, mypy, mypy-extensions, packaging,
   pluggy, pytest, referencing, rpds-py, ruff. Plus uvloop, marker-excluded.
   27 + 12 + 1 = 40. If the derivation lands elsewhere, the derivation wins and the
   evidence records the delta.
8. **The row's proof was `Test-Path`-only and is strengthened at authoring.**
   `proof:file:THIRD-PARTY-NOTICES` passes the moment the file exists — and it has
   existed since Milestone 1 — so the row would have passed the board whether or not
   this pass ever happened. Same class of gap as `P1-E` found in its own row
   (`PROGRESS.md:76`); same fix: proof becomes `ev:m2-p4b-licence.txt@<sha>`, written
   by `close-block.ps1`. The row edit lands with this brief.
9. **`docs/verification/evidence/m2-p4b-licence.txt` does not exist** (`Test-Path`
   False at authoring) — no reverse-drift exposure until the executing session creates
   it, in the same session that closes the block.

## The work, in order

### Phase 0 — re-derive preconditions (do not trust this brief's assertions)

`git status -sb` clean; `board.ps1 -Check` PASS; the `P4-B` row and
`THIRD-PARTY-NOTICES` unchanged since `332d45ca` (`git log -1 --format=%h --
THIRD-PARTY-NOTICES` still `45f2be8`-era — re-derive, do not assume); `.venv` present
and preflight-consistent. Restate the goal, stop for the operator's yes, run the
per-session gate (helpers, model). `OBSERVED:` is **not conferred** — nothing here is
hardware- or UI-gated, and a licence pass that needs a hand-written observation has gone
wrong.

### Phase 1 — derive the shipped closure two independent ways

Both in Python (`.venv\Scripts\python.exe`), never through shell pattern-matching (the
PS 5.1 embedded-quote trap, `CLAUDE.md` Platform facts, cost `P1-B` a deleted evidence
file):

- **(a) From the lock.** Parse `backend/requirements.lock` via-comments (each package's
  `# via` block names its dependents). Roots: the 11 names in
  `backend/requirements-runtime.txt` (normalise `uvicorn[standard]` → `uvicorn`;
  lowercase; `-`/`_` folded). Fixpoint: a package ships if it is a root or any of its
  via-parents ships. Evaluate environment markers for win32/CPython 3.11 (this excludes
  uvloop).
- **(b) From the installed venv.** `importlib.metadata` requires-walk from the same 11
  roots, evaluating markers with `packaging.markers` — including `extra == 'standard'`
  for uvicorn's extras (httptools, pyyaml, watchfiles, websockets, colorama,
  python-dotenv hang off that extra; anyio and httpx are roots in their own right).

Assert set equality. Record both sorted lists, both counts, and the symmetric
difference (must be empty — on mismatch, halt per the conditions above).

### Phase 2 — the licence census, offline, machine-written

For **every** distribution in the lock (shipped set at full ceremony; dev remainder as
a one-line-each table — they are "built with", not shipped, and get no entries), record
name, version, and licence, derived in priority order from the wheel's own metadata:

1. `License-Expression` (PEP 639), if present;
2. the `License` field, if non-empty and not `UNKNOWN`;
3. every `License ::` trove classifier;
4. the licence file named in `dist-info` (`License-File` / `licenses/`), first line.

Record **all columns that exist**, not only the winner — a census that shows its
working can be re-read; one that shows conclusions cannot. Every line is
machine-written into the evidence; the only hand-typed content is the header and the
`RESULT` line restating a value already present verbatim.

### Phase 3 — edit `THIRD-PARTY-NOTICES`

1. **Insert the httpx entry** into the runtime section after anyio, as entry 8, with
   the licence string the census produced (expected BSD-3-Clause — but write what the
   metadata says). Usage line: async HTTP client for the LLM layer's OpenAI-compatible
   transport (`backend/app/llm/provider.py`); added at `P2-A`. **Renumber** every later
   entry (old 8–16 become 9–17) — a numbered list with a gap or duplicate is worse than
   a churny diff.
2. **Copyleft flags**: if the census confirms fact 6, add a certifi line modelled on
   the NuSMV one — weak file-level copyleft (MPL-2.0), consumed unmodified as an
   installed transitive of httpx/httpcore, no static linking, no modification; named so
   the closing claim below it stays exact. If the census contradicts fact 6, add
   nothing and record that in the evidence.
3. **The delegated-CLI note**, one short paragraph in the closing block after the
   RepoWise paragraph: the Anthropic provider added at `P2-A` delegates to the
   separately installed Claude Code CLI as a child process (`0029` decision 3); that
   tool is not vendored, not shipped, not built, and not linked by this repository, so
   no notices entry is required for it; reviewed at `P4-B`.
4. **Stale-entry check**: if the census contradicts any *existing* entry's licence
   claim, fix the entry and record the discrepancy — the file's opening sentence makes
   review the obligation, and a wrong entry is worse than a missing one.

### Phase 4 — evidence assembly (`m2-p4b-licence.txt`)

Sections, all piped from real commands (bash appends are the clean route — see the
`bash-redirect-background-avoids-pipe-hang` memory): **A** header; **B** git state;
**C** the httpx provenance capture (`git log -S` output verbatim); **D** Phase 1's two
derivations and the equality assertion; **E** Phase 2's census tables; **F** the
notices diff (`git diff -- THIRD-PARTY-NOTICES`) plus a numbering-continuity assertion
(entry numbers 1..17, strictly consecutive, checked in Python and recorded with its
exit code); **G** `RESULT`. Record the exit code of every command whose *absence* of
output is the claim.

### Phase 5 — close

Commit the evidence first (`close-block.ps1` halts on a dirty tree — memory:
`close-block-needs-clean-tree`), then `close-block.ps1 -BlockId P4-B`: `-WhatIf` first
and read the mode line (expect `LOCAL-ONLY`; it also names the pre-existing-evidence
branch — read it, that is the DEF-25 protection working). Run the real close
**detached** with output redirected (it outruns a 600s foreground timeout), hold the
turn until its completion notification (the Stop guard fires on the mid-transition
state otherwise — memory: `stop-guard-fires-during-detached-close`), then `dotnet
build-server shutdown` from a separate foreground call. Assert the staged set by
derivation before every commit: this block's whole legal diff is
`THIRD-PARTY-NOTICES`, `docs/verification/evidence/m2-p4b-licence.txt`, and
`PROGRESS.md` — halt on anything else, any `*.db`/`-wal`/`-shm`, or anything missing.
Closure report per `run-block` §3.

## Anti-patterns — each has already cost a session somewhere

- **Copying a licence from this brief, from memory, or from a PyPI page.** The wheel
  metadata in `.venv` is the source; this brief's licence names are predictions.
- **Hand-writing a census line.** Machine-written or it is not evidence.
- **Installing anything** — no `pip-licenses`, no new dev tool. `importlib.metadata`
  is stdlib and `packaging` is already in the lock. A licence pass that changes the
  dependency set has failed before it starts.
- **Quoted patterns through PowerShell natives** (`P1-B`'s zero-count census) — Python
  for the census, `Select-String` for any quoted match, per `CLAUDE.md`.
- **Editing anything under `backend/`, `frontend/**`, `contracts/`, or the lock and
  requirements files.** This block's diff is three files (Phase 5).
- **Letting the full suite's stdout into the transcript** — preflight runs inside the
  detached close.
- **`gh issue *`** — there is no issue tracker.

## What is deliberately NOT owed here

- **`P4-D` / `DEF-33`** — its own row, lane L1, its own brief and session.
- **`P4-C`'s documentation sweep and the tag** — blocked on both `P4-B` and `P4-D`.
- **The `W6-B`/`DEF-17b` packaging obligation** — `P3-B2` enlarged it and explicitly
  did not solve it; neither does this block.
- **Re-auditing the frozen frontend/C# entries (9–11, 15) or the build/installer
  tooling (8, 12–14)** — unchanged this slice; the LLM layer and the page are the
  review scope the plan names. One sentence in the evidence stating they are unchanged
  is enough.
- **A deadline env override, retention policy, `/settings`, `/context/preview` wiring**
  — all board candidates, none of them licence work.
