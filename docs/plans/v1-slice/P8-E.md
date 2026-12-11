# Block

**`P8-E` — the records wrap-up, so that "100%" is defensible.** Adopted 2026-08-19 by
`0065`. Candidate [6].

| Field | Value |
|---|---|
| Row | `PROGRESS.md:201`, Phase 8 |
| Lane | `PLAN` |
| Dep | — |
| Proof | `ev:m2-p8e-records-wrapup.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **One, and it is the deliverable.** `0068` was next free at authoring — **re-derive**, since `P8-C` or `P8-D` may land first |

**This row writes a record, not code.** No file under `backend/` or `frontend/` changes.

Every line number here was derived at `439500e`. **Re-derive before relying on one** — the
row's own citation has already moved once (below).

## Why this row exists

The slice is about to be called complete. Two things would make that claim false in a way a
tester could catch: an acceptance criterion nobody can reach and no record admits, and a
contract surface that declares more than the product produces. Neither is a bug. Both are
**undocumented**, and the difference between "cut deliberately" and "quietly missing" is a
record.

## Clause 1 — the orphaned acceptance criteria

### The row's citation has already moved

The row and candidate [6] cite `MILESTONE_2_MASTER_OUTLINE.md:358`. **It is at `:313`
today.** Re-derive it by content (`grep -n "QuickScript"`), never by line.

### What the census actually shows — derived, and wider than the row says

The outline's acceptance-criteria table (`MILESTONE_2_MASTER_OUTLINE.md:309-318`) names an
owning block for each of eight criteria. Cross-referenced against `PROGRESS.md` and
`docs/verification/evidence/` at `439500e`:

| # | outline's block | board status | evidence file | on disk |
|---|---|---|---|---|
| 1 | `W7-B` | **no row on the board** | `m2-criterion-1-ingest.txt` | **yes** (cited `PROGRESS.md:78`) |
| 2 | `W6-D` | `cut` (`:232`) | `m2-criterion-2-degradation.txt` | **yes** — W3 portion only; the `W6-D` remainder is cut |
| 3 | `W8-D` | **no row on the board** | `m2-criterion-3-crossdomain.txt` | **NO** |
| 4 | `W7-B` | **no row on the board** | `m2-criterion-4-preview.txt` | **yes** (cited `PROGRESS.md:86`) |
| 5 | `W8-D` | **no row on the board** | `m2-criterion-5-linemap.txt` | **yes** — re-homed to `P3-B` (`PROGRESS.md:109`) |
| 6 | `W3-E` | **no row on the board** | `m2-criterion-6-ladder.txt` | **yes** |
| 7 | `W5-I` | `cut` (`:228`) | `m2-criterion-7-netexchange.txt` | **NO** |
| 8 | — | — | `m2-criterion-8-rewrap.txt` | **yes** |

**Three findings the row does not contain, and the record should:**

1. **Not one owning block named in that table is `done`.** Three are `cut`; three
   (`W7-B`, `W3-E`, `W8-D`) **do not exist on the board at all**. The table's Block column
   is a fossil of the original wave plan. Six criteria were nonetheless met, by other
   blocks. **The table is stale, not wrong about the criteria** — say which, precisely, so
   the record does not read as an alarm.
2. **Criterion 7 is orphaned too, and the row names only criterion 3.** Outline `:315`
   assigns *"Two-project NetVar/ADS fixture shows a `network_exchange` edge"* to `W5-I`,
   which is `cut` and depends on `W5-G`, also `cut`, whose own row text reads
   *"`network_exchange` NetVar/ADS/EtherCAT — no v1.0 journey step needs it"*.
3. **Exactly two of eight criteria have no evidence file: 3 and 7.** Both are cross-domain.
   Both are blocked by cut parsers. That is the defensible form of the "100%" claim —
   **six of eight proven, two unreachable by design and now dispositioned** — and it is a
   far better sentence than the row's single-criterion framing.

### The two clauses are one fact

**Criterion 7 is the hinge, and finding it is what makes this record worth writing.** Its
blocker is `network_exchange` — one of clause 2's three producerless edge kinds. The cut
parser is *why* the edge has no producer, and the absent edge is *why* the criterion is
unreachable. Clause 1 and clause 2 are the same decision seen from the requirement end and
the contract end.

**Write them as one record with that spine**, not as two unrelated notes. A record that
lists both without connecting them leaves the next reader to rediscover the connection.

### The disposition has been deferred three times — verify that, do not inherit it

The claim *"no decision record dispositions it by name"* is load-bearing and was checked at
authoring. `grep -rln "criterion 3"` over `docs/decisions/` returns three files, and **two
are false positives** about a different criterion 3:

| file | what it says | dispositions it? |
|---|---|---|
| `0027:106` | *its own block's* exit criterion 3 | **no** — different subject |
| `0041:134` | *its own brief's* exit criterion 3 | **no** — different subject |
| `0040:440-444` | "Not decided here — **Acceptance criterion 3.** Orphaned … and no record dispositions it by name" | **no** — it names the gap and explicitly declines to close it |

So the orphan has been **named and deferred at least three times** — `P3-B`'s brief
(2026-08-15), `0040`'s *Not decided here*, and `P4-A`'s row text — and never dispositioned.
**Re-run that grep and record its output.** Escape the search term carefully; an unescaped
`.` has falsified an absence claim in this repository before.

## Clause 2 — the declared surface is wider than the produced surface

### The row understates it. Correct the scope in the record.

The row says *"three edge kinds"*. `P8-B` derived the real census **two independent ways,
cross-checked** — a static search for every `NodeKind.` / `EdgeKind.` reference under
`backend/app/`, and an actual ingest of `testdata/project/PlantLine` with the kind columns
counted — and recorded it in `CONTEXT.md:118-153` at `c9069eb`:

- **4 of 7 edge kinds** have a producer.
- **5 of 10 node kinds** have a producer. `script`, `hmi_tag`, `db_table`, `db_column` and
  `db_routine` have none, and are exactly as undispositioned as the three edge kinds.
- **1 of 4 domains.** Every producer stamps `Domain.PLC`; the only other `Domain.`
  reference is a case-folding set in `models.py`, not a producer.

**Cite `c9069eb` and re-derive rather than re-invent.** The brief-authoring cost of this
clause is mostly already paid.

### `reads` is the trap, and a record that merges it with the other three is wrong

| | `reads` | `sql_touches` / `tag_bind` / `network_exchange` |
|---|---|---|
| producer | **yes** — `builder.py` harvest map | **none anywhere** |
| count on the corpus | **0** | 0 |
| why 0 | this corpus does not exercise it | nothing can construct one |

The numbers are identical and the conditions are not. `CONTEXT.md` keeps the columns
separate for exactly this reason, and the record must too. **A single "these kinds count
zero" list is the wrong shape.**

### What the declared surface consists of

For the three with no producer: an enum member (`graph/models.py:65-74`), a JSON-schema
clause, a model validator (`NetworkProtocol`, `models.py:77-83`), and a partial index
(`graph/schema.py`). `builder.py` says so outright — *"`tag_bind` has no harvest key in
W5"*. **A tester reading the contract will expect them to work.**

There is already a test carrying half this correction:
`test_the_focused_view_asks_for_the_four_code_edge_kinds`
(`backend/tests/test_ui_graphview.py:456-486`) records that a brief asserted `EdgeKind`
*"has exactly four values … There is no fifth"* and that this was **wrong** — seven — and
names the cause: the brief cited `:65-71`, a range stopping exactly after `WRITES`. **Cite
that test.** It is the precedent that this gap has already misled a session once.

## What this record must not claim

The row is explicit, and it is guarding against a record that quietly inflates itself:

- **Not `DEF-38`** — `0017`'s `resolve_external_binary` / `ensure_asset` seams. `0065` and
  `0066` both name it as the strongest single argument against calling v1.0 complete, and
  it still has **no row**. A wrap-up record that does not say this is a wrap-up record that
  misleads.
- **Not the data-directory retention policy** (`0038` decision 4).
- **Not `0064` decisions 4 and 5**, `DEF-49`, `DEF-47`, `DEF-37`.

**State the undischarged obligations by name in the record.** The record's value is that it
is honest about what remains, and a "records wrap-up" that lists only what it closed is the
exact failure it exists to prevent.

## Two housekeeping items derived at authoring — fold both in

### 1. The preflight gate count is a **non-finding**. Close it, do not chase it.

`P8-B` noticed that `V1_SLICE_MASTER_PLAN.md:886` calls preflight *"ten local gates"* while
`CLAUDE.md` says nine, and left it as *"One of the two is wrong."* **Checked at authoring:
they agree.** `scripts/preflight.ps1` numbers its own steps in comments:

```
# 0.  .NET SDK band assertion          :23
# 1.  Repo-local .venv                 :44
# 2.  Interpreter assertion            :56
# 3.  Hashed dependency install        :69
# 4.  Python Linter                    :72
# 5.  Python Type Checker              :75
# 6.  Python Tests                     :78
# 7.  .NET Format Verify               :81
# 8.  .NET Build                       :84
# 9.  .NET Tests                       :87
```

Ten steps, numbered 0–9. The master plan's "ten" counts 0–9 inclusive; `CLAUDE.md`'s "nine"
counts 1–9 and names Gate 0 separately in its very next sentence. **No edit is owed.**
Record it as checked-and-closed so the next session does not spend the same twenty minutes.

### 2. `DEF-51`'s register entry is stale

`MILESTONE_2_MASTER_OUTLINE.md` §1.3 line 87 still reads `Status: open, owned by P8R-A`.
`P8R-A` closed at `b935f4f`. Two consecutive blocks have deliberately left it, on the same
standing as `DEF-23`. **This is the records row; it is the natural owner.** Fixing it is
one line and is in scope. **Note the double-`Status:` convention before editing** — a
closure is *appended*, not substituted, and the **last** `Status:` on a line is the live
one, so a naive edit can invert a defect's state.

## Exit criteria

1. One decision record exists, taking the next free number **derived at execution time**,
   and it dispositions **criterion 3 and criterion 7 by name**.
2. The record carries the full eight-criterion census, re-derived — not copied from this
   brief — with the three absent-from-board blocks named.
3. The record states the produced-versus-declared census as **4 of 7 / 5 of 10 / 1 of 4**,
   citing `c9069eb`, and keeps `reads` in a **separate** category from the three with no
   producer.
4. The record names `DEF-38`, `0038` decision 4, `0064` decisions 4 and 5, `DEF-49`,
   `DEF-47` and `DEF-37` as **not** discharged.
5. The `grep` for a record dispositioning criterion 3 is re-run and its output recorded,
   with the exit code, and empty output named as the passing result.
6. The preflight gate-count item is recorded as checked-and-closed with the step numbering
   as evidence.
7. `DEF-51`'s register entry reads closed, with the append convention respected.
8. **No file under `backend/` or `frontend/` is modified.** Assert by derivation from
   `git diff --cached --name-only`.
9. Preflight exits 0. The row is ticked by `close-block.ps1`, never by hand. `proof:` is set
   **by hand and last**, and the turn is **not** ended between setting it and the tick.

## Halt conditions

- Any temptation to **make** one of the missing producers work → that is a parser, it is
  `cut`, and it is not this row. Halt.
- Any change to `EdgeKind`, `NodeKind`, `Domain`, the JSON schemas, or the partial indexes
  → frozen contract surface, halt.
- Any edit under `backend/app/graph/**` → lane `L1`, halt.
- Any conclusion that a *criterion* should be re-scoped rather than dispositioned → that
  changes what v1.0 claims to be, and it is the operator's call, not a record's. Halt and
  put it to them.
- **This brief does not confer `OBSERVED:`.**

## Out of scope — named and left

- `DEF-38` and every obligation in the "must not claim" list above — **named in the record,
  discharged by none of it.**
- `P8-C`'s legend and layout, `P8-D`'s lossy container, `P8R-B`'s budget pricing.
- The `/settings` stub, and `0040`'s other two "Not decided here" items (whether `unwrap`
  should report its codec; whether the source window should serve an unindexed file).
- The `docs/adr/` versus `docs/decisions/` naming, and any renumbering of records.
