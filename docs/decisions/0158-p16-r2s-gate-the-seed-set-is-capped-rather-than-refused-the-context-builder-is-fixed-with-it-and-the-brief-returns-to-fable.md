# 0158 — `P16-R2`'s gate: the seed set is capped rather than refused, the context builder is fixed in the same row, and the brief returns to Fable

- **Status:** accepted
- **Date:** 2026-09-05
- **Block:** `P16-R2`, lane **L1** — `DEF-62`. This record settles the design questions
  that block's brief must answer. **It is not the brief, and it authorises no code.**
  The row stays `spec:-` and `proof:-` after this record lands.
- **Model:** **Opus 5** (`claude-opus-5`), checked first and recorded. **This is a
  deviation from `0134` decision 5**, which routes brief authoring — and therefore this
  gate record — to Fable, and it was taken by explicit operator instruction rather than
  in flight. See decision 4, which states the deviation, its extent, and the mitigation
  the operator attached to it. The two-fix budget was never opened: nothing failed. No
  escalation is recommended.
- **Decided by:** the operator, at this gate, on 2026-09-05, across **three rounds** of
  plain-language questions with costed options and a named recommendation on each.
  **Four answers came back on the recommendation; three did not** — the caller fix
  (decision 2), the batch size (decision 3), and the model (decision 4) all went past
  what was recommended, and all three are recorded as the operator's determination, not
  as an accepted proposal.
- **Helpers:** **none.** The question was put at the gate as `feedback-operator-works-solo`
  and `0134` decision 5's read-only-helper clause both require, in the first slot of the
  first round, before one byte was written. Ultracode was on for this session and
  `/workflow-authoring` was loaded in the same message; **neither carries the answer** —
  the operator's standing instruction outranks both, and that conflict was surfaced inside
  the question rather than resolved by the session. Four options were offered: solo
  (recommended) / solo plus read-only checks at the end / solo plus read-only checks along
  the way / a full Workflow fan-out. The ground offered for recommending solo was the
  work, not the streak: `P16-R2` writes `backend/app/graph/store.py`, which is lane L1 —
  strictly serial, one writer, never `auto` — so a writing fan-out is ruled out by the
  repository's own lane rule before taste comes into it. **Answer: solo.**

  **This is the 70th consecutive put-and-declined answer, and the ordinal is derived,
  not copied.** The chain, counting **sessions** that put the question and were declined:
  `0146` 59, the `P16-I` execution halt 60, `0148` 61, `0150` 62, `0151` 63, `P16-I2`'s
  execution session 64 (recorded in its evidence file, not in a record), `0152` 65,
  `0153` 66, `0155` 67, `P16-I4`'s execution session 68 (evidence file again), `0156` 69.
  **`0154` does not advance it** — it was `0153`'s own session, and counting records
  rather than sessions is the overcount `0155` decision 5 named. **`0157` does not advance
  it either, and `0157` claims otherwise.** `0157` and
  `docs/verification/evidence/v2-p16j-acceptance-drill.txt` both write *"the 70th"*, but
  the `P16-J` row states that its gate's determinations "are binding … and are not
  re-put — the helper question among them", so that session **inherited** a settled
  answer and never put one. A session that inherits an answer earns no number.
  **Neither artefact is corrected**: `docs/verification/evidence/**` is a frozen surface,
  and `0157` is an accepted record. The collision is reported here instead, which is the
  mechanism that survives. The derivation that settles it in one question: *did THIS
  session put the question to the operator and get an answer back?* Here, yes.
- **Supersedes / amends:**
  - **Selects between the two fix directions `0122` decision 6 and `0128` decision 5 both
    left open** for `DEF-62` — *"count seeds against `max_nodes` **or** bound `seed_ids`"*.
    Decision 1 takes the first and **declines the second**. Neither prior record is
    contradicted; a disjunction is resolved.
  - **Widens `P16-R2`'s scope** beyond `0128` decision 5's one-line description, by
    operator determination: `backend/app/context/sources.py` joins the row (decision 2).
  - It does **not** amend any envelope, any schema under `contracts/`, `PROGRESS.md`'s
    dependency graph, `0134` decision 5 as a standing rule, or `run-block` §1.3. It does
    not confer `OBSERVED:` and it does not grant an autonomy tier above `attended`.

---

