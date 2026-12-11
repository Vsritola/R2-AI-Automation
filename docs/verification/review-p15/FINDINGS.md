# Phase 15 — full-era review findings ledger

Authority: decision `0121`. Scope: the tree as it stands after `P14-K` (`56147ff`);
the era `v1.0.0..HEAD` defines which surfaces are in scope. Excluded by the
operator: deployment, non-local backup, deployment documentation.

This is a working document, not evidence. Each review block appends findings to its
own section below and flips its own row in the status table — never another
block's. A block that exhausts its 200k budget before its surface records the
remainder under "Coverage" in its section; silence about coverage is a defect in
the block, not a statement about the code.

## Entry format

Each finding is one bullet in the block's section:

```
- [P15x-nn] <severity> | <file>:<line>@<commit> | safety-critical: yes/no
  Claim: <one sentence, falsifiable>.
  Seen: <what the code/record actually says, quoted or paraphrased tightly>.
  Expected: <what a record, contract, test, or plain correctness says it should be>.
  How found: <read / grep / cross-check — with the command if one proves it>.
  Suggested disposition: fix-now | DEF-nn | candidate | record-only.
```

`nn` numbers restart per block (`P15A-01`, `P15B-01`, ...). Cite lines against
`56147ff` unless a later commit is named. Dedupe key is `file:line` plus the claim;
if you suspect another block already logged it, log yours anyway and note the
suspected duplicate — `P15-M` merges, blocks do not coordinate.

Severities:

- **S1 bug** — wrong behavior reachable in the product or tooling.
- **S2 contract-drift** — wire shape, schema, docstring, or frozen-surface text
  disagrees with behavior.
- **S3 record-drift** — a decision record, board row, changelog, or doc claims
  something the machine contradicts.
- **S4 test-gap** — a pin that pins nothing, a weakener, a silently-skipped test,
  an untested seam.
- **S5 smell** — worth a candidate row, not worth more.

## Status

| Block | Dimension | Status | Coverage |
|---|---|---|---|
| P15-A | graph, parsers, ingest | DONE | full read_set; 12 findings (3×S1, 3×S2, 1×S3, 5×S5); tests targeted, remainder named in section |
| P15-B | routes, contracts, config | DONE | full read_set; 12 findings (5×S2, 1×S3, 1×S4, 5×S5); tests targeted, remainder named in section |
| P15-C | app spine, safety surfaces | DONE | full read_set (3525 code + 4672 test lines, all whole); 7 findings (2×S1, 5×S5); Carried-in P15A-05 answered in section (splice unreachable, stays S2) |
| P15-D | LLM, requirements, repair | DONE | full read_set at brief depths; 13 findings (5×S1 — one safety-critical, 3×S3, 1×S4, 4×S5); test_repair.py by symbol per brief; NOT-read remainder named in section |
| P15-E | subset, ST-to-SMV | DONE | full read_set; 16 findings (6×S1, 1×S4, 9×S5); constructs traced named in section; six read-only probes executed, no engine run |
| P15-F | engine, formalizer, prover-in-loop | DONE | full read_set (2135 code lines whole; engine_run/engine_binary/formalize tests whole, four more targeted); 15 findings (5×S1 — one safety-critical, 1×S2, 1×S3, 2×S4, 6×S5); P14R-A group marked in section (P15F-05..10); DEF-60 diagnosed (P15F-14); four probe groups executed, pure functions only, no engine run |
| P15-G | UI | DONE | full read_set; 7 findings (2×S1, 5×S5); page and markup whole, skeleton/apply tests whole, four more targeted, two by inventory (named in section); markup-insertion census clean; error-box census clean; three carried-in items and five hunt items answered in section |
| P15-H | eval harness, corpus | DONE | full read_set (5761 harness lines whole, 4 test files whole, 6 targeted); 16 findings (4×S1, 2×S3, 3×S4, 7×S5); all 121 transcript entries in all 8 directories key-verified (exceeds spot-check plan); repair-baseline overwrite measured (v1 0/12, v2 12/12); 0110 sweep feasibility stated for P15-M |
| P15-I | tooling, hooks, CI | DONE | full read_set; 11 findings (1×S1, 2×S3, 8×S5); LASTEXITCODE-shadow suspicion probed and cleared; board -Check timed at 11.2s of the Stop hook's 30s; both tool self-tests and 13 brief validations run (ungated otherwise); hunt census answered in section |
| P15-J | tests quality | DONE | all five censuses over all 79 files, commands + exit codes in section; 11 files sampled (9 whole incl. the three giants, 2 targeted); 10 findings (2×S4, 8×S5); 2 census traps caught and re-run; marks ownership settled (pyproject.toml, no pytest.ini) |
| P15-K | records vs reality 12-13 | DONE | all 27 records read whole + the [2.0.0] entry as the 28th; every tree-checkable claim re-derived, machine-local remainders labelled per record; 2 findings (2×S3); scorecard re-tally reconciles the changelog's numbers; 7 suspected duplicates marked for P15-M |
| P15-L | records vs reality 14, cuts, board | DONE | all 14 records whole + [3.0.0]/[Unreleased]; README/ROADMAP/getting-started/CLAUDE.md whole; obligations (22 bullets) and candidates (every stamp) whole; PENDING_CI structurally (labelled); 10 findings (1×S2, 5×S3, 4×S5); 5 discharged-but-still-listed candidates dated for P15-M; scorecard re-tally reproduces the changelog's regression table; 3 suspected duplicates marked |

Statuses: PENDING / DONE / PARTIAL (remainder named under Coverage).

## Dispositions — P15-M, 2026-08-29 (record `0122`)

Every entry's disposition, answered by the operator at the `0121` D5 gate and
executed by `0122`. This table is the per-entry disposition column, keyed by id;
zero entries are blank. `fix-now → <row>` names the Phase 15R (or P14R-A) board
row whose brief owns the fix; `DEF-nn` is a register entry; `candidate` is a
grouped board bullet (`0122` D6); `record-only` cites `0122` decision 12's item.
Merged duplicates share a row. P15-M's verification pass re-derived every S1, S2
and safety-critical entry against the tree this session; all held.

| id | disposition | where |
|---|---|---|
| P15A-01 + P15B-04 | fix-now | P15R-A (merged — same JOIN root cause) |
| P15A-02 | fix-now | P15R-A |
| P15A-03 | DEF-62 | register |
| P15A-04 | candidate | schema-version bullet |
| P15A-05 | candidate | parser robustness bullet (P15-C: splice unreachable) |
| P15A-06 | record-only | `0122` D12.1 (0100 D2 stays parked, cross-referenced) |
| P15A-07 | candidate | incremental-dormant bullet |
| P15A-08 | fix-now | P15R-A (folded into the warnings fix) |
| P15A-09 | candidate | parser robustness bullet |
| P15A-10 | candidate | parser robustness bullet |
| P15A-11 | candidate | parser robustness bullet |
| P15A-12 | record-only | `0122` D12.2 (escalation re-homed) |
| P15B-01 | candidate | 409-declaration bullet |
| P15B-02 | candidate | SITL bullet; `/repair` half record-only `0122` D12.3 |
| P15B-03 | record-only | `0122` D12.4 |
| P15B-05 | fix-now | P15R-H |
| P15B-06 | fix-now | P15R-H |
| P15B-07 | fix-now | P15R-H |
| P15B-08 | candidate | route-reader bullet |
| P15B-09 | candidate | route-reader bullet |
| P15B-10 | candidate | route-reader bullet |
| P15B-11 | fix-now | P15R-H |
| P15B-12 + P15L-08 | fix-now | P15R-I (merged — `0116` D4) |
| P15C-01 | fix-now | P15R-B |
| P15C-02 | fix-now | P15R-C (safety-critical, record) |
| P15C-03 | record-only | `0122` D12.5 |
| P15C-04 | candidate | apply-confirmation bullet |
| P15C-05 | fix-now | P15R-B |
| P15C-06 | fix-now | P15R-C |
| P15C-07 | fix-now | P15R-B |
| P15D-01 | fix-now | P15R-D (`0119` D3) |
| P15D-02 | fix-now | P15R-D |
| P15D-03 | fix-now | P15R-D |
| P15D-04 | fix-now | P15R-D (safety-critical, record) |
| P15D-05 | fix-now | P15R-D |
| P15D-06 | DEF-61 | register |
| P15D-07 | fix-now | P15R-L |
| P15D-08 | fix-now | P15R-L |
| P15D-09 | fix-now | P15R-L |
| P15D-10 | fix-now | P15R-L |
| P15D-11 | fix-now | P15R-D (the P15D-01 pin) |
| P15D-12 | candidate | stagnation bullet |
| P15D-13 | record-only | `0122` D12.6 |
| P15E-01 | fix-now | P15R-E |
| P15E-02 | fix-now | P15R-E |
| P15E-03 | fix-now | P15R-E |
| P15E-04 | fix-now | P15R-E |
| P15E-05 | fix-now | P15R-F (record; direction fixed by `0122` D9) |
| P15E-06 | fix-now | P15R-F |
| P15E-07 | fix-now | pins ride P15R-E/P15R-F; NuSMV-in-pytest residue is a candidate bullet |
| P15E-08 | fix-now | P14R-A (with `0116` D6) |
| P15E-09 | record-only | `0122` D12.7 |
| P15E-10 | candidate | translator robustness bullet |
| P15E-11 | candidate | translator robustness bullet |
| P15E-12 | candidate | translator robustness bullet |
| P15E-13 | candidate | translator robustness bullet |
| P15E-14 | candidate | translator robustness bullet |
| P15E-15 | candidate | translator robustness bullet |
| P15E-16 | record-only | `0122` D12.8 |
| P15F-01 | fix-now | P15R-H (wire) + P15R-I (render); safety-critical, record |
| P15F-02 | fix-now | P15R-G |
| P15F-03 | fix-now | P15R-G |
| P15F-04 | fix-now | P15R-H (`0116` D8) |
| P15F-05 | fix-now | P14R-A |
| P15F-06 | fix-now | P14R-A |
| P15F-07 | fix-now | P14R-A |
| P15F-08 | fix-now | P14R-A |
| P15F-09 | fix-now | P14R-A |
| P15F-10 | fix-now | P14R-A |
| P15F-11 | fix-now | P15R-G |
| P15F-12 | candidate | zero-state bullet (render half fixed at P15R-I) |
| P15F-13 | candidate | PATH-arm bullet; current state accepted at `0122` D12.9 |
| P15F-14 + P15J-09 | fix-now | P15R-K (merged — DEF-60; register updated) |
| P15F-15 | fix-now | P15R-G |
| P15G-01 | fix-now | P15R-I |
| P15G-02 | fix-now | P15R-I |
| P15G-03 | fix-now | P15R-I |
| P15G-04 | candidate | UI polish bullet |
| P15G-05 | candidate | UI polish bullet |
| P15G-06 | fix-now | P15R-I |
| P15G-07 | candidate | UI polish bullet |
| P15H-01 | candidate | eval integrity bullet (registration declined — latent) |
| P15H-02 | fix-now | P15R-J |
| P15H-03 | fix-now | P15R-J |
| P15H-04 | fix-now | P15R-J (README replay-basis note) |
| P15H-05 | fix-now | P15R-J |
| P15H-06 | candidate | eval integrity bullet |
| P15H-07 | candidate | eval integrity bullet |
| P15H-08 | candidate | eval integrity bullet |
| P15H-09 | candidate | eval integrity bullet |
| P15H-10 | record-only | `0122` D12.10 |
| P15H-11 | record-only | `0122` D12.11 |
| P15H-12 | fix-now | P15R-J |
| P15H-13 | fix-now | P15R-J |
| P15H-14 | record-only | `0122` D12 (card note; re-stamp declined) |
| P15H-15 | record-only | `0122` D12.12 |
| P15H-16 | record-only | `0122` D12.13 |
| P15I-01 | fix-now | P15R-L |
| P15I-02 | fix-now | P15R-L |
| P15I-03 | fix-now | P15R-L (CLAUDE.md wording; acceptance in `0122` D12) |
| P15I-04 | candidate | guard hardening bullet |
| P15I-05 | candidate | guard hardening bullet |
| P15I-06 | fix-now | P15R-L |
| P15I-07 | candidate | guard hardening bullet |
| P15I-08 | candidate | guard hardening bullet |
| P15I-09 | record-only | `0122` D12.14 (gate 10 local-only by design) |
| P15I-10 | candidate | guard hardening bullet |
| P15I-11 | fix-now | P15R-L |
| P15J-01 | fix-now | P15R-K |
| P15J-02 | fix-now | P15R-K |
| P15J-03 | fix-now | P15R-E |
| P15J-04 | fix-now | P15R-K |
| P15J-05 | candidate | tests hardening bullet |
| P15J-06 | candidate | tests hardening bullet |
| P15J-07 | fix-now | P15R-K |
| P15J-08 | candidate | tests hardening bullet |
| P15J-10 | record-only | `0122` D12.15 |
| P15K-01 | candidate | ping-precondition bullet (narrowed by `0122` D8) |
| P15K-02 + P15L-09 | fix-now | P15R-L (merged — the SKILL.md sweep) |
| P15L-01 | fix-now | P15R-G |
| P15L-02 | record-only | `0122` D12.16 |
| P15L-03 | fix-now | P15R-L |
| P15L-04 | fix-now | P15R-L |
| P15L-05 | fix-now | P15R-L |
| P15L-06 | fix-now | P15R-L |
| P15L-07 | fix-now | executed by P15-M itself at the gate (`0122` D7) |
| P15L-10 | fix-now | P15R-L (header annotation) |

Tally: 131 entries in 127 rows (four merged pairs share a row: P15A-01+P15B-04,
P15B-12+P15L-08, P15F-14+P15J-09, P15K-02+P15L-09; P15E-08/`0116` D6 and
P15F-04/`0116` D8 merge a finding with an intake item rather than two findings).
76 fix-now, 2 DEF-nn, 38 candidate, 15 record-only.

## Known-items intake (fixed by `0121` D5, dispositioned at P15-M)

Not findings — obligations already known when the phase opened. Listed here so the
disposition gate cannot lose them: `P14R-A` (qualified-path defect, `0119` D1),
`DEF-60`, `0119` D3 (CLI provider stdout discard), `0116` D3/D6/D7/D8 residue,
`DEF-20` closure, `0110` corpus sweep.

---

## P15-A — graph, parsers, ingest

- [P15A-01] S1 bug | backend/app/graph/store.py:1073@56147ff | safety-critical: no
  Claim: Every `WARN_WALK_PATH_UNREADABLE` row is persisted but unreachable through the
  product's only warnings reader, so `GET /ingest/{project}/findings` silently omits the
  skips the DEF-59 fix exists to report.
  Seen: `warnings_for_project` reads `FROM ingest_warnings AS w JOIN files AS f ON
  f.path = w.file WHERE f.project = ?` (store.py:1069-1078). Walk-skip warnings name
  paths that were never indexed — a directory (`project_walk.py:239`, `os.walk` onerror
  hands the failing *directory*) or a file that was skipped, not parsed — so no `files`
  row can ever match. For an unreadable project root, `_persist_walk_only`
  (project_walk.py:273-288) persists the warning with zero `files` rows for the whole
  project: the findings route then returns empty `warnings` AND empty
  `stamped_projects`, indistinguishable from a never-ingested project — the exact
  "quieter face" its own docstring says it closes.
  Expected: P13-P exit criterion E2 made skips durable so an engineer learns their tree
  was partially indexed; the one consumer (`routes/findings.py:129-136`, P9-G2's tap for
  `0075` decision 6) should return them.
  How found: read of the JOIN against `_unreadable_warning`'s file values; caller
  confirmed via `git grep warnings_for_project` (one product caller,
  routes/findings.py:134). `test_walk_degradation.py` pins persistence by raw SQL only
  (`warning_rows`, lines 114-127) — the read path is never asserted, which is the
  companion S4 gap.
  Suggested disposition: DEF-nn (fix wave: read walk warnings without the `files` JOIN,
  e.g. by also matching `ingest_warnings.file` against the project's directory prefix,
  plus a route-level test).

- [P15A-02] S1 bug | backend/app/graph/project_walk.py:490@56147ff | safety-critical: no
  Claim: One file that fails its first `read_bytes` at parse time aborts the entire
  ingest job — the §6 ladder violation DEF-59 fixed at walk time survives one seam over.
  Seen: `st_parser.parse` reads `raw = path.read_bytes()` (st_parser.py:911) *outside*
  its catch-all `try` and documents "Only `OSError` from an unreadable path propagates"
  (st_parser.py:907-908; base.py:14 repeats it as contract). `ingest_project` calls
  `await run_in_threadpool(parser.parse, path)` (project_walk.py:490) with no handler,
  and `ingest_task` (routes/ingest.py:87) none either, so the OSError fails the whole
  job: files parsed so far are discarded, nothing is indexed, no warning row is written.
  Expected: blueprint §6, quoted in ParserWarning's docstring: "ingest never aborts on a
  bad file and never discards codebase context". A file locked between walk and parse (a
  sync client, AV scanner, or the TwinCAT IDE holding a handle) or deleted in that
  window is the realistic Windows trigger.
  How found: read of the two seam halves; `test_walk_degradation.py` covers stat-time
  failures only — no test exists for a read-time failure between walk and parse.
  Suggested disposition: fix-now (catch OSError per file in `ingest_project`, degrade to
  a `WARN_WALK_PATH_UNREADABLE`-family warning, continue the walk).

- [P15A-03] S1 bug | backend/app/graph/store.py:1276@56147ff | safety-critical: no
  Claim: `subgraph` never counts seed nodes against `max_nodes`, so the cap that exists
  so "a traversal that can return the whole graph" cannot happen (store.py:145-147) is
  bypassable by seeding, and a large seed set crashes the read instead of truncating.
  Seen: `visited` is initialised to every *existing* seed id (store.py:1276) before the
  capacity arithmetic starts; `SubgraphRequest.seed_ids` has `min_length=1` and no upper
  bound (store.py:151). A caller passing every node id as seeds gets every node back,
  `truncated=False`. Second symptom, same root: `_existing_seed_ids` chunks its IN-list
  at 500 naming "SQLite's default bound-variable limit is a real ceiling"
  (store.py:1119-1123), but `_expand_frontier`, `_fetch_nodes_by_id` and
  `_fetch_edges_among` build unchunked IN-lists over the same unbounded set —
  `_fetch_edges_among` doubles it — so a seed set in the tens of thousands raises
  `sqlite3.OperationalError: too many SQL variables`, wrapped as
  `GraphOperationalError`, a 500 where the model promises a capped result.
  `GraphQuery.projects`/`files` share the unchunked-IN shape (store.py:1212-1223).
  Expected: `max_nodes` "capped rather than optional" per the model's own docstring;
  either seeds count against capacity or the seed set carries its own bound, and every
  IN-list over caller-sized input is chunked like `_existing_seed_ids` already is.
  How found: read of the BFS capacity arithmetic; test sweep confirms no pin — every
  `SubgraphRequest` in test_store.py seeds at most four ids (grep `seed_ids`,
  test_store.py:411-850).
  Suggested disposition: candidate (bound `seed_ids` or count seeds against
  `max_nodes`; chunk the three unchunked helpers).

- [P15A-04] S2 contract-drift | backend/app/graph/store.py:512@56147ff | safety-critical: no
  Claim: The §12 schema-version control does not operate: `check_schema_version` and
  `rebuild` have zero production callers, and the startup path overwrites the version
  stamp before any check could ever see a mismatch.
  Seen: `git grep` finds `check_schema_version`/`.rebuild(` only in
  backend/tests/graph/test_store.py. The one production initialiser,
  `runtime.get_graph_store` (runtime.py:41-51), runs `apply_schema()` unconditionally,
  and `apply_schema` executes `UPSERT_SCHEMA_META_SQL` whose conflict arm is
  `version = excluded.version` (schema.py:296-304) — an old stamp is silently rewritten
  to `GRAPH_SCHEMA_VERSION` while the old tables stand (every DDL statement is
  `IF NOT EXISTS`).
  Expected: `check_schema_version`'s docstring: "Never proceeds against an unrecognised
  or newer stamp" (store.py:518-521); §12's "migrate-or-rebuild ... never silently
  corrupt". Harmless today — `GRAPH_SCHEMA_VERSION` has only ever been 1 — but the
  first real bump ships schema drift that self-conceals at first startup.
  How found: grep for callers (content mode, both names), then read of
  `initial_schema_meta_rows` and the UPSERT conflict arm.
  Suggested disposition: candidate (call the check before `apply_schema` at startup;
  stamp on create only, or refuse on mismatch).

- [P15A-05] S2 contract-drift | backend/app/parsers/twincat_unwrap.py:151@56147ff | safety-critical: no
  Claim: On the lossy-decode rung the persisted LineMap's byte anchors are wrong: every
  undecodable byte (1 byte on disk) is re-encoded as U+FFFD (3 bytes), shifting
  `container_start_byte`/`container_end_byte` by +2 per replaced byte for every block
  after the first bad byte.
  Seen: `_byte_offset` computes `len(text[:char_idx].encode(encoding, errors=errors))`
  with `errors="replace"` on the lossy rung (twincat_unwrap.py:137-152), while the
  docstring promises offsets "computed by re-encoding the decoded-text prefix ... with
  the same codec the decode ladder used" — the same codec, but not the same bytes.
  `line_map.container_hash` still matches the on-disk file, so nothing downstream can
  detect the skew.
  Expected: byte anchors that address the original file's bytes, or no LineMap at all on
  the lossy rung. Reachable only for files that fail both `utf-8-sig` and `cp1252`
  (cp1252 rejects only 0x81/0x8D/0x8F/0x90/0x9D), and material only if the apply gate
  ever splices a degraded file by these anchors — that consumer is P15-C's surface; a
  Carried-in note in docs/plans/v2/P15-C.md hands the question over.
  How found: read of `_decode_with_ladder` against the serializer's byte-splice
  dependency named in the module docstring.
  Suggested disposition: DEF-nn if P15-C finds the splice reachable at a degraded stage;
  otherwise candidate (suppress the LineMap on the lossy rung).

- [P15A-06] S2 contract-drift | backend/app/parsers/st_parser.py:723@56147ff | safety-critical: no
  Claim: A container's FILE node span is in unwrapped-text coordinates while every unit
  node span is container coordinates, so `_owning_node` (network_exchange.py:420-439)
  matches container-coordinate pragma lines against a mixed set — a NetVar pragma in a
  GVL whose container line exceeds the extracted line count is dropped silently, no
  candidate and no warning. KNOWN: decision `0100` decision 2 records exactly this and
  leaves the correction to its own gate; test_criterion_7.py:32-38 documents the
  workaround (single-unit containers keep the two spans the same width);
  test_network_exchange.py sidesteps it with synthetic whole-text spans.
  Seen: `file_span = Span(start_line=1, ..., end_line=total_extracted_lines, ...)`
  (st_parser.py:722-723) against `_member_span`'s `container_start_line`-based spans
  (st_parser.py:390-425). Blueprint §5 and `Span`'s own docstring (models.py:187-194):
  spans are "always in original source-file coordinates".
  Expected: one coordinate system per column; `0100` names the open question and the
  node-id-invalidating blast radius of fixing it.
  How found: read of `_parse_container` cross-checked against `_owning_node`; re-derived
  against `0100` decision 2 (suspected duplicate — logged anyway per ledger rules).
  Suggested disposition: record-only (route `0100`'s open question through the P15-M
  gate so it stops being parked).

- [P15A-07] S3 record-drift | backend/app/graph/incremental.py:57@56147ff | safety-critical: no
  Claim: §6 incremental indexing is dormant: `files_needing_reparse`/`index_state_for`
  have zero production callers, and every ingest re-parses and re-indexes every file.
  Seen: `git grep` finds callers only in backend/tests/graph/test_incremental.py.
  `ingest_project` (project_walk.py:487-496) parses the full walk unconditionally.
  P1-D's board row reads "incremental.py content-hash change detection;
  re-index-then-recompute proven" — proven in tests, wired into no driver. The W5-H.b
  `cut` row covers pagerank only.
  Expected: `0016` Q4 retains full re-parse as the recorded correctness floor, so
  behavior is *correct*; what drifts is the record surface — blueprint §6's "re-parse
  only what changed" steady state and incremental.py's own docstring ("The output feeds
  the builder's ingest set C") describe wiring that does not exist.
  How found: grep for the two producer names across backend/app (content mode); read of
  the ingest driver.
  Suggested disposition: candidate (wire it, or record full-re-parse-per-ingest as the
  shipped v1 behavior).

