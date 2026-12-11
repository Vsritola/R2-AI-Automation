# 0170 — P16R-K: the unwrap reads TwinCAT's own `<ST>` form, the persist re-read degrades per file, and a complete pairwise result carries no capped marker

- **Date:** 2026-09-11
- **Status:** accepted
- **Block:** `P16R-K`, lane L1 (strictly serial, one writer, no skill or subagent
  fan-out), discharging four entries of the `P16-M` sheet under `0161` decision 1:
  `P16M9-01`, `P16M9-02`, `P16M9-03`, `P16M9-14`. Record first, then the module
  bodies, then the pins, same commit (`0126`'s shape, `0169`'s precedent). `0020`
  decision 6 requires the record because decision 1 changes what the
  apply/serialization gate reads and writes on every real TwinCAT export, and
  decision 4 changes what a frozen-envelope marker means.
- **Model:** Fable 5.1 (`claude-fable-5-1`), the brief's `model: fable-5` (`0161`
  decision 22); checked first on entry, no routing deviation. One session, solo:
  the prompt read *"solo no helpers"* and *"no fan-out"*, the prompt-forbids form, so
  the helper question was not put.
- **Base commit at authoring:** `435ee03` (HEAD, `ahead 1` of `51b2d35` by
  `P16R-J`'s RC-4 verdict). F1–F4 rederived clean before any edit, live and at
  `64e5148` through `precheck.py`: the CDATA alternative at `twincat_unwrap.py:76-77`
  and its branch at `:211-212`, zero `<ST>` in `backend/app` (grep count `0`, files
  `0`); the unguarded read at `project_walk.py:318`; the OR at `sources.py:309` with
  its two pins at `test_context_pool_batches.py:238` and `:296`; `FB_PUMP_BLOCKS` at
  `test_twincat_unwrap.py:91` and 64 `<ST>`-wrapped vendored containers.
  `probes_m9.py` present at its scratchpad path with the digest the M9 evidence
  names (`4622e966…eab70`, 497 lines) and re-run whole at HEAD before any edit:
  D1 reproduces line for line (`cdata_wrapped=False` on the implementation block,
  `<ST>` count `1` before the fill and `0` after, `_check_replacement` refusing `<`,
  two chunk lines carrying the element; the v3.0.0 golden deliberately not staged,
  so D2d reports skipped).
- **Amends / corrects:** **`0158` decision 2, its `truncated`-under-batching rule**,
  quoted in full in decision 4 below before it is amended; the rule's premise was
  false and the pin that held it (`0159` M11) pinned the defect. **Names `0125`
  decision 3's marker meaning** beside the amended rule (`P16M12-05`, `0161`
  decision 23 item 21). **Extends `0012`'s unwrap design** — the CDATA alternative,
  the plain alternative — with a third alternative; nothing in `0012` is
  contradicted. `0124` decision 2's consequence (a line map persisted before a
  classifier change is served until re-ingest) applies to decision 1 in the same
  words and is restated there rather than re-decided. **Corrects one proof line
  of the brief** (X4's *grep over the parsed chunks*, decision 5, on `0169`
  decision 3's precedent) and **extends the brief's write_set by one test
  module** (decision 6, on `0124` decision 4 and `0125` decision 4's precedent).
- **Related:** `0161` D1/D18/D22/D23 (items 21, 34, 37), `0158` D2/D3, `0159`,
  `0125` D3, `0124` D2, `0093` D3/D5, `0033` D5/D8/D9, `0020` D6, `0085` D6.

## The operator's answers, verbatim

`0161` decision 1, the carve table's row for this block:

> | `P16R-K` | The L1 lane and the unwrap: TwinCAT's own `<ST>` form, the persist
> re-read, the capped marker | **L1 — strictly serial, one writer** | **yes** /
> record | Fable 5 | 4 — `P16M9-01/-02/-03/-14` | ~115k |

`0161` decision 23, the three record-only items that this row's record was told to
carry:

> 21. **`P16M12-05`** (`0125:132`) — `0125` D3's marker meaning is **overtaken by
> `0158` D2, unnamed**. `P16R-K`'s record names both.

> 34. **`P16M9-13`** (`test_context_pool_batches.py:238`) — the two *capped is True*
> pins pin the over-report and move with `P16M9-03` in `P16R-K`.

> 37. **`P16M11-10`** (`test_public_corpus.py:73`) — that test pins the **current**
> parse of the `<ST>` form as golden, so it **will move when `P16R-K` lands**.
> Expected, not a defect.

## The defect class being closed

`twincat_unwrap.py`'s own docstring promises *a block's body captured literally,
`cdata_wrapped` true for a CDATA body*, and the apply gate's proof
(`prove_round_trip`, `apply.py:437`; `0033` decision 5) proves that every byte outside
the substituted range is unchanged. Both held on every fixture the gate had ever
seen, and every one of those fixtures was in a form TwinCAT does not write:

- **(a) the implementation element TwinCAT emits is not recognised** (`P16M9-01`).
  `_TAG_RE`'s CDATA alternative admits a block only when `<![CDATA[` follows
  `<Implementation>` **immediately**. Every real export carries `<Implementation>`,
  a newline and indentation, `<ST><![CDATA[…]]></ST>`, a newline and indentation,
  `</Implementation>` — 64 of the 70 vendored `.TcPOU` containers (all ten
  PackML, 54 of the 60 Atlanta; the other six are network-list programs whose
  element is `<NWL>`, not Structured Text), 494 implementation blocks, 96 of
  them holding a `<` or `&` in their ST. That form falls through to
  the plain alternative and is captured as a **plain-text block whose content is
  the `<ST>` element itself**: `cdata_wrapped=False`, byte range from the byte
  after `<Implementation>` to the byte before `</Implementation>`. Two consequences,
  each measured by probe D1 on `ClockGenerator.TcPOU` (a Beckhoff Atlanta demo):
  the text door (`encode_block_text` + `rewrap`) writes
  `<Implementation>nCycleTime := 1;\n</Implementation>` — the `<ST>` element is
  **deleted**, and TwinCAT reads no implementation — while the round-trip proof
  passes, because the produced container does re-unwrap at `structured` with two
  blocks; and `_check_replacement` refuses any replacement carrying `<` or `&`
  (every comparison, every `AND`-less boolean idiom) because the block is not
  CDATA-wrapped in the map. Either an apply to a real export deletes the
  implementation, or it is refused. The extracted text handed to the ST parser
  also carries the element (`<ST><![CDATA[` at index 177 of the extracted text),
  so the parsed POU's chunk carried two lines of XML to the model.
- **(b) `_persist` re-reads every file with no handler** (`P16M9-02`). `P15R-A`
  (finding `P15A-02`) caught `OSError` per file at the parse. `_persist` then
  re-reads every parsed file's bytes for the `network_exchange` scan
  (`_network_scans`, `:328`, through `_decode_source_text`, whose
  `raw = path.read_bytes()` at `:318` has no handler), after `index_file` has run
  for all of them. A file that becomes unreadable between its parse and the
  persist — a window now the length of the whole parse phase for the first file
  walked — raises `FileNotFoundError` out of `ingest_project` after the index is
  written and before any phase-2 or walk warning is appended (probe B2: the file's
  `files` row and nodes indexed, two warning rows against four, no
  `network_exchange` edge written, the job failed generically).
- **(c) the pairwise edge fetch over-reports the cap** (`P16M9-03`, `P16M9-13`).
  `_edges_among`'s pairwise branch ORs every pair request's `truncated` into
  `capped` (`sources.py:309`). A pair seeds at most `2 * half` ids, so its seed set
  is never cut; `subgraph` sets `truncated` on that request whenever any seed has a
  neighbour outside the pair — which is the next chunk of the same pool. The flag
  is therefore `True` for every pool over `MAX_SUBGRAPH_NODES` with one edge across a
  chunk boundary, on a result the same code proves complete (probe A4: ten
  requests, ten `truncated`, twelve of twelve in-pool edges returned, none
  missing); `select_pool` folds it into `store_capped` and the preview carries
  `STORE_CAPPED_MARKER` for every project wider than the cap when nothing was cut.
  The two pins at `test_context_pool_batches.py:238` and `:296` asserted the
  over-report, and `0159`'s drill broke the OR to prove they fire — the pin
  pinned the rule, and the rule was the defect.
- **(d) no real-format fixture** (`P16M9-14`). `FB_PUMP_BLOCKS`, the synthetic
  containers at `test_twincat_unwrap.py:353-391` and every container
  `test_serializer_twincat.py` rewraps are direct-CDATA. The vendored corpus is
  read by `0124`'s census, `measure_project` and `test_public_corpus.py`'s counts
  only — never unwrapped, rewrapped or proved by any test. (a) was green through
  W3, W4, P15-A, P15-C and P15R-C.

## Decision 1 — the unwrap recognises `<Implementation>` whitespace `<ST><![CDATA[…]]></ST>` whitespace `</Implementation>`, and the wrapper is bytes outside the block

**The alternative.** `_TAG_RE` gains a third block alternative, placed after the
direct-CDATA alternative and before the plain one:

```
|<Implementation>\s*<ST><!\[CDATA\[(?P<st_body>.*?)\]\]></ST>\s*</Implementation>
```

`_scan_blocks` handles the `st_body` group exactly as it handles `cdata_body`: the
block is `BlockKind.IMPLEMENTATION`, its `content` is the CDATA section's content,
`cdata_wrapped` is `True`, and `char_start`/`char_end` are the `st_body` group's
span. The owner stack is untouched — `<ST>` is not an open or close tag to the
scanner, so `member_path` is what it was.

**Why the order.** At the position of an `<Implementation>` tag the three
alternatives are mutually exclusive on their next bytes — `<![CDATA[`, whitespace
then `<ST>`, or anything else — and the regex tries them in the order written, so
the plain alternative is reached only by a form neither CDATA alternative admits.
That keeps the plain alternative exactly where `0012` put it, for the `.TcGVL`
shape and for every element form this record does not name.

**Why `Implementation` only.** TwinCAT writes the language element inside
`<Implementation>` and writes `<Declaration>` as direct CDATA in both worlds — the
64-container census found no `<Declaration>` carrying `<ST>`, and the declaration
half of the parse is why the rest of the pipeline held. A `<Declaration>` holding
an `<ST>` element is not a form TwinCAT emits; it stays with the plain alternative,
and this record names that rather than admitting a form no file has.

**Why `\s*` and not the literal indentation.** The whitespace TwinCAT writes is a
newline and a fixed indentation, but the indentation is a serializer detail (six
spaces before `<ST>`, four before `</Implementation>` in every vendored file), and a
container re-indented by a source tool is still the same element. `\s*` admits any
XML whitespace, CRLF included, and admits none of it into the block.

**The byte-preservation rule for the wrapper.** The block's byte range is the CDATA
section's content and nothing else. `<Implementation>`, the leading whitespace,
`<ST><![CDATA[`, `]]></ST>`, the trailing whitespace and `</Implementation>` all lie
outside `[container_start_byte, container_end_byte)`, so `rewrap` copies them
verbatim from `original` as it copies every other byte outside a substituted
range (`serializer_twincat.py:283-287`) — no code in the serializer changes, and the
proof that changes nothing outside the range now means what it says. **The text
door lands inside the CDATA section**, so `_check_replacement`'s CDATA rule applies
(`:200-208`): only `]]>` and NUL are refused, and `<` and `&` pass as they must for
any comparison. `encode_block_text` is untouched (`0124` decision 2's placement
rule: the change lands at classify time, in the unwrap, not in the serializer).

**What the line map records for such a block**, on `ClockGenerator.TcPOU`:
`container_start_line` 13 (the `<ST>` line, where the content begins), where the
plain capture recorded 12; `container_first_line_col_offset` 19 (the width of
six spaces plus `<ST><![CDATA[`), where the plain capture recorded 16; the byte
range one `<ST><![CDATA[` narrower at the front and one `]]></ST>` plus trailing
whitespace narrower at the back; `line_ending` LF, unchanged. The extracted text
no longer carries the element, so the parsed POU's span ends on the last ST line
rather than on the whitespace line before `</Implementation>`.

**The consequence `0124` decision 2 already states, restated for this change.** A
line map persisted before this record for an `<ST>`-form file still describes the
implementation as a plain block covering the whole element, and an apply against
such a map still deletes the element until the project is re-ingested. No
migration is performed: rewriting stored maps is the graph store's write surface,
forbidden here and owned by lane L1's store work; `content_hash` is over the
container's bytes, which have not changed, so the stale map cannot be told from a
fresh one by hash (`P16M9-05`'s shape); the parser's `version` is pinned outside
this block's write_set (`st_parser.py` is forbidden) and is not bumped. **Re-ingest
re-derives every map through the fixed scanner; that is the discharge path**, and
it is the same path `0124` decision 2 named. Standing obligation SO-1 below hands
the release note to `P16-L`.

## Decision 2 — the real-format fixture is the vendored file, referenced in place, with its golden

**`ClockGenerator.TcPOU`** — `testdata/public/atlanta-office-demos/2-Tile-Xplanar_ATL/PLC1/POUs/10_GeneralPlcBlocks/ClockGenerator.TcPOU`, probe D1's own subject, 1,920
bytes, BOM'd UTF-8, LF, one `PROGRAM` with a direct-CDATA declaration and an
`<ST>`-wrapped implementation — is the fixture, referenced from
`test_twincat_unwrap.py` in place. Its golden is
`backend/tests/parsers/golden/clock_generator.json`: the parser's `model_dump` of
the file parsed from the repository root by its repository-relative path, the same
shape and the same DEF-18 discipline as the six goldens beside it.

**Why in place and not a copy under `testdata/st/`.** The point of the fixture is
that TwinCAT wrote it. A copy would be a hand-placed file again, one the vendor
rule (`0093` decision 5) does not pin, and every later reader would have to take
its provenance on trust. In place, its bytes are pinned by `test_public_corpus.py`'s
counts under the vendor rule and cannot move without a deliberate commit touching
them. **Why not a new file under `testdata/public/`.** That directory's container
counts (114 and 21) are golden numbers pinned at `test_public_corpus.py:73-96`; a
file added there moves them for a reason that has nothing to do with this fix.

**One synthetic beside it**, built by the existing `_synthetic_container` pattern:
a CRLF-framed container whose implementation is `<ST>`-wrapped with CRLF whitespace
around the element, proving the `\s*` arm on the ending the vendored file does not
carry and that the block classifies CRLF from its own body.

**What the fixture is driven through**, each as a named pin: `unwrap` (stage,
warnings, block count, `cdata_wrapped`, the line-map coordinates above); the
module-independent byte scanner (the block's byte range is exactly the CDATA
content, and the bytes immediately before and after it are `<ST><![CDATA[` and
`]]></ST>`); the extracted text (no `<ST>`, no `]]>`); the text door
(`encode_block_text` + `rewrap`, `<ST>` and `</ST>` each counted once before and
once after, every byte outside the range unchanged, the produced container
re-unwrapping `structured` with the block `cdata_wrapped` and its bytes equal to
the fill, and `prove_round_trip` from `apply.py` passing on the written file);
`_check_replacement` admitting a comparison; the parser (the golden, and no line of
the POU's span carrying `<ST>` or `</ST>`). Probe D1 re-run as a test is the sum of
those.

## Decision 3 — the persist re-read degrades per file, one seam past `P15A-02`

`_network_scans` catches `OSError` around its read of each file's text and, for a
file that fails, records `_unreadable_warning(result.source_file, exc)` — the
`WARN_WALK_PATH_UNREADABLE` warning `P13-P` declared and `P15A-02` reused at the
parse — logs it, skips that file's `FileScan`, and continues. It returns the
warnings beside the scans; `_persist` extends phase 2's list with them ahead of the
walk skips, so there remains exactly one `append_warnings` call per ingest (`0024`
Q3) and `reap_walk_warnings` reaps the row on the next ingest exactly as it reaps a
walk skip. The ingest completes: `files_indexed` is unchanged, because the file's
parse succeeded and `index_file` ran; the file's own `network_exchange` edges are
not derived, because its text was never scanned; every other file's edges are.

**Why the catch is in `_network_scans` and not in `_decode_source_text`.** The
helper is the parser's decode ladder mirrored, six deliberately duplicated lines
(`0099` decision 6) pinned to the parser's own by
`test_decode_helper_matches_the_parser_ladder`; it decodes, and a handler inside it
would give it a second job. The scan is the seam that owns the file loop, the
warning list and the decision to continue, and it is the seam `P15A-02`'s handler
sits one step before.

**Why not the other option `P16M9-02` named** — the text read once at parse time
and carried on the result. `ParserResult` is a frozen contract in
`parsers/base.py`, outside this block's write_set; carrying a file's whole text on
it would be a contract change for a case a per-file handler closes.

**The message is reused as written.** `_unreadable_warning`'s text — *"path could
not be traversed and was skipped"* — was written for the walk and reused unchanged
by the parse-time handler; the third seam reuses it too. `code` is the column
consumers filter on, and one family, one wording, is what lets a reader of
`ingest_warnings` see the three seams as the one ladder they are.

## Decision 4 — `0158` decision 2's rule, quoted, then amended: the pairwise fetch reports a cut only when a seed set was cut, which it cannot be

`0158` decision 2, verbatim:

> **The brief must state what happens to `truncated` under batching.** If any
> batch comes back `truncated`, `store_capped` stays `True` — the bundle is still
> honestly labelled. The brief names the rule and the test that pins it.

And the sentence `_edges_among`'s docstring carried for it, verbatim: *"The second
element is True when ANY request reported `truncated` (`0158` decision 2): a cut
anywhere means the ordering signal was capped."*

**The premise is false for the pairwise branch, and the rule is amended to say what
the branch can actually lose.** `subgraph` sets `truncated` for exactly two
reasons (`store.py:1400-1419`): the seed set was wider than `max_nodes`, or the
expansion was. A pair seeds `chunks[i] + chunks[j]`, at most `2 * half` where
`half = MAX_SUBGRAPH_NODES // 2`, so its seed set is at most the cap and is never
cut. An expansion cut can only remove nodes outside the pair, and the branch's
both-ends filter (`sources.py:312`) discards every edge that reaches outside the
pool — so an expansion cut removes nothing the branch keeps. `truncated` on a pair
therefore means *a seed has a neighbour outside the pair*, which for any pool over
the cap with one edge across a chunk boundary is simply *the next chunk exists*.

**The amended rule.** `_edges_among` reports a cut (its second element `True`) only
when a request's own seed set was cut or when an edge the caller would have counted
was cut:

- **The pairwise branch reports no cut.** Its seed sets cannot be cut by
  construction, and its filter discards everything an expansion cut could touch.
  `capped` is `False` from that branch, always; the loop no longer reads
  `result.truncated`. The arithmetic that makes this true — `2 * half <=
  MAX_SUBGRAPH_NODES` — is stated in the docstring beside the pin that holds the
  constant (`test_pool_pairwise_crosses_chunks_at_the_real_constant`).
- **The single-request branch keeps `result.truncated`.** There the seeds are at
  or under the cap and the request's expansion edges are returned and counted into
  `_degree`, so an expansion cut there does remove ordering signal the caller uses.
  That is the one branch on which the flag can be `True`, and it is pinned there.

**`0125` decision 3's marker meaning, named beside the amended rule** (`P16M12-05`).
`0125` D3 made `STORE_CAPPED_MARKER` mean *the fact of the cap is the reportable
thing*: the ids beyond a cap are unknowable, so the bundle says a feeding read was
capped rather than previewing as complete. After this record, on the project path
the marker means one of exactly two things: the project's node query was truncated
at `MAX_QUERY_LIMIT` (a project over 5,000 nodes), or a single-request edge fetch's
expansion was cut. It **no longer** means *the pool was wider than
`MAX_SUBGRAPH_NODES`* — a pool wider than the cap whose every edge was recovered
previews with no capped sentence, which is what `0158` decision 2's batching
existed to make true. `0125` D3's mechanism (the fold into `excluded`, the
parenthesised prose form, the envelope untouched) and its meaning on the node path
and the query are unchanged.

**The pins.** `test_pool_pairwise_recovers_every_edge_among_a_pool_over_the_cap`
(`:238`) and `test_pool_pairwise_drops_an_edge_reached_out_of_the_pool` (`:296`)
assert `capped is False` — the same results they already prove complete two lines
above. `test_pool_pairwise_previews_a_complete_pool_over_the_cap_with_no_marker`
asserts it through `select_pool` at a cap of 4. The `True` case is
`test_pool_onecall_reports_the_cut_when_the_neighbours_exceed_the_cap`: seeds under
the cap whose neighbours exceed it, one request, `capped is True`. `0159` M11's
drill (break the OR, watch the pin fail) inverts: the drill now restores the OR and
watches the two `False` pins fail.

**What this decision does not license**, in `0158` decision 2's own words:
`MAX_QUERY_LIMIT`, `MAX_SUBGRAPH_NODES`, `NEIGHBOUR_DEPTH`, the context bundle's
schema and the meaning of `store_capped` at the bundle level (*a feeding read was
capped*) are unchanged; the node path (`sources.py:353`) is out of scope
(`P16M9-12`, record-only under `0161` decision 23); the single-request branch's
counting of expansion edges into `_degree` against the pairwise branch's dropping
of them — the two sides of the cap ranking by different edge sets — is `P16M9-03`'s
neighbour, named as a candidate in SO-4 and not changed here.

## Decision 5 — `test_public_corpus.py`'s golden moves as expected, and this is why (with one proof line of the brief corrected)

`P16M11-10` (`0161` decision 23 item 37) said the pins would move. They move by the
mechanism decision 1 describes, measured at execution rather than predicted — the
first draft of this section predicted a one-line shrink and was wrong, and the
measurement replaced it before anything was committed:

- **`node_span_max` moves, and only it**: `atlanta-office-demos` 1804 → **1711**,
  `packml-plc-example` 847 → **801**. The largest node in each corpus is the
  **file** node, whose span is the extracted text's line count
  (`st_parser.py`, `_parse_container`: `file_span` runs to
  `total_extracted_lines`). Until this record the unwrap captured every
  `<ST>`-wrapped implementation as a plain block whose content was the element,
  so the extracted text carried the element's own lines — the empty remainder
  of the `<Implementation>` line, a `]]></ST>` line whenever the body ends in a
  newline, the indentation-only line before `</Implementation>`, and for an empty
  body the `<ST><![CDATA[]]></ST>` line where the CDATA capture yields no line at
  all. The CDATA capture carries the ST alone. `Mover.TcPOU` holds 41 such blocks
  (10 ending in a newline, 1 empty) and reads 93 lines fewer; `FB_Machine.TcPOU`
  holds 22 (2 empty) and reads 46 fewer. The evidence carries a census over all
  64 `<ST>`-form files — 494 blocks, 1,066 lines in total — re-deriving every
  file's extracted line count from its bytes with the base regex and the fixed
  one, independent of the parser, and agreeing with the parser's own file-node
  spans on every file. Every member and POU span in those files ends one line
  earlier for the same reason; no span begins elsewhere, because declarations
  are direct CDATA.
- **`nodes_total`, `edges_total`, `resolver_warnings`, `containers`,
  `bytes_median`, `bytes_max`, `structured_fraction`** do not move: measured on
  both corpora after the edit, not argued.

**The brief's X4 proof line is corrected here, on `0169` decision 3's precedent.**
The brief asked for *"a grep for `<ST>` over the parsed chunks exits 1"*. That
cannot be met, by a rule this block does not own: `_node_text` (`sources.py`)
slices a node's chunk as **whole container lines**, deliberately, so a chunk never
cuts a token, and the ST's first and last lines share their container line with
`<ST><![CDATA[` and `]]></ST>` exactly as every direct-CDATA block's first and
last lines share theirs with `<Declaration><![CDATA[` and `]]></Implementation>`.
Probe D1's *"chunk lines carrying the ST element = 2"* therefore reads 2 after the
fix as well, and would on any whole-line chunk of any CDATA block. What the fix
removes from a chunk is the indentation-only line the plain capture ran onto
(the POU's chunk ends on `(* End *)]]></ST>` and the line after it is
`</Implementation>`, pinned in `test_st_form_parses_to_its_golden`); what it
removes from the **extracted text** — the text the ST parser tokenizes — is the
whole element: a grep for `<ST>` over the extracted text of all 64 files exits 1,
and that is the proof the evidence records for X4. The chunk builder's whole-line
rule and whether a container chunk should strip its own markers is SO-6 below,
a candidate, not this row's.

The record `0093` decision 3's table cites (`largest node (lines) … 1,804 … 847`) is
frozen and is not rewritten; the table's number was true of the parse that
measured it, and this record is the reason the pin now reads what it reads.

## Decision 6 — write_set extension: two call sites in `test_criterion_7.py`, on `0124` decision 4 and `0125` decision 4's precedent

`backend/tests/graph/test_criterion_7.py` calls `_network_scans` directly at two
sites (`test_the_scan_project_is_the_parser_derived_one`,
`test_the_non_literal_ads_call_is_not_extracted`) and reads a list. Decision 3
makes the helper return the scans beside the warnings it recorded, so both sites
unpack the pair and assert the warnings empty — two lines each, nothing else in
the file moves. The brief's write_set omits the module; the brief forbids nothing
under `backend/tests/`; the edit is a mechanical carrier of decision 3 in a test
module, reversible, adding no contract, and pinned by the very tests it touches.

**The alternatives, declined.** An optional accumulator parameter defaulting to
`None` would have kept the tests untouched and would have let any caller that
omits it drop the warnings silently — `DEF-23`'s shape written into the helper's
own signature, in a repository whose section-6 ladder exists to forbid exactly
that. A halt over a two-line call-site update, with the operator away (autonomy
`ping`), would have parked the row for a change no record could rule against.

**The brief's write_set is not edited after the fact** — `0125` decision 4's
discipline, *a block may not silently re-authorise itself* (`0119` decision 5):
`brief_check.py staged-check`'s refusal of the path is quoted verbatim in the
evidence, and this decision is the authorisation. `P16R-A`'s variant (`0162`
decision 10, the brief amended in the same commit) is the other shape and is not
followed here, because the operator has not ruled on it and the twice-recorded
precedent is the narrower one.

## What this record does not change

- **`store.py` is untouched and `GraphStore` gains no method** (the W5-F guard):
  `git diff --name-only` at the work commit shows no path under
  `backend/app/graph/` but `project_walk.py`. `apply.py`, `st_parser.py`,
  `serializer_twincat.py` and `line_map.py` are untouched; `_check_replacement`'s
  two rules, `encode_block_text`, `prove_round_trip` and `rewrap` read the new
  block through the fields they already read.
- The direct-CDATA and plain alternatives, and every block a `.TcGVL`, a
  `.TcDUT` or a hand-authored direct-form `.TcPOU` yields: `FB_PUMP_BLOCKS`, the
  four ending-arm tests and every golden but the new one are byte-identical.
- `0124` decision 1's ending rule and decision 3's `]]>` refusal.
- `ParserResult`, `LineMap`, `LineMapBlock`, `SubgraphRequest`, `GraphResult`
  and every wire type: no field is added, no envelope moves.
- The parse-time `OSError` handler (`P15A-02`) and its pin; the walk's `onerror`
  handler (`DEF-59`) and its pins.

## Validation this block carries

Every rule above has a named pin in the write_set's test modules, each
mutation-tested (break the rule in the product, watch the pin fail, restore by
SHA-256, all three steps in the evidence): decision 1 by the fixture pins and the
synthetic (mutant: the `<ST>` alternative removed, the old regex restored);
decision 3 by `test_a_file_unreadable_at_the_persist_re_read_degrades_not_aborts`,
whose fault is injected at `_decode_source_text` so it lands on `_persist`'s read
and not on the parse (mutant: the bare read restored — the `P15A-02` pin beside it
stays green under that mutant, which is what shows the new pin sits one seam past
it); decision 4 by the two moved pins, the `select_pool` pin and the single-request
`True` pin (mutants: the OR restored; the single branch returning `False`);
decision 5 by `test_public_corpus.py` at the new numbers and the per-file line
census; decision 6 by the two criterion-7 tests themselves, green after the
unpack. `probes_m9.py` re-run whole after the edits beside its HEAD baseline (D1
reads `cdata_wrapped=True`, `<ST>` count 1 after the fill, the comparison
accepted; B2 completes; A4 answers `store_capped=False` at the cap of 4); a grep
for `<ST>` over every vendored file's extracted text exiting 1, and the chunk
counts stated as measured.

## Standing obligations this record opens or leaves standing

- **SO-1 (to `P16-L`, the 4.0.0 release note):** an install upgraded across this
  record serves pre-`0170` line maps for every `<ST>`-form file until each project
  is re-ingested, and an apply against such a map deletes the implementation
  element exactly as before. The note that `P16M9-05` already owes `P16-L` for
  `0124` decision 2 covers this in the same sentence: *re-ingest every project after
  upgrading*. Decision 1 states the mechanism; the release-side half is `P16-L`'s.
- **SO-2 (candidate):** a `<Declaration>` holding an `<ST>` element, and the other
  language elements TwinCAT writes inside `<Implementation>` (`<NWL>`, `<FBD>`,
  `<LD>`, `<SFC>`), still fall to the plain alternative and are captured as the
  element itself, exactly as before this record. **Six vendored Atlanta
  containers carry `<NWL>`** — `Blinker.TcPOU`, `Components/FB_Blinker.TcPOU` and
  `Components/F_Scaling.TcPOU`, once in the `2-Tile-Xplanar_ATL` demo and once in
  the `IoTDemo` rack — measured at execution (the evidence lists them) and left
  as they were: a network-list body is not Structured Text, the ST parser has
  nothing to make of it, and the apply gate's text door has no business writing
  into it. No hand-authored fixture carries any of the four. The row that owns
  the non-ST languages owns whether they are refused at the door or merely left
  plain.
- **SO-3 (candidate):** the parser's `version` is not bumped for a change that
  moves every stored line map of an `<ST>`-form file; `st_parser.py` is forbidden
  here and the section-6 change-detection wiring that would consume the bump does
  not exist (`P15A-07`). Folds into that bullet.
- **SO-4 (candidate, `P16M9-03`'s neighbour):** the single-request branch ranks by
  every edge `subgraph` returned, expansion edges included, and the pairwise branch
  ranks by in-pool edges only; a pool at the cap and a pool one over it are ordered
  by different edge sets. Named here, not changed.
- **SO-5 (candidate):** `_unreadable_warning`'s message says *traversed* at all
  three seams; a wording that names the seam would tell an engineer which read
  failed. Cosmetic, and one family, one wording, was chosen deliberately above.
- **SO-6 (candidate):** a container chunk handed to the model carries the CDATA
  markers on its first and last line — `<Declaration><![CDATA[` and
  `]]></Implementation>` for a direct-CDATA block, `<ST><![CDATA[` and
  `]]></ST>` for TwinCAT's form — because `_node_text` slices whole container
  lines so that no token is ever cut. Whether a container chunk should strip its
  own markers is the context builder's question, not the unwrap's; it is the
  reason the brief's X4 proof line could not be met as written (decision 5), and
  it pre-dates this block by the whole life of the chunk builder.
