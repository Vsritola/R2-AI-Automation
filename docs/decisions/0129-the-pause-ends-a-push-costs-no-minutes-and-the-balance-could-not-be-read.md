# 0129 — The pause ends: a push costs no minutes, and the balance could not be read

- **Status:** accepted
- **Date:** 2026-08-30
- **Block:** none — a resume session in `0050`'s shape. Authors this record, deletes
  `docs/verification/GITHUB_PAUSED.md`, trues `PROGRESS.md`'s stale push header, opens
  one ledger entry, pushes, and watches exactly one run. **Ticks nothing and closes
  nothing** — there is no block here to close.
- **Model:** Opus 5 — `0080` decision 5's default. Push and CI state is `L4` infra, not
  a safety-critical surface; nothing in §16's list is touched.
- **Decided by:** the operator, 2026-08-30, verbatim and unprompted: *"Well maybe it
  reset try to run the git hub so it's not all local only."* This is the authority
  `0095` decision 7 reserves to them and to nobody else, and it arrived as a direction
  rather than as an answer to a gate — recorded that way rather than dressed up as one.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools unless the operator asks. Ultracode
  was ON and does not override (`0107`'s precedent). **Not a decline; the run does not
  advance**, and stands at fifty-seven, anchored on `0097`.
- **Supersedes:** **`0095`**, whose pause this ends — the switch position moves and the
  machinery is again untouched, exactly as `0095` itself did to `0050` and `0050` did to
  `0019`. `0095`'s *reasoning* is not disputed and its decisions 2–6 remain the record
  of what local-only meant while it held. Blocks closed under it stay closed
  (`0095` decision 3's rule, re-adopted).
- **Related:** `0050` (the previous resume; this record reuses its mechanism verbatim),
  `0019` (the machinery both pauses reuse), `0095` (the pause this ends), `0056`
  (installer publication — untouched, and this record must not be read as
  pre-answering it), `0050` decision 5 (the tag push starts no workflow and owes no
  watch — load-bearing here, since two tags travel with this push), `0128` (the 4.0.0
  gate, whose commit is at the tip of what this pushes).

---

## Context — measured this session, not carried forward

**The balance could not be read, and this record says so rather than claiming a reset.**
Both billing endpoints refuse the token:

```
gh api /users/Vsritola/settings/billing/actions
  -> 404 Not Found
  -> gh: This API operation needs the "user" scope.
```

The same for `/settings/billing/shared-storage`. The authenticated token
(`Vsritola`, keyring) carries `gist`, `read:org`, `repo`, `workflow` — **no `user`
scope**. Refreshing it is a credential action and was **not taken**: nothing in this
session's authority extends to changing the operator's auth scopes, and the resume does
not require it.

**No billing-failed run exists to read as evidence either.** The eight most recent runs
are all `completed / success`; the newest is `32800113111`, 2026-08-25T02:06:17Z, 5m11s
— the very run `0095`'s context describes as having passed before the operator's message
arrived. **The pause was called on the operator's own knowledge of their account, not on
an observed failure**, so the run history cannot confirm or deny a reset. That is a
limitation of the evidence, stated, not a gap to be filled with an assumption.

**What is known, and it is enough:**

| Fact | Measured |
|---|---|
| Repository | `Vsritola/R2-AI`, **PRIVATE**. `pushedAt` 2026-08-25T02:06:15Z — nothing has reached it since |
| Unpushed | **198 commits**, `origin/main` at `287dae2`, local `HEAD` at `53c3ba2` |
| Tags | `v2.0.0` (`d235f827`) and `v3.0.0` (`46483a47`) — both **annotated** (`git cat-file -t` = `tag`), both ancestors of `HEAD`, **neither on `origin/main`** |
| Preflight | **All ten gates passed**, 1774 pytest tests, 26/26 close-tooling tests, exit 0 |
| Ledger | **Zero live `### OPEN` entries** — anchored `^### +OPEN`, exit 1 |
| Range contents | 418 files; a sensitive-name sweep (`.env`, `secret`, `credential`, `.pem`, `.key`, `.pfx`, `token`, `.db`, `-wal`, `-shm`, `password`) returned **zero matches, exit 1**, cross-checked with a second pattern |
| Workflows | One — `ci.yml`, `on: push: branches: [main, dev]` |

**The push will trigger the full pipeline, not the cheap leg.** `detect-changes` reads
`github.event.before` under `fetch-depth: 2`; across a 198-commit span that base is not
in the shallow clone, so `git cat-file -e` fails and the job takes its documented
**fail-open** branch to `frontend=true`. The `installer/` paths in the range would set
it anyway. This is the maximum-cost shape of a single run — and it is **one** run:
198 commits pushed together produce one workflow run, not 198.

---

## Decision 1 — the pause ends; `GITHUB_PAUSED.md` is deleted

`0095` decision 7 reserves the resume to the operator and names two forms: delete the
file, or edit it to `Mode: RESUMED` with a date. **Deleted**, which is `0050`'s form and
the one `close-block.ps1`'s gate 0 reads as plain PUSH mode. Nothing in the tooling is
modified to make this work — the second resume costs one file, exactly as the second
pause cost one file. That symmetry is the point of having built the switch.

RC-1 to RC-4 return to force in full. `close-block.ps1` closes through its PUSH path
again: preflight, ledger entry before the push, push, one blocking watch, evidence, tick.

## Decision 2 — proceeding under an **unconfirmed** balance is deliberate, and safe because the two costs are separable

This is the decision that lets an honest record exist at all. **A `git push` consumes
zero GitHub Actions minutes.** Minutes are consumed by *workflow runs*. The operator's
stated goal — *"so it's not all local only"* — is a **backup** goal, and it is achieved
by the push whether or not the balance reset.

So the unreadable balance does not block the thing that was asked for. It only leaves
the CI verdict uncertain, and decision 3 says what happens then.

**SUPERSEDED IN PART by the Verdict section at the foot of this record** — written the
same session, after the push. The paragraph below was true when written and is kept
verbatim; the run that followed answered it. **Read both, in order.**

**What this record does not claim:** that the minutes reset. The free-tier cycle rolls
on the account's billing date and `P5-B`'s row independently dates the sibling storage
quota's reset at *"~2026-09-01"*; today is 2026-08-30, so a reset **may still be two
days out**. A later session must not read this record as evidence that the balance was
restored on this date. It is evidence that **a push was made while the balance was
unknown, on the operator's direction, because the push does not depend on it.**

## Decision 3 — if the run cannot start, that is **recorded, not fabricated**

RC-2 requires exactly one blocking `gh run watch <id> --exit-status` per push, in the
same session. If the balance is exhausted the run will not start, and **there is no run
to watch**. That state is written into the ledger entry as what it is — no run started,
cause billing — on the standing precedent that an unavailable verdict is a real outcome
and a fabricated pass is the one unacceptable outcome (`CLAUDE.md`'s evidence-integrity
rule; `P12-B push 1`'s *verdict unavailable* entry is the shape).

**A failure to start is not a red CI run**, and no session may transcribe it as one.
Equally, a green run here supersedes nothing retroactively: blocks closed under `0095`
were closed on local proof and stay closed (`0095` decision 3).

## Decision 4 — `PROGRESS.md`'s push header is trued in the same change

The board's header block currently opens *"**GitHub pushes RESUMED 2026-08-17** —
decision `0050` ended local-only mode… `GITHUB_PAUSED.md` is deleted"*. **That has been
false since 2026-08-24**, when `0095` restored the file and re-paused. It is the board's
own statement about the exact surface this record changes, and leaving it would let the
next reader take a stale sentence as current — the failure this repository has recorded
against itself repeatedly (the `SessionStart` bullet carried false through four
handoffs; the `Edit`-tool line-ending claim, wrong for seven days).

It is rewritten to carry the whole chain — `0019` → `0050` → `0095` → this record —
rather than the newest link alone, so the next pause has somewhere true to attach.

## Decision 5 — two stale-prose findings are named here and given no row

Found while deriving this record's facts; both are out of its scope and neither is
guessed at:

- **`CLAUDE.md`'s board-check bullet and `PENDING_CI_RECORDS.md`'s 2026-08-12
  suspension text both describe `W5-D2 push 1` as the entry "currently OPEN".** It is
  not: the ledger carries it at line 133 as `### CLEARED (superseded) — W5-D2 push 1`,
  cleared at `P5-A`. An anchored `^### +OPEN` sweep of the whole ledger returns **zero
  live entries, exit 1**. The claim is stale, not wrong-at-the-time.
- **`PROGRESS.md`'s standing-obligation bullets for the `v2.0.0` and `v3.0.0` tag
  pushes** are discharged by this push and want their discharge lines written where the
  obligations live. Left to the session that reads the verdict, so the discharge is
  recorded against a known outcome rather than a hoped-for one.

Both join the candidates population. Neither takes a row here: this session was
directed to resume pushes, and widening it into a documentation sweep is the scope
creep `CLAUDE.md` forbids.

---

## Consequences

- 198 commits reach `origin/main`, and the **`v2.0.0` and `v3.0.0` annotated tags travel
  with them** under `--follow-tags`, discharging both standing tag-push obligations in
  one command — exactly as `ROADMAP.md` predicted they would be.
- `0050` decision 5 holds and is why the tags are safe to send: **the tag push starts no
  workflow and owes no watch.** Only the branch push does, and it owes exactly one.
- The entire v3.0.0 era stops existing on one machine only. `scripts/local-backup.ps1`
  remains available and is no longer the sole offsite copy.
- Phase 16 executes under PUSH mode from `P16-A` onward, so each of its fourteen rows
  closes through `close-block.ps1`'s full path and owes a CI verdict.
- The session ends `ahead 1` with a clean tree if a verdict lands — RC-4's designed
  terminal state, not a defect.

## Not decided here

- **Whether the Actions balance actually reset.** Unreadable without a scope this
  session declined to request. Decision 2 states the limitation.
- **Installer publication and any release tag trigger.** `P5-B` stays `cut`; `0056` and
  `0050` decision 5 stand verbatim. A `v4.0.0` tag at `P16-L` is not pre-authorised by
  this record.
- **Whether pushes stay on.** This record moves the switch once. A third pause takes its
  own record and the same one-file mechanism.
- **Any retroactive re-verification of blocks closed under `0095`.** They are closed
  (`0095` decision 3, re-adopted).

---

## Verdict — recorded after the push, per RC-4

**Written into this record after the push it authorised, in the same session, as a
local and unpushed commit.** RC-4 forbids a CI verdict being committed by the push that
produced it, so the commit carrying this section is deliberately not pushed and the
session ends `ahead 1` with a clean tree.

- **Push:** `287dae2..8de4439`, **199 commits**, plus the annotated `v2.0.0` and
  `v3.0.0` tags via `--follow-tags`. All confirmed on the remote by `git ls-remote`,
  derived rather than assumed: `v2.0.0^{}` → `d235f827`, `v3.0.0^{}` → `46483a47`,
  `refs/heads/main` → `8de4439e3b0b…`.
- **CI:** run **`33334669296`**, conclusion **`success`**, **5 of 5 jobs green** —
  detect-changes, backend on `ubuntu-latest`, backend on `windows-latest`, frontend C#,
  and the installer + SHA-256 manifest. headSha matches the pushed tip. 20:48:27Z →
  20:54:23Z, 5m56s. RC-2 satisfied exactly once.
- **Decision 2's open question is answered — against this record's own caution.**
  Decision 2 warned that this record must not be read as evidence the balance was
  restored. **That warning is now superseded by measurement**, and the correction lives
  here rather than in a later reader's head. The run executed on both `ubuntu-latest`
  and `windows-latest` — the latter billed at 2x — and ran to completion. An exhausted
  balance cannot do that. **The Actions-minutes balance had reset.**
- **What this does not retroactively change.** The balance was genuinely *unreadable at
  push time*, and decision 2's reasoning — that a push costs zero minutes and therefore
  did not depend on the answer — is not improved by having received a favourable one. It
  was correct on its own terms and would have been equally correct had the run been
  rejected. A later session facing an unreadable balance should reuse the reasoning, not
  this outcome.
- **Standing obligations discharged by this push:** the `v2.0.0` and `v3.0.0` tag pushes,
  both opened against `PROGRESS.md` and both closed there in the same commit as this
  section, with their original text kept beneath the discharge.
- **Full detail**, including the `DEF-55` check on how the watch's exit status was read:
  `docs/verification/PENDING_CI_RECORDS.md`, entry
  `### CLEARED (green) — 0129 resume push 1`. The ledger now carries **zero** live
  `### OPEN` entries.
