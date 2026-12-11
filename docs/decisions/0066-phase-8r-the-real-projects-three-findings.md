# 0066 — Phase 8R: the three findings the real project produced

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the operator, at the gate that opened when `P8-A` closed. The opening
  ask was *"looks like our tests surfaced a number of issues, let's create a plan to get
  them all resolved"*. Two questions were put in plain language with costs and a
  recommendation. **Q1 — how wide the plan should be:** the operator chose *"the three
  test findings only"*, the recommended option, over two wider options that would have
  added `DEF-37`, `DEF-38`, `DEF-47`, `DEF-49` and the data-directory retention policy.
  **Q2 — what runs first:** the operator chose *"the lost-warnings fix, `DEF-51`"*, also
  the recommended option, over executing `P8-B` first on the strength of its existing
  brief.
- **Helpers:** solo. **This session is not counted as a forty-second consecutive decline**
  and the streak recorded at `0062` stands at **41**. The question was not put separately:
  this session's own system prompt independently forbids agent and workflow use unless
  requested, which *agrees* with the standing answer rather than conflicting with it. The
  same non-increment `0063`, `0064` and `0065` recorded — noted again so a later session
  does not inflate a streak from a question that was never asked.
- **Block:** none — a planning commit, the same shape as `0065`'s `d86dea0` and `0063`'s
  `7aa2aa4`. Base commit `31b448105cb836abb9b6244c13b7758431000c9f`.
- **Scope of this record:** this file; a new `### Phase 8R` section in `PROGRESS.md`
  carrying two `todo` rows; one amended `dep:` field on `P8-B`; one amended scope clause
  on `P8-C`; one new candidate bullet; and three `Disposition` sentences in
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3. **No product source is edited** — nothing under
  `backend/`, `frontend/`, `contracts/` or `installer/`. No row is ticked, no block is
  closed, nothing is deleted.
- **Related:** `0065` (the phase whose measurement produced these findings), `0024` Q3/Q4
  (the warning channel `DEF-51` fails to use), `0030` decision 4 (the budget precedence
  `DEF-52` sits on), `0044` (the cost gate `P8R-B` reports to), `0027` decision 2
  (`/graph/query` returns no edges, which is why the diagram re-seeds), `0020` Decision 6
  (frozen surfaces halt however reversible), `0038` decision 4 (the retention policy this
  phase does **not** discharge).

## Context

`P8-A` measured the graph against a real TwinCAT project — the first real corpus this
product has ever seen — and registered three defects. All three are **open and unowned**;
none has a row, and a defect with no row will not appear on the board and will not be
picked up by `run-block` §1. This record gives two of them rows and folds the third into a
row that already exists.

The measurement is `docs/verification/evidence/m2-p8a-real-project-measurement.txt` at
commit `09f5a8bb41bd295ccf2fd4418d7e87222978fc78`. Every number quoted below comes from
it; none is argued from the fixture.

The three findings verified first-hand before this record was written, at
`31b448105cb836abb9b6244c13b7758431000c9f`:

- `grep -rn '\.append_warnings(' backend/app/` exits **1 with empty output** — that
  absence being `DEF-51`. The escaped dot matters: the unescaped form matches the `f ` of
  `def append_warnings(` and returns a false hit, which is the trap `P8-A` met and
  recorded.
- `backend/app/ui/app.js:1122` and `:1373` both send exactly
  `postJson(GRAPH_QUERY_URL, token, { kinds: ["file"] })` with no `limit`, against
  `DEFAULT_QUERY_LIMIT = 200` / `MAX_QUERY_LIMIT = 5000` at `store.py:69-70` — `DEF-50`.
- `resolve_total_budget` (`backend/app/context/budget.py:202`) resolves request → env →
  default, so the shipped 8000 is a **default** and not a ceiling — `DEF-52`.

## Decisions

**1. Phase 8R is adopted: two rows, `P8R-A` and `P8R-B`.** The name follows this
repository's own remediation idiom — `0R`, `2R`, `4R` and `7R` are each a phase that fixes
what the preceding phase found. Phase 8 measured; Phase 8R fixes. **A third row was
considered and declined** in favour of decision 6 below.

