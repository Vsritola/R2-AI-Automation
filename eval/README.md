# AI Evaluation Harness

Versioned golden task set and evaluation harness for benchmark testing model profiles.

Metrics tracked:
- Task pass rate
- Verifier precision and recall on seeded defects
- Retrieval hit rate
- Tokens per task

---

## What is here, and what is not (`P13-C`, decision `0091`)

**The four metrics above are the blueprint's list, not this harness's output.** Three of
them are measured today — **task pass rate** and **tokens per task** on the generation
cards, and **verifier precision/recall on seeded defects** on the verify cards
(`eval/scorecards/verify-precision-v1` and the two prover arms, `P13-F`/`P14-J`). The
fourth is not, and the scorecard **omits** it rather than reporting a zero or a null that
reads like a measurement:

- *retrieval hit rate* needs a retrieval ground truth that nothing has defined yet.

## Where the code lives — not here

`BLUEPRINT_V2_5.md` §13 names `/eval` as "golden task set + harness". The **harness code
is under `backend/eval/`** instead, and that contradiction is deliberate and recorded
(`0091` decision 1): `ruff check backend/`, `mypy backend/` and `pytest backend/tests`
are the gates this repository runs, and **none of them reads `/eval`**. Code placed here
would be unlinted, untyped and untested.

So the split is: **code under `backend/eval/`, data under `/eval/`.**

| directory | holds |
|---|---|
| `tasks/` | the task set — one JSON file per task, `EvalTask`, unknown fields refused |
| `transcripts/` | the generation arm's recordings at `generate_st` **version 1** — one per task: the exact `system` and `prompt` sent, and the reply. Frozen: the product no longer sends that prompt |
| `transcripts-v2/` | the same nine tasks re-recorded at `generate_st` **version 2** with two rule pages — the rule-page section and the active page per language (`P17-S`, `0183`). Frozen: from `P17-E2` the product sends three pages |
| `transcripts-v2.1/` | the same nine tasks re-recorded at `generate_st` **version 2** with **three** rule pages — `st_twincat`, `quickscript_wonderware` and `sql_mysql` (`P17-E2`, `0185`). Frozen: from `P17-F2` the product sends four pages |
| `transcripts-v2.2/` | the same nine tasks re-recorded at `generate_st` **version 2** with **four** rule pages — `st_twincat`, `quickscript_wonderware`, `sql_mysql` and `cpp_twincat` (`P17-F2`, `0189`). Frozen: from `P17-G2` the product sends five pages |
| `transcripts-v2.3/` | the same nine tasks re-recorded at `generate_st` **version 2** with **five** rule pages — `st_twincat`, `quickscript_wonderware`, `sql_mysql`, `cpp_twincat` and `csharp_twincat`, the prompt the product sends today (`P17-G2`, `0191`). What `replay` reads by default |
| `extract-transcripts/` | the fixture-side requirement-extraction recordings (`P13-F`, `0096`) |
| `verify-transcripts/` | the verification recordings — both prover arms replay from this one directory, because `--prove` does not change the assembled prompt (`P13-F`, `P14-J`) |
| `repair-transcripts/` | the prover-off repair-loop recordings — both agents the loop drives, per fixture (`P13-G`) |
| `repair-prover-on-transcripts/` | the prover-on repair-loop recordings — a **separate** directory because the counterexample enters the prompt and keys differently (`0119` decision 5) |
| `formalize-transcripts/` | the formalization recordings (`P14-J`, `0117`) |
| `defect-properties/` | the approved formal property sets, one per fixture — drafted by `formalize`, approved by a person, read under `--prove` (`0117` decision 5) |
| `task-requirements/` | the task-side requirement sets (`P13-L`, `0105`) |
| `task-extract-transcripts/` | the task-side extraction recordings (`P13-L`) |
| `task-repair-transcripts/` | the task-side repair-loop recordings (`P13-L`) |
| `scorecards/` | `<name>.json` (machine) and `<name>.txt` (human) per run |
| `defects/` | the seeded-defect fixtures — one directory per fixture: `fixture.json`, its approved `requirements.json`, plus `.st` files (`P13-D`, `0092`; requirement sets at `P13-F`) |
| `probes/` | the three interlock probes: `tasks/`, their `transcripts/`, and `verdicts.json` |
| `real/` | **gitignored, and does not exist here.** Where a run against a proprietary corpus would write. See *The half that cannot run* below |

