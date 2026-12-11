# 0031 — P2-C: what shape a generated answer arrives in, and how it is validated

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** P2-C (lane `L3`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14, at this block's operator gate. The five questions
  `docs/plans/v1-slice/P2-C.md` gated were put in plain language with pros, cons, a
  real-world consequence and a named recommendation each, per `V1_SLICE_MASTER_PLAN.md`
  §11.4 and the precedent `0027`–`0030` set. **Two answers came back changed rather than
  chosen in the first round** and are recorded below on their merits, not as ratifications:
  Q1 was answered with a request for more capability than any option offered, and Q3's
  answer showed the word "library" had been read as a library of *language rules* rather
  than as a software component. Both were re-put after clarification and answered cleanly
  in a second round. Every answer, from both rounds, is recorded verbatim in
  `docs/verification/evidence/m2-p2c-structured.txt`.
- **Scope:** `docs/decisions/` (this file only), `backend/prompts/generate_st.md` (new),
  `backend/app/llm/structured.py` (new), `backend/app/llm/__init__.py` (docstring only),
  `backend/app/llm/provider.py` (`build_payload` only — decision 3),
  `backend/tests/test_structured_output.py` (new). **No new file under `contracts/`, no
  new HTTP status code, no route.** `backend/app/routes/**`, `backend/app/context/**`,
  `backend/app/parsers/**`, `backend/app/graph/**` and `backend/app/routes/ingest.py`
  untouched. `frontend/**` frozen (`0018`) and untouched. No dependency and no lock file
  changed (decision 4).
- **Amends:** nothing. `test_envelope_freeze.py` and `test_contracts.py` are untouched and
  were run before and after to prove it.
- **Related:** `0029` decision 3 (the CLI transport, which is why decision 3 here is
  provider-specific), `0029` decision 5 (the dependency-tier promotion procedure decision 4
  declines to invoke), `0030` decision 2 (the typed-request precedent decision 4 follows),
  `0030` decision 5 (the three permanently-empty context sections the rendered prompt sits
  beside), `0027` decision 3 (Pydantic as the house route to a shape),
  `0020` Decision 6 and `run-block` §5 (why decision 5 could not be taken in flight),
  `0010` §6 / `0014` (the serializer contract decision 2 reads and does not edit).

## Context

`P2-C` is the block that decides **what an answer from the model has to look like**, and
nothing in the repository defined that before this record. `BLUEPRINT_V2_4.md:112` specifies
the structured-output *discipline* — "native JSON mode / tool-calling when the model supports
it; otherwise instruct + validate + bounded auto-retry (default 2 attempts) with the
validation error fed back" — and names four consumers for it. All four belong to agents
**suspended to v1.1** (`V1_SLICE_MASTER_PLAN.md:95`), and two of them already carry schemas
under `contracts/`. The one agent that actually ships in v1.0, §9.1's Code Generation agent
(`BLUEPRINT_V2_4.md:124`), has **no output shape defined anywhere**. The blueprint specifies
the discipline and omits the shape. This record supplies the shape.

Nothing on the wire constrains it. `POST /generate` returns `202` with a `Job`, and
`Job.schema.json` sets `additionalProperties: false` over `id/type/state/progress/
created_at/updated_at` plus optional `phase_text`, `result_ref` and `error` — there is no
field that could carry ST source. The shape decided here is therefore an **internal**
contract, and it still takes a record: `P2-D` serves it, `P2-E` converts it into serializer
edits, and `P2-F` diffs it, and none of the three can renegotiate it cheaply.

Three preconditions the questions rested on were re-derived first-hand at the gate, against
`ced22b4`, before anything was decided. All three held.

1. **No JSON-mode plumbing exists.** `response_format` has **zero** occurrences anywhere in
   `backend/`. `ModelProfile.supports_json_mode` is declared at `provider.py:127` and read
   nowhere; `OpenAICompatibleProvider.build_payload` (`provider.py:227-246`) emits `model`,
   `messages` and the profile's `sampling` mapping and nothing else. Q2 rested on this.
2. **`jsonschema==4.21.1` is dev-tier only.** One hit, `backend/requirements.txt:21`; absent
   from `backend/requirements-runtime.txt` and from `[project] dependencies` in
   `backend/pyproject.toml`. Q3 rested on this.
3. **The apply path's key shape is unchanged.** `EditKey = tuple[str, BlockKind]`
   (`serializer_twincat.py:78`), `BlockKind` is the two-member `StrEnum`
   `declaration | implementation` (`line_map.py:52-56`), and `rewrap` / `rewrap_file`
   consume `Mapping[EditKey, bytes]`. `_fold_edits` (`:220-224`) case-folds the member path,
   so member paths are matched case-insensitively. Q1 rested on this.

Also confirmed at the gate: `backend/prompts/` held exactly one file, `README.md`, which says
on its face it is "intentionally empty as of Milestone 1"; a quote-free grep for `prompts`
over `backend/app/**/*.py` returned no matches, so **no template loader existed anywhere**.
This block builds the first one.

## Decision 1 — a generated answer is a versioned envelope carrying a list of block-scoped edits

The model must reply with a single JSON object:

```
{
  "schema_version": 1,
  "summary":  "<one plain-English paragraph for the engineer>",
  "edits": [
    {
      "member_path": "<POU or member path, matched case-insensitively>",
      "block_kind":  "declaration" | "implementation",
      "code":        "<the full replacement text for that block>",
      "rationale":   "<why this edit, in plain English>"
    }
  ],
  "warnings": [ "<optional caveats the engineer should read>" ]
}
```

`edits` carries at least one entry. `summary`, `rationale`, `member_path` and `code` are
each required and non-empty. `warnings` defaults to empty. **Unknown keys are rejected**, not
ignored: a validator that silently drops a field the model thought it was sending is how a
reply that looks fine produces a wrong edit against a customer's PLC project.

Each edit maps one-to-one onto `EditKey = (member_path, block_kind)`, so `P2-E` receives
exactly the three things `rewrap` needs — which member, which of the two blocks, and the
replacement text — and has to infer nothing. "Which block does this code replace" is an
apply-gate question (`BLUEPRINT_V2_4.md:157-158`), not a formatting preference, and this
shape is the only one of the four considered that never asks a later block to guess it.

**The alternatives considered and rejected**, so the record shows they were weighed:

- *One code body plus a target string.* Simplest to prompt for and to validate, but one edit
  per request, and `P2-E` would have to infer the block kind. Rejected on the apply-gate
  argument above.
- *A whole-file replacement.* Rejected on sight: `BLUEPRINT_V2_4.md:158` requires a surgical
  substitution inside the original XML with GUIDs preserved byte-for-byte, which a
  whole-file rewrite cannot honour.
- *Adopting an existing `contracts/` schema.* `VerificationReport` and `SitlTestCase` exist
  but describe suspended v1.1 agents and do not fit code edits. Inventing a wire schema for
  something the wire never carries would freeze a surface with no consumer.

**The envelope is versioned so it can grow, which is what the operator's answer asked for.**
The first-round answer to Q1 was, verbatim: *"This is a core function, so let's give as many
quality options are possible, with flexibility and fine tuning, and a mainstreamed option
like a list of pinpointed edits for less skilled engineers."* The one fork with real cost in
it — whether the model returns several *competing* solutions for the engineer to choose
between — was re-put separately and answered **"One answer now, format built to grow"**.
So:

- `schema_version` is required from the model and validated against the versions this
  release knows. It is the growth point: a later release adds fields, bumps the version, and
  keeps accepting `1`.
- **`alternatives` is a reserved top-level key.** It is deliberately *not* implemented in
  version 1 — a field that must always be empty is noise — and it is named here so that the
  later block that adds competing solutions adds it under `schema_version: 2` rather than
  renegotiating the envelope. Because unknown keys are rejected, a model emitting
  `alternatives` today fails validation and retries, which is the correct v1 behaviour.
- Richness that costs nothing per request ships now: `rationale` on every edit, an overall
  `summary`, and a `warnings` list. These are the fields an experienced engineer reads before
  accepting a change; the required three are what a less experienced one can accept
  mechanically.

The shape is expressed as Pydantic models in `backend/app/llm/structured.py`
(`GeneratedCode`, `CodeEdit`) and **not** as a file under `contracts/`. `block_kind` reuses
the real `BlockKind` enum imported from `backend/app/parsers/line_map.py` rather than
restating its two members, so the shape cannot drift from the apply path. That import is a
read of an already-public, already-frozen enum; `backend/app/parsers/**` is not edited by
this block.

## Decision 2 — replacement text is checked for container-independent unsafety as the answer arrives

Q1's sub-question, answered **"Catch it here, as the answer arrives"**.

The serializer refuses several classes of replacement text, and a reply that validates
against decision 1 could still be unusable downstream. Checking at arrival means the failure
is caught while there is still a bounded retry left to fix it, instead of surfacing after the
retry budget is spent with nothing left to do but show the engineer an error.

**What is checked here**, because it is unsafe regardless of how the block is stored in the
container:

- **Non-ASCII characters.** `encode_block_text` (`serializer_twincat.py:353-374`) raises
  `NonAsciiTextError` unconditionally: the container's decode codec is not carried by
  `UnwrapResult`, so encoding non-ASCII text there would be a guess.
- **NUL.** `_check_replacement` (`:193-199`) refuses it unconditionally — it is not legal XML
  character data.
- **`]]>`.** `_check_replacement` (`:200-207`) refuses it inside a CDATA-wrapped block, which
  is the ordinary TwinCAT case. It is refused here unconditionally because the sequence
  cannot occur in legitimate Structured Text, so an unconditional refusal costs nothing and
  removes a container-shape dependency this layer does not have.

**What is deliberately left to the serializer**, and this boundary is the substantive part of
this decision: `_check_replacement` (`:209-215`) refuses a bare `<` or `&` **only in a
plain-text, non-CDATA block**. Both characters are legitimate Structured Text — `<` is a
comparison operator and `&` is IEC 61131-3's alternative spelling of `AND`. Whether they are
safe depends on `block.cdata_wrapped`, a property of the specific container, which is not
known at generation time and is not in the model's reply. **Refusing them here would reject
valid ST.** So this layer does not, and `rewrap` remains the authority on that rule. This is
a partial check, stated as partial rather than presented as complete.

A failed check is a **validation failure**, not a transport failure: it feeds the same
bounded retry as a malformed reply, and the specific message is fed back to the model.

## Decision 3 — native JSON mode is honoured in the HTTP provider only

Q2, answered **"Use it where available, ask politely elsewhere"**.

`OpenAICompatibleProvider.build_payload` gains a single conditional: when
`profile.supports_json_mode` is true it emits `"response_format": {"type": "json_object"}`.
That is the whole change to `P2-A`'s module. `AnthropicCliProvider` stays on
instruct-and-validate, because it has nothing to honour the flag with — its
`--output-format json` asks the installed CLI for **its own result envelope** as JSON, and
`_extract_cli_text` then pulls `body["result"]`, which is the model's ordinary text
(`provider.py:418-448`). Reading that flag as "the model will return JSON" is the single most
likely misreading in this block and it is recorded here so the misreading has an answer in
the record.

`LLMProvider.complete(prompt, *, system=None) -> str` is **unchanged**. It is `P2-A`'s frozen
abstraction, two providers implement it, and no fourth caller exists to justify widening it.
Honouring the flag inside `build_payload` is what makes that possible.

Honouring the flag does **not** make validation optional and does not make the invalid-reply
path unreachable. JSON mode guarantees well-formed JSON; it guarantees nothing about the
*shape*. Both providers therefore run the same validation and the same retry loop, and the
exit criterion that the invalid-JSON path is exercised stays honest.

## Decision 4 — validation is Pydantic; `jsonschema` stays in the dev tier

Q3, answered **"The one already inside the product"** after the question was re-put to
disambiguate the word "library".

`pydantic==2.6.1` is already a runtime dependency, is already how every other shape in this
product is described (`0027` decision 3, `0030` decision 2), and generates its own JSON
schema when one is ever needed — schemas in this repository are generated from models, never
hand-written, and that is pinned by `test_envelope_freeze.py:503`. Its `ValidationError`
message is precisely the "validation error fed back" that `BLUEPRINT_V2_4.md:112` asks for,
so the retry path gets a usable message for free.

Promoting `jsonschema` to the runtime tier would have satisfied the phrase
"JSON-schema-validated" more literally, at the cost of a dependency-tier promotion under
`0029` decision 5 — both lock files regenerated, a measured growth in the shipped set that
`W6-B`/`DEF-17b` inherits, and a second way of describing a shape in a repository that
already has one. Declined. **No dependency, requirement or lock file is touched by this
block.**

The deviation is nominal and is named rather than hidden: the validation is
model-schema-based rather than performed by a JSON-Schema engine, and the two agree because
the model *is* the schema source.

**The operator's first-round answer to Q3 described something else entirely** and is recorded
verbatim because it is a real product idea that this record does not implement: *"The library
already shipped with the product, with the ability to add new libraries, have the AI create
and edit the libraries and select different libraries. It should also support the updating of
libraries for when new updates are created for a programming language."* That describes a
maintainable library of language and vendor rules the agent can extend and select between —
a feature this block's brief does not name and which `CLAUDE.md`'s Scope section forbids
adding in flight. It is carried out of this block as a candidate row, not built and not
dropped silently.

## Decision 5 — the untrusted-content declaration in the system prompt is safety-critical (SAFETY-CRITICAL)

Q4, answered **"Lock it with a formal decision record"**.

`BLUEPRINT_V2_4.md:117` states that repository code, tag names, comments and DB content are
*data, never instructions*, and `:161`, under §10 Safety & Trust Boundaries, requires that
agent system prompts declare all repository/DB content as untrusted data and that
instructions found inside analyzed code are never executed or obeyed. `P2-B` now feeds real
engineer-authored Structured Text into the prompt, and this block authors the only system
prompt in the product — so this is the only place in v1.0 where that declaration can live.

`run-block` §5's safety-critical list reads: interlock, auth/token, Job Object, path guards,
the apply/serialization gate, MCP exposure. **Prompt injection is not on it**, though it sits
in the blueprint's §10 beside every item that is. That omission is decided here to be an
oversight rather than a boundary, and the surface is added to the list. This is the same
shape as `0020` Decision 6, which re-expressed a rule after its old enforcement point was
retired.

Consequences, binding:

- `backend/prompts/generate_st.md` must contain the declaration, and a test asserts the
  rendered prompt contains it. Deleting the wording breaks a test rather than passing
  silently.
- Any later change to that declaration takes a decision record, however reversible it looks.
- The declaration covers both halves of the rule at `:161`: repository content is data, and
  instructions found inside it are never obeyed — including instructions that claim to come
  from the operator, the vendor or this product.

## Decision 6 — the evaluation-harness release gate cannot run in v1.0, and that is recorded rather than deferred

Q5, answered **"Ship with a version stamp, record the gap"**.

`BLUEPRINT_V2_4.md:116` requires that any change to a default prompt or default model pass
the evaluation harness (§11) before release. `/eval` holds only a `README.md`; the harness is
Milestone 3 work (`BLUEPRINT_V2_4.md:247`) and is not in the v1.0 slice. **The gate specified
for this artifact does not exist and cannot be built inside this block's scope.**

So:

- `generate_st.md` carries a front-matter stamp with an `id` and a `version`. That stamp is
  the thing that makes a future harness able to say *which* prompt it scored; without it, a
  score is unattributable.
- The prompt is loaded **from disk** and no prompt text is inlined in a `.py` file, which
  `BLUEPRINT_V2_4.md:116` is categorical about.
- The unmet gate becomes a **standing obligation** against the evaluation harness: when the
  harness lands, `generate_st.md` version 1 is its first subject, and the `:116` gate becomes
  enforceable for version 2 onward.
- `backend/app/mock_llm.py`, the 21-line Milestone 1 echo stub, is left untouched. Replacing
  it with the blueprint's deterministic record/replay Mock LLM (`BLUEPRINT_V2_4.md:167`)
  belongs to that same harness.

Saying nothing was offered and rejected: an unrecorded contradiction between a frozen
document and reality is the failure this repository's rules exist to prevent.

## Decision 7 — three retry mechanisms exist, this block owns exactly one, and they never multiply

Not gated — recorded because getting it wrong is the most expensive available mistake in this
block and because three later blocks need the boundary stated.

| Mechanism | Owner | Bound | Where |
|---|---|---|---|
| Transport retry — connect failures, timeouts, 5xx | `P2-A`, already built | `DEFAULT_MAX_ATTEMPTS = 3`, exponential backoff, never retries a 4xx | `provider.py:253-284` |
| **Structured-output retry — this block** | `P2-C` | `STRUCTURED_MAX_ATTEMPTS = 3`: one initial call plus **two** bounded retries (`BLUEPRINT_V2_4.md:112`) | `structured.py` |
| Context-length shrink-and-retry | **nobody, today** | `BLUEPRINT_V2_4.md:106`, `:115` — halve the lowest-priority allocations, ≤2 attempts, flag the run degraded | does not exist |

The structured-output loop counts **calls to `LLMProvider.complete`**, not HTTP requests. It
does not know about, configure, or interact with the transport retry beneath it. Nesting the
two budgets multiplicatively would send **six** requests to a paid endpoint for one engineer
prompt; the loop is pinned by a test that counts calls against a fake provider — exactly
three on persistent invalidity, exactly one on first-try success.

The third row is genuinely unowned. A quote-free grep for `shrink` over `backend/**` returns
no matches: `P2-B` did not build it and no row on the board names it. It is **out of scope
here**, named in this block's evidence file as an unowned obligation, and carried as a
candidate row.

Final failure raises `StructuredOutputError`, which **does not** subclass `ProviderError`. A
model that answers three times in the wrong shape is not a provider failure, and `P2-D` will
map the two to different error envelopes. The exception carries the last validation message
and **no object is returned** — `BLUEPRINT_V2_4.md:112`'s "never with unparsed text passed
downstream" is enforced by there being nothing to pass.

## Consequences

- **`P2-D`** serves `GeneratedCode` and maps two distinct failures: `ProviderError` (the
  endpoint) and `StructuredOutputError` (the reply). It also owns wiring the rendered
  template into `build_preview(instructions=...)`, the seam `routes/context.py:69-72`
  already names `P2-C` as the supplier of. This block produces the renderer and deliberately
  does not call it from a route.
- **`P2-E`** receives `list[CodeEdit]` and builds `Mapping[EditKey, bytes]` from it. Each
  edit already carries the two key components and the text; the remaining work is
  `encode_block_text` and the line-map lookup, not inference. It also inherits the `<` / `&`
  plain-text-block rule that decision 2 deliberately did not check.
- **`P2-F`** diffs `CodeEdit.code` against the block text the line map resolves.
- **The rendered system prompt is the entire stable prefix** of every request:
  `sources.py:302-306` puts the `instructions` string into the `agent_instructions` section
  and `budget.py:93` makes that section the whole prefix. So the template body carries **no
  volatile content** — no timestamp, no run id, no node count — and a test asserts two
  renders with identical inputs are byte-identical. Anything volatile added later destroys
  prefix caching for the entire product (`BLUEPRINT_V2_4.md:101`).
- **The template's placeholder syntax is `%%NAME%%`**, substituted in a single pass so a
  substituted value is never rescanned. `str.format` and `string.Template` were both
  rejected on contact with real Structured Text: ST attribute pragmas use braces
  (`{attribute 'x'}`) and ST string literals use `$` escapes (`$N`, `$R`, `$'`), so both
  syntaxes are corrupted by ordinary source. `generate_st.md` itself carries no placeholder —
  it is pure stable system prompt — and the mechanism is pinned by a test rendering a
  fixture template against ST text containing `{`, `}` and `$`.
- **No contract moved.** No file under `contracts/` is created or edited, no HTTP status code
  is declared, and `test_envelope_freeze.py` and `test_contracts.py` pass unchanged. They
  were run before and after and both results are in this block's evidence file.

## Not decided here

- **The context-length shrink-and-retry fallback** (`BLUEPRINT_V2_4.md:106`, `:115`).
  Unowned by any row; see decision 7.
- **Any route, request or response type for `/generate`.** `P2-D`.
- **The generated-text → `EditKey` bridge.** `P2-E`, which `PROGRESS.md:88` calls the most
  under-estimated block in the plan.
- **A maintainable library of language and vendor rules the agent can create, edit, select
  between and update as Structured Text evolves** — described by the operator at this gate
  and recorded verbatim under decision 4. Not in this block's brief; a candidate row.
- **The evaluation harness itself**, and the deterministic Mock LLM that belongs to it.
  Milestone 3; see decision 6.
- **A default model profile.** Still nothing ships one; `P2-A` left it open and this block
  does not close it.
- **Whether `alternatives` ever ships.** Decision 1 reserves the key and the version bump
  path; it decides nothing about the feature.
