# Block

**`P8R-C` — raise the context ceiling: `DEFAULT_TOTAL_BUDGET` 8000 → 32000.**
Adopted 2026-08-20 by record `0069` decision 1 and 3, the operator's answer at `P8R-B`'s
pricing gate. Brief authored 2026-08-20 in a session that executed none of the three rows
it wrote.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:235`, Phase 8R |
| Lane | `L3` |
| Dep | — |
| Proof | `ev:m2-p8rc-context-ceiling.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** The number is already decided by `0069` decision 1; moving a documented constant is reversible and adds no public contract. If the executing session believes it needs a record, that is a halt, not a fold-in |

Every line number here was derived at `387e9ae97d2bb40461571a9f610465f33a6220ee`.
**Re-derive before relying on one** — three of the row's own citations are off by a line
or a range end, and they are corrected below rather than repeated.

## What this block is

One integer moves. Everything else in this brief exists to say precisely which *other*
things must not move, because five other `8000`s live in this tree and **four of them are
explicit budgets that this change must leave exactly where they are.**

**The number is not this block's to revisit.** `0069` decision 1 records the operator's
answer and decision 4 records why 32000 rather than 20000 or 200000. A session that
thinks the number is wrong reads `0069` decisions 1 and 4 first and, if it still
disagrees, **halts and puts a new gate**. It does not substitute its own.

## Why this actually reaches a user — derived, because the row asserts it and nothing proved it

Two facts, neither of them written down anywhere before this brief, together decide
whether moving a default changes anything the shipped product does.

**1. The page never sends a budget, so the default is what it gets.**
`generateBody` (`backend/app/ui/app.js:1555-1571`) returns exactly four keys —
`project`, `node_ids`, `strategy`, `prompt` — on both of its branches. There is no
`budget` key. `GenerateRequest.budget` (`backend/app/routes/generate.py:184`) therefore
arrives `None` on every generation the page starts, `resolve_total_budget`
(`backend/app/context/budget.py:202-221`) falls through the request rung, and the value
that decides how much code the model sees is the environment variable or this constant.

**2. In the packaged product the environment rung is unreachable, so the constant is the
only lever there is.** `BackendSupervisor.cs:102-105` declares exactly four
`AUTOMATIONAI_*` names — `DATA_DIR`, `IPC_TOKEN`, `WORKSPACE_DIR`, `PROJECTS_DIR` — and
`AUTOMATIONAI_CONTEXT_BUDGET` is **not among them**. Re-derived here first-hand rather
than inherited from `0069` decision 6, which says the same thing. `frontend/**` is frozen,
so nothing in this slice can add it.

So: **for an engineer running the installed product, `DEFAULT_TOTAL_BUDGET` is the
budget.** That is what makes a one-integer diff worth a row, and it is the sentence to
put in the evidence.

## The edit set, derived

| File | Line | Change |
|---|---|---|
| `backend/app/context/budget.py` | `41` | `DEFAULT_TOTAL_BUDGET = 8000` → `32000` |
| `backend/app/context/budget.py` | `37-40` | The comment above it. **The row says `:37-39`; the comment block is four lines, `37` through `40`.** |
| `backend/tests/test_context_budget.py` | `199` | `assert resolve_total_budget(None) == DEFAULT_TOTAL_BUDGET == 8000` → `== 32000` |
| `backend/tests/test_context_budget.py` | `197` | The docstring calling 8000 *"the stub's old number"* |

That is the whole diff. Four lines in two files.

### The comment is not optional cleanup

`budget.py:38-39` currently reads *"Deliberately the number the stub returned before this
block, so no existing caller sees the default move"*. **That sentence becomes false at the
instant the constant moves** — the default moves, and every caller that omits a budget
sees it. It is also the record of a decision `0069` supersedes. Rewrite it in the **same
commit** as the constant; a comment that contradicts the line beneath it is worse than no
comment, and this repository has already paid for that shape twice.

The replacement should say what is now true: the value is `0069` decision 1's, chosen at
an operator gate against a measured pool, and sized for headroom against the seed cap
rather than for any project measured to date.

### Re-pinning the assertion is not weakening a gate — and there are **two** assertions, not one

The row names `:199`. There is a second, and the distinction is the whole point:

- **`:191`** — `assert resolve_total_budget(None) == DEFAULT_TOTAL_BUDGET`, inside
  `test_unusable_environment_values_fall_back_to_the_constant`. **Symbolic. Do not
  touch it.** It compares against the constant by name, so it passes at any value, and it
  is what proves the five malformed-environment cases still fall back correctly.
- **`:199`** — `assert resolve_total_budget(None) == DEFAULT_TOTAL_BUDGET == 8000`, inside
  `test_constant_default_applies_with_no_request_and_no_environment`. **Literal.
  Re-pin to 32000.** This is the third rung of the precedence chain and the only
  assertion in the suite that proves the constant is *reachable* at all — that
  `resolve_total_budget` returns the module constant rather than something else that
  happens to equal it.

**Re-pinning a literal to a newly decided value is not weakening a gate. Deleting the
assertion, or dropping the `== 8000` limb to make the test value-agnostic, would be** —
it would remove the only proof the constant is wired to anything. `CLAUDE.md`'s
never-weaken-a-gate rule bites here, and the executing session should expect to be asked
about it in review.

## What must NOT change — five other `8000`s, each with its derivation

Every one of these was read at `387e9ae`. **Assert this, do not assume it** — the row asks
for exactly that and it is cheap.

