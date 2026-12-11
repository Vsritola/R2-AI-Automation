# P16R-K — the L1 lane: TwinCAT's own `<ST>` form survives the round trip, the persist re-read degrades per file, and a complete result carries no capped marker

```yaml
block: P16R-K
lane: L1                  # backend/app/graph/**, backend/app/parsers/**, backend/app/context/** -- STRICTLY SERIAL, ONE writer, no skill or subagent fan-out; never auto (0080)
dep: [P16-M]
autonomy: ping
model: fable-5            # 0161 D22: safety-critical (the apply/serialization gate, run-block section 5)
records: ["0161 D1", "0161 D18", "0161 D22", "0158 D2", "0158 D3", "0125 D3", "0124 D2", "0020 D6", "0085 D6"]
read_set:
  docs/verification/review-p16/FINDINGS.md: [71, 400, 1925, 2191]   # the answered sheet; the P16-M9 section whole -- :1925 is its heading and :2191 its last sentence; P16-M10 opens at 2192
  backend/app/parsers/twincat_unwrap.py: all
  backend/app/graph/project_walk.py: [280, 400, 485, 520]      # _decode_source_text's unguarded read_bytes :318, _network_scans :328, _persist :364 -- AND the parse loop at :490-511 whose _unreadable_warning handler (P15A-02) ALREADY degrades a deletion caught at parse; X2's pin must fail past it
  backend/app/context/sources.py: [280, 380]                   # _edges_among; select_pool
  backend/app/apply.py: [400, 480]                             # prove_round_trip ONLY (:437). _check_replacement is NOT here
  backend/app/parsers/serializer_twincat.py: [60, 80, 190, 300, 356, 392]   # WHERE X1 ACTUALLY LANDS: _check_replacement :193 (its _CDATA_TERMINATOR rule is what lets '<' through once a block is cdata_wrapped), rewrap :237, its only call at :283, encode_block_text. READ-ONLY for this row unless the rewrap pins move, in which case say so and add it and test_serializer_twincat.py to write_set
  backend/tests/parsers/test_twincat_unwrap.py: all
  backend/tests/parsers/test_serializer_twincat.py: [1, 80, 560, 626]
  backend/tests/test_walk_degradation.py: [1, 60, 114, 133, 353, 392]   # warning_rows, and the existing walk-to-parse degradation pin that X2's new one sits beside and must NOT duplicate
  backend/tests/test_context_pool_batches.py: [220, 310]        # the two capped-is-True pins that move
  backend/tests/test_public_corpus.py: all                      # the golden that WILL move (P16M11-10)
  docs/decisions/0158-p16-r2s-gate-the-seed-set-is-capped-rather-than-refused-the-context-builder-is-fixed-with-it-and-the-brief-returns-to-fable.md: [60, 220]   # [60,140] stopped 22 lines BEFORE Decision 2 (:162), the rule X3 must quote and amend, and before Decision 3 (:190), which the records list also cites
  docs/decisions/0125-p15r-d-the-declaration-is-delivered-or-nothing-is-sent.md: [107, 140]   # D3: the marker's meaning X3 names beside the amended rule (P16M12-05 cites :132)
  docs/decisions/0124-p15r-c-serialization-gate-an-ending-less-block-takes-the-containers-dominant-ending.md: [64, 78]   # D2 (:64-77): the change lands at classify time, not in the serializer -- cited in records and unread until now
write_set:
  - backend/app/parsers/twincat_unwrap.py
  - backend/app/graph/project_walk.py
  - backend/app/context/sources.py
  - backend/tests/parsers/test_twincat_unwrap.py
  - backend/tests/parsers/golden/
  - backend/tests/test_walk_degradation.py
  - backend/tests/test_context_pool_batches.py
  - backend/tests/test_public_corpus.py
  - testdata/
  - docs/decisions/
  - docs/verification/evidence/v2-p16r-k-l1-unwrap-and-marker.txt
forbidden:
  - backend/app/apply.py
  - backend/app/graph/store.py
  - backend/app/parsers/st_parser.py
  - backend/app/sitl/
  - backend/app/routes/
  - backend/app/executor.py
  - backend/app/ui/
  - contracts/
  - frontend/
  - scripts/
  - .github/
facts:
  - id: F1
    claim: "_TAG_RE admits a CDATA block only when <![CDATA[ follows <Implementation> immediately, so TwinCAT's own <ST><![CDATA[ form is captured as a plain block whose content IS the <ST> element; nothing in backend/app names the element (P16M9-01; the passing form of the absence check is zero with exit 1)"
    at: 64e5148
    rederive: 'grep -n -e "block_cdata_tag" backend/app/parsers/twincat_unwrap.py; grep -c -e "<ST>" backend/app/parsers/twincat_unwrap.py; grep -rl -e "<ST>" backend/app | wc -l'
  - id: F2
    claim: "_persist re-reads every file for the network scan with an unguarded read_bytes, one seam past P15A-02 (P16M9-02)"
    at: 64e5148
    rederive: 'grep -n -e "raw = path.read_bytes()" backend/app/graph/project_walk.py'
  - id: F3
    claim: "_edges_among ORs every pair request's truncated into capped, so a pool over the cap with one edge across a chunk boundary carries the marker on a complete result (P16M9-03); the two pins at test_context_pool_batches.py pin the over-report (P16M9-13)"
    at: 64e5148
    rederive: 'grep -n -e "capped = capped or result.truncated" backend/app/context/sources.py; grep -n -e "assert capped is True" backend/tests/test_context_pool_batches.py'
  - id: F4
    claim: "the unwrap golden set holds no real-format (<ST>-wrapped) fixture: FB_PUMP_BLOCKS is the hand-authored direct-CDATA shape (P16M9-14); the vendored public corpus is the other shape, 64 files"
    at: 64e5148
    rederive: 'grep -n -e "FB_PUMP_BLOCKS = \[" backend/tests/parsers/test_twincat_unwrap.py; grep -rl -e "<ST><!\[CDATA\[" testdata --include=*.TcPOU | wc -l'
exit:
  - id: X1
    claim: "The unwrap recognises <Implementation>, whitespace, <ST><![CDATA[...]]></ST>, whitespace, </Implementation>: the block's body is the CDATA content, cdata_wrapped is true, the <ST> wrapper and the whitespace are unchanged bytes outside the block, and the text door lands inside the CDATA section; rewrap of a real export writes a container TwinCAT reads (the <ST> element present, count 1 before and after) and prove_round_trip (apply.py:437) and _check_replacement (serializer_twincat.py:193, called from rewrap at :283) pass for the right reason -- neither is in apply.py's _check_replacement, which does not exist"
    proof: a real-format fixture with its golden under backend/tests/parsers/golden/, driven through unwrap, rewrap, re-unwrap, _check_replacement and the parser; P16-M9's probe D1 re-run as a test; mutate-the-pin (restore the old alternative) recorded. **WHERE THE FIXTURE GOES:** reference a vendored file in place (ClockGenerator.TcPOU, probe D1's own subject) or write a new one under testdata/st/ -- NEVER under testdata/public/, whose bytes are pinned by test_public_corpus.py:73-96 (containers 114 and 21) under 0093's vendor rule; a file added there moves those counts for a reason that has nothing to do with this fix
  - id: X2
    claim: "A file that vanishes or fails to read between walk and the network scan degrades to a per-file warning row and the ingest completes with the index consistent (P15A-02's rule one seam over)"
    proof: the read must fail on _PERSIST'S RE-READ, not at parse: a Path.read_bytes fake that raises for the victim only AFTER the parser has read it once (or a monkeypatched _decode_source_text), asserting ingest_project returns, files_indexed unchanged, the warning row present and no network_exchange edge lost for the other files; mutate-the-pin restores the bare read. A pin worded as *deletes a file after the walk and before _persist* is satisfied by P15A-02's EXISTING handler at project_walk.py:490-511 and passes on the unfixed code -- pinning nothing
  - id: X3
    claim: "_edges_among reports capped only when a pair's own seed set was cut (which the chunking makes impossible) or a marker that names what was cut; a pool over MAX_SUBGRAPH_NODES with nothing cut previews with no capped sentence; the two capped-is-True pins move to the true rule; the record amends 0158 D2's rule in its own words and names 0125 D3's marker meaning beside it (P16M12-05)"
    proof: test_context_pool_batches.py at a cap of 4 over its pool asserts capped False with all 12 edges returned; the True case is asserted through the SINGLE-REQUEST branch (sources.py:282-290, seeds at or under the cap whose neighbours exceed it, returning result.truncated directly) -- the pairwise branch (:292-315) chunks to at most 2*half <= cap and so cannot be cut, which is X3's own premise, and SubgraphResult exposes no seed-cut signal while store.py is forbidden. Both existing pins (:238, :296) become False; mutate-the-pin recorded
  - id: X4
    claim: "test_public_corpus.py's golden moves as expected and the evidence says why (P16M11-10): the vendored corpus now parses its implementations from inside the <ST> element; the parsed POU chunk no longer carries the element's two lines"
    proof: the golden diff quoted; a grep for '<ST>' over the parsed chunks exits 1
  - id: X5
    claim: "The decision record (0020 D6: the apply/serialization gate) names the new alternative, the byte-preservation rule for the wrapper, the per-file degradation, and the amended capped rule, quoting 0158 D2 before amending it; no public method is added to GraphStore and store.py is untouched"
    proof: the record's path; git diff --name-only shows no store.py
evidence: v2-p16r-k-l1-unwrap-and-marker.txt
```