- [P15A-08] S5 smell | backend/app/graph/project_walk.py:416@56147ff | safety-critical: no
  Claim: Walk warnings accumulate duplicate rows forever: they name paths `index_file`
  never runs for, so phase 1's per-file DELETE never reaps them and every re-ingest of
  the same troubled tree appends the same rows again.
  Seen: the code says so itself — "a duplicate-accumulation wart this block records
  rather than fixes" (project_walk.py:418-421). Compounded by P15A-01: the rows grow
  where no reader can see them.
  Expected: regenerate-per-ingest semantics (`0024` Q3) for every persisted warning.
  How found: read; in-code acknowledgment quoted.
  Suggested disposition: candidate (fold the reaper into P15A-01's fix).

- [P15A-09] S5 smell | backend/app/parsers/st_parser.py:175@56147ff | safety-critical: no
  Claim: Neither masker understands IEC ST's `$'` string escape, so a literal containing
  an escaped quote closes early and the tail leaks as code — misparse noise and
  potential false `WARN_ST_UNBALANCED_BLOCK`.
  Seen: `_mask_comments_and_strings` (st_parser.py:175-186) and
  `network_exchange.mask_comments` (network_exchange.py:357-361) both close on the next
  bare quote; the two fail identically, so the deliberate parser/scanner parity
  (network_exchange.py:46-48) is preserved.
  Expected: `$'` (and `$$`) treated as escapes inside single-quoted ST literals.
  How found: read of both maskers side by side.
  Suggested disposition: candidate.

- [P15A-10] S5 smell | backend/app/parsers/st_parser.py:628@56147ff | safety-critical: no
  Claim: `_parse_plain` under-reports the last unit's `end_line` by one when the file
  has no trailing newline: `end_line = text.count("\n", 0, len(text))` counts
  separators, not lines.
  Seen: st_parser.py:627-629; a two-line `PROGRAM P\nEND_PROGRAM` yields
  `end_line=1`.
  Expected: the unit's span to cover its last line. Plain `.st`/`.exp` only; containers
  are unaffected.
  How found: read; offset-arithmetic hunt item.
  Suggested disposition: candidate.

- [P15A-11] S5 smell | backend/app/parsers/twincat_unwrap.py:276@56147ff | safety-critical: no
  Claim: Block line counts use `str.splitlines()` (which counts `\x0b`, `\x0c`,
  `\u2028`, lone `\r` as breaks) while `_parse_container` slices extracted text by
  `split("\n")` (st_parser.py:703) — one such character inside a CDATA body silently
  shifts every later block's text slice and span.
  Seen: the two line disciplines named above.
  Expected: one line discipline across the unwrap/parse seam.
  How found: read of both halves of the seam; no corpus file currently carries such a
  byte, so this is latent.
  Suggested disposition: candidate.

- [P15A-12] S5 smell | backend/app/graph/builder.py:332@56147ff | safety-critical: no
  Claim: A project set exceeding `MAX_QUERY_LIMIT` (5000) nodes fails the whole ingest
  via `ProjectTooLargeError` — a deliberate, recorded refusal (`0016` Q4) whose
  escalation (reverse-reference index, schema bump) is parked at "W7/M5", which no
  longer exists as a schedule.
  Seen: builder.py:331-341; an engineer with a large real project has no recovery.
  Expected: nothing different today — logged so the disposition gate re-homes the
  escalation decision instead of leaving it pointing at a retired schedule.
  How found: read; `0016` Q4 cross-checked.
  Suggested disposition: record-only.

**Coverage.** Read end to end at `56147ff` (backend/ verified byte-identical
`56147ff..HEAD`, `git diff --stat` empty): all 11 files of backend/app/graph/ (4626
lines), st_parser.py, twincat_unwrap.py, degradation.py, base.py, routes/ingest.py, and
the four 42-line parser stubs + parsers/__init__.py — confirmed inert: every member
raises NotImplementedError and no module outside backend/app/parsers/ imports any stub
(git grep, zero matches). Cross-checks outside the read_set, read-only:
routes/findings.py:100-137 (the one `warnings_for_project` caller) and decision `0100`
(re-derived for P15A-06). Tests read targeted, per the brief's method:
test_walk_degradation.py whole; test_store.py, test_criterion_7.py,
test_network_exchange.py by grep against specific questions. NOT read: the other six
graph test modules, the six parsers test modules + golden/, test_ingest_route.py,
test_workspace_project_name.py — the code raised no question those files answer;
their quality census is P15-J's surface. Serializer/line_map consumers deliberately
untouched (P15-C); route surfaces beyond ingest untouched (P15-B). No fix was applied
anywhere; the working tree's backend/ is unchanged.

## P15-B — routes, contracts, config

- [P15B-01] S2 contract-drift | backend/app/routes/jobs.py:161@56147ff | safety-critical: no
  Claim: `POST /jobs/{job_id}/cancel` emits a `409` (`ERR_JOB_TERMINAL`) for a terminal
  job, and the frozen contract declares only `200`/`401`/`404`/`500` on that path — a
  status a route actually emits that the envelope does not describe.
  Seen: `cancel_job` raises `APIException(..., status_code=409)` (routes/jobs.py:154-162);
  contracts/openapi.json:1279-1335 declares no `409`;
  `test_declared_status_codes_are_exactly_the_0027_set` pins the declared set to
  `{200, 202, 400, 401, 404, 422, 500}` (test_envelope_freeze.py:521-547) — over the
  contract FILE, so a runtime-only status is invisible to it.
  Expected: the code and the record agree — `0011` designs `ERR_JOB_TERMINAL`/409 as
  "already ships — preserved verbatim" and test_jobs.py:181 pins it — so the drift is
  the contract's: `0026` froze the envelope without declaring a status `0011`-era code
  already emitted.
  How found: read of `cancel_job` against the contract's path item; `git grep
  ERR_JOB_TERMINAL -- docs/` (one hit, `0011`).
  Suggested disposition: candidate (declare the 409 at the next envelope opening,
  amending the status-set pin and the record together; or re-house the refusal as a
  404-by-code like every other read refusal — either way a record decides).

- [P15B-02] S2 contract-drift | backend/app/routes/repair.py:11@56147ff | safety-critical: no
  Claim: The three stub POSTs disagree with their declared envelopes in both
  directions: `/repair` and `/sitl/run` REQUIRE a JSON-object body the contract
  declares no `requestBody` for and mint job rows that can never run, and
  `/sitl/deploy` answers `200 {"status": "deployed", "target": "local-sim"}` having
  deployed nothing.
  Seen: all three take `payload: dict` with no default (repair.py:11, sitl.py:11,
  sitl.py:17) — a required body; contracts/openapi.json declares no requestBody on any
  of the three (lines 1005-1137). `/repair` and `/sitl/run` call
  `job_store.create_job_async` directly, bypassing the executor, and the task registry
  holds exactly six names — ingest, generate, dummy_simulation, verify,
  requirements_extract, requirements_formalize (main.py:54-146) — so a `repair` or
  `sitl_run` row is never leased and sits `queued` forever. Probe: authenticated
  `POST /repair {}` → 202 with a full Job row; `POST /sitl/deploy {}` →
  `200 {"status": "deployed", "target": "local-sim"}`.
  Expected: the contract's summaries ("Submit repair job", "Deploy logic to simulation
  target") describe behavior no route has. Suspected duplicates: `0097` decision 1
  deliberately leaves `/repair` hollow ("stays the hollow route"); the SITL surface is
  deferral-era (`0007`, `0081`) — but no record found that licenses `/sitl/deploy`'s
  false `deployed` claim to an authenticated caller, which is arguably S1.
  How found: read of the three stubs; task-registry census in main.py; TestClient probe
  (scratchpad data dir, evidence section 7).
  Suggested disposition: record-only for `/repair` (already adjudicated); candidate for
  the SITL pair (refuse honestly — e.g. a named 404/`ERR_*_NOT_IMPLEMENTED` — or record
  that the stubs stand until the SITL release).

- [P15B-03] S3 record-drift | PROGRESS.md:364@56147ff | safety-critical: no
  Claim: The `P13-G` row's gate answer A1 states `POST /repair` is "a declared address
  whose 422 cannot fire", and the machine contradicts it: the 422 fires.
  Seen: probe — authenticated `POST /repair` with no body → `422
  ERR_REQUEST_VALIDATION`; with `[1, 2]` → `422`. The stub's `payload: dict` is a
  required body, so validation is reachable. The "cannot fire" reasoning fits `/verify`'s
  pre-`P13-A` stub (no body parameter at all — test_envelope_freeze.py:687-694 records
  that mechanism) and was transplanted onto a stub with a different shape.
  Expected: a row's parenthetical about the machine should be true of the machine
  (the `a-records-claim-about-the-machine-can-be-false` class).
  How found: TestClient probe, evidence section 7.
  Suggested disposition: record-only (correct the sentence wherever the fix wave
  restates it; nothing behavioral moves).

- [P15B-04] S2 contract-drift | backend/app/routes/findings.py:78@56147ff | safety-critical: no
  Claim: The `IngestFindings` wire contract asserts the implication P15A-01 falsifies —
  "An unknown project is not an error. It comes back with both lists empty" — and the
  one UI consumer renders the false side of it as fact.
  Seen: the wire-visible docstring (findings.py:78-80, copied into
  IngestFindings.schema.json) and the path description (contracts/openapi.json:1339)
  both read both-empty as "nothing was ingested under that name". Per P15A-01, a
  project whose root was unreadable at walk time persists a
  `WARN_WALK_PATH_UNREADABLE` row and returns both lists empty — same wire shape.
  `app.js`'s `ingestFindingsMessage` (app.js:1197-1230) then renders "The ingest
  stamped no PLC project name ... The ingest recorded no warnings." — the second
  sentence affirmatively false while the warning sits unreachable in the store.
  Expected: this is the Carried-in question answered: the contract does not document
  the ambiguity, it denies it; no consumer distinguishes the two states.
  How found: read of the wire docstring against P15A-01's mechanism; read of the
  renderer. Suspected duplicate: P15A-01 (same root cause, new surface).
  Suggested disposition: DEF-nn — same defect as P15A-01; note that fixing the read
  path (warnings reachable without the `files` JOIN) makes the contract prose true
  again, so the fix wave should treat prose and JOIN as one item.

- [P15B-05] S2 contract-drift | contracts/schemas/VerifyRequest.schema.json:5@56147ff | safety-critical: no
  Claim: The schema description still says "The body is validated and is not yet
  consumed by an engine: the verification agent that reads it is P13-F" — false since
  `P13-F` shipped and doubly so since `P14-F` wired the engine.
  Seen: `verify_task` (routes/verify.py:798-891) reads the stored answer the body
  names, runs the verification agent, and `engine_verdicts` runs NuSMV per posed
  property. The freeze test's generated-pair comparison excludes descriptions ("this
  repo's prose, not Pydantic's", test_envelope_freeze.py), so nothing pins the sentence.
  Expected: schema descriptions are contract prose (`0116` decision 8's class — that
  known item covers `VerificationReport.schema.json`'s `property` sentence; this is the
  same class in a different file and is in no intake list).
  How found: read of the description against the shipped task path.
  Suggested disposition: candidate (amend the description at the next authorized
  `contracts/` opening; fold into whatever `0116` D8's residue disposition becomes).

- [P15B-06] S2 contract-drift | backend/app/main.py:204@56147ff | safety-critical: no
  Claim: The served `/openapi.json` advertises `/` — a 29th path the frozen contract
  does not declare — because `@app.get("/")` lacks the `include_in_schema=False` that
  `0028` decision 4 deliberately gave `/ui`, and no test compares served paths to
  frozen paths, so the divergence is unpinned (S4 facet).
  Seen: probe — served-not-frozen: `['/']`, frozen-not-served: `[]`. Every freeze pin
  loads `contracts/openapi.json` from disk (test_envelope_freeze.py `_contract()` /
  `OPENAPI_PATH`); none reads `app.openapi()`.
  Expected: `0028` decision 4's reasoning ("the generated schema agreeing with that
  record") applies to `/` exactly as to `/ui`.
  How found: TestClient probe comparing the two path sets, evidence section 7.
  Suggested disposition: fix-now at the fix wave (one-line `include_in_schema=False`;
  backend/ only, no contract movement), plus optionally a served-vs-frozen path-set pin.

- [P15B-07] S4 test-gap | contracts/schemas/RequirementsFormalizeRequest.schema.json:1@56147ff | safety-critical: no
  Claim: `RequirementsFormalizeRequest.schema.json` is the one contract schema whose
  CONTENT is compared by nothing: an edit to the Pydantic model that nobody mirrors
  into the file drifts silently — the exact class both census tests name in prose.
  Seen: the freeze test's generated-pair tuple has ten entries and stops at
  `VerificationConfigRequest` (test_envelope_freeze.py:595-616); `ALL_SCHEMA_FILES` in
  test_contracts.py:52-88 does not list it (no parse check either). Its only pins are
  the components `$ref` and file existence (test_envelope_freeze.py:1455-1464) and a
  UI press test using `model_fields` (test_ui_generate.py:1412). Cross-check: every
  other request/response schema has a content-level consumer (e.g.
  test_apply_route.py:546, test_diff_route.py:331).
  Expected: "a pair absent from the tuple below is a pair nothing compares"
  (test_envelope_freeze.py's own words, twice).
  How found: per-schema grep census over backend/tests, then read of each hit.
  Suggested disposition: fix-now at the fix wave (add the eleventh pair, and the file
  to `ALL_SCHEMA_FILES`).

- [P15B-08] S5 smell | backend/app/routes/jobs.py:146@56147ff | safety-critical: no
  Claim: `cancel_job`'s terminal-state guard is check-then-act outside the store's
  writer lock, so the history rewrite its docstring says was fixed is still reachable
  in the window: a job reaching `succeeded` between the read and the write is
  overwritten to `cancelled`.
  Seen: `get_job_async` then `update_job_async(state="cancelled")`
  (routes/jobs.py:146-167); `JobStore.update_job` overwrites state unconditionally
  (jobs.py:268-293) — the writer lock serializes writes, not the route's
  read-check-write. `result_ref` survives, so a rewritten job's answer stays
  fetchable; the harm is a lying job history.
  Expected: the transition guard belongs inside the store's locked update (`0011`'s
  `InvalidTransition` design describes exactly that for the executor's internal path).
  How found: read of the route against the store's update; single-operator product, so
  the window is narrow — logged, not urgent.
  Suggested disposition: candidate.

- [P15B-09] S5 smell | backend/app/routes/generate.py:749@56147ff | safety-critical: no
  Claim: A stored-but-corrupt result file 500s where every sibling reader refuses by
  name: `read_generated_code` does bare `json.loads` + `model_validate`, so a mangled
  `generated/{job_id}.json` is `ERR_INTERNAL_SERVER_ERROR` while the repair-trace
  reader coins `ERR_REPAIR_TRACE_UNREADABLE` (generate.py:1017-1062) and the
  requirements reader `ERR_REQUIREMENTS_UNREADABLE` for the same situation.
  Seen: generate.py:749-750; verify.py:993-994 (`read_verification_report`) shares the
  shape. The repair-trace comment block (generate.py:189-194) states the principle —
  "a stored file that will not parse is a refusal this module makes deliberately" —
  that its two older siblings predate.
  Expected: reachable only via disk corruption or hand-editing; consistency, not
  urgency.
  How found: read of the three readers side by side.
  Suggested disposition: candidate.

- [P15B-10] S5 smell | backend/app/routes/generate.py:733@56147ff | safety-critical: no
  Claim: `ERR_RESULT_NOT_READY`'s message tells the caller to "Poll /jobs/{job_id}
  until it succeeds" even when `job.state` is `failed` or `cancelled` — advice that can
  never come true for a terminal job.
  Seen: generate.py:730-736 interpolates the state into the same sentence
  ("Generation job X is failed and has produced no answer. Poll ... until it
  succeeds."); verify.py:976-981 duplicates the shape.
  Expected: a failed job's honest next step is reading the row's error, not polling.
  How found: read; error-path hunt item.
  Suggested disposition: candidate.

- [P15B-11] S5 smell | backend/app/routes/generate.py:139@56147ff | safety-critical: no
  Claim: A count restated in prose has been carried forward false: generate.py's
  comment says the freeze pins "the `400` set to exactly two other routes
  (test_envelope_freeze.py:568-576)" while the pinned set has four members and lives
  at test_envelope_freeze.py:711-717.
  Seen: with_400 == {/ingest, /context/preview, /source/window, /context/text}; the
  comment predates `/source/window` and `/context/text` joining it. verify.py:103
  already says "exactly four". Same class verify.py:197-201 removed a numeral to avoid.
  Expected: non-wire prose; worth a line in the fix wave's sweep, no more.
  How found: read of the comment against the pin.
  Suggested disposition: candidate.

- [P15B-12] S5 smell | backend/tests/test_ui_workspace.py:175@56147ff | safety-critical: no
  Claim: `0116` decision 4's residue — two `test_ui_workspace.py` docstrings
  describing a give-up ceiling the page no longer has — is confirmed unchanged, and it
  is in NOBODY's list: the known-items intake enumerates `0116` D3/D6/D7/D8 and omits
  D4, so without this entry the disposition gate loses it.
  Seen: app.js:125-138 (`POLL_MAX_ATTEMPTS = 1800` retained, "NO LONGER GATES A
  RUNNING JOB"); test_ui_workspace.py:175 and :195 still pin the constants; the two
  stale docstrings (`test_the_polling_loop_declares_a_give_up_condition`,
  `test_the_page_waits_out_the_servers_own_worst_case`) still read as though the count
  were the give-up condition, exactly as `0116` D4 left them "for the next block that
  owns that file".
  Expected: `0116` D4 says so itself; this entry only routes it into the merge.
  How found: `git grep POLL_MAX_ATTEMPTS`; read of `0116` D4; intake list re-read.
  Suggested disposition: record-only (add to the `0116` residue item at P15-M; the fix
  wave block that owns test_ui_workspace.py corrects the prose).

**Coverage.** Read end to end at `56147ff` (backend/ and contracts/ verified
byte-identical `56147ff..HEAD`, `git diff --stat` empty, and the working tree's
backend/ untouched): contracts/openapi.json (all 28 paths), all 33 files under
contracts/schemas/, all 16 files of backend/app/routes/ (ingest.py skimmed for
registration only — P15-A's), config_store.py, errors.py, version.py.
`0120` decision 2's additive claim re-derived against the machine, not the record:
structural diff v2.0.0..v3.0.0 = paths added {/config/verification,
/requirements/formalize}, schemas added {RequirementsFormalizeRequest,
VerificationConfigRequest, VerificationConfigView}, zero removals of any kind (the tag
diff is 490 insertions, 0 deletions), now 28/33, HEAD's contracts/ byte-identical to
v3.0.0 — the claim stands. Missing-auth sweep: main.py:177-201 mounts every router but
health with `Depends(verify_bearer_token)`; the Phase 13/14 additions (config,
requirements) are protected; unauthenticated surface is exactly /health, /, /ui and the
static mount, per `0028`. Tests: test_contracts.py, test_config_route.py,
test_errors.py, test_health.py whole; test_envelope_freeze.py targeted by symbol
(status-set pin, 400-set pin, generated-pair tuple, requirements pins, verbs pin);
test_jobs.py, test_apply_route.py, test_diff_route.py, test_ui_generate.py,
test_requirements_route.py by grep against specific questions. NOT read:
test_verify_route.py, test_generate_route.py, test_source_route.py,
test_findings_route.py beyond greps — the code raised no question only those files
answer; their quality census is P15-J's. Cross-checks outside the read_set, read-only:
main.py (wiring, auth, `/` registration), backend/app/jobs.py:268-327 (`update_job`),
backend/app/ui/app.js:125-138 and :1192-1235, decisions `0011`, `0116` D4/D8, `0120`
D2, PROGRESS.md:364. One machine probe was run (TestClient against a scratchpad
AUTOMATIONAI_DATA_DIR, transcript in evidence section 7); it wrote nothing under the
repository. `/settings` checked and carries no new finding: the echo stub is unchanged,
pinned by test_contracts.py:295-325, adjudicated at `0087` D5 with retirement deferred
at `0089`. `/generate`'s repair-trace null asymmetry checked and found documented in
RepairTrace.schema.json itself (route sets no `response_model_exclude_none`,
generate.py:951, exactly as the schema says) — deliberate, not drift. `0116` D8's
stale `property` sentence confirmed still present in VerificationReport.schema.json —
already in the known-items intake, not re-logged. No fix was applied anywhere.

## P15-C — app spine, safety surfaces

- [P15C-01] S1 bug | backend/app/executor.py:798@56147ff | safety-critical: no
  Claim: A crash, kill, or drain-timeout shutdown mid-job followed by a restart inside
  the 300s lease window leaves a zombie `running` row that starves its job class's lane
  for the entire process lifetime — for the write class (ingest, the only WRITE task,
  main.py:53-58 with MAX_CONCURRENT_WRITE_JOBS=1) every later ingest queues forever
  until yet another restart lands after lease expiry.
  Seen: `reclaim_expired_leases` has exactly one caller, `start()` (executor.py:798;
  `git grep -n -e reclaim_expired_leases -- backend/app` = the def and that call) — no
  runtime reclamation exists. `lease_next`'s concurrency census counts every `running`
  row with a registered task toward the class caps without reading `lease_expires_at`
  (executor.py:571-584), and only `queued` rows are candidates, so an expired-lease
  `running` row is never re-leased and never stops counting. `stop()` waits
  STOP_DRAIN_TIMEOUT_SECONDS=5.0 then cancels in-flight tasks (executor.py:814-833);
  CancelledError matches none of `run()`'s handlers (`except Exception` excludes it on
  3.11), so the row stays `running` with a lease that expires up to 300s after the
  kill. Restart before that instant: reclaim sees the lease valid and skips; after that
  instant nothing ever looks again. A READ zombie halves the read cap of 2 the same way.
  Expected: blueprint §3's queue does not starve on the crash the recovery was built
  for; `0011`'s reclamation fires only when the restart happens to come more than
  LEASE_DURATION after the kill, which a supervisor relaunch never does.
  How found: read of the census against the reclaim's single call site; test sweep —
  test_executor_recovery.py drives reclaim only by direct call after a hand-expired
  lease, and no test restarts an executor within the lease window (the S4 facet).
  Suggested disposition: DEF-nn (fix wave: exclude expired leases from `lease_next`'s
  census, or run reclaim periodically from the worker loop; either alone closes it).

- [P15C-02] S1 bug | backend/app/parsers/twincat_unwrap.py:288@56147ff | safety-critical: yes
  Claim: Filling a block that was empty (or single-line with no newline) at ingest
  through the product's text door writes LF line endings into a CRLF TwinCAT
  container, and nothing on the apply path catches the flip.
  Seen: `line_ending` is classified `CRLF if "\r\n" in raw_block.content else LF`
  (twincat_unwrap.py:288-292), so empty content — `<![CDATA[]]>`, e.g. the committed
  FB_Pump `Speed.Get` declaration, asserted zero-length at
  test_serializer_twincat.py:298 — records LF whatever the container uses.
  `encode_block_text` then normalizes the whole replacement to
  `block.line_ending.sequence` (serializer_twincat.py:382-387), so a CodeEdit
  targeting `FB_Pump.Speed.Get/declaration` splices LF-terminated text into a CRLF
  file. The round-trip proof cannot object: the spliced XML is well-formed, the stage
  stays `structured`, the block resolves — the re-unwrap just records LF again. The
  hunt instruction this block was given — "verify the gate would catch a flipped
  write rather than serialize it" — is answered no for exactly this case.
  Expected: the text door's own promise, "a text-domain edit lands in the ending the
  block was observed to use" — an empty block observed no ending, and guessing LF is
  wrong for every TwinCAT-authored (CRLF-native) container. Bytes outside the edit
  stay untouched; the flip is confined to the substituted block.
  How found: read of the classifier and `encode_block_text` as one seam; fixture
  cross-check — the zero-length-block test (test_serializer_twincat.py:294-313)
  passes CRLF bytes through the byte door, so no pin covers the text door's
  empty-fill.
  Suggested disposition: DEF-nn (fix wave: default an ending-less block to the
  container's dominant ending — or CRLF for TwinCAT containers — in the unwrap; the
  change lands inside the serialization gate, hence the flag).

- [P15C-03] S5 smell | backend/app/apply.py:628@56147ff | safety-critical: yes
  Claim: `write_into_project` replaces each source without re-verifying the on-disk
  bytes still equal `PreparedContainer.original`, so a save landing in the
  milliseconds between `apply_generated_code`'s hash check and the replace is
  clobbered — and the backup preserves the prepare-time original, not the just-lost
  save.
  Seen: the replace loop writes `container.result.content` over `container.source`
  unconditionally (apply.py:628-631); the backups written first are
  `container.original` (apply.py:624-626), bytes read at prepare time. The window is
  one request wide — the confirm request re-runs the whole pipeline (`0033` D8,
  generate.py:896-902) — so the exposure is milliseconds, not the user's think time.
  Expected: nothing structurally better exists on Windows (`os.replace` has no
  compare-and-swap); the recorded design already shrank the window to its floor.
  Logged so the gate owns the residual window consciously rather than by silence.
  How found: read of the two loops against the route's re-run.
  Suggested disposition: record-only.

- [P15C-04] S5 smell | backend/app/routes/generate.py:922@56147ff | safety-critical: yes
  Claim: The apply confirmation echoes the file list only, so an engineer who edits a
  container and re-ingests between fetching the diff and confirming the apply gets
  content written that no diff ever showed — same file list, different bytes — with
  `StaleLineMapError` disarmed by the re-ingest.
  Seen: `ApplyRequest.files` is the whole confirmation (`0038` D1's deliberate
  design); the mismatch check compares names in order and nothing else
  (generate.py:922-933). The stale refusal pins bytes against the persisted map
  (test_apply_route.py:441-463 proves it fires for an edit alone) — but a re-ingest
  refreshes the map to the edited bytes, so edit + re-ingest + confirm applies the
  stored answer into surroundings the reviewed diff never showed, silently.
  Expected: two deliberate acts in sequence on a single-operator loopback product, so
  this is a gap to re-affirm or close, not an urgent defect. A per-container content
  hash echoed beside the list (`RewrapResult.content_hash` is already computed) would
  close it without new mechanism.
  How found: read of the confirmation check against what the diff response carries;
  `0038` D1 re-read.
  Suggested disposition: candidate (extend the confirmation with the produced content
  hash at the next authorized contract opening, or record the narrowness as accepted).

- [P15C-05] S5 smell | backend/app/executor.py:756@56147ff | safety-critical: no
  Claim: Crash recovery requeues a `running` row without honoring `cancel_requested`,
  so a job the user cancelled before the crash is re-leased on restart and re-runs
  its side effects from the start until its first checkpoint, instead of cancelling
  immediately.
  Seen: `reclaim_expired_leases` resets lease fields only (executor.py:756-766);
  `lease_next` leases queued candidates without reading the flag
  (executor.py:586-595); `run()` starts the handler before any flag check — the first
  `ctx.checkpoint()` is the earliest the cancellation can land (executor.py:634-641,
  981-990). `request_cancel` cancels a queued row immediately only in the no-flag
  state (executor.py:711-719); a reclaimed row is queued with the flag up — a state
  that path never produces and no path inspects.
  Expected: the module's own semantics — "`cancelled` asserts that work actually
  stopped" — extended over a crash: a cancelled-then-crashed job should not do fresh
  work on recovery.
  How found: read of the three sites as one path; no test constructs the
  reclaimed-with-flag state.
  Suggested disposition: candidate (reclaim transitions a flagged row straight to
  `cancelled`, or `run()` checks the flag before dispatching the handler).

- [P15C-06] S5 smell | backend/app/parsers/serializer_twincat.py:209@56147ff | safety-critical: yes
  Claim: `_check_replacement` refuses `]]>` only inside CDATA-wrapped blocks, but
  `]]>` in a plain-text block also breaks XML well-formedness (the CDEnd rule), and
  the pin blessing the allowance states the false half: "``]]>`` only breaks a
  CDATA-wrapped block" (test_serializer_twincat.py:475-487).
  Seen: the plain-block branch refuses `<` and `&` only (serializer_twincat.py:
  209-217), while the module contract says a replacement that would break
  well-formedness is a refusal (serializer_twincat.py:37-39). Unreachable through the
  product: `CodeEdit`'s validator pre-empts `]]>` wholesale (structured.py:278-284),
  and a byte-domain caller's bad splice dies at the apply layer's round-trip proof,
  whose re-unwrap runs a real `ET.fromstring` well-formedness check
  (twincat_unwrap.py:227-255) — the harm is a less precise refusal, not a bad write.
  Expected: either the check covers plain blocks too, or the pin's rationale sentence
  stops claiming XML permits it.
  How found: read of `_check_replacement` against the XML CDEnd rule; reachability
  traced through the validator and the proof.
  Suggested disposition: candidate (one-line check extension plus the docstring fix,
  together).

- [P15C-07] S5 smell | backend/app/jobs.py:22@56147ff | safety-critical: no
  Claim: `resolve_data_dir`'s docstring promises "Never returns a CWD-relative path",
  and the env-override branch breaks it: `AUTOMATIONAI_DATA_DIR=data` returns the
  relative `Path("data")` verbatim, landing every write under whatever the CWD is.
  Seen: `return Path(override)` with no absoluteness check (jobs.py:32-34);
  test_jobs.py:17-36 pins verbatim honoring (with an absolute value) and
  test_jobs.py:39-58 pins absoluteness for the default branch only. Every in-repo
  setter passes an absolute path; the exposure is an operator- or launcher-set
  relative value, which would silently put jobs.db, backups and generated answers
  inside the install payload the docstring exists to protect.
  Expected: the docstring's own sentence — refuse or resolve a relative override, or
  scope the claim to the default branches.
  How found: read; test_write_containment.py cross-checked for which branch its
  guarantee rests on (it sets the override absolute).
  Suggested disposition: candidate.

**Carried-in answer (P15A-05).** The apply gate cannot splice by the lossy rung's
skewed byte anchors: both doors re-unwrap the on-disk file and refuse any stage below
`structured` before `rewrap` runs (`prepare_container`, apply.py:404-412;
`rewrap_file`, serializer_twincat.py:336-343), and the lossy rung always degrades the
stage (`fall_back_to_regex`, twincat_unwrap.py:147-149) — same bytes, same ladder,
same refusal. A file healthy at ingest but lossy at apply is refused by that same
check; healthy at apply but lossy at ingest dies in `rewrap`'s `container_hash`
comparison (serializer_twincat.py:263-269). The only theoretical opening is the
double read inside `prepare_container` (`read_bytes` at apply.py:400, `unwrap`
re-reads at :404): a same-microsecond file swap could stage-check different bytes
than are spliced — and behind even that stands the round-trip proof re-unwrapping the
output with a real XML parse. Verdict: **P15A-05 stays S2**; its fix (suppress or
correct the LineMap on the lossy rung) is candidate-grade, not a write-corruption
defect. No test pins this refusal composition end to end — worth one degraded-file
apply test in the fix wave beside whatever P15A-05's disposition becomes.

**Coverage.** Read end to end at `56147ff` (backend/ and contracts/ verified
byte-identical `56147ff..HEAD`, `git diff --stat` empty; the working tree's backend/
untouched): all ten spine modules (executor.py, apply.py, jobs.py, main.py,
external_assets.py, auth.py, bootstrap.py, diff.py, plus the write-back pair
serializer_twincat.py and line_map.py — 3525 lines) and all fifteen read_set test
files in full (4672 lines). Cross-checks outside the read_set, read-only:
routes/generate.py:770-948 (the diff/apply/confirm seam — the confirm request
re-runs the pipeline, which P15C-03/04 lean on); llm/structured.py:254-285
(`CodeEdit`'s pre-validation); parsers/twincat_unwrap.py (decode ladder, the
`ET.fromstring` well-formedness check, block scan, line-map build — P15-A's surface,
re-read because the gate's refusals compose with it); context/sources.py:91-144
(`resolve_readable_source`: resolves before checking, refuses empty/absolute/
backslash, message leaks no root — the containment `apply_generated_code` and
`write_into_project` rest on) with graph/project_walk.py:99-132
(`resolve_projects_root` returns a resolved, cwd-contained root); errors.py by grep
(envelope `detail` field). Grep sweeps with exit codes in the evidence:
`reclaim_expired_leases` callers (exactly one, `start()`); Job Object. On which:
**no Job Object code exists in the backend** — executor.py spawns no process; the
Job Object is the frozen WPF supervisor's (`frontend/AutomationAI/Native/
JobObject.cs`, `KILL_ON_JOB_CLOSE`), referenced from verification/engine.py:613-615,
llm/provider.py:370-371 and routes/shutdown.py:6. The brief's read_set comments
naming executor.py as "Job Object" and main.py as "the untrusted-content
declaration's mount point" both point at surfaces that live elsewhere: child-process
containment belongs to P15-F (engine) and P15-D (CLI provider), and the
untrusted-content declaration is assembled in routes/generate.py, repair/repair.py,
requirements/extract.py, requirements/formalize.py and verification/verify.py —
P15-D/P15-F surfaces, named here so neither misdirection hides a gap. Checked and
carrying no new finding: bootstrap's loopback bind (127.0.0.1 with
SO_EXCLUSIVEADDRUSE against local port hijack; cross-process drills in
test_bootstrap_port.py including the fail-closed no-token launch); auth
(constant-time compare, fails closed on unset and empty token, dev bypass an
explicit '1' only; test_auth_surface.py's allowlist enumeration with staleness and
dead-entry guards); `ensure_asset`'s bare-name/.exe asymmetry (already recorded at
P14-B in test_external_assets.py:437-442 — not re-logged); PATH as
`resolve_external_binary`'s unpinned third step (the recorded order, `0017:84` /
`0070` D2); diff.py (formats only, same decode both sides); line_map resolution
arithmetic (boundaries, empty blocks, overlap and duplicate refusals all pinned).
NOT read: routes/ beyond the generate.py seam (P15-B's), llm/provider.py and
credentials (P15-D), verification/** (P15-F), context/ beyond sources.py:60-160
(P15-D). No fix was applied anywhere; no probe was run; the working tree's backend/
is unchanged.

## P15-D — LLM, requirements, repair

- [P15D-01] S1 bug | backend/app/llm/provider.py:496@56147ff | safety-critical: no
  Claim: `0119` D3 confirmed unchanged, with the seam pinned: `AnthropicCliProvider.complete`
  discards stdout on every non-zero exit, so a CLI that reports its failure in its own
  JSON envelope on stdout surfaces as `claude exited N: no stderr`, and the reason is gone.
  Seen: `if returncode != 0: raise ProviderUnavailableError(f"{CLI_EXECUTABLE_NAME} exited
  {returncode}: {stderr.strip() or 'no stderr'}")` (provider.py:493-497); `stdout` is in
  scope at :490 and unused on that path. The seam is exactly there and nowhere lower:
  `_run_cli` returns stdout faithfully on a non-zero exit, and
  `test_llm_cli_transport.py:72-88` pins `stdout == "partial output"` beside
  `returncode == 3`. The timeout path (:392-398) loses both streams, differently and
  acceptably — the child was killed.
  Expected: the change `0119` D3 already weighed — carry a truncated stdout into the error
  when stderr is empty — so an abort of this shape becomes diagnosable instead of costing a
  re-run to characterise (it cost `P14-J` 10 of 12 fixtures and 5 live calls).
  How found: read with `0119` D3 open beside it; the transport test file read whole.
  Suggested disposition: fix-now at the fix wave (already in the known-items intake; this
  entry is the precise seam). The test pin is P15D-11.

- [P15D-02] S1 bug | backend/app/llm/provider.py:286@56147ff | safety-critical: no
  Claim: a 2xx response whose body is not JSON escapes `complete` as a raw
  `json.JSONDecodeError`, not a `ProviderError`, so a misconfigured OpenAI-compatible
  endpoint answering 200 with HTML fails the generation job unclassified instead of drawing
  the typed refusal this layer promises.
  Seen: `return _extract_openai_text(response.json())` sits in the retry loop's `else`
  branch with no handler for the decode (provider.py:284-286). `_extract_openai_text`
  guards shape only, and its own docstring names exactly this hazard class — "a `KeyError`
  escaping this layer would reach a caller as something other than a `ProviderError`"
  (:307-313). `generate_task` catches `ProviderError` and `StructuredOutputError` only
  (routes/generate.py:587-596), so the decode error rides the generic job-failure path.
  The repair loop's blanket except absorbs it as `aborted` `JSONDecodeError: ...` — the one
  caller that survives it.
  Expected: `LLMProvider.complete`'s contract: "Return the model's completion, or raise a
  `ProviderError`" (provider.py:159-160).
  How found: read; `test_llm_provider.py:344-358` cross-checked — its "malformed response"
  is well-formed JSON of the wrong shape (`json={"choices": []}`), so the decode path has
  no pin.
  Suggested disposition: fix-now (route the decode into `ProviderResponseError`; one test).

- [P15D-03] S5 smell | backend/app/llm/provider.py:289@56147ff | safety-critical: no
  Claim: the HTTP transport shares `0119` D3's discard family — both non-2xx paths report
  only the status code and drop the response body, where an OpenAI-compatible endpoint
  puts its actual reason (`error.message`). This answers the brief's "does any other
  transport path share the pattern": yes, both of them.
  Seen: 4xx raises `ProviderResponseError(f"... refused the request with HTTP {status}")`
  (provider.py:287-292); 5xx becomes `ProviderUnavailableError(f"... returned HTTP
  {status}")`, retried then wrapped (:293-304). Neither path reads the body.
  Expected: parity with whatever P15D-01 gets — carry a truncated body when one exists.
  How found: read, prompted by the `0119` D3 question.
  Suggested disposition: candidate (fix beside P15D-01 in one pass).

- [P15D-04] S1 bug | backend/app/routes/generate.py:588@56147ff | safety-critical: yes
  Claim: a small `budget` silently strips the generation agent's entire system prompt —
  the untrusted-content declaration included — while the untrusted project content is
  still sent: the bundle records `agent_instructions` as excluded and the generation
  proceeds anyway.
  Seen: `GenerateRequest.budget` is `Field(default=None, gt=0)` — any value >= 1 is legal
  (routes/generate.py:257) and `AUTOMATIONAI_CONTEXT_BUDGET` reaches the same resolver.
  `assemble` funds the fixed sections first but may exclude them — "the tool may report
  that they do not fit" (budget.py:321-328); `PromptPayload.system` is then `""` by
  documented design (sources.py:322-324); `generate_task` sends
  `system=payload_text.system` unchecked (routes/generate.py:587-590); and both transports
  degrade an empty system to a prompt-only call (provider.py:256,488). The rendered
  generate_st.md is 5,621 chars, an estimated 1,847 tokens, so any budget under ~2,053
  (fillable is 90% of total) strips it; a budget that fits the instructions but not the
  question sends a generation carrying no `user_prompt` the same way. No test covers a
  fixed-section exclusion on the generation path (companion S4, folded here).
  Expected: `run-block` §5 lists "the untrusted-content declaration in the system prompt"
  as safety-critical (`0031` D5); a declaration silently not delivered on a reachable
  input is that surface failing open. The route should refuse — or floor the budget —
  when a FIXED section is excluded; the bundle already knows.
  How found: read of the assemble -> build_prompt_payload -> generate_task chain; the
  template's token cost measured (command in evidence).
  Suggested disposition: fix-now at the fix wave, through a record — the surface is
  safety-critical, so the fix is not in-flight latitude (`0020` D6).

- [P15D-05] S1 bug | backend/app/context/sources.py:224@56147ff | safety-critical: no
  Claim: the no-selection candidate pool is the first 200 nodes by id, not the project:
  nodes beyond `DEFAULT_QUERY_LIMIT` are invisible to the bundle — in neither `included`
  nor `excluded` — and the CONNECTED strategy's documented promise ("leads with the code
  the rest of the project depends on most") does not hold above 200 nodes, because the
  degree sort runs after an id-ordered cap.
  Seen: `select_pool` builds `GraphQuery(projects=...)` with no limit argument
  (sources.py:224), so `DEFAULT_QUERY_LIMIT = 200` applies (store.py:73,139) over
  `ORDER BY id LIMIT ?` (store.py:1233-1236); `truncated` comes back and is dropped —
  `select_pool` reads `.nodes`/`.edges` only (:219-233; the seeded path drops it the same
  way, cap `MAX_SUBGRAPH_NODES` 2000). `ContextBundle`'s class docstring claims the
  opposite: "A node dropped because the store capped a read is reported the only way the
  envelope allows, and the honest one: it appears in `excluded`" (budget.py:189-192) — no
  mechanism exists; nothing maps a store-capped drop into any section.
  Expected: either the docstring's sentence made true (the dropped ids cannot be listed,
  but the fact of the cap can be — the store hands back `truncated`), or the pool read
  raised to the real project size. As it stands a >200-member project previews as complete.
  How found: read plus store cross-check; no context test builds a >200-node store
  (companion S4, folded here).
  Suggested disposition: DEF-nn.