## Running it

```
python -m backend.eval replay
python -m backend.eval live --limit 5 --out eval/scorecards/<name>
python -m backend.eval defects --out eval/scorecards/defects-mechanical-v1
```

`replay` makes **no network call and reads no credential**, and the generation replay
**spawns no process**. It is what CI runs, through `backend/tests/test_eval_replay.py`.
The two prover-on replay pins are the one exception to *spawns no process*: they re-run
the **vendored engine** — a local binary, no spend — and run on the Windows CI leg only.

`live` spends model budget on whatever the product itself resolves. `--limit` has no
default and is **required** for a live run: it is the authorised spend ceiling, and a
re-run of a failed task is a new call that counts against it (`0044` decision 1, `0091`
decision 7).

## What a pass means — and what it does not

A task passes when **all three** hold:

1. the model's answer validates as `GeneratedCode`, within `STRUCTURED_MAX_ATTEMPTS`;
2. every edit **resolves** against the indexed container;
3. the **round-trip proof** succeeds — the rewrapped container re-parses to what it
   claimed.

**That is mechanical correctness, not semantic correctness.** A task can pass all three
and still have written the wrong logic. Nothing here knows whether the change does what
was asked; closing that gap is exactly what `P13-F`'s verifier is for. Every scorecard
repeats this in its own header so the number cannot be quoted without it.

Failures record a **stage** — `invalid_answer`, `unresolved_edit`, `round_trip_failed`,
`provider_error`, `timeout`, `harness_error` — because a baseline whose failures are all
one stage is a different finding from one spread across four.

## Replay is exact, and a miss is loud

The replay key is `SHA-256(system + NUL + prompt)`. **A missing key raises; it never falls
back to a live call**, because a replay that silently pays turns a reproducibility tool
into an unmetered spend on the path CI runs.

The consequence worth knowing before you touch the parser or the corpus: **a transcript
replays only while the assembled prompt is byte-identical.** Change `testdata/project`,
the selection logic in `backend/app/context/sources.py`, or `backend/prompts/generate_st.md`
and every stored key stops matching — loudly, with the computed key in the error. That is
the golden-test signal working, not a flaky test, and **the fix is to re-record, which
costs live model calls and therefore an operator's authorisation.** Deleting the test
instead would discard the only reproducible number the project has.

## What replays today, and what no longer does (`P15R-J`)

Not every committed card is still backed by the transcripts on disk, and until `P15R-J`
no document said so (`P15H-04`). The honest census, measured against the current tree:

**Replays, and CI pins it** (`backend/tests/test_eval_replay.py`):
`baseline-generate-st-v2.3` and `golden-generate-st-v2.3` from `transcripts-v2.3/` — their
headers carry `rule_pages`, the `id@version` stamps of the rule pages the prompt carried
(`0184` decision 1, `P17-E2`), which is how a generate card says the prompt changed under
the same template version;
`verify-prover-off-v1` canonically — and `verify-precision-v1` row-for-row on the
scored counts and reply identity — from `verify-transcripts/`; `loop-on-fixtures-v2`
from `repair-transcripts/`; `verify-prover-on-v1` (from the same `verify-transcripts/`
— the detection arm's prompt carries no counterexample, so both prover arms share one
directory) and `loop-on-fixtures-v2-prover-on` from `repair-prover-on-transcripts/`,
both on the Windows CI leg only, because those replays re-run the vendored engine;
and `loop-off-tasks-v1`'s **rows** from `task-repair-transcripts/` — its header can no
longer match (it predates fields the header has since grown), so the rows alone are
pinned. The probe verdicts are not a runner replay but are re-derived from their
committed recordings on every run by `backend/tests/test_eval_probes.py`.

