# 0157 — `P16-J` unblocked: the deploy refuses the ladder `0156` designed, so it is climbed from inside the watch — and `DEF-69`

- **Status:** accepted
- **Date:** 2026-09-05
- **Block:** `P16-J`, lane `L4` — the 4.0.0 acceptance drill. This record is taken
  **mid-drill**, after `E1`–`E4` were complete and before `E5` was driven, on a genuine
  plan-versus-reality contradiction: `0156` decision 2 names a method the shipped product
  refuses. It replaces that method, records `DEF-69`, and returns the row to runnable.
  **Not one byte of the product was changed by this record or by the block it unblocks.**
- **Model:** Opus 5 (`claude-opus-5`), matching `docs/plans/v2/P16-J.md`'s `model: opus-5`
  and `0134` decision 5. Checked first and recorded, as the row requires. **The two-fix
  budget was never opened**: nothing failed that a fix attempt could address — a decision's
  operative sentence was false against the code, which is a halt, not a defect to retry.
  No escalation was reached and none is recommended.
- **Decided by:** the operator, at this gate, on 2026-09-05, on **two** plain-language
  questions, each with three costed options and a named recommendation. **Both answers came
  back ON the recommendation.**
- **Helpers:** **none.** The **70th** consecutive solo answer. Derived rather than copied:
  `0156`'s own account records the 69th at `P16-J`'s authoring gate, and the count is of
  sessions.
- **Supersedes / amends:**
  - **supersedes `0156` decision 2's METHOD** — *"the deploy starts with the double NOT
    listening and the double comes up partway through the watch"* — which is refused at the
    route. **`0156` decision 2's PURPOSE is untouched and is served more completely**: the
    ladder is climbed, and all four rungs are reached rather than the three that sentence
    could have reached.
  - **registers `DEF-69`** in `MILESTONE_2_MASTER_OUTLINE.md` §1.3, owner `P16-M`.
  - It does **not** amend `deploy.py`, `interlock.py`, `run.py`, `replay.py`, any route, any
    envelope, or `docs/plans/v2/P16-J.md`'s `write_set`. `F3`, `F4` and every other fact in
    that brief re-derived clean; the brief is wrong in one sentence it inherited from `0156`
    and nowhere else.

---

## Context — what was measured

`0156` decision 2 staged the deploy lifecycle so the drill would not get the one-poll
completion `F3` warns about. Its mechanism: start the deploy with the simulated target
**not listening**, and bring it up partway through the fifteen-minute watch.

Driven on the installed product, that request is **refused before a job exists**:

```
POST /sitl/deploy  ->  400 Bad Request        (browser network log, request 26016.27)
{"code":"ERR_SITL_TARGET_UNREACHABLE",
 "message":"Simulation target 'sim-1' could not be reached at 127.0.0.1:48898 ...",
 "detail":{... "steps":[{"name":"connect","status":"failed",
   "detail":"could not connect to 127.0.0.1:48898: [WinError 10061] ..."}],
   "reachable":false ...}}
```

`_refuse_unreachable` (`backend/app/routes/sitl.py:671`) is the deploy's shared first arm
and it runs on the pre-flight report **before** `_executor.submit`. Its own docstring says
what the split was for: *"a staged deploy ACCEPTS a runtime that is stopped or not yet
activated, because watching it come up is the whole job, while a run still refuses one"*.
So the deploy tolerates a target that is **loaded but not running**; it does not tolerate
one that is **not there**.

That is exactly the gap `0156` decision 2 fell into. `classify` (`deploy.py:228`) returns
`router` and `loading` only when `report.reachable` is false — and a report with
`reachable: false` is precisely what the route has already refused. **`router` and `loading`
are therefore unreachable at submit time by construction, and reachable only from inside the
watch, after a job exists.**

**Neither module is wrong.** The route is right to refuse a deploy to nothing; `classify` is
right to describe a target that goes away mid-watch. `0156` decision 2 was written from
`classify`'s four phases without checking which of them the route lets you start in.

## Decision 1 — the ladder is climbed from INSIDE the watch, and all four rungs are driven

The deploy is submitted with the double **listening and in `STOP`**, which the route accepts
and `classify` maps to `stopped`. The remaining phases are then presented to the running
watch by changing what the target is, one rung at a time.

Both mechanisms were **measured before the option was put**, not argued:

- **`stopped`** — the double listening in `STOP`. The product's own pre-flight answered
  `reachable: true, ads_state: 6 (STOP)` (request 26016.28). The double exposes no state
  setter on purpose — *"there is deliberately no setter, so a test that wants STOP has to go
  over the wire"* — so `STOP` was set with an ADS `WriteControl` frame, which is the double
  driven the way it intends.