- [P15D-06] S1 bug | backend/app/context/sources.py:167@56147ff | safety-critical: no
  Claim: the read boundary has no staleness check: a file edited after ingest yields
  excerpts sliced by stale spans and shown — and sent to the model — as "the node's own
  source", though the hash that would detect the drift is already in the store.
  Seen: `_node_text` slices the live file by the stored span (sources.py:167-185);
  `_read_lines` reads whatever the file holds now (:147-164). The store keeps a per-file
  `content_hash` (store.py:110) consulted only by incremental re-ingest (store.py:1362).
  Nothing on the preview or generation path compares them.
  Expected: an excerpt attributed to a node is that node's text, or is flagged. Bounded
  downstream — the apply gate's stale-map refusals (P15-C's section) keep a wrong write
  from landing — so the cost is generation, verification and repair budget spent against
  text that is not the code, with nothing on the page saying so.
  How found: read; the `content_hash` producer/consumer trail grepped (in evidence).
  Suggested disposition: candidate (compare `content_hash` at the read boundary; exclude
  or warn on mismatch).

- [P15D-07] S3 record-drift | backend/prompts/README.md:6@56147ff | safety-critical: no
  Claim: the prompts README says the directory "is intentionally empty as of Milestone 1:
  no route yet issues a real prompt" — beside five agent prompts, in a product that
  renders and sends them from four adapters.
  Seen: README.md:5-9, unchanged since Milestone 1; the directory holds generate_st.md,
  requirements.md, verify_st.md, repair_st.md and formalize.md (F4's census, 775 lines).
  Expected: a README that names what the directory holds, or at least does not claim it
  holds nothing.
  How found: read (the whole prompt set is this block's F4).
  Suggested disposition: fix-now (doc lines).

- [P15D-08] S3 record-drift | backend/app/repair/__init__.py:12@56147ff | safety-critical: no
  Claim: the repair package's face says "models.py — the trace shapes. Pure, and served
  nowhere" and "Nothing here is on the wire... the trace has no fetch address until
  `P13-H` adds one" — false since `P13-H2`, and the module it describes says so itself.
  Seen: __init__.py:12 and :36-39 against models.py:6-14, which opens with the
  correction: "These models ARE served, and the line above this one used to say they were
  not" — `GET /generate/{job_id}/repair` returns `RepairTrace`, the schema mirrors the
  models field for field, and a pydantic class docstring on them is wire-visible. The same
  face also carries the stale "the `ERROR_HELP` census stays at 46" (:30-31).
  Expected: the package face agreeing with the package. This is CLAUDE.md's
  carried-forward-false shape: a reader who trusts the face concludes these docstrings are
  not wire-visible and edits one freely.
  How found: read of both files.
  Suggested disposition: fix-now (doc paragraphs).

- [P15D-09] S3 record-drift | backend/app/requirements/__init__.py:6@56147ff | safety-critical: no
  Claim: the requirements package's face opens "**There is no HTTP route, and that is the
  decision, not an omission**" — false since `P13-H`: `backend/app/routes/requirements.py`
  drafts, reads, replaces and formalizes the set on the wire.
  Seen: __init__.py:6-13, written before `0101`; the module count below it was updated
  when formalize.py landed, the route claim was not.
  Expected: as P15D-08.
  How found: read.
  Suggested disposition: fix-now (doc paragraph).

- [P15D-10] S5 smell | backend/app/llm/provider.py:17@56147ff | safety-critical: no
  Claim: both llm module docstrings claim in present tense that no route reaches them —
  "Nothing here is wired to a route. `/generate` is `P2-D`" (provider.py:17-18) and
  "Nothing here is imported by a route. `/generate` wiring is `P2-D`" (structured.py:25-27)
  — while routes/generate.py imports and drives both.
  Seen: routes/generate.py:49 imports from both packages, renders the template at :580,
  drives `generate_structured` at :588 and maps the provider errors at :591-596.
  Expected: the era framing rewritten as past tense, as models.py did for its own.
  How found: read plus grep.
  Suggested disposition: record-only, or fix beside P15D-08/09.

- [P15D-11] S4 test-gap | backend/tests/test_llm_provider.py:574@56147ff | safety-critical: no
  Claim: no test covers the exact `0119` D3 failure shape — non-zero exit, empty stderr,
  envelope on stdout — so the `no stderr` message is neither pinned nor contradicted; the
  suite is silent about the discard, not blessing it.
  Seen: `test_non_zero_exit_is_unavailable_not_a_response` supplies `stderr="not logged
  in"` and asserts it appears (:574-586); `test_llm_cli_transport.py` pins the stdout
  round-trip at the runner seam only (:72-88).
  Expected: P15D-01's fix lands with a pin: empty stderr plus a stdout envelope produces a
  message carrying the stdout head.
  How found: read of both test files against `0119` D3.
  Suggested disposition: fix wave, beside P15D-01.

- [P15D-12] S5 smell | backend/app/repair/coordinator.py:655@56147ff | safety-critical: no
  Claim: the `0119` D2 question — what would have caught the whole-budget spend earlier —
  answered: nothing detects stagnation. Consecutive iterations failing the same
  requirement with an unchanged counterexample run to cap by design;
  `identical_to_previous` catches an identical answer, never an identical failure.
  Seen: the loop terminates on all_pass/cap/timeout/abort only (coordinator.py:625-641);
  `identical = current == previous` (:655) compares answers. `0119` D2's run: 4
  iterations, 7 model calls, on code the checking agent judged correct.
  Expected: nothing recorded requires more — `0119` D2 places the control at the review
  screen. Logged because a cheap stagnation signal (failing req_id set and counterexample
  states unchanged across consecutive rounds -> surface or stop) is what would have turned
  a spent budget into one iteration and a sentence.
  How found: read with `0119` D2 open.
  Suggested disposition: candidate.

- [P15D-13] S5 smell | backend/app/repair/repair.py:102@56147ff | safety-critical: no
  Claim: suspected seam mismatch with P15-F's surface: `repair_st.md` tells the model the
  refuting run's symbols "come out of the engineer's own project" and that the property is
  shown "in the engineer's own symbol names" (repair_st.md:194-201), while `0116` D6
  records that the translator does not map every DEFINE back to an ST symbol — so a run
  can carry a name the prompt claims is the engineer's and is not.
  Seen: `_refuting_run` renders `counterexample.property` (the stored ST text per `0116`
  D8 — engineer's names, consistent) and every `assignment.symbol` verbatim
  (repair.py:102,114-119); the assignment symbols are whatever the trace carries.
  Expected: either every rendered symbol maps back (P15-F's read decides) or the prompt
  hedges its claim.
  How found: prompt read against `0116` D6; the translator itself is P15-F's read —
  logged-and-merged per this ledger's header rule.
  Suggested disposition: record-only pending P15-F; `P15-M` merges.

**Confirmed clean — stated so absence reads as a check rather than silence.**

- `credentials.py`, read whole (safety-critical surface): no environment fallback
  anywhere — the only environment read is the data-dir location; no secret in any message,
  repr or log (`CredentialError` carries no value by construction); the
  name-on-the-wire/secret-in-console split holds product-wide — `load_api_key` has exactly
  one product caller, the Bearer-header build (provider.py:226), and everything else
  traffics in `credential_name` only (sweep in evidence); `_credential_path` refuses
  separators so no store write can be steered; current-user DPAPI scope with app-scoped
  entropy; the setup command never echoes and never takes the key as an argument. One
  noted asymmetry, not a finding: `store_api_key` writes directly where review.py's
  writers go through tmp+`os.replace` — a torn ciphertext reads back as `CredentialError`
  ("store present but broken"), the safe direction.
- `0116` D7 confirmed to current state: `run_repair_loop` still takes no context
  (coordinator.py:437-451); `_NoProgress.checkpoint()` returns None (:274-298); the one
  live checkpoint sits before the loop (routes/generate.py:617). What a death or cancel
  mid-iteration actually does to the store and trace: `mark_loop_started`'s placeholder
  survives (repair/store.py:85-108), `write_trace` never runs, and the trace address
  serves `ERR_REPAIR_TRACE_INCOMPLETE` by the witness design (routes/generate.py:1031-1044)
  — but the already-valid answer_0 is discarded, because `_write_result` runs only after
  the loop returns (routes/generate.py:659): with the loop on, a mid-loop cancel or crash
  loses a generation the loop-off path would have stored. A task-level cancel propagates —
  `CancelledError` is deliberately not caught (coordinator.py:457-459). The fix seam is
  the one `0116` D7 names: a context kwarg threaded from `generate_task`, plus checkpoint
  calls at the iteration boundary.
- Prompt-vs-code claims re-derived TRUE: `member_path` "matching is case-insensitive"
  (generate_st.md:71-72, repair_st.md:119-121) — `casefold` at apply.py:163,339,424,468
  and serializer_twincat.py:224; verify_st.md's "there is no `unverifiable` at this
  version" (:126-127) — the agent-reply parser allows exactly pass/fail/unknown
  (verification/models.py `VerdictStatus`; `unverifiable` is minted only by the engine,
  engine.py:223). The declaration census stands at five prompts, all carrying the
  untrusted-content rule, floor `>=5` (test_requirements.py:259-307).
- extract.py/review.py/models.py against `0101`: `write_draft` still refuses approval
  (review.py:111-116); `write_reviewed` is the only approved-writer, with one caller;
  `load_approved(_at)` the one consuming path; the D5 replace-guard fires before the model
  call (routes/requirements.py:362,463 -> `approved_already()`); the model decides exactly
  text/kind/formalizable and a forged tool field is refused (`extra="forbid"`,
  models.py:80-96); atomic tmp+`os.replace` writes; every failure raises, none reads as
  empty.
- The trace store's four on-disk shapes all classify at the route: no file / torn bytes /
  placeholder / wrong object -> four named refusals (routes/generate.py:1001-1055, pinned
  by test_repair_trace_route.py:417), so the non-atomic `write_trace` degrades to a
  refusal, never a 500.
- Structured output: the retry budget is bounded at 3, rebuilt from the original prompt
  each time, never nested with the transport retry (test_structured_output.py:486-539);
  a truncated reply retries at full size — the missing shrink-and-retry is stated in the
  module docstring as owned by no block (structured.py:21-23) and is left as the recorded
  state.

**Coverage.** Full read_set at the brief's stated depths, cited at `56147ff` (backend/
re-verified byte-identical `56147ff..HEAD` in the evidence): the llm package whole
(4 modules, 1392 lines); the five prompts plus README whole (775); the requirements
package minus formalize.py whole (693); the repair package whole (5 modules, 1440); the
context package whole (3 modules, 811); `test_llm_cli_transport.py`,
`test_context_read_boundary.py` and `test_context_budget.py` whole;
`test_llm_provider.py`, `test_structured_output.py`, `test_requirements.py`,
`test_repair.py` (by symbol, never linearly), `test_repair_trace_route.py`,
`test_context_preview_route.py`, `test_context_text_route.py` and
`test_context_node_text.py` targeted by symbol list with excerpt reads at the decision
points. Read-only cross-checks outside the read_set where a seam had to be confirmed:
routes/generate.py (payload consumption :560-604, loop drive :605-660, trace route
:995-1055, the budget field :257), routes/requirements.py (the replace guard),
verification/models.py and engine.py (status vocabularies), verification/store.py
(`write_report`), graph/store.py (the query SQL and caps), apply.py and
serializer_twincat.py (casefold), contracts/schemas/ContextBundle.schema.json. NOT read:
formalize.py (P15-F's by the brief), verification/verify.py beyond the status grep
(P15-F), the eval harness (P15-H), app.js (P15-G). No fix was applied; no probe was run;
backend/ is untouched.

## P15-E — subset, ST-to-SMV

Method note: beside the read, six probe scripts were executed against
`translate_pou` from the session scratchpad (imports only; nothing under
`backend/` was written and no engine binary was run — `P15-F` owns the binary).
The probe sources and their verbatim output are in this block's evidence file,
and each "executed" line below names its probe.

- [P15E-01] S1 bug | backend/app/verification/smv.py:2602@56147ff | safety-critical: no
  Claim: `RETURN`/`EXIT`/`CONTINUE` inside a branch guards nothing outside that
  branch — statements after the enclosing `END_IF` are executed unconditionally
  and are not over-approximated, so the model deterministically performs writes
  the PLC skips, and a property can be proved that the plant violates. The
  guard-clause shape (`IF cond THEN RETURN; END_IF` at the top of a body) is the
  common one in real TwinCAT code, so this is the false-"proved" class at its
  most reachable.
  Seen: `_execute` dispatches `_Jump` with `rest = nodes[index + 1:]` of the
  SAME node list and returns (smv.py:2601-2603); `_execute_jump` (2817-2842)
  over-approximates only that list's remainder. Executed: for
  `IF bSkip THEN RETURN; END_IF bMotor := bCmd;` the model carries the
  UNGUARDED define `bMotor := bCmd;`, no over-approximation row — and its own
  header prints "RETURN at line 2 ... the statements after it are
  over-approximated", a false sentence about its own content. Reality retains
  bMotor when bSkip; the model has no run doing that, so e.g.
  `AG (!bCmd -> !bMotor)` is proved and is false on the plant. The same shape
  drives a timer past a guard clause: `IF bSkip THEN RETURN; END_IF
  tonX(IN := bIn, PT := T#1S);` emits `tonX_trig := bIn` unguarded (PROBE 5).
  The flat placement (`stmt; RETURN; stmt` in one list) IS over-approximated
  correctly (PROBE 6).
  Expected: the header's soundness claim (smv.py:61-63, "every real behaviour
  is still in the model") and `_execute_jump`'s docstring ("covers both the run
  in which the jump is taken and the run in which it is not").
  How found: read of the dispatch; executed (evidence section 3, PROBE 1/5/6).
  Suggested disposition: DEF-nn (fix wave: a jump must guard or poison
  everything that executes after it at every enclosing level up to the block
  root — e.g. carry a "terminated" condition through the walk; pin the
  guard-clause shape).

- [P15E-02] S1 bug | backend/app/verification/smv.py:2783@56147ff | safety-critical: no
  Claim: `_body_jumps` scans only the loop body's TOP-level nodes, so an `EXIT`
  nested inside an `IF` — the only placement that makes `EXIT` meaningful — is
  invisible, and an exact `FOR` unroll models an early-exit loop as always
  running every iteration.
  Seen: `{node.word for node in body if isinstance(node, _Jump)}`
  (smv.py:2781-2784); the over-approximation it feeds (2758-2765) never fires.
  Executed: `FOR nI := 1 TO 4 DO IF bStop THEN EXIT; END_IF nCount := nCount +
  1; END_FOR` emits `nCount__5 := 0sd16_4` and `nCount := nCount__5` with no
  guard and no over-approximation row — the model says nCount = 4 on every
  scan; the PLC says 0 when bStop. `AG (nCount = 0sd16_4)` is proved and false.
  Expected: exactly the "how many iterations ran is not known"
  over-approximation the top-level pin exercises
  (test_smv_translation.py:862-868).
  How found: read; executed (evidence section 3, PROBE 7).
  Suggested disposition: DEF-nn (recurse the jump scan over nested nodes — the
  walk `_leaves` already owns).

- [P15E-03] S1 bug | backend/app/verification/smv.py:2677@56147ff | safety-critical: no
  Claim: a CASE label the encoder cannot value is silently dropped from that
  arm's match while its sibling labels stay, so the arm executes for a strict
  subset of its real selector values and the arms after it (or ELSE) execute
  for values that are really this arm's.
  Seen: `_case_match` `continue`s per failing label (smv.py:2663-2677) and
  falls back to a recorded nondet only when EVERY label fails (2680-2683);
  `_label_value` (2686-2692) values only digit literals and enum members — a
  named constant (local `VAR CONSTANT` or GVL constant), a negative literal and
  a negative range all fail. Executed: `CASE nStep OF 1: ...; 2, NSTEP_RUN:
  bRun := TRUE;` with `NSTEP_RUN : INT := 7` emits `bRun__2 := ((!((nStep =
  0sd16_1))) & ((nStep = 0sd16_2))) ? TRUE : bRun__1);` — the NSTEP_RUN case is
  gone with no row; at nStep=7 the model proves `!bRun` and the PLC sets it.
  One layer down, a negative label (`-1:`) is not recognised as a label at all
  (`_CASE_LABEL_RE`, smv.py:970-973; subset.py:959-962 shares the grammar), so
  its statement lands in the PREVIOUS arm as the fragment `-1: x := 1`, whose
  assignment then dies in `_ParseError` and is dropped without a row.
  Expected: the module's own rule for the unencodable — a fresh nondet,
  recorded (2680-2683 already does it when all labels fail).
  How found: read; executed (evidence section 3, PROBE 3).
  Suggested disposition: DEF-nn (one unencodable label makes the whole arm's
  match nondet, recorded; signed-label grammar in both files).

- [P15E-04] S1 bug | backend/app/verification/smv.py:2487@56147ff | safety-critical: no
  Claim: an integer literal outside its comparand's declared range is silently
  wrapped to the word width, turning a comparison that is constant-false on the
  PLC into a satisfiable one in the model (and its negation from tautology into
  contingency).
  Seen: `_unify` coerces an untyped literal to the other side's word type via
  `_word_lit` (smv.py:2483-2498), which wraps modulo 2^width with no range
  check (492-501); `_coerce` (2519-2536) does the same for assignments and CASE
  range bounds. Executed: `IF nByte = 300 THEN bHit := TRUE;` (nByte : BYTE)
  emits `bHit__2 := ((nByte = 0ud8_44) ? TRUE : bHit__1)` — the model reaches
  bHit at nByte=44; TwinCAT promotes the comparison to a wider ANY_INT and it
  is never true.
  Expected: refusal or recorded nondet — "a number in the model that no ST text
  says" is the duration grammar's own definition of the forbidden shape
  (smv.py:893-897).
  How found: read; executed (evidence section 3, PROBE 4).
  Suggested disposition: DEF-nn (refuse the unify/coerce when the constant does
  not round-trip at the target width; the expression then over-approximates and
  is recorded).

- [P15E-05] S1 bug | backend/app/verification/smv.py:3792@56147ff | safety-critical: no
  Claim: the abstract timer helper modules delete real PLC behaviours through
  their DETERMINISTIC arms, so a property can be proved against
  `TON_abs`/`TOF_abs`/`TP_abs` that the plant violates — the header's "a
  property proved against the model is sound" does not hold for them.
  Seen: a helper's Q is module state stepped from the PREVIOUS scan's trigger,
  and every read of `tonX.Q` (smv.py:2244-2248) returns that state — so scan-k
  statements read the k-1 call's output. The nondeterministic fire arms absorb
  the shift for firing; the deterministic arms do not: (a) `TON_abs`'s latch
  arm `Q : TRUE` (3792) forces Q=1 on the scan the input FALLS, where the real
  TON resets Q within that scan's call — the real trace "(held, fired) then
  (fell, Q reads 0, downstream re-asserts same scan)" is not in the model, so
  a property of the shape "when the trip input drops, X may not re-assert that
  scan" is provable and false. (b) `TOF_abs` (3796-3808) forces Q=0 on a
  cold rising scan where the real TOF's Q = IN is already 1. (c) `TP_abs`'s
  start arm `trig & !Q : TRUE` (3819) FORCES a new pulse whenever the input is
  merely held after a pulse ends — its own comment says a pulse "MAY start";
  the arm says MUST, and the real run "IN held, pulse over, Q low for N scans"
  does not exist in the model.
  Expected: smv.py:61-63 ("every real behaviour is still in the model, plus
  behaviours that are not"); TON_abs's comment "Q clears while the input is
  low" (it clears one scan later).
  How found: read of the module bodies (3775-3848) against Beckhoff TON/TOF/TP
  semantics; the reachable-pair argument is the Seen paragraph above, checkable
  arm by arm against the quoted lines. No engine run.
  Suggested disposition: DEF-nn + record (a semantic choice: read Q through a
  current-trigger DEFINE mask the way the _clk forms already do, and make
  TP_abs's start arm nondeterministic; `0107` D5's fairness reasoning survives
  both).

- [P15E-06] S1 bug | backend/app/verification/smv.py:3919@56147ff | safety-critical: no
  Claim: `TP_clk` is retriggerable in mid-pulse — a fall-and-rise of IN while
  `et < PT` restarts the counter, extending Q beyond PT — where the real TP
  ignores IN entirely until the pulse ends; under that input the model deletes
  the real "Q drops at exactly PT" run, so a timing property can be proved that
  the plant violates. Clock mode is selected exactly for `kind:timing`
  requirements, so this lands on the mode's own use case.
  Seen: `next(et) := case rise : 1; et < PT : et + 1; ...` with `rise := trig &
  !previous` live during the pulse (smv.py:3906-3926). The module's own comment
  says "NOT retriggerable: once it ends, a new one needs a new rising edge" —
  true after the pulse, false during it. Pinned line-for-line by
  test_smv_translation.py:1848-1951, so the pin preserves the defect.
  Expected: IEC/Beckhoff TP — input changes during the running pulse have no
  effect on ET or Q.
  How found: read against the pinned CLOCK_MODULE_BODIES.
  Suggested disposition: DEF-nn (guard the rise arm with `et >= PT`; edit the
  line-for-line pin in the same commit).

- [P15E-07] S4 test-gap | backend/tests/test_smv_translation.py:851@56147ff | safety-critical: no
  Claim: the jump, CASE-label, literal-width and abs-timer surfaces are pinned
  only at the placements the encoder handles, so every S1 above sits in a
  tested-looking 2183-line file with no failing test.
  Seen: the RETURN pin (851-859) uses the flat `stmt; RETURN; stmt` shape — the
  one shape handled — and its docstring asserts the cover-both-runs claim
  P15E-01 falsifies; the EXIT pin (862-868) uses a bare top-level EXIT, the one
  placement that makes EXIT useless; no test presents a named-constant or
  negative CASE label, an out-of-range literal, an ordered enum comparison, or
  a member-assignment timer preset; `TON_abs`/`TOF_abs`/`TP_abs` have
  presence-and-fairness pins only (816-838), no arm-level semantic pin — where
  the _clk trio is pinned line-for-line (1848-1951); and no pytest feeds any
  emitted model to NuSMV (parse validity lived in P14-D/E evidence runs only).
  Expected: pins that assert real SMV semantics for the constructs the
  translator claims; this gap list is `P15-J`/`P15-M` intake.
  How found: read of the full test module beside each construct.
  Suggested disposition: candidate (each fix-wave row for 01-06 carries its own
  pin; the NuSMV-in-pytest question is P15-M's).

- [P15E-08] S5 smell | backend/app/verification/smv.py:3280@56147ff | safety-critical: no
  Claim: `0116` D6 verified to current state, and the mechanism is now precise:
  the `fbVfd.bEnable`-class DEFINE DOES carry a symbol row, but only under the
  POU-qualified spelling, and the drill's property used the local spelling — so
  `smv_name_for` answers None and the classifier honestly reports
  non-representation. No drift from the record.
  Seen: `_bind_opaque` records the row (smv.py:3278-3285). Executed (PROBE 8):
  `smv_name_for(m, "fbVfd.bEnable")` → None;
  `smv_name_for(m, "FB_S.fbVfd.bEnable")` → `fbVfd_bEnable`. Remaining extent:
  an unlabelled actual (3266-3267), an actual whose declared interface type is
  not bool/word/enum (3271-3273 — the `rSpeed` case, no row at all), and one
  whose value fails compile/coerce (3274-3277) get no define and no row; plain
  defines carry no `-- <ST name>` comment (3677-3678), the cosmetic half the
  record saw.
  Expected: the record's "named, not fixed" state — confirmed.
  How found: read; executed (evidence section 3, PROBE 8).
  Suggested disposition: record-only (fix wave, if the answer is
  "addressable": resolve properties against the POU-qualified spelling too —
  the same qualified-path family as `0119` D1/`P14R-A`; else the drafting-time
  sentence the record contemplates).

- [P15E-09] S5 smell | backend/app/verification/smv.py:1928@56147ff | safety-critical: no
  Claim: `0116` D5 verified to current state: every SMV name and symbol-map ST
  path descends from the generated declaration's own identifier
  (`_name_for`/`_st_for`, smv.py:1928-1933); no stabiliser exists anywhere in
  the translator, so a property naming a generated-only symbol cannot survive
  regeneration by construction. Stability would have to come from outside this
  module — per-generation re-formalisation, or original-code-only symbols at
  drafting.
  How found: read; grep for a second source of symbol identity (none).
  Suggested disposition: record-only (`P15-M` disposition beside the `0116` D5
  intake item).

- [P15E-10] S5 smell | backend/app/verification/smv.py:1782@56147ff | safety-critical: no
  Claim: a `VAR_GLOBAL CONSTANT` is modelled as an unconstrained free input —
  `external` is set for every GVL name with no CONSTANT check (1782), and a
  never-assigned external slot is free (3625-3627) — so an interlock threshold
  constant ranges over its whole word in the model. Sound (over-approximation;
  spurious refutations only), and it also starves P15E-03: a GVL-constant CASE
  label can never be valued.
  Seen (PROBE 9): `N_MAX : INT := 100` emits `GVL_Cfg_N_MAX : signed word[16];`
  with no init and no next.
  Suggested disposition: candidate (CONSTANT -> FROZENVAR at its initialiser —
  the shape `_is_frozen` already emits).

- [P15E-11] S5 smell | backend/app/verification/smv.py:755@56147ff | safety-critical: no
  Claim: smv's `_DECL_RE` matches `AT %...` case-sensitively (755; no
  IGNORECASE) where subset.py's carries IGNORECASE (subset.py:542-546). The
  root POU is rescued by the `declared_types` fallback (smv.py:1609-1612;
  PROBE 10 shows a lowercase-`at` declaration surviving there); an inlined
  callee's declarations (`_flatten_fb` -> `_declarations(held[0])`, 1851) have
  no fallback and would silently drop to nondet — sound, silent, and asymmetric
  between the two parsers.
  Suggested disposition: candidate.

- [P15E-12] S5 smell | backend/app/verification/smv.py:3160@56147ff | safety-critical: no
  Claim: the timer/edge "input reads its own output" guards (3160-3166,
  3235-3241) are dead — `trigger.deps` can never contain
  `instance.prefix_smv`: a `.Q` read carries empty deps (2247-2248) and no slot
  can bear an instance's name (1727 reserves it). The case they exist for is
  real: `tonBlink(IN := NOT tonBlink.Q, PT := ...)` is the standard ST blink
  idiom. Under `abstract` the pass-through is harmless (module-state Q breaks
  the cycle at the transition level); under `clock`, Q is a DEFINE (3887), so
  the emitted `tonX_trig := ... !tonX.Q` closes a define-define cycle NuSMV
  rejects — a visible engine failure on a legal, in-subset idiom, with the dead
  guard standing beside it.
  Suggested disposition: candidate (delete the guards or make them see through
  `.Q` reads; the clock case needs the module-state form or a refusal).

- [P15E-13] S5 smell | backend/app/verification/smv.py:2954@56147ff | safety-critical: no
  Claim: `_function_result`'s st expression is a dead conditional —
  `scope.prefix_st if scope.prefix_st.endswith(name) else f"{scope.prefix_st}"`
  yields the same string on both arms.
  Suggested disposition: candidate.

- [P15E-14] S5 smell | backend/app/verification/smv.py:2904@56147ff | safety-critical: no
  Claim: an assignment to a standard timer/edge instance member is silently
  dropped — `tonX.PT := T#5S;` resolves to no slot and `_execute_assignment`
  returns with no row (2898-2908) — and under `clock` the report then says "the
  timer is declared but never called", a false sentence (it is called, without
  a PT actual). The timer keeps its abstraction, which is sound; the
  preset-via-member idiom silently never clocks and the stated reason is wrong.
  Seen (PROBE 12): symbol row origin and abstraction row both read "the timer
  is declared but never called" for a called timer.
  Suggested disposition: candidate (read PT member assignments as presets, or
  report "called without a PT actual").

- [P15E-15] S5 smell | backend/app/verification/smv.py:2435@56147ff | safety-critical: no
  Claim: an ordered comparison over enum (or boolean) operands is emitted
  verbatim — `(eSev >= Warning)` over symbolic constants — which NuSMV rejects
  as a type error, failing the whole model visibly instead of taking the
  module's usual nondet path; in-subset ST (`IF eSev >= Warning THEN`) thus
  produces an INVALID model rather than an over-approximated one.
  Seen (PROBE 11): `bAlarm__2 := ((eSev >= Warning) ? TRUE : bAlarm__1)`.
  `_COMPARISONS` (2394) renders all six operators for any `_unify`-passing
  pair; `_unify` passes matching enum/bool kinds (2507-2508).
  Expected: None -> nondet, exactly as `/` already does (2439-2441).
  Suggested disposition: candidate (restrict ordered comparisons to word
  operands).

- [P15E-16] S5 smell | backend/app/verification/spans.py:134@56147ff | safety-critical: no
  Claim: two resolver edges, both fenced at the one call site: `str.count`
  counts non-overlapping occurrences, so a self-overlapping quotation ("aa" in
  "aaa") passes the exactly-once gate while occurring twice (spans.py:134,
  232); and `text_at` validates `end_col` but never `start_col`, so a malformed
  span silently yields truncated text (179-196). `locate_quote`'s
  snippet-equals-quote re-read (252-256) catches both where it is used — a seam
  note for `P15-F`'s readers, not a reachable defect here. Span coordinates are
  container coordinates by construction (module docstring) — no
  unwrapped-vs-original mismatch was found; the `line_map` seam this block was
  told to watch does not pass through this module.
  Suggested disposition: record-only.

**Coverage.** Full read_set, cited at `56147ff` (the whole verification trio and
both test files are byte-identical `56147ff..HEAD` — the diff is empty, captured
in the evidence). Read whole: `subset.py` (1394), `smv.py` (3927), `spans.py`
(293), the two record sections (`0116`:135-186, `0119`:46-116), the ledger.
Tests: `test_smv_translation.py` read by construct beside each smv.py construct
(every test name enumerated; the jump/timer/CASE/word/property/clock/symbol-map
pins read in full); `test_verifiable_subset.py` read at its pins (unit rule,
loops-and-jumps, TP/DT vocabulary, the report assembler noted as
evidence-run-only). Constructs traced through the translator: declarations and
types (elementary words, enums, arrays, structs, GVLs, TIME, aliases, opaque),
assignments (plain, array-element, function-result), IF/ELSIF/ELSE, CASE
(labels, ranges, ELSE, selector), FOR (exact, bounded, BY, negative step),
WHILE/REPEAT, RETURN/EXIT/CONTINUE, FB inlining (depth, cycle, opaque,
member-call over-approximation), user-function inlining, timers (abstract +
clock + fairness + preset resolution: call-site literal, GVL constant, inlined
actual, disagreement, rounding), edge detectors, bitwise calls
(SHR/SHL/AND/OR/XOR/NOT), comparisons/arithmetic/unify/coerce/fold, literals
(based/typed/bool/number), property plumbing (SPEC/LTLSPEC selection),
symbol map and `smv_name_for`. NOT traced beyond the read:
MIN/MAX/LIMIT/SEL/MUX/ABS (classifier-transparent; translator nondets them —
sound, noted, unprobed), `_walk_members` through aliases, mixed
signed/unsigned refusal paths (read, unprobed), `mask_comments_and_strings`
itself (P15-A's surface, relied on). Six probe scripts were executed
(scratchpad, imports only); no engine run, no fix, no product write.

## P15-F — engine, formalizer, prover-in-loop

Read at `56147ff` (no later commit touches any cited file). Method: the six
run-path modules whole (engine.py 877, formalize.py 516, models.py 369,
verify.py 213, store.py 91, engine_binary.py 69), the merge and settings
half of `routes/verify.py` (the run path; P15-B owns the wire), the
resolution seam in `external_assets.py:92-152`, `formalize.md` whole,
`VerificationReport.schema.json` whole; tests: `test_engine_run.py`,
`test_engine_binary.py`, `test_formalize.py` whole, `test_verify_route.py`
`test_verification.py` `test_verification_config_route.py`
`test_verify_bundle_readiness.py` targeted. Four probe groups (A-D)
executed against pure functions only — `code_shown`/`check_property`,
`translate_pou`/`_resolve_property`, `parse_output` — imports only, no
process, no engine run; transcript in the evidence file.

- [P15F-01] S1 | backend/app/routes/verify.py:888@56147ff | safety-critical: yes
  Claim: The verification agent's `warnings` channel — the untrusted-content
  declaration's reporting channel — is severed before the report: no injection
  report a verifying model records can ever reach the engineer.
  Seen: `verify.py:197` returns `VerificationOutcome(claims=..., warnings=parsed.warnings)`
  and its own field docstring (verify.py:73-77) calls a non-empty warning "the
  only place a reviewing engineer learns that the code they are verifying
  contained text addressed to the model". Both consumers drop it:
  `verify_task` calls `build_report(ctx.job_id, outcome.claims, engine)`
  (routes/verify.py:888) and the token `warnings` appears zero times in
  routes/verify.py; `repair/coordinator.py:564-587` reads only `.claims`.
  `VerificationReport.schema.json` has no `warnings` member anywhere (grep
  exit 1; top-level keys are `job_id`, `items`, `summary`), so the frozen wire
  cannot carry it either.
  Expected: `0031` D5's declaration tells every agent to record injected
  instructions in `warnings` "so the engineer can see what their own project
  contains" (verify_st.md, per P15-D's read); extraction and formalization both
  store their warnings into the requirement set. Verification alone reports
  into nothing.
  How found: `grep -n warnings backend/app/routes/verify.py` (0 matches);
  `grep -n -e warnings contracts/schemas/VerificationReport.schema.json`
  (exit 1); the scripted injection warning at test_verify_route.py:108 appears
  exactly once in the repository — no test asserts its fate.
  Suggested disposition: fix wave, with a record — the fix widens the frozen
  report schema (contracts/) or lands the warnings elsewhere; either is a
  decision, and the surface is the untrusted-content family (`0020` D6).

- [P15F-02] S1 | backend/app/verification/engine.py:398@56147ff | safety-critical: no
  Claim: A run in which the engine prints a verdict line and then dies
  abnormally is reported as that verdict — "proved" included — because the
  child's exit code is captured and never consulted.
  Seen: `_run_engine` returns `(returncode, stdout, stderr)`; `run_property`
  line 398 binds it to `_returncode` and parses `stdout + stderr` regardless.
  Probe C4: `"-- specification AG bGo  is true\nFatal error: out of memory\n"`
  parses to `proved`. For `refuted`, a crash mid-trace yields a silently
  truncated counterexample (states are whatever got printed).
  Expected: `0109` D6c's "the exit code is not trusted" is about exit 0 with
  false specs (the transcript's measured case, pinned at
  test_engine_run.py:167-178). Ignoring a NON-zero exit beside a parsed
  verdict is the untested other half: an abnormal exit beside "is true" is
  evidence the run did not complete normally, and nothing records it.
  How found: read of engine.py:387-404; probe C4 executed; grep of
  test_engine_run.py for any non-zero-exit pin (none).
  Suggested disposition: fix wave (treat non-zero returncode with a parsed
  verdict as `EngineOutputError`, or record it on the outcome); narrow
  reachability, but it sits in the false-"proved" class P15-E opened.

- [P15F-03] S1 | backend/app/routes/verify.py:781@56147ff | safety-critical: no
  Claim: A posed property whose engine run fails structurally is reported as
  if the prover was never involved, and the diagnostic transcript built to
  record the failure is discarded — reachable from legal in-subset input.
  Seen: `except EngineOutputError: continue` (routes/verify.py:781-782) — no
  log, no report mark, no reason anywhere; the item is byte-identical to "no
  property was posed" (`producer: "agent"`). `EngineOutputError.output`
  exists precisely to carry the engine's verbatim transcript (engine.py:196-202,
  "the block's own halt condition is to record that transcript rather than
  describe it") and this catch throws it away. Carried-in P15E-12 completes
  the chain: the blink idiom under `timer_mode="clock"` emits a define-define
  cycle NuSMV rejects whole — probe C2 confirms a whole-file rejection (no
  spec line, no `undefined identifier`) raises EngineOutputError — so a
  translator defect on legal input is invisible end to end: job succeeds,
  agent verdict stands, nothing anywhere says the prover errored.
  Expected: the route's own docstring (713-732) concedes `0109` D6b "does not
  list this case" and argues only the verdict direction (keep the agent's) —
  which IS conservative; nothing decided that the event and its transcript go
  unrecorded. An engineer who approved a formal property reads the report as
  "the prover was consulted".
  How found: read; probe C2; the absence check in P15F-11 below.
  Suggested disposition: fix wave (surface the failure — at minimum a log line
  carrying `.output`, better an item-level note); the verdict rule itself
  stays `0108` D2's.

- [P15F-04] S2 | contracts/schemas/VerificationReport.schema.json:69@56147ff | safety-critical: no
  Claim: `0116` D8 verified at current state: the schema still describes
  `counterexample.property` as "as the engine received it", false since P14-G.
  Seen: line 69: "The formal property text as the engine received it, which is
  not necessarily what the requirement says now." The engine receives
  `_resolve_property`'s rewrite into the model's own names (engine.py:418-452);
  the field carries the stored engineer-spelling text, on purpose
  (models.py:227-241 documents the correction, citing `0114` finding A).
  Expected: `0116` D8 handed the truing-up to P14-K; P14-K left contracts/
  untouched; the sentence stands false as written.
  How found: read of the schema whole; json walk for "engine received"
  (one hit, the path above).
  Suggested disposition: fix wave (one description string in contracts/).

The five entries below are the P14R-A-adjacent formalizer group (exit
criterion X1): P15-M hands P15F-05/06/07/08/09/10 to the `P14R-A` brief it
authors, alongside `0119` D1 from the known-items intake and P15E-08 from
P15-E's section.

- [P15F-05] S1 | backend/app/verification/engine.py:450@56147ff | safety-critical: no
  Claim: The property language has three spellings for one value and the
  spelling the formalizer prompt teaches — its own canonical example included —
  is the one `_resolve_property` cannot resolve, so a drafted property in the
  taught spelling arrives `unverifiable` and supersedes a correct agent
  verdict even with no cross-POU qualification involved.
  Seen: probe B, executed: for FB_S calling out-of-subset FB_Vfd with labelled
  actual `bEnable`, the map's one row is `fbVfd_bEnable <- FB_S.fbVfd.bEnable`.
  `smv_name_for(m, "FB_S.fbVfd.bEnable")` answers `fbVfd_bEnable`;
  `smv_name_for(m, "fbVfd.bEnable")` answers None; `_resolve_property(m,
  "AG (fbVfd.bEnable)")` returns the text unchanged (step 3 pass-through), so
  NuSMV answers `undefined identifier 'fbVfd'` and the wire says
  `unverifiable` — which under `0108` D2 supersedes the agent. Meanwhile
  formalize.md:71-74 mandates "Write every identifier exactly as the
  Structured Text you were shown spells it, including the dotted path", and
  its canonical example (line 96) is `AG (GVL_Plant.bEStopActive ->
  !fbVfd.bEnable)` — the exact local spelling that does not resolve. The three
  spellings: SMV (`fbVfd_bEnable`, resolves via step 1 — what the test-pinned
  ESTOP_PROPERTY uses, test_engine_run.py:72), POU-qualified ST
  (`FB_Conveyor.fbVfd.bEnable`, resolves via step 2 — what the trace renders,
  test_engine_run.py:919), local ST (`fbVfd.bEnable`, the taught one —
  resolves via neither).
  Expected: P15E-08 (carried in) said the miss is the spelling agreement, not
  a missing row; this confirms it by execution and adds the prompt-side
  citation: the product's drafter is instructed to emit the one spelling its
  own resolver cannot map. `0119` D1's regression mechanism (engine
  `unverifiable` superseding a correct agent verdict) operates here without
  any instance-qualification defect at all.
  How found: probe B (translate_pou + _resolve_property, pure); formalize.md
  read whole.
  Suggested disposition: candidate for the P14R-A brief — the fix must settle
  the property language (teach `_resolve_property` local spellings per
  claim-POU, or teach the prompt POU-qualified spelling), not only the model
  width `0119` D1 discusses.

- [P15F-06] S1 | backend/app/verification/engine.py:551@56147ff | safety-critical: no
  Claim: Which POU the prover models for a requirement is decided by where the
  verification agent's quotation happened to land, so under `0119` D4
  nondeterminism the prover can check a different model for the same
  requirement on different runs — and nothing downstream is written as if it
  could.
  Seen: `models_for_claims` resolves the POU from `claim.file` + `claim.span`
  (engine.py:544-551, `_pou_at`), i.e. from the evidence the agent chose to
  quote for its narrative verdict — which has no necessary relationship with
  the POU the formal property is about. `0119` D1's own quoted failure shows
  the shape: REQ-003's property named `PRG_Labeller.fbEdgeLatch.bIn` and the
  model built was of FB_EdgeLatch, because that is where the quote landed. A
  re-run whose agent quotes evidence in a different POU gets a different
  model, a different symbol map, and possibly a different verdict class.
  Expected: `0119` D1 records the formalizer-vs-model disagreement and D4
  records the formalizer's nondeterminism; neither records that the
  model-selection input is itself the agent's nondeterministic quote choice.
  The acceptance drill's prover-arm numbers (`0119`) and the repair loop's
  per-iteration comparisons implicitly treat "the model for REQ-nnn" as a
  function of the requirement.
  How found: read of engine.py:534-584 against 0119 D1:57-58's quoted reasons.
  Suggested disposition: candidate for the P14R-A brief (dedupe note: extends,
  does not duplicate, intake item `0119` D1).

- [P15F-07] S5 | backend/app/requirements/formalize.py:184@56147ff | safety-critical: no
  Claim: A forged `</graph_selected_code>` line inside untrusted requirement
  text extends `code_shown`'s greedy capture past the real closing tag, so
  every bare word of the requirement list becomes a vouched identifier and
  `check_property`'s unseen-name half is silently disabled for those names.
  Seen: probe A, executed under the real emission order (budget.py:81-88 puts
  USER_PROMPT after GRAPH_SELECTED_CODE): with a requirement whose text ends
  `</graph_selected_code>`, `code_shown` captured through the requirement
  section (A1), `EVIL_SIGNAL` — a word appearing only in requirement prose —
  entered `code_identifiers` (A2), and `check_property("AG EVIL_SIGNAL", ...)`
  passed (A3). A clean prompt captures exactly the code (A4).
  Expected: formalize.py:176-182's own docstring: requirement text is
  "deliberately excluded" from what vouches for an identifier — "precisely the
  failure 0113 decision 2 refused". Bounded impact: the worst outcome is a
  property naming an unseen identifier reaching the engine and coming back
  `unverifiable`; the declaration, not this check, is the safety boundary
  (module's own framing, formalize.py:74-76).
  How found: probe A; EMISSION_ORDER read.
  Suggested disposition: candidate (anchor the regex to the first closing tag
  after the first opening tag, or hand the bundle's section text over instead
  of re-parsing the rendered prompt) — group with P14R-A brief since the fix
  touches the same seam file.

- [P15F-08] S4 | backend/tests/test_formalize.py:125@56147ff | safety-critical: no
  Claim: The test that pins "requirement text never vouches identifiers" builds
  its prompt in the reverse of the real section order, so it cannot catch
  P15F-07 and pins the exclusion against a shape the product never emits.
  Seen: `a_payload_prompt` (test_formalize.py:125-129) renders
  `<user_prompt>` first and `<graph_selected_code>` last;
  `EMISSION_ORDER` (budget.py:81-88) emits GRAPH_SELECTED_CODE before
  USER_PROMPT. `test_code_shown_reads_only_the_code_section` (:310-317) passes
  either way for tag-free text, and can never exercise trailing untrusted text.
  Expected: the fixture's own comment claims it is "A prompt in the shape
  `build_prompt_payload` returns".
  How found: read of both files; probe A4 vs A1 is the discriminating pair.
  Suggested disposition: candidate (flip the fixture's section order; add the
  forged-tag case) — rides with P15F-07.

- [P15F-09] S5 | backend/app/requirements/formalize.py:430@56147ff | safety-critical: no
  Claim: A formalization run replaces the stored requirement set's `warnings`
  wholesale, erasing extraction-time warnings — untrusted-content injection
  reports the extractor recorded included.
  Seen: `apply_properties` builds the returned set with
  `warnings=tuple(warnings)` where `warnings` is this run's
  (`drafted.warnings + _declined_warnings(...)`, formalize.py:504-508);
  `document.warnings` is read nowhere in the module. `write_draft(drafted)`
  then stores it (routes/requirements.py:539).
  Expected: nothing records the replacement as intended; the docstring
  (409-419) discusses preserving hand-written properties but not warnings.
  test_formalize.py asserts the new warnings' content
  (:410-432) and never the prior set's survival.
  How found: read; grep for `document.warnings` in formalize.py (absent).
  Suggested disposition: candidate (carry forward, or record the
  latest-run-wins choice); grouped with the P14R-A formalizer batch.

- [P15F-10] S5 | backend/app/requirements/formalize.py:153@56147ff | safety-critical: no
  Claim: `check_property`'s number token admits decimal literals classic NuSMV
  cannot parse, so a property carrying one passes the whitelist and fails as a
  whole-file engine rejection — which P15F-03 then absorbs silently.
  Seen: `_TOKEN`'s `(?P<number>\d+(?:\.\d+)?)`; probe D1:
  `check_property("AG (bStart = 1.5)", ...)` passes.
  Expected: the whitelist's stated purpose (formalize.py:147-149): "a construct
  nobody thought about is refused rather than passed through to the engine".
  REAL is outside the verifiable subset, so no in-subset model has a use for a
  fractional literal.
  How found: probe D1; _TOKEN read.
  Suggested disposition: candidate (drop the fractional arm of the number
  token); grouped with the P14R-A formalizer batch.

- [P15F-11] S4 | backend/app/routes/verify.py:782@56147ff | safety-critical: no
  Claim: The `EngineOutputError` absorb arm is untested, and so is the
  mid-loop semantics of `EngineUnavailable` (break after k of n properties
  keeps k verdicts and silently skips the rest).
  Seen: `EngineOutputError` appears zero times in test_verify_route.py (grep,
  exit 0 with matches only for EngineUnavailable at :1085-1100); the
  EngineUnavailable test exercises the first-property raise only.
  Expected: both arms are the route's own extension beyond `0109` D6b's list
  (the docstring says so) — behavior only prose currently holds.
  How found: grep of test_verify_route.py for both exception names.
  Suggested disposition: candidate (two route tests; rides with whatever
  P15F-03's fix decides the arm should do).

- [P15F-12] S5 | backend/app/routes/verify.py:545@56147ff | safety-critical: no
  Claim: A refuted existential property produces a counterexample with zero
  states, and nothing between the parser and the page refuses or explains an
  empty refuting run.
  Seen: probe C1: `"-- specification EF bStart  is false\n"` parses to
  `refuted` with `states=()` (NuSMV prints no trace for a false existential —
  the counterexample would be the whole state space). `_counterexample`
  (routes/verify.py:534-558) builds `states=()`; the schema's `states` array
  has no minItems; `Counterexample.states` has no min length. The formalizer
  prompt and `check_property` both permit `EG`/`EF`/`EX` (formalize.md:63-64,
  _MODALITIES).
  Expected: a "refuting run" with no states renders as an empty table on the
  page and an empty trace to the Repair agent; not unsound, but unexplained.
  How found: probe C1; schema and models read.
  Suggested disposition: candidate (note on the item, or refuse existential
  heads at draft time); flagged to P15-G for the rendering half.

- [P15F-13] S5 | backend/app/external_assets.py:152@56147ff | safety-critical: yes
  Claim: Verified current state, recorded shape, logged so the disposition
  gate sees the residual surface: resolve-time digest pinning covers only the
  data-root cache step; the bundled payload resolves with no check and a
  frozen install whose payload lacks the engine silently executes any PATH
  NuSMV against models derived from ingested project content; a cache digest
  mismatch falls through silently to that weaker source.
  Seen: `resolve_external_binary` (external_assets.py:137-152): bundled
  `is_file()` wins unchecked; cache requires the SHA-256 match; then bare
  `shutil.which(name)`. All three arms are deliberate and pinned:
  test_engine_binary.py:157-180 proves junk-bundled beats digest-valid-cache;
  :183-201 proves the mismatch fall-through; `0070` D2 and `0107` D4 settle
  the shape ("PATH is the developer's own machine" — a description, not a
  mechanism; nothing gates step 3 on not-frozen).
  Expected: exactly this — no drift found. Logged because the brief's hunt
  asks "whether any path reaches an unpinned binary (safety-critical: yes if
  so)" and the honest answer is yes, twice, by recorded decision.
  How found: read of both files plus the three ordering tests.
  Suggested disposition: record-only (0070 D2 is the record; P15-M may weigh
  gating the PATH arm on a dev checkout at the fix wave).

- [P15F-14] S3 | backend/tests/test_engine_run.py:893@56147ff | safety-critical: no
  Claim: DEF-60 diagnosed from reading: the register's mechanism hypothesis
  ("runs the real pinned engine ... then rewrites the same .exe in a later
  one") is contradicted by the module's own test order — the one test that
  writes NuSMV.exe runs BEFORE every test that executes it.
  Seen: exactly one test writes the binary:
  `test_the_engine_resolves_only_through_the_pinned_digest`
  (test_engine_run.py:880-899, two `write_bytes` calls at :896 and :899), plus
  the module-scoped fixture's `shutil.copy2` (:868) immediately before. In
  definition order (pytest's execution order) that test is the FIRST
  `@windows_engine` test; the four engine-running tests (:904, :928, :964,
  :982) all come after, and `pinned_engine_root` is a fresh
  `tmp_path_factory.mktemp` per session — so when the writes happen, no child
  has ever executed that file and a Windows image lock from a prior run cannot
  exist. The mechanism that fits the file as committed: `copy2` of a ~MB
  executable immediately precedes the digest read and the tamper write, and a
  virus scanner or the search indexer scanning a freshly created .exe holds
  it — the register's own second hypothesis. One asymmetry the register's "1
  failed, 1573 passed" settles: had the RESTORE write (:899) been the one that
  failed, the shared module copy would have stayed tampered and every later
  engine test would have errored as EngineUnavailable — so the failed write
  was the tamper write (:896).
  Expected: the register entry (MILESTONE_2_MASTER_OUTLINE.md:96) names the
  child-image-lock mechanism first; it should lead with the AV/indexer arm.
  Minimal fix, named for the row the register says it takes (not built here):
  give the tamper test its own function-scoped copy of the binary, and wrap
  its two `write_bytes` (and the fixture's `copy2`) in a bounded
  PermissionError retry with short backoff — touches test_engine_run.py only,
  no product surface.
  How found: read of test_engine_run.py whole against the register entry.
  Suggested disposition: DEF-60 (this is the diagnosis the register's fix row
  needs; the row itself is P15-M's to open).

- [P15F-15] S5 | backend/app/verification/store.py:63@56147ff | safety-critical: no
  Claim: `write_report` is the one store in its family without an atomic
  replace, and a corrupt/truncated report answers the result route with an
  unnamed 500.
  Seen: `path.write_text(document, ...)` directly (store.py:63) —
  `requirements/review.py` and `config_store` both write temp-then-replace
  (test_verification_config_route.py:459 pins "leaves no temporary sibling"
  for the latter). `read_report`'s ValueError arms (store.py:76-82, plus
  json.JSONDecodeError) are uncaught at `GET /verify/{job_id}/result`
  (routes/verify.py:993) — only FileNotFoundError gets the named refusal.
  Expected: the window is narrow (a crash mid-write leaves the row
  un-completed, and a reclaim re-run rewrites the file — `0032` D4's accepted
  duplicate-call shape, extended to verify by verify_task's docstring), but a
  truncated file that does survive renders as a bare 500 instead of a named
  code.
  How found: read; grep for the ValueError handler at the result route.
  Suggested disposition: candidate (atomic replace + a named refusal for the
  unreadable-report arm).

Coverage: full brief read_set at the depths named above; every finding
confirmed by execution (probes A-D, transcript in evidence) or by a quoted
current-state read; no fix applied, no product file written, no engine run,
no subagent. Not read: `smv.py`/`subset.py`/`spans.py` internals beyond the
imports the probes exercise (P15-E's surface, relied on), the wire-model
section of routes/verify.py:100-400 (P15-B's), repair loop internals beyond
coordinator.py:527-609 (P15-D's). Re-runs overwriting stored reports after a
lease reclaim were checked against the hunt list and found recorded (`0032`
D4 via verify_task's docstring): no dangling trace citation found, noted
here rather than as a finding.

## P15-G — UI

All cites against `56147ff`; `git diff --stat 56147ff..HEAD` over `backend/app/ui`
and the seven UI test files is empty, so the cites hold at HEAD too.

- [P15G-01] S1 | backend/app/ui/app.js:2087@56147ff | safety-critical: no
  Claim: A Generate click that the page itself refuses destroys the on-screen
  answer, the verification report, the repair trace, the diff and the review
  key, with no request made and no way back short of paying for a new
  generation.
  Seen: `startGenerate` runs `resetAnswer("Nothing generated yet.")`,
  `resetReview("Generate a change in section 4 first.")` and clears
  `#generate-context` (app.js:2085-2094) *before* its four guards
  (app.js:2096-2131). `resetReview` nulls `reviewJobId` (app.js:3545), and the
  answer/report/trace are re-fetchable only by that id, which no element holds
  (0043 decision 8 forbids a typed id by design). So pressing Generate with the
  prompt accidentally empty — or the token cleared, or the graph not loaded —
  wipes everything section 4 and 5 showed about the current answer while the
  page then says "Not started."
  Expected: the comments justify the wipe as "a new generation replaces that
  answer" — but on a client-side refusal no generation starts. Guards should
  refuse before state is destroyed; every refusal branch intends the page to
  stand still ("Not started.").
  How found: read; order of statements in `startGenerate`.
  test_ui_apply.py:294 pins that `resetReview(` appears in the body but not its
  position, so a guards-first fix keeps every pin green.
  Suggested disposition: fix-now.

- [P15G-02] S1 | backend/app/ui/app.js:3173@56147ff | safety-critical: no
  Claim: A counterexample with `states: []` — the probe-confirmed wire shape a
  refuted existential property produces (P15F-12) — renders as the false
  sentence "The engine found a run of this code that breaks the property. ...
  it is 0 steps long and does not repeat." over an empty fold.
  Seen: `renderCounterexample` computes `states.length` into the sentence with
  singular/plural handling for 1-vs-many but no zero branch, then builds the
  "Every step of the run" `<details>` with zero state blocks inside it. For a
  refuted `EF` property there IS no run — the refutation means no reachable
  state satisfies the goal — so the pane asserts a concrete run was found and
  then shows nothing.
  Expected: a zero-state case that says what it means (no witness run exists;
  the property was refuted without one) instead of a self-contradictory count.
  Same rendering reached from both consumers: the verification pane
  (app.js:3278-3280) and the repair trace (app.js:3451-3453).
  How found: read, driven by the carried-in P15F-12; not a duplicate of it —
  that finding is the wire half, this is the render half. Test-gap rider:
  test_ui_generate.py:1578's fixture carries only 2-state traces; no pin
  covers `states: []`.
  Suggested disposition: fix-now (one wording branch), with P15F-12 at P15-M.

- [P15G-03] S5 | backend/app/ui/app.js:3033@56147ff | safety-critical: no
  Claim: A refused check leaves the verification pane's placeholder reading
  "Checking..." though nothing is running.
  Seen: `startVerification` calls `clearVerificationReport("Checking...")`
  before its guards; the no-token and no-job refusals (app.js:3035-3051) set
  status and error but never rewrite the placeholder, so the pane says
  "Checking..." indefinitely beside "Nothing checked yet." Also destroys a
  prior report on a refused click — recoverable here, unlike P15G-01, because
  `verify-run` re-reads `reviewJobId`.
  Expected: the placeholder set only once a job is actually submitted, or reset
  in the refusal branches.
  How found: read.
  Suggested disposition: candidate.

- [P15G-04] S5 | backend/app/ui/app.js:3387@56147ff | safety-critical: no
  Claim: A repair trace with zero iterations renders an empty bordered pane
  with no placeholder.
  Seen: `renderRepairTrace` clears `#repair-trace` and appends only iteration
  cards; with `iterations: []` nothing is appended. That shape is reachable and
  stored: `coordinator.py:503-505` initialises `iterations = []` and
  `termination = ABORTED`, and any pre-first-iteration failure (no project, no
  approved requirements, deadline passed before iteration 0) returns the trace
  with `iterations=()` (coordinator.py:667-682). The status line above the pane
  does explain the stop; the pane itself is a silent empty box, while the
  sibling `renderNoRepairTrace` writes "No repair iterations to show." for the
  404 case only.
  Expected: the zero-iteration branch reuses the placeholder sentence.
  How found: read, cross-checked against coordinator.py's aborted path.
  Suggested disposition: candidate.

- [P15G-05] S5 | backend/app/ui/app.js:4017@56147ff | safety-critical: no
  Claim: The two config panels bypass SWEEP-A, so a refusal there loses the
  actionable sentence every other surface composes.
  Seen: `handleProviderResponse` (app.js:4009-4025) and
  `handleVerificationSettingsResponse` (app.js:4169-4185) render
  `envelopeMessage` only, never `refusalMessage`/`explainCode`. A 401 on either
  panel shows the backend's bare phrase without ERR_UNAUTHORIZED's "check what
  you pasted matches AUTOMATIONAI_IPC_TOKEN" sentence. routes/config.py emits
  no codes of its own (`git grep -o "ERR_[A-Z_]*" -- backend/app/routes/config.py`
  finds none, exit 1), so only the generic codes are affected.
  Expected: 0042 decision 2's dispatch — the code's sentence composed after the
  backend's message — on every surface that renders an envelope.
  How found: read + grep.
  Suggested disposition: candidate.

- [P15G-06] S5 | backend/app/ui/app.js:2587@56147ff | safety-critical: no
  Claim: `startFormalize` is the only requirements-store writer that leaves the
  approve confirmation open, so an approval can silently overwrite freshly
  drafted formal properties with the pre-draft document.
  Seen: `saveRequirements` (app.js:2451) and `startRequirementsDraft`
  (app.js:2497) both call `hideRequirementsConfirm()`; `startFormalize` never
  does. Sequence: open the approve confirmation, press Draft formal properties,
  let it succeed (list re-renders with properties, approval dropped per 0113
  decision 4), then press "Yes, approve this list" — `pendingApproval` still
  holds the pre-draft document and it is stored approved, discarding the draft.
  Obligation 2 (what is stored is what was shown) technically holds; the loss
  is silent anyway.
  Expected: the third writer hides the confirmation as the other two do.
  How found: read; grep for `hideRequirementsConfirm` callers.
  Suggested disposition: candidate.

- [P15G-07] S5 | backend/app/ui/app.js:1600@56147ff | safety-critical: no
  Claim: The browse summary counts methods, actions and properties as "units".
  Seen: `describeGraph` is fed `Object.keys(graph.byId).length -
  fileNodes.length` (app.js:1679-1683) — every depth-2 node, members included —
  and labels it "units inside", while the pane's own help text distinguishes
  units from their methods/actions/properties.
  Expected: a label that matches the count ("units and members") or a count
  that matches the label.
  How found: read.
  Suggested disposition: candidate.

Hunt items answered without a finding, so P15-M does not re-open them:

- **Untrusted text into the DOM (safety-critical hunt): clean.** Zero live
  markup-insertion sites: `grep -n -e innerHTML -e insertAdjacentHTML -e
  outerHTML -e "document.write" -e srcdoc app.js` returns 8 hits, every one a
  comment saying "never innerHTML" (exit 0); `grep -n -e "eval(" -e "new
  Function" app.js` returns nothing (exit 1). Every render path uses
  `textContent` via `textNode`/`clear`; cytoscape labels go through the
  `data(label)` mapper (app.js:1767-1771); test_ui_generate.py:1093 and
  test_ui_apply.py:317 pin the named views.
- **Error-box selector census: consistent.** The three id lists in
  index.html:181-199 carry the same eight boxes (browse, job, generate, diff,
  apply, requirements, formalize, verify), exactly the five journey `errorId`s
  plus the three review-pane boxes; test_ui_generate.py:1484 pins the three
  rules and the five journey ids both directions. `#provider-error`,
  `#verification-settings-status/-error` use the paragraph idiom deliberately
  (index.html:780-793); `#requirements-warnings` hides via `:empty`
  (index.html:920) and its only writer assigns `textContent`, which empties the
  element. No unhidden boxed element found.
- **Stuck-state sweep beyond the findings above: clean.** Every disabled
  button is re-enabled on every error path (`releaseButton` in `pollJob`'s
  fatal and give-up branches, `.then` finalizers in `loadGraph`/
  `showWholeProject`/`fetchDiff`/`applyConfirmed`); the post-apply disabling of
  Compare/Apply is deliberate and pinned (test_ui_apply.py:479). The poll loop
  has no attempt ceiling by design (0115 decision 2), gives up on
  `POLL_MAX_ERRORS` consecutive failures, stops on 401/404; `POLL_MAX_ATTEMPTS`
  is a retained relationship pin (test_ui_workspace.py:181), not dead code —
  suspected overlap with a P15-B routes-side note, P15-M merges.
- **`0116` D3 nulls: handled.** The served repair trace's `"counterexample":
  null` and `"loop_start": null` fall into the same falsy checks as omission
  (`if (item.counterexample)` app.js:3278, `if (failure.counterexample)`
  app.js:3451, `typeof counterexample.loop_start === "number"` app.js:3166).
  No render code distinguishes null from omitted.
- **P15F-01 (carried in): no UI double-log.** The verification pane renders no
  warnings area at all, so the page does not imply the missing channel exists;
  the injection-report channel is on screen only via the repair trace
  (`iteration.warnings`, app.js:3483-3485) and the extraction warnings line
  (`#requirements-warnings`). The default configuration — auto-check on, repair
  off — therefore surfaces no injection warnings anywhere, and that is the
  backend's omission (P15F-01), not this page's.
- **P15F-03 (carried in): no UI double-log.** `producerSentence`
  (app.js:3118-3129) renders `"agent"` — and the defaulted absent case — as
  the reviewing model's judgement, which is faithful to the wire; the page
  cannot say the engine was never asked because the backend does not store it.
- **`0119` D6 scale factor: not folklore, and not this page's to enforce.** The
  recorded cause is the drill tooling's screenshot-to-viewport y-axis scaling
  (Browser pane), not product code; no enforcement point exists or should exist
  in app.js/index.html. Its home is `0119` D6's practical rule: derive both
  factors from the screenshot's reported size, verify a click by reading state
  back.
- **Fixture drift: none possible while the suite is green.**
  test_ui_skeleton.py:305 compares both fixtures byte-equal to live
  `POST /graph/query` responses on every run, and :283 validates them against
  the frozen schema; fixture nodes carry the `project` field the page's
  resolver depends on. Noted for P15-M: `/graph/subgraph` — the call the tree's
  structure actually comes from — has no committed fixture and no equivalent
  byte-equality pin.
- **Dead code and dead wiring: none.** Both censuses clean: every id `el()`
  reaches exists in the served markup except the `#source` family the script
  itself builds (pinned as exactly that two-population split by
  test_ui_apply.py:143); every markup id not reached by an `el()` literal is
  reached via a journey descriptor, a row table, `showBox`, or is a CSS/section
  anchor.

Coverage: full read_set. app.js 4480 and index.html 1640 read whole, by feature
area: helpers/storage/reporting, journeys+poller, ingest findings, browse tree
+inspector+source, diagram (against both fixtures), generate+context
preview/exact-text, requirements, formalize, verification report
+counterexample, repair trace, review/apply, provider panel, verification
settings, start() wiring. Both fixtures parsed and shape-checked. 0116:81-111
read. Tests: test_ui_skeleton.py and test_ui_apply.py whole;
test_ui_generate.py targeted (census docstring, journeys collision, answer
view, polling+backoff, innerHTML sweep, error-box rules, requirement-property
row, counterexample pair); test_ui_workspace.py targeted (token header,
give-up, worst-case, path rules); test_ui_browse.py targeted (endpoints, seed
limits); test_ui_graphview.py and test_ui_ingest_findings.py by test-name
inventory only — their subjects (vendored digests, legend, storage fallback,
findings line) were verified from the app.js side instead. No fixes, no
selector-list edits, no fixture regeneration, no live browser, no subagents.

## P15-H — eval harness, corpus

- [P15H-01] S1 bug | backend/eval/transcript.py:97@56147ff | safety-critical: no
  Claim: A replay can silently diverge from its recording whenever one task's live run
  sent the same prompt twice and got different replies, because `by_key` collapses
  repeated keys to the **first** reply.
  Seen: `build_retry_prompt` builds from the **original** prompt every time
  (structured.py:400-415), so attempt N+1's prompt equals attempt N's whenever two
  consecutive replies fail with byte-identical validation-error text — same key. The
  model is nondeterministic on these inputs (`0119` decision 4), so the two entries can
  carry different replies; `by_key` keeps the first, and a replay then serves attempt 2's
  reply at attempt 3: a live run that passed at attempt 3 replays as
  `StructuredOutputError`. The docstring's justification — "the first reply is the one
  that shaped everything after it" — is false in exactly this case: the second reply
  shaped the outcome.
  Expected: `0091` decision 4 / E3: a recorded run replays byte-identical. Sequential
  consumption of same-key entries (or a refusal on duplicate keys with differing
  replies) would preserve it.
  How found: read of `by_key` against `build_retry_prompt`; reachability requires only a
  repeated validation error plus nondeterminism. Not realized on committed artifacts —
  measured this block: 121 entries across all 8 transcript directories, zero duplicate
  keys. No test covers the shape.
  Suggested disposition: candidate (fix in `by_key` or refuse at `write_transcript`;
  companion test).

- [P15H-02] S1 bug | backend/eval/__main__.py:1346@56147ff | safety-critical: no
  Claim: `--redact` is accepted by every mode and silently does nothing in six of them —
  `verify`, `repair`, `task-repair`, `extract`, `formalize`, `task-extract` — so the run
  most likely to carry a customer's failure text writes an unredacted card while the
  operator believes they asked for the pasteable form.
  Seen: redaction happens once, in `main()`'s generation path (line 1346); `run_verify`
  (line 678) and both repair runners write `card.full_json()` unconditionally.
  `VerifyCard` and `RepairCard` have no `redacted()` at all. The flag-validation block
  (lines 1190-1243) refuses every other flag/mode mismatch — `--record`, `--prove`,
  `--fixture`, `--max-iterations` — and is silent on `--redact`.
  Expected: `0092` decision 9's producer promise and eval/README.md:174: `--redact`
  "writes the card with the failure detail, the corpus and the projects root replaced".
  `VerifyRow.detail` and trace failure snippets are exactly the fields that would carry
  proprietary code.
  How found: read of `main()`'s dispatch against the three `run_*` writers; redaction
  tests exist for the generation card only (test_eval_defects.py:439-488).
  Suggested disposition: DEF-nn (refuse `--redact` on modes that cannot redact, or
  implement `redacted()` for both cards).

- [P15H-03] S1 bug | backend/eval/transcript.py:208@56147ff | safety-critical: no
  Claim: Nothing mechanical protects a paid transcript from being overwritten: any
  `--record` run pointed at (or defaulting into) an existing transcript directory
  silently replaces the baseline, file by file, as it runs.
  Seen: `write_transcript` overwrites unconditionally. Requirement and property sets
  get a pre-spend, whole-run `FileExistsError` refusal when approved (extraction.py,
  formalize.py, praised at length in both docstrings); transcripts — the artifact those
  guards exist to keep replayable, and the only paid one — have no guard at all.
  Prover-on and prover-off repair share the one default `eval/repair-transcripts`
  (`__main__.py:173`); the drill separated them only by a hand-typed flag (`0119`
  decision 5 — "forced by the brief's own requirements"), and that binding covers
  later briefs, not the machine.
  Expected: the repository's own bar, one artifact over: "a guard that only fires
  there protects the operator's approval and not their money" — here neither is
  protected. `0119` decision 5 is the recorded near-miss of exactly this class.
  How found: read of `write_transcript` and the CLI defaults;
  test_eval_task_arm.py:177 pins directory separation for the task arm and nothing
  pins the prover arms. Realized twice, authorized both times — see P15H-04.
  Suggested disposition: candidate (refuse to overwrite an existing transcript whose
  content differs unless forced; name both repair directories as defaults).

- [P15H-04] S3 record-drift | eval/scorecards/loop-on-fixtures-v1.json@56147ff | safety-critical: no
  Claim: Two committed repair cards — `loop-on-fixtures-v1` (P13-L's paid loop-on
  measurement, one half of `0081` decision 5's mandatory comparison) and
  `repair-loop-v1` (P13-G's four authorized runs) — are no longer replayable, and no
  record states the loss.
  Seen: measured this block: for all 12 fixtures, `eval/repair-transcripts/` on disk
  matches `loop-on-fixtures-v2`'s per-row `(provider_calls, reply_bytes)` 12/12 and
  `loop-on-fixtures-v1`'s 0/12. P14-J's E7 prover-off re-record (authorized) replaced
  P13-L's recordings, which had themselves replaced P13-G's four. The replies behind
  v1 and repair-loop-v1 exist nowhere in the tree; both cards still carry
  `mode: record`/`replay` stamps that read as reproducibility. `0119` decision 5
  records the second directory that saved the *prover-on* half and says nothing about
  the v1 transcripts the re-record destroyed.
  Expected: an artifact whose replay basis is gone says so where a reader will look
  (the README's replay prose, a record, or the card set's own documentation) — the
  same rule `0060` applies to machine-local digests.
  How found: cross-check of card rows against transcript bytes on disk (command and
  table in the evidence file).
  Suggested disposition: record-only (a note naming which committed cards replay from
  current disk; feeds the `0110` sweep intake at `P15-M`).

- [P15H-05] S4 test-gap | backend/tests/test_eval_replay.py:443@56147ff | safety-critical: no
  Claim: The byte-identical-replay guarantee is CI-proven for the generation arm only;
  no test replays the verify, repair, prover, extract, formalize, or task-arm
  transcripts against their committed cards.
  Seen: `test_the_committed_baseline_replays_to_the_committed_scorecard` and the golden
  twin cover `eval/transcripts` alone. The E2 identity check
  (test_eval_task_arm.py:355) compares committed JSON against committed JSON — no
  replay runs. A drift that broke verify or repair replay would leave CI green, which
  is precisely how P15H-04 went unnoticed from P14-J until this review.
  Expected: E3's property, which `0091` decision 4 states for the harness generally and
  the README presents as the design ("the golden-test signal working").
  How found: grep for the committed card names across backend/tests; only
  generation-card replays execute `run_suite`.
  Suggested disposition: candidate (one replay pin per engine-free committed card —
  verify and the current repair pair are replayable today and cost nothing in CI).

- [P15H-06] S4 test-gap | backend/eval/transcript.py:219@56147ff | safety-critical: no
  Claim: A transcript's stored `system`/`prompt` text is never verified against its
  stored `key`, so a hand-edited or corrupted prompt field replays cleanly while the
  file displays text that was never sent.
  Seen: `ReplayProvider` looks up the live-computed key against the **stored** key;
  `read_transcript` validates shape and schema_version only. The suite's own `recorded`
  fixture (test_eval_replay.py:139-146) exploits this: its stored system/prompt are
  placeholders that do not hash to the stored key, and everything passes. The
  TranscriptEntry docstring's claim — "a reader can see exactly what was sent" — is
  unenforced.
  Expected: the hunt's bar: a hand-edited transcript should fail loudly. One recompute
  per entry at read time closes it.
  How found: read of the lookup path; then audited every committed transcript this
  block — 121 entries across 8 directories, stored key == sha256(system+NUL+prompt) on
  all 121 (the first time this has ever been checked; command in the evidence file).
  Suggested disposition: candidate (recompute at `read_transcript`, or a committed-set
  integrity test).

- [P15H-07] S1 bug | backend/eval/repair.py:206@56147ff | safety-critical: no
  Claim: `repaired` counts a loop that turned failures into `unknown` or
  `unverifiable` as a success, and on a prover-on card the row line cannot show it —
  the score improves when the repair makes the code less checkable.
  Seen: `repaired` is `failed_at_start > 0 and failed_at_end == 0`; the product's own
  `RepairIteration` admits `summary.failed == 0` is "Not literally 'all pass'"
  (repair/models.py:63-65) and carries `unknown` and `unverifiable` counts per
  iteration. `RepairRow` exposes `unknown_at_end` (printed as `Un`) but has **no**
  `unverifiable_at_end` at all, so a prover-on repair that flips `fail` →
  `unverifiable` (reachable: the repair introduces a construct outside the verifiable
  subset; the loop then terminates on failed==0) prints a clean row with
  `fix: yes`. `REPAIR_RULE_NOTE`'s first sentence states the rule honestly; its second
  — "the loop turned a failing requirement set into a passing one" — overclaims.
  Expected: `0107` decision 2's discipline — an `unverifiable` is a correct result but
  not a pass — applied to the aggregate the same way the verify card applies it.
  How found: read of the property against `RepairIteration`; test_eval_repair.py:163
  pins only the two clean directions. Not realized on committed cards — measured this
  block: every committed `repaired=yes` row ends unknown=0, unverifiable=0.
  Suggested disposition: candidate (surface unverifiable_at_end on the row; qualify
  `repaired` or its note).

- [P15H-08] S5 smell | backend/eval/verification.py:365@56147ff | safety-critical: no
  Claim: A fixture that fails to score contributes zero to every match count, so its
  planted defect silently leaves recall's denominator — recall rises when fixtures
  crash — and the two cards resolve the same question in opposite directions.
  Seen: a failed `VerifyRow` carries zeroed counts; `VerifyCard.recall` sums rows, so
  8 planted fixtures of which 4 crash and 4 score TP reads recall 4/4. Mitigated on
  the face: "fixtures scored: X/12" and per-row failure lines print. The generation
  card does the opposite — `pass_rate` keeps failed rows in the denominator.
  Expected: the headline ratio names its own population ("over scored fixtures"), or
  unscored planted fixtures count as misses.
  How found: read of the properties against the failed-row path; all committed cards
  scored 12/12, so it has never fired.
  Suggested disposition: candidate.

- [P15H-09] S4 test-gap | backend/eval/formalize.py:124@56147ff | safety-critical: no
  Claim: The seven `_REFUSAL_MARKERS` are re-typed copies of `check_property`'s
  message vocabulary with nothing pinning the correspondence, and the failure
  direction is the one the module itself documents as the bad one: a product wording
  change silently reports **zero** refusals.
  Seen: the header/footer are derived from `build_retry_prompt` precisely to avoid
  hand-copied markers going stale (formalize.py:105-115); the markers could not be
  derived and are hand-copied. test_eval_formalize.py:293-314 feeds `refusals_in`
  hand-typed refusal text — the tests pin the markers to themselves, not to the
  product.
  Expected: a test that drives the product's `check_property` to produce each refusal
  class and asserts `refusals_in` recovers it; `0117` decision 8 requires the count
  published, "and a zero would be worth knowing too" — a false zero defeats it.
  How found: read plus a marker-by-marker grep — all seven currently match
  backend/app/requirements/formalize.py wording (exit 0 each; command in evidence).
  Suggested disposition: candidate.

- [P15H-10] S5 smell | backend/eval/repair.py:618@56147ff | safety-critical: no
  Claim: The scrub discipline covers `RepairRow.detail` but not the trace it sits
  beside: `trace.reason` and every `RepairFailure.snippet` go onto the card unscrubbed,
  so an abort naming an absolute scratch path (`RoundTripError` does exactly that —
  runner.py:133-146 exists because of it) would commit a machine-local path inside the
  compared projection and break cross-machine replay comparison.
  Seen: `score_answer` returns `trace=trace` verbatim; only `detail` passes through
  `scrub`.
  Expected: one scrubbing rule for everything inside `canonical_json`.
  How found: read; then measured the committed cards — no card carries a machine-local
  path (grep for `C:\\`/`C:/Users`/scratch prefixes over eval/scorecards/*.json, zero
  matches, exit 1 — the passing absence). Latent, not realized: committed aborts are
  resolution failures whose text names blocks, not paths.
  Suggested disposition: record-only.

- [P15H-11] S5 smell | backend/eval/verification.py:1125@56147ff | safety-critical: no
  Claim: The crash-isolation contract ("a twelve-fixture run must not lose eleven
  measurements") covers the verification call but not the prover arm: `prove()` runs
  outside the try, so an unexpected exception in `models_for_claims`, settings
  resolution, or the source walk kills the whole run; and `drive_and_check_spans`
  deliberately removes the deadline, so re-checking a timeout-terminated recorded run
  would iterate past the recording and crash with `TranscriptMissError`.
  Seen: score_fixture's `except Exception` ends at line 1108; `EngineProver.__call__`
  absorbs only `EngineUnavailable`/`EngineOutputError` around `run_property`. The
  span-checker's frozen clock is documented; the timeout-replay consequence is not.
  Expected: either the row-level failure path covers the prover arm too, or the
  boundary is stated the way `check_spans`' deliberate fatality is.
  How found: read of the two try boundaries. No committed card terminates by timeout,
  so the second shape is unreachable on today's artifacts.
  Suggested disposition: record-only.

- [P15H-12] S3 record-drift | eval/README.md:16@56147ff | safety-critical: no
  Claim: The corpus README contradicts the tree it sits in: it presents verifier
  precision/recall as unmeasured while `eval/scorecards/verify-precision-v1.json` is
  committed beside it, and its directory table lists six of the fourteen directories
  that exist.
  Seen: "Two of them are measured today — task pass rate and tokens per task. The
  other two are not" (line 16); the table (lines 34-41) predates P13-F/G/L and P14-J —
  no verify/repair/formalize/task-arm/properties directories. Census this block: 14
  directories.
  Expected: the README is the corpus's front door; `0077` decision 2's family — a
  description that no longer describes.
  How found: read against `ls eval/`.
  Suggested disposition: fix-now (doc-only, one file, outside every frozen surface).

- [P15H-13] S5 smell | backend/eval/__main__.py:1054@56147ff | safety-critical: no
  Claim: `--record`'s help text says "extract/verify only" while six modes accept it.
  Seen: help authored at P13-F; the validation block (lines 1190-1204) and `spends`
  check both name six modes.
  Expected: help that matches the machine.
  How found: read.
  Suggested disposition: fix-now (string only).

- [P15H-14] S5 smell | backend/eval/verification.py:113@56147ff | safety-critical: no
  Claim: `0119` decision 4's finding — the formalizer is nondeterministic on these
  inputs and every committed set is one draw — appears on no card face and in no
  stored artifact, so single runs read as point truths everywhere except the record.
  Seen: `VERIFY_BOUND_NOTE` qualifies twelve data points / one prompt / one model but
  not one-draw-of-a-nondeterministic-process; `PropertySet` stores `attempts` and
  `refusals` but no such note; the generation and repair notes likewise.
  Expected: the repository's own rule — the qualification lives on the face of the
  number, "not in a record nobody opens" (verification.py:110-112, about itself).
  How found: read of every `*_NOTE` constant against `0119` decision 4.
  Suggested disposition: record-only (the note text is part of committed cards'
  byte-compared headers; changing it re-stamps every card, which is `P15-M`'s
  trade-off to weigh, not this block's).

- [P15H-15] S5 smell | backend/eval/scorecard.py:124@56147ff | safety-critical: no
  Claim: `pass_rate` counts `provider_error`/`harness_error` rows as model failures
  while `FailureStage`'s own docstring says such a run "is not a measurement of the
  model" — the transport lowers the model's headline number.
  Seen: task.py:69-71 vs the undifferentiated denominator; per-row stages print, so a
  reader who looks sees it, and the committed cards carry no such row.
  Expected: either an "attempted vs scored" split (the verify card's vocabulary) or a
  face note.
  How found: read. Never fired on a committed card.
  Suggested disposition: record-only.

- [P15H-16] S5 smell | backend/eval/verification.py:963@56147ff | safety-critical: no
  Claim: Recall mixes units: TP counts claims, FN counts anchors, so two claims
  hitting one anchor while another anchor is missed reads 2/3 where defect-level
  recall is 1/2 — a verifier that quotes one defect twice improves its recall.
  Seen: `match_items`' TP sums flagged items, FN sums anchors;
  test_eval_verification.py:216 pins the shape deliberately (TP=2 on one anchor),
  faithful to `0096` decision 8 as written.
  Expected: nothing — the rule is frozen and the harness implements it exactly; this
  is a property OF the rule, logged so `P15-M` reads the committed numbers knowing it.
  How found: read of the two comprehensions; on the committed cards TP always equals
  anchors-hit (5 TP over 8 anchors, 3 FN), so it has never inflated a number.
  Suggested disposition: record-only.

Coverage: full read_set — all 11 harness modules whole (5,761 lines: `__main__.py`,
`verification.py`, `repair.py`, `formalize.py`, `runner.py`, `defects.py`,
`scorecard.py`, `transcript.py`, `task.py`, `extraction.py`, `__init__.py`);
`eval/README.md` and `0118` whole; `0110`/`0119` targeted to the sweep obligation and
decisions 1/4/5. Tests: `test_eval_replay.py`, `test_eval_task.py`,
`test_eval_task_arm.py`, `test_public_corpus.py` whole; `test_eval_verification.py`
(match rule, card properties, failed-row face), `test_eval_repair.py` (repaired pin,
span-check negative controls, transcript-directory pins), `test_eval_formalize.py`
(refusals_in pins), `test_eval_prover.py` / `test_eval_defects.py` /
`test_eval_probes.py` by test-name inventory plus targeted reads. Transcript
spot-checks exceeded the two-or-three-per-set plan because the check was cheap to run
whole: **all 121 entries in all 8 transcript directories** key-verified
(sha256(system+NUL+prompt) == stored key, 0 mismatches), entry counts and provider
stamps censused (one stamp per directory, `anthropic_cli/claude-opus-5` everywhere);
all 12 `defect-properties` files approved with stem-matched ids (5 fixtures carry 6
properties, 7 carry zero — `0118` decision 4's predicted honest outcome); all 21
requirement sets approved; 14 scorecards censused by mode/prover/cap; probes
`verdicts.json` shape-read. Corpus integrity: `test_public_corpus.py` pins counts,
medians and graph totals — not digests; byte-exactness rides on `.gitattributes
-text` plus `0093` decision 5's vendor rule, and that division of labor held on
inspection. `0110` sweep feasibility (for the `P15-M` intake): the owed sweep is
engine-only and LLM-free — translate every POU in both public corpora plus the twelve
fixture answers via `models_for_claims`, pose `SPEC AG FALSE`, check every printed
name against the symbol map; needs NuSMV on PATH, a per-model bound, and a stated
disposition for the three known 60-second non-finishers (`FB_ModbusClient`, `MAIN`,
`modbus-tx-counter-rollover` — `0110` decision 6). Not done: no eval was run or
replayed (paid transcripts read as data only), no engine spawned, no fix applied, no
product code read beyond the harness's imports (`structured.py`'s retry builder,
`routes/verify.py`'s merge, `repair/models.py`'s iteration fields), no subagents.

## P15-I — tooling, hooks, CI

- [P15I-01] S1 bug | scripts/close-block.ps1:103@56147ff | safety-critical: no
  Claim: The close-mode gate substring-matches `Mode: LOCAL-ONLY` over the whole pause
  file, and the file's own prose carries a second copy of that literal — so the resume
  procedure the file itself documents leaves the gate silently in LOCAL-ONLY instead of
  the HALT the design promises.
  Seen: `$pauseContent -like "*Mode: LOCAL-ONLY*"` (close-block.ps1:103) against
  `docs/verification/GITHUB_PAUSED.md`, which carries the literal twice — line 3 (the
  intended marker) and line 29, inside explanatory prose: "`close-block.ps1` reads the
  `Mode: LOCAL-ONLY` marker above". The file's "What resuming cloud pushes requires"
  section offers "edits it to record `Mode: RESUMED` and a date" as a sufficient
  signal; that edit changes line 3 and leaves line 29, so the `-like` still matches and
  every subsequent close proceeds LOCAL-ONLY — ticks and evidence written under a mode
  the operator just revoked. The design intent (stated in the same file) is that a
  present file *without* the marker halts.
  Expected: the marker read should be anchored — first line, or a `^Mode:` line match —
  so prose that *mentions* the marker cannot *be* the marker. Same family as the
  `success` token search `0023` deleted: a substring over a document that talks about
  its own vocabulary.
  How found: read of the gate, then `grep -n "Mode: LOCAL-ONLY"
  docs/verification/GITHUB_PAUSED.md` → 2 hits (lines 3, 29), exit 0. Not fired today:
  the current file intends LOCAL-ONLY, so this block's own close is unaffected.
  Suggested disposition: fix-now at the fix wave (anchor the match AND reword line 29 to
  break the literal; either alone suffices, both are cheap).

- [P15I-02] S3 record-drift | .claude/settings.json:16-23@56147ff | safety-critical: no
  Claim: The hook wiring file — the exact artifact DEF-24 lives in — still describes
  stop-check as warn-only and unable to block, which has been false since P0-J.
  Seen: the `$comment` block says stop-check "forwards its exit code (0 pass / 1 fail)",
  "stays WARN-ONLY: it never emits 2", "cannot block a session from ending", "Flipping
  to blocking stays deferred", "per DEF-24 it has never once run as a hook", and "still
  owes a loop-safety valve".
  Expected: scripts/stop-check.ps1:1-35 and CLAUDE.md both record the guard BLOCKING
  since P0-J — fail ⇒ exit 2 with stderr routed to the model, two loop valves pinned by
  the DEF-30 matrix — and `.stop-check.log` records hundreds of firings. A session
  editing hook wiring reads this comment first and is told the guard cannot do the one
  thing it does.
  How found: read of settings.json against stop-check.ps1's header and the P0-J/DEF-30
  record trail. The wiring *shape* itself is correct (event → matcher group → hooks
  array; matcher key rightly omitted on Stop; timeout 30) — only the prose is wrong.
  Suggested disposition: fix-now at the fix wave (comment-only edit; this block may not
  touch hook config).

- [P15I-03] S3 record-drift | scripts/board.ps1:517@56147ff | safety-critical: no
  Claim: CLAUDE.md describes reverse-drift as firing on "an evidence file existing on
  disk for a row that isn't `done` yet"; the implementation fires only when the row's
  proof field already names that file — a stray evidence file beside a `proof:-` row
  (the normal todo state) is invisible to `-Check`.
  Seen: the rule regexes `^ev:([^@\s]+)` out of the row's own proof field (:517) and
  skips rows where it does not match; a v2 brief's `evidence:` filename is never
  consulted, so a file written early for a row still at `proof:-` raises nothing.
  PROGRESS.md:438-441's own description is accurate ("the row naming it in its `proof:`
  field"); CLAUDE.md's is the overstatement.
  Expected: prose and implementation agree. The harm class is `0023`'s: a session
  believing a control exists. (The session-memory rule "set the pointer last, hold the
  turn to the tick" exists precisely because operators already know the pointer is the
  trigger.)
  How found: read of :514-524 against CLAUDE.md's hooks section and PROGRESS.md:438.
  Suggested disposition: record-only (amend CLAUDE.md's wording at the fix wave).

- [P15I-04] S5 smell | scripts/board.ps1:509-513@56147ff | safety-critical: no
  Claim: The `- partial:` allowlist parse is fence-blind and section-blind: a line
  matching `^\s*-\s*partial:\s*(\S+)` anywhere in PROGRESS.md — including inside a
  code fence or outside the "Known-partial evidence" section — creates a real
  reverse-drift exemption, and owner/reason are never required.
  Seen: the row-collection loop tracks ``` fences (:240-247); the allowlist loop
  (:509-513) iterates raw `$lines` with no fence state and no section anchor.
  Expected: the documented contract places the line "under PROGRESS.md's Known-partial
  evidence section" with `owner:`/`reason:` fields; none of that is enforced.
  How found: read; reachability checked — PROGRESS.md's only fence (lines 20-22) holds
  the row-format example and no `- partial:` line, so the hazard is unreachable today.
  A documented *example* of the partial-line format would arm it silently.
  Suggested disposition: candidate (start the allowlist scan at the section header, or
  track fences as the row loop already does).

- [P15I-05] S5 smell | scripts/close-block.ps1:109-111@56147ff | safety-critical: no
  Claim: `-WhatIf` in the HALT state (pause file present, no LOCAL-ONLY marker)
  previews the PUSH branch — "would append… would then: git push origin main" — that a
  real run refuses at :110 before preflight.
  Seen: the halt is gated `-and -not $WhatIf`, `$mode` stays "HALT", the LOCAL-ONLY
  branch test at :188 is false, and execution falls through to the PUSH path's preview
  (:316-322). Mitigation: "Close mode: HALT" is printed first (:112).
  Expected: the script's own stated philosophy at :194-199 (DEF-25): "A preview that
  cannot show you the broken branch cannot warn you about it." The preview should say a
  real run would halt here.
  How found: read of the mode gate against both WhatIf blocks.
  Suggested disposition: candidate.

- [P15I-06] S5 smell | scripts/stop-check.ps1:111@56147ff | safety-critical: no
  Claim: `board.ps1 -Check` already consumes 11.2 of the Stop hook's 30-second timeout,
  the cost grows with every `done` row, and a timeout kills the hook *non-blockingly* —
  the guard's failure mode at the cap is a silent pass.
  Seen: measured this session, 2026-08-29: 11.199s wall for the exact child invocation
  stop-check issues, on 143 rows (child powershell.exe startup + per-done-row evidence
  read + up to two `git merge-base` calls each). `.claude/settings.json:48` sets
  `timeout: 30`.
  Expected: headroom stated rather than discovered — at Phase 15's rate (~13 done rows
  per phase, each adding reads and git calls) the guard crosses 30s within a few more
  phases, and nothing will announce it: a timed-out Stop hook is indistinguishable from
  a passing one.
  How found: `time powershell.exe -NoProfile -ExecutionPolicy Bypass -File
  scripts/board.ps1 -Check` → PASS, real 0m11.199s.
  Suggested disposition: candidate (raise the timeout, or bound `-Check`'s per-row work;
  a watch item for `P15-M` either way).

- [P15I-07] S5 smell | scripts/write-evidence.ps1:31@56147ff | safety-critical: no
  Claim: The `[hashtable]$Header` parameter silently converts close-block's
  `[ordered]` dictionary and drops the caller's key order in the written evidence
  header.
  Seen: close-block.ps1:215-219 writes "Governing brief / Base commit / Verification
  mode" in an `[ordered]@{}`; the cast to `[hashtable]` re-buckets it, and the real
  output `m2-p0f-close.txt` renders "Governing brief / Verification mode / Base
  commit". No value is corrupted — order only.
  Expected: `[System.Collections.IDictionary]` (or `$Header.Keys` preserved) keeps the
  caller's intent; `[ordered]` at the call site is currently a no-op.
  How found: read of both signatures, then inspection of a genuine write-evidence
  output (m2-p0f-close.txt header).
  Suggested disposition: candidate.

- [P15I-08] S5 smell | scripts/preflight.ps1:48@56147ff | safety-critical: no
  Claim: The silent-death class documented for Gate 0 ("dies with no `Gate Failed:`
  line") extends to two more sites: the venv-creation call and the interpreter probe.
  Seen: `uv venv` at :48 is a bare native call outside any try/catch — `uv` absent from
  PATH raises CommandNotFoundException under EAP=Stop and the script dies with no
  `Gate Failed:` line (reachable only when `.venv` is also missing); `& $venvPython
  --version 2>&1` at :62 merges stderr under EAP=Stop, so an interpreter that starts
  but writes to stderr dies the same way. Gates 3-10 all route through `Run-Gate`,
  which prints `Gate Failed:` on both the exit-code and exception paths.
  Expected: every gate failure prints `Gate Failed: <name>`. The hunt's census: gates
  0, 1(creation) and 2 carry silent or label-less death paths; 3-10 do not.
  How found: read of every gate's error path. The suspected worse bug here — that
  `$LASTEXITCODE = 0` at :3 creates a script-scope shadow blinding Run-Gate's check —
  was probed OUTSIDE the product first and is FALSE: a mirror script (same EAP, same
  shape) detected a child `exit 7` correctly (probe output "DETECTED: failing-native
  (Exit Code: 7)", probe exit 1).
  Suggested disposition: candidate (wrap :48 and :62 in the same labelled shape).

- [P15I-09] S5 smell | .github/workflows/ci.yml:100@56147ff | safety-critical: no
  Claim: CI has no counterpart to preflight gate 10 — `close-block.tests.ps1` runs in
  no CI job, so a green CI run proves nothing about the close tooling.
  Seen: ci.yml's jobs run backend lint/type/tests (both OSes), frontend
  build/format/test (path-gated by detect-changes), and the installer chain; no step
  invokes scripts/tests/. The full local-vs-CI census, both directions: CI's frontend
  gates are conditional (detect-changes:35) where preflight's 7-9 are unconditional;
  CI adds the ubuntu backend leg and the installer job that preflight lacks (recorded
  in P5-A's row: "no local gate covers a ci.yml change"). And the hunt's `0095`
  question: nothing in ci.yml assumes pushes — it triggers on push and is simply inert
  while `0095` holds.
  Expected: at minimum a recorded statement that gate 10 is local-only by design; the
  suite is PS 5.1-specific but windows-latest carries 5.1, so a CI step is possible if
  wanted.
  How found: read of ci.yml against preflight.ps1's ten gates.
  Suggested disposition: record-only.

- [P15I-10] S5 smell | scripts/close-block.ps1:509-513@56147ff | safety-critical: no
  Claim: All three ledger splices (Unavailable :411-413, Failure :442-444, CLEARED
  :509-513) truncate everything after the OPEN header's index on a stated-but-unasserted
  assumption that the OPEN entry is the last thing in the file — anything appended
  after it between push and verdict would be silently deleted.
  Seen: `$ledgerText.Substring(0, $openIdx)` + replacement; the :485-489 comment states
  the assumption. Single-writer discipline makes it hold today.
  Expected: a one-line assert — the match at `$openIdx` is the last `^###` header —
  turns the assumption into a check, in the repository whose whole method is exactly
  that conversion.
  How found: read of the three splice sites.
  Suggested disposition: candidate.

- [P15I-11] S5 smell | scripts/close-block.ps1:127@56147ff | safety-critical: no
  Claim: Four wording drifts in the closer, none behavioral: (a) a diverged tree
  (`[ahead N, behind M]`) fails the `\[ahead (\d+)\]` match at :127 and halts — correct
  direction — but the message misdiagnoses it as "not ahead… nothing to close";
  (b) the red-run ledger header at :423 says "(push failed, left OPEN)" when the push
  succeeded and the *run* failed, so a later grep for push failures finds entries where
  the push worked; (c)/(d) the comments at :451 and :515 say "see Get-EvidenceFileName
  above" / "see Set-ProgressRowDone above" for helpers that have lived in
  close-block.lib.ps1 since `0073` decision 5.
  Seen/Expected: as stated per item; each is one line.
  How found: read; (a) traced against `git status -sb` output shapes.
  Suggested disposition: candidate (batch with any fix-wave touch of the closer).

Hunt items answered clean, so the absence is recorded rather than left to be
re-derived: board.ps1's documented behaviors are implemented as described — ancestry
check with HEAD fallback (:455-472, EAP save/restore correct), block-scoped OPEN rule
(:496-500, `\b`-bounded id match), checkbox-iff-done (:415-418), duplicate ids
(:402-404), malformed rows (:398-400), missing-ledger-fails (:380-384, `0023` D7); the
`0023`-deleted success-conclusion check is confirmed still absent by design. stop-check's
two valves fire in the documented order with the degraded forms never blocking
(:133-156) and crash routed to exit 1 (:116-125) — matches DEF-30's pinned matrix.
Invoke-NativeGuarded partitions stderr and preserves exit codes (pinned by tests 01-04);
Resolve-CiVerdict's three states and the DEF-56 600s/15s bounds are pinned behaviorally
(tests 05-11, 20-26, including the defaults at test 26); Add-CloseStanza's read-back and
write-evidence's overwrite refusal hold. PS 5.1 trap census inside the guards: every
docs/** read passes `-Encoding utf8`; `Measure-Object -Line` appears nowhere (only
`-Maximum`, close-block:296); every live `2>&1` sits under a dropped-EAP guard; no
native call passes an embedded-quote pattern; the backtick uses in commit messages are
the correct variable-terminator idiom. brief_check.py: all 13 P15 briefs validate, the
33-check self-test passes, the E4 escape guard and forbidden-beats-write_set ordering
(:573-584) verified. precheck.py: 22-check self-test passes, live run on this brief's
three facts all OK, worktree cleanup asserted against the before-list. The Python
numbering pin extracts `$pushPattern` from the script rather than restating it, with a
Windows-only .NET cross-check correctly labelled a platform skip.
generate_synthetic_corpus.py, local-backup.ps1 and smoke.ps1: no findings.

Coverage: full read_set — the seven guard scripts whole (1,869 lines re-derived at F1),
both brief tools whole (1,228, F2), close-block.tests.ps1 whole (564 lines, 26 cases —
the brief's "seven cases" is the `0073`-era count, stale by 19), ci.yml, settings.json,
smoke.ps1, test_close_block_push_numbering.py whole, generate_synthetic_corpus.py
whole. Probes executed, all read-only: the LASTEXITCODE shadow probe (scratchpad,
mirror-shape script), `board.ps1 -Check` timing, both tools' self-tests, 13 brief
validations, one live precheck, marker/Measure-Object/encoding greps. No fix applied,
no hook config edited, no CI edited, no subagents, no push, no engine or eval touched.

## P15-J — tests quality

Scope commit `56147ff`; `git diff --stat 56147ff..HEAD -- backend/tests backend/pyproject.toml`
is empty (exit 0), so every line cited below is identical at `56147ff` and at HEAD.
Marks ownership settled first: `backend/pytest.ini` does not exist (`ls` exit 2), so
`backend/pyproject.toml`'s `[tool.pytest.ini_options]` owns pytest configuration; it
carries `pythonpath` only. `conftest.py` (14 lines, read whole) is data-dir isolation
only — no fixtures, no marks, which is why every census below looks inside files.

- [P15J-01] S4 | backend/tests/test_repair.py:2002@56147ff | safety-critical: no
  Claim: `test_the_loop_module_does_not_reach_the_wall_clock_in_a_test` asserts nothing falsifiable.
  Seen: `assert loop_module.run_repair_loop.__defaults__ is None` and `assert time.monotonic is not None`.
  Expected: `run_repair_loop` is keyword-only after `provider` (coordinator.py:437-450), so its defaults live in `__kwdefaults__` — which holds `clock=time.monotonic`, the very wall-clock default the test's name disclaims. `__defaults__` is `None` for any keyword-only signature no matter what defaults are added, and `time.monotonic is not None` is a tautology. Both asserts pass unconditionally.
  How found: read whole; signature confirmed by `grep -n -A 20 'async def run_repair_loop' backend/app/repair/coordinator.py`.
  Suggested disposition: candidate (re-pin on `__kwdefaults__` content or on driving the loop with no clock argument).
- [P15J-02] S4 | backend/tests/test_repair.py:1942@56147ff | safety-critical: no
  Claim: `test_omitting_prove_passes_none_at_both_harness_call_sites` enforces one call site, not two.
  Seen: each drive is wrapped in `contextlib.suppress(_StopTheLoop, Exception)`; the guard is `assert seen` (non-empty), then `all(value is None ...)`.
  Expected: the docstring's own rule — "a pin covering one of two call sites covers neither" — needs `assert len(seen) == 2`. If `drive_and_check_spans` drifts and raises before reaching the loop, the broad suppress eats it, `seen` holds one entry, and the test stays green while covering half of what `0117` decision 9 names.
  How found: read whole; traced the suppress against the assert.
  Suggested disposition: candidate (one-token strengthen, but never-strengthen-mid-review holds — ledger only).
- [P15J-03] S5 | backend/tests/test_smv_translation.py:643@56147ff | safety-critical: no
  Claim: an `or`-weakened assertion makes its precise half decorative.
  Seen: `assert _edge_instances(latch) == ["fbEdgeLatch_rtrigIn", "fbEdgeLatch_ftrigReset"] or len(_edge_instances(latch)) == 2`.
  Expected: any two edge instances of any name satisfy the disjunction, so the exact-name equality pins nothing. The test's load-bearing asserts (no timers, no fairness) are unaffected.
  How found: read whole (file read in full as one of the three giants).
  Suggested disposition: candidate.
- [P15J-04] S5 | backend/pyproject.toml:33@56147ff | safety-critical: no
  Claim: nothing makes a misspelled pytest mark an error.
  Seen: `[tool.pytest.ini_options]` has no `markers` registration, no `addopts` (so no `--strict-markers`), no `filterwarnings`.
  Expected: a typo'd `@pytest.mark.anyoi` on an async test would collect, warn, and skip silently in a green run — the repo's own recorded `anyio`-trap shape. The current suite is fully clean (census below: 131/131 marked), so this is a missing guard, not a live skip.
  How found: read whole; the marks census is what proves it currently costs nothing.
  Suggested disposition: candidate (`--strict-markers` plus `filterwarnings = ["error::pytest.PytestUnhandledCoroutineWarning"]`-class hardening is a one-file change, but it strengthens a gate and so waits for disposition).
- [P15J-05] S5 | backend/tests/test_bootstrap_port.py:66@56147ff | safety-critical: no
  Claim: the 30-second handshake deadline cannot fire while `readline()` blocks.
  Seen: `while time.monotonic() < deadline: line = process.stdout.readline()` — `readline()` on a live, silent child blocks indefinitely; the deadline is only re-checked after it returns. No pytest-timeout exists anywhere in the tree.
  Expected: a real backend that wedges before its handshake (the exact failure this test guards) hangs the whole suite — and preflight — rather than failing at 30 s. A dead child returns EOF immediately, so only the wedge case is exposed.
  How found: read whole; judged against the subprocess census.
  Suggested disposition: candidate.
- [P15J-06] S5 | backend/tests/test_eval_verification.py:262@56147ff | safety-critical: no
  Claim: one `-> object` annotation forces 11 mypy suppressions.
  Seen: helper `a_card()` is annotated `-> object`, so every attribute access on a card carries `# type: ignore[attr-defined]` — 11 of the file's 11 attr-defined ignores, the largest suppression cluster in the suite.
  Expected: annotating the real card type deletes all 11 and restores mypy's coverage of those assertions (preflight's mypy gate covers tests).
  How found: census C2 (`type: ignore` per file) + read whole.
  Suggested disposition: candidate.
- [P15J-07] S5 | backend/tests/test_eval_task.py:173@56147ff | safety-critical: no
  Claim: the suite's only unpinned-encoding file write is locale-dependent.
  Seen: `(tmp_path / name).write_text(dump_task(EvalTask.model_validate(MINIMAL)))` — no `encoding=`.
  Expected: cp1252 bytes on Windows, UTF-8 on CI's ubuntu leg; a non-ASCII character entering `dump_task` output diverges the two or raises `UnicodeEncodeError` on one platform only. Every other file-API call site in 79 files pins its encoding (census below).
  How found: census C5, corrected AST pass plus `\.open(` sweep.
  Suggested disposition: candidate.
- [P15J-08] S5 | backend/tests/test_envelope_freeze.py:425@56147ff | safety-critical: no
  Claim: six sites mutate `os.environ` directly instead of `monkeypatch.setenv`.
  Seen: `os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"` ... `finally: os.environ.pop("AUTOMATIONAI_IPC_TOKEN", None)` at lines 425, 440, 832, 861, 1332, 1835 — the same tests use `monkeypatch` for `AUTOMATIONAI_DATA_DIR` in the same body.
  Expected: the unconditional `pop` deletes a token that was set in the operator's shell for the remainder of the suite; `monkeypatch.setenv` restores the prior value. Order-dependent, currently harmless (401-expecting tests would fail loudly either way).
  How found: read whole.
  Suggested disposition: candidate.
- [P15J-09] S5 | backend/tests/test_engine_run.py:856@56147ff | safety-critical: no
  Claim: DEF-60's suspected mechanism has a concrete structural basis the register lists only as hypothesis.
  Seen: `pinned_engine_root` is `scope="module"` — one shared `NuSMV.exe` copy; earlier `@windows_engine` tests execute that copy as a child process, and `test_the_engine_resolves_only_through_the_pinned_digest` (line 893-899) rewrites the same bytes in place.
  Expected: the register's candidate fix (per-test temp copy) removes exactly this sharing; the module scope is the reason one test's image lock can reach another test's write. Suspected duplicate: known-items intake DEF-60 / P15F-14 — logged per the dedupe rule with the mechanism named.
  How found: census C5 (subprocess) + targeted read of the fixture and test.
  Suggested disposition: DEF-60 (fold into its existing row at P15-M).
- [P15J-10] S5 | backend/tests/test_engine_run.py:84@56147ff | safety-critical: no
  Claim: a missing vendored engine is indistinguishable from a non-Windows platform.
  Seen: `windows_engine = pytest.mark.skipif(sys.platform != "win32" or not VENDORED_ENGINE.is_file(), ...)` — the same guard in test_verify_route.py:695; 10 tests gated across the two files.
  Expected: on windows-latest with a broken checkout (LFS miss, path issue), the 10 deepest engine pins skip silently instead of failing. The engine is tracked and present today (`git ls-files vendor/nusmv/NuSMV.exe` exit 0), so this is a guard-shape smell, not a live skip.
  How found: census C2; `@windows_engine` use-count census.
  Suggested disposition: record-only.

### Census record

Every command run from the repo root under Git Bash; exit codes captured immediately
after each invocation. A zero-match grep with exit 1 is a passing absence. Two censuses
hit traps and were re-run rather than explained away; both runs are recorded.

C1 — silent-skip / async marks:
- `grep -rn --include='*.py' -e 'async def test_' backend/tests` → 131 hits, exit 0
- `grep -rn --include='*.py' -e 'pytest\.mark\.anyio' backend/tests` → 77 hits, exit 0
- `grep -rn --include='*.py' -e 'pytest\.mark\.asyncio' backend/tests` → 0 hits, exit 1 — passing absence; the anyio trap is not present
- `grep -rn --include='*.py' -e 'pytestmark' backend/tests` → 7 hits (7 module-level `= pytest.mark.anyio`), exit 0
- AST attachment census (scratchpad `census.py marks`, ast-walk of decorators, class marks, module pytestmark over all 79 files): 131 async test functions, **0 unmarked**, exit 1 — passing absence. Grep-count equality per file is not attachment proof; the AST pass is what settles it.

C2 — weakeners (whole tree, one `-e` per invocation, hits dated by `git log -1` on each file, dates 2026-08-03 .. 2026-08-28):
- `pytest\.mark\.skip` → 6, exit 0 — all six are `skipif` with documented platform/capability predicates (DPAPI×2, .NET-regex cross-check×1, Windows-unlink×1, sqlite-vec probe×1 via VECTOR_CAPABLE, engine×2 definitions); judged recorded-and-legitimate; the engine pair is P15J-10
- `pytest\.mark\.xfail` → 0, exit 1; `pytest\.skip(` → 0, exit 1; `pytest\.xfail(` → 0, exit 1; `importorskip` → 0, exit 1 — four passing absences
- `noqa` → 4, exit 0 — three `F401` on import-is-the-assertion lines (test_st_parser.py:584-586), one `ANN001` on a stub signature (test_repair.py:1432); legitimate
- `type: ignore` → 25, exit 0 — deliberate wrong-type probes and dynamic-attr reads; the 11-site cluster is P15J-06
- `suppress(` → 1, exit 0 (judged at P15J-02); `except AssertionError` → 0, exit 1; `except Exception` → 3, exit 0 (two docstrings, one capability probe)

C3 — assertion density (AST: zero `assert`, no `raise`, no pytest.raises/warns/fail, no assert*-named helper call, over all test functions):
- `census.py density` → 1431 test functions, 5 zero-assert, exit 0. All five read: each is a `jsonschema.validate(...)` raise-on-failure pin against a committed contract file (test_context_preview_route.py:113, test_context_text_route.py:195, test_envelope_freeze.py:489, test_findings_route.py:116, test_repair_trace_route.py:552). Judged legitimate; zero real findings.

C4 — mock-versus-seam:
- `grep -rln --include='*.py' -e 'unittest\.mock' backend/tests` → 0 files, exit 1 — **false empty**: the import form is `from unittest import mock`. Re-run: `grep -rln --include='*.py' -e 'from unittest import mock' backend/tests` → 1 file (test_repair.py), exit 0. Both runs recorded per the census discipline.
- `MagicMock` → 1 file, exit 0 (test_repair.py:1923-1935, the call-site spy at P15J-02); `monkeypatch` → 40 of 79 files, exit 0
- Sampled judgment (heaviest users read): test_verify_route.py (74 hits) patches the provider seam only — parser, store, executor, apply bridge all real; test_repair.py drives the real apply gate per its E10; test_llm_provider.py fakes at the two documented seams (httpx.MockTransport, injected runner). No file found whose tests never construct the real object they claim to test. Zero S4 entries from this census.

C5 — platform traps (DEF-60 family):
- `%TEMP%` → 0, exit 1; `environ\[.TE?MP.\]` → 0, exit 1 — two passing absences (an earlier bare-`TEMP` grep returned 53 hits, exit 0, all `MAX_ATTEMPTS`/`TEMPLATE` overmatches; re-run with the precise patterns above)
- Unpinned encodings, first AST pass → 35 sites, exit 0 — **34 were false positives**: the matcher counted attribute calls named `open`, and every one is `GraphStore.open()`, not a file API. Corrected pass (builtin `open` only) → **1 site**, exit 0 (P15J-07). Residual `\.open(` sweep → 4 non-store hits, exit 0: two are `SURVEY_TSV.open(encoding="utf-8", ...)` (pinned), two are graph-store opens. Both AST runs recorded.
- `subprocess` → 11 files, exit 0. Read: test_verify_bundle_readiness.py (whole — bound-not-listening reproduction, loud-failure pin; clean), test_bootstrap_port.py (whole — P15J-05), test_engine_run.py (targeted — P15J-09/P15J-10; the spawn itself is AST-pinned to `create_subprocess_exec`, never shell). No execute-then-rewrite shape outside the known DEF-60 site.

### Coverage

Censuses: all five the brief names ran, each with command and exit code above; two
were re-run after hitting recorded traps (C4 import form, C5 attr-call false
positives) and both runs are kept. Sampled fully (read whole): the three giants —
test_smv_translation.py (2183), test_repair.py (2022), test_envelope_freeze.py
(1860) — plus graph/test_store.py, test_llm_provider.py, test_eval_verification.py,
test_ui_skeleton.py, test_verify_bundle_readiness.py, test_bootstrap_port.py.
Sampled targeted: test_engine_run.py (fixtures + DEF-60 site + spawn pin),
test_verify_route.py (header, fixtures, seam judgment). Eleven files across the
era's phases (W5 through P14-F2). NOT read: the remaining 68 files beyond their
census hits — every census above covered all 79 files; the sampling depth is the
reading, not the counting. Suite-level facts confirmed in passing: 1431 test
functions; CI runs the suite on both ubuntu-latest and windows-latest, so the 15
conditionally-gated tests do run in CI's Windows leg.

Verdict on the brief's question — what is 1683 passing tests worth: the suite is
unusually honest. Zero silent skips today, zero xfails, zero skipped-test debt,
five zero-assert tests all legitimate raise-on-failure pins, one mock-heavy file
justified at its seam, and the deepest files pin behavior against records rather
than implementation strings. The residue is ten findings: two S4 pins that pin
nothing (both in test_repair.py's meta-tests about its own discipline), and eight
S5 hardening/hygiene items of which two fold into known intake rows.

## P15-K — records vs reality, Phase 12-13

Scope commit `56147ff`. F1 re-derived: `ls docs/decisions | grep -c` over the range
answers exactly **27** (exit 0); F2: 0080 is 268 lines and 0095 is 172 (exit 0); F3:
`CHANGELOG.md` is 1480 lines with exactly one `## [2.0.0]` heading (exit 0). All 27
records read whole, in order, plus the `[2.0.0]` entry as the 28th document; every
load-bearing machine-claim re-derived with a command against the working tree (verified
identical to `56147ff` for both files findings cite: `git diff --stat 56147ff..HEAD`
over them is empty). Two findings; the rest of the range CONFIRMED, line by line below.

- [P15K-01] S3 | docs/decisions/0085-continuous-operation-the-drain-the-context-reset-and-in-session-scheduling.md:309@56147ff | safety-critical: no
  Claim: `0085`'s binding precondition on the `ping` tier was never discharged, and `ping` blocks have run anyway.
  Seen: 0085:309-317 — "the three owed items are made binding instead... **the first brief that confers `ping` must discharge all three in its own exit criteria**: the `/clear`-from-phone drill (decision 2), the scheduled-resume measurement (decision 5), and the halt-notification confirmation (decision 6). A brief conferring `ping` without them is non-conforming... enforced by reading, not by `brief_check.py`."
  Expected: only the `/clear` drill was ever discharged (record `0086`, by record rather than by brief). `grep -rln 'halt-notification\|halt notification'` and `'scheduled-resume\|scheduled resume'` over docs/plans/v2/, docs/decisions/ and docs/verification/ hit **0085 only**; the first ping-conferring brief, docs/plans/v2/P13-I.md, carries neither in its exit criteria (its evidence :751 shows the close ping *sent*, never a desk-locked *arrival* confirmed); D5's scheduled-resume measurement is marked UNPROVEN in 0085 itself and has never been taken. Ping has since governed P13-I, P13-J, P13-P and all twelve P15 review blocks — with D6's own named hazard ("a ping tier whose halts are silently suppressed... looks like it is working") still live and unmeasured.
  How found: read whole; the two greps above (hits in 0085 only); read of P13-I.md front-matter and exit criteria; read of ev:v2-p13i-network-exchange.txt:751.
  Suggested disposition: candidate (run the two owed measurements before the next unattended drain, or take a record narrowing 0085's consequence to what practice became).
- [P15K-02] S3 | .claude/skills/run-block/SKILL.md:87@56147ff | safety-critical: no
  Claim: the session procedure's mode note has been false since `0095`.
  Seen: SKILL.md:87 — the §3 historical note reads "...expect `PUSH` now.", wording introduced when `0050` resumed pushes (2026-08-17).
  Expected: `0095` returned the repository to LOCAL-ONLY on 2026-08-24 and docs/verification/GITHUB_PAUSED.md carries `Mode: LOCAL-ONLY` as a durable, decided state; roughly fifteen closes since have run LOCAL-ONLY while the procedure says to expect PUSH. Mitigated — close-block's gate 0 reads the marker and every brief since carries the 0095 citation — but a rule file updated at the resume and not at the re-pause is the DEF-24 wording-carried-false family, in the one file every session reads.
  How found: read of SKILL.md §3 against `head -3 docs/verification/GITHUB_PAUSED.md`; grep -n 'expect .PUSH. now' = line 87.
  Suggested disposition: fix-now at 15R (one clause; the file is `0020`-governed, not frozen).

### Record-by-record ledger

One line per record; CONFIRMED means every checked machine-claim held or its
supersession is recorded in daylight by a later record. Commands ran from the repo
root; a zero-match grep with exit 1 is a passing absence.

- `0080` — CONFIRMED. run-block §1.2/§3/§8 carry the amendments citing 0080 (read); CLAUDE.md's routing pointer names §11.2 and 0080 D5 side by side (read); docs/plans/v2/P12-A.md exists (ls exit 0); scripts/tools/ holds brief_check.py + precheck.py and scripts/tests/ holds close-block.tests.ps1 (D2); P12-A/B/C rows done; L3 registered as a candidate (grep = 1). Not tree-derivable: D4's user-scope Remote Control settings — machine-local, settled at P12-C per its row; partial, labelled.
- `0081` — CONFIRMED. pagerank.py still 15 lines / 0 defs (grep -c 'def ' exit 1 — "PageRank lands at 5.0.0" holds); network_exchange.py now 885 lines — the record's own schedule ("2.0.0 builds it, P13-I") discharged; CHANGELOG.md:5 declares SemVer; contracts carry `unverifiable` (VerificationReport), `proof_results` (TraceabilityMatrix), Requirement.kind enum [functional, safety, timing] (:23); all four non-ST parsers still 42-line stubs; abstracted-corpus candidate registered (grep = 5). D4's API no-move re-verified under 0106.
- `0082` — CONFIRMED. `git ls-remote --tags origin`: `v1.0.0^{}` = ec19e478... and `v1.0-slice^{}` = bdb4df72..., byte-identical to D6; the standing-obligations bullet records the discharge and keeps the never-re-point-at-`20a2ad2` prohibition. D6's two remaining P11-A obligations later discharged by P10-B under 0098 in daylight. D1-D4/D5's CLI and app-installation measurements are machine-local; P12-C settled them; partial, labelled.
- `0083` — CONFIRMED. D4's reconciliation real: P12-C.md:17 carries this record's path in write_set annotated "added in flight"; no record in 0084-0106 moved the mode off acceptEdits (checked while reading the range). D1/D5's flag and device-override semantics machine-local; partial, labelled.
- `0084` — CONFIRMED. `gh pr list --state all` returns exactly one PR, CLOSED 2026-07-28 (D2 control 3's premise holds today); P12-C's brief cites 0084 (grep = 3) and its evidence cites it (grep -l exit 0) — the "has to be found" consequence discharged. The access-check behaviour itself is a product surface; partial, labelled.
- `0085` — finding P15K-01 above; every other checked claim CONFIRMED (CLAUDE.md's one-block-one-context wording; §2 duplicate deleted; §8 names PushNotification citing D6; P13-A.md carries `## Carried in from P12-C`, grep = 1; D3's rule observed in later practice — P13-B routed durable facts to 0090 when P13-C.md did not exist).
- `0086` — CONFIRMED. Discharges 0085 D2's owed drill (the one of the three that WAS discharged); CLAUDE.md's hooks section carries the claude-mem extension; the two memory entries exist (MEMORY.md index). The drill's session-ids/byte-counts are one-moment measurements; partial, labelled.
- `0087` — CONFIRMED. openapi.json parse: exactly two /verify paths, methods [post] and [get] — D1's pin held through 3.0.0; VerifyRequest still one property `generation_job_id`, required, additionalProperties false (D2); `info.version` = `API_VERSION` = 1.0.0 (version.py:8) with both named pins in test_envelope_freeze.py (grep -c = 2, D4); both refusal codes in app.js ERROR_HELP (:454/:457, D3); VerificationReport still in DORMANT_SCHEMA_FILES (:97-103) with the comment evolved to cite 0101 D3. D5's execution plan superseded by 0088/0089 in daylight; the adjudication untouched.
- `0088` — CONFIRMED. The P9-G3 standing obligation live in PROGRESS.md (grep = 1); BackendIntegrationTests.cs:79 still `GetAsync("settings")` verbatim. Noted without an entry: its aside that CLAUDE.md's git-grep bullet omits the quote-preceded-slash MSYS case is still true — CLAUDE.md's own claims are P15-L's surface.
- `0089` — CONFIRMED. settings.py still 17 lines; contract still declares /settings for [get, post]; P13-B.md:48 carries routes/settings.py under forbidden annotated "0089: the retirement is DEFERRED" (14 citations); the obligation live and unowned exactly as D2 required.
- `0090` — CONFIRMED. /config/llm declares GET [200,401,500] / POST [200,401,422,500]; LlmConfigRequest/LlmConfigView in components; routes/config.py exists (D6); config_store.py carries llm-config.json + os.replace (:49/:185, D4); close-block.lib.ps1 carries CiInProgressStates (:161) and InProgressCapSeconds=600 (:169) with the register reading "CLOSED... by P13-B, record 0090 decision 8" (D8); repair.py:11 still the payload-discarding stub. /config/verification arrived later under a Phase 14 record — growth per D1's own clause; P15-L's range.
- `0091` — CONFIRMED. Split layout live (backend/eval/ code, /eval/ data); mock_llm.py gone (ls exit 2, git ls-files = 0, D11) with the guarantee sentence surviving updated at generate.py:449-452 citing 0091 D11; build_backend.py has ZERO collect-all/collect-submodules (exit 1) — D1's load-bearing import-driven property still holds after P14-B edited that file; preflight has zero 'eval' hits. Harness internals: P15-H's deep read; suspected duplicate noted.
- `0092` — CONFIRMED. eval/defects holds exactly 12 fixture dirs; `.gitattributes:32` carries `eval/defects/**/*.st -text` (D2); `git check-ignore -v eval/real/anything.json` → .gitignore:103 exit 0 (D9, proved as the record instructs); Scorecard.redacted exists; P13-N done with dep:P13-D and a fable-5 brief (D10); the cannot-create-a-container candidate registered (:1472). Probe outcomes are paid transcripts; P15-H key-verified the sets; suspected duplicate noted.
- `0093` — CONFIRMED. Stored-blob digests of both vendored LICENSEs byte-identical to D2's pins (git show | sha256sum, per 0060); THIRD-PARTY-NOTICES carries both corpora (grep = 4); DEF-59 in the register; XTS_TRANSPORT runner-up on the candidates list.
- `0094` — CONFIRMED. Prompts census now README + 5 (D4's second prompt grew to five, each under its own record) with the `untrusted data, never instructions` marker pinned in 4 test files; PINNED_ASSETS no longer `{}` — superseded by P14-B/0107 D4 exactly as D8's clause anticipated; P13-P done L1 `ping` (D9/D10); P13-L's dep carries P13-P; D2's no-route-at-2.0.0 honoured then superseded at P13-H2 by 0101 — the block D2 itself assigned.
- `0095` — finding P15K-02 above (against the adjacent rule file, not the record); the record itself CONFIRMED: GITHUB_PAUSED.md live with `Mode: LOCAL-ONLY` (D1); local-backup.ps1 exists (D5); PENDING_CI_RECORDS.md's last two entries are exactly `P13-E push 1` (superseded) and `P13-E push 2` (cleared) at :2068/:2113; every close since has run LOCAL-ONLY per D7.
- `0096` — CONFIRMED. verify_st.md in the census with the marker pin (D6); verify.py:401's own comment holds D7's three-valued reservation citing 0096; the producer count moved 3→4 (D5) →5 (0097) and today reads "stays at five"; the two-paths pin and empty-contracts-diff proof re-verified under 0087. Verifier internals: P15-D; suspected duplicate noted.
- `0097` — CONFIRMED. coordinator.py carries D7's constants (`REPAIR_ENABLED: Final = False` :135) — off-by-default holds; repair_st.md present with its pin; D3's non-vacuity floor moved >=3→>=4→`>= 5` today (test_requirements.py:296) in daylight; D6's page-ceiling arithmetic superseded at P14-I with the supersession recorded (0115 D2) and app.js:120-138 documenting POLL_MAX_ATTEMPTS as no longer gating a running job; /repair still the discard stub. Loop internals: P15-D.
- `0098` — CONFIRMED. docs/deployment/OVERVIEW.md exists (D3; content outside review scope per the operator's carve-out); build_deployment_package.py's `--installer-ref` required with the does-not-resolve refusal (:27/:30/:198, D2); P10-B done discharging the two P11-A obligations in-bullet; the 0078-residual exclude block still at .git/info/exclude:28-32 with its candidate registered.
- `0099` — CONFIRMED. testdata/multiplc/ exists with both controller projects (D5); project_walk.py:40 imports FileScan + build_network_edges (D2's wiring — the module has a product caller); outline §5 row 7 supersedes "unreachable in the slice" by name (:337), the only remaining hit (:333) being criterion 3's, which stands until 5.0.0. D9's blueprint-window closed as designed.
- `0100` — CONFIRMED. The drill (backend/tests/graph/test_criterion_7.py — the record's bare filename resolves there) pins five rows (:682), three unordered pairs (:451), and `MAIN_Cell.TcPOU` by value (grep = 6, D2's rule); the no-new-edges blast-radius test present; the FILE-node coordinate candidate registered. Suspected duplicate: P15-A located the same finding; P15-M merges.
- `0101` — CONFIRMED. openapi.json parse: /requirements/extract POST [202,401,422,500], GET /requirements [200,401,404,500], POST /requirements [200,401,422,500] — D3's three operations exactly; RequirementSet + RequirementsExtractRequest present, RequirementSet $refs the previously-unreferenced Requirement.schema.json; /requirements/formalize is 3.0.0's (P15-L); P13-H2 done L2 (D6). Approval semantics: P15-D.
- `0102` — CONFIRMED as amended by 0103. /generate/{job_id}/repair declared (the family's fifth member, D2); RepairTrace in components; read_trace's first product caller at generate.py:1002. A reader of 0102 alone is wrong twice, exactly as 0103 warns.
- `0103` — CONFIRMED. `AUTO_CHECK_STORAGE_KEY = "automationai.auto-check"` at app.js:236 with rememberAutoCheck :691 (D2's localStorage pair, exact); ERR_REPAIR_TRACE_NOT_FOUND in generate.py (grep = 4, D3); P13-H3 done dep:P13-H2 (D4's reassignment closed); P13-L's dep does NOT carry P13-H3, exactly as D4 declined, while P13-M's does (0106 D7, in daylight).
- `0104` — CONFIRMED. `mark_loop_started(job_id) -> Path` at repair/store.py:85 — the exact identifier D7 fixed — called from generate.py (grep = 4); ERR_REPAIR_TRACE_INCOMPLETE + ERR_REPAIR_TRACE_UNREADABLE both in ERROR_HELP (D2's refusals reachable); the producer count did not move.
- `0105` — CONFIRMED. `--max-iterations` on the eval CLI (__main__.py:1130, D4); the four measurement cards exist (loop-off/-on × fixtures/tasks, D2); eval/task-requirements/ sibling exists (D5); D1's correction of 0097 D6a governs where they disagree, as stated. Arm integrity: P15-H; suspected duplicate noted.
- `0106` — CONFIRMED against today's tree. The three declarations now read `3.0.0` — moved by P14-K in this record's own repeated shape; `API_VERSION` still `1.0.0` through the 3.0.0 cut; `v2.0.0` exists locally at `d235f82` whose tree reads `P13-M | done` (D4/D5's placement), and neither v2.0.0 nor v3.0.0 is on the remote — the push obligations open with D4's exact `--follow-tags` command (PROGRESS.md:681/:714); test_incremental.py's stub-parser `1.0.0` strings intact (grep = 13 — D3's must-not-move survived both sweeps); D5's prospective PUSH-mode settlement recorded in the standing-obligations bullet.
- `CHANGELOG.md [2.0.0]` (28th document) — CONFIRMED. The fixture-arm table re-tallied from the committed cards: loop-on final = 23 passed / 1 failed / 8 unknown with `modbus-tx-counter-rollover` the surviving failure, loop-on iteration-0 = 19/5/8 — the entry's "19 → 23, 5 → 1, 8 → 8" is the within-run controlled comparison, and its divergence from the loop-off card's 17/5/10 is exactly the entry's own finding 1 (two unknowns moved between independent live calls; failures stable), stated on its face; API no-move, local tag + owed push, stale-dist labelling, criterion-3 deferral and the read-not-regexed DEF-20-open census all verified against the tree and register this session.

### Coverage

All 27 records read whole (8,057 lines) plus the 132-line `[2.0.0]` entry; none skipped,
none read partially. Re-derivation: every record's tree-checkable machine-claims were
re-run (commands and exit codes inline above); the four records whose central content is
machine- or session-local measurement (0082, 0083, 0084, 0086 — CLI surfaces, app
installation state, drill session ids) are partially re-derivable by construction, and
each line above labels exactly what could not be re-checked from the tree. Suspected
duplicates with code-side blocks are marked on 0091/0092/0096/0097/0100/0101/0105
(P15-A/D/G/H surfaces); P15-M merges. Sub-budget: the session stayed inside its cap
with no truncation — nothing got the read-only-or-nothing treatment the brief's PARTIAL
clause anticipates.

## P15-L — records vs reality, Phase 14, cuts, board

Scope commit `56147ff`; session ran at `0495f7d`, and every file a finding cites was
verified byte-identical to `56147ff` (`git diff --stat 56147ff..HEAD` over the cited set
is empty) with two named exceptions: `PROGRESS.md`, whose only movement is P15 row
ticks — its lines are cited at `0495f7d` — and record `0121`, which post-dates the
scope commit (added 2026-08-28 by the Phase 15 registration itself) and is cited as it
stands at `0495f7d`. F1 re-derived: exactly **14** records carry 0107–0120 (exit 0). F2:
0119 is 253 lines, 0120 is 360 (exit 0). F3: `CHANGELOG.md` carries exactly one
`## [3.0.0]` heading (exit 0) and the three top-level docs measure 1480/198/122. F4:
`grep -c '1316\|861' CLAUDE.md` = 1 (exit 0) and the tree measures `store.py` **1537**,
`st_parser.py` **986** — the pre-confirmed drift, logged as P15L-05 below. All 14
records read whole, in order; the `[3.0.0]` entry as the 15th document and the empty
`[Unreleased]` as the 16th; README, ROADMAP, getting-started and CLAUDE.md read whole;
the board's standing-obligations and candidates sections read whole by section. Ten
findings; the rest CONFIRMED line by line below.

- [P15L-01] S2 | backend/app/verification/engine_binary.py:9@56147ff | safety-critical: no
  Claim: the module docstring's spawn-site census has been false since `P14-F` and was never updated.
  Seen: :8-9 — "`backend/app/llm/provider.py`'s `_run_cli` is the only place the backend starts a child process".
  Expected: `create_subprocess_exec` is called at `engine.py:621` since `P14-F` (`c9e5003`-era; measured this session: exactly two spawn files, `provider.py:379` and `engine.py:621`). `0109` decision 1 named this exact sentence as the one `P14-F` "makes false"; `P14-F` shipped the second site and left the sentence standing. The module's resolve-only promise about *itself* is still true; the census about the *backend* is not.
  How found: read of 0109 D1 against `grep -rn create_subprocess backend/app/ --include=*.py` (2 files) and a read of the docstring.
  Suggested disposition: fix-now at 15R (one clause; the file is not frozen). Possible overlap with P15-F's read of the same module — no P15-F finding covers it (checked); log-anyway rule applied.
- [P15L-02] S3 | docs/decisions/0114-the-review-screen-the-property-on-the-list-the-whole-run-folded-away-and-the-fifth-journey.md:396@56147ff | safety-critical: no
  Claim: `0114` decision 7's spawn-site count was false at its own base commit.
  Seen: :396 — "It **starts no process**: `create_subprocess` still appears in exactly one file under `backend/app/`."
  Expected: `git grep -l create_subprocess 9b3b1d6 -- backend/app/` returns **two** files (provider.py, engine.py) — `P14-F` had landed the second site before 0114's base. The word "still" carried `0109`'s count forward un-re-derived, in the very record whose D7 warns "an omission makes no claim and a re-derive cannot catch one". The conclusion the sentence serves (P14-H itself starts no process) is unaffected.
  How found: grep at the record's own named base commit; exit 0, two paths.
  Suggested disposition: record-only (0114 is frozen; the correction lives here, on 0118/0119's precedent).
- [P15L-03] S3 | README.md:68@56147ff | safety-critical: no
  Claim: the README still cites `DEF-38`'s two migration seams as unbuilt, nine days after the register closed them.
  Seen: :68 — "note `DEF-38`: two of that path's fifteen seams are documented but **not built**".
  Expected: `DEF-38`'s register entry ends "**Closure (2026-08-20, `P9-A`):** both seams built in `backend/app/external_assets.py`… Status: **closed**"; `resolve_external_binary` gained its first real caller at `P14-B` and the blueprint's §17 seam rows were trued at `P9-A`/`P14-K`. The line was last edited at `P4-C2` (2026-08-17, `d1b51e7`) — before the closure — and survived both release cuts' sweeps because it carries no version string.
  How found: `git log -L 68,68:README.md`; read of the DEF-38 entry whole.
  Suggested disposition: fix-now at 15R (README is writable; one clause). Extends the live `P13-M` candidate "product-facing documents still describe v1.0".
- [P15L-04] S3 | README.md:186@56147ff | safety-critical: no
  Claim: the repository-layout table calls the installer "not exercised by v1.0", which Phase 6 falsified.
  Seen: :186 — "`installer/` | INNO Setup packaging and manifest tooling — not exercised by v1.0".
  Expected: `P6-A`…`P6-F` built and installed the package inside v1.0 (decision `0055`); README:72 in the same file says "The installer itself is **built, not published**… Phase 6 ships a real Inno Setup package" — the two rows contradict each other. Drills at `P7`, `P13-L` and `P14-J` executed the installed product. Line last edited `P4-C2` (`d1b51e7`), pre-Phase-6.
  How found: `git log -L 186,186:README.md`; internal cross-read of :72 against :186.
  Suggested disposition: fix-now at 15R (one cell).
- [P15L-05] S3 | CLAUDE.md:410@56147ff | safety-critical: no
  Claim: F4 pre-confirmed — the context-economy section's line counts are stale.
  Seen: :410 — "`store.py` is 1316 lines, `st_parser.py` 861."
  Expected: the tree at `56147ff` measures **1537** and **986** (`wc -l`, this session). The numbers exist to argue "grep first, don't read whole" — the argument is *stronger* at the true sizes, so only the numerals are wrong.
  How found: F4's rederive plus `wc -l` on both files.
  Suggested disposition: fix-now at 15R (two numerals).
- [P15L-06] S5 | CLAUDE.md:49@56147ff | safety-critical: no
  Claim: two more present-tense numerics in CLAUDE.md drifted the same way as P15L-05.
  Seen: :49 — "They are 354, 304 and 546 lines" (V2.5 / V2.4 / outline); :125 — "87 of the 101 files under `docs/verification/evidence/`".
  Expected: the machine measures **356 / 304 / 585** (V2.5 grew by `P14-K`'s annotations, the outline by DEF-59/DEF-60-era entries), and `docs/verification/evidence/` holds **185** files — the 87-of-101 is `0060`'s frozen measurement presented undated. Same defect class as P15L-05, lower stakes.
  How found: `wc -l` over the three documents; `ls | wc -l` over evidence/.
  Suggested disposition: fix-now at 15R alongside P15L-05 (three numerals plus one "as of `0060`" qualifier).
- [P15L-07] S3 | PROGRESS.md:789@0495f7d | safety-critical: no
  Claim: the candidates section carries at least five discharged-but-still-listed bullets, each stamped LIVE (or DEFERRED with a spent deferral) by an audit that predates its discharge.
  Seen: (a) the 422-envelope pydantic-URL bullet, stamp "[LIVE — P9-F 2026-08-20 … nothing strips pydantic's `url` key]"; (b) the dummy-job-bypass bullet, stamp "[LIVE — P9-F … still submits through JobStore directly … bare `asyncio.create_task`]"; (c) the nothing-reads-`ingest_warnings` bullet, stamp "[LIVE — P9-F]"; (d) the criterion-3 bullet, stamp "[DEFERRED-BY-RECORD — 0074 D5, owner **P9-I**]" with no outcome line; (e) the v2.0.0-review bullet, stamp "[LIVE — 2026-08-27]".
  Expected: (a) and (b) were both discharged at `P9-G3` (`e5094d4`, 2026-08-21 — "make /jobs/dummy real and strip the 422's unopenable link"): `errors.py:119` now wraps the encoder in `_without_documentation_urls`, and `routes/jobs.py`'s own header says the dummy route "is submitted through the same [executor path]" with no bare task. (c) was discharged by `P9-G2`/`P9-G3`: `GET /ingest/{project}/findings` is declared in the contract, served by `routes/findings.py:125`, and rendered by the page into `#ingest-findings` (`app.js:1177-1183`) — this also flips the neighbouring malformed-XML bullet's "latent rather than live-to-a-user" premise: the wrong-cause wording now *does* reach a user. (d) criterion 3 was dispositioned by `0077` D2 / `0081` D2 (re-add at 5.0.0; ROADMAP row carries it) — the deferral's named owner completed 2026-08-21 and nobody wrote the outcome. (e) the review was registered as **Phase 15** by `0121` (twelve rows, Fable-only, ~120k sections — the bullet's own execution constraint, adopted verbatim), eleven of them closed as of this session; the bullet still reads as an unowned candidate.
  How found: candidates section read whole (every bullet, every stamp); each stale stamp re-derived against the machine — commands in the audit table below.
  Suggested disposition: P15-M retires (a)–(c) and (e) with the block-id-and-SHA proofs above and writes (d)'s outcome line; the fix wave owns the edit (this block may not reword board prose in-line per its own halt conditions).
- [P15L-08] S5 | backend/tests/test_ui_workspace.py:165@56147ff | safety-critical: no
  Claim: `0116` decision 4's two stale docstrings are still stale, and D4 is absent from the known-items intake.
  Seen: `test_the_polling_loop_declares_a_give_up_condition` (:165) and `test_the_page_waits_out_the_servers_own_worst_case` (:181) still read as though the attempt count were the live give-up condition; `pollJob` stopped reading it at `P14-I`.
  Expected: 0116 D4 left them "named here so the next block that owns that file corrects it"; no block has, and the intake list (`0121` D5) names 0116 D3/D6/D7/D8 but not D4 — an intake omission this line closes.
  How found: read of both docstrings against 0116 D4; read of the intake section.
  Suggested disposition: candidate (docstring reword travels with whichever 15R row owns that file); P15-M adds D4 to the intake.
- [P15L-09] S5 | .claude/skills/run-block/SKILL.md:22@56147ff | safety-critical: no
  Claim: three more `0019`-era clauses in the session procedure were updated at `0050` and not re-updated at `0095`, the same disease as P15K-02's line 87.
  Seen: :22 "RC-1…RC-4 … live again since `0050`" (under `0095` every LOCAL-ONLY close records a stated deviation from RC-2/RC-3/RC-4, so "live" is at best half-true); :97 "Under `0019` the count only grows" and :132 "under `0019` nothing pushes" (both true again today, but under `0095`, which neither line names).
  Expected: one sweep of the file at 15R fixes all four lines at once; P15K-02's fix-now disposition should widen to the file rather than the line.
  How found: `grep -n 0019` over the file; each hit read against `GITHUB_PAUSED.md`'s regime.
  Suggested disposition: fix-now at 15R with P15K-02 — suspected duplicate/extension, P15-M merges.
- [P15L-10] S5 | docs/verification/PENDING_CI_RECORDS.md:14@56147ff | safety-critical: no
  Claim: the ledger's governance header still instructs retired Plan-mode behaviour and predates the `0095` regime.
  Seen: :14-25 — "the next Plan-mode session must name a block for it in its blueprint", "Plan mode ingests this file as part of state ingestion".
  Expected: the Plan/Act model was retired by `0020` (CLAUDE.md: a document assuming a mode switch is describing a period that ended), and under `0095` no entries are appended at all — the header describes neither regime the file has lived under since. Historical governance prose reading as live instruction is the DEF-24 wording family at its mildest.
  How found: read of the header against `0020` and `0095`.
  Suggested disposition: record-only or one annotation line at 15R; the entries themselves are consistent (see the unpushed-state check below).

### Record-by-record ledger

One line per record; CONFIRMED means every checked machine-claim held or its
supersession is recorded in daylight by a later record. Commands ran from the repo
root; a zero-match grep with exit 1 is a passing absence.

- `0107` — CONFIRMED. Phase 14 board rows exist, twelve after 0109's addition, all done; ROADMAP's 3.0.0 row carries "twelve rows — eleven at `0107` plus `P14-F2`" and the pointer to 0107, three "Gate record owed" entries remain (4/5/6.0.0); `PINNED_ASSETS` carries its NuSMV entry (external_assets.py:82, grep NuSMV = 3) and `vendor/nusmv/NuSMV.exe` is on disk (D4); `Requirement.kind` admits `timing` and `unverifiable` was reserved-then-redeemed exactly as D2/D3 scheduled; the v2.0.0-review candidate (D6) was later promoted by `0121` — see P15L-07(e). The 47-entry/8-no-Status register census is a dated measurement at `55824ad`; today's is 48/8 (D+DEF-60), growth in daylight. Workflow `wf_ea7f74e0-eb4`'s 36-started/36-failed is transcript-local; labelled, not re-derivable from the tree.
- `0108` — CONFIRMED as amended by `0115` D3 in daylight. `VerificationReport.schema.json` item carries optional `producer` (:52) and `counterexample` (:58), neither required, 6 `additionalProperties: false` sites in the file (D5's 3→6); the three counterexample models now live at `verification/models.py:187-215` — moved by `P14-I` (`c9e5003`) under 0115 D3 with the wire byte-identical, so D5's "in `routes/verify.py`" is superseded, not false; `API_VERSION` still `1.0.0` at version.py with `info.version` agreeing (D7, re-derived by openapi parse); the F8 token census cross-check reproduces (structural parse and grep census agree — contracts-wide the count has grown to 63 with the 3.0.0 additions, each opening recorded). D5's "as the engine received it" schema description later went false at `P14-G` — 0114 finding A / 0116 D8 / P15F-04's territory, marked there.
- `0109` — finding P15L-01 above (the record predicted the docstring would go false; the executing block never updated it); every other checked claim CONFIRMED. `P14-F2` row exists lane L2 dep:P14-F (D2); `VerdictStatus` still three-valued at models.py:46 against the four-valued wire literal at verify.py:244 (D5); `verification-config.json` named at config_store.py:69 (D4); NuSMV exit-code-is-not-the-verdict is honoured (parse-based verdicts, D6c); D7's human-supplied-property path proved out at P14-F/P14-I exactly as claimed.
- `0110` — CONFIRMED. `engine.py` `__all__` = D-1's five names plus `models_for_claims` with the pin test at test_engine_run.py:644 (D2); `DEFAULT_ENGINE_TIMEOUT_SECONDS` 600 / `DEFAULT_SCAN_TIME_MS` 10, now at smv.py:173/:213 (line drift only); D7's two call sites were substituted by `P14-F2` exactly as named — `resolve_verification_settings()` feeds `scan_time_ms` into `models_for_claims` and `verification_timeout_seconds` into `run_property` (verify.py:751-778); D3's silent `EngineOutputError → continue` arm still live and still a named candidate; the corpus-sweep obligation (D1/obligation 3) is in the intake and still standing.
- `0111` — CONFIRMED. `/config/verification` declared GET+POST beside `/config/llm` (openapi parse: exactly two config paths); contracts/schemas holds 33 files (30→32 at P14-F2 plus P14-G's request schema, each in daylight); the settings panel `#verification-settings` is served with its status/error pair outside the boxed-error lists exactly as D4 chose; neither default moved (D5).
- `0112` — CONFIRMED. The narrowed pin lives at test_ui_apply.py:197; `0043` D8's pinned sentence occurs in exactly one record (0043 itself); the two number boxes are section 5's only inputs, excised by panel id. The halt that produced this record is the system working — same shape as W5-F.
- `0113` — CONFIRMED. Five prompt ids on disk (formalize, generate_st, repair_st, requirements, verify_st — grep -h '^id:' sorted); census test renamed `test_the_product_now_has_five_agent_prompts` (test_verification.py:749); `smv_name_for` public at smv.py:130 with the surface test renamed to eleven names (test_smv_translation.py:320); `/requirements/formalize` POST declared; four `ERR_FORMALIZE_*` sentences in app.js; the error census D7 predicted lands at **59** today (test_ui_generate.py:226), the 55→59 growth being P14-G's four codes, in daylight.
- `0114` — finding P15L-02 above (D7's spawn-site count false at its own base); everything else CONFIRMED. `FORMALIZE_JOB` is the fifth journey (app.js:954); `#formalize-error` sits in all three CSS id lists (index.html:182/:192/:195 with the comment at :1160 saying so); `producerSentence` (:3118) and `renderCounterexample` (:3164) render the two new item properties; finding A's stored-text-vs-rewrite behaviour re-read in verify.py (`posed` built from stored `formal_property`, the model from `_resolve_property`) — holds.
- `0115` — CONFIRMED. `repair_st.md` at `version: 2` (the first prompt ever to move); `unverifiable_req_ids` on RepairIteration (repair/models.py:202) with the trace schema moved in the same change; D3's model move measured wire-identical (the schema inlines, `Counterexample` absent from openapi.json); the twelve repair transcripts were re-recorded at P14-J into `eval/repair-transcripts/` (12 files) with the prover-on arm split into `eval/repair-prover-on-transcripts/` under 0119 D5; both 0115 D11 candidates are on the board (re-attach-a-running-job; the silent-fallback bullet). The `:129` blueprint citation is off by one — corrected in daylight by `0120` D7 (the clause is at :130), so no new entry.
- `0116` — CONFIRMED; residue status re-derived for the intake. **D3 still live**: `GET /generate/{job_id}/repair` still declares no `response_model_exclude_none` (grep over routes/generate.py, zero hits). **D4 still live and intake-absent** — finding P15L-08. **D5** inherited and answered by 0117 D8 / 0118 D3 (the trap deliberately reopened with its bound stated). **D6 still live**: unmapped call-argument DEFINE, unowned. **D7 still live and worse**: the null context's no-op `checkpoint` at coordinator.py:293 with the gap documented in its own docstring; the prover-on window makes the uninterruptible stretch hours. **D8 still true**: the schema description stands false as written (P15F-04 logged it; suspected duplicate, P15-M merges). D1/D2's trace fields verified above.
- `0117` — CONFIRMED. The switch is a formal property (verify.py:738-743's `posed` emptiness gate and coordinator.py's `prove is not None and posed` — both read); `eval/defect-properties/` (12) and `eval/formalize-transcripts/` (12) exist as the new siblings; `--prove` on the eval CLI (`__main__.py:569` with the no-engine refusal at :583); `check_property`'s single non-test caller at formalize.py; the 120-call ceiling and scoring rules are drill-session facts, labelled. D3's best case was corrected downward by `0118` D4 in daylight before the number existed.
- `0118` — CONFIRMED. The halt fired correctly (plan-versus-reality: 0 of 22 formalizable requirements drafted against the pre-answer corpus); the cause was proven outside the product before the workaround (the applied-copy demonstration); D3 corrects 0117 D8's "cannot name a generated-only symbol" for the applied-corpus path with the reopened trap's three bounds stated; D4's fbTripDelay-vs-tonTripDelay correction is the no-retyping rule's sharpest exhibit. Nothing tree-checkable contradicts it.
- `0119` — CONFIRMED. The detection regression re-tallied from the committed cards this session: `verify-prover-off-v1` sums to **5 TP / 0 FP / 3 FN** and `verify-prover-on-v1` to **4 TP / 0 FP / 4 FN** over 12 rows each; the repair arms re-tallied from `loop-on-fixtures-v2` (4 looped-and-all_pass, 30 provider calls) vs `-v2-prover-on` (3, 27 calls), and the fixture that regressed is exactly `vfd-speed-error-wrong-source` in both — D1's mechanism claim reproduces from the artifacts. D3's provider defect still live (`'no stderr'` at provider.py:496, unowned). D5's second transcript directory exists. D6/D7 are session-local measurements, labelled. **D7's CLAUDE.md-promotion candidate is on no board list and not in the intake** — flagged for P15-M beside P15L-08.
- `0120` — CONFIRMED. The additive arithmetic re-derived independently: 28 paths / 33 schemas, `/config/verification` + `/requirements/formalize` + three schemas added, nothing removed, `info.version` 1.0.0 (D2); three declarations read `3.0.0` (`__init__.py:3`, pyproject:7, installer.iss:2) with `API_VERSION` the diverging fourth; `v3.0.0` annotated tag local with only v1.0-slice/v1.0.0 on the remote (`git ls-remote --tags`, D4); the blueprint's :285 annotation exists beneath the verbatim quotation and :130's resilience clause is rewritten citing P14-I/0120 (D3); `_StubParser(version="2.0.0")` intact at test_incremental.py:216 (D6's protected trap); the changelog's 48-entry / 8-no-Status register census reproduces (48 entry-shaped `- **DEF-nn**` lines — a 49th line-start match is prose about DEF-20, not an entry — and exactly 8 entries lack `Status:`, ids re-derived); Phase 14R's one row exists with its `dep:` since resequenced P14-K→P15-M **by `0121`:116 in daylight** (D5). The three standing obligations (tag push, dist/ two cuts stale, 566/96 labelled) all live on the board in the exact form D5/obligations name.
- `CHANGELOG.md [3.0.0]` (15th document) — CONFIRMED. Every number on its face re-derived this session: the two-arm table reproduces from the four committed scorecards (above); the envelope arithmetic, tag state, three-declarations split, `P14R-A` ownership claim, engine-lands-at path, and the register census all re-derived (commands inline above); the regression, the stated limitation (0119 D2) and the three nobody-went-looking findings are present on its face exactly as `0120` D1 required. `[Unreleased]` (16th) is empty — correct for a tree whose post-cut work is review-only.

### The top-level docs and the board's own claims

- **README.md** — two findings (P15L-03, P15L-04); the rest CONFIRMED: the 3.0.0/local-tag status line, the handshake example, the API_VERSION story (re-derived: not moved across two boundaries), the token surface enumeration, and the deliberately-v1.0-scoped feature sections (:10-11 scopes them explicitly; the "32 error codes" line inside that scope is the already-registered `P13-M` candidate's item, census today 59).
- **ROADMAP.md** — CONFIRMED whole. Every count carries its derivation date and the file's own header orders the reader to re-derive; re-derived anyway: list 5's "46 entries; 2 open (DEF-56, DEF-20)" is now 48 entries / 2 open **(DEF-20, DEF-60)** with DEF-56 closed at P13-B, list 3's 29 bullets and list 4's 13 have grown (46 `- ` lines / 22 obligation bullets today) — all within the file's dated-count contract, so no finding. The version-scheme section, the two name collisions, and the 3.0.0 row's cut/regression language all match the machine.
- **docs/getting-started.md** — finding P15L-05's sibling: :100 says preflight runs "**nine**" gates; the tenth (Close-Tooling Tests) landed at `P9-E` (`3de7115`, "preflight gains a tenth gate") and CLAUDE.md/P15-I both say ten. The line was authored at `P7R-B` (`3498de0`), pre-P9-E, and survived both cut sweeps — logged under P15L-05's disposition as the same one-numeral class (file writable at 15R). The rest CONFIRMED: `app-v3.0.0` folder, the two-numbers note, "indexed 45 files" (the corpus holds exactly 45 `.TcPOU`/`.TcDUT`/`.TcGVL` containers), the workspace/backup table.
- **CLAUDE.md** — findings P15L-05/-06. Behavioral claims cross-checked against P15-I's tooling read where it looked (board -Check contract, stop-check valves, close-block modes — no contradiction found between CLAUDE.md's prose and P15-I's section); the hooks bullets are dated re-derivations and were not re-run here (a fresh-session spawn is not this block's to spend).
- **run-block/SKILL.md** — finding P15L-09 (extends P15K-02); the procedure's other claims about board/close/hook behaviour agree with P15-I's ledger section and with the machine as re-derived above.

### Standing obligations, read bullet by bullet

All 22 bullets read against current truth. Every discharged bullet carries its outcome
line (the section's own convention holds — no SessionStart-shape stale bullet found);
the live ones re-derived: both tag-push bullets match `git ls-remote` (v2.0.0/v3.0.0
local-only, v1.0-slice/v1.0.0 remote); the dist/-stale and 566/96 bullets match `0120`'s
obligations verbatim; the prompt-gate bullet's "no gate runs it" half is still true
(preflight/ci have zero eval hits) and its harness half still true; the corpus-sweep
bullet correctly names four consecutive non-owing rows; the evidence-transcript-auditor
and blast-radius bullets are still true. **No finding.**

### Candidates audit — every bullet, every stamp, dated 2026-08-29

The section was last audited whole 2026-08-20 (`0074` D3). Result of this re-audit:
**five discharged-but-still-listed** (P15L-07's (a)–(e), proofs there), **two stale-premise
stamps** (the malformed-XML bullet's "latent — no reader exists" and the
nothing-reads-`ingest_warnings` bullet, both flipped by `P9-G2`/`P9-G3`'s findings route
and page rendering), **one stale-consequence stamp** (the BackendSupervisor bullet's "the
packaged app cannot configure a provider" — falsified by `0090`'s `/config/llm`; the
env-var-forwarding gap itself is still real), and **one count drifted in place** (the
two-settings-two-storages bullet now has three page settings across the split since
`auto-check` at `P13-H3`). The rest re-derived LIVE or validly DEFERRED, notably:
CI path-gating (ci.yml:105-108 still no detect-changes condition), `/settings` stub
(17 lines) and its frozen-frontend blocker (BackendIntegrationTests.cs:79), the
monotonic-tick platform note (still absent from CLAUDE.md), jsonschema dev-extras gap
(both halves), engine-silent-fallback (the `continue` arm read), re-attach-a-running-job,
hand-edited-property re-validation (single `check_property` caller re-derived), corpus
candidates, walk-skip reaper, FILE-node spans, graph-store accumulation, DEF-59
real-input gap, no-public-eval-task, and the P13-M stale-docs candidate (which
P15L-03/-04/-05 extend with three new instances). The engine's model files are **not** a
sixth data-dir producer — engine.py:82 documents and :384-385 implements removal in
`finally` — so the retention bullet's five-producer count stands.

### The unpushed state, told honestly — cross-checked

`git status -sb`: **ahead 132**. `GITHUB_PAUSED.md`: `Mode: LOCAL-ONLY`, durable.
`PENDING_CI_RECORDS.md`: 2175 lines, 76 entry headings, **zero** live `### OPEN`
(anchored grep, exit 1 — the passing absence), tail entries P13-N/P13-E exactly as
`0095` left them. The two tag-push obligations, the README's local-tag line, ROADMAP's
version-scheme paragraph and the changelog's tag language all agree with each other and
with `git ls-remote`. The one dissonant text is the ledger's pre-`0020` header —
P15L-10. **The documents agree with the machine.**

### Coverage

All 14 records read whole (4,904 lines), plus the `[3.0.0]` entry and `[Unreleased]`;
README (198), ROADMAP (122), getting-started (187) and CLAUDE.md read whole; the
standing-obligations (321 lines, 22 bullets) and candidates (883 lines, every bullet and
stamp) sections read whole; PENDING_CI_RECORDS read structurally (header whole, tail
whole, heading census, OPEN absence) rather than all 2,175 lines — its 76 historical
entries were each written and verified by their own sessions and nothing in this block's
hunt turns on their bodies; labelled as the one read_set item taken structurally. Every
tree-checkable machine-claim in the 14 records was re-run (commands and exit codes
inline); session-local measurements (0116 D9/0119 D6 browser-pane behaviour, workflow
journals, drill spend) are labelled per record. Hunt items all answered: the cut's
arithmetic re-derived independently and against P15-B's committed contract read; 0116
D3–D8 and 0119 D1–D7 residue each dispositioned above; the stale-prose class yielded
P15L-03/-04/-05/-06 plus the candidates audit; the unpushed state cross-checked clean.
Suspected duplicates marked: P15F-04 (0116 D8), P15K-02 (P15L-09), P15-A's FILE-span
finding (candidates). Sub-budget: no truncation; the PARTIAL clause was not needed.
