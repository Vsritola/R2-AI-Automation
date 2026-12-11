# Block

**`P9-D` — build the over-200-container corpus, measure the seed cap firing, fix
the seeding — closing `DEF-50`.**
Adopted 2026-08-20 by record `0071` decision 6, which authorises the corpus the
measurement has been blocked on since `P8-C` and gates the fix on the numbers.
The fix stays within `V1_SLICE_MASTER_PLAN.md` §6.4's bar — reversible, no
public contract, `backend/app/ui/**` (lane `L2`), pinned by a named test — so no
further record is owed unless a halt line fires. `0066` decision 6's sentence
stands: the *measurement* decides; nothing here pre-authorises `limit: 5000`.

| Field | Value |
|---|---|
| Row | `PROGRESS.md`, Phase 9 |
| Lane | `L2` (`backend/app/ui/app.js`, one UI test file); the generator lands in `scripts/**` |
| Dep | — |
| Proof | `ev:m2-p9d-seed-cap-measured-and-fixed.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **`0071` decision 6 governs.** The fix's shape below is *conditional on the measurement*; if the numbers refuse it, halt and put a gate |
| Model | Sonnet (`L2`, §11.2); session runs Fable 5, deviation recorded in the evidence header |

Derived at the `P9-C` close; re-derive line numbers before relying on them.

## The defect, in one paragraph

`backend/app/ui/app.js` sends `{ kinds: ["file"] }` with **no `limit`** on both
of its `/graph/query` calls — the file tree (`:1123`) and the whole-project
diagram (`:1374`) — so both take `DEFAULT_QUERY_LIMIT` **200**
(`store.py:69`) while the model permits `MAX_QUERY_LIMIT` **5000**
(`store.py:70`, `limit: ... le=MAX_QUERY_LIMIT` at `:135`). On a project over
200 containers only the first 200 file nodes by id seed either view, so
`GRAPH_WHOLE_MAX_NODES` 2000 (`app.js:122`) — the ceiling every tuning
discussion was about — can never be the binding constraint. Capped-and-said-so
(`truncated` raises the browse banner) but the banner cannot say which cap
fired. Never fired on a real corpus: 45 (fixture) and 121 (operator's project),
both `FILE_QUERY_TRUNCATED False` (`P8-A`, `P8-C` §10).

## Phase 1 — the corpus and the generator

`scripts/generate_synthetic_corpus.py` — **committed**; corpus **generated at
measure time, never committed** (`0071` decision 6). Stdlib only, pure ASCII,
deterministic (ids derived from the index, no randomness): `--containers N
--out DIR` emits `FB_GenNNNN.TcPOU` files modeled on
`testdata/st/FB_Pump.TcPOU`'s XML shape — `TcPlcObject/POU` with `Declaration`
and `Implementation` CDATA and **two methods** each, so a container yields a
file node plus a small `declares` subtree, keeping the diagram's node-per-
container ratio realistic rather than degenerate. Generate **250** and **500**
into the scratchpad.

## Phase 2 — the blocked measurement, at last

Store-level probe (scratchpad, reproduced verbatim in evidence): the routes are
thin wrappers over `GraphStore.query`/`subgraph`, and the UI tests pin strings,
not HTTP — so the engine is measured directly with the page's own request
bodies, and the evidence says so. Per corpus (250, 500), with `chdir` into the
corpus dir (stored paths are cwd-relative), index every container
(`StructuredTextParser` + `index_file`, the `test_apply_bridge` idiom), then:

1. `GraphQuery(kinds=["file"])` — the page's exact tree/diagram seed query:
   row count, `truncated`, wall-clock (3 runs, `perf_counter`, all reported).
2. `GraphQuery(kinds=["file"], limit=MAX_QUERY_LIMIT)` — the candidate fix:
   same three numbers.
3. `subgraph` with the page's whole-project body — seeds from (1) vs seeds
   from (2), `edge_kinds: ["declares"]`, `depth 6`, `max_nodes 2000`: node
   count, `truncated`, wall-clock. This is the "which cap binds" pair.

Expected shape (to be **confirmed, not assumed**): at 250+ the default query
truncates at 200 while the explicit limit returns everything; wall-clock stays
interactive. **If the explicit-limit numbers are not obviously acceptable,
halt** — that is `0071` decision 6's condition, not a judgment call.

## Phase 3 — red, then the fix

Red first: the pin lands before the fix —
`test_the_graph_seed_queries_send_the_envelope_maximum` in
`backend/tests/test_ui_browse.py` (the file that already pins `app.js`
premises with `_js_number`/`_script_code`): the script declares
`GRAPH_SEED_LIMIT` equal to `MAX_QUERY_LIMIT` (imported beside
`MAX_TRAVERSAL_DEPTH` at `:36`), and **both** `postJson(GRAPH_QUERY_URL, ...)`
call sites carry `limit: GRAPH_SEED_LIMIT`. Run scoped, capture the failure.

Then, **conditional on Phase 2's numbers**, the fix in `app.js`: one new
constant beside `GRAPH_WHOLE_MAX_NODES` (`:121-122`) —
`var GRAPH_SEED_LIMIT = 5000;` with a comment citing `store.py`'s
`MAX_QUERY_LIMIT`, `DEF-50` and `0071` decision 6 — and both call sites become
`{ kinds: ["file"], limit: GRAPH_SEED_LIMIT }`. Nothing else in the page moves:
the banner, `GRAPH_WHOLE_DEPTH`, `GRAPH_WHOLE_MAX_NODES`, the tree's
`TREE_DEPTH` are all out of scope.

## Phase 4 — records

In the fix commit: append `DEF-50`'s register closure — dated, citing `0071`
decision 6 and the measured numbers, last `Status:` reads **closed**. No other
register line. The candidates-section bullet already carries its promotion
note; it is not edited again.

## Phase 5 — verify, then close

1. Scoped: `test_ui_browse.py test_ui_skeleton.py test_ui_workspace.py` green.
2. `ruff check backend/`, `mypy backend/` (the generator is `scripts/**`,
   outside both gates — said in evidence, not discovered later).
3. Staged set by derivation: `app.js`, `test_ui_browse.py`, the generator,
   the register, `PROGRESS.md`. Halt on anything else.
4. Evidence `m2-p9d-seed-cap-measured-and-fixed.txt`; structural verification;
   then the standing close procedure (`close-block.ps1 -BlockId P9-D`,
   `-WhatIf` first, Bash OS-level redirect, `EXITCODE=` marker, bounded wait,
   hold the turn to the tick).

## Halt lines

- Any edit under `backend/app/graph/**` (lane L1 — `DEFAULT_QUERY_LIMIT` and
  `MAX_QUERY_LIMIT` do **not** move), `backend/app/routes/**`,
  `contracts/**`, or `frontend/**`.
- Any change to the query envelope, any new endpoint, any banner redesign.
- Phase 2 numbers that make the explicit limit not obviously acceptable —
  that is a gate for the operator, with the numbers, not a bigger fix.
- A committed corpus, or a generator that needs anything beyond stdlib.
