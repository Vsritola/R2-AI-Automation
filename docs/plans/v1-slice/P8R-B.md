# Block

**`P8R-B` — price the token-budget default against real code (`DEF-52`).** Adopted
2026-08-19 by `0066`, at the gate following `P8-A`'s measurement of a real TwinCAT project.

| Field | Value |
|---|---|
| Row | `PROGRESS.md:217`, Phase 8R |
| Lane | `L3` |
| Dep | — |
| Proof | `ev:m2-p8rb-budget-pricing.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **One, expected** — but it records *the operator's answer*, and cannot be written before they give it |

Every line number here was derived at `439500e`. **Re-derive before relying on one.**

## What this block is, and the one way it can fail

**The deliverable is a priced comparison put to the operator in plain language, with a cost
against each option.** `0066` decision 7: **this row does not pick a number.**

> *A session that picks a new default without that gate has skipped the only part of this
> row that needed a human.*

That is the failure mode, and it is seductive, because after two hours of measurement the
right number will feel obvious. **It is a cost decision, not a tuning decision.** Every
option that admits more code costs real money on every single request, forever, for a
person who is not the one choosing.

## The gap, as measured — cite it, do not re-derive it

`P8-A`, evidence `m2-p8a-real-project-measurement.txt` at **`c02eea8`** (RC-1: block id and
SHA, never a path):

| | operator's real project | bundled fixture |
|---|---|---|
| candidate nodes admitted at the 8000 default | **11 of 79** | **34 of 50** |
| candidate pool priced | **14916** tokens | — |
| `graph_selected_code` allowance | **5354** tokens | — |
| median container size | **2600** bytes | 700 |
| max container size | **64126** bytes | 1677 |
| largest node span | **1716** lines | 31 |

Evidence line refs: `BUNDLE_TOTAL_TOKENS 7179` (`:236`), `CODE_SECTION_ALLOWANCE 5354`
(`:238`, `:497`), `POOL_NODES 79` (`:489`), `CHUNK_TOKENS_TOTAL 14916` (`:493`),
`TOKENS_PER_INCLUDED_NODE 479.0` (`:501`), the falsification line at `:530`.

**The cause is node size, not node count.** And `DEF-33`'s 94-token figure is **not
refuted, it is incomplete**: the real median is **93**, within one token. What a 47-file
synthetic corpus could not show is the **tail** — mean **189**, p90 **548**, max **1864**.
Say that plainly; a record that reads as "the old measurement was wrong" is itself wrong.

## Where the 8000 goes — derive this, it is the spine of every option

```
DEFAULT_TOTAL_BUDGET      = 8000     budget.py:41
RESERVED_OUTPUT_FRACTION  = 0.10     budget.py:48    ->  800 held back for output
                                                        7200 left for input