## Context — what was measured at this gate

Everything in this section was derived in this session against `HEAD` =
`1c11ad864ed994e92238213c9a63c5020e333427`, a clean tree on `main`. **Every number and
line reference below is to be re-derived by the session that writes the brief** — see
decision 5. Line numbers in this file are the most perishable thing in it.

**What `DEF-62` actually is, read against the code rather than against the register.**
`GraphStore.subgraph` (`backend/app/graph/store.py:1317`) opens by seeding its `visited`
set with every *existing* seed id — `visited = self._existing_seed_ids(conn, request.seed_ids)`
at **line 1340** — and only then begins the capacity arithmetic. `max_nodes` is therefore
applied to the **expansion** and never to the seed set itself: `remaining_capacity =
request.max_nodes - len(visited)` goes negative for an oversized seed set, which correctly
sets `truncated` and clears the frontier, but `visited` still carries every seed and
`_fetch_nodes_by_id(conn, visited)` returns all of them. **A caller can exceed `max_nodes`
by seeding**, from a route whose own model docstring says a traversal that can return the
whole graph "is a UI freeze and a blown query budget, not a feature".

**`DEF-62`'s own line citation is stale.** The register names `store.py:1276` for that
initialisation; at this HEAD it is line **1340**. The register entry was written at
`P15-M` on 2026-08-29 and `P16-R1` has since added `GraphStore.file_index_state` to the
same file. The defect is unchanged; only the coordinate moved. `CLAUDE.md`'s context-economy
line calling `store.py` 1601 lines is stale in the same way — `wc -l` reports **1633**.
Neither is corrected here; both are named so the brief re-derives rather than inherits.

**The four IN-list helpers.** `_existing_seed_ids` (**1179**) chunks at 500 placeholders
per statement and says why in its own docstring. The other three do not chunk at all:
`_expand_frontier` (**1201**), `_fetch_nodes_by_id` (**1228**), `_fetch_edges_among`
(**1243**). `_fetch_edges_among` is the widest of them — it binds the id set **twice**,
once for `src` and once for `dst`, so its placeholder count is `2N` plus the edge kinds
plus one.

**The crash is real but is not reachable on this machine, and that was measured rather
than assumed.** `python -c "import sqlite3; ..."` reports `sqlite_version` **3.50.4** and
`SQLITE_LIMIT_VARIABLE_NUMBER` **32766**. The register's *"a seed set in the tens of
thousands raises `sqlite3.OperationalError: too many SQL variables`"* therefore needs
roughly 16,383 ids to fire through `_fetch_edges_among` and 32,766 through the other two —
not the 5,000 a shipped caller can already produce. **This does not weaken the fix.** The
limit was 999 before SQLite 3.32 and is a per-build compile-time constant; chunking is
what makes the read independent of which SQLite the interpreter happens to bundle, and
that is the reason to do it, stated honestly rather than dressed as a live crash.

**Who calls `subgraph`, derived rather than recalled.** Three non-test callers plus the
route:

| Caller | Site | What it seeds with |
|---|---|---|
| `POST /graph/subgraph` | `backend/app/routes/graph.py:39`–`45` | whatever the client sends |
| context builder, node path | `backend/app/context/sources.py:293` | the caller's `node_ids` |
| context builder, project path | `backend/app/context/sources.py:307` | **every node from a `GraphQuery` capped at `MAX_QUERY_LIMIT` = 5000** |
| `backend/tools/measure_project.py` | `:614` and `:626` | every file node in the project |

`backend/app/routes/requirements.py:503` names `subgraph` in a comment only and does not
call it. **The `sources.py:307` site is the load-bearing one**: it exists purely to collect
*edges* among a node set it already has, and it can legitimately hand `subgraph` up to
5,000 real seed ids today. `MAX_QUERY_LIMIT` is **5000** (`store.py:74`) and
`MAX_SUBGRAPH_NODES` is **2000** (`store.py:76`), so that caller routinely asks for more
than two and a half times the traversal cap. `measure_project.py` is the tool that first
made the cap fire, at `P9-D` — `docs/verification/evidence/m2-p9d-seed-cap-measured-and-fixed.txt`
records it reaching "exactly 2000 nodes" on a 500-container corpus.

