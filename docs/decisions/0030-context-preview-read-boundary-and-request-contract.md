# 0030 — P2-B: what the context preview may open, and what it may be asked for

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P2-B (lane `L1`; see decision 7)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's operator gate. The five questions
  `docs/plans/v1-slice/P2-B.md` gated were put in plain language with pros, cons, a real-world
  consequence and a named recommendation each, per `V1_SLICE_MASTER_PLAN.md` §11.4 and the
  precedent `0027`, `0028` and `0029` set. **Two answers came back changed rather than
  chosen** and are recorded below on their merits, not as ratifications: Q3 was answered
  "both, with a setting to switch" where the question offered three mutually exclusive
  options, and Q5 was answered against the executing session's recommendation. Answers are
  recorded verbatim in `docs/verification/evidence/m2-criterion-4-preview.txt`.
- **Scope:** `docs/decisions/` (this file only), `backend/app/context/**` (new),
  `backend/app/routes/context.py`, `contracts/schemas/ContextPreviewRequest.schema.json`
  (new), `contracts/openapi.json`, `backend/tests/`. **No new public method on**
  `backend/app/graph/store.py` — decision 3 is built entirely from `query` and `subgraph`,
  which are already frozen and already public. `backend/app/routes/ingest.py`,
  `backend/app/graph/**`, `backend/app/llm/**` and `backend/prompts/**` untouched.
  `frontend/**` frozen (`0018`) and untouched.
- **Amends:** `backend/tests/test_envelope_freeze.py`'s
  `test_declared_error_codes_are_each_deliverable` — see decision 6. Amends nothing else.