FIXED_SECTIONS            = {AGENT_INSTRUCTIONS, USER_PROMPT}    budget.py:119-121
ELASTIC_SHARES            = {GRAPH_SELECTED_CODE: 1.0, ...: 0.0} budget.py:130-135
```

Pass 1 funds the fixed sections in priority order; pass 2 gives what survives to the
elastic sections by share, and today `graph_selected_code` takes **all** of it
(`budget.py:321-350`).

**So `5354` is not a constant and must never be quoted as one.** It is the residue after
the output reserve and the fixed sections, on one particular run with one particular
question. On that run the fixed sections consumed `7200 − 5354 = 1846` tokens. **A longer
question shrinks the code allowance directly** — which is itself worth showing the
operator, because it means the budget they experience moves with what they type.

`resolve_total_budget` (`budget.py:202-221`) resolves **request → `AUTOMATIONAI_CONTEXT_BUDGET`
(`BUDGET_ENV`, `budget.py:35`) → `DEFAULT_TOTAL_BUDGET`**, and ignores an unparseable or
non-positive environment value rather than raising. **8000 is a default, not a cap.**
Nothing here is unfixable; the question is what a user gets *without choosing*.

## The finding that changes the shape of the conversation

**The exclusion is already served, and the page throws it away.**

| fact | where |
|---|---|
| `ContextSection.excluded: list[str]` | `budget.py:180` |
| `ContextBundle.sections: list[ContextSection]` | `budget.py:197` |
| `/context/preview` returns `ContextBundle` | `routes/context.py:85` |
| its docstring: *"What this tool would send an LLM, **and what it would leave out**"* | `routes/context.py:86` |
| `excluded` is **required** in the frozen contract | `contracts/schemas/ContextBundle.schema.json:19,29` |
| occurrences of `excluded` in `backend/app/ui/app.js` | **0** |

**So "surface the exclusion where the engineer will see it" needs no contract change and
no new endpoint.** Every excluded chunk id is already on the wire, already required, already
frozen. It is a **UI-only** change.

**Derive this yourself before relying on it.** A grep over `backend/app/routes/*.py` for
`excluded` returns nothing and reads as "not on the wire" — the field rides on the response
*model*, not on the route body, so the obvious check is blind to the question. That mistake
was made and corrected while authoring this brief.

**Consequence for scope:** the cheap option lives in `backend/app/ui/**`, which is
**`P8-C`'s lane this phase**. This row prices it; it does not build it. If the operator
chooses it, it becomes a row, or a fold-in to `P8-C` by record — **not this block's diff.**

## Precondition — and the line this block may not cross

**This row cannot be executed without the operator's real project.** `0066` decision 7 and
the row both say so. Confirm availability at the open gate, before any measurement work.

**If it is not available:** measure nothing, invent nothing, and **do not substitute the
fixture** — a fixture measurement is what produced the mis-calibration this row exists to
fix. Record `BLOCKED: the operator's project was not available this session` and halt. The
pricing half that rests only on `P8-A`'s already-committed numbers may still be written.

**Redaction — binding.** The project's **name, contents, location and customer** have never
been disclosed to any session and **must not be requested**. Only **aggregate numbers**
leave the machine: counts, token totals, byte sizes, percentiles. **No file name, no
identifier, no path, no code fragment** enters the evidence file or the record. `P8-A`
established this and its evidence conforms; match it exactly and say in the evidence that
the redaction was applied.

## The four options to price

Present all four. Give each a plain-language name, what it fixes, what it costs **on every
request**, and what it leaves broken.

| | option | what it does |
|---|---|---|
| **A** | **Keep 8000; show what was left out** | The engineer sees the exclusion instead of silently getting a thin answer. Data already on the wire; UI-only. **Costs nothing per request.** Fixes the *surprise*, not the *thinness* |
| **B** | **Raise the default to a fixed larger number** | Everyone gets more code every time. Simple, predictable, and **the cost lands on every request whether the project needs it or not** |
| **C** | **Scale the default to project size** | Small projects stay cheap, large ones get room. **Most expensive to build and the hardest to explain** — the same question costs different amounts on different projects, which is surprising in its own way |
| **D** | **Keep 8000; document `AUTOMATIONAI_CONTEXT_BUDGET`** | Costs nothing and changes nothing for anyone who does not read the docs. **Honest only if paired with A**, otherwise it tells people to fix a problem they cannot see |

**A and D are not rivals to B and C** — they address a different half. Say so, rather than
presenting four mutually exclusive choices. The genuine fork is *"do we spend more money by
default, or do we make the current limit visible?"*, and it is legitimate to do both.

## Pricing honestly — the constraint that will tempt an invention

**No monetary figure exists anywhere in this repository.** `0044` owns the cost gate and
records no price per token; the default provider is `anthropic_cli` with model
`claude-opus-5` (`routes/generate.py:140`, `:153`).

So:

1. **Price in tokens first.** Tokens per request, and the multiple against today's 8000 —
   these are derived and need no external fact.
2. **A money figure is an assumption and must be labelled one**, with its source and date
   named inline, or **asked of the operator** (they know their own plan). **Do not quote a
   price as though the repository knew it.**
3. **Give the multiplier, not just the total.** "Option B triples what leaves on every
   request" survives a price change; "$0.04 per request" does not.
4. **One Generate press is one to three calls** (`STRUCTURED_MAX_ATTEMPTS`). A per-request
   figure that ignores retries understates the real cost by up to 3×. Derive the constant
   rather than trusting this sentence.

## How to put the question

`run-block` §1.2's gate discipline, and the standing rule for this operator: **plain
language, pros and cons in ordinary words, real-world implications, and a recommendation.**
Keep the options short — a long option list has been rejected here before, and re-asking
the same question with shorter descriptions was accepted immediately.

**Recommend one.** A comparison with no recommendation pushes the judgement back onto the
person who asked for the analysis.

## Exit criteria

1. The four options are priced **in tokens**, each with what it fixes, what it costs per
   request, and what it leaves broken.
2. Every money figure is either **absent**, **labelled as an assumption with its source**,
   or **supplied by the operator**.
3. The `5354` figure is presented as a **residue, not a constant**, with the arithmetic
   shown.
4. `DEF-33`'s 94-token figure is described as **incomplete, not refuted**.
5. The already-served-but-unread `excluded` field is derived first-hand and named as making
   option A cheap.
6. The question is **put to the operator**, and their answer is recorded in a decision
   record. **No default is changed by this block.**
7. Redaction holds: no project name, path, identifier or code fragment in any artifact.
8. `DEF-52`'s register entry is updated to point at the record. Mind the append convention
   — a closure is appended, and the **last** `Status:` on the line is the live one.
9. Preflight exits 0. The row is ticked by `close-block.ps1`, never by hand. `proof:` is set
   **by hand and last**, and the turn is **not** ended between setting it and the tick.

## Halt conditions

- **Changing `DEFAULT_TOTAL_BUDGET`, `RESERVED_OUTPUT_FRACTION`, `ELASTIC_SHARES` or
  `resolve_total_budget` → halt.** That is the whole point of the row.
- Building option A's UI → `backend/app/ui/**` is `P8-C`'s lane this phase. Halt.
- Any change to `ContextBundle`, `ContextSection` or `contracts/schemas/**` → frozen
  envelope, halt.
- Any edit under `backend/app/graph/**` → lane `L1`, halt.
- The operator's project unavailable → `BLOCKED:`, as above. **Do not substitute the
  fixture.**
- A real model call → not authorised by this brief. The measurement is of what *would* be
  sent (`/context/preview`), not of a generation.
- **This brief does not confer `OBSERVED:`.**

## Out of scope — named and left

- Implementing whichever option is chosen. This row produces the priced question and the
  record of the answer.
- `DEF-50` and the diagram's seed limit — `P8-C`. Both are "a number tuned against a
  47-file corpus", and they are still **two separate questions with two separate costs**.
- Whether the bundled corpus should itself be replaced with something realistic. Raised by
  `P8-A`'s candidate and still unowned; `P8-D` owns only the lossy-container half.
- `DEF-38`, the retention policy (`0038` decision 4), and `0064` decisions 4 and 5.
