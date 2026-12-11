# Phase 16 review — the 4.0.0 full-era findings ledger

Authority: decision `0160`. Scope: the surfaces `v3.0.0..HEAD` touched, read as the tree
stands at `854667e` or a later named commit (`0160` D1). Excluded by the operator, carried
from `0121` D1: deployment, non-local backup, deployment documentation.

This is a working document, not evidence. Each review block appends findings to its own
section below and flips its own row in the status table — never another block's. A block
that exhausts its 200k budget before its surface records the remainder under "Coverage"
in its section; silence about coverage is a defect in the block, not a statement about
the code (`0160` SO-3).

**The intake is not this file.** `INTAKE.md` beside this ledger carries the nineteen
confirmed defects verbatim and the hand-off register. An intake item becomes a finding
only when its owning block re-derives it against the tree and writes a `P16Mn-nn` entry
with a fresh cite (`0160` D6); an intake item that no longer reproduces is written as
such, with the command that shows it.

## Entry format

Each finding is one bullet in the block's section:

```
- [P16Mn-nn] <severity> | <file>:<line>@<commit> | safety-critical: yes/no
  Claim: <one sentence, falsifiable>.
  Seen: <what the code/record actually says, quoted or paraphrased tightly>.
  Expected: <what a record, contract, test, or plain correctness says it should be>.
  How found: <read / grep / cross-check — with the command if one proves it>.
  Intake: <INTAKE item id, e.g. C17 / DEF-67 / 0149-SO1 — or "none">.
  Suggested disposition: fix-now | DEF-nn | candidate | record-only.
```

`n` is the block number and `nn` restarts per block (`P16M1-01`, `P16M11-03`). Cite
lines against `854667e` unless a later commit is named. Dedupe key is `file:line` plus
the claim; if you suspect another block already logged it, log yours anyway and note the
suspected duplicate — `P16-M` merges, blocks do not coordinate.

Severities, unchanged from Phase 15:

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
| P16-M1 | run executor, interlock, preflight, stores — the controller-write path; the nineteen and DEF-67 re-derived | DONE | nine files whole (2,319 code + 3,189 test lines), `ams.py:689-770`, `executor.py:1-60`; remainder: none |
| P16-M2 | the wire — ADS client, AMS framing, PlcType, the simulator | DONE | seven code files whole (2,795 lines) and two test modules whole (3,556 lines), `test_sitl_run.py:340-420`; remainder: none |
| P16-M3 | deploy, staging, cases, replay, the two new prompts; DEF-69, 0149 SO-1 | DONE | five modules whole (3,178 lines), three prompt files (359), three test modules whole (3,796), the scope fixture; `run.py:280-340` and `:411-590`, `routes/sitl.py:1300-1335`; remainder: none |
| P16-M4 | routes — SITL, config, jobs cancel, verify and generate as changed; C9/C14/C28's route half, DEF-66, 0150 SO-3 | DONE | five route modules whole (4,400 lines), five test modules whole (2,799), two at their 4.0.0 hunks (311 lines); `executor.py:230-260` and `:705-747`, `repair/store.py:95-130`, `run_store.py:118-145`; remainder: none |
| P16-M5 | the app spine and the contract — executor, main, jobs, config store; the frozen envelope and the 17 schemas 4.0.0 touched; DEF-64, C13, C27's landing | DONE | four spine modules whole (1,998 lines), `openapi.json` whole (2,599), the 17 touched schemas whole (1,404), `test_contracts.py` whole (381), `test_envelope_freeze.py` at its 23 4.0.0 hunks (+1,176) plus `:610-756`; `run.py:1-120`; remainder: none |
| P16-M6 | the page, first half — app.js 1–4955 and index.html whole; 0155 (a) and 0153 SO-3's skeleton half re-derived | DONE | `app.js:1-4955` whole (4,955 lines), `index.html` whole (2,790), `test_ui_skeleton.py` whole (368), `test_ui_generate.py` at its 20 4.0.0 hunks (+771) plus `test_no_new_view_uses_inner_html` whole, `test_ui_apply.py` at its 3 hunks (+120), `test_ui_workspace.py` at its 3 hunks (+30) plus `:90-157`; fixtures by inventory; remainder: none |
| P16-M7 | the page, second half — the SITL panels, app.js 4956–8738; 0153 SO-3, 0155 SO-2, 0152 D2's page half and 0153 SO-2's page pins re-derived | DONE | `app.js:4956-8738` whole (3,783 lines), `index.html:2083-2790` whole (section 6) plus `:140-200`, `test_ui_sitl.py` (699), `test_ui_sitl_deploy.py` (706), `test_ui_sitl_cases.py` (1,004) and `test_ui_sitl_replay.py` (1,319) whole, `test_ui_skeleton.py` by grep (no SITL line, `P16M6-04`); `app.js:1152-1260` and `:1440-1575`, `routes/sitl.py:826-858`; remainder: none |
| P16-M8 | the verification stack as Phase 15R left it — the translator, the engine, the binary resolver, the store; the P15E-*/P15F-* fix-nows met in code, DEF-60, 0150 SO-4's copy | DONE | `smv.py` (4,151), `engine.py` (956), `engine_binary.py` (71) and `store.py` (103) whole; `test_smv_translation.py` at its 5 4.0.0 hunks (+252), `test_engine_run.py` at its 8 (+449), `test_verify_route.py` at its 6 (+277, the engine half), `test_verification.py` at its 3 (+35) plus `:749-819` whole; `review-p15/FINDINGS.md:61-205` plus the P15E/P15F/P15J entries' Claim lines by awk; `subset.py:959-962`, `PRG_Cip.TcPOU` whole, five 15R briefs' `exit:` blocks; remainder: none |
| P16-M9 | the L1 lane, context and the subset — the R-rows (DEF-61, DEF-62) and the 15R fixes (P15R-A, P15R-C, P15R-D, P15R-E) met in code; the serialization gate; 0158's node-path question | DONE | `store.py` (1,693), `project_walk.py` (528), `sources.py` (643), `budget.py` (366), `context/__init__.py` (15), `twincat_unwrap.py` (359), `serializer_twincat.py` (427) and `subset.py` (1,394) whole; `test_context_staleness.py` (568) and `test_context_pool_batches.py` (347) whole; `test_store.py` at its 4 4.0.0 hunks (+350), `test_twincat_unwrap.py` at its 2 (+109), `test_serializer_twincat.py` at its 3 (+61), `test_walk_degradation.py` at its 1 (+73), `test_context_preview_route.py` at its 2 (+99), `test_context_budget.py` at its 1 (+54), `test_context_node_text.py` at its 2 (+15), `test_verifiable_subset.py` at its 1 (+28); `review-p15/FINDINGS.md:61-205` plus the P15A/P15C/P15D entries; `apply.py:372-434`, `line_map.py` at the frozen symbols, one vendored container by unwrap and the corpus by census; remainder: none |
| P16-M10 | LLM transport, repair, requirements, eval harness, tools as changed — the P15D/P15F/P15H/P15J fix-nows met in code, 0125's declaration-or-nothing and 0119 D3's stdout among them, 0150 SO-4's test_repair.py copy | DONE | `provider.py` (609), `structured.py` (484), `coordinator.py` (732), `repair/__init__.py` (45), `formalize.py` (536), `requirements/__init__.py` (128), `eval/__main__.py` (1,434), `transcript.py` (259), `measure_project.py` (759) whole; `eval/README.md` (231), the two scope fixtures (32), `pyproject.toml`'s eight lines; `test_llm_provider.py` at its 2 4.0.0 hunks (+167), `test_repair.py` at its 5 (+195/-6) plus the census test whole, `test_formalize.py` at its 4 (+65/-6), `test_eval_replay.py` at its 2 (+334), `test_eval_defects.py` at its 2 (+75), `test_repair_trace_route.py` at its 3 (+44/-24), `test_apply_route.py` at its 2 (+34), `test_findings_route.py` at its 3 (+42), `test_eval_task.py` (+3/-1), `test_requirements.py` (+3/-2); `review-p15/FINDINGS.md:61-205` plus the P15B-02, P15D, P15F-05..11, P15H and P15J entries; `routes/requirements.py:255-300`, `:488-545`, `routes/generate.py:596-632`, `eval/runner.py:195-240`, `eval/formalize.py:295-340`, `budget.py:60-95`, `sources.py:355-362`, the prompts by their renderers only; remainder: none |
| P16-M11 | tests quality censuses, the frozen C# suite, tooling, board, top-level docs — Phase 15's five censuses plus 0153 SO-2's pin sweep and 0150 SO-4's four-copy census over all 96 modules; 0154 SO-1's C# sweep; 0154 SO-3 written | DONE | ten censuses over all 96 test modules by command (62,513 lines); ten modules sampled whole (7,606 lines: `test_envelope_freeze.py`, `test_smv_translation.py`, `test_executor_contract.py`, `test_public_corpus.py`, `test_auth_surface.py`, `test_ipc_auth.py`, `test_write_containment.py`, `test_close_block_push_numbering.py`, `test_ui_browse.py`, `test_external_assets.py`) plus census-pointed lines in eleven more; the nine C# files whole (2,092) and `dotnet test --list-tests`; `close-block.ps1` (538), `board.ps1` (533), `stop-check.ps1` (167), `smoke.ps1` (31), `settings.json` (67) whole, `board.ps1 -Check` timed; `CLAUDE.md`, `README.md`, `ROADMAP.md`, `getting-started.md`, `run-block/SKILL.md` whole, claim by claim; the 22 obligations and 78 candidates bullet by bullet; the register DEF-60..69; remainder: none |
| P16-M12 | records vs reality, 0121–0139 — the nineteen records read whole, every tree-checkable claim re-derived by command, the Phase 15 disposition table re-tallied and its 76 fix-nows checked against the `0123`–`0127` as-applied claims | DONE | nineteen records whole (6,970 lines) in number order; `review-p15/FINDINGS.md:1-214` and six of its entries by awk; `INTAKE.md` whole; this ledger's eleven sections whole; `PROGRESS.md`'s Phase 14R, 15, 15R and 16 rows, header, and the obligation and candidate bullets the records name; `MILESTONE_2_MASTER_OUTLINE.md:45-112`; 23 base-commit blobs read for one claim each; the four envelope censuses reproduced from the stored blobs; remainder: none |
| P16-M13 | records vs reality, 0140–0159, the changelog head and the CI ledger — the twenty records read whole, every tree-checkable claim re-derived by command, the intake's Part 2 rows checked against their source records, the solo-run ordinal chain re-derived session by session, `[3.0.0]` re-checked and the 4.0.0 declaration list written for `P16-L`, the CI ledger's 118 entries checked and its 26 Phase 16 runs re-read through `gh` | DONE | twenty records whole (7,738 lines) in number order; `INTAKE.md` whole; this ledger's twelve sections whole; `CHANGELOG.md:1-120` claim by claim; `PENDING_CI_RECORDS.md` by structure (118 headers, two fields per entry, the 26 Phase 16 entries through `gh run view`, the newest entry whole); `PROGRESS.md`'s Phase 16 rows and the obligation and candidate bullets the records name; `MILESTONE_2_MASTER_OUTLINE.md:45-112`; 38 base-commit blobs read for one claim each; remainder: none |

Statuses: PENDING / DONE / PARTIAL (remainder named under Coverage).

---

## Dispositions — P16-M, ANSWERED (the gate put 2026-09-06; record `0161`)

The PROPOSED sheet was written by `P16-M`'s pre-gate half (work commit `041fe7c`) and the gate
was put by the same block's second session on Fable 5.1 (`claude-fable-5-1`), 2026-09-06: one
helper question and the four drafted rounds, seventeen `AskUserQuestion` answers in all, every one
transcribed verbatim in the section *The gate, as put and answered* below and in record `0161`.
The helper question was answered *"Solo, plus a read-only review of the briefs at the end"* --
not a decline, so the put-and-declined run stays at 70; read-only Fable helpers were authorised
for exactly one use, reviewing the fix-wave briefs before commit. **Every disposition below is
the operator's answer**, executed by this block: the fix wave exists (Phase 16R, rows `P16R-A`..
`P16R-O` plus the terminal `P16R-Z`), `P16-L`'s dep is re-pointed at `P16R-Z`, the register, the
board and `CLAUDE.md` carry what the answers approved, and record `0161` carries the record-only
substance, the declined options with their costs and the intake outcomes (`0160` D5).

**Verification before presenting** (method step 3). No product, tooling or top-level file
changed between any review block's base commit and HEAD (`git diff --quiet <base> HEAD --
backend/ contracts/ frontend/ scripts/ .claude/ CLAUDE.md README.md ROADMAP.md CHANGELOG.md`
exits 0 for `e8ccccb`, `fe18f72`, `804f58b`, `db6115c`, `cf2f0bb`, `6a799c0`, `1610572`,
`854667e`), so every code cite is line-exact at HEAD: all 86 S1/S2/safety-critical cites
resolve (80 code, 6 record), and the thirteen blocks' own probe scripts -- `repro_unit.py`,
`repro_live.py`, `probe_wire.py`, `probe_pipeline.py`+`probe_c2b.py`, `probe_routes.py`,
`probe_spine.py`, `dom_census.py`+`page_functions.js`+`pins_census.py`, `probes_m8.py`,
`probes_m9.py` (with the v3.0.0 golden staged), `probes_m10.py` -- were re-run from this
session against HEAD under `.venv/Scripts/python.exe`; every S1, S2 and safety-critical claim
they support reproduced as the ledger states it. **None was downgraded or struck.** The
records-lens entries (`P16M12-*`, `P16M13-*`) rest on the two blocks' `rederive_*.py` runs
pasted in their evidence, re-read here, not re-run.

**Merged duplicates** (same `file:line`, one claim; both ids kept):
- `P16M1-05` + `P16M2-02` -- test_sitl_run.py:364/:374 -- the Wire recorder blind to WriteControl and to non-0xF005 writes.
- `P16M1-12` + `P16M3-14` -- test_sitl_deploy.py:1231 -- the leasable sitl_run row a bare TestClient leaves.
- `P16M1-16` + `P16M4-11` -- routes/sitl.py:711 -- the one-caller docstring.

### The arithmetic (binding on the options below)

202 entries in thirteen sections, 199 rows after the three merges. Answered: **86 fix-now** (82 in a wave row, 4 executed by `P16-M` itself at the gate as `0122` D7 did) · **5 DEF-nn** (DEF-64 one, DEF-67 four, DEF-69 zero -- its entries are fix-now in row C) · **56 candidate** · **55 record-only** = 202.
Of the 60 entries flagged `safety-critical: yes`, 44 are fix-now or DEF-nn and 16 candidate or record-only (no-finding entries, record halves, and prose). 11 entries are RAISED above the ledger's own suggestion and say so in their note; the gate kept every raise (answer 3).

### The fix wave (Phase 16R), row by row -- as answered

| Row | Title | Lane | Safety-critical / record | Entries | Plain-language cost and benefit |
|---|---|---|---|---|---|
| P16R-A | The controller-write path, executor half (run.py, run_store.py, case_store.py, interlock.py prose) | L4 (sitl/, serial) | **yes** / record | 18: M1-01, M1-02, M1-03, M1-06, M1-08, M1-10, M1-13, M1-14, M1-15, M1-16, M1-17, M1-20, M1-22, M1-23, M3-17, M4-06, M4-11, M5-03 | Closes six of the nineteen confirmed defects where the tool writes a real controller: the approval TOCTOU, the tolerance that can never be met, the connection failure that hides its own error code, the write-path exceptions that lose a whole batch, the stranded .tmp file, and five prose lines in the safety module that describe the wrong order. Cost: one session on Fable 5, one decision record; every fix has a named pin. Answer 8 adds the API refusal of a case-set replacement while a run is queued or running, with its own code, declared by row E's opening. |
| P16R-B | The wire: codec, recorder and the AST allowlist (ams.py, ads_client.py, test_sitl_run.py) | L4 (sitl/, serial) | **yes** / record | 7: M1-04, M1-05, M2-01, M2-02, M2-03, M2-04, M3-15 | Closes the byte-for-byte promise: a non-cp1252 character is refused instead of written as '?', a REAL expectation is compared through the wire's own codec (today 0.1 can never be met), the recorder counts a WriteControl and any non-value Write as a controller write, and the allowlist catches the six aliasing forms it misses today. Cost: one session, one record; the recorder and allowlist fixes are test-only. |
| P16R-C | DEF-69: the qualified-name seam (replay.py, sitl_cases.md, staging.py, cases.py; the seam test) | L4 (sitl/, serial) | **yes** / record | 4: M3-01, M3-02, M3-03, M3-16 | A case a happy-path import or draft builds is refused at run today because the importer and the drafter spell names bare and the deploy inventory spells them qualified; function-block members are refused always. Cost: one session, one record, and TWO gate decisions (where names get qualified; whether members are admitted). Benefit: the replay and drafting features become usable end to end. |
| P16R-D | DEF-67: duplicate case ids refused by the product (cases.py / routes/sitl.py; run.py keying) | L4 (sitl/, serial) | **yes** / record | 4: M1-19, M3-10, M4-07, M7-11 | Two cases sharing an id run and one recording is silently lost; only the page refuses today, and the page is not the only client. Cost: a small session, one record. Benefit: the API refuses what the page refuses. |
| P16R-E | The word 'confirmed' is a person's word (replay.py, routes/sitl.py, SitlReplayRequest schema, app.js promote gate) | L4 (sitl/ + page, serial) | **yes** / record | 4: M3-04, M4-08, M5-07, M7-01 | A model reply can write 'confirmed' on its own column guesses and the page's Promote button unlocks on the first pass, which is exactly what 0149 D2 and 0152 D3 promised could not happen. Cost: one session, one record, and it re-opens the frozen contract once (the enum lands in the request schema), so the long-owed 409 declaration rides along. Benefit: a person confirms every binding again. Its opening also declares row A's new refusal code and the 409 (answer 16 makes the document the authority; row O trues the rest). |
| P16R-F | The result readers and the file writers (run_store, staging, replay_store, routes/sitl, generate.py, repair/store; their torn-file tests) | L4 (serial) | no / none | 8: M1-07, M1-18, M3-11, M3-12, M4-01, M4-02, M4-03, M4-13 | Four broken-file shapes answer 500 at four addresses where the contract declares a named 404; the oldest reader and two writers are worse than the new ones. Cost: one session, no record (P15R-G already fixed the verify sibling the same way). Benefit: every result address answers by name; every writer is atomic and leaves no debris. |
| P16R-G | One execution per approval: the executor after a shutdown or crash (executor.py) | L4 (spine, serial) | **yes** / record | 1: M5-01 | A controller-writing run interrupted mid-batch is re-run from its first case on a later start-up with no operator action, and the run never reads its attempt counter. Cost: one session, one record, and a gate decision on the mechanism (mark the row queued at stop / refuse attempt>1 / reclaim on lease). Benefit: 0144's six refusals presuppose one execution per approval; this makes it true. |
| P16R-H | The telemetry importer's 0149 SO-1 defects (replay.py: deadband reset, time axis, ISO-before-numeric, two columns one variable) | L4 (sitl/, serial) | no / none | 4: M3-05, M3-06, M3-07, M3-09 | A ramp beside a toggling column is never written; a 'Date,Time' export replays a whole fault in one scan; an eight-digit sample can kill the import; two columns can drive one variable. Cost: one session, no record. Benefit: a fault log replays as recorded. |
| P16R-I | The page: Stop controls that survive a dead poll, editors that die on a JSON primitive, a record reader that swallows its codes, a confirm pass that discards the table (app.js) | L2 (page, serial) | no / none | 7: M6-01, M6-02, M7-02, M7-03, M7-04, M7-06, M7-07 | Raised by P16-M from the ledger's 'candidate': four S1 page bugs, each a few lines, two of them around a Stop button on a controller run. Cost: one session, no record. Benefit: the page tells the truth after a backend restart and never silently does nothing on a click. |
| P16R-J | The translator and the merge rule: last-binding trigger, guarded timers, the FOR counter, qualified enum labels, the keywords the reader cannot parse, and the claim-driven selection (smv.py, subset.py, engine.py, formalize.py, formalize.md, measure_project.py) | L4 (verification, serial) | no / record | 9: M8-01, M8-02, M8-03, M8-04, M8-07, M9-04, M10-06, M10-08, M12-10 | Four ways the prover can say 'proved' about a PLC that does the opposite: a timer bound in two arms never fires, a timer under a guard resets where the PLC freezes, a loop counter is a constant after the loop, a qualified enum label's write vanishes. Cost: one session on Fable 5 and one record for the two semantic choices (0126's shape). Benefit: the headline feature stops proving falsehoods on the corpus. Answer 12 folds the merge-rule question in: a requirement whose property names its own root is always posed, claim or no claim, and the unverifiable-versus-fail override is answered in this row's record; engine.py joins the write set. |
| P16R-K | The L1 lane and the unwrap: TwinCAT's own <ST> form, the persist re-read, the capped marker on complete results (twincat_unwrap.py, project_walk.py, sources.py; a real-format fixture) | L1 -- STRICTLY SERIAL, one writer | **yes** / record | 4: M9-01, M9-02, M9-03, M9-14 | Every real TwinCAT export puts its code inside an <ST> element the unwrap does not recognise, so an apply to a real file would delete the implementation or be refused; a file vanishing mid-ingest fails the job after the index is half-written; every project over 2,000 units carries a 'may be incomplete' marker on complete results. Cost: one session, one record (the apply gate is safety-critical; 0158 D2 is amended). Benefit: the round trip works on files TwinCAT actually writes. |
| P16R-L | The LLM transport and the declaration: the formalize task under a small budget, the CLI's tool flags, the system prompt as a system prompt (provider.py, routes/requirements.py, eval runner) | L3 (llm/, serial) | **yes** / record | 3: M10-01, M10-02, M10-03 | A small budget on the formalize route sends the requirements and the code to the model with no untrusted-content declaration; the delegated CLI runs with whatever tools its print mode has by default. Cost: one session, one record, and the CLI's flags must be verified against the installed tool first (no provider process ran in the review). Benefit: 0125's rule holds at every caller. Answer 4 folds the targeted read in: the row's first step reads every site that assembles and sends the model's instructions in the three named files and the harness. Answer 13: the installed tool's flags are verified as the row's first step and every tool is disallowed; no flag means a halt, not a guess. |
| P16R-M | Tests-only pins: DEF-64, C13, C38, the schema list, the three stale count names, a dead disjunction, stale test prose | L4 (tests, serial) | no / none | 10: M1-12, M3-14, M3-18, M4-12, M5-04, M5-05, M5-06, M11-05, M11-06, M11-08 | Eight pins that pin nothing or say the wrong number, one leasable controller-writing job row left behind by a test. Cost: one session, no record. Benefit: the next drift fails a test instead of passing one. |
| P16R-N | Docs truing: run-block SKILL.md's LOCAL-ONLY sentences, README/ROADMAP's local tags, one main.py comment's citation | L4 (docs, serial) | no / none | 2: M11-01, M11-02 | The session procedure tells every session to expect a close mode that ended on 2026-09-02; two top-level documents say the release tags are local when they have been on the remote for a week. Cost: an hour. Benefit: the next session reads the true procedure. |
| P16R-O | The error codes in the contract: every operation names the codes it can answer, a pin holds the list, the 409 declared (contracts/openapi.json, the schemas, test_envelope_freeze.py) | L4 (contracts, serial) | no / record | 2: M5-08, M5-09 | Answer 16: the frozen document is the authority on which error codes each of the 44 operations can answer. Today codes appear only in the prose of eight descriptions; 43 codes the tool answers are in no document. Cost: one mechanical row after row E's opening and one new pin. Benefit: a client of the API can rely on the document. |
| P16R-Z | Terminal close-out: the derived 4.0.0 finalization declaration | PLAN | no / none | 0: -- | Re-derives, never asserts: every disposition executed as answered, every 16R row done, preflight green on the final tree. P16-L's dep is re-pointed here if the wave exists. |

The three costed shapes put at the gate were the full wave (rows A-N plus Z, 83 entries, 15 briefs), the safety-critical rows only (A, B, C, D, E, G, K, L plus Z, 45 entries, 9 briefs) and register only. **Answer 1: the full wave.** Answer 12 then grew row J by two entries and the engine file, and answer 16 added row O, so the wave as authored is 87 fix-now/DEF entries over 15 fix rows plus the terminal row; `P16-L` waits on `P16R-Z` (answer 2). Rows whose measured context estimate exceeded the operator's 300k ceiling were split at authoring (`0161` D18); the board is the authority on the final row set.

### Every entry, keyed by id (ANSWERED; the fourth column is the operator's disposition)

| id | sev | sc | disposition | where | note |
|---|---|---|---|---|---|
| P16M1-01 | S1 | y | fix-now | P16R-A | C17 TOCTOU: one read feeds both decisions (approved_or_refuse returns the set) |
| P16M1-02 | S1 | y | fix-now | P16R-A | C39 run half: strict encode in check_value, refuse ERR_SITL_RUN_VALUE_TYPE |
| P16M1-03 | S1 | y | fix-now | P16R-A | C25: == fallback for a non-numeric reading, or refuse tolerance on BOOL/STRING |
| P16M1-04 | S4 | y | fix-now | P16R-B | C34: ast.Name targets stashed, getattr refused, dotted annotation accepted |
| P16M1-05 | S4 | y | fix-now | P16R-B | C35 (merged with P16M2-02): count WriteControl and every non-0xF005 Write |
| P16M1-06 | S1 | y | fix-now | P16R-A | C27: OSError beside AdsClientError at run.py:1085 |
| P16M1-07 | S1 | y | fix-now | P16R-F | C9 store half: read_text inside the try; refuse a document with no result object |
| P16M1-08 | S1 | y | fix-now | P16R-A | C21: struct.error/OverflowError caught per case (or wrapped as AdsClientError, P16M2-04) |
| P16M1-09 | S3 | y | record-only | rec | C19 signed zero: 0144:174 and run.py:331 overstate the closure; hazard negligible; the sentence is corrected in the record |
| P16M1-10 | S4 | y | fix-now | P16R-A | C36: os.replace asserted as an ast.Call inside write_run |
| P16M1-11 | S4 | y | candidate | bullet-lock | C32/C37: the target lock is never contended in a test; a cross-loop RuntimeError is latent (one loop for the process) |
| P16M1-12 | S4 | y | fix-now | P16R-M | C38 (merged with P16M3-14): drive the row to terminal or cancel it inside the test |
| P16M1-13 | S4 | y | fix-now | P16R-A | C8: a stage per refusal the docstring numbers (with C30) |
| P16M1-14 | S4 | y | fix-now | P16R-A | C40: count wire.frames either side of wait_cycles(0) |
| P16M1-15 | S2 | y | fix-now | P16R-A | C30: the docstring and the _HELD_TARGETS comment say what the code does |
| P16M1-16 | S2 | y | fix-now | P16R-A | C5 (merged with P16M4-11): 'one caller' in routes/sitl.py:711 |
| P16M1-17 | S2 | y | fix-now | P16R-A | C31 (narrowed): the pragma names the model validator, or no pragma |
| P16M1-18 | S1 | y | fix-now | P16R-F | C29: finally: temp_path.unlink(missing_ok=True) in write_run (and the family, P16M3-12/P16M4-03) |
| P16M1-19 | S1 | y | DEF-67 | P16R-D | DEF-67 executor half: the run keeps one timeline for two results |
| P16M1-20 | S2 | y | fix-now | P16R-A | 0145-SO2: case_store.py:31/:246 and interlock.py:39 name the executor as future work |
| P16M1-21 | S5 | y | record-only | rec | DEF-69 executor half: check_names is correct; the seam is upstream (row C) |
| P16M1-22 | S2 | y | fix-now | P16R-A | interlock.py:13 says two call sites; three since P16-D |
| P16M1-23 | S3 | y | fix-now | P16R-A | run_store.py:13 cites the board saying seven producers; eight |
| P16M1-24 | S5 | y | candidate | bullet-run-polish | error entry stamped 0.0 sorts before the entries that preceded it |
| P16M1-25 | S5 | y | candidate | bullet-run-polish | _verified_records' iterdir/stat unguarded by the OSError arm the read has |
| P16M2-01 | S1 | y | fix-now | P16R-B | C39 codec half: strict encode at PlcType.encode |
| P16M2-02 | S4 | y | fix-now | P16R-B | C35 wider: merged into P16M1-05 |
| P16M2-03 | S1 | y | fix-now | P16R-B | REAL round trip: compare through the symbol's codec, or refuse a REAL expectation without a tolerance |
| P16M2-04 | S2 | y | fix-now | P16R-B | AdsClientError docstring false both ways; wrap the codec's three exceptions (closes C21 at source) or say so |
| P16M2-05 | S5 | y | candidate | bullet-codec-depth | codec refusals uneven (STRING truncates, BOOL accepts anything); guarded upstream today |
| P16M2-06 | S3 | n | record-only | rec | client names twenty ADS states, the double sixteen; a target in EXCEPTION cannot be driven against the double |
| P16M2-07 | S5 | n | record-only | rec | the double re-encodes what it stores; a drill reading bytes off it is not a drill against a runtime |
| P16M2-08 | S5 | n | record-only | rec | the double is lenient where the client is strict; info_entry answers 0xF005/0 for every symbol |
| P16M2-09 | S5 | y | candidate | bullet-wire-checks | request() checks invoke id and length only; SymbolEntry.decode checks no terminator |
| P16M2-10 | S5 | y | candidate | bullet-wire-checks | three constants defined, pinned and referenced by no product code |
| P16M3-01 | S1 | y | fix-now | P16R-C | DEF-69 replay: bare candidates and ST keywords; gate picks where qualification happens |
| P16M3-02 | S1 | y | fix-now | P16R-C | DEF-69 drafter: the prompt teaches bare program-scope names |
| P16M3-03 | S1 | y | fix-now | P16R-C | DEF-69 nesting: members never in the inventory -- GATE DECISION (widens what a run may write) |
| P16M3-04 | S1 | y | fix-now | P16R-E | ReplayMapping.how is an open str the reply validates into |
| P16M3-05 | S1 | n | fix-now | P16R-H | deadband: last_written reset for every column when any changed |
| P16M3-06 | S1 | n | fix-now | P16R-H | time axis: first header in the unit table wins; Date/T/S keys |
| P16M3-07 | S1 | n | fix-now | P16R-H | ISO parse before numeric; OSError on a pre-1970 date uncaught |
| P16M3-08 | S1 | n | candidate | bullet-import-robustness | csv.Error inside the row loop escapes; no dialect sniffing |
| P16M3-09 | S1 | n | fix-now | P16R-H | two columns bound to one variable by the tool itself |
| P16M3-10 | S1 | y | DEF-67 | P16R-D | DEF-67 replay half: every import is CASE-001; the product refuses no duplicate |
| P16M3-11 | S1 | n | fix-now | P16R-F | C9 store halves in read_manifest and read_replay |
| P16M3-12 | S5 | n | fix-now | P16R-F | RAISED from candidate: the same finally: unlink at four more replace-writers (one edit, four sites) |
| P16M3-13 | S5 | n | candidate | bullet-deploy-oserror | C27's shape in the deploy probe (except APIException only); offered as a rider on row A if the operator wants it |
| P16M3-14 | S4 | y | fix-now | P16R-M | C38: merged into P16M1-12 |
| P16M3-15 | S4 | y | fix-now | P16R-B | RAISED from candidate: C34's three changes applied to the deploy allowlist helper in the same commit |
| P16M3-16 | S4 | y | fix-now | P16R-C | RAISED from candidate: this is row C's pin -- the seam as one assertion (draft and import through check_names) |
| P16M3-17 | S2 | n | fix-now | P16R-A | 0145-SO2: deploy.py:17 names P16-G as future work |
| P16M3-18 | S3 | n | fix-now | P16R-M | prompts/README.md says six templates over seven |
| P16M3-19 | S5 | n | candidate | bullet-import-tidy | stale_notes copied on a false premise; import it and make _unseen_segments public |
| P16M3-20 | S5 | y | candidate | bullet-egress | 0149 SO-1 egress: five verbatim rows leave for every unmatched column; per-column statistics would serve the prompt |
| P16M3-21 | S5 | n | record-only | rec | 0149 SO-1 resampling half: no finding; a wait is ceil(ms/cycle) and nothing is dropped without a deadband |
| P16M3-22 | S5 | y | record-only | rec | the untrusted-content declaration is in both rendered prompts, before the material it governs (no-finding, stated) |
| P16M3-23 | S5 | n | candidate | bullet-codec-depth | REAL expectation without tolerance accepted at draft; moot once row B normalises through the codec |
| P16M3-24 | S5 | n | candidate | bullet-import-robustness | importer is type-blind: 0/1 columns become int writes to a BOOL |
| P16M3-25 | S5 | n | candidate | bullet-import-robustness | candidate list truncated at 400 silently |
| P16M3-26 | S5 | n | candidate | bullet-import-robustness | two messages misdescribe (step cap 'at or before'; NUL byte reported as no header) |
| P16M4-01 | S1 | n | fix-now | P16R-F | C9 route half at three addresses: except ValueError / ValidationError as verify.py does |
| P16M4-02 | S1 | n | fix-now | P16R-F | generate reader: five of six broken shapes answer 500; _write_result not atomic (raised from P15B-09) |
| P16M4-03 | S5 | n | fix-now | P16R-F | RAISED from candidate: write_trace/mark_loop_started through a sibling and replace; finally at all four (same edit as C29) |
| P16M4-04 | S5 | n | record-only | rec+gate | 0150 SO-3 answered by count: 5 of 8 producers have a /result address; the wider sentence is the checklist question |
| P16M4-05 | S5 | n | record-only | rec | DEF-66 closure confirmed at the route; two residues are candidates at most |
| P16M4-06 | S1 | y | fix-now | P16R-A | C17 route half: the on-loop writer; GATE QUESTION whether the API also refuses a replacement while a run is queued/running |
| P16M4-07 | S1 | y | DEF-67 | P16R-D | DEF-67 at the route: POST /sitl/cases stores two CASE-001 and answers 200 |
| P16M4-08 | S1 | y | fix-now | P16R-E | the route appends the model's mappings unchanged; how='model' re-stamped or Literal |
| P16M4-09 | S5 | n | candidate | bullet-messages | four NOT_READY sentences tell a failed job's caller to poll until it succeeds; literal {job_id} |
| P16M4-10 | S5 | n | candidate | bullet-loop-rule | eleven on-loop file calls beside eleven threadpool calls with no stated rule |
| P16M4-11 | S2 | y | fix-now | P16R-A | C5: merged into P16M1-16 |
| P16M4-12 | S2 | n | fix-now | P16R-M | test prose 'creates NO job row' false since P16-G |
| P16M4-13 | S4 | n | fix-now | P16R-F | C9 tests: the verify sibling's three shapes plus non-UTF-8 at each SITL address |
| P16M4-14 | S5 | n | candidate | bullet-census | one-caller pin counts a substring; the AST census exists next door |
| P16M4-15 | S5 | y | record-only | rec | 0149 D1 holds: two forbid bodies on two files; a corrupt config reads empty and the guard refuses (no-finding) |
| P16M4-16 | S5 | n | record-only | rec | codes census: 54 declared, all raised, all in app.js; 43 absent from openapi.json by design (0030 D6) |
| P16M5-01 | S1 | y | fix-now | P16R-G | a reclaimed run re-executes its controller-writing handler; GATE DECISION on the mechanism; record |
| P16M5-02 | S5 | n | candidate | bullet-executor | a renewal failure is silent and two WRITE jobs run at once (measured) |
| P16M5-03 | S2 | y | fix-now | P16R-A | C27 landing: run.py half in row A; the executor's APIException arm and ERR_JOB_FAILED in the set are a row-G rider |
| P16M5-04 | S4 | n | DEF-64 | P16R-M | DEF-64: the whole-dict comparison already written three times, applied to the tuple (test-only) |
| P16M5-05 | S4 | n | fix-now | P16R-M | C13: the round trip built with deploy_job_id set; the file's type asserted both ways |
| P16M5-06 | S4 | n | fix-now | P16R-M | four P16-H schema files absent from ALL_SCHEMA_FILES; SitlReplayResult loaded by no test (with P16M11-06) |
| P16M5-07 | S2 | y | fix-now | P16R-E | the frozen result file's how enum is narrower than the model on a served body |
| P16M5-08 | S2 | n | fix-now | P16R-O | answer 16: the verify result 404 description names all four codes with the rest (was candidate) |
| P16M5-09 | S5 | n | fix-now | P16R-O | answer 16: descriptions are contract; every operation names its codes, the 409 declared (was record-only) |
| P16M5-10 | S5 | n | record-only | rec | F3 resolved: 37 false, 0 true; /shutdown's inline object is open; served-vs-frozen below path level is 0127 D3's next step |
| P16M5-11 | S3 | n | record-only | rec | the P16-M5 brief mislabels executor.py as the Job Object's home; the Job Object is the frozen C# supervisor's |
| P16M5-12 | S5 | n | candidate | bullet-executor | the read cap is not configurable and a deploy holds a lane for 900 s; main.py:227 says ten of ten |
| P16M5-13 | S5 | n | candidate | bullet-stale-counts | config_store.py counts its own files wrong by three |
| P16M5-14 | S5 | n | candidate | bullet-stale-counts | jobs.py docstring names reclaim as the first payload reader; run() is |
| P16M5-15 | S5 | n | candidate | bullet-contract-prose | servers[0].url names a {port} variable it never defines |
| P16M6-01 | S1 | n | fix-now | P16R-I | RAISED from candidate (S1): pollJob's two hook-less exits leave three Stop controls live |
| P16M6-02 | S1 | n | fix-now | P16R-I | RAISED from candidate (S1): editors throw TypeError on a JSON primitive under strict mode |
| P16M6-03 | S4 | n | record-only | rec | 0155 (a) dissolves: the file-wide markup pin already covers what the 32-name tuple pins |
| P16M6-04 | S4 | n | candidate | bullet-page-facts | 0153 SO-3 skeleton half: the page-scoped module holds no page-wide count |
| P16M6-05 | S5 | n | candidate | bullet-messages | two interlock sentences send the engineer to an API address instead of the page's editor |
| P16M6-06 | S5 | n | candidate | bullet-messages | the browse banner says files are missing when units are |
| P16M6-07 | S5 | n | candidate | bullet-messages | a cancel the operator asked for is drawn as an error |
| P16M6-08 | S5 | n | record-only | rec | seven comment sentences describe a page that no longer exists |
| P16M7-01 | S1 | y | fix-now | P16R-E | the promote gate reads how off the result payload; a model-written 'confirmed' unlocks Promote |
| P16M7-02 | S1 | n | fix-now | P16R-I | RAISED from candidate (S1): the deploy record reader swallows three 404 codes by status |
| P16M7-03 | S1 | n | fix-now | P16R-I | RAISED from candidate (S1): a refused confirm pass discards the table and the typing |
| P16M7-04 | S1 | n | fix-now | P16R-I | with P16M6-01: nothing owed on this half once pollJob runs the hook on every exit |
| P16M7-05 | S5 | n | candidate | bullet-page-session | a reload orphans a running job; a decision (fresh session vs re-attach) |
| P16M7-06 | S1 | n | fix-now | P16R-I | with P16M6-02: one guard in readEditedSitlCases |
| P16M7-07 | S5 | n | fix-now | P16R-I | RAISED from candidate: every tick re-enables a Stop the press disabled (with P16M6-01) |
| P16M7-08 | S4 | n | candidate | bullet-page-facts | 0153 SO-3: fourteen page-wide facts in four panel modules |
| P16M7-09 | S4 | n | record-only | rec | 0155 SO-2 discharged by test_ui_sitl_replay.py:547 (stated so the next rename argues against the right test) |
| P16M7-10 | S4 | n | record-only | rec | 0153 SO-2 shapes: two modules search raw bodies; all 37 positive pins code-backed today |
| P16M7-11 | S3 | n | DEF-67 | P16R-D | DEF-67 page half: nothing owed on the page; the fix is the backend's |
| P16M7-12 | S5 | n | candidate | bullet-messages | the empty target picker's sentence is false in the two likeliest states |
| P16M7-13 | S5 | n | candidate | bullet-messages | the promote says 'sent' before saveSitlCases may refuse |
| P16M7-14 | S5 | n | candidate | bullet-messages | the cases journey's token refusal goes to the status line, not the box |
| P16M7-15 | S5 | n | record-only | rec | the page composes no NOT_READY sentence; the replay's own 'Press Import again' is unreachable |
| P16M8-01 | S1 | n | fix-now | P16R-J | last call site's trigger wins; PRG_Cip.tonCipPhase can never fire; record for the sequential-call case |
| P16M8-02 | S1 | n | fix-now | P16R-J | a guarded timer is modelled as IN=FALSE where the PLC freezes; a guarded edge is deleted; record |
| P16M8-03 | S1 | n | fix-now | P16R-J | the FOR counter is a constant after the loop |
| P16M8-04 | S1 | n | fix-now | P16R-J | a qualified enum label's write vanishes silently (with P16M9-04, both grammars in one commit) |
| P16M8-05 | S5 | n | candidate | bullet-translator | the two-preset guard is re-armed by a third call site |
| P16M8-06 | S5 | n | candidate | bullet-translator | step 3 rewrites LTL operators a POU declares as variables (loud today) |
| P16M8-07 | S5 | n | fix-now | P16R-J | answer 12: a property-rooted requirement is always posed, claim or no claim (was candidate; with P16M12-10) |
| P16M8-08 | S5 | n | record-only | rec | INVARSPEC/PSLSPEC emitted verbatim, unreadable by parse_output; the fix is P16M10-06's |
| P16M8-09 | S5 | n | record-only | rec | a poisoned tail's instances never enter the model; sound, and the reason names no construct |
| P16M8-10 | S5 | n | record-only | rec | write_report has no finally and a fixed .tmp name (the family; row F's shape) |
| P16M8-11 | S4 | n | record-only | rec | the four timer 'semantic' tests are substring pins; the simulation shape exists in the probe |
| P16M8-12 | S3 | n | record-only | rec | test_the_product_now_has_six_agent_prompts asserts seven (renamed in row M) |
| P16M8-13 | S5 | n | record-only | rec | TP_clk's expiry convention is stated in 0126 D5 (P16M12-12); the authority is not cited |
| P16M9-01 | S1 | y | fix-now | P16R-K | the unwrap treats TwinCAT's <ST><![CDATA[ form as a plain block; the apply gate; record |
| P16M9-02 | S1 | n | fix-now | P16R-K | _persist re-reads every file unguarded for the network scan (L1) |
| P16M9-03 | S1 | n | fix-now | P16R-K | _edges_among ORs truncated over pair requests seeded at the cap; record amending 0158 D2 |
| P16M9-04 | S1 | n | fix-now | P16R-J | the classifier passes a qualified label in-subset while the translator drops the write (with P16M8-04) |
| P16M9-05 | S5 | y | record-only | rec+P16-L | pre-0124 line maps still carry lf; re-ingest after upgrade is the release note P16-L owes |
| P16M9-06 | S5 | y | candidate | bullet-endings | the container framing is not counted in the ending vote (moves the gate's rule; record if taken) |
| P16M9-07 | S5 | n | candidate | bullet-boundary | the read boundary decodes utf-8/replace where the parser used the cp1252 ladder |
| P16M9-08 | S5 | n | candidate | bullet-store | GraphQuery.projects/.files IN-lists unbatched; 1,000 names raise under a 999-variable build |
| P16M9-09 | S5 | n | candidate | bullet-store | warnings_for_project's segment arm matches another project's subdirectory |
| P16M9-10 | S5 | n | candidate | bullet-store | the index is additive; a deleted file's units stay (fold into P15A-07's bullet) |
| P16M9-11 | S5 | n | record-only | rec | a selected id the store does not hold previews as empty with no marker |
| P16M9-12 | S5 | n | record-only | rec | 0158's open question answered: the node path needs no pairwise treatment; the cut is by id where SELECTED promises caller order |
| P16M9-13 | S4 | n | record-only | rec | the two 'capped is True' pins pin the over-report and move with P16M9-03 |
| P16M9-14 | S4 | n | fix-now | P16R-K | a real-format fixture with its golden through unwrap, rewrap and the round-trip proof (row K's pin) |
| P16M10-01 | S1 | y | fix-now | P16R-L | the formalize task sends no declaration when the budget cannot fit formalize.md; record (0125's rule extended) |
| P16M10-02 | S1 | y | fix-now | P16R-L | the CLI argv carries no tool restriction; record; verify the installed tool's flags first |
| P16M10-03 | S5 | y | fix-now | P16R-L | the system prompt is the head of the user turn on the default transport (0044 D7 observed-not-fixed); with -02's record |
| P16M10-04 | S5 | n | candidate | bullet-cli-errors | stderr text suppresses stdout's envelope whole |
| P16M10-05 | S5 | n | candidate | bullet-cli-errors | the is_error arm drops result |
| P16M10-06 | S1 | n | fix-now | P16R-J | _SPEC_KEYWORDS and formalize.md admit INVARSPEC/CTLSPEC the reader cannot parse (with P16M8-08) |
| P16M10-07 | S5 | n | record-only | rec | code_identifiers is a bare-word set; a variable named X/F/G/U can never be named in a property |
| P16M10-08 | S3 | n | fix-now | P16R-J | POOL_CAPPED_AT_QUERY_LIMIT reports a cap 0125 D3 removed (one line; the honest fields move with row K) |
| P16M10-09 | S5 | n | candidate | bullet-eval | run_extract writes the draft before the transcript |
| P16M10-10 | S5 | n | candidate | bullet-eval | the harness prints model text to a cp1252 stdout with no guard |
| P16M10-11 | S3 | n | record-only | rec | test_the_prompt_version_census_is_one_one_two_one_one_one holds seven (renamed in row M) |
| P16M11-01 | S3 | n | fix-now | P16R-N | run-block SKILL.md still says expect LOCAL-ONLY while 0095 holds; 0138 D2 ended it |
| P16M11-02 | S3 | n | fix-now | P16R-N | README and ROADMAP call the release tags local; both on origin since 0129 |
| P16M11-03 | S3 | n | candidate | bullet-stale-docs | ROADMAP's 4.0.0 row: fourteen rows (45) and the routing clause |
| P16M11-04 | S3 | n | candidate | bullet-stale-docs | CLAUDE.md:49 says 587 lines for the outline (594) |
| P16M11-05 | S3 | n | fix-now | P16R-M | RAISED from record-only: test_the_only_sitl_paths_are_the_seven holds nine -- the third stale count name, renamed with the other two |
| P16M11-06 | S4 | n | fix-now | P16R-M | fold with P16M5-06: the docstring promises a round trip that does not exist |
| P16M11-07 | S3 | n | record-only | rec | '51 additionalProperties sites' in a docstring; 86 (already candidate 68b) |
| P16M11-08 | S4 | n | fix-now | P16R-M | RAISED from candidate: a dead disjunction arm in one assertion (one token) |
| P16M11-09 | S4 | n | candidate | bullet-census | ALL_SCHEMA_FILES membership proved by a substring of another module's source |
| P16M11-10 | S5 | n | record-only | rec | test_public_corpus.py pins the current parse of the <ST> form as golden; it WILL move when row K lands (expected, not a regression) |
| P16M11-11 | S5 | n | candidate | bullet-census | TERMINAL_STATES held equal across two product copies by a test; the enum restated a third time |
| P16M11-12 | S5 | n | candidate | bullet-census | 0150 SO-4 answered: one derived census per product-wide fact in the module that owns it |
| P16M11-13 | S3 | n | fix-now(gate) | gate-board | two discharged candidates still listed (P15B-02 SITL stubs; the walk-skip reaper): two retirement paragraphs |
| P16M11-14 | S2 | n | candidate | bullet-frontend | the frozen launcher displays the default provider while the backend runs the saved one (waits for the thaw) |
| P16M11-15 | S5 | n | record-only | rec | three frozen C# pins worth the 6.0.0 gate's eye; five stale line cites |
| P16M11-16 | S5 | n | candidate | bullet-guards | close-block.ps1 reads the cached origin/main for its precondition and header |
| P16M11-17 | S3 | n | fix-now(gate) | gate-board | the tests-hardening bullet says six os.environ sites; 47 (count corrected in place) |
| P16M11-18 | S3 | n | fix-now(gate) | gate-claude | 0154 SO-3: the forbidden-beats-write_set sentence into CLAUDE.md's Before any push (X4; the operator approves or declines) |
| P16M12-01 | S3 | n | record-only | rec | 0131's CR counts (285/2219) are the pre-review pair; the evidence and 0132 hold 313/2261 |
| P16M12-02 | S3 | n | candidate | gate-bullets | 0129 D5 promised two candidate bullets (CLAUDE.md:224's W5-D2 clause; the ledger's suspension text); written at the gate |
| P16M12-03 | S5 | n | candidate | gate-bullets | 0132 promised an audit-line candidate; written at the gate |
| P16M12-04 | S5 | n | candidate | gate-bullets | 0136 D5 promised a gt=0 consistency-sweep candidate; written at the gate |
| P16M12-05 | S3 | n | record-only | rec | 0125 D3's marker meaning overtaken by 0158 D2 unnamed; row K's record names both |
| P16M12-06 | S5 | y | record-only | rec+P16-L | 0124 D2's re-ingest-after-upgrade consequence owned nowhere; [Unreleased] empty; an obligation on P16-L |
| P16M12-07 | S3 | n | record-only | rec | 0122 D8 'sixteen ping blocks' -- fifteen |
| P16M12-08 | S3 | n | record-only | rec | 0128 '13 cut' -- fifteen |
| P16M12-09 | S3 | n | record-only | rec | 0130 'eight days' for one day; a misquote of 0111 |
| P16M12-10 | S5 | n | fix-now | P16R-J | answer 12: 0123 D5's supersede question answered in row J's record (was candidate; with P16M8-07) |
| P16M12-11 | S5 | n | candidate | bullet-translator | 0126's circular-DEFINE hand-off never answered: one probe |
| P16M12-12 | S5 | n | record-only | rec | 0126 D5 states the TP_clk expiry convention P16M8-13 called unstated |
| P16M13-01 | S3 | n | record-only | rec | 0142 says the census reads 83 in three places; 84 (0143 D4) |
| P16M13-02 | S3 | n | record-only | rec | 0149 calls P16-H the fourth envelope opening; the sixth |
| P16M13-03 | S3 | n | record-only | rec | 0150:231 retains the sentence its own correction calls false |
| P16M13-04 | S3 | n | record-only | rec | 0156 lists twelve records as an eleven-record chain |
| P16M13-05 | S3 | n | record-only | rec | 0156 mints the sixth retention extension it says it does not mint (last derived: 0150's fifth) |
| P16M13-06 | S3 | n | record-only | rec | 0157 and the drill evidence claim the 70th; the chain gives 69 at 0156 and 70 at 0158 (0158 is the correction) |
| P16M13-07 | S3 | y | record-only | rec | 0152's only-mechanism premise is false of the reply path (row E's record names it) |
| P16M13-08 | S3 | n | record-only | rec | 0158 D2's 'honestly labelled' is false on every pool over 2,000 nodes (row K's record supersedes the sentence) |
| P16M13-09 | S5 | n | candidate | gate-bullets | 0143 SO3's code_shown reading and 0142's deleted-or-moved limitation: two bullets written at the gate |
| P16M13-10 | S5 | n | candidate | gate-claude | 0154 SO2's measure-the-rate sentence, handed to every block: the second sentence of the CLAUDE.md edit if approved |
| P16M13-11 | S5 | n | fix-now(gate) | gate-board | P15B-08 still listed open in the route-reader bullet; narrowed at the gate |
| P16M13-12 | S3 | n | record-only | rec | 0143's pre-edit census quotes a post-edit count (2193 for 2174) |
| P16M13-13 | S3 | n | record-only | rec+P16-L | CHANGELOG [3.0.0] says the v3.0.0 tag is local; pushed at 0129 (history; the 4.0.0 entry says so) |
| P16M13-14 | S3 | n | record-only | rec | 0156 D6 says the P16-J brief names the UIA dump by filename; only the evidence does (a run-block section 6 wording question) |
| P16M13-15 | S3 | y | record-only | rec+P16-L | the 4.0.0 declaration list, record-only, for the empty [Unreleased]; P16-L is the owner |
| P16M13-16 | S5 | n | candidate | gate-bullets | 0149 D4's resampling correction called a candidate by four records and on no bullet; written at the gate, owned by P16-L's marker pass |
| P16M13-17 | S5 | n | record-only | rec | 0145 D8 reports a third DEF-65 occurrence the register does not carry (caught before the push) |
| P16M13-18 | S3 | n | record-only | rec | 0141 names five SHAs for four unpushed commits |
| P16M13-19 | S3 | n | record-only | rec | 0144 D12 quotes a main.py comment as 0138 D6; the comment's own citation is wrong (one-line prose fix rides row N) |

Tally line: 202 entries; fix-now 86 (82 wave + 4 at the gate), DEF-nn 5, candidate 56, record-only 55.

### Candidate bullets written at the gate (grouped; one board bullet per group)

- `bullet-boundary`: P16M9-07
- `bullet-census`: P16M4-14, P16M11-09, P16M11-11, P16M11-12
- `bullet-cli-errors`: P16M10-04, P16M10-05
- `bullet-codec-depth`: P16M2-05, P16M3-23
- `bullet-contract-prose`: P16M5-15
- `bullet-deploy-oserror`: P16M3-13
- `bullet-egress`: P16M3-20
- `bullet-endings`: P16M9-06
- `bullet-eval`: P16M10-09, P16M10-10
- `bullet-executor`: P16M5-02, P16M5-12
- `bullet-frontend`: P16M11-14
- `bullet-guards`: P16M11-16
- `bullet-import-robustness`: P16M3-08, P16M3-24, P16M3-25, P16M3-26
- `bullet-import-tidy`: P16M3-19
- `bullet-lock`: P16M1-11
- `bullet-loop-rule`: P16M4-10
- `bullet-messages`: P16M4-09, P16M6-05, P16M6-06, P16M6-07, P16M7-12, P16M7-13, P16M7-14
- `bullet-page-facts`: P16M6-04, P16M7-08
- `bullet-page-session`: P16M7-05
- `bullet-run-polish`: P16M1-24, P16M1-25
- `bullet-stale-counts`: P16M5-13, P16M5-14
- `bullet-stale-docs`: P16M11-03, P16M11-04
- `bullet-store`: P16M9-08, P16M9-09, P16M9-10
- `bullet-translator`: P16M8-05, P16M8-06, P16M12-11
- `bullet-wire-checks`: P16M2-09, P16M2-10
- `gate-bullets`: P16M12-02, P16M12-03, P16M12-04, P16M13-09, P16M13-16
- `gate-claude`: P16M13-10

### The unreviewed surface, for acceptance in writing (`0122` D11's shape)

Every one of the thirteen Coverage lines reads *remainder: none*; no block closed PARTIAL. What the
phase knowingly did not read, each with the rule that excluded it:
1. Files untouched since `v3.0.0` (`0160` D1): `routes/ingest.py`, `st_parser.py`, `builder.py`, `identity.py`, `incremental.py`, `network_exchange.py`, `apply.py` and `line_map.py` beyond the lines named, `auth.py`, `credentials.py`, `routes/requirements.py`, `routes/repair.py`, `routes/context.py`, `eval/runner.py`, `eval/formalize.py`, `eval/verification.py`, `eval/scorecard.py`, `repair/repair.py`, the parser stubs. **`P16M10-01` found a live safety-critical seam in three of these** (`routes/requirements.py`, `eval/runner.py`, `eval/formalize.py`) from the transport side. **Answer 4: the targeted read is folded into row P16R-L**, whose first step reads every site that assembles and sends the model's instructions in the three named files and the harness; the rest of this list is accepted uncovered, in writing, by that answer.
2. Tests: 86 of 96 modules censused by command (ten censuses, all 96) but not read whole beyond their census hits; the ten sampled were read whole.
3. The frontend beyond the nine C# test files and the lines `P16M11-14/-15` cite; `frontend/**` is frozen.
4. `Job.schema.json` and the 29 schema files untouched since `v3.0.0`; the served OpenAPI document below the path level (`0127` D3's next step, `P16M5-10`).
5. The 92 pre-Phase-16 CI ledger entries beyond their headers and two fields; the records before `0121`.
6. No eval run, no engine run, no provider process (the CLI's live tool defaults, `P16M10-02`, are unmeasured); the vendored `cytoscape.min.js`; the fixtures' contents by inventory only.
7. Deployment, non-local backup and deployment documentation -- the operator's standing exclusion (`0121` D1, `0160` D1), untouched by this gate.

### Intake outcomes

Every INTAKE Part 1 item and Part 2 row carries its outcome in `INTAKE.md` itself (an outcome line under each item, an Outcome column on the register), written by this half. Summary: all nineteen re-derived by `P16-M1` at `e8ccccb` and reproduce (three narrowed: C31, C36, C38); none has stopped reproducing; every Part 2 row is carried, answered or evidence-only, and the three open register entries are DEF-64 -> row P16R-M (test-only), DEF-67 -> row P16R-D, DEF-69 -> row P16R-C; the register carries the owner line for each (`0161` D20).

### The gate, as put and answered (2026-09-06; record `0161`)

Put as five `AskUserQuestion` rounds -- the helper question alone, then the four drafted rounds of four -- with the plain-language wording the memory of earlier gates asks for. Every answer below is the operator's, verbatim, transcribed the moment it was given; the recommended option is marked where the answer took it.

- **H, helpers:** *"Solo, plus a read-only review of the briefs at the end"* -- offered because `0160` D3 says a `P16-M` session whose prompt does not forbid helpers puts the question; not a decline, the run stays at 70.
- **Round 1 -- the wave and the cut.** (1) *"Full wave (Recommended)"*. (2) *"The whole wave (Recommended)"* -- 4.0.0 is cut after `P16R-Z`. (3) *"Keep all the raises (Recommended)"*. (4) *"Fold a targeted read into the fix row (Recommended)"*.
- **Round 2 -- the safety-critical design forks.** (5) *"The tool fills in the full name (Recommended)"* -- qualified against the deploy inventory at import and draft; an ambiguous short name is refused with both spellings shown. (6) *"Only members a person approved, confirmed on the PLC (Recommended)"*. (7) *"Never re-run without a person, and close the row at shutdown (Recommended)"*. (8) *"Yes, refuse with its own error code (Recommended)"*.
- **Round 3 -- the rulebook and board items.** (9) *"Both sentences (Recommended)"*. (10) *"The wide wording (Recommended)"*. (11) *"Write all nine (Recommended)"*. (12) *"Decide it inside the prover fix row"* -- past the recommendation (a backlog note); `P16M8-07` and `P16M12-10` move to fix-now in `P16R-J`, which grows by `engine.py` and two decisions in its record.
- **Round 4 -- the two reads, reshaped by the operator's opening instruction.** (13) *"Restrict it to answering only, flags verified first (Recommended)"*. (14) *"Compare against what the PLC can hold (Recommended)"*. (15) *"Model the real behaviour (Recommended)"*. (16) *"The document is the authority (Recommended)"* -- `P16M5-09` and `P16M5-08` move to fix-now in a new row `P16R-O`.

Two operator instructions given in this session's prompt and between rounds are binding on the wave and are quoted in `0161`: *"Two facts no probe measured must be settled inside the wave rather than at the gate: the installed CLI's tool flags, and the bench"* (questions 13 and 14 were put so that neither is measured at the gate nor deferred to `P16-K`), and *"Also the tasks should remaining around 200-300k context so divide them into additional tasks if needed"* (`0161` D18: 200k target, 300k ceiling, rows split at authoring where the measured estimate exceeds it).

**What moved against PROPOSED:** four entries, all upward -- `P16M8-07`, `P16M12-10` (candidate -> fix-now, `P16R-J`; answer 12) and `P16M5-09`, `P16M5-08` (record-only / candidate -> fix-now, `P16R-O`; answer 16). Nothing moved down. **Re-tally:** fix-now 86 (82 in a wave row + 4 at the gate), DEF-nn 5, candidate 56, record-only 55 = 202.

---

## P16-M1 — run executor, interlock, preflight, stores

Base `e8ccccb`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers. Reproductions ran from two scratchpad scripts against the imported modules with
`AUTOMATIONAI_DATA_DIR` redirected under the scratchpad; the tree stayed clean throughout
(`git status --porcelain` empty after both). Their outputs are pasted whole into
`v2-p16m1-review-run-path.txt`. "repro_unit" and "repro_live" below name those scripts.

The intake's nineteen plus `DEF-67` and `0145`-SO2 were each re-derived here. Seventeen
reproduce as written, three reproduce in a narrowed or corrected form (C31, C36, C38 — each
says how), none has stopped reproducing. Five findings beyond the intake follow them.

- [P16M1-01] S1 bug | backend/app/sitl/run.py:1050@e8ccccb | safety-critical: yes
  Claim: The requirements-digest refusal reads the case document a second time, unchecked for approval, so a draft landing between `run.py:1050` and `:1052` carries the current digest past a set approved against requirements that have moved (a TOCTOU on refusal 3 of six).
  Seen: `:1050` `approved_or_refuse` returns `tuple[SitlTestCase, ...]`, which carries no digest, although its docstring at `:317` says it returns the stored set "so the caller can read the digest that was stored beside it"; `:1051` `case_store.read_document` returns the set "whatever its approval state" (`case_store.py:184`); `:1052` checks that document's digest. Thirteen `run_in_threadpool` awaits in the module, each a real boundary; `write_draft` runs on the loop at `routes/sitl.py:667` and `write_reviewed` at `:1051` (P16-M4 owns the route). A second consequence of the double read: a `SitlCasesError` raised at `:1051` is caught nowhere in the task and would land as `ERR_JOB_FAILED`.
  Expected: `0144` decision 4 refuses, rather than warns about, a run whose requirements moved; one read should feed both decisions, which is what the docstring already claims.
  How found: read; then repro_unit C17, the interleaving forced by hand: an APPROVED set stored with a stale digest; `approved_or_refuse` passes and returns a tuple with no `requirements_digest`; `write_draft` with the current digest lands; `read_document` answers `approval=draft`, digest == current; `digest_or_refuse` PASSES; `load_approved()` at that moment refuses `SitlCasesNotApprovedError`. Control: `digest_or_refuse(stale)` refuses `ERR_SITL_RUN_REQUIREMENTS_CHANGED`. The interleaving is forced, not raced: its reachability rests on the three await boundaries and the on-loop writer, which are structural.
  Intake: C17.
  Suggested disposition: fix-now.

- [P16M1-02] S1 bug | backend/app/sitl/run.py:615@e8ccccb | safety-critical: yes
  Claim: An approved `STRING` holding a character outside windows-1252 passes `check_value` and is written to the controller as `?`, with no refusal, no warning and a timeline entry that shows the approved text.
  Seen: `:615` measures `len(value.encode(STRING_ENCODING, errors="replace"))`; `PlcType.encode` at `ams.py:708` substitutes with `errors="replace"` too (P16-M2 owns the codec half); `errors="replace"` occurs on exactly one line of `run.py`.
  Expected: `0144` decision 2 — what reaches the controller is the document a person approved, "byte for byte".
  How found: repro_unit C39: `'ab日d'` → `check_value=None`, `encode=61623f6400`; four CJK characters → `3f3f3f3f00`. repro_live C39, end to end through `sitl_run_task` against the double: case status `pass`, the controller holds `'ab?d'`, the timeline detail reads `wrote 'ab日d' to MAIN.sLabel`.
  Intake: C39.
  Suggested disposition: fix-now.

- [P16M1-03] S1 bug | backend/app/sitl/run.py:903@e8ccccb | safety-critical: yes
  Claim: A `tolerance` on a `BOOL` or `STRING` expectation can never be met: `_met` takes the tolerance arm and returns `False` for a non-numeric reading without comparing it, so an approved case fails with a self-contradicting audit entry.
  Seen: `:903-907` return `False` before any comparison when either side is non-numeric; `tolerance` is `float | None` with `Strict` and `Ge(0)`, so `0.0` is legal; nothing checks a tolerance against a variable's type, and `check_value(BOOL, True)` and `check_value(STRING(10), 'RUN')` are both `None`.
  Expected: fall back to `==` for a non-numeric reading, or refuse the combination before the run.
  How found: repro_unit C25: `_met(True, BOOL expectation, tolerance=0.0) -> False`; `_met('RUN', STRING expectation, tolerance=0.0) -> False`; the same expectation with no tolerance → `True` (control).
  Intake: C25.
  Suggested disposition: fix-now.

- [P16M1-04] S4 test-gap | backend/tests/test_sitl_run.py:1507@e8ccccb | safety-critical: yes
  Claim: The AST allowlist — the only guard on the PLC-writing module — holds against exactly one syntactic form; six aliasing bypasses survive it.
  Seen: `_connection_names` (`:1507-1546`) binds a name only by `with open_ads_connection(...) as x`, an `AnnAssign` annotated exactly `AdsConnection`, or a parameter annotated exactly `AdsConnection` (`_is_connection`, `:1481-1486`); the stash pin (`:1587-1596`) filters `ast.Attribute | ast.Subscript` targets and so skips a plain `ast.Name` target, which is `alias = connection`.
  Expected: `0144` decision 8 row 8 — "exactly the client methods it may call"; an allowlist that an alias defeats pins the spelling, not the calls.
  How found: repro_unit C34, the intake's drill re-run: mutated in-memory copies of `run.py` fed to the test module's own `_connection_names`, `PERMITTED_METHODS` and the four assertions' logic. Control SURVIVES; direct `connection.write_control(5)` CAUGHT (`forbidden=['write_control']`); `alias = connection`, `getattr(connection, 'write_control')`, tuple iteration, list subscript, an unannotated helper parameter and a dotted `ads_client.AdsConnection` annotation all SURVIVE, `stashed=0` in every case. Identical to the intake's table at `a9fccf3`. No repository file was written.
  Intake: C34.
  Suggested disposition: fix-now.

- [P16M1-05] S4 test-gap | backend/tests/test_sitl_run.py:364@e8ccccb | safety-critical: yes
  Claim: The `Wire` recorder's `variable_writes` cannot see a `WriteControl`, so every "nothing was written" assertion in the module passes on a run that halted the PLC.
  Seen: `:374-378` keeps only `(CMD_WRITE, IG_SYM_VALUE_BY_HANDLE)` = `(0x3, 0xF005)`; `CMD_WRITE_CONTROL` is `0x5` (`ams.py:85`) and its request body is `struct.Struct("<HHI")`, 8 bytes (`ams.py:458`), so the recorder's `len(payload) >= 12` group decode at `:397` never fires and the frame lands as `(5, -1)`. `wire.variable_writes == []` is asserted on FIVE lines — `:862`, `:888`, `:907`, `:1213`, `:1375` — not the intake's six: its "close of the refusal-order test" is `:1375` itself, counted twice. `write_control` appears in the module only inside the allowlist docstring at `:1558`.
  Expected: an assertion that no `CMD_WRITE_CONTROL` frame was sent beside each of the five.
  How found: repro_unit C35: a `CMD_WRITE` frame and a `CMD_WRITE_CONTROL` frame through the fixture's recorder logic → `frames [(3, 61445), (5, -1)]`, `variable_writes [(3, 61445)]`. repro_live C35: a real `connection.write_control(ADSSTATE_RUN)` against the double through the same recorder records `(5, -1)` and `variable_writes == []`. This is the same blind spot as P16M1-04, and the two were written to cover each other.
  Intake: C35.
  Suggested disposition: fix-now.

- [P16M1-06] S1 bug | backend/app/sitl/run.py:1085@e8ccccb | safety-critical: yes
  Claim: A connection that never opens fails as `ERR_JOB_FAILED`, not `ERR_SITL_RUN_FAILED`, so the code whose own docstring names "the connection never opened" first is unreachable for the likeliest way a run dies.
  Seen: the connection block `:1065-1067` sits in a `try` whose only handler is `except AdsClientError` (`:1085`); the module's two `except OSError` clauses are `:457` (`_read_deploy_record`) and `:1103` (the store write). `connect_to_router` (`ads_client.py:148-157`) raises `OSError` by design; its docstring says "the routes never see it", and the task does. `ERR_SITL_RUN_FAILED`'s docstring (`:135-136`) lists the unopened connection first.
  Expected: `OSError` in that catch, so the contracted code and `app.js`'s `ERROR_HELP` sentence for it are reachable.
  How found: repro_unit C27: `connect_to_router(closed port) -> ConnectionRefusedError`, `isinstance AdsClientError=False`, `isinstance OSError=True`; `AdsClientError.__mro__` is `Exception` only. repro_live C27: `sitl_run_task` with the router port closed raises `ConnectionRefusedError` — not `SitlRunFailure`, `code=None` — which is what reaches `executor.py`'s blanket handler (P16-M5's landing). The target hold is released on that path.
  Intake: C27.
  Suggested disposition: fix-now.

- [P16M1-07] S1 bug | backend/app/sitl/run_store.py:129@e8ccccb | safety-critical: yes
  Claim: `read_run`'s `read_text` sits above its `try`, so a non-UTF-8 results file escapes as `UnicodeDecodeError` — a `ValueError` the existing `except` would have caught — and a valid JSON object with no `result` key is returned unrefused; both reach the route as 500 rather than the declared `ERR_SITL_RESULT_UNREADABLE` (the route half, `routes/sitl.py`'s `model_validate`, is P16-M4's).
  Seen: `:129-141`; the docstring `:123-127` names `FileNotFoundError` and `RunUnreadable` only, and any other `OSError` from `:129` (a permission failure) escapes the same way.
  Expected: the three distinguishable situations the route docstring declares, separated by code.
  How found: repro_unit C9: a file beginning `\xff\xfe` → `read_run` raised `UnicodeDecodeError`, `isinstance RunUnreadable=False`, `isinstance ValueError=True`; a document `{"timelines": {}}` → `read_run` RETURNS it.
  Intake: C9 / C14 / C28.
  Suggested disposition: fix-now.

- [P16M1-08] S1 bug | backend/app/sitl/run.py:1004@e8ccccb | safety-critical: yes
  Claim: `run_case`'s handler is narrower than the write path's exceptions: `struct.error` and `OverflowError` from `write_symbol` escape `run_case` and then the task's `except AdsClientError` at `:1085`, so one such write loses the whole batch — including the results file for cases that already wrote — to `ERR_JOB_FAILED`.
  Seen: `:1004` `except (AdsClientError, SitlStepError)`; `check_value` at `:629` catches `(struct.error, OverflowError, TypeError)` for exactly this reason and the write itself does not.
  Expected: the case becomes `error` and the batch carries on, as `:993-998`'s docstring promises for "a failure at run time".
  How found: repro_unit C21: `REAL.encode(1e39) -> OverflowError`, `INT.encode(40000) -> struct.error`, `REAL.encode('x') -> struct.error`, none an `AdsClientError`; `run_case` with a connection stub whose `write_symbol` raises `struct.error` PROPAGATED it. Reachability is low — `check_batch` pre-validates the batch — and the case is a declared type changing between `resolve_types` and the write (a TwinCAT online change mid-run).
  Intake: C21.
  Suggested disposition: fix-now.

- [P16M1-09] S3 record-drift | docs/decisions/0144-p16-gs-gate-a-run-executes-only-approved-cases-the-deploy-inventory-bounds-it-every-value-is-checked-before-the-first-write-and-opus-executes.md:174@e8ccccb | safety-critical: yes
  Claim: Signed zero passes both gates and writes different bytes than were approved, so the record's "the one pair that survives both ... encodes to identical bytes on the wire, so there is nothing to refuse" and `run.py:331`'s "the gap is closed rather than ignored" both overstate the closure.
  Seen: `approved_or_refuse` compares with `==` (`:342`); `check_value`'s float arm accepts any finite number; `json.loads('-0.0')` is `-0.0` and `value: Any` preserves it.
  Expected: the sentence corrected, or sign-aware equality in the float arms. The practical hazard is negligible (IEC 61131 compares `-0.0 = 0.0`); the prose is load-bearing for later blocks.
  How found: repro_unit C19: approved `0` and `0.0` against posted `-0.0` → `==: True`, `check_value: None`, bytes `00000000` vs `00000080`, `differ: True`.
  Intake: C19.
  Suggested disposition: record-only.

- [P16M1-10] S4 test-gap | backend/tests/test_sitl_run.py:1243@e8ccccb | safety-critical: yes
  Claim: The atomicity pin is a source grep the store's own docstring satisfies, and the test as a whole cannot tell an atomic write from a direct one. **Narrowed from the intake:** its sentence "deleting the call while leaving the docstring keeps the test green" does NOT reproduce — the sibling functional assertions catch a deleted call — but the pin still pins nothing they do not, and atomicity itself is unpinned.
  Seen: `:1243` `assert "os.replace" in RUN_STORE_MODULE.read_text(...)`; `run_store.py` holds `os.replace` at `:101` (docstring) and `:116` (the call).
  Expected: `os.replace` asserted as an `ast.Call` inside `write_run`, or a write observed to go through a sibling.
  How found: repro_unit C36, two in-memory mutations of `run_store.py` run through the test body's own assertions: A, the call deleted — grep pin `True`, functional assertions FAIL (`FileNotFoundError`); B, `path.write_text` directly with no temp and no replace — grep pin `True` AND functional assertions PASS.
  Intake: C36 (narrowed).
  Suggested disposition: fix-now.

- [P16M1-11] S4 test-gap | backend/tests/test_sitl_run.py:1384@e8ccccb | safety-critical: yes
  Claim: `0144` decision 12's lock is never exercised — the four `one_run_per_target` tests call `claim_target` directly and sequentially in one loop — and `asyncio.Lock` binds its loop on the first contended acquire, so a later contention under a different loop raises `RuntimeError` inside the guard that stops two runs driving one PLC.
  Seen: `:1391-1468` sequential direct calls; `gather` and `create_task` occur 0 times in the module; `claim_target` (`:289-299`) has no `await` inside the critical section, so it is already atomic under one loop and a plain dict check would satisfy the tests identically.
  Expected: one contended acquire under the test loop, or the lock removed and the docstring saying why the loop suffices. No live defect today: one loop for the process's life (`0011`).
  How found: repro_unit C32: a contended acquire of the product's `_HOLD_LOCK` under loop A completes; the same under loop B → `RuntimeError: <asyncio.locks.Lock ...> is bound to a different event loop`.
  Intake: C32 / C37.
  Suggested disposition: candidate.

- [P16M1-12] S4 test-gap | backend/tests/test_sitl_deploy.py:1231@e8ccccb | safety-critical: yes
  Claim: The re-aimed deploy test submits a real run against the SESSION job store through a bare `TestClient(app)` that is never entered, asserts the row is leasable, and removes nothing — a controller-writing job left queued for whichever later test first starts the lifespan worker, under whatever `ROUTER_TCP_PORT` that test set.
  Seen: `:1231` `client = TestClient(app)`; `:1260-1264` `leasable = ... task_name ...; assert leasable == "sitl_run", "DEF-63: a row no worker can lease"`; `conftest.py:14` sets one `mkdtemp` data directory for the whole session, so `jobs.db` is shared and never cleared. Only the absence of an approved case set stops the row going past the approval gate when it runs.
  Expected: the row driven to a terminal state inside the test, or cancelled before it returns.
  How found: `git grep -n -e 'DEF-63: a row no worker' -- backend/` → exactly one hit, `test_sitl_deploy.py:1264`; targeted read `:1222-1264`. **The brief located this test in `test_sitl_run_route.py`, which is wrong at this base:** that module's counterpart (`:248-289`) enters the lifespan (`with TestClient(app) as live`) and polls to terminal, and it did so at `a9fccf3` too. `test_sitl_deploy.py` is P16-M3's test module — suspected duplicate there. The later-execution consequence is derived from the shared directory, not observed.
  Intake: C38.
  Suggested disposition: fix-now.

- [P16M1-13] S4 test-gap | backend/tests/test_sitl_run.py:1319@e8ccccb | safety-critical: yes
  Claim: The refusal-order proof omits two of the stages the order depends on — the pre-flight (route-level; `drive()` calls the task) and `claim_target` — and its six are not the docstring's six.
  Seen: stages driven at `:1335-1373`: guard, approval, digest, deploy, inventory, value; the module docstring (`run.py:13-43`) numbers interlock, approval, digest, deploy binding with the inventory inside it, declared types, one run per target. The closing `assert wire.variable_writes == []` at `:1375` is P16M1-05's blind assertion. Compounds P16M1-15.
  Expected: a stage per refusal the docstring numbers, or the docstring renumbered to what the test drives.
  How found: read.
  Intake: C8.
  Suggested disposition: fix-now.

- [P16M1-14] S4 test-gap | backend/tests/test_sitl_run.py:1093@e8ccccb | safety-critical: yes
  Claim: The zero-cycle short-circuit is claimed in a comment and asserted nowhere: `:1092` reads "A wait of nothing costs nothing, and reads the counter zero times" above a bare `run.wait_cycles(connection, clock, 0)`, and the test discards the wire (`:1082` `double, _wire = running`), so nothing counts reads.
  Seen: the guard is `run.py:789` `if cycles <= 0: return`.
  Expected: `wire.frames` counted either side of the call.
  How found: repro_unit C40: with the guard, a counting connection sees 0 reads; with the guard removed in an in-memory copy of `wait_cycles`, 2 reads and a normal return — nothing in the test would notice.
  Intake: C40.
  Suggested disposition: fix-now.

- [P16M1-15] S2 contract-drift | backend/app/sitl/run.py:39@e8ccccb | safety-critical: yes
  Claim: The module states the position of one refusal twice and both statements are wrong and disagree with each other: the docstring numbers "one run per target" as refusal 6, last (`:39-43`), while the code claims the target at `:1047`, SECOND, after the interlock (`:1043`) and before the approval gate (`:1050`); and the `_HELD_TARGETS` comment says the set is "claimed before the first refusal check" (`:270`), which is also false — `require_simulation_target` is the first refusal and runs before the claim.
  Seen: as cited. The behaviour is fine — claiming early is strictly safer — and the docstring says the order IS the safety argument, which is why the description matters.
  Expected: the prose to say what the code does.
  How found: read; line cites.
  Intake: C30.
  Suggested disposition: fix-now.

- [P16M1-16] S2 contract-drift | backend/app/routes/sitl.py:711@e8ccccb | safety-critical: yes
  Claim: `_refuse_unreachable_or_stopped`'s docstring names its own callee as a caller ("Two callers: this module's run path, and `_refuse_unreachable` above"); it has exactly one caller.
  Seen: census — `:671` def `_refuse_unreachable`; `:695` def `_refuse_unreachable_or_stopped`; `:715` `_refuse_unreachable(report)` INSIDE it (the callee); `:793` the deploy path calls `_refuse_unreachable`; `:893` the ONLY caller. The intake filed this under `run.py`'s prose; the helper lives in `routes/sitl.py`, P16-M4's module — suspected duplicate there.
  Expected: "one caller", which the superseded docstring said correctly.
  How found: `git grep -n -e '_refuse_unreachable' -- backend/` (six lines); targeted read `:695-716`.
  Intake: C5.
  Suggested disposition: fix-now.

- [P16M1-17] S2 contract-drift | backend/app/sitl/run.py:856@e8ccccb | safety-critical: yes
  Claim: The `# pragma: no cover - refused by check_names upstream` names a guard that structurally cannot see the case, and the intake's replacement guard is not the real one either: `check_names` iterates `case_variables`, which drops a step whose `var` is `None` (`:540`), and the case is unreachable because the MODEL refuses it — `SitlStimulusStep(type="write", var=None)` fails validation — so `read_document`'s `model_validate` (`case_store.py:228`) refuses a hand-edited set before a run sees it.
  Seen: `:856`; `:540`; the intake's "check_case at `cases.py:388`" is the draft-time check and its "a hand-edited approved set is the way in" does not reproduce.
  Expected: the pragma to name the model validator, or no pragma.
  How found: repro_unit C31: constructing the step raised `ValidationError` (a `model_validator` in `cases.py:118`/`:134`, P16-M3's file — reproduced, not read). Behaviour is safe; the stated reason is wrong in a different way than the intake stated.
  Intake: C31 (narrowed).
  Suggested disposition: fix-now.

- [P16M1-18] S1 bug | backend/app/sitl/run_store.py:114@e8ccccb | safety-critical: yes
  Claim: `write_run` has no `try/finally`, so a failure in `write_text` or `os.replace` strands `<job_id>.json.tmp` in the accumulating producer nothing cleans.
  Seen: `:114-116`; `inspect.getsource(write_run)` contains neither `try:` nor `finally`. The caller (`run.py:1103`) catches `OSError` and reports honestly; only the debris is left.
  Expected: `finally: temp_path.unlink(missing_ok=True)`.
  How found: repro_unit C29: `os.replace` forced to raise → `write_run` raised `OSError` and `job-r.json.tmp` was left on disk.
  Intake: C29.
  Suggested disposition: fix-now.

- [P16M1-19] S1 bug | backend/app/sitl/run.py:1084@e8ccccb | safety-critical: yes
  Claim: Two cases sharing an id reach a run; `timelines[case.id] = timeline` overwrites the first case's timeline; both results carry the same `timeline_ref`; neither `write_reviewed` nor `SitlCaseSet` refuses the duplicate.
  Seen: `:1084`; `run_store.timeline_ref(job_id, case.id)` at `:1012`; `case_store.write_reviewed` (`:152-180`) "makes no refusal of its own".
  Expected: the API to refuse what the page refuses (`0152` decision 2), or the timeline keyed so nothing is lost.
  How found: repro_live DEF-67: `write_reviewed` accepted two cases with id `CASE-001`; the run produced `[('CASE-001', 'pass', ref/CASE-001), ('CASE-001', 'fail', ref/CASE-001)]`; `timelines` has ONE key holding the SECOND case's entries (`wrote False ...; read False ... not met`); two writes on the wire. The page half is P16-M7's; `replay.py`'s `case_id(1)` is P16-M3's.
  Intake: DEF-67.
  Suggested disposition: DEF-67.

- [P16M1-20] S2 contract-drift | backend/app/sitl/case_store.py:31@e8ccccb | safety-critical: yes
  Claim: Stale prose that names the executor as future work: `case_store.py:31-33` ("`load_approved` ... has no caller in this version: the run executor ... is `P16-G`'s") and `:246` ("No caller until `P16-G`"); `interlock.py:39` ("no executor (`P16-G`)"). `interlock.py:313` also names `P16-G` and is true (present tense). `deploy.py:17` is P16-M3's.
  Seen: `run.py:75` imports `case_store` and `:1050` calls `approved_or_refuse` → `load_approved`.
  Expected: prose that says the caller exists.
  How found: `grep -c -e 'P16-G'` → 2 and 2 (F9); each line read.
  Intake: 0145-SO2.
  Suggested disposition: fix-now.

- [P16M1-21] S5 smell | backend/app/sitl/run.py:563@e8ccccb | safety-critical: yes
  Claim: `check_names` is exact-string membership in `record.resolved` with no qualification normalisation, so a bare identifier bound by a promoted replay case is refused against a scope-qualified inventory on the happy path — `DEF-69`'s executor half. The refusal is correct for this module; the seam is upstream.
  Seen: `:558-563`.
  Expected: `DEF-69`'s owner (P16-M3) decides where qualification happens.
  How found: read.
  Intake: DEF-69.
  Suggested disposition: record-only.

- [P16M1-22] S2 contract-drift | backend/app/sitl/interlock.py:13@e8ccccb | safety-critical: yes
  Claim: The interlock's module docstring says "the two call sites are in `routes/sitl.py`"; there have been three since `P16-D` — `preflight_sitl`, `deploy_sitl`, `run_sitl` — and the guard's own pin says so.
  Seen: `:13-14`; `test_sitl_interlock.py:659-682` asserts exactly three and its docstring reads "Amended at `P16-D` from two to three".
  Expected: three.
  How found: read; the pin's docstring.
  Intake: none.
  Suggested disposition: fix-now.

- [P16M1-23] S3 record-drift | backend/app/sitl/run_store.py:13@e8ccccb | safety-critical: yes
  Claim: The store's docstring closes "`PROGRESS.md`'s standing obligation says **seven**"; the board's obligation now names an eighth producer.
  Seen: `PROGRESS.md:1269-1270` — "**Moved 7 → 8 at `P16-H`, 2026-09-04, by `0150` decision 1**"; `P16-H` added the producer (intake register `0150`-SO3, whose count P16-M4 owns).
  Expected: the docstring to cite what the board says, or not cite it.
  How found: `grep -n -i -E 'seventh|eighth' PROGRESS.md`.
  Intake: none (adjacent to 0150-SO3).
  Suggested disposition: fix-now.

- [P16M1-24] S5 smell | backend/app/sitl/run.py:1006@e8ccccb | safety-critical: yes
  Claim: `run_case`'s error entry is stamped `0.0` rather than the simulation time at which the case stopped, so the one entry that explains an `error` sorts before every entry that preceded it.
  Seen: `:1006` `_entry("error", 0.0, ...)`; every other entry carries `elapsed_ms(...)`.
  Expected: the last known stamp, or the reason the clock could not be read.
  How found: read.
  Intake: none.
  Suggested disposition: candidate.

- [P16M1-25] S5 smell | backend/app/sitl/run.py:487@e8ccccb | safety-critical: yes
  Claim: `_verified_records` guards the manifest read (`_read_deploy_record`, `:455-457`) but not `root.iterdir()` (`:481`) or `path.stat()` (`:487`); an `OSError` there escapes `deploy_for` and the task, which has no handler for it, to `ERR_JOB_FAILED`.
  Seen: as cited. Reachable only if a staging folder vanishes between the read and the stat; nothing in the product deletes one.
  Expected: the same `OSError` guard the read has.
  How found: read.
  Intake: none.
  Suggested disposition: candidate.

**Coverage.** Read whole: `run.py` (1150), `interlock.py` (379), `preflight.py` (316),
`case_store.py` (272), `run_store.py` (154), `__init__.py` (48), `test_sitl_run.py` (1645),
`test_sitl_interlock.py` (1055), `test_sitl_run_route.py` (489); at their bounds:
`ams.py:689-770`, `executor.py:1-60`. Targeted reads outside the read set, each for one
intake item: `test_sitl_deploy.py:1222-1270` (C38), `routes/sitl.py:695-716` (C5),
`ads_client.py:148-200`, `:270-285`, `:397-421` (C27's raise site and the close shape);
`cases.py` and `PROGRESS.md` by grep only. Not read: `ads_client.py`, `ams.py` outside the
bound, `deploy.py`, `cases.py`, `replay.py`, the routes. `preflight.py` and
`test_sitl_interlock.py` produced no finding. Nothing was fixed.

## P16-M2 — the wire: ADS client, AMS framing, PlcType, the simulator

Base `fe18f72`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers — the operator's standing order at the `P16-M` gate (`0160`), stated rather than
re-put. Probes ran from one scratchpad script, `probe_wire.py`, against the imported modules
with no listener opened and nothing run under pytest: every request frame the client encodes
was handed to the simulator's `respond()` directly and the reply decoded by the client, so the
two implementations were checked against each other without a socket. The tree stayed clean
throughout (`git status --porcelain` empty before and after). Its output is pasted whole into
`v2-p16m2-review-wire.txt`; "probe B", "probe E" below name its sections.

The intake's two halves owned here — C39's encode half and C35's transport half — both
reproduce, and C35 reproduces wider than the intake stated. Eight findings beyond the intake
follow them: three on the product client, five on the simulator or the client's constants.
What did NOT turn up, stated so the gate can read the absence: every one of the 48 `struct`
format strings across the five code files and the recorder carries the `<` marker (probe A);
the ten PLC types agree between `ams.py` and `symbols.py` in name, size, format and ADST id;
every client `encode_*` through the simulator's handler decodes with the client's `decode_*`
(probe G, ten types, both system symbols); the handle path — `get_handle`, `read_by_handle`,
`write_by_handle`, `read`, `write`, `read_write`, `write_control` — has no caller under
`backend/app/` outside `read_symbol`/`write_symbol` themselves and the pre-flight's two reads
(`git grep` census); and the interlock's `host` grammar is four decimal octets
(`interlock.py:84-87`, `:160-171`, by grep), so `is_loopback_host`'s `AddressValueError` is
unreachable from the product.

- [P16M2-01] S1 bug | backend/app/sitl/ams.py:708@fe18f72 | safety-critical: yes
  Claim: `PlcType.encode` substitutes `?` for every character outside windows-1252 (`errors="replace"`), so the bytes written to a controller are not the bytes of the approved text, with no error at any layer of the wire — C39's encode half.
  Seen: `:708` `text.encode(STRING_ENCODING, errors="replace")[: self.length]`; `wire_name` at `:614` does the same to a symbol NAME, so a name outside the code page is looked up as `?` (a `0x710`, harmless). The other five `errors="replace"` sites (`:536`, `:677`, `:678`, `:679`, `:717`) are decodes and face the product, not the controller; `:717` is the mirror — the five bytes windows-1252 leaves undefined (`0x81 0x8D 0x8F 0x90 0x9D`) read back as U+FFFD and re-encode as `?`, so a value the PLC holds can neither be shown nor written back as itself. The simulator's codec (`symbols.py:106`) substitutes identically, so the double holds exactly what a runtime would and no test against it can see the loss; both wire test modules feed only cp1252-representable text (`Hallo Welt`, `Servus`, `Grüße`).
  Expected: `0144` decision 2 — byte for byte. A strict encode raises `UnicodeEncodeError` at the codec, which is where the fact is known first.
  How found: probe B: `string_type(20).encode('ab日d')` → `61623f64…`, four CJK → `3f3f3f3f…`, `wire_name('MAIN.s日')` → `4d41494e2e733f00`; a strict encode of the same text raises; client and simulator bytes equal. Probe G, end to end through `respond()`: written `'ab日d'`, read back `'ab?d'`, table holds `'ab?d'`. `run.py:615`'s length check with `errors="replace"` is P16-M1's half (`P16M1-02`).
  Intake: C39.
  Suggested disposition: fix-now.

- [P16M2-02] S4 test-gap | backend/tests/test_sitl_run.py:374@fe18f72 | safety-critical: yes
  Claim: The `Wire` recorder's `variable_writes` is an allowlist of ONE `(command, index group)` pair, and the transport makes it blind two ways: a `WriteControl` can never match (C35), and neither can a `Write` to any index group but `0xF005` — a raw PLC memory write (`0x4020`, `0x4040`) is recorded and then filtered out exactly as a handle release is.
  Seen: `:374-378` keep `frame == (CMD_WRITE, IG_SYM_VALUE_BY_HANDLE)`; the recorder at `:393-400` reads the group only when the payload is 12 bytes or more (`:397`) and appends the frame (`:399`) before the double answers (`:400`). `encode_write_control_request` is `struct.Struct("<HHI")`, 8 bytes (`ams.py:458`, `:578-580`), so a bare `WriteControl` lands as `(5, -1)`; one carrying 4 data bytes lands as `(5, <ads_state | device_state << 16>)`, a number that is not a group. The simulator HONOURS the command: `_on_write_control` (`server.py:542-557`) sets `_ads_state` and `advance` (`:288-289`) returns without a cycle in any state but `RUN`, so the blindness is consequential on the double, not only on a runtime. A `Write` on `0x4020` is refused by the double with `0x702` (`server.py:535`) — but the recorder records the REQUEST, and a runtime serves those groups. `test_sitl_deploy.py`'s recorder (`:245-263`, P16-M3's module) is a denylist over command ids and asserts `0x0003 not in seen and 0x0005 not in seen` (`:1116`); this module narrowed that to one pair for the stated reason that `release_handle` writes `0xF006` on every typed read (`:365-372`), and the narrowing is what opened both holes.
  Expected: every `CMD_WRITE` whose group is not `IG_SYM_RELEASE_HANDLE`, plus every `CMD_WRITE_CONTROL`, counted as a controller write; or the deploy module's command-id denylist with `0xF006` excused.
  How found: probe E, the recorder's classifier re-expressed over eight hand-framed requests: `frames [(3, 61445), (3, 61446), (2, 61445), (9, 61443), (5, -1), (5, 6), (3, 16416), (3, 16448)]`, `variable_writes [(3, 61445)]`. Probe F, `respond()` with no listener: `WriteControl(STOP)` → `WriteAck`, `ads_state 6`, `advance(5)` leaves the cycle at 3; `Write 0x4020` → `AdsError 0x702` while the recorder would hold `(3, 16416)`. P16M1-05 holds the five assertion sites and the live drive.
  Intake: C35.
  Suggested disposition: fix-now.

- [P16M2-03] S1 bug | backend/app/sitl/ams.py:728@fe18f72 | safety-critical: yes
  Claim: A `REAL` round trip through the codec changes almost every decimal literal a person would approve — `0.1` reads back as `0.10000000149011612` — and the executor's no-tolerance arm compares that reading to the approved literal with `==`, so a `REAL` expectation without a `tolerance` can never be met unless its value happens to be exactly representable in binary32.
  Seen: `REAL = PlcType("REAL", 4, "<f", …)` at `:728`; `struct.pack("<f", 0.1)` rounds to the nearest single and `struct.unpack` widens it back to a double that is not `0.1`. `run.py:900-909` (`_met`, P16-M1's module, by targeted grep for this one entry): with no tolerance, `return bool(observed == expected)` at `:909`. `LREAL` is exact. Both wire test modules choose only binary32-exact `REAL` values — `0.5`, `2.25` (`test_sitl_ads_client.py:812`), `1.5` (`test_ads_simulator.py:855`) — so no test in either exercises a lossy value.
  Expected: the comparison to normalise the approved literal through the symbol's own codec before comparing (`plc_type.decode(plc_type.encode(expected))`), or a `REAL` expectation without a tolerance refused at approval. The codec itself is correct; the consequence is a comparison against a value the wire cannot carry.
  How found: probe C2: `0.5 1.5 2.25` round-trip equal; `0.1 0.2 0.3 2.3 21.7 100.1 3.14 0.001` all `False`; `LREAL 0.1 2.3 21.7` all `True`. Probe G, end to end through `respond()`: `MAIN.rReal` written `0.1`, read back `0.10000000149011612`, `== approved: False`. The P16-M1 section carries no entry on this (grep of its section for `REAL`, `float32`, `round trip`).
  Intake: none.
  Suggested disposition: fix-now.

- [P16M2-04] S2 contract-drift | backend/app/sitl/ams.py:225@fe18f72 | safety-critical: yes
  Claim: `AdsClientError`'s docstring — "Base class for everything the client raises" — is false in both directions the intake already met: `write_symbol` lets `struct.error` and `OverflowError` out of `PlcType.encode` (C21's transport half), and `connect_to_router` raises `OSError` by design (C27's transport half), which the client's own test pins as the contract.
  Seen: `:224-225`; `ads_client.py:375-383` `write_symbol` encodes inside a `try` whose `finally` releases the handle and catches nothing; `:148-152` `connect_to_router` "Raises `OSError` … exactly as the standard library does"; `test_sitl_ads_client.py:1017-1020` asserts `OSError` escaping `open_ads_connection`, so a fix to C27 inside the client would fail that pin — the fix is the caller's, as P16M1-06 says, or the pin moves with it. `encode_write_control_request(70000)` is a bare `struct.error` too.
  Expected: the sentence to say what is true, or `write_symbol` to wrap the codec's three exceptions (`struct.error`, `OverflowError`, `TypeError` — the set `check_value` already names, `run.py:629` per P16M1-08) as `AdsClientError`, which would let `run_case`'s existing `except AdsClientError` catch C21 at its source.
  How found: probe D: `connect_to_router('127.0.0.1', <closed port>)` → `ConnectionRefusedError`, `is_AdsClientError=False`, `is_OSError=True`; probe C: `REAL.encode(3.5e38)` → `OverflowError`, `INT.encode(32768)` → `struct.error`, `REAL.encode('x')` → `struct.error`, none an `AdsClientError`; `AdsClientError.__mro__` is `Exception` only.
  Intake: C21 / C27 (their transport half; P16M1-08 and P16M1-06 hold the executor half).
  Suggested disposition: fix-now.

- [P16M2-05] S5 smell | backend/app/sitl/ams.py:704@fe18f72 | safety-critical: yes
  Claim: The codec's refusals are uneven: every integer type refuses an out-of-range value with `struct.error`, but a `STRING` over its declared length is silently truncated, a `REAL` below the smallest denormal is silently `0.0`, and `BOOL` accepts any Python value at all (`'False'` encodes as `01`) — so the encoder is only as safe as the check in front of it.
  Seen: `:706-710`; `check_value` (`run.py:590-634`, P16-M1's module, by grep) refuses each of these upstream — `:613` str-only for `STRING`, `:615` the encoded length, `:625` bool-only for `BOOL`, `:630` finite-number-only for reals — so nothing reaches the codec today that it would mishandle. The simulator's test pins truncation as the specified behaviour for the double (`test_ads_simulator.py:992-1003`), which is right for a fake PLC receiving bytes and is the same code in the product's encoder.
  Expected: defence in depth — the product codec refusing what the guard refuses, so a future caller of `write_symbol` that skips `check_value` cannot write a truncated string or a truthy `BOOL`.
  How found: probe B: `string_type(5).encode('abcdefgh')` → `616263646500`, no error; probe C: `REAL.encode(1e-46)` → `00000000`; `BOOL.encode('x')`, `BOOL.encode('False')`, `BOOL.encode(2)` → `01`; `INT.encode(True)` → `0100`.
  Intake: none.
  Suggested disposition: candidate.

- [P16M2-06] S3 record-drift | backend/tools/ads_simulator/protocol.py:185@fe18f72 | safety-critical: no
  Claim: The two "implementations of one specification" disagree on the ADS state universe: the client names twenty states (`ADS_STATE_NAMES`, `0`–`19`, pinned as "the documented twenty" at `test_sitl_ads_client.py:622-648`), the simulator's `ADSSTATE_MAX = 16` refuses `STOPPING`, `INCOMPATIBLE` and `EXCEPTION` with `0x70B` (pinned with the literal `17` at `test_ads_simulator.py:1304-1311`), and it accepts `INVALID` (`0`) and `POWERFAILURE` (`9`) as states a `WriteControl` may set.
  Seen: `protocol.py:166-185` stops at `RECONFIG`; `ams.py:147-189` continues to `EXCEPTION`. P16-C fixed the double's table, P16-D widened the client's, and neither record reconciled them. A pre-flight report for a target in `EXCEPTION` (`ads_state_name`, `ams.py:192`; the "not RUN" guidance, `preflight.py:307`) therefore cannot be driven over the wire against the double.
  Expected: one table, or the double refusing what a runtime refuses rather than a numeric bound.
  How found: probe F through `respond()`: `WriteControl(16)` → `WriteAck`; `17`, `18`, `19` → `AdsError 0x70B`; `0` and `9` → `WriteAck` and `ads_state` follows.
  Intake: none.
  Suggested disposition: record-only.

- [P16M2-07] S5 smell | backend/tools/ads_simulator/symbols.py:292@fe18f72 | safety-critical: no
  Claim: The double stores a written value DECODED and re-encodes it on read, so what it hands back is not always the bytes it was given: a `BOOL` written as `02` reads back `01`, bytes after a `STRING`'s first NUL are dropped, and a `STRING` of `length + 1` non-NUL bytes reads back truncated to `length` plus a NUL — where a runtime returns the bytes it holds.
  Seen: `write_bytes` `:292` `symbol.value = symbol.plc_type.decode(raw)`; `read_bytes` `:282` `symbol.plc_type.encode(symbol.value)`. No product consequence today: the client decodes at the first NUL (`ams.py:717`) and reads any non-zero `BOOL` byte as `True`. `NaN` payload bits survive (probe H), so this is the two hand-encoded types only.
  Expected: none required; recorded so a drill that reads bytes back off the double is not mistaken for a drill against a runtime.
  How found: probe H: `BOOL 02 → 01`; `'abc' NUL 'XYZ' …` → `616263` then NULs; `41` × 21 → `41` × 20 + `00`.
  Intake: none.
  Suggested disposition: record-only.

- [P16M2-08] S5 smell | backend/tools/ads_simulator/server.py:460@fe18f72 | safety-critical: no
  Claim: The double is lenient where the client is strict, and every test measured the client against the double: `respond()` checks the Net ID, the port and the command id and nothing else — a frame whose AMS `data_length` disagrees with its bytes is served (the client refuses that mismatch at `ads_client.py:311-315`, pinned at `test_sitl_ads_client.py:1069`), a frame carrying the RESPONSE flag is served as a request — and `info_entry` answers `iGroup 0xF005, iOffs 0` for every symbol (`symbols.py:344-348`) where a runtime reports the symbol's memory group and offset, which `test_sitl_ads_client.py:852` pins as `entry.index_group == 0xF005`: a pin of the double's answer.
  Seen: `:464-474`; the product ignores `index_group`/`index_offset` (`ads_client.py:365-383` take the handle path), so the pin protects nothing the client relies on and would fail against a runtime — `P16-K`'s bench is where that shows.
  Expected: stated, not fixed: the double's leniencies named so the drill's coverage is not overread.
  How found: probe H2 through `respond()`: `Read` with header `data_length=0` and 12 payload bytes → served (`0x710` for the unknown handle); `ReadState` with flags `0x0005` → answered; probe G: `group=0xf005 off=0` for all eleven symbols.
  Intake: none.
  Suggested disposition: record-only.

- [P16M2-09] S5 smell | backend/app/sitl/ads_client.py:301@fe18f72 | safety-critical: yes
  Claim: `request()` verifies a reply by invoke id and declared length only — neither `command_id` nor `state_flags` is checked — and `SymbolEntry.decode` checks neither the three NUL terminators nor `entry_length`; a reply to the right invoke id under the wrong command decodes as the expected shape whenever the sizes agree (a `Write` ack and a `WriteControl` ack are both a bare `Result`).
  Seen: `:300-304`, `:311`; `ams.py:643-680`. No router does this; it is the shape of check the module's own docstring (`ads_client.py:37-44`) describes as "header first" without listing.
  Expected: `reply.command_id == command_id` and the response bit set, beside the invoke id.
  How found: read; probe H2's grep of every `reply.` check in `request()` (four lines, two fields); probe H3: an entry with `X`/`Y`/`Z` where NULs belong and `entry_length 999` decodes to `('MAIN', 'UDINT', '')` without error.
  Intake: none.
  Suggested disposition: candidate.

- [P16M2-10] S5 smell | backend/app/sitl/ams.py:103@fe18f72 | safety-critical: yes
  Claim: Three constants are defined, pinned as literals by the wire test, and referenced by no product code: `AMS_ERR_HOST_UNREACHABLE = 0x1B` (`:103`), `ADS_ERR_INVALID_STATE = 0x712` (`:116`), `AMS_TCP_PORT_CLOSE = 0x0001` (`:59`); the `AmsError` and `AdsError` docstrings (`:229-231`, `:239-241`) list the codes the client acts on and neither of the two.
  Seen: probe I's census over `backend/app/**`: each name occurs once, at its definition; `test_sitl_ads_client.py:591`, `:601` pin the two values.
  Expected: either a use — the first constant's name says what it is for, and the pre-flight's guidance has no sentence for it — or the docstrings to say the table is wider than the handling.
  How found: probe I.
  Intake: none.
  Suggested disposition: candidate.

**Coverage.** Read whole: `ams.py` (770), `ads_client.py` (421), `protocol.py` (406),
`symbols.py` (361), `server.py` (597), `__main__.py` (137), `__init__.py` (103) — 2,795
lines, F1; `test_sitl_ads_client.py` (1780), `test_ads_simulator.py` (1776) — 3,556 lines,
F2; `test_sitl_run.py:340-420` for the recorder alone. Targeted reads outside the read set,
each for one entry and named in it: `test_sitl_deploy.py:240-275` and `:1085-1120` (the
sibling recorder, P16M2-02); `run.py`, `interlock.py` and `preflight.py` by grep only
(`check_value`'s arms and `_met`'s `==` for P16M2-03 and -05, the `host` grammar for the
non-finding above, the pre-flight's two client calls for the handle-path census). Not read:
`run.py` beyond `:340-420`, `deploy.py`, `staging.py`, `cases.py`, the routes. `__main__.py`
and `__init__.py` produced no finding. Nothing was fixed.

## P16-M3 — deploy, staging, cases, replay, the two new prompts

Base `804f58b`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers -- the operator's standing order at the `P16-M` gate (`0160`), stated rather than
re-put. Probes ran from one scratchpad script, `probe_pipeline.py`, plus a one-check
addendum, `probe_c2b.py`, against the imported modules: no provider, nothing served, nothing
under pytest, the fixture under `testdata/scope/` read and never written, and every store
call redirected to a temporary data directory. The tree stayed clean throughout
(`git status --porcelain` empty before and after). Both outputs are pasted whole into
`v2-p16m3-review-pipeline.txt`; "probe A", "probe E" below name their sections.

The five intake items owned here all reproduce, and two reproduce wider than the register
states: `DEF-69` is the drafter's seam as much as the replay's, and it has a second axis --
nesting -- that neither module names. `0149` SO-1's two questions are each answered below
in writing (`P16M3-05` and `-21` for the time model, `-20` for the egress). What did NOT
turn up, stated so the gate can read the absence: the untrusted-content declaration is in
both RENDERED prompts, before the material it governs, and a code section spelled inside a
column header or a requirement vouches for nothing (`P16M3-22`); the deploy watch's
recorder (`test_sitl_deploy.py:245-263`, `:1115-1116`) is a command-id denylist with an
allowlist assertion beside it, so there is no third copy of the one-pair pattern
`P16M2-02` found; the deploy binding's path guard (`run.py:444-450`: an id regex, both
sides `resolve()`d, the parent checked -- a safety-critical surface, read and flagged,
nothing found) and the replay's (`replay.py:258-323`, both sides `resolve()`d, called at
the route AND again inside the task, `routes/sitl.py:1373` and `:1249` by grep, so a folder
de-registered between the two is honoured) hold as their docstrings say; the deploy asks the
guard for the capability again immediately before its one connection (`deploy.py:332`), and
its import allowlist is held by AST; the staleness the brief asked about is the safe
direction -- a re-ingest without a redeploy leaves the OLD inventory bounding a run, and the
controller still runs the old program, so a case naming a new variable is refused rather
than written; and the error-code census in `replay.py:168-172` is right (seventeen here,
three at the route, twenty with `ERR_REPLAY_EMPTY_WINDOW`).

- [P16M3-01] S1 bug | backend/app/sitl/replay.py:1093@804f58b | safety-critical: yes
  Claim: `DEF-69` reproduces import-only at this base: the candidate list, both deterministic arms and `check_mappings` accept and produce BARE names -- and ST keywords and pin names with them, since `code_identifiers` is every `[A-Za-z_]\w*` token the masked code contains -- while `check_names` is exact-string membership over `<POU>.<var>`, so the case a happy-path import builds is refused before the first write.
  Seen: `identifiers_for` returns `code_identifiers(code_shown(prompt))` (`:1116`; `_ST_WORD` at `formalize.py:166`); the route shows the model `sorted(identifiers)` as the candidate list (`routes/sitl.py:1294`, by grep); `match_columns` binds `var=column` (`:710`) and `var=candidates[0]` (`:715`) from that same bare set; `inventory_from_staged` names `f"{prefix}.{name}"` (`staging.py:399`); `check_names` tests `name in resolved` (`run.py:558-563`, `P16M1-21`). The register's own measurement (`job-17e450f1`) is this path on the installed product.
  Expected: the register's three candidate fixes, any one: qualified candidates shown to the model; a bare mapping qualified against the deploy inventory at promote; a refusal at promote where the message can still say what to type. The keyword leak wants `code_identifiers` minus the ST reserved words either way.
  How found: probe A: `code_identifiers(PROGRAM MAIN ...)` holds `BOOL`, `TRUE`, `IF`, `VAR`, `PROGRAM`, `Q`, `MAIN`, `nCount`; `match_columns` binds `nCount`, `MAIN.nCount`, `BOOL`, `TRUE` and `Q` all `exact`; `check_names('nCount')` -> `ERR_SITL_RUN_VAR_NOT_DEPLOYED` *"declares no such variable"*, `check_names('MAIN.nCount')` -> accepted; a two-column log (`nCount`, `MAIN.bRunning`) builds `CASE-001` with setup `[('nCount', 1), ('MAIN.bRunning', False)]` and is refused at `nCount` (A7/A8).
  Intake: DEF-69.
  Suggested disposition: fix-now.

- [P16M3-02] S1 bug | backend/prompts/sitl_cases.md:128@804f58b | safety-critical: yes
  Claim: The drafter has the same seam, so `DEF-69` is not the replay's alone: the prompt orders the model to spell every `var` "exactly as the code spells it", a `PROGRAM` spells its own variables bare, `check_case` accepts the bare form, and `check_names` refuses it at run.
  Seen: `:128-134` ("Do not rename, flatten, abbreviate or normalise anything"); `_unseen_segments` (`cases.py:311-321`) accepts any name whose segments appear; `test_sitl_cases.py:176-186` pins `bStart`/`bRunning` bare as THE well-formed case, and `:441-452` pins the dotted form beside it; nothing between `promote` and `approved_or_refuse` qualifies a name; the inventory's prefix rule is `staging.py:408-411`.
  Expected: the prompt to teach `<PROGRAM>.<var>` for program-scope names (the candidate-list fix in `-01` has no counterpart here: the drafter is shown code, not a list), or the same promote-time qualification the register proposes for the replay, applied to `POST /sitl/cases`.
  How found: probe A9: a drafted case naming `nCount` (bare) and `fbPump.Q` (nested) passes `check_case` with `[]` problems; probe A6: both are refused by `check_names`. Read: `sitl_cases.md:128-134` against `staging.py:408-411`.
  Intake: DEF-69 (widened).
  Suggested disposition: fix-now.

- [P16M3-03] S1 bug | backend/app/sitl/staging.py:396@804f58b | safety-critical: yes
  Claim: `DEF-69` has a second axis the register does not name: the inventory lists declared names ONE level deep (`MAIN.fbPump`, type `FB_Pump`) and never a member, while both prompts' own examples are members (`fbVfd.bEnable`, `tonDebounce.Q`, `fbInterlock.bTripped` at `sitl_cases.md:80`, `:86`, `:132`, `telemetry_replay.md:122`) and `_unseen_segments` blesses any dotted path whose segments appear (`0113` decision 5) -- so every case that touches a function-block or structure member is refused at run as *"declares no such variable"*, although the runtime holds `MAIN.fbPump.Q` as a symbol and the deploy simply never asks it.
  Seen: `_entries` emits one entry per declared name (`:396-401`); `_probe` asks `symbol_info` for inventory names only (`deploy.py:337-339`); `check_names` derives `declared` from `record.inventory` (`run.py:560`); `test_sitl_deploy.py:750-751` pins `PRG_Fixture.fbPump` with type `FB_Pump` and `:769` pins `FB_Fixture.nInsideBlock` absent, which is correct for a declaration scan and is exactly the gap.
  Expected: a member-aware inventory (the runtime's symbol table answers `symbol_info` for `MAIN.fbPump.Q`), or `check_names` accepting a name whose longest resolved prefix is an inventory entry of a structured type -- a decision for the gate, since it widens what a run may write.
  How found: probe A6: `check_names('MAIN.fbPump.Q')` and `check_names('fbPump.Q')` both `ERR_SITL_RUN_VAR_NOT_DEPLOYED`; probe A3: `_unseen_segments('MAIN.fbPump.Q')` is `False` (accepted).
  Intake: DEF-69 (family).
  Suggested disposition: fix-now.

- [P16M3-04] S1 bug | backend/app/sitl/replay.py:615@804f58b | safety-critical: yes
  Claim: `ReplayMapping.how` is an open `str` on the wire model the model's reply validates into, and the route passes the model's mappings through unchanged, so a reply carrying `how: "confirmed"` lands in the import result as a confirmed mapping -- and the page's promote control, which `0152` decision 3 (safety-critical) makes inert until every mapping reads `confirmed`, is unlocked by the model's own say-so.
  Seen: `:615` `how: str` with the four values named in a comment and enforced nowhere; `ReplayMappingReply.mappings: tuple[ReplayMapping, ...]` (`:625`); `propose_mappings` returns `reply` as validated (`:876`); `routes/sitl.py:1323-1327` (targeted read, named in Coverage) appends `item for item in reply.mappings if item.column in still_open` with no re-stamp; the board's `P16-I4` row states `routes/sitl.py:1133` is *"the only producer of `how: "confirmed"`"*, which this makes false. The prompt's "`how` is always the string `"model"`" (`telemetry_replay.md:124`) is an instruction to untrusted output.
  Expected: the reply model to type `how: Literal["model"]` (the wire model can keep the four), or the route to write `how="model"` onto every accepted proposal. The page's half -- what the promote gate reads -- is `P16-M7`'s and is forward-appended there.
  How found: probe C4: `ReplayMappingReply.model_validate({"mappings": [{"column": "c", "var": "bRunning", "how": X}]})` validates for `X` in `model`, `confirmed`, `exact`, `normalized`, `anything`.
  Intake: none.
  Suggested disposition: fix-now.

- [P16M3-05] S1 bug | backend/app/sitl/replay.py:1035@804f58b | safety-critical: no
  Claim: `build_case` resets `last_written` for EVERY bound column whenever ANY column changed, so with a deadband a column's accumulated drift is compared against a value that was never written; beside a second column that changes each row, a ramp is never written at all and the controller holds the first sample for the whole replay.
  Seen: `:1035-1036` `for item in bound: last_written[item.column] = ...` inside the `if changes` arm; `_changed`'s docstring (`:917`) says "the last one that was written"; `test_time_axis_honours_a_deadband` (`test_sitl_replay.py:772-781`) is single-column and cannot see it.
  Expected: `last_written` updated only for the columns in `changes`. This is the half of `0149` SO-1's first question that IS a finding: the change-only rule drops something a fault needed, when a deadband is set.
  How found: probe E: column `B` ramps `0.0 -> 3.3` in `0.3` steps, deadband `0.5`; beside a toggling `A` its writes are `[]` and the PLC would hold `0.0`; alone they are `[0.6, 1.2, 1.8, 2.4, 3.0]`.
  Intake: 0149-SO1.
  Suggested disposition: fix-now.

- [P16M3-06] S1 bug | backend/app/sitl/replay.py:576@804f58b | safety-critical: no
  Claim: `_resolve_time_axis` takes the FIRST header whose reduction is in `_TIME_UNITS_MS`, and the table holds the bare keys `t`, `s` and `date`, so a Historian export headed `Date,Time,...` takes `Date` as the axis (every row the same instant, every wait `0`, a whole fault replayed in one scan) and a `T` or `S` column ahead of the time column becomes the axis with the temperature read as milliseconds or seconds.
  Seen: `:533-553` the table; `:576-589` first match wins; `:591-595` the first column when nothing matches (the fixture's `Time` header is the ordinary case and is right).
  Expected: prefer a header that names a unit over one that does not, refuse two candidates rather than choose, and drop the one-letter keys.
  How found: probe D1: `['Date','Time','Level']` -> axis `0`; `['T','Time (ms)','Level']` -> axis `0` at scale `1.0`; `['S','Time_ms']` -> axis `0` at scale `1000.0`; `['Level','Time (ms)']` -> axis `1`.
  Intake: 0149-SO1.
  Suggested disposition: fix-now.

- [P16M3-07] S1 bug | backend/app/sitl/replay.py:415@804f58b | safety-critical: no
  Claim: `_parse_time` tries ISO-8601 before the numeric path even when the header names a numeric unit, so an eight-digit sample that spells a date is read as one, and one that spells a date before 1970 raises `OSError` from `timestamp()` on Windows, which nothing catches -- the import dies `ERR_JOB_FAILED` on a well-formed row.
  Seen: `:425-428` `datetime.fromisoformat(raw)` first, `except ValueError` only; `:429-434` the numeric path after. Python 3.11's `fromisoformat` accepts `YYYYMMDD`. A `us` log at 10 us spacing crosses `10000110` (year 1000, month 1, day 10) inside its eleventh second. Read beside it, not probed: a naive ISO stamp is local time, so a log spanning a DST fall-back is refused as *"goes backwards in time"*.
  Expected: the numeric reading first whenever `scale` is not `None`, and `except (ValueError, OSError, OverflowError)` around the ISO one.
  How found: probe D2: `_parse_time('20240101', 1.0)` -> `1704096000000.0` (2024-01-01), not `20240101.0`; `_parse_time('10000110', 1.0)` -> `RAISED OSError: [Errno 22] Invalid argument`; `0`, `100`, `2000`, `100000`, `1e3`, `1.5` read as numbers.
  Intake: 0149-SO1.
  Suggested disposition: fix-now.

- [P16M3-08] S1 bug | backend/app/sitl/replay.py:510@804f58b | safety-critical: no
  Claim: `csv.Error` is caught around the header read only (`:481-484`); a row that trips the reader inside the loop -- a cell over `csv.field_size_limit()`, 131072 characters -- escapes as a bare `_csv.Error` and the job dies `ERR_JOB_FAILED` instead of `ERR_REPLAY_CSV_MALFORMED`. Beside it: a `;`-delimited log with `,` decimals, which is what a German-locale Scope export is, is refused as not rectangular, with no dialect sniffing anywhere.
  Seen: `:510` `for number, row in enumerate(reader, start=2)` with no `except csv.Error`; `:474` a single `csv.reader` with the default dialect.
  Expected: `except csv.Error` around the loop mapping to `ERR_REPLAY_CSV_MALFORMED`; `csv.Sniffer` or a request-side delimiter as a candidate.
  How found: probe D5: a 140000-character cell -> `ESCAPED Error: field larger than field limit (131072)`; probe D4: `Time;Level / 0;12,5` -> `ERR_REPLAY_CSV_MALFORMED` *"row 2 has 2 cells and the header has 1"*.
  Intake: none.
  Suggested disposition: candidate.

- [P16M3-09] S1 bug | backend/app/sitl/replay.py:712@804f58b | safety-critical: no
  Claim: Two columns can be bound to one variable by the tool itself: the normalised arm binds every column whose reduction hits one identifier, `check_mappings` de-duplicates by COLUMN only, and `build_case` then writes one variable from two channels -- the recording the prompt tells the model is one "the tool cannot reproduce" (`telemetry_replay.md:125-127`).
  Seen: `:712-716`; `:815-819` `seen` tracks `item.column`; `:991-994` setup writes the variable once per channel; the confirmed arm (`:703-708`) is the same, so an engineer's two confirmations collide as well.
  Expected: `check_mappings` refusing a `var` bound twice, over model and engineer alike, as it already does for a column.
  How found: probe C1: `Fill Valve Cmd` and `FILL_VALVE_CMD` both `normalized` to `FillValveCmd`; probe C2b: `check_mappings` -> `ACCEPTED`, for that pair and for two `confirmed` mappings to one `bX`; probe C3: `build_case` emits setup `[('bX', 0), ('bX', 1)]` and alternating writes.
  Intake: none.
  Suggested disposition: fix-now.

- [P16M3-10] S1 bug | backend/app/sitl/replay.py:1067@804f58b | safety-critical: yes
  Claim: `DEF-67`'s replay half at this base: every import numbers its one case `case_id(1)`, nothing in `build_case` or `SitlReplayResult` carries a position, and the HTTP promote path (`POST /sitl/cases`) refuses no duplicate id -- so any two imports composed through the API collide on `CASE-001` by construction, and the run then keeps one timeline for two results (`P16M1-19`, `run.py:1084`). The page's append-and-renumber (`0152` decision 2) is the only thing between two imports and that collision, and it is the page's, not the product's.
  Seen: `:1067`; `:1041` the result's `cases` docstring, "One per import today"; the register entry.
  Expected: the register's fix direction, a uniqueness refusal on the posted set or on the run's batch; the numbering here is right for one case and is not itself the defect.
  How found: probe A7: `case.id == 'CASE-001'` for the built case; read.
  Intake: DEF-67.
  Suggested disposition: fix-now.

- [P16M3-11] S1 bug | backend/app/sitl/staging.py:522@804f58b | safety-critical: no
  Claim: The two record readers this block owns carry intake C9/C14's first gap, which the intake called "an inherited precedent": `read_text` sits above the `try` in `read_manifest` and in `read_replay`, so a record that is not UTF-8 escapes as `UnicodeDecodeError` -- a `ValueError` the `except` one line below would have caught -- and the result address answers `500` rather than its declared `404` code.
  Seen: `staging.py:522-525`; `replay_store.py:229-232`. The deploy route's second gap -- `SitlDeployResult.model_validate(document)` at `routes/sitl.py:858`, outside any `try` (by grep) -- is `P16-M4`'s and is forward-appended there. The only torn-file tests write `{not json` (`test_sitl_deploy.py:1313`, `test_sitl_replay_route.py:533` by grep), the one broken shape that works.
  Expected: `read_text` inside the `try`, in both.
  How found: probe G1/G2: a record holding `\xff\xfe{}` -> `ESCAPED UnicodeDecodeError, is ValueError=True` from both readers.
  Intake: C9 / C14 / C28 (the store half of the deploy and replay siblings).
  Suggested disposition: fix-now.

- [P16M3-12] S5 smell | backend/app/sitl/staging.py:497@804f58b | safety-critical: no
  Claim: Intake C29's shape in the sixth and eighth producers: `write_manifest`, `write_checklist`, `copy_containers` and `write_replay` each write a `.tmp` sibling and `os.replace` it with no `try/finally`, so a failure strands `MANIFEST.json.tmp` beside the record, `ACTIVATE.md.tmp` beside the checklist, `<name>.tmp` INSIDE `containers/` -- the folder step 2 of the checklist tells the engineer to add to the PLC project -- and `<job_id>.json.tmp` under `sitl-replay/`, none of which any retention rule will ever remove.
  Seen: `staging.py:497-499`, `:507-509`, `:280-288` (the `except OSError` re-raises and unlinks nothing); `replay_store.py:214-216`. `test_staging_copies_every_container_byte_for_byte` asserts no `.tmp` on the happy path only (`:462`).
  Expected: `finally: temp_path.unlink(missing_ok=True)`, as the intake proposes for `write_run`.
  How found: probe G3: with `os.replace` raising `ENOSPC`, all three writers let the `OSError` out and left `sitl-replay/job-g3.json.tmp`, `sitl-staging/job-g3/ACTIVATE.md.tmp`, `sitl-staging/job-g3/MANIFEST.json.tmp`.
  Intake: C29 (shape).
  Suggested disposition: candidate.

- [P16M3-13] S5 smell | backend/app/sitl/deploy.py:416@804f58b | safety-critical: no
  Claim: Intake C27's shape in the deploy: the probe is guarded by `except APIException` only, and `open_ads_connection` and `symbol_info` raise `OSError` by design (`P16M2-04`), so a router that drops between the last poll and the probe fails the job `ERR_JOB_FAILED` with the manifest left at `staged` and every observation the watch collected unwritten -- the two manifest writes at `:408-411` and `:432-443` are the only ones, and neither is reached.
  Seen: `:416-421`; `_probe` `:336-350` catches `AdsError` and `AdsClientError` per name and nothing around the `with`.
  Expected: `OSError` beside `APIException`, answering as the timeout path does -- the record written with what was seen, then the failure.
  How found: read; the wire half is `P16M2-04`'s probe D. Not driven.
  Intake: C27 (shape).
  Suggested disposition: candidate.

- [P16M3-14] S4 test-gap | backend/tests/test_sitl_deploy.py:1231@804f58b | safety-critical: yes
  Claim: Intake C38 lives here, exactly as `P16-M1`'s carry-in says: `client = TestClient(app)` at `:1231` is a bare construction never entered, so no worker leases the `sitl_run` row the test asserts leasable at `:1260-1264`, and the row stays in the session `jobs.db` the module docstring (`:28-37`) says it deliberately shares. Suspected duplicate of `P16M1-12`, logged beside it as that entry asks.
  Seen: `:1231`, `:1251-1264`; the docstring at `:225-229` says the run "is not driven here" and does not say the row is left.
  Expected: drive the row to a terminal state inside the test, or cancel it through `job_executor.request_cancel` as `:1206` and `:1390` already do for deploy rows.
  How found: read; `P16M1-12` reproduced it.
  Intake: C38.
  Suggested disposition: fix-now.

- [P16M3-15] S4 test-gap | backend/tests/test_sitl_deploy.py:1403@804f58b | safety-critical: yes
  Claim: The deploy package's "symbol_info is the only method called" allowlist has intake C34's shape: `bound` is populated only by `with open_ads_connection(...) as <Name>`, so an alias (`alias = connection`), a `getattr` on the bound name, a helper taking the connection as a parameter, or a call spelled `backend.app.sitl.ads_client.open_ads_connection(...)` after a plain `import` is invisible to it -- and the companion import pin (`:1440-1458`) walks `ImportFrom` nodes only, so the plain `import` is invisible to that one too.
  Seen: `:1416-1428` the binding rule; `:1429-1435` attribute reads on `Name in bound` only; `:1436` `opens == 1` counts bare-`Name` calls only.
  Expected: the fix C34 names for the run module's allowlist, applied here: `ast.Name` targets in an assignment from a bound name, `getattr(` on a bound name refused, `ast.Import` covered.
  How found: read against the intake's eight-form drill; NOT drilled here -- the drill feeds mutated in-memory copies to the test's own helpers, which this block did not run.
  Intake: C34 (shape).
  Suggested disposition: candidate.

- [P16M3-16] S4 test-gap | backend/tests/test_sitl_replay.py:415@804f58b | safety-critical: yes
  Claim: The seam `DEF-69` fails across is untested in all three modules: the `exact` arm is pinned on BARE names under a docstring calling it "the TwinCAT Scope case: the header already IS the name", although a Scope header is a qualified symbol path; the end-to-end import (`:465-495`) and the deadband pin (`:772-781`, single-column) pin the bare and single-column forms; and no test carries a case from draft or import through `inventory_from_staged` and `check_names`. `DEF-69` was found on the installed product because the suite cannot see it.
  Seen: `:415-428`, `:465-495`; `test_sitl_cases.py:176-186`; `test_sitl_deploy.py:136-147` (`RUN_BODY` names `FB_Pump.bStart`, a type-qualified name no inventory can hold, refused before `check_names` because it was never approved).
  Expected: one test that stages the small project, builds a replay case and a drafted case, and runs both through `check_names` against the inventory -- the seam as one assertion.
  How found: read; probe A8 is that test's shape and it fails today.
  Intake: DEF-69.
  Suggested disposition: candidate.

- [P16M3-17] S2 contract-drift | backend/app/sitl/deploy.py:17@804f58b | safety-critical: no
  Claim: The `0145` SO-2 line this block was handed: "The first controller write is `P16-G`'s" names a block as future work where the module beside it (`run.py`) has existed since that block closed. Sibling of `P16M1-20`, which holds the `case_store.py` and `interlock.py` lines.
  Seen: `:16-17`; F6 (`grep -c -e 'P16-G'` -> `1`). The sentence is not false as history -- `P16-G` did land the first write -- it reads as a forward reference, which is the shape `0145` SO-2 named.
  Expected: name the module ("the first controller write is `run.py`'s").
  How found: F6; read.
  Intake: 0145-SO2.
  Suggested disposition: fix-now.

- [P16M3-18] S3 record-drift | backend/prompts/README.md:8@804f58b | safety-critical: no
  Claim: "Six templates live here" and the list beneath it omits `telemetry_replay.md`; the directory holds seven, and `test_verification.py:749`'s `test_the_product_now_has_six_agent_prompts` asserts seven under its six-naming name -- the `0150` SO-4 census shape, with the README as the copy nobody moved.
  Seen: `:8-15`; probe I3 lists seven `.md` beside the README; probe I4: the README names `telemetry_replay` nowhere. `:17-20` records the LAST time this file was carried forward false.
  Expected: seven, with the seventh line; the census question is `P16-M11`'s and is forward-appended there.
  How found: probe I3/I4; grep.
  Intake: none (0150-SO4's shape).
  Suggested disposition: fix-now.

- [P16M3-19] S5 smell | backend/app/sitl/replay.py:1077@804f58b | safety-critical: no
  Claim: `stale_notes_from` is a copy of `cases.stale_notes` on a stated premise that is false: the docstring says it is "repeated rather than imported because `cases.py` is `forbidden` and its function is not exported for reuse", yet `cases.stale_notes` is public (no `__all__` in `cases.py`) and `replay.py:106-113` already imports six names from `cases`, `_unseen_segments` among them under `# noqa: PLC2701` -- a private name imported on purpose beside a public one copied on purpose. `test_the_stale_reading_matches_the_drafters` (`test_sitl_replay.py:906-925`) pins the copy equal instead of removing it.
  Seen: `:1077-1090`; `:97-105` the comment that hands the private import to `P16-M`.
  Expected: import `stale_notes`; make `_unseen_segments` public, which the comment already asks this review to do.
  How found: probe I1: `hasattr(cases, 'stale_notes')` `True`, `hasattr(cases, '__all__')` `False`; probe I2 lists the six imports.
  Intake: none.
  Suggested disposition: candidate.

- [P16M3-20] S5 smell | backend/app/sitl/replay.py:756@804f58b | safety-critical: yes
  Claim: `0149` SO-1's second question, answered against the code: what leaves is the column NAME, its FIRST five values verbatim, and a min/max only when every value is numeric (`:754-768`), and no other path sends more -- a retry re-sends the same prompt with the model's own validation error (`:872-874`), `check_mappings`' refusal is not fed back (`:868-871`), and every row-level error names a cell into the job row, which is local. But the first five rows of a fault log are the pre-fault baseline, so the verbatim readings carry TYPE evidence and little else, and for a numeric column the `numeric` flag and min/max already carry that; five verbatim rows proved necessary only for a string column. Per-column statistics -- kind, distinct count, min/max -- would serve the prompt's own rules (`telemetry_replay.md:145-153`: the readings contradict the name, check the shape, units are a reason to decline) with no measured value leaving for boolean or numeric columns.
  Seen: `:754` `values[:SAMPLE_ROWS]`; `build_mapping_prompt` `:927-943`; `test_model_payload_never_carries_a_matched_columns_values` (`:531-543`).
  Expected: a candidate row, as `0149` SO-1 says either answer is; not an in-flight change.
  How found: probe H2 on the fixture: `Tank Level Raw` samples `(12.0, 12.0, 12.0, 12.0, 16.9)`, min `12.0`, max `95.3`; `Fill Valve Cmd` `(False, False, False, True, True)`; `Line Running` five `True`. Probe B4: the built user turn for one boolean column.
  Intake: 0149-SO1.
  Suggested disposition: candidate.

- [P16M3-21] S5 smell | backend/app/sitl/replay.py:948@804f58b | safety-critical: no
  Claim: `0149` SO-1's first question, answered against the code and written as a no-finding for its resampling half: a `wait` in `ms` becomes `ceil(ms / cycle_time_ms)` cycles in the executor, so a pulse can only be LENGTHENED to the next cycle boundary and never dropped; the whole elapsed wait is carried across unchanged samples (`:1027-1030`, pinned at `test_sitl_replay.py:757-770`); a one-sample fault `0,0 / 10,1 / 25,0` becomes wait 10, write, wait 15, write (pinned at `:726-739`); and the change-only rule drops nothing without a deadband. With one it drops a ramp, which is `P16M3-05`. The blueprint's "resamples the series to the PLC cycle time" is `P16-L`'s marker exactly as the docstring says.
  Seen: `:948-959`; `:1012-1030`.
  Expected: nothing; stated so the gate can close SO-1's first question on this entry and `-05` together.
  How found: read; the two pins named.
  Intake: 0149-SO1.
  Suggested disposition: record-only.

- [P16M3-22] S5 smell | backend/prompts/telemetry_replay.md:29@804f58b | safety-critical: yes
  Claim: The two prompts' untrusted-content declaration AS RENDERED, checked and found in place -- a no-finding entry, because `0031` decision 5 is a safety-critical surface and X1 asks for it in writing: both rendered system prompts carry `untrusted` exactly twice (F4 holds for the rendered text, not only the file), the rule section precedes "What you are given", the front matter is stripped, both marker sentences are present, the marker lines the templates SHOW equal the constants and the built user turns, each user turn opens with its own framing sentence before its markers, and a code section spelled inside a column header or a requirement vouches for nothing: `code_shown` is non-greedy and the section is emitted before the user turn (`formalize.py:191`, by grep), and with no real section the bundle-first read at `replay.py:1116` and `routes/sitl.py:635` refuses before any call.
  Seen: `sitl_cases.md:25-48`; `telemetry_replay.md:29-63`; `cases.py:156-172`; `replay.py:922-932`; the two rendered-declaration pins `test_sitl_cases.py:227-238` and `test_sitl_replay.py:564-576`.
  Expected: nothing.
  How found: probe B1: rendered lengths 8503 / 8691, `untrusted` 2 / 2, the rule heading at character 1002 / 1291 ahead of "What you are given" at 2316 / 3277; B2/B3: every marker literal present in template and built turn alike; B6: a `<graph_selected_code>` block after a real one contributes nothing (`['BOOL', 'bReal']`), and alone contributes `[]`.
  Intake: none.
  Suggested disposition: record-only.

- [P16M3-23] S5 smell | backend/prompts/sitl_cases.md:114@804f58b | safety-critical: no
  Claim: `P16M2-03`'s drafting half: the prompt says an expectation is "optionally with `tolerance`", `SitlExpectation.tolerance` defaults to `None` and `check_case` requires nothing of a `REAL`, so a drafted `expected_value: 0.1` on a `REAL` symbol is accepted here and can never be met at `run.py:909`. The replay builds no expectations (`:1071`), so nothing there.
  Seen: `:114-115`; `cases.py:131`, `:417-429`.
  Expected: the prompt to ask for a `tolerance` on any real-valued expectation, until `_met` normalises through the codec as `P16M2-03` proposes.
  How found: probe H5: `check_case` on `{"var": "nCount", "expected_value": 0.1}` -> `[]`.
  Intake: none (`P16M2-03`).
  Suggested disposition: candidate.

- [P16M3-24] S5 smell | backend/app/sitl/replay.py:389@804f58b | safety-critical: no
  Claim: The importer is type-blind on purpose and pays for it at run: `_parse_scalar` types `0`/`1` as `int`, so a boolean column exported as `0/1` -- a common Historian shape -- produces an `int` write to a `BOOL` that `check_value` refuses (`run.py:625`, `P16-M1`'s), and `1_000` and `+5` are read as integers by Python's own literal grammar; the deploy inventory carries every variable's declared type (`SitlDeployVariable.type`) and the importer never consults it.
  Seen: `:397-412`; `:1041-1052` the result carries no type.
  Expected: a candidate: coerce against the inventory type at promote, or say in the warnings that no coercion happened.
  How found: probe H1: `'1' -> (1, 'int')`, `'TRUE' -> (True, 'bool')`, `'1_000' -> (1000, 'int')`, `'+5' -> (5, 'int')`, `'12,5' -> ('12,5', 'str')`.
  Intake: none.
  Suggested disposition: candidate.

- [P16M3-25] S5 smell | backend/app/sitl/replay.py:938@804f58b | safety-critical: no
  Claim: The candidate list is truncated at `MAX_CANDIDATES` (400) silently -- sorted, cut, and neither the model nor the result's `warnings` told -- and the test pins the cut as correct (`test_sitl_replay.py:545-556`); with `-01` the list is bare as well, so a large selection can hide the very name a column wants and the prompt then says that name "does not exist".
  Seen: `:938` `sorted(candidates)[:MAX_CANDIDATES]`.
  Expected: a warning naming the count dropped, at least.
  How found: read.
  Intake: none.
  Suggested disposition: candidate.

- [P16M3-26] S5 smell | backend/app/sitl/replay.py:1041@804f58b | safety-critical: no
  Claim: Two messages misdescribe: the step-cap advice says "import a window ending at or before {times_ms[index]} ms" where the sample AT that time is the one that overflowed, so following it reproduces the refusal; and a NUL byte in a data cell is answered "the log is empty: it has no header row" for a file that has both.
  Seen: `:1041-1046`; `:478-480`.
  Expected: "before"; and a NUL reported as what it is.
  How found: probe D6: `time_ms,a / 0,1 / 10,<NUL>` -> `ERR_REPLAY_CSV_MALFORMED` *"the log is empty: it has no header row"*; read for the first.
  Intake: none.
  Suggested disposition: candidate.

**Coverage.** Read whole: `staging.py` (560), `deploy.py` (468), `cases.py` (725), `replay.py`
(1165), `replay_store.py` (260) -- 3,178 lines, F1; `sitl_cases.md` (168), `telemetry_replay.md`
(171), `README.md` (20) -- 359 lines, F2; `test_sitl_deploy.py` (1698), `test_sitl_cases.py`
(1109), `test_sitl_replay.py` (989) -- 3,796 lines, F3; `testdata/scope/*.csv` (32 lines, read
only). `run.py:280-340` as the brief's range. Targeted reads outside the read set, each named
for its entry: `run.py:411-590` -- the brief names `check_names` as a function to read and it
sits at `:545`, outside the brief's own `[280, 340]`, and `deploy_manifest_path`/`deploy_for`
are the binding the hunt list asked about (non-finding above; `P16M3-01`, `-03`);
`routes/sitl.py:1300-1335` for `P16M3-04`; `formalize.py:169-202` by grep for `code_shown`
and `code_identifiers` (`-01`, `-22`). By grep only: `routes/sitl.py` for the call sites
named above, `test_sitl_replay_route.py:533` and `test_verification.py:749`. Not read:
`routes/sitl.py` beyond those lines, `run.py` beyond the two ranges, `case_store.py`, the
page. Nothing was fixed.

## P16-M4 — routes: SITL, config, jobs cancel, verify and generate

Base `db6115c`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers -- the operator's standing order at the `P16-M` gate (`0160`), stated rather than
re-put. Probes ran from one scratchpad script, `probe_routes.py`, through `TestClient` with
the lifespan entered, so the executor's worker ran against a temporary data directory; no
provider was reached (`resolve_provider` patched in the route module, as every route test
does), the graph fixture was a copy of `testdata/st/FB_Pump.TcPOU` under a temporary
projects directory, and nothing under the repository was written. The tree stayed clean
throughout (`git status --porcelain` empty before and after). Its stdout is pasted whole into
`v2-p16m4-review-routes.txt` and its stderr -- the application's own exception log for each
`500` -- is summarised there; "probe A", "probe G" below name its sections.

The three intake rows owned here are each answered: C9/C14/C28's route half reproduces at
both sites the brief names and at the deploy sibling (`-01`), `0150` SO-3 is answered by
count (`-04`), and `DEF-66` is closed where the register put it (`-05`). What did NOT turn
up, stated so the gate can read the absence: every one of the 54 `ERR_*` constants the five
modules declare is loaded at a raise site in its own module and has a sentence in `app.js`
(probe A); the interlock stands in front of exactly the three routes that reach a target
(`:746`, `:780`, `:891`) and none of the six case and replay routes, which
`test_sitl_cases_route.py:725-742` pins by making the guard explode; the replay path guard
runs at the route (`:1373`) and again inside the task (`:1249`); `0149` D1's two allowlists
are two `extra="forbid"` bodies on two files and a body of one posted to the other is a
`422` (`-15`); the 4.0.0 changes to `verify.py` -- the `warnings` channel, the two
`ERR_VERIFY_REPORT_UNREADABLE` arms, the absorbed-run sentence in `notes` -- and to
`generate.py` -- `ERR_GENERATE_BUDGET_TOO_SMALL`, `ERR_APPLY_WRITE_FAILED` -- are additive: a
defaulted field, a new code each, no declared shape moved, and a 2.0.0-shaped document
still reads (`test_verify_route.py:479-518`); the request-side `how` on a confirmed replay
mapping IS re-stamped (probe L), so only the model's arm of P16M3-04 is open; and
`test_executor_recovery.py` produced no finding -- it is the cancel's recovery half and it is
right.

- [P16M4-01] S1 bug | backend/app/routes/sitl.py:959@db6115c | safety-critical: no
  Claim: The run result address's "three distinguishable situations" are two: a stored file that is valid JSON with no `result` key, a `result` that is not an object, an empty object, or bytes that are not UTF-8 all answer `500 ERR_INTERNAL_SERVER_ERROR` with the message withheld, and only a file that is not JSON draws the declared `ERR_SITL_RESULT_UNREADABLE` -- and the replay address at `:1437` and the deploy address at `:858` have exactly the same four holes.
  Seen: `:942-959` catch `FileNotFoundError` and `RunUnreadable` around `read_run` and then call `SitlRunResult.model_validate(document.get("result"))` outside any `try`; `:1420-1437` the same with `ReplayUnreadable`; `:840-858` `SitlDeployResult.model_validate(document)` after the `try`. `read_run`'s `read_text` sits above its own `try` (`run_store.py:129`, P16M1-07), as do `read_manifest`'s and `read_replay`'s (P16M3-11), so `UnicodeDecodeError` -- a `ValueError` -- reaches the route uncaught. The fix shape is one module over and already shipped: `verify.py:1096-1128` wraps the read in `except ValueError` and the validate in `except ValidationError`, both answering `ERR_VERIFY_REPORT_UNREADABLE` (P15R-G), and the probe's control shows all five broken shapes answered by name there. Any `OSError` but `FileNotFoundError` (a permission failure) is a `500` at every address; `generate.py:1041-1046` states that limitation for the repair trace and nothing states it here.
  Expected: the docstring's three situations separated by code (`0032` D1): `except ValueError` around the read and `except ValidationError` around the validate at all three addresses, or `read_run`, `read_manifest` and `read_replay` refusing a document with no object where the model belongs.
  How found: probe G through `TestClient`: for each of the three addresses, six stored shapes -- `{"timelines": {}}`, `{"result": []}`, `{}`, `\xff\xfe{}`, `{ not json`, absent -- answered `500`, `500`, `500`, `500`, `404` with the address's own `UNREADABLE` code, `404` with its own `NOT_READY` code; the verify control answered `404 ERR_VERIFY_REPORT_UNREADABLE` to the first five. The only torn-file tests write `{ not json` (`test_sitl_run_route.py:362`, `test_sitl_replay_route.py:533`, `test_sitl_deploy.py:1313`), the one shape that works (`-13`).
  Intake: C9 / C14 / C28 (the route half; P16M1-07 and P16M3-11 hold the store halves).
  Suggested disposition: fix-now.

- [P16M4-02] S1 bug | backend/app/routes/generate.py:799@db6115c | safety-critical: no
  Claim: The oldest result address is worse than the three above and three addresses share it: `read_generated_code` does `json.loads` and `GeneratedCode.model_validate` outside any `try`, so FIVE of the six broken shapes -- the not-JSON one included -- answer `500`, and `/generate/{job_id}/diff` and `/generate/{job_id}/apply` answer the same `500` because both call it first; and the writer that fills the file, `_write_result`, is one of two producers among the eight whose write is not an atomic replace, so the torn file the readers cannot name is one the product can leave by itself.
  Seen: `:799-800`; `:819` and `:929` call `read_generated_code`; `:527-532` `path.write_text(answer.model_dump_json(), ...)` with no temp sibling and no `os.replace` (probe C). The P15 review logged the reader as `P15B-09`, S5 `candidate` ("reachable only via disk corruption or hand-editing"); P15R-G then fixed the verify sibling (`P15F-15`, both arms plus the atomic write, pinned at `test_verify_route.py:1005-1073`) and this one stayed where P15B-09 left it. The lines are unchanged since `v3.0.0` (`git diff v3.0.0..HEAD` has no hunk near them); they are read here because the brief names the module whole and because `:858`, `:959` and `:1437` were written after P15B-09 named the shape and inherited it.
  Expected: P15R-G's treatment applied here -- `except ValueError` and `except ValidationError` answering a named code of `ERR_GENERATE_RESULT_UNREADABLE`'s shape, and `_write_result` writing through a `.tmp` sibling and `os.replace`.
  How found: probe G: `/generate/{id}/result` answered `500` to `{"timelines": {}}`, `{"result": []}`, `{}`, `\xff\xfe{}` AND `{ not json`, and `404 ERR_GENERATE_RESULT_MISSING` to the absent file; `/diff` and `/apply` on the torn file both `500`. Probe C for the writers.
  Intake: none (P15B-09 re-derived; C9's shape).
  Suggested disposition: fix-now (raised from P15B-09's `candidate`: the non-atomic write makes the torn file the product's own and not a hand-edit's, and 4.0.0 copied the reader's shape three times).

- [P16M4-03] S5 smell | backend/app/repair/store.py:127@db6115c | safety-critical: no
  Claim: The repair trace and its placeholder are written directly -- `write_trace` at `:127` and `mark_loop_started` at `:107` -- so a crash mid-write leaves a torn `repair/<job_id>.json` that the trace address answers by name (`ERR_REPAIR_TRACE_UNREADABLE`) but that was avoidable; and NONE of the four replace-writers has a `try/finally`, so C29's stranded `.tmp` sibling is the shape of every file producer, not only `write_run`'s.
  Seen: probe C over nine writer functions: `os.replace` present in `write_report`, `write_manifest`, `write_run`, `write_replay`; absent in `_write_result`, `write_trace`, `mark_loop_started` (and in `apply_generated_code` and `write_into_project`, which copy whole folders and are a different shape); `finally` in none of the nine. `P15F-15`'s "the one store in its family without an atomic replace" was true of the verification family and not of the data directory: two of its eight producers still write directly at this base.
  Expected: `write_trace` and `mark_loop_started` through a sibling and `os.replace`; `finally: temp_path.unlink(missing_ok=True)` wherever a sibling is written (P16M1-18's fix, applied to all four).
  How found: probe C (`inspect.getsource`, `"os.replace" in src`, `"finally" in src`); read of `repair/store.py:105-128` and `generate.py:527-532`. `generate.py` is this block's; `repair/store.py` and `verification/store.py` are targeted reads named in Coverage (P16-M10 and P16-M8 own them).
  Intake: C29 (shape).
  Suggested disposition: candidate.

- [P16M4-04] S5 smell | backend/app/routes/sitl.py:914@db6115c | safety-critical: no
  Claim: `0150` SO-3 answered by count. The five modules declare FIVE `GET .../{job_id}/result` addresses -- `/generate` (`generate.py:759`), `/verify` (`verify.py:1044`), `/sitl/deploy` (`:814`), `/sitl` (`:914`), `/sitl/replay` (`:1399`) -- and one more per-job read address not spelled `/result`, `/generate/{job_id}/repair` (`generate.py:1002`). Against the board's EIGHT accumulating producers (`PROGRESS.md:1252-1272`: `generated/`, the `apply/` workspace, `backups/<job_id>/`, `verification/`, `repair/`, `sitl-staging/<job_id>/`, `sitl-runs/`, `sitl-replay/`), every `/result` address is a producer -- five of five -- but three producers have no `/result` address that reads them back: `apply/` is written by `GET /generate/{job_id}/diff` (`generate.py:807-814`), `backups/<job_id>/` by `POST /generate/{job_id}/apply` (`:989`) and nothing serves it, and `repair/` is read by `/repair`. The board's seven-to-eight move at `P16-H` is right: the eighth is `sitl-replay/` and `:1399` is its address. No retention rule exists for any of the eight (`0038` D4, extended five times, the fifth at `0150` D2).
  Seen: probe B -- F4's seven `/result` lines in `sitl.py` are three decorators (`:814`, `:914`, `:1399`) and four prose mentions (`:49`, `:55`, `:763`, `:875`); the ten `{job_id}` decorators across the five modules. `run_store.py:13` still cites the board saying seven (P16M1-23).
  Expected: the gate's checklist question, answered as the register asked. *"Declaring a result address is proposing a producer"* is true and catches five of eight; its converse is false, and the three it misses are the ones written by a GET (the diff's workspace) or by a POST that serves nothing back (the backups). The item worth carrying is the wider one -- any per-job path a task or a route writes under `AUTOMATIONAI_DATA_DIR` is a producer and needs the record's sentence -- with the result address as its commonest instance. Whether the checklist carries it is `P16-M`'s.
  How found: probe B; `PROGRESS.md:1249-1290` by targeted read; `0150:404-409` by grep.
  Intake: 0150-SO3.
  Suggested disposition: record-only.

- [P16M4-05] S5 smell | backend/app/routes/jobs.py:208@db6115c | safety-critical: no
  Claim: `DEF-66`'s closure confirmed where the register places the defect, the route: `cancel_job` delegates to `JobExecutor.request_cancel`, which reads the row, refuses a terminal one and writes `state=cancelled` (queued) or `cancel_requested=1` (running) inside one writer transaction (`executor.py:705-747`), and the route answers the row as it then is. Two residues, stated rather than found: the served `JobModel` has no `cancel_requested` field (put at `0151`'s gate and declined, `test_jobs.py:309-313`), so a page that reloads cannot tell a running job whose cancel is pending from one that is not; and the route maps the executor's failures by exception CLASS (`InvalidTransition` before `ExecutorError`, `:209-223`) although `ExecutorError.code` already carries the right code -- exact today because `request_cancel` raises only those two.
  Seen: as cited; `test_jobs.py:258-339` pins both arms from the route side against rows no worker can lease; `test_executor_recovery.py:326-369` the cancel-then-crash half.
  Expected: nothing owed for the closure. The two residues are candidates at most: `cancel_requested` on the wire is a `0151`-gate decision already taken; `exc.code` over the class ladder is tidiness.
  How found: probe I: queued -> `200 cancelled`, raw row `cancel_requested=0`; running -> `200 running`, raw row `cancel_requested=1`, `phase_text` untouched; succeeded, failed and cancelled -> `409 ERR_JOB_TERMINAL`; unknown -> `404 ERR_JOB_NOT_FOUND`; a real dummy job cancelled within a millisecond of submission answered `cancelled` from the queued arm and ended `cancelled`. `request_cancel`'s two `raise` sites read back from source.
  Intake: 0151-D2 (DEF-66).
  Suggested disposition: record-only.

- [P16M4-06] S1 bug | backend/app/routes/sitl.py:1051@db6115c | safety-critical: yes
  Claim: Intake C17's route half: `POST /sitl/cases` replaces the stored set -- approved or not -- with no regard to a `sitl_run` row that is queued or running, and `write_reviewed` runs on the event loop inside the handler, so the on-loop writer P16M1-01's window admits is this line (and `write_draft` at `:667`, inside the drafting task). Nothing at either route consults the job store.
  Seen: `:1027-1052`; `:664-668`; the module's own reasoning for the arrangement is `:1033-1040` (the approval gate is the store's, the route is behind the token). The window itself is the executor's double read (`run.py:1050-1052`, P16M1-01) and closes with the one-read fix; this entry is the caller that fix leaves in place.
  Expected: P16M1-01's fix is sufficient for the digest TOCTOU. Whether the API should ALSO refuse a replacement while a `sitl_run` row is queued or running -- the page cannot refuse it, because the page is not the only client -- is a decision for the gate, not a fix here.
  How found: probe J: with an unleaseable `sitl_run` row in `running`, `POST /sitl/cases` with an approved set -> `200` and `read_document().approval == approved`; `POST /sitl/cases/generate` -> `202`. Probe D: `write_reviewed` and `write_draft` are two of eleven synchronous file-touching calls on the loop in this module (`-10`).
  Intake: C17 (route half; P16M1-01 holds the executor half).
  Suggested disposition: fix-now (with P16M1-01).

- [P16M4-07] S1 bug | backend/app/routes/sitl.py:1051@db6115c | safety-critical: yes
  Claim: `DEF-67`'s API half reproduced at the route: `POST /sitl/cases` stores two cases sharing `id` `CASE-001` and answers `200`; `SitlCaseSet` refuses no duplicate and `write_reviewed` "makes no refusal of its own" (P16M1-19), so the run then keeps one timeline for two results (`run.py:1084`). P16M1-19 and P16M3-10 said this by read; this is the observation.
  Seen: `:1030-1052`; the body is echoed back rather than re-read, so the caller sees its own duplicate accepted.
  Expected: the register's fix direction -- a uniqueness refusal on the posted set, in `SitlCaseSet`'s validator (P16-M3's file) or here.
  How found: probe J: `POST /sitl/cases` with `cases[0]` duplicated -> `200`; `read_document()` case ids `['CASE-001', 'CASE-001']`.
  Intake: DEF-67.
  Suggested disposition: DEF-67.

- [P16M4-08] S1 bug | backend/app/routes/sitl.py:1325@db6115c | safety-critical: yes
  Claim: P16M3-04's route half, driven end to end: a model reply whose mapping carries `how: "confirmed"` -- or `"exact"`, `"normalized"`, or any string at all -- is appended to `matched` unchanged at `:1323-1327` and served by `GET /sitl/replay/{job_id}/result` as that mapping's `how`, so the page's promote gate (`0152` D3) reads a word the model chose. The request's half is safe: a confirmed mapping posted with `how: "model"` or `"whatever"` comes back `confirmed`, so `match_columns`' confirmed arm re-stamps and the pass-through is the model's arm only.
  Seen: `:1323-1327` `matched + tuple(item for item in reply.mappings if item.column in still_open)`, and no re-stamp anywhere in the module (whole read); `:1341-1347` `mapping=matched` onto the result; `ReplayMapping.how` is an open `str` (`replay.py:615`, P16M3-04). `test_sitl_replay_route.py:732-766` pins a reply with `how: "model"` and never one with another value.
  Expected: `how="model"` written onto every accepted proposal at `:1325`, or the reply model typed `Literal["model"]`; the page half is `P16-M7`'s carry-in.
  How found: probe L through `POST /sitl/replay` with a scripted provider (one call each): reply `how` `confirmed` / `exact` / `normalized` / `anything` -> served mapping `how` `confirmed` / `exact` / `normalized` / `anything`; request `mapping` with `how` `model` / `exact` / `whatever` and no provider call -> served `confirmed`.
  Intake: none (P16M3-04's route half).
  Suggested disposition: fix-now.

- [P16M4-09] S5 smell | backend/app/routes/sitl.py:948@db6115c | safety-critical: no
  Claim: Four result addresses tell the caller of a job that has FAILED or been CANCELLED to *"Poll /jobs/{job_id} until it succeeds"* -- a job that will never succeed -- and the path in that sentence is the literal text `{job_id}`, not the id, because the second string of the concatenation is not an f-string: `:947-950` (run), `:1425-1428` (replay), `generate.py:781-784`, `verify.py:1079-1082`. The deploy address gets it right (`:845-849`: *"staging had not finished, or it failed before it did. Poll /jobs/{job_id} for where it stands"*).
  Seen: as cited; the message names the state (`is failed`), so a reader can tell, and the advice contradicts it in the same sentence. `0042` D2 has the message carry the fact and the page's `ERROR_HELP` sentence the action; here the message carries an action too, and a wrong one for two of the five states.
  Expected: the deploy address's wording, or a branch on `job.state in TERMINAL_STATES`.
  How found: probe H: ten rows (`failed` and `cancelled` for each of the five job types) -- four addresses answer *"...until it succeeds."*, the deploy one *"...for where it stands."*
  Intake: none.
  Suggested disposition: candidate.

- [P16M4-10] S5 smell | backend/app/routes/sitl.py:667@db6115c | safety-critical: no
  Claim: The module sends eleven blocking calls to the threadpool and makes eleven other file-touching calls directly on the event loop -- `cases_approved_already` (`:530`, reading the case set), `load_approved` (`:539`), `write_draft` (`:667`), `require_simulation_target` (`:746`, `:780`, `:891`, reading `sitl-config.json` on every call), `read_document` (`:1012`), `write_reviewed` (`:1051`), `resolve_replay_log` (`:1249`, `:1373`, reading `replay-config.json` and resolving paths) -- with no stated rule for which side a call lands on. Every on-loop write is an atomic replace (`case_store.py:148`, `:179`; `config_store.py:196-199`), so a threadpool reader sees whole files; the cost is loop latency and a threading story that has to be read call by call. Stated so P16M1-01 is read correctly: C17's window is the executor's double read, not this placement -- moving `write_draft` to the threadpool would not close it.
  Seen: probe D, both lists.
  Expected: one rule, written where `sitl_cases_generate_task`'s docstring already says why `write_draft` is "not moved to a thread" (`:665-666`).
  How found: probe D (static census of `run_in_threadpool(` and the seven callee names).
  Intake: C17 (adjacent).
  Suggested disposition: candidate.

- [P16M4-11] S2 contract-drift | backend/app/routes/sitl.py:711@db6115c | safety-critical: yes
  Claim: `_refuse_unreachable_or_stopped`'s docstring names its own callee as a second caller; it has one caller (`:893`). Duplicate of P16M1-16, logged here because the helper is this module's, as that entry asks.
  Seen: `:711-712`; `:715` the callee; `:793` the deploy path calling `_refuse_unreachable` directly.
  Expected: "one caller".
  How found: whole read; P16M1-16's census.
  Intake: C5.
  Suggested disposition: fix-now.

- [P16M4-12] S2 contract-drift | backend/tests/test_sitl_route.py:14@db6115c | safety-critical: no
  Claim: Test prose carried forward false since `P16-G`: the module docstring says *"`POST /sitl/run` creates NO job row"* (`:14`) and E7's docstring repeats it (`:274`), while `routes/sitl.py:11-14` and `:874-880` say the route submits a row through the registry since `P16-G`. The test itself is right -- it asserts no row under the guard's refusal -- and its sentence claims the general case; `:325-331` ("until `P16-G` gives the type a producer") is the same module already knowing better.
  Seen: as cited.
  Expected: "a REFUSED run creates no job row".
  How found: read; `grep -n -e 'creates NO job row' backend/tests/*.py backend/app/routes/*.py` -> exactly the two test lines.
  Intake: none.
  Suggested disposition: fix-now.

- [P16M4-13] S4 test-gap | backend/tests/test_sitl_replay_route.py:533@db6115c | safety-critical: no
  Claim: The three SITL result addresses' torn-file tests each write `{ not json` -- the one broken shape that draws the declared code -- and no test writes any of the four shapes that answer `500` (`-01`); the verify sibling's `test_a_torn_stored_report_is_refused_by_name_and_not_by_500` (`test_verify_route.py:1005-1045`) parametrises three shapes and is the template.
  Seen: `test_sitl_replay_route.py:533`; `test_sitl_run_route.py:362` and `test_sitl_deploy.py:1313` by grep (P16-M1's and P16-M3's modules).
  Expected: the verify test's three ids -- `truncated-mid-write`, `json-but-not-an-object`, `object-but-not-a-report` -- plus a non-UTF-8 case, at each of the three.
  How found: `grep -n -e 'not json' backend/tests/*.py`; read.
  Intake: C9 / C14 / C28 (test half).
  Suggested disposition: fix-now (with `-01`).

- [P16M4-14] S5 smell | backend/tests/test_sitl_cases_route.py:701@db6115c | safety-critical: no
  Claim: The one-caller pin counts `write_reviewed(` as a SUBSTRING of four files' source (`source.count`), so a docstring that spelled the call with its parenthesis would count as a caller and a call under an alias would not; the sibling module already has the AST census that classifies by node (`test_sitl_replay_route.py:262-330`) and pins the same fact correctly.
  Seen: `:688-707`; `routes/sitl.py:523` and `:1038` mention `write_reviewed` without the parenthesis, which is why the count is 1 today.
  Expected: the AST census, or a pin that defers to it.
  How found: read.
  Intake: none (`0150` SO-4's family).
  Suggested disposition: candidate.

- [P16M4-15] S5 smell | backend/app/routes/config.py:401@db6115c | safety-critical: yes
  Claim: `0149` D1 checked and found holding -- a no-finding entry, because the interlock is a `run-block` section 5 surface: the two allowlists are two `extra="forbid"` bodies (`interlock.py:240-243`, `replay_store.py:94-97`) on two files (`sitl-config.json`, `replay-config.json`), written by two handlers that each call one writer and re-read their own file; a body of one posted to the other is a `422`; a corrupt `sitl-config.json` reads as the empty list and the guard then refuses every write; both writers replace atomically through `config_store.write_stored`. Two things stated rather than found: the eight config handlers are `async def` doing their file I/O on the loop (`-10`'s shape, harmless here), and `POST /config/replay` accepts a folder that does not exist (`:466-475` says so and why).
  Seen: `:384-413`, `:441-482`; `test_sitl_replay_route.py:595-620` pins the file separation.
  Expected: nothing.
  How found: probe K: `POST /config/sitl {"roots": [...]}` -> `422`; `POST /config/replay {"targets": []}` -> `422`; `POST /config/replay {"roots": ["C:/no/such/dir"]}` -> `200` and re-read as posted; `{ corrupt` in `sitl-config.json` -> `GET /config/sitl` `200 {"targets": []}` and `POST /sitl/preflight` -> `400 ERR_SITL_NO_TARGET_REGISTERED`. Probe F for `write_stored`.
  Intake: none.
  Suggested disposition: record-only.

- [P16M4-16] S5 smell | backend/app/routes/sitl.py:210@db6115c | safety-critical: no
  Claim: The codes census, a no-finding with one asymmetry for the contract lens: the five modules declare 54 `ERR_*` constants, every one is loaded at a raise site in its own module, every one has a sentence in `app.js`, and 43 of the 54 appear nowhere in `contracts/openapi.json` -- the sixteen codes that document names are the eleven SITL and replay route codes 4.0.0 wrote into its descriptions plus five guard codes from `interlock.py` and `replay.py`. `ErrorEnvelope.code` carries no enum (`0030` D6), so the absence breaks nothing; whether a contract that names a route's codes for three surfaces and none for `/generate`, `/verify`, `/jobs` and `/config` is the shape `P16-M5` wants is that block's question. Two literals are spelled eight times each across the five modules with no constant: `"ERR_EXECUTOR_UNAVAILABLE"`, and `"ERR_JOB_NOT_FOUND"`, which has a constant in `executor.py` that `jobs.py` imports and the other four spell out.
  Seen: probe A.
  Expected: nothing owed here; forwarded to `P16-M5` and `P16-M11`.
  How found: probe A (AST over the five modules; substring counts in `app.js` and `openapi.json`; `grep -o -E 'ERR_[A-Z_]+' contracts/openapi.json | sort | uniq -c` -> 16 distinct codes).
  Intake: none.
  Suggested disposition: record-only.

**Coverage.** Read whole: `sitl.py` (1437), `verify.py` (1128), `generate.py` (1121),
`config.py` (482), `jobs.py` (232) -- 4,400 lines, F1; `test_sitl_route.py` (344),
`test_sitl_cases_route.py` (742), `test_sitl_replay_route.py` (792), `test_jobs.py` (388),
`test_executor_recovery.py` (533) -- 2,799 lines, F2; `test_verify_route.py` at its six 4.0.0
hunks read at HEAD (`:20-32`, `:53-64`, `:344-394`, `:477-518`, `:850-1082`) and
`test_generate_route.py` at its one (`:496-540`). Targeted reads outside the read set, each
named for its entry: `executor.py:230-260` and `:705-747` (the cancel's landing, `-05`; the
brief's "end to end into `request_cancel`"); `repair/store.py:95-130` and
`verification/store.py` by grep (`-03`); `run_store.py:118-145` (`-01`); `PROGRESS.md:1240-1290`
(`-04`); `review-p15/FINDINGS.md:577-590` and `:1763-1775` (`-02`); `interlock.py:240-243` and
`:331-345`, `replay_store.py:94-97` by grep (`-15`); `config_store.write_stored` by `inspect`
(`-15`); `app.js` and `openapi.json` by substring count only (`-16`). Not read: `replay.py`,
`case_store.py`, `staging.py`, `run.py` beyond the lines above, the page, the schemas.
Nothing was fixed.

## P16-M5 — the app spine and the contract

Base `cf2f0bb`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers -- the brief forbids them (`0121` D3, `0160` D3), so the question was not re-put and
the put-and-declined run does not advance. Probes ran from one scratchpad script,
`probe_spine.py`, import-only: three temporary `jobs.db` files under the scratchpad, a
`JobExecutor` built on an isolated `JobStore`, `app.openapi()` read in-process, no
`TestClient` request made and no provider reached. Nothing under the repository was
written; the tree stayed clean throughout (`git status --porcelain` empty before and after,
`git diff --name-only cf2f0bb -- backend contracts` empty). Its stdout is pasted whole into
`v2-p16m5-review-spine-contract.txt`; "probe A" through "probe G" below name its sections.

The three intake rows owned here are each answered: `DEF-64` re-derived and measured (`-04`:
blind on 18 of 18 pairs, hiding no live drift today), C13 re-derived and measured (`-05`:
four mutations of the file invisible to the pin), C27's landing re-derived (`-03`: the blanket
writes `ERR_JOB_FAILED` over four exception classes including an `APIException` that arrived
with its own code). The `additionalProperties` disagreement F3 named resolves to no
disagreement (`-10`). What did NOT turn up, stated so the gate can read the absence: no model
of the seventeen collapses its serialization schema (probe F, 17 models, every one
`additionalProperties: false` in both modes); the served path set equals the frozen one and
is pinned; every one of the 17 touched schema files carries `additionalProperties: false` at
least once and none carries `true` (cmdlet count 37 false, 0 true); `/sitl/deploy`'s `200`
where its siblings say `202` is inherited and pinned deliberate (`0130` D5,
`test_envelope_freeze.py:2339`); `POST /repair`'s hollow row is P15B-02 and `0122` D12.3;
`info.version` `1.0.0` in a 4.0.0 product is pinned to `API_VERSION` by design (`0087` D4,
`:1316-1327`); `request_cancel` from each of the five states does what `0011` says (probe D:
queued -> cancelled, running -> flag, three terminal -> `ERR_JOB_TERMINAL`, unknown ->
`ERR_JOB_NOT_FOUND`); `config_store`'s read-write pair is what its docstring says -- every
read failure is the empty value, every write an atomic replace through one helper; and the
first census for the Job Object printed nothing because `grep -i` with two `-e` patterns
aborted (`CLAUDE.md`'s exit-134 trap, recorded in the evidence with the exit code) -- the
`git grep` re-run found it in the frozen C# supervisor, which is `-11`.

- [P16M5-01] S1 bug | backend/app/executor.py:867@cf2f0bb | safety-critical: yes
  Claim: A job whose task was cancelled by `stop()` after the five-second drain -- a graceful shutdown mid-run, or a crash -- leaves a `running` row with a live lease that this process never revisits, and the next `start()` after the lease expires requeues it and RUNS THE HANDLER AGAIN with no operator action; since `P16-G` one of those handlers writes a PLC and never reads `ctx.attempt`, so a controller-writing run interrupted mid-batch is re-executed from its first case on a later startup.
  Seen: `stop()` cancels each still-pending task at `:866-869`; `run()` has arms for `JobCancelled`, `LeaseLost`, `ExecutorError` and `Exception` (`:659-688`) and none for `CancelledError`, so no terminal write happens and the row keeps `state=running`, `lease_owner`, `lease_expires_at` up to 300 s out. `reclaim_expired_leases` runs only from `start()` (`:833-834`) and skips a valid lease (`:771-772`); `lease_next` since P15C-01 stops COUNTING the row once expired (`:594-597`) but never moves it. `request_cancel` on such a row writes `cancel_requested=1` and answers the row as `running` (`:738-745`), a flag no checkpoint will read in this process. At the first `start()` after expiry the row is requeued while `attempt < MAX_ATTEMPTS` (`:792-802`) and leased again. `run.py` contains the token `attempt` zero times (`grep -c -e attempt backend/app/sitl/run.py` -> 0, exit 1), and `main.py:204-209` registers `sitl_run` as `READ` like every other task. `0144`, `0145` and `0130` carry no sentence about reclaim, re-lease or the attempt counter. P15C-01 named this zombie at `56147ff` with `safety-critical: no` -- no task wrote a controller then -- and its Phase 15R fix closed the lane count only; this is the residue, one release later, with a producer that writes a PLC.
  Expected: `0011`'s own sentence, *"cancelled asserts that work actually stopped"*, extended over a shutdown; and `0144`'s six refusals presuppose one execution per approval. Either `stop()` writes the row back to `queued` with the lease cleared (so the state is honest and the re-run is at least visible), or the run task refuses `attempt > 1` with a code of its own, or reclaim also runs when `lease_next` meets an expired lease (P15C-01's second option). Which is a decision for a record.
  How found: read of `stop()`, `run()`, `reclaim_expired_leases`, `lease_next` as one path; probe D: a `running` row with a live lease and a dead owner survives `reclaim_expired_leases` (`reclaimed=0 state=running`); `request_cancel` leaves it `state=running cancel_requested=1`; with the lease expired and the flag set, `start()` yields `cancelled` (P15C-05's branch); with the lease expired and no flag, `start()` yields `state=succeeded attempt=2 handler-runs=1` -- the handler ran a second time.
  Intake: none (P15C-01's residue; C17's window is the same executor).
  Suggested disposition: fix-now (routed through a record: the surface is the run executor's runner).

- [P16M5-02] S5 smell | backend/app/executor.py:883@cf2f0bb | safety-critical: no
  Claim: A lease renewal that raises kills the renewal loop silently, the job keeps running, and once its untouched lease expires P15C-01's census no longer counts it -- so a second WRITE job is leased while the first still runs, and two ingests hold the store's single writer connection at once, which is the exact thing `main.py:50-52` says the WRITE class exists to prevent.
  Seen: `_renew_lease_loop` (`:875-885`) has no `except` but `CancelledError`; a raise from `_renew_lease` propagates out of the task and is swallowed later in `run()`'s `finally` (`:689-695`, `except (asyncio.CancelledError, Exception): pass`). Nothing re-arms it and nothing tells the handler. `checkpoint()` compares `lease_owner` only (`:1017-1026`), never `lease_expires_at`, so a lapsed-but-unreassigned lease is invisible to the task; `_transition_terminal` writes the terminal state regardless (`:932`). Reachability: a `sqlite3.OperationalError` on the renewal write (the store's writer lock serialises this process, so the realistic trigger is an external reader holding the file, or any handler that holds the event loop past `LEASE_DURATION_SECONDS`, which is a hypothesis and not a measurement).
  Expected: a renewal failure surfaces -- as `LeaseLost` to the handler at its next checkpoint (compare expiry as well as owner), or by cancelling the handler -- so that `0011`'s at-most-one-write-lease holds under the fault the lease exists for.
  How found: probe D2 with `LEASE_DURATION_SECONDS=0.3`, `LEASE_RENEW_INTERVAL_SECONDS=0.05` and `_renew_lease` raising: two WRITE jobs both `running` at t=0.7 s, `write-class handlers in flight at once (max)=2` against `MAX_CONCURRENT_WRITE_JOBS=1`; both rows end `succeeded` and neither carries the failure.
  Intake: none.
  Suggested disposition: candidate.

- [P16M5-03] S2 contract-drift | backend/app/executor.py:686@cf2f0bb | safety-critical: yes
  Claim: C27's landing re-derived: every exception a task lets escape that is not an `ExecutorError` becomes `{"code": "ERR_JOB_FAILED", "message": str(exc)}` -- a `ConnectionRefusedError`, an `OSError`, a pydantic `ValidationError` whose message carries the `errors.pydantic.dev` link `0075` D5 strips from the 422 for this offline-first product, and an `APIException` that arrived with its OWN code and loses it -- while `ERR_JOB_FAILED` is not a member of `JOB_ERROR_CODES`, the frozenset the module docstring calls its error codes, and two members that ARE (`ERR_JOB_CANCELLED`, `ERR_JOB_LEASE_LOST`) are never written to any row.
  Seen: `:681-688` the blanket; `:58-67` the set; a cancelled job reaches `_transition_terminal(CANCELLED, phase_text="Cancelled")` with no `error` (`:667-669`), and `LeaseLost` returns without writing (`:671-672`), so neither code ever reaches `Job.error.code`, yet `app.js` carries an `ERROR_HELP` sentence for each (one line apiece by census) and the two-direction census counts constants, not producers. `run.py:19-22` wraps the interlock's `APIException` in `DeployRefused` precisely because this arm would otherwise erase the guard's code -- the executor makes every task carry that wrapper. `ERR_JOB_FAILED` appears in `contracts/openapi.json` and `contracts/schemas/` zero times, as do all eight job-row codes.
  Expected: C27's own fix is `run.py`'s (P16M1-06, add `OSError` to the catch); at the landing, an `APIException` arm that keeps `exc.code`, `ERR_JOB_FAILED` in the declared set, and the pydantic URL stripped from a stored message as it is from the 422.
  How found: probe C on an isolated executor: `task raising conn : code=ERR_JOB_FAILED message='[Errno 10061] No connection could be made...'`; `val`: `ERR_JOB_FAILED` with `pydantic doc link in the stored message: True`; `os`: `ERR_JOB_FAILED` `[Errno 13] Permission denied`; `api` (`APIException(code="ERR_SITL_TARGET_NOT_REGISTERED")`): `code=ERR_JOB_FAILED message='not registered'`; a cancelled running job: `state=cancelled error_json=None`; `ERR_JOB_FAILED in JOB_ERROR_CODES: False`. Codes census by grep over `openapi.json`, `schemas/`, `app.js`.
  Intake: C27 (the executor landing; P16M1-06 holds the `run.py` half).
  Suggested disposition: fix-now (`run.py`, with P16M1-06); candidate (the executor arms).

- [P16M5-04] S4 test-gap | backend/tests/test_envelope_freeze.py:753@cf2f0bb | safety-critical: no
  Claim: `DEF-64` re-derived and measured: the generated-pair loop iterates the MODEL's keys, so on every one of its 18 pairs it still passes when `additionalProperties` is removed from the generated schema -- the shape a model switched to `extra="ignore"` produces -- and it hides no live drift at this base, because the reverse direction (file keys against the model, `$schema`, `title`, `description` popped) finds no file-only key and no differing key on any of the 18.
  Seen: `:749-756`; three of the eighteen have a whole-dict both-direction pin beside the loop (`SitlConfigRequest`, `SitlConfigView` at `:1615-1658`; `SitlPreflightRequest` at `:2757-2790`); `SitlDeployResult` and `SitlPreflightReport` are held whole outside the tuple; `ReplayConfigView`'s own docstring (`:717-721`) states the hole for itself and leaves it open. Every model in the tuple is `extra="forbid"` today (probe A, 18 of 18), which is why nothing is hidden and why a dropped key is the failure worth a pin.
  Expected: the register's fix direction -- the whole-dict comparison already written three times in this file, applied to the tuple -- so a dropped `additionalProperties`, `$defs`, `required` entry or `discriminator` fails by name.
  How found: probe A: `tuple-loop=pass file-only-keys=[] differing=[]` on all 18; `loop-with-additionalProperties-dropped=pass` on all 18; `RESULT-A: pairs=18; the tuple loop still passes with additionalProperties dropped from the model on 18 of 18`.
  Intake: DEF-64.
  Suggested disposition: DEF-64 (fix-now, `test_envelope_freeze.py` only, its own row per the register).

- [P16M5-05] S4 test-gap | backend/tests/test_envelope_freeze.py:2577@cf2f0bb | safety-critical: no
  Claim: C13 re-derived and measured: the `SitlRunRequest` agreement pin's payload never contains `deploy_job_id` -- the test dumps with `exclude_none=True` and the model's own `model_dump` override adds `exclude_unset=True` -- so the file's `deploy_job_id` property can be REMOVED, retyped `integer`, stripped of `null`, or given a `pattern`, and the pin passes every time; the one contract addition 4.0.0 made to this body is held by nothing.
  Seen: `:2576-2578`; the override at `routes/sitl.py:375-418` (there for the queue round trip, `0144` D3's field at `:371`); `grep -rn deploy_job_id backend/tests` -> two files, a forwarding helper (`test_sitl_run.py:427-430`) and a field-NAME pin (`test_ui_sitl_cases.py:607`), neither reading the schema file. The model emits `anyOf [string, null], default null`; the hand-written file says `"type": ["string", "null"]` (`SitlRunRequest.schema.json:21-24`) -- equivalent by reading, pinned by nothing.
  Expected: the round trip built with `deploy_job_id="job-..."` set (one argument), plus a `null` and an integer asserted refused or accepted by file and model alike; whether the field should carry a `pattern` is a contract change and a record.
  How found: probe B: `deploy_job_id unset: test-dump has key=False`; four mutated copies of the file -- `property removed`, `typed integer`, `null dropped`, `pattern added` -- each `the test payload STILL validates`; with the value set, `file typed integer: refused`.
  Intake: C13.
  Suggested disposition: fix-now (test-only).

- [P16M5-06] S4 test-gap | backend/tests/test_contracts.py:141@cf2f0bb | safety-critical: no
  Claim: The four schema files `P16-H` added -- `ReplayConfigRequest`, `ReplayConfigView`, `SitlReplayRequest`, `SitlReplayResult` -- are absent from `ALL_SCHEMA_FILES`, the list whose own comments say eight times that a file absent from it is a file nothing checks; and the hand-written `SitlReplayResult.schema.json` is loaded by NO test at all, while the generated-pair docstring at `test_envelope_freeze.py:712-716` says it "is held by the populated round trip instead". P15B-07's shape, one release later, with a test claiming the opposite.
  Seen: `:52-142` ends at `SitlCasesGenerateRequest.schema.json`; `grep -c -E Replay backend/tests/test_contracts.py` -> 0; `grep -rln -e SitlReplayResult.schema.json backend/tests --include=*.py` -> nothing, exit 1 (the bare name appears only in page tests deriving field NAMES from the model, `test_ui_sitl_replay.py:1159`). The three generated siblings are compared to their models by the tuple (`-04`'s one direction); the result file is compared to nothing.
  Expected: the four entries in `ALL_SCHEMA_FILES` and a `test_sitl_replay_result_model_and_its_hand_written_schema_agree` on `SitlRunResult`'s form (`:2642`).
  How found: read; the two greps; probe G supplies the round trip that does not exist: a populated `SitlReplayResult` dumped `exclude_unset` validates against the file, a plain dump is refused (`None is not of type 'integer'` at `cycles`, the shape the route avoids with `exclude_unset=True` at `routes/sitl.py:1353`).
  Intake: none.
  Suggested disposition: fix-now (test-only).

- [P16M5-07] S2 contract-drift | contracts/schemas/SitlReplayResult.schema.json:37@cf2f0bb | safety-critical: yes
  Claim: The frozen result file enumerates `mapping[].how` as `exact | normalized | model | confirmed`; the model behind it types `how` as a bare `str` and the route serves a model-chosen `how` verbatim (P16M4-08), so the product can serve a `GET /sitl/replay/{job_id}/result` body its own contract refuses -- the file is NARROWER than the model in the served direction, the opposite of the safe direction the run request pin states for itself.
  Seen: `:37-44` the enum; `backend/app/sitl/replay.py:615` `how: str`; the generated request file `SitlReplayRequest.schema.json` `$defs.ReplayMapping.how` is `{"type": "string"}` with no enum, so the two schema files disagree with each other about the same object; `routes/sitl.py:1323-1327` appends the reply's mappings unchanged (P16M4-08). `test_envelope_freeze.py:2631-2635` records for `SitlRunRequest` that the model being narrower than the file is *"the safe direction for a typed body"*; here it is the file that is narrower, on a served body.
  Expected: `how` typed `Literal["exact", "normalized", "model", "confirmed"]` on `ReplayMapping` (which regenerates the request file's enum too), or the served value re-stamped as P16M4-08 asks; either way one shape in both files.
  How found: probe G: `how=anything: the FILE refuses it (enum)`; `how=anything: the MODEL accepts it`; `file how enum=['exact', 'normalized', 'model', 'confirmed']; model how annotation=<class 'str'>`.
  Intake: none (P16M3-04 and P16M4-08's contract face).
  Suggested disposition: fix-now (with P16M4-08).

- [P16M5-08] S2 contract-drift | contracts/openapi.json:1025@cf2f0bb | safety-critical: no
  Claim: The `404` of `GET /verify/{job_id}/result` describes two situations -- *"No such verification job, or the job has produced no report yet"* -- while the route separates FOUR by code at that status, two of them written in 4.0.0; every `404` 4.0.0 wrote for its own result addresses names its codes and is pinned by substring, and this one was neither updated nor pinned.
  Seen: `routes/verify.py:1071` `ERR_VERIFY_JOB_NOT_FOUND`, `:1078` `ERR_VERIFY_REPORT_NOT_READY`, `:1088` `ERR_VERIFY_RESULT_MISSING`, `:1105` and `:1121` `ERR_VERIFY_REPORT_UNREADABLE`, all `HTTP_404_NOT_FOUND`; the last two arms are P15R-G's, in the 4.0.0 range. The deploy, run and replay result `404`s (`:1196`, `:1320`, `:2576`) each name three codes and `test_envelope_freeze.py:2820-2826` pins the deploy set by substring; the verify pin (`:936-961`) compares the operation's SHAPE to `/generate`'s and reads no description.
  Expected: the 4.0.0 form -- the four codes named -- or a decision that descriptions are not contract (`-09`).
  How found: read of both documents side by side; `awk` over `verify.py:1044-1128` for the raise sites.
  Intake: none.
  Suggested disposition: candidate (a description edit to the frozen document is the gate's call).

- [P16M5-09] S5 smell | contracts/openapi.json:1708@cf2f0bb | safety-critical: no
  Claim: The convention question P16M4-16 forwarded, answered: the frozen document names error codes only inside the prose of eight `4xx` descriptions (16 distinct codes, all SITL, replay and guard codes written in 4.0.0), `ErrorEnvelope.code` and `Job.error.code` carry no enum, the 43 other route codes and all eight job-row codes appear nowhere in `openapi.json` or `contracts/schemas/`, and the one status the machine has produced since W1 that the document has never declared -- `409 ERR_JOB_TERMINAL` on `POST /jobs/{job_id}/cancel` -- is still absent after five 4.0.0 envelope openings, which is P15B-01 re-derived.
  Seen: `grep -c -e ERR_ contracts/openapi.json` -> 8 lines; `grep -o -E 'ERR_[A-Z_]+' | sort -u | wc -l` -> 16; `grep -c '"409"'` -> 0, exit 1; the cancel declares `200`, `401`, `404`, `500` (`:1708-1764`) while `routes/jobs.py:164-223` answers `409` on a terminal row (P16M4-05); `test_declared_status_codes_are_exactly_the_0027_set` (`test_envelope_freeze.py:607`) pins the set to `{200, 202, 400, 401, 404, 422, 500}`, so declaring the `409` means amending that pin -- P15B-01's *"at the next envelope opening"* has passed five times (`0131`, `0136`, `0138`, `0142`, `0149`/`0150`).
  Expected: a decision, either way: descriptions are contract (then every operation names its codes and a pin holds them) or they are documentation (then the eight are prose and the codes live in the `app.js` census alone). The `409` is owed under either.
  How found: the greps above; read of the 44 operations.
  Intake: none (P16M4-16's forward; P15B-01 re-derived).
  Suggested disposition: record-only (the `409`: fix-now at the next opening, as P15B-01 said).

- [P16M5-10] S5 smell | contracts/openapi.json:1578@cf2f0bb | safety-critical: no
  Claim: F3's disagreement resolved: the envelope's two `additionalProperties` lines are the two inline `/settings` response objects (`:214`, `:262`); every other body is a `$ref` into `contracts/schemas/`, where the 17 touched files carry 37 `additionalProperties: false` and no `true`, so the two documents say the same thing about closed objects -- except the one other inline object, `/shutdown`'s `202` (`:1578-1587`: `properties` and `required`, no `additionalProperties`), which is open. And which side the freeze tests read: the committed files, only; the SERVED document differs from the frozen one on 44 of 44 operations' response-code sets and is compared to it on path names alone, so whether a closed object is open on the wire is decided by each model's `extra` config (18 of 18 `forbid`, probe A) and by nothing either document pins.
  Seen: cmdlet `Select-String -Pattern '"additionalProperties":\s*false'` over the 17 -> 37 (per file 1 to 7), `true` -> 0, `openapi.json` -> 2; native quote-free `git grep -c -e additionalProperties` -> 38, the extra one `SitlReplayRequest.schema.json`'s `deadband` whose `additionalProperties` is a schema, not a boolean. Probe E: `operations=44 code-sets-equal=0 differing=44`, the served `422` is `#/components/schemas/HTTPValidationError` on every body route, and the served document declares no `401`, `404` or `500` anywhere; `test_the_served_path_set_is_exactly_the_frozen_path_set` (`test_envelope_freeze.py:1330-1352`) is the only served-versus-frozen pin and compares `set(paths)`.
  Expected: nothing owed for the 17; `/shutdown`'s inline object closed like `/settings`'s two, or left as the recorded exception it is not yet recorded as. Whether the served document should be held to the frozen one below the path level is `0127` D3's next step and a decision.
  How found: the two counts, recorded both ways per the brief; probe E; probe A; read.
  Intake: none (F3).
  Suggested disposition: record-only.

- [P16M5-11] S3 record-drift | docs/plans/v2/P16-M5.md:13@cf2f0bb | safety-critical: no
  Claim: The brief names `executor.py` as the home of *"the Job Object (SAFETY-CRITICAL, run-block section 5)"* and its body says the executor *"holds the Job Object"*; the Job Object is the Windows kernel object the frozen C# supervisor creates, it lives in `frontend/AutomationAI/Native/JobObject.cs` and `Services/BackendSupervisor.cs` (`0029:173-175`, `BLUEPRINT_V2_5.md:56`, which also records that v1.0 has no orphan guard), and `executor.py` holds `JobExecutor`, which is none of `run-block` section 5's seven surfaces. `JobExecutor` and *Job Object* share a word and nothing else.
  Seen: `git grep -n -i -E 'JobObject|win32job|CreateJobObject|KILL_ON_JOB_CLOSE' -- backend frontend scripts installer` -> 10 hits: `backend/app/llm/provider.py:418-419` and `backend/app/verification/engine.py:693-694` (prose citing `JobObject.cs:66`), `backend/tests/test_engine_run.py:579`, and six in `frontend/AutomationAI.Tests/`; none in `backend/app/executor.py`. Consequence for this block: X2's `safety-critical: yes` is read as the shutdown path, and the flag on `-01` and `-03` rests on the run task executing inside the executor (`run-block` section 5's interlock path), not on the executor being a listed surface.
  Expected: the brief and any later brief say *the executor that runs the controller-writing task*; the Job Object stays where `BLUEPRINT_V2_5.md:56` and `0029` put it.
  How found: the `git grep` above; the first attempt, `grep -rn -i -e 'job object' -e 'JobObject' ...`, printed nothing and is the exit-134 abort `CLAUDE.md` describes -- it is re-run in the evidence with its exit code captured, because an empty result from it was one cross-check away from being logged as *no Job Object exists*.
  Intake: none.
  Suggested disposition: record-only.

- [P16M5-12] S5 smell | backend/app/main.py:47@cf2f0bb | safety-critical: no
  Claim: The read cap is not configurable and its cost is unrecorded: `JobExecutor()` takes the default `DEFAULT_MAX_CONCURRENT_READ_JOBS = 2` and nothing -- no environment variable, no config file, no constructor call -- sets `max_concurrent_read_jobs`, although `0011:92` calls it *"the configurable"* limit and blueprint section 3 *"a configurable limit"*; nine of the ten registered tasks are `READ` and share those two lanes, and one of them holds a lane for up to `ACTIVATION_DEADLINE_S = 900.0` seconds waiting for a human in TwinCAT, so the two concurrent deploys `0138` D6 recorded as harmless hold BOTH lanes and every generate, verify, extract, formalize, draft, import and run queues behind them for the duration.
  Seen: `:47`; `:53-235` ten registrations, one `WRITE`; `:163-167` the fifteen-minute sentence; `deploy.py:88`; `jobs.py:82` `max_concurrent_reads=4` likewise never set. `:227` reads *"Ten of ten registrations are now READ but for ingest"* -- nine of ten.
  Expected: `0011`'s knob exists (an environment variable on `0032` D2's mechanism) or the record stops calling it configurable; and `0138` D6's consequence sentence carries the lane cost.
  How found: read; `grep -n -i configurable docs/decisions/0011*.md`.
  Intake: none.
  Suggested disposition: candidate.

- [P16M5-13] S5 smell | backend/app/config_store.py:14@cf2f0bb | safety-critical: no
  Claim: The module that states the fixed-key bound counts its own files wrong by three: the docstring says *"two of them since P14-F2"* (`:14`) and *"The third file exists"* (`:32`), the product holds six fixed-key files, and `openapi.json:2418` already says *"the sixth"*; `write_stored` has four callers over four files, and the *"three producers that do grow"* (`:17`) are eight (P16M4-04).
  Seen: `CONFIG_FILENAME` and `VERIFICATION_CONFIG_FILENAME` here; `REQUIREMENTS_FILENAME` (`requirements/review.py:60`), `SITL_CASES_FILENAME` (`sitl/case_store.py:50`), `SITL_CONFIG_FILENAME` (`sitl/interlock.py:281`), `REPLAY_CONFIG_FILENAME` (`sitl/replay_store.py:72`); `read_stored`/`write_stored` called from `interlock.py:296,306` and `replay_store.py:137,148` besides this module. Behaviour is right -- every read failure is the empty value and every write is one atomic replace -- and the sentence the store uses to police growth is stated against a stale count.
  Expected: the docstring counts what the tree holds, or defers to `openapi.json`'s sentence.
  How found: `grep -rn -E '= "[a-z-]+\.json"' backend/app`; `grep -rn -E 'write_stored\(|read_stored\('`; read.
  Intake: none.
  Suggested disposition: candidate.

- [P16M5-14] S5 smell | backend/app/jobs.py:253@cf2f0bb | safety-critical: no
  Claim: `get_request_payload`'s docstring names *"`executor.py:636`'s crash-recovery reclaim"* as the first reader of `payload_json`; `reclaim_expired_leases` never reads that column -- `run()` does, at `:653` -- and the cited `:189-191` for the queue columns is `:189-196` at this base.
  Seen: `:250-262`; `executor.py:760-823` selects `*` and reads `lease_expires_at`, `cancel_requested`, `attempt`, `id`; `:653` `json.loads(row["payload_json"])`.
  Expected: *"the first is `executor.py`'s `run()`, at lease time"*.
  How found: read.
  Intake: none.
  Suggested disposition: candidate.

- [P16M5-15] S5 smell | contracts/openapi.json:10@cf2f0bb | safety-critical: no
  Claim: `servers[0].url` is the template `http://127.0.0.1:{port}` and the server object declares no `variables` map, so the one variable the document names is one it never defines; unchanged since the freeze and read here because the file is in scope whole.
  Seen: `:8-13`.
  Expected: a `variables: {port: {default: ...}}` entry, or a literal URL with the port in prose.
  How found: read.
  Intake: none.
  Suggested disposition: candidate.

**Coverage.** Read whole: `executor.py` (1031), `main.py` (385), `jobs.py` (343),
`config_store.py` (239) -- 1,998 lines, F1; `contracts/openapi.json` (2599) whole, F2;
the 17 schema files 4.0.0 touched, whole -- 1,404 lines by `wc -l` (the brief's F2 said
1,515; its rederive counts files, not lines, and 17 holds); `test_contracts.py` (381)
whole; `test_envelope_freeze.py` at its 23 4.0.0 hunks read at HEAD (+1,176: `:24`,
`:41-60`, `:73-76`, `:119-141`, `:586-597`, `:655-664`, `:670-747`, `:826-856`,
`:879-882`, `:1066-1071`, `:1160-1162`, `:1191-1196`, `:1330-1436`, `:1557-1731`,
`:2277-3028`) plus `:610-756` (DEF-64's test, pre-4.0.0), `:936-961` and `:1316-1328`;
`backend/app/sitl/run.py:1-120`. Targeted reads outside the read set, each named for its
entry: `routes/sitl.py:355-418` (`SitlRunRequest`, `-05`), `:751` and `:1353` (`-10`,
`-06`); `routes/jobs.py:164-170` (`-09`); `routes/verify.py:1044-1128` by `awk` (`-08`);
`routes/generate.py` by grep (`ERR_GENERATE_BUDGET_TOO_SMALL` is raised inside the task,
not at the route -- no envelope matter); `routes/repair.py:10-13`; `sitl/replay.py:603-615`
and `:891-911` (`-07`, probe G); `sitl/deploy.py:88` by grep (`-12`); `review-p15/FINDINGS.md`
P15C-01, P15C-05, P15C-07 and the P15B index (`-01`, `-09`); `0011`, `0029:168-182`,
`0144` D12, `0149` D1, `0138` D2, `BLUEPRINT_V2_5.md:54-58` and `:225-232` by grep. Not
read: `Job.schema.json` and the 29 other schema files untouched since `v3.0.0`, `errors.py`,
the frontend Job Object source. Nothing was fixed.

## P16-M6 — the page, first half

Base `6a799c0`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers -- the brief forbids them (`0121` D3, `0160` D3), so the question was not re-put and
the put-and-declined run does not advance. No probe touched the product: one scratchpad
script, `dom_census.py`, read `app.js` as text and classified every top-level function by the
DOM-writing idioms in its body; the served route table was read in-process
(`backend.app.main:app.routes`, no request made); one `node -e` line demonstrated a strict-mode
semantic. Nothing under the repository was written; the tree stayed clean throughout
(`git status --porcelain` empty before and after, `git diff --name-only 6a799c0 -- backend
contracts` empty). The whole of `app.js` 1-4955 and of `index.html` was read in file order
(`0160` D8), the skeleton test whole, the other three UI test modules at their 4.0.0 hunks.

The two intake rows owned here are each answered. `0155` (a) (`-03`): the tuple has 32 names,
not 22 -- `P16-I4` added ten after `0155` was written -- and `appendSitlChanges` is still not
in it; but `test_ui_browse.py:161` already asserts four markup tokens absent from the
comment-stripped WHOLE script, so the tuple guards nothing that pin does not and the
derive-or-hand-write question dissolves. `0153` SO-3's skeleton half (`-04`): the module named
for the page holds no page-wide count at all and is byte-identical to `v3.0.0`; every such
count lives in `test_ui_generate.py`. What did NOT turn up, stated so the gate can read the
absence: all 31 root-relative URL constants in this half resolve to a served route with the
method the page uses (evidence section 2, `unresolved=0`), and the one inline literal
(`/ingest/{project}/findings`, `:1817`) does too; all ten `innerHTML` mentions are comment
lines (F2) and no function among the 251 declared writes markup by any of `innerHTML`,
`outerHTML`, `insertAdjacentHTML` (census: `markup-writers=0`); every element id this half
writes to is served, except `source`, which `renderInspector` creates (`:2009-2063`); every
one of the 45 journey element ids is served, all 12 boxed error boxes sit in all three shared
rules (`index.html:164-182`) and the five plain ones sit in none by design; all nine tracks,
bars and status lines are in the grouped rules (`:149-175`); `ERROR_HELP` holds 113 keys and
the backend emits 113 distinct codes (`test_ui_generate.py:377` pins it); every wire field a
renderer dereferences exists on its model (`JobModel.phase_text`, `Node.span`, the source
window, `Requirement`, `ContextBundle`, `RepairTrace`, `LlmConfigView`, the verification
report -- evidence section 3d); every request chain in this half ends in a `.catch` that
writes a visible element and re-enables what it disabled; `saveRequirements` always posts a
draft and `approveConfirmed` posts the object that was shown (`:3015-3064`); the four
refuse-before-destroy pins hold as read (`:2645-2755`, `:3627-3683`); the page's four storage
keys are pinned as a set (`test_ui_generate.py:916`). **The token surface has no finding, and
the brief's own description of it is not what the code does**: the page never fetches a
token -- there is no token route in the served table -- it is pasted into a `type="password"`
field (`index.html:1421`) after the desktop supervisor copies it to the clipboard
(`frontend/AutomationAI/MainWindow.xaml.cs:221`, by grep), remembered in `sessionStorage`
(`:1069-1071`, `0039` D2), sent only as a bearer header (`:1139-1144`), never in a query
string (`test_ui_workspace.py:162` pins `token=` absent), and this half makes no `console`
call. `ERR_REPAIR_TRACE_NOT_FOUND`'s sentence is still true (`repair/coordinator.py:135-170`
reads `AUTOMATIONAI_REPAIR_ENABLED`, default off). `GRAPH_WHOLE_DEPTH` and
`GRAPH_WHOLE_MAX_NODES` equal the store's caps and are pinned (`test_ui_graphview.py:546-547`);
`GRAPH_SEED_LIMIT` equals `MAX_QUERY_LIMIT` and is pinned (`test_ui_browse.py:273`).

- [P16M6-01] S1 bug | backend/app/ui/app.js:1671@6a799c0 | safety-critical: no
  Claim: `pollJob` ends a journey on two paths that run no journey hook -- the fatal 401/404 refusal and the `POLL_MAX_ERRORS` give-up -- so a control a journey retires only in `onProgress` survives those exits, beside a start button the same exit re-enables and a status line still reading `running`.
  Seen: `journey.onProgress` is invoked at `:1711-1713`, inside the success arm after `renderJob`. The fatal arm (`:1721-1725`) and the give-up arm (`:1726-1735`) each call `releaseButton` and `setJobError` and return; neither calls `setStatus`, so the last tick's `Job X: running (NN%)` (`:1625-1632`) stays beside the box. The hook's own contract (`:1705-1710`) says it is reached on EVERY tick, terminal ones included, "so a journey can also use it to retire a control the moment its job stops"; `RUN_JOB` (`:1516-1533`, "HOWEVER it stops" at `:1536`), `REPLAY_JOB` (`:1555-1568`) and `DEPLOY_JOB` (`:1448-1475`) declare the hook for exactly that, and `index.html` serves the three controls hidden (`#sitl-deploy-cancel` `:2438`, `#sitl-replay-cancel` `:2532`, `#sitl-run-cancel` `:2745`). By grep, the functions that touch those ids are `showSitlDeployCancel` (`:6091`), `showSitlRunCancel` (`:7039`), `showSitlReplayCancel` (`:7465`), and the hooks are `sitlDeployTick` (`:6111`), `sitlRunTick` (`:7077`), `sitlReplayTick` (`:7485`) -- names only; `P16-M7` reads them.
  Expected: `0153` D4's own sentence, "retire the control the moment its job STOPS, however it stops": a journey-ending exit either runs the hook with the terminal fact or calls a hook of its own, and the status line says what the box says. Reachable by five consecutive unreachable polls -- a backend restart mid-run -- or a 404 after a data-directory change.
  How found: read of `pollJob` as one path against the three descriptors' comments; `grep -n -E 'sitl-(run|deploy|replay)-cancel'` mapped to enclosing function names (evidence section 3d).
  Intake: none (`P16M4-05` is the wire side of the same control; `0151` D3 and `0153` D4 are the records).
  Suggested disposition: candidate (two exits in one function; `P16-M7` confirms the tick functions hide the control from nowhere else).

- [P16M6-02] S1 bug | backend/app/ui/app.js:3025@6a799c0 | safety-critical: no
  Claim: `saveRequirements` and `showRequirementsConfirm` assign `doc.approval` to whatever `JSON.parse` returned, and under the file's `"use strict"` (`:31`) that assignment throws `TypeError` on a JSON primitive, so an editor holding a quoted string, a number or `true` makes Save and Approve do nothing visible.
  Seen: `readEditedRequirements` (`:2907-2913`) returns `JSON.parse(...)` or `null`; both callers guard only `if (!doc)` (`:3017`, `:3044`) and then write `doc.approval = "draft"` (`:3025`) or `"approved"` (`:3048`). `node -e` under `'use strict'`: `Cannot create property 'approval' on string 'abc'` (evidence section 3d). `0`, `""` and `false` are falsy and get the "not valid JSON" sentence (`:3005-3013`), which is a message but a wrong one; an array survives the assignment, serialises as `[]` and is refused by the backend with a sentence. The same two assignments sit at `:6888` and `:6914` after `readEditedSitlCases` (`:6714`, its `JSON.parse` at `:6716`) -- names and lines by grep, `P16-M7` reads them.
  Expected: the refusal at `:3005` for anything that is not a JSON object -- `typeof doc !== "object" || doc === null || Array.isArray(doc)` -- so every shape a person can type into the editor gets a sentence.
  How found: read of the three functions; strict-mode semantics demonstrated with `node`.
  Intake: none.
  Suggested disposition: candidate (one guard, two callers; the cases editor twin is `P16-M7`'s to log).

- [P16M6-03] S4 test-gap | backend/tests/test_ui_generate.py:1533@6a799c0 | safety-critical: no
  Claim: `test_no_new_view_uses_inner_html` hand-names 32 renderers and asserts one token absent from each, while `test_ui_browse.py:161` already asserts four markup tokens absent from the comment-stripped whole script -- so the tuple pins nothing the file-wide pin does not, `0155` Context 9's premise that an unnamed renderer is invisible to the suite is false, and the derive-or-hand-write question `0155` (a) asks has a third answer: neither.
  Seen: the tuple (`:1564-1621`) holds 32 names -- `0155` counted 22 at `P16-I4`'s base and that block added ten; the assertion is `"innerHTML" not in _function_body(script, view)` (`:1622`), and `_function_body` asserts the function exists (`:101-104`), so a rename fails rather than passes vacuously. `test_the_script_never_uses_inner_html` (`test_ui_browse.py:161-177`) strips comments (`_script_code`, `:55`) and asserts `innerHTML`, `outerHTML`, `insertAdjacentHTML` and `document.write` absent from the whole script with a non-vacuity check. The census (evidence section 3): 251 top-level functions, 120 write DOM (56 in this half, 64 in `P16-M7`'s), `markup-writers=0`; the tuple omits 50 writers in this half -- among them `showContextText` (`:3484`, the engineer's own source, the content `:3388-3391` calls the last that should ever reach a markup path), `renderSource`, `renderInspector`, `makeRow` (parsed source), `renderContainer`, `renderDiffBody` (project text), `loadIngestFindings` (ingest warnings), `renderApplied` -- and 39 in the other half, `appendSitlChanges` (`:5352`) among them; one member, `renderSitlTargetPicker`, writes no DOM by this census (it delegates to `fillSitlTargetPicker`, which the tuple also names). The tuple's docstring (`:1551-1555`) says a renderer not named here is "invisible to this test ... the same silent hole" as `P16-G`'s AST allowlist; true of the test, false of the suite, and the analogy to a safety-critical allowlist overstates what is at stake.
  Expected: one pin per property. The whole-file pin is the derived form `0155` (a) asks about and it already exists; the tuple can be retired into that test's docstring, or kept as a non-vacuity floor (the derived writer count is at least N) if a count is wanted. What neither pin covers, if the gate wants it: `srcdoc`, `DOMParser`, `createContextualFragment`, and `href`/`src` attribute writes -- none used today (`setAttribute` targets are `data-node-id`, `aria-expanded`, `aria-valuenow`).
  How found: read of both tests; `dom_census.py` over the whole script with the 32 names as input; `grep -rn -e innerHTML backend/tests` for every assertion on the token (ten, in six modules, one file-wide).
  Intake: 0155-a.
  Suggested disposition: record-only (a test-shape choice for the gate; `P16-M11`'s census lens is handed the instance).

- [P16M6-04] S4 test-gap | backend/tests/test_ui_skeleton.py:1@6a799c0 | safety-critical: no
  Claim: the module named for the served page's pins asserts no journey, section, error-box or progress count, and is byte-identical to its `v3.0.0` state; every page-wide count `0153` SO-3 describes sits in `test_ui_generate.py`, a module named for one panel -- which is SO-3's pattern, confirmed on the skeleton side by absence.
  Seen: `git diff v3.0.0..HEAD --stat -- backend/tests/test_ui_skeleton.py` prints nothing (evidence section 3d); its eleven tests pin serving, bytes, no origin, no token, fixtures and `/ui`'s absence from the schema (`:1-12` says so). The page-wide facts: the six-section list (`test_ui_generate.py:1258`), the nine-descriptor set (`:758`), `len(error_ids) == 9` (`:2113`), `len(rules) == 3` (`:2105`), `len(codes) == 113` (`:377`), the tracks and bars derived from the descriptor count (`:2197`). Three of those tests were renamed at `P16-I`, `P16-I2`, `P16-I3` and `P16-I4` because their names encoded a count (`:628-757`, `:1221-1256`), one rename left a dangling citation for a block, and `:799-855` now pins citations mechanically. `:2113` is a hand literal beside a sibling (`:2197`) that derives the same count from the same descriptor list.
  Expected: SO-3's shape -- a page-wide fact in a page-scoped module. `test_ui_skeleton.py` is that module by name and by its own docstring ("the pins for the served UI page"); the section list, the descriptor set and the boxed-rule census belong there or the module's name does not.
  How found: whole read of the skeleton test against the four generate hunks; `git diff --stat`.
  Intake: 0153-SO3 (the skeleton half; `P16-M7` owns the panel-module half).
  Suggested disposition: candidate (move or mirror four assertions; derive `:2113` as `:2197` does -- `0153` SO-2's shape, `P16-M11`).

- [P16M6-05] S5 smell | backend/app/ui/app.js:747@6a799c0 | safety-critical: no
  Claim: the two interlock refusals a user meets first tell them to register a target "at /config/sitl" -- an API address -- while the page has carried the editor for that list since `P16-I`.
  Seen: `ERR_SITL_NO_TARGET_REGISTERED` (`:745-750`) and `ERR_SITL_TARGET_NOT_REGISTERED` (`:751-756`) both say "at /config/sitl"; `index.html:2124-2125` serves `<details id="sitl-targets">` titled "Which simulators this tool is allowed to write to" in section 6. The requirements siblings point at the page ("Use the buttons above the list", `:627-628`).
  Expected: the sentence names the control on the page, as every other `ERROR_HELP` sentence written after its panel existed does.
  How found: read of the table against the markup.
  Intake: none.
  Suggested disposition: candidate (two sentences).

- [P16M6-06] S5 smell | backend/app/ui/index.html:1476@6a799c0 | safety-critical: no
  Claim: the browse banner says "some files are missing from the tree below", which is false for the cap most likely to fire since `P16-R2`: on a project of 2,001 to 5,000 containers every file is in the tree and what is missing is the units inside the files past the seed cap, drawn as leaf rows indistinguishable from an empty file.
  Seen: `loadGraph` seeds the tree with up to `GRAPH_SEED_LIMIT` (5000, `:296`) file ids and sends no `max_nodes` (`:2205-2214`), so `SubgraphRequest.max_nodes` defaults to `MAX_SUBGRAPH_NODES` (2000, `store.py:76`, `:185-187`); since `DEF-62` the seed set counts against the cap and a wider one keeps the first 2000 sorted by id and reports `truncated` (`store.py:1400-1401`, `0158` D1). The page shows the banner on `truncated` (`:2243`) and appends "- capped" to the summary (`:2166-2171`); the roots are every file node from `/graph/query` (`:1900-1908`), so no file is missing; a file whose children were not fetched gets the `leaf` class (`:1932`). Only `/graph/query` truncating -- more than 5,000 files -- makes the sentence true.
  Expected: a sentence true of both caps ("some files below show none of their contents"), or a mark on the files whose contents were not fetched.
  How found: cross-read of `loadGraph` against `store.subgraph` as `P16-R2` left it.
  Intake: none (`0158`'s page side, not walked by that record).
  Suggested disposition: candidate.

- [P16M6-07] S5 smell | backend/app/ui/app.js:1634@6a799c0 | safety-critical: no
  Claim: `finishJob` draws every non-succeeded terminal state through the error box, so a cancel the operator asked for ends as "The <noun> ended as cancelled. The backend recorded no further detail." in a warning box, and the sentence written for that case (`ERROR_HELP["ERR_JOB_CANCELLED"]`, `:423-425`) is unreachable from a job row.
  Seen: `:1634-1648` -- `succeeded` clears the box and runs the hook; everything else calls `setJobError(journey, jobErrorMessage(job, journey.noun))`; `jobErrorMessage` (`:1277-1286`) falls through to `envelopeMessage(job.error, "The backend recorded no further detail")` when `job.error` is null, which `P16M5-03` measured is what a cancelled row carries (`error_json=None`; `ERR_JOB_CANCELLED` is never written to a row).
  Expected: `cancelled` drawn as a status, not a refusal -- the operator did it -- or the row carrying the code the table already has a sentence for (the executor half is `P16M5-03`).
  How found: read of `finishJob` against `P16M5-03`'s measurement.
  Intake: none (extends `P16M5-03`).
  Suggested disposition: candidate (the page half; `P16-M7` checks what the three Stop flows show after the cancel lands).

- [P16M6-08] S5 smell | backend/app/ui/app.js:46@6a799c0 | safety-critical: no
  Claim: seven comment sentences in this half describe a page that no longer exists, each one falsified by a count or a line elsewhere in the same file or its tests.
  Seen: `:46` "the second and last path under this prefix" and `:49` "the THIRD and last" beside `:57` "the FOURTH and last" (only the last is true); `:550` "The page has no verification pane yet -- P13-H builds one" (`index.html:1904` serves it); `:742-743` the `ERROR_HELP` census trail stops at 74 while the table holds 113 keys and `test_ui_generate.py:377` pins 113; `:4092` "deliberately not written in this file, not even inside a comment" about the `innerHTML` token that F2 counts on ten comment lines; `:4167-4168` "the pinned storage set stays at three keys" while four `_STORAGE_KEY` vars are declared (`:264`, `:265`, `:311`, `:336`) and `test_ui_generate.py:916` pins four; `index.html:794` "#browse-error and its six siblings" while the lists at `:164-166` name twelve.
  Expected: prose that agrees with the counts beside it, or no counts in prose.
  How found: read; each count re-derived by grep (evidence section 3d).
  Intake: none.
  Suggested disposition: record-only.

**Coverage.** Read whole: `app.js:1-4955` (F1) in file order, including the 4.0.0 hunks in
this half (`:45-150`, `:489-503`, `:570-579`, `:717-1020`, `:1427-1572`, `:1694-1716`,
`:2651-2710`, `:3192-3204`, `:3309-3370`, `:3629-3683`, `:3774-3805`, `:3892-3910`) and the
pre-existing code beside them; `index.html:1-2790` whole (F1, F5), CSS then markup;
`test_ui_skeleton.py` whole (368, F4). At their 4.0.0 hunks, read at HEAD:
`test_ui_generate.py` (20 hunks, +771: `:29`, `:220-388`, `:625`, `:668-856`, `:1146-1258`,
`:1261`, `:1288-1394`, `:1547-1624`, `:1768-1784`, `:1948-2024`, `:2072-2218`, `:2336-2388`)
plus `test_no_new_view_uses_inner_html` whole (`:1533-1622`) and the helpers `:64-104`;
`test_ui_apply.py` (`:215-268`, `:330-420`); `test_ui_workspace.py` (`:163-180`, `:187-214`)
plus `:90-157`, the fetch-target census, pre-4.0.0, read for the constants block. Fixtures:
inventory only -- `graph_query.json` 14,367 bytes, `graph_query_truncated.json` 1,396 bytes;
neither opened, no test raised a question about their content. Targeted reads outside the read
set, each named for its entry: `backend/app/graph/store.py:73-76`, `:166-200`, `:1366-1401`
(`-06`); `backend/app/jobs.py:64`; `backend/app/graph/models.py:240-247`, `:262-275`;
`backend/app/routes/source.py:124-136`; `backend/app/requirements/models.py:60-120`;
`backend/app/context/budget.py:158-210`; `backend/app/repair/models.py:96-256`;
`backend/app/routes/config.py:87-187`; `backend/app/repair/coordinator.py:135-170`;
`backend/app/llm/credentials.py:285-328`; `backend/tests/test_ui_browse.py:55`, `:161-177`,
`:243-282` (`-03`); `backend/tests/test_ui_graphview.py:546-547`;
`frontend/AutomationAI/MainWindow.xaml.cs:221` and `Services/BackendSupervisor.cs:103` by grep
(the token handover); the served route table in-process. `app.js` past 4955: function NAMES
and declaration lines only, by grep and by the census script, which derives each function's
line span and DOM-write kinds without any body being read -- `appendSitlChanges:5352`,
`sitlDeployTick:6111`, `sitlRunTick:7077`, `sitlReplayTick:7485`, `showSitlDeployCancel:6091`,
`showSitlRunCancel:7039`, `showSitlReplayCancel:7465`, `cancelSitlDeploy:6395`,
`cancelSitlRunConfirmed:7204`, `cancelSitlReplay:7508`, `readEditedSitlCases:6714` (its `JSON.parse` at `:6716`), and the
two `doc.approval` assignments at `:6888` and `:6914`. Not read: the body of any function
past 4955; the four `test_ui_sitl*.py` modules; the fixtures' contents; the vendored
`cytoscape.min.js`. Hunted and absent, beyond the preamble's list: no fetch failure path that
renders nothing or leaves a control disabled; no error box outside its list; no URL constant a
route does not serve or serves with another method; no page-wide fact in this half's tests that
the SITL half changed without the test being renamed (the renames are `-04`'s subject). The
brief's F3 prose ("22-name tuple") is stale by ten (`-03`); its hunt line "the page fetches its
own session token" describes a mechanism the page does not have (preamble). Nothing was fixed.

## P16-M7 — the page, second half: the SITL panels

Base `1610572`; every cite below is against it. Session model `claude-fable-5-1`, solo, no
helpers -- the brief forbids them (`0121` D3, `0160` D3), so the question was not re-put and
the put-and-declined run does not advance. No probe touched the product: two scratchpad
scripts, `page_functions.js`, which extracts fifteen of this half's functions from `app.js`
as text and runs them under `node` inside a `"use strict"` wrapper with DOM stubs, and
`pins_census.py`, which imports the four test modules' own scanners and reads the served
page in-process (`GET /ui`, the only request made). Nothing under the repository was
written; the tree stayed clean throughout (`git status --porcelain` empty before and after,
`git diff --name-only 1610572 -- backend contracts` empty). The whole of `app.js`
4956-8738 was read in file order (`0160` D8), section 6 of `index.html` whole
(`:2083-2790`) with the grouped rules at `:140-200`, and the four SITL UI test modules whole.

The four intake rows owned here are each answered. `0153` SO-3 (`-08`): not a fifth instance
but fourteen page-wide facts spread over the four panel modules, the six-section list and the
whole-script ES5 pin in all four of them. `0155` SO-2 (`-09`): the setup module's pin does
pass either way and names `sitl-roots` only in a comment, and the wall that holds the two
prefixes apart is `test_ui_sitl_replay.py:547`, which reads the sibling's exclusion list out
of its source and asserts both directions -- discharged. `0152` D2's page half (`-11`): the
refusal runs on both write paths, the promote renumbers after the highest id (proved on the
page's own function), no page path reaches `POST /sitl/cases` around the refusal, and the
API still refuses nothing. `0153` SO-2 (`-10`): the two older modules search raw bodies and
all thirty-seven of their positive pins are code-backed today. What did NOT turn up, stated
so the gate can read the absence: every one of the 105 element ids the half reaches by `el()`
is served exactly once (`start()` included, so that is the whole page's wiring); every SITL
request carries the loopback token as a bearer header -- 19 `readToken()` sites ahead of 6
`fetch` and 12 `postJson` calls, 18 chains and 18 `.catch` handlers -- and no token reaches a
query string (`token=` absent, grep exit 1); the half makes no `console` call (the two
matches are comment lines); the twelve URL constants it uses all resolve to a served route
with the verb the page sends (`P16-M6` evidence section 2); no function writes markup
(`P16-M6`'s census: 64 DOM writers in this half, `markup-writers=0`), and `appendSitlChanges`
(`:5352`) clears its list and appends `li` text nodes; both allowlist editors keep their guard
inside the one function that sends (`:5296`, `:5758`), say what an empty list means, and post
the array the confirmation showed (`:5418`/`:5432`, `:5845`/`:5859`); the run posts the
store's copy and never the editor (`:7151-7176`); the confirm pass re-submits the request
that produced the table key for key with `mapping` added (probe E1-E4, `0155` SO-1); the
cancel address is one function with three callers (`:6417`, `:7227`, `:7530`), the id
encoded; the window boxes send what was typed or leave the key out (F1-F6). **The token
surface has no finding.** One one-character deviation from *sent as typed* was hunted and
not logged: `sitlPort("0851")` sends `851` (F8).

- [P16M7-01] S1 bug | backend/app/ui/app.js:8061@1610572 | safety-critical: yes
  Claim: the promote gate decides from `how` as the result payload carries it, and `P16M4-08` proved that payload carries the model's `how` verbatim -- so a model reply that writes `confirmed` on its own proposals enables Promote on the FIRST pass, the status line tells the engineer "a variable you confirmed", and the model's column guess reaches the cases editor and the store with one click.
  Seen: `everySitlMappingConfirmed` (`:8061-8072`) answers true when every `result.mapping[i].how` reads `confirmed` and takes nothing else (arity 1; probe D2: a forged result with two model-written `confirmed` rows answers `true`, D3-D6 `false`); `syncSitlReplayPromote` (`:8077-8085`) greys the button from it and `promoteSitlReplayCases` (`:8219`) refuses from it, then appends the cases (`:8246`), writes the editor (`:8248`) and posts through `saveSitlCases` (`:8266`); `sitlReplayDoneText` (`:7870-7881`) writes "Every column below is bound to a variable you confirmed" from the same test. The fact that would catch it is on the page and unused: `sitlReplayResult` keeps the request that produced the result (`:7829-7832`), a first pass carries no `mapping` key (`sitlReplayBody` `:7598-7614`; probe D1), and by the page's own comment (`:8022-8024`) `match_columns` stamps `confirmed` only on columns that arrived on the request -- so on a first pass no row can honestly read `confirmed`, and on a confirm pass only the columns in `request.mapping` can. `test_promote_inert_until_every_mapping_reads_confirmed` (`test_ui_sitl_replay.py:839-885`) pins the string comparison and nothing about where `how` came from.
  Expected: `0149` D2's promise and `0152` D3 step 4 -- a PERSON confirms every binding. On the page: promotable only when `request.mapping` exists and every `result.mapping` row's column is in it with the same `var` (the engineer's own answer coming back), or the backend re-stamps the model's arm (`P16M3-04` / `P16M4-08`'s fix). The remaining guard -- the set lands as a draft and Approve shows the whole document -- is a second person-step over the assembled cases, not over the column bindings, which is the thing both records single out.
  How found: read of the four functions against `P16M3-04` and `P16M4-08`; probe D1-D7 (`page_functions.js`, evidence section 3).
  Intake: none (completes `P16M3-04` and `P16M4-08` on the page; `0149` D2, `0152` D3).
  Suggested disposition: fix-now (with `P16M4-08`; the page-side cross-check is one function and a test that feeds a first-pass result reading `confirmed`).

- [P16M7-02] S1 bug | backend/app/ui/app.js:6177@1610572 | safety-critical: no
  Claim: `readSitlDeployRecord` tells the deploy result address's three 404s apart by STATUS, not by code, so `ERR_SITL_DEPLOY_RESULT_UNREADABLE` and `ERR_SITL_DEPLOY_JOB_NOT_FOUND` are swallowed in silence -- a succeeded deploy whose record cannot be read draws no record, writes no sentence and never gets its "Deployed" line -- while the function's own comment says a refusal never touches the error box and its code writes the box for every non-404.
  Seen: `if (result.status === 404) { return; }` (`:6177-6179`) sits before `refusalMessage`; `routes/sitl.py:832-857` answers 404 for all three codes and its docstring (`:826-830`) says the unreadable case "is worth telling apart"; `ERROR_HELP` holds a sentence for each (`:850`, `:854`, `:859`) that this path never reaches; `DEPLOY_JOB.onSucceeded` (`:1466`) calls the same function with "Deployed. The record is below.", written only on `ok` (`:6170-6172`), so after a succeeded deploy with a broken manifest the status line stays at `renderJob`'s last tick and the record area stays empty. The comment at `:6157-6159` ("A refusal here NEVER touches the journey's error box") is contradicted by `:6180-6183` and `:6186-6188`. The cases reader (`:6812-6815`) and the replay reader (`:7837-7853`) separate their 404s by code, as `0032` D1 and the page's own comments (`:6807-6811`, `:7814-7819`) require. Second: `sitlDeployRecordFetched` is set true BEFORE the fetch (`:6132-6133`), so a 404 at the moment progress crosses `SITL_DEPLOY_STAGED_PROGRESS` is never retried mid-flight, and a deploy that ends other than `succeeded` then keeps no record on screen at all.
  Expected: the cases and replay readers' shape -- `NOT_READY` silent mid-flight, `JOB_NOT_FOUND` and `UNREADABLE` named -- and a comment that matches the code.
  How found: read; `routes/sitl.py:826-858` (targeted read outside the read set, named under Coverage).
  Intake: none.
  Suggested disposition: candidate.

- [P16M7-03] S1 bug | backend/app/ui/app.js:7790@1610572 | safety-critical: no
  Claim: `confirmSitlReplayMapping` clears the mapping tables and nulls `sitlReplayResult` BEFORE it posts, so a refused confirm pass -- a mistyped variable that `check_mappings` rejects, which `:7430-7432` names as expected -- leaves the error box and nothing to correct: the table and the engineer's typed answers are gone, the button then answers "There is no imported mapping on screen to confirm", and the only way back is a fresh import, which is a new job and a model call.
  Seen: `:7787` builds the body from `sitlReplayResult.request`; `:7790` `clearSitlReplayResult()` (`:7646-7657`: `sitlReplayResult = null` and every table emptied); `:7794` posts; the catch (`:7806-7811`) releases the button and writes the error; nothing restores. A refusal from inside the job lands the same way: `finishJob` writes the box and the tables are already empty. The setup editor states the page's rule for this case at `:5327-5330` ("A refused save must leave the engineer's typing on screen to correct") and `postSitlRoots` repeats it (`:5789-5792`).
  Expected: clear on success (`renderSitlReplayResult` renders whole anyway, `:8000-8012`), or keep the table until a result replaces it.
  How found: read.
  Intake: none.
  Suggested disposition: candidate (move one call).

- [P16M7-04] S1 bug | backend/app/ui/app.js:6115@1610572 | safety-critical: no
  Claim: `P16M6-01`'s page half, confirmed: each Stop is hidden from exactly two places -- its tick's terminal branch and the next press of its start button -- so after `pollJob`'s two hook-less exits all three survive with their job ids set, and a press then posts a cancel that no poller follows.
  Seen: `showSitlDeployCancel(false)` at `:6115` (tick), `:6463` and `:6517` (start); `showSitlRunCancel(false)` at `:7081`, `:7128`, `:7193`; `showSitlReplayCancel(false)` at `:7489`, `:7682` (start; its catch at `:7736-7741` nulls the id, and the control was never shown there). The ids are cleared only on the terminal tick (`:6113`, `:7079`, `:7487`), and the run's confirmation opens on `sitlRunJobId` alone (`:7058`). After a give-up: an `ok` answer leaves the status line saying STOPPING (`:6415`, `:7225`, `:7528`) for ever; a 404 lands in the error box; a backend that restarted and re-ran the job (`P16M5-01`) answers `ok` to a cancel the page cannot see land.
  Expected: what `P16M6-01` asks of `pollJob`; on this side nothing -- the tick is the right place, and the exits that skip it are the defect.
  How found: grep of every call to the three show functions; `pollJob`'s exits as read at `P16M6-01`.
  Intake: none (extends `P16M6-01`; `P16M4-05` is the wire side).
  Suggested disposition: candidate (with `P16M6-01`; no change on this half once `pollJob` runs the hook on every exit).

- [P16M7-05] S5 smell | backend/app/ui/app.js:6063@1610572 | safety-critical: no
  Claim: a reload orphans whatever is running -- the page remembers no job, resumes no poll and offers no box to re-attach -- so a deploy watching for fifteen minutes or a run writing to a controller keeps going with no Stop anywhere on the page.
  Seen: every SITL state variable is a plain `var` initialised null or false (`:6063-6064`, `:7008-7009`, `:7434-7456`); `start()` (`:8269`) fetches nothing and follows nothing; the only job-id input is the run's `deploy_job_id` box (`index.html:2740-2742`), which names a deploy to check against and cannot address a running job; after a reload the status lines read their served text ("Nothing deployed yet." `:2447`, "Nothing run yet." `:2754`, "Nothing imported yet." `:2556`). `P16M4-05`'s question -- what the Cancel shows after a reload -- answers: nothing, because the row is never looked at again.
  Expected: a decision rather than a fix: either "a page load is a fresh session" written where `0151` D3 declined `cancel_requested`, or a read of the running rows at start that re-arms the Stop for a job of the page's own types.
  How found: read of `start()` and the three state blocks.
  Intake: none (`P16M4-05`).
  Suggested disposition: candidate.

- [P16M7-06] S1 bug | backend/app/ui/app.js:6888@1610572 | safety-critical: no
  Claim: `P16M6-02`'s twin lands at three sites in this half: `saveSitlCases` and `showSitlCasesConfirm` assign `doc.approval` to whatever `JSON.parse` returned, and `promoteSitlReplayCases` hands the same value to `appendSitlReplayCases`, which assigns `doc.cases` -- under the file's `"use strict"` (`:31`) a quoted string, a number or `true` throws `TypeError` and the click does nothing visible.
  Seen: `readEditedSitlCases` (`:6714-6720`) returns `JSON.parse(...)` or null; the callers guard `if (!doc)` (`:6879`, `:6905`, `:8240`) and `repeatedCaseId` tolerates a primitive (`(doc && doc.cases) || []`, `:6761`; probe B4); then `:6888`, `:6914` and `:8173` assign. Probe C1-C5 under a strict wrapper: `Cannot create property 'approval' on string 'abc'`, `... on number '42'`, `Cannot create property 'cases' on number '42'`, `... on boolean 'true'`; a document whose `cases` is a string reaches `cases.push is not a function` (C4). `0`, `""`, `false` and `null` get the "not valid JSON" sentence (C7) -- a message, but a wrong one; an array survives, serialises as `[]` (C6) and is refused by the backend. At the promote the box was cleared first (`:8217`), so the throw leaves no trace at all.
  Expected: `P16M6-02`'s guard, in `readEditedSitlCases` so all three callers inherit it: `typeof doc !== "object" || doc === null || Array.isArray(doc)` refused with a sentence.
  How found: read; `page_functions.js` C1-C7 (evidence section 3).
  Intake: none (`P16M6-02`'s twin).
  Suggested disposition: candidate (one guard in the reader; with `P16M6-02`).

- [P16M7-07] S5 smell | backend/app/ui/app.js:6097@1610572 | safety-critical: no
  Claim: every non-terminal tick re-enables the Stop button, undoing the disable the press just set, so while a cancel is in flight the control reads pressable again and a second press posts a second cancel -- and for the run re-opens the confirmation over a job that is already stopping.
  Seen: `showSitl{Deploy,Run,Replay}Cancel(true)` sets `button.disabled = false` unconditionally (`:6097-6099`, `:7045-7047`, `:7471-7473`) and each tick calls it (`:6119`, `:7086`, `:7493`); the press sets `disabled = true` (`:6410-6413`, `:7220-7223`, `:7523-7526`) and only the refusal arms restore it (`:6428-6430`, `:7238-7240`, `:7541-7543`), which reads as a disable meant to hold until the terminal tick. `showSitlRunConfirm` (`:7057-7065`) checks `sitlRunJobId` only, not `sitlRunStopping`. A second cancel answers `ok` or 409, both silent (`:6419-6426`), so the cost is a control that misstates its state for the window between the press and the checkpoint -- about two seconds for a deploy, the rest of a case for a run (`:7024-7026`). No test pins the button's disabled state either way (`test_ui_sitl_deploy.py:544-549` and `test_ui_sitl_cases.py:801-812` assert the show calls, which is the line that re-enables).
  Expected: `if (on && !stopping)`, or a disable the tick respects.
  How found: read of the three pairs.
  Intake: none.
  Suggested disposition: candidate.

- [P16M7-08] S4 test-gap | backend/tests/test_ui_sitl.py:140@1610572 | safety-critical: no
  Claim: `0153` SO-3's census over the four panel-scoped modules: fourteen page-wide facts are asserted in them, most more than once, and the fifth instance the brief expected is not one but many.
  Seen (`pins_census.py` section 1, evidence section 4): the six-section list in all four (`test_ui_sitl.py:140`, `test_ui_sitl_deploy.py:192`, `test_ui_sitl_cases.py:313`, `test_ui_sitl_replay.py:304`; a fifth copy is `test_ui_generate.py:1258`, `P16M6-04`); the whole-script ES5 pin in all four with four different vacuity floors (300 at `:476`, 380 at `:660`, 440 at `:938`, 400 at `:1308`; the file declares 617 `var`); whole-file ASCII in three (`:486`, `:947`, `:1319` -- the last also `index.html`); storage keys `== 4` in two (`:704`, `:987`; the set is `test_ui_generate.py:916`); the three boxed-error lists in two (`:661`, `:519`); one `pollJob` in two (`:364`, `:866`); `ERROR_HELP == 113` against the backend census (`test_ui_sitl_replay.py:1274-1286`; also `test_ui_generate.py:377`); nine descriptors (`:867`) and the exact hook set (`:863`); the exact cancel set over the served page (`:904-910`, deliberate under `0153` D2 and the one entry a record placed); the journey-claimed id set from every descriptor (`test_ui_sitl.py:593-599`); every `sitl-*` id in the WHOLE script served (`:489-507`, which covers the other three panels' ids). `test_ui_sitl_cases.py:846-847` says of two of its own that this is "0153 standing obligation 3 holding for a fourth time".
  Expected: one home per fact. `test_ui_skeleton.py` is named for the page and holds none of them (`P16M6-04`): the ES5 and ASCII pins belong there once, as do the section list, the storage set, the boxed lists and the descriptor count; the four modules keep what is theirs -- which ids a panel serves and what its functions do.
  How found: read of the four modules whole; census by pattern.
  Intake: 0153-SO3.
  Suggested disposition: candidate (`P16-M11`'s census lens; a move, not a rewrite).

- [P16M7-09] S4 test-gap | backend/tests/test_ui_sitl.py:601@1610572 | safety-critical: no
  Claim: `0155` SO-2 as it stands: the setup module's derived pin does pass either way -- it names `sitl-roots` on one line and that line is a comment (`:584`; F6) -- and the thing that holds the two prefixes apart is one module over, `test_ui_sitl_replay.py:547-605`, which reads the sibling's exclusion list out of its source text and asserts both directions.
  Seen: `test_ui_sitl.py:601-608` derives the panel set by excluding four prefixes and asserts none is journey-claimed; today that set holds 38 ids, 16 of them `sitl-roots-*`, none claimed (census section 3). Rename the editor to `sitl-replay-roots-*` and the set shrinks to 22 with the assertion green. `test_ui_sitl_replay.py:573-581` reads the `element.startswith("...")` literals from the sibling and asserts `sitl-replay` in and `sitl-roots` out; `:589-592` asserts the derived set is larger than 22; `:594-605` asserts every reached `ROOTS_ELEMENTS` id is in the set and every `REPLAY_ELEMENTS` id is not. That is the wall SO-2 asked for, and it exists. Its own soft spot: the regex at `:573` reads one syntactic form, and a sibling rewritten to a tuple-and-`any()` empties `excluded` so `:574` fails loud -- the safe direction.
  Expected: nothing owed; the obligation is discharged by `P16-I4`'s own test. Recorded so the next rename argues against `:547` and not against a comment.
  How found: read of both tests; census section 3.
  Intake: 0155-SO2.
  Suggested disposition: record-only.

- [P16M7-10] S4 test-gap | backend/tests/test_ui_sitl_deploy.py:473@1610572 | safety-critical: no
  Claim: `0153` SO-2's pin shapes as they occur here: the two older modules search RAW function bodies, so every positive token pin in them is one a comment could satisfy -- C36's shape -- and the body scanner all four share tracks one quote character, which four wrapped quoted phrases in this half's comments already cross.
  Seen: `test_ui_sitl.py` and `test_ui_sitl_deploy.py` use `_function_body` with no comment stripping; `test_ui_sitl_cases.py:178-228` and `test_ui_sitl_replay.py:194-238` added `_code_only` after "a red run" and say why. Thirty-seven positive pins from the two raw modules re-checked against comment-stripped bodies: all code-backed today, none prose-satisfied (census section 2). The deploy module's negative pins (`:473-477`, `:514-523`) fail the other way -- a comment mentioning `.href` or `"cancelled"` turns them red, which is loud. `_balanced` (`:66-94` in each module) tracks `"` only: eight comment lines in the half carry an odd count (`:5517-5518`, `:7029-7030`, `:8105-8106`, `:8254-8255` -- four phrases wrapped across two lines), no brace sits inside any of them today, and a lone `"` in a body comment would scope the body wrong with no failure. The exact-list and exact-set pins with no integer: the section list (four copies), the cancel set (`test_ui_sitl_cases.py:904`), the hook set (`:863`), the assignment set (`:596-601`); `re.findall` censuses over served markup: the sections, the cancel buttons, ids served once (`test_ui_sitl_replay.py:328-336`, floor 20); integer floors: 12 (`test_ui_sitl.py:503`, `:609`), 20, 22 and the four `var` floors.
  Expected: `_code_only` in every module that pins a token present, or one shared scanner; a scanner that drops comments before it counts quotes.
  How found: read; census sections 2 and 2b.
  Intake: 0153-SO2.
  Suggested disposition: record-only (`P16-M11`).

- [P16M7-11] S3 record-drift | backend/app/ui/app.js:6760@1610572 | safety-critical: no
  Claim: `DEF-67`'s page half re-derived: the page refuses the shape on both write paths and renumbers on the promote, no page path reaches `POST /sitl/cases` around the refusal, and the API still refuses nothing -- so the register's two rules, one truth stands, and when the run does keep one recording for two results the page draws two cards with one path and no remark.
  Seen: `repeatedCaseId` (`:6760-6771`; probe B1-B6) runs in `saveSitlCases` (`:6883`) and `showSitlCasesConfirm` (`:6909`) before the approval is set, pinned at `test_ui_sitl_cases.py:544-553`; `postSitlCases` has exactly those two callers (`test_ui_sitl_cases.py:501-502`) and the promote posts through `saveSitlCases` (`:8266`; `test_ui_sitl_replay.py:1047-1052`); `appendSitlReplayCases` (`:8151-8175`) renumbers after the highest id and skips taken ones (probe A1-A5: 001,002 + import -> 003; the same import twice -> 004; a hand-typed 004 -> 005; a gap 001,003 -> 004, not 002; an empty editor -> 001), `sitlCaseId` pads to `CASE_ID_FORMAT`'s width (`test_ui_sitl_replay.py:1011-1021`); `composeSitlCaseSource` joins and dedupes on "; " (A7-A9). The run posts `sitlStoredCases.cases` (`:7162`, `:7176`) -- the store's copy, so a duplicate written by another client goes to the run unrefused -- and `renderSitlRunResult` (`:7362-7391`) draws each result's `timeline_ref` as its own line (`:7351-7357`) with no comparison across results. `P16M3-10`: every import is `CASE-001`; `P16M1-19` (`run.py:1084`) is where the recording is lost.
  Expected: `DEF-67`'s fix in the backend (`P16M1-19`); on the page, nothing owed. A note in the results view when two cards name one recording would be an honest extra.
  How found: read; `page_functions.js` A1-A9, B1-B6.
  Intake: DEF-67 (`0152` D2's page half).
  Suggested disposition: DEF-67.

- [P16M7-12] S5 smell | backend/app/ui/app.js:6001@1610572 | safety-critical: no
  Claim: the sentence an empty target picker produces -- "No registered target has been read yet ... Press Read the registered targets first" -- is written at three sites and is false in the two states an engineer is likeliest to meet after the first: a read that succeeded and found nothing registered, and a save that removed the target the picker had selected.
  Seen: `:5999-6006` (pre-flight), `:6465-6473` (deploy), `:7130-7138` (run) test `!targetId`; `fillSitlTargetPicker` (`:5171-5186`) leaves a picker with no options at value "" after a successful read of `[]`, and restores `chosen` by assignment (`:5183-5185`), which a select answers with "" when that option is gone. `renderSitlRegistered` says the true sentence for the empty case one panel up (`index.html:2151-2154`).
  Expected: "Nothing is registered, so there is nowhere to deploy. Add a target in the panel above" when `sitlRegistered` is `[]`, and the read-first sentence only when it is null.
  How found: read.
  Intake: none.
  Suggested disposition: candidate (three sentences, one condition).

- [P16M7-13] S5 smell | backend/app/ui/app.js:8259@1610572 | safety-critical: no
  Claim: the promote's status line says the cases were "sent to be stored as a draft" before `saveSitlCases` runs, and `saveSitlCases` returns without sending on the duplicate refusal its own comment names (`:8251-8253`) -- so on that path one panel says sent and the other says Not stored, which is the two-panel disagreement the comment says it avoids; and `test_ui_sitl_replay.py:1075` pins the word "sent".
  Seen: `:8259-8265` then `:8266`; `saveSitlCases` `:6883-6886` returns after `sitlCasesDuplicateRefusal` ("Not stored.", `:6774`); the pin at `test_ui_sitl_replay.py:1071-1077` requires "sent to be stored" in the last status the promote writes.
  Expected: "Added to the cases below -- the cases panel says whether it was stored", which claims only the act that has happened at that line.
  How found: read.
  Intake: none.
  Suggested disposition: candidate (one sentence and one pin).

- [P16M7-14] S5 smell | backend/app/ui/app.js:6722@1610572 | safety-critical: no
  Claim: the cases journey is the one journey in this half whose missing-token refusal goes to the status line (`role="status"`) rather than to an alert element, and its loader takes that exit before clearing the error box.
  Seen: `sitlCasesTokenMissing` (`:6722-6728`) calls `setStatus(CASES_JOB, ...)`; the other ten token refusals in the half write `setSitlError` (`:5245`), `setSitlRootsError` (`:5707`), `setSitlPreflightError` (`:6011`), or `setJobError` for DEPLOY (`:6402`, `:6478`), RUN (`:7143`, `:7212`) and REPLAY (`:7515`, `:7686`, `:7778`); `loadSitlCases` returns at `:6788` before `setJobError(CASES_JOB, "")` at `:6791`, so a previous refusal stays in the box beside the token sentence on the line. `#sitl-cases-status` is `role="status"` (`index.html:2674`) and `#sitl-cases-error` `role="alert"` (`:2675`).
  Expected: the sentence in the box, as its siblings do.
  How found: read; grep of every "Paste your session token" site in the half.
  Intake: none.
  Suggested disposition: candidate.

- [P16M7-15] S5 smell | backend/app/ui/app.js:7839@1610572 | safety-critical: no
  Claim: the page's own sentence for `ERR_REPLAY_RESULT_NOT_READY` tells the engineer to "Press Import again to read it", and Import starts a new job and a model call; and `P16M4-09`'s question is answered by structure -- the page composes none of the four NOT_READY sentences, because every result read follows `succeeded`.
  Seen: `:7838-7844`; the only callers of the three result readers are the descriptors' `onSucceeded` (`:1466`, `:1527`, `:1566`) and the deploy's mid-flight fetch, which is silent on 404 (`P16M7-02`); `explainCode` (`:1236-1244`) does compose the backend's message and `ERROR_HELP`'s sentence as two sentences for the codes it shows, so the four contradictory sentences `P16M4-09` names would reach a reader only through a path this page does not have. NOT_READY after `succeeded` needs the result file to lag the state flip, which the task's order does not allow (`P16-M3`'s read: the file is written at the last checkpoint).
  Expected: "the result was not there to read; reload the page and import again", or no sentence, since the state is unreachable.
  How found: read of the three readers against the descriptors.
  Intake: none (`P16M4-09`).
  Suggested disposition: record-only.

**Coverage.** Read whole: `app.js:4956-8738` (F1) in file order -- the setup panel and its
helpers (`:4956-5474`), the folder editor (`:5476-5884`), the connection test
(`:5886-6051`), the deploy control (`:6053-6521`), the cases pane (`:6523-7002`), the run
and its results (`:7004-7391`), the import panel (`:7393-8267`) and `start()`
(`:8269-8738`); `index.html:2083-2790` (section 6 whole) and `:140-200` (the grouped
rules); `test_ui_sitl.py` (699), `test_ui_sitl_deploy.py` (706), `test_ui_sitl_cases.py`
(1,004) and `test_ui_sitl_replay.py` (1,319) whole (F3). `test_ui_skeleton.py` was read by
grep rather than whole -- it holds no line naming SITL (grep exit 1) and `P16M6-04` found it
holds no page-wide count -- which is a narrowing of the brief's `all` and is named here.
Targeted reads outside the read set, each named for what needed it: `app.js:1152-1260` (the
shared helpers `setStatus`, `setJobError`, `showBox`, `releaseButton`, `explainCode`,
`refusalMessage`; `P16M4-09`, `-02`, `-15`) and `:1440-1575` (the DEPLOY, CASES, RUN and
REPLAY descriptors; `P16M6-01`, `-04`, `-15`); `routes/sitl.py:826-858` and a grep of that
file for `ERR_SITL_DEPLOY_` (`-02`); `ERROR_HELP`'s keys for the nine result codes by
grep (names only). The brief's line "No reading of `app.js` before 4956 beyond a function's
name" was therefore departed from for 245 lines, the two blocks the carried-in questions
cite by line. `index.html:201-2082` was not read; the served page was used whole for the
id census (`GET /ui` in-process), which is what makes the 105-ids claim page-wide. Not
read: the SITL modules the panels drive, the routes beyond the 33 lines above, the
fixtures, the vendored `cytoscape.min.js`. Hunted and absent, beyond the preamble's list:
no `innerHTML`, `outerHTML`, `insertAdjacentHTML` or `document.write` in the half (the
file-wide pin at `test_ui_browse.py:161`, `P16M6-03`); no anchor, `href`, `file://` or
`window.open` around the two paths the half prints (`:6300-6310`, `:7346-7357`); no
`Number()` on an observed value (`:6575-6580`); no fetch at start-up (`:8269-8735`); no
second polling loop; no `remember(` in the half; no request chain without a `.catch`. The
brief's F4 prose ("the DOM-writing function `0155` (a) says the innerHTML tuple omits")
holds and is answered at `P16M6-03`; its hunt line "the loopback token in every SITL fetch"
holds as read (preamble). `P16M3-24` (a boolean column arrives as `int` writes): the page
draws every case value through `sitlObservedValue` as text (`:6595`, `:6610`), so an
engineer sees `1` where the run will see an `int` for a `BOOL` -- the page shows what it
was given and cannot show what the run will refuse; not a page finding. Nothing was fixed.

## P16-M8 — the verification stack

Base `854667e` for every cite below: HEAD at open was `fed402d` (origin one behind by the
held P16-M7 verdict, RC-4), the brief names `854667e`, and `git diff --numstat 854667e HEAD`
over the eight read-set files is empty, so the two are the same bytes for this surface.
Session model `claude-fable-5-1`, solo, no helpers -- the brief forbids them (`0121` D3,
`0160` D3), so the question was not re-put and the put-and-declined run does not advance.
No engine run and no probe against the product: one scratchpad script, `probes_m8.py`,
calls `translate_pou`, `classify_pou`, `_resolve_property`, `models_for_claims` and
`parse_output` as pure functions -- eleven sections, A to K -- and the six timer helper
modules are read back out of their own emitted text and simulated in Python against
scan-resolution reference timers. Nothing under the repository was written; the tree stayed
clean throughout (`git status --porcelain` empty before and after, `git diff --name-only
854667e -- backend contracts` empty). Read whole, in file order (`0160` D8): `smv.py`
(4,151), `engine.py` (956), `engine_binary.py` (71), `store.py` (103); the four test
modules at every 4.0.0 hunk, read at HEAD, plus `test_verification.py:749-819` whole.

**Every Phase 15 fix-now on this surface is present in the tree and pinned** (the list
below is X1's checklist; each line names the code and the pin). Read against each other,
the fixes did not break their neighbours -- but three of the four S1 entries below sit
BESIDE a fix site and are the same false-proved class the fixes closed: a construct the
translator reads one way while the PLC does another, silently. **What did NOT turn up**,
stated so the gate can read the absence: the spawn (`engine.py:682-720`) is untouched since
`v3.0.0` (the six 4.0.0 hunks are `:358`, `:397`, `:439`, `:478`, `:534`, `:622` -- the
exit-code check, the resolver and the model selection) -- `create_subprocess_exec` with the
model as a PATH, `_KEEP_ENVIRONMENT` still one name, the product-owned cwd, `kill()` then
`wait()` on the bound, the model file unlinked in `finally`; the backend still spawns in
exactly the two places `engine_binary.py:9-11` names (P15R-G X4, census over
`backend/app`); no `shell=True` and no `os.system` anywhere in the four modules, and
`creationflags` only in the `_run_engine` docstring sentence that says none is passed; the
report path is derived from the job id only. **The hunt items answered:**
the timer arms as coded match the reference for every input sequence of length 7 (probe G;
`P16M8-11` for what pins that and `P16M8-13` for the one corner the record leaves open),
and a retrigger during a running pulse is ignored, in `TP_clk` by the `et >= PT` guard and
in `TP_abs` by the `pulse` arm winning; the widening rule: a path qualified TWICE at two
roots falls back to the claim POU and the unresolved half comes back `unverifiable` naming
the model (`test_engine_run.py:1008`), a path qualified NOT AT ALL takes the claim POU --
quote-driven, as `0123` D1 says -- and a declaration-only head never roots (`:983`); the
engine has NO warnings channel of its own -- `EngineOutcome` carries `reason` for
`unverifiable` and `EngineOutputError` carries `.output`, and the report's `warnings` are
the agent's, pinned stored-and-served at `test_verify_route.py:349` and defaulted for a
2.0.0 document at `:445` (the route half is `P16-M4`'s, whose carry-in agrees); `DEF-60`
is fixed as the register's owner line names it and the `PermissionError` shape can recur
only through a write to a real executable outside the retry, of which the suite has none
(below); the four-copy census is `P16M8-12`.

**Phase 15 fix-nows on this surface, met in code** (id, the 15R row, the fix, the pin):

- `P15E-01` (P15R-E): present -- `_Term` (`smv.py:1281`) is carried up `_execute`
  (`:2680-2730`), `live` narrows by the negated jump condition and a poisoned construct
  over-approximates the rest; pinned `test_a_guard_clause_return_guards_what_follows_the_if`
  (`test_smv_translation.py:1014`, the guarded define text present and the unguarded absent
  -- a text pin OF the semantics, the right shape for a translator). Neighbours: `-03`,
  `-09`.
- `P15E-02` (P15R-E): present -- `_own_jumps` (`:1257`) recurses, a nested loop keeps its
  own `EXIT`/`CONTINUE` and hands `RETURN` up, `_body_jumps` (`:2945`) reads it; pinned
  `:1034`. Neighbour: `-03`.
- `P15E-03` (P15R-E): present -- `_case_match` (`:2784-2835`) takes the whole arm to a
  recorded nondet on one unencodable label; `_CASE_LABEL_RE` (`:983-986`) and
  `subset.py:959-962` carry the identical signed grammar; pinned `:1057` and `:1078`.
  Neighbour: `-04`, the dotted label neither grammar admits.
- `P15E-04` (P15R-E): present -- `_fits` (`:504`) refuses in `_unify` (`:2561`) and
  `_coerce` (`:2606`); pinned `:1095` (the nondet origin and the wrapped literal absent).
  Neighbour: `_init_for` (`:1986-1991`) turns a refused initialiser into the type default,
  `-04`'s second half.
- `P15E-05` (P15R-F, `0126`): present -- the three abstract bodies (`:3980-4088`), `Q` a
  DEFINE over the current trigger, the TP start nondeterministic and gated on a rise;
  pinned line for line (`ABS_MODULE_BODIES`, `:869-925`) plus three token tests
  (`:929`, `:944`, `:955`); probe G2: every reference trace for PT 0..3 is reachable.
- `P15E-06` (P15R-F): present -- `rise & et >= PT : 1` (`:4143`); pinned line for line
  (`CLOCK_MODULE_BODIES`, `:2093`) and `:970` (token); probe G3/G4: `TP_clk` equals the
  reference and the mid-pulse fall-and-rise on `1011111` gives `1110000`.
- `P15E-07` (rode P15R-E/F): the eight pins above exist; their shape is `-11`.
- `P15E-08` (P14R-A, `0116` D6): present -- step 3 at `engine.py:484`; pinned
  `test_engine_run.py:1459` (three spellings, one name) and `:1477` (an out-of-subset row
  stays unreachable through step 3).
- `P15F-02` (P15R-G): present -- `engine.py:417`, a non-zero exit beside a parsed
  `proved`/`refuted` raises; pinned `:673` (both verdicts), `:705` (the exit-0 control) and
  `:726` (the `unverifiable` exemption), all through a canned `_run_engine` (`:645`):
  behavioural, no binary, and the exemption pinned so the check cannot widen.
- `P15F-05`, `P15F-06` (P14R-A, `0123`): present -- `_property_root` (`:489`) and the root
  taken first in `models_for_claims` (`:521`, the claim walk as fallback); pinned `:941`,
  `:959` (byte-identical models wherever the quote landed), `:983`, `:1008` and `:1345`
  (`windows_engine`, a verdict end to end).
- `P15F-07`..`P15F-10` (P14R-A): `formalize.py` and `test_formalize.py` -- not on this
  surface (`P16-M10`'s read set); not met here, forward-appended.
- `P15F-11` (P15R-G): the engine half present -- `test_verify_route.py:922`
  (`EngineUnavailable` breaks the loop, the call count proves it) and `:963` (k-of-n keeps
  its verdicts); the absorb arm at `:860` with the per-requirement keying.
- `P15F-14` + `P15J-09` (P15R-K, `DEF-60`): present -- `_retry_engine_write`
  (`test_engine_run.py:1096`: five attempts, 0.1 s doubling, `PermissionError` only,
  re-raised after the last), `_copy_engine_into` through it, `pinned_engine_root`
  module-scoped for the runners (`:1133`), `tamper_engine` function-scoped for the one
  writer (`:1163`); pinned `:1177` (the schedule through an injected sleep, three claims,
  no scanner provoked). F5 rederived: the register carries the entry once. Recurrence: the
  suite copies or rewrites the real executable in `test_engine_run.py` only and both sites
  go through the retry; `test_verify_route.py:795` resolves the vendored file in place and
  `test_engine_binary.py:195` writes a 36-byte impostor once. A different temp-file pattern
  recurs it only by writing a real `.exe` outside the retry; the residual is the digest
  step READING a fresh copy while a scanner holds it, which no observation supports.
- `P15F-15` (P15R-G): present -- `store.py:73-75`; pinned `test_verify_route.py:1048`
  (the replace recorded through a monkeypatched `os.replace`) and `:1014` (three torn
  shapes refused by name, the route half). Neighbour: `-10`.
- P15R-G X4: `engine_binary.py:9-11` still names exactly two spawn sites and the grep over
  `backend/app` finds `provider.py:427` and `engine.py:700`, no third.
- `P15J-03` (P15R-E): present -- `test_smv_translation.py:646` exact equality.
- `P15F-01` (P15R-H + P15R-I) and `P15F-03` (P15R-G): the route's; on this side the engine
  emits no warning and carries the transcript verbatim on `EngineOutputError.output`
  (`engine.py:417-425`), which `:860` shows reaching the log.
- `P15F-04` (P15R-H): `contracts/` -- `P16-M5`'s; not met here.

- [P16M8-01] S1 bug | backend/app/verification/smv.py:3346@854667e | safety-critical: no
  Claim: `_bind_timer` and `_bind_edge` keep the LAST call site's trigger as the instance's only trigger (`:3346`, `:3421`), so an instance called in both arms of one `IF` is driven by the second arm's binding alone -- on the corpus, `PRG_Cip.tonCipPhase` is `TON_abs(tonCipPhase_trig_2)` with `tonCipPhase_trig_2 := ((!(eStationState = Running)) & FALSE)`, identically FALSE, and the CIP phase timer can never fire in any model of `PRG_Cip`, in either timer mode.
  Seen: each call appends its own DEFINE (`tonCipPhase_trig := ((eStationState = Running) & TRUE)` for the `Running` arm, `PRG_Cip.TcPOU:19`; `_trig_2` for the `ELSE` arm, `:24`) and then overwrites `instance.trigger`; `_var_section` (`:3797`) and `_fairness_section` (`:3900`) read only the last, so the fairness line is `(!tonCipPhase_trig_2 | tonCipPhase.Q)`, trivially true. Probe C1: the corpus model in both modes; C2: a synthetic twin with a `TON` and an `R_TRIG` in two arms gives `ton_trig_2 := ((!bRun) & FALSE)` and `rtrig_clk_2 := FALSE`. Probe K over the 32 corpus POUs with an implementation: nine instances in four PROGRAMs carry a second binding -- `PRG_Cip.tonCipPhase` directly, and eight timers and edges inside `fbCylinder` and `fbValve`, inlined into `PRG_Capper`, `PRG_Cip`, `PRG_Filler` and `PRG_Palletizer`, whose bodies run once per arm. `_clock_timer` (`:3348`) reads the same two call sites for the PRESET and its comment names `PRG_Cip` as the corpus case; the trigger beside the preset was not read.
  Expected: the module docstring's soundness sentence -- every real behaviour still in the model. `AG !PRG_Cip.tonCipPhase.Q` proves against this model and is false on the PLC after 300 s of `Running`; `EF PRG_Cip.tonCipPhase.Q` refutes. For mutually exclusive arms the sound trigger is the disjunction of every call site's guarded trigger; two sequential calls on one path are a semantic choice that takes a record.
  How found: read of `_bind_timer` against `_clock_timer`'s comment; probes C and K (`probes_m8.py`, evidence section 3).
  Intake: none.
  Suggested disposition: fix-now (with a record for the sequential-call case; the corpus fixture is the pin).

- [P16M8-02] S1 bug | backend/app/verification/smv.py:3327@854667e | safety-critical: no
  Claim: a timer called under a guard is modelled as called with `IN = FALSE` on the scans the call is skipped (`:3327-3330` conjoins the guard into the trigger), so its `Q` reads FALSE and a clocked `et` resets to 0 where the PLC freezes both; an edge detector under the same guard is bound as if called every scan -- `_bind_edge` (`:3392-3421`) hands the guard to `_compile` for the `CLK` expression (`:3398`) and never conjoins it into the clock -- so `previous` tracks `CLK` on skipped scans and the rising edge a resumed call would see is deleted.
  Seen: probe D1: `IF bEnable THEN tonX(IN := bIn, ...); rtrigX(CLK := bIn); END_IF` emits `tonX_trig := (bEnable & bIn)` and `rtrigX_clk := bIn`. Control D2: an inlined FB under the same guard freezes correctly -- `fbInner_bIn__1 := (bEnable ? bIn : fbInner_bIn)` -- because `_call_block` (`:3458`) passes the guard into the body and `_assign_slot` keeps the old value; the helper-module boundary is where the freeze is lost. `TON_abs`'s `Q := trig & fired` reads the masked trigger, so on a skipped scan `Q` is FALSE by construction; `TON_clk`'s `!trig : 0` restarts the count on resume, where a real `TON`'s `ET` (system-time based) spans the skipped interval and may fire on the first resumed call -- deleted in the other direction.
  Expected: a skipped call leaves the instance's state and outputs as they were -- `next(state) := guard ? f(...) : state` and a `Q` that holds. `AG (!bEnable -> !tonX.Q)` proves against this model and is false on the PLC; the CASE-step idiom (`1: ton(IN := TRUE); IF ton.Q THEN nStep := 2;`) is where it lands.
  How found: read; probe D.
  Intake: none (`P15E-12`'s guards are the input's own-output guards, a different site).
  Suggested disposition: fix-now with a record (a semantic model choice, `0126`'s shape).

- [P16M8-03] S1 bug | backend/app/verification/smv.py:2909@854667e | safety-critical: no
  Claim: the `FOR` counter is a constant after the loop -- the last unrolled value -- whichever iteration ended it: after an early `EXIT` the model reads `nI := 0sd16_4` where the PLC leaves the exiting iteration's value, and after a non-literal bound it reads `0sd16_8`, the unroll bound, a number no ST text says.
  Seen: `_execute_for` sets `slot.value = counter` per round (`:2909`) and never disturbs it after; the jump arm (`:2921`) and the remainder arm (`:2929`) call `_over_approximate_body`, which nondets only what the BODY assigns (`_targets_of`, `:3027`), and the counter is written by the header. Probe A1: `FOR nI := 1 TO 4 DO IF aFlags[nI] THEN EXIT; END_IF END_FOR nFirst := nI;` gives `nFirst__2 := 0sd16_4` and `nI := 0sd16_4` with zero nondet rows for `nI`; A2: `FOR nI := 1 TO nLimit` gives `nI := 0sd16_8`. The search-loop idiom `nFound := nI` is what this deletes: `AG (nFirst <> 2)` proves.
  Expected: the counter joins the over-approximation whenever the trip count is not known -- `P15E-02`'s own rule applied to the one variable the loop itself writes; a completed literal loop may keep a stated final value.
  How found: read of `_execute_for` beside `P15E-02`'s fix; probe A.
  Intake: none.
  Suggested disposition: fix-now (one more slot in the jump and remainder arms).

- [P16M8-04] S1 bug | backend/app/verification/smv.py:983@854667e | safety-critical: no
  Claim: a qualified enum literal -- `E_State.Run`, the only spelling a `{attribute 'qualified_only'}` DUT admits -- is not a CASE label to `_CASE_LABEL_RE` (`:983-986`, identifiers without a dot), so `E_State.Init: bMotor := FALSE;` is one leaf whose target does not parse and `_execute_assignment` returns at `:3071` before any nondet, row or note: the arm's write is dropped silently, and the classifier passes the same leaf as an in-subset enum statement (probe B4). As an initialiser, `eState : E_State := E_State.Run` becomes `init(eState) := Init` (`_init_for`, `:1986-1991`, falls to `_default_for` when `_literal` answers None) with no row saying so.
  Seen: probe B1: `bMotor` has no row and no DEFINE in the model of a CASE with two qualified labels, `abstractions: []`; B3: `init(eState) := Init` for a declared `:= E_State.Run`, no note; B2 (bare `Init:`/`Run:`, the control): both arms guarded and the initialiser honoured. In an expression `eState = E_State.Run` becomes `cond_nd1` and `eState := E_State.Idle` a nondet -- sound, recorded, and lossy enough that a qualified-only state machine proves nothing. `subset.py:959-962` carries the identical regex, so `_leaves` still equals `statements` and the agreement pin holds while both are wrong the same way.
  Expected: section 9.2's never-silently-skipped: a label the grammar does not admit takes the arm to a recorded nondet (`P15E-03`'s rule, one step earlier), an initialiser the compiler cannot value is recorded, and `Type.Literal` resolves like the bare literal. A model where `bMotor` is frozen at FALSE proves `AG !bMotor` for a state machine that sets it.
  How found: read of `_parse_body`'s label mirror beside P15R-E's signed-label change; probe B.
  Intake: none (suspected duplicate half in `P16-M9`: the classifier's `in_subset=True` on the same leaf, forward-appended).
  Suggested disposition: fix-now (the grammar in both files in one commit, per P15R-E X3, with the classifier half).

- [P16M8-05] S5 smell | backend/app/verification/smv.py:3348@854667e | safety-critical: no
  Claim: `_clock_timer`'s guard against two call sites with different presets is re-armed by a third: `T#1S`, `T#2S`, `T#1S` clocks the timer at 100 ticks and reports no disagreement.
  Seen: probe F1 (two sites) answers `TON_abs` with the two-sites reason on the row and a `timer-abs` abstraction; F2 (three) answers `TON_clk(ton_trig_3, 100)` with origin `bounded clock: PT = T#1S = 100 ticks`, `timer-abs rows []`. The disarm clears `clocked` and writes `preset_why`, and the next resolving call reads neither before it re-arms.
  Expected: once two presets disagree the instance stays abstracted for the rest of the walk.
  How found: read; probe F.
  Intake: none.
  Suggested disposition: candidate.

- [P16M8-06] S5 smell | backend/app/verification/engine.py:484@854667e | safety-critical: no
  Claim: step 3 of `_resolve_property` rewrites any bare token the POU declares, LTL operators included: against a POU declaring `X : INT`, `G (bStart -> X bRun)` becomes `G (bStart -> X_v bRun)`.
  Seen: probe H1; the function's docstring says the modalities are in neither direction of the map, which is true only while no POU declares a variable by that name; `_RESERVED` already lists `X F G U V S T Y Z H O` as the names the translator renames on collision, so the list exists.
  Expected: the engine's reserved words excluded from step 3, or the failure named -- today it is a syntax error, zero verdicts, `EngineOutputError`, absorbed with the notes sentence: loud, not silent.
  How found: read; probe H.
  Intake: none.
  Suggested disposition: candidate.

- [P16M8-07] S5 smell | backend/app/verification/engine.py:621@854667e | safety-critical: no
  Claim: `models_for_claims` is still claim-driven after `0123` moved selection to the property: a requirement whose property names its own root and for which the agent made no claim is never posed, and neither is one whose only claim sits on a different requirement.
  Seen: probe I1: no claims -> `[]`; one claim -> `REQ-Z`; a claim on another requirement only -> `[]`. The loop at `:621-626` walks `claims` and looks `posed` up by `claim.req_id`; `_property_root` needs no claim.
  Expected: a decision -- `0109` D6b's "nothing could be asked" keeps the item agent-produced, which for a property that determines its own model is a choice rather than a necessity.
  How found: read; probe I.
  Intake: none.
  Suggested disposition: candidate (a decision for the gate).

- [P16M8-08] S5 smell | backend/app/verification/smv.py:3940@854667e | safety-critical: no
  Claim: `_property_section` admits five keywords verbatim (`_KEYWORD_RE`, `:3940-3956`) and `parse_output` reads one output shape (`_SPEC_RE`, `engine.py:118`): an `INVARSPEC` or `PSLSPEC` property is emitted, the engine answers `-- invariant ... is true`, and the parser raises `EngineOutputError` for zero specifications.
  Seen: probe J1 (three keywords emitted verbatim) and J2 (the invariant shape raises; the specification shape parses to `proved`). Whether such a text can be STORED is `check_property`'s question (`formalize.py`, `P16-M10`'s).
  Expected: emit what the parser reads, or read what the emitter emits.
  How found: read; probe J.
  Intake: none.
  Suggested disposition: record-only (`P16-M10` for reachability).

- [P16M8-09] S5 smell | backend/app/verification/smv.py:2680@854667e | safety-critical: no
  Claim: when a construct poisons what follows (a loop carrying `RETURN`), the tail's ASSIGNMENT targets are nondet'd and its INVOCATIONS are not executed at all, so an instance first called in the tail never enters the model: probe E1 emits no `tonX` VAR line, no `tonX_trig` and no `fbInner`, and `bOut := bOut_nd1`. Sound -- nothing the model declares is wrong -- but a property naming `tonX.Q` is `unverifiable` with a reason that names no construct (`_unrepresented_reason` finds no abstraction row for it), and an instance called before the poison and again inside it keeps the earlier binding only (`-01`'s shape).
  Expected: the tail's instances materialised and their state nondet'd, or the reason sentence naming the jump.
  How found: read of the poison arm; probe E.
  Intake: none.
  Suggested disposition: record-only.

- [P16M8-10] S5 smell | backend/app/verification/store.py:73@854667e | safety-critical: no
  Claim: `P16M4-03` confirmed on this surface -- `write_report` has no `try/finally` (`:73-75`), so a failure between `write_text` and `os.replace` strands `<job_id>.json.tmp` -- and the sibling is a FIXED name, so two writers of one job id (`P16M5-01`'s reclaimed re-run beside a still-running original) share one temp file and can tear the very file the replace protects.
  Seen: grep census over `backend/app`: six other replace-writers use the same `name + ".tmp"` sibling (`config_store.py:194`, `requirements/review.py`, `sitl/case_store.py`, `sitl/replay_store.py:214`, `sitl/run_store.py:114`, `sitl/staging.py:280`, `:497`, `:507`); `apply.py:581` and `external_assets.py:209` use `mkstemp`/`NamedTemporaryFile`. `read_report`'s raises (`FileNotFoundError`, `ValueError` -- `JSONDecodeError` and `UnicodeDecodeError` are ValueErrors) are what the route's arms catch (`P16M4-01`).
  Expected: the family's shape; not this module's defect alone.
  How found: read; grep.
  Intake: none (`P16M4-03`).
  Suggested disposition: record-only.

- [P16M8-11] S4 test-gap | backend/tests/test_smv_translation.py:929@854667e | safety-critical: no
  Claim: the four "semantic" timer tests beside the line-for-line pins assert a substring of the emitted module body (`:929`, `:944`, `:955`, `:970` -- `"  Q := trig & fired;" in body` and its siblings), C36's translator cousin the brief named, so the semantics of `0126`'s arms are held by the exact-text lists (`ABS_MODULE_BODIES` `:869`, `CLOCK_MODULE_BODIES` `:2093`) and by nothing behavioural in pytest, the `windows_engine` runs excepted.
  Seen: probe G is the behavioural shape -- every emitted body read out of the model text, asserted equal to the transcription, and simulated against scan-resolution reference timers: `TON_abs` and `TOF_abs` contain every reference trace for PT 0..3 over 128 inputs of length 7 (`missing 0`), `TP_abs` likewise under both expiry conventions, `TON_clk` and `TOF_clk` equal the reference for PT 1..4 (`mismatches 0`), `TP_clk` equals reference A; G5: a held input cannot restart a `TP` (`False`) -- `0126` D4's claim proved by reachability rather than grepped.
  Expected: one simulation-backed pin per module, into which the token tests retire.
  How found: read of the hunk; probe G.
  Intake: none (`P15E-07`'s shape).
  Suggested disposition: record-only (`P16-M11`).

- [P16M8-12] S3 record-drift | backend/tests/test_verification.py:749@854667e | safety-critical: no
  Claim: `0150` SO-4's copy on this surface: `test_the_product_now_has_six_agent_prompts` asserts seven -- an exact set of `id:` values read from every `prompts/*.md` (`:801-816`), not an integer -- and its own docstring flags its name for this review; nothing else on this surface counts prompts.
  Seen: grep of the four test modules for `agent_prompts|PROMPTS_DIR`: this test and its module constant only. The pin's shape is robust (a set, a file glob, no floor); the name is the falsehood.
  Expected: the rename in the fix wave; the one-census-or-four question is `P16-M11`'s, forward-appended.
  How found: read of `:746-819`.
  Intake: 0150-SO4.
  Suggested disposition: record-only (the rename rides any fix-wave commit that touches the file).

- [P16M8-13] S5 smell | backend/app/verification/smv.py:4143@854667e | safety-critical: no
  Claim: `TP_clk` resolves a corner `0126` and the pin leave unstated: a rising edge arriving on the EXPIRY call (the first call at which `et = PT` and `Q` falls) starts a new pulse -- reference A, `Q := rise | et < PT` with `rise & et >= PT : 1` -- where an implementation that checks the edge only while idle at the START of the call consumes it unseen (reference B).
  Seen: probe G3: 0 mismatches against A, 98 of 512 against B, all at that corner; G4 on `1101111` at PT=3: model `1111110`, A `1111110`, B `1110000`. The mid-pulse case the pin covers (`1011111` -> `1110000`) agrees under both.
  Expected: the convention stated in `0126` or the module comment, with the Beckhoff `TP` body as the authority; a deterministic module cannot hold both readings.
  How found: probe G.
  Intake: none.
  Suggested disposition: record-only (`P16-M12`, records against reality for `0126`).

**Coverage.** Read whole: `smv.py` (F1, 4,151 lines in file order -- the types and the
expression grammar, the declarations, the duration grammar, the statement tree and the two
jump walks, the slots and instances, the builder's flattening, resolution, the preset
resolver, compilation, execution with the `_Term` carry, the invocations and the timer
binding, rendering, the helper and clock modules); `engine.py` (956), `engine_binary.py`
(71), `store.py` (103). At their 4.0.0 hunks, read at HEAD: `test_smv_translation.py`
(`:636-652`, `:835-990`, `:1008-1120`, `:2083-2140`), `test_engine_run.py` (`:28-40`,
`:633-752`, `:895-1032`, `:1080-1260`, `:1336-1382`, `:1425-1492`), `test_verify_route.py`
(`:20-32`, `:53-64`, `:342-395`, `:475-520`, `:848-1082`, the engine half),
`test_verification.py` (`:740-825`, which holds `:749` whole); `review-p15/FINDINGS.md:61-205`.
Targeted reads outside the read set, each named for what needed it: the `P15E-*`, `P15F-*`,
`P15J-03` and `P15J-09` entries' `Claim`/`Expected`/`Suggested disposition` lines of
`review-p15/FINDINGS.md` by awk (the checklist needs the claim, which the table does not
carry); the `exit:` blocks of `docs/plans/v2/P15R-E.md`, `P15R-F.md`, `P15R-G.md`,
`P14R-A.md` and `P15R-K.md` (what 15R claimed, by pin name); `subset.py:959-962` (the label
grammar P15R-E X3 says lands in both files) and, through the probe, `classify_pou` as a
black box; `PRG_Cip.TcPOU` whole (`-01`); a grep of `backend/app` for spawn sites and for
replace-writers (`-10`, P15R-G X4); `test_smv_translation.py:792-816` and
`test_engine_run.py:782-805` (the synthetic and claim helpers the probe mirrors). Not read:
`subset.py` beyond those four lines, `spans.py`, `models.py`, `formalize.py`, the route half
of `test_verify_route.py`, the records `0122`-`0127` themselves (the disposition table
stood in). Hunted and absent, beyond the preamble: no `.tmp` left by the probes; no
`stdin` other than `DEVNULL`; `_SUFFIX_RE` peels only a dotted member or a subscript, never
a substring; `_rendered` raises rather than passes an unmapped trace symbol through;
`parse_output` refuses a count mismatch in both directions. The brief's line "Probes are
pure-function calls in a scratchpad -- never an engine run" held: `probes_m8.py` spawns
nothing and the assembler re-runs it. Nothing was fixed.

## P16-M9 — the L1 lane, context and the subset

Base `854667e` for every cite below: HEAD at open was `3c347b1` (origin one behind by the
held P16-M8 verdict, RC-4), the brief names `854667e`, and `git diff --numstat 854667e HEAD`
over the eighteen read-set files is empty, so the two are the same bytes for this surface.
Session model `claude-fable-5-1`, solo, no helpers -- the prompt read "in solo", the
prompt-forbids form, so the question was not put and the put-and-declined run stays at 70
(`0158`'s derivation, `0160`'s header). No ingest against the repository's projects dir and
no HTTP client: one scratchpad script, `probes_m9.py`, import-only against throwaway stores
and copies under the scratchpad -- six sections, A to F -- re-run by the evidence assembler so
the pasted output is the evidence file's own run. Nothing under the repository was written;
`git diff --name-only 854667e -- backend contracts scripts frontend installer testdata eval
.github` is empty. Read whole, in file order (`0160` D8): `graph/store.py` (1,693),
`graph/project_walk.py` (528), `context/sources.py` (643), `context/budget.py` (366),
`context/__init__.py` (15), `parsers/twincat_unwrap.py` (359), `parsers/serializer_twincat.py`
(427), `verification/subset.py` (1,394); `test_context_staleness.py` (568) and
`test_context_pool_batches.py` (347) whole; the eight other test modules at every 4.0.0 hunk,
read at HEAD.

**Every Phase 15 fix-now on this surface, and both R-row closures, are present in the tree
and pinned** (the checklist below is X1's; each line names the code and the pin). Read against
each other the fixes did not break their neighbours -- but the widest finding here is older
than all of them and sits under the one safety-critical surface this block reads end to end:
the unwrap does not recognise the implementation element TwinCAT's own exports carry
(`P16M9-01`), and every fixture the gate's suites have ever run is in a form TwinCAT does not
write (`-14`). **What did NOT turn up**, stated so the gate can read the absence: the path
guard `resolve_readable_source` is AST-identical to its `v3.0.0` self under the venv with the
blob decoded UTF-8 (digest `a3bb67d9...c912`, the value `0141` E7 printed), the four era-diff
hits on its name are the call site and comments, and `test_context_read_boundary.py` is
untouched since `v3.0.0`; every store write is one `BEGIN IMMEDIATE`/`COMMIT` with
`_safe_rollback`, every reader connection closes in `finally`, and `store.py` carries no
`with conn:` (the repository's own trap); `LineMap`'s validator holds blocks ascending and
disjoint, so `rewrap`'s one-pass assumption is checked on every `model_validate_json`;
`rewrap_file`'s two reads of one path are closed by the hash check. **The hunt items
answered:** the cap keys on id order (`sorted(visited)[:max_nodes]`, `store.py:1401`) and
reports `truncated`; the width is 495, re-derived (F6, probe A2), one batch at 495, two at
990, four at 1980, and the answer is the same under a 999-variable reader; a pool at
`MAX_QUERY_LIMIT` is five chunks of 1000 and `C(5,2)=10` requests, each seeded at the cap
(probe A4's 10 over 5 chunks reproduces the arithmetic) -- and every one of the ten reports
`truncated` on a result that lost nothing (`-03`); the last odd seed rides in a short last
chunk whose spare capacity is what makes the both-ends filter load-bearing (`0159`'s M09,
still pinned at `:242`); a stale file inside a pair is cut at the read boundary, not the pool
(`build_code_chunks` runs after `select_pool`, `sources.py:565-573`); staleness compares the
SHA-256 of the bytes it slices with the stored `content_hash` (never mtime or size), serves
nothing for a stale file, sends nothing for it, names it once (probe C1); the dominant-ending
rule holds at every branch on the corpus shapes and the four arm tests, and the two cases it
gets wrong are `-06`; the walk's degradation paths swallow nothing on the parse read and
everything on the read after it (`-02`); `subset.py`'s two lines are the signed label
grammar and the 1,392 around them still mean what `P15-E` read, with one leaf shape neither
file admits (`-04`); the one L1 seam authored across sessions -- `P16-R1`'s read boundary
under `P16-R2`'s pairwise fetch -- composes cleanly (C1 runs on R2's code).

**Phase 15 fix-nows and R-row closures on this surface, met in code** (id, the row, the fix,
the pin):

- `P15A-01` + `P15B-04` (P15R-A): present -- `warnings_for_project` reads two arms
  (`store.py:1160-1171`), a `LEFT JOIN` on `files` and a segment match for the rows no
  `files` row can reach; pinned `test_an_unreadable_root_reaches_the_route_with_no_files_row`
  (`test_findings_route.py:164`, outside this read set, named) and
  `test_an_unreadable_root_is_reported_not_silently_empty` (`test_walk_degradation.py:428`).
  Neighbour: `-09`, the segment arm across projects.
- `P15A-02` (P15R-A): present -- `ingest_project` catches `OSError` per file at the parse
  (`project_walk.py:500-513`), degrades to `WARN_WALK_PATH_UNREADABLE` and continues; pinned
  `test_a_file_unreadable_at_parse_time_degrades_not_aborts` (`:355`); probe B3 reproduces it.
  Neighbour: `-02`, the same window one seam later.
- `P15A-08` (P15R-A): present -- `reap_walk_warnings` (`store.py:1072-1116`, `substr` prefix,
  never `LIKE`) called first by both persistence paths (`project_walk.py:288`, `:385`); pinned
  `test_reingesting_the_same_troubled_tree_keeps_one_row` (`:399`); probe F1 shows the reaper
  scoped to the walked directory.
- `P15A-03` -> `DEF-62` (P16-R2, `0158`/`0159`): present -- the cap at `store.py:1400-1402`,
  `_batches` (`:101-105`) under all four IN-list helpers (`:1220`, `:1244`, `:1269`,
  `:1298-1299`, the edge lookup nested), `_IN_LIST_BATCH_SIZE = 495` with the measurement in
  its comment (`:78-98`); pinned by the `seedcap` and `varlimit` groups
  (`test_store.py:1067-1347`, four and four) and `test_subgraph_ignores_nonexistent_seeds`
  unchanged; the caller by `test_context_pool_batches.py` whole. The two numbers `0159` hands
  a reviewer re-derive: 495 (F6, probe A2) and `C(5,2)=10` (probe A4). Neighbours: `-03`,
  `-08`, `-12`, `-13`.
- `P15C-02` (P15R-C, `0124` D1-D2, safety-critical): present -- `_dominant_line_ending`
  (`twincat_unwrap.py:157-173`) and `_block_line_ending` (`:176-188`), applied at `:309` and
  `:323`; pinned `test_an_ending_less_block_takes_a_crlf_majority`, `..._an_lf_majority`,
  `test_a_tied_container_defaults_its_ending_less_block_to_crlf`,
  `test_an_evidence_free_container_defaults_to_crlf` (`test_twincat_unwrap.py:394-447`), the
  two `Speed.Get`/`Speed.Set` rows of `FB_PUMP_BLOCKS` and the golden (`:97`, `:99`;
  `fb_pump.json:161`, `:185`), and `test_filling_the_empty_declaration_lands_the_container_ending`
  (`test_serializer_twincat.py:560`, byte counts over `rb` bytes). Neighbours: `-05`, `-06`.
- `P15C-06` (P15R-C, `0124` D3, safety-critical): present -- `_CDATA_TERMINATOR` in the
  plain-block refusal set (`serializer_twincat.py:212`); pinned
  `test_cdata_terminator_in_a_plain_text_block_is_refused` (`:480`), the docstring corrected
  with the check.
- `P15D-05` (P15R-D, `0125` D3): present -- `select_pool` reads the project at
  `limit=MAX_QUERY_LIMIT` (`sources.py:358-360`) and `STORE_CAPPED_MARKER` rides last in
  `excluded` (`:607-614`); pinned `test_a_project_beyond_the_old_default_read_previews_whole`
  and `test_a_store_capped_read_is_reported_in_excluded` (`test_context_preview_route.py:433`,
  `:454`). Neighbour: `-03`, the marker on an uncut read.
- `P15D-06` -> `DEF-61` (P16-R1, `0140`/`0141`): present -- `GraphStore.file_index_state`
  (`store.py:1455-1485`, one `SELECT`), `_read_source` hashing the bytes it slices
  (`sources.py:200-228`), the per-file verdict and `stale_note` in `build_code_chunks`
  (`:388-436`), the fold into `excluded` before the marker (`:593-605`); pinned by
  `test_context_staleness.py` whole (seventeen tests in four groups) and the five
  `file_index_state` pins (`test_store.py:555-612`); probe C1 reproduces the three shapes.
  Neighbours: `-07` (what the fresh text is decoded with), `-10`.
- `P15D-04` (P15R-D, `0125` D1): on this surface only the `ContextBundle` docstring
  (`budget.py:185-204`, the `+14/-3` hunk) and the unit pin
  `test_a_budget_that_cannot_fit_a_fixed_section_reports_it_excluded`
  (`test_context_budget.py:396`); the refusal itself is `generate.py`'s (`P16-M4`).
- `P15E-03` (P15R-E, X3): present -- the signed label grammar at `subset.py:959-962`, byte
  for byte `smv.py:983-986`; pinned `test_a_negative_case_label_is_stripped_as_a_label`
  (`test_verifiable_subset.py:644`). Neighbour: `-04`, the dotted label neither admits.
- `P15A-05` (candidate): standing -- `_byte_offset` re-encodes with `errors=errors`
  (`twincat_unwrap.py:151-152`), so the lossy rung's anchors are still skewed; `0124` D5's
  composition pin (`test_apply_route.py`, `P16-M10`'s) keeps the splice unreachable.
- `P15A-11` (candidate): standing -- `len(raw_block.content.splitlines())` at `:311`.
- `P15A-07` (candidate): standing -- `changed_files` still has its one dormant caller and
  `FileChangeReason` no deletion member (`store.py:120-130`); `-10` is the shape it would own.
- `P15A-04` (candidate): standing -- `check_schema_version` compares the graph stamp only
  (`store.py:541-571`), which is what leaves `-05`'s old maps undetectable.
- `P15C-01`, `P15C-05`, `P15C-07` (P15R-B): `executor.py` and `jobs.py` -- `P16-M5`'s; not
  met here. `P15C-03`, `P15C-04` (record-only, candidate): `apply.py` and `generate.py` --
  not on this read set; the text door was read at `apply.py:372-434` for `-05` only.
- `P15A-06`, `P15A-09`, `P15A-10`, `P15A-12`: `st_parser.py` and `builder.py`, unchanged
  since `v3.0.0` and out of scope (`0160` D1); not read.

- [P16M9-01] S1 bug | backend/app/parsers/twincat_unwrap.py:76@854667e | safety-critical: yes
  Claim: `_TAG_RE`'s CDATA alternative (`:76-77`) admits a block only when `<![CDATA[` follows `<Implementation>` immediately, so the form TwinCAT's own exports carry -- `<Implementation>`, a newline, `<ST><![CDATA[...]]></ST>`, a newline, `</Implementation>` -- is captured by the plain alternative (`:78-79`) as a plain-text block whose content IS the `<ST>` element, and the text door then writes a container without that element or refuses the edit.
  Seen: probe D1 on `ClockGenerator.TcPOU` (a Beckhoff atlanta demo, vendored): stage structured, 0 warnings, the implementation block `cdata_wrapped=False`, its bytes `\n      <ST><![CDATA[(* Clock generat` ... `)]]></ST>\n    `; the `extracted_text` handed to the ST parser carries `<ST><![CDATA[` at index 177, and the parsed POU's chunk carries two lines with the element, so the model sees them; `encode_block_text` plus `rewrap` on that block gives `<Implementation>nCycleTime := 1;\n</Implementation>` -- `<ST>` count 1 before, 0 after -- and the re-unwrap of the written container is structured with 0 warnings and 2 blocks, so `prove_round_trip` (`apply.py:437`) would pass the write; `_check_replacement` refuses a replacement carrying `<` (every comparison) for the same block. Census over `testdata/**/*.TcPOU`: the 42 hand-authored containers (`st`, `project`, `multiplc`, `ambiguous`, `lossy`, `malformed`) are all direct-CDATA; the 64 vendored public exports (54 of the 60 atlanta files, all 10 PackML) are all `<ST>`-wrapped; 494 such implementation blocks, 96 carrying `<` or `&` in their ST. No record, ledger or plan named the element at `854667e` (0 files under `docs/`; this section and its carry-ins are the first) and nothing in `backend/app` does (0 files). Declarations are direct-CDATA in both worlds, which is why the rest of the parse holds.
  Expected: the module docstring's own promise -- a block's body captured literally, `cdata_wrapped` true for a CDATA body -- applied to the element TwinCAT emits: the CDATA alternative tolerant of the `<ST>` wrapper (or an `<ST>`-aware alternative), the wrapper preserved as unchanged bytes outside the block, the text door landing inside the CDATA section. As it stands an apply to any real export either removes the implementation element (TwinCAT reads no implementation) or is refused on the first `<`, and the byte-faithfulness proof passes either way because every byte outside the substituted range is, in fact, unchanged.
  How found: read of `_TAG_RE` against the vendored corpus; probe D1 (unwrap, rewrap, re-unwrap, `_check_replacement`, parse-and-chunk, census).
  Intake: none.
  Suggested disposition: fix-now with a record (the apply/serialization gate, `0020` D6) and a real-format fixture with its golden (`-14`).

- [P16M9-02] S1 bug | backend/app/graph/project_walk.py:318@854667e | safety-critical: no
  Claim: `_persist` re-reads every parsed file's bytes for the network scan (`_network_scans` at `:357`, through `_decode_source_text`, whose `raw = path.read_bytes()` at `:318` has no handler) after `index_file` has run for all of them, so a file that becomes unreadable between its parse and the persist -- the window P15A-02 named, now the length of the whole parse phase for the first file walked -- raises out of `ingest_project` and fails the job after the index is written and before any phase-2 or walk warning is appended.
  Seen: probe B2: a copy of FB_Pump deleted immediately after its own parse; `ingest_project` raised `FileNotFoundError` naming the file; afterwards its `files` row and 6 nodes are indexed and `ingest_warnings` holds 2 rows against 4 for the clean run (B1) -- the per-file parser warnings landed inside `index_file`, the phase-2 and walk warnings never did, and no `network_exchange` edge was written. Control B3: the same file unreadable AT parse degrades to one `WARN_WALK_PATH_UNREADABLE` row with `files_indexed` 1, P15A-02's fix as pinned. `routes/ingest.py` catches `ProjectPathRejectedError` only (`:105`), so the job fails generically.
  Expected: section 6's ladder one seam further: the text read once at parse time and carried on the result, or the scan's read caught per file and degraded to the same warning family, with the walk warnings still appended.
  How found: read of `_persist` beside the P15A-02 handler; probe B.
  Intake: none.
  Suggested disposition: fix-now.

- [P16M9-03] S1 bug | backend/app/context/sources.py:309@854667e | safety-critical: no
  Claim: `_edges_among`'s pairwise branch ORs every pair request's `truncated` into `capped` (`:309`), but a pair seeds exactly the cap, so `subgraph` sets `truncated` whenever any seed has a neighbour outside that pair -- which is the next chunk of the same pool -- while the edges among the pair are complete by construction; the flag is therefore True for every pool over the cap with one edge across a chunk boundary, `select_pool` folds it into `store_capped` (`:369`), and the preview and the page carry `STORE_CAPPED_MARKER` for every project wider than `MAX_SUBGRAPH_NODES` when nothing was cut.
  Seen: probe A4 at a cap of 4 over the pool `test_context_pool_batches.py` uses: 10 requests, 10 report `truncated`, `capped=True`, and the returned keys equal the database's edges restricted to the pool (12 of 12, none missing, none extra); one uncapped request over the same pool answers `truncated=False` with the same 12; `select_pool` answers `store_capped=True` and the bundle's `excluded` ends with the marker; at the real cap the same pool is `False`. `0158` D2's rule -- if any batch comes back truncated, `store_capped` stays True -- rests on the helper's docstring sentence "a cut anywhere means the ordering signal was capped", which the pairwise design falsifies: the both-ends filter (`:312`) discards every edge an expansion could reach, so an expansion cut cannot remove an edge the branch would keep. Either side of the cap the signal also means different things: the single-request branch counts expansion edges into `_degree` and the pairwise branch drops them. The marker's wording ("may be incomplete") is what keeps the label from being false in words; `0141` D4 renders it on the page as a sentence.
  Expected: `capped` from the pairwise branch False unless a pair's own seed set was cut, which the chunking makes impossible -- or a marker that names what was cut; a project over 2,000 nodes previewing without a cap sentence when nothing was capped.
  How found: read of `_edges_among` against `subgraph`'s capacity arithmetic; probe A4.
  Intake: none (`0158` D2 is the decided rule; this is its premise).
  Suggested disposition: fix-now with a record amending `0158` D2's rule; the pins at `test_context_pool_batches.py:238` and `:296` move with it (`-13`).

- [P16M9-04] S1 bug | backend/app/verification/subset.py:959@854667e | safety-critical: no
  Claim: P16M8-04's classifier half: `_CASE_LABEL_RE` admits neither a dot nor a `#`, so `E_State.Init:` and `E_State#Init:` are not labels to `_statements`, the label is fused into the arm's first statement as one unit, and `_expression` passes that unit in-subset with reason `enum`, because `_path_contribution` (`:1214-1215`) answers `enum` for any dotted path whose head is an enum unit without reading the member -- `E_State.Bogus:` and `eState := E_State.Bogus;` are `enum` and inside too.
  Seen: probe E: `'E_State.Init: bMotor := FALSE;' in_subset=True reason=enum`, the same for `E_State.Bogus` and for `E_State#Init`; the bare `Init:` control strips the label and reports `bMotor := FALSE;` as `bool`; `statements()` returns the fused unit, which is why `smv.py`'s `_leaves == statements` agreement holds while the translator drops the write (P16M8-04). The expression use `IF eState = E_State.Run` is `enum` and inside, which is right.
  Expected: the label grammar admitting `Type.Literal` and `Type#Literal` in both files in one commit (P15R-E X3's rule), and the enum arm of `_path_contribution` checking the member against `unit.literals`, reporting `unresolved` for one the enum lacks.
  How found: the M8 carry-in; read of `_path_contribution`; probe E.
  Intake: none (P16M8-04's other half, forward-appended).
  Suggested disposition: fix-now with P16M8-04.

- [P16M9-05] S5 smell | backend/app/parsers/serializer_twincat.py:386@854667e | safety-critical: yes
  Claim: `encode_block_text` normalises to `block.line_ending.sequence` (`:386-387`) and the apply layer hands it the block from the map persisted at ingest (`apply.py:524`, `:432`; the docstring at `:376` requires the persisted map, `0033` D8), so a map written before P15R-C still carries `lf` for its ending-less blocks and the text door still splices LF into a CRLF container -- `0124` D2's stated consequence -- and nothing stamps a map with the classifier that wrote it, so an upgraded install carries P15C-02 until every project is re-ingested and no reader can tell which maps are old.
  Seen: probe D2d: the v3.0.0 golden's `FB_Pump.Speed.Get` declaration block (`line_ending=lf`, empty) through today's `encode_block_text` emits `b'VAR\nrLast : REAL;\nEND_VAR\n'`; `LineMap` carries no version field (`line_map.py:170-182`); `check_schema_version` compares the graph stamp only, which P15R-C did not move; the container hash check (`rewrap`, `:266-272`) sees only whether the FILE changed, so an unchanged file keeps its old map indefinitely.
  Expected: `0124` D2 chose no migration and named re-ingest as the discharge path; what is missing is the release-side half -- an upgrade note telling the engineer to re-ingest, or a parser-version bump that would make `changed_files` report every pre-0124 map `PARSER_CHANGED` once the section 6 wiring exists.
  How found: read of the text door's block source in `apply.py` (outside the read set, named) against `0124` D2; probe D2d.
  Intake: none.
  Suggested disposition: record-only (`P16-L`, the 4.0.0 changelog or release note; `P16-M12` for `0124`).

- [P16M9-06] S5 smell | backend/app/parsers/twincat_unwrap.py:157@854667e | safety-critical: yes
  Claim: the container default votes over the blocks' own bodies only (`:166-173`) and never reads the container's framing -- the one ending every container observes -- so a CRLF-framed TwinCAT export whose single ending-observing block is LF defaults every ending-less block to LF, and a hand-built LF container with no observing block defaults to CRLF.
  Seen: probe D2b: CRLF framing, one block observing LF, one ending-less -> `['lf', 'lf']`, and a fill of the ending-less block adds two lone LFs to a file that had three; D2a: LF framing, two ending-less blocks -> `['crlf', 'crlf']`, and the fill puts the first CR byte into an LF file. The four arm tests (`test_twincat_unwrap.py:394-447`) pin exactly this, and `0124` D1 records the second case as accepted because the census found no such container; the first case is not in the record, and the census counted ending-less declarations, not framings.
  Expected: the framing counted as evidence -- as the tie-breaker at least, in place of the fixed CRLF default -- since TwinCAT writes the whole file in one ending.
  How found: read of `_dominant_line_ending` against `0124` D1; probe D2.
  Intake: none.
  Suggested disposition: candidate (with a record, since it moves the gate's rule).

- [P16M9-07] S5 smell | backend/app/context/sources.py:224@854667e | safety-critical: no
  Claim: the read boundary decodes with `utf-8` and `errors="replace"` where the parser decoded the same bytes down `utf-8-sig` -> `cp1252` -> lossy `utf-8`, so a legacy ANSI export reaches the model with U+FFFD in place of every non-ASCII byte and a BOM'd file with U+FEFF as the first character of its first unit, both while the hash matches and the file is fresh.
  Seen: probe C2: a plain-ST function with `(* caf\xe9 *)` parses structured on the cp1252 rung, indexes, is fresh at the boundary, and its chunk reads `(* caf\ufffd *)` while `project_walk._decode_source_text` (`:294-325`, the parser's ladder mirrored for the network scan) decodes the e-acute; C3: a BOM'd file's chunk begins `\ufeff`. `_read_source` before P16-R1 was `read_text(encoding="utf-8", errors="replace")`, so this is inherited, and F10's ten-shape equality (`test_context_staleness.py:482`) compares the two utf-8 readers with each other, not with the parser.
  Expected: the parser's ladder at the read boundary -- the mirrored helper exists -- so the model reads what the index read.
  How found: read of `_read_source` beside `_decode_source_text`; probe C.
  Intake: none.
  Suggested disposition: candidate.

- [P16M9-08] S5 smell | backend/app/graph/store.py:1334@854667e | safety-critical: no
  Claim: `GraphQuery.projects` and `.files` are the last caller-sized IN-lists the store binds unbatched (`:1331-1336`), the schema bounds neither (`GraphQuery.schema.json` carries no `maxItems`), and under a 999-variable build a request naming 1,000 files or projects raises `too many SQL variables` as `GraphOperationalError`, a 500 from `POST /graph/query`.
  Seen: probe A3: 1,000 names answer at the default limit (32766) and raise under 999 for both fields. P15A-03 named the shape in passing; `DEF-62`'s closure batched the four traversal helpers and left this one, as `0158` D3 scoped it.
  Expected: the same `_batches` treatment, or a bound on the two arrays.
  How found: read of `query` after the R2 hunks; probe A3.
  Intake: none.
  Suggested disposition: candidate.

- [P16M9-09] S5 smell | backend/app/graph/store.py:1168@854667e | safety-critical: no
  Claim: `warnings_for_project`'s second arm matches the project name as any path segment (`instr('/' || w.file || '/', '/' || ? || '/')`), so a walk skip under another project's subdirectory that happens to carry this project's name is reported for both.
  Seen: probe F1: a skip at `projects/B/A/locked.TcPOU` is returned for `A` and for `B`; the reaper beside it scopes by the walked directory's prefix (`substr(file, 1, ?) = ?`, `:1105`) and reaps it for `B` only. P15R-A wrote the arm for the skip's own directory or a path under it.
  Expected: the arm anchored the way the reaper is, on the walked directory, which the caller already holds.
  How found: read of the two arms against each other; probe F.
  Intake: none.
  Suggested disposition: candidate.

- [P16M9-10] S5 smell | backend/app/graph/project_walk.py:464@854667e | safety-critical: no
  Claim: the index is additive: `ingest_project` walks what is on disk and `index_file`s it, and nothing removes the `files` row or the nodes of a file that has left the tree, so a re-ingest after a deletion keeps the vanished file's units in every query and the read boundary reports them `unreadable` on every preview.
  Seen: probe B4: two containers ingested, one deleted, re-ingested -- `files_collected` 1, the deleted file's `files` row and 5 code nodes still present, `build_code_chunks` answers 5 `unreadable`, 0 stale (`0141` D2's rule, holding). `FileChangeReason` has no deletion member (`store.py:120-130`) and `changed_files`' one caller is dormant (P15A-07).
  Expected: a re-ingest reconciling the walk against the `files` rows of the same directory (`delete_file_rows` exists for it), or the section 6 wiring bullet owning it.
  How found: read of `ingest_project` against `delete_file_rows`; probe B4.
  Intake: none.
  Suggested disposition: candidate (fold into P15A-07's bullet).

- [P16M9-11] S5 smell | backend/app/context/sources.py:351@854667e | safety-critical: no
  Claim: the node path never reports a selected id the store did not hold: `subgraph` drops nonexistent seeds by design and tells the caller to compare (`store.py:1375-1378`), and `select_pool` does not compare, so a selection of ids the index no longer carries previews as an empty code section with `included` and `excluded` both empty and no marker.
  Seen: probe A5: `select_pool(node_ids=("nope",))` answers an empty pool, `store_capped=False`; the bundle's code section is `included=[] excluded=[]`. Reachable through the API (`node_ids` is unbounded and unchecked); the page sends one id it read from its own graph view.
  Expected: the dropped ids named in `excluded` -- the channel exists, and a parenthesised note is the established form.
  How found: read of `select_pool` against `subgraph`'s docstring; probe A5.
  Intake: none.
  Suggested disposition: record-only.

- [P16M9-12] S5 smell | backend/app/context/sources.py:353@854667e | safety-critical: no
  Claim: `0158`'s open question, answered against the code: the node path does not need the pairwise treatment -- membership and edges come from ONE request there, so a selection over the cap is cut to `max_nodes` nodes and labelled, never silently short of edges -- but the cut is by id order (`store.py:1401`) where `SelectionStrategy.SELECTED`'s wire-visible docstring promises "the requested ids first, in the order given", so above 2,000 selected ids the caller's order decides nothing and its first-listed id can be the one dropped.
  Seen: what bounds the path today: nothing on the request (`ContextPreviewRequest.schema.json` and `GenerateRequest.schema.json` carry no `maxItems`; `routes/context.py:61` is `tuple[str, ...] = ()`), the store's cap, and the marker. Probe A1: 2,001 selected ids -> `pool=2000`, `store_capped=True`, the highest id absent, the bundle's `excluded` ending with the marker; 2,000 with no neighbour beyond -> `truncated=False`; the seeds' neighbours are cut before the seeds because a full seed set leaves no capacity. `0159` records the node path as unchanged and needing no change, and as a defence against a short edge set that is right; what it would need is a caller-order cut, which is a design choice for the gate and not a defect in `0158` D1's rule.
  Expected: either the docstring qualified (up to `MAX_SUBGRAPH_NODES` of them, by id) or the caller cutting `node_ids` to the cap in its own order before asking.
  How found: read of `select_pool`'s node path against `SelectionStrategy`'s docstring; probe A1.
  Intake: 0158-oos.
  Suggested disposition: record-only (`P16-M13` for `0158`/`0159`); candidate if the promise is to hold above the cap.

- [P16M9-13] S4 test-gap | backend/tests/test_context_pool_batches.py:238@854667e | safety-critical: no
  Claim: `assert capped is True` (`:238`, again `:296`) pins the over-report `-03` describes -- a flag asserted on a result the same test proves complete two lines above (`set(keys) == expected`) -- and the only `False` pin (`:321`) is a pool with no edges at all, so a fix that reports the pairwise branch honestly turns two green pins red together with the module docstring's sentence.
  Seen: `0159` D3 records the OR as landed and its drill broke the OR to prove the pin fires (M11 in that record) -- the pin pins the rule, and the rule is the defect.
  Expected: the pins move with `-03`; a `False` pin on a complete result that has edges.
  How found: read of the module whole.
  Intake: none.
  Suggested disposition: record-only (`P16-M11`; fixed with `-03`).

- [P16M9-14] S4 test-gap | backend/tests/parsers/test_twincat_unwrap.py:91@854667e | safety-critical: no
  Claim: every container the parser and serializer suites unwrap is in the direct `<Implementation><![CDATA[` form (`FB_PUMP_BLOCKS` and the synthetic containers at `:353-391` included), which TwinCAT does not write, and no test unwraps or rewraps an `<ST>`-form export, so `-01` was green through W3, W4, P15-A, P15-C and P15R-C.
  Seen: the census in `-01`: 42 hand-authored files direct, 64 vendored files `<ST>`; the vendored trees are read by `0124`'s census and `measure_project` only. `test_serializer_twincat.py`'s new fill test (`:560`) proves the CRLF landing on FB_Pump, a direct-form file.
  Expected: one real-format fixture (a vendored file is already in the tree) with a golden, run through unwrap, rewrap and the round-trip proof.
  How found: read of the fixtures against the census.
  Intake: none.
  Suggested disposition: fix-now with `-01`.

**Coverage.** Read whole: `store.py` (F1, 1,693 lines in file order -- the caps and the
measured width, the models and the error family, the connection model, the write paths and
their transactions, the reaper and the two-arm reader, the four batched helpers, `query`,
`subgraph`, the three file-identity reads, the alias and score reads, the vector table);
`project_walk.py` (528); `sources.py` (643); `budget.py` (366); `context/__init__.py` (15);
`twincat_unwrap.py` (359); `serializer_twincat.py` (427); `subset.py` (1,394). Tests whole:
`test_context_staleness.py` (568), `test_context_pool_batches.py` (347). At their 4.0.0
hunks, read at HEAD: `test_store.py` (`:15-24`, `:43-47`, `:555-615`, `:1068-1347`),
`test_twincat_unwrap.py` (`:85-102`, `:341-447`), `test_serializer_twincat.py` (`:29-38`,
`:480-497`, `:560-598`) with `golden/fb_pump.json` (`:161`, `:185`),
`test_walk_degradation.py` (`:354-425`), `test_context_preview_route.py` (`:24`, `:380-477`),
`test_context_budget.py` (`:396-448`), `test_context_node_text.py` (`:23`, `:41-59`),
`test_verifiable_subset.py` (`:644-670`); `review-p15/FINDINGS.md:61-205` plus the P15A-01,
-02, -03, -05, -08, P15C-02, -06, P15D-05 and -06 entries whole by awk. Targeted reads outside
the read set, each named for what needed it: `apply.py:295-340`, `:372-434`, `:515-530` (the
text door's block source, `-05`); `routes/ingest.py:85-110` (`-02`); `routes/context.py:61`
by grep (`-11`, `-12`); `line_map.py:59-72`, `:126-128`, `:170-182`, `:206-210`, `:274-276`
(the frozen symbols the gate consumes); `graph/models.py:129-140` (`normalize_file_path`);
`test_walk_degradation.py:1-120` and `test_store.py:65-135` (the fixtures and helpers the
probe mirrors and imports); `test_findings_route.py:164` by grep (P15A-01's route pin); the
four request schemas' array shapes by sed; the vendored corpus by census and one file
(`ClockGenerator.TcPOU`) by unwrap; the v3.0.0 golden by `git show`; the exit blocks of the
`P16-R1`, `P16-R2`, `P15R-A`, `P15R-B` and `P15R-C` briefs. Not read: `st_parser.py`,
`builder.py`, `identity.py`, `incremental.py`, `network_exchange.py`, `line_map.py` and
`apply.py` beyond the lines above, `measure_project.py`, the routes beyond the lines above,
the page. Hunted and absent, beyond the preamble: `_batches` at exact multiples of 495
answers the same under a 999-variable reader (probe A2); a BOM'd container round-trips with
its BOM and its unchanged segments intact (D2c); rewriting identical bytes is not stale and a
deleted file is unreadable, not stale (C1, B4); the reaper is scoped to the walked directory
(F1); no `.tmp`, no database and no file outside the scratchpad was left by the probes. The
brief's line "no ingest run against the repository's projects dir" held: every ingest ran
under `<scratch>/work_m9/projects`. Nothing was fixed.

## P16-M10 — LLM transport, repair, requirements, eval harness, tools

Base `854667e` for every cite below: HEAD at open was `148839c` (origin one behind by the
held P16-M9 verdict, RC-4), the brief names `854667e`, and `git diff --numstat 854667e HEAD`
over the twenty-three code, test and fixture files of the read set is empty (the two ledger
documents were created after it, at the `0160` gate), so the two are the same bytes for this
surface.
Session model `claude-fable-5-1`, solo, no helpers -- the prompt read "solo mode", the
prompt-forbids form, so the question was not put and the put-and-declined run stays at 70
(`0158`'s derivation, `0160`'s header). No model call and no provider process: one scratchpad
script, `probes_m10.py`, import-only against a throwaway store under the scratchpad, the CLI
arm driven through a recording fake runner exactly as `test_llm_provider.py` drives it, two
interpreter subprocesses (the tool itself over the scratch copy, and pytest over a scratch
file), re-run by the evidence assembler so the pasted output is the evidence file's own run --
eight sections A to H. Nothing under the repository was written; `git diff --name-only 854667e
-- backend contracts scripts frontend installer testdata eval .github` is empty. Read whole, in
the brief's order: `llm/provider.py` (609), `llm/structured.py` (484), `repair/coordinator.py`
(732), `repair/__init__.py` (45), `requirements/formalize.py` (536), `requirements/__init__.py`
(128), `eval/__main__.py` (1,434), `eval/transcript.py` (259), `tools/measure_project.py`
(759), `eval/README.md` (231), the two scope fixtures, `pyproject.toml`'s hunk; the ten test
modules at every 4.0.0 hunk, read at HEAD; the seven prompt files only as rendered through
their own renderers.

**Every Phase 15 fix-now on this surface is present in the tree and pinned** (the checklist
below is X1's; each line names the code and the pin), the four P14R-A formalizer items the M8
carry-in handed here included, and `0125`'s four stdout pins and `0119` D3's fix are exactly
where the record says. Read against each other the fixes did not break their neighbours -- but
the widest finding here is the seam `0125` D2 named and left: the rule *delivered or nothing
is sent* is checked at one caller of `build_prompt_payload` and the formalize task sends
`payload.system` unchecked, so a small budget on `POST /requirements/formalize` puts the
requirement list and the project code in front of the model with no declaration (`-01`,
safety-critical); beside it the CLI argument vector restricts nothing about the delegated
tool's own tools (`-02`) and still carries the declaration as the head of the user turn, the
shape `0044` D7 recorded and no row has taken (`-03`). **What did NOT turn up**, stated so the
gate can read the absence: all seven rendered prompts carry both strings the declaration pin
asserts, once whitespace is flattened as that pin flattens it (probe A1 -- a raw substring
check reads three of them as missing, the split-across-lines trap); `_run_cli` is still the
one spawn site in the package, `create_subprocess_exec` with an explicit six-name environment
and the neutral cwd; the HTTP transport's retry never nests the structured retry
(`ONE_AGENT_CALL_SECONDS` is their product, 900); `run_repair_loop` re-raises exactly
`JobCancelled` and `LeaseLost` above its blanket arm and the four cancellation pins drive both;
the trace the coordinator emits validates against `0127` D5's tightened schema in the stored
form (probe F1); the coordinator persists the verification agent's `warnings` on the iteration
and `repair.py` reads the word only in prose; every CLI validation the harness declares
refuses before anything is loaded (probe C3, seven refusals, each exit 2); the nine modules
carry no backspace byte in any string constant (probe D2); `ModelProfile.sampling` is set
nowhere in the product, so `build_payload`'s `payload.update(sampling)` is a dead
configuration surface rather than an override channel. **The hunt items answered:** `0119`
D3's shape has no twin on this surface -- `measure_project.py` spawns nothing and the harness
spawns only the engine, which is `P16-M8`'s (`engine.py:118`); `pyproject.toml`'s eight lines
are `--strict-markers` and one `filterwarnings` error, and a typo'd async mark under that
config is a collection error, exit 2 (probe G1) -- the same file outside the configured tree
finds no ini and skips silently, exit 0, which is the trap and not the suite; the M8 carry-in's
three reachability questions are answered against the code in `-06`, `-07` and the checklist;
the M9 carry-in's tool question in `-08`.

**Phase 15 fix-nows and 15R closures on this surface, met in code** (id, the row, the fix,
the pin):

- `P15D-01` (P15R-D, `0119` D3): present -- `provider.py:541-554`, stdout's head rides
  exactly when stderr is empty; pinned `test_exit_with_empty_stderr_carries_the_stdout_head`
  (`test_llm_provider.py:665`) with the authoritative-stderr, truncation and both-empty pins
  at `:699`, `:723`, `:743`; probe B1 reproduces the fix. Neighbours: `-04`, `-05`, the same
  discard one condition and one arm over.
- `P15D-02` (P15R-D): present -- `:312-327`, a 2xx non-JSON body is
  `ProviderResponseError` with the body head; pinned `:362`.
- `P15D-03` (P15R-D): present -- `:329-344`, both non-2xx arms carry `_detail_head` of the
  body; pinned `:382`, `:405`, `:423`.
- `P15D-04` (P15R-D, `0125` D1, safety-critical): the check is `routes/generate.py:596-627`
  (`P16-M4`'s file, read here at those lines); on this surface its transport half --
  `provider.py:282-284` sends no system message for `system=""` and `:536` sends the bare
  prompt -- which is what makes the pre-call read load-bearing at every caller, and `-01` is
  the caller it does not cover.
- `P15D-05` (P15R-D, `0125` D3/D4): the tool's half -- `measure_project.py:454-470` reads
  the `(pool, capped)` pair and prints both `POOL_CAPPED_BY_*` fields; `+10/-3` since
  `v3.0.0` is exactly that and `P16-R1`'s `indexed=` kwarg with the two stale counts. Neighbour:
  `-08`, the older field beside them.
- `P15D-08`, `P15D-09`, `P15D-10` (P15R-L): present -- `repair/__init__.py:12-14` and
  `:38-44`, `requirements/__init__.py:5-18`, `provider.py:17-24` and `structured.py:25-30`,
  each in the past tense with the correcting sentence; the retired present-tense sentences
  are absent by grep (evidence section 4, exit 1).
- `P15D-11` (P15R-D): present -- it is the `:665` pin above.
- `P15D-12` (candidate): standing -- the loop stops on `all_pass`, `cap`, `timeout` and
  `aborted` only (`coordinator.py:649-665`) and `identical_to_previous` compares answers
  (`:679`); nothing detects a repeated failure.
- `P15F-07`, `P15F-08`, `P15F-09`, `P15F-10` (P14R-A, the M8 carry-in): present --
  `code_shown` non-greedy at `formalize.py:191`; the fixture in `EMISSION_ORDER` at
  `test_formalize.py:129`; `apply_properties` keeps the stored warnings and appends without
  doubling at `:437-451`; `_TOKEN`'s number is `\d+` at `:153`. Pinned
  `test_a_forged_closing_tag_in_requirement_text_vouches_nothing` (`:344`),
  `test_apply_properties_carries_the_stored_warnings_forward` (`:468`),
  `test_a_fractional_literal_is_refused_not_forwarded_to_the_engine` (`:291`).
- `P15H-01` (candidate): standing -- `by_key` keeps the first reply (`transcript.py:97`);
  probe C1: two entries under one key, `by_key` holds one, the replay serves `first`.
- `P15H-02` (P15R-J): present -- `REDACT_MODES` (`eval/__main__.py:217`) and the refusal at
  `:1257-1266`; pinned `test_eval_defects.py:504` (six refusals), `:520` (the complement),
  `:531` (the capable mode stopped by the spend gate), `:546` (the redacted card on disk).
- `P15H-03` (P15R-J): present -- `write_transcript` refuses a differing file and takes
  `force` (`transcript.py:208-240`); pinned `test_eval_replay.py:721`, `:740`, `:759`; the
  only `force=True` in the tree is that pin (`:769`), by design.
- `P15H-04` (P15R-J): present -- `eval/README.md:102-135` names the four cards that no
  longer replay and why the loss is recorded.
- `P15H-05` (P15R-J): present -- replay pins for the verify card (`test_eval_replay.py:840`),
  the repair card (`:887`), both prover-on cards on the Windows leg (`:906`, `:935`,
  `windows_engine` at `:826`), the task arm's cap-0 rows (`:998`), and the handler pin `:958`.
- `P15H-06` (candidate): standing -- `read_transcript` never checks an entry's key against
  its own text; probe C2: a forged key reads back accepted and the real pair misses.
- `P15H-12` (P15R-J): present -- the README table (`:34-50`) lists fourteen directories
  plus the gitignored `real/`; `ls -d eval/*/` is 14 (evidence section 4).
- `P15H-13` (P15R-J): present -- `--record`'s help names the six modes (`:1095-1100`).
- `P15J-01` (P15R-K): present -- `__kwdefaults__["clock"] is time.monotonic`
  (`test_repair.py:2058-2060`).
- `P15J-02` (P15R-K): present -- `assert len(seen) == 2` (`:1943`).
- `P15J-04` (P15R-K): present -- `pyproject.toml:39-42`; probe G1 drives the typo.
- `P15J-07` (P15R-K): present -- `encoding="utf-8"` (`test_eval_task.py:173-175`).
- `P15C-01`, `P15C-05`, `P15C-07` (P15R-B, `0116` D7): the coordinator's half -- the
  `context` kwarg (`coordinator.py:455`), the boundary checkpoint (`:562`), the re-raise of
  `JobCancelled`/`LeaseLost` above the blanket arm (`:682-688`); pinned `test_repair.py:2095`,
  `:2120`, `:2138`, `:2158` and the AST call-site pin `:2178`. The executor half is `P16-M5`'s.
- `0127` D5 (P15R-H): the route and schema are `P16-M4`/`M5`'s; on this surface the
  coordinator emits `counterexample=None` (`:423`) and the stored form validates (probe F1);
  the same trace as the harness serialises it (`backend/eval/repair.py:303`, `:317`,
  `model_dump(mode="json")`) fails the tightened schema with `None is not of type 'object'` --
  `0127` D5's own carve-out, which `PROGRESS.md:1928-1932` already carries as a candidate.
  Pinned `test_repair_trace_route.py:282` and `:618`.
- `0127` D6 (P15R-H, safety-critical): the coordinator's half -- `warnings=outcome.warnings`
  on the iteration (`:639`), `build_report` called without it (`:611`, the record says the
  call does not move); `repair.py` carries the word in prose only (`:23`).
- `0150` SO-4: `-11`.
- `P15D-13`, `P15H-07`, `-08`, `-09`, `-10`, `-11`, `-14`, `-15`, `-16`: `repair/repair.py`,
  `eval/repair.py`, `eval/verification.py`, `eval/formalize.py`, `eval/scorecard.py` --
  unchanged since `v3.0.0` and out of scope (`0160` D1); not read. `P15B-02`'s `/repair`
  half: `routes/repair.py`, `P16-M4`'s; not met.

- [P16M10-01] S1 bug | backend/app/requirements/formalize.py:508@854667e | safety-critical: yes
  Claim: `formalize_requirements` sends whatever `system` it is handed, and its one product caller hands it `prompt_payload.system` with no read of the bundle (`routes/requirements.py:505-525`, `budget=payload.budget`, a `gt=0` field), so a `POST /requirements/formalize` whose budget cannot fit the rendered `formalize.md` -- about 2,300 tokens -- sends the requirement list and the selected code to the model with no untrusted-content declaration, the exact shape `0125` closed at `generate_task` and scoped to that one caller ("the other `build_prompt_payload` callers ... are out of this block's scope and unchanged", D2).
  Seen: probe A4 against a six-file throwaway store, a fake provider recording what it was handed: at the default budget `system_sent_chars=6999`, `rule_in_system=True`; at `budget=1200` the bundle reports `agent_instructions: (0, ['agent_instructions'])` while `graph_selected_code` holds 7 chunks and `user_prompt` 1, and the provider was called once with `system_sent_chars=0`, `requirement_text_in_prompt=True`, `code_shown_chars=2760`; at `budget=1` every section is excluded and the call is still made with an empty prompt. The two transports degrade an empty system the same way (`provider.py:282-284`, `:536`; probe A2/A3). The harness has the same two seams: `eval/runner.py:208` hands `payload.system` to `generate_structured` under `EvalTask.budget` (`gt=0`), and `eval/formalize.py:311` under `budget=None`, reachable through `AUTOMATIONAI_CONTEXT_BUDGET` alone. `routes/requirements.py`, `eval/runner.py` and `eval/formalize.py` are unchanged since `v3.0.0` (numstat empty), so the seam sits in three files no 4.0.0 review block reads; it is on this ledger because `formalize.py`'s docstring contract ("`system`: the rendered system prompt, as `build_prompt_payload` returned it") and the transport are this block's.
  Expected: `0125` D1's rule at every caller that sends a `build_prompt_payload` payload: the FIXED sections read back before the call, a typed job failure (`ERR_FORMALIZE_BUDGET_TOO_SMALL` on `RequirementsFailure`'s pattern, no envelope moves) when `agent_instructions` or `user_prompt` is excluded, and the same read in the harness's runner, which is the instrument that measures the declaration.
  How found: the brief's hunt line, read of `formalize_requirements`'s `system` contract against `0125` D2's caller list; probe A4.
  Intake: P15-dispositions (P15D-04's twin, one caller over).
  Suggested disposition: fix-now with a record (`0020` D6; `0125`'s rule extended to the second product caller and the harness), pinned on `test_requirements_route.py`'s pattern of `test_generate_route.py:508`.

- [P16M10-02] S1 bug | backend/app/llm/provider.py:524@854667e | safety-critical: yes
  Claim: `build_argv` emits `--print --output-format json --model <id>` and nothing else (probe A3), so the delegated CLI runs a print-mode session with whatever tools the installed tool gives such a session by default, and the untrusted project content the declaration governs is handed to an agent whose argv restricts none of them -- the repository's own scripted spawns pass `--disallowedTools '*'` for exactly this (`v2-p15r-l-guards-and-docs.txt:121`; `CLAUDE.md:178` "tools disallowed"), and `AUTONOMY_AND_PHONE.md:50` names `--allowedTools` as part of the headless shape.
  Seen: `argv flags=['--print', '--output-format', '--model'] tool_or_permission_flags=[] system_prompt_flags=[]`; `DEFAULT_PROVIDER='anthropic_cli'`, so this is the shipped default transport. `_run_cli`'s constraints (`:412-425`) are about what the child may inherit -- no shell, stdin, a hard timeout, no breakaway, the neutral cwd -- and say nothing about what the child may do; `DEF-36` chose the neutral cwd so no project-level configuration loads, which does not disable a tool. What this block did not measure, because it started no provider process: which tools the installed tool's print mode has live by default, and whether a read-only tool needs a permission grant there -- the argv is the finding, the tool's defaults are the reach. No record or test names a tool flag for the product's argv (grep over `backend/` and `docs/decisions/`: the only `--permission-mode` hits are Remote Control's, `0082`/`0083`).
  Expected: the argv pinned at `test_llm_provider.py:590-613` ("adding anything to it is a test failure") carrying an explicit tool restriction, on the repository's own spawn precedent, so the model that reads untrusted code can answer and nothing else; a record because the surface is `run-block` section 5's.
  How found: read of `build_argv` beside the P15R-L evidence's spawn line; probe A3.
  Intake: none.
  Suggested disposition: fix-now with a record (`0020` D6), the pin extended in place.

- [P16M10-03] S5 smell | backend/app/llm/provider.py:536@854667e | safety-critical: yes
  Claim: on the default transport the system prompt is the head of the user turn -- `stdin_text = f"{system}\n\n{prompt}"`, probe A3 `stdin='S\n\np'` -- so the declaration's own sentence that the engineer's request "is delivered to you separately from the project content" is a paragraph break, which `0044` D7 recorded as observed-not-fixed for "a block that owns the lane, taken with a test that pins it", and no row has taken since.
  Seen: `0044` D7 (2026-08-15) and `0038` item 4 name it; `0122`'s disposition table does not carry it (Phase 15 read `provider.py` and logged P15D-01/-02/-03/-10 only); the transcript key treats `None` and `""` as one system for this reason (`transcript.py:104-106`); the installed tool documents a system-prompt flag pair, not verified here (no provider process).
  Expected: the transport carrying the system prompt as a system prompt, or the record stating that the concatenated form is the accepted one and the declaration's sentence reworded to be true on both transports -- either is a change to the safety-critical surface and takes the record `0044` D7 deferred.
  How found: read of `complete` with `0044` D7 open; probe A3.
  Intake: none.
  Suggested disposition: fix-now with `-02`'s record (one argv change covers both), else record-only.

- [P16M10-04] S5 smell | backend/app/llm/provider.py:548@854667e | safety-critical: no
  Claim: stdout's head rides into the error only when `stderr.strip()` is empty, so any text on stderr -- a Node runtime warning, a deprecation notice -- suppresses the CLI's own envelope whole and the reason is gone again, `0119` D3's discard one condition over.
  Seen: probe B2: `rc=1`, stderr `(node:4242) ExperimentalWarning: ...`, stdout the `error_during_execution` envelope carrying `Stop hook blocked the reply` -> message `claude exited 1: (node:4242) ExperimentalWarning: VM Modules is an experimental feature`, `reason_in_message=False`. `test_stderr_stays_authoritative_when_it_speaks` (`:699`) pins exactly this rule with a decoy stdout, so the behaviour is chosen and pinned, and the case it does not weigh is stderr that speaks about something else.
  Expected: both heads when both streams speak, or stdout's head whenever it parses as the envelope; the bound already exists.
  How found: read of the fix beside its pin; probe B2.
  Intake: none.
  Suggested disposition: candidate (fold with `-05`).

- [P16M10-05] S5 smell | backend/app/llm/provider.py:578@854667e | safety-critical: no
  Claim: `_extract_cli_text`'s `is_error` arm reports `subtype` or `api_error_status` and drops `result`, where the envelope carries the human-readable reason, so a zero-exit failure -- the `DEF-36` shape, a hook's text displacing the answer -- reports `claude reported an error: error_during_execution` and nothing else.
  Seen: probe B3: `rc=0`, the same envelope as B1 -> `ProviderResponseError`, `reason_in_message=False`; `test_llm_provider.py:636-650` pins that `is_error` is an error and not an empty answer, and asserts nothing about the message.
  Expected: `_detail_head(result)` appended when `result` is a non-empty string, on `P15D-01`'s own rule.
  How found: read of the arm beside `P15D-01`; probe B3.
  Intake: none.
  Suggested disposition: candidate (fold with `-04`).

- [P16M10-06] S1 bug | backend/app/requirements/formalize.py:131@854667e | safety-critical: no
  Claim: the M8 carry-in's question (a), answered: `_SPEC_KEYWORDS` admits `INVARSPEC` and `CTLSPEC` (`:130-132`) and the rendered `formalize.md` teaches all four as permitted -- "You may begin a property with one of `SPEC`, `LTLSPEC`, `CTLSPEC` or `INVARSPEC`. If you omit it, the tool chooses the right one" (probe E2) -- while `P16M8-08` records that the translator emits those keyword texts verbatim and `parse_output` reads `-- specification ... is true|false` only, so a property the drafter was told it may write passes the whitelist, is stored, is approved by a person, and fails at the engine as `EngineOutputError`, absorbed by `P15F-03`'s arm.
  Seen: probe E1: `INVARSPEC bRunning`, `CTLSPEC AG bRunning`, `LTLSPEC G bRunning`, `SPEC AG bRunning` all pass `check_property`; the prompt names each keyword once and teaches `AG` six times, `AF` once, no bare `G`/`F`/`X`/`U` operator, `LTL` once and `CTL` once (probe E2) -- so question (b) is answered too: the prompt teaches CTL by example and admits LTL by keyword and by the bare-modality grammar (`G bRunning` passes, E1), and the resolver's rewrite of a bare `X`/`F`/`G`/`U` is reachable through it. The whitelist's stated purpose (`:147-149`) is that "a construct nobody thought about is refused rather than passed through to the engine"; here the construct was thought about, taught, and cannot be read back.
  Expected: the keyword set and the prompt line reduced to what `parse_output` reads, or the reader taught the `-- invariant` line -- one change across the two files `P16M8-08` names, in one commit.
  How found: the M8 carry-in; read of `_SPEC_KEYWORDS` against the rendered prompt; probes E1, E2.
  Intake: none (the M8 carry-in).
  Suggested disposition: fix-now with `P16M8-08`.

- [P16M10-07] S5 smell | backend/app/requirements/formalize.py:166@854667e | safety-critical: no
  Claim: the identifier half is a bare-word set: `code_identifiers` collects every word the masked code mentions, keywords included, so `AG (BOOL = END_IF)` passes against a POU that declares a `BOOL` inside an `IF` (probe E4); and because `_MODALITIES` is tested before the identifier set (`:266`), a variable named `X`, `F`, `G` or `U` can never be named in a property -- `AG X` is refused as "the property states nothing" (probe E5) -- which is the formalizer's side of `P16M8-06` and answers the carry-in's question (b) for this file. Question (c): the prompt says nothing about enums (zero hits on `enum`, `qualified`, `TYPE`, probe E2) and the segment check passes `E_State.Run` whenever both words appear in the code, as CASE labels make them (probe E3), so the qualified spelling `P16M8-04` shows the engine refusing reaches it unhindered.
  Seen: probes E2-E5; the docstring at `:162-165` states the bare-word design ("a necessary condition ... never a sufficient one").
  Expected: nothing owed on the keyword half beyond the record; the enum half moves with `P16M8-04`/`P16M9-04`, and the prompt's silence on enums is the gate's to weigh with them.
  How found: read of `code_identifiers` and `check_property`'s order; probes E2-E5.
  Intake: none (the M8 carry-in).
  Suggested disposition: record-only (`P16-M8`'s three entries own the fixes).

- [P16M10-08] S3 record-drift | backend/tools/measure_project.py:485@854667e | safety-critical: no
  Claim: `POOL_CAPPED_AT_QUERY_LIMIT` is `len(pool) >= DEFAULT_QUERY_LIMIT` (200), a field written when the no-selection pool was read at that limit; `0125` D3 raised the read to `MAX_QUERY_LIMIT` (5,000, `sources.py:358-360`) and D4 added the two honest `POOL_CAPPED_BY_*` fields beside it, so on every project of 200 to 4,999 nodes the old field reads `True` with nothing capped, three lines from the fields that say `False`.
  Seen: probe D1 prints the three lines and runs the tool in-process over the scratch copy (`LLM: never constructed, never called`, `NON_LOOPBACK_CONNECTIONS: 0`), all three fields `False` on 7 nodes; the arithmetic flips at 200. The M9 carry-in's question, answered: the page-view seeds are at most `DEFAULT_QUERY_LIMIT` file nodes by the query's default (`:602`, the docstring at `:590-594` says so), and every cut the tool makes is labelled beside its count -- `FILE_QUERY_TRUNCATED` (`:608`), `TREE_TRUNCATED` (`:624`), `DIAGRAM_TRUNCATED` (`:644`) -- so a project over `MAX_SUBGRAPH_NODES` reports a labelled `DIAGRAM_NODES`; and nothing under `eval/` or `backend/eval/` reads the tool's output (its consumers are `test_public_corpus.py` and `test_walk_degradation.py`, by grep). What the honest fields carry: `P16M9-03`'s over-report, since `select_pool` folds the pairwise `truncated` into `store_capped`, so on a project over 2,000 nodes both `POOL_CAPPED_BY_*` fields read `True` on a complete pool -- the instrument half of that entry.
  Expected: the old field dropped or compared to `MAX_QUERY_LIMIT`; the honest fields move with `P16M9-03`.
  How found: the M9 carry-in; read of the `0125` D4 hunk against the line above it; probe D1.
  Intake: none (the M9 carry-in).
  Suggested disposition: fix-now (one line), the rest with `P16M9-03`.

- [P16M10-09] S5 smell | backend/eval/__main__.py:385@854667e | safety-critical: no
  Claim: `run_extract` writes the drafted requirement set (`:385`) before the transcript (`:386`), so when `P15H-03`'s guard refuses the transcript a new draft is on disk with no recording behind it and the surviving transcript describes a set no longer there; `run_formalize` does the two writes the other way round (`:526` transcript, `:530` properties), so a refusal there leaves the paid draft unwritten and the pair consistent.
  Seen: the two orders, read against `write_transcript`'s docstring ("This task's calls are already spent; the file is not touched"); the pre-spend check at `:363-373` refuses an APPROVED set only, so a draft set with a differing transcript is the reachable case.
  Expected: the transcript written first at every recording site, as `run_formalize`, `run_verify` and `run_repair` already do, or the differing-transcript check moved before the spend beside the approval check.
  How found: read of the six `--record` arms against each other.
  Intake: none.
  Suggested disposition: candidate.

- [P16M10-10] S5 smell | backend/eval/__main__.py:397@854667e | safety-critical: no
  Claim: the harness prints model text -- extraction and formalization `warnings` (`:396-397`, `:551-552`), the drafted properties, `card.summary_text()` with its failure detail (`:708`) -- to `sys.stdout` with no encoding guard, and on this machine a redirected stdout is `cp1252`, so one character outside that page in a model's warning raises `UnicodeEncodeError` after the paid writes and before the next fixture; the brief's named Windows trap, met.
  Seen: probe D2: a subprocess `print` of U+65E5 to a redirected stdout exits 1 with `UnicodeEncodeError: 'charmap' codec can't encode character`, `sys.stdout.encoding` there is `cp1252`; the harness's own writes to files pin `utf-8` everywhere (`P15J-07`'s sweep), the console does not.
  Expected: `sys.stdout.reconfigure(errors="replace")` once in `main`, or the documented command carrying `PYTHONUTF8=1`; CI's ubuntu leg never sees it and the Windows leg captures through pytest.
  How found: the brief's hunt line; probe D2.
  Intake: none.
  Suggested disposition: candidate.

- [P16M10-11] S3 record-drift | backend/tests/test_repair.py:1954@854667e | safety-critical: no
  Claim: `0150` SO-4's copy on this surface: `test_the_prompt_version_census_is_one_one_two_one_one_one` names six entries and holds seven -- `agents` 7, the versions dict 7, the file list 8 with `README.md` (probe H1) -- because `P16-H` added `telemetry_replay` without renaming, exactly the falsehood `test_verification.py:749`'s `test_the_product_now_has_six_agent_prompts` carries by its own docstring's admission ("the function's NAME still says six and now asserts seven").
  Seen: the docstring at `:1963-1986` records both additions as the tripwire firing correctly and the "this one test, and nothing else in this module" treatment; the name is the only stale thing and it is stale in the same way in two modules.
  Expected: the shape question `0150` SO-4 opens is the gate's; the two names are `P16-M11`'s census.
  How found: the intake register; probe H1.
  Intake: 0150-SO4.
  Suggested disposition: record-only (`P16-M11`).

**Coverage.** Read whole, in the brief's order: `provider.py` (F1, 609), `structured.py` (484),
`coordinator.py` (732), `repair/__init__.py` (45), `formalize.py` (536),
`requirements/__init__.py` (128), `eval/__main__.py` (1,434), `transcript.py` (259),
`measure_project.py` (759); `eval/README.md` (231) against `ls -d eval/*/`; the two scope
fixtures as data (22 and 10 lines, byte-shown); `pyproject.toml`'s hunk. At their 4.0.0 hunks,
read at HEAD: `test_llm_provider.py` (`:31-34`, `:362-440`, `:665-760`), `test_repair.py`
(`:43-46`, `:1940-1948`, `:1954-2035` whole, `:2045-2060`, `:2070-2211`), `test_formalize.py`
(`:118-127`, `:291-301`, `:344-361`, `:468-493`), `test_eval_replay.py` (`:21-53`,
`:695-1026`), `test_eval_defects.py` (`:29-32`, `:492-568`), `test_eval_task.py` (`:170-177`),
`test_requirements.py` (`:287-300`), `test_repair_trace_route.py` (`:271-283`, `:571-618`),
`test_apply_route.py` (`:42-45`, `:306-340`), `test_findings_route.py` (`:17-33`, `:160-202`);
`review-p15/FINDINGS.md:61-205` plus the P15B-02, P15D, P15F-05..11, P15H and P15J entries
whole by awk. Targeted reads outside the read set, each named for what needed it:
`routes/requirements.py:255-300` and `:488-545` (`-01`'s caller); `routes/generate.py:596-632`
(`0125` D1's check); `eval/runner.py:195-240` and `eval/formalize.py:295-340` (the harness's
two payload callers); `budget.py:60-95` (`SectionName`, `EMISSION_ORDER`);
`sources.py:355-362` and `:534-544` (the pool read, the payload signature);
`project_walk.py:99-112`, `:135-150`, `:442-462` and `store.py`'s `open`/`apply_schema`/`close`
names (the probe's ingest); `repair/models.py`'s field list and `requirements/models.py`'s
(the probe's trace and set); `test_repair_trace_route.py:534-545` (`_registry`, mirrored);
`test_formalize.py:84-100` and `:136-148` (the fake and the helper, mirrored);
`test_verification.py:691-714` and `:749-800` and `test_requirements.py:296-325` (the
declaration pin and the seven-prompt census, by grep); `backend/eval/repair.py:303`, `:317`
and `repair/repair.py:23` by grep; `0044` D7, `0125` whole, `0119` D3, `0127` D5-D6, `0150`
SO-4, `0031` D5; the exit blocks of the `P15R-D`, `P15R-J`, `P15R-K`, `P14R-A` and `P15R-L`
briefs; `v2-p15r-k-tests-hygiene.txt:548-584` and `v2-p15r-l-guards-and-docs.txt:121` (the
two drills this block re-drove). Not read: `credentials.py`, `repair/repair.py`, `models.py`,
`store.py`, `review.py`, `extract.py`, the other eval modules, the seven prompt files as text,
`apply.py`. Hunted and absent, beyond the preamble: a `\b` in a path literal (D2, zero); a
second subprocess arm on this surface sharing `0119` D3's shape (none; the engine's is M8's);
`ModelProfile.sampling` reachable from configuration (grep: set nowhere); a `with conn:` in the
probe's store use (the tool's own comment names the trap and closes explicitly). Prose drift
noted and not logged: `structured.py:19` cites `provider.py:253-284` for a retry loop now at
`:300-352`. The brief's line "no model call, no eval run, no provider subprocess" held: the
provider was a fake runner, the tool ran in-process over a scratch copy, and every `main()`
call refused before loading a task. Nothing was fixed.

## P16-M11 — tests quality, the frozen C# suite, tooling, board, docs

Base `854667e` for every cite below: HEAD at open was `d0e8108` (origin one behind by the
held P16-M10 verdict, RC-4), the brief names `854667e`, and `git diff --name-only 854667e HEAD`
over `backend/`, `contracts/`, `scripts/`, `frontend/`, `installer/`, `testdata/`, `eval/`,
`.github/`, `.claude/` and the five top-level documents this block reads is empty (the two
ledger documents were created after it, at the `0160` gate), so the two are the same bytes for
every surface here. Session model `claude-fable-5-1`, solo, no helpers -- the prompt read
"solo", the prompt-forbids form, so the question was not put and the put-and-declined run
stays at 70 (`0158`'s derivation, `0160`'s header). No model call, no provider process, no
engine, no pytest beyond preflight's own: two scratchpad scripts, `census_m11.py` (ten
censuses, C1-C10, grep and AST over all 96 modules) and `rederive_m11.py` (every claim the
docs and the board make that a command can answer), both re-run by the evidence assembler so
the pasted output is the evidence file's own run, plus one `dotnet test --list-tests` over the
frozen C# project and one timed `board.ps1 -Check`. Every shell command ran under
`bash -o pipefail` so a zero-match grep piped into `wc` reports grep's exit, and one `-e` per
invocation with no leading-slash pattern; the two traps the first census run hit are recorded
in the census record below rather than smoothed over. Nothing under the repository was written.
Read whole: the nine C# files (2,092), `close-block.ps1` (538), `board.ps1` (533),
`stop-check.ps1` (167), `smoke.ps1` (31), `settings.json` (67), `CLAUDE.md` (439),
`README.md` (198), `ROADMAP.md` (122), `getting-started.md` (188), `run-block/SKILL.md`
(227), the board's 22 obligation bullets and 78 candidate bullets, the register `DEF-60`
to `DEF-69`, and ten test modules sampled whole from those no other `P16-M` row reads whole
(7,606 lines, named under Coverage).

**No entry below is on a `run-block` section 5 surface, and nothing the seven records
`0154` SO-1 named retired is still asserted by the frozen C# suite.** What did turn up: the
session procedure and two top-level documents carry a state forward false -- `run-block`
still tells a session to expect the local-only close `0095` imposed, and `README`/`ROADMAP`
still call the release tags local -- three weeks and one record (`0138` D2, `0129`) after
each stopped being true (`-01`, `-02`); a fourth name-encoded count in the frozen-envelope
module, `seven` naming nine SITL paths, beside the two prompt-census names the intake already
holds (`-05`); the four-copy census `0150` SO-4 asked for, answered with where every product-
wide count lives (`-12`); two candidates the board still lists as live that earlier rows
discharged (`-13`); one frozen launcher pin a later record made conditionally false (`-14`);
and the sentence `0154` SO-3 asks for, worded for the gate (`-18`). **What did NOT turn up**,
stated so the gate can read the absence: no unmarked async test (176 of 176 carry `anyio` by
AST attachment), no `xfail`, no `pytest.skip` outside a documented platform predicate, no
`assert True`, no `except AssertionError`, no unpinned text I/O (P15J-07 stayed fixed), no
`\b` byte in any string constant (the 14 hits are `\x08` in wire frames), no pin that reads a
checkout's bytes for a CR (DEF-65 stayed closed twice over: the eleven `\r` assertions are
all over product output or committed transcripts), no test module without a registered mark,
and no `frontend/**` assertion of a job, deploy or run behaviour that `0138`-`0151` changed
beyond the one `DEF-68` already fixed.

- [P16M11-01] S3 record-drift | .claude/skills/run-block/SKILL.md:88@854667e | safety-critical: no
  Claim: the session procedure tells every session to expect `close-block.ps1`'s `LOCAL-ONLY` mode "while `0095` holds" (`:88`), that `0095` "re-paused pushes on 2026-08-24 -- since then RC-2..RC-4 have nothing to govern" (`:23`), that "Under `0095` ... the count only grows" (`:100`) and that "under `0095` ... nothing pushes" (`:135`) -- and `0138` decision 2 ended that pause on 2026-09-02.
  Seen: `docs/verification/GITHUB_PAUSED.md` is absent (`ls` exit 2); `close-block.ps1 -WhatIf` prints `Close mode: PUSH`; every `P16-M` close since M1 has pushed and watched a run (ten CI ids in the ledger's status table); `CLAUDE.md`'s Record rules say RC-2..RC-4 are live and name neither `0095` nor `0138`, so the two governing documents now disagree and the procedure is the wrong one. The file's own parenthesis at `:87-90` corrected exactly this class once ("told sessions to expect the PUSH mode -- true between `0050` and `0095`, then carried forward false until `P15R-L`") and then re-committed it in the other direction.
  Expected: the mode-line paragraph and the three RC sentences read as `CLAUDE.md` does -- pushes on, `PUSH` the expected mode, `LOCAL-ONLY` the exception a pause file creates -- with `0138` D2 cited beside `0050` and `0095`.
  How found: read whole against `0138` D2 and the live tree; `grep -n -e 0095 -e LOCAL-ONLY -e 0138 .claude/skills/run-block/SKILL.md` (four `0095` sentences, zero `0138`).
  Intake: none.
  Suggested disposition: fix-now (one file, prose; `.claude/` is forbidden to this block on purpose).

- [P16M11-02] S3 record-drift | README.md:9@854667e | safety-critical: no
  Claim: "tagged `v3.0.0` -- a **local** tag until cloud pushes resume (record `0120` ...; the `v2.0.0` tag is local the same way)" and `ROADMAP.md:24-25` "also local, its push owed beside `v2.0.0`'s, both discharged by one `git push origin main --follow-tags` when the operator resumes" -- both false since `0129` (2026-08-30).
  Seen: `git ls-remote --tags origin` lists `v1.0-slice`, `v1.0.0` (`ec19e47`), `v2.0.0` (`d235f82`) and `v3.0.0` (`46483a4`) with their dereferenced commits; `PROGRESS.md`'s two tag obligations carry the DISCHARGED outcome and cite the same SHAs. `P15-L` confirmed both sentences true on 2026-08-29; they went false the next day and no later row had either file in its write set.
  Expected: both sentences say the tags are on the remote, or say nothing about locality and point at the obligation bullets that record the push.
  How found: read whole; `git ls-remote --tags origin`.
  Intake: none.
  Suggested disposition: fix-now (docs; both files are forbidden here).

- [P16M11-03] S3 record-drift | ROADMAP.md:43@854667e | safety-critical: no
  Claim: the 4.0.0 row says "board Phase 16, fourteen rows" and "Fable 5 on every row, spending `0080` D5's standing pre-endorsement (D4)"; the Phase 16 section holds 45 rows today and `0134` decision 5 replaced the routing on 2026-09-02 (Fable specs and reviews, Opus implements), under which `P16-G`, `P16-H`, `P16-I`..`I4` and `P16-R1`/`R2` executed on Opus.
  Seen: `awk` over `PROGRESS.md`'s Phase 16 section counts 45 `- [` rows; the row carries the record pointer `0128` but no derivation date, unlike the six-list table below it whose header dates every count.
  Expected: the row's count dated or dropped (the file's own rule: "every count carries its derivation date"), and the routing clause pointing at `0134` D5.
  How found: read whole; `awk '/^### Phase 16/{f=1;next} /^### Phase/{f=0} f && /^- \[/{n++} END{print n}' PROGRESS.md`.
  Intake: none.
  Suggested disposition: candidate.

- [P16M11-04] S3 record-drift | CLAUDE.md:49@854667e | safety-critical: no
  Claim: the read-discipline line says the three big documents "are 356, 304 and 587 lines"; `MILESTONE_2_MASTER_OUTLINE.md` is 594 (`wc -l`), the other two hold.
  Seen: seven register entries have grown the outline since the line was last trued at `P4-C2`; `store.py` 1,693 and `st_parser.py` 986 (`:423`) hold; "ten gates" holds (eight `Run-Gate` calls plus the two inline gates at `preflight.ps1:42` and `:67`); the evidence directory holds 226 files against the labelled "101 ... has since grown"; the hooks bullet's numbers are dated and re-derived below; the `-Check` fallback clause at `:221` ("harmless now that commits reach the remote again") is TRUE again under `0138` D2, which candidate 72(a) below still calls false.
  Expected: 594, or the counts dropped in favour of "grep the section you need", which is what the line is for.
  How found: `wc -l` over the three files.
  Intake: none.
  Suggested disposition: candidate (one numeral; fold with the `P13-M` stale-docs candidate).

- [P16M11-05] S3 record-drift | backend/tests/test_envelope_freeze.py:2450@854667e | safety-critical: no
  Claim: `test_the_only_sitl_paths_are_the_seven_the_records_authorise` names SEVEN and asserts NINE -- `P16-H` added `/sitl/replay` and `/sitl/replay/{job_id}/result` to the list (`:2495-2496`) without the rename the module's own convention demands (`:1792`, "renamed in the same commit rather than quietly widened"), and the docstring's last amendment still says "The list is now SEVEN paths ... An eighth path under this prefix without a record fails here" (`:2478-2485`) while the eighth and ninth are in the list. `test_sitl_declares_no_verb_the_envelope_has_never_carried` (`:2691`) says "The four paths declare `post`, `post`, `post` and `get`".
  Seen: the list at `:2489-2499` holds nine entries; the name-count census (C7) finds 210 test names carrying a number word, 57 with the same number as a literal in the body, and exactly three whose name is now false: this one, `test_the_product_now_has_six_agent_prompts` (`test_verification.py:749`, asserts seven) and `test_the_prompt_version_census_is_one_one_two_one_one_one` (`test_repair.py:1954`, holds seven).
  Expected: the name and the two docstrings say nine, in the commit that made it nine.
  How found: read whole; the C7 name census.
  Intake: 0150-SO4 (the name half).
  Suggested disposition: record-only (the three renames are one edit each and belong with the SO-4 disposition).

- [P16M11-06] S4 test-gap | backend/tests/test_envelope_freeze.py:715@854667e | safety-critical: no
  Claim: the generated-pair docstring says `SitlReplayResult` "is held by the populated round trip instead" at the end of the file; the file ends at `:3028` with `SitlCaseSet`'s round trip and holds no `SitlReplayResult` round trip, so the docstring promises a check that does not exist.
  Seen: `grep -c SitlReplayResult backend/tests/test_envelope_freeze.py` finds the name once, in the docstring at `:712` whose promise is the sentence at `:715`; `P16M5-06` recorded that no test loads `SitlReplayResult.schema.json` at all. Suspected duplicate of `P16M5-06`, logged per the dedupe rule because this block read the whole module and can say the promised pin is absent rather than merely unfound.
  Expected: the round trip the docstring names, on `SitlRunResult`'s form at `:2642`, or the sentence removed.
  How found: read whole.
  Intake: none.
  Suggested disposition: fold with `P16M5-06`.

- [P16M11-07] S3 record-drift | backend/tests/test_envelope_freeze.py:1208@854667e | safety-critical: no
  Claim: "the contract set carries 51 `additionalProperties: false` sites" -- 86 today (`grep -rc -e 'additionalProperties": false' contracts/`), `P15R-H`'s residue (b) measured 61 at the time and this block 86.
  Seen: a count in prose inside a test docstring, the class `P15B-11` trued in `routes/generate.py`; the residue bullet (candidate 68 below) already names it.
  Expected: the number dropped or derived.
  How found: read whole; the grep.
  Intake: none.
  Suggested disposition: record-only (already a candidate).

- [P16M11-08] S4 test-gap | backend/tests/test_smv_translation.py:1268@854667e | safety-critical: no
  Claim: `assert "next(fbEdgeLatch_bLatched)" in latch or "next(bLatched)" in latch` -- `P15J-03`'s fix at `:643-646` established that the POU under translation carries no instance prefix, so the first arm can never be true and the second is the whole pin; a regression that prefixed the state name would satisfy the dead arm and pass.
  Seen: the same file and the same disjunction shape `P15R-K` removed one section up; the C2 `assert ... or` sweep finds sixteen lines, of which twelve are `or` inside a quoted string and four are real disjunctions -- this one, `test_sitl_run.py:1068` (`is unchanged or == unchanged`, sound), `test_walk_degradation.py:218` and `:276` (platform-dependent either-or, stated as such in their messages).
  Expected: `assert "next(bLatched)" in latch` alone.
  How found: read whole; the C2 sweep.
  Intake: none.
  Suggested disposition: candidate (one token).

- [P16M11-09] S4 test-gap | backend/tests/test_envelope_freeze.py:438@854667e | safety-critical: no
  Claim: `test_dormant_schemas_remain_on_disk_and_named_by_the_validity_check` proves membership in `test_contracts.py`'s `ALL_SCHEMA_FILES` by a substring search of that module's SOURCE (`f'"{filename}"' in contracts_source`), which cannot tell a list entry from a comment: `test_contracts.py`'s own comments restate eight times that a file absent from the list is a file nothing checks (`P16M5-06`), so a name moved out of the list and into such a sentence keeps this pin green.
  Seen: today each of the five names occurs once in `test_contracts.py` and inside the list (`:58-63`), so the pin is true; `0156`'s token-versus-import trap applied to one test reading another.
  Expected: the list parsed (`ast.literal_eval` of the assignment) and membership asserted on it.
  How found: read whole; `grep -n -F '"<name>"' backend/tests/test_contracts.py` for the five.
  Intake: 0156-ctx.
  Suggested disposition: candidate.

- [P16M11-10] S5 smell | backend/tests/test_public_corpus.py:73@854667e | safety-critical: no
  Claim: the M9 carry-in's question, answered: `0124`'s census script is NOT the only thing that reads the public trees -- this module ingests both vendored corpora on every run and pins their golden stats exactly (114 and 21 containers, 642/771 and 169/261 nodes and edges, `structured_fraction` 1.0, `degraded == []`), and those numbers were measured at `0093` over the `<Implementation><ST><![CDATA[` form `P16M9-01` says the unwrap captures as a plain-text block. The pin therefore certifies the current parse of that form as golden; when the fix wave changes the unwrap, this is the test that will speak, and a red here after the fix is the expected shape rather than a regression.
  Seen: C10: twelve modules unwrap a container, five name `testdata/public` or `PUBLIC` (three of them are the `PUBLIC_SURFACE` name set and a licence string), and only this module and `test_criterion_7.py`'s two-project walk (`:127-128`) read the public trees; no test module mentions `<ST>`; the 42 hand-authored fixtures carry no `<ST>` and the 64 vendored files all do (`P16M9-14`, re-derived).
  Expected: nothing owed here; stated for the fix wave.
  How found: read whole; the C10 census.
  Intake: none (the M9 carry-in).
  Suggested disposition: record-only (`P16M9-01`'s fix must expect this pin to move).

- [P16M11-11] S5 smell | backend/tests/test_executor_contract.py:148@854667e | safety-critical: no
  Claim: `test_terminal_state_set_matches_shipped_route_behaviour` pins `executor.TERMINAL_STATES` equal to `routes/jobs.TERMINAL_STATES` -- two product copies of one set, held equal by a test instead of one importing the other (`P16M3-19`'s shape); and `test_job_states_are_exactly_the_contract_states` (`:94`) restates `Job.schema.json`'s five-state enum as a literal, a third copy of a fact whose home is the schema file.
  Seen: read whole; the module's header says the legal graph is "restated by hand ... a second, independent statement", which is the right reason for the transition table and not for a duplicated constant.
  Expected: `routes/jobs.py` importing the executor's set, and the enum compared to the schema file's `enum` as `test_envelope_freeze.py:1307` does for the verification status.
  How found: read whole.
  Intake: 0150-SO4.
  Suggested disposition: candidate (fold with the SO-4 disposition).

- [P16M11-12] S5 smell | backend/tests/test_sitl_cases_route.py:290@854667e | safety-critical: no
  Claim: `0150` SO-4's census, the four-copy question answered with where every product-wide count lives. The task-registry total `len(names) == 10` is asserted in FOUR modules over the live `job_executor.registry` (`test_sitl_cases_route.py:290`, `test_sitl_deploy.py:1357`, `test_sitl_replay_route.py:566`, `test_sitl_run_route.py:428`), each beside its own task's name and position (`names[7] == "sitl_cases_generate"`, `names[8] == "sitl_run"`); `test_executor_contract.py:198` asserts a locally built registry and never moves. The prompt set lives in TWO modules and one prose copy: `test_verification.py:749` as an exact id set of seven over `prompts/*.md`, `test_repair.py:1954` as a seven-entry version dict and an eight-name file list (`P16M10-11`), and `backend/prompts/README.md:8` "Six templates live here" over a directory of seven (`P16M3-18`). `ERROR_HELP == 113` lives in two (`test_ui_sitl_replay.py:1282`, `test_ui_generate.py:377`). The journey set lives in `test_ui_generate.py` only, derived from the descriptor list; the page-wide facts in the four panel modules are `P16M7-08`'s fourteen. The schema file list lives in `test_contracts.py` only and is read by `test_envelope_freeze.py` by substring (`-09`); the SITL path list in `test_envelope_freeze.py` only (nine, named seven, `-05`); the producer count is asserted by no test (`PROGRESS.md`'s eight is the only census).
  Seen: C7, every hit re-read at its line; the pin sweep C6 gives the module-local remainder -- 100 exact set or dict asserts in 41 modules, 173 exact constant lists, 210 `len(...) == <int>` in 50 modules, every one outside the list above counting the module's own subject.
  Expected: the shape for the gate: one derived census per product-wide fact in the module that owns the fact (the registry in `test_executor_contract.py` or beside `main.py`'s registrations; the prompts in one module globbing the directory and reading each version), and every extension module asserting only its own name's membership and position -- never the total -- so the next task or prompt moves one test.
  How found: the C6 and C7 censuses; read of each hit.
  Intake: 0150-SO4, 0153-SO2.
  Suggested disposition: candidate (`0150` SO-4's own instruction: a finding either way is a candidate row, not an in-flight change).

- [P16M11-13] S3 record-drift | PROGRESS.md:1832@854667e | safety-critical: no
  Claim: two candidates the board lists as live are discharged. "The SITL stubs answer dishonestly (`P15B-02`)" -- `/sitl/run` refuses `400 ERR_SITL_NO_TARGET_REGISTERED` and writes no row since `P16-A` (`DEF-63`, closed at `b1544f1`), and `/sitl/deploy` stages and watches a real target since `P16-F` (`grep -n deployed backend/app/routes/sitl.py` finds nothing); "A walk-skip warning is never reaped" (`:1633`, stamped LIVE at `P13-P`) -- `GraphStore.reap_walk_warnings` exists (`store.py:1072`), is called twice from `project_walk.py` (`:288`, `:385`) and landed at `7f7ae1b` (`P15R-A`, 2026-08-29), the row the retired `ingest_warnings` bullet at `:1502` names as `P15A-01`'s owner.
  Seen: neither bullet carries an outcome stamp; the section's own rule (`:902-905`) says a discharged candidate leaves the list with a retirement paragraph naming the block and the SHA. `P15-L` found five of these on 2026-08-29; these two are since.
  Expected: two retirement paragraphs.
  How found: read whole; `grep -rn -e 'reap_walk_warnings(' backend/app`; `git log -1 -S reap_walk_warnings -- backend/app/graph/store.py`.
  Intake: none.
  Suggested disposition: fix-now at the gate (board edit).

- [P16M11-14] S2 contract-drift | frontend/AutomationAI/MainWindow.xaml.cs:114@854667e | safety-critical: no
  Claim: the C# sweep's one hit. `LauncherTests.DescribeProvider_NamesTheDefaultWhenTheVariableIsUnset` (three `InlineData` rows) pins the launcher to display "anthropic_cli (default)" whenever `AUTOMATIONAI_LLM_PROVIDER` is unset, and `MainWindow.xaml.cs:114` reads only that variable; since `0090` (`P13-B`) the backend resolves the provider environment, then the saved file, then the default (`routes/generate.py:428`, `_resolve_required_text(LLM_PROVIDER_ENV, saved.provider, DEFAULT_PROVIDER)`), so a launcher whose engineer saved a provider through `POST /config/llm` displays the default while the backend runs the saved one.
  Seen: the test passes because it tests the static function, so no gate can see it -- `DEF-68`'s shape without the coin flip; `0090` is outside the seven records `0154` SO-1 named and inside the sweep's purpose. The `BackendSupervisor` env-forwarding candidate (`:1242`) already carries a CONSEQUENCE UPDATED stamp naming `0090` for the neighbouring gap.
  Expected: the launcher asking `GET /config/llm` for the effective provider once the backend is up, or the label reading "as configured" -- either is a `frontend/**` edit and waits for the thaw.
  How found: read of the nine C# files against the backend constants each mirrors; `sed -n 426,429p backend/app/routes/generate.py`.
  Intake: 0154-SO1.
  Suggested disposition: candidate (joins the frontend-freeze question; reported, never applied).

- [P16M11-15] S5 smell | frontend/AutomationAI.Tests/BackendSupervisorResolutionTests.cs:45@854667e | safety-critical: no
  Claim: three frozen pins worth the gate's eye, none a retired behaviour. `ResolveBackendLaunch_NoFrozenExecutable_ReturnsDevelopmentFallback` pins the bare `"python"` fallback the candidates list wants removed (`:1154`; `BackendSupervisor.cs:200`, whose own comment calls it a sentinel) -- a pin that enforces the shape the board calls wrong (`P16M7-13`'s family). `ViewModelTests` pins `SettingsViewModel.StrictStaticMode == true` (`SettingsViewModel.cs:7`) while `V1-DESCOPE-08` keeps Strict Static deliberately absent -- a v1.1 view-model with nothing behind it. And five test comments cite backend lines that moved: `generate.py:147`/`:134` (now `:233`/`:220`), `project_walk.py:47`/`:42` (now `:59`/`:54`), `st_parser.py:480` (the ladder is at `:508-550`); the mirrored VALUES all still agree.
  Seen: the sweep table in the record below.
  Expected: nothing until the thaw; recorded so the 6.0.0 gate meets them by name.
  How found: read whole.
  Intake: 0154-SO1.
  Suggested disposition: record-only.

- [P16M11-16] S5 smell | scripts/close-block.ps1:340@854667e | safety-critical: no
  Claim: the closer reads `git rev-parse origin/main` for the push's "before" SHA (the evidence header's `Base commit`) and `git status -sb`'s `[ahead N]` (`:134`) for its precondition -- the cached remote-tracking ref `CLAUDE.md` says never to trust, in the script whose job is the push.
  Seen: bounded: the script never fetches, so a remote another lane moved makes the push itself fail non-fast-forward at `:345-347` and no evidence is written; the stale SHA can only reach a record in a run that halts anyway. `board.ps1 -State` uses `ls-remote` for the same question (`:104`).
  Expected: one `ls-remote` before the precondition, as `-State` does, so the precondition and the header ask the remote.
  How found: read whole against `CLAUDE.md`'s platform facts.
  Intake: none.
  Suggested disposition: candidate (fold with the guard-script hardening batch).

- [P16M11-17] S3 record-drift | PROGRESS.md:1882@854667e | safety-critical: no
  Claim: the tests-hardening candidate carries `P15J-08` as "six sites mutate `os.environ` directly"; the C5 census finds 47 direct `os.environ[...]` sites outside `monkeypatch` across twelve modules -- `test_contracts.py` 9, `test_jobs.py` 9, `test_envelope_freeze.py` 7, `test_ipc_auth.py` 5, `test_shutdown.py` 4 -- of which about forty are the `os.environ["AUTOMATIONAI_IPC_TOKEN"] = "test-token"` ... `finally: pop` shape `P15J-08` named in one file.
  Seen: `grep -rn --include=*.py -e 'os\.environ\[' backend/tests | grep -v monkeypatch | wc -l` -> 47; the unconditional `pop` that deletes an operator's own token is the same at every site, and so is the fix.
  Expected: the candidate's count corrected so the fix wave sizes the edit.
  How found: the C5 census.
  Intake: none.
  Suggested disposition: record-only (count corrected in place at the gate).

- [P16M11-18] S3 record-drift | CLAUDE.md:149@854667e | safety-critical: no
  Claim: `0154` SO-3's finding, written for the gate to execute. `CLAUDE.md` nowhere says that `forbidden` beats `write_set` (`grep -c -i -e 'forbidden.*beats.*write_set' CLAUDE.md` -> 0, exit 1: the passing form of an absence check, and here the absence is the finding, F7); four consecutive records (`0148`, `0150`, `0153`, `0154` decision 2) each had to make the correction after a brief listed a path in both. The mechanism: `scripts/tools/brief_check.py staged-check` tests every staged path against `forbidden` first and refuses on a hit before `write_set` is consulted (`brief_check.py:573-584`).
  Seen: `run-block/SKILL.md` section 3 names `staged-check` and says nothing about the ordering either; the memory line that carries the rule is machine-local.
  Expected: this sentence, as item 4 of `CLAUDE.md`'s "Before any push", after the staged-set item: **`forbidden` beats `write_set`.** `scripts/tools/brief_check.py staged-check` tests every staged path against the brief's `forbidden` globs first and refuses on a hit before `write_set` is consulted (`brief_check.py:573-584`), so a path that appears in both lists is refused: when a gate record opens a forbidden path to a block, take it OUT of `forbidden` in the same edit that puts it INTO `write_set`. Four consecutive records had to make that correction after the fact (`0148`, `0150`, `0153`, `0154` decision 2).
  How found: F7's rederive; read of `brief_check.py:573-584`.
  Intake: 0154-SO3.
  Suggested disposition: fix-now at the gate (`0160` SO-2: `P16-M` executes it if the operator approves; this block writes the finding only).

### Census record

Every command ran from the repository root through `bash -o pipefail -c`, one `-e` per
invocation, `--include=*.py`, escaped dots, no leading-slash pattern, the exit code captured
after every pipe; the assembler re-ran the whole script so the numbers below are the evidence
file's own (`v2-p16m11-review-tests-tooling.txt` section 2). Two traps hit and recorded rather
than smoothed: the first run reported every zero-match grep as exit 0 because a `| wc -l`
pipeline reports `wc`'s status (`bash -o pipefail` is the fix and is in the recorded command);
and the first C8 pattern `assert.*\\r` reached GNU grep 3.0 as a bare `r` and matched 4,999
assertion lines, so C8 matches the two-character sequence as a fixed string in a second grep.
A third, met in the docs half: `grep -e 'the only process starter'` returned nothing for a
sentence that begins "The only process starter", and `grep -e 'harmless now that commits reach
the remote again'` returned nothing for a clause `CLAUDE.md` wraps after "commits" -- case and
line-wrap, the `P16M8`-recorded shape, both re-run with the shorter fragment.

C1 -- silent-skip / marks: `async def test_` 176 lines, exit 0; `pytest\.mark\.anyio` 107, exit 0; `pytest\.mark\.asyncio` 0, exit 1 (passing absence); `pytestmark` 8, exit 0; AST attachment over all 96 modules (decorator, class, module `pytestmark`): `async_tests=176 unmarked_async=0`; marks used `anyio:105,parametrize:88,skipif:2` -- every one registered or built in, under `--strict-markers` and the coroutine `filterwarnings` at `pyproject.toml:39-41` (P15J-04 present). P15-J counted 131 async tests; 176 today.

C2 -- weakeners, one pattern per invocation: `pytest\.mark\.skip` 7 lines in 6 files, exit 0 -- every one a `skipif` with a platform or capability predicate (`test_store.py:699` the vector probe, `:880` Windows unlink; `test_close_block_push_numbering.py:50` and `test_llm_provider.py:48` Windows-only .NET and CLI cross-checks; `windows_engine` at `test_engine_run.py:85`, `test_eval_replay.py:826`, `test_verify_route.py:750`), dated by `git log -1` 2026-08-20 to 2026-09-05; `pytest\.mark\.xfail` 0, `pytest\.xfail(` 0, `importorskip` 0, `except AssertionError` 0, `assert True` 0 -- five passing absences, each exit 1; `pytest\.skip(` 2, exit 0 (`test_sitl_ads_client.py:1228` and `test_sitl_replay.py:273`, both inside a capability probe with a reason string); `noqa` 4 (the three `F401` import-is-the-assertion lines at `test_st_parser.py:584-586` and one `ANN001` at `test_repair.py:1433`, as P15-J found); `type: ignore` 25 in 10 files, `test_eval_verification.py` 11 (P15J-06 live); `suppress(` 1 (`test_repair.py:1940`, the P15J-02 site with `len(seen) == 2` now beside it); `except Exception` 3 (one capability probe, two docstrings); `assert .* or ` 16, twelve `or` inside a quoted string, four real disjunctions judged at `-08`.

C3 -- assertion density by AST (no `assert`, `raise`, `pytest.raises`/`warns`/`fail`, or `assert*`/`check*`/`expect*`-named call): `test_functions=2021 zero_assert=2` -- `test_sitl_run.py:611` `test_digest_matching_and_absent_both_pass` (`digest_or_refuse` raises `SitlRunFailure` on a mismatch, so completing is the assertion) and `:1402` `test_one_run_per_target_leaves_a_different_target_alone` (`claim_target` raises on a held target); both the raise-on-failure shape P15-J judged legitimate on five `jsonschema.validate` pins. P15-J counted 1,431 test functions; 2,021 today.

C4 -- mock versus seam: `unittest\.mock` 0 files, exit 1 -- the false empty P15-J recorded (the import form is `from unittest import mock`), re-run: 1 file (`test_repair.py`); `MagicMock` 1 file; `MockTransport` 2 (`test_external_assets.py`, `test_llm_provider.py`, both at an HTTP seam the product declares); `monkeypatch` in 53 of 96 files; `monkeypatch.setattr` densest in `test_sitl_deploy.py` 21, `test_external_assets.py` 19, `test_repair.py` 18, `test_verify_route.py` 17, `test_sitl_ads_client.py` 16, `test_engine_binary.py` 13. Judgment: the four SITL and repair modules were read whole by M1-M3 and M10 at their seams; `test_external_assets.py` was read whole here -- every patch lands on the module's own four seams (bundled root, cache root, the pin table, `shutil.which`) and the download branch on `httpx.MockTransport`, the function under test always real; no module found whose tests never construct the real object they claim to test.

C5 -- platform traps: `%TEMP%` 0 and `environ\[.TE\?MP.\]` 0, exit 1 each; `subprocess` in 16 files (P15-J: 11; the five new are the ADS simulator, the SITL client, cases, deploy and staleness modules, each spawning either the simulator or a Python child, none the engine); builtin `open`/`write_text`/`read_text` without `encoding=` by AST: `unpinned_text_io=0` (P15J-07 stayed fixed and nothing new); U+0008 in a string constant: `backspace_constants=14`, all `\x08` bytes inside wire frames in `test_ads_simulator.py` and `test_sitl_ads_client.py`, zero `\b` escapes (`grep -o -e '\\b'` over both files: nothing); direct `os.environ[` outside `monkeypatch` 47 (`-17`).

C6 -- pin sweep (`0153` SO-2): `== {` 256 lines, `re\.findall` 76, `len(.*) == [0-9]` 223, `== \[` 446 by grep; by AST over `assert` statements: `assert_exact_set_or_dict=100` in 41 modules (densest `test_verification_config_route.py` 12, `test_envelope_freeze.py` 10, `test_verify_route.py` 8, `test_st_parser.py` 6), `assert_exact_const_list=173`, `assert_len_eq_int=210` in 50 modules (`test_sitl_cases.py` 23, `test_smv_translation.py` 21, `test_ui_generate.py` 11, `test_repair.py` 10, `test_sitl_deploy.py` 9); `findall` in 15 modules, 75 of 76 in the seven page modules whose pins M6 and M7 classified (`test_close_block_push_numbering.py`'s five extract the closer's own pattern from the script, module-local by design). Classification: the product-wide copies are the `-12` list; every other hit counts the module's own subject and is module-local by ownership, spot-checked on all 483 hits by file and read in full in the ten sampled modules (`test_smv_translation.py`'s 21 `len ==` count the module's own corpus tables, `test_envelope_freeze.py`'s ten exact sets are the frozen document's own path and schema lists, which is the right home).

C7 -- four-copy (`0150` SO-4): `0150` cited in 9 modules (F3; the flag lines are docstrings at `test_sitl_cases_route.py:270-286`, `test_sitl_deploy.py:1352`, `test_sitl_run_route.py:408-424`, `test_verification.py:773-798`, `test_repair.py:1976-1986`, `test_envelope_freeze.py:705`, the three replay modules); `registry\.names()` 5 lines, `len(names) ==` 4 (`-12`); `PROMPTS_DIR` in 6 modules (four read one prompt each, two count); `SCHEMAS_DIR` in 26 (each loads its own schema), `ALL_SCHEMA_FILES` defined once; `JOURNEYS` in one module; `ERROR_HELP ==` two; `backend/prompts/README.md:8` "Six templates live here" over `ls backend/prompts` = seven `.md`. Name census: `count_word_test_names=210 literal_present_names=57 literal_absent_names=153`; the three false names at `-05`.

C8 -- line-ending pins (`DEF-65`): `assert` lines carrying the two-character sequence `\r`: 11, every one over the product's own output or a committed transcript (`test_line_map.py:243`, `test_serializer_twincat.py:553-577`, `test_apply_bridge.py:499`, `test_verification.py:224` the normaliser, `test_eval_defects.py:235`/`:411` committed JSON, `test_eval_verification.py:158` the produced container text, `test_source_route.py:184` the served window) and none over a tracked file's raw bytes; `ls-files --eol` named in four docstrings (the P16-D/P16-F index-column pins); `CRLF` 54 mentions. Zero DEF-65-shaped pins.

C9 -- carry-in shapes: `_code_only` in 2 of the 11 page modules (M7's two raw-body modules confirmed; `test_ui_browse.py` uses a line-comment stripper and a file-wide pin instead, read whole); `assert capped is` 3 (`P16M9-13`, unchanged); the three dead ADS constants defined at `ams.py:59`, `:103`, `:116` and referenced only in tests (`P16M2-10`, 8 hits of which 3 definitions); `innerHTML` 15 lines in 7 modules.

C10 -- corpus shape: `-10`.

### The frozen C# suite (`0154` SO-1)

`dotnet test frontend/AutomationAI.Tests/AutomationAI.Tests.csproj --list-tests` enumerates 86 cases from 68 attributes (F4): 59 `[Fact]` plus 9 `[Theory]` whose 27 `[InlineData]` rows expand one each -- `0154`'s "86 tests" is the case count and "the other 85" is consistent. Per file, the backend behaviour asserted and the record that did or did not change it:

- `BackendIntegrationTests.cs` (1): real backend start, `GET /health` contains `ok` (`main.py:295`, unchanged since `P9-B`), unauthenticated `settings` is 401 (the 17-line route, `0064`/`0071`'s allowlist), `POST /jobs/dummy` 202 through the executor (`jobs.py:130-148`, `0075` D3), the cancel response in {`cancelled`, `running`, `queued`} then the row polled to `cancelled` -- `0151` decisions 2 and 3, the one behaviour in the range a test asserted and the fix `0154` D1 made (`:88-131`, present); the dummy job is `_DUMMY_STEPS = 10` of `_DUMMY_STEP_SECONDS = 0.1` with `checkpoint()` per step (`jobs.py:60`, `:67`, `:120-126`), so the comment's ten-second margin holds; the Job Object reap. No other record in the range touched what it asserts.
- `BackendSupervisorLifecycleTests.cs` (5): `/health`, `POST /shutdown` 202 (`routes/shutdown.py:65`), restart after an external kill, the Failed state, the kill fallback through a stdlib stub launched with bare `python` (`0021`'s recorded ambient-interpreter site). Untouched by the range.
- `BackendSupervisorResolutionTests.cs` (2): the frozen executable `backend/AutomationAIBackend.exe` (`installer.iss:28` installs `backend/dist/AutomationAIBackend/*` into `{app}\backend`; `build_backend.py:35`), and the `"python"` fallback (`-15`).
- `BackendSupervisorTests.cs` (3): the handshake parser on the test's own JSON; the `"1.0.0"` is the fixture's value, not a pin on `version.py` (that pin is `test_envelope_freeze.py:1326`).
- `JobObjectTests.cs` (2): Win32 Job Object create, add, kill-on-close. No backend.
- `LauncherTests.cs` (3 + 4 theories, 11 rows): `FormatUiAddress` (no backend); `DefaultProviderName == "anthropic_cli"` mirrors `generate.py:233` (`DEFAULT_PROVIDER = PROVIDER_ANTHROPIC_CLI`), `ProviderEnvironmentVariable` mirrors `:220`; the display rule is `-14`.
- `ViewModelTests.cs` (3): the v1.1 view-models' defaults (`-15`).
- `ProjectExportTests.cs` (19 + 3 theories, 10 rows): the export statics, all C#; `ProjectFileSuffixes == (".tsproj", ".plcproj")` mirrors the parser's ladder (`st_parser.py:550`, `walk("*.plcproj") or walk("*.tsproj")`). Untouched by the range.
- `WorkspaceProjectsTests.cs` (21 + 2 theories, 6 rows): `SourceSuffixes == (".TcPOU", ".TcDUT", ".TcGVL")` mirrors `project_walk.py:59`; `"AUTOMATIONAI_PROJECTS_DIR"` mirrors `:54`; `Copy_TakesTheProjectFilesSoTheNameCanBeDerived` counts `testdata/project/PlantLine` from disk (47 files today, derived not literal). Untouched by the range.

Verdict on the obligation: after `DEF-68` the suite asserts nothing `0138`-`0151` retired; the residue is `-14` (`0090`, earlier than the seven) and `-15`.

### Tooling

- `close-block.ps1` (538) against `run-block` section 3 and `CLAUDE.md`'s Before any push: the pause marker is line-anchored (`:110`, P15I-01 fixed); preflight runs inside the close under the EAP drop (`:169-176`) and a red preflight halts before any write (`:186-188`); the staged set is printed before both commits (`:265`, `:531`); one push (`:345`), one blocking watch (`:368`), a three-state verdict (`:380-385`, DEF-55); a failed run commits the failure locally and halts without a tick (`:428-457`); success clears the entry, ticks and leaves `ahead 1` (`:500-538`). Still live from P15-I: `-WhatIf` in the HALT state previews the PUSH branch (`:117` and `:324`, P15I-05); the three splices truncate on an unasserted last-entry assumption (`:419`, `:450`, `:518`, P15I-10). Fixed since P15-I: P15I-11's four wordings (`:136` names divergence, `:431` says the push succeeded, `:459` and `:524` point at the lib). Cites `0019` alone for the local-only machinery (`grep -c -e 0138 -e 0095 -e 0050` -> 0, candidate 72(b) live). New: `-16`.
- `board.ps1` (533): `-Check` does what `CLAUDE.md` says and no more -- ancestry against `origin/main` with the local-`HEAD` fallback (`:455-472`, EAP saved and restored), the OPEN-ledger rule block-scoped by a `\b`-bounded id (`:496-500`), checkbox iff done (`:415-418`), reverse drift keyed on the row's `proof:` field (`:517`, the `P15I-03` wording in `CLAUDE.md` now agrees), the `- partial:` allowlist fence- and section-blind (`:509-513`, P15I-04 live); no `success`-conclusion check, by `0023`. Timed at open for the exact child invocation `stop-check.ps1` issues: `PASS: 188 rows` in 15.2 s wall, against `settings.json`'s 60 s Stop timeout (11.2 s on 143 rows on 2026-08-29) -- about 0.09 s per added row, the 40 s revisit mark roughly 280 rows away; the evidence file re-measures it in its own run and prints the wall time beside the PASS line (section 5), and a reader takes that number from there, not from here.
- `stop-check.ps1` (167): the two valves in order (`:133-148`), degraded stdin never blocks, a null `$LASTEXITCODE` is the crash path (`:116-125`, DEF-36); `.stop-check.log` 629 lines with 23 `STOP-CHECK BLOCK` lines, 0 `NO-VERDICT`, and 24 `.stop-blocked-*` marker files.
- `.claude/settings.json` (67): both events in the matcher-group shape (`python -c` read-back: `events=SessionStart,Stop`, one group each whose only key is `hooks`), `powershell.exe` on both, `timeout: 60` on Stop; the comment's "measured 11.2s wall on 143 done rows" reads "143 rows" in P15I-06 (the board had 143 rows in all), cosmetic.
- `smoke.ps1` (31): append one line, swallow everything, `exit 0`.
- The logs: `git check-ignore -v` names `.gitignore:73` for `.smoke.log` and `.gitignore:41` (`*.log`) for `.stop-check.log`, exit 0 -- gitignored, so `git status --porcelain` says nothing about them, stated per the rule. `.smoke.log` 678 lines, last `2026-09-06T15:35:24Z SMOKE-OK pid=29212` -- this session's own start, 32 s after `.stop-check.log`'s last line `2026-09-06T15:34:52Z STOP-CHECK exit=0 PASS: 188 rows`, which is the previous session's end. Both hooks fired within one minute at this session's boundary; no Stop fired inside this block because the turn was held to the close, so this evidence proves `SessionStart` in this session and `Stop` 32 s before it -- "a hook you have not seen fire is not wired" is met on both, at the boundary.

### Top-level docs, claim by claim

- `CLAUDE.md` (439): `-04`; `-18`; the `-Check` fallback clause true again; "ten gates" re-derived (8 + 2); the hooks bullet's numbers dated and re-derived above; no `monotonic` line (candidate 4 live); the `P15I-03` correction present; the grep-134 bullet still accurate and still bit this block once (`P16M5-11`'s point stands).
- `run-block/SKILL.md` (227): `-01`; everything else it says about `board`, `close-block` and the hooks agrees with the scripts as read.
- `README.md` (198): `-02`; `:55` "All 32 error codes" against `ERROR_HELP`'s 113 keys (candidate 42 live); the release number 3.0.0 agrees with `pyproject.toml:7`, `__init__.py:3` and `installer.iss:2`; the token-surface list (`:150-162`) is the same seven paths as `test_auth_surface.py`'s allowlist; Python 3.11 (3.11.15).
- `ROADMAP.md` (122): `-02`, `-03`; the six-list table is dated and exempt by its own rule.
- `docs/getting-started.md` (188): `app-v3.0.0` (`:29`) agrees; "indexed 45 files" (`:96`) -- 45 containers among 49 files under `testdata/project`; "ten of them" (`:100`, P15L-05's sibling fixed).

### Standing obligations, bullet by bullet (22)

1 `DEF-27` closed -- outcome line present, `0021`. 2 `P0-P` pushed -- history. 3 `DEF-20` history. 4 `P0-P` ticked by hand -- history. 5 both hooks fire, `DEF-24` closed -- re-derived above (678/629, both gitignored, both fired at this session's boundary). 6 ledger corruption repaired -- as recorded (`PENDING_CI_RECORDS.md` is `P16-M13`'s). 7 `DEF-19` open -- superseded by 8. 8 `DEF-19` discharged -- as recorded. 9 no evidence-transcript auditor -- still true, no mechanism exists (candidate 10). 10 the Tier-1 envelope gone -- standing. 11 `CONTEXT.md` discharged -- the file exists at the root. 12 the ProcMon replacement -- `test_write_containment.py` read whole: a real before/after snapshot with a watched-tree control and a planted-stray control, the union permitted set, non-vacuity asserted. 13 `P0-F` closed -- as recorded. 14, 15 `P10-B` discharges -- as recorded. 16 `v1.0.0` on the remote -- `ls-remote` shows `v1.0.0^{}` at `ec19e47`. 17 the prompt-change rule has no gate -- still true: `eval` appears in neither `preflight.ps1` nor `ci.yml` (0 hits, exit 1). 18, 19 `v2.0.0` and `v3.0.0` on the remote -- `ls-remote` shows `d235f82` and `46483a4`. 20 `dist/` stale -- live and unrebuilt; `dist` is gitignored (`.gitignore:12`, check-ignore exit 0). 21 the 566/96 counts -- live: eight occurrences under `docs/deployment/`, the two unlabelled ones still at `00-BEFORE-YOU-GO.md:17` and `TEST-RESULTS-FORM.md:44`. 22 `0110`'s sweep -- discharged at `P15R-M`; no commit since 2026-08-30 touched `routes/verify.py` or `backend/app/verification/` (`git log --since` empty), so no later block has owed it again.

### Candidates, stamp by stamp (78)

1 rules library -- DEFERRED-BY-RECORD `0034`, unchanged. 2 four semantic defects in the synthetic corpus -- LIVE; `testdata/project` last changed 2026-08-12 (`74ee3c3`), the fixtures are as `P13-F` read them. 3 replay `by_key` first reply -- LIVE (`P16M10` probe C1 re-drove it). 4 the monotonic platform line -- LIVE, `CLAUDE.md` has 0 hits. 5 CI path-gating for the installer job -- LIVE, `ci.yml:107-108` still `needs:` plus `if: always()`. 6 `/settings` persists nothing -- LIVE, 17 lines. 7 criterion 3 -- CLOSED by its OUTCOME stamp. 8 the 422 URL -- RETIRED. 9 the bare-`python` fallback -- LIVE at `BackendSupervisor.cs:200`, and pinned by the frozen suite (`-15`). 10 evidence-transcript auditor -- LIVE. 11 the ST grammar -- LIVE. 12 page settings in two storages -- LIVE, four `STORAGE_KEY` declarations. 13 diagram hides the tree -- LIVE at `index.html:236`/`:271` (stamp cites `:220`/`:255`). 14 code that leaves the machine unseen -- LIVE, `budget.py` `extra="forbid"` at `:152`, `:175`, `:206`. 15 codec recovery -- LIVE, `UnwrapResult` (`twincat_unwrap.py:85-97`) has no codec field. 16 dummy-job bypass -- RETIRED (`jobs.py:140` submits through the executor). 17 `jsonschema` dev extra -- LIVE, `requirements.txt:21` only. 18 `BackendSupervisor.cs` forwards no `LLM_*` -- LIVE, 0 hits; its stamp already names `0090`. 19 retention policy -- DEFERRED-BY-RECORD, eight producers as the bullet counts them. 20 the interlock paragraph -- DISCHARGED stamp present. 21 two things called project -- LIVE; the docstring moved to `apply.py:113-114` (stamp cites `:425-427`). 22 fixture corpus scope -- LIVE, `testdata/project` 49 files. 23 XML-declaration wrong cause -- LIVE at `twincat_unwrap.py:262` (stamp cites `:228`). 24 Condition B fixture -- LIVE, with the byte census moved: two vendored public files (`atlanta-office-demos/.../MAIN.TcPOU`, `MoverOffsets.TcPOU`) now carry one of the five bytes inside valid UTF-8, so both decode and neither trips the ladder; the stamp's "zero files anywhere under `testdata/`" is out of date as a byte count and still right as a ladder claim. 25 node colours -- LIVE at `app.js:2280-2298` (stamp cites `:1217-1235`). 26 provider cost discarded -- LIVE, `provider.py:563-564` ("usage and cost fields this layer ignores", wrapped). 27 tooling scripts uncovered -- DEFERRED-BY-RECORD, `scripts/tests/` holds one file. 28 the gate count hand-copied -- DEFERRED-BY-RECORD, sites now `close-block.ps1:162`, `:233`, `:320`, `:473` and `CLAUDE.md:149`. 29 nothing reads `ingest_warnings` -- RETIRED. 30 `IngestSummary.warnings` resolver-only -- LIVE at `project_walk.py:437`. 31 `/settings` retirement blocked by the frozen suite -- LIVE, `BackendIntegrationTests.cs:79`, and six of `test_ipc_auth.py`'s seven tests still probe `/settings`. 32 the clean-shutdown WARN -- LIVE at `BackendSupervisor.cs:808`. 33 the abstracted twin -- operator intent. 34 corpus expansion -- operator intent. 35 cannot create a container -- LIVE. 36 L3 evidence generation -- DEFERRED-BY-RECORD (this block's assembler is still the hand form). 37 walk-skip reaper -- DISCHARGED at `P15R-A` and still stamped LIVE (`-13`). 38 the `FILE` node span -- LIVE at `st_parser.py:722` (stamp cites `:704`). 39 the store accumulates across ingests -- LIVE. 40 `DEF-59` on real input -- LIVE. 41 no eval task on `testdata/public` -- LIVE (0 hits, exit 1). 42 the docs describe v1.0 -- LIVE (`README:55` 32 against 113; two unlabelled 566 sites). 43 the v2.0.0 review -- RETIRED. 44 the page cannot find a job -- LIVE, four keys and none a job id. 45 `EngineOutputError` silent -- LIVE, `routes/verify.py:855` names it and `eval/verification.py:666` still `continue`s bare. 46 hand-edited `formal_property` -- LIVE, `check_property` has one caller (`formalize.py:385`). 47, 48, 49 (`P15A-04`, `-07`, the parser batch) -- as recorded, `P16-M9`'s surface. 50 the 409 undeclared -- LIVE, `/jobs/{job_id}/cancel` declares 200, 401, 404, 500 while `0151` D2 affirmed the 409. 51 the SITL stubs -- DISCHARGED and still listed (`-13`). 52 route-reader batch -- `P15B-08` closed at `P16-I2` per `DEF-66`'s entry, `-09`/`-10` as recorded; no stamp. 53 apply confirmation -- as recorded (`P16-M5`). 54 `/source` under a stale index -- LIVE. 55 stagnation signal -- LIVE (`P15D-12` standing at `P16M10`). 56, 57, 58 translator, existential and PATH-arm -- as recorded (`P16-M8`). 59 eval integrity -- `P15H-01`/`-06` standing at `P16M10`. 60 guard-script batch -- `P15I-04`, `-05`, `-10` live (above); `-07` and `-08` not re-derived (`write-evidence.ps1` and `preflight.ps1` outside this read set). 61 tests hardening -- `P15J-05` live (`test_bootstrap_port.py:67`), `-06` live (11 ignores), `-08` live and undercounted (`-17`). 62 UI polish -- as recorded (`P16-M6`/`M7`). 63 no pytest feeds NuSMV -- as recorded. 64 the `0085` ping measurements -- LIVE. 65, 66 `_word_lit` and `T#0S` -- as recorded (`P16-M8`). 67 stale spawn-site censuses -- LIVE: `external_assets.py:17-18` still says "The only process starter in the backend remains `_run_cli`", `formalize.py:32` still "**second** spawn site", `eval/verification.py:666` still bare. 68 `P15R-H` residues -- (b) the 51 is 86 (`-07`); (a), (c) as recorded. 69 `P15R-I` residues -- as recorded (`P16-M6`). 70 `P15R-J` residues -- (b) no call-site census, `force=` only at `test_eval_replay.py:769`; (d) `DEFAULT_REPAIR_PROVER_TRANSCRIPTS` in `test_eval_replay.py:791`/`:804` only; (e) the five-mode tuple at `test_eval_verification.py:361` unchanged; (c) is `P16M10-09`. 71 `P15R-K` residues -- (a) no `ruff format` gate (0 hits in `preflight.ps1` and `ci.yml`); (b) as recorded. 72 `P15R-L` residues -- (a) `CLAUDE.md:221`'s clause is TRUE again since `0138` D2 (the pause file is absent), so the residue's premise no longer holds and the bullet is stale the other way; (b) LIVE, the closer cites `0019` alone. 73, 74 the automation interface and the harness block -- operator intent. 75 `DEF-66` -- DONE stamp present. 76 draft-time type check -- LIVE (`P16-M1`'s tolerance item). 77 three `DEF-66` prose sites -- LIVE: `deploy.py:366-367`, `test_sitl_deploy.py:43` and `:1041` still say the route never sets the flag. 78 cancel controls for four journeys -- LIVE (`P16-M7`'s page). Stale line cites in nine stamps (13, 21, 23, 25, 28, 38 above) are cosmetic and not entries.

### The register, `DEF-60` to `DEF-69`, last Status wins

60 closed at `P15R-K` (`4a928c1`); 61 closed at `P16-R1` (`e1c8682`); 62 closed at `P16-R2` (`2ef086d`); 63 closed at `P16-A` (`b1544f1`); 64 open, unowned (`P16M5-04` measured it); 65 closed at `P16-D` and a second time at `P16-F`, and C8 finds no third instance; 66 closed at `P16-I2` with `P15B-08`; 67 open, owner `P16-M`; 68 resolved at `P16-I3`, the fix present at `BackendIntegrationTests.cs:88-131`; 69 open, owner `P16-M`. Every entry's last `Status:` agrees with the board row and the ledger section that owns it.

**Coverage.** Censuses C1-C10, every one over all 96 modules by command with its exit code (evidence section 2), ten tests sampled whole from those no other `P16-M` row names in a read set or reads whole: `test_envelope_freeze.py` (3,028; the M5 read was at its 4.0.0 hunks), `test_smv_translation.py` (2,428; M8's was at its hunks), `test_executor_contract.py` (272), `test_public_corpus.py` (166), `test_auth_surface.py` (83), `test_ipc_auth.py` (107), `test_write_containment.py` (374), `test_close_block_push_numbering.py` (309), `test_ui_browse.py` (386), `test_external_assets.py` (453) -- 7,606 lines; census-pointed lines read in eleven more modules (`test_sitl_run.py:605-625` and `:1398-1416`, `test_walk_degradation.py:214-220` and `:272-280`, `test_verification.py:801-818`, `test_sitl_cases_route.py:289-292`, `test_sitl_run_route.py:427-429`, `test_eval_verification.py:150-159`, `test_source_route.py:178-186`, `test_contracts.py:52-63`, `test_repair.py:1954`). The nine C# files whole (2,092). `close-block.ps1`, `board.ps1`, `stop-check.ps1`, `smoke.ps1`, `settings.json`, `CLAUDE.md`, `README.md`, `ROADMAP.md`, `getting-started.md` and `run-block/SKILL.md` whole; `pyproject.toml`'s pytest table; the board's obligations and candidates sections whole; `MILESTONE_2_MASTER_OUTLINE.md:96-105`; `review-p15/FINDINGS.md:2287-2626` (P15-I, P15-J) and `:2798-2860` (P15-L's docs and board subsections); `INTAKE.md`'s register whole. Targeted reads outside the read set, each named for what needed it: `routes/jobs.py:60-67` and `:107-148`, `routes/generate.py:220`, `:233`, `:410-440`, `routes/shutdown.py:65`, `routes/settings.py` by `wc`, `routes/sitl.py` by grep, `routes/verify.py:855`, `main.py:295`, `jobs.py:62`, `project_walk.py:54-61`, `:288`, `:385`, `:437`, `st_parser.py:508-550`, `:722`, `store.py:1032-1039`, `:1072`, `:1095-1110`, `twincat_unwrap.py:85-97`, `:262`, `apply.py:113-114`, `budget.py:152-206` by grep, `external_assets.py:15-20`, `provider.py:561-565`, `formalize.py:31-33`, `:205`, `:385`, `eval/verification.py:666`, `app.js`'s `ERROR_HELP` block, `STORAGE_KEY` declarations and `diagramStyle`, `index.html:236-271`, `contracts/openapi.json`'s cancel responses, `backend/prompts/README.md:8` and the directory, `installer/installer.iss:28` and `build_backend.py:35`, `frontend/AutomationAI/MainWindow.xaml.cs:42`, `:114`, `:202-208`, `Services/BackendSupervisor.cs:190-200` and `:808`, `ViewModels/SettingsViewModel.cs:6-7`, `scripts/tools/brief_check.py:573-584`, `scripts/preflight.ps1` by grep for its gate names; records `0121` D6, `0138` D2, `0150` SO-4, `0151` D5-D6, `0153` SOs, `0154` D1-D3 and SOs, `0155` D5, `0156`'s trap paragraph, `0160` D6-D9 and SOs. Not read: the other 86 test modules beyond their census hits (every census covered all 96 by command; the sampling depth is the reading, not the counting); `frontend/AutomationAI/` beyond the lines above; `preflight.ps1`, `write-evidence.ps1`, `close-block.lib.ps1`, `ci.yml` and `local-backup.ps1` as text (outside the read set); `PENDING_CI_RECORDS.md` and `CHANGELOG.md` (`P16-M13`); the decision records as a subject (`P16-M12`, `M13`). Hunted and absent, beyond the preamble: a `pytest.mark` no plugin registers (the three in use are `anyio`, `parametrize`, `skipif`); a test module without `pytestmark` or per-test marks on its async tests; a second `DEF-68` (none); a hook wired flat (both matcher-group). Nothing was fixed -- not the `CLAUDE.md` sentence, not a renamed test, not the two stale documents.

## P16-M12 — records vs reality, 0121–0139

Base `854667e` for every cite below: HEAD at open was `e48143c` (origin one behind by the
held P16-M11 verdict, RC-4), the brief names `854667e`, and no record `0121`-`0139` differs
between the two (`git diff --name-only 854667e HEAD -- docs/decisions/012[1-9]*
docs/decisions/013*` is empty; the two ledger documents were created after it). Session model
`claude-fable-5-1`, solo, no helpers -- the prompt read "in solo", the prompt-forbids form, so
the question was not put and the put-and-declined run stays at 70 (`0158`'s derivation,
`0160`'s header). No model call, no provider process, no engine, no pytest beyond one
`--collect-only` and preflight's own: two scratchpad scripts, `rederive_m12.py` (every
tree-checkable claim in the nineteen records, one section per record, every command under
`bash -o pipefail` with its exit code, one `-e` per grep or one alternation, never `-i` with
two patterns) and `checklist_m12.py` (the disposition table re-tallied from itself, every
fix-now mapped to its row and its as-applied record, the code-lens sections grepped for each
id), both re-run by the evidence assembler so the pasted output is the evidence file's own
run; one token count of the rendered generate prompt through the product's own counter.
Nothing under the repository was written. Read whole, in number order (`0160` D8): the
nineteen records (6,970 lines); `review-p15/FINDINGS.md:1-214`; `INTAKE.md` whole; every
section of this ledger; `PROGRESS.md`'s Phase 14R, 15, 15R and 16 rows and its obligation and
candidate bullets by grep; `MILESTONE_2_MASTER_OUTLINE.md:45-112`.

**Every as-applied claim in `0123`-`0127` lands in the tree, and the Phase 15 disposition
table re-tallies to the numbers `0122` states**: 127 rows, 131 entries, four merged pairs,
76 fix-now, 2 `DEF-nn`, 38 candidate, 15 record-only; all 76 fix-nows sit on rows that are
`done`; the 23 with an as-applied record (`0123` seven, `0124` two, `0125` six, `0126` two,
`0127` six) are each present in the tree as the record says, and the 53 without one are met
in code by `P16-M8`, `M9`, `M10`, `M11` or `M4` where their surface was read and by their
row's own evidence where it was not (the checklist in the evidence prints the three columns
side by side). **No fix-now disposition has an as-applied claim the tree or the ledger
contradicts** -- the entry X1 asks for is written as this absence. What did turn up is smaller
and older than a fix: three records promise a candidate row the board never received (`-02`,
`-03`, `-04`); one record's two numbers are false at its own commit while its own evidence
holds the true pair (`-01`); one decision's stated meaning has been overtaken by a later
record that does not name it (`-05`), and one decision's consequence has no owner anywhere
(`-06`, the one safety-critical entry, record-only); four small counts and dates are wrong
(`-07`, `-08`, `-09`); the question `0123` left "named and unowned" is still unowned eight
days on (`-10`); one hand-off to the corpus sweep was never answered in writing (`-11`); and
the corner `P16M8-13` called unstated is stated (`-12`). **What did NOT turn up**, stated so
the gate can read the absence: no standing obligation closed without being discharged, and
every one discharged is closed where it lives (the two tag pushes at `0129`, `0133` SO-3 as
`0136` amended it, `0134`'s open item at `0138` D3, `0133`'s strict-port question at `0136`
D5, `0136` D4's path absolutes at `0137`'s header); no decision reversed silently -- every
narrowing in the range names the clause it narrows (`0130` D1 of `0128` D3, `0134` D5 of
`0128` D4, `0136` D1 of `0134` D5, `0138` of `0130` D5 and `0136` D4); `0128`'s scope words
hold against what the rows built (ADS only: no `asyncua` import anywhere, the one mention
being `test_ads_simulator.py:1574`'s absence pattern, and one `oneOf` member with the 5.0.0
comment, pinned; interlock first: `P16-B`'s fix `69649d2` precedes `P16-D`'s `65323e1`
and every transport entry point takes the capability, `run.py:1043` included); the
solo-run ordinal chain is consistent through the range (57 at `0128`-`0131`, not put at
`0132`, `0134`, `0136` and `0137` under the ruling `0132` carries, answered yes at `0138` D1);
every envelope census in `0131`, `0133`, `0137` and `0139` reproduces from its two stored
blobs on every counter; every "checked first" model line matches the row it names; and the
three documents `P16M11-01`, `-02` and `-03` found trailing `0129`, `0134` D5 and `0138` D2
are that block's and are not re-logged.

### Record by record, `0121`-`0139`

Each line: the record's base, then TRUE for every tree-checkable claim re-derived (the
command and its output are in evidence section 2 under the record's banner), FALSE with
both cites where the tree disagrees, and machine-local for what no command can reproduce.

- **`0121`** (2026-08-28, `56147ff`, P14-K's tag-proof commit; `3050f43` created the ledger
  and the record). TRUE: 173 commits, 591 files, 151,190 insertions in `v1.0.0..56147ff`;
  every count in D2's surface table at `56147ff` (`graph/` 4,626 through `tests` 79 files,
  the 7,284-line verification stack); P15-A..L `L4`/`ping`/`fable-5` and P15-M
  `PLAN`/`attended`; `P14R-A` `dep:P15-M`; 27 records for P15-K and 14 for P15-L.
  Machine-local: the dead workflow run id and the ~5.5M tokens of 2026-08-27. State moved
  since: `GITHUB_PAUSED.md` (created `279a1d1`, deleted `a505085`, re-created `b63c77f`,
  deleted `8de4439`) is absent, so "no Phase 15 block pushes" describes the pause `0129`
  ended.
- **`0122`** (2026-08-29, `33b11ce`, P15-L's close; `backend/`, `contracts/`, `scripts/` and
  the hooks byte-identical `56147ff..33b11ce`, 0 paths). TRUE: 131 entries
  (12/12/7/13/16/15/7/16/11/10/2/10), 127 rows, the four merged pairs, `76/2/38/15`; the
  fourteen 15R rows with D1's lanes and deps, all `done`; fifteen briefs, every one
  `opus-5` (the Consequences' routing sentence); `_CASE_LABEL_RE` at `smv.py:970-973`;
  `DEF-20` closed citing D5, `DEF-56` closed at `P13-B`, `DEF-60` owned by `P15R-K` (since
  closed there), `DEF-61`/`62` registered; 76 ledger entries at the base (D11.6), zero
  `### OPEN` today; D6's 17 grouped bullets carrying the 38 ids; D7's six board edits each
  present (`e5094d4` twice, the findings tap, the review promoted, the criterion-3 outcome,
  the malformed-XML premise, the `/config/llm` consequence, three page settings); D12.4's
  `PROGRESS.md:364` IS the P13-G row holding "a declared address whose `422` cannot fire" at
  that base (now `:372`); D12.16's two-file spawn count at `0114`'s base `093697e`; D6's
  "zero duplicate keys" over 121 transcript entries (0 within a file, 0 within a directory);
  D10's three non-finishers in `0110` D6; D9's pins at `test_smv_translation.py:1848-1951`.
  FALSE: D8's "sixteen ping blocks ran" -- fifteen (`-07`). Obligations: SO1 still a
  candidate (`PROGRESS.md:1894`); SO2 died at `P15R-M` as promised; SO3's two tag pushes
  discharged by `0129`, its `dist/` and `566/96` items still standing; SO4
  (`TraceabilityMatrix.proof_results` has no producer) still true and still unowned.
- **`0123`** (2026-08-29, `26a59fb`, P15R-A's close; written before the fix `8566309`, which
  touches `engine.py`, `formalize.py`, two tests, the row, the record and the evidence --
  no `smv.py`, no schema, no route). TRUE: `_property_root`, `models_for_claims` with the
  claim walk as fallback, `_pou_at`, `_resolve_property`'s step 3, `MAX_INLINE_DEPTH = 8`,
  `engine.__all__` unchanged against `56147ff`; D7's four seam changes (`code_shown`
  non-greedy, the forged-tag fixture, warnings carried forward without doubling, `_TOKEN`'s
  number arm `\d+`); `formalize.md` at version 1; `transcript_key` over `system NUL prompt`;
  twelve formalize transcripts; the `vfd-speed-error-wrong-source` fixture. Machine-local:
  the 3,952-character `PRG_Labeller` model measured at `26a59fb` (the timer arms changed
  under it at `P15R-F`). Standing: D5's merge-rule question, owned nowhere (`-10`).
- **`0124`** (2026-08-29, `c0b26a7`, P15R-B's close; the record, the code, the two extended
  pin files and the brief's `write_set` line all in `3217a7d`, as D4 says). TRUE: the
  three-step rule with the strict-majority vote (`twincat_unwrap.py:161-173`, applied at
  `:309` and `:324`); `LineEnding` exactly `CRLF` and `LF`; `]]>` refused for plain blocks
  (`serializer_twincat.py:204`, `:209`) and the pin edited in place to
  `test_cdata_terminator_in_a_plain_text_block_is_refused`; `test_twincat_unwrap.py:94,96`
  and `fb_pump.json:161,185` were `Speed.Get`/`Speed.Set` at `LF`/`"lf"` at the base and
  read `CRLF`/`"crlf"` now; D5's `0x81` composition test at `test_apply_route.py:315-329`.
  Machine-local: the 123-declaration census (its shape is `P16M9-06`'s). Standing: D2's
  no-migration consequence, owned nowhere (`-06`); `P16M11-10` holds the public-tree
  question the M9 carry-in left here.
- **`0125`** (2026-08-29, `1a7822c`, P15R-C's close; the fix `5e144cb` carries the D4 four).
  TRUE: the pre-call read of both FIXED sections at `generate.py:617` ahead of the `0.35`
  report at `:630`, its message naming the request's `budget` field and not the variable;
  `ERROR_HELP`'s sentence, the census pin, 59 -> 60 landed at `5e144cb`; `budget.py:189-192`
  and `:321-324` and `sources.py:321-324` read at the base as quoted; the repair package
  names `PromptPayload` in prose only; D3's `select_pool` at `MAX_QUERY_LIMIT` returning
  `(pool, store_capped)` with the marker folded last into `excluded`; the eight X1/X2 pins,
  the X3 and X4 pins; the brief's `write_set` NOT extended after the fact and the evidence
  quoting four `REFUSED` lines; the launcher forwarding exactly four `AUTOMATIONAI_*` names
  (D2's `0069` D6 premise). Re-measured: the rendered `generate_st.md` counts 1,836 tokens
  today against the record's ~1,847 at its base. Superseded silently: D3's stated meaning
  of the marker (`-05`); D2's per-caller scope is `P16M10-01`.
- **`0126`** (2026-08-29, `e2c837d`, P15R-E's candidate commit; the record, the bodies and
  the pins in `9ce4994`, one commit). TRUE: `smv.py:61-63`'s bar sentence; every module body
  D2-D5 fix, character for character as emitted (`smv.py:3992-4044`, `:4134-4149`); the
  line-for-line pins `ABS_MODULE_BODIES` and `CLOCK_MODULE_BODIES`; the three `FAIRNESS`
  strings; the two public corpora holding no `TP` (`testdata/st`'s `FB_Pump` fixture holds
  one and is not a corpus); `NuSMV.exe` tracked; `_compile_reference`'s comment at
  `:2324`. Machine-local: the engine reachability runs. D5's boundary-case sentence states
  the expiry-scan convention (`-12`); the circular-`DEFINE` hand-off to `P15R-M` was never
  answered (`-11`); `P16M8-02`'s guarded call is outside the record's stated scope.
- **`0127`** (2026-08-29; `40da2ac` carries the three schema files, `main.py`,
  `generate.py`, `verify.py` and four tests, and no `openapi.json`). TRUE: items 1-6 each
  as landed -- `VerificationReport:69` and `RepairTrace:146` "as it was posed",
  `VerifyRequest`'s description "consumed by `verify_task`" with the old sentence absent
  from `verify.py`, `/` hidden at `main.py:293` with the record cited beside it, the
  path-set pin, the eleventh pair and `ALL_SCHEMA_FILES`, `response_model_exclude_none` on
  the repair route with both nullables tightened (`"null"` 0) and the no-null walk pinned,
  the `warnings` member (`array`, `default []`, not `required`) mirrored on the model,
  `build_report`'s parameter and `verify_task`'s call, `warnings` absent from `verify.py` at
  the parent commit; `API_VERSION` `1.0.0`; the `P15R-I` brief carrying no `Carried in`
  section (the reverted append) and the render half landed at `app.js:3904`; D5's
  carve-out written as the candidate at `PROGRESS.md:1928-1932` by `417bc6d` -- the row the
  M10 carry-in asked about; `0028` D4's superseded sentence and `0116` SO-4 where cited.
- **`0128`** (2026-08-30, `d290066`, P15R-N's close; `53c3ba2` carries the record). TRUE:
  142 rows `done`; `sitl.py` 20 lines with the hardcoded body and `create_job_async`;
  `main.py:199`; no `pyads`/`asyncua`; 28 paths, 33 schemas, both SITL posts declaring `422`
  with no `requestBody`, `/sitl/deploy`'s `200` without `content`; one lowercase `sitl`
  token at `test_envelope_freeze.py:1123` (the two `Sitl` schema names at `:103-104` are the
  dormant list); no `/sitl` test, no producer; 197 ahead of `287dae2`; ROADMAP's 4.0.0 row
  citing the record and 5.0.0 carrying OPC-UA; rows A-H with D6's lanes and deps (I, J and
  L re-pointed and R1's lane moved by later records that say so); no `auto`, `ping` the
  maximum; twelve P14 brief commits over two days with `29773e8` alone; every P16 brief
  authored per block, 2026-08-30 to 09-05. FALSE: "13 `cut`" -- fifteen (`-08`). "Fourteen
  rows" is `P16M11-03`'s.
- **`0129`** (2026-08-30). TRUE: 198 commits at `53c3ba2`, 199 pushed `287dae2..8de4439`;
  `v2.0.0` -> `d235f82` and `v3.0.0` -> `46483a4`, annotated, on the remote; 418 files in the
  range with the anchored sensitive sweep empty; `ci.yml`'s branches, `fetch-depth: 2` and
  the fail-open branch; the board header's chain `0019` -> `0050` -> `0095` -> `0129`; the
  ledger entry green at `:2189` and `W5-D2 push 1` superseded at `:133`; run `33334669296`
  `success` on `8de4439`, 20:48:27Z to 20:54:23Z, 5 of 5; run `32800113111` 02:06:17Z, 5m11s;
  the repository `PRIVATE`; the verdict commit `e215fc4` touching the three files it names
  with the two tag discharges; `P5-B`'s `~2026-09-01`. Machine-local: the billing `404`s and
  the token's scopes. D5's first item never reached the candidates and both sentences still
  stand (`-02`). `P16M11-02` holds the README/ROADMAP tags that trail this record.
- **`0130`** (2026-08-30, `8de4439`; `bc2d71c` carries the record, the brief, two rows, one
  register line, with the `e215fc4` overlap measured as `2 2` and `1 0`). TRUE: `28 33 []
  False` and `payload: dict` on both routes at the base; `executor.py:567`'s lease
  predicate; `generate.py:4`; the path-set pin at `:1178`; the census at 61 (`:249`); zero
  `Sitl` under `backend/app`; the nine facts at `8de4439`; D1's two row edits; D2's two
  hand-written schemas `$ref`-ing the parked files, both still on `DORMANT_SCHEMA_FILES`,
  both `forbidden` to `P16-A`; D3's three codes in `ERROR_HELP`, 61 -> 64 landed at
  `b1544f1`, `400` in the `0027` set (`0027:240`, `assert declared == {...}` unchanged at
  both ends); D4's `DEF-63` closed at `b1544f1`; D5's `200 -> Job`; D6's 17-line
  `/settings`. FALSE: two "eight days" claims about a one-day gap, and D6's quotation of
  `0111` (`-09`). "The fifth gate to come back on the recommendation" is records-derived and
  not re-counted here.
- **`0131`** (2026-09-01; `49607dc` the row, `b1544f1` the fix, `311486d` the evidence and
  the register, `375f490`/`438c620` the ledger and the verdict). TRUE: `openapi.json` +114/-1;
  the twelve `extra="forbid"` models with `_no_explicit_null` and `strict=True` in the route
  module; `Sitl` in exactly one file; 53 -> 62 and 6 tests; the three round-trip pins and
  the two live-route pins by name; no `sitl_run` task registered; D7's census from the blobs
  `49607dc` -> `b1544f1` on every counter (28->29, 33->36, 32->33, 126->132, 14->16, 3/5
  unchanged, `1.0.0`); `DEF-64` registered open and unowned in the evidence commit that
  follows the fix (the review's finding 1); `P16-B`'s brief committed 16:53, the verdict
  14:13, so the reset precondition sentence holds. FALSE: the Context's line-ending counts
  (`-01`). Machine-local: the precheck's two `exit 127` drifts, the fourteen mutations, the
  twelve-finding review. The agreement pin's blindness is `P16M5-05`.
- **`0132`** (2026-09-01, `ed98e48`, the by-hand ledger commit for the `438c620` push; run
  `33561427496` `success` on `ed98e48`, 5 of 5, cleared at `:2279`). TRUE: the whole context
  table at `ed98e48` -- the three pins at `:1257`, `:1299`, `:2088`, two raise sites, the
  "does not exist yet" sentence at `:236` and `app.js:633`, the census at 64, no
  `backend/app/sitl/`, no `require_simulation_target`, no `AUTOMATIONAI_SITL*`, four
  `return empty` sites, the two helpers private with no outside caller, `app.routes`
  enumerated at `:57`, pydantic `2.6.1`, nine `anyOf` files and no `oneOf`, CR 313/2261;
  D1-D4 as the unit now holds them (`AdsTarget` with the `id` pattern and no port default,
  the one-member discriminated union, `_require_unique_targets` on a shared base, the three
  wire and file models, `SITL_CONFIG_FILENAME` beside its readers, `read_stored` and
  `write_stored` public with the third-file paragraph, the frozen slotted capability, the
  guard); D5's `ERR_SITL_NO_TRANSPORT` retired whole by `P16-D` as SO-3 owed; D6's four pins
  by name including `len(oneOf) == 1`; SO-3 met in `P16-D`'s and `P16-G`'s briefs and at
  `run.py:1043`; the brief's `model: fable-5`; the ruling paragraph the amendment carries.
  Machine-local: the 35-agent review. Not decided: the audit line named "a candidate row"
  (`-03`).
- **`0133`** (2026-09-01; `2d6321a` the base, `69649d2` the fix, ahead 4 at open, 171 board
  rows). TRUE: `routes/sitl.py` 336 and `test_envelope_freeze.py` 2,446 lines at the fix
  (the record's CR counts); `/config/sitl` directly after `/config/verification` and the
  two components directly after `VerificationConfigView`; the two comparison pins; the
  AMS grammar with `fullmatch` and its named pin; the lenient-top-level pin; the AST token
  pin and its package-docstring catch; the no-auto-discovery pin; the no-job-row pin; D6's
  table including `ALL_SCHEMA_FILES` 23 -> 25 by `ast` on both blobs and 64 -> 66 at
  `69649d2`; D7's census from the blobs `2d6321a` -> `69649d2` on every counter (29->30,
  36->38, 33->35, 132->139, 16->17, `with_400` 6->6, `1.0.0`); `MILESTONE` untouched by the
  fix. Machine-local: the twenty mutations and the 33-agent review on Opus 5. Not decided:
  the strict-port question -- answered at `0136` D5 as recommended.
- **`0134`** (2026-09-02, `3bf3296`, the verdict for the `9673eda` by-hand push; run
  `33614124759` `success` on `9673eda`, 5 of 5). TRUE: the context at `3bf3296` -- the
  interlock and its docstring package alone under `sitl/`, three `_no_transport(`, the
  three TCP-server tokens absent as identifiers (`executor.py`'s sqlite `_open_connection`
  is the substring hit), four `import socket` sites, `backend/tools/` one file, no
  `backend.tools` import under the product or the installer, the entrypoint and the
  uvicorn imports, no ADS library in the four dependency files, both CI legs on 3.11, 171
  rows; D1's package at `backend/tools/ads_simulator/` with E7's absence pinned; D3's two
  `PlcTaskSystemInfo` names; D4's single bind literal and a CLI with no host option; D5's
  re-cut on every remaining brief (`P16-E`..`R2` `opus-5`, `P16-D` back to `fable-5` by
  `0136` D1 as D5 invited, the `P16-M*` rows `fable-5` as D5.3) and on the board header;
  D6 cited by `P16-D`'s brief. Machine-local: the helper's 0-byte task output, the protocol
  facts and the pyads import behaviour (external sources).
- **`0135`** (2026-09-02, `4174cd3`; the fix `8dd9fb9` -- five modules and one test module,
  `backend/app` untouched). TRUE: 58 tests at the fix (63 today), Opus 5 in the evidence
  header, every D1 pin by name, D2's `flush=True` and the `<` on every `struct` format (nine
  then, twelve now with `P16-D`'s handshake), SO2's import pin, SO3's one address literal.
  Machine-local: the fourteen mutations, the 48-agent review.
- **`0136`** (2026-09-02, `6f6b503`). TRUE: the context counters at `6f6b503` (census 66,
  three `/sitl` paths, 25 files, the lax-port pin at `:334`); D2/D3/D5 as coded (`host`
  required in the octet grammar, `port` strict, `ROUTER_TCP_PORT` read at call time,
  `router_port` keyword-only on both entry points and pinned so no product call passes it,
  no `AUTOMATIONAI_ADS*` outside the test that asserts its absence, the two registration
  words and `PRODUCT_AMS_PORT = 32750`, the double's optional handshake); D4's route, the
  four step names, `UNREACHABLE` and `NOT_RUNNING` in `ERROR_HELP` and `NO_EXECUTOR` retired
  by `P16-F`/`P16-G`, 66 -> 68 at `65323e1`; D6 cited by the `P16-F`, `G`, `I` and `J`
  briefs. D4's "paths 29 -> 30" was one block stale and `0137`'s header corrects it in
  daylight -- not a finding. Machine-local: the pyads wheel measurements. Not decided: the
  lax siblings named "a candidate row" (`-04`).
- **`0137`** (2026-09-02; two sessions, `65323e1` and `05ab911`). TRUE: 412 and 2,616 lines
  at `05ab911` (the record's CR counts); `/sitl/preflight` after the run result and the two
  components after `SitlRunResult`, the two `400` descriptions equal; the report's fifteen
  fields in the record's order; `AllowlistedTarget` and `_require_unique_targets`
  byte-identical `68fb824..05ab911` and every diff hunk ahead of `require_simulation_target`;
  D3's constants, the three exception classes, the two router words discarded, the
  per-operation deadline and their pins; D4's call-site pin renamed to three, the no-job-row
  pin, the retired literal absent under `backend/app` and `contracts`; D5's protocol
  constants and the malformed-registration pin; D7's census from the blobs `68fb824` ->
  `05ab911` on every counter (30->31, 38->40, 35->36, 139->144, 17->18, `with_400` 6->7,
  `1.0.0`), `ALL_SCHEMA_FILES` 25 -> 27; the close: run `33647658164` red on the
  `windows-latest` backend leg alone, push 1 superseded at `:2437`, push 2 cleared at
  `:2467`, `DEF-65` closed at `P16-D`, the four files `i/lf`, the pin renamed to
  `..._with_no_lone_cr`; the hand-offs cited by `P16-G`'s and `P16-I`'s briefs. "Fifty-two
  tests" is the collected count (50 functions, one parametrised over three); the simulator's
  "58 -> 66 cases" likewise (63 functions). Machine-local: the three drill runs.
- **`0138`** (2026-09-02, `163522b`, `P16-D`'s verdict; run `33649711194` `success` on
  `e2fc169`). TRUE: `BLUEPRINT_V2_4.md:146` and V2.5's D7 row; three `_refuse_after_preflight`
  occurrences and the `(P16-F)` literal in the client test; six registrations; the four
  executor constants; the cancel route writing `state="cancelled"` with `request_cancel`
  uncalled outside the executor (`DEF-66`, registered here and closed at `P16-I2`);
  `SITL_RUN_TASK_NAME`; the parser's name-only `vars` and public masker; 112 `.TcPOU` and 18
  `.TcGVL`; `CONTEXT.md`'s three senses, `check_project_is_indexed`, `generate.py:739`; the
  producer count "Five" at the base (Eight today, `P16M1-23`); the envelope counters at the
  base (31, four, 27, 14, 68); D3's and D5's candidates on the board; D4's `PROJECT_NOT_INDEXED`
  and D6's five codes in `ERROR_HELP`; `ACTIVATION_DEADLINE_S = 900.0`, `ACTIVATION_POLL_S =
  2.0`, `sitl.register_executor` in `main.py`, the `symbol_info`-only allowlist pin; D8's
  count moved in `8401988`'s own diff; D9 cited by the `P16-G`, `I` and `J` briefs. As
  written and not as meant: "the literal `sitl_deploy` appears nowhere under `backend/` or
  `contracts/`" -- two test-function names in `test_envelope_freeze.py` carry it as a
  substring at `163522b`; no quoted task name does. Machine-local: the two helpers, the
  nine failed skeptic runs.
- **`0139`** (2026-09-02, `efa4d48`; the fix `8401988`). TRUE: 561 and 2,769 lines at the fix
  (the record's CR counts); `staging.py` 22,652, `deploy.py` 18,887 and the result schema
  7,067 bytes; the result path directly after `/sitl/deploy`, `/sitl/run` and its result
  byte-unchanged; D2's fourteen functions and two exceptions in `staging.py`; D4's
  `_PRAGMA`, the uppercase sections with no `IGNORECASE`; D5's four phases and their
  progress values, `JobSubmitter` and `register_executor`, `_refuse_unreachable` split out;
  D7's counters (31->32 paths, 40->41 schemas, 27->28 files by `ast`, 68->74 at `8401988`,
  `1.0.0`); D8's five in-flight points each with its named pin; the halt's amendment --
  `test_sitl_interlock.py` moved into the brief's `write_set` and edited in the fix commit
  while `test_sitl_route.py` and `MILESTONE` were not; the close: run `33686662773` red on
  the `windows-latest` backend leg, push 1 superseded at `:2488`, push 2 cleared at `:2527`,
  `DEF-65` closed a second time with the `git ls-files --eol` pin; 45 PlantLine containers
  and five global lists (the seven programs and 71 entries are the staging run's own
  numbers, not re-run). Machine-local: the 33 precheck facts, the 27 mutations. SO1 now
  reads Eight, SO3 (`DEF-66`) closed at `P16-I2`, SO4's uppercase grammar unchanged.

### The Phase 15 fix-now checklist against `0123`-`0127`

The table (`review-p15/FINDINGS.md:61-205`) re-tallied from itself by `checklist_m12.py`
(evidence section 3): 127 rows, 131 entries, the four merged rows `P15A-01+P15B-04`,
`P15B-12+P15L-08`, `P15F-14+P15J-09`, `P15K-02+P15L-09` counted as two each, giving
**76 fix-now, 2 `DEF-nn`, 38 candidate, 15 record-only** -- the tally line at `:204` and
`0122`'s Context arithmetic, both reproduced. Every one of the 76 sits on a row the board
holds `done` (`P15R-A`..`N`, `P14R-A`, and `P15L-07` on `P15-M` itself). Twenty-three carry
an as-applied record: `0123` (P15F-05, -06, -07, -08, -09, -10, P15E-08), `0124` (P15C-02,
-06), `0125` (P15D-01, -02, -03, -04, -05, -11), `0126` (P15E-05, -06), `0127` (P15B-05, -06,
-07, -11, P15F-01, -04) -- each claim re-derived above and present; none names an id the
table does not hold as fix-now. The other 53 have no as-applied record and no closed-row
gap: `P15R-A`, `B`, `E`, `G`, `I`, `J`, `K`, `L` and `M` took no record (none is on
`run-block` section 5's list and `0122` D1 asked a record of the three that are), and the
code lens met them where their surface was read -- `P16-M8` (the P15E/P15F/P15J-03 set),
`P16-M9` (P15A-01/02/08, P15B-04, P15C-02/06, P15D-04/05/06, P15E-03), `P16-M10` (the P15D,
P15H, P15J and P15C-01/05/07 set, P15F-07..10), `P16-M11` (P15I-03, P15J-03, P15B-11),
`P16-M4` (P15F-15) -- and the `P15R-I` and `P15R-L` items (`P15G-*`, `P15I-*`, `P15K-02`,
`P15L-*`, `P15B-12`, `P15L-08`, `P15D-07`) rest on their rows' evidence and on the page
and docs reads of `P16-M6`, `M7` and `M11`, which logged nothing against them. **The X1
entry -- a fix-now whose as-applied record claims a landing the tree or the ledger
contradicts -- has no instance.**

### Standing obligations and hand-offs, followed

- `0122` SO1 (the `0085` measurements): a candidate, `PROGRESS.md:1894`, not owed until an
  unattended drain. SO2: dead at `P15R-M`. SO3: the two tag pushes discharged at `0129`
  (`PROGRESS.md:240`, `:263`); `dist/` stale and `566/96` still standing. SO4:
  `proof_results` still has no producer under `backend/app`; still unowned.
- `0123` D5's supersede question: unowned (`-10`). `0124` D2's re-ingest: unowned (`-06`).
- `0125`'s per-caller scope: `P16M10-01`. `0126`'s `P15R-M` hand-off: unanswered (`-11`).
- `0127` Consequences: `P15R-I` rendered `warnings`; `0116` SO-4 discharged; `0028` D4
  superseded for paths; the eval-card carve-out is the candidate at `PROGRESS.md:1928`.
- `0128`: OPC-UA on ROADMAP's 5.0.0 row; `P16-K` still `spec:-`; `0056` untouched; the 38
  candidates and 15 record-onlys where `0122` left them (`P16M11-13` for two discharged).
- `0129` D5: the tag discharges written; the stale-`OPEN` sentences not (`-02`).
- `0130`: every "not decided here" item answered by `0132` (the address, the entry, the
  store), `0136` (the library, the endpoint), `0138` (the deploy job), `0144` (where cases
  are held, by `deploy_job_id`); `/settings` still 17 lines and still retired-deferred.
- `0131`: `DEF-64` still open and unowned (`P16M5-04` measured it); `0085` D2's boundary
  honoured (the next brief came two hours after the verdict).
- `0132` SO3/`0133` SO3: the capability signature in both later briefs, the lease-time
  re-check at `run.py:1043`, `ERR_SITL_NO_TRANSPORT` retired with the census moved 66 -> 68
  as `0136` amended. SO4: 5.0.0's, pinned by `len(oneOf) == 1`. SO5: honoured.
- `0134` SO2/`0135` SO1: `P16-D`'s brief cites `0134` D2/D4/D5/D6 and `0135` D1 row 9. SO3
  (loopback-only): `serve()` still takes no host, the CLI still offers none.
- `0136` SO2/`0137` SO3: the `P16-G` brief cites `0137` (five times) and `0136`; the `P16-I`
  brief carries the pre-flight address; `P16-K` has no brief, so the bench facts live in
  `0136` D6, `0137` and `0138` D9 as `0085` D3 requires.
- `0138` SO3: 5 -> 6 in `8401988`, now Eight after `0144` and `0150`. `0139` SO2: the run
  executor's own allowlist pin exists (`test_sitl_run.py`, C34's subject). SO3: `DEF-66`
  closed at `P16-I2`.

- [P16M12-01] S3 record-drift | docs/decisions/0131-the-4-0-0-envelope-record-both-sitl-bodies-typed-a-batch-result-address-and-two-write-routes-that-refuse.md:93@854667e | safety-critical: no
  Claim: the record's Context says the two CRLF files "are CRLF after (285 and 2219, CR equal to LF in each)", and at the commit the record describes they are 313 and 2,261 lines -- the numbers the block's own evidence prints and `0132`'s Context carries.
  Seen: `git show b1544f1:backend/app/routes/sitl.py | wc -l` -> 313 and `test_envelope_freeze.py` -> 2261; `v2-p16a-envelope-record.txt:1073,1075` `CR=313 LF=313 CRLF` and `CR=2261 LF=2261 CRLF`; `0132`'s table "`routes/sitl.py` CR=313 and `test_envelope_freeze.py` CR=2261". The record's pair is the count before the review's additions (`_no_explicit_null`, the strict numerics) landed, and the sentence was not re-measured after them.
  Expected: a record's number about the machine measured at the commit it describes, or labelled with the moment it was taken; `0133` and `0137` each carry the true pair for their blocks.
  How found: read; `wc -l` over the two blobs at `b1544f1`; grep of the evidence and of `0132`.
  Intake: none.
  Suggested disposition: record-only (the record is frozen; the evidence beside it is right).

- [P16M12-02] S3 record-drift | docs/decisions/0129-the-pause-ends-a-push-costs-no-minutes-and-the-balance-could-not-be-read.md:151@854667e | safety-critical: no
  Claim: D5 names two stale sentences -- `CLAUDE.md`'s board-check bullet and the ledger's 2026-08-12 suspension text, each describing `W5-D2 push 1` as the entry "currently OPEN" -- and says "Both join the candidates population"; no candidate carries either, and both sentences stand seven days later.
  Seen: `CLAUDE.md:224` "(`W5-D2 push 1` is exactly that case and legitimately passes)" beside "an `### OPEN` entry naming a *different* block"; `PENDING_CI_RECORDS.md:36` "The one currently OPEN -- `W5-D2 push 1` below", `:46` "stays OPEN until a green post-resume run supersedes it", `:54` "stays parked"; the entry itself reads `### CLEARED (superseded) -- W5-D2 push 1` at `:133`; the candidates section names neither (grep for `currently OPEN`, `suspension text` and `stale` beside `W5-D2`: 0, exit 1; the one older bullet that names `CLAUDE.md` beside `W5-D2 push 1` is `DEF-29`'s board-check rule-set note, not these sentences); `P16-M11`'s docs pass named `W5-D2` nowhere (0 in its section). The second D5 item, the tag discharges, was written in `e215fc4` as promised.
  Expected: the two candidate bullets the record promised, or the two sentences trued -- `CLAUDE.md`'s clause reading "an entry naming a different block, as `W5-D2 push 1` was until `P5-A` superseded it", and the ledger's suspension text dated as history.
  How found: read of D5 against the two files and the candidates section; the greps above.
  Intake: none.
  Suggested disposition: candidate (two sentences; `CLAUDE.md` and the ledger are forbidden here).

- [P16M12-03] S5 smell | docs/decisions/0132-p16-bs-gate-the-allowlist-lives-at-config-sitl-an-entry-is-explicit-and-the-guard-refuses-three-ways.md:540@854667e | safety-critical: no
  Claim: "An audit line for every interlock decision ... a durable audit store is a fourth accumulating producer under `0087` decision 7 -- a candidate row, not a clause in this one": no candidate row exists.
  Seen: the candidates section holds no bullet naming an audit line or an interlock decision (grep `audit line|interlock decision`: 0, exit 1); `0133`, the as-applied record, does not carry it forward; the interlock has no audit channel today (`interlock.py` imports no `logging`: grep, exit 1).
  Expected: the bullet, on the same footing as `0138` D3's and D5's, which were written; or the sentence "not decided" without the promise.
  How found: read; grep of the candidates section.
  Intake: none.
  Suggested disposition: candidate (the gate writes the bullet or drops the promise).

- [P16M12-04] S5 smell | docs/decisions/0136-p16-ds-gate-a-hand-rolled-ads-client-the-entry-gains-a-host-the-pre-flight-is-a-route-on-the-write-path-and-fable-executes.md:407@854667e | safety-critical: no
  Claim: D5 leaves the two `gt=0` siblings in `routes/config.py` and the budget fields lax and says "a consistency sweep over them is a candidate row, named here so its absence is not read as an oversight"; no candidate row exists, and `0137`'s "does NOT decide" list repeats the claim.
  Seen: the candidates section holds no bullet matching `gt=0`, `strict=`, `strict port` or a lax coercion (0, exit 1; the three lines a bare `strict` matches are the L1 lane's "strictly serial"); `context_length` and the two verification integers are still `gt=0` with no `strict` (`routes/config.py:135`, `:266`, `:269`; `strict=True` occurs 0 times in the module); `AdsTarget.port` alone is strict (`interlock.py:135`).
  Expected: the bullet, or the sentence without "a candidate row".
  How found: read; grep of the candidates section; `routes/config.py` by grep.
  Intake: none.
  Suggested disposition: candidate (with `-03` and `-02`: one gate edit writes three bullets).

- [P16M12-05] S3 record-drift | docs/decisions/0125-p15r-d-the-declaration-is-delivered-or-nothing-is-sent.md:132@854667e | safety-critical: no
  Claim: D3 defines what `STORE_CAPPED_MARKER` means -- "the fact of the cap is the reportable thing", "a >5000-node project still previews incompletely ... but it now says so on the face of the bundle instead of previewing as complete" -- and since `0158` D2 the marker rides on complete results (every pool over 2,000 nodes with one cross-chunk edge, `P16M9-03`), while neither `0158` nor `0159` names the marker or this record.
  Seen: `sources.py:366-369` ORs `edge_capped` over pair requests seeded exactly at the cap; `P16M9-03` probe A4: 10 of 10 pair requests `truncated`, 12 of 12 edges returned, `store_capped=True`; `grep -c -E 'STORE_CAPPED|0125' docs/decisions/0158-*.md docs/decisions/0159-*.md` -> 0 and 0, exit 1. The record's hedge ("may be incomplete") keeps the emitted sentence true in words; D3's stated meaning -- a cap that lost something -- is what no longer holds.
  Expected: the P15-L shape named and closed: `0158`'s successor sentence for D3 (the marker means a capped or a pairwise-fetched read) or `P16M9-03`'s fix restoring D3's meaning; either way a record that names `0125` D3.
  How found: read of D3 against `sources.py:355-385` and `P16M9-03`; the grep of `0158`/`0159`.
  Intake: none (`P16M9-03`'s record half; the `0158` half is forward-appended to `P16-M13`).
  Suggested disposition: record-only (`P16-M13` for `0158`; the fix is `P16M9-03`'s).

- [P16M12-06] S5 smell | docs/decisions/0124-p15r-c-serialization-gate-an-ending-less-block-takes-the-containers-dominant-ending.md:74@854667e | safety-critical: yes
  Claim: D2 states that a line map persisted before the change still carries `lf` for its ending-less blocks, that no migration is performed, and that "re-ingest re-derives every map through the fixed classifier; that is the discharge path" -- and nothing owns that path: no standing obligation, no candidate, no release note, and the changelog's `[Unreleased]` section is empty.
  Seen: `awk '/^## \[Unreleased\]/...' CHANGELOG.md` -> 0 lines between the head and `[3.0.0]`; `grep -n -E 're-ingest|reingest' PROGRESS.md CHANGELOG.md` finds the `P14-J` row, the walk-skip bullet and the apply-confirmation bullet and nothing about an upgrade; `P16M9-05` measured the live consequence (the v3.0.0 golden's `Speed.Get` block through today's `encode_block_text` emits LF) and that no schema stamp or map version can tell an old map from a new one.
  Expected: what `0124` did not open -- an obligation on the 4.0.0 cut (`P16-L`) to say "re-ingest after upgrade" in the changelog or release note, or a parser-version bump that makes the section-6 wiring report every pre-`0124` map; the code half is `P16M9-05`'s suggestion.
  How found: read of D2 against the board, the changelog and `P16M9-05`.
  Intake: none (`P16M9-05`'s record half).
  Suggested disposition: record-only (an obligation for `P16-L`; the gate names the owner).

- [P16M12-07] S3 record-drift | docs/decisions/0122-the-phase-15-disposition-gate-a-fourteen-row-fix-wave-and-the-p14r-a-fork-answered.md:190@854667e | safety-critical: no
  Claim: D8 says "sixteen ping blocks ran without a silent-halt incident" since `P13-I`; fifteen had.
  Seen: at `33b11ce` the briefs conferring `ping` are `P13-I`, `P13-J`, `P13-P` and `P15-A`..`P15-L` (every other Phase 12-14 brief is `attended` at that commit), and every one of those fifteen rows is `done` on the board at that commit; `P14R-A` is `ping` and `todo` there.
  Expected: fifteen, or the count derived in the record.
  How found: `git show 33b11ce:docs/plans/v2/*.md` for `autonomy:` and `git show 33b11ce:PROGRESS.md` for the status of each.
  Intake: none.
  Suggested disposition: record-only.

- [P16M12-08] S3 record-drift | docs/decisions/0128-the-4-0-0-gate-ads-only-and-the-interlock-lands-before-anything-can-write.md:48@854667e | safety-critical: no
  Claim: "The board is empty. 142 rows `done`, 13 `cut`, zero open" -- 142 holds and there were fifteen `cut` rows at `d290066`.
  Seen: `git show d290066:PROGRESS.md` by status field: `done` 142, `cut` 15 (`P5-B`, `W5-G`, `W5-H.b`, `W5-I`, `W6-A`, `W6-B.a`, `W6-C`, `W6-D`, `W7-C`, `W8-A`, `W8-B`, `W8-C`, `SWEEP-B`, `M1-J`, `W9-A`); `board.ps1` counts the dotted ids too (189 rows by grep today, 188 by `-Check`, the one difference the template row), so the tool is not the source of the 13.
  Expected: fifteen.
  How found: the awk over the blob's status column.
  Intake: none.
  Suggested disposition: record-only.

- [P16M12-09] S3 record-drift | docs/decisions/0130-p16-as-gate-the-allowlist-goes-with-its-store-a-run-is-a-batch-and-deploy-stops-claiming-success.md:58@854667e | safety-critical: no
  Claim: the Context says `0128` "measured the SITL surface eight days' worth of commits ago" and that "until eight days ago nothing enforced" declare-and-serve; `0128` measured at `d290066` on 2026-08-30, `0127` D3's pin landed at `40da2ac` on 2026-08-29, and this record is dated 2026-08-30 -- one day and 33 commits, not eight days. Beside it, D6 (`:339`) quotes `0111` as saying "`/settings` is not the home and never was", a sentence `0111` does not contain.
  Seen: `git log -1 --date=short` for `40da2ac` (2026-08-29), `d290066` and `bc2d71c` (2026-08-30); `git rev-list --count 40da2ac..8de4439` -> 33; `grep -c -e 'is not the home and never was' docs/decisions/0111-*.md` -> 0, exit 1, where `0111:45` reads "`/settings` is retired and is not the home for this" and `:267` "Still retired and still not the home for this".
  Expected: "one day" and "the day before", and a paraphrase marked as one.
  How found: the three dates and the count; the grep of `0111`.
  Intake: none.
  Suggested disposition: record-only.

- [P16M12-10] S5 smell | docs/decisions/0123-p14r-a-the-widening-rule-the-model-roots-where-the-property-points.md:144@854667e | safety-critical: no
  Claim: D5 leaves "named and unowned" the merge-rule question -- should `unverifiable` supersede a correct agent `fail` (`0108` D2) -- and eight days and thirty-seven records later it is still owned by nothing.
  Seen: the words `unverifiable` and `supersede` co-occur in `PROGRESS.md` only in the `P14R-A` row's own text (`:400`) and in no candidate bullet and in no record `0124`-`0160` (one grep over the candidates section, one over the records, exit 1 each); `P16M8-07` sits beside it (a requirement with no claim is never posed), also a decision for the gate.
  Expected: an owner or a written closure -- a candidate bullet, or a `P16-M` gate question, since `0108` D2 is a frozen merge rule.
  How found: read; the grep over the board and the later records.
  Intake: none.
  Suggested disposition: candidate (fold with `P16M8-07`).

- [P16M12-11] S5 smell | docs/decisions/0126-p15r-f-timer-arms-masked-reads-may-start-and-no-mid-pulse-retrigger.md:264@854667e | safety-critical: no
  Claim: the record hands `P15R-M`'s engine sweep the question whether the translator can emit a circular `DEFINE` (a trigger reading its own instance's `Q`), and `P15R-M`'s brief and evidence carry no answer.
  Seen: `grep -c -E 'circular|own instance|self-referen' docs/verification/evidence/v2-p15r-m-corpus-sweep.txt docs/plans/v2/P15R-M.md` -> 0 and 0, exit 1; `P15R-M` took no record; `P16M8-02`'s probe D and `P16M8-11`'s probe G did not pose the self-read either.
  Expected: one probe (`ton(IN := NOT ton.Q)` through `translate_pou` and the engine) with its answer written where `0126` said it would be.
  How found: read; the grep.
  Intake: none.
  Suggested disposition: candidate (one probe; `P16-M8`'s surface).

- [P16M12-12] S5 smell | docs/decisions/0126-p15r-f-timer-arms-masked-reads-may-start-and-no-mid-pulse-retrigger.md:230@854667e | safety-critical: no
  Claim: `P16M8-13` says `TP_clk` "resolves a corner `0126` and the pin leave unstated" -- a rise on the expiry call starting a new pulse; D5 states it: "a mid-pulse fall followed by a rise on the first scan after the pulse ends (`et = PT`) starts a new pulse, which is what the real TP does". What the record lacks is the authority -- no Beckhoff `TP` body or InfoSys page is cited for the sentence.
  Seen: `0126:230-232`; `smv.py:4143` `rise & et >= PT : 1;` is that sentence as code; `P16M8-13`'s reference A is the record's reading and its reference B is the one the record rules out in words.
  Expected: `P16M8-13`'s "expected" narrowed to the authority alone; the convention is on record.
  How found: read of D5 against `P16M8-13`.
  Intake: none (`P16M8-13`, answered).
  Suggested disposition: record-only.

**Coverage.** Read whole, in number order: `0121` (146), `0122` (340), `0123` (214),
`0124` (129), `0125` (178), `0126` (278), `0127` (287), `0128` (328), `0129` (218), `0130`
(390), `0131` (443), `0132` (573), `0133` (487), `0134` (339), `0135` (223), `0136` (498),
`0137` (687), `0138` (627), `0139` (585) -- 6,970 lines, F1, against the `P15-K` precedent
F2; `review-p15/FINDINGS.md:1-214` (the header, the status table, the disposition table at
`:61-205`, the known-items intake) and the P15B-03, P15B-11, P15F-07, P15F-08, P15K-01 and
P15E-07 entries by awk; `INTAKE.md` whole (399); this ledger's eleven sections whole, the
`P16-M8`, `M9` and `M10` "met in code" checklists read against the fix-now table;
`PROGRESS.md`'s Phase 14R, 15, 15R and 16 rows (`:398-483`), its header (`:3-12`), the
obligation bullets naming the tags, `dist/`, `566/96`, the `0085` measurements and the
producer count, and the candidate bullets citing a P15 id or one of the promised subjects;
`MILESTONE_2_MASTER_OUTLINE.md:45-112`. Every tree-checkable claim was re-derived by a
command whose output the evidence carries (section 2, one banner per record; section 3
the checklist); the record lines above label what stayed machine-local -- CI run ids the
records name were re-read through `gh run view` and matched on conclusion, head SHA, time
and job count, and are labelled derived rather than local for that reason. Targeted reads
outside the read set, each named for what needed it: the blobs of `smv.py`, `engine.py`,
`test_smv_translation.py`, `test_twincat_unwrap.py`, `fb_pump.json`, `PROGRESS.md`,
`test_contracts.py`, `test_envelope_freeze.py`, `test_ui_generate.py`, `test_sitl_*.py`,
`routes/sitl.py`, `interlock.py`, `contracts/openapi.json` and the four dependency files at
the base commits the records name (`56147ff`, `33b11ce`, `093697e`, `26a59fb`, `c0b26a7`,
`1a7822c`, `e2c837d`, `40da2ac`, `d290066`, `8de4439`, `49607dc`, `b1544f1`, `ed98e48`,
`2d6321a`, `69649d2`, `3bf3296`, `8dd9fb9`, `6f6b503`, `68fb824`, `65323e1`, `05ab911`,
`163522b`, `8401988`), each for one claim; the live tree by grep at
`engine.py`, `formalize.py`, `twincat_unwrap.py`, `serializer_twincat.py`, `line_map.py`,
`generate.py`, `sources.py`, `budget.py`, `verify.py`, `main.py`, `version.py`,
`config_store.py`, `interlock.py`, `ads_client.py`, `ams.py`, `preflight.py`, `deploy.py`,
`staging.py`, `run.py`, `routes/config.py`, `routes/sitl.py`, `routes/jobs.py`,
`executor.py`, `st_parser.py`, `apply.py`, `app.js`, the simulator's five modules, eleven
test modules, the three schema files `0127` touched, `CHANGELOG.md`'s head, `ROADMAP.md`'s
two release rows, `CLAUDE.md:221-225`, `PENDING_CI_RECORDS.md`'s entries by heading,
`BLUEPRINT_V2_4.md:146` and V2.5's D7 row, `CONTEXT.md:22`, `ci.yml`, `.gitattributes` by
`git ls-files --eol`, the P15, P15R, P14R-A and P16 briefs' front matter and `write_set`
blocks, `0110` D6, `0111:45,267`, `0114`, `0028:178`, `0116:267`, `0158` and `0159` by
grep; `eval/` by a JSON walk for the transcript count; `testdata/` by `find` and `grep`.
Not read: any record before `0121` or after `0139` beyond the greps above; the product
modules beyond the lines each claim needed; the evidence files of the 15R and P16 rows
beyond `v2-p16a-envelope-record.txt:1072-1079`, `v2-p15r-d-transport-and-delivery.txt:455-480`
and `v2-p15r-m-corpus-sweep.txt` by grep. One probe touched the product: the rendered
generate prompt counted through `default_token_counter` (no provider, no store). The
brief's budget assumed a 200k session; this session ran whole on a larger context and read
everything the read set names, so no remainder is owed. Nothing was fixed.

## P16-M13 — records vs reality, 0140–0159

Base `854667e` for every record and code cite below: HEAD at open was `2cb92e6` (origin one
behind by the held P16-M12 verdict, RC-4), the brief names `854667e`, and no record
`0140`-`0159` differs between the two (`git diff --name-only 854667e HEAD -- docs/decisions/014*
docs/decisions/015*` is empty); the two ledger documents, `PENDING_CI_RECORDS.md` and
`PROGRESS.md` moved with the twelve review closes since and are cited at `2cb92e6`. Session model
`claude-fable-5-1`, solo, no helpers -- the prompt read "in solo", the prompt-forbids form, so the
question was not put and the put-and-declined run stays at 70 (`0158`'s derivation, re-derived
below session by session). No model call, no provider process, no engine, no pytest beyond
preflight's own: two scratchpad scripts, `rederive_m13.py` (every tree-checkable claim in the
twenty records, one banner per record, every command under `bash -o pipefail` with its exit code,
one `-e` per grep or one alternation, never `-i` with two patterns, blobs read through `git show`
at the commit each record names) and `ciledger_m13.py` (the CI ledger split at its headers, every
entry checked for a run id and a head SHA, every Phase 16 entry re-read through `gh run view`),
both re-run by the evidence assembler so the pasted output is the evidence file's own run.
Nothing under the repository was written. Read whole, in number order (`0160` D8): the twenty
records (7,738 lines); `INTAKE.md` whole (399); this ledger's twelve sections whole;
`CHANGELOG.md:1-120`; `PENDING_CI_RECORDS.md` by structure, its Phase 16 entries at their fields
and the newest entry whole; `PROGRESS.md`'s Phase 16 rows and its obligation and candidate bullets
by grep; `MILESTONE_2_MASTER_OUTLINE.md:45-112`.

**Every as-applied claim in `0141`, `0143`, `0145`, `0148`, `0153`, `0154`, `0157` and `0159`
lands in the tree, every RC-4 verdict a record names sits in the CI ledger as a CLEARED entry
whose run id and head SHA GitHub confirms, and every hand-off row in `INTAKE.md` Part 2 quotes
its source record correctly.** The twenty are ten gates, six as-applieds and four unblockings,
and the chain of numbers they pass forward reproduces from the blobs at every step: the
`ERROR_HELP` census 74 -> 84 (`222257d`) -> 93 (`9ae510c`) -> 113 (`03ee0c3`), unmoved since; the
job registry 7 -> 8 -> 9 -> 10 with the three census copies moved each time; the prompts 5 -> 6
-> 7; the envelope 32/41 -> 34/43 -> 37/47 paths and schemas, `API_VERSION` `1.0.0` throughout;
the page 4,765 -> 5,575 -> 6,267 -> 7,307 lines of `app.js` across the three page rows, five ->
nine journey descriptors, six sections; the producers 6 -> 7 -> 8; `store.py` 1,633 -> 1,693 with
the batch width 495 measured and shared. No gate answer was lost across the two row splits: `0146`
D4 was re-put and `0152` D1 carried `0149` D6's substance to `P16-I4` with its three obligations
named, and `0155` answered the two questions `0152` and `0153` reserved for it. What did turn up
is smaller and older than a fix: three records contradict themselves inside their own text
(`-01`, `-03`, `-05`); two count the same thing wrongly (`-02`, `-04`); one names a pushed commit
among its unpushed four (`-18`), one quotes a post-edit number in a pre-edit census (`-12`) and
one quotes a code comment as a decision record's words (`-19`, the `0130`-quotes-`0111` shape);
the pre-confirmed ordinal collision at `0157` is real and the chain settles it (`-06`); two
records describe a page gate whose premise the code lens falsified and a store label whose
meaning moved without the record naming it (`-07`, `-08`, the record halves of `P16M7-01` and
`P16M9-03`); two obligations were dropped by their named successor or handed to "every block"
with no home (`-09`, `-10`); a promised candidate never reached the board and a closed one is
still listed (`-16`, `-11`); a third `DEF-65` occurrence is on record and off the register
(`-17`); one gate record says the brief names a file by filename and the brief does not (`-14`);
and the changelog's head is empty while its `[3.0.0]` entry carries a sentence `0129` retired
(`-13`, `-15`). **What did NOT turn up**, stated so the gate can read the absence: no as-applied
record claims a landing the tree contradicts; no standing obligation was closed by assertion --
every "left standing, untouched" chain (`0149` SO-1/SO-2, `0150` SO-3/SO-4, `0152` SO-3, `0153`
SO-2/SO-3, `0155` SO-2) reaches `INTAKE.md` Part 2 with the owning block named, and every one
discharged is closed where it lives (`0143` SO1/SO4/SO5 at `0144` D4/D11, `0146` SO1 at `0151`,
`0147` SO1 at `0148`, `0152` SO1 at `0155`, `0153` SO1 at `0155` D2, `0158` SO1-SO3 at `0159`);
no decision reversed silently -- `0157` D1 supersedes `0156` D2's method and says so, `0152` D1
narrows `0149` D6 and says so, `0148` and `0153` each move a `forbidden` entry under a numbered
decision; the six register entries this range wrote (`DEF-61` closed, `DEF-62` closed, `DEF-66`
owned then closed, `DEF-67` open and handed to `P16-M`, `DEF-68` resolved, `DEF-69` open and
handed to `P16-M`) each read as their record says; `DEF-64` is open and unowned as the intake
says; the Fable/Opus routing deviation is named in every header that took it; the CI ledger holds
118 entries, 0 `OPEN`, 118 `CLEARED` (11 superseded), zero placeholder tokens, every entry but the
labelled transport-failed `P13-E push 1` carrying a run id and a head SHA, and all 26 Phase 16
entries match GitHub on conclusion and head SHA.

### Record by record, `0140`-`0159`

Each line: the record's base, then TRUE for every tree-checkable claim re-derived (the command
and its output are in evidence section 2 under the record's banner), FALSE with both cites where
the tree disagrees, and machine-local for what no command can reproduce.

- **`0140`** (2026-09-02, `61a5724`, P16-F's held supersession; `b318666` carries the record and
  the brief, `bc390f0` the RC-1 correction). TRUE: HEAD two ahead of `9c483ae` at `61a5724`
  (`83b9810`, `61a5724`); the row `L2` at `61a5724` and `L1` from `b318666`; `0128`'s row text
  "exclude or warn on mismatch" (1 match); `DEF-61`'s owner line and fix-direction sentence as
  quoted; `content_hash` nowhere under `backend/app/context` at `61a5724` (0 files) and present
  today (the defect closed); the guard at `sources.py:107` then and `:144` now; three `FROM files`
  readers then, four now; the census pin `74`; the marker's comment at `sources.py:50-53` and the
  last-marker pin; `changed_files`'s one production caller `incremental.py:104`; the `/source`
  candidate absent at `61a5724` and present from `b318666` ("named at `0140`"); the `P16-E` brief
  cites `0140` D5 (front matter) and `0140`/`0141` both hand the refuse-or-proceed question in the
  words `0142` quotes. Machine-local: the 19-agent review, the ten byte shapes, "the last green
  run collected 2069 tests" (a CI log not re-fetched). SO1-SO5 discharged at `0141`, `0142` D2 and
  the P16-R1 close (ledger `P16-R1 push 1`, run `33699288360` `success` on `ff6c0b3`); SO6 the
  brief's own section.
- **`0141`** (2026-09-02, `bc390f0`; the fix `e1c8682`, the record `9bcb850`). TRUE: `store.py`
  `+32 -0` in the fix with zero removed lines; five `file_index_state` tests including the
  one-`SELECT` source pin, the method beside `line_map_for`; `_read_source`, `content_hash_bytes`
  imported, no `hashlib`, no `read_text`, exactly one `read_bytes(`; `STALE_NOTE_PREFIX`,
  `STALE_REMEDY`, `stale_note`, `CodeChunks` with `chunks`/`unreadable`/`stale`/`notes`;
  `ContextBundle`'s docstring naming `sources.stale_note`; `isNote`, one `excluded.length` read
  and no `stale` in `contextPreviewMessage`; `body.count("+ trailer") == 3` at
  `test_ui_generate.py:1187`; 17 staleness tests then and now (5 + 17 + 1 = the 23 the register
  states); the register's deviation sentence and "Closed at `P16-R1`, fix at `e1c8682`"; the three
  write-set files `i/lf`; 24 brief facts; ten `CAUGHT` lines in the evidence; `DEF-66` `open,
  unowned` at `9bcb850`. FALSE: the header's four unpushed commits (`-18`). Machine-local: the CR
  counts (the checkout's), the 426/8 token arithmetic (in the evidence).
- **`0142`** (2026-09-02; measured at `318bcb0`, committed `c35c928` on 09-03, cited `75123c4`).
  TRUE: HEAD one ahead at `318bcb0`; 28 brief facts; `ERR_SITL_CASES_*` ten codes at `222257d`
  in the order D6 lists; registrations 7 -> 8; prompts 5 -> 6 with `sitl_cases.md`; the renamed
  registration test with `len(names) == 8` at `222257d` (10 today, moved again by `P16-G` and
  `P16-H`); `test_the_prompt_version_census_is_one_one_two_one_one_one`; `six_agent_prompts` and
  "Six templates live here"; `selected_code_ids`, `_unstorable`, `case_id`, `SITL_CASES_SOURCE_PREFIX`,
  `SitlCaseSet`, `generate_cases` in `cases.py`; `response_model_exclude_unset=True` on two routes
  at `222257d` (three today, `P16-H`'s result address); paths 32 -> 34 and schemas 41 -> 43 from
  the blobs, `/sitl` verbs `{get, post}`; `require_simulation_target(` 3 + 2 at both ends; the
  type-check candidate present from `c35c928` after the `DEF-66` bullet; the `P16-I` row's
  dependency `P16-G,P16-F,P16-E`; the `P16-I` brief cites `0142` D3 and the `P16-G` brief D7;
  `0130:384-386` holds the `case_ids` sentence where D7 and *Not decided* place it; "the fifth
  time this release" is right by the path-count sequence (`-02`); `0143`'s `2178 passed` in the
  evidence. FALSE: three sentences say the census reads 83 (`-01`). Not decided: the deleted-or-
  moved file limitation, named and never carried to the candidates (0 bullets) nor to `0158`/
  `0159`, which opened the boundary next -- logged with `-09` as the same shape.
- **`0143`** (2026-09-03, `75123c4`; the fix `222257d`). TRUE: the four CRLF files by line count
  at `75123c4` (561, 19, 2,769) and the fourth at 2,174 (`-12`); `code_identifiers` defined in
  exactly one module and imported by `cases.py`; the `seen >= 10` hygiene pin; the task's refusal
  order APPROVED_EXISTS, NO_APPROVED_REQUIREMENTS, NOT_CONFIGURED, BUDGET_TOO_SMALL, STALE_INDEX,
  NO_CODE then the two post-call codes, read off `sitl_cases_generate_task` at `222257d`;
  `stored_form` with `exclude_unset=True` and its round-trip test; two fixed-key files at
  `222257d` by the `FILENAME: Final` pattern (the record's "fifth" counts the two config files and
  `sitl-config.json` declared otherwise); the D4 table on every row from the blobs (`openapi.json`
  `+165 -0`, `ALL_SCHEMA_FILES` 28 -> 30, the pairs-tuple docstring `Fourteen pairs since P16-D`
  at `318bcb0` and `Fifteen pairs since P16-E` at `222257d`, beside the two older tuples' twelve
  and thirteen); eighteen `CAUGHT` lines; the pre-edit census
  name at `test_repair.py:1954` and the `+22 -3` diff; `promote(reply, *, source,
  requirements_digest, asked)`; the two `promote` tests; the wire-visible `NOTE` in both modules;
  the route test module redirecting `AUTOMATIONAI_PROJECTS_DIR` twice and the unit module the
  data dir. Machine-local: 252 passed, the three review agents. SO1 and SO4 discharged at `0144`
  D4; SO2 at `0146` D1/`0152`; SO5 at `0144` D11; SO3 dropped (`-09`).
- **`0144`** (2026-09-03, `03fc40a`; `de010a9` the record and brief, `0493fd3` the RC-1
  correction). TRUE: `SITL_RUN_TASK_NAME` at `routes/sitl.py:125`, the "carried inline rather than
  named by id" comment, `len(names) == 8` at `test_sitl_deploy.py:1316`, 8 registrations, census
  84, envelope 34/43 and `ALL_SCHEMA_FILES` 30 at both `03fc40a` and `9ae510c` (D8 row 9's "34 ->
  34, 43 -> 43"); `ERR_SITL_NO_EXECUTOR` at `:163` and `:649` at the base and retired from
  `backend/app` since (the two files carrying it today are `test_sitl_ads_client.py:1412` and
  `test_ui_generate.py:286,307`, prose); the nine `ERR_SITL_RUN_*` constants plus
  `ERR_SITL_RESULT_UNREADABLE` in `run.py` at `9ae510c` -- D8 row 10's ten (0 in the route
  module, which is where the grep first looked); `deploy_job_id: str | None = None` with `["string","null"]`
  and no `pattern` in the schema (`P16M5-05`'s fact); `claim_target`, `approved_or_refuse`,
  `digest_or_refuse`, the `MANIFEST.json` scan by `st_mtime`, `check_value` with the
  three-exception catch and `STRING_ENCODING`; `DIGEST_EXCLUDED_FIELDS` excluding `source`;
  `RUN_REF_PREFIX = "ref://sitl-run/"` and the two freeze values moved from
  `sitl/job-1234abcd/CASE-001.jsonl` to `ref://sitl-run/job-1234abcd/CASE-001`; the producer
  paragraph's `0144` decision 5 stamp; the `ERR_SITL_RESULT_NOT_READY` sentence rewritten (the
  old text absent today); `autonomy: attended`, `model: opus-5`, the nine test modules in the
  brief's `write_set`; `test_sitl_interlock.py:671`'s `== 3` and `test_sitl_cases.py:782`'s
  `len(fixed_keys) == 5` unchanged; `DEFAULT_MAX_CONCURRENT_READ_JOBS = 2` and
  `ERR_SITL_RUN_ALREADY_RUNNING` (3 sites in `run.py`); the `ERR_SITL_RESULT_NOT_READY` sentence
  "Nothing can run a simulation in this version of the tool" present at `03fc40a` as two
  concatenated string literals (`app.js:679-680`, invisible to a one-line grep) and absent today.
  FALSE: D12's quotation of `0138` decision 6 (`-19`). Machine-local: the 45- and 87-agent runs. Silent on re-execution (`P16M5-01`'s question): the words `reclaim`,
  `re-lease` and `MAX_ATTEMPTS` occur in neither `0144` nor `0145` (the two `attempt` hits are
  "fix attempts"), so the six refusals are written for one execution per approval and the record
  neither takes nor declines the crash-recovery decision -- the gate's to own, not a record
  defect to log twice. SO3 discharged (6 -> 7 stamped); SO4 dropped by `P16-R2` (`-09`); SO5
  discharged at `0145` SO4.
- **`0145`** (2026-09-03, `0493fd3`; the fix `9ae510c`). TRUE: 25 brief facts; ahead 3 over
  `99a2293` (`03fc40a`, `de010a9`, `0493fd3`); 20 files, +5,168/-202 in the fix; the three
  result models in `run.py:226-247` re-exported by the route; `_refuse_unreachable_or_stopped`
  beside `_refuse_unreachable`; `run_store.py`'s "seventh accumulating producer" docstring,
  `sitl-runs`, two `os.replace`; `ERR_SITL_RESULT_UNREADABLE` defined in `run.py:144`;
  `deploy_manifest_path` behind `_DEPLOY_ID = [A-Za-z0-9._-]+`; `MAX_WAIT_S = 60.0` as the
  wall-clock stop; `json_safe`; `PERMITTED_METHODS` frozen at three; `test_sitl_cases.py` in
  `write_set` and untouched; `test_sitl_cases_route.py` `+14 -3`; `openapi.json` `+2 -2` --
  the `400` description and the `404` description that gained `ERR_SITL_RESULT_UNREADABLE`
  (present in the served document today); the drill 32 `CAUGHT`, 0 `SURVIVED`; `2233 passed`;
  the review's `@model_serializer` reverted (the one `model_serializer` token in `routes/sitl.py`
  is prose); the two outside-repository files at the path D8 names with the digests and line
  count `INTAKE.md` states (`e9fe7078...`, 377 lines; `be733e71...`), Part 1 byte-identical to
  lines 1-16 and 47-377 of the dispositions file with one blank line at the seam. Machine-local:
  the 40-candidate sweep whose verify phase did not finish. SO1 discharged (the nineteen); SO2
  is `INTAKE` row `0145-SO2` in the record's own words; SO3 (a cancelled run stores no results)
  standing, no candidate; SO4 intact. D8's seventh row is `-17`.
- **`0146`** (2026-09-04, `0625459`; `89788fd`). TRUE: no `sitl` in `index.html`, `app.js`
  4,765 and `index.html` 1,640 at `0625459`, census 93; the row `P16-I`/`I2`/`I3` from `89788fd`;
  `P16-J` and `P16-M` re-pointed to `P16-I3` at `89788fd` (to `P16-I4` at `aa35d12`, `P16-M`
  re-shaped by `0160` since); the five-sections test at `:1050` renamed to
  `test_the_six_sections_are_what_the_page_serves_and_the_panes_are_inside_theirs` and the
  verification-settings docstring moved with it; `<section id="simulate">`; five -> nine
  descriptors; `DEF-66` `open, unowned` at `89788fd` and re-owned by `0151`; `test_jobs.py`
  `forbidden` in the `P16-I` brief; `value="851"` and `value="127.0.0.1"` in the markup; the
  push carrying `a9fccf3`, `0625459`, `89788fd` (ledger `P16-I gate push 1`, run `33882997288`).
  "The 59th" holds in the chain. Machine-local: the pane line counts. SO1 discharged at `0151`;
  SO2 at `0152` SO2 (no approve route: 0 hits); SO3 holds (six-sections name intact).
- **`0147`** (2026-09-04, `8b769b5`; `7b03daf`). TRUE: the unbounded slice
  `served[served.find('<section id="review">') :]` at `test_ui_apply.py:230` then, bounded at
  `:255` now; the row `blocked` at `7b03daf`; `index.html` 1,640 -> 1,974 and `app.js` 4,765 ->
  5,575 exactly as the commit that landed them (`4b20caf`); ten tests in the new module; census
  93; 0 `const`/`let`/arrows and no prefill literal in `app.js`; the confirmed-save test
  asserting the third list. Not reproduced: "301 `var` statements" -- `^\s*var ` counts 380 at
  `4b20caf` (the number `0151` reports for the same file) and `^var ` counts 80; the record
  states no method, so it is unverifiable rather than false. "The 60th" holds. SO1 discharged at `0148`; SO2
  carried and closed by `0148` SO1 (the `I2`/`I3`/`I4` briefs cite `0148` 7/4/3 times).
- **`0148`** (2026-09-04). TRUE: the bounded locator with `section_five.count("<section") == 1`;
  `test_the_apply_path_reads_no_typed_field_anywhere_on_the_page` over the four fetchers, placed
  after `test_a_refused_generate_click_destroys_nothing` with the "the pin above" reason in its
  docstring; `test_ui_apply.py` out of `forbidden` and in `write_set`, `E13` present, the record
  in `write_set`; `0112`'s "exactly one element wide" (1 match); ledger `P16-I push 1` run
  `33891095677` `success` on `ae7cd7e`; eleven drill lines in the evidence. "The 61st" holds.
- **`0149`** (2026-09-04, `0262a3e`; `c50e329`, amended `1bb8e81`). TRUE: no `UploadFile`,
  `multipart` or `csv` import under `backend/app` (0 files); `resolve_project_dir` at
  `project_walk.py:135`; "Containment already said yes" at `source.py:177`; `req_ids` with no
  `minItems` and no reader outside `cases.py`; `write_reviewed(` once at `routes/sitl.py:1027`;
  `MAX_WAIT_S` at `run.py:175`, `RunClock` at `:718`; `endpoint` at `config_store.py:101`; census
  93, six prompt ids, nine registrations; the four caps, `SAMPLE_ROWS = 5`, `REPLAY_SOURCE_PREFIX`,
  `_resolve_time_axis`, `code_identifiers`/`code_shown` imported from `formalize`; the twenty
  codes today (`0150` D4's amendment); paths 34 -> 37, schemas 43 -> 47, four operations, one
  more `with_400`; the seventh prompt carrying all three declaration markers;
  `backend/app/graph/` and `interlock.py` `forbidden` in the brief; `write_draft`'s callers one
  per store (`extract.py`, `routes/requirements.py`, `routes/sitl.py:667`); the `P16-I3` row
  widened with the replay panel at `c50e329`; `P16-A.md:352` as quoted; `BLUEPRINT_V2_5.md:154`
  is the 9.3 SITL line and the resampling phrase is `V2_4.md:143`/`:291`'s, as the record
  attributes; ten of ten registrations `READ` but ingest; the first push's message carrying the
  wrong "62nd" and `1bb8e81` correcting it. FALSE: "the fourth time this release" (`-02`). D4's
  "SO-1 carries it" (`-16`). SO-1 is `INTAKE` row `0149-SO1` (owner `P16-M3`); SO-2 is `P16-L`'s
  and is in `-15`.
- **`0150`** (2026-09-04, `3ea8a76`; `29bbb45`). TRUE: `result_ref: str | None` on `JobModel`,
  the `TaskHandler` comment and alias at `executor.py:314-315`, `result_ref=result` at `:697-703`;
  the absence grep over `0149` (0 hits, exit 1); `replay_store.py` with `sitl-replay`,
  `REPLAY_REF_PREFIX`, `result_ref`, `os.replace` and the fixed-key `replay-config.json` beside
  it; the producer stamp "by `0150` decision 1"; the brief `write_set` 15 -> 21 (`29bbb45`) -> 25
  (today), `forbidden` 64 -> 61, the `## HALT` section from `06076f0`; the three registry
  censuses `len(names) == 9` at `3ea8a76` and 10 today; `test_repair.py:1954`'s census (the
  record's `:1990`, line drift); `test_the_product_now_has_six_agent_prompts` still named six and
  asserting seven with two `0150` flags (`P16M11`'s prompt-name entries); twenty `ERR_REPLAY_*`
  codes; the two `0150` D5 pins by name and `replay.py` citing `0150` at `:3`, `:15`, `:54`; nine
  test modules carrying a `0150` flag (the intake's nine). FALSE: D3's "No test censuses the
  job registry" retained (`-03`). SO-3 and SO-4 are `INTAKE` rows; the P16-H evidence header
  carries no `Helpers` line where every other Phase 16 evidence file does (the 62nd is recorded
  in `0150` alone).
- **`0151`** (2026-09-04, `78d616a`; `6144a0a`, corrected `312095b`). TRUE: `app.js` 5,681,
  `index.html` 1,974, `test_ui_sitl.py` 615; no `/cancel` under `backend/app/ui` (0 files, run
  with `MSYS_NO_PATHCONV=1` -- the plain `git grep` returns the same zero for the wrong reason);
  five descriptors, six sections, census 113 at `:377`; the two pins at `test_ui_sitl.py:535` and
  `test_ui_generate.py:1907` as quoted; `routes/jobs.py:137`; `request_cancel` called by the route
  with `except InvalidTransition` before `except ExecutorError`; `P15B-08` at
  `review-p15/FINDINGS.md:561` and named in `DEF-66`'s register entry; three `onProgress` hooks
  today; the journeys test renamed to nine, `len(error_ids) == 9`, `len(declared_tracks) ==
  len(descriptors)`; the "other four journeys" candidate amended by `0152` D4; `F9` in the brief
  with the probe's numbers; ledger `P16-I2 push 1` run `33918000633` on `0d31194`; the P16-I2
  evidence header "NONE ... the 64th". "The 63rd" holds and the record's own correction is the
  precedent this block's chain follows. SO1 discharged (the register); SO2 discharged (the
  register names `P15B-08`) but the candidates bullet was not touched (`-11`); SO3 holds.
- **`0152`** (2026-09-04, `80cb247`; `aa35d12`). TRUE: `app.js` 6,267, `index.html` 2,080 (the
  same at `0d31194`, P16-I2's close); the seven route decorators at the lines cited and
  `config.py:446`/`:458`; `replay.py:1067` `id=case_id(1)`, `case_store.py:152`, `run.py:314`,
  `:1084`, `:1012`, `replay.py:615` `how: str`, `routes/sitl.py:1133`, `if residual:` inside
  `:1270-1280`, `match_columns` at `:671`, no folder-listing call under the routes; census 113;
  `P16-I4` created and `P16-J`/`P16-M` re-pointed at `aa35d12`; `DEF-67` registered with the four
  cites, owned by nobody, handed to `P16-M`; `len(lists) == 3`, `len(rules) == 3`, the storage
  census `== 4`; `0149` D6's heading and hand-off wording as quoted (the second wrapped);
  `sitl-replay-path`/`-time-unit`/`-window-start` in the markup; "wait for it or cancel it" in
  `run.py`. FALSE as a claim about the machine: Context item 2's "the only mechanism that can
  produce `how: confirmed`" (`-07`). "The 65th" holds. SO1-SO5 discharged or standing as the
  intake records; SO2's approve route absent (0 hits).
- **`0153`** (2026-09-04; `1e96441`). TRUE: 17 brief facts; `write_set` 8 -> 10 and `forbidden`
  68 -> 67 (then `0154`'s 13 and 65); `E16`/`E17`; the two old test names at
  `test_ui_sitl_deploy.py:367` and `:567` at `80cb247` and absent today;
  `AUTHORISED_CANCEL_CONTROLS` naming `0043`, `0151`, `0152` (and `0155` since) with the page-wide
  test at `test_ui_sitl_cases.py:870`; the CSS literal `#sitl-confirm[hidden], #sitl-deploy-cancel[hidden]
  { display: none; }` intact at `index.html:1113` and `#sitl-run-cancel[hidden]` on its own rule
  at `:1174`, the deploy test's substring pin intact; `RUN_JOB` declaring `onProgress`, `CASES_JOB`
  not, `test_the_run_cancel_is_retired_the_moment_the_job_stops`; `test_ui_sitl_deploy.py`
  `forbidden` again in the `P16-I4` brief. "The 66th" holds and the evidence header agrees.
  SO1 answered at `0155` D2; SO2 and SO3 are `INTAKE` rows.
- **`0154`** (2026-09-04; the same commit `1e96441`). TRUE: `+43 -3` in one C# file, one
  `Assert.Contains(accepted, new[] { "cancelled", "running", "queued" })` and the row polled to a
  terminal state; `write_set` 13, `forbidden` 65, `E18`; `DEF-68` registered and `RESOLVED` with
  the 3-in-5 measurement and `070aba1` named; the last change to `routes/jobs.py` before
  `1e96441` is `070aba1`; 68 `[Fact]`/`[Theory]` attributes today (the 86 cases `P16M11` listed
  from them). FALSE: "the 67th" -- `0155` D5 corrected it in daylight, not re-logged. SO1 and
  SO3 are `INTAKE` rows (`P16M11-18` wrote the sentence); SO2 has no home (`-10`).
- **`0155`** (2026-09-04, `646d6fd`; `042a641`, amended `602e142`). TRUE: `app.js` 7,307,
  `index.html` 2,380, eight descriptors; `/config/replay` absent from `app.js` then (three config
  addresses) and present now; `_resolve_time_axis` at `:559`; five `ctx.checkpoint()` in the
  replay task; the two refusal sentences (the GAP one is `ERROR_HELP`'s at `app.js:992`, the
  STEPS one `replay.py:1045`'s -- the record attributes both to `build_replay_case`); nine
  `innerHTML` lines all comments; the 22-name tuple at `:1451` without `appendSitlChanges`;
  `REPLAY_SOURCE_PREFIX`; the five `saveSitlCases` machinery functions; `sitl-replay-time-unit`,
  `-window-start`, `-window-end` in the markup and `deadband` nowhere in `app.js` (one help
  sentence in the markup); four authorised cancel controls, the fourth naming `0155`;
  `sorted(with_hook) == ["DEPLOY_JOB", "REPLAY_JOB", "RUN_JOB"]`; `len(descriptors) == 9`;
  `sitl-replay` in the exclusion at `test_ui_sitl.py:582` and `sitl-roots-*` ids in the panel
  set (18 in the markup, 22 `sitl-replay-*`); the `P16-I4` brief's three named-test modules; the
  P16-I4 evidence header "68th". D5's chain matches this block's. SO1 the brief's; SO2 is `INTAKE`
  row `0155-SO2` (discharged at `P16M7-09`, wrong file named); SO4 followed here.
- **`0156`** (2026-09-04, measured at `c97c323`; `94e90ac`). TRUE: four dependencies `done` at
  `c97c323`; no "4.0.0's accept-when" before it; `deploy.py:405` and `classify` at `:228`; zero
  CSVs under `testdata`/`eval` then and the two `plantline-fill-fault*.csv` at `064984f`;
  `write_csv` at `test_sitl_replay.py:101`; `ams.py:7`'s docstring hit and zero import-shaped
  hits; `STRUCTURED_MAX_ATTEMPTS = 3` and the five call sites at the lines cited; 33 distinct
  codes under `backend/app/sitl/`; 37 paths, 47 schemas, 47 schema files, census 113; the P16-J
  brief conferring `OBSERVED:` (4 mentions); "the 69th" derived from the P16-I4 evidence's "68th"
  at line 15. FALSE: "eleven-record hand-off chain" (`-04`); "Extended a sixth time" beside "No
  ordinal is minted" (`-05`); "The brief enumerates that dump by filename" (`-14`). SO-1 and SO-2
  are `P16-K`'s and any later page driver's; SO-3's `0110` obligation reads on the board as the
  per-rule form the record describes (four rows named, no fifth minted).
- **`0157`** (2026-09-05; `9c85a6d`). TRUE: no product path changed by `P16-J` (`12c8a63..1c11ad8`
  touches the register, the board, the record, the ledger, the evidence and two CSV fixtures);
  `_refuse_unreachable` at `routes/sitl.py:671` with the "a staged deploy ACCEPTS a runtime that is
  stopped or not yet activated" docstring (wrapped); `classify` at `deploy.py:228`; "Every bare
  name the Structured Text mentions" is `code_identifiers`'s docstring at `formalize.py:196`, as
  the register attributes it; `identifiers_for` at `replay.py:1093`; `staging.py`'s "variables are
  named `<POU Name>...`"; `DEF-69` registered with the three job ids, `CASE-111`/`CASE-112`,
  owner `P16-M`; `job-028b59d7` in the evidence; line 1140 "KNOWN DEFECTS MET DURING THE DRILL:
  NONE." (the intake's quote is case-normalised). FALSE: "The 70th" (`-06`). Machine-local: the
  five observations' elapsed times (in the evidence). SO1 is `INTAKE` row `DEF-69`; SO2 and SO3
  stand for `P16-L` and `P16-K`.
- **`0158`** (2026-09-05, `1c11ad8`; `b3e5940`). TRUE: `subgraph` at `store.py:1317`, the seed
  initialisation at `:1340`, the four helpers at `:1179`/`:1201`/`:1228`/`:1243`, `MAX_QUERY_LIMIT
  = 5000` at `:74` and `MAX_SUBGRAPH_NODES = 2000` at `:76`, `store.py` 1,633 lines; `CLAUDE.md`'s
  stale 1601 then and 1693 now; `DEF-62`'s stale `store.py:1276` then and `:1401` with "closed at
  `P16-R2`" now; `sqlite_version 3.50.4` and `SQLITE_LIMIT_VARIABLE_NUMBER 32766` on this venv
  today; the four callers at the lines cited plus `requirements.py:503`'s comment;
  `test_subgraph_ignores_nonexistent_seeds` at `test_store.py:895` and the frozen-shape pin at
  `test_contracts.py:287`; the row `spec:-`, `proof:-`, naming `0158` at `b3e5940`; the brief
  authored on Fable (`fba2a18`) with `model: opus-5` for the executor; the gate push carrying
  `1c11ad8`. "The 70th" derived and the `0157` collision reported. D2's "honestly labelled"
  sentence is `-08`. SO1-SO3 discharged at `fba2a18` and `0159`.
- **`0159`** (2026-09-05, `103cde5`; the fix `2ef086d`, the record `80069b0`). TRUE: 23 brief
  facts; `store.py` 1,633 -> 1,693, `sources.py` 588 -> 643, `test_store.py` 1,062 -> 1,347,
  `test_context_pool_batches.py` 347, all four `i/lf w/lf`; the cap at `store.py:1400-1401` as
  quoted; `_IN_LIST_BATCH_SIZE = 495` at `:98` under the harness output (`FLOOR 2N+7+1<=999`,
  `UNIFY yes`), `_batches`, no `chunk_size = 500`; `_edges_among` at `sources.py:263` with
  `MAX_SUBGRAPH_NODES // 2` and the `set[tuple[str, str, str]]` key; the three named store tests,
  four `seedcap`, four `varlimit`, seven pool tests including the added pairwise one; `EdgeKind`
  seven members; eleven `CAUGHT` lines; `2374 passed, 1 skipped`;
  `test_walk_writes_cross_file_edges` in `test_ingest_route.py`; `P16-R2 push 2` run `33979259828`
  `success` on `b13924a` (the proof-pointer push the row's own text explains). Not put, stays
  at 70: consistent with the chain. Nothing opened; `0158`'s six decisions discharged.

### The intake's provenance, Part 2 row by row

Each row's `Source` was read at the record line it names and its `Item` compared with the
record's words. `C1-C40`: `0145` SO1's discharge is the dispositions file `INTAKE` Part 1 copies,
byte-identical to lines 1-16 and 47-377 of the file at the path `0145` D8 names, both digests and
the 377-line count as stated (one blank line at the seam between the two ranges is the join, not
a difference). `DEF-67`: `0152` D7's four facts and "owned by nobody, handed to `P16-M`" are the
register's words. `DEF-69`: `0157` D2's bare-versus-qualified mechanism and "check_names refuses on
the happy path" as the record says. `DEF-64`: `open, unowned` on the register. `0149-SO1`: the
record's SO-1 names decisions 2 and 4 and "a finding either way is a candidate row". `0150-SO3` and
`0150-SO4`: the record's SO-3 and SO-4 in those words, and nine test modules carry a `0150` flag
today. `0151-D2`: `P15B-08` closes with `DEF-66` and the register entry names it. `0153-SO2` and
`0153-SO3`: the two sentences the row quotes are `0153`'s SO2 and SO3; `0155` Context 3 and 4 are
the "(b)" the row cites. `0154-SO1`: "The 86 tests in `AutomationAI.Tests`" and the intake's own
"attribute count at `854667e` is 68" both hold (68 attributes today). `0154-SO3`: the sentence and
its "promote it into `CLAUDE.md`'s *Before any push*" (`CLAUDE.md` still carries no
forbidden-beats-write_set sentence). `0155-a`, `0155-c`, `0155-SO2`: Context 9, decision 1 and
SO-2 in the record's words. `0156-ctx`: the token-versus-import sentence at `0156:392`.
`0145-SO2`: the four sites `case_store.py:33`, `:246`, `deploy.py:17`, `interlock.py:39`.
`0158-oos`: the `sources.py:293` sentence under *Not decided here*. `P16-J-drill`: line 1140
reads "KNOWN DEFECTS MET DURING THE DRILL: NONE." -- the row's italicised quote is the same
sentence in lower case. No row misstates its source.

### The solo-run ordinal chain, session by session

Derived from every `Helpers` line in `0140`-`0159` and every `Helpers` header in the Phase 16
evidence files, counting sessions that put the question and were declined (`0155` D5's rule).
`0140` (yes, read-only review), `0141` (not put), `0142` (yes), `0143` (alone plus checks),
`0144` (yes), `0145` (alone plus checks) do not advance: 57 anchored on `0097` through
2026-09-03. The `P16-G` SO1 disposition session, 2026-09-04, put and declined: 58 (`INTAKE.md`
Part 1's header). `0146` 59; the `P16-I` execution halt (`0147`) 60; `0148` 61 (the resuming
session put it again); `0149` not put ("no helpers" in the prompt) stays 61, corrected by
`1bb8e81`; `0150` 62 (the P16-H execution session, whose evidence header carries no `Helpers`
line); `0151` 63, corrected by `312095b`; `P16-I2`'s execution 64 (`v2-p16i2-deploy-control.txt:14`);
`0152` 65; `P16-I3`'s execution 66 (`0153`; `v2-p16i3-cases-and-results.txt:14` agrees; `0154`
is the same session and its 67 is the overcount `0155` D5 corrected); `0155` 67; `P16-I4`'s
execution 68 (`v2-p16i4-replay-import-panel.txt:15`); `0156` 69; the `P16-J` execution inherited
the gate's answer -- its row reads "not re-put ... the helper question among them" -- so `0157`'s
and `v2-p16j-acceptance-drill.txt:14`'s "70th" is the collision `0158` reports (`-06`); `0158` 70
(put, in the first slot); the `P16-R2` brief session prompt-settled and `0159` not put ("solo no
helpers") stay at 70; `0160` states 70. **The chain agrees with `0158` at every step, and 70 is
where it stands.**

### CHANGELOG.md, lines 1-120

`[Unreleased]` at `:7` is empty (0 lines before `[3.0.0]` at `:9`), as the brief's F2 states.
The `[3.0.0]` entry's claims that `P15-L` checked, re-read for drift since: `API_VERSION`
`1.0.0` in `version.py:8` and `openapi.json` (`:62`, holds); 28 paths and 33 schemas (`:67`,
the census at `49607dc` -- history, holds as dated); `P5-B` stays `cut` (`:70`, holds); `P14R-A`
owns the fix (`:57`, that row is `done` at `0123`, history); 48 register entries (`:100`, 57
today, history); the `v3.0.0` tag "is local ... its push is a standing obligation" (`:71-72`,
FALSE since `0129` pushed both tags -- `-13`). What the range's records say 4.0.0 must declare
is written as `-15`, for `P16-L`, never into `CHANGELOG.md`.

### PENDING_CI_RECORDS.md, structurally

3,622 lines (3,306 at the brief's base, the twelve review closes since); one `## Entries`
heading; 118 `### ` entry headers, 0 `OPEN`, 118 `CLEARED` of which 11 `(superseded)`; zero
`<TBD>` or `XXXXXXX` tokens (exit 1, the passing form); 20 lines carry the RC-3 wording "not yet
assigned", every one inside a closed entry describing how it was opened. 104 entries carry `-
Run id: <digits>` and `- headSha: <hex>` in the closer's form; 14 carry the same two facts in a
hand-written form (bold, or run id and SHA on one line) -- W5-E, P0-A, P0-P, the three
`(green)` verdict pushes of `0129`/`0132`/`0134`, and the seven hand-closed gate pushes of Phase
16 -- and one, `P13-E push 1 (superseded)`, carries neither because no commit reached GitHub,
which the entry says in terms. All 26 Phase 16 entries from `P16-A push 1` to `P16-R2 push 2`
were re-read through `gh run view`: 26 of 26 match on conclusion (two `failure` where the header
says failed, 24 `success`) and on head SHA. Every RC-4 verdict a record in this range names
(`83b9810`, `61a5724`, `318bcb0`, `03fc40a`, `a9fccf3`, `8b769b5`, `0262a3e`, `3ea8a76`,
`80cb247`, `646d6fd`, `1c11ad8`, `103cde5`) is the verdict of a CLEARED entry above. The newest
entry, `P16-M12 push 1`, was read whole. Limitation, labelled: the 118 entries were read at their
`Run id`, `headSha`, `Conclusion` fields and headers, not every line; the 92 pre-Phase-16 entries
were not re-read through `gh`.

### Standing obligations and hand-offs, followed

- `0140` SO1-SO5: discharged at `0141` (Opus, the record, `DEF-61`, the AST proof) and `0142` D2;
  `0140`/`0141`'s three candidates (`P15A-07`, `P15C-04`, `/source`) still on the board.
- `0142` SO1-SO8: discharged at `0143` and its close; the census landed at 84 (`-01`).
- `0143` SO1/SO4 -> `0144` D4; SO2 -> `0146` D1, `0152` SO2 (no approve route); SO3 dropped
  (`-09`); SO5 -> `0144` D11.
- `0144` SO1-SO6: discharged at `0145`; SO4 restates `0143` SO3 and is dropped with it.
- `0145` SO1 -> the nineteen (`INTAKE` Part 1); SO2 -> `INTAKE` row `0145-SO2`; SO3 standing,
  unowned, no candidate; SO4 intact.
- `0146` SO1 -> `0151`; SO2 -> `0152` SO2; SO3 holds.
- `0147` SO1 -> `0148`; SO2 -> `0148` SO1.
- `0148` SO1/SO2: the `I2`/`I3`/`I4` briefs cite `0148`; a seventh section has not been added.
- `0149` SO-1 -> `INTAKE` `0149-SO1` (`P16-M3`); SO-2 -> `P16-L` (`-15`); D4's candidate
  correction -> nowhere (`-16`).
- `0150` SO-3/SO-4 -> `INTAKE` rows; the "left standing for one block" test name still stands
  (`P16M11`'s).
- `0151` SO1 -> the register; SO2 -> the register names `P15B-08` (the candidate bullet does not,
  `-11`); SO3 -> the candidate, amended by `0152` D4 and `0155` D2.
- `0152` SO1 -> `0155`; SO2 -> `P16-I3` (0 approve routes); SO3 -> `INTAKE` `DEF-67`; SO4 holds
  (nine-journeys name); SO5 -> the intake.
- `0153` SO1 -> `0155` D2; SO2/SO3 -> `INTAKE` rows.
- `0154` SO1/SO3 -> `INTAKE` rows; SO2 -> nowhere (`-10`).
- `0155` SO1 -> the brief; SO2 -> `INTAKE` `0155-SO2`; SO3 holds; SO4 followed here.
- `0156` SO-1/SO-2 -> `P16-K` and any later page driver; SO-3 -> the board's `0110` bullet.
- `0157` SO1 -> `INTAKE` `DEF-69`; SO2 -> `P16-L`; SO3 -> `P16-K`.
- `0158` SO1-SO3 -> `fba2a18` and `0159`. `0159` opens none.

- [P16M13-01] S3 record-drift | docs/decisions/0142-p16-es-gate-a-stale-file-is-refused-and-named-the-drafter-reads-the-approved-list-and-the-code-the-page-waits-for-p16-i-and-opus-executes.md:526@854667e | safety-critical: no
  Claim: the record says the `ERROR_HELP` census reads 83 in three places -- D7's hand-off to `P16-L` (`:526`), Consequences (`:650`) and SO6 (`:708`) -- while its own D6 (`:488`) and D9 (`:621-622`) say 84 and the fix commit lands 84.
  Seen: `git show 222257d:backend/tests/test_ui_generate.py | grep -o 'assert len(codes) == [0-9]*'` -> `84`; `0143` D4's table reads 74 -> 84; the three sentences read "the census reads 83", "The `ERROR_HELP` census reads **83**" and "The census moves to 83 in the block's diff".
  Expected: one number per record, or the three sentences amended when D9 added the tenth code (D6's own parenthesis does exactly that and the other three were missed).
  How found: read; `grep -n -E 'census (moves|reads)|74 -> 8[34]' docs/decisions/0142-*.md`; the blob at `222257d`.
  Intake: none.
  Suggested disposition: record-only (`0143` D4 carries the true number).

- [P16M13-02] S3 record-drift | docs/decisions/0149-p16-hs-gate-the-log-comes-from-a-registered-folder-the-model-sees-five-rows-and-min-max-and-the-import-writes-nothing.md:38@854667e | safety-critical: no
  Claim: the header and D7 (`:312-316`) say `P16-H` "opens the frozen HTTP envelope by addition for the fourth time this release"; by the contract's own history it is the sixth.
  Seen: the path count of `contracts/openapi.json` at every commit touching it since `v3.0.0`: `b1544f1` 29 (`P16-A`), `69649d2` 30 (`P16-B`), `65323e1` 31 (`P16-D`), `8401988` 32 (`P16-F`), `222257d` 34 (`P16-E`), `9ae510c` 34, then `03ee0c3` 37 (`P16-H`) -- five openings before this one, and `0142` says "a fifth time this release" for `P16-E`. D7's count of "0130 decision 1 exercised it twice and 0142 a third time" omits `P16-D` and `P16-F`.
  Expected: "the sixth", or a count derived from the contract rather than from which records authorised an opening.
  How found: the path census over the openapi blobs; `tr '\n' ' ' < 0142 | grep -o 'fifth time this release'`.
  Intake: none.
  Suggested disposition: record-only.

- [P16M13-03] S3 record-drift | docs/decisions/0150-p16-hs-unblocking-gate-the-import-result-is-one-file-per-job-and-the-eighth-accumulating-producer.md:231@854667e | safety-critical: no
  Claim: D3's closing list "Three censuses were checked and are NOT affected" opens with "No test censuses the job registry, so the tenth registration breaks nothing" -- the sentence the same decision's CORRECTION paragraph (`:209-218`) calls false and the decision's own table (`:172-174`) refutes with three registry censuses.
  Seen: `git show 3ea8a76:<module> | grep -o 'len(names) == [0-9]*'` -> `9` in `test_sitl_cases_route.py`, `test_sitl_deploy.py` and `test_sitl_run_route.py`, `10` in all three today; `:211` "That was false"; `:231` the retained sentence.
  Expected: the bullet deleted or reworded when the correction was written; as it stands the record asserts and denies the same fact within twenty lines.
  How found: read; `grep -n -o 'No test censuses the job registry' docs/decisions/0150-*.md`.
  Intake: 0150-SO4 (the four-copy census pattern the sentence misdescribes).
  Suggested disposition: record-only.

- [P16M13-04] S3 record-drift | docs/decisions/0156-p16-js-gate-the-drill-runs-three-arms-the-ladder-is-staged-ten-guard-refusals-are-driven-and-observed-is-conferred-for-the-launcher-alone.md:38@854667e | safety-critical: no
  Claim: Context item 2 calls the `P16-J` hand-offs "an eleven-record hand-off chain" and lists twelve records.
  Seen: `:39-40` names `0135`, `0136`, `0137`, `0138`, `0139`, `0144`, `0145`, `0146`, `0149`, `0151`, `0152` and `0155`; each of the twelve carries a `P16-J` paragraph (`grep -c 'P16-J'` 2, 4, 2, 4, 1, 3, 3, 4, 2, 2, 4, 2).
  Expected: twelve.
  How found: read; the grep over the twelve files.
  Intake: none.
  Suggested disposition: record-only.

- [P16M13-05] S3 record-drift | docs/decisions/0156-p16-js-gate-the-drill-runs-three-arms-the-ladder-is-staged-ten-guard-refusals-are-driven-and-observed-is-conferred-for-the-launcher-alone.md:405@854667e | safety-critical: no
  Claim: *What this record does NOT decide* says the retention deferral is "Extended a sixth time, as above", and "above" (`:348-350`, *Stated, not put*) says "No ordinal is minted for it here: the last numbered extension is `0150` decision 2's fifth ... adding one to the last number written would not be a derivation".
  Seen: both sentences present (`tr '\n' ' ' < 0156 | grep -o 'Extended a\s*sixth time, as above'` and `grep -o 'No ordinal is minted for it here'`); `0151`, `0152` and `0155` each extended the deferral without a number between `0150`'s fifth and this record, so "sixth" is the un-derived increment the first sentence refuses.
  Expected: one of the two sentences; the *Stated, not put* one is the derivation.
  How found: read of the two sections against each other.
  Intake: none.
  Suggested disposition: record-only (the deferral's count is `P16-M`'s to re-derive if it wants one; the last derived number is `0150`'s fifth).

- [P16M13-06] S3 record-drift | docs/decisions/0157-p16-j-unblocked-the-deploy-refuses-the-ladder-0156-designed-so-it-is-climbed-from-inside-the-watch-and-def-69.md:18@854667e | safety-critical: no
  Claim: the header says "The 70th consecutive solo answer", and `docs/verification/evidence/v2-p16j-acceptance-drill.txt:14` says the same; the session put no question -- the `P16-J` row states its gate's six determinations "are not re-put ... the helper question among them, answered solo for the 69th consecutive time" -- and the chain derived above gives 69 at `0156` and 70 at `0158`.
  Seen: `0158:37-47` reports the collision and explains it (an inherited answer earns no number); `0159` and `0160` restate 70 as `0158`'s; neither `0157` nor the evidence is corrected because both are frozen surfaces.
  Expected: `0157`'s header in the `0099`-`0102` form -- the answer was inherited from the gate, the run does not advance.
  How found: the Helpers sweep over the twenty records and the seven evidence headers (evidence section 2, ORDINAL banner); the `P16-J` row by grep.
  Intake: none (the brief's F5 pre-confirmed it; both cites written here after the chain was re-derived).
  Suggested disposition: record-only (`0158` is the correction; nothing further is owed).

- [P16M13-07] S3 record-drift | docs/decisions/0152-p16-i3s-gate-the-row-splits-again-a-composed-set-is-renumbered-the-mapping-is-confirmed-whole-and-the-run-gains-a-cancel.md:105@854667e | safety-critical: yes
  Claim: Context item 2 states "The only mechanism that can produce `how: "confirmed"` is `SitlReplayRequest.mapping`", and D3 step 4 builds the promote gate on it ("Cases may be promoted ... only from a result in which every mapping reads `confirmed`"); the code lens found a second mechanism -- the model's own reply.
  Seen: `P16M3-04` (`replay.py:615`, `how` an open `str` the reply validates into), `P16M4-08` (`routes/sitl.py:1323-1327`, the model's mappings appended unchanged and served), `P16M7-01` (`app.js:8061-8072`, the page reads `how` off the result payload, so a reply writing `confirmed` enables Promote on the first pass); `0149` D2's "the model proposes; it never decides" and `0155` D1's confirm pass carry the same premise.
  Expected: the record half of `P16M3-04`/`P16M4-08`/`P16M7-01`: the sentence was true of the request path and false of the reply path when written, and the gate should read `0149` D2, `0152` D3 and `0155` D3 together with the three code entries before dispositioning any one of them.
  How found: read of Context item 2 and D3 against the three ledger entries; `replay.py:615` and `routes/sitl.py:1133` at `80cb247`.
  Intake: none (`P16M3-04`'s record half; the M7 carry-in asked for this reading).
  Suggested disposition: record-only (the fix is the three code entries'; a successor record names the premise).

- [P16M13-08] S3 record-drift | docs/decisions/0158-p16-r2s-gate-the-seed-set-is-capped-rather-than-refused-the-context-builder-is-fixed-with-it-and-the-brief-returns-to-fable.md:184@854667e | safety-critical: no
  Claim: D2 says "If any batch comes back `truncated`, `store_capped` stays `True` -- the bundle is still honestly labelled" and that the row "does not license changing ... the meaning of `store_capped`"; under D3's own design and `0159` D3's pairwise fetch every pair request seeds exactly the cap and reports `truncated` on a complete result, so the label is false on every pool over 2,000 nodes and the marker's `0125` D3 meaning ("the fact of the cap") moved without either record naming it.
  Seen: `0159:159-160` "`truncated` from **any** request ORs into the returned flag, which `select_pool` ORs into `store_capped`"; `P16M9-03` probe A4: 10 of 10 pair requests `truncated` on 12 of 12 in-pool edges; `P16M12-05`: `grep -c -E 'STORE_CAPPED|0125'` over `0158` and `0159` -> 0, exit 1.
  Expected: the successor sentence `P16M12-05` asks for -- the marker means a capped or a pairwise-fetched read -- or `P16M9-03`'s fix restoring the meaning; either way a record that names `0125` D3 and `0158` D2's "honestly labelled" together.
  How found: read of D2 against `0159` D3, `P16M9-03` and `P16M12-05`; the wrap-tolerant grep for the sentence.
  Intake: 0158-oos (the neighbouring question, answered by `P16M9-12`).
  Suggested disposition: record-only (`P16M9-03` is fix-now with a record; this is the sentence that record has to supersede).

- [P16M13-09] S5 smell | docs/decisions/0143-p16-e-as-applied-the-drafter-landed-a-stale-file-refuses-before-the-model-and-every-pin-was-drilled.md:381@854667e | safety-critical: no
  Claim: `0143` SO3 says `code_shown` reads the rendered prompt behind `formalize_requirements` and "Whoever opens `backend/app/context/` next owes this a look"; `0144` SO4 restates it in the same words; `P16-R2` opened `backend/app/context/sources.py` (`0158` D2, `0159` D3) and neither record, nor the `P16-R2` brief, mentions `code_shown` or `0143`, and no candidate or standing obligation carries it.
  Seen: `grep -n -E 'code_shown|0143' docs/decisions/0158-*.md docs/decisions/0159-*.md docs/plans/v2/P16-R2.md` -> 0, exit 1 each; the one candidate bullet naming `code_shown` (`PROGRESS.md`, candidates section) is the `formal_property` re-validation bullet, a different subject; `formalize.py:169` still derives its identifier set from `code_shown(prompt)` (`P16M10` read the module whole and logged `-01` and `-07` against it, nothing on this reading; `P16M3-22` proves the SITL half only); `0142`'s deleted-or-moved limitation (`:668-677`, `0143:366-369`) is the same shape -- "a candidate for whichever row next opens the context boundary" -- and reached neither the candidates nor `0158`/`0159`.
  Expected: a candidate bullet for each, or a sentence in `0158`/`0159` declining them; an obligation addressed to "whoever opens X next" needs the board to carry it, because the next opener's brief was written from the defect register and `0158`, not from `0143`.
  How found: read of the three obligations against the two later records and the brief; the greps.
  Intake: none.
  Suggested disposition: candidate (two bullets: the `code_shown` reading behind `formalize_requirements`, and the unreadable-versus-budget-excluded distinction in `CodeChunks`).

- [P16M13-10] S5 smell | docs/decisions/0154-p16-i3-unblocked-again-def-68-a-frozen-c-sharp-test-asserted-the-lie-def-66-removed-and-gate-9-was-a-coin-flip.md:172@854667e | safety-critical: no
  Claim: SO2 -- "Any session meeting a preflight failure it did not cause should measure the rate before it re-runs ... Handed forward to every block" -- lives in no document a session reads.
  Seen: `grep -n -o 'measure the rate before' CLAUDE.md .claude/skills/run-block/SKILL.md` -> 0, exit 1; no candidate and no standing obligation on the board matches `measure the rate`, `re-run preflight` or `passes at random` (0, 0); SO3 of the same record, handed to `P16-M` for `CLAUDE.md`, is `P16M11-18`'s sentence and `0160` SO-2's edit -- SO2 was handed to nobody.
  Expected: the sentence in `CLAUDE.md`'s *Before any push* beside SO3's, or a candidate; "every block" is not an owner.
  How found: read; the greps over the two governing documents and the board.
  Intake: 0154-SO3 (the sibling sentence; one gate edit writes both).
  Suggested disposition: candidate (fold into `P16M11-18`'s edit).

- [P16M13-11] S5 smell | PROGRESS.md:1837@2cb92e6 | safety-critical: no
  Claim: the candidate "Route-reader consistency batch (`P15B-08`, `P15B-09`, `P15B-10`)" still lists `P15B-08` as open where `0151` D2 closed it with `DEF-66` at `P16-I2` (`070aba1`) and said it "leaves the candidate list as fixed rather than as a finding to re-triage" (`0151:332-333`).
  Seen: the bullet's text is unchanged (`cancel_job`'s terminal-state guard is check-then-act outside the store's lock ...); `routes/jobs.py` now delegates to `request_cancel` with `except InvalidTransition` before `except ExecutorError`; `DEF-66`'s register entry names `P15B-08` twice, as `0151` SO2 required; the candidates section names `P15B-08` in that one bullet and in the `DEF-66` bullet at `:2025`; `P16M11`'s stamp-by-stamp line for candidate 52 reads "`P15B-08` closed at `P16-I2` per `DEF-66`'s entry ... no stamp" and its `-13` logged the two other discharged candidates, not this one.
  Expected: the bullet narrowed to `P15B-09` and `P15B-10` with `P15B-08` marked fixed at `P16-I2`, the `P16M11-13` shape (a discharged candidate still listed).
  How found: read of `0151` D2 and SO2 against the candidates section; `grep -n 'P15B-08' PROGRESS.md`.
  Intake: 0151-D2.
  Suggested disposition: candidate (one bullet edit at the gate).

- [P16M13-12] S3 record-drift | docs/decisions/0143-p16-e-as-applied-the-drafter-landed-a-stale-file-refuses-before-the-model-and-every-pin-was-drilled.md:53@854667e | safety-critical: no
  Claim: the Context paragraph headed "before the first edit" says `test_repair.py` "is also CRLF at 2193 = 2193"; at `75123c4`, the commit the paragraph describes, the file is 2,174 lines, and 2,193 is the post-edit count `0142` D10 states ("CR 2193 = LF 2193 after the edit").
  Seen: `git show 75123c4:backend/tests/test_repair.py | wc -l` -> 2174; `git diff --numstat 75123c4 222257d -- backend/tests/test_repair.py` -> `22 3` (2174 + 22 - 3 = 2193); the other three files' pre-edit counts in the same sentence (561, 19, 2769) are right.
  Expected: 2174 in the pre-edit census, or the moment labelled -- `P16M12-01`'s shape one block later.
  How found: read; `wc -l` over the blob.
  Intake: none.
  Suggested disposition: record-only.

- [P16M13-13] S3 record-drift | CHANGELOG.md:71@854667e | safety-critical: no
  Claim: the `[3.0.0]` entry says "The annotated **`v3.0.0`** tag is **local**, the third un-pushed release tag under `0095`; its push is a standing obligation on `PROGRESS.md`, discharged with `v2.0.0`'s by one `git push origin main --follow-tags` when the operator resumes" -- both tags have been on `origin` since `0129` (2026-08-30) and the obligation is discharged.
  Seen: `git ls-remote --tags origin` lists `refs/tags/v2.0.0` and `refs/tags/v3.0.0`; `P16M11-02` found the same sentence trailing `0129` in `README.md` and `ROADMAP.md`; the changelog's copy is history and is not edited.
  Expected: the 4.0.0 entry says the two tags were pushed at `0129` and the `[3.0.0]` sentence is read as dated -- one line in `-15`'s list.
  How found: read of `:57-113` claim by claim against the tree; the tag listing.
  Intake: none.
  Suggested disposition: record-only (`P16-L`).

- [P16M13-14] S3 record-drift | docs/decisions/0156-p16-js-gate-the-drill-runs-three-arms-the-ladder-is-staged-ten-guard-refusals-are-driven-and-observed-is-conferred-for-the-launcher-alone.md:290@854667e | safety-critical: no
  Claim: D6 says "The brief enumerates that dump by filename and SHA-256, and it is the only enumerated artefact", and the `P16-J` brief's `E11` says the dump is "named by filename and SHA-256"; the brief names neither -- the filename `launcher-uia.txt` and the digest appear only in the evidence.
  Seen: `grep -c 'launcher-uia' docs/plans/v2/P16-J.md` -> 0; `P16-J.md:182-183` names "the UIA text dump" and "the UIA dump file with its sha256"; `v2-p16j-acceptance-drill.txt:896-899` `file : launcher-uia.txt`, `sha256 : 89e88ac9...`, and the four `OBSERVED:` lines at `:948-952` quote text in that dump.
  Expected: `run-block` section 6 asks the brief to enumerate "each by filename and SHA-256"; the evidence satisfies the substance, the brief names the artefact by kind, and the record's sentence about the brief is false as written.
  How found: read of D6 and `E11` against the brief and the evidence; the grep.
  Intake: none.
  Suggested disposition: record-only (the enumeration exists where it is checked; the gate decides whether section 6's "in the brief" needs restating).

- [P16M13-15] S3 record-drift | CHANGELOG.md:7@854667e | safety-critical: yes
  Claim: `[Unreleased]` is empty while nineteen of the twenty records hand `P16-L` a declaration; `P16-L` has no brief, so the list lives in records only -- collected here, record-only, never written into `CHANGELOG.md`.
  Seen: `awk '/^## \[Unreleased\]/...' CHANGELOG.md` -> 0 lines; `grep -c 'P16-L'` over the twenty: 0140 4, 0141 2, 0142 3, 0143 1, 0144 2, 0145 2, 0146 2, 0149 3, 0150 1, 0151 2, 0152 2, 0155 2, 0156 3, 0157 1, 0158 2, 0159 1. What they say 4.0.0 must declare: `DEF-61` closed -- stale excerpts left out and named on the preview, in `/context/text` and on the page, the capped marker no longer counted as a unit (`0140` D5, `0141`); the sixth agent prompt drafting simulation cases from the approved list and the selected code, draft-then-approve, a stale file refusing the draft (`0142` D7, `0143`); the `/sitl/run` executor behind six refusals, the seventh accumulating producer `sitl-runs/`, a run leaving the controller as it left it (`0144` D7/D10, `0145`); telemetry replay from a registered folder, the seventh prompt, the eighth producer `sitl-replay/`, the resampling done at run time against the live clock rather than at import (`0149` D4/SO-2, `0150`); the page's sixth section and its four panels, the page's first Cancel controls, `DEF-66` fixed so a cancelled running job answers `running` and turns `cancelled` at its next checkpoint (`0146`, `0151` D3, `0152`, `0155`); `DEF-67` and `DEF-69` open on the controller-write path and `DEF-68` resolved with one frozen C# test amended (`0152` D7, `0154`, `0157`); 4.0.0's accept-when and the drill's result (`0156` D1, `0157` D1 superseding D2's method); `DEF-62` closed -- the seed cap by id order, the measured batch width 495, the pairwise edge fetch (`0159`); the counts as of `854667e`: census 113, prompts 7, registrations 10, producers 8, envelope 37 paths and 47 schemas, `API_VERSION` unmoved at `1.0.0`; the seven prompts re-read as a set (`0149` SO-2); the tags pushed at `0129` (`-13`); `BLUEPRINT_V2_5.md` section 5 panel 5's marker and section 9.3's resampling sentence trued (`0149` D4, `0152`, `0155`, `0156`); and `P16M12-06`'s re-ingest-after-upgrade note.
  Expected: the entry `P16-L` writes; until then the list is here so the cut's session does not re-read twenty records to find it.
  How found: every `To P16-L` paragraph read; the `[Unreleased]` awk.
  Intake: none (`P16M12-06` is the sibling for `0121`-`0139`).
  Suggested disposition: record-only (`P16-L`; the gate names the owner as it did for `P16M12-06`).

- [P16M13-16] S5 smell | docs/decisions/0149-p16-hs-gate-the-log-comes-from-a-registered-folder-the-model-sees-five-rows-and-min-max-and-the-import-writes-nothing.md:246@854667e | safety-critical: no
  Claim: D4 names the departure from the blueprint's "resamples the series to the PLC cycle time" as "a candidate correction for that pass and SO-1 carries it"; SO-1 (`:415-423`) carries decisions 2 and 4's re-examination and no blueprint correction, the hand-offs (`:397-398`) send "the `BLUEPRINT_V2_5.md` 9.3 correction candidate named in decision 4" to `P16-L`, and `0152`, `0155` and `0156` each restate "`0149`'s 9.3 correction candidate stands" -- while no candidate bullet on the board carries it.
  Seen: `awk '/^## Candidates/{f=1} f' PROGRESS.md | grep -n -E 'resampl|9\.3'` -> one bullet, the harness-block-and-wrapper candidate from `P16-F`'s gate (`efa4d48`), a different subject; the standing obligations section: 0.
  Expected: the bullet, or the sentence without "candidate" -- the `P16M12-02`..`-04` shape, a candidate promised in a record and never written; three later records then cited the promise as a thing that "stands".
  How found: read of D4, the hand-offs and SO-1 against the candidates section; the grep.
  Intake: none.
  Suggested disposition: candidate (one bullet, owned by `P16-L`'s marker-truing pass; folded into `-15`'s list).

- [P16M13-17] S5 smell | docs/decisions/0145-p16-g-as-applied-the-run-executor-writes-to-a-plc-behind-six-refusals-and-a-read-only-review-found-a-path-guard.md:275@854667e | safety-critical: no
  Claim: D8's seventh row records "`DEF-65`, third occurrence: a new hygiene test asserted a checkout's line endings ... Fixed. This one would have cost a red push"; the register's `DEF-65` entry stops at "MET AGAIN at `P16-F`" and names `P16-G` nowhere.
  Seen: `grep -e '^- \*\*DEF-65\*\*' MILESTONE_2_MASTER_OUTLINE.md | grep -c 'P16-G'` -> 0; `P16M11`'s C8 found no third register instance, and the M12 carry-in asked this lens whether a record in the range claims one -- `0145` does, caught before the push rather than after it.
  Expected: the gate decides whether a pre-push occurrence belongs on the register; if the lesson's recurrence is the thing being counted, the entry is short by one.
  How found: read of D8 against the register line.
  Intake: DEF-60 / DEF-65 / DEF-66 / DEF-68 (the closed-entries row).
  Suggested disposition: record-only.

- [P16M13-18] S3 record-drift | docs/decisions/0141-p16-r1-as-applied-a-stale-unit-is-left-out-and-named-the-store-read-landed-and-every-pin-was-drilled.md:41@854667e | safety-critical: no
  Claim: the Context says HEAD was "[ahead 4] -- the four commits this block's push carries out with its own: `9c483ae`, `83b9810` and `61a5724` ... and `b318666`/`bc390f0`" -- five SHAs for four commits, and `9c483ae` was the remote's head, not an unpushed commit.
  Seen: `P16-F push 2`'s ledger entry `headSha: 9c483ae...` (run `33688358467`); `git rev-list --count 9c483ae..bc390f0` -> 4, the four being `83b9810`, `61a5724`, `b318666`, `bc390f0`.
  Expected: the four named without the remote head among them.
  How found: `git rev-list` and the ledger entry.
  Intake: none.
  Suggested disposition: record-only.

- [P16M13-19] S3 record-drift | docs/decisions/0144-p16-gs-gate-a-run-executes-only-approved-cases-the-deploy-inventory-bounds-it-every-value-is-checked-before-the-first-write-and-opus-executes.md:624@854667e | safety-critical: no
  Claim: D12 says "`0138` decision 6 met this shape and recorded it rather than preventing it: *two deploys can run at once. That is recorded rather than prevented.*" and D8 row 2 leans on the same sentence; `0138` contains neither sentence, nor the words "two deploys", "at once" or "prevent" anywhere, and its decision 6 is the checklist file and the deploy record's address.
  Seen: `tr '\n' ' ' < 0138 | grep -c 'two deploys'` -> 0, exit 1, likewise `recorded rather than prevented|at once|prevent`; the quoted words are a code comment, `backend/app/main.py:165-167` at `03fc40a`: "two deploys can run at once (DEFAULT_MAX_CONCURRENT_READ_JOBS is 2). That is recorded rather than prevented (0138 decision 6)", written by `P16-F` at `8401988` -- so the comment's own citation of `0138` D6 is wrong and `0144` quoted the comment as the record; `P16M5-12` ("the two concurrent deploys `0138` D6 recorded as harmless") and the `P16-M12` carry-in inherited the attribution.
  Expected: the sentence attributed to `main.py`'s comment, or to `0139`/the `P16-F` session that wrote it; and the comment's parenthesis corrected to the decision that actually took the READ class -- `P16M12-09`'s shape (`0130` quoting `0111` with words it lacks), one record later, with a code comment as the intermediate.
  How found: read of D12 against `0138` whole by grep; `git log -S'two deploys' -- backend/app/main.py`.
  Intake: none.
  Suggested disposition: record-only (the comment's citation is a one-line prose fix in `main.py`, `P16-M5`'s module, for the fix wave to take with `P16M5-12`).

**Coverage.** Read whole, in number order: `0140` (377), `0141` (347), `0142` (932), `0143`
(392), `0144` (757), `0145` (371), `0146` (340), `0147` (177), `0148` (236), `0149` (431), `0150`
(410), `0151` (379), `0152` (523), `0153` (263), `0154` (182), `0155` (386), `0156` (432), `0157`
(162), `0158` (348), `0159` (293) -- 7,738 lines, F1; `INTAKE.md` whole (399); this ledger's
twelve sections whole and `P16M3-04`, `P16M4-08`, `P16M5-01`, `P16M5-05`, `P16M7-01`, `P16M9-03`,
`P16M12-05` at their Claim lines; `CHANGELOG.md:1-120` claim by claim; `PENDING_CI_RECORDS.md` by
structure -- 118 headers, every entry's run-id and head-SHA fields, the 26 Phase 16 entries
through `gh run view`, the newest entry whole; `PROGRESS.md`'s Phase 16 rows (`:452-483`), its
`P16-J` and `P16-M` rows at three commits, and its obligation and candidate bullets by grep
(`code_shown`, `P15B-08`, `resampl`, `measure the rate`, `0110`, the producer stamps, the
`/source` and type-check and cancel-control candidates); `MILESTONE_2_MASTER_OUTLINE.md:45-112`
at `DEF-61` through `DEF-69`. Every tree-checkable claim was re-derived by a command whose output
the evidence carries (section 2, one banner per record, then the ORDINAL, INTAKE, CHANGELOG,
CILEDGER and FIXUPS banners); the record lines above label what stayed machine-local -- the CR
counts of checkouts, the agent-run numbers, the CI log's test totals, the drill's wall-clock
figures, the local sqlite version (re-read live and matching). Targeted reads outside the read
set, each named for what needed it: the blobs at `61a5724`, `bc390f0`, `e1c8682`, `318bcb0`,
`c35c928`, `75123c4`, `222257d`, `03fc40a`, `de010a9`, `0493fd3`, `9ae510c`, `0625459`,
`89788fd`, `8b769b5`, `7b03daf`, `4b20caf`, `0262a3e`, `c50e329`, `06076f0`, `29bbb45`,
`03ee0c3`, `3ea8a76`, `78d616a`, `0d31194`, `80cb247`, `aa35d12`, `1e96441`, `646d6fd`,
`042a641`, `c97c323`, `94e90ac`, `064984f`, `12c8a63`, `1c11ad8`, `b3e5940`, `fba2a18`,
`103cde5`, `2ef086d` of the modules, tests, schemas, briefs and board each record cites, one
claim each; `contracts/openapi.json` at every commit touching it since `v3.0.0`; the live tree by
grep at `store.py`, `sources.py`, `budget.py`, `run.py`, `run_store.py`, `cases.py`,
`case_store.py`, `replay.py`, `replay_store.py`, `staging.py`, `deploy.py`, `interlock.py`,
`routes/sitl.py`, `routes/jobs.py`, `routes/config.py`, `routes/graph.py`, `executor.py`,
`jobs.py`, `main.py`, `version.py`, `config_store.py`, `formalize.py`, `project_walk.py`,
`source.py`, `structured.py`, `app.js`, `index.html`, `backend/prompts/`, the eleven page and
SITL test modules, `test_store.py`, `test_context_staleness.py`, `test_context_pool_batches.py`,
`test_repair.py`, `test_verification.py`, `test_envelope_freeze.py`, `test_contracts.py`,
`test_ui_apply.py`, `test_ui_generate.py`, `test_ingest_route.py`, `BackendIntegrationTests.cs`,
`CLAUDE.md`, `run-block/SKILL.md`, `BLUEPRINT_V2_5.md:154`, `BLUEPRINT_V2_4.md:143,291`, the ten
Phase 16 briefs' front matter, `write_set` and `forbidden` blocks at their commits, `0111`, `0112`,
`0118`, `0122`, `0128`, `0130:384-386`, `0138` and `0160` by grep, `review-p15/FINDINGS.md:561`,
seven Phase 16 evidence headers and `v2-p16j-acceptance-drill.txt:14-15,465-532,896-952,1140`,
`v2-p16m11-review-tests-tooling.txt:1454`, and the two files outside the repository at the path
`0145` D8 names, by digest. Not read: any record before `0140` or after `0159` beyond the greps
above; the product modules beyond the lines each claim needed; the 92 pre-Phase-16 ledger
entries beyond their headers and two fields. No probe touched the product: no provider, no
store, no engine, no pytest beyond preflight's own. The brief's budget assumed a 200k session;
this session ran whole on a larger context and read everything the read set names, so no
remainder is owed. Nothing was fixed.