## What this block is

Every real TwinCAT export puts its code inside an `<ST>` element the unwrap does not recognise
(64 vendored files, 494 blocks), so an apply to a real file would delete the implementation or
be refused while the byte-faithfulness proof passes. Lane L1, one writer, and the apply gate is
`run-block` section 5's. The other two entries are the lane's residues from `P16-R1`/`R2`.

## Method

1. Re-run F1–F4; halt on drift. Read the `P16-M9` section whole (`FINDINGS.md` 1925-2191).
   `probes_m9.py` is **not in the evidence**: it is at
   `C:/Users/maddv/AppData/Local/Temp/claude/C--Users-maddv-Projects-R2-AI/59436c08-269e-45f0-8690-6fbedac61a87/scratchpad/probes_m9.py`
   (497 lines, untracked, named at `v2-p16m9-review-l1-context.txt:193-194`; present on
   2026-09-06). Re-run **D1**, whose output is pasted at that evidence's `:242-249` and which
   uses `ClockGenerator.TcPOU` alone. **Do NOT stage the v3.0.0 golden for D1** — that staging
   belongs to probe **D2d** (`:263`, a map persisted before `0124`), not D1. If the script is
   gone, re-run D1 as a test from the pasted lines.
2. Record first (X5). Then X1 (the unwrap and its fixture), X2 (the persist), X3 (the
   marker), X4 (the golden), mutating each pin.
