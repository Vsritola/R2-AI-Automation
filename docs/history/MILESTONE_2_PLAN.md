> **HISTORICAL — superseded at `d366929`.** Filed away from the repository root at
> block `P4-C2`, 2026-08-17, per `V1_SLICE_MASTER_PLAN.md` §9's disposition table.
> Superseded by `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md`, which `d366929`
> (`P0-A`) committed; live task state is `PROGRESS.md`. Retained unmodified below
> this banner. Nothing here is current guidance.

MILESTONE 2 IMPLEMENTATION PLAN
Parsers and Code Graphing
Drafted 2026-07-28, following Milestone 1 verification pass

STATUS NOTE ON MILESTONE 1

Blueprint Section 15 states execution proceeds strictly milestone by milestone with
approval required before moving to the next one, and a milestone is complete only
when its acceptance criteria are demonstrated. Four Milestone 1 criteria remain open
per HANDOFF_M1_TO_SONNET.md: the installer artifact, a real cross-process IPC
round trip, the occupied-port drill, and the seeded-defect CI drill. Per your
direction this session, Milestone 2 planning proceeds now in parallel with that
handoff rather than blocking on it. This plan does not touch BLUEPRINT_V2_4.md.

ASSUMPTIONS AND OPEN QUESTIONS

1. Language priority. The blueprint lists IEC 61131-3 Structured Text
   (TwinCAT first), Wonderware QuickScripts, C++, C#, and MySQL. Assumption:
   Structured Text and its TwinCAT XML unwrap are built first, since every other
   Milestone 2 acceptance criterion (line map, round trip serializer, network
   exchange scanning) depends on it. tree-sitter grammars for C++, C#, and MySQL
   are wired next, since those are off-the-shelf grammars rather than custom
   parsers. QuickScript chunking is built last, since it is fully custom
   (regex and heuristic, no existing grammar).

2. tree-sitter grammar source. Assumption: use the official prebuilt grammar
   wheels (tree-sitter-cpp, tree-sitter-c-sharp, tree-sitter-sql) pinned to
   specific versions and vendored or pip-installed, rather than compiling
   grammars from source at build time, per the Strict Static Mode guarantee in
   Section 2 (no runtime grammar compilation). Open question: does the MySQL
   dialect need a MySQL-specific grammar (tree-sitter-sql supports several
   dialects), or is generic SQL parsing sufficient for Milestone 2. Proposing
   generic tree-sitter-sql for now, revisit if DDL edge cases surface in testing.

3. Storage engine binding. Section 6 specifies one SQLite database in WAL mode
   holding both graph tables and the SQLite-Vec index. Open question: SQLite-Vec
   is listed as a Python dependency already in backend/requirements.txt but is
   never loaded or queried anywhere in the current codebase. Assumption: a new
   backend/app/graph/store.py module owns the single SQLite connection, schema
   creation, and the sqlite-vec extension load, and no other module opens its
   own connection to the graph database file.

4. Test fixture authorship. testdata/README.md already declares the expected
   subfolder structure (st, quickscripts, csharp, cpp, mysql, malformed) but the
   folders are currently empty placeholders. Real fixture content, including at
   least one deliberately malformed file per language for the graceful
   degradation ladder, is Tier 2 work under this plan, since fixture design
   requires understanding what the parser is meant to prove; Tier 1 involvement
   is limited to creating the empty stub files and test harness plumbing that
   will load fixtures once they exist.

5. Confidence scoring formula. Section 6 requires identity resolution to
   proceed exact match, then normalized match (case and underscore
   insensitive), then a user-maintained alias table, with confidence scores on
   cross-domain edges. Open question: what numeric confidence value corresponds
   to each resolution tier. Proposing exact match equals 1.0, normalized match
   equals 0.8, alias table match equals 0.6, left as a named constant so it can
   be tuned without touching call sites.

TIER SPLIT FOR THIS MILESTONE (per blueprint Section 15.1 routing table)

Tier 1 (Scaffold): grammar packaging glue, fixture file stubs (empty files with
the correct extension and a one-line comment, not real fixture content), test
scaffolding (empty test files with function signatures and TODO markers).

Tier 2 (Architect, this assistant, design and safety weight): all parsers, the
TwinCAT line-offset map, the round-trip serializer, network_exchange scanning,
the graph engine, SQLite plus SQLite-Vec storage, and PageRank scoring. None of
this is scaffolded; the blueprint places it here explicitly because it carries
design and correctness weight that a mechanical pass cannot safely produce.

PROPOSED SKELETON DIRECTORY STRUCTURE

