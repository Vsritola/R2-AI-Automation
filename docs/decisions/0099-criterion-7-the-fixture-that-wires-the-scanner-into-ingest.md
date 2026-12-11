# 0099 — Criterion 7: the fixture that wires the scanner into ingest, and the feature the blueprint already called shipped

- **Status:** Accepted
- **Date:** 2026-08-25
- **Decided by:** the operator, 2026-08-25, at the `P13-J` authoring gate — opened
  immediately after `P13-I` closed at `c3ef4a4`, with the board at `PASS: 115 rows`, the
  working tree clean, the ledger at zero live `OPEN` entries and **twenty-three**
  LOCAL-ONLY commits unpushed under `0095`. Four questions were put in one block and
  **every one came back on the recommended option** — the fifth time that has happened
  (`0076`, `P9-H`, `P9-H2`, `0080`, and now this gate). **Every answer is binding**
  (`0080` decision 3); the executing session transcribes them and does not re-put them.
- **Block:** the gate itself is not a block. It authors one brief —
  `docs/plans/v2/P13-J.md` (lane L1) — which executes in its own fresh context per
  `run-block` §1.3 as `0085` decision 2 amends it.
- **Model:** Opus 5, the `0080` decision 5 default, for the gate. `P13-J` is routed the
  same way: lane L1 is not on `run-block` §5's safety-critical list, so the frontier
  floor is not triggered. No escalation was reached; no two-fix budget was spent.
- **Helper agents:** none, and **the question was not put**, so this is not a decline to
  add to the run `0097` recorded. The gate session's own system prompt forbids the Agent
  tool unless the operator asks for it, which settles the question before it can be
  asked — the `0063` precedent, recorded there deliberately so a later session does not
  inflate a count from a question nobody put. Ultracode was ON and does not override it.
  Every sweep in this record was run by the gate session itself.
- **Supersedes / amends:**
  - **Amends nothing frozen.** No HTTP path moves, no contract schema changes, no enum
    gains a member, and this record writes no product code.
  - **Adopts `W5-I`'s design**, exactly as `0094` decision 6 adopted `W5-G`'s for
    `P13-I`. `docs/plans/w5/W5-I-criterion-7-fixture.md` is a tracked, on-disk brief for
    precisely this work, written when `W5-I` was a live row and left in place when the
    row was cut. Decision 3 below re-derives its technical content against `c3ef4a4` and
    adopts it; its **process** content is dead and is named as dead.
  - **Discharges `0094` decision 11's deferral for `P13-J`.** That record declined to
    author this brief at the Phase 13 continuation gate on the stated ground that
    *"`P13-J`'s fixture is shaped by what `P13-I`'s extractors actually accept."* They
    now exist and are read. This is the gate that decision named.
  - **Assigns the wiring that `P13-I`'s evidence anticipated and no record owned.**
    `ev:v2-p13i-network-exchange.txt@578f2b5` §10: *"the module is not yet wired into
    any caller… A later block that wires it may change the input type without touching
    anything frozen."* Decision 2 makes `P13-J` that block.
  - **Does not supersede `0081` decision 2.** Criterion 7 remains re-added at 2.0.0;
    this record is how it gets discharged, not a change to when.

---

## Context — what the gate found before it asked anything

`P13-J` is the last piece of `0081` decision 3's **B1**: the `network_exchange` scanner
from the empty module (`P13-I`, closed at `578f2b5`), *then* criterion 7's two-project
fixture and drill. The criterion is quoted verbatim in `MILESTONE_2_MASTER_OUTLINE.md`
§5 row 7 (`:335`) and in `0068` decision 2:

> **Criterion 7:** *"Two-project NetVar/ADS fixture shows a `network_exchange` edge;
> symbol-rename impact query names the remote reader."*

`0094` decision 7 raised this fixture from a nice-to-have to the criterion-7 gate it was
always specified as, because **neither corpus holds a single ADS call or NetVar
declaration** and the vendored tree has no `.tsproj`/`.xti` at all. This fixture is the
sole end-to-end proof the feature will ever have before the acceptance drill.

The gate then measured one thing more, and it changed what the block is.