| Location | What it is | Why it is unaffected |
|---|---|---|
| `backend/app/context/budget.py:113` | *"on an 8000-token window a 900-token question vanishes"* | A **worked illustration at a stated window size**, not a statement of the default. It stays true. `test_context_budget.py:329-346` mirrors it with `total = 8000` and would be falsified by "correcting" it |
| `backend/tests/test_context_budget.py:233` | `@pytest.mark.parametrize("total", [1, 10, 100, 137, 1000, 8000])` | Every case passes `total_budget=total` **explicitly**. The default rung is never reached |
| `backend/tests/test_context_budget.py:333` | `total = 8000` | Explicit budget, as above |
| `backend/tests/test_context_preview_route.py:157, 165, 166` | `preview(budget=8000)` and its two assertions | An explicit **request** budget — the first rung of the precedence chain, which shadows the default by design. **The row says `:157-166`; the three lines that matter are `157`, `165` and `166`** |
| `backend/tests/test_envelope_freeze.py:435` | `{"sections": [...], "total_tokens": 420, "budget": 8000}` | A synthetic payload for a schema-shape check. No code path reads the constant |

Run the two budget modules narrow (`-q --tb=short`) before preflight and confirm the count
of passing tests is unchanged rather than merely green.

## `measure_project.py` — confirm, and then deliberately leave one thing alone

`backend/tools/measure_project.py:474, 476, 478` read `DEFAULT_TOTAL_BUDGET` by name and
report it alongside `reserved_output_tokens()` and `fillable_tokens()` of the same value.
**No edit is owed** — the row says "confirm rather than trust", and confirming is a read.
(The row cites `:474-476`; the third call is at `:478`.)

`measure_project.py:7` is different and is a **deliberate leave**. Its module docstring
says *"the 8000-token request budget"* and, four lines later, *"No real project has ever
been measured."* Both sentences are historical — they describe the state `P8-A` set out to
measure, and the second was already falsified by `P8-A` itself. Editing the number inside a
paragraph whose purpose is to record what was true *before* the measurement would make the
paragraph less true, not more. **Leave it, and say so in the evidence**, on the precedent
`P8R-E` set when it left `verify_bundle.py`'s four-versus-six docstring drift alone rather
than folding an unrelated correction into a block's diff.

## Exit criteria

1. `DEFAULT_TOTAL_BUDGET` is `32000` at `backend/app/context/budget.py:41`.
2. The comment at `:37-40` no longer claims no caller sees the default move, and cites
   `0069` decision 1 as the authority for the value. Same commit as the constant.
3. `test_context_budget.py:199` is re-pinned to `32000` and its docstring at `:197` no
   longer calls the value "the stub's old number". **The assertion still has three limbs.**
4. `test_context_budget.py:191` is **unmodified** — quote it in the evidence to prove it.
5. The five other `8000`s above are each shown unchanged, by a derived listing rather than
   by assertion, and the evidence states why each is unaffected.
6. `backend/tools/measure_project.py` is **unmodified**, and the evidence says the
   docstring at `:7` was read and deliberately left, with the reason.
7. The evidence records the two derivations that make this block matter: that
   `generateBody` sends no `budget` key, and that `BackendSupervisor.cs:102-105` forwards
   four `AUTOMATIONAI_*` names not including `AUTOMATIONAI_CONTEXT_BUDGET`. Both as
   command output, not as prose.
8. `DEF-52`'s register entry gains this block's disposition for the ceiling half. Mind the
   append convention — a closure is **appended**, and the **last** `Status:` on the line is
   the live one. The defect is not fully closed by this row: `P8R-D` owns the surfacing
   half, and the entry must still read open against `P8R-D` afterwards.
9. Preflight exits 0. `proof:` is set **by hand and last**, and the turn is **not** ended
   between setting it and the tick.

## Halt conditions

- **Any change to the number itself other than 32000 → halt.** `0069` decisions 1 and 4
  own it. A new number needs a new gate.
- **Any change to `RESERVED_OUTPUT_FRACTION`, `ELASTIC_SHARES`, `FIXED_SECTIONS`,
  `DEFERRED_SECTIONS`, `EMISSION_ORDER` or `FILL_PRIORITY` → halt.** This row moves one
  constant.
- **Any change to `resolve_total_budget`'s request → environment → default precedence →
  halt.** Including "improvements" to how an unparseable environment value is handled.
- **Any change to `ContextBundle`, `ContextSection` or `contracts/schemas/**` → frozen
  envelope, halt.** `ContextBundle.schema.json` carries `additionalProperties: false` at
  both levels.
- **Deleting or weakening either assertion at `:191` or `:199` → halt.** Re-pinning `:199`
  to 32000 is the sanctioned edit; anything that makes either test value-agnostic is not.
- Any edit under `backend/app/graph/**` or `backend/app/routes/ingest.py` → lane `L1`,
  halt.
- Any edit under `frontend/**` or `backend/app/ui/**` → not this row. The page is `P8R-D`.
- **This brief does not confer `OBSERVED:`.** No hand-written observation may appear in the
  evidence (`run-block` §6).

## Out of scope — named and left

- **Surfacing the exclusion in the page.** That is `P8R-D`, adopted alongside this row by
  `0069` decision 2 precisely because it is a different fix to a different half.
- **Scaling the ceiling to project size.** Declined at `0069` decision 5 with its re-open
  path named. It can be built on top of this row without wasting it.
- **Documenting or forwarding `AUTOMATIONAI_CONTEXT_BUDGET`.** Declined at `0069` decision
  6 as inert in the packaged app; revisitable only once the supervisor forwards it, which
  `frontend/**`'s freeze forbids in this slice.
- **`DEF-50`, the 200-container seed cap.** It is the rail that bounds the pool `0069`
  decision 4 sized 32000 against. Latent, folded into `P8-C` by `0066` decision 6, and not
  touched here.
- **Re-measuring anything.** The operator's project is not available to this repository and
  must not be requested. Every figure in `0069` descends from `P8-A` at `c02eea8`.
