# 0100 — The criterion-7 edge count is five rows on three node pairs, and the container FILE node's span is in the wrong coordinate system

- **Status:** Accepted
- **Date:** 2026-08-25
- **Decided by:** the operator, 2026-08-25, at the `P13-J` execution gate — one question,
  answered on the recommended option. That is the **sixth** consecutive gate where every
  question came back recommended (`0076`, `P9-H`, `P9-H2`, `0080`, `0099`, and now this).
  The question was put rather than decided in flight because `0099` decision 7 trap 4
  fixed an edge count **by value** and `P13-J`'s brief lists *"relaxing the expected edge
  count"* among its halt conditions; a number a record states by value is not a session's
  to move, even upward.
- **Block:** `P13-J`, lane L1. This record is authored inside that block rather than at a
  separate gate, because both findings are things the block's own measurements produced
  and `run-block` §2 requires a durable fact to be written in the session that found it.
- **Model:** Opus 5, the `0080` decision 5 default. Lane L1 is not on `run-block` §5's
  safety-critical list, so no frontier floor was triggered. No escalation was reached and
  no two-fix budget was spent — `0099` decision 4's licence to fix
  `network_exchange.py` was **never used**, and that file is unmodified by this block.
- **Helper agents:** none, and **the question was not put**, so this is not a decline to
  add to the run `0097` recorded. The session's own system prompt forbids the Agent tool
  unless the operator asks for it, which settles the question before it can be asked —
  the `0063` precedent, followed at `0099` for the same reason. Ultracode was ON and does
  not override it. Every measurement in this record was run by the executing session
  itself.
- **Supersedes / amends:**
  - **Amends `0099` decision 7 trap 4 and `P13-J`'s exit criterion E6**, both of which say
    the drill asserts **three** `network_exchange` edges. The product writes **five**.
    Decision 1 below records the correction and why the reasoning behind the number was
    right while the number was not.
  - **Amends nothing else.** No HTTP path moves, no contract schema changes, no enum gains
    a member, no frozen module is edited, and no store method is added.
  - **Does not amend `0016`.** The resolution ladder behaved exactly as `0016` Q9 and Q10
    specify throughout; decision 2's finding is upstream of resolution, in the parser.

---

## Decision 1 — five edge rows on three node pairs, not three edges

**What the record said.** `0099` decision 7 trap 4:

> *"The two GVL file nodes, the two `MAIN_*` POU nodes and the two `IO_Bridge` POU nodes
> are three separate pairs, and the drill asserts **three** edges by value."*

**What the product does**, measured through `ingest_project` over `testdata/multiplc` at
this block:

```
CellController_PLC:IO_Bridge.TcPOU    -> LineController_PLC:IO_Bridge.TcPOU    ecat_bridge / bidirectional / peer=LineController_PLC
CellController_PLC:MAIN_Cell.TcPOU    -> LineController_PLC:MAIN_Line          ads         / read          / peer=LineController_PLC
CellController_PLC:NVL_LineData.TcGVL -> LineController_PLC:NVL_LineData.TcGVL nv          / subscribe     / peer=LineController_PLC
LineController_PLC:IO_Bridge.TcPOU    -> CellController_PLC:IO_Bridge.TcPOU    ecat_bridge / bidirectional / peer=CellController_PLC
LineController_PLC:NVL_LineData.TcGVL -> CellController_PLC:NVL_LineData.TcGVL nv          / publish       / peer=CellController_PLC
```

**Five rows. Three unordered node pairs.**

**The trap's reasoning was right and its arithmetic was not.** "Three separate pairs" is
correct and is the thing trap 4 exists to protect: `edges` is keyed `(src, dst, kind)`
and `to_edges` merges anything sharing a pair, so two transports declared on one node pair
would collapse into a single row and B1's three-transport coverage claim would quietly
become one-third smaller. That hazard is real and the fixture avoids it.

What the trap did not account for is that **two of the three transports emit both ends**,
and `edges` stores one row per *ordered* pair:

- `extract_netvar_exchanges` emits the publisher's edge naming the subscriber's project
  **and** the subscriber's edge naming the publisher's — its own docstring says so in
  terms, *"so an impact query reaches the remote end from either side"* — so one NetVar
  pair is **2** rows.
- `extract_ecat_exchanges` does the same for a bridge: **2** rows.
- `extract_ads_exchanges` emits from the caller only, the peer being found by resolving
  the symbol: **1** row.

