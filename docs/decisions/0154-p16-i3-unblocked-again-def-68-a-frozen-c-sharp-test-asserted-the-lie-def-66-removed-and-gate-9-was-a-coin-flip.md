# 0154 — `P16-I3` unblocked again: `DEF-68`, a frozen C# test asserting the lie `DEF-66` removed, and preflight Gate 9 as a coin flip

- **Status:** accepted
- **Date:** 2026-09-04
- **Block:** `P16-I3`, lane `L2` — **the SECOND unblocking gate of the same session**, taken
  after the block's own work was complete, green and staged. This record answers the
  `frontend/**` question, registers `DEF-68`, amends `docs/plans/v2/P16-I3.md` a second
  time, and returns the row to closable.
- **Model:** Opus 5 (`claude-opus-5`), unchanged from `0153` and from the brief's
  `model: opus-5`. **The two-fix budget was never opened**: this was not a failure of
  this block's work to be fixed, it was a pre-existing red gate to be attributed and
  put to the operator. No escalation was reached.
- **Decided by:** the operator, at this gate, on 2026-09-04, on one plain-language
  question with **four** costed options and a named recommendation. **The answer came
  back ON the recommendation**, which — as at `0153` earlier the same session — was
  written as the strongest option that did not change product behaviour. Two gates, two
  answers on the recommendation, in one session.
- **Helpers:** **none.** The **67th** consecutive solo answer, following `0153` (66th)
  in this same session.
- **Supersedes / amends:**
  - **amends `frontend/AutomationAI.Tests/BackendIntegrationTests.cs`**, which is inside
    the C# solution **frozen in v1.0** by `0018`. Exactly one test, exactly one
    assertion, no product code.
  - **amends `docs/plans/v2/P16-I3.md`**: `write_set` 10 → 13, `forbidden` 67 → 65,
    `E18` added.
  - **registers `DEF-68`** in `MILESTONE_2_MASTER_OUTLINE.md` §1.3.
  - It does **not** amend `0151` decision 2 or 3, `0011`, or any product behaviour. The
    backend is **correct** and the test was out of date; that asymmetry is the whole
    decision.

---

## Context — the failure, and how it was attributed

`P16-I3`'s work was finished and green: suite **2341 passed, 1 skipped**, the mutation
drill **16 of 16 CAUGHT**, the evidence assembled and structurally verified, and
`staged-check` PASS on 10 paths. Preflight then failed at **Gate 9, .NET Tests**:

```
[xUnit.net] AutomationAI.Tests.BackendIntegrationTests.RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping [FAIL]
  Assert.Equal() Failure: Strings differ
  Expected: "cancelled"
  Actual:   "running"
Failed!  - Failed: 1, Passed: 85, Skipped: 0, Total: 86
```

Gates 1–8 passed; Gate 10 never ran.

**The test asserted the lie `DEF-66`'s fix removed.** It submits a dummy job, cancels it,
and asserts the **cancel response** carries `state == "cancelled"`. `0151` decisions 2
and 3 retired exactly that at `P16-I2`: `POST /jobs/{job_id}/cancel` now calls
`JobExecutor.request_cancel` rather than writing `cancelled` onto the row, so a cancelled
**running** job answers `running` with the flag set and turns `cancelled` at its next
checkpoint. Cancellation of a running job is cooperative by design (`0011`).

**It is a race, and it was MEASURED rather than argued.** Reasoning about a race has been
wrong in this repository before, so the claim rests on five consecutive local runs of that
one test, not on an argument from the code:

| | before the fix | after the fix |
|---|---|---|
| runs | 5 | 5 |
| passed | **2** | **5** |
| failed | **3** | **0** |

The race is between the cancel request and the executor's lease. Queued when the cancel
lands, the row reads `cancelled` and the old assertion passed; already leased, it reads
`running` and the old assertion failed.

**Attribution is measured too, and it is not this block.**
`git diff cc5c379 -- backend/app/routes/jobs.py backend/app/executor.py backend/app/jobs.py frontend/`
is **empty** — this block changes not one byte of the code the race lives in — and no
staged path matches any of those (`grep` exit 1, the passing form of an absence check).
`git log -- backend/app/routes/jobs.py` puts the last change at **`070aba1`, which is
`P16-I2`**, the `DEF-66` fix itself.

**It has been latent since then and passed by luck three times**: at `P16-I2`'s close, at
the `P16-I3` gate close, and in CI. At the measured local rate that is a roughly one-in-ten
run of luck, which is worth stating plainly — **a gate that passes at random is not a
gate**, and the standing temptation it creates is to re-run preflight until green, which
is precisely the fabricated-pass shape this repository's evidence rules exist to forbid.
**This session did not re-run it hoping for green**, and that restraint is the reason the
defect was found at all rather than pushed over for a fourth time.