## Decision 1 — the gate's answers, transcribed and binding

Four questions, one block, all four answered on the recommended option.

| # | Question | Answer |
|---|---|---|
| A | The scanner exists but nothing in the product calls it. Does `P13-J` connect it to the ingest, or leave that to a later block? | **A1 — wire it, in this block.** |
| B | The scanner recognises three transports. How many must the fixture exercise? | **B1 — all three, plus the negative case.** |
| C | If the fixture makes the drill fail because the scanner is wrong, what does the session do? | **C1 — fix it, two attempts, then halt.** |
| D | How is the session split? | **D1 — author the brief, operator resets the context, then execute.** |

Decisions 2 through 4 are those answers with their reasoning and their costs. Decisions 5
through 9 are fixed by this record rather than left to the executing session, because
each decides what the artifact *means* rather than how it is typed.

## Decision 2 — the scanner is not wired into the product, and `P13-J` wires it (A1)

**The finding, measured at the gate rather than assumed, at `c3ef4a4`.**
`build_network_edges` — the module's own stated entry point, *"the edges one ingest set's
phase-2 pass should write"* — has **exactly one caller in the repository, and it is a
test**:

```
$ grep -rn -e build_network_edges --include=*.py backend/ \
    | grep -v -e '^backend/app/graph/network_exchange.py' | cut -d: -f1 | sort -u
backend/tests/graph/test_network_exchange.py
```

Nothing under `backend/app/` imports `network_exchange` at all. `builder.py` does not
name it; `project_walk.py` does not name it; `routes/ingest.py` does not name it. A real
ingest of a perfect fixture today therefore writes **zero** `network_exchange` edges.

**This is not a defect `P13-I` introduced.** That block's brief put `builder.py` in its
`forbidden` list — *"W5-F's output — consume the phase-2 pass, do not revise it"* — so
the wiring was outside its diff by construction, and its evidence said so on its face
(§10, quoted in the header above). What no record did was **assign** the wiring. It sat
between two blocks, anticipated by both and owned by neither, which is the shape a
frozen surface acquires a hole in.

**The decision: `P13-J` wires it, and the seam is `backend/app/graph/project_walk.py`.**

That module is where both halves already meet. `_persist` (`:286`) holds `results` —
every `ParserResult`, each carrying its repository-relative `source_file` — and computes
`build_results` (`:308`), whose nodes carry the parser-derived `GraphNode.project`. It
already opens the writer, runs phase 1, calls `resolve_references`, and closes in
`finally`. `build_network_edges` is handed the same node set immediately after phase 2
returns and its edges go through the **existing** `GraphStore.upsert_edges`. No store
method is added. `builder.py`, `store.py`, `models.py`, `schema.py`, `identity.py` and
`routes/ingest.py` are untouched, and the brief proves that with an empty diff and a
recorded exit code rather than asserting it.

**Why the alternative was rejected.** The two other options — fixture-and-drill only,
with the wiring as a new row or as a recorded gap — would have discharged criterion 7
with a drill that calls the scanner directly. `W5-I`'s brief refuses that in terms, and
its reason is the right one:

> *"Ingest both projects through the real pipeline… **Not** by hand-inserting nodes: the
> criterion is about the pipeline, and a drill that bypasses it proves nothing about the
> product."*

`P13-I` already proved the criterion-7 **shape** at unit level on hand-built inputs
(`test_criterion_seven_impact_query_names_the_remote_reader`,
`test_criterion_seven_query_uses_the_partial_index`), and its own exit criterion E5 says
in terms that *"the full drill with real fixtures is `P13-J` and is NOT claimed here."*
Repeating the unit-level proof against files on disk would add a fixture and no
guarantee. The whole difference between the two options is whether the product does it.

**The cost, stated rather than hidden.** The block grows by roughly forty lines of
product code plus the tests that pin them, and it changes what **every** ingest does.
That change is bounded by measurement, not by hope: `0094` decision 7's table — zero
`ADSREAD`, zero `ADSWRITE`, zero `ADSRDWRT`, zero `NETVAR` across `testdata/public/**`
and across `testdata/**` excluding `public` — means the wiring adds **zero edges** to
both existing corpora, and the brief re-derives that table at session open rather than
trusting it. If it has changed, that is a halt worth taking.