2 + 2 + 1 = **5**, across 3 unordered pairs.

**This was not a new discovery, and that is the strongest part of the case.** `P13-I`
pinned exactly this arithmetic on hand-built inputs of exactly this composition, and the
assertion has been green since `578f2b5`:

> `backend/tests/graph/test_network_exchange.py:345`
> `assert len(edges) == 5, "two NetVar ends, two bridge ends, one ADS caller"`

So the correction is not a session's reading of ambiguous behaviour. It is the number the
previous block already measured, already asserted, and already shipped, restated against a
real ingest.

**The decision: the drill asserts both numbers, by value.** `test_criterion_7.py` asserts
the full five-row table above — every `protocol`, `direction` and `peer_project` as a
literal, never `is not None`, because `0010` records that an impact query which cannot
name them is not usable evidence — **and** separately asserts that the rows fall on
exactly **three** distinct unordered node pairs. The second assertion is trap 4's real
content, kept intact and now stated in the units the trap meant.

**Why this is not the halt condition it resembles.** `P13-J`'s brief forbids *"relaxing
the expected edge count"*, and rightly: relaxing a count is how a drill is made to pass.
This moves the count the other way. Five is strictly harder to satisfy than three, and the
pair assertion the original number was standing in for is kept alongside rather than
replaced, so nothing the record was protecting is given up. It was still put to the
operator rather than decided in flight, because the difference between "tightening" and
"relaxing" is a judgement the session making the change is the worst-placed party to make.

## Decision 2 — a container's FILE node span is in unwrapped coordinates while its unit nodes are in container coordinates

**Found by this block's fixture, in a tree this block may not write.**

`_owning_node` in `network_exchange.py` picks *"the narrowest node whose span contains
`line`"* and its docstring states the intent plainly: *"a `.TcGVL` yields only its `FILE`
node …; a POU body's owner is the POU."* For every POU-owned construct in the new fixture,
the owner came back as the **FILE** node instead.

**The cause, measured rather than inferred.** In `st_parser._parse_container`:

```
st_parser.py:704   total_extracted_lines = max(1, len(lines))          # lines = the UNWRAPPED ST
st_parser.py:705   file_span = Span(start_line=1, ..., end_line=total_extracted_lines, ...)
```

`lines` is the *extracted* text — the ST unwrapped out of `<Declaration>` and
`<Implementation>` — while every unit node's span is resolved back into **container**
coordinates through `line_map.resolve_span`. The FILE node of a TwinCAT container is
therefore the only node in the file whose span is in a different coordinate system from
its siblings'.

**It is pre-existing and repository-wide, not something the fixture created.** Measured
across the committed corpus at this block:

| Container | container lines | FILE node span | unit node span |
|---|---|---|---|
| `testdata/project/.../FB_Debounce.TcPOU` | 21 | 1–14 | `FB_Debounce` 4–17 |
| `testdata/project/.../MAIN.TcPOU` | 28 | 1–21 | `MAIN` 4–24 |
| `testdata/st/FB_Pump.TcPOU` | 88 | 1–64 | `FB_Pump` 4–60 |

**The consequence, and why it is a coin-flip rather than a wrong answer.** For a
single-unit container the two spans have the **same width** — the line map shifts the unit
by a constant and the unit covers the whole extracted body — so `_owning_node` reaches its
tie-break, which is `node.id`, a hash. Which node owns a network construct in a
single-unit container is therefore decided by a hash comparison. It is deterministic for
any given file and arbitrary across files. `FB_Pump.TcPOU` shows the other case: a
container with methods gives its POU a genuinely narrower span (4–60 inside 1–64), and
there the POU wins on width as intended.

**What it costs criterion 7: nothing, and the evidence says so rather than glossing it.**
The impact query names the remote reader as `CellController_PLC:MAIN_Cell.TcPOU` — the
calling **file** node — instead of `CellController_PLC:MAIN_Cell`, the calling POU. The
criterion asks that the query *"names the remote reader"*, and a file node carrying the
reader's file name and its project does name it. The granularity is coarser on the
reading side than it could be; the answer is not wrong. The other endpoint is unaffected:
the ADS edge's `dst` is the POU node `MAIN_Line`, because that node is found by resolving
the symbol against the peer project's node set rather than by span containment.

**The decision: recorded as a finding and promoted to a candidate. Not fixed here.**

