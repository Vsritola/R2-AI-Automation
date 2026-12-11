# 0068 — the two unreachable acceptance criteria, and the contract surface their cut parsers left behind

- **Status:** Accepted
- **Date:** 2026-08-19
- **Decided by:** the executing session at block `P8-E`, under the latitude
  `V1_SLICE_MASTER_PLAN.md` §6.4 gives. The latitude applies trivially here because this
  block writes no code: it adds no public contract, changes no envelope, touches none of
  the safety-critical surfaces `run-block` §5 enumerates, and modifies no file under
  `backend/` or `frontend/` — so there is no behaviour for a test to pin. The
  operator was gated twice: at `run-block` §1.2 on which row to execute (`P8-E` offered as
  the recommended option, and chosen), and mid-block on whether to close `DEF-23`'s stale
  register entry alongside the `DEF-51` one the brief names — `0066` had recorded that
  folding it in "is a decision someone takes rather than assumes", so it was put with its
  cost and the operator chose to close it. See decision 7.
- **Helpers:** solo. **Not counted as a further consecutive decline** — the system prompt
  independently forbade agent and workflow use, so the delegation question was never put.
  Same non-increment `0063`–`0067` and `P8R-A` recorded.
- **Arises from:** `PROGRESS.md` candidate [6]; block `P8-E`, authorised by `0065` and
  briefed at `2eaa3ae` (`docs/plans/v1-slice/P8-E.md`).
- **Touches:** `0010` (the graph/parser contract freeze, whose `network_exchange` clauses
  are justified *by* criterion 7), `0017` and `0018` (the descope that cut the
  cross-domain parsers), `0040`, `0044` and `0048` (each of which named criterion 3 and
  declined to close it), `0067` decision 3 (the declared-versus-produced gap, stated
  there and dispositioned here), `0066` (which raised `DEF-23`'s stale entry as a
  candidate and named `P8-E` as its natural owner), `MILESTONE_2_MASTER_OUTLINE.md` §1.3
  (`DEF-51`'s **and** `DEF-23`'s register entries, both corrected here).

## Context

The v1.0 slice is about to be called complete. Two things would make that claim false in
a way a tester could catch on their first afternoon with the product:

1. **An acceptance criterion nobody can reach, that no record admits.** A tester reading
   the outline's drill matrix looks for an evidence file that does not exist and cannot
   tell "cut deliberately" from "quietly missing".
2. **A contract surface that declares more than the product produces.** A tester reading
   `contracts/schemas/GraphEdge.schema.json` sees seven edge kinds and reasonably expects
   seven edge kinds to work.

Neither is a bug. Both are **undocumented**, and the whole difference between a slice
that is honestly 100% of what it claims and one that is quietly 75% is a record saying
which is which.

### The two are one fact, and that is why they are one record

**Criterion 7 is the hinge.** It requires a `network_exchange` edge. `network_exchange`
is one of the three edge kinds with no producer. The edge has no producer because its
parser row is `cut`; the criterion is unreachable because the same row is `cut`. Read
from the requirement end it is an orphaned criterion; read from the contract end it is a
declared-but-unproduced kind. It is one decision — the cross-domain descope — seen
twice.

The code says so itself, which is the sharpest available evidence and was not previously
written down anywhere. `backend/app/graph/schema.py:235-237` documents a partial index
in these terms:

> `idx_edges_network_peer`: "acceptance criterion 7: partial index over
> `network_exchange` edges so 'which remote project reads this symbol' is cheap."

A DDL index exists, and names as its justification a criterion that cannot be met.

## The eight-criterion census — re-derived at `93bc22d`

`MILESTONE_2_MASTER_OUTLINE.md` §5 (the acceptance-criteria drill matrix, lines
`309-318`) names an owning block for each of eight criteria. Cross-referenced against
`PROGRESS.md` and `ls docs/verification/evidence/` this session:

