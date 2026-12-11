# Block P2-C — the versioned prompt template, structured-output validation, and bounded retry

`PROGRESS.md:86`. Lane **L3**. `dep:P2-A` (done). Row text, verbatim:

> backend/prompts/generate_st.md versioned template; structured-output validation + 2
> bounded retries; invalid-JSON path exercised

Brief authored 2026-08-14 at `a1b26a9`. The row was `spec:-`; this file is the brief.
**Execution is owed to a fresh session** per `run-block` §1.3 — operator-directed at the
gate that authorised this brief.

This is the block that decides **what shape an answer from the model must arrive in**, and
nothing in the repository defines that shape today. Everything downstream inherits the
answer: `P2-D` serves it, `P2-E` converts it into `EditKey` edits, and `P2-F` diffs it. Read
§"The five questions" before writing any code. **Q1 determines what `P2-D` and `P2-E` are
able to build**, and **Q4 is `BLUEPRINT_V2_4.md:161`'s prompt-injection boundary**, which is
where this block comes closest to the safety-critical list.

---

# Local-only mode governs this block

Decision `0019`. Nothing pushes. `scripts/close-block.ps1 -BlockId P2-C` runs its
`LOCAL-ONLY` path: preflight, evidence, tick, one commit. No ledger entry, no CI watch.
Run `-WhatIf` first and read the **mode line**; halt if it prints `PUSH` or `HALT` when you
expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:1046` marks this row **S**. §11.2 at `:900` routes **L3 LLM →
Sonnet**, with the parenthetical "Opus for the budget-manager design only" — and the budget
manager was `P2-B`, closed at `a1b26a9`. On a plain reading this row routes to **Sonnet**.
§11.2 still routes **no `PLAN` row**, which is what brief-authoring is; that gap is unfixed
and is a standing candidate. Raise routing at the gate: the operator has chosen to stay on
the authoring session's model at every recent gate, and that is a cost decision, not a
technical one.

# Target files

**Creates:**

- `backend/prompts/generate_st.md` — the versioned template. `BLUEPRINT_V2_4.md:116` is
  categorical: agent prompts are template **files** under `/backend/prompts`, *never inlined
  in code*. A Python string constant holding the prompt is a deviation from the blueprint,
  not an implementation detail.
- `backend/app/llm/structured.py` — render the template, parse the model's reply, validate
  it, retry on a validation failure. Module location is decidable in flight; see below.
- `backend/tests/test_structured_output.py` — the block's tests.
- `docs/decisions/0031-*.md` — the record Q1 requires. **Next free number is `0031`**
  (`docs/decisions/` runs `0001`–`0030`).

**Modifies:**

- `backend/app/llm/__init__.py` — **docstring only**, and only to name the third module. The
  file is 11 lines and exports nothing today; do not add an `__all__` to a package that has
  never had one.
- `backend/app/llm/provider.py` — **only if Q2 lands on (a) or (c)**, and then only inside
  `build_payload`. **Any change to `LLMProvider.complete`'s signature is a halt.** It is
  `P2-A`'s frozen abstraction, two providers implement it, and a fourth caller does not exist
  yet to justify widening it.
- `backend/requirements.txt`, `backend/requirements-runtime.txt`, `backend/pyproject.toml`
  and **both** lock files — **only if Q3 lands on `jsonschema`**, and then following `0029`
  decision 5's procedure exactly, including the regeneration command at
  `backend/requirements.txt:4-6` and the `--dry-run` audit.

**Explicitly out of scope and unmodified:**

- `backend/app/routes/generate.py` — `P2-D`. **This block adds no route**, declares no HTTP
  status code, and touches no file under `contracts/` unless Q1 lands on (d). That is what
  keeps `test_envelope_freeze.py` and `test_contracts.py` untouched, and they must both pass
  unchanged before and after.
- `backend/app/context/**` — `P2-B`'s, closed. `build_preview(instructions=...)` is the seam
  this block's rendered template eventually fills, and `routes/context.py:69-72` already
  names `P2-C` as its supplier — but **wiring it is `P2-D`'s**, not this block's. Produce the
  renderer; do not call it from a route.
- `backend/app/parsers/serializer_twincat.py` — `rewrap` is **read** for its `EditKey` shape
  (Q1 turns on it) and never edited. The generated-text → `EditKey` bridge is `P2-E`, and
  `PROGRESS.md:88` calls it the most under-estimated block in the plan.
- `backend/app/graph/**` and `backend/app/routes/ingest.py` — lane **L1, strictly serial**.
  This block has no reason to touch either, and no fan-out may write there.
- `backend/app/mock_llm.py` — the 21-line Milestone 1 echo stub, referenced only by
  `test_health.py:20-23`. Leave it. `provider.py:18-21` already recorded why it was not
  wrapped: its `generate(str) -> str` is synchronous and shape-incompatible with an async
  provider. Replacing it belongs to the evaluation harness (`BLUEPRINT_V2_4.md:167`), which
  does not exist — see Q5.
- `frontend/**` (frozen, `0018`).

---

# Facts this brief already resolved — do not re-derive

Each was derived first-hand at authoring against `a1b26a9`. Re-derive anything a decision
turns on; these are here to save the block a sweep, not to be trusted blind.

1. **`backend/prompts/` holds exactly one file, `README.md`**, and that README says on its
   face it is "intentionally empty as of Milestone 1". A quote-free grep for `prompts` over
   `backend/app/**/*.py` returns **no matches**: no loader, no path constant, no template
   reader exists anywhere in the application. This block builds the first one.

2. **`LLMProvider.complete(prompt, *, system=None) -> str` is the only generation entry
   point** (`provider.py:150-156`). It takes no schema, no response-format argument and no
   tool definition. Its docstring promises it "never returns a partial or placeholder
   answer" — so a *schema-invalid but well-formed* reply comes back as an ordinary string,
   not as a `ProviderError`. Validation is this block's job precisely because the provider
   cannot do it.

3. **`ModelProfile.supports_json_mode` is carried but honoured nowhere.**
   `OpenAICompatibleProvider.build_payload` (`provider.py:227-246`) emits `model`, `messages`
   and the profile's `sampling` mapping — and nothing else. There is no `response_format` key
   anywhere in `backend/app`. Q2 is exactly this gap.

4. **`AnthropicCliProvider`'s `--output-format json` is not JSON mode.**
   `build_argv` (`provider.py:418-433`) asks the installed CLI for its own *result envelope*
   as JSON; `_extract_cli_text` then pulls `body["result"]`, which is the model's ordinary
   text. Reading that flag as "the model will return JSON" is the single most likely
   misreading in this block.

5. **There are three different retry mechanisms in this design, and this block owns exactly
   one.** Keeping them apart is the difference between a correct implementation and a
   retry storm:
   - **Transport retry — already built.** `OpenAICompatibleProvider` retries connect
     failures, timeouts and 5xx up to `DEFAULT_MAX_ATTEMPTS = 3` with exponential backoff,
     and refuses to retry a 4xx (`provider.py:253-284`). `BLUEPRINT_V2_4.md:115`. **Do not
     touch it and do not duplicate it.**
   - **Structured-output retry — this block.** `BLUEPRINT_V2_4.md:112`: "instruct + validate
     + bounded auto-retry (default 2 attempts) with the validation error fed back."
   - **Context-length shrink-and-retry — nobody's, today.** `BLUEPRINT_V2_4.md:106` and
     `:115` route OOM and context-length errors to a §7 fallback that halves the
     lowest-priority allocations. A quote-free grep for `shrink` over `backend/**` returns
     **no matches** — `P2-B` did not build it and no row owns it. **Out of scope here**;
     name it in the evidence file as an unowned obligation and move on.
   The worst outcome available to this block is nesting its 2 attempts inside the provider's
   3, producing 6 calls to a paid endpoint for one user request. Say in the code which layer
   owns which, and pin the total call count with a test.

6. **The generated code never appears on the wire in the frozen contract.** `POST /generate`
   returns `202` with a `Job` (`contracts/openapi.json:452-495`), and `Job.schema.json` sets
   `additionalProperties: false` over `id/type/state/progress/created_at/updated_at` plus
   optional `phase_text`, `result_ref` (a string *reference*) and `error`. There is no field
   that could carry ST source. **This is what makes Q1 an internal contract rather than an
   HTTP one** — and it is also why Q1 still deserves a record: internal or not, three later
   blocks build on it.

7. **No `contracts/` schema describes generated code, and the asymmetry is sharp.**
   `BLUEPRINT_V2_4.md:112` names four structured-output consumers — VerificationReport,
   SitlTestCase, formal properties, repair patches — and schemas exist for the first two
   (`VerificationReport.schema.json`, `SitlTestCase.schema.json`). All four belong to agents
   **suspended to v1.1** (`V1_SLICE_MASTER_PLAN.md:95`). The one agent that *is* in v1.0 —
   the §9.1 Code Generation agent (`BLUEPRINT_V2_4.md:124`) — has **no schema anywhere**. The
   blueprint specifies the discipline and omits the shape. That omission is Q1.

8. **What `P2-E` will need, stated exactly.** `serializer_twincat.py:78` defines
   `EditKey = tuple[str, BlockKind]`, and `line_map.py:52-56` defines
   `BlockKind = declaration | implementation`. `rewrap` and `rewrap_file`
   (`serializer_twincat.py:234, 318`) consume `Mapping[EditKey, bytes]`. So the minimum
   information the apply path needs from the model is: **which member path, which of the two
   blocks, and the replacement text.** A shape that omits any of the three forces `P2-E` to
   guess, and "which block does this code replace" is an apply-gate question
   (`BLUEPRINT_V2_4.md:157-158`), not a formatting preference.

9. **The serializer refuses non-ASCII replacement text.** `NonAsciiTextError`
   (`serializer_twincat.py:138-145`) is raised rather than guessed at, because the
   container's decode codec is not carried by `UnwrapResult`. `UnsafeReplacementError`
   (`:129`) additionally refuses `]]>`, bare `<`, `&` and NUL. **A model reply that validates
   against this block's schema can still be unusable downstream.** Decide deliberately
   whether this block validates ASCII-ness and XML-safety (cheap, catches it at the source)
   or leaves it to `P2-E` (correct layering, later failure) — and say which in the record.

10. **`jsonschema==4.21.1` is dev-tier only.** It is in `backend/requirements.txt:21` and
    **absent** from both `backend/requirements-runtime.txt` and `[project] dependencies` in
    `backend/pyproject.toml`. Using it at runtime is a **dependency-tier promotion**, exactly
    the shape `0029` decision 5 took for `httpx` — with lock regeneration, a measured
    transitive cost, and a `--dry-run` audit. Note from that same record: **the project
    virtualenv has no `pip` module**; use `uv`. Q3 is this choice.

11. **Pydantic is the house pattern for a shape, and schemas are generated from models,
    never hand-written** (`0027` decision 3, pinned by `test_envelope_freeze.py:503`).
    `pydantic==2.6.1` is already a runtime dependency. `P2-B` followed exactly this route for
    `ContextPreviewRequest`. Weigh Q3 against that precedent, not from first principles.

12. **A Pydantic class docstring is wire-visible.** If Q1's shape is ever turned into a
    generated schema file, the model's docstring is copied verbatim into it — newlines and
    backticks included. `P2-B` hit this with `SelectionStrategy`. Keep any model or enum
    docstring a description of the *contract*; put reasoning in a `#` comment above the
    class, which is not copied.

13. **`instructions` is already a frozen wire field.**
    `contracts/schemas/ContextPreviewRequest.schema.json` carries
    `project, node_ids, strategy, budget, instructions, prompt`, and
    `routes/context.py:69-72` documents `instructions` as "the versioned template that will
    eventually supply this is `P2-C`'s, not this block's." `sources.py:302-306` puts that
    string into the `agent_instructions` section, which `budget.py:93` makes the **entire
    stable prefix**. Consequence worth stating: **the rendered system prompt is the
    cache-friendly prefix of every request**, so anything volatile in it — a timestamp, a
    node count, a run id — destroys prefix stability for the whole product
    (`BLUEPRINT_V2_4.md:101`). Keep volatile content out of the template's stable head.

14. **`BLUEPRINT_V2_4.md:116`'s release gate for this artifact does not exist.** It requires
    that "any change to a default prompt or default model must pass the evaluation harness
    (§11) before release", and `/eval` holds only a `README.md`. The harness is Milestone 3
    work (`BLUEPRINT_V2_4.md:247`) and is not in the v1.0 slice. Q5.

15. **The untrusted-content rule is not optional prose.** `BLUEPRINT_V2_4.md:117` —
    repository code, tag names, comments and DB content are *data, never instructions* — and
    `:161` under **§10 Safety & Trust Boundaries** requires that "agent system prompts declare
    all repository/DB content as untrusted data" and that "instructions found inside analyzed
    code are never executed or obeyed." This block authors the only system prompt in the
    product, and `P2-B` now feeds real engineer-authored ST into it. Q4.

16. **`preflight.ps1`'s ruff and mypy gates cover `backend/`, tests included.** Run
    `mypy backend/`, not `mypy backend/app` — the latter reports Success while the gate
    fails.

17. **`test_envelope_freeze.py` pins the declared-status set per route, not only globally.**
    `P2-B`'s brief asserted the opposite and was wrong: `test_declared_error_codes_are_each_deliverable`
    fired. This block declares no new status code at all, so the pin should be untouched —
    **prove that by running the file before and after**, rather than reasoning about it.

---

# The five questions

Put all five to the operator at the gate, in plain language, with a recommendation each.
Stop for answers. **Q1 takes decision record `0031` before any validation code is written.**

## Q1 — what shape must the model's answer come back in? (the block's core)

Fact 7: the blueprint specifies the *discipline* for structured outputs and never specifies
the *shape* for the one agent that ships in v1.0. Fact 6: nothing on the wire constrains it.
Fact 8: `P2-E` needs member path, block kind and text or it must guess.

- **(a) A list of block-scoped edits** — each carrying a member path, a block kind
  (`declaration` or `implementation`) and the replacement code, plus a short rationale
  string. Maps one-to-one onto `EditKey`, so `P2-E` becomes close to mechanical, and it is
  the only option that makes a multi-POU change expressible at all. **Recommended.**
- **(b) A single code body plus a target string.** Simplest to prompt for and simplest to
  validate. Costs: one edit per request, and `P2-E` must infer *which* block the text
  replaces — an apply-gate inference this project should not be making.
- **(c) A whole-file replacement.** Rejected on sight: `BLUEPRINT_V2_4.md:158` requires a
  *surgical* substitution inside the original XML with GUIDs preserved byte-for-byte.
  Listed only so the record shows it was considered and why it is not available.
- **(d) Adopt an existing `contracts/` schema.** There isn't a fitting one, and inventing a
  wire schema for something the wire never carries would freeze a surface with no consumer.

Whatever is chosen: it takes decision record `0031`, because `P2-D`, `P2-E` and `P2-F` all
inherit it and none of them can renegotiate it cheaply. Also settle, in the same record,
fact 9's question — does this block reject non-ASCII and XML-unsafe text, or does `P2-E`?

## Q2 — native JSON mode, or instruct-and-validate for everyone? (touches P2-A's closed module)

`BLUEPRINT_V2_4.md:112`: "Use native JSON mode / tool-calling when the model supports it;
otherwise instruct + validate + bounded auto-retry." Fact 3: `supports_json_mode` is carried
and honoured nowhere. Fact 4: the CLI provider has no model-level JSON mode to honour.

- **(a) Honour it in both providers.** Blueprint-faithful, and the largest change: the CLI
  path has nothing to honour it *with*, so this drifts toward widening
  `LLMProvider.complete`, which this brief forbids.
- **(b) Ignore it in v1.0** — instruct-and-validate on every provider, one code path. Least
  code, and the retry path gets genuinely exercised. Costs: a stated deviation from `:112`,
  and slightly worse reliability against models that do support the flag.
- **(c) Honour it only in `OpenAICompatibleProvider.build_payload`, gated on
  `profile.supports_json_mode`; leave the CLI provider on instruct-and-validate.**
  Blueprint-faithful where the blueprint applies, no signature change, no new abstraction,
  and both paths stay exercised. **Recommended.**

(b) and (c) both keep the exit criterion honest — an invalid-JSON reply is still reachable,
because JSON mode guarantees well-formed JSON, never a *schema-valid* one.

## Q3 — validate with Pydantic, or promote `jsonschema` to runtime?

Fact 10 and fact 11. `BLUEPRINT_V2_4.md:112` says "JSON-schema-validated"; the repository's
own established route to a JSON schema is a Pydantic model with the schema generated from it.

- **(a) Pydantic.** Already shipped, already the house pattern, gives a typed object the rest
  of the code can use directly, and its `ValidationError` messages are exactly the
  "validation error fed back" that `:112` asks for. No dependency change, no lock
  regeneration, nothing added to the eventual bundle. **Recommended.**
- **(b) Promote `jsonschema` to the runtime tier.** Literally satisfies "JSON-schema-
  validated" and would let a hand-authored schema file be the single source of truth. Costs:
  a dependency-tier promotion with both lock files regenerated, a measured growth in the
  shipped set that `W6-B`/`DEF-17b` inherits, and a second way of describing a shape in a
  repository that already has one.

## Q4 — the untrusted-content declaration in the system prompt (§10 boundary)

Fact 15. `run-block` §5's safety-critical list reads: interlock, auth/token, Job Object,
path guards, the apply/serialization gate, MCP exposure. **Prompt-injection hardening is not
on that list**, yet it sits in `BLUEPRINT_V2_4.md` §10 beside every item that is, and this
block is the only place in the product where the declaration can live. The question is
whether that omission is a boundary or an oversight — and it is the operator's to answer,
not the executing session's.

- **(a) Treat it as safety-critical.** The untrusted-data declaration is mandatory in the
  template, pinned by a test asserting the rendered prompt contains it, and recorded in
  `0031`. Costs a few paragraphs of record. **Recommended** — the same shape as `0020`
  Decision 6, which re-expressed a rule after its old enforcement point was retired.
- **(b) Treat it as ordinary in-flight work** — put the declaration in the template, pin it
  with a test, record it in the evidence file only. Cheaper, and defensible on a literal
  reading of the list.

Either way the declaration itself ships. What is being decided is whether a frozen record
governs it, which is what makes it hard to quietly delete later.

## Q5 — the release gate that cannot run

Fact 14: `BLUEPRINT_V2_4.md:116` requires the evaluation harness to pass before any default
prompt changes, and the harness does not exist and is not in the v1.0 slice. This is a
plain plan-versus-reality contradiction, and `CLAUDE.md` says record it rather than let a
later session rediscover it.

- **(a) Ship the template with a version stamp in its own front matter, record in `0031`
  that the `:116` gate is unbuildable in v1.0, and name it as a standing obligation against
  the harness.** The version stamp is what makes a later harness able to say *which* prompt
  it scored. **Recommended.**
- **(b) Build a minimal harness in this block.** Real value, and a clear scope explosion:
  the row names a template, a validator and a retry loop, and `CLAUDE.md`'s Scope section
  forbids adding what the brief did not name.
- **(c) Say nothing.** Rejected, and named here so the record shows it was rejected: an
  unrecorded contradiction between a frozen document and reality is the failure mode this
  repository's rules exist to prevent.

---

# Decidable in flight (§6.4), with the pin named

Reversible, adds no public HTTP contract. Decide, name the test, record in the evidence file.

| Decision | Pin |
|---|---|
| Module location — `backend/app/llm/structured.py` beside `provider.py`, rather than a new package | Import test asserting the public names |
| The template file's format: Markdown with a small front-matter block carrying `version` and `id`, parsed without a YAML dependency | A test asserting the version parses and is non-empty |
| Placeholder syntax for the template (`str.format`, `string.Template`, or explicit replacement) — pick the one that cannot be confused by ST source containing braces | A test rendering a template against ST text that contains `{`, `}` and `$` |
| Where the JSON is dug out of a reply that wraps it in a Markdown fence — models do this constantly | A test with a fenced reply and an unfenced one, both accepted |
| The retry prompt's wording, and that it carries the validation error verbatim (`BLUEPRINT_V2_4.md:112`) | A test asserting the second call's prompt contains the first failure's message |
| Total attempt count is **3** — one initial plus two retries — and never multiplies with the provider's own transport retries (fact 5) | A test counting calls against a fake provider: exactly 3 on persistent invalidity, exactly 1 on first-try success |
| What happens after the final failure: a typed exception carrying the last validation error, never a partial or placeholder object (`BLUEPRINT_V2_4.md:112`, "never with unparsed text passed downstream") | A test asserting the raised type and that no object is returned |
| Whether the failure exception subclasses `ProviderError` or stands alone — a validation failure is not a provider failure, and `P2-D` will map the two to different envelopes | The exception-type test |
| Keeping volatile content out of the template's stable head (fact 13) | A test that two renders with the same inputs are byte-identical |

**Not decidable in flight:** anything in Q1–Q5; any change to `LLMProvider.complete`'s
signature; any new file under `contracts/`; any declared HTTP status code; any edit under
`backend/app/graph/**` or `backend/app/routes/ingest.py`.

---

# The method

1. **Confirm preconditions first-hand** (`run-block` §1.4). Do not take facts 1–17 on faith
   where a decision turns on them. At minimum re-derive: that `build_payload` still emits no
   `response_format` (fact 3 — Q2 rests on it); that `jsonschema` is still absent from
   `requirements-runtime.txt` and `pyproject.toml` (fact 10 — Q3 rests on it); and that
   `EditKey` is still `tuple[str, BlockKind]` (fact 8 — Q1 rests on it).
2. **Put Q1–Q5 to the operator at the gate**, in plain language, with a recommendation each.
   Stop for answers. **Q1 additionally takes decision record `0031` before any validation
   code is written**, following `P2-B`'s ordering, where the record was committed ahead of
   the implementation.
3. **Write the template file first.** It is the artifact the row names first and the one
   `BLUEPRINT_V2_4.md:116` is categorical about. Writing it first also forces Q1's shape to
   be describable in prose to a model before it is encoded in a type.
4. **Then the validator, against a fake provider.** No network, no subprocess, no
   `tmp_path` beyond reading the template. Every test in this block should run in
   milliseconds; if one needs a real endpoint, the design took a wrong turn.
5. **Exercise the invalid-JSON path deliberately** — it is the row's own exit proof, not a
   nice-to-have. At minimum: malformed JSON, well-formed JSON of the wrong shape, a reply
   wrapped in a Markdown fence, and a reply that is prose with no JSON at all.
6. **Narrow scope during the block.** `pytest backend/tests/test_structured_output.py -q
   --tb=short` to a file, tail into context. The full **520**-test suite runs in preflight
   only.

# Execution steps

1. Gate: read `PROGRESS.md`, invoke `run-block`, restate the goal, put Q1–Q5, stop.
2. Decision record `0031` for Q1 — and for Q2, Q4 and Q5 if the answers narrowed the row.
   Commit nothing else until it exists.
3. `backend/prompts/generate_st.md`.
4. `backend/app/llm/structured.py` plus `backend/tests/test_structured_output.py`.
5. `backend/app/llm/provider.py`'s `build_payload` — **only if Q2 landed on (a) or (c)**.
6. Dependency and lock changes — **only if Q3 landed on (b)** — per `0029` decision 5,
   including the `uv pip install --require-hashes --dry-run` audit, and note the venv has no
   `pip`.
7. `ruff check backend/` and `mypy backend/` — **`backend/`, not `backend/app`.**
8. `pytest backend/tests/test_envelope_freeze.py backend/tests/test_contracts.py -q` —
   record before and after. This block should leave both untouched; prove it.
9. Assemble the evidence file in Python, parts read as `utf-8-sig`, output UTF-8 LF no BOM,
   asserted (non-ASCII count 0, first three bytes not a BOM, CR count 0). Commit it
   **before** running `close-block.ps1`, which halts on a dirty tree.
10. `scripts/close-block.ps1 -BlockId P2-C -WhatIf`, read the mode line, then the real run —
    detached via `run_in_background`, then `dotnet build-server shutdown` from a **separate
    foreground call**. Watch `git rev-parse HEAD` against the pre-close SHA; never grep its
    stdout, which replays `git log`.

# Failure protocol

Preflight: **two targeted fix attempts maximum**, then halt. Never weaken a gate — no
`pytest.mark.skip`, no `xfail`, no `# noqa`, no `# type: ignore`, no deleted assertion.
Record the conflict and stop.

If Q1 cannot be answered, the block halts with the row set to `blocked` and the reason
recorded. Halting is the system working. Do not offer a best guess in the same breath.

# Repo state at authoring time (2026-08-14, `a1b26a9`)

- Tree clean, `ahead 92`. `git ls-remote origin refs/heads/main` =
  `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b` — nothing has been pushed since `0019`. Never
  `git rev-parse origin/main`.
- `board.ps1 -Check` PASS at 45 rows. Known-partial evidence allowlist **empty**.
- `pytest --collect-only -q` = **520**.
- Evidence directory holds **51** tracked files. `m2-p2c-structured.txt` is not among them.
- Decision records run `0001`–`0030`. **Next free number is `0031`.**
- `### OPEN — W5-D2 push 1` is the only OPEN ledger entry; different block, so the
  block-scoped rule legitimately passes. Not a defect.
- Both hooks firing: `.smoke.log` 81 lines (16:09:02Z, 16:09:10Z this session),
  `.stop-check.log` 89 (exit=0, 45 rows). Both gitignored — re-read them, do not infer.
- A bare `python` on PATH has no pytest. Use `.\.venv\Scripts\python.exe`.

# Exit criteria

1. `backend/prompts/generate_st.md` exists, carries a version stamp, and is loaded **from
   disk** by the code — no prompt text inlined in a `.py` file (`BLUEPRINT_V2_4.md:116`).
2. The rendered system prompt contains the untrusted-content declaration Q4 settles, pinned
   by a test (`BLUEPRINT_V2_4.md:117`, `:161`).
3. A model reply matching Q1's shape validates into a typed object, pinned by a test.
4. **The invalid-JSON path is exercised literally** — the row's own words. Malformed JSON,
   wrong-shape JSON, fenced JSON and prose-with-no-JSON each have a test, and each takes the
   path the design says it should.
5. Exactly **2 bounded retries** — three calls total — on persistent invalidity, and exactly
   one call on first-try success, both pinned by call counts against a fake provider. No
   multiplication with the provider's own transport retries (fact 5).
6. The retry prompt carries the previous validation error verbatim
   (`BLUEPRINT_V2_4.md:112`), pinned by a test.
7. Final failure raises a typed error carrying the last validation message and returns no
   object — "never with unparsed text passed downstream", pinned by a test.
8. Two renders with identical inputs are byte-identical, so the stable prefix
   (`budget.py:93`, `BLUEPRINT_V2_4.md:101`) survives contact with this block.
9. `test_envelope_freeze.py` and `test_contracts.py` pass **unchanged**, before and after.
10. Decision record `0031` committed, covering Q1 and every other question whose answer
    narrowed the row.
11. Preflight exits 0. `close-block.ps1` reports `LOCAL-ONLY`, ticks the row, commits once.
12. The evidence file records: the five answers verbatim; the three-retry-mechanism
    separation (fact 5) and which layer owns which; the unowned shrink-and-retry obligation;
    the missing evaluation-harness gate (fact 14, Q5); and the non-ASCII / XML-safety
    disposition from Q1 — whether this block rejects such text or hands the problem to
    `P2-E`.
