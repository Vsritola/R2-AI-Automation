# Block

**P0-G** — `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §5.3 and §14, Phase 0, row
P0-G. **Lane: L4 (infra). Stage: S3-equivalent** — the `ci.yml` fix is fully specified
below down to step order; ambiguity is a halt, same envelope as P0-F.

Fix DEF-19 (a `dotnet format` PATH race in `.github/workflows/ci.yml`, root-caused to
`setup-dotnet` running after `setup-python`, compounded by `--no-restore` assuming a
restore that isn't guaranteed to have happened yet) and add path-gating so a
Python-only or markdown-only commit does not pay for the C# leg at all. **This block
touches exactly one file's substance** (`.github/workflows/ci.yml`), plus its own
evidence and `PROGRESS.md`.

**No file under `backend/`, `frontend/`, `testdata/` or `.claude/` is touched.**

# Local-only mode governs this block — read before B0

`docs/verification/GITHUB_PAUSED.md` declares `Mode: LOCAL-ONLY`, per
`docs/decisions/0019-local-only-verification.md`. This is a **durable decision**, not
a short pause: GitHub Actions storage is structurally full for this project's
duration. Consequences for this block, decided in `0019` so this session doesn't
re-litigate them:

- **This block closes for real.** Unlike P0-F (authored under the old "brief pause"
  assumption, so it deliberately stayed `wip`), P0-G ticks `done` this session, on
  local proof. There is no "owed to a post-resume session" pattern here for the fix
  itself.
- **What *does* stay a standing, non-blocking obligation:** the empirical "≥2
  consecutive green GitHub Actions runs" confirmation `V1_SLICE_MASTER_PLAN.md` §5.3
  originally required, and clearing the OPEN `W5-D2 push 1` ledger entry
  (`docs/verification/PENDING_CI_RECORDS.md`). Both require a live push, which this
  block does not do. Both are recorded as still-open in `PROGRESS.md`, revisited only
  if/when cloud pushes resume — they do not gate this block.
- **Close via `scripts/close-block.ps1`'s LOCAL-ONLY path**, added for exactly this
  (decision `0019`): preflight → evidence → tick → one commit. No ledger entry, no
  push, no `gh` call of any kind. If `close-block.ps1` reports mode `PUSH` or `HALT`
  instead of `LOCAL-ONLY` at B3, **stop** — that means `GITHUB_PAUSED.md` changed
  since this brief was written (pushes resumed, or reverted to an undecided pause),
  and this brief's design (no live-CI proof) no longer matches reality. Re-plan.
- **Do not touch `GITHUB_PAUSED.md`, `docs/decisions/0019-local-only-verification.md`,
  or `docs/verification/PENDING_CI_RECORDS.md`.** All three are read-permitted,
  write-forbidden for this block — they're the governing record, not this block's
  output.

# Cline Task Boundaries

One block, five batches: B0–B4. Expected to fit one session — the substantive edit is
one YAML file with zero design latitude, not a multi-file corpus. If 45K context is
crossed at a batch boundary anyway, commit that batch and hand off per the Split
Protocol below; every batch after B1 ends in a local commit, so nothing is lost.

| Artifact written | Next task reads |
|---|---|
| `.github/workflows/ci.yml` (fixed), `docs/verification/evidence/m2-p0g-def19.txt`, `PROGRESS.md` (row status + notes) | Whoever pushes next (opportunistic, unscheduled) re-verifies the ≥2-green-run claim for real; **P1-\*** blocks are unaffected — nothing in Phase 1 depends on P0-G |

- **Context budget:** 60K per session, same as P0-F. Split point: 45K.
- **Terminal state per session:** working tree clean, `ahead N` grown by this
  session's commits. No push occurs at any point in this block, regardless of split.

# Target Files

| Path | State | Written by |
|---|---|---|
| `.github/workflows/ci.yml` | Exists, tracked — the fix described below only | B1 |
| `docs/verification/evidence/m2-p0g-def19.txt` | To be created — by `close-block.ps1` (standard sections) then amended (B4 section) | B3 (script), B4 (this block) |
| `PROGRESS.md` | Exists, tracked — row status/proof field via `close-block.ps1`, no hand edits | B3 (script only) |

**Read-permitted / write-forbidden for this entire session:**
`BLUEPRINT_V2_4.md`, `MILESTONE_2_MASTER_OUTLINE.md`, `V1_SLICE_MASTER_PLAN.md`,
`BLOCK_ROUTING.md`, `docs/decisions/**`, `docs/verification/GITHUB_PAUSED.md`,
`docs/verification/PENDING_CI_RECORDS.md`, `scripts/**`, `.gitattributes`,
`.claude/**`, everything under `docs/verification/evidence/` except this block's own
evidence file, everything under `backend/`, `frontend/`, and `testdata/`. **No history
rewrite, ever. No push, ever, for any reason, in this block.**

# Why native `git diff` path-gating, not a third-party action

`V1_SLICE_MASTER_PLAN.md` §5.3 names two options — a `changes`-detection job feeding a
job-level `if`, or a second workflow file scoped with `paths:` — and prefers the
second "because it adds no third-party action and therefore no licence-review
obligation." A literal second workflow file does not actually compose here: GitHub
Actions `needs:` cannot cross workflow files, and `installer-manifest-build` needs
`tier1-handoff-gate-frontend`'s result to correctly no-op on a skip. **This brief
resolves that gap**, staying inside the *intent* (no third-party action) via a same-
file `detect-changes` job that shells out to plain `git diff` — no `dorny/paths-
filter` or equivalent, nothing new to pin or licence-review, and `needs:` stays intra-
file and correct.

# Context Gathering (For Execution Agent)

**CONSTRAINT:** no file over 50 lines may be read whole where a smaller read suffices.

- `.github/workflows/ci.yml` — read whole (132 lines). This is the only file B1
  touches. Note the existing SHA-pinning discipline on every `uses:` — reuse the exact
  same pin already present for `actions/checkout` (`3d3c42e5aac5ba805825da76410c
  181273ba90b1 # v7.0.1`); do not introduce a different pin or an unpinned action.
- `docs/decisions/0019-local-only-verification.md` — read whole. Governs this block's
  closing mechanism and what "done" means here.
- `docs/verification/GITHUB_PAUSED.md` — read whole (short). Confirm the `Mode:
  LOCAL-ONLY` marker is still present verbatim before B0 proceeds.
- `scripts/close-block.ps1` — read the header comment (lines 1–33) and the `LOCAL-
  ONLY close path` section only (grep for `LOCAL-ONLY close path`). Do not read the
  PUSH-path internals (steps 3–6) — irrelevant to this block, this mode never reaches
  them.
- **Do not read** `MILESTONE_2_MASTER_OUTLINE.md`, `BLUEPRINT_V2_4.md`, or
  `V1_SLICE_MASTER_PLAN.md` whole. Everything this block needs is in this brief; the
  master-plan pointers added alongside decision `0019` are context, not instructions.

# Facts this brief already resolved — do not re-derive

| Fact | Consequence for this block |
|---|---|
| DEF-19's signature (`MILESTONE_2_MASTER_OUTLINE.md` §1.3, `PENDING_CI_RECORDS.md`): `tier1-handoff-gate-frontend` fails on step "Verify C# formatting (dotnet format)" with log line "Unable to locate dotnet CLI. Ensure that it is on the PATH.", both backend legs green. 2 failures / 9 passes across 11 recorded runs — an intermittent PATH race, not a permanent break. | The fix is step-order plus a flag drop, not a logic change. Nothing about *what* the gates check changes. |
| `tier1-handoff-gate-frontend` currently orders steps: checkout → **Set up Python** → install backend runtime deps → **Setup .NET** → build → format-verify (`--no-restore`) → test. `installer-manifest-build` orders: checkout → **Set up Python** → install deps/PyInstaller → build backend bundle → **Setup .NET** → build/publish C# → Inno Setup → manifest → uploads. | Both jobs set up Python before .NET. The race isn't provably confined to the one job where it happened to surface — the fix applies `Setup .NET` reordering to **both** jobs. |
| The workflow triggers on `push` to `main`/`dev` and `pull_request` to the same, **no existing `paths:` filter** at the workflow level (`on:` block, `ci.yml` lines 3–7). `installer-manifest-build` declares `needs: [tier1-handoff-gate-backend, tier1-handoff-gate-frontend]` (line 71). | A workflow-level `paths:` filter would wrongly skip the *backend* gate too on a frontend-only change, and cross-file `needs:` isn't a thing — path-gating has to be a same-file job-level `if:`, per the design below. |
| `retention-days: 3` was already added to both `upload-artifact` steps this cycle (see `GITHUB_PAUSED.md`), unrelated to DEF-19, already in the file. Do not touch those two steps. | The diff this block makes is smaller than the whole job — confirm the retention lines are untouched in the final diff. |
| No `actionlint` binary is known to be installed in this environment (not referenced anywhere in `scripts/**` or `requirements*.lock`). | Local verification uses `python -c "import yaml; yaml.safe_load(...)"` for **structural** YAML validity only. This does **not** validate GitHub Actions expression syntax (`${{ }}`, `needs.*.result`, etc.) — say so explicitly in evidence, per this repo's rule against overclaiming what a check proves. |
| `close-block.ps1`'s LOCAL-ONLY path writes an evidence file with exactly three sections: pre-flight, commits, and a fixed "CI verdict: NOT AVAILABLE" note. It has no knowledge of what any particular block's substance is. | This block's bespoke verification (YAML-validity output, the skipped-job-case trace-through) is **not** produced by the script — B4 appends it to the same evidence file by hand, in a follow-up commit, after B3's close. |

# The fix

## 1. `detect-changes` job — new, first job in the file

```yaml
  detect-changes:
    name: "Detect changed paths"
    runs-on: ubuntu-latest
    outputs:
      frontend: ${{ steps.check.outputs.frontend }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 2

      - name: Check for frontend-relevant changes
        id: check
        shell: bash
        run: |
          BASE="${{ github.event.before }}"
          if [ "${{ github.event_name }}" = "pull_request" ]; then
            BASE="${{ github.event.pull_request.base.sha }}"
          fi
          if [ -z "$BASE" ] || [ "$BASE" = "0000000000000000000000000000000000000000" ] || ! git cat-file -e "$BASE" 2>/dev/null; then
            echo "Base SHA unknown or unavailable -- failing open (frontend=true)."
            echo "frontend=true" >> "$GITHUB_OUTPUT"
          else
            CHANGED=$(git diff --name-only "$BASE" "${{ github.sha }}")
            echo "Changed paths vs $BASE:"
            echo "$CHANGED"
            if echo "$CHANGED" | grep -qE '^(frontend/|global\.json|installer/|\.github/workflows/ci\.yml)'; then
              echo "frontend=true" >> "$GITHUB_OUTPUT"
            else
              echo "frontend=false" >> "$GITHUB_OUTPUT"
            fi
          fi
```

`fetch-depth: 2` covers the normal push case (diff against the immediate parent /
`github.event.before`). The `git cat-file -e` check is a fail-open safety net for any
case that assumption doesn't hold (force-push, squashed history, first commit on a
branch) — **never** silently skip the frontend gate on an ambiguous diff. Match paths:
`frontend/**`, `global.json`, `installer/**` (the installer job also builds the C#
side), and the workflow file itself (a `ci.yml` change should always re-run everything
it touches).

## 2. `tier1-handoff-gate-frontend` — path-gated, steps reordered, flag dropped

Add immediately after `name:`:
```yaml
    needs: detect-changes
    if: needs.detect-changes.outputs.frontend == 'true'
```

Reorder steps: move the existing `Setup .NET` step (currently after `Install backend
runtime dependencies for integration tests`) to **immediately after checkout**, before
`Set up Python`. Resulting step order: checkout → Setup .NET → Set up Python → Install
backend runtime dependencies for integration tests → Build C# Frontend Solution →
Verify C# formatting → Run xUnit Test Suite.

In the "Verify C# formatting" step, change:
```yaml
run: dotnet format frontend/AutomationAI.sln --verify-no-changes --no-restore
```
to:
```yaml
run: dotnet format frontend/AutomationAI.sln --verify-no-changes
```
(`--no-restore` dropped — it assumed a restore that isn't guaranteed to have happened
by this point; the preceding `dotnet build` step already restores, so dropping the
flag costs nothing and removes the assumption DEF-19 traces to.)

## 3. `installer-manifest-build` — steps reordered, `needs` tolerant of a skip

Reorder steps: move `Setup .NET` (currently after `Build backend PyInstaller onedir
bundle`) to **immediately after checkout**, before `Set up Python`. Every other step
keeps its relative order, including the two `retention-days: 3` upload steps —
untouched.

Change the job's `needs:` line from:
```yaml
    needs: [tier1-handoff-gate-backend, tier1-handoff-gate-frontend]
```
to:
```yaml
    needs: [tier1-handoff-gate-backend, tier1-handoff-gate-frontend]
    if: always() && !contains(needs.*.result, 'failure') && !contains(needs.*.result, 'cancelled')
```
so a **skipped** (not failed) frontend gate — the whole point of path-gating — doesn't
silently skip this job too, while a real failure still blocks it. `installer-manifest-
build` is **not** itself path-gated: it packages both trees regardless of what
changed, per `V1_SLICE_MASTER_PLAN.md` §5.3's actual scope for this block (extending
path-gating to the installer job is a noted-not-built candidate, see decision `0019`'s
"Not decided here").

## Explicitly not touched

The two `retention-days: 3` lines, the `on:` trigger block, `tier1-handoff-gate-
backend` (entirely — it has no `.NET` step, no PATH race is possible there), Inno
Setup / manifest-generation / upload steps' content.

# Execution Steps

## B0 — Preconditions

**0.1** Confirm `dep:P0-B` is `done` in `PROGRESS.md` (grep the P0-G row). Halt if not.

**0.2** Confirm `docs/verification/GITHUB_PAUSED.md` contains `Mode: LOCAL-ONLY`
verbatim, and `docs/decisions/0019-local-only-verification.md` exists. If either is
missing or the mode reads differently, **stop** — this brief's design assumes
local-only closure and does not apply.

**0.3** `git status --porcelain` (expect empty), `git status -sb`. Halt on any
pre-existing modification.

**0.4** Diff `.github/workflows/ci.yml` against the design in "The fix" above. If the
file already matches (a partial/resumed session), skip to B2. If it partially matches,
treat the manifest above as the checklist and finish it — do not guess at an
in-between state.

## B1 — Write the fix

**1.1** Apply exactly the three changes in "The fix": the new `detect-changes` job,
`tier1-handoff-gate-frontend`'s `needs`/`if`/reorder/flag-drop, and
`installer-manifest-build`'s reorder/`if`.

**1.2 Commit locally.** `P0-G: DEF-19 root-cause fix (Setup .NET ordering, drop
--no-restore) + CI path-gating`. Then run `scripts/local-backup.ps1`. **Do not push.**

## B2 — Local verification

**2.1 YAML structural validity.** From the repo root, using the existing `.venv`:
```
.venv\Scripts\python.exe -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml', encoding='utf-8')); print('YAML OK')"
```
Capture the output verbatim. If `pyyaml` isn't importable in `.venv`, that is itself a
recordable fact (`BLOCKED: pyyaml not available in .venv`), not a reason to `pip
install` a new dependency into the project — note the limitation and fall back to a
careful manual structural read instead.

**2.2 Skipped-job-case trace-through.** Write out, in prose, exactly what happens for
a Python-only commit: `detect-changes` runs (unconditional) → its `git diff` finds no
match under the four path patterns → `frontend` output is `'false'` →
`tier1-handoff-gate-frontend`'s `if:` evaluates false → GitHub Actions marks it
`skipped` → `installer-manifest-build`'s `needs.*.result` array is `['success',
'skipped']` (backend, frontend) → `contains(..., 'failure')` is false and
`contains(..., 'cancelled')` is false → `always() && true && true` is true → the job
runs. This is **reasoned through, not empirically observed** (no CI run occurs) — say
so explicitly in evidence, matching this repo's rule against implying a check ran that
didn't.

**2.3** Run `powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1`,
redirected to a scratch file outside the repository; confirm exit 0. This block
touches no Python and no C# source, so a failure here is pre-existing or
environmental — classify exactly as P0-F's B4.2 did (dotnet-not-on-PATH → environment;
exit 0 → PASS; anything else → pre-existing, halt).

**2.4** Assert the commit set: `git status --porcelain` shows nothing (B1 already
committed; nothing new should be pending except what B3/B4 are about to add).

## B3 — Close

**3.1** `powershell.exe -ExecutionPolicy Bypass -File .\scripts\close-block.ps1
-BlockId P0-G -WhatIf`. Confirm the output reports `Close mode: LOCAL-ONLY` and
previews writing `docs/verification/evidence/m2-p0g-def19.txt` and ticking
`PROGRESS.md`. If it reports `PUSH` or halts on `HALT` mode instead, **stop** — see
"Local-only mode governs this block" above.

**3.2** Re-run without `-WhatIf`: `powershell.exe -ExecutionPolicy Bypass -File
.\scripts\close-block.ps1 -BlockId P0-G`. This runs preflight again (redundant with
2.3 but authoritative — the script's own run is what the evidence file records),
writes the evidence file, ticks `PROGRESS.md`'s P0-G row to `done`, and commits once.

## B4 — Append the bespoke verification record

**4.1** The evidence file `close-block.ps1` just wrote has three sections (pre-flight,
commits, CI-verdict-not-available). Append a fourth section by direct edit, "4. DEF-19
fix verification (local, no CI)", containing: the 2.1 YAML-validity output verbatim,
the 2.2 trace-through prose verbatim, and one sentence stating the empirical
≥2-green-run confirmation remains a standing obligation per decision `0019`, not
satisfied by this evidence.

**4.2 Commit locally.** `P0-G: append local DEF-19 verification detail to evidence`.
Then run `scripts/local-backup.ps1`. **Do not push.**

**4.3 Final state assertion.** `git status --porcelain` → empty. `git status -sb` →
`## main...origin/main [ahead N]`. `powershell.exe -ExecutionPolicy Bypass -File
.\scripts\board.ps1 -Check` → exit 0. Record all three verbatim in
`HANDOFF_TO_PLAN.md`, plus the B2 verification numbers.

# Model Execution & Switching Directive

| Batch | Lane | Model | Rules |
|---|---|---|---|
| B0–B4 | L4 (infra) | **Sonnet 5** | `Cline_Rules_Act_Mode_Architect.md` |

Matches `BLOCK_ROUTING.md`'s row for P0-G (ACT, L4, S, Sonnet 5). S3-equivalent: step
order, the path-match patterns, and every verification action are fixed in this brief;
the residual latitude (exact `run:` script formatting, comment wording) is reversible,
adds no public contract, and is pinned by B2's assertions — inside `CLAUDE.md` §6.4's
in-flight allowance.

# Failure Protocol

- **Max retries:** 0 for preflight, matching every other block's rule. A failure
  routes to Plan, not to a third attempt.
- **Halt conditions:**
  - Any `git push`, for any reason, at any point in this block.
  - `GITHUB_PAUSED.md` missing the `LOCAL-ONLY` marker at B0.2 or B3.1 — reality
    changed since this brief was written; re-plan, don't improvise around it.
  - Any edit to `GITHUB_PAUSED.md`, `docs/decisions/**`, `PENDING_CI_RECORDS.md`,
    `scripts/**`, or any other write-forbidden path.
  - `dep:P0-B` not `done` (0.1).
  - `close-block.ps1` reports a mode other than `LOCAL-ONLY` at 3.1.
  - Adding a third-party GitHub Action, or any file outside
    `.github/workflows/ci.yml` + this block's evidence + `PROGRESS.md`.
  - Extending path-gating to `installer-manifest-build`'s own trigger — noted as a
    candidate in decision `0019`, not this block's scope.
  - Fabricating or implying a live CI run occurred. There is no run. Say so.
- **Split Protocol** (45K crossed at a batch boundary):
  - Commit the completed batch per its own step; run `local-backup.ps1`.
  - Note in `HANDOFF_TO_PLAN.md` which batches are complete and which is next, citing
    the batch commit SHA (RC-1 discipline: SHA, never a document path — still the
    right habit even though RC-1 itself is a push-mode rule).
  - Terminal assertion per 4.3 regardless of where the split lands.

# Repo State at Plan Time

Authored in the same session that produced decision `0019`, immediately after it, on
2026-08-12. At that moment:

- `docs/verification/GITHUB_PAUSED.md` → **present**, `Mode: LOCAL-ONLY`.
- `docs/decisions/0019-local-only-verification.md` → present, Accepted.
- `PROGRESS.md` P0-G row → `spec:` now points at this file; status `todo`; `dep:P0-B`
  is `done`.
- `.github/workflows/ci.yml` → unmodified by this planning session; still has the
  DEF-19 ordering and `--no-restore` this brief fixes.
- `scripts/close-block.ps1` → already carries the `LOCAL-ONLY` branch this brief's B3
  depends on (added in the same session as decision `0019`).

Don't trust a specific `ahead N` count copied from here — it changes with every
commit this planning session makes after writing this file. Run `git status -sb`
fresh at B0.3 instead; what matters is a clean tree, not a specific number.

# Exit criteria — what P0-G does and does not close

**Closes:** the DEF-19 root cause in `ci.yml` (fixed and locally verified) and the
path-gating (written and reasoned through, not empirically observed). The row ticks
`done` on that basis, per decision `0019`.

**Does not close:** the empirical "≥2 consecutive green GitHub Actions runs"
confirmation `V1_SLICE_MASTER_PLAN.md` §5.3 originally specified — recorded as a
standing obligation, revisited only if/when cloud pushes resume. The OPEN `W5-D2 push
1` ledger entry — stays parked per `PENDING_CI_RECORDS.md`'s dormancy note, not
cleared by this block. P0-C's flip to blocking. P1-A's `0016` amendment. Re-closing
P0-F under the same local-only mechanism (a real, separate candidate — not this
block's work).
