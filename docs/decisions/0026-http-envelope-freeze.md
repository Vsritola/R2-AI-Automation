# 0026 — W7-PRE: the HTTP request/response envelope freeze

- **Status:** Accepted
- **Date:** 2026-08-13
- **Block:** P1-E (lane `PLAN`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-13, at this block's B2 operator gate, presented with
  one question per fork and the machine census below. Nine questions, nine separate
  answers, recorded verbatim in
  `docs/verification/evidence/m2-p1e-envelope-freeze.txt` §B2.
- **Scope:** `docs/decisions/` (this file only), `contracts/openapi.json`,
  `contracts/schemas/`, and `backend/tests/`. **No `backend/app/**` changes.** This record
  freezes a contract; it does not wire a route. `backend/app/graph/**` and
  `backend/app/routes/**` are untouched by the block that authored it.
- **Discharges:** `0010-graph-and-parser-contract-freeze.md` **Residual** (lines 351–363),
  which deferred the HTTP envelopes for `/graph/query`, `/graph/subgraph`,
  `/context/preview` and `/ingest` to "the §3 conformance sweep", under the hard
  constraint "**the envelope half must land before W7**". On today's board W7 is `P1-F`,
  and this record is what that constraint names. `0010` is **not** back-edited — the house
  convention `0024` and `0025` both followed.
- **Implemented by:** this block for `contracts/**` and the pins; the error half is owed
  by `P1-F` (decision 8 below).
- **Related:** `0010` (the mandate, and the two recorded stricter-producer asymmetries),
  `0017`/`0018` (what is descoped and what is frozen), `0019` (why this block pushes
  nothing), `0023`/`DEF-29` (the failure shape this record is written against: a control
  that exists in a document and not in the machine).

## Context

`P1-B` was executed specifically to hand this block a finished decision set. Its evidence
(`docs/verification/evidence/m2-p1b-schema-gap.txt` @ `a564281`, 853 lines) classified all
19 `additionalProperties: false` declarations in `contracts/schemas/` as 5 PINNED-REAL,
2 PINNED-VACUOUS and 12 DORMANT, found **zero** hard field gaps against current
producers, and handed forward seven undetermined questions. Two more were found by
inspection while authoring this block's brief. All nine are answered below.

The five journey routes are **still stubs** at this record's commit, and that shapes every
pin in it. `/graph/query` and `/graph/subgraph` return hardcoded `{"nodes": [], "edges": []}`;
`/context/preview` returns a hardcoded literal; `/ingest` and `/generate` return a real
`JobModel`. All five take `payload: dict`, so **no request body is schema-constrained
anywhere**. A live-route test against a stub is a vacuous pin — `P1-B` proved the two
existing `/graph/*` contract tests iterate over empty arrays and pass while asserting
nothing. Every pin this record claims therefore uses the **schema-level non-empty
round-trip** pattern established at `test_models_contract_parity.py:273-305`, which
validates a real populated instance without needing a live route, and stays valid after
`P1-F` wires the store.

## What is frozen

The response envelopes of the five journey endpoints:

| Endpoint | Success | Envelope | Constraint lives in |
|---|---|---|---|
| `POST /ingest` | `202` | `Job` | `contracts/schemas/Job.schema.json` |
| `POST /generate` | `202` | `Job` | `contracts/schemas/Job.schema.json` |
| `POST /graph/query` | `200` | `GraphResult` (new, decision 1) | `contracts/schemas/GraphResult.schema.json` |
| `POST /graph/subgraph` | `200` | `GraphResult` (new, decision 1) | `contracts/schemas/GraphResult.schema.json` |
| `POST /context/preview` | `200` | `ContextBundle` | `contracts/schemas/ContextBundle.schema.json` |

Plus `GET`/`POST /settings` `200` by decision 6, whose constraint is declared inline in
`contracts/openapi.json` (lines 64 and 93).

`401` on all of the above is `ErrorEnvelope` and is **unchanged by this record** — see the
safety note under decision 8.

Every `$ref` in `openapi.json` is two-hop: `#/components/schemas/X` resolves to a
`components.schemas` entry that is itself `{"$ref": "./schemas/X.schema.json"}`. The
constraint therefore always lives in the external file, never inline, with the single
exception of `/settings`.

## The nine decisions

### Decision 1 — the `{nodes, edges}` wrapper gets its own schema file

**Question.** `0010`'s Residual defers the `/graph/*` response envelope here. It was
declared *inline* in `openapi.json` at both graph paths with **no `required` array and no
`additionalProperties`**, and no standalone wrapper schema existed under
`contracts/schemas/`. Nothing tested it.

**Decision.** Promote it to `contracts/schemas/GraphResult.schema.json`: `nodes` and
`edges` both **required**, items `$ref`-ing `GraphNode.schema.json` and
`GraphEdge.schema.json`, `additionalProperties: false`. Both graph paths in
`openapi.json` now `$ref` `#/components/schemas/GraphResult`, and a matching
`components.schemas.GraphResult` entry points at the file.

**Reason.** It is the only option that can carry a real pin. A standalone file can be
loaded and validated exactly as `GraphNode`/`GraphEdge` already are; an inline `openapi`
block cannot be loaded by any existing test helper, and duplicating the definition across
two paths invites the two copies to drift. This is also the first cross-file `$ref` in
`contracts/schemas/` — resolution is handled in the pin by a `referencing` registry over
the schemas directory, recorded here so the next author does not think it accidental.

**Citation.** `0010` Residual lines 353–354 (the deferral) and 361 (the hard constraint);
`P1-B` `[B4-GAP-LIST]` "NOT bucket-4" item 1 (the wrapper has no schema anywhere).

### Decision 2 — `GraphEdge.network_details` forbids extras in the schema

**Question.** The `NetworkDetails` model sets `extra="forbid"`; the subschema declared no
`additionalProperties`. `0010` §2 is titled "**Two** stricter-producer asymmetries" and
its two rows are EvidenceRef-EXTRAS and NetworkDetails-**REQUIRED**. NetworkDetails-*extras*
is a third asymmetry no line of `0010` names.

**Decision.** Add `"additionalProperties": false` to the `network_details` subschema.

**Reason.** Tighten the contract to match the producer rather than document a third
asymmetry. There is exactly one producer and it already forbids extras, so the schema was
simply behind the code; closing the gap removes the question instead of enlarging the list
of things a reader must look up. Extending a frozen record's enumerated list by its
rationale would have been interpretation, not citation — which is why `P1-B` handed it
here rather than deciding it.

**Citation.** `0010` §2 lines 50–55 (the two rows, and what they do not cover); `P1-B`
`[B3-ADJUDICATION]` 2 (UNDETERMINED, handed to P1-E).

### Decision 3 — `GraphEdge.evidence[].span` is brought level with `GraphNode.span`

**Question.** One physical `Span` model maps to two subschemas that disagree.
`GraphNode.span` declares `additionalProperties: false` and minimums
`start_line: 1, start_col: 0, end_line: 1, end_col: 0`. `GraphEdge.evidence[].span`
declared **neither**.

**Decision.** Add `"additionalProperties": false` and the same four minimum bounds to
`GraphEdge.evidence[].span`.

**Reason.** The producer already enforces both at this position —
`test_models_contract_parity.py:262-270` proves the model rejects `start_line=0` and
`start_col=-1` wherever a `Span` appears. Only the schema was behind. The strictness at
this position was previously *forced by model reuse* rather than *chosen by a record*;
after this decision it is chosen.

**Note.** `GraphEdge.evidence[]` itself stays permissive. That one **is** decided — `0010`
line 54 names exactly it, with the rationale "a stricter producer against a permissive
contract is always safe; a silent divergence is not". This record does not disturb it.

**Citation.** `0010` line 54 (what is already decided, and its boundary); `P1-B`
`[B3-ADJUDICATION]` 3 (UNDETERMINED, both axes, handed to P1-E).

### Decision 4 — `ErrorEnvelope.detail` is present-and-possibly-null on the wire

**Question.** `backend/app/errors.py` dumps the envelope **without** `exclude_none`, so the
wire carries `"detail": null`. The schema's untyped `detail` accepts null, so this is valid
today. `0010`'s "optional fields are absent, never null" rule is stated **for the graph
models only**.

**Decision.** `detail` is **always present** on an `ErrorEnvelope`, and is `null` when
there is no detail. `0010`'s absent-never-null rule stays **scoped to the graph models**
and is not generalised to envelopes. No code change and no schema change follows from this
decision.

**Reason.** Both forms are valid and a consumer treats them identically; what was missing
was a decision, not a behaviour. Choosing the behaviour the code already has closes the
question with zero owed obligation. The alternative — generalising the rule — would have
required editing `backend/app/errors.py` at **two** call sites (lines 52 and 76), a file
this block is forbidden to write, and would have left contract and code disagreeing until
some later block ran.

**Citation.** `0010`'s rule scope; `P1-B` `[SESSION JUDGEMENT]` 3 and `[B4-GAP-LIST]`
("uniformity is P1-E's call"); `errors.py:52` and `errors.py:76` re-derived at this
block's B0 — `P1-B` and this block's own brief each named only line 52.

### Decision 5 — the five dormant schemas are excluded from the freeze, with a wake condition

**Question.** `Requirement`, `VerificationReport`, `SitlTestCase`, `SitlResult` and
`TraceabilityMatrix` carry 12 of the 19 `additionalProperties: false` declarations, have
**no producer anywhere in `backend/app`**, no owning board row, and are **not** descoped by
`0017`. `P1-B`'s operator answer was "Park with reason"; the exclusion text was left to
this record.

**Decision.** All five are **outside this freeze**. Specifically:

1. The files **stay** in `contracts/schemas/`. Nothing is deleted.
2. They are excluded because **this freeze covers only shapes that have a real producer.**
   Freezing an untested shape with no producer would assert a guarantee nobody can check —
   the same failure shape as `0023`'s deleted `success` requirement and `DEF-29`'s absent
   OPEN-ledger rule.
3. `backend/tests/test_contracts.py`'s `ALL_SCHEMA_FILES` **keeps naming all ten**, so its
   parses-as-valid-JSON check stays true and untouched.
4. **Wake condition.** Any future block that begins producing one of these five must take
   its **own decision record first**, freezing that shape on the same terms as this one.
   A block may not adopt a dormant schema by simply importing it.

**Reason.** Item 4 is the substance. Parking without a wake condition is how an unreviewed
shape gets adopted silently three blocks later and is then treated as frozen because it
has been on disk for months.

**Citation.** `P1-B` `[B2-OPERATOR]` A2 "Park with reason", and `[SESSION JUDGEMENT]` 5
(dormant, not descoped — `S1b` exit 1 with no stdout is the passing result proving no
producer).

### Decision 6 — the freeze reaches `/settings`, and pins it

**Question.** `/settings` is not one of the five journey endpoints, but its `GET` and
`POST` `200` responses carry the **only two** `additionalProperties: false` declarations in
`openapi.json` (lines 64 and 93). `P1-B`'s operator answer routed them to "P1-E's surface".
They were weakly pinned: `test_contracts.py:134-164` asserts the two response keys are
present but never validates the response against the inline schema.

**Decision.** `/settings` `GET` and `POST` `200` are **in** the freeze. Their inline schema
is unchanged — it already declares `required: ["api_version", "settings"]` and
`additionalProperties: false`. What this block adds is the **missing pin**: a test that
validates the real live response against that inline schema.

**Reason.** The declaration was decorative — an assertion that two keys exist proves
nothing about extras rejection or about `api_version`'s type. Converting it to an enforced
rule costs one test and is the whole reason `P1-B` routed it here rather than closing it.

**Citation.** `P1-B` `[B2-OPERATOR]` A1 "P1-E's surface"; `openapi.json` lines 64 and 93
(census re-derived at this block's B0, native and cmdlet, both counts 2).

### Decision 7 — a per-section `budget` field is reserved now

**Question.** `P1B-GAP-PROJ-1`. The `ContextBundle` `sections[]`-item is frozen as
`{name, token_count, included, excluded, masked}` with `additionalProperties: false`, and
has **never been exercised** — `sections` is always `[]` in the stub. `P2-B` promises
"per-category budgets" and the item shape has **no home for one**. `P2-B` has no brief yet.

**Decision.** Add an **optional** `budget` (`integer`, `minimum: 0`) to the
`sections[]`-item, documented in the schema as reserved for `P2-B`'s per-category budget.
It is **not** added to the item's `required` array.

**Reason.** Asymmetric costs. If `P2-B` never puts a budget on the wire the field costs
nothing — it is optional, and payloads that omit it still validate. If `P2-B` does need it
and the field is absent, `P2-B` must amend a frozen contract that three lanes have already
hardened against. Safe to add here because **no Pydantic model produces `ContextBundle`** —
the route returns a literal — so there is no producer/schema parity to break.

**Citation.** `P1-B` `[B4-GAP-LIST]` `P1B-GAP-PROJ-1` (PROJECTED and UNCERTAIN, owner
P1-E); the `sections[]`-item shape re-derived at this block's B0.

### Decision 8 — the freeze covers success envelopes; the error half is owed by `P1-F`

**Question.** `openapi.json` declares only `200` (×9), `202` (×7), `401` (×15) and `404`
(×2). **There is no `400`, no `422` and no `500` anywhere in the file.** All five journey
routes take `payload: dict`, so FastAPI's default **`422`** is reachable on every one of
them while being declared on none — and FastAPI's native `422` body is **not**
`ErrorEnvelope`-shaped.

**Decision.** This freeze covers the **success envelopes**, plus the `401` and `404`
entries exactly as they already stand. `400`, `422` and `500` are **deliberately not
declared** by this record. `0026` states the position plainly so no consumer infers a
guarantee that does not exist:

1. FastAPI's default `422` is reachable on all five journey endpoints today.
2. Its body does **not** match `ErrorEnvelope`.
3. **`P1-F` owns the error half** — it is the block that wires the routes and therefore the
   first block able to make a declared error response true.

**Reason.** Declaring `422 → ErrorEnvelope` now would put a false statement into a frozen
contract: the application does not produce that shape, and `P1-G` would build error
handling against a promise nothing keeps. That is precisely the "control exists in a
document and not in the machine" failure this repo has now hit three times
(`DEF-24`, `DEF-29`, `0023`). A "provisional" entry inside a *frozen* contract is a
contradiction in terms. Recording the gap honestly, with a named owner, is what lets
`P1-F` start from this record alone.

**⚠ Safety-critical boundary.** `401` appears 15 times and is **untouched** by this
record — nothing here changes what `401` means, when it fires, or how the token is
checked. `CLAUDE.md` and `run-block` §5 place auth/token on the halt-and-record list
however reversible an edit looks; any change to `401` semantics requires its own decision
record, not this one.

**Citation.** Status-code census re-derived at this block's B0, twice — the JSON probe
(`P1E-3`) and a quote-free `git grep` (`P1E-B0-7`, exit 1 with no stdout on `422`/`500`,
which **is** the passing result for that claim); `run-block` §5; `CLAUDE.md`
safety-critical surfaces.

### Decision 9 — `/generate` is frozen on the board row's authority, and the record says so

**Question.** `0010`'s Residual defers **four** endpoints — `/graph/query`,
`/graph/subgraph`, `/context/preview`, `/ingest`. The `PROGRESS.md` row names **five**.
`/generate` has no deferral record behind it; only the row.

**Decision.** `/generate` **is** in the freeze, and this record states explicitly that its
authority is the `P1-E` board row, **not** `0010`'s Residual.

**Reason.** It shares the `Job` envelope with `/ingest` byte for byte, and `P2-A` and
`P2-D` will harden against it; excluding it would leave a hole in the surface three lanes
are told to build on. The point of the decision is the *attribution* — a later reader who
checks `0010` for `/generate`'s mandate will not find one, and this sentence is what stops
that becoming an hour's archaeology.

**Citation.** `0010` Residual lines 353–354 (the four); `PROGRESS.md` P1-E row (the five).

## What each envelope is pinned by

Stated with its reach, in the same sentence as the claim — "pinned" without "by what,
against what payload" is the sentence `P1-B` spent a block correcting.

| Envelope | Pinned by | Against what payload | Reach |
|---|---|---|---|
| `Job` (`/ingest`, `/generate`) | `test_contracts.py:46-57` | a **real** `JobModel` serialized by the live app | **REAL but INDIRECT** — exercised at `POST /jobs/dummy`; **no test posts `/ingest` or `/generate`** (re-derived at B0, exit 1 with no stdout). `P1-F` owes the direct pin. |
| `GraphResult` (`/graph/query`, `/graph/subgraph`) | `test_envelope_freeze.py`, decision-1 pins | a **non-empty** `{nodes:[node], edges:[edge]}` built from the real models | **REAL, schema-level.** Not a live-route test: both routes are stubs returning `[]`, and the existing live tests at `test_contracts.py:103-106` and `126-129` are **vacuous** until `P1-F` wires the store. |
| `GraphNode` / `GraphEdge` items | `test_models_contract_parity.py:273-305` | non-empty model-built instances, both edge shapes | **REAL** (pre-existing, unchanged by this record). |
| `ContextBundle` top level | `test_contracts.py:74-85` | the live `200` | **REAL for the three top-level fields only.** |
| `ContextBundle` `sections[]`-item | `test_envelope_freeze.py`, decision-7 pins | a **non-empty** section, with and without the reserved `budget` | **REAL, schema-level, new in this record.** Previously **never exercised** — `sections` is always `[]`. |
| `ErrorEnvelope` | `test_contracts.py:60-71` | a live `404` | **REAL.** Decision 4's `detail: null` form pinned by the decision-4 pin. |
| `/settings` `200` | `test_envelope_freeze.py`, decision-6 pin | the live `GET` and `POST` `200` | **REAL, new in this record.** Previously key-presence only. |

**Frozen and explicitly UNPINNED:** nothing. Every envelope in the freeze surface above
carries a named pin. What is *not pinned* is what is also *not frozen* — the error half
(decision 8), and the request bodies, which are `payload: dict` on all five routes and
therefore constrained by nothing. Both are named as owed rather than left silent.

## Consequences

- **`P1-F`** may wire `/graph/*` to the store against `GraphResult.schema.json` and must
  make the two vacuous live tests real once it does. It **owns the error half** (decision
  8) and owes the direct `/ingest` and `/generate` pins.
- **`P1-G`** may build the UI against this record alone. It should expect `detail` to be
  present-and-possibly-null (decision 4) and must **not** assume a declared
  `422`/`400`/`500` envelope exists (decision 8).
- **`P2-A`/`P2-D`** harden against the `Job` envelope for `/generate` on this record's
  decision 9.
- **`P2-B`** has a reserved `budget` field on the section item (decision 7) and is not
  obliged to use it.
- Any block waking a dormant schema takes its own record first (decision 5, item 4).

## Corrections to the record this block inherited

Re-derived at B0; reality wins over the brief, and the differences are recorded so the
next session does not re-derive them a third time. Full transcripts in the evidence file.

1. `contracts/openapi.json` declares **15** paths, not nine. The brief's nine came from
   `P1-B`'s census grep, whose pattern matched six names only; `/health`, `/verify`,
   `/repair`, `/sitl/deploy`, `/sitl/run` and `/shutdown` were never in the list.
2. The file is **466 lines**, not 1,048. The byte count (14,048, CRLF on disk) is correct;
   the line figure appears to be a digit-carry from it.
3. `exclude_none` is absent at **two** `model_dump()` call sites in `errors.py` — lines 52
   **and 76**. Both `P1-B` and this block's brief named only 52.
4. `openapi.json` contains **three** `required` **arrays** (`/settings` `GET` and `POST`
   `200`, `/shutdown` `202`), not five. The other two hits are `"required": true` booleans
   on `/jobs/{id}` path **parameters** — a different construct.

None of the four changes any of the nine decisions.