**2. Scope is the three `P8-A` findings and nothing else, and what was declined is named
here so the omission reads as a decision rather than an oversight.** Two wider options
were put and both were declined: `DEF-37` (the close script dying on a git line-ending
warning, workaround already known and in `CLAUDE.md`), `DEF-38` (`0017`'s
`resolve_external_binary` and `ensure_asset` seams, promised as binding on v1.0 and never
built), `DEF-47` (the apply path dropping the trailing newline inside an `<Implementation>`
CDATA), `DEF-49` (`/docs`, `/redoc` and `/openapi.json` answering without a token, plus the
missing enumeration test), and the data-directory retention policy (`0038` decision 4).
**`DEF-38` remains the strongest single argument against calling v1.0 complete** — `0065`
decision 7 said so and this record does not soften it. It is still unowned, still has no
row, and this phase does not touch it.

**3. `P8R-A` runs before `P8-B`, enforced by the board; and before `P8-C`/`P8-D`/`P8-E`,
which the board cannot enforce.**
The operator's Q2 answer. The reasoning is recorded because it is the thing a later session
should argue with, not the ordering: `DEF-51` is the only one of the three findings where
the product **actively loses information on every ingest of a real project** — 299 resolver
warnings produced and discarded on the measured run, against **0** rows in
`ingest_warnings` — whereas `DEF-50` and `DEF-52` both cap or exclude *and say so*, so the
engineer is at least told the view is partial. Encoded as `dep:P8R-A` on `P8-B`.

**This is a sequencing dependency, not a causal one, and the `P8-B` row says so in
terms.** Either order rebases cleanly: `P8-B`'s edits land at `project_walk.py:207` and
`P8R-A`'s at `:191`. It is encoded anyway for three reasons — both rows are lane `L1` and
`L1` is single-writer so they can never be concurrent; `run-block` §1 takes the first
actionable row in **board order**, which without the dep would be `P8-B`; and a decision
left only in a record is a decision the next operator gate re-litigates.

**The dep does only that much, and the limit is recorded because it was measured rather
than assumed.** With `P8-B` blocked, `scripts/board.ps1` prints `NEXT` as
`P8-C, P8-D, P8-E, P8R-A, P8R-B` — Phase 8R sits *after* Phase 8 in the file, so all three
of `P8-C`, `P8-D` and `P8-E` still precede `P8R-A` in board order, and a session following
`run-block` §1 literally would propose `P8-C`. **`dep:` was deliberately not extended to
those three to force it.** None of them depends on `P8R-A` in any sense — `P8-D` adds a
lossy fixture, `P8-E` writes a record — and a dependency asserted in order to express a
priority is a false statement the next session has to unpick, in the one file whose job is
to be true. **The board has no priority field and this record does not invent one.**
Priority lives where `0065` decision 1 already put its tiering: in the phase preamble,
which `PROGRESS.md` now carries at the head of **both** Phase 8 and Phase 8R, and in the
`run-block` §1.2 operator gate, which is never skipped and is where a human confirms the
row anyway. A session that reads the `NEXT` line and skips the preamble will propose the
wrong row — a known and accepted limit of the board, stated here rather than discovered
later.

**4. `DEF-51`'s call site is already correct, and this is recorded so `P8R-A` does not
re-derive it.** `_persist` (`backend/app/graph/project_walk.py:185-191`) calls
`resolve_references` **after** `store.index_file(result, project)` has run for every file
in the batch, and `return len(warnings)` sits at `:191` — so the missing call belongs
immediately above that return, inside the same `try`. That is precisely the ordering `append_warnings`' own contract demands —
*"the caller invokes it exactly once per ingest, strictly after `index_file` has run for
every file its warnings name, or phase 1's delete silently erases them (`0024` Q3)"*
(`store.py:966-970`). So the sink exists, is pinned by four tests (`0024` Q5.4–Q5.7), is
reached at the right moment, and is never called. **The change is the call, not a design.**

**Two consequences that bound `P8R-A`'s risk and are stated so its brief starts from
them:** `ingest_warnings` is exposed by **no HTTP route** — every reference under
`backend/app/` is in `schema.py`, `store.py` or a comment — so persisting rows changes **no
frozen envelope**. And the flooding concern the tests pin (`test_builder.py:452`) does not
arise at this call site, because `index_file` owns the per-file
`DELETE FROM ingest_warnings WHERE file = ?` and has already run.