backend/app/parsers/
  __init__.py
  base.py               (T2: ParserResult and Parser protocol/interface)
  st_parser.py           (T2: IEC 61131-3 Structured Text parser)
  twincat_unwrap.py       (T2: TwinCAT XML container unwrap plus line map)
  quickscript_parser.py   (T2: Wonderware QuickScript heuristic chunker)
  cpp_parser.py           (T2: tree-sitter C++ binding wrapper)
  csharp_parser.py        (T2: tree-sitter C# binding wrapper)
  sql_parser.py           (T2: tree-sitter SQL binding wrapper)
  degradation.py          (T2: fallback ladder shared by all parsers)

backend/app/graph/
  __init__.py
  store.py               (T2: single SQLite WAL connection, schema, SQLite-Vec load)
  models.py               (T1 with T2 approval: GraphNode/GraphEdge dataclasses
                            mirroring contracts/schemas exactly)
  builder.py               (T2: turns ParserResult objects into graph nodes/edges)
  identity.py               (T2: exact to normalized to alias-table resolution)
  pagerank.py                 (T2: PageRank-style scoring)
  incremental.py                (T2: hash-based change detection, re-parse only diffs)
  network_exchange.py             (T2: multi-PLC network variable and ADS scanning)
  serializer_twincat.py            (T2: surgical round-trip XML write-back)

backend/tests/parsers/
  __init__.py                        (T1)
  test_st_parser.py                    (T1 stub, T2 fills in real assertions)
  test_twincat_unwrap.py                 (T1 stub, T2 fills in real assertions)
  test_quickscript_parser.py               (T1 stub, T2 fills in real assertions)
  test_degradation_ladder.py                 (T1 stub, T2 fills in real assertions)

backend/tests/graph/
  __init__.py                                  (T1)
  test_store.py                                  (T1 stub, T2 fills in)
  test_builder.py                                  (T1 stub, T2 fills in)
  test_identity.py                                   (T1 stub, T2 fills in)
  test_pagerank.py                                     (T1 stub, T2 fills in)
  test_incremental.py                                    (T1 stub, T2 fills in)
  test_network_exchange.py                                 (T1 stub, T2 fills in)
  test_serializer_twincat.py                                 (T1 stub, T2 fills in)

testdata/st/
  simple_pou.TcPOU                (T2: minimal valid fixture)
  simple_pou.st                    (T2: plain export counterpart)
  pragma_and_direct_address.TcPOU   (T2: {attribute} pragma and %I* address fixture)
  malformed_unclosed_block.st        (T2: deliberately malformed)

testdata/quickscripts/
  condition_script_sample.txt       (T2)
  tag_dictionary_sample.csv          (T2)
  malformed_script.txt                (T2)

testdata/csharp/, testdata/cpp/, testdata/mysql/
  one minimal valid fixture and one malformed fixture each (T2)

WHAT ROUTE STUBS CHANGE

backend/app/routes/ingest.py currently creates a generic ingest job with no real
work behind it. It will call into backend/app/graph/builder.py once that module
exists. backend/app/routes/graph.py currently returns empty nodes and edges
unconditionally; it will query backend/app/graph/store.py. Both route files
are small, already-tested Tier 1 stubs; the route-level change itself is a thin
wiring change, not new design, so it stays low-risk even though it depends on
Tier 2 modules.

CORE INTERFACE SKETCH (for review before any file is created)

ParserResult (backend/app/parsers/base.py), conceptually:
  nodes: list of dicts matching contracts/schemas/GraphNode.schema.json
  edges: list of dicts matching contracts/schemas/GraphEdge.schema.json
  warnings: list of strings, one per graceful-degradation fallback taken
  source_file: the original file path parsed

Parser protocol (backend/app/parsers/base.py), conceptually:
  parse(file_path) returns ParserResult
  Every concrete parser (ST, QuickScript, C++, C#, SQL) implements this same
  shape so backend/app/graph/builder.py can treat them uniformly.

GraphStore (backend/app/graph/store.py), conceptually:
  connect() opens the single WAL-mode SQLite connection and loads the
  SQLite-Vec extension
  upsert_nodes(nodes), upsert_edges(edges)
  query(cypher_like_filter) for /graph/query
  subgraph(node_id, depth) for /graph/subgraph

These shapes are deliberately thin. Exact method signatures, error handling,
and the SQLite schema DDL are Tier 2 design work and will be written directly
into the real files rather than iterated here, per Section 15.1 rule 1 (Tier 1
never makes a design decision, and contracts are authored at Tier 2 with your
sign-off).

NOT INCLUDED IN THIS MILESTONE

EBRM re-ranking (Milestone 5), SITL and ADS/OPC-UA handling (Milestone 4),
ST-to-SMV translation (Milestone 4), the LLM integration layer and Context
Budget Manager (Milestone 3). Nothing from those milestones is touched here.

NEXT STEP, PER BLUEPRINT BOUNDED-OUTPUT RULE

Section 15 requires generating the skeleton and interfaces, then pausing for
permission before implementing logic file by file, never more than two files
per output. This document is that skeleton-and-interfaces pass. Awaiting your
go-ahead before creating any of the files listed above. Once approved, files
will be created two at a time, starting with backend/app/parsers/base.py and
backend/app/graph/models.py, since every other module depends on those two
shapes being fixed first.
