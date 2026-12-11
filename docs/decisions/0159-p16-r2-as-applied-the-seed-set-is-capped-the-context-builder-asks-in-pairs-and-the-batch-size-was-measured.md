# 0159 — `P16-R2` as applied: the seed set is capped, the context builder asks in pairs, and the batch width was measured at 495

- **Status:** accepted
- **Date:** 2026-09-05 (the session's local date; the machine-written captures in the
  evidence carry the commands' own output)
- **Block:** `P16-R2`, lane `L1`, executing `docs/plans/v2/P16-R2.md` as authored at
  `fba2a18` on Fable 5.1 under `0158` (facts pinned at `6d0e720`). This is the record
  `0158` names the executing session as owing, in `0141`'s as-applied shape: the diff
  **as applied**, the measurement with both sides printed, the pins as they fired, the
  mutation drill, the points decided in flight, the deviations, and the hand-offs. The
  block adds **no** public method to `backend/app/graph/store.py` — a private module
  constant `_IN_LIST_BATCH_SIZE` and a private module function `_batches`, which is what
  the brief's own halt condition allows and `run-block` §5 draws the line at.
- **Model:** **Opus 5** (`claude-opus-5`) — checked **first** on entry, before the
  preconditions, and recorded in the evidence header. `0158` decision 4 and `0134`
  decision 5 route this row's execution to Opus 5 and decline the per-row override that
  `P16-D` took. No fix budget was exhausted; no gate failed; nothing halted. The
  *"recommend elevation to Fable 5"* sentence is therefore **not owed** and is not carried.
- **Helpers:** **none.** Every file was written by this session by hand and every command
  in the evidence was run by it; no helper, subagent or workflow ran at all. **The
  question was not put, and this session therefore earns no ordinal.** The operator's
  opening message carried *"Complete all P16-R2 tasks, solo no helpers"* — the answer
  arrived unprompted, ahead of the gate, so there was nothing to put. `0158`'s own
  derivation rule settles the arithmetic in one question — *did THIS session put the
  question to the operator and get an answer back?* Here, **no**: the operator volunteered
  it. **The run of put-and-declined answers stands where `0158` left it, at 70**, derived
  and not copied: `0156` is 69 and `0158` is 70, and `0157`'s and
  `docs/verification/evidence/v2-p16j-acceptance-drill.txt`'s *"70th"* is the collision
  `0158` reported rather than corrected. Ultracode was on for this session and
  `/workflow-authoring` was loaded in the same message; **neither carries the answer** —
  the operator's instruction outranks both, and the lane rule forbids a fan-out **writer**
  into `L1` in any case.
- **One session.** Authoring and execution were separated at the session boundary
  `run-block` §1.3 requires (`0080` decision 3): the brief and `0158` were committed in an
  earlier session at `fba2a18`…`103cde5`, and this one opened fresh on `103cde5`.

---

## Context — measured at `103cde5`, before the first edit

`git status --porcelain` was **empty** and `git status -sb` read `## main...origin/main
[ahead 1]` — the one commit this block's push carries out with its own: `103cde5`, the
brief-authoring session's held RC-4 verdict. `git ls-remote origin refs/heads/main`
answered `adee7cd`, one behind local `HEAD`, which is the designed terminal state the
authoring session ended in.

**`precheck.py` answered 22 `OK` and 1 `DRIFT` across the brief's 23 facts** — exactly the
shape the brief predicted. The single drift is **F5**, and it is drift **by construction**:
the rederive runs `.venv/Scripts/python.exe`, the venv is gitignored, and `precheck`
baselines every rederive in a worktree where that path does not exist. The **live** side of
the same fact answered in full and confirms every number the fact claims — `3.50.4 32766`,
then `999 1`, then `sqlite3.OperationalError: too many SQL variables`. The reasoned
exception is recorded in the evidence beside `precheck`'s own `base:` line, as the brief
directed.

**One correction to the brief's prediction, and it is small.** F5's text says the baseline
exits **127**. The observed baseline exit is **0**, because the rederive's second command
ends in `| tail -1` and a pipeline reports its last stage — the same shape `CLAUDE.md`
already warns about for `grep … | head`. The *message* is what the fact predicted
(`No such file or directory`, twice); only the number differs. Nothing depends on it, and
the brief is not edited.

**The baseline, before any edit:** `-k subgraph` over `test_store.py` was **8 passed,
exit 0** (F11's eight, the six `test_subgraph` functions with `test_subgraph_direction`
parametrized three ways) and `test_walk_writes_cross_file_edges` was **1 passed, exit 0**.
That test lives in `backend/tests/test_ingest_route.py`, which is where F7's census places
it; the brief's Method step 3 names it without a module and the first invocation guessed
`test_builder_seam.py`, which deselected all six of its tests and exited 5. The number the
evidence carries is from the module that holds it.

**The byte census, before the first edit:** `store.py` CR=0 LF=1633, `sources.py` CR=0
LF=588, `test_store.py` CR=0 LF=1062. All three LF, as F16 said. `git ls-files --eol`
reads `i/lf w/lf` for all six tracked paths this block touches.

---

## Decision 1 — the cap as landed

`0158` decision 1, unchanged. In `subgraph`, directly after the seed lookup and its
empty-return:

```python
            if len(visited) > request.max_nodes:
                visited = set(sorted(visited)[:request.max_nodes])
                truncated = True
```

The expansion loop is untouched, so `truncated`'s meaning is preserved for a seed set that
fits: reaching `depth` still does not set it, and a full seed set with **no** neighbour
still returns `False`. `seed_ids` keeps `min_length=1` and gains no upper bound;
`SubgraphRequest` is not edited, so the frozen request shape, its generated schema and
`test_subgraph_rejects_a_body_the_frozen_request_shape_forbids` do not move. The
`subgraph` docstring gained two sentences; `SubgraphRequest`'s docstring, which is
wire-visible, did not.

`test_subgraph_ignores_nonexistent_seeds` passes **unchanged** beside the new pins, which
is the measurement `0158` asked for in place of the brief's argument: the one real seed
takes one of the two slots and one neighbour the other, so the same two nodes come back
with `truncated` still `True`.

## Decision 2 — the batching as landed, and the width that was measured

`0158` decision 3. A private module function replaces four hand-rolled loops:

```python
def _batches(ids: Sequence[str], size: int = _IN_LIST_BATCH_SIZE) -> Iterator[list[str]]:
```

`Sequence` joined the existing `collections.abc` import line; no new module is imported.
All four helpers now iterate it — `_existing_seed_ids` (which gave up its own
`chunk_size = 500`), `_expand_frontier` over `sorted(frontier)`, `_fetch_nodes_by_id` over
`sorted(ids)`, and `_fetch_edges_among` over `sorted(ids)` **twice**, each `src` batch
against each `dst` batch. Sorting is what makes batch composition deterministic run to
run. `_fetch_edges_among` returns the same multiset as the single statement it replaces:
an edge inside the set has its `src` in exactly one batch and its `dst` in exactly one
batch, so it is returned exactly once — and no order was ever promised for `subgraph`'s
nodes or edges (F14), so the pins compare sets.

**`_IN_LIST_BATCH_SIZE = 495`, measured and not copied.** The harness ran before the
constant was written, from the repository root, on the venv interpreter, against a
2000-node store with 8000 edges and a connection whose `SQLITE_LIMIT_VARIABLE_NUMBER` was
lowered to 999. Its output, verbatim:

```
FLOOR 2N+7+1<=999 -> N<=495
BATCH size=100 statements=400 rows=7982 median_s=1.939
BATCH size=200 statements=100 rows=7982 median_s=1.914
BATCH size=250 statements=64 rows=7982 median_s=1.894
BATCH size=400 statements=25 rows=7982 median_s=1.896
BATCH size=495 statements=25 rows=7982 median_s=1.894
BATCH size=496 OperationalError too many SQL variables
CHOSEN size=495 statements=25 median_s=1.894 rule=fewest-statements-within-10pct-then-largest
SEEDS size=500 statements=4 rows=2000 median_s=0.002
SEEDS size=495 statements=5 rows=2000 median_s=0.002
UNIFY yes -- _existing_seed_ids shares the constant
```

**Both sides printed.** Five sizes answered and 496 raised the crash, which is the floor
demonstrated rather than asserted: `2*496 + 8 = 1000` does not fit 999. The rule lives in
the script, so the number is the machine's — fewest statements among the sizes within ten
percent of the fastest, largest on a tie — and it chose the top of the permitted range.
`UNIFY` came back **yes**: `_existing_seed_ids` at 495 costs 0.002s against 0.002s at 500,
inside the ten-percent band, so the fourth helper gave up its own width and the codebase
carries one constant instead of two. `chunk_size = 500` no longer appears in `store.py`
(zero matches, exit 1). The whole output is repeated in the constant's own comment.

## Decision 3 — the context builder as landed

`0158` decision 2, the operator's determination that took the row past the recommendation.
`MAX_SUBGRAPH_NODES` joined the existing store import in `backend/app/context/sources.py`;
nothing else was imported. `_edges_among(store, ids)` sits directly above `select_pool`:

- a pool at or under the cap is asked for in **one** request, exactly as before;
- a larger pool is cut into chunks of `MAX_SUBGRAPH_NODES // 2` and **every pair** of
  chunks is asked together, so each request seeds at most the cap and every edge among the
  pool lies in some pair;
- an edge is kept only if **both** ends are in the pool, and only once, keyed on
  `(src, dst, kind)`;
- `truncated` from **any** request ORs into the returned flag, which `select_pool` ORs
  into `store_capped`.

`select_pool`'s project path calls it and ORs the flag; the node path is **unchanged**, as
the brief put out of scope. `resolve_readable_source` is not in the diff (zero matches,
exit 1). At the shipped constants a pool at `MAX_QUERY_LIMIT` is 5000 nodes, three chunks
of 1000 short of the fourth — five chunks of 1000 — and `C(5, 2) = 10` requests.

## Decision 4 — the points decided in flight, each with the test that pins it

Four, all reversible, none adding a public contract, each named with its pin as
`V1_SLICE_MASTER_PLAN.md` §6.4 requires. None touches a safety-critical surface.

1. **The dedupe key is annotated `set[tuple[str, str, str]]`, not
   `set[tuple[str, str, EdgeKind]]`.** S2 writes the second but also says *"Nothing else
   is imported"*, and the second needs `EdgeKind` imported. `EdgeKind` is an
   `enum.StrEnum`, so it **is** a `str` subtype: the annotation types cleanly, the key
   holds the identical values, and the import list stays as S2 specified. A comment on the
   line says so. **Pinned by** the `pairwise` dedupe assertion — `len(keys) == len(set(keys))`
   — which fails if the key stops distinguishing edges, and by `mypy` over `backend/`.
2. **The limited reader connection is installed with `monkeypatch.setattr`, not by
   assigning the instance attribute directly.** Direct assignment to a method is a
   `method-assign` error under `mypy`, and the only way through it is a `# type: ignore`
   — which `CLAUDE.md` forbids outright and which E10's own weakener grep would have
   caught in the staged diff. `monkeypatch` needs no suppression and restores the real
   method itself. **Pinned by** `test_subgraph_varlimit_fixture_really_lowers_the_limit`,
   which reads `getlimit` back as 999 through the wrapper, so an inert fixture cannot pass
   as a green one.
3. **`_fetch_edges_among` gained a docstring** stating why the nested pass is exact. It had
   none. **Pinned by** E8's bounded-diff capture, which shows the hunk inside the helper.
4. **One test was added beyond the brief's list**, and it is the subject of the drill
   section below. **Pinned by** M09.

## The measurement, and the arithmetic, both sides printed

`EdgeKind` has **seven** members, so the widest statement — the edge lookup with every
kind bound — carries `2N + 7 + 1` placeholders. `2*495 + 8 = 998` fits a 999-variable
build; `2*496 + 8 = 1000` does not, and the harness proved it by raising
`too many SQL variables` at 496. `test_subgraph_varlimit_batch_size_fits_the_widest_statement`
asserts the inequality against `len(EdgeKind)` rather than against the literal 7, so a
new edge kind moves the pin rather than silently eating the margin.

## The mutation drill — eleven mutations, eleven caught, and one that was not

Every new pin was broken once by byte-level replacement on the file as it sits on disk,
each mutation confirmed landed by re-reading the bytes, `backend/**/__pycache__` cleared
before and after every run, and every file restored and verified by SHA-256. The two
product files' digests before and after the whole drill are identical.

`M01`–`M03` are caught by `-k seedcap` alone, `M04`–`M07` by `-k varlimit` alone, and
`M08`–`M11` by the new module's groups. The table is in the evidence in the
`Mnn CAUGHT` form.

**The drill earned its place: `M09` survived on the first run.** The mutation is *the
both-ends-in-the-pool filter dropped*, and with the fixture the brief prescribes — ten
nodes at a cap of 4 — it changes nothing, because **the filter is unreachable there**.
Every pair of chunks seeds exactly `2 * half = max_nodes`, so the seed set fills the cap,
`remaining_capacity` is zero, the expansion adds no node, and no out-of-pool node can ever
enter a result to be filtered. The filter is load-bearing only when a **short last chunk**
leaves capacity — which is exactly the case the brief's own helper docstring describes
(*"Edges reached by expansion from a short last chunk are dropped unless both ends are in
the pool"*) and exactly the case its fixture could not produce.

`test_pool_pairwise_drops_an_edge_reached_out_of_the_pool` is the pin that closes it: nine
nodes at a cap of 4 give chunks of 2, 2, 2, 2, **1**, so a pair holding the short chunk
seeds three and has one slot left; the corpus puts an out-of-pool node named `a_out` in
project `Q` on the far end of an edge from `p08`, and `a_out` sorts below every `p` id so
the expansion spends its one slot on it deterministically. The edge therefore comes back
inside a request, and only the filter keeps it out of the result. With the pin in place
`M09` is caught. The brief's prescribed pairwise test is **kept unchanged** beside it.

## The close

`ruff check backend/` and `mypy backend/` both exit 0 with **no suppression added** —
E10's weakener grep over the staged diff of `backend` and `contracts`, anchored on added
lines, is empty at exit 1. The full suite is **2374 passed, 1 skipped**, which is the
brief's predicted 2359 plus this block's fifteen new tests exactly. Byte counts after the
last edit: `store.py` CR=0 LF=1693, `sources.py` CR=0 LF=643, `test_store.py` CR=0
LF=1347, `test_context_pool_batches.py` CR=0 LF=347 — every file preserved as the census
found it, and the new module written LF and pure ASCII.

`MILESTONE_2_MASTER_OUTLINE.md` §1.3 carries `DEF-62`'s closure on its own single line,
its stale `store.py:1276` citation replaced by `store.py:1401` — the line the cap sits on —
and its status flipped to `closed at `P16-R2``. `CLAUDE.md`'s context-economy line now says
`store.py` is **1693** lines, measured by `wc -l` after the last edit to it.

## Deviations from the brief

1. **One test was added.** E5 and S4 enumerate the `pairwise` tests; a fourth was added
   for the reason set out above — the enumerated three cannot reach the both-ends filter,
   and E11 requires `M09` to be caught. This is an **addition**, not a departure: every
   test the brief names is present and unchanged. It is a deviation only because the brief
   fixed the shapes so nothing would be decided in flight, and this shape was not among
   them.
2. **The dedupe key's annotation and the `monkeypatch` install**, both above, both because
   the literal text of the brief and a binding repository rule could not both be honoured.
3. **F5's predicted baseline exit code** was 127 and the observed one is 0, for the pipeline
   reason given in *Context*. The fact's substance is unaffected.

Nothing else departs. No halt condition fired: no model, schema, route or page file was
edited; no store write path, `_reader_connection`, or new public store method; no test in
a forbidden module needed an edit; the harness answered five sizes and `CHOSEN` is inside
`[100, 495]`; the limited and unlimited reads agreed; the node path needed no change.

## What this record hands the rows that follow, as facts

- **To `P16-L`**: the 4.0.0 changelog names `DEF-62`'s closure as one line — the seed cap
  (first `max_nodes` seeds by id order, `truncated` set), the **measured** batch width of
  495 shared by all four IN-list helpers, and the pairwise edge fetch that keeps the
  context builder's ordering signal complete over a pool larger than the cap.
- **To the 4.0.0 review on Fable** (`0134` decision 5 point 3): the two numbers a reviewer
  should re-derive are the measured size (**495**, with `UNIFY` **yes**) and the request
  count of the pairwise fetch on a project at `MAX_QUERY_LIMIT` — **`C(5, 2) = 10`**, each
  seeded at the cap. The third thing worth re-deriving is the `M09` finding: a filter that
  a fixture cannot reach is not pinned by a green suite.
- **To any block that widens a chunked read**: the floor is `2N + len(EdgeKind) + 1 <= 999`,
  and it moves when an edge kind is added.

## What this record does NOT decide

- It does not bound `seed_ids` (`0158` decision 1 declined it) or raise
  `MAX_SUBGRAPH_NODES` (`0158`, *Stated, not put*).
- It does not touch the node path of `select_pool`, the page, `backend/tools/measure_project.py`,
  or any request field, route, error code or schema.
- It does not correct `0158`'s own text; the refinements the brief recorded and the one
  correction this session found are carried here instead, as `0158` is an accepted record.
- It does not revive the Python-side-filter alternative, which `0158` decision 3 did not
  select.

## Standing obligations this record opens or leaves standing

- **None opened.** `0158`'s SO3 — the register closure and the governance line — is
  **discharged** here: `DEF-62` reads `closed at `P16-R2`` with the fix commit named, and
  `CLAUDE.md`'s `store.py` count is the measured 1693.
- `0158` decisions 1–6 are fully discharged by this block; none survives it.
