# Block

**`P9-H` — drive the product as it will ship, end to end, on a machine that has never run
it, and record what it actually did.** This is the block that makes a completion claim
mean something: every automated gate is green today, and no one has launched the installed
product since four blocks of changes landed inside it.

Adopted 2026-08-20 by record `0074`: four rows in a causal sequence (decision 1), and
**no `OBSERVED:` designation** — every claim backed by an artifact the tooling can export
(decision 4).

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L4` (`docs/**`, `scripts/**`). **This block fixes nothing.** It measures, and it halts if what it measures is wrong |
| Dep | `P9-G` — the product gaps must be closed before the thing being proved is the thing being declared |
| Proof | `ev:m2-p9h-shipping-drill.txt` — row ships `proof:-`; set the pointer **by hand and last**, then hold the turn to the tick |
| Record | **`0074` governs**, decisions 1 and 4 |
| Model | Sonnet or better. §11.2 routes `L4` to Sonnet; record the actual model as a deviation in the evidence header |

Derived at `bbb3436`; **re-derive everything before relying on it.**

## Why this block exists, stated plainly

`P4-A` proved the journey on a **clean clone** and owns acceptance criterion 8. `P6-E`
proved **ingest through the installed product** with no environment variable set by hand.
Both are real and both are old. Since then: `P6-A` fixed the packaged backend's bundled
data, `P8R-E` added the readiness wait to `verify_bundle.py`, `P9-A` built the
external-asset seams, and `P9-B`/`P9-C`/`P9-D` closed three product defects — the graph
seed cap, the CDATA boundary, and the auth surface.

Not one of those was verified by launching the shipped artifact and using it. The defect
register records the consequence of that pattern **five separate times** — `DEF-43`,
`DEF-44`, `DEF-45`, `DEF-46` and `P6-E`'s own closure — always in the same words: *a check
that does not execute the artifact proves nothing about it.*

## `OBSERVED:` is NOT conferred, and that is the stronger choice

`run-block` §6 would let this brief mark the block UI-observed and permit hand-written
`OBSERVED:` lines. It does not, per `0074` decision 4.

**The browser tooling in this environment cannot export a screenshot.** A designation whose
central artifact cannot be produced yields `OBSERVED:` lines with nothing behind them —
precisely the non-conforming shape §6 exists to prevent.

So every claim in this block's evidence is backed by an artifact that **can** be exported,
and the evidence enumerates each by filename and SHA-256 (`0060`: digest the **stored
blob** for anything tracked, `git show <ref>:<path> | sha256sum`, and **stage before
digesting**; an untracked artifact keeps its on-disk digest and the record **says it is
untracked**):

- the backend log for the session, filtered to the launch line onward — **not** a bare
  `grep -c` over the file, which will count earlier days' entries and has misled before;
- a job-store readback (file, node and edge counts; ingest warnings; path shape);
- the browser's own network log, which is how a page interaction is cited — **never** the
  click itself;
- the `.TcPOU` before and after, and the diff between them.

## Preconditions — confirm first-hand

1. `board.ps1 -Check` PASS; `P9-G` is `done`.
2. `AUTOMATIONAI_PROJECTS_DIR` is **empty at Process, User and Machine scope** before you
   start. `P6-E`'s whole point was that the product supplies it; a value left over from a
   previous session would silently prove the wrong thing.
3. A previously installed copy is uninstalled first. `P6-E` found that an uninstall leaves
   exactly the hand-placed project files behind; a stale install invalidates the file
   counts this block records.
4. **`AUTOMATIONAI_PROJECTS_DIR` must resolve inside the backend process's working
   directory** (`project_walk.py` enforces it). The launcher handles this since `P6-E`; do
   not work around it by hand, and if you have to, that is a finding, not a workaround.

## Phase 1 — build and install what ships

Compile the installer from the current tree and install it. Record the file count and the
count of "Dest file exists" collisions (`P6-E` measured 634 files and **0** collisions
against `P6-F`'s 164 — a regression there is a real finding).

Then run `installer/verify_bundle.py` against the built bundle and record its result and
**how many assertions it reports** — `P8R-E` took it from four to six and its own docstring
still says four, which `P9-G` should have fixed; if it has not, record the discrepancy
rather than fixing it here.

## Phase 2 — the journey, through the product's own surfaces

Launch from the **Start Menu shortcut**, not from a command line. Then, using only the
product:

1. **Add a project** through the picker. Record files copied and skipped.
2. **Ingest it.** Record the job id, the terminal state, and the indexed file count.
3. **Browse to a POU** and open its source window. Record the response and
   `text_is_lossy`.
4. **View the graph**, both tree and diagram. Record node and edge counts, and — since
   `P9-D` raised the seed cap — whether the cap fires on this corpus and at what number.
5. **Ask for a change** against a real model, and **apply it**.
6. **Diff the resulting `.TcPOU`**: one hunk, every `Id="{...}"` GUID equal before and
   after, spans disjoint from block byte ranges. This is acceptance criterion 8's own test
   and `P4-A` owns the criterion — this block re-runs it on the *shipped* artifact.

**Budget the model calls.** `P4-A` measured roughly ten minutes per real generation and
`P8R-B` priced the context budget. Two generations is the plan; if a run costs more than
that, record what was and was not exercised rather than quietly running fewer steps.

## Phase 3 — what to do with what you find

**This block fixes nothing.** If a step fails, halt per `run-block` §7: state what is
undetermined, which record should have determined it, and what you did not do. Register a
new `DEF-nn` (next free is **`DEF-56`**) in the same session — a fact left only in
conversation does not survive the session boundary.

**A halt here is the sequence working, not failing.** `0074` decision 6 records that the
completion question returns to the operator, unprejudiced, if this drill surfaces anything
material. `P9-I` existing on the board is **not** permission to declare over a partial
drill.

## Phase 4 — verify, then close

1. Preflight, ten gates, exit 0. Two targeted fix attempts maximum, then halt; never
   weaken a gate.
2. `board.ps1 -Check` PASS before and after.
3. Staged set by derivation: the evidence file and its companion artifacts, plus
   `PROGRESS.md`. Halt on any product-code path — this block does not edit product code.
4. Evidence `m2-p9h-shipping-drill.txt`, machine-written, with the artifact enumeration and
   digests above. Verify structurally; regenerate rather than patch.
5. Standing close procedure: `-WhatIf` first, Bash OS-level redirect, `EXITCODE=` marker,
   bounded wait loop, hold the turn to the tick.

## Halt lines

- **Any product-code edit.** A drill that fixes what it finds is no longer a drill, and the
  build that was proved stops being the build that was declared.
- Any hand-written `OBSERVED:` line. Not conferred; `0074` decision 4.
- Any claim about what the product did that is not backed by an exportable artifact named
  and digested in the evidence.
- Setting `AUTOMATIONAI_PROJECTS_DIR` by hand to make a step pass. That is `DEF-45`
  exactly, and it is the defect, not the setup.
- Declaring or implying v1.0 completeness. That is `P9-I`'s, on this block's evidence.
