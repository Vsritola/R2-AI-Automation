# 0034 — a maintainable library of language and vendor rules: real, owned, and deliberately after the v1.0 slice

- **Status:** Accepted
- **Date:** 2026-08-14
- **Block:** none. This record belongs to no row. It was raised at the `P2-F` brief-authoring
  session's opening gate, **ahead of that session's technical questions and as its own
  interruption**, because being asked at the end of a gate about something else is precisely
  how it was deferred three times.
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-14. The question was put in the plain-language form
  `V1_SLICE_MASTER_PLAN.md` §11.4 requires — what it is, why it matters, three options with
  real-world pros and cons, and a named recommendation. **Verbatim answer: "Write it down as a
  decided next-phase item (Recommended)."**
- **Scope:** `docs/decisions/` (this file only) and `PROGRESS.md`'s "Candidates" section.
  **No code, no dependency, no contract, no schema, no prompt, no board row, no change to any
  frozen surface.** This record decides *when* and *that*, not *what*.

---

## Context — what was raised, and how many times it was carried

The idea is the operator's, recorded verbatim at `0031:227-230` when it arrived as a
first-round answer to a question about something else entirely:

> *"The library already shipped with the product, with the ability to add new libraries, have
> the AI create and edit the libraries and select different libraries. It should also support
> the updating of libraries for when new updates are created for a programming language."*

`0031` decision 4 recorded it rather than acting on it, correctly: `CLAUDE.md`'s Scope section
forbids adding a feature a block's brief does not name. It was then carried in `0031`'s "Not
decided here" (`:354-356`), again in `0032`'s (`:324-326`), and again in `0033`'s (`:252-255`),
where the entry says on its face that this is the fourth carry and that it is "still owed an
answer".

An item carried four times without a decision is not being deferred. It is being avoided. The
harm is the same shape this repository has now caught three times — `DEF-24`, `DEF-29`, and
`P2-E.md` fact 12 — a belief that something is handled because a document mentions it.

## What exists today — re-derived at `80a286c`, not taken from the earlier records

Everything this product knows about Structured Text is either compiled into Python or written
into a single file, and none of it is reachable by a user:

- **The language knowledge is source code.** `backend/app/parsers/st_parser.py` (861 lines),
  `twincat_unwrap.py`, `line_map.py` and `serializer_twincat.py` are TwinCAT-specific and are
  not configurable at run time by anything.
- **There is exactly one prompt template on disk** — `backend/prompts/generate_st.md`. It is
  loaded by id through `load_template()`, which validates that the file's front-matter `id`
  matches the filename (`llm/structured.py:212-217`), and the only id in the product is the
  constant `GENERATE_ST_TEMPLATE_ID = "generate_st"` (`:51`, rendered at `:220-231`).
  **That loader is the seam this feature would build on**, and it already exists.
- **No user-editable rule set of any kind exists**, no selection surface, and no versioning of
  language knowledge. `backend/app/routes/settings.py` is a 17-line stub that persists nothing.
- **`W6-A`, `W6-C` and `W6-D` are `cut`** on the board — "tree-sitter C++/C#/SQL wrappers —
  v1.0 is Structured Text only."

The blueprint's own hook is `BLUEPRINT_V2_4.md:13`: *"IEC 61131-3 Structured Text — **TwinCAT 3
/ Beckhoff first**."* The word *first* was always a promise of a second, and nothing in the
repository has ever discharged it.

---

## Decision 1 — the item is real product work, not a note, and it is not dropped

It describes a genuine maintenance property: Structured Text is not one language. Vendors
differ, dialects move, and today the only way to teach this tool anything new about the
language is for a developer to edit Python and ship a build. That is a real limitation of a
tool whose stated first-class subject is a vendor-specific dialect (`BLUEPRINT_V2_4.md:13`),
and the operator identified it unprompted.

Rejected: **deleting the item.** The cheapest option, and the one this repository's own
convention forbids — `PROGRESS.md:36`: *"`cut` rows stay visible with a reason. A deleted row
is a fact nobody can recover."* Dropping it would also have been the fifth consecutive
non-answer, dressed as an answer.

## Decision 2 — it lands after the v1.0 slice, and the reason is recorded so it is not re-argued

**Not in the v1.0 slice.** The remaining distance to the slice's own exit — a human clicking
the whole journey — is five board rows: `P2-F`, `P2-G`, `P3-A`, `P3-B`, `P3-C`. Four of those
five are `spec:-` at this record's date, and under `run-block` §1's one-block-one-session rule
with brief authoring split out, that is on the order of nine or ten sittings. This feature
would add a design pass, a storage format, a selection surface, a settings surface that does
not exist, and a safety question (decision 4 below) — for capability that changes nothing a
user can see in the demo the slice exists to produce.

