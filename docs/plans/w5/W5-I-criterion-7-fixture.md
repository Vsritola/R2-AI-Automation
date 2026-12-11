# W5-I — Two-project NetVar/ADS fixture + criterion 7 drill (S2-14 subset)

**Row:** `MILESTONE_2_MASTER_OUTLINE.md` §4.1, **W5-I**. **Stage: S2**
(Opus plans / **Sonnet 5 (1M)** acts / `Cline_Rules_Act_Mode_Architect.md`).
**Batch:** drafted at W5-E with W5-F/G/H (§2.3). **Depends on:** W5-G (the extraction
this fixture exercises) and therefore W5-F.

Clean-room (decision 0006, outline §7 rule 1): "the only authorized design input
for the graph engine is blueprint §6 and nothing else; implementers do not read
RepoWise source, in this repository's history or anywhere else."

**Durable rules this brief operates under — read them, do not restate them:**
outline §7.10 (RC-1…RC-4), §7.11, §7.2, §7.4, §2.2.

# Why this block is S2 and can never be delegated down

Outline §6 assumption (e), verbatim: "**fixture authorship is S2 work** — binding on
W5-I and W6-D, never delegated to S3/S4." Deciding what a fixture must contain to
make a criterion falsifiable is design, not transcription. A fixture that passes
because it is too simple to fail is worse than no fixture: it produces a green
evidence file that proves nothing, and criterion 7 would then be "green" while the
multi-PLC traversal blueprint §6 calls plant-safety-relevant was never exercised.

# The criterion, exactly as §5 states it

> **Criterion 7:** "Two-project NetVar/ADS fixture shows a `network_exchange` edge;
> symbol-rename impact query names the remote reader."

Evidence file: `docs/verification/evidence/m2-criterion-7-netexchange.txt`. That
file is **this block's exit artifact** — W5-G explicitly does not own it.

Two independent assertions, and both must be machine-captured:

1. **The edge exists** — a `network_exchange` edge between two *different* projects
   in the same repository, carrying `protocol`, `direction` and `peer_project`.
2. **The impact query names the remote reader** — given a symbol in project A,
   the query returns the consuming node in project B. Naming it is the point:
   blueprint §6 requires "a symbol change in PLC A surfaces every network reader in
   PLC B **before code is applied**."

# Fixture design requirements — decided here, not left to the session

The fixture must be **two distinct projects** (`GraphNode.project` differing), in one
repository, under `testdata/`. It must exercise **both** transport styles, because
they extract differently and a fixture covering only one leaves half of W5-G
unproven:

| Requirement | Why |
|---|---|
| A NetVar publisher in project A and a matching subscriber in project B | The declaration-level path; `publish`/`subscribe` directions |
| An `ADSREAD` or `ADSWRITE` with **literal** NetID/port/symbol targeting project B | The call-level path with literal extraction |
| At least one **non-literal** ADS target (variable NetID) | Proves the negative: `0016`-consistent skip, no edge, no warning. A fixture with only resolvable cases cannot prove the refusal |
| The renamed symbol is read by project B, not merely declared there | Otherwise the impact query passes trivially |

**Repository-relative paths only.** Decision `0013`'s forward obligation and `0016`
Q8 both bind here: fixture paths handed to parsers are repository-relative, and the
`monkeypatch.chdir(REPO_ROOT)` pattern `test_st_parser.py` established (DEF-18) is
the house precedent to follow. **A golden or evidence file containing
`C:/Users/maddv/...` is a hard failure** — that is DEF-18 recurring, and it is
invisible locally while breaking CI.

**Realistic, not minimal.** These are TwinCAT-shaped files (`.TcPOU`/`.TcGVL` XML
containers where appropriate) so the unwrap and line-map path is exercised, not
bypassed with plain `.st`. `testdata/st/FB_Pump.TcPOU` is the shape precedent.

# Cline Task Boundaries

| # | Task | Artifact | Next reads |
|---|---|---|---|
| 1 | Two-project fixture set | `testdata/` (see Target Files) | Task 2 |
| 2 | Criterion-7 drill test | `backend/tests/graph/test_criterion_7.py` | Task 3 |
| 3 | Evidence, pre-flight, push, watch, record | `docs/verification/evidence/m2-criterion-7-netexchange.txt`, ledger, `HANDOFF_TO_PLAN.md` | Plan |

- **Context budget:** 150K. **Split point:** 120K before Task 3.
- **Push ceiling: 1**, carried by Task 3. **Terminal state `ahead 1`, clean** (RC-4).
- **≤2 files per output** — the fixture set may need several outputs; that is fine.

# Target Files

| Path | State | Written by |
|---|---|---|
| `testdata/<projectA>/…`, `testdata/<projectB>/…` | To be created — layout per `testdata/README.md` | Task 1 |
| `backend/tests/graph/test_criterion_7.py` | To be created | Task 2 |
| `docs/verification/evidence/m2-criterion-7-netexchange.txt` | To be created | Task 3 |
| `docs/verification/PENDING_CI_RECORDS.md` | Exists, tracked | Task 3 |
| `HANDOFF_TO_PLAN.md` | Exists, tracked | Task 3 |

Read `testdata/README.md` first and follow the directory structure it already
documents; do not invent a parallel layout.

**Read-permitted / write-forbidden:** every module under `backend/app/` — this block
writes fixtures and tests, **not** engine code. If the drill fails because
`network_exchange.py` is wrong, that is a **halt and hand back to W5-G**, not a fix
here. All existing `testdata/` files, `contracts/**`, `ci.yml`, `preflight.ps1`,
`BLUEPRINT_V2_4.md`, existing evidence files, and `docs/decisions/` (except `0016`
readable). No history rewrite.

