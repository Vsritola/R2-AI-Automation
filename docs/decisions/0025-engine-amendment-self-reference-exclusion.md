# 0025 — Engine amendment to 0016 Q10: the self-reference exclusion, and the P1-C in-flight ratifications

- **Status:** Accepted
- **Date:** 2026-08-13
- **Block:** P1-A2 (lane `PLAN`)
- **Model:** Opus 5
- **Decided by:** the user, 2026-08-13, at this block's opening gate, presented with one
  question per fork and the probe output below. Chose the **`src == dst` exclusion** over
  a kind-aware METHOD/accessor rule and over keeping the edge and restating the count;
  chose to **ratify `ProjectTooLargeError`** over deciding it differently or deferring it
  a third time; chose a **two-session shape** — this record, then a fresh session that
  executes and closes P1-C — over compressing both into one.
- **Scope:** `docs/decisions/` (this file only), a scoped addendum to
  `docs/plans/w5/W5-F-builder-identity.md`, and the `PROGRESS.md` rows. **No code
  changes.** This record *authorizes* one guard in `backend/app/graph/builder.py`; it does
  not write it. `backend/**` is untouched by the block that authored it.
- **Amends:** `0016-engine-resolution-contract.md` **Q10 only**, by adding a fourth
  ST-specific rule to the three it already states. `0016`'s falsifiable prediction is
  **not** amended and its expected counts are **not** restated — see Q3, which is the
  whole point of this record. Per the house convention, `0016` is not back-edited: the
  convention `0016` itself used on `0012` and `0015`, `0020` used on `0008`, and `0024`
  used on `0016` and `0010`.
- **Implemented by:** P1-C (`docs/plans/w5/W5-F-builder-identity.md`, Tasks 3–4, under the
  Addendum 2 this block also writes).