**A second cost, named because it will otherwise be rediscovered as a bug.** Phase 2's
scope is the ingest set, and `ingest_project` walks **one** root. A cross-project edge is
therefore derived only when both projects are inside the same walk. Re-ingesting one
project alone will not re-derive its edges into the other, exactly as `network_exchange`'s
own docstring already says of any peer outside the scan set. This is a recorded
limitation of the same family as the FK constraint on `edges.src`/`dst` — **not a thing
to route around**, and not this block's to fix.

## Decision 3 — the fixture exercises all three transports plus the negative (B1)

`W5-I`'s fixture-design table is adopted, and extended by one row. The four constructs,
each with the reason it is there:

| Construct | Why it is in the fixture |
|---|---|
| A NetVar publisher list in project A and a subscriber list of the same name in project B | The declaration-level path, and both `NetworkDirection` values |
| An `ADSREAD` with **literal** NetID, port and symbol targeting a POU in the other project | The call-level path with literal extraction — the half no `attrs` entry can carry |
| A `{attribute 'TcLinkTo' := '…'}` mapping in each project naming the same link path | The EtherCAT bridge path, `BIDIRECTIONAL` by construction |
| One **non-literal** ADS call — a variable NetID | Proves the refusal. A fixture with only resolvable cases cannot prove that the scanner declines to guess |

The third row is the extension. `W5-I` predates `P13-I` and its table named two
transports; `P13-I` built three extractors, and `0094` decision 7 makes this fixture the
only end-to-end coverage any of them will ever get. Leaving `extract_ecat_exchanges`
with unit tests alone would leave a third of the shipped feature permanently unexercised
against a real ingest. The cost is a few more fixture files.

**The negative is an assertion about silence, and silence is easy to fake.** `0016` Q10
and `network_exchange`'s docstring both require that a non-literal ADS target yields **no
edge and no warning** — the same treatment every unresolvable reference gets, because one
warning each would flood `ingest_warnings` and make acceptance criteria 2 and 6
unfalsifiable. The drill therefore asserts the edge count **by value** and asserts that
the ingest's warning set names no call site, rather than asserting a non-empty result and
calling it proof.

## Decision 4 — a scanner defect the fixture exposes is fixed here, two attempts, then halt (C1)

`W5-I` routed a failing drill back to `W5-G`: *"If the drill fails because
`network_exchange.py` is wrong, that is a **halt and hand back to W5-G**, not a fix
here."* That instruction cannot be followed. `W5-G` is `cut` and `P13-I` is `done`; there
is no open block to hand a defect back to, and the next-nearest owner is a new row, a new
gate and a new session for what may be a two-line fix.

**So `backend/app/graph/network_exchange.py` is in `P13-J`'s `write_set`, bounded:**

1. The fix is permitted **only** for a defect the fixture demonstrates.
2. A unit test is added to `backend/tests/graph/test_network_exchange.py` that **fails
   before the fix and passes after**, and the evidence shows both.
3. **Two targeted attempts, then halt** — `CLAUDE.md`'s standing budget, not a new one.
4. **Weakening the drill is never a fix.** Asserting a non-empty result instead of naming
   the remote reader, deleting an assertion, or relaxing the expected edge count to make
   a number agree is a halt condition, not an option. `W5-I` said this and `CLAUDE.md`
   says it about every gate.

This is safe in the narrow sense that matters here: lane L1 is strictly serial, `P13-J`
is L1, and it is the single writer of that lane for its whole duration. It is **not** a
licence to revise the scanner's design. Adding a member to `NetworkProtocol` or
`NetworkDirection` remains a halt — they mirror the JSON schema exactly — and so does any
edit to `models.py`, `schema.py`, `store.py`, `builder.py`, `identity.py`,
`routes/ingest.py` or `backend/app/parsers/**`.

## Decision 5 — the fixture is a sibling, and the two existing corpora are untouchable

