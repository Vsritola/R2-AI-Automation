# Block

**P1-B — Schema-gap diff: the 10 `contracts/schemas/*.json` against the payloads the
v1.0 journey actually produces.** Lane `L1` · dep `P0-P` (done) · board row proof field
`ev:m2-p1b-schema-gap.txt`.

Authorized by the `PROGRESS.md` row. The row's own words: "Schema-gap diff: the 10
contracts/ schemas vs the journey's real payloads. 19 `additionalProperties:false` are
pinned by test_models_contract_parity.py, so any needed field is a CONTRACT CHANGE. Find
it here, not inside /generate".

**The row's second sentence is false, and this brief supersedes it.** See "The corrected
premise". The row's *purpose* is untouched and is if anything more urgent than it reads:
P1-E freezes five envelopes against these schemas, and several of them are pinned by
tests that currently prove nothing.

**Scope:** produce one evidence file classifying all 10 schemas by what actually pins
them and where a v1.0 payload needs a field the schema forbids. **Read-only.** This block
edits no file under `contracts/**`, `backend/**`, `scripts/**`, or `frontend/**`, and it
edits no decision record. A gap it finds is *named and handed to P1-E*, never fixed here.

**Lane note.** The row is `L1`, and this brief does not change that — the lane field is
board state. But as scoped the block **writes nothing in L1**: no edit to
`backend/app/graph/**` or `backend/app/routes/ingest.py`. It therefore does not contend
with P1-C for the serial lane. If execution finds itself wanting to write L1, that is a
scope breach and a halt, not a lane question.

**Not OBSERVED-designated** (run-block §6): not hardware-gated, not UI-observed. No
hand-written `OBSERVED:` line is permitted in its evidence.

Durable rules this brief operates under — read, do not restate: `CLAUDE.md` (halt bar,
evidence integrity, platform facts, context economy), `.claude/skills/run-block/SKILL.md`
(procedure, §5, §7 halt form), decision `0019` (local-only closes).

# Local-only mode governs this block

Per `0019`, `close-block.ps1` runs preflight, writes evidence stating plainly that no CI
run occurred, ticks the row, and commits once. No ledger entry opens; nothing is pushed.
The session ends with a clean tree and a larger `ahead` count. Do not present that count
as a target.

# Model routing

`V1_SLICE_MASTER_PLAN.md` §11.2 routes lane `L1` to **Opus** — "frontier logic; the
halt-prone lane". That routing holds here even though the block is read-only: the
judgement calls are *which asymmetry is deliberate* and *which gap is a real contract
change*, and both are exactly the class §11.2 reserves Opus for. Delegate "where is X /
does Y exist" lookups to cheap read-only probes (§11.3 rule 6).

# Target files

| Path | Access |
|---|---|
| `docs/verification/evidence/m2-p1b-schema-gap.txt` | machine-written sweep output + classification table + close stanza |
| `PROGRESS.md` | **`close-block.ps1` only** (tick + proof rewrite); no hand edits |
| `%TEMP%` sweep scripts | outside the repo; deleted after capture |

**Write-forbidden for this entire session: everything else.** Editing any file under
`contracts/**`, `backend/**`, `scripts/**`, `frontend/**`, or `docs/decisions/**` is a
halt condition. That includes "obvious" one-line schema fixes — the whole point of the
block is that a schema change is a contract change and belongs to P1-E.

# Context gathering (for the executing session)

Read in this order. Nothing whole that has an offset listed.

1. This brief, fully.
2. `backend/tests/graph/test_models_contract_parity.py` — fully (439 lines, and it is the
   document whose reach this block corrects). Seams: 52-53, 61-68, 70-75, 188-232.
3. `backend/tests/test_contracts.py` — fully (167 lines). Seams: 17-28, 38-43.
4. `backend/app/routes/` — `graph.py`, `context.py`, `ingest.py`, `generate.py` are all
   under 20 lines each; read all four.
5. `backend/app/graph/models.py` — grep first for `class (GraphNode|GraphEdge|Span|
   EvidenceRef|NetworkDetails)`, read around hits only.
6. `backend/app/jobs.py` — grep for `class JobModel`, read around the hit.
7. `contracts/schemas/*.json` — all 10, but they are small; the largest is
   `SitlTestCase.schema.json`.
8. `docs/decisions/0010-graph-and-parser-contract-freeze.md` — the record that froze
   GraphNode/GraphEdge. It is the authority on which asymmetries are deliberate.

Do **not** open `MILESTONE_2_MASTER_OUTLINE.md` or `BLUEPRINT_V2_4.md` whole.

# Facts this brief already resolved — do not re-derive

Established first-hand on 2026-08-13 at brief-authoring time. Re-derive at B0 only the
items B0 names; take the rest from here.

**Count of `additionalProperties: false`, per file** (`contracts/schemas/`):

| Schema | count | Schema | count |
|---|---|---|---|
| ContextBundle | 2 | Requirement | 1 |
| ErrorEnvelope | 1 | SitlResult | 2 |
| GraphEdge | 1 | SitlTestCase | 4 |
| GraphNode | 2 | TraceabilityMatrix | 2 |
| Job | 1 | VerificationReport | 3 |

