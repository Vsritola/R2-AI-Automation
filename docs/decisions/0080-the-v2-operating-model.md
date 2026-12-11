# 0080 — The v2 operating model: the gate moves to brief approval, briefs become executable, and the handoff is retired

- **Status:** Accepted
- **Date:** 2026-08-21
- **Decided by:** the operator, 2026-08-21, across a nine-round gated interview in the
  planning session that also produced `0081`. Thirty-nine numbered questions, each put
  with options, plain-language consequences and a recommendation; every decision below
  cites its question. The interview itself is the model this record adopts: batched
  questions at a gate, not a trickle through a session.
- **Block:** none — authoring session, the `0079` shape: authors this record, `0081`,
  the `ROADMAP.md` revision, Phases 12 and 13, and `docs/plans/v2/P12-A.md`. Executes
  nothing, ticks nothing, pushes once under RC-2/RC-3/RC-4.
- **Model:** Fable 5. The gate answer (Q35) was *"Solo, Opus 5"*; the operator switched
  the session to Fable 5 at the verification step before any file was written, and the
  actual model is recorded per the `0077` deviation precedent.
- **Helper agents:** none. Put at the gate (Q35) and declined — the **fifty-second**
  consecutive solo answer. Ultracode was ON and does not override it.
- **Supersedes / amends:** `.claude/skills/run-block/SKILL.md` §1.2, for Phase 12
  onward only (decision 3), under `0020`'s authority over that file.
  `V1_SLICE_MASTER_PLAN.md` §11.2 is **not edited** — it remains the v1 routing record;
  routing for Phase 12 onward is decision 5 here, and `CLAUDE.md`'s pointer now names
  both. §15.1's never-scaffold rule is **generalized, not weakened** (decision 5).
- **Related:** `0081` (the roadmap this model exists to build), `0020` (the skills
  operating model this continues), `0022`/`0073` (close-tooling ownership — untouched,
  decision 8), `0019`/`0050` (the retired local-only mode whose boilerplate decision 6
  notes), `0060` (digest discipline, unchanged), `0079` (`P11-A`, untouched by
  decision 7).

## Context

Measured this session, at `a095130`:

- **One block is described three or four times before any code exists.** `P11-A`: a
  280-line decision record, a 197-line brief, a 714-word single-line board row, and —
  in the operator's recent workflow — a session-end handoff loaded into the next
  session. Across the project: 79 records totalling 16,912 lines; 70 briefs totalling
  20,031 lines.
- **The handoff already lives inside the brief.** The largest section of every long
  brief is `# Facts this brief already resolved — do not re-derive`: 205 of `P3-B2`'s
  593 lines, 187 of `P3-C2`'s 571, 118 of `P4-A`'s 560. The operator writes those facts
  twice — once into the brief at authoring, once into a handoff at session end — which
  is why the two documents feel like the same thing. They are.
- **`run-block` §1.2 is a mandatory synchronous gate at every session open** — the one
  sentence that prevents anything from running while the operator is away — and
  questions reach the operator one at a time, mid-session. The operator's 5-hour usage
  windows go partly unused; the oversight cost per block is paid at the least dense
  moment instead of the most.
- **Remote Control runs on this machine, not in the cloud.** Verified against the
  Claude Code documentation (code.claude.com/docs/en/remote-control, fetched this
  session): *"Claude keeps running locally the entire time"* — the phone is a window
  into a local session, so preflight, `dotnet`, `close-block.ps1` and `board.ps1` all
  work under it. Permission prompts and `AskUserQuestion` questions *"stay open until
  you answer them"* — no expiry — so a gated question can wait for a phone answer
  indefinitely. Other forwarded dialogs default after five minutes.

The operator's stated goals (verbatim in intent): questions reach the phone and are
answerable there; coding runs via dispatch around the clock as much as possible; the
5-hour windows fill; ~120k context per task for quality; **no compromise to quality**.

## Decision 1 — one block, three artifacts, zero overlap; the handoff is retired (Q28, R1)

