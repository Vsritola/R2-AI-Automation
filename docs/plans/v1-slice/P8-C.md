# Block

**`P8-C` — make the diagram legible: a legend, and tree-and-diagram side by side.** Adopted
2026-08-19 by `0065`, with `DEF-50` folded in by `0066` decision 6.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:199`, Phase 8 |
| Lane | `L2` — `backend/app/ui/**`. **Not** lane `L1`, and **not** the frozen `frontend/**` |
| Dep | `P8-A` — `done` |
| Proof | `ev:m2-p8c-diagram-legibility.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** Every change below is reversible and adds no public contract; §6.4 applies, *provided the test that pins each change is named* |

Every line number here was derived at `439500e`. **Re-derive before relying on one.**

## Why §6.4 applies here and the freeze does not

`frontend/**` is frozen for the v1.0 slice (`0018`). **`backend/app/ui/**` is a different
tree** — it is `0018`'s HTML substrate, served by the backend, and no record freezes it.
So `V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude **does** apply: reversible, no
public contract, *name the test that pins it and record it*.

**No HTTP envelope moves in this block.** Nothing here changes a request or response
schema; the only network-shaped change under consideration is a request *field the server
already declares* (below), and even that is measured rather than changed.

## The pinning mechanism — read this before writing a test

**There is no JS runner** (`0018` constraint 3). Every UI test in this repository is a
**regex over the source text** of `index.html` / `app.js`, executed by pytest. See
`backend/tests/test_ui_graphview.py` (546 lines, 19 tests) and its siblings
`test_ui_browse.py`, `test_ui_apply.py`, `test_ui_generate.py`, `test_ui_skeleton.py`,
`test_ui_workspace.py`.

That is what "name the test that pins it" means here, and it has a sharp consequence:
**a source-regex test proves the page says a thing, never that the page does it.** Say so
in the evidence rather than letting a green suite imply more than it proved. Where a claim
is genuinely about runtime behaviour, it is an `OBSERVED:` claim — and **this brief does
not confer `OBSERVED:`** (see Halt conditions).

## Half 1 — the legend

### The gap, derived

`grep -inE 'legend' backend/app/ui/index.html backend/app/ui/app.js` exits **1** with empty
output. That is the passing result for an absence claim, and it is the whole of the gap:
the diagram colour-codes its edges and nothing on screen says what the colours mean.

The colours, all in `buildDiagramStyle`-adjacent style array in `app.js`:

| kind | selector | colour | line |
|---|---|---|---|
| `calls` | `edge[kind = "calls"]` | `#9ece6a` green | `app.js:1239` |
| `reads` | `edge[kind = "reads"]` | `#7dcfff` blue | `app.js:1240` |
| `writes` | `edge[kind = "writes"]` | `#f7768e` red | `app.js:1241` |
| `declares` | — **no selector** | `#3b4261` slate, inherited from the base `edge` rule | `app.js:1128-1137` |

**`declares` is the one that is easy to get wrong.** It has no rule of its own; it takes
the base edge colour by falling through. A legend that lists three entries and omits it is
wrong, because `declares` is in `GRAPH_EDGE_KINDS` and is drawn.

Nodes are colour-coded too, and equally undocumented:

| kind | colour | shape | line |
|---|---|---|---|
| `file` | `#e0af68` amber | round-rectangle, 20×14 | `app.js:1115` |
| `pou` | `#bb9af7` violet | ellipse, 18×18 | `app.js:1116` |
| *(selected)* | `#f7768e` border, width 3 | — | `app.js:1117` |

### Scope of the legend — settled: **edges and the two styled node kinds**

Six entries, not four. The node colours are exactly as undocumented as the edge colours,
they are read off the same screen at the same moment, and covering them costs one more
list. Settled here rather than left to the executing session because it is reversible,
adds no contract, and the test named below pins it either way.

**Do not invent a seventh entry.** `method`, `class` and `function` nodes have **no**
style rule and take the library default; if the legend names them it is claiming a
distinction the page does not draw. If the executing session believes they should be
styled, that is **new design work, out of scope, and named as a candidate** — not folded
in.

### What the legend may not become

- **Not a filter.** A legend that toggles edge kinds changes what is fetched, which is
  behaviour, which needs a runtime claim this block cannot make. Out of scope.
- **Not a new asset.** `0041` vendored Cytoscape with digest pins asserted by
  `test_ui_graphview.py:101-189`; adding any file under `backend/app/ui/vendor/**` breaks
  `test_the_vendor_directory_holds_exactly_the_registered_files`. The legend is markup and
  CSS. **No image, no icon font, no SVG file.**
- **Not visible in tree mode.** It describes the diagram; it appears with the diagram.

### The test that pins it

New, in `backend/tests/test_ui_graphview.py`, beside the existing view tests. It must:

1. **Derive the kinds from the enum, not transcribe them.** Follow
   `test_the_focused_view_asks_for_the_four_code_edge_kinds` (`:456`), which builds
   `DIAGRAM_EDGE_KINDS` from `EdgeKind.CALLS.value` and friends so *"a rename on either
   side fails here"*. A legend test that hardcodes `"calls"` is weaker than the test
   beside it and will not catch the rename it exists to catch.
2. **Assert the legend covers exactly `GRAPH_EDGE_KINDS`** — parsed out of `app.js:114`
   the way `:476` already parses it — so the legend and the fetch cannot drift apart.
   That coupling is the point: the bug being prevented is a legend that describes a kind
   the diagram never asks for, or omits one it draws.
3. **Assert each named colour equals the value in the style array**, read out of `app.js`
   rather than restated. A legend swatch hardcoded to a colour the diagram no longer uses
   is the exact failure this half exists to prevent, one level up.
4. **Assert `declares` is present and carries the base edge colour**, since it is the entry
   with no selector of its own.

## Half 2 — tree and diagram together

### The gap, derived

`.panes#browse-panes` (`index.html:713`) holds **three** children:

```
#tree            (.pane, role="tree")                index.html:714
#graph           (.pane, hidden, the diagram)        index.html:717
(unnamed .pane)  wrapping #inspector                 index.html:718-722
```

The grid gives **two** columns (`index.html:220-224`), swapped when the diagram is on
(`index.html:253`), and collapsed to one below 60rem (`index.html:227`).

**The tree is hidden by exactly one statement:**

```js
  el("graph").hidden = !on;
  el("tree").hidden = on;                    // app.js:1422  <-- this line
  el("graph-whole-project").hidden = !on;
  el("browse-panes").classList.toggle("diagram", on);
```

So today, diagram on ⇒ two visible children in two columns, and re-seeding the diagram
from a different file costs toggle-off → select → toggle-on. `P3-B2` logged this as
friction and *"not blocking"* — true when the diagram was incidental, false now that it is
the thing under test.

### The shape of the fix

Stop hiding the tree, and give the grid a third column when the diagram is on. Concretely:
delete `app.js:1422`, and make `.panes.diagram` a three-column track — tree narrow,
diagram wide, inspector narrow. **Keep the ≤60rem single-column media query**; a
three-column grid on a narrow window is worse than the state being replaced.

**This is a layout change, so the honest test of it is a human looking at it.** The
regex tests below pin that the rule and the deletion exist. They cannot pin that it looks
right. Say that in the evidence.

### The two existing tests that look like they block this, and do not

Both were read at authoring and neither constrains runtime tree visibility:

| test | what it actually pins | blocks this? |
|---|---|---|
| `test_a_fresh_page_shows_the_tree` (`:335`) | the **shipped HTML** — `#graph-view` not `checked`, `<div id="graph">` carries `hidden` | **No.** It says nothing about what the toggle handler does afterwards |
| `test_storage_failure_falls_back_to_the_tree` (`:420`) | `recallView()` wraps its `localStorage` read in `try`/`catch` and compares against the on-literal | **No.** Untouched by either half |

**Verify both first-hand before editing** — they are the two that would make this a halt
rather than a change, and a brief's assertion that they do not is exactly the kind of
inherited claim `P8-B` proved worth re-checking.

### The test that pins it

In `test_ui_graphview.py`:

1. `#tree` **is not hidden by the toggle** — assert the toggle handler's body contains no
   statement setting `el("tree").hidden`. An absence assertion, so **record its exit code**
   and state that empty output is the passing result.
2. `.panes.diagram` declares **three** column tracks.
3. The ≤60rem single-column rule **still exists** — the regression guard for the change.

## `DEF-50` — settled: **measure and record. Do not raise the constant.**

### What is actually true, derived

Both `/graph/query` calls send `{ kinds: ["file"] }` and **no `limit`**:

| call | line | purpose |
|---|---|---|
| `postJson(GRAPH_QUERY_URL, token, { kinds: ["file"] })` | `app.js:1122` | seeds the **tree** |
| `postJson(GRAPH_QUERY_URL, token, { kinds: ["file"] })` | `app.js:1373` | seeds the **whole-project diagram** |

So both take `DEFAULT_QUERY_LIMIT` = **200** (`store.py:69`) against `MAX_QUERY_LIMIT` =
**5000** (`store.py:70`). The 47-file corpus has 45 containers, so **the cap has never
fired** and the tuning conversation has been about the wrong number.

### Two corrections to how this defect has been described

1. **It is not a silent truncation.** Both call sites already read the flag and tell the
   truth: the tree path binds `truncated = result.payload.truncated === true` (`app.js:1126`)
   and raises `#browse-banner`; the diagram path calls `noteDiagramTruncation(result.payload)`
   (`app.js:1384`). `GraphResult.truncated` exists for exactly this and the page honours it.
   **A project over 200 containers gets a smaller picture and is told so.** That is a
   calibration defect, not an honesty defect, and the evidence must not overstate it.
2. **The 2000-node ceiling is a different parameter.** `GRAPH_WHOLE_DEPTH` = 6 and
   `GRAPH_WHOLE_MAX_NODES` = 2000 (`app.js:120-121`) mirror `MAX_TRAVERSAL_DEPTH` and
   `MAX_SUBGRAPH_NODES` (`store.py:71-72`) and are pinned **verbatim against the server's
   own constants** by `test_the_whole_project_view_uses_the_server_caps_verbatim` (`:487`).
   They govern `/graph/subgraph`. The missing `limit` governs `/graph/query`. **Fixing one
   does not touch the other**, and a session that conflates them will edit a pinned
   constant for no reason.

### The disposition

The row is explicit — *"It does not authorise `limit: 5000`"*, and *"answering it is the
work rather than the constant."* So:

- **Measure.** Seed count against wall-clock and returned node count, at the shipped 200
  and at a larger figure, on a corpus big enough for the cap to fire. Record the numbers.
- **Record.** The measurement is the deliverable, in the evidence file and in the
  `DEF-50` register entry.
- **Changing the constant is a halt.** If the measurement says a specific number is right,
  that number is set by a **decision record**, not by this block. A 5000-seed traversal at
  `depth 6 / max_nodes 2000` is a performance question nobody has measured, and the honest
  answer may be a different view rather than a bigger one.

**The corpus problem is real and must be stated rather than worked around.**
`testdata/project/PlantLine` has 45 containers; the cap fires at 200. A synthetic corpus
of 200+ containers is **not** authorised by this row. If the executing session cannot
measure without building one, it **records `BLOCKED: <reason>` against that measurement**
and delivers the rest of the block. A fabricated pass is worse than a labelled gap.

## Exit criteria

1. `grep -inE 'legend'` over `index.html` and `app.js` **finds the legend** — the inverse
   of the exit-1 that opened the row. **Record the exit code before and after.**
2. The legend covers all four `GRAPH_EDGE_KINDS` including `declares`, plus `file` and
   `pou`, with colours read from the style array rather than transcribed.
3. `app.js` no longer hides `#tree` when the diagram is on; `.panes.diagram` declares three
   column tracks; the ≤60rem rule survives.
4. Every new test is named in the evidence **beside the change it pins**, per §6.4.
5. `DEF-50` — the measurement is recorded, or `BLOCKED:` with its reason. `DEFAULT_QUERY_LIMIT`,
   `MAX_QUERY_LIMIT`, `GRAPH_WHOLE_DEPTH` and `GRAPH_WHOLE_MAX_NODES` are **unchanged**;
   assert that by derivation.
6. The evidence states plainly that the layout claims are **source-regex claims, not
   runtime observations**.
7. Preflight exits 0. The row is ticked by `close-block.ps1`, never by hand.
8. `proof:` is set **by hand and last**, and the turn is **not** ended between setting it
   and the tick — that window is reverse-drift.

## Halt conditions

- Any change to `DEFAULT_QUERY_LIMIT`, `MAX_QUERY_LIMIT`, or the two mirrored subgraph
  caps → halt and take a record.
- Any change under `backend/app/ui/vendor/**` → halt; `0041`'s digests are pinned.
- Any change to a request or response **schema** → frozen envelope, halt.
- Any file under `frontend/**` → frozen, halt.
- Any edit under `backend/app/graph/**` → that is lane `L1`, not this row's lane. Halt.
- **This brief does not confer `OBSERVED:`.** No hand-written `OBSERVED:` line may appear
  in this block's evidence (`run-block` §6 — the designation is conferred by the plan and
  is never self-declared). If the executing session concludes the layout cannot be
  honestly evidenced without driving the page, it halts and says so.
- Styling a node kind that has no rule today (`method`, `class`, `function`) → new design,
  out of scope, halt or leave as a candidate.

## Out of scope — named and left

- Making the legend interactive (filtering by kind).
- Any change to which edge kinds the diagram fetches — `GRAPH_EDGE_KINDS` is pinned at
  `:456` and its four members are settled.
- The three edge kinds with no producer at all (`sql_touches`, `tag_bind`,
  `network_exchange`) — that is `P8-E`, and a legend must **not** list them.
- `DEF-52` and the token budget — `P8R-B`.
- The `/settings` stub, still 17 lines persisting nothing.
