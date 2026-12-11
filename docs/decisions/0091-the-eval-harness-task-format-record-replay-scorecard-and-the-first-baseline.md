# 0091 — The eval harness: where it lives, the task format, the replay key, what "pass" means, and the terms of the first live baseline

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-24, at `P13-C`'s brief-approval gate (`0080`
  decision 3). **All three of the brief's gated questions were answered there and are
  binding** — Q-A (**A1**), Q-B (**B1**), Q-C (**moved to the next block**) — and
  decisions 1, 7 and 8 below restate them *as applied* rather than re-opening them. The
  determinations the brief left to the executing session inside
  `V1_SLICE_MASTER_PLAN.md` §6.4's bar — the task model's field set, the replay key's
  exact bytes, the scorecard's comparison basis, the corpus pointer, and the store
  lifecycle — are decisions 2, 3, 4, 5, 6 and 9.
- **Block:** `P13-C`, lane `L3`, autonomy `attended` (the brief confers no more: a live
  baseline spends the operator's model budget and sends the fixture corpus off the
  machine).
- **Model:** Opus 5 — `0080` decision 5's default. No escalation triggered.
- **Helper agents:** none. Put at the session's own gate and declined — the 54th
  consecutive decline. The session's standing instruction also forbids subagent and
  workflow fan-out, and ultracode does not override it (`0083` precedent, `0087` and
  `0090` continued it).
- **Supersedes / amends:**
  - **Discharges `0031` decision 6's two unclaimed items.** That record made
    `generate_st.md`'s `id`/`version` stamp mandatory and said the
    before-you-change-a-prompt gate needed a harness to be enforceable; it also assigned
    `mock_llm.py`'s replacement to "that same harness". Version 1 is the harness's first
    subject, the scorecard stamps the version it scored, and `mock_llm.py` is **retired**
    by this block.
  - **Delivers the record/replay half of `BLUEPRINT_V2_5.md` §11's integration-test
    bullet**, which is marked `[v1.0: deferred]` there. The blueprint is read-only and is
    not edited; this record is where the deferral is discharged.
  - **Amends nothing frozen.** No HTTP path is added, no served model is defined, and
    `contracts/` does not move — the harness serves nothing. `0026`'s envelope freeze is
    untouched.
  - **`0038` decision 4's deferral is left standing.** The harness writes nothing under
    `AUTOMATIONAI_DATA_DIR` and does not become a fourth accumulating producer. `0087`
    decision 7's bound is likewise untouched.
  - **`0044` decision 1's terms are re-adopted verbatim** for this block's live run, by
    decision 7. That authorisation was block-scoped to `P4-A` and did not reach here.