| Artifact | Carries | Form |
|---|---|---|
| **Decision record** | *Why* — the fork, the options, the operator's answer, what it supersedes | prose, read once |
| **Board row** | *What and where* — id, status, lane, dep, spec, proof, **one-sentence scope** | ~30 words |
| **Brief** | *How* — preconditions, read-set, steps, forbidden set, exit criteria, evidence plan | decision 2's format |

**Briefs are optimized, not length-capped** (Q28, the operator's words: *"optimized but
not limited… more machine readable than human readable, but not lack details"*). Density
replaces brevity as the target.

**The session-end handoff is retired, replaced by forward-append:** a closing session
that learns something durable appends a `## Carried in from <BLOCK>` section to the
**next** brief's `facts:` — a small reviewable commit made at the moment the fact is
learned, into the artifact that will actually be read. This is `run-block` §2's
durable-findings rule with a named destination, and it is the handoff's entire value
kept at none of its cost.

## Decision 2 — the brief becomes executable: levels L0–L3, built in that order (Q29, Q33)

The brief gains YAML front-matter carrying the enumerable content; prose remains for
what is genuinely prose. The canonical field set:

```yaml
block, lane, dep, autonomy, model, records,
read_set:   {path: [line-ranges] | all}
write_set:  [paths]
forbidden:  [globs]
facts:      [{id, claim, at: <sha>, rederive: <command>}]
exit:       [{id, claim, proof: <command>}]
evidence:   <filename>
```

Four capability levels, adopted **to L3**, shipped strictly in order (Q29), with L0–L2
ahead of the 2.0.0 product blocks and L3 deferred until evidence assembly next demands
it (Q33 — the operator chose the split):

- **L0** — the format itself, plus a validator. Density and consistency.
- **L1** — the staged set asserted by tool against `write_set`/`forbidden` before the
  close. `run-block` §3's by-derivation rule becomes a command instead of a discipline.
- **L2** — every `facts[].rederive` command re-run at session open; drift reported;
  load-bearing drift halts. §1.4's confirm-first-hand rule becomes a check. **L2 is
  what makes unattended execution safe**, and it is the unlock decision 3 depends on.
- **L3** — evidence `RESULT` lines generated by running `exit[].proof` and
  interpolating the actual output. Kills the hand-typed-value failure mode `P9-K`
  recorded (all five of that block's structural-read-back catches were a hand-typed
  value beside a machine-measured one). **Deferred**: registered as a candidate, not a
  Phase 12 row.

**Tooling constraints, binding:** any tool is **new Python** under `scripts/tools/`
(created by `P12-A`) or `installer/` — pure stdlib, no new dependencies. It **never
edits `close-block.ps1` or `board.ps1`** (`0022`/`0073` ownership stands untouched),
and no new `.ps1` is written (`0078` decision 9's permanently access-denied script is
the standing warning). `scripts/tests/` holds Pester tests, so the tool proves itself
by fixture-driven evidence — a passing run and a deliberately-violating run, both
captured — with formal test placement an execution-time option `P12-A` names.

## Decision 3 — the gate moves from session open to brief approval; autonomy tiers (Q26, Q38)

**`run-block` §1.2's synchronous restate-and-wait gate is replaced, for Phase 12
onward, by the gate the operator already holds: brief approval.** An executing session
opens by honouring §1.4 — preconditions confirmed first-hand, which under L2 is the
`facts[].rederive` sweep — and proceeds if they hold, halts if they do not. What is
lost is a second chance to catch a misread row; what compensates is the brief's
`forbidden` set, lane discipline, the staged-set assertion, preflight, `board.ps1
-Check`, and the halt rule — six controls, five of them mechanical.

**The brief confers an autonomy tier**, exactly as §6 already lets a brief confer the
`OBSERVED:` designation — conferred by the plan, never self-declared:

- `attended` — the operator is present; drills, `OBSERVED:` blocks, safety-critical
  surfaces. **The default** (Q38): a brief must explicitly grant anything more.
- `ping` — runs unattended, pushes a notification at close or halt.
- `auto` — runs and closes unattended.

**Lane L1 rows are never `auto`** — `ping` at minimum. `CLAUDE.md`'s own words are the
reason: two locally-correct changes to the same seam produce a coherent-looking module
nobody designed, and preflight passes either way. Unattended execution makes that
failure cheaper to cause, so the serial lane keeps a human within notification reach.

§1.3's author-then-execute split is **unchanged**: briefs are authored at a phase gate
(the batched interview this session modelled), executed in fresh sessions. The v1
per-block gate collapses into one per-phase gate; the fresh-session boundary stays.

## Decision 4 — Remote Control: the phone is the gate's new address (Q25, Q30, Q31, Q37)

Setup, in the order the requirements demand: `/login` via claude.ai ·
`ANTHROPIC_BASE_URL` unset · `DISABLE_TELEMETRY` / `DO_NOT_TRACK` /
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` / `DISABLE_GROWTHBOOK` unset · workspace
trust accepted in this directory. Then:

1. **Auto-connect for interactive sessions** (Q30a): `remoteControlAtStartup: true` in
   the operator's user `~/.claude/settings.json` — user-scoped, cannot enable it for
   anyone else.
2. **Both push toggles on** (Q31a): *Push when Claude decides* and *Push when actions
   required* — the second is what carries gated questions and permission prompts to the
   phone, where they wait without expiry.
3. **`CLAUDE_CLIENT_PRESENCE_FILE`** wired to screen lock, so pushes are suppressed
   while the operator is at the machine. This is what makes both-toggles-on tolerable.
4. **Server mode is the session starter for drain periods** (Q37a, superseding the
   session-shape half of Q30's answer): `claude remote-control --spawn=same-dir
   --capacity=1` — one long-lived process, **capacity 1**, so a second concurrent
   session is refused by the server itself and lane L1's one-writer rule is enforced
   mechanically. **Never `--spawn=worktree`**: per-session git worktrees are a
   parallel-writer machine pointed at a strictly-serial lane.
5. **The Fable 5 usage-credits consent prompt is cleared at the desk before the first
   unattended run.** The documentation is explicit that this one prompt is *not*
   forwarded to the phone and, unanswered, ends the turn without sending the request —
   a silent stall an unattended Fable block cannot recover from.

**Caveat, stated rather than assumed:** starting a *new* session on demand from the
phone through server mode is implied by the documentation and **unverified here**.
`P12-C` verifies it end to end before anything relies on it; if it does not hold, the
fallback is decision 3's shape with sessions started at the machine and everything else
unchanged.

## Decision 5 — model routing for Phase 12 onward: frontier floor, Opus default, Fable as escalation (Q34, Q36)

Restating §15.1's surviving rule in its v2 form: **safety-critical code takes a
frontier model — never a cheaper tier.** The set is unchanged: the Production Safety
Interlock, auth/token, the Job Object, path guards, the apply/serialization gate, MCP
exposure, and the untrusted-content declaration. The operator's Q34 answer generalizes
the rule from "Fable specifically" to the frontier floor.

- **Opus 5 is the default** for all lanes, all tiers of work.
- **Fable 5 is an escalation tier, not a default.** The escalation trigger reuses
  `CLAUDE.md`'s existing two-fix budget (Q36a — no new counter): when a block exhausts
  its two targeted fix attempts and halts, the halt statement carries *"recommend
  elevation to Fable 5"*; likewise a `DEF-nn` that has survived closure attempts in two
  separate sessions. The recommendation is decided by the operator — from the phone if
  away: `/model <name>` and `/effort` work from a connected device and apply to the
  running session.
- **A standing recommendation for 4.0.0**: the SITL/interlock release is
  safety-critical end to end, and the operator has pre-endorsed Fable's use there
  (Q34). Its phase gate puts the question with that endorsement attached.

## Decision 6 — board form, brief home, and phase-release mapping (Q27, Q8)

- **New rows are ~30-word pointers** in the existing seven-field format — the format
  does not change, only the scope field's length. **The 94 existing rows are not
  rewritten** (Q27a): closed rows are records, and `0049` decision 2's live-citation
  reasoning applies. The visible difference in row length at the Phase 12 boundary is
  honest history.
- **v2 briefs live under `docs/plans/v2/`** — a new directory. `docs/plans/v1-slice/`
  keeps its name and its ~80 live citations, per `0079` decision 6's reasoning.
- **Phases map to releases from here**: Phase 12 is this operating model's tooling;
  Phase 13 is v2.0.0 (`0081` decision 9). One phase, one theme.
- **The board continues in place** (Q8a): `PROGRESS.md` remains the only task-state
  file, `board.ps1 -Check` measured at 7.0s / 96 rows this session — revisit only past
  ~15s. Changing what the drift controls read risks silently disabling one, which is
  the `DEF-24`/`0023` failure shape, twice recorded.
- **Dead boilerplate is not carried forward**: the `# Local-only mode governs this
  block` section of the v1 brief template describes `0019`, which ended at `0050`. v2
  briefs do not carry it; `run-block` §3's LOCAL-ONLY paragraph gains a historical
  note rather than deletion.

## Decision 7 — `P11-A` executes exactly as written (Q32)

The pending block runs under the v1 procedure, from its existing brief, before any of
this lands in practice. It is the block that mints the `v1.0.0` tag — the worst
possible place to trial a process change — and executing it unchanged puts the format
boundary exactly at the version boundary. This session touches `ROADMAP.md`, which is
in `P11-A`'s write set; `P11-A`'s brief already instructs re-deriving every line number
before editing, and the one claim it must find intact — *"No git tag exists"* — remains
intact and true after this session's edit.

## Decision 8 — what this record does NOT change

Stated so nobody reads an operating-model revision as wider than it is: `close-block.ps1`
remains the sole writer of a `done` tick and the closing commit (`0022`/`0073`).
RC-1…RC-4 stand. Evidence integrity's four rules stand. Lane L1 remains strictly
serial; `frontend/**`'s boundary is `0081` decision 7's, not this record's. Preflight
and the two-fix budget stand. The halt rule stands — an unattended session halts
exactly as an attended one does; the only difference is that the halt reaches a phone.
The Stop hook, the hooks' shapes, and `board.ps1 -Check`'s rule set are untouched.

## Decision 9 — Phase 12, three rows

`P12-A` (L0+L1: the format and the validator/staged-set tool), `P12-B` (L2: the
precondition runner), `P12-C` (Remote Control setup and the unattended dry run —
including decision 4's caveat verification). All lane L4, serial by dependency.
`P12-A`'s brief is authored by this session in the new format — the format's own first
exercise — at `docs/plans/v2/P12-A.md`. L3 is a registered candidate, not a row.

## Consequences

- The operator's per-block attention moves from thirteen session-opens to one phase
  gate plus closure-report review — the cost lands where the density is.
- The first unattended block will surface what this record could not predict. `P12-C`'s
  dry run is deliberately a no-stakes block for that reason.
- `run-block/SKILL.md` §1.2 and §3 are amended by this session, minimally, citing this
  record. `CLAUDE.md`'s model-routing pointer now names §11.2 and this record's
  decision 5 side by side.
- The interview transcript behind Q1–Q39 exists only in this session's conversation;
  the decisions survive in this record and `0081`. That is the designed outcome, not a
  loss.

## Not decided here

- **Anything the roadmap owns** — release contents, order, boundaries: `0081`.
- **L3's schedule.** Candidate, triggered by pain, not calendar.
- **Headless scheduled execution** (Task Scheduler / `claude -p`): deliberately not
  adopted — it would bypass the operator gate entirely and its interaction with the
  Stop hook and `close-block.ps1` is unproven. Returns as its own question if wanted.
- **Whether server mode's phone-initiated session creation works** — `P12-C` answers
  it; decision 4 carries the fallback.
- **`DEF-56`'s fix** — `0081` decision 3 schedules it; the close tooling remains
  `0022`/`0073`-gated and the fix takes its own record line at `P13-B`.
