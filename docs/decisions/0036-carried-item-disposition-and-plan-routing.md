# 0036 — carried-item disposition at the P2-F→P2-G boundary, and a PLAN route for §11.2

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P2R-A` (`PROGRESS.md`, Phase 2R), lane **PLAN**, `dep:P2-F` (`done`). `spec:-`
  deliberate per the `P1-A2`/`P0-P` precedent: operator-directed at the session gate, one
  question per fork, no separate brief wanted.
- **Model:** Fable 5 — the session's current model. §11.2 had no `PLAN` route when this
  session opened (that gap is decision 3 below); the gate offered a model override in any
  answer and none was given.
- **Decided by:** the user, 2026-08-15, at this session's opening gate. Four questions, put
  in one interruption in the plain-language form §11.4 requires. All four answered with the
  recommended option — the fourteenth consecutive first-time acceptance. Verbatim answers
  are quoted in decisions 1–4.
- **Scope:** one decision record; prose corrections in `CLAUDE.md`, `START_HERE.md`,
  `V1_SLICE_MASTER_PLAN.md` (§11.2, §11.3 rule 4, the Phase 3 table), and
  `.claude/skills/run-block/SKILL.md` §5; the `/jobs/{id}`→`/jobs/{job_id}` correction in
  `contracts/openapi.json`; one board row and six candidate bullets in `PROGRESS.md`; one
  read-only security review. **No change to** any Python or C# source, any schema under
  `contracts/schemas/`, any test, or anything in lane L1. **No write** into `frontend/**`,
  `BLUEPRINT_V2_4.md`, `CHANGELOG.md` history, any prior decision record, any block brief,
  or any evidence file.

---

## Why this record exists

The operator asked this session to *"wrap up any unresolved issues that have survived
handoffs and persisted."* The carried-item registers lived in conversation-level handoff
files under the user's temp directory; every item was re-derived against the repository
before disposition. Most carried items turned out to be already durably owned. What
remained falls into four decisions, a set of stale-prose corrections, and a candidates
promotion — this record is the disposition, so that no later handoff needs to carry these
items again.

Re-derived at `746e698` (tree clean, `ahead 112`, `origin/main` `6481bf6`, board PASS at
46 rows) before anything was edited.

## Decision 1 — the wrap-up runs as a full-ceremony board row

Answered **"Full block ceremony (Recommended)"**.

A row `P2R-A` (lane PLAN, `dep:P2-F`) is added under a Phase 2R heading, closed by
`scripts/close-block.ps1` like every block since the tooling existed: nine-gate preflight,
machine-written evidence, script-owned tick. The alternative — record-and-commit with no
row — was declined because it would have been the first substantive change since P0-B to
land without the gate run and evidence trail. `P2-G` remains the next implementation row;
this row touches no lane-L1 path and adds no code.

## Decision 2 — the contract document aligns to the running app: `/jobs/{job_id}`

Answered **"Fix the document (Recommended)"**. Fourth carry, raised at `0027:321`, carried
at `0028`, `0033`, `0035`.

The app has served `GET /jobs/{job_id}` and `POST /jobs/{job_id}/cancel` since the routes
existed (`backend/app/routes/jobs.py:56`, `:69`); `contracts/openapi.json` declared
`/jobs/{id}` and `/jobs/{id}/cancel`. The document is the drifted artifact — changing the
app instead would alter tested behavior for no gain. The correction is four strings: two
path keys and the two path-parameter `name` fields (`"id"` occurs as a parameter name
exactly twice in the document, verified by count before the edit).

Verified before deciding: **no test pins the old literal** — every `jobs/{...}` occurrence
under `backend/tests/` is an f-string interpolating a runtime job id, and the envelope
freeze reads the document's path set dynamically. The wire surface is unchanged — a path
parameter's name never appears in a request URL — so this is a description correction, not
an envelope change; it is nevertheless recorded here because the document itself is the
frozen contract artifact under `0026`.

What deliberately keeps the old spelling: `BLUEPRINT_V2_4.md:43` (read-only; the contract
document owns parameter naming detail), `CHANGELOG.md` history, prior decision records,
block briefs, and evidence files — history is not rewritten. Forward-looking prose is
aligned in the same commit: the `P3-A` row text in `PROGRESS.md` and the Phase 3 table row
at `V1_SLICE_MASTER_PLAN.md:1058`, both of which describe work not yet done against this
document.

## Decision 3 — §11.2 gains a PLAN route: the model of the lane the brief plans

Answered **"Same model as the lane it plans (Recommended)"**. Carried in `0033`, `0035`;
first raised at `P2-E`.

`V1_SLICE_MASTER_PLAN.md` §11.2 routed every implementation lane, the reviewer, probes and
evidence — but not the sessions that author block briefs, which is what every `spec:-` row
requires and what the next session (the `P2-G` brief) is. The table gains one row: **PLAN
(block briefs, decision records) → the model of the lane the block being planned belongs
to** — a brief inherits its lane's difficulty, and the halt-prone lane's briefs carry its
safety-critical questions. This matches the table's own logic (the reviewer row already
routes by role, not lane) and changes paper, not habit: the operator approves the model at
each session gate regardless, and has kept sessions on their current model thirteen times
running.

## Decision 4 — review scheduling: security review now, code review at P2-G

Answered **"Security review now (Recommended)"**.

`security-review` and `code-review` — both read-only by `run-block` §4 — were skipped on
seven consecutive blocks (`P2-A`…`P2-F`). The operator granted **helper agents for the
first time in eight sessions, scoped to this session's read-only security review** of
everything accumulated since reviews stopped: credential handling (`P2-A`), the prompt
path (`P2-C`/`P2-D`), and the path guards the apply step will rely on (`P2-B`/`P2-E`/
`P2-F`). Findings are reported, never auto-applied; a finding against a frozen surface is
report-only by rule; actionable findings become candidates or `P2-G` brief inputs, not
this session's diff. The outcome lands in this block's evidence file.

`code-review` is deliberately deferred to `P2-G`'s execution session, where the diff it
should judge will exist. The helper-agent grant remains **per-session**: this decision
schedules the reviews; it pre-authorizes nothing about how a future session runs them.

## Decision 5 — stale-prose corrections, enumerated

Corrections landed by this block, each restoring a document to what the records already
say:

1. `CLAUDE.md` "Where things live": the frozen-answers range read `0001`–`0020`; records
   run to `0035` and the cell now reads **`0001` onward** so it cannot rot again.
2. `CLAUDE.md` safety-critical list and `run-block` §5: both listed six surfaces.
   `0031` decision 5 locked a seventh — **the untrusted-content declaration in the system
   prompt (prompt-injection hardening)** — as safety-critical, answered by the operator
   *"Lock it with a formal decision record."* Both lists now carry it. A session reading
   the old list could have wrongly taken §6.4 in-flight latitude over the prompt template.
3. The test count **356** appeared in five prescriptive sites; the suite has grown every
   block (675 collected at `P2-F`'s close). All five now say *full suite* instead of a
   number that rots: `CLAUDE.md` (three sites), `V1_SLICE_MASTER_PLAN.md` §11.3 rule 4,
   and `START_HERE.md`'s status block (via item 4 below). The sixth site the post-`P2-D`
   handoff counted — `V1_SLICE_MASTER_PLAN.md:35` — is **not stale and is not edited**:
   it sits in §0 "Ground truth at plan time", a dated audit table where 356 was true.
4. `START_HERE.md`'s hand-maintained status block (dated 2026-08-11) still told a reader
   the project was at Phase 0/`P0-P`, that `origin/main` was `d366929`, and that CI was
   live — all false under `0019`. Transcribed state going quietly stale is the exact
   failure `P0-K` built `board.ps1 -State` to end, so the block's contents are replaced
   with the derivation commands (`board.ps1 -State`, `board.ps1 -Check`, first unticked
   row of `PROGRESS.md`), not with fresher transcribed numbers.

## Decision 6 — candidates promoted to board visibility; one carry verified discharged

Six items that lived only in handoff files are appended to `PROGRESS.md`'s "Candidates —
named, not yet owned" section (the board's designed home for exactly this): recovering the
decode codec (cause-fix is halt-class inside the serialization gate; `0035` "Not decided
here"); the dummy-job route still bypassing the executor; the default CLI transport
exercised by no test; the `anyio` declaration gap (dev-tier only — re-verified: its only
direct use is the pytest plugin marker in tests; any fix follows `0029` decision 5's
promotion procedure); the unpinned symlink-escape branch of `P2-B`'s read boundary; and
`BackendSupervisor.cs` forwarding neither the context-budget nor the five LLM environment
variables (frozen surface; lands with `P4-A` or the unfreeze).

One carried item was **verified already discharged** and is dropped rather than promoted:
the `/ingest` direct envelope pin `0026` assigned to `P1-F` exists at
`backend/tests/test_ingest_route.py:317` (`test_ingest_returns_the_frozen_job_envelope`,
whose docstring cites `0026` by name).

## Verified already owned — no action, recorded so the carry stops

- **`W5-D2 push 1` OPEN ledger entry** — its failure verdict is fully recorded in the
  entry itself; it stays deliberately OPEN as the DEF-19 standing obligation until cloud
  pushes resume (`0019`, `P0-G` row). Not a loose end.
- **Retention/cleanup of the `apply/` and `generated/` workspaces** — named in `P2-G`'s
  row text as "owed here or explicitly deferred"; three records point at it and `P2-G`'s
  brief must answer or defer it.
- **The language/vendor rule library** — answered at `0034`; not carried again.
- **The evidence-transcript auditor** — already a standing obligation and a candidates
  bullet; unchanged by this record.
- The remainder of the post-`P2-D` register (paid-call re-issue, delimiter counting,
  reserved `alternatives` key, shrink-and-retry, evaluation harness, `node_scores`
  producer, empty context sections, `_COUNTING_PROFILE`, arbitrary-path ingest,
  PyInstaller packaging, root-file disposition, `W5-H` addendum, `file:`-proof weakness) —
  each re-verified as durably named in a record, row, cut-row, standing obligation, or
  existing candidate bullet.

## Not decided here

- **The apply step.** `P2-G`, still `spec:-`, still every-question-safety-critical.
- **The retention policy itself.** `P2-G`'s to answer or explicitly defer.
- **The codec cause-fix.** Halt-class; now board-visible, still unowned.
- **Any fix for the dummy-job route, the CLI-transport test gap, the symlink pin, the
  `anyio` declaration, or the supervisor's environment forwarding.** Promoted to
  visibility only; each takes its own row and, where it touches a declared path or a
  dependency file, its own record.
- **Whether `code-review` findings at `P2-G` gate that block's close.** The `P2-G` brief
  decides.