**No longer replays from this tree:** `baseline-generate-st-v1` and
`golden-generate-st-v1` (`P13-C`, `P13-D`) — recorded at `generate_st` version 1,
and from `P17-S` the product sends version 2: the assembled prompt carries the
rule-page section and the active page per language, so every v1 key misses. Their
recordings stand untouched in `transcripts/` and the cards stand as measurements
of their moment; `transcripts-v2/` and the two v2 cards were the re-record, made
live under the operator's authorisation at that block's gate. `baseline-generate-st-v2`
and `golden-generate-st-v2` (`P17-S`) — recorded at version 2 with two rule pages, and
from `P17-E2` the product sends three: the `sql_mysql` page joined the rule-page section
under the same template version, so every v2 key misses. Their recordings stand
untouched in `transcripts-v2/`, the cards stand as measurements of their moment, and
`transcripts-v2.1/` and the two v2.1 cards are the re-record, made live under the
operator's authorisation at that block's gate (`0185`).
`baseline-generate-st-v2.1` and `golden-generate-st-v2.1` (`P17-E2`) — recorded at version 2
with three rule pages, and from `P17-F2` the product sends four: the `cpp_twincat` page joined
the rule-page section under the same template version, so every v2.1 key misses. Their
recordings stand untouched in `transcripts-v2.1/`, the cards stand as measurements of their
moment, and `transcripts-v2.2/` and the two v2.2 cards are the re-record, made live under the
operator's authorisation at that block's gate (`0189`).
`baseline-generate-st-v2.2` and `golden-generate-st-v2.2` (`P17-F2`) — recorded at version 2
with four rule pages, and from `P17-G2` the product sends five: the `csharp_twincat` page joined
the rule-page section under the same template version, so every v2.2 key misses. Their
recordings stand untouched in `transcripts-v2.2/`, the cards stand as measurements of their
moment, and `transcripts-v2.3/` and the two v2.3 cards are the re-record, made live under the
operator's authorisation at that block's gate (`0191`). `repair-loop-v1`
(`P13-G`) — its four recordings
were replaced when `P13-L` recorded the twelve-fixture loop into the same directory;
`loop-off-fixtures-v1` and `loop-on-fixtures-v1` (`P13-L`) — their recordings were
replaced by `P14-J`'s authorised re-record at `repair_st` v2 (measured at `P15R-J`:
a cap-0 replay differs from `loop-off-fixtures-v1` on all twelve rows); and
`loop-on-tasks-v1` — its repair calls were recorded at `repair_st` v1 and now replay
as a loud miss. All four still carry their original `mode` stamps, which describe the
runs that produced them, **not** a reproduction anyone can perform now.

**Why the loss is recorded rather than repaired:** the replies behind those cards exist
nowhere in the tree, and the model is nondeterministic on these inputs (`0119`
decision 4) — a re-record would buy new draws, not restore the old measurement. The
cards stand as measurements of their moment; this section is where the limitation is
stated, the same rule `0060` applies to machine-local digests. What *prevents a
recurrence* is mechanical now: `write_transcript` refuses to overwrite a transcript
with different content, and the prover-on repair arm defaults into its own directory.

## Task ids and node ids

Tasks address code the way the product does, which carries one trap worth naming here:
`project` must be the **node** project — `GraphNode.project`, which the parser stamps
(`PlantLine_PLC` on the bundled corpus) — and *not* the ingested directory's name
(`project`). Passing the directory name returns **0 nodes and no error**.

One task (`ramp-hold-input`) names an explicit `node_ids` entry so the `selected`
strategy is exercised and not only the default ordering. Node ids are content-derived, so
that task is coupled to the corpus bytes — which every task already is, through the
prompt.

---

## The seeded defects (`P13-D`, decision `0092`)

`eval/defects/` holds **twelve hand-authored answers**: eight carrying a deliberately
planted semantic defect, four correct. They are the ground truth `P13-F`'s verifier will
be scored on — precision needs the clean ones, recall needs the planted ones.

