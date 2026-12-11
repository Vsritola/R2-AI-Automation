# W5-G — Network exchange edge extraction (S2-9)

**Row:** `MILESTONE_2_MASTER_OUTLINE.md` §4.1, **W5-G**. **Stage: S2**
(Opus plans / **Sonnet 5 (1M)** acts / `Cline_Rules_Act_Mode_Architect.md`).
**Batch:** drafted at W5-E with W5-F/H/I (§2.3). **Depends on:** W5-F — the builder
and identity ladder must exist; this block's edges go through the same phase-2 pass.

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

**Durable rules this brief operates under — read them, do not restate them:**
outline §7.10 (RC-1…RC-4), §7.11, §7.2, §7.4, §2.2.

# Scope

Blueprint §6's multi-PLC clause, quoted in full because this block implements
exactly it:

> "Distributed sites are systems-of-systems — PLC A exchanges data with PLC B over
> the network, and a change that ignores this faults the plant. The parser must scan
> TwinCAT Network Variable publisher/subscriber lists, ADSREAD/ADSWRITE/ADSRDWRT
> usage (extracting target NetID/port/symbol where literal), and EtherCAT bridge /
> I/O mappings to emit `network_exchange` edges between controller projects in the
> same repository. Impact queries and the Verification agent must traverse these
> edges, so a symbol change in PLC A surfaces every network reader in PLC B before
> code is applied."

| Source | Extraction | Direction |
|---|---|---|
| NetVar publisher/subscriber lists | declaration-level, per project | `publish` / `subscribe` |
| `ADSREAD` / `ADSWRITE` / `ADSRDWRT` calls | literal NetID/port/symbol arguments only | `read` / `write` / `bidirectional` |
| EtherCAT bridge / I/O mappings | mapping declarations | `bidirectional` |

# The frozen invariant this block must honour

`GraphEdge` carries a model validator: **`network_details` is present if and only
if `kind == network_exchange`**, and `schema.py`'s `edges` table carries the
storage-layer twin as a `CHECK`. `NetworkDetails` requires **all three** of
`protocol`, `direction`, `peer_project` — stricter than the JSON sub-schema, and
`0010` records why: "an impact query that cannot name the protocol, the direction or
the peer project is not usable evidence."

**Consequence, stated so it is not discovered as a test failure:** an extraction
that cannot determine the peer project **must not emit an edge**. There is no
partial `network_exchange` edge. A non-literal ADS target (a variable NetID) is
therefore not an edge — skip it without a warning, exactly as `0016` Q10 treats
unresolvable references.

`idx_edges_network_peer` is a partial index on `(network_peer_project, src) WHERE
kind = 'network_exchange'`, and `schema.py`'s `INDEX_PURPOSE` states its reason:
"acceptance criterion 7: partial index over network_exchange edges so 'which remote
project reads this symbol' is cheap." The impact query must match that shape.

# Cline Task Boundaries

| # | Task | Artifact | Next reads |
|---|---|---|---|
| 1 | `network_exchange.py` extraction | `backend/app/graph/network_exchange.py` | Task 2 |
| 2 | Tests incl. the impact traversal | `backend/tests/graph/test_network_exchange.py` | Task 3 |
| 3 | Evidence, pre-flight, push, watch, record | `docs/verification/evidence/m2-w5g-netexchange.txt`, ledger, `HANDOFF_TO_PLAN.md` | Plan |

- **Context budget:** 150K. **Split point:** 120K before Task 3.
- **Push ceiling: 1**, carried by Task 3. **Terminal state `ahead 1`, clean** (RC-4).
- **≤2 files per output.**

# Target Files

| Path | State | Written by |
|---|---|---|
| `backend/app/graph/network_exchange.py` | 17-line docstring stub | Task 1 |
| `backend/tests/graph/test_network_exchange.py` | To be created | Task 2 |
| `docs/verification/evidence/m2-w5g-netexchange.txt` | To be created | Task 3 |
| `docs/verification/PENDING_CI_RECORDS.md` | Exists, tracked | Task 3 |
| `HANDOFF_TO_PLAN.md` | Exists, tracked | Task 3 |

**Read-permitted / write-forbidden:** everything W5-F listed, **plus**
`backend/app/graph/builder.py` and `identity.py` (W5-F's output — consume it, do not
revise it). **Adding a `NetworkProtocol` or `NetworkDirection` member is a halt:**
those enums are frozen and mirror the JSON schema exactly.