`0094` decision 11 is carried unchanged: **`testdata/project/**` remains untouchable —
one changed byte stops the paid recordings replaying** — and `0093`'s vendored corpus is
a sibling, never a modification, for the same reason plus its licence fence. The new
fixture is a **third** sibling under `testdata/`.

**Layout, fixed here because it decides whether the drill can work at all.** One walked
root holding two controller projects, each anchored by its own `.plcproj`:

```
testdata/multiplc/
  README.md                                  <- provenance and census, PlantLine's shape
  LineController_PLC/
    LineController_PLC.plcproj               <- the project anchor
    GVLs/NVL_LineData.TcGVL                  <- TcNetworkVariable := 'Publisher'
    POUs/MAIN_Line.TcPOU                     <- declares the symbol the cell reads
    POUs/IO_Bridge.TcPOU                     <- TcLinkTo, one end of the bridge
  CellController_PLC/
    CellController_PLC.plcproj
    GVLs/NVL_LineData.TcGVL                  <- TcNetworkVariable := 'Subscriber', SAME stem
    POUs/MAIN_Cell.TcPOU                     <- the literal ADSREAD, and the non-literal call
    POUs/IO_Bridge.TcPOU                     <- TcLinkTo, the same link path
```

Three facts make that layout the working one rather than a preference, each re-derived at
`c3ef4a4`:

- **`_derive_project` returns the name of the directory holding the nearest ancestor
  `*.plcproj`** (`st_parser.py:532`), so two sibling project directories under one walked
  root stamp **two distinct `GraphNode.project` values** — which is what "two projects"
  means to every extractor, all three of which skip a pair inside one project.
- **`resolve_references` derives its project scope from the ingest set's own nodes**, not
  from a parameter (`builder.py`, the `projects` tuple). One walk over a root holding two
  projects therefore resolves both in one phase-2 pass.
- **`walk_source_files` collects only `.TcPOU`, `.TcDUT` and `.TcGVL`**
  (`project_walk.py:53`), so the `.plcproj` and `README.md` files are inert: present for
  the project anchor and for provenance, never parsed.

**Provenance is not optional.** `testdata/project/README.md` records that its corpus is
synthesized and original under decision `0006`'s clean-room rule. The new fixture's
README says the same thing about itself, in its own words, with its own census.

## Decision 6 — the decode seam: one helper in `project_walk.py`, pinned by a parity test

`FileScan` requires the file's **text**, and `ParserResult` does not carry it — its field
list is `source_file`, `nodes`, `edges`, `warnings`, `line_map`, `stage`, `content_hash`,
`parser_name`, `parser_version` and nothing else. `LineMap` does not carry it either.
Something must read the bytes back.

**The decision: a small module-level decode helper in `project_walk.py`, mirroring
`st_parser._decode_text`'s ladder — `utf-8-sig`, then `cp1252`, then lossy `utf-8` — and
pinned by a test that feeds the same bytes to both and asserts an identical string.**

The rejected alternatives, and why:

- **Exporting the parser's ladder from `st_parser.py`.** That is a write into
  `backend/app/parsers/**`, which `P13-I` kept forbidden and which this block keeps
  forbidden for the same reason: a parse gap this block exposes is a *finding*, never
  this block's diff. One consistent rule beats a narrow exception.
- **Importing `_decode_text` directly.** It is private and takes a `LadderTracker` this
  module has no business constructing.
- **`read_text(encoding="utf-8-sig", errors="replace")`.** Silently different from the
  parser on any `cp1252` file, and the difference would surface as a span that does not
  resolve — a wrong answer wearing a working feature's clothes.

Six duplicated lines is a real cost and it is paid deliberately, because the parity test
turns the drift it risks into a test failure instead of a silent divergence. That is the
§6.4 bar met on its own terms: reversible, no public contract added, and the test that
pins it is named before the code is written.

## Decision 7 — the four fixture traps, decided here because each one silently yields zero edges

`network_exchange`'s docstring is explicit that *"a fixture written against any other
syntax yields **zero** edges, silently, by design."* Four specific ways that happens were
read out of the module at this gate, and each is fixed here rather than left to be
rediscovered as an unexplained empty result:

