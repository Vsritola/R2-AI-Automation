# Block

**`P7R-D` — clear this machine's session detritus, and write down what must not be
cleared.** Named in eight consecutive handoffs and in `P7R-B`'s own out-of-scope list, and
in no block's lane the whole time. Adopted by the operator on 2026-08-19 at the
board-exhausted gate.

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 7R |
| Lane | `USER` — **the deletions are the operator's to run** (below) |
| Dep | `P7R-B` — it created the newest artifacts and named the cleanup as unowned |
| Proof | `ev:m2-p7r-d-environment-cleanup.txt` — **the row ships `proof:-`; set the pointer by hand before the close** (`close-block.ps1:79-87`) |
| Record | None new required. The boundary it must not cross is `0038` decision 4 |

## The boundary that defines this block

`PROGRESS.md`'s standing obligations carry **a retention policy for the tool's data
directory**, deferred 2026-08-15 by `0038` decision 4 — the operator's explicit Q4 answer
at `P2-G` — and unowned since `0033`. Its stated reasoning:

> a cleanup rule is itself a deletion feature, and writing one before anyone has seen real
> usage risks deleting the backups `0038` decision 2 exists to provide — the recovery path
> for the product's only write into a user's codebase. Its own row, its own record, after
> real usage exists.

**This block is not that block.** It is a one-off manual tidy of *this machine*. It writes
no rule, ships no code, and adds no automatic deletion. It **must not be recorded as
discharging the retention-policy obligation**, which stays exactly where it is.

The same reasoning bites directly on the inventory below: `data\backups\` and
`data\export-backups\` are the recovery path `0038` decision 2 exists to provide. They are
**not** detritus, whatever eight handoffs' shorthand implied.

## Who runs the deletions

**The executing agent does not run them.** Hard-deleting files is an action handed to the
operator: the block derives the inventory, states the disposition and reasoning for every
path, prepares the exact commands, and the **operator executes them**. The evidence records
what the operator reported, plus an independently re-derived after-state.

This is not caution theatre. `data.pre-p6d\` is a *backup snapshot* and
`data\backups\job-541463a2\` is a documented recovery path; an agent cannot undo either.

## Inventory verified at authoring (2026-08-19, at `055a090`)

Sizes are `du -sh`; byte counts are `ls -la`. `%LA%` = `C:\Users\maddv\AppData\Local`.

| Path | Size | What it is | Proposed disposition |
|---|---|---|---|
| `%LA%\AutomationAI\p6d-orphaned-project\` | 300K | An orphaned copy of `PlantLine` under `backend\projects\`, left by `P6-D` (mtime 08-18 11:19). Contains `PlantLine.tsproj` and `PlantLine_PLC\{DUTs,GVLs,POUs}` | **Delete** — unambiguous detritus, superseded by the workspace copy |
| `%LA%\AutomationAI\data.pre-p6d\` | 404K | Snapshot of the data dir taken before `P6-D`: `graph.db` 356,352 B (08-17 15:32), `jobs.db` 53,248 B (08-18 07:12) | **Delete after the operator confirms** the live data dir is the one they want to keep |
| `installer\Output\AutomationAI-Setup.exe` | 69,455,423 B (08-18 16:47) | Build output. Gitignored — `.gitignore:53` | **Operator's call.** Regenerable; the single biggest disk win |
| `installer\manifest.json` | — | Regenerated alongside the exe. Gitignored — `.gitignore:54` | Same call as the exe |
| `%LA%\AutomationAI\app-v0.1.0\` | 213M | **The current installed product**, rebuilt by `P7R-B` (08-18 16:48) | **Recommend keep** — see below |
| `%LA%\AutomationAI\logs\` | 124K | Backend logs (mtime 08-18 04:01) | Operator's call; small |
| `%LA%\AutomationAI\data\backups\job-541463a2\` | 4.0K | The **apply backup** — `0038` decision 2's recovery path | **Keep unless the operator explicitly says otherwise** |
| `%LA%\AutomationAI\data\export-backups\PlantLine-20260818-201018\` | 167K | Written by `P7-A`'s export drill | Operator's call — same family as the row above, so ask rather than assume |
| `%LA%\AutomationAI\data\{graph.db, jobs.db, apply\, generated\, llm\}` | 779K total | Live product state; `graph.db` 577,536 B holds `P7R-B`'s `testdata` ingest | **Keep** |
| `%LA%\AutomationAI\workspace\projects\PlantLine\` | 167K | **Product state — the user's project** | **Leave it.** Deleting it is a halt, not a tidy |

### Why keep the installed product

`docs/getting-started.md` documents the installed route as one of its two install paths,
and `DEF-48` was closed by verifying that *this* package carries the Export control. The
defect was staleness, not absence, so deleting the install does not reopen it — but it does
remove the only artifact against which the guide's installed-route steps can be re-run, and
rebuilding costs a full packaging pass. Keeping it is the cheap side of the trade.

## What ships

1. A **before** inventory in evidence, machine-written, every command with its exit code.
2. The deletions the operator authorises — **run by the operator**, with what they reported
   transcribed verbatim.
3. An independently re-derived **after** inventory, including a positive check that
   `workspace\projects\PlantLine` is untouched.
4. A short note under `PROGRESS.md`'s standing obligations recording that the one-off tidy
   happened, **and that the retention policy remains deferred and unowned**.

## Exit criteria

1. Every path in the table is either deleted or explicitly retained **with a reason**. None
   left undecided.
2. `workspace\projects\PlantLine` is verified present and unchanged, before and after.
3. The retention-policy obligation is still in `PROGRESS.md` and is **not** marked
   discharged.
4. No tracked file changes except the `PROGRESS.md` note. Prove it with **both**
   `git status --porcelain` and `git check-ignore -v` on the installer paths — porcelain
   says nothing about a gitignored path, which is exactly the blind spot `CLAUDE.md` names.
5. Preflight exits 0; the row is ticked by `close-block.ps1`, not by hand.

## Out of scope — named and left

- **Writing a retention rule, a cleanup script, or any automatic deletion.** That is the
  deferred obligation (`0038` decision 4) and it needs its own row and its own record.
- **`DEF-48`'s residual gap** (`0062` decision 7) — a stale-installer check. Deleting the
  installer output does not address it and must not be presented as doing so.
- **`P7R-C`'s scope** — `README.md`'s auth sentence.
- `DEF-47`, working in place (`0059` decision 6), the `/settings` stub,
  `supports_json_mode`, the five stub ViewModels, the `0003-python-packaging.md` addendum.

## Halt conditions

- **An agent must not run the deletions.** If the block finds itself deleting, stop.
- **Anything under `data\backups\` or `data\export-backups\` requires the operator's
  explicit yes**, because `0038` decision 2 makes those the recovery path for the product's
  only write into a user's codebase.
- **If the tidy starts to look like a rule rather than a one-off, halt.** That is the
  deferred retention policy arriving through the back door.
- **The workspace is product state.** Deleting `workspace\projects\PlantLine` is a halt.
- If a path in the table no longer exists at execution time, that is a **finding to record**,
  not a discrepancy to smooth over — something else on this machine moved it.
