# Block

**`P9-G` — make the *"project"* name collision fail loudly and immediately, instead of
succeeding and then never working.** One gap, one lane, one behaviour change. No rename,
no alias.

Adopted 2026-08-20 by record `0075`, which settles the fork this block would otherwise
have to put (decision 1's split, and the operator's answer on candidate 22: **refuse the
bad value loudly and show the right one**, chosen over renaming and over accepting both).
**Nothing in this brief is an invitation to redesign that.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L1` — **strictly serial, one writer, ever.** Write set: `backend/app/graph/**`, `backend/app/apply.py` (laned `L1` by `0075` decision 7), and `backend/tests/**` for the pins |
| Dep | — |
| Proof | `ev:m2-p9g-project-name-collision.txt` — row ships `proof:-`; set the pointer **by hand and last**, then hold the turn to the tick |
| Record | **`0075` governs.** This block authors no record |
| Model | Sonnet (`L1`, §11.2). Record the actual model as a deviation in the evidence header if it differs |

Derived at `6c5a66e`; **re-derive every count and line number before relying on it.**

## The gap, as `P9-F` re-derived it

`IngestSummary.project` (`project_walk.py:70`, assigned at `:227` from `project_dir.name`)
is the **directory name the ingest walked**. `GraphNode.project` is the **PLC project the
parser stamped**, and it is that second one every downstream consumer filters on —
`GraphQuery.projects`, `GenerateRequest.project`, and through those the diff and apply
routes. `apply.py:425-427` documents the distinction, in a docstring, at the bottom of the
call stack.

For the bundled corpus the two values are `project` and `PlantLine_PLC`. A caller who uses
the obvious one gets **a request that succeeds and is then permanently unusable**: the
generation answers, and the diff resolves against a project holding no indexed containers.
That is what `P3-C` shipped for one block. `0042` pinned that the field is *sent*, which is
not the same as pinned that it *resolves*.

## Preconditions — confirm first-hand, do not inherit

1. `board.ps1 -Check` PASS; `P9-G` is the first row that is not `[x]` with all deps met.
2. Tree clean. If the session opens `ahead 1` on a verdict commit, **push it first** — that
   is the standing first act after an RC-4 close.
3. `project_walk.py:70` and `:227` still resolve, and `apply.py:425-427` still carries the
   distinction. If they have moved, re-derive before writing anything.
4. `0075` exists and its decision 1 names this row.

## Phase 1 — measure the failure before changing it

Reproduce the trap end to end against `testdata/project`, and capture it: submit a
generation naming the **directory** name, show that it is accepted, and show that the
resulting diff resolves nothing. **Red first.** A block that fixes this without first
capturing the current behaviour has no baseline to prove the fix against, and this defect's
whole character is that it *looks* like success.

Record the two values the corpus actually produces rather than the two this brief names.

## Phase 2 — refuse it, at the first place that can tell

The request must be refused **when it is made**, not when the diff fails. Decide, and pin
by test, the earliest point in the call stack that can answer *"does this project name any
indexed container?"* — `index_project_containers` (`apply.py:201`) already asks a
neighbouring question and `apply.py:228` already refuses when the enumeration is capped, so
the shape exists.

The refusal is an `ErrorEnvelope` on the existing error path. **It names the values that
would work** — the stamped project names the store actually holds — because a refusal that
does not is only half the operator's answer.

Three things this phase may not do:

- It may not accept the directory name as an alias. That option was put and declined
  (`0075` decision 1's context; accepting both hides the problem rather than fixing it).
- It may not rename a field. Also put and declined.
- It may not add a new public method to `backend/app/graph/store.py`. `run-block` §5's
  guard requires this brief to name any such identifier and **this brief names none**, so
  a new store method is a halt. If Phase 2's earliest-refusal point genuinely needs one,
  that is the halt working — stop and hand back.

## Phase 3 — the second limb, and where it went

The operator's answer had two limbs: refuse loudly, **and** have the ingest report tell the
user the stamped names it found. **The second limb is not this block's** — it is `P9-G2`'s,
by `0075` decision 6, because `routes/ingest.py:90` returns only `summary.project_dir` and
reporting the stamped names needs the read-only address that row builds.

This phase's whole content is to **say so in the evidence**, citing `0075` decision 6, so
the limb is visibly owned rather than silently lost. Do not build a second address here.

## Phase 4 — verify, then close

1. The Phase 1 capture re-run against the fixed code: the same request now refused, with
   the message naming the working values.
2. A test pinning the refusal, and a test pinning that a **correct** project still works —
   the second matters more, because a refusal that is too eager breaks the product.
3. `powershell.exe -File .\scripts\preflight.ps1` — ten gates, exit 0.
4. Staged set **by derivation**: `backend/app/**` within the `L1` write set,
   `backend/tests/**`, and the evidence file. Halt on any path under `frontend/`,
   `installer/`, `contracts/` or `docs/decisions/`.
5. Evidence `m2-p9g-project-name-collision.txt`, machine-written, verified **structurally**
   before commit.
6. Then the standing close: `-WhatIf` first, Bash OS-level redirect, `EXITCODE=` marker,
   bounded wait loop, hold the turn to the tick.

## Halt lines

- Any new public method on `backend/app/graph/store.py`. This brief names none.
- Any change to `contracts/openapi.json` or `contracts/schemas/**`. The refusal rides the
  **existing** `ErrorEnvelope`; if it cannot, that is a contract change and it halts.
- Renaming a field, or accepting the directory name as an alias. Both declined at the gate.
- Any edit under `frontend/**` or `installer/**`.
- A second writer in lane `L1`. One writer, ever — no subagent fan-out into this lane.