| # | outline's block | board status of that block | evidence file | on disk |
|---|---|---|---|---|
| 1 | `W7-B` | **no row on the board** | `m2-criterion-1-ingest.txt` | **yes** — produced by `P1-F` |
| 2 | `W6-D` | `cut` (`PROGRESS.md:232`) | `m2-criterion-2-degradation.txt` | **yes** — W3 portion only, by its own header; the `W6-D` remainder is cut |
| 3 | `W8-D` | **no row on the board** | `m2-criterion-3-crossdomain.txt` | **NO** |
| 4 | `W7-B` | **no row on the board** | `m2-criterion-4-preview.txt` | **yes** — produced by `P2-B` |
| 5 | `W8-D` | **no row on the board** | `m2-criterion-5-linemap.txt` | **yes** — re-homed to `P3-B` |
| 6 | `W3-E` | **no row on the board** | `m2-criterion-6-ladder.txt` | **yes** — its own header says `W3-E` |
| 7 | `W5-I` | `cut` (`PROGRESS.md:228`), dep `W5-G` also `cut` | `m2-criterion-7-netexchange.txt` | **NO** |
| 8 | — | — | `m2-criterion-8-rewrap.txt` | **yes** |

**Exactly two of eight have no evidence file: 3 and 7.** Both are cross-domain. Both are
blocked by the same cut parser rows. That symmetry is not a coincidence and it is the
defensible form of the completeness claim.

## Decision 1 — criterion 3 is dispositioned: unreachable in the v1.0 slice, not owed by any row

Criterion 3 is *"Full HMI tag → QuickScript → ST → SQL path renders in the graph UI with
confidence values"* (outline `:313`). Its parsers are `W6-A` (tree-sitter C++/C#/SQL
wrappers) and `W6-C` (QuickScript chunker + InTouch CSV ingestion); its drill is `W9-A`.
**All three are `cut`** on the board — verified line by line this session at
`PROGRESS.md:229`, `:231` and `:239`. v1.0 is Structured Text only (`0017`, `0018`).

**It is therefore unreachable by design, and this record is the disposition.** No row
owes `m2-criterion-3-crossdomain.txt`. No later session should go looking for the work,
and no reader should treat the missing file as an oversight.

### This had been named and declined five times, never closed

The brief asserted three deferrals, from a case-**sensitive** `grep -rln`. **A
case-insensitive search pinned to the pre-block tree —
`git grep -in "criterion 3" 93bc22d -- docs/decisions/` — returns five**, of which three
are genuine deferrals and two are false positives about a *different* criterion 3:

| file:line | what it says | dispositions it? |
|---|---|---|
| `0027:106` | *its own block's* exit criterion 3 | **no** — different subject |
| `0040:440` | under **"Not decided here"**: "Orphaned … and no record dispositions it by name" | **no** — names the gap, explicitly declines |
| `0041:134` | *its own brief's* exit criterion 3 | **no** — different subject |
| `0044:388` | under **"Consequences"**: "Criterion 3 remains orphaned … explicitly **not** owed by this block" | **no** — declines |
| `0048:203` | under **"Not decided here"**: "Explicitly not-owed since `P3-B` and still a candidate" | **no** — declines |

Plus `P3-B`'s brief (2026-08-15) and `P4-A`'s row text. **Seven namings, zero
dispositions.** The case-sensitive search the brief used returned three files and missed
`0044` and `0048` entirely, both of which capitalise the word — a reminder that an
absence claim is only as good as the pattern that failed to match.

## Decision 2 — criterion 7 is dispositioned on identical grounds, and the row named only criterion 3

Criterion 7 is *"Two-project NetVar/ADS fixture shows a `network_exchange` edge;
symbol-rename impact query names the remote reader"* (outline `:315`), owned by `W5-I`.
`W5-I` is `cut` and depends on `W5-G`, also `cut`, whose own row text reads
*"`network_exchange` NetVar/ADS/EtherCAT — no v1.0 journey step needs it"*.

**Criterion 7 is unreachable in the v1.0 slice and is not owed by any row.** It was not in
`P8-E`'s row text, it is not in `0040`, `0044` or `0048`, and **no record dispositions
it**. Measured against the pre-block tree —
`git grep -in "criterion 7" 93bc22d -- docs/decisions/`, **4 hits in 2 files**:

| file:line | what it says | dispositions it? |
|---|---|---|
| `0010:55` | `NetworkDetails` all-required, because an impact query that cannot name protocol/direction/peer "is not usable evidence (criterion 7)" | **no** — cites it as *justification for contract shape* |
| `0010:67` | the biconditional validator "is what makes criterion 7's impact query trustworthy" | **no** — same |
| `0010:226` | `idx_edges_network_peer`, "criterion 7: which remote project reads this symbol" | **no** — same |
| `0030:236` | *a different block's own* exit criterion 7 | **no** — false positive, different subject |

