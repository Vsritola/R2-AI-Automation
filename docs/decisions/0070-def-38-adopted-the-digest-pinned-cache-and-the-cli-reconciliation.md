# 0070 — DEF-38's fix is adopted as row `P9-A`; seam 3's cache step is digest-pinned; the CLI reconciliation

- **Block:** brief-authoring session, 2026-08-20 (no block open — the board stood at
  63 done / 15 cut / 0 todo when the gate was put). Creates row `P9-A` on `0033`
  decision 3's precedent, a row created into the board by record.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md` §11.2 routes a PLAN brief to the planned
  block's lane; `P9-A` is lane `L4` (Sonnet). Opus authoring a Sonnet-lane brief exceeds
  the routing minimum, which is the safe direction; noted as a deviation, not hidden.
- **Supersedes / amends:** **amends `0029` decision 3's mechanism sentence** (decision 3
  below) while preserving its safety property — that record is marked SAFETY-CRITICAL,
  which is exactly why the amendment happens here and not in flight (`0020` Decision 6,
  `run-block` §5). Nothing else frozen moves. `0048` decision 3 deferred "the version
  the fix lands in" to a later operator call; this record is that call.
- **Related:** `0017` seams 3, 4, 14 (the promise being kept); `DEF-38`
  (`MILESTONE_2_MASTER_OUTLINE.md` §1.3); `BLUEPRINT_V2_5.md:151` and §17 seam-table
  rows 3–4 (the honest deferral this row discharges); `0069:287` (the completeness
  argument); `0066`/`0068` decision-9-style standing-obligation lists.

## Context

Every row on the board is resolved and `run-block` §1.1 has no input. The operator was
asked, in plain language with options and a recommendation, what the project does next.
The answer: **close the promised gap** — build the two of `0017`'s fifteen migration
seams that were promised as binding on v1.0 and never built, `resolve_external_binary`
(seam 3) and `ensure_asset` (seam 4), registered as `DEF-38` and named in eleven decision
records, with `0069:287` calling it *"still the strongest single argument against calling
v1.0 complete."*

Re-derived at the gate, against `940f222`:

1. `grep -rn` for `resolve_external_binary` and `ensure_asset` over `backend/ scripts/
   installer/` (tracked, non-doc) still returns **zero code occurrences** — every hit is
   prose. DEF-38's measurement at `be5258c` holds.
2. The one live subprocess'd tool is the delegated Claude Code CLI:
   `backend/app/llm/provider.py:339` resolves it with `shutil.which(CLI_EXECUTABLE_NAME)`,
   citing `0029` decision 3 — *"Resolved by **name on PATH** (`shutil.which`) and never
   from caller input, request payload, or ingested project content."* That record is
   **SAFETY-CRITICAL** on its face.
3. Seam 3's promised v1.0 order — bundled `bin\` → data-root cache → PATH — therefore
   **touches** `0029` decision 3: the data root (`resolve_data_dir()`,
   `backend/app/jobs.py:18`) is writable by design, and a resolution step that prefers a
   writable directory over PATH changes the trust posture of the one binary the product
   runs. The two records had never been read against each other; reconciling them is this
   record's job, not an executing session's.
4. v1.0 downloads nothing at runtime (seam 14; `BLUEPRINT_V2_5.md:311` says so and calls
   building `ensure_asset` *before* the first download exists the cheap order).
5. `httpx==0.26.0` is runtime-tier (`backend/requirements-runtime.txt:11`).

## The gate — questions and answers, 2026-08-20, against `940f222`

1. **What does the project do next?** Options: adopt DEF-38's fix (recommended), gate the
   unwatched `scripts/**`, declare v1.0 complete, or rest. — *"Close the promised gap."*
2. **Author-then-execute, or one session?** — *"Write brief now, run it fresh"* — the
   `run-block` §1.3 fork, chosen again as at every prior putting.
3. **How much does the app trust its own writable folder when picking a program to run
   (seam 3, step 2)?** Options: digest fingerprint required (recommended), take `0017`'s
   one-line wording literally (any right-named file wins), or a per-tool CLI exemption. —
   *"Fingerprint check."*

## Decision 1 — row `P9-A` is created; DEF-38's fix lands in the v1.0 slice

Lane `L4`, `dep:-`, `spec:docs/plans/v1-slice/P9-A.md`, evidence
`m2-p9a-external-binary-seams.txt`. The row builds both seam functions in one new module,
`backend/app/external_assets.py`, wires the single live call site through seam 3, and
pins every behaviour named below with tests. Scope boundary, stated so it is not
rediscovered: the seams bind **product runtime code**. Build-time scripts
(`installer/build_backend.py`, `installer/verify_bundle.py`) subprocess build tools and
are not "subprocess'd tools" in the seam's sense; they are out of scope.