That is exactly the trade `V1_SLICE_MASTER_PLAN.md` §5.5's sacrifice order is built around, and
`0033` decision 3 took the mirror-image decision the other way for `P2-G` two commits ago: a
step the journey *needs* stays in and gets a row; a capability the journey does not need waits.
Both decisions are the same rule applied honestly.

Rejected: **building it inside the current slice.** Named so the record shows it was weighed.
It is a defensible choice for a project with more runway; it is not defensible for a slice
whose entire margin `V1_SLICE_MASTER_PLAN.md:347-350` puts at "roughly four sessions of slack
where there were none" — "one bad day of margin", to be spent "on the first thing that
overruns, not on adding scope back".

**"After the v1.0 slice" is deliberately not pinned to a version number.** Whether it is v1.1
or v2.0 depends on the corporate-migration path `P4-C` is already scheduled to write into
`BLUEPRINT_V2_5.md` §17, and choosing now would be a guess wearing a decision's clothes.

## Decision 3 — it becomes a named candidate on the board pointing at this record, and a `P4-C` input

Two placements, and neither is a new row:

1. **`PROGRESS.md`'s "Candidates — named, not yet owned" section** gains a bullet naming this
   record. That section is explicitly for "real work with no id, no lane and no dep yet"
   (`PROGRESS.md:240-242`), which is exactly what this is. It is deliberately **not** a
   `- [ ]` row: `board.ps1` parses any checkbox line as a board row and would demand seven
   fields this item cannot honestly supply.
2. **`P4-C`'s blueprint pass inherits it.** `P4-C` already owns `BLUEPRINT_V2_5.md` including
   the new §17 corporate-migration path (`PROGRESS.md:105`). A language-and-vendor rule library
   is a §17-adjacent statement about how the product grows past one vendor, and V2.5 is the
   right document to say so in. This record is the input; `P4-C` is not blocked by it and does
   not have to adopt it.

**What changes as of this record:** the item stops being an unowned note that resurfaces in
every decision record's "Not decided here" list. `0035` and everything after it should **not**
carry it forward again — it is answered, and the answer is here.

## Decision 4 — the self-editing part is flagged now as safety-critical, and is not pre-approved

The operator's phrasing includes *"have the AI create and edit the libraries"*. That half is
recorded separately because it is not the same size as the rest of the idea.

A rule set the model can rewrite, feeding a code generator whose output is rewrapped into an
engineer's `.TcPOU` and — once `P2-G` lands — written into their project, is a path by which
model-authored content influences the apply gate. `run-block` §5 puts the apply/serialization
gate on the safety-critical list, and `0031` decision 5 established that repository content
reaching the model is untrusted. A self-editing rule library sits on the join of those two
facts. **Whatever block eventually builds this halts on that question and takes its own
record**, however reversible the change looks (`0020` Decision 6). Recording it here means the
future block meets the question in its brief rather than discovering it in flight.

This is a flag, not a refusal. Nothing about the feature is ruled out.

---

## What this record does not decide

Named so the future block's brief starts from a known-empty list rather than an assumed one:

- **The design.** Whether a "library" is a set of prompt fragments, a grammar, a lint/rule
  file, a vendor profile, or several of those. Nothing here constrains it.
- **The storage format and location.** `backend/prompts/`'s front-matter-plus-Markdown
  template shape is the obvious precedent and is not thereby the decision.
- **Whether the model may edit a library** — decision 4 above defers this deliberately and
  flags it, rather than leaving it to be assumed either way.
- **The update mechanism** for "when new updates are created for a programming language" —
  the operator's own words, and the hardest part of the idea.
- **Which release it lands in.** Decision 2.
- **Whether any second vendor is in scope at all**, which is a product question above this
  record's pay grade and belongs with `BLUEPRINT_V2_4.md:13`'s "first".

## Consequences

- An item carried in three consecutive decision records is answered, and the carry stops.
- The board gains one candidate bullet. It gains no row, no dependency and no work.
- The v1.0 slice's remaining path is unchanged: `P2-F`, `P2-G`, `P3-A`, `P3-B`, `P3-C`.
- A future block that builds this arrives knowing the self-editing question halts, which is
  the one part of the idea that could otherwise ship as an in-flight decision.
- `BLUEPRINT_V2_4.md:13`'s "first" now has a record behind it instead of an implication.