1. **The NetVar list name is the declaring file's stem**, not a name inside the pragma —
   so both projects must declare a GVL with the **same file name**. `NVL_LineData.TcGVL`
   on both sides. A pragma naming no role yields nothing: a list with no role has no
   `NetworkDirection`.
2. **The ADS symbol's leading segment must name a POU**, because `AdsReference.container`
   takes everything before the first dot (`network_exchange.py:301-306`) and a `.TcGVL`
   yields **only a `FILE` node** whose `name` is `Path(file).name` — extension included
   (`st_parser.py:573`). `'NVL_LineData.rLineSpeed'` can never resolve; `'MAIN_Line.rLineSpeed'`
   can. `P13-I`'s own `REMOTE_SYMBOL` is `MAIN_B.rActualSpeed` for exactly this reason.
3. **Ambiguity yields nothing, in silence** (`0016` Q9 — no fall-through past an ambiguous
   rung). The identifier the ADS symbol resolves through must fold to exactly **one** node
   across the other project, and the fixture asserts that count rather than assuming it.
4. **The three exchanges must land on three distinct node pairs.** `edges` is keyed
   `(src, dst, kind)` and `to_edges` merges anything sharing a pair — collapsing
   directions to `BIDIRECTIONAL` and resolving protocols by `PROTOCOL_PRECEDENCE`. Put two
   transports on one pair and the drill asserts a merged edge, and B1's coverage claim
   quietly becomes one-third smaller. The two GVL file nodes, the two `MAIN_*` POU nodes
   and the two `IO_Bridge` POU nodes are three separate pairs, and the drill asserts
   **three** edges by value.

One more, from the criterion's own wording and `W5-I`'s table: **the renamed symbol must
be *read* by the remote project, not merely declared there** — otherwise the impact query
passes trivially. The cell reads the line's speed; that is what makes the query's answer
mean something.

## Decision 8 — `OBSERVED:` is not conferred, the close is LOCAL-ONLY, autonomy is `ping`

- **`OBSERVED:` lines are NOT authorized for this block.** `W5-I` §3.2 refused the
  designation on the ground that criterion 7 is fully automatable and asserted by tests,
  and that reasoning is untouched. `run-block` §6 makes the designation the plan's to
  confer and never the executing session's to self-declare; **this record does not confer
  it**, and writing one is a halt condition.
- **The close runs LOCAL-ONLY** under `0095` — `docs/verification/GITHUB_PAUSED.md` is the
  machine-checked marker `close-block.ps1`'s gate 0 reads. No ledger entry, no push, no CI
  watch. RC-2, RC-3 and RC-4 are not suspended; they are rules about pushes and there is
  no push for them to govern. RC-1 binds throughout. Run `-WhatIf` first and **halt if it
  prints `PUSH` or `HALT`** when `LOCAL-ONLY` was expected. What is given up is the
  two-runner cross-check: preflight runs on this Windows machine only, and this block's
  fixture is byte-exact under `.gitattributes`' `testdata/** -text`, which is precisely
  the class of thing the ubuntu/windows cross-check exists to catch. That is a real loss
  and the evidence records it rather than glossing it.
- **Autonomy `ping`** — lane L1's floor; L1 is never `auto` (`0080` decision 3). A
  `PushNotification` is sent at close **and** at halt (`0085` decision 6), by the session
  rather than by `close-block.ps1`: the *Push when actions required* toggle covers
  permission prompts and questions, and a halt is neither.

## Decision 9 — the blueprint already called this shipped, and this block is what makes that true

`BLUEPRINT_V2_5.md:102` carries **`[v1.0: shipped]`** against the multi-PLC bullet and
points at `graph/network_exchange.py`. `P13-I` found that line, reported it rather than
editing it — the blueprint is read-only — and recorded that *"as of this block the claim
is true, which is the tidiest possible disposition."*

**It was not true, and the reason is decision 2's finding.** A module with no caller emits
nothing; the bullet's own sentence is *"so a symbol change in PLC A surfaces every network
reader in PLC B before code is applied"*, and until the wiring lands no ingest surfaces
anything. `P13-I`'s disposition was right about the module and wrong about the product,
and it is corrected here rather than left standing — the `SessionStart` precedent in
`CLAUDE.md`, where a wording that read as true and was carried forward false by four
consecutive handoffs is exactly the harm these records exist to prevent.