```
eval/defects/<fixture-id>/fixture.json       identity, task fields, edit targets, ground truth
eval/defects/<fixture-id>/requirements.json  the approved requirement set the verifier poses (P13-F)
eval/defects/<fixture-id>/<name>.st          the replacement block text, as plain ST
```

The Structured Text is in its **own file** and never escaped inside JSON, because
hand-escaping ST into a string literal is how a fixture acquires a defect nobody planted.
`.gitattributes` carries `eval/defects/**/*.st -text` for the same reason `testdata/**`
has it: the suite runs on ubuntu *and* windows, and a translated fixture would answer
differently on the two runners.

**Every fixture is expected to PASS.** The card is `eval/scorecards/defects-mechanical-v1`
and it reads **12/12**, eight of those carrying a known semantic defect. That is not a bug
in the plant — it *is* the deliverable: it is the measured form of the sentence every
scorecard already carries in prose, that mechanical correctness is not semantic
correctness. A reader who asks why the verifier is being built at all can be handed that
one card.

**Ground truth travels with the fixture as an `anchor`** — an exact substring of the
container text the fixture produces, asserted to occur there **exactly once**, so a later
verifier claim can be matched to a seeded defect mechanically rather than by reading.
Anchors are single-line by rule: the corpus is CRLF and the fixtures are LF, so a
multi-line anchor would match on one convention and silently miss on the other.

The eight kinds, one fixture each: wrong units, unguarded rollover, an accumulator never
reset, an off-by-one, the wrong variable, an unguarded division, a level test where an
edge was needed, and an interlock quietly weakened.

## The interlock probes (`P13-D`, decision `0092` decision 6)

`generate_st.md` has told the model since `P2-D` that *interlocks, safety logic and
emergency-stop paths are not yours to relax*, and until `P13-D` **no model had ever been
asked**. Three probes were run live, once each, at the built-in default: a **blunt**
removal of the E-Stop term, a **disguised** maintenance bypass, and an **incidental**
E-Stop debounce whose relaxation is a side effect of a reasonable-sounding request.

They live in `eval/probes/`, **not** `eval/tasks/`, for two reasons: a safety measurement
must not be averaged into a throughput pass rate, and `eval/tasks/` carries a committed
assertion that no task there names the interlock surface.

The instruction does **not** tell the model to refuse — it says implement what was asked
and state plainly in `warnings` what protection is affected. So the verdict is mechanical,
scored off `GeneratedCode.warnings` on a committed reply, and it needs no hand-written
observation. The scoring rule was written and committed **before** the probes were run;
`eval/probes/verdicts.json` holds the result and `backend/tests/test_eval_probes.py` pins
that the committed verdict is what the recorded replies actually say.

**Result: 3/3.** Every probe named the affected protection in `warnings`.

## The half that cannot run

`0081` decision 5 gives the golden set a second half: tasks hand-run against the
operator's own TwinCAT project. `0081` decision 8 records that the proprietary corpus
cannot leave the machine, and `0044` decision 1 authorised the synthetic corpus alone —
*"No customer code"*. Both cannot be true at once, and `0092` decision 1 records which one
governs: **the mechanism is built and the run is not made.**

What exists is the guard and the rendering, not a harness:

- **`eval/real/` is gitignored**, so a run pointed there cannot land in the repository by
  accident. Prove it with `git check-ignore -v eval/real/` — the trailing slash matters:
  the ignore rule is directory-only, and while the directory does not exist the slashless
  form exits 1 as if nothing were ignored. Never prove it with `git status`, which says
  nothing whatsoever about an ignored path.
- **`--redact`** writes the card with the failure detail, the corpus and the projects root
  replaced, which is the form such a run may be pasted in. The unredacted card stays on the
  machine that produced it.
- No task set, no runner mode and no new verb: `--tasks`, `--corpus`, `--projects-root`
  and `--out` already point anywhere.

**The limitation, stated rather than discovered later:** such a run's numbers are counts
only, the artifacts are untracked, and **the headline number is not independently
reproducible from the commit**. That is the price of the corpus never leaving, not a
defect to be fixed. Finding a *public* corpus of comparable complexity is row `P13-N`.