**What is already pinned, and what the fix must not break.**
`backend/tests/graph/test_store.py:895`, `test_subgraph_ignores_nonexistent_seeds`, asserts
that *nonexistent* seeds are dropped and never consume capacity: one real seed, three
bogus, `max_nodes=2`, `len(result.nodes) == 2` and `truncated is True`. That pin is
**compatible** with decision 1 and must keep passing unchanged — under the fix the one real
seed consumes one of the two, leaving one for a neighbour, which is the same two nodes.
`backend/tests/test_contracts.py:287` pins the frozen request shape and is the test that
would fail if `seed_ids` gained an upper bound.

---

## Decision 1 — the seed set is **capped**, not refused

**`subgraph` counts its seeds against `max_nodes`.** When more existing seed ids arrive
than `max_nodes` allows, the traversal keeps `max_nodes` of them, sets `truncated = True`,
and returns. `SubgraphRequest.seed_ids` **keeps `min_length=1` and gains no upper bound.**

**Why this and not the refusal.** The three options put were: cap the result; reject
oversized requests with a `maxItems` on `seed_ids`; or both. The refusal was declined on
a consequence that is measured, not predicted — **a bound at 2000 breaks a caller this
product already ships.** `sources.py:307` can send up to 5000 seed ids, so generating
context on a large project would begin returning 422 from an internal call. Setting the
bound at 5000 instead would spare that caller but still open the frozen request shape for
no gain the cap does not already give. The cap changes **behaviour** for oversized
requests and changes **no published shape**: the same bodies are accepted, and an oversized
one now comes back honestly labelled instead of silently over-cap.

**The named cost, stated rather than buried.** A caller sending 5000 real seeds gets 2000
nodes where it previously got 5000. It is not a silent loss — `truncated` was already
`True` for that request before this change, because `remaining_capacity` was already
negative — but it is fewer nodes than before, and decision 2 exists because of it.

**What the brief must specify and pin.** Which `max_nodes` seeds survive, deterministically.
The recommendation carried into the brief is `sorted(...)[:max_nodes]`, matching the rule
`subgraph` already uses for the expansion — `chosen = set(sorted(new_candidates)[:remaining_capacity])`
— so the truncation is reproducible and testable rather than set-iteration-ordered.
**The brief names the rule; it is not left to the executing session.**

---

## Decision 2 — the context builder is fixed in the **same row** (operator's determination, past the recommendation)

**`backend/app/context/sources.py` joins `P16-R2`'s `write_set`.** Its project-path edge
collection at `:307` is changed so that it still obtains edges across its whole node set
after decision 1 caps a single `subgraph` call — by asking in batches rather than in one
oversized request.

**This went past the recommendation and that is recorded plainly.** Three options were
put: leave it and name it (recommended); fix the caller in the same row; leave it and open
a follow-up row. The recommendation was to leave it, on the ground that the caller already
propagates `truncated` into `store_capped` so nothing becomes silently wrong, and that
keeping an L1 row to one file is the safest shape available on the serial lane. **The
operator chose to fix it here.** The cost that was named in the option text and is now
accepted: the row widens onto a second module, and that module is one `P16-R1` finished
editing days ago.

**What this does not license.** It does not license changing `MAX_QUERY_LIMIT`,
`MAX_SUBGRAPH_NODES`, `NEIGHBOUR_DEPTH`, the context bundle's schema, or the meaning of
`store_capped`. The caller asks the same question in more than one request; nothing about
what it asks for changes. **`sources.py:293`'s node path is out of scope** unless the brief
finds, and states, a reason it is not.

**The brief must state what happens to `truncated` under batching.** If any batch comes
back `truncated`, `store_capped` stays `True` — the bundle is still honestly labelled. The
brief names the rule and the test that pins it.

---

## Decision 3 — the three unchunked helpers are batched, and the **batch size is derived at write time** (operator's determination, past the recommendation)

`_expand_frontier`, `_fetch_nodes_by_id` and `_fetch_edges_among` are batched, as
`_existing_seed_ids` already is. `_fetch_edges_among` binds both ends of an edge, so it
runs each batch against each batch to return exactly the edges it returns today.