- **Related:** `0024-engine-amendments-alias-read-and-warning-channel.md` (the previous
  amendment to `0016`, and the pattern this record follows),
  `0012-st-core-parse-model.md` (W3-D1's deferred `attrs`, the source of the references),
  `0015-graphstore-implementation.md` (Q11's probe discipline, Q12's `MAX_QUERY_LIMIT`),
  `0019-local-only-verification.md` (why this block pushes nothing).

## Context

P1-C executed W5-F Tasks 3–4 and **halted at brief 3.5**, exactly as the brief's Failure
Protocol provides. The implementation landed green — the two-phase builder, the two
`0024`-authorized store methods, 19 tests, nine-gate preflight exit 0 — and the block
could not close, because `0016` Q10's falsifiable prediction is contradicted by
observation:

> **Falsifiable prediction W5-F must check:** `FB_Pump.TcPOU` ingested **alone** yields
> its 5 `declares` edges and **zero** phase-2 edges […] If W5-F observes a different
> count, **this record is amended; the test is not loosened.**

Observed: 5 `declares` and **one** phase-2 edge — `writes`, `Run -> Run`, confidence 0.8.
The halt record is `docs/verification/evidence/m2-w5f-builder.txt` §10, at commit
`1de4f93` ("P1-C: HALT at brief 3.5 …").

The prediction rested on an enumeration in Q10's own sentence: "every reference in it is
a local variable, a standard FB instance, or a `SUPER^` member outside the file." That
enumeration is missing a fourth category — **the Structured Text return-value idiom**, in
which a METHOD or FUNCTION returns a value by assigning to its own name (`Run := TRUE;`).
The write target is a single identifier, so Q10's `reads`/`writes` rule says resolve it;
the Q9 ladder then resolves it to the node that carries it and an edge is emitted. Both
records behaved exactly as written. Neither anticipated the construct.

This is the same shape as the two items `0024` disposed of and as DEF-23 before them: not
an error in `0016`'s reasoning, but a case its enumeration did not reach. It is recorded
as an amendment for that reason, and because `0016` Q10 instructs precisely this.

## Probe results — the seven facts this record is built on

Every claim below about live behaviour was produced by an executed probe, run this session
from the session scratchpad **outside the repository**, against `.venv\Scripts\python.exe`
(Python 3.11.15), with the working directory at the repository root so fixture paths stay
repository-relative (`0013` / DEF-18). Both scripts exited 0 with empty stderr and were
deleted after capture — the discipline `0015` Q11 established, `0016` followed and `0024`
followed. The unabridged output is reproduced in
`docs/verification/evidence/m2-p1a2-q10-amendment.txt` §3.

Each probe drives the **real** pipeline — `StructuredTextParser().parse()` →
`aliases_for_file` → `build_file` → `index_file` → `resolve_references` — over a fresh
`TemporaryDirectory` database, and classifies an edge as phase-2 by **differencing the
`edges` table before and after `resolve_references`**, never by guessing from its kind.

| Probe | Assertion | Observed |
|---|---|---|
| 1 | Does the halt's observation reproduce at `HEAD`? | **Yes, exactly.** `FB_Pump.TcPOU` alone: 6 nodes, phase-1 `{'declares': 5}`, **1** phase-2 edge — `Run -> Run`, `kind=writes`, `confidence=0.8`, `src_is_dst=True`. 0 warnings; 0 pre-existing edges changed confidence. |
| 2 | Under the rule decided here, what does the same fixture yield? | **5 `declares` and 0 phase-2 edges** — 1 edge dropped, 0 remaining. `0016` Q10's original prediction **holds unchanged**. |
| 3 | Blast radius over the real 45-file TwinCAT corpus (`testdata/project`). | 95 nodes; phase-1 `{'declares': 50}`; phase-2 `{'calls': 56, 'writes': 15}` = 71 edges. **9 self-edges, every one of them `writes`** — 4 on `method` nodes at confidence **0.8**, 5 on `function` nodes at confidence **1.0**. The rule removes **9 of 71**. **0** self-edges of any other kind. |
| 4 | What construct produces it, in source? | `FB_Pump.TcPOU` line 67: `<Implementation><![CDATA[Run := TRUE;`. The property accessors are line 77 `Speed := rSetpoint;` and line 82 `rSetpoint := Speed;`, and their nodes are named `Speed.Get` / `Speed.Set` — **no node carries the bare normalized name `speed`**, which is why they emit nothing today. |
| 5 | Is the truncation refusal reachable on the real corpus? | **No.** `MAX_QUERY_LIMIT` is `5000`; the corpus is 95 nodes. The refusal guards a future project, not this one. |
| 6 | What does a `std_fb_instances` entry's `text` actually contain? | **The declaration as written:** `'tonRun : TON'`, `'tofStop : TOF'`, `'tpPulse : TP'`, `'rtrigStart : R_TRIG'`, `'ftrigStop : F_TRIG'` — not the bare instance name. |
| 7 | Does any recursive call exist in the corpus? | **None.** 0 self-named `calls` entries across 45 files. The `calls` self-edge this rule deliberately preserves has **no live witness** and must be pinned by a constructed test. |

A corpus node-kind census, run alongside probe 3: `{'class': 8, 'file': 45, 'function': 5,
'method': 10, 'pou': 27}`. Set against probe 3's nine self-edges, that yields the fact
this record turns on: **all 5 of the corpus's 5 `function` nodes carry the idiom**, and 4
of its 10 `method` nodes do.

**No probe contradicts any finding pinned by `0016`'s probes 1–5 or `0024`'s probes 1–4.**
Probe 1 independently reproduces the halt session's §10.4 observation from a freshly
written script, so that number is now confirmed by two instruments rather than
transcribed from one.

## Design docket answers

### Q1 — The fourth ST-specific rule: a `reads`/`writes` reference that resolves to its own source node emits no edge

**Decision. `0016` Q10 gains a fourth rule.** A harvested `reads` or `writes` reference
whose resolved target is **the very node that carries the reference** produces **no edge**
and **no warning**. In the builder's terms: when the resolved `node_id` equals the
reference's `src_node_id` and the reference's `EdgeKind` is `READS` or `WRITES`, the
resolution is discarded.

**Where the guard goes, named so the implementing session has no latitude.**
`backend/app/graph/builder.py`, in **`_merge`**, before the `(src, dst, kind)` key is
built — the single point both phase-2 passes funnel through (the ingest set's own
harvest, and the dependents pass). A guard at the two call sites would have to be written
twice and could be bypassed by a future third pass; `_merge` cannot be. Discarding before
the key is built also means no `_PendingEdge` accumulator is created and no
`EvidenceRef` span accumulates, so a self-reference leaves no trace in the merge state
either.

The dependents pass cannot in fact produce a self-edge today — it requires the target's
file to be in the changed set while the referencing node's file is not, and a node is in
exactly one file — so the guard is load-bearing only for the harvest pass. It is placed at
the shared point anyway, because that reasoning is a property of today's dependents
filter and not of the rule.

**Why `src == dst` and not a kind-aware METHOD/accessor rule.** The kind-aware form was on
the table and is rejected on probe 3, not on taste:

1. **The idiom is not confined to methods.** Five of the nine observed self-edges are on
   `function` nodes. A rule enumerating node kinds would have had to name METHOD,
   FUNCTION and (defensively) property accessors, and would be wrong the first time a
   kind it did not name acquired the idiom.
2. **It is not confined to one rung.** The method self-edges resolve at rung 2
   (`confidence=0.8`); the function self-edges resolve at rung 1 (`confidence=1.0`,
   `derive_node_id` equality). A rule phrased in terms of the ladder would need both.
   `src == dst` is rung-agnostic by construction, and would equally catch a rung-3 alias
   that happened to resolve to its own source node.
3. **It survives a change in node naming.** Probe 4 pins why the property accessors emit
   nothing today: their nodes are named `Speed.Get` / `Speed.Set`, so the bare `Speed`
   write matches no node. That is an artifact of TwinCAT property parsing, not a decision
   — if accessor node naming ever changed, a kind-aware rule would need revisiting and
   `src == dst` would already be correct. The halt record's §10.5 flagged exactly this
   as the question, and this is its answer.

**Why the edge is not simply kept and the count restated.** Keeping it was the third
option and is rejected on two grounds:

1. **It is not a fact about the program.** `Run := TRUE` inside METHOD `Run` is ST's
   syntax for *return `TRUE`*. An edge asserting that `Run` writes `Run` describes the
   language's return convention, not a relationship between two graph nodes, and the
   graph's job is the latter.
2. **It is measurable noise in the one consumer that exists.** W5-H's pagerank is `cut`
   with the recorded reason that "degree ordering is enough for v1 context selection", so
   degree is the live ranking mechanism for what the LLM sees. A self-edge adds +1 to a
   node's degree for free. Because **every** function node in the corpus carries the idiom
   and 4 of 10 methods do, the inflation is uniform across functions and arbitrary across
   methods — it would systematically bias context selection toward functions, and
   unevenly among methods, on the basis of a language convention. That is precisely the
   kind of silent, plausible-looking wrongness this repository's controls exist to catch.

**No warning is emitted, and that is a decision, not an omission.** Q10 already drops an
unresolvable local variable "silently, no warning", and Q9's flood argument — a warning
per unresolved local would make criteria 2 and 6 unfalsifiable — applies with more force
here: probe 3 shows the construct fires on every function in a 45-file project. A
`WARN_` code for the ST return idiom would report, once per function, that the language
works the way it works. **No new `WARN_` code is registered by this record.**

### Q2 — What the exclusion does not touch, stated positively

The rule is scoped to `EdgeKind.READS` and `EdgeKind.WRITES`. The other three members are
unaffected, each for its own reason:

| Kind | Treatment | Reason |
|---|---|---|
| `CALLS` | **Self-edges preserved.** | A method that calls itself is genuine recursion — a real fact about the program, and exactly the kind of thing an impact query must surface. Probe 7 shows no recursive call exists in today's corpus, so this preservation has **no live witness**; it is a designed property and P1-C must pin it with a constructed test (Q5.3) rather than let the corpus's silence stand in for a decision. |
| `DECLARES` | **Untouched, structurally.** | `declares` edges are phase-1, carried on `BuildResult.edges` from the parser, and never pass through `_merge`. Probe 1 and probe 2 both confirm the count is unchanged at 5. |
| `TAG_BIND` | **Untouched.** | Hand-built cross-domain references, not harvested from `attrs`. No self-referential case has been observed, and widening a rule past its evidence is the failure this record declines to commit. If a `tag_bind` self-edge is ever observed, that is the trigger to revisit this row — and it revisits *this* record, not `0016`. |

`0016` Q10's three existing rules — `SUPER^`/`THIS^` dereference stripping, FB instances
resolving to their type, case-insensitivity as domain policy — are **unchanged**, as is
its whole `attrs`-key table. The Q9 ladder is unchanged: the rule filters an emission, it
does not alter how a reference resolves.

### Q3 — The corrected expected counts: there are none, and that is the finding

**Decision. `0016` Q10's falsifiable prediction is restated verbatim and stands as
written:** `FB_Pump.TcPOU` ingested alone yields its **5 `declares` edges and zero
phase-2 edges**.

Probe 2 is the ground for this. Under the Q1 rule the observed count returns to exactly
the predicted one — 1 edge dropped, 0 remaining, `declares` untouched at 5. The prediction
was never wrong about the graph W5-F should produce; it was wrong about the rule set that
produces it, and Q1 supplies the missing rule.

This is worth stating loudly because the cheap reading of "the record is amended" is "the
number gets corrected", and here the number does not move. Q10's prediction sentence
survives; only its parenthetical enumeration of *why* zero was expected is superseded, by
the fourth category Q1 adds.

**The consequence for P1-C is a change of test polarity, not of expected value.** Brief
3.5 said: check the prediction, and halt if it differs. The check now **passes**, and P1-C
owes the assertion as a committed test rather than a probe — the test the halt session
deliberately did not commit, because committing a failing test and deleting a test to go
green were both forbidden moves and it correctly made neither.

### Q4 — The six in-flight decisions registered at the halt: all six ratified

Evidence §10.6 registered six decisions the halted session took under
`V1_SLICE_MASTER_PLAN.md` §6.4 latitude, each pinned by a named test. They are dispositioned
here so that P1-C's eventual close rests on ratified determinations rather than on a
previous session's judgement standing unreviewed.

1. **Phase-2 scope is derived from `build_results`' nodes' `project` values, never taken
   as a parameter — RATIFIED.** Probe 1 pins the premise first-hand: the pipeline was
   handed `project="P"` and every resulting node carries `project='st'`, the
   parser-derived value (`0012`'s nearest-`.plcproj`/parent rule). Two project notions
   genuinely coexist, `query` filters on the node one, and only the derived scope makes a
   file's own nodes candidates at all — which `0016` Q4's C ↔ C resolution requires.
   **The alternative is not merely wrong, it fails silently:** the halt session's first
   probe run scoped by the caller's string, enumerated zero candidates, left all 25
   references unresolved, and printed `VERDICT HOLDS` **vacuously**. That is DEF-23's
   shape — two internally consistent surfaces and a seam owned by neither — and it is
   recorded here so P1-F's ingest caller cannot reintroduce it.
2. **Alias re-point is two-branch (surviving `node_id` ⇒ direct hand-off; id gone ⇒ text
   through the ladder; neither ⇒ `WARN_ALIAS_TARGET_MISSING`) — RATIFIED.** It reconciles
   `0024` Q1's "direct hand-off" with `0016` Q5's text resolution rather than choosing
   between them. Text resolution alone would falsely warn on, and silently drop, every
   alias whose text does not echo its target's name — and an alias is the user's own
   text, which is its entire point. That loss is the one Q5 exists to prevent.
3. **A truncated candidate enumeration raises `ProjectTooLargeError` — RATIFIED, and the
   question is now closed.** It was flagged for Plan twice — by the Tasks 1–2 session
   (evidence §7.2) and again at this halt — and deliberately not decided by `0024`. It is
   decided here rather than deferred a third time. Resolving against a silently truncated
   candidate set would let a reference resolve "uniquely" only because its other candidate
   was cut off: a wrong edge, emitted confidently, with nothing to detect it. Probe 5
   bounds the cost of the strictness — `MAX_QUERY_LIMIT` is 5000 and the real corpus is
   95 nodes, so **the refusal is unreachable on today's corpus** and guards a project
   nobody has yet. The escalation path if one arrives is unchanged and already recorded:
   `0016` Q4's reverse-reference index plus a schema bump, a W7/M5 decision. A loud
   refusal at a seam that cannot be hit today, with a named escalation, is the correct
   trade against a silent wrong answer.
4. **The dependents pass emits edges only, never warnings — RATIFIED.** A warning
   describes one resolution run over one version of its own file (`0024` Q3's
   wipe-on-reindex lifecycle), and `append_warnings` never deletes — so warning from a
   neighbour's re-index would append duplicate rows on every run for a file nobody
   re-ingested.
5. **Re-point runs before reference resolution inside phase 2 — RATIFIED.** Rung 3 must
   see restored alias rows, or an alias-carried edge silently dies at the next re-index of
   its target's file — the exact defect `0016` Q5 exists to repair.
6. **`std_fb_instances` entry texts are declarations as written — RATIFIED**, and now
   pinned on observation rather than on the halted session's report: probe 6 returns
   `'tonRun : TON'`, `'tofStop : TOF'`, `'tpPulse : TP'`, `'rtrigStart : R_TRIG'`,
   `'ftrigStop : F_TRIG'`. Q10 rule 2's instance-call exclusion therefore parses the
   instance name from the segment before the colon, as implemented.

Items 1, 2, 4, 5 and 6 fall inside §6.4's latitude — each is reversible, adds no public
contract, and names the test that pins it — so ratification confirms judgement already
exercised in band. Item 3 is the one that was genuinely owed to Plan, and it is now paid.

### Q5 — What P1-C must prove

Binding proof obligations, in the form `0016` and `0024` use. Each belongs in
`backend/tests/graph/test_builder.py`.

1. **`0016` Q10's prediction, as a committed test.** `FB_Pump.TcPOU` through the real
   parser and the real two-phase pipeline yields exactly **5 `declares` edges and zero
   phase-2 edges**. This is the assertion the halt was called over; it must be a test, not
   a probe, and it must exercise `StructuredTextParser` output rather than a hand-built
   `ParserResult` — the DEF-23 discipline Task 1 established.
2. **The self-reference is excluded, and the exclusion is what excludes it.** A `writes`
   reference resolving to its own source node emits no edge **and no warning**. Assert
   both halves: an edge count and an `ingest_warnings` count. A test asserting only the
   absent edge would also pass if the reference had stopped resolving for an unrelated
   reason.
3. **A `calls` self-edge survives.** Constructed, because probe 7 shows the corpus
   contains no recursion: a node whose `attrs.calls` names itself yields a `calls` edge
   with `src == dst`. This is the test that keeps the rule from being widened by a later
   session that reads "self-edges are noise" and generalizes it.
4. **`declares` is untouched at 5**, asserted in the same test as obligation 1, so the
   phase-1 path is pinned against a future guard misplaced upstream of `_merge`.

The **20** tests already committed at `1de4f93` stand, including the six pins named in Q4.
None of them may be weakened, skipped, xfailed or deleted to accommodate this rule; if any
one of them fails under the guard, that is a halt, not a fix — the guard is wrong, or this
record is.

**A count corrected in passing.** The halt record's §10.3 says the block "adds 19 tests".
Re-derived here rather than transcribed: `backend/tests/graph/test_builder.py` contains
**20** `def test_` functions, and the preflight run inside this block's own close reports
20 for that file. The graph suite total in §10.3 — 141 passed — is confirmed correct. The
off-by-one changes nothing about what landed; it is corrected because a number nobody
re-derives is a number that outlives its truth, and this record would otherwise have
carried it forward a second time.

## Disposition summary

| Item | Disposition | Closed by |
|---|---|---|
| `0016` Q10's prediction fails on the ST return idiom | Decided: a fourth Q10 rule — `reads`/`writes` self-reference emits no edge, no warning, guarded in `_merge` (Q1) | P1-C |
| Which shape the rule takes | Decided: `src == dst`, rung-agnostic and kind-agnostic; rejected the kind-aware form on probe 3's function evidence (Q1) | this record |
| Corrected expected counts for `FB_Pump.TcPOU` | **None — the original prediction stands verbatim** and now holds (Q3) | this record; asserted by P1-C |
| `CALLS` / `DECLARES` / `TAG_BIND` self-edges | Decided: unaffected; `calls` self-edges are genuine recursion and preserved (Q2) | P1-C (constructed test) |
| Six in-flight decisions registered at the halt | **All six ratified** (Q4) | this record |
| Truncated candidate enumeration (deferred twice) | Decided: `ProjectTooLargeError`, refusal unreachable on today's corpus, escalation path named (Q4.3) | this record |

## Not changed

`GRAPH_SCHEMA_VERSION` stays `1`. No DDL statement, index, table or column is added,
removed or altered, and `0016` Q11's protocol is **not** triggered — a later session that
finds it needs DDL still halts. `graph/schema.py`, `graph/models.py`,
`graph/identity.py`, `parsers/base.py`, `parsers/st_parser.py` and `parsers/line_map.py`
are not edited: no `EdgeKind` member, confidence constant, `derive_node_id`,
`fold_identifier`, `normalized_name` or `normalize_file_path` change. **`store.py` is not
edited** — this record authorizes no store method, and the surface stays at the 21 members
`0024` brought it to. Nothing under `contracts/**` changes. No `WARN_` code is registered,
renamed or retired.

`0016`'s Q1–Q9, Q11 and Q12 are unaffected, as is every determination in `0024`. Q10's
`attrs`-key table and its three existing ST-specific rules stand unchanged; this record
adds a fourth rule beside them and supersedes only the parenthetical enumeration inside
its prediction paragraph.

The golden JSON fixtures under `backend/tests/parsers/golden/` are untouched — this rule
lives entirely downstream of the parser, and a golden fixture changing remains a W5-F halt
condition.

## Records amended in writing, not silently

`0016-engine-resolution-contract.md` is **not edited**, per the house convention. Its Q10
is amended here as follows, and this paragraph is the amendment:

1. **The `reads` and `writes` rows of Q10's `attrs`-key table** gain the qualification
   "…and the resolved target is not the referencing node itself" — the fourth ST-specific
   rule stated in Q1 above.
2. **Q10's three ST-specific rules become four.** Rules 1–3 stand verbatim; rule 4 is the
   self-reference exclusion.
3. **Q10's falsifiable prediction sentence stands verbatim** — 5 `declares`, zero phase-2
   edges. Only its supporting enumeration ("every reference in it is a local variable, a
   standard FB instance, or a `SUPER^` member outside the file") is superseded, by the
   addition of a fourth category: a METHOD or FUNCTION assigning to its own name as ST's
   return-value idiom.
4. **Q10's amend-don't-loosen clause is now discharged** for this observation. It remains
   in force for any *future* divergence.

No other record is amended. `0024` is untouched and fully in force. `0010`'s freeze is not
narrowed by this record — unlike `0024`, this one adds no store member.

## Evidence

`docs/verification/evidence/m2-p1a2-q10-amendment.txt` — the verbatim probe scripts and
their unabridged output (probes 1–7 and the node-kind census), the recorded exit codes,
the environment versions, and this block's close stanza. The probes ran from the session
scratchpad outside the repository, against `.venv\Scripts\python.exe`, with the working
directory at the repository root, and their scripts were deleted after capture. The halt
this record answers is `docs/verification/evidence/m2-w5f-builder.txt` §10 at commit
`1de4f93`. **No number, node name, confidence value, enum member, line number or plan row
in this record was typed from memory.**
