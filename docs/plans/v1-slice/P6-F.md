# Block

**`P6-F` — close `DEF-46`: the installer ships the backend twice and the correct copy
wins only because of the order two lines appear in `installer.iss`.** Make the ordering
stop being load-bearing, and add the check that would have caught it.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 6 |
| Lane | `L4` — infra. Touches `installer/**` and CI's installer job. No product code |
| Dep | `-` — **independent of `P6-E`; either may run first** |
| Proof | `ev:m2-p6f-installer-duplicate.txt` |
| Defect | `DEF-46`, `MILESTONE_2_MASTER_OUTLINE.md` §1.3 |
| Record | `0058` decision 8 — created this row |
| Brief authored | 2026-08-18 (UTC), against `8f3afe1`, in a planning session with no block executing |

**Execution is owed to a fresh session** per `run-block` §1.3.

## What this block is

`frontend/AutomationAI/bin/Release/net8.0-windows/win-x64/publish/` contains its own
`backend/` tree of 164 files. The csproj does not ask for it — `P6-D` read the full file
and found no `Content`, `None`, or copy target mentioning `backend` — and `dotnet publish`
does not clean its output directory, so a hand-copied bundle from an earlier session
persisted there.

`installer.iss:21` installs `publish\*` into `{app}` with `recursesubdirs`, landing that
**stale** copy at `{app}\backend`. `installer.iss:22` then installs the **current** bundle
over it. Measured at `P6-D`: the Inno log reported 797 files installed, of which exactly
164 hit *"Dest file exists"*, every one under `{app}\backend\`, and the stale copy's
`AutomationAIBackend.exe` was timestamped 07:08:31 against the real bundle's 07:50.

**The install is correct** — SHA-256 of the installed exe equalled `backend/dist`'s and
differed from the publish copy's. It is correct *by ordering*, and nothing asserts that
ordering.

**Second consequence, and the one with teeth.** CI's manifest step runs
`generate_manifest.py frontend=<publish> backend=backend/dist/AutomationAIBackend`
(`.github/workflows/*.yml:169`). Locally that hashed 632 files under the `frontend` label,
164 of them duplicating backend — so a locally generated `manifest.json` does not describe
the same payload CI would produce from a fresh checkout. The manifest is the artefact IT
whitelists by hash. It should not depend on which machine ran the build.

## The thing that makes this block interesting

**`DEF-46` is invisible to CI by construction.** CI runs on a clean runner where the
leftover cannot exist. So a check added to CI will pass in CI *whether or not it works* —
precisely the pass-either-way shape that produced `DEF-43`, `DEF-44` and `DEF-45`.

Therefore this block's central obligation is **red-first**, the same discipline `P6-C`
applied to write containment: the check must be **observed failing** against a genuinely
contaminated tree before it is trusted.

At this brief's authoring the contaminated publish tree **exists on this machine** — it is
what `P6-D` measured. Prefer it. If a later session has cleaned it, synthesise the
contamination in a throwaway copy of the publish directory and **say in the evidence file
which of the two was used**. A check that has never been seen to fail is a check nobody
has proven works.

## What ships

1. **`installer.iss:21` gains `Excludes: "backend\*"`.** The publish tree stops
   contributing anything to `{app}\backend`, so `{app}\backend` comes only from line 22
   and the ordering is no longer load-bearing. This is the fix; the rest is the guard.
2. **A check that fails the build when the publish tree contains a `backend/`
   directory** — a small script under `installer/`, sibling to `verify_bundle.py`, with an
   actionable failure message naming the exact directory to delete. Wired into CI's
   installer job **before** ISCC and before the manifest step, and runnable locally on its
   own.
3. **A cross-label overlap assertion**, so the manifest cannot silently describe the same
   file twice under two labels. Natural home is the same check script, or
   `generate_manifest.py` itself — choosing between them is reversible and adds no public
   contract, so §6.4 covers it; name the test that pins it and record it.
4. `DEF-46` closed in the register.

**`generate_manifest.py` must not simply filter `backend/` out of the `frontend` label.**
That makes the symptom disappear while the contaminated tree still feeds ISCC, and it
would have hidden this defect rather than found it. The build fails; it does not tidy up.

## Facts verified at authoring (2026-08-18, at `8f3afe1`)

Re-derive every one of these in Phase 0. **Do not cite this brief as evidence for any of
them.**

1. `installer.iss` `[Files]` is exactly two lines: `:21` publish tree into `{app}`, `:22`
   `..\backend\dist\AutomationAIBackend\*` into `{app}\backend`, both `ignoreversion
   recursesubdirs`. No `Excludes` on either.
2. `build_backend.py` **already** cleans its own output — `clean_previous_build()`
   (`:94-97`) `rmtree`s `backend/dist` and `backend/build` so each build starts known.
   **Nothing performs the equivalent for the publish tree**, and that asymmetry is the
   whole defect. The fix belongs on the publish/ISCC side, not in `build_backend.py`.
3. CI's installer job order: `build_backend.py` (`:131`), `verify_bundle.py` (`:147`),
   `dotnet publish` (`:153`), ISCC (`:158-166`), `generate_manifest.py` (`:169`). The new
   check goes after publish and before ISCC.
4. `generate_manifest.py` takes `label=path` targets and writes a merged manifest keyed by
   label (`:39-60`). It has no notion of two labels covering the same bytes.
5. `verify_bundle.py` is the precedent for adding an installer check to CI — `P6-A` added
   it there under `0055` decision 6, because no local gate covers `installer/**` and the
   watched run is the only proof. Preflight's nine gates never read `installer/**`.
6. Neither `installer/Output/` nor the publish tree is tracked (`.gitignore:29`, `:53`).
   Confirm with `git check-ignore -v` before making any claim about a clean tree —
   `git status --porcelain` proves nothing about a gitignored path.

## Phases

**Phase 0 — re-derive.** Every fact above. Establish whether the contaminated publish tree
still exists on this machine, and record the answer either way — it decides Phase 2.

**Phase 1 — the fix.** Item 1. Prove `{app}\backend` is now sourced only from line 22.

**Phase 2 — red-first.** Run the new check against a contaminated tree and **observe it
fail.** Real tree if it survives; synthesised copy if not; say which. Only then wire it in.

**Phase 3 — green.** Clean the publish tree, re-run, observe pass. Regenerate
`manifest.json` and show the `frontend` label's file count drop by the duplicated 164 and
the overlap assertion pass.

**Phase 4 — CI.** Item 2's wiring and item 3. The push's `gh run watch` is the proof the
job still passes; `close-block.ps1` owns that per RC-2.

**Phase 5 — records.** `DEF-46` closed, evidence assembled.

**Close.** Preflight, then `scripts/close-block.ps1 -BlockId P6-F`. Run `-WhatIf` first
and read the mode line.

## Exit criteria

1. `installer.iss` cannot land a stale backend at `{app}\backend` regardless of `[Files]`
   ordering.
2. The check has been **observed red** against a contaminated tree and green against a
   clean one, both in the evidence file with the commands that produced them.
3. `manifest.json`'s `frontend` label no longer includes backend files, and a label
   overlap fails the build.
4. CI's installer job passes with the check wired in — one blocking `gh run watch`.
5. Preflight exits 0. No product code changed.

## Out of scope — named and left

- **`DEF-45`** — that is `P6-E`. **`DEF-47`** — registered and deliberately unowned
  (`0058` decision 8).
- **The version drift.** `installer.iss:2` says `0.1.0` and `API_VERSION` says `1.0.0`.
  This block edits `installer.iss` and will be tempted. **Do not.** It is unowned, it is
  named in `0058`'s *What this record does not decide*, and a version change touches the
  installed product's identity.
- **Signing, and anything else in `installer/**` that is not this defect.**
- **Making preflight read `installer/**`.** `P6-A` already decided CI is where installer
  checks live; re-litigating that is a record, not a block.

## Halt conditions

- The `Excludes` approach does not do what fact 1 predicts — that is a
  plan-versus-reality contradiction about Inno's own semantics and is worth knowing.
- The check cannot be made to fail against a contaminated tree. A check that will not go
  red is not a check, and shipping it would repeat the exact failure `DEF-46` is an
  instance of.
- Any change appears necessary outside `installer/**`, `.github/workflows/**` and
  `docs/**`.