## Decision 2 — seam 3's data-root-cache step is digest-pinned (the fingerprint ruling)

`resolve_external_binary(name)` keeps `0017`'s three-step order, with step 2 sharpened:

- **Step 1, bundled:** `<install_root>/bin/` — the read-only, hash-manifested install
  payload. Present only when running frozen; in a dev checkout the step misses by
  absence.
- **Step 2, data-root cache:** a candidate under `resolve_data_dir()/bin/` is accepted
  **only if** `name` has an entry in a code-pinned table (`PINNED_ASSETS`) **and** the
  file's SHA-256, computed at resolve time, matches that entry. A file merely bearing
  the right name is ignored. Re-verification at resolve time — not trust in a
  write-time check — is deliberate: the data root is writable, so a swap after
  `ensure_asset` ran must not win.
- **Step 3, PATH:** `shutil.which(name)`, unchanged semantics.

This is a **sharpening of `0017`, not a contradiction**: seam 4 already requires a
pinned digest for anything downloaded, so the cache's legitimate contents are
digest-known by construction; step 2 merely refuses to resolve what seam 4 would have
refused to write. The literal reading (any right-named file wins) was put to the
operator and declined because it is a downgrade from today's posture: anything able to
write `%LOCALAPPDATA%` could plant a binary the app would prefer over the user's real
one. The per-tool CLI exemption was declined as a special case in safety code that the
digest rule makes unnecessary.

**`PINNED_ASSETS` ships empty in v1.0** and lives in code, not in writable state.
Adding an entry is a change to what the product will execute and **takes a decision
record** — it is not §6.4 in-flight latitude.

## Decision 3 — the CLI reconciliation: `0029` decision 3's mechanism sentence is amended, its property preserved

`resolve_cli_executable()` (`provider.py:338`) routes through
`resolve_external_binary(CLI_EXECUTABLE_NAME)`. For the CLI both earlier steps are
**provably vacuous**: the product never bundles the CLI (its being separately installed
and separately authenticated is the substance of `0029` decision 3) and
`CLI_EXECUTABLE_NAME` **must never appear in `PINNED_ASSETS`** — a test pins that
absence. So the CLI still resolves from PATH in practice, today and until a record says
otherwise.

The amendment, stated exactly: `0029` decision 3's sentence *"resolved by name on PATH
(`shutil.which`)"* becomes *"resolved through seam 3's `resolve_external_binary`, whose
inputs are code constants only."* The safety property that made the original sentence
SAFETY-CRITICAL — **resolution is never influenced by caller input, request payload, or
ingested project content** — is unchanged and restated here as binding on the new
function: every input to the resolution (the name, the pinned table, the search order)
is a compile-time constant. `provider.py`'s docstring is rewritten to cite `0029` **and**
this record. The subprocess execution constraints in `_run_cli` (`provider.py:350`
onward) are untouched — this record amends where the binary is *found*, nothing about
how it is *run*.

## Decision 4 — `ensure_asset` is built in full now, with no live caller

Shape per seam 4, settled here so the executing session decides nothing in flight:
bundled branch first (digest-verified even though the payload is manifest-checked —
cheap, and makes the function's promise unconditional); cache branch (digest match →
return; mismatch → treat as absent, never return a mismatched file); download branch
(via the runtime-pinned `httpx`, to a temp path under the data root, digest verified
**before** an atomic `os.replace` into place, error and remove on mismatch); no URL and
nothing found → error. Writes land only under `resolve_data_dir()` (seam 4's letter).
Downloads remain optional, opt-in, and skippable by pre-placing the asset (seam 14) —
the function only acts when a feature calls it, and in v1.0 nothing does.
`BLUEPRINT_V2_5.md:311` names why it is built anyway: it is the required shape for the
first asset, and building it after the first download exists is the expensive order.

## Decision 5 — `P9-A`'s closing commit updates the blueprint's two falsified lines

`BLUEPRINT_V2_5.md` is read-only under `CLAUDE.md`, and later records govern where they
disagree; this record is the later record. In the same commit that lands the fix,
`P9-A` updates: §17 seam-table rows 3 and 4 (`:310`–`:311`, **NOT IMPLEMENTED** → built,
citing this record and the commit), and `:151`'s `[v1.0: deferred]` paragraph, which
says *"neither function exists"* and must stop saying so the moment it is false. No
other blueprint line moves. Leaving them false would manufacture the exact drift this
repository documents elsewhere as a defect.

## Decision 6 — the split

The brief was authored in this session and **executes in a fresh session** — the
`run-block` §1.3 fork, chosen by the operator at this gate as at every prior one. This
session commits the record, the brief, the row, and the register update **locally, with
no push**: the commit rides out with `P9-A`'s close exactly as `940f222` does, per the
designed `ahead N` resting state (`0050`; RC-4).