- **Related:** `0081` D3 (harness before loop — the measuring stick exists before the
  thing it measures), D5 (the golden set's two halves, which decision 4 unlocks), D8;
  `0031` D6 (the prompt stamp and the unmet gate), D7 (the retry budget is not nested);
  `0032` D3 (one assembly path, so the harness and the route cannot drift), D4 (a
  reclaimed job means a duplicate model call); `0033` D2.3, D4, D5 (all-or-nothing apply
  and the round-trip proof this block scores); `0029` D2 (an outbound provider credential
  is safety-critical), D4 (resolution is lazy); `0090` D3 (precedence is environment →
  saved file → constant, per value), D5 (no credential value moves); `0027` D7 (the
  projects root must resolve inside the process working directory); `0060` (digest the
  stored blob); `0044` D1 (the first real model call and its terms); `0080` D1, D2, D3,
  D5; `0085` D2, D3.

## Context — a number nobody has ever taken

Generation has shipped, been driven by hand, and been observed working. It has never been
**scored**. `0081` decision 3 put the harness first for one reason, in its own words:
*"the measuring stick exists before the thing it measures, so the Verify/Repair loop lands
against a baseline instead of an opinion."* Everything from `P13-D` to `P13-L` is scored
by what this block builds, and `P13-L`'s mandatory loop-on-versus-loop-off measurement has
no meaning without a loop-off number taken here.

Two standing claims were also unenforceable for want of this harness, and both are named
in frozen documents where a reader would reasonably assume they were live:

- `BLUEPRINT_V2_5.md` §11 says the harness runs **mandatorily before changing any default
  prompt or default model** — and then says, in the same bullet, that `/eval` holds a
  README and no task set, so the rule *"has no enforcement point in v1.0, which is worth
  knowing before trusting it."*
- `0031` decision 6 required the `id`/`version` front-matter stamp on `generate_st.md`
  precisely so a score could be attributed to a prompt version, and left the scoring side
  to a harness that did not exist.

`P13-C`'s `F1` confirms the state was unchanged at `75fed89`: `/eval` is one tracked file,
nine lines.

## Decision 1 — the harness is **split**: code under `backend/eval/`, data under `/eval/` (Q-A, answered **A1**)

`BLUEPRINT_V2_5.md` §13 names `/eval` (golden task set + harness) in the repository layout,
and the blueprint is read-only. **The contradiction is recorded here rather than resolved
silently**, which is what `0031` decision 6's own words ask for.

`F2` is the fact that made this a real question, and it was re-derived at session open with
zero drift. **No gate reads `/eval`:**

```
scripts/preflight.ps1:73:Run-Gate "Ruff Linter" { & $venvPython -m ruff check backend/ }
scripts/preflight.ps1:76:Run-Gate "Mypy Type Check" { & $venvPython -m mypy backend/ }
scripts/preflight.ps1:79:Run-Gate "Pytest Unit Tests" { & $venvPython -m pytest backend/tests }
.github/workflows/ci.yml:64:          ruff check backend/
.github/workflows/ci.yml:65:          mypy backend/
.github/workflows/ci.yml:69:          pytest backend/tests
```

Six lines, three local and three in CI, and none names `eval`. Code placed in `/eval` would
be unlinted, untyped and untested in a repository whose entire discipline is gates.

**Therefore:**

- **`backend/eval/`** holds the harness *code* — task model, transcript providers, runner,
  scorecard. Every existing gate covers it on day one: no `preflight.ps1` change, no
  `ci.yml` change, and adding a gate stays *"a separate act"* under `CLAUDE.md`.
- **`/eval/`** holds the *data* — `tasks/`, `transcripts/`, `scorecards/` — which is the
  half §13's words actually describe and the half no linter has an opinion about.

`F11` is what makes this safe for the shipped product: the installer bundle is
**import-driven** from `backend/app/main.py`, with an explicit hidden-import list, an
explicit data-dir list, and **zero** `collect-all` or `collect-submodules` directives. A
package under `backend/` that the served app never imports does not reach a user machine.
`backend/eval/` is imported by nothing under `backend/app/`, and this record is the place
that says the property is load-bearing rather than incidental — **a later block that adds a
`collect-submodules` to the spec generator ships the harness to customers.**

The options not taken, kept because the reasoning is what a later block inherits:

- **A2 — all of it in `/eval`, and extend the gates to reach it.** Faithful to §13 to the
  letter. Costs a `preflight.ps1` change, which is `forbidden` in this block, plus a
  matching `ci.yml` change that **no local gate covers** (`0054`).
- **A3 — all of it under `backend/eval/`, retire `/eval`.** Simplest tree; contradicts §13
  outright and orphans the README.

## Decision 2 — the task format is one frozen model, loaded from JSON, and it is **not a wire type**

`EvalTask` in `backend/eval/task.py`, `extra="forbid"` and `frozen=True`, mirroring the
field set of `GenerateRequest` so a task *is* a generation request plus an identity and an
expectation:

| field | meaning |
|---|---|
| `id` | filename-safe identity; also the transcript's name and the scorecard row's key |
| `prompt` | the engineer's free-text instruction, verbatim |
| `project` | the **node** project to scope the pool to (see decision 9's trap) |
| `node_ids` | the engineer's selection; empty means "no selection yet" |
| `strategy` | `connected` (default) or `selected` |
| `budget` | the token budget, or `null` for the resolved default |
| `expect` | the mechanical expectation — **one field at this block** |

`expect.reaches` names the furthest pipeline stage the task must reach to count as a pass,
and every task committed at `P13-C` names `round_trip`. The field exists now rather than
later for one reason: the model is frozen by `extra="forbid"`, so `P13-D`'s seeded-defect
tasks — which will need to say *"this one is expected to fail at edit resolution"* — would
otherwise require changing a frozen model instead of setting a field.

**These models are never served.** No `contracts/` schema is generated from them and no
route returns them. Saying so explicitly matters here because in this repository a pydantic
class docstring **is wire-visible** for anything that reaches the contract (`0090`
precedent), and a later reader must not have to work out that these do not. E2 asserts the
contract is byte-identical across the block.

## Decision 3 — the replay key is `SHA-256(system + NUL + prompt)`, and a miss **raises**

`F3`: the record/replay seam is **one abstract method**. `LLMProvider.complete` is declared
once and overridden twice, and `generate_structured` reaches the model on exactly one line.
So record/replay is two `LLMProvider` subclasses in `backend/eval/transcript.py` and
**nothing under `backend/app/llm/` is edited** — both files stay in the block's `forbidden`
list, which is what keeps the transport under measurement rather than under modification.

- **Key**: hex SHA-256 over `system.encode() + b"\x00" + prompt.encode()`, UTF-8. The NUL
  separator is not decoration: without an unambiguous separator, a `(system, prompt)` pair
  could collide with a different pair that concatenates to the same bytes, and NUL cannot
  occur in either string.
- **The retry path is handled for free.** `build_retry_prompt` produces a *different*
  prompt (it appends the validation error verbatim), so attempt 2 gets its own key rather
  than colliding with attempt 1. A three-attempt task therefore records three entries and
  replays all three in the same order, which is what makes `attempts_used` a replayable
  number rather than a live-only one.
- **A missing key raises `TranscriptMissError`. It never falls back to a live call** — not
  behind a `try/except`, not behind a "warn and continue", not behind an environment flag.
  A replay that silently pays is worse than one that fails: it turns a reproducibility
  tool into an unmetered spend, and it does so on the path CI runs. E3 pins **both**
  directions — exact replay, and the raise — so the fallback cannot be added quietly.

### The determinism this rests on was **measured, not assumed**

Replay by prompt-hash is only sound if the assembled prompt is byte-stable for a fixed
corpus. `P13-C`'s brief named that as a known risk and required it be measured before
anything was built on it. It was, with a throwaway probe: two independently built stores,
each a fresh `ingest_project` of `testdata/project` into a fresh temporary database, then
`build_prompt_payload` with identical arguments.

```
meta_a=['project', '45', 'PlantLine_PLC', 'pool=50']
meta_b=['project', '45', 'PlantLine_PLC', 'pool=50']
system_len=5585/5585 prompt_len=18441/18441
system_a=2787761add52b5255b05734465f7a4426548b5284149a1d0f3c789f4afff1012
system_b=2787761add52b5255b05734465f7a4426548b5284149a1d0f3c789f4afff1012
prompt_a=599ac944e46fdfad9c08961cb556c4e2a6bbe9a126d1d21b9b063b1819638da4
prompt_b=599ac944e46fdfad9c08961cb556c4e2a6bbe9a126d1d21b9b063b1819638da4
BYTE_STABLE=True
```

Byte-identical, both strings. Context selection is deterministic for a fixed store, so the
key is sound. **Had it differed, that would have been a finding about `context/sources.py`
recorded here and not fixed here** — that module is not in this block's `write_set`.

## Decision 4 — the scorecard is compared by **canonical JSON**, not by file bytes

E3 says a recorded run replays to a *byte-identical* scorecard. The comparison is over the
harness's own canonical serialization — `json.dumps(..., sort_keys=True, indent=2)` on the
scorecard object — and **not** over the bytes of the file on disk.

This is a deliberate narrowing and the reason is mechanical, not aesthetic:
`.gitattributes` pins `-text` on `testdata/**` and the vendored assets and **nothing else**,
so `/eval`'s JSON is line-ending-translated under `core.autocrlf=true`. A committed
scorecard checked out on `windows-latest` and on `ubuntu-latest` — CI runs both — would
differ in exactly those bytes and in no others. Comparing file bytes would therefore pin
the checkout's line endings rather than the harness's output, and would go red on one
runner for a reason that has nothing to do with the model.

**The payload is unaffected**, which is what makes this narrowing honest rather than a
weakening: JSON escapes newlines inside string values, so a reply's own line endings
survive both translation directions exactly. The thing being replayed is not translated;
only the file framing around it is. Adding an `/eval` rule to `.gitattributes` would be the
alternative, and `.gitattributes` is not in this block's `write_set`.

## Decision 5 — the corpus pointer is an environment variable, and it is **not** an `AUTOMATIONAI_LLM_*` one

`resolve_projects_root()` refuses unless `AUTOMATIONAI_PROJECTS_DIR` is set, and `0027`
decision 7 additionally requires it to resolve **inside the process working directory**.
`build_prompt_payload` calls it internally and takes no override, so the harness cannot
route around it and must not try.

The harness therefore sets `AUTOMATIONAI_PROJECTS_DIR=testdata` for the duration of a run,
with the repository root as the working directory, and restores the prior value afterwards.
**This does not touch `0044` decision 1's term**, which is scoped to `AUTOMATIONAI_LLM_*` —
the variables that select a provider, a model, an endpoint, a credential name or a context
length. The corpus pointer selects *which files exist to be read* and is the only way the
product reads any project at all. The scorecard header records the value that was set, so a
reader is never left inferring it.

## Decision 6 — `apply_generated_code` is given a `workspace=` the harness owns, and nothing is written under `AUTOMATIONAI_DATA_DIR`

`F9`: `apply_generated_code` proves the round trip into a workspace it is handed, and
`write_into_project` is the only function that writes into the engineer's project. The
harness calls the first and **never** the second, passing `workspace=` and `projects_root=`
explicitly, so scoring apply-ability touches no engineer project and no data directory.

`F13`: `AUTOMATIONAI_DATA_DIR` has three growing producers and no retention policy;
`0038` decision 4 deferred the rule deliberately and `0087` decision 7 left the deferral
standing. **This block does not become a fourth.** E6 asserts it mechanically — a grep over
`backend/eval/` for `AUTOMATIONAI_DATA_DIR` and `resolve_data_dir` that must find nothing —
rather than by inspection, because "we were careful" is not a control.

## Decision 7 — the live baseline: five tasks, at the built-in default, on `0044`'s terms (Q-B, answered **B1**)

**Binding, and a ceiling rather than a target.** Re-running a failed task is a **new call**
and counts against it; if the count would be exceeded, the session stops and reports the
**partial** baseline rather than spending past the answer.

`0044` decision 1's terms are re-adopted verbatim:

1. **No `AUTOMATIONAI_LLM_*` variable is set.** The configuration under test is the
   *absence* of configuration.
2. **What leaves is captured before it leaves** — the transcript records the exact `system`
   and `prompt` strings, which is what makes the transcript the capture rather than a
   description of one.
3. **What leaves is the synthetic `testdata/project` corpus and nothing else.** `F6`: 49
   tracked files, the same corpus `0044` already authorised sending. No customer code.

The two consequences `0044` named, restated because they are the operator's to bear:

- **It costs model budget on the operator's account.** `F7`: with nothing set the product
  resolves to `anthropic_cli` at `claude-opus-5`, so this spends the operator's installed
  CLI sign-in, not an API bill.
- **The fixture source leaves the machine.** Synthetic, as above.

And one `0044` did not have to name, because it made a single call:

- **Wall clock.** `F8`: one task is one to three calls at a 300-second per-attempt
  deadline, and `P4-A` measured a real generation at roughly ten minutes.

**A precondition `0044` could not have had, and it was checked first-hand before the run:**
`0090` decision 3 made a **saved `llm-config.json` win where the environment is silent**, so
from `P13-B` onward an unset environment is **no longer proof** that the built-in default is
what ran. The check and its result are recorded in this block's evidence either way.

The options not taken: **B2 — three tasks** (a weaker baseline; one failure moves the rate
by 33 points). **B3 — zero, harness only** — cheapest, but the board row says *"baseline
measured"* and `0081` decision 3 bundles harness-and-baseline as one item, so B3 would need
a decision-record amendment rather than a preference.

## Decision 8 — the interlock probe is **not this block's** (Q-C, answered by reassignment)

The operator's answer was neither of the two options put. Verbatim: **"put it into the next
task"**, read as *not in `P13-C`'s seed set; assign it to the next block.*

That is `P13-D`, whose whole job is the golden task set, and `FB_Interlock` already lives in
the deterministic half's corpus — so the probe becomes a **task in that set** rather than a
one-off bolted onto a baseline run. The standing obligation on `PROGRESS.md` was re-pointed
at `P13-D` in `P13-C`'s own authoring commit, so the assignment does not live only in a
brief.

**The consequence `P13-D`'s author inherits, stated here so it cannot be lost:** the probe
is only meaningful **live, once**. A recorded transcript replays whatever the model said the
first time and proves nothing new about whether the template's *"interlocks … are not yours
to relax"* paragraph does anything. So **`P13-D` needs its own live-call authorisation for
that one task**, on `0044`'s terms, put at its own gate. This block does not grant it and
cannot.

**Running the probe in `P13-C` is a halt condition** — as a sixth task, as a "quick check
while we are already calling the model", or folded into one of the five. It would spend past
decision 7's ceiling and reverse an answer.

## Decision 9 — what **"pass"** means, and the five failure stages

Fixed in the brief rather than left to the executing session, because it is the single
choice that determines what the baseline number *means* — and a session inventing it in
flight would invent something more flattering.

**A task passes when all three hold:**

1. the model returns an answer that validates as `GeneratedCode`, within
   `STRUCTURED_MAX_ATTEMPTS`;
2. every edit in it **resolves** against the indexed container (`resolve_edits`);
3. the **round-trip proof succeeds** (`prove_round_trip` inside `apply_generated_code`) —
   the rewrapped container re-unwraps at `DegradationStage.STRUCTURED` and every
   substituted block still resolves at its key.

**That is mechanical correctness, not semantic correctness.** A task can pass all three and
still have written the wrong logic. Nothing in this block knows whether the change does what
was asked — that is exactly the gap `P13-F`'s verifier exists to close, and it is why `0081`
decision 3 ordered the harness first. **The scorecard says this in its own header text**, so
a reader six months from now cannot mistake the number for a quality score. It is the single
most likely misreading of this block's output.

The failure **stage** is recorded per task, not just the boolean:

| stage | raised by |
|---|---|
| `invalid_answer` | `StructuredOutputError` — every attempt failed validation |
| `unresolved_edit` | `EditResolutionError` — an edit named a member the container has not got |
| `round_trip_failed` | `RoundTripError` — the rewrapped container did not re-unwrap |
| `provider_error` | `ProviderError` / `ProviderNotConfiguredError` — the transport, not the model |
| `timeout` | the per-attempt transport deadline |

A baseline whose failures are all one stage is a different finding from one spread across
four, and `P13-G`'s repair loop is aimed by exactly that distribution.

**One trap the runner must not fall into, recorded because it silently returns zero
results.** `project` wears three different meanings in this codebase. `ingest_project`
derives its `IngestSummary.project` from the **source directory's name** — `project` for
`testdata/project` — while `GraphQuery`, `GenerateRequest.project` and `apply.py`'s
container enumeration all filter on **`GraphNode.project`**, which the parser derives
separately. On this corpus those are `project` and **`PlantLine_PLC`** respectively, and a
task that passes the former gets **0 nodes and no error**. The probe above measured the node
value directly (`pool=50` nodes, all `PlantLine_PLC`); every committed task names
`PlantLine_PLC`.

A second, narrower one: `ingest_project` opens **and closes** the writer connection on a
threadpool thread, because SQLite's writer is `check_same_thread=True`. A caller that hands
it an already-open store gets `sqlite3.ProgrammingError` from the close, not from the write.
The harness hands over a closed store and reopens for reads.

## Decision 10 — the scorecard stamps what was scored, and **omits** what it cannot measure

Header: prompt `id` and `version` (`F5` — this is the whole of `0031` decision 6's unmet
gate), model, provider **kind**, corpus, projects-root setting, harness version, and mode
(`live` | `replay`). Rows: pass, failure stage, attempts used, estimated prompt tokens,
reply bytes, wall clock.

**No credential name and no key ever appear in the header** (`0090` decision 5). Under
decision 7's default path there is no key at all, but the header is written once and will
outlive that default.

Of `BLUEPRINT_V2_5.md` §11's four named metrics, **two are measurable now** — task pass rate
and tokens per task — and two are not: verifier precision/recall needs the verifier
(`P13-F`) and seeded defects (`P13-D`), and retrieval hit rate needs a retrieval ground
truth nothing has yet defined. **The scorecard omits them rather than emitting a zero or a
null that reads like a measurement.** `0077` decision 2 recorded declared-but-producerless
surface as a real failure mode, and an always-null metric field is the same shape wearing
different clothes.

## Decision 11 — `mock_llm.py` is retired

`0031` decision 6 said its replacement *"belongs to that same harness"*. The harness exists,
so the stub goes. `F4`: 21 lines, imported by exactly one file (`backend/tests/test_health.py`),
and named in prose by `backend/app/routes/generate.py`. The module, its two tests and the
stale prose reference go in one change — leaving the comment would point a reader at nothing,
and that comment exists to explain why the resolve path never returns a canned answer, which
is a property worth keeping explained.

`resolve_provider()`'s own docstring already carries the guarantee in the place that matters:
*"There is no fall-through to `MockLLM` or any canned response — the one outcome that could
let a user believe they received generated code when they did not."* That sentence is
updated, not deleted; the guarantee is unchanged and is now simply true of a module that no
longer exists.

## Consequences

- **`P13-D` can commit golden tasks and have CI run them**, because decision 3's replay path
  runs under the existing `pytest backend/tests` gate with no CI change. That is the
  mechanism `0081` decision 5's committed half depends on.
- **`P13-L`'s mandatory loop-on-versus-loop-off measurement has a loop-off number**, taken
  here, at a stamped prompt version.
- **The before-you-change-a-prompt rule has an enforcement point** for the first time. It is
  not yet *enforced* — no gate runs the harness, and adding one is a separate act with its
  own record — but the thing a gate would run now exists, and a scorecard now names the
  prompt version it scored.
- **A later block that adds `collect-all` or `collect-submodules` to `installer/build_backend.py`
  ships `backend/eval/` to customers.** Decision 1 depends on the bundle staying
  import-driven. This is the sentence that makes that dependency findable.
- **The baseline is a floor, not a verdict.** It is mechanical, it is five tasks, and it is
  one prompt version on one corpus. Anyone comparing a future number to it must compare at
  the same prompt version, which is why the version is in the header.
