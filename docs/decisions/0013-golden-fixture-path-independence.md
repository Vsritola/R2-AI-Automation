# 0013 — Golden-fixture path independence (DEF-18)

Date: 2026-08-04 · Status: Accepted · Wave: W3-R

## Context

Wave 3's closing push (commit `278d78d`) went CI-red: run `30928163807`,
ubuntu-latest backend job, `6 failed, 247 passed`. The six failures were
every golden-comparison test in `backend/tests/parsers/test_st_parser.py`
(`test_fb_pump_golden`, `test_gvl_constants_golden`,
`test_pragmas_direct_address_golden`, `test_unbalanced_golden`,
`test_truncated_golden`, `test_sample_golden`). This was the first time
that test module had ever executed in CI: it landed at W3-D, which was
never independently pushed under the wave's two-push ceiling.

## Root cause (DEF-18)

The golden tests handed `StructuredTextParser.parse()` **absolute**
fixture paths (`REPO_ROOT / "testdata" / ...`). Two frozen-contract facts
made the resulting goldens machine-dependent:

1. `ParserResult.source_file`, `GraphNode.file`, edge evidence `file`
   fields and `LineMap.container_file` all carry the path string exactly
   as the caller supplied it.
2. `derive_node_id()` (`backend/app/graph/models.py`, frozen) folds that
   path string into the SHA-256 digest behind every node id and,
   transitively, every edge `src`/`dst`.

The goldens therefore froze the dev machine's checkout path
(`C:/Users/maddv/Projects/R2-AI/...`) into every id. On `ubuntu-latest`
the checkout lives at `/home/runner/work/R2-AI/R2-AI/...`, so every id
differed and every full-object golden comparison failed. The local gate
structurally cannot catch this class of defect: it always runs from the
same absolute path the goldens were generated on.

## Decision

Fix the test harness, not the contracts. The frozen
`normalize_file_path()` docstring already names the canonical form:
"Canonical **repository-relative** form of a file path." The tests were
violating the contract's stated intent.

At W3R-A:

1. `test_st_parser.py`'s fixture constants became repository-relative
   (`Path("testdata/st/FB_Pump.TcPOU")` etc.), with an autouse
   `monkeypatch.chdir(REPO_ROOT)` fixture so the relative paths are
   readable no matter where pytest is invoked.
2. The six golden JSONs were regenerated from those repository-relative
   parses. A leaf-by-leaf audit against the previous goldens confirmed
   that only path strings and path-derived ids changed — structure,
   spans, warnings, stages and content hashes are identical.
3. A new guard test, `test_golden_results_are_location_independent`,
   mirrors fixtures into two differently named temporary roots (each
   with a `.git` marker bounding `_derive_project`'s upward walk),
   parses the same repository-relative path from each, and asserts both
   dumps are identical to each other **and** to the committed golden.
   If path sensitivity is ever re-exposed across environments, this
   fails on every machine, not only on CI.

Not changed: `derive_node_id()`, `normalize_file_path()`,
`ParserResult`, `st_parser.py`, `twincat_unwrap.py`. The parser
continues to emit the caller's path form verbatim; supplying the
canonical repository-relative form is the caller's responsibility.

## Forward obligation (binding on W5's plan)

W5's graph builder (S2-8) is the first production caller of the
parsers. It MUST hand parsers repository-relative paths at ingest —
never absolute — or every node id becomes machine-dependent again and
the incremental re-index (S2-10) breaks across environments. This
obligation must appear explicitly in W5's HANDOFF_TO_ACT.

## Process note

The defect was discovered by CI after Wave 3's push ceiling was spent.
Per the wave's Failure Protocol, no fix-forward push was made inside
W3; the remediation landed as its own wave (W3-R) with its own push
budget, no history rewrite, and `278d78d` left exactly as pushed. The
W3R-A commit SHA and the green CI run id are recorded in
`docs/verification/evidence/m2-w3r-golden-path-independence.txt`.