**The size is not inherited from 500.** Three options were put: reuse 500 to match the
existing helper (recommended); batch one end only and filter the other in Python; or derive
the size by measurement at write time. **The operator chose to derive it.** The cost named
in that option and now accepted: a second, different constant may end up in the same file
beside `_existing_seed_ids`'s 500, which is the kind of thing a later reader takes for an
accident. **The brief closes that by requiring the constant to be named, commented with
the measurement that produced it, and — if it differs from 500 — to say in the comment why
the two differ.** A single shared constant used by all four helpers is permitted if the
measurement supports it; that is the executing session's finding to make, not this
record's to prescribe.

**The design is unchanged by that answer.** The chosen option's own text was *"same
batching design"* — batch against batch for the edge lookup, so the result set is
byte-identical to today's — with only the number derived rather than copied. The
Python-side-filter alternative was **not** selected and is not to be revived in flight.

**What the measurement must actually answer**, so it is a measurement and not a ritual: at
the 2000-node ceiling decision 1 now guarantees, what batch size minimises statement count
without approaching `SQLITE_LIMIT_VARIABLE_NUMBER` on a build where that limit is 999?
A size chosen so that `2N + len(edge_kinds) + 1` stays under 999 for the widest helper is
the floor the arithmetic imposes; the measurement decides above it.

---

## Decision 4 — the brief returns to **Fable**; this record alone was authored on Opus, by instruction

**`0134` decision 5 stands unamended**: Fable authors, Opus 5 executes, Fable reviews at
4.0.0 completion. `P16-R2` is **not** overridden per row the way `P16-D` was at `0136`
decision 1. The brief `docs/plans/v2/P16-R2.md` is authored by a **Fable** session, and
`P16-R2` is executed in a **fresh Opus 5** session against it, exactly as `P16-R1` was.

**The deviation, stated at its full size and not minimised.** Three options were put on
the model: proceed on Opus and record the deviation; stop and restart on Fable; or override
the row to Opus for both halves. **The operator chose to stop and restart on Fable** — and
the option text they chose said, in terms, *"I stop now with the tree clean and nothing
written."* A third round then put the conflict that answer creates: `run-block` §2 and
`0085` decision 3 require a durable fact found at a gate to be written into a decision
record **in the same session**, because a fact left only in conversation does not survive
the session boundary — and a gate record is itself part of the authoring half just routed
to Fable. That question named the cost without softening it: an Opus session writing this
record is *"the same deviation you declined a moment ago — smaller in size, identical in
kind."* **The operator's answer was to write the record now and stop, with a mandate that
Fable re-verify everything.** That mandate is decision 5.

So the deviation's extent is exactly this file. **No brief, no code, no test, no evidence
file was authored on Opus for this row.**

---

## Decision 5 — the Fable session **re-verifies everything in this record**; nothing here is taken on trust

The operator attached this to decision 4 as its mitigation, in their own words: *"add notes
so that fable re-verifies everything."* It is a decision, not a courtesy.

**The Fable session that writes `docs/plans/v2/P16-R2.md` re-derives every factual claim in
this record before using it, and its brief's `facts[]` entries carry the `rederive` commands
rather than citing this record's numbers.** Specifically, and non-exhaustively:

1. Every line number in *Context* — `store.py:74`, `:76`, `:142`, `:151`, `:1179`, `:1190`,
   `:1201`, `:1228`, `:1243`, `:1317`, `:1340`; `sources.py:293`, `:307`;
   `graph.py:39`–`45`; `measure_project.py:614`, `:626`; `test_store.py:895`;
   `test_contracts.py:287`. These were true at `1c11ad8` and are the first thing a later
   commit falsifies.
2. The caller census. Re-run it, and **cross-check any route sweep with plain `grep`** —
   `git grep` with a leading-slash pattern silently returns zero matches in this
   environment, which reads exactly like a clean absence.
3. The SQLite measurement — `sqlite_version` and `SQLITE_LIMIT_VARIABLE_NUMBER` — on the
   interpreter the brief will actually be executed against.
4. `MAX_QUERY_LIMIT` = 5000 and `MAX_SUBGRAPH_NODES` = 2000, read from the source, because
   decision 1's whole argument rests on the gap between them.
5. `test_subgraph_ignores_nonexistent_seeds` still passing **before** any change, and the
   claim that decision 1 leaves it passing — that is an argument in this record, not a
   measurement, and it must become one.
6. `DEF-62`'s register text itself, including whether its stale `store.py:1276` citation has
   been touched since.