**5. Two questions `P8R-A`'s brief must settle, and its executing session may not decide
either in flight.**

- **Is persisting the whole fix?** Writing 299 rows that nothing reads helps nobody. The
  harm `DEF-51` names is that the engineer never learns *which* references were ambiguous.
  Surfacing them — a new `IngestSummary` field, a route, a line in the page — **adds a
  public contract**, so a session concluding that it is required **halts and takes a
  record** (`0020` Decision 6, `run-block` §5). If the brief resolves the row as
  persist-only, it must say the surfacing was **considered and deferred**, and name what
  would own it.
- **What proves it?** `testdata/project/PlantLine` produces **0** resolver warnings by
  construction, so the corpus this repository ships **cannot demonstrate the fix works**.
  A fixture carrying a deliberately ambiguous reference is needed. That is a `testdata/**`
  change and therefore sits beside `P8-D`, but it is **not the same question**: `P8-D`
  needs the `.gitattributes` `-text` reasoning because its fixture's *bytes* are the point,
  whereas an ambiguous-reference fixture is ordinary text pinned by a count. The brief
  states which it is; it does not inherit `P8-D`'s answer.

**6. `DEF-50` is folded into `P8-C`'s scope rather than given a row of its own.** Its own
register entry already points there — *"which is exactly what `P8-C` (diagram legibility,
`dep:P8-A`) will have to weigh"*. `P8-C` is `todo`, lane `L2`, `dep:P8-A`, and ships
`spec:-`, so its brief is unwritten and costs nothing to widen; both rows would edit the
same two files in the same lane. A second row there is duplication, and duplication in a
serial lane is how two locally-correct changes produce a module nobody designed.

**What this does not authorise:** sending `limit: 5000`. `DEF-50`'s entry says the fix is
**not** obviously that, because a 5000-seed traversal at `depth 6 / max_nodes 2000` is a
different performance question — and answering it is the work, not the constant.

**7. `P8R-B` brings the operator priced options; it does not pick a number.** `DEF-52` is a
**cost** decision, not a tuning one: the shipped 8000-token default admits 11 of 79
candidate nodes on real code against 34 of 50 on the fixture, and every option that admits
more costs real money on every request. `0044` owns the cost gate. The row's deliverable is
the measured comparison — raise the default, scale it to project size, or keep it and
surface the exclusion where the engineer will see it — with a price against each, put to
the operator in plain language. **A session that picks a new default without that gate has
skipped the only part of this row that needed a human.**

**8. `P8R-A` and `P8R-B` ship `spec:-`.** The executing session authors the brief, commits
it, and executes in a **fresh** session (`run-block` §1.3) — the same shape as `0065`
decision 6, and the same fork that has been put and answered identically at every `spec:-`
row from `P1-A` to `P8-A`.

**9. This phase discharges no standing obligation, and the list is unchanged from `0065`
decision 7.** Still unowned: `DEF-38`; the data-directory retention policy (`0038`
decision 4); `0064` decisions 4 and 5 with `DEF-49`; `DEF-47`; `DEF-37`. Fixing what
`P8-A` measured is not the same as finishing v1.0, and this record does not let the two be
confused.

**10. `DEF-23`'s register entry still reads `open, due W5-F` for a defect that shipped its
fix.** Found while auditing §1.3 for this record: the `attrs`/`json.dumps` seam was fixed
at `P0-A` (W5-F Tasks 1–2, commit `3d8a379`) and its store-seam test landed at `P1-C`,
which is `done`. The entry was never updated. **Not corrected here** — this record's scope
is the three `P8-A` findings, and a register entry rewritten in passing by a record that
does not own it is exactly the drift `0060` and `0061` had to unpick. It is named here and
added to `PROGRESS.md`'s Candidates section, which is the documented home for real work
with no id.

## What this record does not do

- It does **not** tick a row, close a block, or push. The session that writes it ends with
  the planning commit unpushed; the next block's close carries it.
- It does **not** author either brief. `P8R-A` and `P8R-B` ship `spec:-` by decision 8.
- It does **not** fix anything. No file under `backend/` is edited by this commit.
- It does **not** decide `DEF-50`'s limit, `DEF-52`'s default, or whether `DEF-51`'s
  warnings are surfaced. Those are the three questions the rows exist to answer.
