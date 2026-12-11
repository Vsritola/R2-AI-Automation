# 0089 — The `/settings` retirement is deferred, and `P13-B` narrows to two parts

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-24, at a gate put after `P13-A` closed. Two options
  were put in plain language with the cost of each and a recommendation. **The operator
  chose option A — leave the stub, take parts 2 and 3.** That was the recommended option.
- **Block:** none. A records action in the `P13-A` session, after that block closed —
  the shape `0086` used. Ticks nothing, closes nothing, writes no evidence file. It
  amends a brief that has not executed, which is the one thing still safe to amend.
- **Model:** Opus 5. **Helper agents:** none.
- **Supersedes / amends:**
  - **Narrows `P13-B`.** Its brief is amended in the same commit: title, `write_set`,
    `forbidden`, `E1`, `E2`, method steps 2 and 4, and two halt conditions.
  - **Answers, for `P13-B` only, the question `0075` decision 8 parked** — whether
    `frontend/**` unfreezes. The answer here is *"not for this block"*, which is a
    scheduling answer and **not** an answer to the freeze question itself.
  - **Does not touch `0075` decision 2.** The retirement is still ordered and still
    correct. It is deferred, not cancelled.
  - **Does not touch `0087` decision 5.** Its adjudication — that `0075` D2 and `0081` D3
    are about different things and both stand — is unaffected. `0088` already corrected
    the one claim in it that was wrong.
- **Related:** `0088` (the correction that made this gate necessary); `PROGRESS.md`'s
  standing obligation *"Retiring `/settings` is blocked by a caller inside the frozen
  `frontend/**` tree"*; `docs/verification/evidence/m2-p9g3-api-edge-honesty.txt`.

## Context

`P13-B` was scoped to three parts: retire the `/settings` page-settings stub, build
in-product provider configuration, and fix `DEF-56`.

`0088` established that part 1 is blocked, and has been since 2026-08-21. `P9-G3`
attempted it, preflight gate 9 (.NET Tests) failed **1 of 83** with
`Expected: Unauthorized / Actual: NotFound`, and the block reverted the retirement whole.
The cause is one caller in a tree no lane may write: `frontend/AutomationAI.Tests/`
`BackendIntegrationTests.cs:79` calls `GetAsync("settings")` without a token and asserts
`401`. Delete the route and that becomes `404`, because authentication is a
router-inclusion dependency and an unmatched path is answered before any dependency runs.

Only two repairs exist: edit a frozen tree, or weaken a gate. Both are forbidden outright.

## Decision 1 — the retirement is deferred; `P13-B` builds parts 2 and 3

**Option A, chosen.** `P13-B` leaves `/settings` exactly where it is and takes:

2. **In-product provider configuration** — gap 18's non-secret half, per `P13-B`'s own
   Q-A answer (A1) and `0087` decision 6: provider, model, endpoint, context length and a
   credential *name*. **No credential value moves**, and `0087` decision 7's bound holds —
   one self-overwriting file in the **data directory**, which never accumulates.
3. **The `DEF-56` fix** in `scripts/close-block.lib.ps1`, per Q-C's answer.

**Option B, not chosen**, was to unfreeze `frontend/**` for a one-line re-point. It was
put with its real cost: the edit is genuinely one line, but opening the frozen tree is a
policy decision with two other items waiting behind it (`0075` decision 8's gaps 8 and 18),
and it was never `P13-B`'s question to answer.

**What is lost, stated rather than implied.** `/settings` continues to accept a body and
discard it. That is an untruth in a declared surface and `0075` decision 2 was right about
it. Nobody is hurt today: `0041` established the page has never called it, and `0087`
decision 5's adjudication means the new configuration surface does not go anywhere near it.

**What is gained.** The packaged product becomes configurable from inside itself for the
first time, and the closer stops reporting a failure for a green CI run. Neither waits on
a freeze question that has been open since `0075`.

## Decision 2 — what changes in `P13-B`'s brief, and what deliberately does not

**Changed:**

- **`E1` and `E2` are rewritten** to assert the opposite of what they said. They now
  require the stub to be **untouched**: no file whose name contains `settings` in the
  block's diff, the contract still declaring the route for both methods, the route file
  still 17 lines, and `test_ipc_auth.py` **byte-identical**. The mirror of `P13-A`'s `E6`.
- **`backend/app/routes/settings.py` moves from `write_set` to `forbidden`**, so
  `brief_check.py staged-check` catches a drift into the retirement rather than the
  session having to remember. The same device `P13-A` used to make its own split
  mechanical.
- **`backend/app/main.py` stays in `write_set` for the opposite reason it was there** —
  to register the new configuration router, not to unregister the old one.
- **Method steps 2 and 4 are struck through and kept.** Step 4's re-pointing of the six
  `test_ipc_auth.py` callers is **not needed at all now**: they need a new home only if
  their old one is deleted. Step 2's caller table is not needed either, though its
  `git grep` warning still applies to any route sweep, now with `0088`'s addition that a
  leading **quote** does not protect the pattern either.
- **Two halt conditions**: any edit removing, emptying, renaming or unregistering
  `/settings` halts; and the contract diff is now **purely additive**, the same shape
  `P13-A`'s was.

**Deliberately not changed:**

- **`PROGRESS.md`'s standing obligation stays live and untouched.** It was right the whole
  time and it is still owed. A deferral is not a discharge.
- **`PROGRESS.md`'s `P13-B` row text still reads broader than the block now is.** This
  session has no mandate to hand-edit the board — that is `close-block.ps1`'s surface, and
  the exception requires a mandate this action does not carry. **`P13-B` narrows its own
  row text at its own execution**, which is exactly what `P9-G3` did when the operator
  narrowed it from three gaps to two. Until then the brief is authoritative: `run-block`
  §1.1 makes the row *and its brief* the input, and the brief now opens with the narrowing.
- **The evidence filename stays `v2-p13b-settings-def56.txt`.** It names a part this block
  no longer takes, which reads wrong — and changing it is worse. `close-block.ps1` derives
  the filename from the row's `proof:` field, so the brief's `evidence:` field and
  `PROGRESS.md` must agree, and this session cannot change the second. Renaming it is
  named here as a thing **not** to tidy.
- **The nine `facts[]` are untouched.** All nine were re-derived against `P13-A`'s
  finished tree and all nine hold. `F1`, `F2`, `F3` and `F4` now describe the deferred
  half only; they stay because they are true, cheap to re-run, and they are the
  measurement the eventual retirement starts from.

## What this record does NOT decide

- **Whether `frontend/**` unfreezes.** Still `0075` decision 8's open question, still an
  operator decision, still carrying gaps 8 and 18 alongside the `/settings` blocker.
- **Which block takes the retirement.** No row owns it. It stays where `P9-G3` left it: a
  live standing obligation in `PROGRESS.md`, unowned.
- **Anything about `0075` decision 2's merits.** They were re-affirmed at `0087` decision
  5 and nothing here reopens them.
