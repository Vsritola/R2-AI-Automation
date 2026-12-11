# Phase 8 — graph testability

**Adopted 2026-08-19 by decision `0065`, at the board-exhausted gate that followed
`P7R-D`'s close.** Five rows: `P8-A` … `P8-E`.

The operator's question that produced this phase:

> since v1.0 is for testing, mostly the part that shows how everything in the code
> connects, what should be done so v1.0 is 100%?

That reframes the slice's remaining work. The thing under test is **the graph** — the
view that shows how the code connects — so the question is not "what features are
missing" but **"what would make a test session's findings wrong, or unreadable?"**

## The tiering, and why it is the shape it is

| id | what | lane | dep | tier |
|---|---|---|---|---|
| `P8-A` | Measure the graph against a **real** TwinCAT project | `USER` | — | 1 |
| `P8-B` | `CONTEXT.md` + the three senses of **"project"** | `L1` | — | 1 |
| `P8-C` | Diagram legend, and tree-and-diagram side by side | `L2` | `P8-A` | 2 |
| `P8-D` | One deliberately non-UTF-8 container in the corpus | `L4` | — | 2 |
| `P8-E` | Criterion 3's disposition; the never-produced edge kinds | `PLAN` | — | 3 |

**Tier 1 is the only tier that can make a test session's findings *wrong*.** `P8-A`
because every tuned number in the product descends from one 47-file fixture, and `P8-B`
because a tester who picks the obvious meaning of "project" gets a request that succeeds
and is then permanently unusable. Tiers 2 and 3 make testing slower or uglier, not
misleading. That distinction is the whole justification for the ordering; a later session
that wants to reorder should argue against *that*, not against the ids.

## What Phase 8 is not

- It is **not** the deferred data-directory retention policy (`0038` decision 4). That
  stays unowned in `PROGRESS.md`'s standing obligations. `P7R-D` explicitly did not
  discharge it and neither does this phase.
- It is **not** `DEF-38` — the two `0017` migration seams (`resolve_external_binary`,
  `ensure_asset`) promised as binding on v1.0 and never built. That is the strongest
  single argument against calling v1.0 complete and it is deliberately **outside** this
  phase, because it is product-promise work rather than graph-testability work. Naming it
  here so its absence is a decision rather than an oversight.
- It is **not** `0064` decisions 4 and 5, `DEF-47`, `DEF-48`'s residual gap, `DEF-37` or
  the three deliberately-wrong `project_walk.py:46` citations (`0061` is the pointer;
  do not "fix" them).

## Definition of done for the phase

All five rows `done`, **and** a session has re-run `board.ps1` to show
`NEXT: none actionable`, **and** the unowned items named above have been put to the
operator one final time rather than quietly inherited.

## Governance that binds these rows specifically

- **`P8-B` is lane `L1`.** `backend/app/graph/**` is strictly serial, single writer, and
  **no skill or subagent fan-out may write it** — `/do`, `/pathfinder` and workflow
  fan-outs parallelise by design, know nothing about the lane, and preflight passes
  either way, so the failure is silent by construction.
- **`P8-B` touches a frozen HTTP envelope**, so it halts and takes a record rather than
  deciding in flight, however reversible the change looks (`0020` Decision 6,
  `run-block` §5). `0065` authorises the *documentation* half only; the rename half needs
  its own record.
- **Every row ships `proof:-`.** The pointer is set by hand before the close or
  `close-block.ps1:79-87` derives the wrong filename. Six consecutive blocks have had to.
- **`/smart-explore` has no grammar for Structured Text or `.TcPOU`/`.TcDUT`/`.TcGVL`
  XML**, and a missing query compiles to **zero symbols silently** — which for `P8-A`
  would look exactly like a real measurement of zero. Treat any ST or XML result from it
  as unproven.