**The fixture is W5-I's deliverable, not this block's.** W5-G unit-tests with
hand-built inputs. Do not author `testdata/` files here — §6 assumption (e) makes
fixture authorship S2 work and **W5-I** is the S2 row that owns it.

# Context Gathering

**CONSTRAINT:** no file over 50 lines read whole, except
`docs/decisions/0016-engine-resolution-contract.md` — read Q1, Q9 and Q10 at
minimum, since this block's edges ride the same phase-2 pass.

- `backend/app/graph/models.py` — `Select-String -Pattern 'class Network|class GraphEdge|_network_details_iff'`, ±25 lines.
- `backend/app/graph/schema.py` — `Select-String -Pattern 'idx_edges_network_peer|network_protocol'`, ±12 lines.
- `backend/app/graph/store.py` — `Select-String -Pattern '^    def (upsert_edges|query|subgraph)'`, ±25 lines.
- `backend/app/parsers/st_parser.py` — the `attrs` keys only; `ADSREAD` surfaces as a
  `calls` entry. `Select-String -Pattern '_extract_calls'`, ±15 lines.

# Execution Steps

## Task 1 — extraction

1.1 Three extractors, one per source, each returning candidates with **complete**
`NetworkDetails` or nothing (see the invariant above).

1.2 ADS literal extraction: only string/numeric literal NetID, port and symbol
arguments qualify. A variable argument yields no edge. State that distinction in the
module docstring.

1.3 `peer_project` uses the same vocabulary as the builder — `GraphNode.project`. A
peer project absent from the graph is still worth an edge in principle (§6 wants the
edge so an impact query can *name* the remote reader), **but** `edges.src`/`dst` are
FK-constrained to `nodes(id)`, so both endpoints must exist as node rows or the write
raises `GraphIntegrityError`. Record that as the known limitation and cover it in
Task 2 rather than working around the FK.

1.4 Emit through the builder's phase-2 pass (`0016` Q1) via `upsert_edges`, batched,
after nodes exist. **Do not add a store method.**

## Task 2 — tests

2.1 One test per source (NetVar / ADS / EtherCAT), asserting `protocol`, `direction`
and `peer_project` on the emitted edge.

2.2 The invariant, both directions: a `network_exchange` edge without details fails
validation; a `calls` edge *with* details fails validation.

2.3 Non-literal ADS target → no edge, no warning.

2.4 Peer project whose symbol has no node → no edge written, limitation recorded (1.3).

2.5 **The criterion-7 shape:** a symbol-rename impact query names the remote reader,
traversing inbound by `network_peer_project` — the shape `idx_edges_network_peer`
exists to serve. The full drill with real fixtures is **W5-I**; this is the unit
proof of the mechanism.

## Task 3 — Evidence, pre-flight, push, watch, record

Identical in structure to W5-F Task 4: nine-section evidence per
`docs/verification/EVIDENCE_TEMPLATE.md`; `scripts/preflight.ps1` run **to
completion** (never killed mid-run — DEF-21); ledger entry opened **before** the push
(RC-3); one push; exactly one blocking `gh run watch --exit-status` (RC-2, continuing
with `gh run view` polling if the 30-second tool timeout truncates it, with zero
observation gap); verdict recorded in a **local-only** commit (RC-4);
`HANDOFF_TO_PLAN.md` written.

# Model Execution & Switching Directive

**ACTION REQUIRED: set the Act model to Sonnet 5 (1M) and load
`Cline_Rules_Act_Mode_Architect.md`.** S2 row — Opus planned it, Sonnet implements
inside the frozen interfaces.

# Failure Protocol

- **Max retries:** 2 targeted fixes per failing gate, then hand off (§2.2 rung 2).
- **Halt conditions:** any edit to a frozen module (`models.py`, `schema.py`,
  `store.py`, `base.py`, `line_map.py`) or to W5-F's `builder.py`/`identity.py`;
  adding an enum member; emitting a partial `network_exchange` edge; authoring a
  `testdata/` fixture (W5-I owns it); any second push; weakening any gate; a
  determination `0016` does not make.
- **Split Protocol:** as W5-F — evidence §5/§6 marked `BLOCKED: <task> not executed.
  Reason: <reason>.`, no ledger entry opened if no push was attempted, completed work
  committed locally and unpushed, `HANDOFF_TO_PLAN.md` status `Blocked`.

# W5 Exit Criteria — this block does not close the wave

W5-J closes it. W5-G delivers S2-9; criterion 7's evidence file
(`m2-criterion-7-netexchange.txt`) is **W5-I's** artifact, not this block's.