**The decisions themselves — 1, 2, 3, 4, 6 — are the operator's determinations and are
NOT re-put.** Re-verification is of facts, not of answers. If a re-derived fact
**contradicts** a decision — for instance, if a caller census finds a fifth `subgraph`
caller that decision 2's batching would break — that is a genuine plan-versus-reality
contradiction and the Fable session **halts and puts it**, per `CLAUDE.md`'s halt rule. It
does not resolve it in flight and it does not quietly widen the row.

---

## Decision 6 — this session authors **nothing else** and closes **nothing**

`run-block` §1.3's author-then-execute split is honoured rather than waived. Three options
were put on scope — author, execute and close all in one session (recommended, on the
`0071` precedent where three blocks were authored and executed in one session and all three
closed green); author only; or author and execute but stop before the close. **The operator
chose author-only.**

Composed with decision 4, "author" here means **this record and nothing more**. The row's
`spec:` field stays `-` because the brief does not exist; its `proof:` field stays `-`
because reverse-drift fires on the pointer and no evidence file exists. `P16-R2` stays
`todo`. `scripts/close-block.ps1` does not run, no `done` tick is written, and no block is
closed. The `PROGRESS.md` row is edited only to name this record, so the Fable session
finds it without being told.

**The sequence this leaves behind**, so no later session has to infer it:

1. A **Fable** session authors `docs/plans/v2/P16-R2.md` against this record, re-verifying
   per decision 5, sets the row's `spec:` field, and commits.
2. A fresh **Opus 5** session executes that brief, drills every new pin by mutation, writes
   `docs/verification/evidence/v2-p16r2-seed-cap.txt`, closes `DEF-62` in the register, and
   closes the row with `scripts/close-block.ps1`.
3. `P16-L`'s dependency on `P16-R2` clears at that point. `P16-K` and `P16-M` are
   independent of all of it.

---

## Stated, not put

- **`P16-R2` remains lane L1 and `attended`.** `0128` decision 4 grants **no** Phase 16 row
  `auto` and says of this row specifically that it *"is lane L1, which is never `auto`
  under `0080` decision 3 independently of this clause"*; `run-block` §8 states the same
  rule. `attended` is the default for a brief with no `autonomy` field. Nothing at this
  gate asked for more, so nothing was put.
- **No `OBSERVED:` designation.** `run-block` §6 confers it by the brief and never by the
  executing session; this is a store-level change with no hardware and no UI surface, and
  the brief is not to confer it.
- **The push this session makes carries `P16-J`'s unpushed RC-4 verdict commit `1c11ad8`
  out with it.** That is the designed behaviour, not an accident: a lone verdict push makes
  no net progress because `ci.yml` has no `paths:` filter, so the verdict rides out on the
  next push carrying real work. This is that push.
- **`MAX_SUBGRAPH_NODES` is not raised.** Raising the cap would make decision 1's cost
  disappear without fixing the defect, and it is a read-shape cap tied to §12's p95 target.
  Out of scope, and the brief may not touch it.

## What this record does NOT decide

- **The batch size.** Decision 3 hands it to measurement. This record fixes the arithmetic
  floor and the documentation requirement, not the integer.
- **The truncation rule's exact expression in code.** Decision 1 names `sorted(...)[:max_nodes]`
  as the rule the brief must carry; how `subgraph` is restructured to apply it is the brief's
  to specify and the executing session's to write.
- **Whether `sources.py:293`'s node path needs the same treatment.** Named as out of scope
  above, with the brief given leave to state a reason it is not.
- **Anything about `P16-K`, `P16-M` or `P16-L`.** Three rows are unblocked; this record
  touches one.

## Standing obligations

- **SO1 — the brief is authored on Fable.** `docs/plans/v2/P16-R2.md` does not exist. Until
  it does, `P16-R2` is not executable, and `0085` decision 2's one-block-one-context rule
  forbids a context reset at this boundary because the next block's brief is not on disk.
  Owner: the next Fable session.
- **SO2 — every fact in this record is re-derived before it is used.** Decision 5. Owner:
  the same session.
- **SO3 — `DEF-62` stays open in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and is closed by the
  executing session, not by this one.** Its stale `store.py:1276` citation is corrected at
  that closure, or explicitly left with a reason. Owner: `P16-R2`'s executing session.