Three of the four are `0010` **building contract surface on a criterion that would later
be cut**. The fourth is unrelated. Zero dispositions, and unlike criterion 3, not even a
deferral.

That is the finding that made this record worth writing rather than merely owed.

**The grep is pinned to `93bc22d`, the commit before this record existed, and that is not
pedantry.** Re-run against the working tree it returns **14**, because this record's own
prose matches its own pattern. A live search run at assembly time answers about the wrong
moment — the block itself changed the tree. It caught this session mid-draft and the first
version of this paragraph was wrong because of it.

## Decision 3 — the outline's Block column is a fossil; the criteria themselves are not wrong

**Not one owning block named in §5's table is `done`.** Three are `cut` (`W6-D`, `W5-I`,
and `W5-G` behind it); three — `W7-B`, `W3-E`, `W8-D` — **do not exist on the board at
all**. The Block column records the original wave plan, which the v1.0 re-slice replaced.

**Say precisely what this does and does not mean, so the record does not read as an
alarm:** six of the eight criteria were nonetheless met, by other blocks, and their
evidence is on disk and cited from `PROGRESS.md` (`P1-F`, `P2-B`, `P3-B`) or headed with
its producing block (`W3-E`). The criteria are sound; the **ownership column** is stale.

Reconciling that column against the board is **not** done here — see *Not decided here*.

## Decision 4 — the declared surface is wider than the produced surface, and the two reasons are not the same

`0067` decision 3 stated this gap. This record dispositions it. The census was re-derived
this session **two independent ways**, reproducing `P8-B`'s numbers at
`c9069eb0ffc196051a6b395ece7d61ff888a2637` exactly:

- **Statically** — every `EdgeKind.` / `NodeKind.` / `Domain.` member reference under
  `backend/app/`, per member, dot escaped.
- **Empirically** — an actual ingest of `testdata/project/PlantLine` into a throwaway
  temporary database, with `GROUP BY kind` and `GROUP BY domain` read back off the
  `nodes` and `edges` tables.

**4 of 7 edge kinds, 5 of 10 node kinds and 1 of 4 domains have a producer.**

| edge kind | producer | count on the bundled corpus |
|---|---|---|
| `calls` | yes — `builder.py` harvest map | 56 |
| `declares` | yes — `st_parser.py:407` | 50 |
| `writes` | yes — `builder.py` harvest map | 6 |
| `reads` | **yes** — `builder.py` harvest map | **0** |
| `sql_touches` | **none** | 0 |
| `tag_bind` | **none** | 0 |
| `network_exchange` | **none** | 0 |

Node kinds: `file` 45, `pou` 27, `method` 10, `class` 8, `function` 5 — all produced by
`st_parser.py`; `script`, `hmi_tag`, `db_table`, `db_column` and `db_routine` have **no
producer** and count 0. Domains: `plc` 95, and `hmi`, `sql`, `app` count 0. The ingest
reported 45 files collected, 45 indexed, 0 warnings, and **no key in any of the three
columns that is not a declared enum member**.

### `reads` is the trap, and merging it with the other three would be wrong

`reads` and `sql_touches` both count **0** on this corpus. **The conditions are not the
same and the record must not flatten them:**

| | `reads` | `sql_touches` / `tag_bind` / `network_exchange` |
|---|---|---|
| producer exists | **yes** | **no — nothing anywhere constructs one** |
| why the count is 0 | this corpus does not exercise it | nothing *can* |
| what a fixture would change | the count | nothing |

The only references to those three under `backend/app/` are their own enum members and
the `network_exchange` validator at `models.py:284`. `sql_touches` and `tag_bind` have
**zero** references outside the enum. `builder.py:66-68` says it outright — *"`tag_bind`
has no harvest key in W5: its producer (InTouch tag-dictionary ingestion) is `W6-C`"* —
and `W6-C` is `cut`.

**`Domain.APP` is a degree further out than even that:** it has **no reference under
`backend/app/` at all**, not even in the case-folding set, which excludes it deliberately
and says why (`models.py:96-105`: `app` is C#/C++, case-sensitive, and folding it would
merge two genuinely distinct symbols). Its exclusion is a considered design decision for
a domain nothing produces.