**Total 19.** The row's count is correct. `contracts/openapi.json` carries **2 more**
(21 repo-wide) — outside the row's stated set but inside P1-E's freeze surface, so B2
must state whether they are in or out of this diff.

**All five journey endpoints are stubs.** There are no live journey payloads to diff
against:

- `backend/app/routes/graph.py:10` and `:15` — `/graph/query` and `/graph/subgraph` both
  `return {"nodes": [], "edges": []}`, hardcoded.
- `backend/app/routes/context.py:11-14` — `/context/preview` returns
  `{"sections": [], "total_tokens": 0, "budget": 8000}`, hardcoded.
- `backend/app/routes/ingest.py` and `generate.py` — both return a `JobModel` from
  `job_store`. Real, but a job envelope, not a journey payload.

**No test touches `/ingest` or `/generate`.** A grep for those paths across
`backend/tests/` hits only `test_contracts.py`, and that file's only match is
`/context/preview`.

# The corrected premise

The row says the 19 declarations "are pinned by test_models_contract_parity.py". They are
not. This is the block's most important input, so it is stated as a table with citations
rather than prose.

`test_models_contract_parity.py` loads exactly **two** schema files —
`GraphNode.schema.json` and `GraphEdge.schema.json` (lines 52-53). It therefore reaches
**3 of the 19** declarations. What pins the other 16:

| Schema | What actually pins its shape | Strength |
|---|---|---|
| GraphNode | parity test: fields, required, enums, extras, JSON round-trip | **real** |
| GraphEdge | parity test, same sweep | **real** |
| Job | `test_contracts.py:46-57`, live `/jobs/dummy` 202 validated | **real** |
| ErrorEnvelope | `test_contracts.py:60-71`, live 404 validated | **real** |
| ContextBundle | `test_contracts.py:74-85`, live `/context/preview` 200 | **partial** |
| Requirement | nothing beyond parses-as-JSON | **none** |
| VerificationReport | nothing beyond parses-as-JSON | **none** |
| SitlTestCase | nothing beyond parses-as-JSON | **none** |
| SitlResult | nothing beyond parses-as-JSON | **none** |
| TraceabilityMatrix | nothing beyond parses-as-JSON | **none** |

Three consequences the executing session must carry:

1. **`test_contracts.py:38-43` is not a shape pin.** `ALL_SCHEMA_FILES` (17-28) names all
   10 files, which reads like coverage. The test asserts only `isinstance(schema, dict)`
   and `"title" in schema`. It proves the files are valid JSON with a title. Nothing more.

2. **Two live pins are vacuous today, and one is partial.**
   `test_graph_query_response_nodes_and_edges_validate_against_schemas` (88-108) and its
   subgraph twin (111-131) iterate `for node in data["nodes"]` over the hardcoded empty
   arrays above — **the loop body never executes**, and an empty array validates against
   anything. Both tests pass while proving nothing about node or edge payload shape. They
   become real at P1-F. Likewise ContextBundle: `sections: []` means the `sections[]` item
   subschema — 5 required fields and its own `additionalProperties: false` — is never
   exercised; only the 3 top-level fields are pinned.

3. **12 of the 19 declarations belong to schemas nothing produces.** Requirement,
   VerificationReport, SitlTestCase, SitlResult and TraceabilityMatrix carry
   1+3+4+2+2 = 12. A grep for those names across `backend/` hits **only**
   `test_contracts.py` — no model, no route, no producer. Note that decision `0017` does
   **not** descope them: its `V1-DESCOPE-01`…`10` register is Bit9 / Strict Static
   packaging, and SITL appears there only in passing (`0017:151`). So these are dormant,
   not descoped — and B3 must say which, because P1-E will otherwise freeze five
   envelopes' worth of contract that has never been exercised.

This correction is the reason the block is worth running. Do not let it dilute the
row's actual instruction: **still find the gap.**

## One lead, not a finding

`GraphEdge.schema.json` declares `additionalProperties: false` **only at top level**
(line 80). Its `evidence[]` (40), `evidence[].span` (47) and `network_details` (62)
subschemas do not. But `test_models_contract_parity.py:198-232` asserts that
`EvidenceRef` and `NetworkDetails` reject extras, and `GraphNode.schema.json` **does**
declare it on `span`. So the same `Span` model maps to two subschemas that differ, and
the producer is stricter than the contract on three sub-objects.

`0010` documents exactly one deliberate stricter-producer asymmetry — the
`network_details.required` set, mirrored at `test_models_contract_parity.py:70-75`. It is
**undetermined** whether this extras asymmetry is a second deliberate one or an
oversight. B3 adjudicates it against `0010` and hands the answer to P1-E. **It is not
fixed here.**

# The method

The row's framing — schemas versus "the journey's real payloads" — cannot be executed
literally, because the payloads do not exist yet. Substitute this, and say so in the
evidence:

For each of the 10 schemas, identify its **nearest real producer** and diff against that:

- a Pydantic model that exists today (GraphNode, GraphEdge, JobModel, the ErrorEnvelope
  producer) → diff field-by-field, both directions;
- a producer a later block owes (ContextBundle ← P2-B; graph payloads ← P1-F) → diff
  against what the owning brief says it will produce, and mark the row **projected**;
- no producer and no owning block (the five dormant schemas) → no diff is possible;
  classify and stop.

Classify every schema into exactly one of four buckets, and every one of the 19
declarations into the bucket of its owning schema:

1. **Pinned and real** — a test exercises a non-empty payload against it.
2. **Pinned but vacuous** — a test names it but validates an empty collection.
3. **Dormant** — no producer, no exercise, no owning block.
4. **Gap** — a v1.0 payload needs a field the schema forbids or omits.

A bucket-4 row is the block's actual deliverable. Each one gets: the field, the schema,
the producer that needs it, why `additionalProperties: false` makes it a contract change,
and the block that should own the change (default P1-E).

# Execution steps

**B0 — re-derive, do not trust this brief's numbers.** Re-run the per-file
`additionalProperties: false` count; re-confirm the four route stubs still return
literals; re-confirm `test_models_contract_parity.py` still loads only two schemas.
Capture each with its command and exit code. If any differs from the tables above, the
brief is stale — record the difference in the evidence and continue with reality.

**B1 — the sweep.** Script the schema→producer mapping and the four-bucket
classification. Machine-write it into the evidence file; do not compose the table by
hand (§11.3 rule 9). Where a bucket assignment needs judgement, the script emits the
inputs and the session writes the judgement in a clearly separate section.

**B2 — operator gate, one question per divergence.** Ask, and stop for answers:
- Are `contracts/openapi.json`'s 2 declarations in scope for this diff, or P1-E's?
- Do the five dormant schemas get carried into P1-E's freeze, deleted, or explicitly
  parked with a reason? (This brief takes no position. It is a contract question.)

**B3 — adjudicate.** The extras asymmetry lead above, against `0010`. Deliberate or
oversight — state which, cite the line that decides it, and if `0010` does not decide it,
say **undetermined** and hand it to P1-E. Do not guess: `0010` is a frozen record and
guessing at its intent is precisely the failure mode `CLAUDE.md`'s halt rule exists for.

**B4 — write the gap list.** Bucket-4 rows in the form named under "The method". If the
list is **empty**, say so explicitly and record the exit code of the search that found
nothing — an empty result is this block's most likely outcome and must not read as an
unfinished sweep (`CLAUDE.md`, evidence integrity).

**B5 — close.** Preflight, assert the staged set by derivation, then
`close-block.ps1 -BlockId P1-B`. Run `-WhatIf` first and halt if it reports `PUSH` or
`HALT` instead of `LOCAL-ONLY`. Run it detached with output redirected — it outruns a
600s foreground timeout — and if the background task then hangs, `dotnet build-server
shutdown` releases the pipe.

# Failure protocol

**Max retries:** two targeted attempts per failing gate, then halt (`CLAUDE.md`).

**Halt conditions:** any edit to a write-forbidden path; any push; wanting to write lane
L1; `0010` not deciding the B3 asymmetry **and** the operator unavailable; B2 unanswered;
a bucket-4 gap that looks urgent enough to fix in flight — that urge is the halt, not the
exception to it; `close-block.ps1 -WhatIf` reporting `PUSH` or `HALT`.

On halt: state what is undetermined, which record should have determined it, and what you
did not do; set the row `blocked` with the reason; commit nothing speculative; stop
(run-block §7).

# Repo state at authoring time (2026-08-13)

`main` ahead of `origin/main` by 59, working tree clean. Highest decision record: `0024`.
`docs/verification/evidence/m2-p1b-schema-gap.txt` does not exist. `contracts/schemas/`
holds 10 files. `builder.py` does not exist (P1-C owes it). Re-derive all of this at B0;
trust none of it from this paragraph.

# Exit criteria

1. `m2-p1b-schema-gap.txt` exists and classifies **all 10** schemas and **all 19**
   declarations into the four buckets, machine-written, with the B0 commands and their
   exit codes.
2. The corrected premise is recorded in the evidence as a finding — that
   `test_models_contract_parity.py` reaches 3 of 19, that `test_contracts.py:38-43` is a
   JSON-validity check and not a shape pin, and that two live pins are vacuous while
   `/graph/*` returns hardcoded empties.
3. Every bucket-4 gap is named with its field, producer, and owning block — **or** the
   list is explicitly empty with the search's exit code recorded.
4. B2's two questions are answered by the operator and the answers are in the evidence.
5. B3's asymmetry is adjudicated or explicitly marked undetermined and handed to P1-E.
6. No file outside the three target paths is modified. `git status --porcelain` at close
   shows only what `close-block.ps1` wrote.
7. Row ticked by `close-block.ps1` only; proof reads `ev:m2-p1b-schema-gap.txt@<sha>`;
   `board.ps1 -Check` exits 0; nothing pushed.
8. P1-E is genuinely better off: it knows which of its five envelopes rest on a real pin
   and which rest on a vacuous one.