The blueprint is **still not edited**. It is read-only and `0077` decision 2's drift
disposition stands. What changes is that after `P13-J` the sentence is true of the
shipped tool, and this record is where a later reader learns that there was a window in
which it was not.

## Consequences

- `docs/plans/v2/P13-J.md` is authored in the same session as this record, and the
  `PROGRESS.md` row's `spec:` field is filled in the same commit so pointer and target
  land together. A second commit replaces the row's `spec:-` narrative with the SHA of the
  first, because a commit cannot cite its own SHA (RC-1 wants a SHA, not a path).
- `P13-J`'s `write_set` gains **`MILESTONE_2_MASTER_OUTLINE.md` §5 row 7, bounded to that
  row's Block and Evidence columns and its disposition text.** The criterion text itself
  is unchanged and is not this block's to change. The reason for including it: that table
  is the one place recording which acceptance criteria hold, its row 7 currently reads
  *"none — unreachable in the slice"*, and a block that discharges the criterion while
  leaving the register saying it is unreachable has published a contradiction. This is a
  named, bounded addition to what the row's one-line scope implies, and it is stated here
  so brief review can refuse it.
- **The wiring changes what every ingest does.** Measured to add zero edges on both
  existing corpora, re-derived at session open, halt on drift.
- The re-ingest limitation in decision 2 is a **new recorded limitation**, not a defect
  with an owner. If it should become one, that is a candidate row.
- After `P13-J`, `P13-L`'s `dep:` is one row closer to satisfied. `P13-H` remains
  unblocked and unstarted; the board has no priority field and lists NEXT in file order,
  so `P13-H` precedes `P13-J` in that listing and the operator's instruction is what
  ordered them.

## What this record does NOT decide

- **Whether the ingest should re-derive cross-project edges on a single-project
  re-ingest.** Decision 2 records the limitation and refuses to route around it. Fixing
  it means teaching phase 2 about files outside the walk, which is a graph-engine change
  with its own gate.
- **Whether a third corpus should be sought for network constructs.** `0094` decision 7
  said it is not `P13-I`'s work and left it a candidate, unowned. It is not `P13-J`'s
  either — this fixture is hand-authored by design.
- **`.tsproj` / `.xti` parsing.** The authoritative TwinCAT topology — publisher/subscriber
  boxes, AMS routes, bridge terminal wiring — lives there and v1 does not parse it. The
  scanner's known limitation is unchanged and this fixture does not pretend otherwise.
- **Anything about `P13-H`, `P13-K`, `P13-L` or `P13-M`.** Their briefs are owed to their
  own gates.
- **Whether `testdata/**` is a measurement instrument to be frozen or a fixture set to be
  corrected.** `0097` left that open behind `P13-F`'s four unplanted corpus defects, and
  this record adds a sibling rather than answering it.

## Determined by the records — carried, not re-litigated

- **Lane L1 is strictly serial, one writer ever.** `P13-J` is L1 and is the single writer
  of `backend/app/graph/**` for its whole duration. No skill or subagent fan-out writes
  L1; reads may fan out, writes may not.
- **`frontend/**` is frozen** (`0018`). This block does not touch it.
- **Evidence is machine-written**, digests are taken over the **staged blob** (`0060`), and
  a `RESULT` line restates output its own command produced at its own moment. Verify the
  assembled file **structurally** — section count, first and last line, each `RESULT` read
  against the output above it — and regenerate rather than patch on any disagreement.
- **`close-block.ps1` is the sole writer of a `done` tick** and of the closing commit.
  Never tick a row by hand.
- **Repository-relative paths only** (DEF-18, `0013`, `0016` Q8). An absolute path in a
  fixture, a test, a golden or an evidence file is a hard failure, invisible locally and
  breaking everywhere else.
- **Every editing tool is a flipper.** `testdata/** -text` means these fixture bytes are
  stored and checked out exactly as written, on both runners, so the line endings of every
  file this block writes are byte-counted in the session that wrote them — never checked
  with `git diff`, which is blind to the question.