- **`loading`** — the double restarted under a **mismatched AMS Net ID**. `connect` ok,
  `register` ok, `device_info` **failed** with AMS error `0x7`, so `reachable: false` with a
  last step that is neither `connect` nor `register` — `classify`'s `loading` arm exactly.
- **`router`** — the double stopped outright.
- **`running`** — the double back up, which ends the watch.

**Driven, and read back from the stored record** (`sitl-staging/job-028b59d7/MANIFEST.json`,
`status: verified`, `verified_after_s: 68.718`), five observations:

| elapsed_s | reachable | ads_state | phase | rung |
|---|---|---|---|---|
| 0.015 | true | STOP | `stopped` | 0.7 |
| 16.156 | false | — | `router` | 0.3 |
| 18.171 | false | — | `loading` | 0.5 |
| 38.359 | false | — | `router` | 0.3 |
| 68.718 | true | RUN | `running` | 0.9 |

**Four distinct phases, all four `PHASE_PROGRESS` rungs**, and the page was read live at
70% → 50% → 30% → 100% as they were driven. `0156` decision 2's own sentence names the
`router`/`loading`/`stopped` arms and the `0.3`/`0.5`/`0.7` rungs as what it wanted touched;
all three are touched, and `running` with them.

**Why this is a supersession and not an in-flight call under §6.4.** The change is
reversible and adds no public contract, so §6.4's bar is met on its face. It was still put
to the operator, because what it overrides is a **determination the operator made at this
row's own gate**, and reinterpreting one of those unilaterally is the failure
`gate-answer-does-not-survive-its-row-being-split` names. The recommendation was written as
the option that proves the most.

**What is NOT claimed.** `loading` was presented by a Net ID mismatch, which is a plausible
misconfiguration but is not the only way a real runtime is mid-load; and no `ERR_SITL_ACTIVATION_TIMEOUT`
was driven, for the reason `0156` decision 2 already gave and which still holds —
`ACTIVATION_DEADLINE_S` is a module constant no environment variable, config key or request
field names (`F4`, re-derived: `900.0`), so a real timeout costs a real fifteen minutes.

## Decision 2 — `DEF-69`: a promoted replay case cannot run against a verified deploy

Found while driving `E6`, and it is the **happy path** of the feature `P16-H`/`P16-I4` built.

The replay's mapping binds a CSV column to a **bare** identifier; the deploy's inventory, and
therefore the `resolved` set `run.check_names` tests against, uses **scope-qualified** names.
A case promoted straight from an accepted model proposal is refused:

```
ERR_SITL_RUN_VAR_NOT_DEPLOYED   (job-17e450f1)
"case 'CASE-111' names variable 'xFillValve', which is not in the deploy's resolved
 inventory: the project 'PlantLine_PLC' staged by deploy job-028b59d7 declares no such
 variable"
```

Both halves are individually correct and say so in their own docstrings.
`replay.identifiers_for` returns `code_identifiers(...)` — *"Every bare name the Structured
Text mentions"* — so the candidate list the model is shown holds **no qualified name at all**.
`staging.inventory_from_staged` is equally explicit the other way: *"A PROGRAM's variables are
named `<POU Name>.<var>` and a global list's `<GVL Name>.<var>`, which is how a symbol is
addressed over ADS"*. Nothing joins them.

**The product already accepts the qualified form**, which is what makes this a steering
problem rather than a guard that has to be relaxed: `match_columns`' `_unseen_segments`
checks a dotted path segment by segment, so a confirmed `GVL_Io.xFillValve` passes
`check_mappings`. Proved in the same session — the mapping was re-confirmed with qualified
names, promoted as `CASE-112`, and run to a **pass** (`job-15189b2e`).

**Not fixed here, and the reason is the same one that makes this a drill:**
`backend/app/sitl/**` is `forbidden` to `P16-J` and this is the controller-write path
(`run-block` §5). Three candidate fixes are named in the register entry and none is built.
**It is not one of `P16-M`'s nineteen** — those came out of `P16-G`'s read-only review of the
run executor at `0145`, and the replay promote path did not exist until `P16-H`. It is handed
to `P16-M` with them.

## Standing obligations

1. **`P16-M` owns `DEF-69`** alongside its nineteen and `DEF-67`. It is on the
   controller-write path and is the only one of the twenty-one that a user meets on a
   feature's *happy* path rather than on an edge.
2. **`P16-L` must not read `0156` decision 2's method sentence as live.** It is superseded
   by decision 1 above. The rest of `0156` stands unamended.
3. **The `loading` rung has been driven exactly once, by one mechanism.** If `P16-K`'s single
   bench pass meets a real runtime mid-load, what `classify` reports there is worth recording
   against this record's table — it is the one row here that a real controller could
   contradict.
