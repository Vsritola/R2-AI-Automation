# 0088 — A correction to `0087`: the `/settings` blocker was already found, already measured, and is already on the board

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** nothing was decided. This record **reports a finding against a frozen
  surface** and applies no change to it, which is `run-block` §4's rule for
  `docs/decisions/**` and `docs/verification/evidence/**` and the shape `0071` used
  against `0064`. `0087` and `P13-A`'s evidence file stay exactly as they are.
- **Block:** none. Written by the `P13-A` session immediately after that block closed,
  under `CLAUDE.md`'s rule that a durable fact found mid-block is written into a record
  **in the same session** — a fact left in conversation does not survive the boundary.
  Ticks nothing, closes nothing, writes no evidence file.
- **Model:** Opus 5. **Helper agents:** none.
- **Corrects:** `0087` decision 5's subsection *"A halt condition this block found, that no
  record and no caller table has ever named"*, and section 10 of
  `docs/verification/evidence/v2-p13a-envelope-record.txt`, which carries the same claim
  under the heading *"A FINDING THIS BLOCK MADE THAT NO RECORD HAS EVER NAMED"*.
- **Related:** `0075` D2 (the retirement) and D8 (the frozen-tree parking); `0081` D3
  (which schedules `/settings` persistence at `P13-B`); `PROGRESS.md`'s standing
  obligation *"Retiring `/settings` is blocked by a caller inside the frozen
  `frontend/**` tree"*; `docs/verification/evidence/m2-p9g3-api-edge-honesty.txt`.

## The claim that is wrong

`0087` decision 5 says of
`frontend/AutomationAI.Tests/BackendIntegrationTests.cs:79` — the unauthenticated
`GetAsync("settings")` that asserts `401` — that it is a caller *"that no record and no
caller table has ever named"*, and that the halt condition it creates for `P13-B` is one
this block **found**.

**Both halves are false.** It was found at `P9-G3` on 2026-08-21, measured there by
execution, and it has been a **LIVE standing obligation in `PROGRESS.md` ever since**:

> **Retiring `/settings` is blocked by a caller inside the frozen `frontend/**` tree.**
> Deferred out of `P9-G3` 2026-08-21 at the operator's gate, having been attempted and
> reverted whole. … decision 2's caller table is **incomplete**: it lists five Python
> sites and misses `frontend/AutomationAI.Tests/BackendIntegrationTests.cs:79`, which does
> `GetAsync("settings")` and asserts `Unauthorized` as step 4 of a real-socket,
> real-process round trip — the cross-boundary proof that the bearer token is enforced at
> all. … **Measured, not predicted:** with the route removed, preflight gate 9 (.NET
> Tests) fails 1 of 83 with `Expected: Unauthorized / Actual: NotFound`. The only two
> repairs are editing a **frozen** tree or weakening a gate, and both are forbidden
> outright — so the retirement cannot land while the freeze stands.

`P9-G3` did not merely notice it. It **attempted the retirement, hit the red gate, and
reverted the whole thing**, and its evidence file
(`m2-p9g3-api-edge-honesty.txt`) carries the xUnit failure verbatim. The board's bullet
also records the disposition: this belongs with the frontend-freeze question that `0075`
decision 8 parks alongside gaps 8 and 18, *"an operator decision and not a scoping one"*,
and the fix once unfrozen is one line — re-point the probe at another protected route.

**How the error happened, since that is the part worth keeping.** The session grepped the
source tree, found a caller no *caller table* in front of it named, and inferred novelty
from that. It did not grep `PROGRESS.md` or `docs/verification/evidence/**` before writing
*"no record has ever named"*. A claim about **what the record set contains** is checkable
against the record set, and asserting it from the absence of a mention in the two or three
documents already open is not the same check. The same session had, four sections earlier
in the same evidence file, insisted that *"did not fire"* and *"was not looked at"* are
different facts.

## What `P13-A` did add, stated without the overclaim

Three things, and each survives the correction:

1. **Why every sweep keeps missing it.** The board's bullet says the table *"misses"* the
   caller; it does not say why it is hard to find. Two reasons compound: the call is
   `GetAsync("settings")` against a base address and so contains **no slash at all**, and
   `git grep` cannot be used to look for the slashed form either, because MSYS rewrites
   the pattern before `git.exe` sees it — **including when the slash is preceded by a
   quote**, which `CLAUDE.md`'s Platform facts entry does not currently record.
   `python -c "import sys; print(sys.argv[1:])" '"/verify'` prints
   `['"C:/Program Files/Git/verify']`.
2. **The 401-versus-404 mechanism, re-derived live.** Authentication is a
   router-inclusion dependency, not middleware, so a request matching no route is answered
   before any dependency runs: unauthenticated `GET /settings` answers `401` today, and an
   unmatched path answers `404 {"detail":"Not Found"}`. That is why the assertion flips
   rather than merely failing to find a route.
3. **That the blocker is carried by no document in `P13-B`'s path.** `0075` decision 2,
   `0081` decision 3, `P13-A`'s brief (whose `F6` caller table is the eleven-file
   correction) and `P13-B`'s brief all schedule or authorise the retirement, and **not one
   of them names the frozen-tree blocker.** It lives only in `PROGRESS.md`'s standing
   obligations, which is a list a session reads at the board level and not when executing
   a brief.

## The consequence, which is larger than the correction

**`P13-B`'s retirement half is blocked by an obligation the operator already deferred
once**, not by a newly discovered risk. `P13-B`'s `E1` requires the stub gone
*"everywhere at once"*, and `PROGRESS.md` records that this cannot happen while
`frontend/**` is frozen. `0087` decision 5 upheld the retirement on its merits and that
reasoning is untouched — what is corrected is the status of the obstacle in front of it.

`P13-B` therefore halts at its gate on the retirement half, and the operator answers the
same question `0075` decision 8 parked: unfreeze `frontend/**` for a one-line re-point, or
leave the stub in place and take only the new provider-configuration surface and the
`DEF-56` fix. **The rest of `P13-B` is unaffected** and does not wait on the answer.

Nothing in `PROGRESS.md`'s standing obligation needs changing; it was right the whole
time. `P13-B`'s brief is amended to carry it, which is the one place it was missing.