- **Related:** `0027` decision 5 (the read path this block turns from a stated future risk
  into live code), `0027` decision 3 (the typed-request precedent), `0027` decision 6 (the
  precedent for amending a declared-status pin), `0027` decision 7 (the projects-root
  containment rule reused here), `0026` decision 7 (the per-section `budget` field reserved
  for this block by name), `0026` decision 8 (envelope freeze), `0029` decision 1 (which
  constrains **credentials** in environment variables — see decision 4's boundary note),
  `0015` Q12 (`_check_repository_relative`, the write-side check that does not cover `..`),
  `0020` Decision 6 and `run-block` §5 (why decision 1 could not be taken in flight).

## Context

`P2-B` is the block that first turns parsed source code into material an external LLM will
read. `0027` decision 5 named that consequence a block in advance and built the ingest guard
against it, while conceding on its face that it was guarding a read path that did not yet
exist (`0027:174-180`). This block is that read path, which is why Q1 is safety-critical
rather than merely careful and why it takes this record whichever way it was answered.

Four facts were re-derived at the gate before anything was decided, and all four held.

1. **The route is a hardcoded literal.** `backend/app/routes/context.py` is 14 lines and
   returns `{"sections": [], "total_tokens": 0, "budget": 8000}` behind `payload: dict`. The
   `8000` is stub filler that no record ever decided.
2. **No source text is stored anywhere.** The `files` table (`graph/schema.py:103-113`) has
   no content column; `GraphNode` (`graph/models.py:235-247`) carries `span` — four integers
   in original-source coordinates — and `attrs`, which holds structured facts, never code.
   **Counting tokens for a code section therefore requires reading the file off disk.**
   There is no third option, which is what makes Q1 unavoidable rather than theoretical.
3. **The store's write-time path check does not reject `..`.** `store.py:311-325`
   `_check_repository_relative` refuses a leading `/`, any backslash, and a drive letter, and
   nothing else. `"../../secrets.txt"` passes it. So `node.file` is guaranteed *relative* and
   **not** guaranteed *contained*.
4. **Nothing writes `node_scores` outside tests.** `write_scores` and `top_scored_nodes` are
   both public and frozen (`store.py:889`, `:1324`) and `top_scored_nodes`'s docstring names
   context assembly as its caller — but `graph/pagerank.py` is a 16-line docstring-only stub,
   `W5-H.b` is `cut`, and the only callers of `write_scores` in the repository are
   `backend/tests/graph/test_store.py` and `backend/tests/graph/test_incremental.py`. On a
   freshly ingested project `top_scored_nodes()` returns `[]`.

## Decision 1 — the preview reads only inside the configured projects root, re-checked at open time (SAFETY-CRITICAL)

**Decision.** Every file the preview opens is resolved and containment-checked **at the
moment of opening**, against the same configured projects root that ingest uses. The check is
`graph/project_walk.py`'s existing containment rule, reused rather than reimplemented: both
sides `resolve()`d, symlinks and `..` collapsed before comparison, and the root itself
required to sit inside the process working directory (`0027` decision 7). A stored path that
resolves outside the root is **refused, not clamped and not skipped**: the request fails with
`400` and a stable error code, and the response never says whether the out-of-root path
exists.

**Reason.** Fact 3 is the whole argument. The write-side check the store performs guarantees
the stored path is relative; it does not guarantee it is contained, and `0027` decision 5
already drew that exact distinction in the other direction — that guard "protects the *rows*,
not the *filesystem*". A read boundary that does `Path.cwd() / node.file` and trusts the
write-time invariant is trusting something the write-time invariant does not assert. The
consequence is not wasted indexing, as it would have been on the ingest side: it is a file
outside the user's project being measured, selected, and ultimately sent to an external
model. That is an off-machine disclosure, and it is the reason this question sits on
`run-block` §5's halt-and-record list however reversible the code looks.

**Rejected: trusting the recorded path.** Faster and simpler, and it fails for a reason that
is already written down in this repository rather than a hypothetical one.

**Rejected: not reading files at all.** Nothing could go wrong, but the token counts would be
guesses, and `MILESTONE_2_MASTER_OUTLINE.md:359` — acceptance criterion 4 — asks that the
preview "respects a configured token budget". A budget respected against invented numbers is
not respected.

**Pinned by.** A test that plants a `..` path directly in the database, bypassing the route
entirely, and asserts the preview refuses with `400` and the path-rejected code — refused,
not clamped to the root and not silently dropped from the results. A second test asserts the
refusal message does not disclose whether the target exists.

## Decision 2 — the request is typed, and every field is optional

**Decision.** `/context/preview` gains a Pydantic request model with `extra="forbid"` and
`frozen=True`, every field defaulted, in the house shape `GraphQuery` established
(`store.py:120-135`). Its JSON Schema is **generated from the model**, never hand-written,
committed as `contracts/schemas/ContextPreviewRequest.schema.json`, and referenced from
`contracts/openapi.json` as a `requestBody`.

**Reason.** `/context/preview` was the last of the five journey routes still accepting an
unconstrained body; `0026` decision 8 froze the success envelopes and left the request half
explicitly owed, and `0027` decision 3 then discharged it for the other three routes. Doing
the same here closes the set rather than leaving the next block to inherit the same gap.
Every field being optional is what keeps `backend/tests/test_contracts.py:115` — which posts
`json={}` and asserts `200` — passing **unchanged**. Editing a passing test so that new code
fits it is the shape of mistake this repository keeps catching, and the all-optional shape
means there is nothing to edit.

**Pinned by.** `test_envelope_freeze.py`'s
`test_request_schemas_still_match_the_models_they_were_generated_from`, extended to a fourth
pair, which regenerates the schema from the model and fails on any drift; plus the untouched
`test_contracts.py:110-121`.

## Decision 3 — both selection strategies ship, switchable, most-connected-first by default

**Decision.** The request carries an optional selection (node ids) and an optional strategy.
The selection determines the **candidate pool**: given node ids, the pool is those nodes plus
their depth-1 neighbours; given none, the pool is the project's nodes up to the store's own
query cap. The strategy determines the **order** the pool is offered to the budget manager:

- `connected` (**the default**) — descending count of graph edges touching the node, ties
  broken by node id so the order is total and reproducible.
- `selected` — the requested ids first in the order given, then their neighbours, then the
  remainder by node id.

Both are computed from `GraphStore.query` and `GraphStore.subgraph` only. **No new public
method is added to `backend/app/graph/store.py`**, and no score is written anywhere.

**Reason.** The question offered three mutually exclusive options and the answer was "let's do
1 and 2, and if needed we can add a setting to change between the two". That is buildable
without the cost the question attached to option (b), and the reason is fact 11 of the brief:
`subgraph()` returns edges (`store.py:1143`) whereas `query()` deliberately does not
(`0027` decision 2), so a degree ordering over a seeded pool is reachable through reads that
are already frozen and already public. Only a whole-graph precomputed ordering would have
needed new store code, and that is not what this builds. The default follows the answer to
the follow-up: with nothing selected, leading with the code the rest of the project depends
on most is a useful first answer, where node-id order is an arbitrary one.

**What this does *not* do, stated so a later reader does not assume otherwise.** It does not
implement PageRank, it does not populate `node_scores`, and it does not call
`top_scored_nodes`. Fact 4 is the gap: that read exists, this block is its documented
intended caller, and nothing in the shipping product fills the table it reads. Wiring to it
would have produced a preview that returns nothing on every real project while passing all of
its own tests — a control that appears to exist, which is this repository's recurring failure
shape. The gap is **left open and named**, not silently inherited: `graph/pagerank.py` remains
a stub, `W5-H.b` remains `cut`, and a persisted whole-graph ranking remains unowned work.

**Pinned by.** A test asserting the two strategies produce different orders on the same
fixture; a test asserting `connected` is what an omitted strategy resolves to; and a test
asserting each order is byte-identical across two identical calls.

## Decision 4 — the budget comes from the request, with an environment-variable default and a reserved output buffer

**Decision.** The active budget is the request's value when it supplies one. When it does
not, it is read from an environment variable, and when that is unset or unusable it falls
back to a named module constant. A reserved output buffer — a named constant inside
`BLUEPRINT_V2_4.md:100`'s 5–10% band — is subtracted from the active budget before any
section is filled, so the reported `budget` is what the input may occupy and never the whole
window.

**Reason.** Acceptance criterion 4's wording is "respects a **configured** token budget", and
a request-supplied number satisfies that almost word for word while keeping the route
answerable with nothing configured at all — which matters on a tool whose defining property
is that it works offline. The environment variable is the answer to "ensure there's an option
somewhere to manually configure it": it is the mechanism this project already uses for the
projects root, the data directory and the session token, so it invents nothing. A settings
file was rejected for the opposite reason — no settings file exists, and inventing a
configuration mechanism here would oblige every later block to keep it consistent.

**Boundary note, so this is not misread as contradicting `0029`.** `0029` decision 1 forbids
reading a provider **credential** from an environment variable. A token budget is not a
secret; it discloses nothing if observed, and nothing in `0029` reaches it. The two decisions
are consistent.

**Known limitation, recorded rather than discovered later.** `BackendSupervisor.cs:102-103`
forwards exactly two environment variables to the backend — `AUTOMATIONAI_DATA_DIR` and
`AUTOMATIONAI_IPC_TOKEN` — and `frontend/**` is frozen (`0018`), so a new variable is not
forwarded by that launcher. This does not bite in the v1.0 slice, where the WPF client is
frozen out and the backend is launched directly, and the request field works regardless. It
is the same gap `P2-A` side-stepped by placing its store under the already-forwarded data
directory, and it is real for any later block that needs a new variable to reach a
supervisor-launched backend.

**Rejected: taking the budget from the configured model's context length.** More correct in
the long run and the blueprint's intent, but it makes the preview unanswerable until a model
profile exists. A later block makes it true by changing one default, and this decision is
what leaves that door open.

**Pinned by.** Tests asserting a small budget and a large budget produce different
included/excluded splits on the same input; that `total_tokens` never exceeds the active
budget; that the reserved buffer is excluded from the fillable amount; and that an omitted
budget resolves to the environment variable when set and to the constant when not.

## Decision 5 — all six blueprint sections are emitted, three of them structurally empty

**Decision.** The preview emits all six categories `BLUEPRINT_V2_4.md:100` names. The three
with no producer in v1.0 — verification feedback, retrieved chunks, and conversation history
— are emitted with `token_count: 0` and empty `included`, `excluded` and `masked` arrays.

**Reason.** This was answered against the executing session's recommendation, and the
operator's stated ground is that showing the full shape of the assembled context is worth
more than hiding the parts that are not built yet. That is a legitimate product call and it
is theirs to make. The recommendation against it was that a permanently empty section has the
same outward shape as a control that appears to exist — the failure `DEF-24` and `0023` both
turned on. The mitigation is documentary rather than structural: the module docstring, this
record, and the section constants themselves state which three have no producer in v1.0 and
which record deferred them, so a reader who finds them empty finds the reason in the same
breath. **An empty section here means "not built in this version", never "nothing matched".**

**`masked` is empty on every section, including the ones that do have producers.** Masking is
suspended to v1.1 (`V1_SLICE_MASTER_PLAN.md:105`, "ship the error envelope instead") while
the field stays `required` in the frozen item schema (`0026`). That emptiness is honest and
is not a stub awaiting completion in this block.

**Pinned by.** A test asserting exactly six sections in a fixed order, that the three
deferred ones are empty, and that the whole bundle validates against the frozen
`ContextBundle.schema.json`.

## Decision 6 — the per-route `400` pin is amended to name this route, not weakened

**Decision.** `test_declared_error_codes_are_each_deliverable` in
`backend/tests/test_envelope_freeze.py` asserts `with_400 == {("/ingest", "post")}`. It is
amended to `{("/ingest", "post"), ("/context/preview", "post")}`. It remains an exact-set
equality.

**Reason, including the correction it carries.** `docs/plans/v1-slice/P2-B.md:52-54` states
that the global declared-status set already contains `400` "so adding one here does not trip
that pin". That is true of the pin it cites — `test_declared_status_codes_are_exactly_the_0027_set`
— and **false of the repository**, because a second pin in the same file constrains `400`
*per route* and does fire. The brief was wrong on the mechanism; the correction changes
nothing about what is built, because decision 1's refusal path requires a `400` and the
brief's own exit criterion 7 demands it.

Amending rather than deleting is the form `0027` decision 6 already used on this pin's
sibling, whose docstring records the principle: "It is amended, not weakened. The set is
still pinned exactly, so the next block to add a code meets the same tripwire. What changed
is the set, and it changed in a record." The same three conditions hold here. The set stays
exact, so the next block to declare a `400` still meets the tripwire. The new member is
genuinely deliverable, which is the property the test exists to protect — decision 1's own
pin produces that `400` from a live route. And the change is recorded here rather than made
quietly in a diff.

The neighbouring assertion `with_body <= with_422` needs no change: `/context/preview`
already declares `422` (`contracts/openapi.json:406`), so gaining a `requestBody` under
decision 2 satisfies it as it stands.

**The error code itself.** The refusal uses a context-scoped code rather than reusing
`routes/ingest.py:37`'s constant, whose *value* is `ERR_INGEST_PATH_REJECTED`. Sending an
ingest-named code from a preview would misdescribe the failure to any client that switches on
it, and `ErrorEnvelope.schema.json` types `code` as an unconstrained string with no enum, so
a distinct value breaks no frozen contract. The brief's instruction to use "the existing
`ERR_PATH_REJECTED` code" is read as naming the *concept* — a stable, path-rejection code at
a route boundary raising `APIException` with `400` — which is what this implements.

## Decision 7 — the lane contradiction is recorded, and the stricter label is honoured

**Decision.** This block is worked as lane `L1`: strictly serial, single writer, no subagent
fan-out into writes.

**Reason.** `V1_SLICE_MASTER_PLAN.md:272` places `routes/context.py` in `L3`, while `:270`
scopes `L1` to `backend/app/graph/**` and `routes/ingest.py` only — yet `PROGRESS.md:85` and
the plan's own block table at `:1045` both label this row `L1`. The document contradicts
itself. Honouring the stricter label costs nothing here (nothing else is running, and no
helper agents were authorised at this block's gate), and both readings route the design work
to Opus, so the contradiction gates nothing. It is recorded so the next reader does not
rediscover it. Under decision 3 no write lands under `backend/app/graph/**` at all, which
makes the question moot for this block specifically without resolving it for the plan.

## Consequences

- The preview is honest offline and with nothing configured: no credential, no endpoint, and
  no model profile is required to answer, because `LLMProvider.count_tokens` needs only text
  (`llm/provider.py:158`).
- The token values on this route become contract-visible through this block's envelope, which
  is what `0029:241` handed here by name. If a later block replaces the chars/3.5 heuristic
  with a real tokenizer, the numbers a client sees change while the schema does not.
- `0027` decision 5's threat model stops being prospective. From this block on, a defect in
  the read boundary is an off-machine disclosure, and decision 1's pin is the only automated
  thing standing in front of it.
- The standing ProcMon-replacement obligation (`0017`; `PROGRESS.md`) gains a second
  interested party: this block adds a **read** path over arbitrary stored paths, where that
  obligation is written about writes. The obligation is unchanged and still unowned.
- Three sections ship permanently empty for the v1.0 slice. Whichever block builds the
  verification agent, retrieval or history is the one that fills them, and no block owns that
  today.