### These are contract surface for cut parsers, not features

For each of the three producerless edge kinds the declared surface consists of: an enum
member (`graph/models.py:65-74`), a `kind` enum clause in
`contracts/schemas/GraphEdge.schema.json`, and — for `network_exchange` alone — a
`model_validator` (`models.py:284`), a storage `CHECK` and a partial index
(`graph/schema.py:149`, `:276`). A tester reading the contract will expect them to work.

**This has already misled one session, and a test records it.**
`test_the_focused_view_asks_for_the_four_code_edge_kinds`
(`backend/tests/test_ui_graphview.py:456-486`) documents that `P3-B2`'s brief asserted
`EdgeKind` *"has exactly four values … There is no fifth"*, that this was **wrong** —
seven — and names the cause: the brief cited `models.py:65-71`, a range stopping exactly
after `WRITES`. The test now asserts the diagram's four kinds are a **strict** subset
*"so the distinction stays visible rather than looking like an oversight"*. That test is
the precedent; this record is the general statement it implies.

## Decision 5 — nothing frozen is narrowed, and this record does not propose narrowing it

The obvious-looking follow-up — delete the three unproduced edge kinds, the five
unproduced node kinds, the three unproduced domains, the validator, the `CHECK`, the
partial index — is **not taken and not recommended here**. Three reasons:

1. It is squarely a frozen contract surface. `run-block` §5 and `0020` Decision 6 make
   any change to `EdgeKind`, `NodeKind`, `Domain`, the JSON schemas or the partial
   indexes a **halt**, owed its own block and its own record, however reversible it
   looks.
2. `0010` froze those shapes **on purpose and with reasons that survive the descope** —
   `NetworkDetails` all-required because *"an impact query that cannot name the protocol,
   the direction or the peer project is not usable evidence (criterion 7)"* (`0010:55`),
   and the biconditional validator because it *"is what makes criterion 7's impact query
   trustworthy"* (`0010:67`). The criterion is out of the slice; the contract it shaped is
   still the right contract for when a producer arrives.
3. Narrowing costs a schema version bump and buys nothing a sentence cannot buy. **The
   defect was never that the surface is wide. It was that nothing said so.** This record
   is the fix.

## Decision 6 — the preflight gate-count discrepancy is a non-finding. Closed, no edit owed.

`P8-B` left this open as *"§10.4 calls preflight ten local gates, `CLAUDE.md` says nine —
one of the two is wrong."* **Checked at `P8-E`: they agree.** `scripts/preflight.ps1`
numbers its own steps in comments `# 0.` (line 23) through `# 9.` (line 87) — a
`grep -cE '^# [0-9]+\.'` returns **10**:

```
# 0. .NET SDK band assertion (DEF-11)   :23      # 5. Python Type Checker        :75
# 1. Repo-local Python virtual env      :44      # 6. Python Tests               :78
# 2. Interpreter assertion              :56      # 7. .NET Format Verify         :81
# 3. Hashed dependency install          :69      # 8. .NET Build                 :84
# 4. Python Linter                      :72      # 9. .NET Tests                 :87
```

`V1_SLICE_MASTER_PLAN.md:886` counts 0–9 inclusive and says "ten". `CLAUDE.md` counts 1–9
and says "nine", then names Gate 0 by itself in the very next sentence — *"it was Gate 0
(`dotnet` not on PATH); Gate 0 has no try/catch and dies silently"* — precisely because
Gate 0 fails differently from the rest and deserves separating. **Both are correct and
neither is edited.** Recorded here so the next session does not spend the same twenty
minutes discovering it.

## Decision 7 — two register entries that report open defects against shipped, tested code are closed

The defect register is what a reader consults to ask *what is still broken*. A false
positive there costs the next session real time, and both of these had already cost it:
each has been noticed, deliberately left, and carried forward.

**`DEF-51`** — `MILESTONE_2_MASTER_OUTLINE.md` §1.3 line 87 read
`Status: **open, owned by `P8R-A`.**` after `P8R-A` had already landed the fix. Verified
first-hand rather than taken from the row's tick: `backend/app/graph/project_walk.py:200`
now calls `store.append_warnings(warnings)` inside `_persist`, strictly after the per-file
`index_file` loop, with a comment naming `0024` Q3 and `DEF-51`. Fix
`9fd82d5ed005f9b4a119dd28498716018a8a895c`; row closed at
`b935f4fcbd405d638b214ec72eca4530ec038848` with proof
`docs/verification/evidence/m2-p8r-a-warnings-sink.txt`. `P8-E`'s brief names this one.