# Context Gathering

**CONSTRAINT:** no file over 50 lines read whole, except
`docs/decisions/0016-engine-resolution-contract.md` (Q9, Q10 for resolution
behaviour) and the **W5-G handoff** if it is still available.

- `testdata/README.md` — whole file (it is small); the layout is authoritative.
- `testdata/st/FB_Pump.TcPOU` — whole file (2 KB); the container-shape precedent.
- `backend/app/graph/network_exchange.py` — W5-G's output, **read to learn its
  surface**, ±30 lines around its public functions.
- `backend/tests/parsers/test_st_parser.py` — the `monkeypatch.chdir(REPO_ROOT)`
  autouse fixture and the location-independence guard:
  `Select-String -Pattern 'monkeypatch.chdir|location_independent'`, ±20 lines.
- `docs/verification/evidence/m2-criterion-8-rewrap.txt` lines 1–45 — the shape of a
  criterion evidence file that passed review. **Do not read further into it**; the
  rest is W4's business.

# Execution Steps

## Task 1 — the fixture set

1.1 Two project directories under `testdata/`, per `README.md`'s layout. Project
names become `GraphNode.project` values, so choose names that read as PLC projects,
not as `A`/`B`.

1.2 The four requirements in the table above, each in a named file. Keep each file
small enough to read whole in a later session (the 50-line rule applies to
*readers* of this fixture too).

1.3 Verify the fixtures parse before writing any test: run `StructuredTextParser`
over each new file and confirm `stage == structured` with zero
`WARN_PARSE_FALLBACK_*` warnings. A fixture that silently degrades would make the
drill test a degradation test by accident.

## Task 2 — the criterion-7 drill

2.1 Ingest both projects through the real pipeline — `incremental.py` → builder
phase 1 → `index_file` → builder phase 2 (`0016` Q1). **Not** by hand-inserting
nodes: the criterion is about the pipeline, and a drill that bypasses it proves
nothing about the product.

2.2 Assertion 1 — the edge: exactly the expected `network_exchange` edge exists
between the two projects, with all three `network_details` fields asserted **by
value**, not merely non-null.

2.3 Assertion 2 — the impact query: given the symbol in project A, the query returns
the consuming node in project B, and the test asserts the **remote node's name and
project** appear in the result. "A non-empty result" is not the criterion; *naming
the reader* is.

2.4 Assertion 3 — the negative: the non-literal ADS target produced **no** edge and
**no** warning.

2.5 The location-independence guard: the drill passes from a different working
directory, per DEF-18/`0013`'s established pattern.

## Task 3 — Evidence, pre-flight, push, watch, record

3.1 `docs/verification/evidence/m2-criterion-7-netexchange.txt`, all nine sections
per `EVIDENCE_TEMPLATE.md`, **machine-captured**. §5 must cross-reference each of the
three assertions to the specific §3 output that proves it — the criterion-8 file is
the standard to match.

3.2 **§8 `OBSERVED:` lines are NOT authorized for this block.** Outline §7.8: the
hardware-gated / UI-observed designation is conferred by the handoff and never
self-declared. **This brief does not confer it** — criterion 7 is fully automatable,
and it is asserted by tests in CI. Omit §8 entirely.

3.3 Pre-flight **to completion** (never killed mid-run — DEF-21); ledger entry opened
**before** the push (RC-3); one push; exactly one blocking `gh run watch
--exit-status` (RC-2, continuing with `gh run view` polling if the 30-second tool
timeout truncates it, zero observation gap); verdict in a **local-only** commit
(RC-4); `HANDOFF_TO_PLAN.md`.

3.4 In `HANDOFF_TO_PLAN.md`, state whether criterion 7 is **green**, so W5-J can flip
§5's row without re-deriving it.

# Model Execution & Switching Directive

**ACTION REQUIRED: set the Act model to Sonnet 5 (1M) and load
`Cline_Rules_Act_Mode_Architect.md`.** S2 row — and per §6 assumption (e), fixture
authorship may **never** be run at S3. Do not substitute Haiku.

# Failure Protocol

- **Max retries:** 2 targeted fixes per failing gate, then hand off (§2.2 rung 2).
- **Halt conditions:**
  - Any edit to a module under `backend/app/` — a failing drill routes back to
    **W5-G**, it is not repaired here.
  - Any absolute path in a fixture, test, golden or evidence file (DEF-18).
  - Writing an `OBSERVED:` line (3.2 — the designation is not conferred).
  - A fixture that degrades below `structured` unintentionally (1.3).
  - Weakening the drill to make it pass — including asserting "non-empty result"
    instead of naming the remote reader. **Never weaken a gate.**
  - Any second push.
- **Split Protocol:** as W5-F — evidence §5/§6 marked `BLOCKED: <task> not executed.
  Reason: <reason>.`, no ledger entry if no push was attempted, completed work
  committed locally and unpushed, `HANDOFF_TO_PLAN.md` status `Blocked`.

# W5 Exit Criteria — this block is the last engine block before the close

After W5-I, §4's W5 row has its S2-8/S2-9/S2-10 bar satisfied and criterion 7
evidenced. **W5-J** then closes the wave: ledger reconcile, CHANGELOG, flip the §4
W5 status row, and record the `0015-F-07`/`0015-F-24` dispositions. W5-J must also
account for the `W5-D2 push 1` ledger entry, which is **OPEN and owned by W6-B** —
see the outline's W5-J row.