3. Narrow scope: the parser, walk and context test modules in `write_set`, output to a file.
   Preflight; close. **No skill or subagent fan-out writes any of this.**

## Budget

`0161` D18. Estimate ~115k (reading ~40-45k: the twelve original ranges measure ~149,000
characters on their own, before the `serializer_twincat.py` and record ranges added above).
Under the 200k target; no split owed.

## Halt conditions

- Any edit to `apply.py`, `store.py` or `st_parser.py` (each forbidden here; a fix that
  needs one is a halt and a record). **`serializer_twincat.py` is the one to watch**: X1 is
  proved THROUGH it, and if the fix turns out to need an edit there, say so and add it and
  `test_serializer_twincat.py` to the write_set in the same breath — it is neither written nor
  forbidden today, which is the gap this line closes.
- A fixture written under `testdata/public/` (it moves `test_public_corpus.py`'s vendored counts).
- A new public method on `GraphStore` (the W5-F guard).
- Two failed mechanical attempts at any step (no elevation sentence: Fable 5).

## Carried in from `P16-M` (the review's findings, re-derived by hand 2026-09-06)

Measured in the session that applied the review, not taken from it.

- **`_check_replacement` is not in `apply.py`.** `grep -rn _check_replacement backend/app` returns
  `backend/app/parsers/serializer_twincat.py:193` (its definition) and `:283` (its only caller,
  inside `rewrap`). `apply.py` holds `prove_round_trip` at `:437`. The file X1 is proved through was
  in neither the read_set, the write_set nor the forbidden list.
- **`0158`'s decisions are at `:133`, `:162`, `:190`, `:220`, `:245`, `:281`.** The old read range
  `[60, 140]` ended before D2 — the rule X3 must quote and amend — and before D3, which the
  `records` list also cites.
- **X2's pin could pass on the unfixed code.** `project_walk.py` catches an `OSError` at parse and
  appends `_unreadable_warning` (`:511`, P15A-02); the unguarded re-read is `raw = path.read_bytes()`
  at `:318`, reached from `_network_scans` (`:328`) inside `_persist` (`:364`). A deletion "after
  the walk" is already degraded by the first handler.
- **`docs/plans/v2/P16R-K.md` is tracked and LF-only (CR=0) before and after this edit.**
- **Lane L1 stands**: nothing above adds a writer, and `serializer_twincat.py` is named read-only.