1. **The cause is in `backend/app/parsers/**`, which `P13-J`'s brief makes forbidden**,
   with the brief's own instruction that *"a parse gap this block exposes is a FINDING,
   not this block's diff."*
2. **`0099` decision 4's two-attempt licence does not fire.** It permits editing
   `network_exchange.py` only *"for a defect the fixture demonstrates"* that makes the
   drill fail. The drill does not fail; the criterion is discharged. And `_owning_node`
   itself is behaving exactly as written — it is being handed inconsistent input.
3. **Teaching `_owning_node` to prefer a non-`FILE` node on a tie would be a workaround
   masking the real defect** in a second module, and would change edge endpoints for a
   feature that has no other coverage. Same shape as `P13-P`'s refusal to fix a
   `store.py` warning-reaper from outside `store.py`.
4. Changing the FILE node's span is a **node-id-invalidating** change in its own right —
   `derive_node_id` does not hash the span, but the golden fixtures pin spans and
   `test_public_corpus.py` pins `node_span_max` — so it needs its own gate, not an
   in-flight edit at the end of an unrelated block.

**Asserted by value in the meantime.** `test_criterion_7.py` asserts the reader is
`(CellController_PLC, "MAIN_Cell.TcPOU")` exactly. The day the parser is corrected, that
test goes red and names the change, which is the outcome a silent behaviour shift would
otherwise deny a later session.

## Consequences

- `testdata/multiplc/` is a **third sibling** under `testdata/`: 9 files, 6 parseable,
  all LF and pure ASCII under `.gitattributes`' `testdata/** -text`. Its README records
  its own provenance under `0006`'s clean-room rule, its census, and the four silent-zero
  traps.
- **The scanner is wired.** `project_walk._persist` now calls `build_network_edges` after
  `resolve_references` returns, through the existing `upsert_edges`. Before this block
  `build_network_edges` had exactly one caller in the repository and it was a test.
  `BLUEPRINT_V2_5.md:102`'s `[v1.0: shipped]` against the multi-PLC bullet — which `0099`
  decision 9 recorded as untrue of the *product* — is true from this commit. The blueprint
  is still not edited.
- **The wiring's blast radius is zero, measured on every run.**
  `test_an_existing_corpus_gains_no_network_edges` ingests `testdata/project/PlantLine`
  and both vendored corpora and asserts no `network_exchange` edge appears in any of them.
  `0094` decision 7's table is a claim about one moment; this is that claim re-asked of
  the product continuously.
- **A new candidate** is added to `PROGRESS.md`'s "Candidates — named, not yet owned" for
  decision 2's parser finding, on the precedent of `P13-P`'s warning-reaper bullet. Adding
  it is `CLAUDE.md`'s Scope rule — *"it becomes a candidate row in `PROGRESS.md`, not this
  block's work"* — and is the reason `P13-J`'s `PROGRESS.md` bound to "cross-references
  only" is not read as forbidding it.
- **`MILESTONE_2_MASTER_OUTLINE.md` §5 row 7** moves from *"none — unreachable in the
  slice"* to the block and evidence that discharge it, per `0099`'s Consequences. The
  criterion text itself is unchanged.
- **`OBSERVED:` remains not conferred** (`0099` decision 8). Criterion 7 is fully
  automatable and is asserted by tests; no `OBSERVED:` line appears in this block's
  evidence.

## What this record does NOT decide

- **Whether the FILE node's span should be corrected, and to which coordinate system.**
  Decision 2 records the finding and refuses to route around it. The fix touches the
  parser, the golden fixtures that pin spans, and `test_public_corpus.py`'s
  `node_span_max` pin, and it belongs to its own gate.
- **Whether `_owning_node`'s tie-break should prefer a unit node over a file node.** That
  is a candidate repair for decision 2's finding and inherits its gate; it must not be
  taken as a standalone tidy-up, because it would change edge endpoints on the only
  feature that has no second source of coverage.
- **Whether the ingest should re-derive cross-project edges on a single-project
  re-ingest.** `0099` decision 2 recorded that limitation and it stands unchanged: phase
  2's scope is the ingest set and `ingest_project` walks one root, so a cross-project edge
  is derived only when both projects are in the same walk.
- **Anything about `P13-H`, `P13-K`, `P13-L` or `P13-M`.** Their briefs are owed to their
  own gates.