**One honesty caveat, stated rather than smoothed over.** The 3-in-5 rate is a **local**
measurement. CI has gone green twice, so on those runners the race may reliably land the
other way — slower hardware plausibly lets the cancel beat the lease. That is an inference
from two runs, not a measurement, and it is **not** load-bearing for this decision either
way: a test that is correct only on hardware slow enough is still wrong.

---

## Decision 1 — the test is amended, and the product is not touched

**The backend is right and the test is out of date.** `0151` decision 3 decided the
cooperative-cancel behaviour deliberately, wrote its ceiling, and declined
`cancel_requested` on the job model; `0152` decision 4 built the run's Cancel on top of it
and this row's own page code polls rather than believing its request's answer. Changing the
product so an eight-month-old C# assertion becomes true again would invert that — it was
offered at the gate as option D and declined.

So one file in the frozen tree is opened, for one test:

- The cancel **response** is checked only for a legal state — `cancelled`, `running` or
  `queued` — which is all it can honestly promise.
- **The outcome is read where it is actually decided**: the job row, polled to a terminal
  state, asserting `cancelled` there. Ten seconds of polling against a dummy job that runs
  ten 100ms steps with a checkpoint on each, so the margin is a wide one rather than a
  guess at a timing.

**This asserts MORE than the line it replaces, not less**, and that distinction is what
makes it an amendment rather than a weakening — the same test this session applied to the
cancel-control pin at `0153` decision 2. A cancel that did nothing whatever now **times
out and fails**; under the old line it would have passed roughly two runs in five. The
cheap alternative — accept either state on the response — was offered as option B and
declined for exactly that reason: it would have gone green while asserting almost nothing.

---

## Decision 2 — `frontend/**` opens for one file, and the brief says so in numbers

`frontend/**` is frozen in v1.0 (`0018`) and `CLAUDE.md` states plainly that no block
writes to it. This record is the exception and bounds itself:

- `forbidden` **67 → 65**: `frontend/` and `MILESTONE_2_MASTER_OUTLINE.md` come out.
  `staged-check` tests `forbidden` **before** `write_set` and continues on a hit
  (`scripts/tools/brief_check.py:573-582`), so a path in both lists is REFUSED — the same
  correction `0148` made for `P16-I`, `0150` for `P16-H` and `0153` for this row nine
  hours earlier. Three records in three blocks have now had to make it.
- `write_set` **10 → 13**: the C# test file, this record's own file, and the outline that
  carries the defect register.

Those numbers were written into the option the operator answered and are therefore
binding. **The freeze is not lifted**: it is opened for one file named in a record, and it
closes again for `P16-I4`.

---

## Decision 3 — `DEF-68` is registered, and it is `P16-I2`'s

Registered in `MILESTONE_2_MASTER_OUTLINE.md` §1.3 and **closed in the same commit that
registers it**, which is unusual enough to say why: the register is where this repository
records what went wrong, and a defect that was found, attributed, measured and fixed
inside one session is still a defect that shipped for two blocks and passed three gates by
luck. Recording it only as a fixed line in a decision record would leave the register
saying the period was clean.

---

## What this record does not decide

- **Whether `frontend/**` should thaw.** It should not, and nothing here argues it. `0018`
  stands and the tree closes again after this commit.
- **`0151` decision 3, `0011`, or `cancel_requested` on the job envelope.** Untouched. The
  cooperative cancel is the product's behaviour and this record affirms it by declining to
  change it.
- **Whether other frozen C# tests assert retired behaviour.** Nobody has looked. See
  standing obligation 1.
- **`DEF-67`.** Still owned by `P16-M` (`0152` decision 7). Unrelated and untouched.

---

## Standing obligations

1. **Nobody has swept the frozen C# suite for other assertions that a later record
   retired.** `DEF-68` was found by a gate going red, not by looking, and it survived three
   green runs before that. The 86 tests in `AutomationAI.Tests` were written against a
   v1.0 backend that has since had `0138`, `0142`, `0144`, `0145`, `0149`, `0150` and
   `0151` change job, deploy and run behaviour underneath them. **Handed to `P16-M`**,
   whose 4.0.0 full-era review already holds the nineteen confirmed defects and now this
   question with them.
2. **A gate that passes at random is not a gate, and the failure mode is social.** The
   standing temptation when preflight goes red on something that looks unrelated is to run
   it again. Two of the three lucky passes here were exactly that opportunity taken
   honestly by accident. Any session meeting a preflight failure it did not cause should
   **measure the rate before it re-runs** — five runs cost minutes and settle it — and
   record the number either way. Handed forward to every block.
3. **The `forbidden`-beats-`write_set` correction has now been made in four consecutive
   records** (`0148`, `0150`, `0153`, `0154`). It is written in `CLAUDE.md` nowhere and in
   `run-block` nowhere; it lives only in these records and in one memory line. **`P16-M`
   should promote it into `CLAUDE.md`'s *Before any push* section**, where a session
   assembling a staged set will actually meet it.