**`DEF-23`** — line 59 read `Status: open, **due W5-F**` for a defect fixed long ago. **Not
in `P8-E`'s brief**; it was raised as a candidate by `0066`, which recorded that `P8-E` is
its natural owner but *"does not name this today, so folding it in is a decision someone
takes rather than assumes."* **The decision was taken by the operator at this session's
gate**, put in plain language with the cost, and is recorded here so it is not later read
as scope drift. The defect is genuinely closed: the parser fix and the mandatory store-seam
test landed in **one** commit, `3d8a3797a5158aa6e7a1e7b8d98512c57050bde7` —
`st_parser.py` (+67) and a new `backend/tests/graph/test_builder_seam.py` (+190) — whose
diff also wrote `docs/verification/evidence/m2-w5f-builder.txt`, the file `P1-C` cites as
proof. That test module names `DEF-23` and `0016` Q2 in its docstring and quotes the
obligation verbatim, *"a fix without that test is not a fix"*; re-run at `P8-E` it is
**6 passed, exit 0**.

**A correction to the candidate that raised `DEF-23`:** it separates the fix ("at `P0-A`")
from the seam test ("landed at `P1-C`"). They are the same commit, and `P1-C`'s proof file
is the evidence that commit wrote. The candidate is otherwise sound.

### Both closures are appended, never substituted

Per the register's convention a closure is **appended**, so a defect line ends with two or
more `Status:` markers and **the last one is the live one**. Reading the first and stopping
is how `DEF-45` and `DEF-46` have twice been miscounted as open. Asserted mechanically at
edit time: `DEF-51`'s line went from 2 markers to 3, `DEF-23`'s from 1 to 2, with the
appended marker last in both.

## What this record does **not** do

The value of a wrap-up record is that it is honest about what remains. A wrap-up that
lists only what it closed is the exact failure it exists to prevent. **None of the
following is discharged, dispositioned, or in any way advanced by this record:**

- **`DEF-38`** — `0017`'s `resolve_external_binary` / `ensure_asset` seams. **Still no row
  on the board.** `0065` and `0066` each name it as the single strongest argument against
  calling v1.0 complete, and this record does not weaken that. If one item from this list
  is picked up next, it should be this one.
- **The data-directory retention policy** — `0038` decision 4. Unowned.
- **`0064` decision 4** — whether `/docs`, `/redoc` and `/openapi.json` should stay
  reachable without a token. A behaviour change to an auth surface; owes its own block.
- **`0064` decision 5** — the enumerating test that would make unauthenticated-route drift
  impossible. Unowned.
- **`DEF-49`** — the open unauthenticated surface and the missing pin (the *description*
  half is closed; these two halves are not).
- **`DEF-47`**, **`DEF-37`** — unowned.

None of these is affected by criterion 3, criterion 7, or the produced-versus-declared
census. Listing them here is a statement of what the slice still owes, not a claim about
it.

## Not decided here

- **Whether `MILESTONE_2_MASTER_OUTLINE.md` §5's Block column should be reconciled against
  the board.** Decision 3 establishes that it is a fossil — three `cut`, three
  nonexistent, none `done` — and that the criteria themselves are sound. Rewriting the
  column is an edit `P8-E`'s brief did not name, and it needs a rule for what the column
  should say for a criterion met by a block other than the one originally assigned.
  Candidate row, unowned.
- **Whether the unproduced kinds, domains and their supporting DDL should ever be
  narrowed.** Decision 5 declines to propose it. If a future slice restores the
  cross-domain parsers the question never arises; if v1.0 is ever declared final, it
  becomes a real question and it is a frozen-surface block.
- **Whether `m2-criterion-2-degradation.txt` should be re-headed** now that its `W6-D`
  remainder is permanently cut rather than pending. Its header says the file "must not be
  treated as complete for criterion 2 until W6 does so", and W6 never will. The criterion
  is met for Structured Text, which is all v1.0 parses. Named, not resolved.
