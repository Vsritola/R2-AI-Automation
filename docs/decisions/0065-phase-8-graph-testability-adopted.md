# 0065 — Phase 8, graph testability, and the corpus that cannot leave its machine

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the operator, at the **board-exhausted gate** that opened the moment
  `P7R-D` closed. `scripts/board.ps1` printed `NEXT: none actionable` over **52 `done` /
  15 `cut` / 0 `todo`**. Two questions were put in plain language with costs and a
  recommendation. **Q1 — which of five proposed blocks to adopt:** the operator chose
  *"`P8-A` and `P8-B` now, brief `C`/`D`/`E` as lower priority"*, the recommended option.
  **Q2 — how `P8-A` gets a real project to measure:** the operator chose *"target machine,
  lane `USER`, numbers only"*, also the recommended option, after disclosing that the real
  TwinCAT project **cannot leave the target computer** and asking for advice between four
  routes.
- **Helpers:** solo. **This session is not counted as a forty-second consecutive decline**
  and the streak recorded at `0062` stands at **41**. The question was not put separately:
  this session's own system prompt independently forbids agent and workflow use unless
  requested, which *agrees* with the standing answer rather than conflicting with it.
  Recorded this way deliberately — the same non-increment `0063` and `0064` made — so a
  later session does not inflate a streak from a question that was never asked.
- **Block:** none — a planning commit, the same shape as `0063`'s `7aa2aa4` and the
  earlier `9b437cd`. Base commit `b1cd4e590cb7be9ce2936a5773a67cd739737585`.
- **Scope of this record:** this file, `docs/plans/v1-slice/P8-PLAN.md`, the two briefs
  `P8-A.md` and `P8-B.md`, and a new `### Phase 8` section in `PROGRESS.md` carrying five
  `todo` rows. **No product source is edited** — nothing under `backend/`, `frontend/`,
  `contracts/` or `installer/`. No row is ticked, no block is closed, nothing is deleted.
- **Related:** `0063` (the precedent for this gate and for adopting candidates into rows),
  `0058` decision 3 (the workspace copy — the second sense of "project"), `0020`
  Decision 6 (frozen surfaces halt however reversible), `0038` decision 4 (the retention
  policy this phase does **not** discharge), `0061` (the three `project_walk.py:46`
  citations that stay wrong on purpose), `0017` (whose unbuilt seams are `DEF-38`).

## Context

The operator's question is what defines this phase:

> since v1.0 is for testing, mostly the part that shows how everything in the code
> connects, what should be done so v1.0 is 100%?

That reframes what "complete" means. The thing under test is the **graph** — the view that
shows how code connects — so the question is not *what features are missing* but **what
would make a test session's findings wrong, or unreadable?** Five candidates answer it;
two of them can produce actively false findings and three cannot.

The corpus problem is the harder half. Every tuned number in the product descends from a
single 47-file synthetic fixture, and `PROGRESS.md` candidate [24] has said in terms that
**no real project has ever been measured**. The operator has a real TwinCAT project, and it
cannot be copied off the machine it lives on.

## Decisions

**1. Phase 8 is adopted: five rows, tiered, in board order `P8-A` … `P8-E`.**
Tier 1 is `P8-A` and `P8-B`; tier 2 is `P8-C` and `P8-D`; tier 3 is `P8-E`. **The tiering
criterion is recorded because it is the thing a later session should argue with, not the
ids:** tier 1 contains the only two blocks that can make a test session's findings
*wrong*. The rest make testing slower or uglier, not misleading.

**2. `P8-A` runs on the target machine, lane `USER`, and the project's source never
crosses the boundary.** The agent writes a measurement script and the operator runs it and
pastes back its output. The script emits **aggregates only** — node and edge counts by
kind, container counts, decode failures, ingest wall time, whether the whole-project view
trips its node ceiling, a real `graph_selected_code` figure, and a degree distribution —
and emits **no file names, symbol names, comments, source text or paths**. Where a name is
genuinely needed to read a number, a salted hash prefix is used and the evidence says so.
The evidence transcribes the pasted output **verbatim and labels it a report rather than
captured output**, exactly as `P7R-D` §3 did.

