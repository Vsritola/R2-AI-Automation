# Block P2-B — the Context Budget Manager and `/context/preview`

`PROGRESS.md:85`. Lane **L1** (but see finding 12). `dep:P1-F` (done). Row text, verbatim:

> W7-B: Context Budget Manager core + /context/preview. Per-category budgets,
> stable-prefix ordering, greedy fill on AST boundaries, honest included/excluded

Brief authored 2026-08-14 at `6cc8fe3`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the
gate that authorised this brief.

This is the block that **turns parsed source code into material an external LLM will
read**. `0027` decision 5 named that consequence in advance and built the ingest guard
against it (`0027:174-180`). Read §"The five questions" before writing any code; **Q1 is
safety-critical** (`run-block` §5, path guards) and gates every line that opens a file.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-B` runs its
`LOCAL-ONLY` path: preflight, evidence, tick, one commit. No ledger entry, no CI watch.
Run `-WhatIf` first and read the **mode line**; halt if it prints `PUSH` or `HALT` when you
expected `LOCAL-ONLY`.

# Model routing

Both readings of the lane contradiction in finding 12 converge on the same answer, which
is why that contradiction does not gate this block. `V1_SLICE_MASTER_PLAN.md:898` routes
**L1 ingest → Opus**; `:900` routes **L3 LLM → Sonnet, "Opus for the budget-manager design
only"** — and the budget manager is this row. Either way the design work is Opus.

# Target files

**Creates:**

- `backend/app/context/__init__.py` and `backend/app/context/budget.py` — the manager.
  Location is Q2-adjacent and settled in §"Decidable in flight"; do not put it under
  `backend/app/graph/**` unless Q3 lands on option (b).
- `contracts/schemas/ContextPreviewRequest.schema.json` — **only if Q2 lands on a typed
  request**, and generated from the model, never hand-written (`0027` decision 3; pinned by
  `test_envelope_freeze.py:503`).
- `backend/tests/test_context_budget.py` — the manager's unit tests.
- `backend/tests/test_context_preview_route.py` — the route's tests. One file for both is
  acceptable; pick one layout and do not create both.
- `docs/decisions/0030-*.md` — the record Q1 requires (next free number is `0030`).

**Modifies:**

- `backend/app/routes/context.py` — currently a five-line hardcoded literal.
- `contracts/openapi.json` — a `requestBody` entry and, if Q1's refusal path needs it, a
  `400` on this route. The global declared-status set already contains `400`
  (`test_envelope_freeze.py:500`), so adding one here does not trip that pin — **adding any
  code outside `{200, 202, 400, 401, 404, 422, 500}` does**, and that is a halt.
- `backend/tests/test_contracts.py` — **only if Q2 lands on required request fields.** See
  finding 6; this is a gate-weakening risk and is called out deliberately.

**Explicitly out of scope and unmodified:**

- `backend/app/graph/store.py` — no new public method unless Q3 lands on option (b), in
  which case the identifier must be named in the answer before it is written
  (`run-block` §5; `V1_SLICE_MASTER_PLAN.md:576` mechanises this one).
- `backend/app/routes/ingest.py`, `backend/app/graph/builder.py`,
  `backend/app/graph/project_walk.py` — read and reuse, do not edit. If the Q1 guard needs
  a helper that does not exist, that is a new function in the **new** module, not an edit
  to L1's existing writer surface.
- `backend/app/llm/provider.py` — P2-A's, closed. `count_tokens` is consumed, not changed.
- `backend/prompts/**` (P2-C), `backend/app/routes/generate.py` (P2-D).
- `backend/app/ui/**` — P1-G's page does not reference context or preview at all (grep for
  `context|preview|sections` over `backend/app/ui` → no matches). Nothing to update.
- `frontend/**` (frozen).

---

# Facts this brief already resolved — do not re-derive

Each was derived at authoring against `6cc8fe3`. Re-derive anything a decision turns on;
these are here to save the block a sweep, not to be trusted blind.

1. **The route is a hardcoded literal.** `backend/app/routes/context.py` is 14 lines and
   returns `{"sections": [], "total_tokens": 0, "budget": 8000}` with `payload: dict`. The
   `8000` is not a decision anyone recorded — it is stub filler, and Q4 replaces it.

2. **The response envelope is frozen and tight.** `contracts/schemas/ContextBundle.schema.json`:
   top level requires `sections`, `total_tokens`, `budget` under
   `additionalProperties: false`; each `sections[]` item requires
   `{name, token_count, included, excluded, masked}` under `additionalProperties: false`,
   plus the **optional** `budget` that `0026` decision 7 reserved for this block by name
   (`0026:210-228`). `included`/`excluded`/`masked` are `array of string` — the schema does
   **not** say what the strings are. `0026`'s own pin uses node ids
   (`test_envelope_freeze.py:420-425`: `"included": ["plc:pou:fb_pump"]`). **Follow that
   pin**; it is the only existing statement of the intended vocabulary.

3. **The success envelope is pinned twice.** `test_envelope_freeze.py:576` asserts
   `/context/preview`'s `200` schema is exactly `{"$ref": ".../ContextBundle"}`;
   `test_contracts.py:110-121` validates a live response against the schema. Neither may be
   weakened.

4. **`masked` is required on every section, and masking is out of scope.**
   `V1_SLICE_MASTER_PLAN.md:105` suspends "Observation masking, compaction trigger, OOM
   shrink-and-retry" to v1.1 — "ship the error envelope instead". The field is still
   `required` in the frozen item. So every section this block emits carries `"masked": []`,
   and that emptiness is **honest**, not a stub. Say so in a docstring so a later reader
   does not "fix" it.

5. **`payload: dict` on this route is unfrozen, and `0027` set the precedent for typing
   it.** `0026` decision 8 froze success envelopes only and named the request half as owed.
   `0027` decision 3 (`:113-129`) then typed `/graph/query`, `/graph/subgraph` and
   `/ingest`, each gaining a `contracts/schemas/*.json` file and an `openapi.json`
   `requestBody`. `/context/preview` is the **last** of the five journey routes still
   untyped. `contracts/schemas/` holds 14 files today; `GraphQuery.schema.json`,
   `SubgraphRequest.schema.json` and `IngestRequest.schema.json` are the models to copy.

6. **`test_contracts.py:115` posts `json={}` and asserts `200`.** Any request model whose
   fields are not all optional-with-defaults turns that into a `422` and forces an edit to
   an existing passing test. `GraphQuery` (`store.py:120-135`) is the house answer: every
   field defaulted, `extra="forbid"`, `frozen=True`, so `{}` validates and an unknown key is
   rejected rather than ignored. **Prefer the shape that leaves that test untouched.**

7. **No source text is stored anywhere.** The `files` table (`graph/schema.py:103-113`)
   holds `path, project, content_hash, parser_name, parser_version, stage, indexed_at,
   line_map_json` — **no content column**. `GraphNode` (`graph/models.py:235-247`) is
   `{id, kind, name, domain, project, file, span, attrs}`; `span` is four integers in
   original-source coordinates and carries no text. `attrs` (built by
   `st_parser._collect_member_attrs`, `:398-443`) holds pragmas, direct addresses, std-FB
   instances, vars, calls, writes, reads — **structured facts, never the code**.

   **Therefore: counting tokens for a code section requires reading the file off disk.**
   There is no third option, and that is what makes Q1 unavoidable rather than theoretical.

8. **The path guard this block needs already exists — one directory away, in lane L1.**
   `graph/project_walk.py:77` `resolve_projects_root()` and `:108` `resolve_project_dir()`
   refuse an unset root, a backslash, a POSIX-absolute or drive-lettered path, a `..` or
   symlink escape (both sides `resolve()`d), and a root outside the process working
   directory (`0027` decision 7). Refusal is `ProjectPathRejectedError` → `400` with
   `ERR_PATH_REJECTED` at the route boundary (`routes/ingest.py:103-110`). That is the
   pattern to reuse, and `backend/app/errors.py`'s `APIException` is the mechanism.

9. **The store's own path check does NOT reject `..`.** `store.py:311-325`
   `_check_repository_relative` refuses a leading `/`, any backslash, and a drive letter —
   and nothing else. `"../../secrets.txt"` passes it. So `node.file` is guaranteed
   *relative*, **not** guaranteed *contained*. A read boundary that does
   `Path.cwd() / node.file` and trusts the write-time invariant is trusting something the
   write-time invariant does not assert. `0027` decision 5 already drew this exact
   distinction for ingest — that guard "protects the *rows*, not the *filesystem*"
   (`0027:170-172`). Q1 is the same sentence one block later, in the read direction.

10. **Nothing writes `node_scores` outside tests.** `write_scores` and `top_scored_nodes`
    both exist and are frozen (`store.py:889`, `:1324`), and `top_scored_nodes`'s docstring
    says "for context assembly (§6 → §7)" — this block is its intended caller. But
    `graph/pagerank.py` is a **16-line docstring-only stub** with no implementation, `W5-H.b`
    (pagerank) is `cut`, and the only `write_scores` callers in the repository are
    `tests/graph/test_store.py` and `tests/graph/test_incremental.py`. **On a freshly
    ingested project `top_scored_nodes()` returns `[]`.** Anything built on it silently
    previews nothing. This is Q3.

11. **`/graph/query` returns no edges by design** (`store.py:1139`, `0027` decision 2), so
    degree ordering is not derivable from that route. `subgraph()` *does* return edges
    (`store.py:1143`), so a seeded degree ordering is reachable **without** a new store
    method — relevant to Q3 option (b), which is otherwise an L1 write.

12. **Lane contradiction, recorded not resolved by fiat.** `V1_SLICE_MASTER_PLAN.md:272`
    puts `routes/context.py` in **L3**; `:270` scopes **L1** to `backend/app/graph/**` and
    `routes/ingest.py` only. But `PROGRESS.md:85` and the plan's own block table at `:1045`
    both label P2-B **L1**. The document contradicts itself.

    **This brief's position:** honour the stricter label. Treat the block as L1 — strictly
    serial, single writer, no subagent fan-out into writes — because that is what both the
    board and the plan's block table say, because nothing else is running to contend with,
    and because Q3 option (b) would put real writes under `backend/app/graph/**` and make
    the L1 label literally correct. Operationally inert this session; recorded so the next
    reader does not rediscover it. Not a halt: it changes no contract and both readings
    route the design to Opus.

13. **`count_tokens` is a method on a provider that needs a profile.**
    `llm/provider.py:158` implements `ceil(len(text) / CHARS_PER_TOKEN * TOKEN_SAFETY_MARGIN)`;
    `ModelProfile` (`:103-134`) requires `model` and `context_length > 0`. `0010` §15
    (`:318-323`) pins **chars/3.5** as `/context/preview`'s v0 heuristic, and `0029:241`
    hands the token *values* on this route to P2-B by name. Note the shape of the coupling:
    `count_tokens` needs a `ModelProfile`, not a live endpoint or a credential — so the
    preview can count without any network access and without a configured key. **What it
    cannot do without a profile is know `context_length`**, which is where the budget comes
    from. That is Q4, and it is a smaller question than it first looks.

14. **The acceptance criterion is narrow and literal.** `MILESTONE_2_MASTER_OUTLINE.md:359`
    — criterion 4: "`/context/preview` **respects a configured token budget**", evidence
    `m2-criterion-4-preview.txt`. The word is *configured*. A preview that invents its own
    budget does not discharge this criterion however good the fill algorithm is.

15. **Blueprint §7 in full** (`BLUEPRINT_V2_4.md:96-107`), with what survives to v1:

    | §7 bullet | Line | v1.0 status |
    |---|---|---|
    | Explicit per-category budgets + reserved output buffer (5-10%) | 100 | **IN** — the row's "per-category budgets" |
    | Cache-friendly ordering: stable content first, dynamic last; stable prefix byte-stable, no timestamps or session ids | 101 | **IN** — the row's "stable-prefix ordering" |
    | Greedy fill by priority, truncating only at chunk/AST boundaries, never mid-syntax | 102 | **IN** — the row's "greedy fill on AST boundaries" |
    | Token accounting via §8 model-profile tokenizer rules | 103 | **IN** via `provider.count_tokens` (fact 13) |
    | Observation masking | 104 | **OUT** to v1.1 (`plan:105`) — but `masked` stays required (fact 4) |
    | Compaction trigger at ~70% utilisation | 105 | **OUT** to v1.1 |
    | OOM / context-length shrink-and-retry | 106 | **OUT** to v1.1 — "ship the error envelope instead" |
    | Transparency: preview reports included / excluded / masked / compacted | 107 | **IN** — the row's "honest included/excluded" |

    §4.6's graph-versus-prompt **slider** (`:62`, `:100`) has no UI in v1.0 and no home in
    the frozen response. If the ratio is configurable at all it arrives in the request —
    which is Q2's business, not a separate question.

16. **Test conventions** (unchanged from P2-A's fact 10, re-derived): async marker is
    **`anyio`, never `asyncio`** — a test marked `pytest.mark.asyncio` silently skips.
    Fakes are hand-written duck-typed classes. Env via `monkeypatch.setenv`. Absolute
    imports from the repo root. Every test docstring names the record or criterion it
    discharges.

17. **Repo baseline at authoring.** 473 tests collected. 50 files under
    `docs/verification/evidence/`. Decision records `0001`-`0029`; next free is `0030`.
    `m2-criterion-4-preview.txt` does **not** exist, so this block does not hit `DEF-25`'s
    pre-existing-evidence path and adds no reverse-drift allowlist line.

---

# The five questions

**These are operator-gated. Put them at the session gate, before writing code.**

Do not paste this section's text at the operator. The standing preference — recorded
across `P1-E`, `P1-F`, `P1-G`, `P2-A`, with `anthropic-skills:karpathy-guidelines` as the
named standard — is **plain language with pros, cons, and the real-world consequence: no
file paths, no symbol names, no decision-record clauses in the option text.** Put the
technical detail in surrounding prose where it can be skipped. Name a recommendation and
say why. During `P1-F` an entire question round was rejected as unintelligible and had to
be re-asked.

## Q1 — reading source files to count them (SAFETY-CRITICAL)

**Gates every line of this block that opens a file.** Path guards are on `run-block` §5's
halt-and-record list however reversible the edit looks, so this cannot be decided in
flight. **It takes decision record `0030` whichever option is chosen.**

**Why it is unavoidable:** facts 7 and 9. No source text exists in the database, so the
preview must read files to count them; and the stored path is guaranteed relative but
**not** guaranteed contained, because the store's write-time check never rejected `..`.

**Why it is safety-critical rather than merely careful:** `0027` decision 5 put the
argument on the record already (`0027:174-180`) — the server is localhost-only and
token-guarded, so the realistic risk is not a remote attacker; it is that ingested content
becomes material the tool feeds to an **external LLM**, making a mistyped path an
off-machine disclosure rather than wasted indexing. `0027` built the guard on the *write*
side while conceding it was guarding against a *read* path that did not exist yet. **This
block is that read path.**

**The substantive question, in the operator's terms:** before the tool shows you which
code it would send to the AI, it has to open those files and measure them. What should it
be allowed to open?

Shape the options around: (a) only files inside the one project folder already configured
for importing, re-checked at the moment of opening — strictest, reuses the check the import
side already passes, costs one extra verification per file; (b) trust the check that ran
when the project was imported and open whatever the database recorded — faster and
simpler, but the recorded path was never checked for the `..` escape, so a bad row is a
read outside the folder with nothing standing in the way; (c) do not read files at all and
report only what the database already knows — safest, but the token counts would then be
guesses, and a preview whose numbers are invented cannot discharge the acceptance
criterion.

**Recommendation: (a).** It is the only option that is both honest and contained, the
guard already exists one module away, and (b) fails for a reason that is already written
down in this repository rather than hypothetical.

**Whatever is chosen:** a refusal is a `400` with the existing `ERR_PATH_REJECTED` code and
one message — never a `404`, which would leak whether a path outside the permitted root
exists (`0027:188-190`). Pin the escape with a test that puts a `..` path in the database
directly and asserts the read is refused, not clamped.

## Q2 — what the preview is asked for (public contract)

`/context/preview` is the **last** of the five journey routes still taking an unconstrained
body (fact 5). Adding a request shape adds a public contract, so §6.4's in-flight bar does
not cover it.

The precedent is settled and recent: `0027` decision 3 typed the other three, each with a
generated schema file and an `openapi.json` entry, pinned against model drift by
`test_envelope_freeze.py:503`. The only real fork is whether any field is **required**,
because of fact 6 — an existing passing test posts an empty body and asserts success.

**The substantive question, in the operator's terms:** when the screen asks "show me what
you would send the AI", how much does the user have to have chosen first?

Shape the options around: (a) everything optional — with nothing chosen the tool previews a
sensible default over the whole imported project, and each choice the user makes narrows
it; (b) require the user to pick something first — the preview is always about a specific
question, which is more meaningful, but the tool cannot answer at all until a selection
exists, and an existing test that asks with nothing selected would have to be changed;
(c) leave the request unconstrained as it is today — no work now, but nothing documents what
the screen may send, and the next block inherits the same gap this one was supposed to close.

**Recommendation: (a).** It matches how the other three routes were typed, it keeps the
existing test honest and untouched, and it makes the "empty question" case a real answer
rather than an error.

## Q3 — how the tool picks which code to show (a real gap, not a preference)

**This is the question with an actual hole behind it.** Fact 10: the store has a
ready-made "highest-scoring nodes, for context assembly" read, this block is its intended
caller — and **nothing in the shipping product ever writes those scores.** The scorer is a
stub, its block is `cut`, and the only writers are two test files. Built naively, this
block ships a preview that returns nothing on every real project and passes its own tests.

Note the cut's stated reasoning: `PROGRESS.md:114` cut pagerank because "degree ordering is
enough for v1 context selection" — a replacement that was never built. Fact 11 matters
here: a seeded degree ordering is reachable through the existing traversal read **without**
adding a store method; only a whole-graph ordering would need new store code, and that is
an L1 write plus a named-identifier halt (`run-block` §5).

**The substantive question, in the operator's terms:** when the tool decides which pieces
of code to put in front of the AI, what does it go on?

Shape the options around: (a) the user's selection — the tool shows what was picked, plus
what that code directly connects to, and the budget manager's job is purely to decide what
fits; (b) importance ranking — the tool works out which code matters most by how connected
it is and leads with that, which is the better product but is a second piece of
graph-scoring work this row never named; (c) wire it to the existing ranking read and
accept that it returns nothing until a scorer is built later — cheapest, and dishonest in
the specific way this repository keeps catching: a control that appears to exist.

**Recommendation: (a) for this block, with (b) written up as its own row.** It delivers a
preview that is true on day one, it keeps this block inside its stated scope, and it leaves
the ranking question to a block that is actually about ranking. Say plainly that this
**narrows what "graph-selected" means** in the row text, and narrowing a row is the
operator's call.

**If (b) is chosen**, the answer must name the store identifier before any code is written
(`run-block` §5; the plan mechanises this one at `:576`), and the block becomes an
unambiguous L1 write.

## Q4 — where the budget number comes from

The stub's `8000` is filler nobody decided (fact 1). The blueprint's real answer is the
model's context window, split by category, minus a 5-10% reserved output buffer
(`:100`). Fact 13 is the useful nuance: counting tokens needs only a **model profile**, not
an endpoint or a key — so the preview works fully offline with no credential either way.
What a profile supplies that nothing else does is the window size.

Criterion 4's wording decides more of this than it looks: "respects a **configured** token
budget" (fact 14).

**The substantive question, in the operator's terms:** the preview needs to know how big
the AI's reading capacity is before it can say what fits. Where does that number come from?

Shape the options around: (a) the screen sends it with the request — explicit, easy to
test, and it matches the acceptance criterion's wording almost word for word; (b) it comes
from the configured AI model's own stated capacity, with the request only able to shrink
it — more correct in the long run and the blueprint's intent, but it means the preview
cannot answer until a model is configured, on a tool that is meant to work fully offline;
(c) a fixed built-in number until a later block does it properly — that is today's `8000`,
made official.

**Recommendation: (a), with a documented built-in default when the request omits it** —
which is (a) and (c) combined and costs nothing extra. It satisfies the criterion literally,
it keeps the route answerable with nothing configured, and when a model profile does exist a
later block can make (b) true by changing one default. State the reserved output buffer as
a named percentage constant either way; the blueprint requires it and the stub has none.

## Q5 — the section names on the wire (the quick one)

**Lowest stakes of the five; a one-line answer is enough.** Raised only because these
strings are wire-visible and a later UI block will render them.

The blueprint names six categories (`:100`): agent/system instructions, user prompt,
verification feedback, graph-selected code, RAG chunks, history. In v1.0 the verification
agent, RAG and history are all suspended, so three of the six have no producer and would
ship as permanently empty sections.

**The substantive question:** should the preview list the categories that do not exist yet,
showing them as empty, or only the ones that are real?

Shape the options around: (a) only real categories — the screen shows nothing it cannot
honestly fill; (b) all six, with the unbuilt ones empty — shows the user the full shape of
what is coming, at the cost of three rows that will read as "broken" rather than "not yet".

**Recommendation: (a).** This repository's recurring failure is a control that looks like
it exists; an empty section for a feature with no producer is the same shape.

---

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public HTTP contract. Decide, name the test, record in the evidence file.

| Decision | Pin |
|---|---|
| Module location — `backend/app/context/budget.py` as a new package, not inside `graph/` (Q3 (b) would change this) | Import test asserting the public names |
| The manager's own signature: a pure function or small class over already-loaded text, with file reading pushed to the route/adapter layer so the algorithm is testable without a filesystem | Unit tests that pass text in directly, no `tmp_path` |
| Priority order among the categories that ship, and the stable-prefix boundary | A test asserting the emitted order is byte-identical across two calls with the same input — this is `BLUEPRINT_V2_4.md:101`'s real requirement and the one most easily lost |
| What "AST boundary" means for Structured Text in practice — the line map's declaration/implementation blocks and the parser's member paths are the boundaries that exist today | A test that a truncated section never ends mid-block |
| The reserved output-buffer percentage inside the blueprint's 5-10% band | A test asserting the constant and that the budget excludes it |
| Whether `included`/`excluded` carry node ids or file paths — **use node ids**, per `0026`'s own pin (fact 2) | The route test, validating against the frozen schema |
| Running the blocking file reads off the event loop, following `routes/graph.py:35`'s `run_in_threadpool` | The route test |

**Not decidable in flight:** anything in Q1-Q5; any change to a `contracts/` schema beyond
adding the request file Q2 authorises; any declared status code outside the frozen set; any
new public method on `backend/app/graph/store.py`.

---

# The method

1. **Confirm preconditions first-hand** (`run-block` §1.4). Do not take facts 1-17 on faith
   where a decision turns on them. At minimum re-derive: that `node_scores` still has no
   production writer (fact 10 — the whole of Q3 rests on it); that
   `_check_repository_relative` still lets `..` through (fact 9 — the whole of Q1 rests on
   it); and that `test_contracts.py` still posts `{}` and asserts `200` (fact 6).
2. **Put Q1-Q5 to the operator at the gate**, in plain language, with a recommendation
   each. Stop for answers. **Q1 additionally takes decision record `0030` before any
   file-reading code is written.**
3. **Build the manager before the route.** It is a pure algorithm over text plus a token
   counter; it should be fully tested with no filesystem and no HTTP.
4. **Then the route**, following `routes/graph.py` exactly — typed request model,
   `Depends(get_graph_store)`, `run_in_threadpool` for blocking reads, `APIException` for
   refusals.
5. **Then the contract files**, generated from the model, never hand-written, and verify
   `test_envelope_freeze.py` passes before and after.
6. **Narrow scope during the block.** `pytest backend/tests/test_context_budget.py -q
   --tb=short` to a file, tail into context. The full 473-test suite runs in preflight only.

# Execution steps

1. Gate: read `PROGRESS.md`, invoke `run-block`, restate the goal, put Q1-Q5, stop.
2. Decision record `0030` for Q1 (and for Q2/Q3 if they narrowed the row). Commit nothing
   else until it exists.
3. `backend/app/context/__init__.py` + `budget.py`, with unit tests.
4. `backend/app/routes/context.py` rewired; route tests.
5. `contracts/schemas/ContextPreviewRequest.schema.json` + `openapi.json` entries, generated.
6. `ruff check backend/` and `mypy backend/` — **`backend/`, not `backend/app`.** The gate
   covers tests; `mypy backend/app` reports Success while the gate fails.
7. `pytest backend/tests/test_envelope_freeze.py backend/tests/test_contracts.py -q` —
   record before and after.
8. Assemble the evidence file in Python, parts read as `utf-8-sig`, output UTF-8 LF no BOM.
   Commit it **before** running `close-block.ps1`, which halts on a dirty tree.
9. `scripts/close-block.ps1 -BlockId P2-B -WhatIf`, read the mode line, then the real run —
   detached via `run_in_background`, then `dotnet build-server shutdown`. Watch
   `git rev-parse HEAD` against the pre-close SHA; never grep its stdout, which replays
   `git log`.

# Failure protocol

Preflight: **two targeted fix attempts maximum**, then halt. Never weaken a gate — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
Record the conflict and stop.

If Q1 cannot be answered, the block halts with the row set to `blocked` and the reason
recorded. Halting is the system working. Do not offer a best guess in the same breath.

# Repo state at authoring time (2026-08-14, `6cc8fe3`)

- Tree clean, `ahead 87`. `git ls-remote origin refs/heads/main` = `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`
  — nothing has been pushed since `0019`. Never `git rev-parse origin/main`.
- `board.ps1 -Check` PASS at 45 rows. Known-partial evidence allowlist empty.
- `pytest --collect-only -q` = **473**.
- Evidence directory holds 50 files. `m2-criterion-4-preview.txt` is not among them.
- Decision records run `0001`-`0029`. Next free number is `0030`.
- `### OPEN — W5-D2 push 1` is the only OPEN ledger entry; different block, so the
  block-scoped rule legitimately passes. Not a defect.
- Both hooks firing: `.smoke.log` 77 lines (14:24:34Z, 14:25:06Z this session),
  `.stop-check.log` 85 (exit=0, 45 rows, 14:23:02Z). Both gitignored — re-read them, do not
  infer.
- A bare `python` on PATH has no pytest. Use `.\.venv\Scripts\python.exe`.

# Exit criteria

1. A context budget manager exists as its own module, exercised by unit tests that pass
   text in directly and touch no filesystem and no HTTP.
2. `/context/preview` returns a **store-backed, non-empty** bundle for the real corpus —
   `sections` is no longer `[]`, and `included` carries node ids per `0026`'s pin.
3. **Criterion 4 is discharged literally**: a request naming a small budget and one naming a
   large budget return different `included`/`excluded` splits, and `total_tokens` never
   exceeds the active `budget`. This is the acceptance criterion, not a proxy for it.
4. Truncation never lands mid-block: a section cut by the budget ends on a declaration or
   implementation boundary, pinned by a test.
5. The stable prefix is byte-identical across two identical calls, pinned by a test.
6. Every emitted section carries `"masked": []`, with a docstring saying masking is v1.1
   (`plan:105`) and that the emptiness is honest.
7. The Q1 guard refuses a `..` path planted directly in the database, with a `400` and
   `ERR_PATH_REJECTED` — refused, not clamped.
8. `test_envelope_freeze.py` and `test_contracts.py` pass unchanged, or their change is
   explicitly authorised by the Q2 answer and recorded.
9. Decision record `0030` committed; plus records for Q2/Q3 if either narrowed the row.
10. Preflight exits 0. `close-block.ps1` reports `LOCAL-ONLY`, ticks the row, commits once.
11. The evidence file records: the five answers verbatim; the `top_scored_nodes` /
    `node_scores` gap (fact 10) and how the block disposed of it; the lane contradiction
    (fact 12); and the `0027:174-180` threat model, which this block converts from a stated
    future risk into a live code path.