**Two derived facts make this sound, and both are recorded here so the next session does
not re-litigate them:**

- **The graph path performs no network I/O and calls no LLM.** A recursive grep over
  `backend/app/graph/` and `backend/app/routes/ingest.py` for
  `llm|anthropic|openai|http[sx]?\.|requests\.|urlopen` exits **1 with empty output**.
  The LLM is reached only from `apply.py`, `context/sources.py`, `llm/**`,
  `routes/context.py` and `routes/generate.py`. Ingest and graph-building are pure local
  parsing, so running the measurement beside confidential code moves nothing anywhere.
- This is **the product's intended deployment**, not a workaround. Offline-first on
  `127.0.0.1` exists precisely so the tool can sit next to code that cannot travel.

**3. Testing the real project through a third-party model is declined.** It was offered by
the operator as one of four routes. It would upload the proprietary source to an external
API — the exact disclosure the constraint forbids, with extra steps — and it would produce
nothing this repository could cite as evidence. Recorded rather than left implicit, because
it is a reasonable-sounding option that a later session might re-propose.

**4. A corpus does not need SQL or Wonderware QuickScript, and v1.0 cannot parse them
anyway.** `st_parser.py` is 882 lines with **zero** `NotImplementedError`. `sql_parser.py`
and `quickscript_parser.py` are **42-line stubs with 5 each**, and their blocks `W6-A` and
`W6-C` are both `cut`. **v1.0 parses Structured Text only.** An open-source corpus carrying
all three languages was offered at the gate and not chosen; it remains a candidate, not a
row, and if it is ever taken up it needs TwinCAT only.

**5. `P8-B`'s documentation half is authorised by this record; its rename half is not.**
Naming the three senses of "project" in `CONTEXT.md` and commenting the three setting sites
changes no public contract and is authorised here. **Renaming the fields** —
`source_directory` / `workspace_project` / `plc_project` or similar — **breaks a frozen
HTTP envelope** and therefore takes its own decision record, however reversible it looks
(`0020` Decision 6, `run-block` §5). A `P8-B` session that concludes the rename is right
**halts and takes that record**; it does not decide it in flight. If the fork is resolved
as documentation-only, the record must say the rename was **considered and declined**, so a
later session does not rediscover it as new.

**6. `P8-C`, `P8-D` and `P8-E` ship `spec:-`.** Their scope is carried by their row text
and by `P8-PLAN.md`; the executing session authors the brief and executes in a **fresh**
session per `run-block` §1.3 — the same shape as `P5-A` and `P5-B`, where a record carried
the scope a brief would. This is the fork that has been put to the operator at every
`spec:-` row from `P1-A` to `P3-B` and answered the same way every time.

**7. Phase 8 discharges none of the standing obligations, and the three biggest are named
so their absence is a decision rather than an oversight.** `DEF-38` — `0017`'s
`resolve_external_binary` and `ensure_asset` seams, promised as binding on v1.0 and never
built — is **the strongest single argument against calling v1.0 complete**, and it is
deliberately outside this phase because it is product-promise work, not graph-testability
work. Also untouched: the data-directory retention policy (`0038` decision 4, still
unowned), and `0064` decisions 4 and 5.

## What this record does not do

- It does **not** tick a row, close a block, or push. The session that writes it ends with
  the planning commit and `P7R-D`'s RC-4 verdict commit unpushed; the next block's close
  carries both.
- It does **not** authorise any change to a frozen envelope, to `frontend/**`, or to
  `backend/app/graph/**` beyond what `P8-B`'s brief names — and `backend/app/graph/**` is
  lane `L1`, strictly serial, where **no skill or subagent fan-out may write**.
- It does **not** re-tune `GRAPH_WHOLE_MAX_NODES`, `GRAPH_WHOLE_DEPTH` or the 8000-token
  request cap. `P8-A` **measures**; changing a tuned constant is a separate row with its
  own reasoning.
- It does **not** settle whether an open-source TwinCAT fixture should ever be committed.
  That stays a candidate.
