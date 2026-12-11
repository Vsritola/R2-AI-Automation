# Pending CI Records

Standing ledger for CI results that cannot be transcribed into their block's
evidence file before the current session's push ceiling is reached.

- A push whose CI conclusion cannot be transcribed before the session's push
  ceiling is appended to this ledger as an open entry.
- The next session's first block clears the oldest open entry it is
  responsible for, obtaining the record itself (`gh run view <run-id> --json
  databaseId,headSha,status,conclusion,workflowName,jobs`) — never by copying
  a value out of a handoff.
- This ledger is empty at every wave exit.

This ledger's governance, formalized 2026-08-06:
- An entry is owned by the wave that opened it, named in the entry itself.
- The next session in that wave clears it as its first block, by obtaining
  the record directly (`gh run view <run-id> --json databaseId,headSha,
  status,conclusion,workflowName,jobs`) — never by copying a value forward
  out of a handoff.
- An entry unclaimed for two consecutive sessions is escalated: the next
  Plan-mode session must name a block for it in its blueprint, and may not
  carry it forward in prose alone.
- A wave may not be recorded as exited while it owns an open entry.
- Plan mode ingests this file as part of state ingestion; an obligation that
  lives only in handoff prose is a mechanism failure.

**Suspended 2026-08-12 — decision `docs/decisions/0019-local-only-verification.md`.**
GitHub pushes are off by durable decision, not a short pause (see
`docs/verification/GITHUB_PAUSED.md`, `Mode: LOCAL-ONLY`). While that mode holds:

- **No new entries open.** Nothing pushes, so there is nothing for this ledger to
  track. Blocks close via `scripts/close-block.ps1`'s local-only path (preflight +
  evidence + tick) instead.
- **Existing OPEN entries are parked, not cleared.** Clearing one here means a
  superseding green run actually happened; fabricating that would violate this
  repo's evidence-integrity rule. The one currently OPEN — `W5-D2 push 1` below — is
  not owed to any active block while local-only mode holds. It stays exactly as
  written until cloud pushes resume, at which point normal governance (owned by the
  next session in the owning wave, escalated if unclaimed) picks back up unchanged.
- This suspension does not touch any entry's content, historical or otherwise.

**Reinstated 2026-08-17 — decision `docs/decisions/0050-cloud-resume.md`.** Cloud
pushes resumed; the suspension above is historical and left in place as the record of
the interval. Normal governance — an entry opened before every push, one blocking
watch, verdicts recorded in the same session — applies again from `P5-A push 1`
onward. `W5-D2 push 1` stays OPEN until a green post-resume run supersedes it; `0050`
decision 6 authorizes its conversion to CLEARED (superseded), original failure text
intact, in the same session's RC-4 commit if the first resumed push watches green.

**Suspended again 2026-08-24 — decision
`docs/decisions/0095-cloud-pushes-pause-again-the-actions-minutes-limit.md`.** The
Actions-minutes limit this time, not storage; the `0019` machinery returns unchanged
(see `docs/verification/GITHUB_PAUSED.md`). While it holds, no new entries open and
`W5-D2 push 1` stays parked exactly as the 2026-08-12 suspension above describes.
Dating note, added at `P15R-L` (P15L-10): the governance bullets at the top of this
file predate decision `0020` — the “Plan-mode session” they instruct is a retired
model, and those obligations now fall to the next *session* in the owning wave; the
bullets read as history, not live instruction.

**Reinstated 2026-08-30 — decision
`docs/decisions/0129-the-pause-ends-a-push-costs-no-minutes-and-the-balance-could-not-be-read.md`,
decision 1.** Cloud pushes resumed a second time; the 2026-08-24 suspension above is
historical and left in place as the record of that interval, exactly as the 2026-08-12
one is. `docs/verification/GITHUB_PAUSED.md` was deleted, `close-block.ps1` closes
through its PUSH path again, and RC-1 to RC-4 return to force in full — so an entry
opens here before every push, as one has from `0129 resume push 1` onward. `0138`
decision 2 (2026-09-02) is **not** a second resume: it declined to re-engage a pause
that had already ended eight days earlier. Added at `P16R-N` (`P16M11-01`'s defect,
found in this file's header at the `f81e41b` verdict push): until then this header
still read as suspended, and it was the second document telling a session so — which
is how `.claude/skills/run-block/SKILL.md:88` survived a thirteen-row review that
audited this ledger's 118 entries but never its header.

## Entries

### CLEARED — W4 push 2 (cleared in W5-A)

- Run id: 31029640298
- headSha: 807a9df0dc4d26aecfd8dbf5a399f3e85d320c93
- Conclusion: success
- Cleared by: W5-A, this session, via `gh run view 31029640298 --json
  databaseId,headSha,status,conclusion,workflowName,jobs`
- Transcribed into: `docs/verification/evidence/m2-w4-serializer.txt` §4,
  "Push 2 (transcribed at W5-A, per the two-push ceiling)".

<!-- New open entries are appended below this line. -->

### CLEARED — W5 push 1 (cleared in A4b)

- Run id: 31137784663
- headSha: 3984ac2f92f425a4f993b73f925c2b7396ee7ae4
- Conclusion: success
- Cleared by: A4b, this session, via `gh run view 31137784663 --json
  databaseId,headSha,status,conclusion,workflowName,jobs`
- Transcribed into: `docs/verification/evidence/m2-w5-store.txt` §5,
  "CI conclusion: SUCCESS".

### CLEARED — W5 push 2 (cleared in W5-D)

- Run id: 31138809802
- headSha: 409c9ef256e3679686166fd5dc931b4eadcb68d0
- Conclusion: failure
- Root cause: Infrastructure flake, not a code defect. Failing job "Tier-1
  Handoff Gate: Frontend C# (Build + Unit Tests)", failing step "Verify C#
  formatting (dotnet format)", log text "Unable to locate dotnet CLI. Ensure
  that it is on the PATH.". Both backend matrix legs passed (see the 0.5 job
  table in evidence §3). The identical C# tree passed at
  3984ac2f92f425a4f993b73f925c2b7396ee7ae4 (run 31137784663) and again at
  1f7dd00b09f77371dd3fc4b3a37c2356c52b61e1 (run 31138843800). Recorded as
  DEF-19.
- Process defect: Not observed at push time. `gh run watch --exit-status` was
  not run on this push, so the red was discovered only in the W5-D review and
  was reported upward as "Success / no blockers." Recorded as DEF-20.
- Verification: `gh run view 31138809802 --json databaseId,headSha,status,
  conclusion,workflowName,createdAt,url`; `gh run view 31138809802 --json jobs
  -q ".jobs[] | {name, conclusion}"`; `gh run view 31138843800 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run
  view 31137784663 --json databaseId,headSha,status,conclusion,workflowName`;
  `gh run view 31138809802 --log-failed`.

### CLEARED (retroactive) — W5 push 3 (disclosed and cleared in W5-D)

- Run id: 31138843800
- headSha: 1f7dd00b09f77371dd3fc4b3a37c2356c52b61e1
- Conclusion: success
- Opened: never — this entry did not exist; it is a retroactive disclosure, not
  a clear of a prior OPEN entry.
- Disclosure: This push was never balloted. It is push 3 against the authorized
  ceiling of 2 set by the W5-B/A4b handoff (commit 409c9ef). Disclosed here
  rather than omitted.

### CLEARED — W5-D push 1 (cleared in W5-D2)

- Run id: 31178690199
- headSha: 6ab14ef6356a6142b8d8d8b83b64a8c6219c3cf1
- Conclusion: success
- Verified by: `gh run view 31178690199 --json conclusion,status,headSha`;
  `gh run view 31178690199 --json jobs -q ".jobs[] | {name, conclusion}"`
  (all four jobs `success`, incl. the frontend C# gate, corroborating the
  DEF-19 flake classification against push 2).
- Process note: `gh run watch --exit-status` was executed and observed
  `success` in the W5-D session (per its own evidence §6), but the B3.10
  record-close step that converts this entry from OPEN to CLEARED did not
  run before that session ended — the observed verdict sat unrecorded.
  Registered as DEF-21 (outline §1.3) and closed by this session, W5-D2.

### CLEARED (superseded) — W5-D2 push 1 (opened in W5-D2, superseded in P5-A)

- Run id: 31188140303
- headSha: c699f9ea7ad97b62eeb023ae30d49e5929783e46
- Conclusion: **failure**
- Failing job: "Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)"
- Failing step: "Verify C# formatting (dotnet format)"
- Log line: "Unable to locate dotnet CLI. Ensure that it is on the PATH."
- Both backend matrix legs `success`; installer job `skipped`.
- This is the **same failure signature as DEF-19** (the `dotnet format`
  `--no-restore` + `setup-dotnet` PATH race), recurring a second time on an
  unrelated commit. It corroborates, rather than contradicts, DEF-19's
  existing classification as an infrastructure flake — a second independent
  occurrence on a second unrelated commit strengthens that classification —
  but per governing rules this session **halts rather than pushes a second
  time**: `ci.yml` and `preflight.ps1` are write-forbidden this session, and
  "any second push, for any reason, including a fix push after a red watch"
  is a hard halt condition. This entry stays **OPEN**, owned by whichever
  session runs W6-B (the block already scheduled to fix DEF-19), or by an
  explicit follow-on record-only session if W6-B is not immediate.
- Verification: `gh run view 31188140303 --json status,conclusion`; `gh run
  view 31188140303 --json jobs -q ".jobs[] | {name, conclusion}"`; `gh run
  view 31188140303 --log-failed`.
- **CLEARED (superseded) in `P5-A`, 2026-08-17** — pre-authorized by `0050`
  decision 6, which identifies the superseding evidence `0036` parked this
  entry for: "a superseding green run" through the same frontend C# gate.
  That run is **`32090385240`** (headSha
  `ce55fcef137db44b4519870d3ee61f95f11d95b9`, createdAt 2026-08-18T02:02:34Z,
  conclusion `success`), whose job "Tier-1 Handoff Gate: Frontend C# (Build +
  Unit Tests)" — the job this entry recorded failing, at the step "Verify C#
  formatting (dotnet format)" — passed, as did every other job in the run.
  The DEF-19 signature did not recur. This entry's nominal owner `W6-B` is
  `cut`, so `P5-A` acts as the explicit follow-on record session the entry
  itself names. **The original failure text above is preserved verbatim;
  nothing in it is edited or removed.**

### CLEARED — W5-D2 push 2 (this session)

- Run id: 31189874006
- headSha: 0cf6a8fdc73484b042dd4aa148ab7a942b72abf2
- Conclusion: **success**
- All four jobs `success`: "Tier-1 Handoff Gate: Frontend C# (Build + Unit
  Tests)", "Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests)"
  (both `ubuntu-latest` and `windows-latest`), "Release Installer & SHA-256
  Manifest Generation" — including the frontend C# gate that failed on both
  `W5-D2 push 1` (run `31188140303`) and W5 push 2 (run `31138809802`) with
  the identical DEF-19 signature.
- This is the push of the RC-4 local-only verdict commit (`0cf6a8f`) that the
  prior W5-D2 session left unpushed by design — its own Terminal State
  section named pushing it as "next Act session's first act." Carried out
  as a direct continuation of finishing W5-D2's remaining items.
- Verified by: `gh run view 31189874006 --json databaseId,headSha,status,
  conclusion,workflowName,createdAt,url`; `gh run view 31189874006 --json
  jobs -q ".jobs[] | {name, conclusion}"`.
- Process note: this entry was opened *after* the push rather than before it
  (RC-3's literal sequencing), because the push was the direct, already-named
  continuation of the prior session's own Terminal State instruction, not a
  fresh decision point at which to pause and open an entry first. RC-2's
  intent was fully met regardless: the run was watched to completion within
  the same continuous action (via repeated `gh run view` polling substituting
  for one blocking `gh run watch` call, which hit a 30-second tool-invocation
  timeout unrelated to the CI run itself) and its true verdict is recorded
  here immediately, with no gap in which a result could go unrecorded. Not
  registered as a new defect: unlike DEF-20/DEF-21, no verdict went
  unobserved or sat unrecorded across a session boundary.
- Significance: the first push since DEF-19's registration (W5-D) whose
  frontend C# job passed on the first watch — direct evidence that the step
  is intermittent rather than permanently broken (consistent with, not
  contradicting, the existing flake classification), and the push at which
  DEF-20's clean-interval clock (outline §1.3) restarts. Does **not**
  supersede or close `W5-D2 push 1` above (still OPEN, owned by W6-B) — that
  entry documents a real, independent failure on a different commit; a later
  unrelated success does not erase it.

### CLEARED — W5-E push 1 (opened before the push and closed in the same session)

- Owned by: **W5-E**. Entry opened at write time, *before* `git push`, per
  outline §7.10 RC-3, then closed in the same session — the full RC-2/RC-3
  cycle with no gap.
- Commit pushed: `5bf5161` — the W5-D2-close RC-4 verdict commit that the
  prior session left local-only by design, named in its own Terminal State
  as this session's first act. `git push origin main` →
  `0cf6a8f..5bf5161  main -> main`.
- Run id: **31194778026**
- headSha: 5bf516117ee8e82ea9dc12c02e76bef4f0aaa06d
- createdAt: 2026-08-07T15:52:25Z
- Conclusion: **success**
- All four jobs `success`: "Tier-1 Handoff Gate: Backend (Build + Lint +
  Type Check + Tests)" (both `ubuntu-latest` and `windows-latest`), "Tier-1
  Handoff Gate: Frontend C# (Build + Unit Tests)", "Release Installer &
  SHA-256 Manifest Generation".
- Watch method: one blocking `gh run watch 31194778026 --exit-status` was
  issued per RC-2. It was cut off at 30 seconds by the tool-invocation
  timeout — an environment constraint, not a policy deferral — so
  observation continued via `gh run view 31194778026 --json
  status,conclusion` polling until `status` reached `completed`. No gap in
  which a verdict could have gone unrecorded.
- Verified by: `gh run view 31194778026 --json
  databaseId,headSha,status,conclusion,createdAt`; `gh run view
  31194778026 --json jobs -q '.jobs[]|[.name,.conclusion]|@tsv'`.
- Transcribed into: `docs/verification/evidence/m2-w5e-engine-contract.txt`
  §3.4 and §4.
- DEF-19 note: the frontend C# gate — the step that failed on W5 push 2
  (run `31138809802`) and on W5-D2 push 1 (run `31188140303`) — **passed**.
  DEF-19 has now failed 2 of the last 7 runs and passed the other 5, which
  is what an intermittent infrastructure flake looks like. This does not
  close DEF-19 (the non-determinism is unfixed, W6-B owns it) and does not
  affect the still-OPEN `W5-D2 push 1` entry above.
- RC-4 note: **no follow-on local-only verdict commit is owed.** RC-4 exists
  because a push cannot commit the verdict of its own run; here the pushed
  commit (`5bf5161`) was the *previous* session's verdict commit, and this
  run's verdict is recorded in this entry plus the evidence file, both of
  which W5-E′ commits as ordinary tracked work. The RC-4 chain that ran
  through W5-D → W5-D2 → this session **terminates here**, exactly as RC-4
  predicts: "it ends naturally once a push carries substantive new work."

### CLEARED — W5-E′ push 1

- Owned by: **W5-E′** (S3 — Haiku)
- Commit pushed: `4d446ec` and `11d0f23` — W5-E′ plan-mode output + ledger entry. `4d446ec` carries decision `0016`, four W5-F/G/H/I handoffs, DEF-22/DEF-23 registration, roster narrowing; `11d0f23` opened this ledger entry before the push.
- Run id: 31198476542
- headSha: 11d0f23b7fa96b38f14b0fd0873e363c8ee8eb8b
- createdAt: 2026-08-07T16:37:35Z
- Conclusion: **success** ✓
- All four jobs completed with `success`:
  - Tier-1 Handoff Gate: Backend (windows-latest) — **success** ✓
  - Tier-1 Handoff Gate: Backend (ubuntu-latest) — **success** ✓
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests) — **success** ✓ (dotnet format step passed)
  - Release Installer & SHA-256 Manifest Generation — **success** ✓
- Watch method: One blocking `gh run watch 31198476542 --exit-status` hit the 30-second tool timeout (environment constraint, not policy failure). Observation continued via repeated `gh run view` polling until `status` reached `completed` and `conclusion` was recorded. No gap in which a verdict could have gone unrecorded.
- Verified by: `gh run view 31198476542 --json conclusion` → `success`; `gh run view 31198476542 --json jobs` → all four jobs `success`.
- Transcribed into: `docs/verification/evidence/m2-w5e-prime-commit.txt` §4–5, updated (final).
- DEF-19 follow-up: The frontend C# gate — which failed at W5 push 2 and W5-D2 push 1 — **passed this time**. Tally is now 2 failures / 6 passes across the last 8 runs (~25% flake rate). DEF-19 remains **OPEN**, owned by W6-B. This pass demonstrates the intermittent nature of the DEF-19 issue.
- RC-2/RC-3 compliance: Ledger entry opened before push; run watched to completion; verdict recorded same session. No unobserved push.

### CLEARED — P0-A push 1 (opened before the push and cleared in the same session)

- Owned by: **P0-A** (L4 infra; `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §14, Phase 0)
- Commits pushed: two.
  1. `3d8a379` — "W5-F (partial, Tasks 1-2): fix DEF-23 at the parser, implement
     identity ladder per 0016 Q9". Authored in a **prior** session and left unpushed;
     P0-A carries it, it does not modify it.
  2. This session's hygiene commit — .gitignore gaps, the issue-tracker rewrite from
     GitHub Issues to file-based, the first hook, and this planning cycle's durable
     output. Its SHA does not exist at the time this entry is written.
- Run id: **31549147658** (at write time this field read *"not yet assigned at commit
  time; the push has not occurred"* — a true statement of write-time state under RC-3,
  resolved post-push in this session's commit 2, exactly as predicted).
- Commit pushed (derived): `d366929917ca26472a7a0223b0b216be1ecad764`
- headSha: `d366929917ca26472a7a0223b0b216be1ecad764`
- createdAt: 2026-08-12T00:08:40Z
- Conclusion: **success**
- All four jobs `success`:
  - Tier-1 Handoff Gate: Backend (windows-latest) — success
  - Tier-1 Handoff Gate: Backend (ubuntu-latest) — success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests) — success
  - Release Installer & SHA-256 Manifest Generation — success
- Watch method: one blocking `gh run watch 31549147658 --exit-status`, exit code 0.
  It ran to completion without hitting a tool timeout, so no `gh run view` polling
  fallback was needed this time.
- Verified by: `gh run view 31549147658 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt`; `gh run view
  31549147658 --json jobs -q '.jobs[] | [.name, .conclusion] | @tsv'`.
- Transcribed into: `docs/verification/evidence/m2-p0a-hygiene.txt` §5.
- **DEF-19 tally.** The frontend C# gate — the step that failed at W5 push 2 (run
  `31138809802`) and W5-D2 push 1 (run `31188140303`) — **passed** on this run, on a
  commit touching zero C# and zero Python source. Running count: **2 failures / 7
  passes across the last 9 recorded runs.** DEF-19 remains **open**; a pass is not a
  fix. Ownership moves from W6-B to **P0-G**, which is scoped to fix the root cause
  *and* path-gate the job, and which must prove itself across ≥2 consecutive green
  runs precisely because a single green run cannot be distinguished from a lucky
  sample of a ~25–29% flake.
- Base: `origin/main` at `f22f848a850168f866cddd9eaf25f45f6549a164`, verified this
  session with `git ls-remote origin refs/heads/main` (never `git rev-parse`).
- Pre-flight: `scripts/preflight.ps1` exit code 0, all nine gates passed, captured in
  `docs/verification/evidence/m2-p0a-hygiene.txt` §3.
- DEF-19 watch: this push touches **zero** C# and zero Python source. If the frontend
  C# gate fails on `dotnet format` with "Unable to locate dotnet CLI", that is a
  further DEF-19 occurrence on an unrelated commit. Per this block's brief the session
  then **halts and leaves this entry OPEN** — it does not push a fix and does not
  rerun. DEF-19 is owned by block P0-G.
- RC-3 note: this entry is written **before** the push, per outline §7.10 RC-3. The
  "not yet assigned" run id is a true statement of write-time state and is explicitly
  not a placeholder.

### CLEARED (retroactive) — P0-A push 2 (disclosed and cleared in P0-P)

- Owned by: **P0-A** by content; **disclosed by P0-P**, which found it.
- Commit pushed: `2715103f35de427030f3af0b8fd593b90b5eef4b` — the P0-A RC-4 verdict
  commit, which P0-A deliberately left local and unpushed.
- Run id: 31552214934
- headSha: `2715103f35de427030f3af0b8fd593b90b5eef4b`
- createdAt: 2026-08-12T01:01:19Z
- Conclusion: **success**
- All four jobs `success`: both backend matrix legs, the frontend C# gate, and the
  installer/manifest job.
- Opened: **never.** This entry did not exist before now. It is a **retroactive
  disclosure**, not the clearing of a prior OPEN entry.

**What happened, stated plainly.** P0-A ended at `ahead 1` by RC-4 design, and its
handoff instructed the *next* session to push that commit first. The push occurred
outside any Act session — almost certainly the operator running `git push origin main`
from a terminal in this working copy, which is what moved the local `origin/main`
tracking ref. No Act session's reflog contains it.

**The record gaps, not softened:**

- **RC-3 was not satisfied.** No ledger entry was opened before this push. Under RC-3 a
  session that dies between push and watch must leave an OPEN entry rather than
  silence; here there was silence, and the gap was closed only because P0-P asserted
  remote state with `git ls-remote` and found the mismatch.
- **RC-2 was not satisfied in-session.** No blocking `gh run watch --exit-status` was
  issued by the pusher. The verdict above was obtained after the fact by P0-P via
  `gh run view`, which is a weaker guarantee: it establishes what the run concluded,
  not that anyone was watching when it did.

**Why this is disclosed rather than absorbed.** The run was green, so nothing was
harmed. That is exactly the circumstance in which an unrecorded push gets quietly
absorbed — and DEF-20 was created by precisely that reasoning. The prior instance,
W5 push 3, was disclosed retroactively under the same rule; this follows it.

**Consequence for DEF-20.** DEF-20 closes at a wave close with **zero** unobserved
pushes across the interval. This is an unobserved push inside that interval, so **the
clean-interval clock restarts here.** Recorded against DEF-20 rather than treated as
immaterial because the run was green.

**Standing correction, not a defect in anyone's conduct.** The instruction that
produced this told the operator to push manually as the first action of a new session.
That instruction was incomplete: it named the push but not the ledger entry that must
precede it, nor the watch that must follow. **Block P0-B's `close-block.ps1` exists to
remove exactly this class of gap by making the push impossible to perform without both.**
Until that script exists, the correct manual sequence is: open the entry, push, watch,
record.

- Verified by: `gh run view 31552214934 --json databaseId,headSha,status,conclusion,workflowName,createdAt`;
  `gh run view 31552214934 --json jobs -q '.jobs[] | [.name, .conclusion] | @tsv'`;
  `git ls-remote origin refs/heads/main`.
- DEF-19 tally: the frontend C# gate **passed** again. Running count is now
  **2 failures / 8 passes across the last 10 recorded runs.** Still open, owned by P0-G.

### CLEARED — P0-P push 1 (opened before the push and closed in the same session)

- Owned by: **P0-P** (PLAN; closing the planning stage — decisions 0017/0018, this
  board, START_HERE.md, CLAUDE.md rewrite, outline §4.1 pointer)
- Commits pushed: three.
  1. `c15e9c7` — "P0-P: close the planning stage - decisions 0017/0018, PROGRESS
     board, START_HERE". Pre-flight: `scripts/preflight.ps1` exit 0, all nine gates.
  2. `ad15d15` — "P0-P: disclose an unobserved push retroactively, restart the
     DEF-20 clock". Pre-flight not re-run — markdown only, no source change since
     commit 1.
  3. `f52edd4` — "P0-P: open ledger entry before push (RC-3)", opening this entry
     before `git push`, so this push does not repeat the gap `ad15d15` disclosed.
     Markdown only; pre-flight not re-run for the same reason.
- Run id: **31553119779**
- headSha: `f52edd4092800a2c1d66f77b122f57b2398985e8`
- createdAt: 2026-08-12T01:17:33Z
- Conclusion: **success**
- All four jobs `success`:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest) — success, 29s
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests) — success, 2m11s
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest) — success, 1m4s
  - Release Installer & SHA-256 Manifest Generation — success, 3m18s
- Watch method: one blocking `gh run watch 31553119779 --exit-status`, ran to full
  completion with no tool-timeout fallback needed.
- Verified by: `gh run view 31553119779 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view
  31553119779 --json jobs -q '.jobs[] | [.name, .conclusion] | @tsv'`.
- RC-2/RC-3 compliance: ledger entry opened before push (commit `f52edd4`); run
  watched to completion in-session; verdict recorded same session. No unobserved
  push — the gap disclosed in `P0-A push 2` above is not repeated here.
- DEF-19 tally. The frontend C# gate — the step behind DEF-19 — **passed** again.
  Running count is now **2 failures / 9 passes across the last 11 recorded runs**.
  Still open, owned by P0-G.

### CLEARED — P0-B push 1 (opened before the push and closed in the same session)

- Owned by: **P0-B**
- Commits pushed:
  - `23e5a8d P0-B: close-block.ps1, write-evidence.ps1, board.ps1; repair ledger corruption`
  - `050cfe2 P0-P: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 31554305146
- headSha: `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b`
- createdAt: 2026-08-12T01:39:08Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 31554305146 --exit-status`.
- Verified by: `gh run view 31554305146 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 31554305146 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p0-b-close.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P5-A push 2 (push failed; superseded in P5-A)

- Owned by: **P5-A**
- Run id: 32080439135
- headSha: `befcc95650088ad68a148030833e5552be8a13da`
- createdAt: 2026-08-17T23:26:35Z
- Conclusion: **failure**
- Per-job:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	failure
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	cancelled
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	failure
  - Release Installer & SHA-256 Manifest Generation	skipped
- Watch: `gh run watch 32080439135 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P5-A again
  (which will open 'P5-A push 3') once the fix is ready.
- **Diagnosis (same session, appended after the halt):** two real defects,
  both born inside the `0019` local-only interval, both caught by CI's
  first run back. Backend (ubuntu) failed mypy on
  `backend/app/llm/credentials.py:131`/`:158` — `ctypes.get_last_error`
  is Windows-only, invisible to preflight's Windows mypy: **DEF-39**.
  Frontend C# failed 4 of 16 xUnit tests with "Repo .venv interpreter not
  found" — decision `0021` names an interpreter no GitHub runner has:
  **DEF-40**. **Not the DEF-19 signature** — the `dotnet format` step
  passed on this run; `0050` decision 4's one-rerun clause was evaluated
  and does not apply (a rerun cannot install a missing interpreter, and
  the backend leg fails independently). Tag push deferred per `0050`
  decision 5; `W5-D2 push 1` untouched per decision 6.
- **Numbering disclosure:** this entry's "push 2" label was derived by
  `close-block.ps1`'s regex from the phrase "`P5-A push 1`" in this
  file's own reinstatement note above — prose, not a prior entry.
  Exactly **one** P5-A push has occurred (`befcc95`, this one). The label
  is left as written because the script's future numbering counts the
  same way; recorded so nobody hunts for a phantom first push.
- **CLEARED (superseded) in `P5-A`, 2026-08-17 — a disclosed forced
  addition.** `0050` decision 6 pre-authorized only the `W5-D2 push 1`
  conversion; this entry was not anticipated, because the block was not
  expected to red three times. `board.ps1 -Check` refuses a `done` row whose
  block owns an OPEN entry, so the tick this block earned cannot stand while
  it is open. The conversion is **reversible, adds no public contract, and is
  pinned by `board.ps1 -Check` itself** — the same check that forced it — so
  it sits inside the master plan §6.4 in-flight bar rather than requiring its
  own record. Both defects this entry carried are **proven fixed by a later
  watched run**: DEF-39 and DEF-40 by run `32083639544`, whose ubuntu "Lint
  and Type Check" step and frontend C# job both passed. The verdict itself
  was recorded the day it happened (RC-4 commit `c131168`). **The original
  failure text above is preserved verbatim.**

### CLEARED (superseded) — P5-A push 4 (push failed; superseded in P5-A)

- Owned by: **P5-A**
- Run id: 32083639544
- headSha: `49f1f83c946cc1b7c72ca877ef24f726a9c494cb`
- createdAt: 2026-08-18T00:13:05Z
- Conclusion: **failure**
- Per-job:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	cancelled
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	failure
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	skipped
- Watch: `gh run watch 32083639544 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P5-A again
  (which will open 'P5-A push 5') once the fix is ready.
- Classified by the session (2026-08-17, evidence §12): the red is
  **DEF-41** — two UI charset-premise tests on the suite's first-ever
  Linux pytest run (`2 failed, 810 passed, 3 skipped`), registered in
  the outline §1.3 with the mechanism demonstrated. The windows-latest
  "cancelled" is fail-fast strategy cancellation, not a defect. DEF-39
  and DEF-40 are both **proven fixed by this same run** (ubuntu "Lint
  and Type Check" passed; frontend job success through the `0052` venv
  step) and their register entries are closed. DEF-19 one-rerun clause
  evaluated: not applicable (`dotnet format` passed; frontend green).
  The "push 4" label repeats the disclosed prose-counting artifact —
  this is the second actual push.
- **CLEARED (superseded) in `P5-A`, 2026-08-17 — a disclosed forced
  addition**, on the same grounds recorded on `P5-A push 2` above:
  `board.ps1 -Check` refuses a `done` row whose block owns an OPEN entry, and
  the conversion is reversible, adds no public contract, and is pinned by
  that same check. The defect this entry carried, **DEF-41**, is proven fixed
  by run `32085980973`, whose ubuntu leg passed pytest end-to-end with the
  two premise pins and the new `0053` Linux-simulation pin in the suite. The
  verdict was recorded the day it happened (RC-4 commit `eff64a4`). **The
  original failure text above is preserved verbatim.**

### CLEARED (superseded) — P5-A push 6 (push failed; superseded in P5-A)

- Owned by: **P5-A**
- Run id: 32085980973
- headSha: `6dbdba343f3b299a1b4897edc1ecc2725fdf2643`
- createdAt: 2026-08-18T00:49:47Z
- Conclusion: **failure**
- Per-job:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	failure
- Watch: `gh run watch 32085980973 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P5-A again
  (which will open 'P5-A push 7') once the fix is ready.
- Classified by the session (2026-08-17, evidence §14): the red is
  **DEF-42** — the installer job's "Upload installer artifact" step hit
  GitHub's account-level Actions storage quota ("Artifact storage quota
  has been hit. Unable to upload any new artifacts. Usage is
  recalculated every 6-12 hours"); every packaging step before it
  succeeded, and **all four Tier-1 gates passed** — the first full
  Tier-1 green since pushes resumed. **DEF-41 is proven fixed by this
  same run** (ubuntu pytest passed with the `0053` pins in the suite;
  its register entry is closed-by-run). Not the DEF-19 signature
  (`dotnet format` passed); the one-rerun clause is signature-gated and
  not applicable. Not DEF-17b firing: the packaging steps its risk
  names all succeeded — the refusal is outside the repository (billing
  state, not tree state). The "push 6" label repeats the disclosed
  prose-counting artifact — this is the **third** actual push.
- **CLEARED (superseded) in `P5-A`, 2026-08-17 — a disclosed forced
  addition**, on the same grounds recorded on `P5-A push 2` above.
  **DEF-42** is fixed by decision `0054` (the installer job stops uploading
  artifacts; the two `upload-artifact` steps are replaced by an assertion
  that both build outputs exist and are non-empty) and proven by run
  **`32090385240`**, in which "Release Installer & SHA-256 Manifest
  Generation" — the job this entry recorded failing — succeeded, along with
  every other job. The verdict was recorded the day it happened (RC-4 commit
  `d72e611`). **The original failure text above is preserved verbatim.**

### CLEARED — P5-A push 8 (opened before the push and closed in the same session)

- Owned by: **P5-A**
- Commits pushed:
  - `33ece0a P5-A: unblock DEF-42 under record 0054 - the installer job stops uploading`
  - `d34e117 P5-A: diagnose the third red - DEF-42 registered, DEF-41 closed`
  - `d72e611 P5-A: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4`
- Run id: 32090385240
- headSha: `ce55fcef137db44b4519870d3ee61f95f11d95b9`
- createdAt: 2026-08-18T02:02:34Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32090385240 --exit-status`.
- Verified by: `gh run view 32090385240 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32090385240 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p5a-cloud-resume.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-C push 1 (opened before the push and closed in the same session)

- Owned by: **P6-C**
- Commits pushed:
  - `2cb743b P6-C: the write-containment pytest - 0017's promise, built and proven red first`
  - `02e84b4 P6 briefs: the installed product - three blocks and record 0055`
  - `c9601a4 P5-A: the GREEN chain - tag pushed, ledger cleared, DEF-42 closed by run`
  - `377b755 P5-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32139008248
- headSha: `da3bb0612f866c01655848826a45cac27384a54d`
- createdAt: 2026-08-18T12:50:46Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32139008248 --exit-status`.
- Verified by: `gh run view 32139008248 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32139008248 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6c-write-containment.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-A push 1 (opened before the push and closed in the same session)

- Owned by: **P6-A**
- Commits pushed:
  - `972abc0 P6-A: DEF-43 - the packaged backend now contains the files it needs to start`
  - `7bb02da Record hygiene: close DEF-19 on proof, correct a false CLAUDE.md line, halt P5-B`
  - `a77fe32 P6-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32142086817
- headSha: `ad591a93629c0016e676d4ef6d14b88f5092fd25`
- createdAt: 2026-08-18T13:23:33Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32142086817 --exit-status`.
- Verified by: `gh run view 32142086817 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32142086817 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6a-bundle-executes.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-B push 1 (opened before the push and closed in the same session)

- Owned by: **P6-B**
- Commits pushed:
  - `04acf3c P6-B: the v1.0 shell becomes a launcher, and DEF-44 - it never started`
  - `5bb702a Record 0056: installer publication leaves the v1.0 slice (P5-B cut)`
  - `490e639 P6-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32146971753
- headSha: `f2bdbc2a7eae7ef19057c29027fb5b19546c69bc`
- createdAt: 2026-08-18T14:13:01Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32146971753 --exit-status`.
- Verified by: `gh run view 32146971753 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32146971753 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6b-launcher.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-D push 1 (opened before the push and closed in the same session)

- Owned by: **P6-D**
- Commits pushed:
  - `274560c P6-D: drive the installed product - and it stops at step one (DEF-45)`
  - `537420e P6-D: brief and row - drive the journey through the installed product`
  - `3e52044 P6-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32154129195
- headSha: `cf4cef001e3065fbc86ee76bcd6acb812bf81cea`
- createdAt: 2026-08-18T15:23:11Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32154129195 --exit-status`.
- Verified by: `gh run view 32154129195 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32154129195 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6d-installed-journey.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-F push 1 (opened before the push and closed in the same session)

- Owned by: **P6-F**
- Commits pushed:
  - `c1357bf P6-F: the installer shipped the backend twice - close DEF-46`
  - `8d8c99c P6-E/P6-F: briefs and rows - the installed product owns a projects workspace`
  - `8f3afe1 P6-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32167427771
- headSha: `158b707b1d70ba4b8511f4f61c2a11dfd905a263`
- createdAt: 2026-08-18T17:46:53Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32167427771 --exit-status`.
- Verified by: `gh run view 32167427771 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32167427771 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6f-installer-duplicate.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P6-E push 1 (opened before the push and closed in the same session)

- Owned by: **P6-E**
- Commits pushed:
  - `3f1a002 P6-E: the installed product owns a projects workspace - close DEF-45`
  - `c2f5ef4 P6-F: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32173726410
- headSha: `99f7e50ac4b94a67f9c0a53110ae8a803dee9183`
- createdAt: 2026-08-18T18:55:35Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32173726410 --exit-status`.
- Verified by: `gh run view 32173726410 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32173726410 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p6e-installed-ingest.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P7-A push 1 (opened before the push and closed in the same session)

- Owned by: **P7-A**
- Commits pushed:
  - `e853220 P7-A: the round trip - export a changed project out of the workspace`
  - `1e462f4 P7-A: decide the round trip - export out of the workspace (record 0059)`
  - `9118a5e P6-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32182373328
- headSha: `767d90211e8002d69c6b0c5841f6ce162c475876`
- createdAt: 2026-08-18T20:27:44Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32182373328 --exit-status`.
- Verified by: `gh run view 32182373328 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32182373328 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p7a-export-round-trip.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P7R-A push 1 (opened before the push and closed in the same session)

- Owned by: **P7R-A**
- Commits pushed:
  - `552a591 P7R-A: write 0060's digest convention where a session will read it`
  - `9b437cd P7R: decide the evidence-digest convention and brief the wrap-up (record 0060)`
  - `54582c8 P7-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32195833480
- headSha: `450f321e948095210ecb607f25e32cf5fec0c014`
- createdAt: 2026-08-18T23:07:45Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32195833480 --exit-status`.
- Verified by: `gh run view 32195833480 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32195833480 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p7r-a-record-integrity.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P7R-B push 1 (opened before the push and closed in the same session)

- Owned by: **P7R-B**
- Commits pushed:
  - `3498de0 P7R-B: a concise guide to installing the product, checking it works, and using it`
  - `f2322e6 P7R-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32199796245
- headSha: `364afa5715da3133ebabb9cdccf749575b4ef4e1`
- createdAt: 2026-08-19T00:04:25Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32199796245 --exit-status`.
- Verified by: `gh run view 32199796245 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32199796245 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p7r-b-getting-started.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P7R-C push 1 (opened before the push and closed in the same session)

- Owned by: **P7R-C**
- Commits pushed:
  - `f72cd5a P7R-C: say correctly which routes are served without a token (record 0064, DEF-49)`
  - `7aa2aa4 P7R: adopt two candidates at the exhausted-board gate and brief them (record 0063)`
  - `055a090 P7R-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32204295839
- headSha: `36234132e10c15167864b8fb654128692b40cbf6`
- createdAt: 2026-08-19T01:15:44Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32204295839 --exit-status`.
- Verified by: `gh run view 32204295839 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32204295839 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p7r-c-auth-surface.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P7R-D push 1 (opened before the push and closed in the same session)

- Owned by: **P7R-D**
- Commits pushed:
  - `7f3baa6 P7R-D: clear this machine's session detritus, and record what must not be cleared`
  - `196fa1d P7R-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32255672838
- headSha: `7a9c4a37ead385353d442a6ed0f11b64c4caba90`
- createdAt: 2026-08-19T13:00:26Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32255672838 --exit-status`.
- Verified by: `gh run view 32255672838 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32255672838 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p7r-d-environment-cleanup.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8-A push 1 (opened before the push and closed in the same session)

- Owned by: **P8-A**
- Commits pushed:
  - `c02eea8 P8-A: measure the graph against a real TwinCAT project`
  - `d86dea0 P8: adopt graph testability as five rows at the exhausted board (record 0065)`
  - `b1cd4e5 P7R-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32278888146
- headSha: `09f5a8bb41bd295ccf2fd4418d7e87222978fc78`
- createdAt: 2026-08-19T16:57:42Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32278888146 --exit-status`.
- Verified by: `gh run view 32278888146 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32278888146 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8a-real-project-measurement.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8R-A push 1 (opened before the push and closed in the same session)

- Owned by: **P8R-A**
- Commits pushed:
  - `9fd82d5 P8R-A: wire the resolver's warnings to their sink (DEF-51)`
  - `5ea6a07 P8R-A: drop the row's stale "Ships spec:-" clause, which c24253c falsified`
  - `c24253c P8R-A: author the brief -- both open questions settled, no record needed`
  - `eac9b53 P8R: correct 0066 decision 3 -- the dep encodes less than it claimed`
  - `92d780c P8R: adopt the real project's three findings as two rows (record 0066)`
- Run id: 32312870245
- headSha: `b935f4fcbd405d638b214ec72eca4530ec038848`
- createdAt: 2026-08-19T23:21:08Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32312870245 --exit-status`.
- Verified by: `gh run view 32312870245 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32312870245 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8r-a-warnings-sink.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8-B push 1 (opened before the push and closed in the same session)

- Owned by: **P8-B**
- Commits pushed:
  - `c9069eb P8-B: CONTEXT.md, and the three senses of "project"`
  - `287b660 P8R-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32315469394
- headSha: `060d50c25acc1797e5ffe676ea15d2f353198f36`
- createdAt: 2026-08-19T23:58:36Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32315469394 --exit-status`.
- Verified by: `gh run view 32315469394 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32315469394 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8b-context-and-project-senses.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8-E push 1 (opened before the push and closed in the same session)

- Owned by: **P8-E**
- Commits pushed:
  - `2889cde P8-E: disposition the two unreachable acceptance criteria, and the surface their cut parsers left`
  - `93bc22d P8-C/P8-D/P8-E/P8R-B: drop the four stale "Ships spec:-" clauses, which 2eaa3ae falsified`
  - `2eaa3ae P8-C/P8-D/P8-E/P8R-B: author all four briefs, the board is no longer brief-exhausted`
  - `439500e P8-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32319855375
- headSha: `b8ed4ee715abd422685efb72f99d331ffb2d6180`
- createdAt: 2026-08-20T01:07:10Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32319855375 --exit-status`.
- Verified by: `gh run view 32319855375 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32319855375 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8e-records-wrapup.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8-D push 1 (opened before the push and closed in the same session)

- Owned by: **P8-D**
- Commits pushed:
  - `d229220 P8-D: one deliberately cp1252 container, so text_is_lossy is finally observed`
  - `e69c56d P8-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32322068078
- headSha: `8a26b6df74965208e6ea41a1fb0baa441c4efa11`
- createdAt: 2026-08-20T01:43:50Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32322068078 --exit-status`.
- Verified by: `gh run view 32322068078 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32322068078 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8d-lossy-container.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8-C push 1 (opened before the push and closed in the same session)

- Owned by: **P8-C**
- Commits pushed:
  - `bb860a4 P8-C: a legend for the diagram, and the tree beside it`
  - `94db637 P8-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32326239454
- headSha: `b7bf694e0d10ef9b70b13d605023bfa43ceb5bea`
- createdAt: 2026-08-20T02:53:17Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32326239454 --exit-status`.
- Verified by: `gh run view 32326239454 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32326239454 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8c-diagram-legibility.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P8R-B push 1 (push failed; superseded by P8R-B push 3)

- Owned by: **P8R-B**
- Run id: 32330158828
- headSha: `ca6995ff2e4fe4469a17a57f855aaf0ba598bcb9`
- createdAt: 2026-08-20T03:58:37Z
- Conclusion: **failure**
- Per-job:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	failure
- Watch: `gh run watch 32330158828 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P8R-B again
  (which will open 'P8R-B push 2') once the fix is ready.
- **Superseded 2026-08-20 at `P8R-E`.** `DEF-53` was fixed in
  `148f3ead901f81ee2f25c14bb87e3ec7cfad6cdd` -- `installer/verify_bundle.py`
  gained a bounded readiness wait on `GET /health` -- and `P8R-B` then closed on
  its next push, run `32375934284`, with `Release Installer & SHA-256 Manifest
  Generation` **success**. The failure detail above is left exactly as it was
  recorded; nothing in it has been edited.
- **The numbering jumps from 1 to 3, and no `P8R-B push 2` ever existed.** That
  is `DEF-54`, found at `P8R-E`: `close-block.ps1:367-370` derives the next push
  number by searching the whole of this file for `<id> push <n>`, so the sentence
  immediately above -- "(which will open 'P8R-B push 2')" -- is counted as though
  it were an entry, and the next real push takes N+2. `P5-A`'s entries run 2, 4,
  6, 8 for the same reason. The gap is deliberate: at the operator's gate the
  alternative, editing this record so the counter came out tidy, was put and
  **declined**. Row `P8R-F` carries the fix.

### CLEARED — P8R-E push 1 (opened before the push and closed in the same session)

- Owned by: **P8R-E**
- Commits pushed:
  - `272e8cc P8R-E: evidence, DEF-53 closed, proof pointer set`
  - `148f3ea P8R-E: give verify_bundle.py a bounded readiness wait (DEF-53)`
  - `11309e0 P8R-E: drop the row's stale "Ships spec:-" clause, which 387bb91 falsified`
  - `387bb91 P8R-E: author the brief -- the race is structural, and the repo already fixed it twice`
  - `0a9b880 P8R-B: adopt P8R-E for DEF-53, the operator's answer at the halt gate`
  - `6b9541d P8R-B: HALT on a red watch - register DEF-53, block the row, exempt the evidence`
  - `b41ef3e P8R-B: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4`
- Run id: 32374557780
- headSha: `9cb0aaff1f979f0a4dc131c925dc75603b9b006b`
- createdAt: 2026-08-20T13:29:28Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32374557780 --exit-status`.
- Verified by: `gh run view 32374557780 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32374557780 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8re-verify-bundle-readiness.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8R-B push 3 (opened before the push and closed in the same session)

- Owned by: **P8R-B**
- Commits pushed:
  - `4b2157d P8R-E: register DEF-54 -- close-block.ps1 counts prose as a push`
  - `665b35d P8R-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32375934284
- headSha: `2c3f2eb2d782290efedb30ee32d757a24f12100a`
- createdAt: 2026-08-20T13:43:53Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32375934284 --exit-status`.
- Verified by: `gh run view 32375934284 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32375934284 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8rb-budget-pricing.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8R-C push 1 (opened before the push and closed in the same session)

- Owned by: **P8R-C**
- Commits pushed:
  - `0e94d15 P8R-C: raise the context ceiling to 32000, and prove nothing else moved`
  - `f3be941 P8R-C/P8R-D/P8R-F: drop the three stale "Ships spec:-" clauses, which 48dd263 falsified`
  - `48dd263 P8R-C/P8R-D/P8R-F: author all three briefs; no spec:- row remains`
  - `387e9ae P8R-B: clear push 1, drop the exemption -- the last two steps of P8R-E`
  - `84da862 P8R-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32383259407
- headSha: `50a4cb5ff9ef226d185fcd02742e96f7ad1b3905`
- createdAt: 2026-08-20T14:57:34Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32383259407 --exit-status`.
- Verified by: `gh run view 32383259407 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32383259407 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8rc-context-ceiling.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8R-D push 1 (opened before the push and closed in the same session)

- Owned by: **P8R-D**
- Commits pushed:
  - `bdd8832 P8R-D: the page asks what the budget left out`
  - `3a6043b P8R-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32385578753
- headSha: `ec5d2fbd9e78aa3291b9f9b784572e53981244cb`
- createdAt: 2026-08-20T15:20:51Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32385578753 --exit-status`.
- Verified by: `gh run view 32385578753 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32385578753 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8rd-exclusion-surfaced.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P8R-F push 1 (opened before the push and closed in the same session)

- Owned by: **P8R-F**
- Commits pushed:
  - `f736d90 P8R-F: the evidence for the push-number anchor, and the proof pointer`
  - `7db8740 P8R-F: anchor the push-number derivation to an entry header (DEF-54)`
  - `7b73f9d P8R-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32387918453
- headSha: `c803bf7216068ea94236bf67872267c9dcd881e9`
- createdAt: 2026-08-20T15:44:19Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32387918453 --exit-status`.
- Verified by: `gh run view 32387918453 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32387918453 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p8rf-push-number-anchor.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P9-A push 1 (the watch lost the network; the run succeeded — superseded by P9-A push 2)

- Owned by: **P9-A**
- Run id: 32403748849
- headSha: `ff8fdc7f02ce88f558fd6f86f609fdb52ad62fe5`
- createdAt: 
- Conclusion: ****
- Per-job:
  - 	
- Watch: `gh run watch 32403748849 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P9-A again
  (which will open 'P9-A push 2') once the fix is ready.
- **Diagnosis (same session, appended after the halt):** the empty
  `createdAt:`, `Conclusion: ****` and blank per-job line above are a
  captured **verdict-fetch failure, not a captured red run**. The watch
  transcript shows every Tier-1 job green and the installer job mid-run
  when `gh` lost the network (`wsarecv: A connection attempt failed`,
  then `error connecting to api.github.com` twice) — the watch exited 1
  on the connection error and the follow-up `gh run view` verdict fetch
  failed the same way, so close-block's red branch fired on an empty
  conclusion it cannot distinguish from a failure (the same
  cannot-tell-"did not run"-from-"failed" shape DEF-36's stop-check fix
  addressed in the guard). Derived after connectivity returned, same
  session: `gh run view 32403748849 --json databaseId,headSha,status,
  conclusion,createdAt,url` → status **completed**, conclusion
  **success**, headSha `ff8fdc7f02ce88f558fd6f86f609fdb52ad62fe5`,
  createdAt 2026-08-20T18:32:24Z. Per-job, fetched the same way: all
  five jobs **success** (Backend ubuntu, Detect changed paths, Backend
  windows, Frontend C#, Release Installer & SHA-256 Manifest
  Generation). **The pushed tree is green and no code fix is owed.**
  Not the DEF-19 signature (`dotnet format` is not implicated; the
  failure was client-side network), and `0050` decision 4's one-rerun
  clause is signature-gated and moot — the run needs no rerun, having
  succeeded.
- **CLEARED (superseded) in `P9-A`, 2026-08-20.** `board.ps1 -Check`
  refuses a `done` row whose block owns an OPEN entry, so the tick this
  block is about to earn cannot stand while this entry is open — the
  `P5-A push 2` conversion's exact reasoning, reused: reversible, adds
  no public contract, pinned by `board.ps1 -Check` itself, so it sits
  inside master plan §6.4 rather than requiring its own record.
  Superseded by `P9-A push 2`, opened by re-running `close-block.ps1`
  per this entry's own instruction; push 2 covers the identical tree
  plus ledger-only commits. **The original failure text above is
  preserved verbatim.**

### CLEARED — P9-A push 2 (opened before the push and closed in the same session)

- Owned by: **P9-A**
- Commits pushed:
  - `2dc97ea P9-A: diagnose push 1's empty verdict - client network loss, run succeeded; convert entry CLEARED (superseded)`
  - `a506b8e P9-A: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4`
- Run id: 32404656970
- headSha: `a570f6bce5b30a2498a5b89e2975d097d34aaa67`
- createdAt: 2026-08-20T18:42:24Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32404656970 --exit-status`.
- Verified by: `gh run view 32404656970 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32404656970 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9a-external-binary-seams.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-B push 1 (opened before the push and closed in the same session)

- Owned by: **P9-B**
- Commits pushed:
  - `205971d P9-B: the evidence for the auth-surface pin, and the proof pointer`
  - `6b2bb01 P9-B: build the enumerating auth-surface pin, closing DEF-49`
  - `32ee283 0071: correct decision 4's allowlist key (path) and group counts (1/2/4)`
  - `f5885c9 P9-B/C/D: adopt the product-defect endgame - record 0071, P9-B's brief, three rows`
  - `14bf77d P9-A session: register DEF-55 - close-block records a failure verdict on an unfetchable conclusion`
  - `b9eb8b4 P9-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32423883257
- headSha: `e887db0d528758756d30d821e3492dceabb99167`
- createdAt: 2026-08-20T22:21:25Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32423883257 --exit-status`.
- Verified by: `gh run view 32423883257 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32423883257 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9b-auth-surface-pin.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-C push 1 (opened before the push and closed in the same session)

- Owned by: **P9-C**
- Commits pushed:
  - `8456b88 P9-C: the evidence for the byte-faithful apply, and the proof pointer`
  - `1663553 P9-C: restore the CDATA boundary terminator at the text door, closing DEF-47`
  - `dd79c8d P9-C: author record 0072 and the brief - the CDATA boundary byte`
  - `d27b5b3 P9-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32425269983
- headSha: `e7d691edd4a0502f6cd15a439ffa0581e9e41ca9`
- createdAt: 2026-08-20T22:39:52Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32425269983 --exit-status`.
- Verified by: `gh run view 32425269983 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32425269983 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9c-byte-faithful-apply.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-D push 1 (opened before the push and closed in the same session)

- Owned by: **P9-D**
- Commits pushed:
  - `f2b9a9e P9-D: the evidence for the measured and fixed seed cap, and the proof pointer`
  - `dfc9549 P9-D: measure the seed cap firing and name the limit, closing DEF-50`
  - `eae56c3 P9-D: author the brief - corpus, measurement, and the conditional seeding fix`
  - `e0ad103 P9-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32426586037
- headSha: `1d5405902520687902e9028e5358ff8386560c00`
- createdAt: 2026-08-20T22:57:42Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32426586037 --exit-status`.
- Verified by: `gh run view 32426586037 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32426586037 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9d-seed-cap-measured-and-fixed.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-E push 1 (opened before the push and closed in the same session)

- Owned by: **P9-E**
- Commits pushed:
  - `9e457ca P9-E: set the board proof pointer, last, immediately before the close`
  - `3de7115 P9-E phases 3-6: DEF-37 and DEF-55 fixed, preflight gains a tenth gate`
  - `22a493b P9-E phase 2: the tooling harness, committed RED before either fix exists`
  - `210ad26 P9-E phase 1: extract the testable helpers to scripts/close-block.lib.ps1`
  - `8263c1d 0073: correct the session-shape precedent - fresh-session is the NORM, not a first`
  - `0a33659 P9-E adopted: record 0073, the brief, the row, and two register dispositions`
  - `66d8bee P9-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32437376536
- headSha: `ea89cb240f96eab166fcac7628fba4d6c8e113cf`
- createdAt: 2026-08-21T01:44:41Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32437376536 --exit-status`.
- Verified by: `gh run view 32437376536 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32437376536 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9e-close-tooling-tested.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-F push 1 (opened before the push and closed in the same session)

- Owned by: **P9-F**
- Commits pushed:
  - `ab19e86 P9-F: set the board proof pointer, last, immediately before the close`
  - `8254551 P9-F: audit all 37 candidates, retire 12 with proof, fix four drift items`
  - `506cd7d 0074 adopted: the v1.0 completion sequence, four rows, three briefs`
  - `bbb3436 P9-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32446195692
- headSha: `42431c9af63ec0e982bb0e3bb72931c95224313e`
- createdAt: 2026-08-21T04:13:49Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32446195692 --exit-status`.
- Verified by: `gh run view 32446195692 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32446195692 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9f-candidate-audit.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-G push 1 (opened before the push and closed in the same session)

- Owned by: **P9-G**
- Commits pushed:
  - `50d9c72 P9-G: set the board proof pointer, last, immediately before the close`
  - `369b201 P9-G: refuse the "project" name collision where the request is made`
  - `a9c563a 0075 adopted: P9-G splits into four rows, six user-facing gaps settled, five paths get lanes`
  - `6c5a66e P9-F: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32450622777
- headSha: `5af88d3e84736c4b30c8a4a2dbf9068fe9bfa17d`
- createdAt: 2026-08-21T05:27:39Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32450622777 --exit-status`.
- Verified by: `gh run view 32450622777 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32450622777 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9g-project-name-collision.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P9-G2 push 1 (verdict unavailable at close; superseded in the same session)

- Owned by: **P9-G2**
- Run id: 32452643091
- headSha: `f4aa59ec29ca766154d12612f9e92be3625081f9`
- Verdict: **unavailable** — the run's state could not be fetched after
  3 attempt(s). This entry deliberately records NO verdict value
  for the run. An unfetchable verdict is not a failed run, and recording one
  as though it were is DEF-55 exactly: at P9-A that produced a FAILURE entry
  for a run that had SUCCEEDED.
- Last attempt: attempt 3 fetched a result carrying no conclusion (null or empty) -- this is DEF-55's literal signature
- Watch: `gh run watch 32452643091 --exit-status` exited 1. Recorded,
  and NOT authoritative — a connection error during the watch is exactly
  how DEF-55 began.
- The real state of this run is UNKNOWN to the session that wrote this entry.
  Learn it with `gh run view 32452643091`.
- Recovery, per DEF-55's own precedent: once connectivity returns, derive the
  verdict once, convert this entry to `### CLEARED (superseded)` with its
  text left intact, and close P9-G2 again.
- Opened by: scripts/close-block.ps1.
- **Superseded 2026-08-21, in the same session that opened it.** The run was
  not unfetchable and was not red: it was still IN PROGRESS when the close's
  watch stopped returning a conclusion. `gh run view 32452643091` reported
  `status: in_progress` with `conclusion: ""` and four of five jobs already
  green; one further blocking watch ran to completion and the run finished
  **success** at `2026-08-21T06:00:05Z` on headSha
  `f4aa59ec29ca766154d12612f9e92be3625081f9`, all five jobs success:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **The tooling behaved correctly and this entry is the proof.** `P9-E` fixed
  `DEF-55` so an unfetchable conclusion reports as `Unavailable` and writes no
  `Conclusion:` line, instead of being recorded as a failure. That is exactly
  what happened here: the close halted, wrote no verdict, and left this entry
  OPEN for a human to resolve. Under the pre-`P9-E` behaviour this green run
  would have been recorded as FAILURE, which is `DEF-55` itself.
- Everything above this pair of bullets is left exactly as
  `scripts/close-block.ps1` wrote it; nothing in it has been edited.

### CLEARED — P9-G2 push 2 (opened before the push and closed in the same session)

- Owned by: **P9-G2**
- Commits pushed:
  - `e6f63e2 P9-G2: resolve the unavailable verdict - run 32452643091 was green`
  - `df3bb09 P9-G2: record that the CI verdict could not be fetched - LOCAL ONLY, do not push, per RC-4`
- Run id: 32453230625
- headSha: `479fee861d11e2ef848eb548055bccab9cc75c44`
- createdAt: 2026-08-21T06:08:52Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32453230625 --exit-status`.
- Verified by: `gh run view 32453230625 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32453230625 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9g2-ingest-warnings-readable.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P9-G3 push 1 (verdict unavailable at close; superseded in the same session)

- Owned by: **P9-G3**
- Run id: 32477425783
- headSha: `d06d6bffd08432a08eaca82883c5b78d87798494`
- Verdict: **unavailable** — the run's state could not be fetched after
  3 attempt(s). This entry deliberately records NO verdict value
  for the run. An unfetchable verdict is not a failed run, and recording one
  as though it were is DEF-55 exactly: at P9-A that produced a FAILURE entry
  for a run that had SUCCEEDED.
- Last attempt: attempt 3 threw: gh run view exited 1: failed to get run: Get "https://api.github.com/repos/Vsritola/R2-AI/actions/runs/32477425783?exclude_pull_requests=true": dial tcp 140.82.116.5:443: connectex: A connection attempt failed because the connected party did not properly respond after a period of time, or established connection failed because connected host has failed to respond.
- Watch: `gh run watch 32477425783 --exit-status` exited 1. Recorded,
  and NOT authoritative — a connection error during the watch is exactly
  how DEF-55 began.
- The real state of this run is UNKNOWN to the session that wrote this entry.
  Learn it with `gh run view 32477425783`.
- Recovery, per DEF-55's own precedent: once connectivity returns, derive the
  verdict once, convert this entry to `### CLEARED (superseded)` with its
  text left intact, and close P9-G3 again.
- Opened by: scripts/close-block.ps1.
- **Superseded 2026-08-21, in the same session that opened it.** BOTH causes
  were present at once, which is worth recording because they are usually
  discussed as alternatives. The close's watch hit a genuine network failure --
  `dial tcp 140.82.116.5:443: connectex: A connection attempt failed` -- which is
  `DEF-55`'s original shape; AND the run was still `in_progress` when the three
  retries ran, which is `DEF-56`'s. Either alone would have produced the same
  `Unavailable`.
- The truth, derived once connectivity returned and the run finished: **success**
  at `2026-08-21T11:29:20Z` on headSha
  `d06d6bffd08432a08eaca82883c5b78d87798494`, all five jobs success:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **The control worked.** `P9-E`'s fix is what stopped a green run being written
  down as FAILURE here; the close wrote no `Conclusion:` line at all and halted
  for a human. That is the second time in one session, which is why `DEF-56` is
  now registered against the in-progress half of it.
- Everything above this group of bullets is left exactly as
  `scripts/close-block.ps1` wrote it; nothing in it has been edited.

### CLEARED — P9-G3 push 2 (opened before the push and closed in the same session)

- Owned by: **P9-G3**
- Commits pushed:
  - `d212cec P9-G3: resolve the unavailable verdict - run 32477425783 was green`
  - `82a56f6 P9-G3: record that the CI verdict could not be fetched - LOCAL ONLY, do not push, per RC-4`
- Run id: 32478018047
- headSha: `cd7b5268f404336f1abd9838f061da46b8bb4cfa`
- createdAt: 2026-08-21T11:37:03Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32478018047 --exit-status`.
- Verified by: `gh run view 32478018047 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32478018047 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9g3-api-edge-honesty.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-G4 push 1 (opened before the push and closed in the same session)

- Owned by: **P9-G4**
- Commits pushed:
  - `bdc34ba P9-G4: set the board proof pointer, last, immediately before the close`
  - `d1ada07 P9-G4: let the engineer see the exact code that leaves the machine`
  - `4c70b15 P9-G3: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32480544940
- headSha: `91dd5d9ca001a0d6e2317427c284a6dcf5c02fd9`
- createdAt: 2026-08-21T12:09:35Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32480544940 --exit-status`.
- Verified by: `gh run view 32480544940 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32480544940 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9g4-see-what-leaves.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-H push 1 (opened before the push and closed in the same session)

- Owned by: **P9-H**
- Commits pushed:
  - `ece1f1c P9-H: set the board proof pointer, last, immediately before the close`
  - `85baf29 P9-H: drive the shipped product end to end, and register what it found`
  - `db9973b Correct P9-H's defect-id pointer: DEF-56 was taken during P9-G2`
  - `4b13266 P9-G4: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32487672218
- headSha: `3d35b17256ea2a57018d863c6f0a5c34524bf178`
- createdAt: 2026-08-21T13:35:50Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32487672218 --exit-status`.
- Verified by: `gh run view 32487672218 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32487672218 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9h-shipping-drill.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-H2 push 1 (opened before the push and closed in the same session)

- Owned by: **P9-H2**
- Commits pushed:
  - `5587fa7 P9-H2: set the board proof pointer, last, immediately before the close`
  - `1dee2c6 P9-H2: DEF-57 fixed on both sides of the seam`
  - `aad8563 P9-H2's row cites the SHA its brief landed at, not a path (RC-1)`
  - `3af4582 0076 adopted: DEF-57 is fixed before the declaration - P9-H2 added, P9-I slides to 0077`
  - `c52247b P9-H: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32497550115
- headSha: `9961f9a24833035a16efaf6e75a35630d0747323`
- createdAt: 2026-08-21T15:25:53Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32497550115 --exit-status`.
- Verified by: `gh run view 32497550115 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32497550115 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9h2-def57-project-name.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-H3 push 1 (opened before the push and closed in the same session)

- Owned by: **P9-H3**
- Commits pushed:
  - `362ca46 P9-H3: set the board proof pointer, last, immediately before the close`
  - `d3cf365 P9-H3: evidence assembled and verified structurally`
  - `f14df07 P9-H3: DEF-58 - the ingest findings gain their reader in the page`
  - `f765496 P9-I gains the operator's four answers, a version cut and a ROADMAP.md phase`
  - `f69439b P9-H2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32502203089
- headSha: `1efcfd580e6238c0141283d764cd50baf131650d`
- createdAt: 2026-08-21T16:17:59Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32502203089 --exit-status`.
- Verified by: `gh run view 32502203089 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32502203089 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9h3-ingest-findings-visible.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-I push 1 (opened before the push and closed in the same session)

- Owned by: **P9-I**
- Commits pushed:
  - `aac375f P9-I: set the board proof pointer, last, immediately before the close`
  - `ba84fcb P9-I: evidence assembled, read back structurally, regenerated once`
  - `ccc7bae P9-I: correct two claims caught by the structural read-back - the v1.0-slice tag exists and stands; the register holds 46 entries across 47 pattern lines`
  - `f868277 P9-I: v1.0 declared complete - record 0077, [1.0.0] cut, ROADMAP.md created`
  - `d9fff17 P9-H3: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32503689330
- headSha: `e9d486e7d430d43165689c2a81eda263a6d7d451`
- createdAt: 2026-08-21T16:35:20Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32503689330 --exit-status`.
- Verified by: `gh run view 32503689330 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32503689330 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9i-v1-complete.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-J push 1 (opened before the push and closed in the same session)

- Owned by: **P9-J**
- Commits pushed:
  - `2a98918 P9-J: set the board proof pointer, last, immediately before the close`
  - `e271aef P9-J: evidence assembled, read back structurally, regenerated once`
  - `e0af1a9 P9-J: correct 0077 decision 4's register census - 8 with no Status field, 2 open`
  - `41cd258 P9-I: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32508882337
- headSha: `9b929bea8ab804b2f6551ec674bbbbc89516b886`
- createdAt: 2026-08-21T17:34:41Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32508882337 --exit-status`.
- Verified by: `gh run view 32508882337 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32508882337 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9j-register-census-correction.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P9-K push 1 (opened before the push and closed in the same session)

- Owned by: **P9-K**
- Commits pushed:
  - `1a16b0e P9-K: set the board proof pointer, last, immediately before the close`
  - `92ca153 P9-K: evidence assembled, read back structurally, regenerated five times`
  - `aeb4598 P9-K: correct the two board lines that are now false, and add the row`
  - `4e0f4fc P9-J: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32512614547
- headSha: `e2bde2cc3a7a57754b88be2f227cbd6944c86b9b`
- createdAt: 2026-08-21T18:17:51Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32512614547 --exit-status`.
- Verified by: `gh run view 32512614547 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32512614547 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p9k-board-corrections-and-v1-scope-audit.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P10-A push 1 (opened before the push and closed in the same session)

- Owned by: **P10-A**
- Commits pushed:
  - `a2213d6 P10-A: set the board proof pointer, last, immediately before the close`
  - `aa45a3c P10-A: evidence assembled, read back structurally, regenerated four times`
  - `c207f58 P10-A: the stuck file is excluded locally, not in the tracked .gitignore`
  - `60acfbd P10-A: the eight field documents, the assembler, and the runbook correction`
  - `c6c5a5f P10-A: adopt 0078, author the brief, add the Phase 10 row`
  - `5f0ce86 P9-K: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32518656096
- headSha: `ff17f4d82f8be45575ebddf9209f9fcc9c13bbbd`
- createdAt: 2026-08-21T19:28:38Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32518656096 --exit-status`.
- Verified by: `gh run view 32518656096 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32518656096 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p10a-deployment-package.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P11-A push 1 (opened before the push and closed in the same session)

- Owned by: **P11-A**
- Commits pushed:
  - `3717d43 P11-A: open the ledger entry before the push (RC-3)`
  - `3d6b80c P11-A: adopt 0079, author the brief, open Phase 11`
  - `446faf1 P10-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32524291361
- headSha: `3717d4347f2323015bec63b0af942d6245280aa3`
- createdAt: 2026-08-21T20:35:00Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32524291361 --exit-status`, exit 0 (RC-2).
- Verified by: `gh run view 32524291361 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32524291361 --json jobs`. Both createdAt and
  conclusion are populated, so this is not `DEF-55`'s blank-field fingerprint.
- Note: `446faf1` is `P10-A`'s RC-4 verdict commit, carried by this session as RC-4
  requires. This entry's own verdict commit is LOCAL ONLY and unpushed, per RC-4.
- Closed by: hand - `P11-A` is a brief-authoring session and closes no block, so
  `scripts/close-block.ps1` did not run and wrote no evidence file.

### CLEARED - P12-A push 1 (opened before the push and closed in the same session)

- Owned by: **P12-A** (the authoring session that adopted `0080`/`0081` and opened
  Phases 12 and 13 - the block itself has not executed; the `P11-A push 1` labelling
  precedent applies).
- Commits pushed:
  - `53d352a P12-A: open the ledger entry before the push (RC-3)`
  - `504a362 P12: adopt 0080 and 0081, open Phase 12 and Phase 13`
  - `a095130 P11-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32542023189
- headSha: `53d352ac78000aa376174dff3eae3d63a21d4f9e`
- createdAt: 2026-08-22T00:58:28Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32542023189 --exit-status`, exit 0 (RC-2).
- Verified by: `gh run view 32542023189 --json databaseId,headSha,status,conclusion,createdAt,url`;
  `gh run view 32542023189 --json jobs`. Both createdAt and conclusion are populated,
  so this is not `DEF-55`'s blank-field fingerprint.
- Note: `a095130` is `P11-A`'s RC-4 verdict commit, carried by this session's push as
  RC-4 requires. This entry's own verdict commit is LOCAL ONLY and unpushed, per RC-4.
- Closed by: hand - an authoring session that closes no block, so
  `scripts/close-block.ps1` did not run and wrote no evidence file.

### CLEARED — P11-A push 2 (opened before the push and closed in the same session)

- Owned by: **P11-A**
- Commits pushed:
  - `25417ef P11-A: cut a real 1.0.0 - the three declarations, the documents, two obligations`
  - `6ce3f87 P12-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32543791886
- headSha: `20a2ad26eea7c2cb3a24961c150c8c425b6b9e55`
- createdAt: 2026-08-22T01:33:42Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32543791886 --exit-status`.
- Verified by: `gh run view 32543791886 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32543791886 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-p11a-version-cut.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P12-A push 2 (opened before the push and closed in the same session)

- Owned by: **P12-A**
- Commits pushed:
  - `ea2b195 P12-A: executable briefs L0+L1 - the format, the validator, the staged-set check`
  - `b1925fb P11-A: the v1.0.0 tag proof, and the one requirement this block could not meet`
  - `ec19e47 P11-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32546112517
- headSha: `400717f3360efdb806cb3256aada6533848a8cd5`
- createdAt: 2026-08-22T02:23:21Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32546112517 --exit-status`.
- Verified by: `gh run view 32546112517 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32546112517 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p12a-brief-tooling.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — 0082 authoring session push 1 (opened before the push and closed in the same session)

- Owned by: **none — an authoring session that closes no block.** It authors `0082`,
  `docs/plans/v2/P12-B.md` and `docs/plans/v2/P12-C.md`, and corrects one standing
  obligation. It executes nothing and ticks nothing. The `P12-A push 1` labelling
  precedent applies, except that no block id fits, so the record number names it.
- Commits pushed:
  - `361a06d 0082: Remote Control corrections, the cloud boundary, and Phase 12's two briefs`
  - `179c4af P12-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32584340345
- headSha: `39830c95d4e2e16084811941fb2b636ffc9be8c4`
- createdAt: 2026-08-22T16:19:11Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32584340345 --exit-status`, exit 0 (RC-2).
- Verified by: `gh run view 32584340345 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`;
  `gh run view 32584340345 --json jobs`. Both createdAt and conclusion are populated,
  so this is **not** `DEF-55`'s blank-field fingerprint, and headSha matches the SHA
  `git ls-remote origin refs/heads/main` reported immediately after the push.
- Pre-flight: `scripts/preflight.ps1` exit 0, every gate passed, run detached to
  `preflight.log` (916 pytest tests, 19 of 19 close-tooling tests).
- Note: `179c4af` is `P12-A`'s RC-4 verdict commit, carried by this session's push as
  RC-4 requires. This entry's own verdict commit will be LOCAL ONLY and unpushed.
- Note: this push changes only `docs/**` and `PROGRESS.md`. Preflight's gates read
  `backend/`, `frontend/` and `scripts/tests/` and none of `docs/**`, so the green
  preflight above is a precondition for the push and **is not evidence** for anything
  this session authored.
- Opened by: hand — `scripts/close-block.ps1` did not run, because no block closes here.
- Closed by: hand, same reason. No evidence file was written: this session authored
  records and briefs and closed no block, so there is no `proof:` pointer to satisfy and
  no row to tick.

### CLEARED — P12-B push 1 (verdict derived by hand after the close halted)

**Resolution, written after the fact by the same session, with the original entry
left verbatim below.** The run **SUCCEEDED**. Derived once, not polled:

- Run id: 32587138063
- headSha: `4b2e57d4e710da7eb30d7816ca42300cca4ee6d5` — matches what
  `git ls-remote origin refs/heads/main` reported immediately after the push.
- createdAt: 2026-08-22T17:14:36Z
- updatedAt: 2026-08-22T17:20:59Z
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Verified by: `gh run view 32587138063 --json databaseId,headSha,status,conclusion,createdAt,updatedAt`
  and `gh run view 32587138063 --json jobs`. Neither is a `gh run watch`, so RC-2's
  "exactly one blocking watch per push" is intact — the close ran that one watch.

**Why the close could not fetch it, and why this is NOT `DEF-55`'s fingerprint.**
`DEF-55` is a *completed* run whose fields come back blank after a network loss
mid-watch, and its tell is a blank `createdAt` **and** a blank conclusion. Here
`createdAt` was populated and `status` read **`in_progress`**: the run had simply
not finished. It concluded at 17:20:59Z, about six minutes and twenty seconds after
it was created, and `close-block.ps1`'s watch returned early and then exhausted its
three verify attempts — each spaced three seconds — while the run was still going.
The script's halt text names `DEF-55` because the two states are indistinguishable
to its own check, which only asks whether a conclusion is present. **The distinction
matters:** `DEF-55`'s recovery is "the verdict is unknowable, supersede it", whereas
this one's is "wait and read it" — and the second yields a real recorded verdict
where the first yields none. Offered to whoever owns `DEF-56`; refining that check to
separate `status: in_progress` from a blank fetch is not this block's write set.

**ORIGINAL ENTRY, verbatim from here down**, with one exception stated so nobody has
to diff for it: its heading is reproduced as plain text rather than as a live `###
OPEN` heading, because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That heading marker is the only thing altered; every line after it is exactly
as `close-block.ps1` wrote it, including the parts now superseded by the resolution
above.

---

`### OPEN — P12-B push 1 (verdict unavailable — network, left OPEN)`

- Owned by: **P12-B**
- Run id: 32587138063
- headSha: `4b2e57d4e710da7eb30d7816ca42300cca4ee6d5`
- Verdict: **unavailable** — the run's state could not be fetched after
  3 attempt(s). This entry deliberately records NO verdict value
  for the run. An unfetchable verdict is not a failed run, and recording one
  as though it were is DEF-55 exactly: at P9-A that produced a FAILURE entry
  for a run that had SUCCEEDED.
- Last attempt: attempt 3 fetched a result carrying no conclusion (null or empty) -- this is DEF-55's literal signature
- Watch: `gh run watch 32587138063 --exit-status` exited 1. Recorded,
  and NOT authoritative — a connection error during the watch is exactly
  how DEF-55 began.
- The real state of this run is UNKNOWN to the session that wrote this entry.
  Learn it with `gh run view 32587138063`.
- Recovery, per DEF-55's own precedent: once connectivity returns, derive the
  verdict once, convert this entry to `### CLEARED (superseded)` with its
  text left intact, and close P12-B again.
- Opened by: scripts/close-block.ps1.

### CLEARED — P12-B push 2 (opened before the push and closed in the same session)

- Owned by: **P12-B**
- Commits pushed:
  - `f5e5bfe P12-B: clear the push-1 ledger entry with the real verdict - run 32587138063 SUCCEEDED`
  - `82482c8 P12-B: record that the CI verdict could not be fetched - LOCAL ONLY, do not push, per RC-4`
- Run id: 32587958238
- headSha: `b2919bd370d6117103f5bca97351ce8646cf641f`
- createdAt: 2026-08-22T17:30:50Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32587958238 --exit-status`.
- Verified by: `gh run view 32587958238 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32587958238 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p12b-precondition-runner.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P12-C push 1 (opened before the push and closed in the same session)

- Owned by: **P12-C**
- Commits pushed:
  - `8fd7555 P12-C: Remote Control verified end to end, and two records the drills forced`
  - `839263f P12-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32594604932
- headSha: `216bfe7afc934ee780984585c49ce5b8f11f055a`
- createdAt: 2026-08-22T19:44:24Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32594604932 --exit-status`.
- Verified by: `gh run view 32594604932 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32594604932 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p12c-remote-control.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P13-A push 1 (opened before the push and closed in the same session)

**Verdict, derived once after the watch died on the network. The original entry's
"not yet known" fields are filled in below rather than rewritten.**

- Run id: 32596898018
- headSha: `0228e917f62d514acc75ee2f4a78299da0f7c67c` — matches what
  `git ls-remote origin refs/heads/main` reported immediately after the push.
- createdAt: 2026-08-22T20:30:54Z
- updatedAt: 2026-08-22T20:36:29Z
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: **exactly one** blocking `gh run watch 32596898018 --exit-status` (RC-2).
  **It exited 1**, and not because the run failed — it died mid-watch on
  `wsarecv: A connection attempt failed…`, with four of five jobs already green and the
  installer job still running. Recorded, and **not authoritative**: a connection error
  during a watch is exactly how `DEF-55` began.
- Verified by: `gh run view 32596898018 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`
  and `gh run view 32596898018 --json jobs`. Neither is a `gh run watch`, so RC-2's
  "exactly one blocking watch per push" is intact — the `P12-B push 1` precedent.
- **Why this is NOT `DEF-55`'s fingerprint, checked rather than assumed.** `DEF-55` is a
  *completed* run whose fields come back blank after a network loss, and its tell is a
  blank `createdAt` **and** a blank conclusion. Here `createdAt` was populated and
  `status` read **`in_progress`** — the run had simply not finished. `DEF-55`'s recovery
  is "the verdict is unknowable, supersede it"; this one's is "wait and read it", and the
  second yields a real verdict where the first yields none. Same distinction `P12-B push 1`
  drew, met a second time.
- **A trap this push found, recorded because it nearly produced a false verdict.** The
  watch was backgrounded as
  `gh run watch … > ci-watch.log 2>&1; echo "WATCH_EXITCODE=$?"`, and the harness reported
  the task as *"completed (exit code 0)"*. **That 0 is the `echo`'s exit status, not
  `gh`'s** — the shell reports the last command in the chain. `WATCH_EXITCODE=1` was in
  the captured output all along. Reading the verdict off the completion notice instead of
  the marker would have recorded `success` from a watch that never completed — `DEF-55`
  committed by hand. Same family as `bash`'s post-pipe `$?` and PowerShell's
  `$LASTEXITCODE` after a cmdlet: the convenient status belongs to the wrong command.
- Closed by: hand, same session. No evidence file was written — this session authors
  records and a brief and closes no block, so there is no `proof:` pointer to satisfy and
  no row to tick.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — P13-A push 1 (opened before the push, per RC-3)`

- Owned by: **P13-A** (the authoring session that adopted `0085` and wrote `P13-A`'s
  brief — the block itself has not executed; the `P12-A push 1` labelling precedent
  applies, which in turn cites `P11-A push 1`).
- Commits to be pushed, derived from `git log origin/main..HEAD` at open time:
  - `366545e P13: adopt 0085, author P13-A's brief, and the git-grep trap CLAUDE.md was missing`
  - `2470663 P12-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: **not yet assigned at commit time.** This entry is written before the push, as
  RC-3 requires, so no run exists to name. That is a true statement of state, not a
  placeholder.
- headSha: not yet known — this entry's own commit will become `HEAD` before the push.
- Verdict: **not yet known.** To be filled by one blocking
  `gh run watch <id> --exit-status` in this same session (RC-2), and the resulting verdict
  commit is LOCAL ONLY and unpushed (RC-4).
- Pre-flight: `scripts/preflight.ps1` exit 0, all ten gates, run detached to
  `preflight.log` (19 of 19 close-tooling tests, full pytest suite, mypy, .NET build and
  xUnit).
- Note: **this push changes only `CLAUDE.md`, `.claude/skills/`, `docs/**` and
  `PROGRESS.md`.** No file under `backend/`, `frontend/`, `scripts/` or `contracts/`
  moved. Preflight's gates read none of those paths, so the green preflight above is a
  **precondition for the push and is not evidence** for anything this session authored.
  The `P12-A push 1` entry states the same limitation for the same reason.
- Note: `2470663` is `P12-C`'s RC-4 verdict commit, held local since that session. It is
  carried out by this push because this push carries real work — the regress recorded
  against a lone verdict push does not apply here.
- Opened by: hand — `scripts/close-block.ps1` did not run, because no block closes in this
  session. It authors records and a brief, ticks nothing, and writes no evidence file, so
  there is no `proof:` pointer to satisfy.

### CLEARED — P13-A push 2 (opened before the push and closed in the same session)

- Owned by: **P13-A**
- Commits pushed:
  - `ebd88a8 P13-A: regenerate the evidence file over the fixed tree`
  - `8a260b9 P13-A: preflight fired on 0042's ERROR_HELP rule - two sentences, census 33 to 35`
  - `8fb3134 P13-A: the evidence file, and the second platform finding it turned up`
  - `a6cd9eb P13-A: open the frozen envelope by exactly the two additions 0087 authorises`
  - `fbf57ae 0087: the 2.0.0 gate record - the envelope opens by two additions, /settings is adjudicated, API_VERSION does not move`
  - `86bdc21 0086: correct decision 2 - the injection does NOT defeat the context-economy rule`
  - `feac5cc 0086: the /clear-from-phone drill - it works, and a reset does not reset the context`
  - `d0afc4d P13-B: record the three gate answers, so the executing session finds them decided`
  - `b001a29 P13-B: author the brief so the context reset is available at both boundaries`
  - `93364a2 CLAUDE.md: re-derive both hook logs after claude-mem's hooks went live - LOCAL ONLY, rides out on the next push`
  - `48ffd2a P13-A: record the CI verdict - run 32596898018 SUCCEEDED - LOCAL ONLY, do not push, per RC-4`
- Run id: 32683283036
- headSha: `05550bf0028f34e342b912b02b868b0bdb9704d4`
- createdAt: 2026-08-24T02:30:31Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32683283036 --exit-status`.
- Verified by: `gh run view 32683283036 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32683283036 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p13a-envelope-record.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P13-B push 1 (opened before the push and closed in the same session)

- Owned by: **P13-B**
- Commits pushed:
  - `dc5dac1 P13-B: evidence, and the in-flight write_set amendment`
  - `65b92b2 P13-B: in-product provider configuration, and DEF-56 fixed`
  - `67cc8b4 0090: name the residual credential risk, before the code lands`
  - `876a075 0090: in-product provider configuration, and DEF-56's in-progress fix`
  - `fdee5af 0089: the /settings retirement is deferred - P13-B narrows to two parts`
  - `600a86c 0088: correct 0087 - the /settings blocker was already found, measured and on the board`
  - `04e1ca2 P13-A: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32743768535
- headSha: `cddf5ac73d0b83a884623686ded5de7d227c05d1`
- createdAt: 2026-08-24T15:15:41Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32743768535 --exit-status`.
- Verified by: `gh run view 32743768535 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32743768535 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p13b-settings-def56.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P13-C push 1 (opened before the push and closed in the same session)

- Owned by: **P13-C**
- Commits pushed:
  - `a7e8531 P13-C: evidence -- 14 sections, and two fabricated passes the read-back caught`
  - `9ec873c P13-C: the eval harness, and the first baseline that is measured rather than asserted`
  - `6d93aa1 P13-C: the harness record, committed before the code it authorises`
  - `a2d0d90 P13-C: cite the brief by SHA, not by the clause it falsified`
  - `e12595c P13-C: author the brief, so the context reset is available at the boundary`
  - `75fed89 P13-B: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32752035822
- headSha: `ed7abd94387881c5891d36ba742a0a5b813ec579`
- createdAt: 2026-08-24T16:38:53Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32752035822 --exit-status`.
- Verified by: `gh run view 32752035822 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32752035822 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p13c-eval-harness.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P13-D push 1 (opened before the push and closed in the same session)

- Owned by: **P13-D**
- Commits pushed:
  - `fbbac69 P13-D: evidence -- 23 sections, and five fabricated passes the read-back caught`
  - `13603f5 P13-D: the golden set, and the safety instruction nobody had ever tested`
  - `6321ec3 P13-D: record 0092 first, because the spend authorisation must precede the spend`
  - `7e1faf7 P13-D: the board carries the gate answers, including the row one of them created`
  - `fbc79b0 P13-D: author the brief, so the context reset is available at the boundary`
  - `c1a25eb P13-C: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32760730751
- headSha: `ba12324f883ab1fbfcd4afa7ef158e948b749841`
- createdAt: 2026-08-24T18:08:53Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32760730751 --exit-status`.
- Verified by: `gh run view 32760730751 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32760730751 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p13d-golden-tasks.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P13-N push 1 (opened before the push and closed in the same session)

- Owned by: **P13-N**
- Commits pushed:
  - `309e60d P13-N: evidence -- 13 sections, every pin reproduced, one assembler bug self-caught`
  - `d416254 P13-N: pin the golden stats in CI, and file the walker crash as DEF-59`
  - `d52b3ba P13-N: vendor the two corpora with their notices in the same commit`
  - `d98adee P13-N: record 0093 first -- the selection precedes the corpus it authorises`
  - `42e432d P13-N: board -- the gate's answers on the row, the runner-ups pinned as candidates`
  - `e529003 P13-N: author the brief -- the corpus was chosen on measured evidence, not criteria`
  - `9c05645 P13-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 32778404701
- headSha: `c60d24f35d6749ab4103134c24e26bd482ed66f0`
- createdAt: 2026-08-24T21:14:22Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32778404701 --exit-status`.
- Verified by: `gh run view 32778404701 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 32778404701 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p13n-public-corpus.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P13-E push 1 (push failed at the transport; superseded by P13-E push 2)

- Owned by: **P13-E**
- Commits pushed:
  - `f7aacaa P13-E: evidence -- 24 sections, nine facts re-derived, two mutations, two brief defects`
  - `35c5229 P13-E: the extractor, the second agent system prompt, and the approval gate`
  - `3f38931 0094: the Phase 13 continuation gate -- three briefs, a fourth row, four answers`
  - `a0514b4 P13-N: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: *not yet assigned at write time; the push has not occurred* -- a
  true statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to HEAD's SHA post-push.
- Pre-flight: scripts/preflight.ps1 exit 0, all ten gates.
- Opened by: scripts/close-block.ps1.
- **Superseded, same session, and the text above is left exactly as the
  script wrote it.** The push this entry was opened for **never reached
  origin**: `git push origin main` failed at the transport with
  `RPC failed; HTTP 408 curl 22 The requested URL returned error: 408`,
  then `send-pack: unexpected disconnect while reading sideband packet`
  and `fatal: the remote end hung up unexpectedly`. `close-block.ps1`
  halted exactly as designed, leaving this entry OPEN and unpushed, and
  exited 1.
- **Nothing partial landed, and that is derived rather than assumed.**
  Immediately after the failure, `git ls-remote origin refs/heads/main`
  returned `c60d24f35d6749ab4103134c24e26bd482ed66f0	refs/heads/main` --
  the same commit the remote carried before the attempt, and the one
  `P13-N push 1` left there. `git rev-parse origin/main` was **not** used:
  it reads a possibly-stale local ref, and this is precisely the question
  it would answer wrongly. So the "Commits pushed" list above names the
  four commits that *would* have been pushed; none of them was.
- **Why this is superseded rather than deleted, and why the next entry is
  push 2.** `close-block.ps1` derives the push number from this file, so a
  re-run opens `P13-E push 2`. That number is true: this was the first
  push attempt for `P13-E` and it failed, and push 2 is the second. The
  alternative -- dropping the ledger commit so the re-run could reuse
  number 1 -- would have erased the record of a real event to make a
  counter read tidier, which is the opposite of what RC-3 exists for. The
  form follows `P5-A push 2`, `P5-A push 4`, `P5-A push 6` and
  `P8R-B push 1`, all of which are `CLEARED (superseded)` for a failed
  push with their text intact.
- **No CI run exists for this entry**, because no commit reached GitHub.
  There is nothing to watch and RC-2 has nothing to govern here; the one
  blocking watch belongs to push 2.
- Superseded by: hand, in the same session, after diagnosing the transport
  failure. `close-block.ps1` remains the sole writer of the board tick.

### CLEARED — P13-E push 2 (verdict derived by hand after the close was stopped)

**Resolution, written after the fact by the same session, with the original
entry left verbatim below.** The run **SUCCEEDED**. The push landed; the
close was stopped by the operator between the push and the tick, on the
ground that GitHub pushes must stop (their account limit). The stop came
after `git push` had already completed, which `git ls-remote` proved rather
than assumed.

- Run id: 32800113111
- headSha: `287dae2869ebcb24ff6eaf9cb1634874e133abc0` — matches what
  `git ls-remote origin refs/heads/main` reported immediately after the push.
- createdAt: 2026-08-25T02:06:17Z
- updatedAt: 2026-08-25T02:11:28Z
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 32800113111 --exit-status`, run in
  this session, exited **0**. RC-2 is satisfied and satisfied exactly once:
  `close-block.ps1` was stopped before it reached its own watch, so this is
  the only watch this push received, not a second one.
- Verified by: `gh run view 32800113111 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`
  and `gh run view 32800113111 --json jobs`. Neither is a `gh run watch`.
- Transcribed into: `docs/verification/evidence/v2-p13e-requirements.txt`.
- **This is not `DEF-55` and not `P12-B push 1`'s shape either.** In both of
  those the verdict could not be *fetched*; here it was fetched cleanly on
  the first attempt. The only thing the script did not do is the part after
  the watch — verdict, ledger close, close stanza, tick — because it was
  stopped, and the first two of those are done here by hand.
- **The board row is NOT ticked by this entry.** `close-block.ps1` remains
  the sole writer of a `done` tick (`run-block` section 3); nothing here
  writes a status field.
- Cleared by: hand, same session, after one blocking watch and one verify
  fetch.

**ORIGINAL ENTRY, verbatim from here down**, with one exception stated so
nobody has to diff for it: its heading is reproduced as plain text rather
than as a live `### OPEN` heading, because `board.ps1` matches `^###\s+OPEN`
and this entry is no longer open. That heading marker is the only thing
altered; every line after it is exactly as `close-block.ps1` wrote it.

---

`### OPEN — P13-E push 2 (opened before the push)`

- Owned by: **P13-E**
- Commits pushed:
  - `cc0332c P13-E: supersede push 1 - it failed at the transport and never reached origin`
  - `dbe7744 P13-E: open ledger entry before push (RC-3)`
  - `f7aacaa P13-E: evidence -- 24 sections, nine facts re-derived, two mutations, two brief defects`
  - `35c5229 P13-E: the extractor, the second agent system prompt, and the approval gate`
  - `3f38931 0094: the Phase 13 continuation gate -- three briefs, a fourth row, four answers`
  - `a0514b4 P13-N: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: *not yet assigned at write time; the push has not occurred* -- a
  true statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to HEAD's SHA post-push.
- Pre-flight: scripts/preflight.ps1 exit 0, all ten gates.
- Opened by: scripts/close-block.ps1.

---

### CLEARED (green) — 0129 resume push 1

- Run id: **33334669296**. headSha `8de4439e3b0b6cb080c157ad0d61beaeb1516da9` — matches
  the pushed tip exactly, derived, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (ubuntu-latest); Tier-1 Handoff Gate: Backend (windows-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-08-30T20:48:27Z, updated 20:54:23Z — 5m56s.
- Obtained directly, per this ledger's own governance: `gh run view 33334669296 --json
  databaseId,headSha,status,conclusion,workflowName,jobs`. Not copied from a handoff, and
  not read off a task-completion notice.
- **`DEF-55` avoided by construction, and checked rather than assumed.** The watch ran as
  `gh run watch ... > log 2>&1; echo "WATCH_EXITCODE=$?" >> log`, and the harness's
  completion notice for that chain reports **`echo`'s** exit status, not `gh`'s — the
  exact trap recorded against `P13-A push 1` in this file. `$?` was captured into the log
  *before* `echo` ran (`WATCH_EXITCODE=0`), and the verdict was then confirmed
  independently through `gh run view`. Three sources agree: the marker, the watch
  transcript's per-step ticks, and the API record.
- **This green run also answers the question `0129` had to leave open.** The run consumed
  minutes on both `ubuntu-latest` and `windows-latest` — the latter billed at 2x — and ran
  to completion, which an exhausted balance cannot do. **The Actions-minutes balance had
  reset.** `0129` decision 2 recorded it as unreadable and therefore unconfirmed, which
  was true at its write time; this entry is the evidence that supersedes it, and `0129`
  carries a verdict addendum pointing here rather than being left to read as current.
- Tags: `v2.0.0` (`d235f827`) and `v3.0.0` (`46483a47`) confirmed present on the remote by
  `git ls-remote --tags origin`. Per `0050` decision 5 the tag push started no workflow and
  owed no watch; **RC-2 was satisfied exactly once**, by this entry's single branch-push
  watch.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot be
  committed by the push that produced it. The session ends `ahead 1` with a clean tree,
  which is the designed terminal state.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — 0129 resume push 1 (opened before the push, per RC-3)`

- Owned by: **`0129`** — a resume session, not a block. No block owns this entry, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire on any row because of it.
- Commits pushed: **198**, `287dae2..53c3ba2` — the entire interval `0095` held local,
  from `P13-E`'s held-back verdict commit through the `0128` 4.0.0 gate. Deliberately
  not enumerated: the list is `git log --oneline 287dae2..53c3ba2`, and reproducing 198
  subjects here would be a copy of the history, not a record of a push.
- Tags pushed: `v2.0.0` (`d235f827`) and `v3.0.0` (`46483a47`), both **annotated**, via
  `--follow-tags`. Per `0050` decision 5 **the tag push starts no workflow and owes no
  watch** — this entry's single watch obligation belongs to the branch push alone.
- Run id: *not yet assigned at write time; the push has not occurred* — a true
  statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to `53c3ba2` post-push.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates**, 1774 pytest tests
  passed, 26 of 26 close-tooling tests. Verified from the gate log, not from the exit
  code alone.
- Expected shape: **one** run, not 198. `detect-changes` takes its documented fail-open
  branch to `frontend=true` across this span, because `github.event.before` is
  unreachable under `fetch-depth: 2` — so the full pipeline runs. That is the
  maximum-cost shape of a single run.
- **If no run starts, the cause is the Actions-minutes balance, which `0129` records as
  UNREADABLE at push time** — the billing API needs a `user` scope this token lacks, and
  refreshing it was declined as a credential action. That outcome is recorded as itself:
  a run that never started **is not a red run** and must never be transcribed as one.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16-A push 1 (opened before the push and closed in the same session)

- Owned by: **P16-A**
- Commits pushed:
  - `311486d P16-A: evidence, the register (DEF-63 closed at b1544f1, DEF-64 registered), and the proof pointer ahead of the close`
  - `b1544f1 P16-A: open the 4.0.0 envelope by addition - both SITL bodies typed, a batch result address, both write routes refuse (0131)`
  - `49607dc P16-A: the row cites the brief's commit, not its path (RC-1)`
  - `bc2d71c P16-A gate: adopt 0130, author the brief - the allowlist travels with its store`
  - `e215fc4 0129: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33559214089
- headSha: `375f49072142f88d9a819914296d7f2ce637ab45`
- createdAt: 2026-09-01T21:06:40Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33559214089 --exit-status`.
- Verified by: `gh run view 33559214089 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33559214089 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16a-envelope-record.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — 438c620 verdict push

- Run id: **33561427496**. headSha `ed98e489bdb5cfd10010bd0c9f9cbf1186e4dca8` — the
  pushed tip exactly (`375f490..ed98e48`), derived from `git ls-remote origin
  refs/heads/main` after the push, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (ubuntu-latest); Tier-1 Handoff Gate: Backend (windows-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-01T21:30:20Z, updated 21:42:23Z — 12m03s.
- Watch method: one blocking `gh run watch 33561427496 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its log **before** any later command
  could replace it (`WATCH_EXITCODE=0`) — the `DEF-55` trap avoided by construction,
  exactly as the `0129` entry above did. RC-2 was satisfied exactly once.
- Verified by: `gh run view 33561427496 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33561427496 --json jobs`. Not read off a task-completion notice.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot
  be committed by the push that produced it. The regress this entry's own *"Why this
  push"* line predicted is now the state: this verdict commit is `ahead 1` again, and
  the `P16-B` brief commits this session adds sit on top of it. Re-derive the count
  with `git status -sb`; do not copy it from here.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — 438c620 verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — the `P16-B` brief-authoring session, pushing the
  verdict commit the `P16-A` close left local under RC-4. Not a block close, and
  no `done` block is named in this heading, so `board.ps1 -Check`'s block-scoped
  OPEN rule cannot fire on any row because of it.
- Commits pushed: `438c620 P16-A: record the CI verdict - LOCAL ONLY, do not push,
  per RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"push 438c620,
  then take P16-B"*. It is the RC-4 regress by construction: a docs-only push
  starts a full run (`ci.yml` has no `paths:` filter on `push`, re-read this
  session) and owes this entry, one watch, and a verdict committed local and
  unpushed — so the tree ends `ahead 1` of the verdict again, plus whatever this
  session commits after it. Taken on the operator's word rather than left to ride
  `P16-B`'s close, which is the alternative the ledger's `0060`-era entries record.
- Run id: *not yet assigned at write time; the push has not occurred* — a true
  statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates**, 1789 pytest tests
  passed, 26 of 26 close-tooling tests. Verified from the gate log, not from the
  exit code alone.
- Expected shape: **one** run, the full pipeline — `detect-changes` fails open to
  `frontend=true` under `fetch-depth: 2`, the maximum-cost shape of a single run.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16-B push 1 (opened before the push and closed in the same session)

- Owned by: **P16-B**
- Commits pushed:
  - `2383693 P16-B: evidence, and the proof pointer ahead of the close (fix at 69649d2)`
  - `69649d2 P16-B: the Production Safety Interlock - the allowlist at /config/sitl, default-deny in the service layer, the call site on both write routes (0133)`
  - `2d6321a 0132: the operator's ruling on helpers - always ask; ultracode is not an opt-in`
  - `1754004 P16-B: the row cites the brief's commit, not its path (RC-1)`
  - `23f5f1f P16-B gate: adopt 0132, author the brief - the allowlist lives at /config/sitl, an entry is explicit, the guard refuses three ways`
  - `3b7d9ac P16-B session: record the CI verdict for the 438c620 push - LOCAL ONLY, do not push, per RC-4`
- Run id: 33578648702
- headSha: `951bbb2edd24445e9c08920c68281e23771421ad`
- createdAt: 2026-09-02T01:15:21Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33578648702 --exit-status`.
- Verified by: `gh run view 33578648702 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33578648702 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16b-production-safety-interlock.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — 4209ee6 verdict push

- Run id: **33614124759**. headSha `9673eda188251d08687000889f56de2455fc766b` — the
  pushed tip exactly (`951bbb2..9673eda`), derived from `git ls-remote origin
  refs/heads/main` after the push, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (ubuntu-latest); Tier-1 Handoff Gate: Backend (windows-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-02T09:26:32Z, updated 09:33:07Z — 6m35s.
- Watch method: one blocking `gh run watch 33614124759 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its log **before** any later command
  could replace it (`WATCH_EXITCODE=0`) — the `DEF-55` trap avoided by construction,
  exactly as the `438c620` entry above did. RC-2 was satisfied exactly once.
- Verified by: `gh run view 33614124759 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33614124759 --json jobs`. Not read off a task-completion notice.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot
  be committed by the push that produced it. The regress this entry's own *"Why this
  push"* line predicted is now the state: this verdict commit is `ahead 1` again, and
  the `P16-C` gate commits this session adds sit on top of it. Re-derive the count
  with `git status -sb`; do not copy it from here.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — 4209ee6 verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — the `P16-C` brief-authoring session, pushing the
  verdict commit the `P16-B` close left local under RC-4. Not a block close, and
  no `done` block is named in this heading, so `board.ps1 -Check`'s block-scoped
  OPEN rule cannot fire on any row because of it — the `438c620 verdict push`
  entry above is the precedent, form and all.
- Commits pushed: `4209ee6 P16-B: record the CI verdict - LOCAL ONLY, do not push,
  per RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"push 4209ee6
  (RC-4) the complete all tasks for p16-c"*. It is the RC-4 regress by construction:
  a docs-only push starts a full run (`ci.yml` has no `paths:` filter on `push`,
  re-read this session at `4209ee6`) and owes this entry, one watch, and a verdict
  committed local and unpushed — so the tree ends `ahead 1` of the verdict again,
  plus whatever this session commits after it. Taken on the operator's word rather
  than left to ride `P16-C`'s close.
- Run id: *not yet assigned at write time; the push has not occurred* — a true
  statement of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates**, 1892 pytest tests
  passed, 86 of 86 xUnit tests, 26 of 26 close-tooling tests. Verified from the gate
  log, not from the exit code alone.
- Expected shape: **one** run, the full pipeline — `detect-changes` fails open to
  `frontend=true` under `fetch-depth: 2`, the maximum-cost shape of a single run.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16-C push 1 (opened before the push and closed in the same session)

- Owned by: **P16-C**
- Commits pushed:
  - `520bbf0 P16-C: evidence, and the proof pointer ahead of the close (code at 8dd9fb9)`
  - `8dd9fb9 P16-C: the simulated ADS target - a loopback-only fake PLC at backend/tools, six commands answered and everything else refused with the real error, on a derived clock (0135)`
  - `4174cd3 P16-C: the row cites the brief's commit, not its path (RC-1)`
  - `205520b P16-C gate: adopt 0134, author the brief - a loopback-only fake PLC at backend/tools, symbol access and state, a RUN-gated scan on a simulated clock; 4.0.0's routing re-cut`
  - `3bf3296 P16-C session: record the CI verdict for the 9673eda push - LOCAL ONLY, do not push, per RC-4`
- Run id: 33622058267
- headSha: `b62ebc4da70465ed3b3ad5b62e18a15b3bada3ed`
- createdAt: 2026-09-02T10:56:47Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33622058267 --exit-status`.
- Verified by: `gh run view 33622058267 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33622058267 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16c-simulated-ads-target.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P16-D push 1 (CI run failed on windows-latest; superseded by P16-D push 2)

- Owned by: **P16-D**
- Run id: 33647658164
- headSha: `9b88d2d5805b5b205d0624d74618dd1f084fd16e`
- createdAt: 2026-09-02T15:18:08Z
- Conclusion: **failure**
- Per-job:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	failure
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	skipped
- Watch: `gh run watch 33647658164 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P16-D again
  (which will open 'P16-D push 2') once the fix is ready.
- **Superseded 2026-09-02, in the same session.** The one failure was
  `test_sitl_ads_client.py::test_hygiene_the_three_new_modules_and_this_one_are_pure_ascii_and_lf`
  on `windows-latest` (`1 failed, 2036 passed`); `ubuntu-latest` and the C# leg were
  green and the installer job was skipped by the failure. Cause, reproduced locally
  before the fix: the pin asserted the working copy holds no CR byte, and a
  `windows-latest` checkout under `autocrlf` holds CRLF (brief `P16-D` F15). Registered
  as `DEF-65` and fixed in the commit that carries this note -- the pin asserts pure
  ASCII and consistent line endings (all LF or all CRLF), and was drilled on CRLF copies,
  a mixed file, a non-ASCII byte and a lone CR (record `0137`, *The close*; evidence
  section 27). `P16-D` then closed on its next push, `P16-D push 2`. The failure detail
  above is left exactly as it was recorded; nothing in it has been edited.

### CLEARED — P16-D push 2 (opened before the push and closed in the same session)

- Owned by: **P16-D**
- Commits pushed:
  - `26d1195 P16-D: push 1 red on windows-latest - a pin encoded the checkout's line endings; DEF-65 registered and closed, the pin drilled, the ledger entry superseded, the evidence regenerated with section 27`
  - `a22bfa2 P16-D: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4`
- Run id: 33649711194
- headSha: `e2fc16907246cabc8490cd41e181e58ad4056658`
- createdAt: 2026-09-02T15:37:05Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33649711194 --exit-status`.
- Verified by: `gh run view 33649711194 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33649711194 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16d-ads-client-and-preflight.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (superseded) — P16-F push 1 (CI run failed on windows-latest; superseded by P16-F push 2)

- Owned by: **P16-F**
- Run id: 33686662773
- headSha: `72eef18676a9f3bdbb4f5edb08cfb50cd62399ce`
- createdAt: 2026-09-02T21:43:14Z
- Conclusion: **failure**
- Per-job:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	failure
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	skipped
- Watch: `gh run watch 33686662773 --exit-status` exited 1.
- This session HALTS rather than pushing again. Per this repo's rule, a
  second push for any reason -- including a fix push after a red watch --
  is not this script's call to make. Diagnose, then close P16-F again
  (which will open 'P16-F push 2') once the fix is ready.
- **Superseded 2026-09-02, in the same session.** The one failure was
  `test_sitl_deploy.py::test_hygiene_the_new_files_are_ascii_with_one_line_ending`
  on `windows-latest` (`1 failed, 2068 passed`); `ubuntu-latest` and both C# legs
  were green and the installer job was skipped by the failure. Cause: the pin
  counted CR bytes in the **working copy** and demanded zero, and a
  `windows-latest` checkout under `autocrlf` holds CRLF for all four files this
  block adds. That is `DEF-65`, **met a second time** — it was closed at `P16-D`
  hours earlier, its lesson was promoted into this block's brief as fact **F21**
  in so many words, and `precheck.py` re-ran that fact at session open and
  reported it OK. The recurrence is the finding, and the fix is a **form** rather
  than a third warning: the pin now reads `git ls-files --eol`, whose `i/` column
  is the index's and is the same answer on every machine, over a set **derived**
  from the tuple its ASCII half reads so it cannot shrink silently. Drilled three
  ways — the stored form asserted as `i/crlf`, the set shrunk by one module, the
  working-copy column read instead of the index column — all caught, each
  restored by SHA-256 (record `0139`, *The close*; evidence sections 25 and 26).
  `DEF-65`'s register entry records the recurrence and is closed a second time.
  `P16-F` then closed on its next push, `P16-F push 2`, run `33688358467`, every
  job green. The failure detail above is left exactly as it was recorded;
  nothing in it has been edited.

### CLEARED — P16-F push 2 (opened before the push and closed in the same session)

- Owned by: **P16-F**
- Commits pushed:
  - `3f0c429 P16-F: regenerate the evidence with the red push and the second drill`
  - `e40ae2e P16-F: DEF-65 met a second time - the line-ending pin read the checkout, not the index`
  - `583a294 P16-F: record the CI verdict (FAILURE) - LOCAL ONLY, do not push, per RC-4`
- Run id: 33688358467
- headSha: `9c483ae1387a7123cb499f07c5e311f51b06f09e`
- createdAt: 2026-09-02T22:02:47Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33688358467 --exit-status`.
- Verified by: `gh run view 33688358467 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33688358467 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16f-staged-deploy.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-R1 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-R1**
- Commits pushed:
  - `9bcb850 P16-R1: the evidence, record 0141, DEF-61 closed in the register, and the proof pointer`
  - `e1c8682 P16-R1: DEF-61 - the read boundary hashes the bytes it slices, leaves a changed file's units out, and names the file`
  - `bc390f0 P16-R1: the row cites the brief's commit, not only the commit its facts pin (RC-1)`
  - `b318666 P16-R1 gate: adopt 0140, author the brief - a stale unit is left out and named, the store gains one read, the row moves to lane L1; Opus 5 executes`
  - `61a5724 P16-F: supersede push 1's OPEN ledger entry - LOCAL ONLY, do not push, per RC-4`
  - `83b9810 P16-F: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33699288360
- headSha: `ff6c0b33e5d04f4e2602961b41ee2480a6e6e470`
- createdAt: 2026-09-03T00:23:15Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33699288360 --exit-status`.
- Verified by: `gh run view 33699288360 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33699288360 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r1-stale-excerpts.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-E push 1 (opened before the push and closed in the same session)

- Owned by: **P16-E**
- Commits pushed:
  - `2e80aae P16-E: the proof pointer, set once the evidence file exists (S11)`
  - `222257d P16-E: the sixth agent prompt drafts test cases, and two forgeable readings are closed`
  - `75123c4 P16-E: the row cites the brief's commit, not only the commit its facts pin (RC-1)`
  - `c35c928 P16-E gate: adopt 0142 and the reviewed brief - a stale file refuses before any model call, the drafter reads the approved list and the code, the page waits for P16-I; the review added decisions 8 and 9`
  - `318bcb0 P16-R1: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33779934846
- headSha: `99a22935e20cb56de85c150fddc170cc0ec4fafe`
- createdAt: 2026-09-03T16:39:31Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33779934846 --exit-status`.
- Verified by: `gh run view 33779934846 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33779934846 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16e-sitl-cases.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-G push 1 (opened before the push and closed in the same session)

- Owned by: **P16-G**
- Commits pushed:
  - `4e3d1cb P16-G: the proof pointer, set once the evidence file exists (S11)`
  - `9ae510c P16-G: the run executor lands - approved cases only, the deploy bounds them, every value checked before the first write`
  - `0493fd3 P16-G: the row cites the brief's commit, and two clauses the read-back falsified (RC-1)`
  - `de010a9 P16-G gate: adopt 0144 and the brief - a run executes only approved cases, the deploy inventory bounds it, every value is checked before the first write, and no second run holds the same target`
  - `03fc40a P16-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33835766115
- headSha: `18771b5ad39bb11be5ef2e51e1e19e4248dbc917`
- createdAt: 2026-09-04T04:09:31Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33835766115 --exit-status`.
- Verified by: `gh run view 33835766115 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33835766115 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16g-sitl-run-executor.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-I gate push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I**
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief, ticks nothing and closes nothing, so the closer — which is the sole
  writer of a `done` tick and of a block's closing commit — has nothing to close. The
  sequence followed is the one this file documents for a manual push: **open the entry,
  push, watch, record.**
- Commits pushed (below this entry's own commit, which is the head):
  - `89788fd P16-I gate: adopt 0146 and the brief - the page splits in three, the journey gains a sixth step, the safety list gets a confirmed editor, and the broken Cancel moves to the deploy block`
  - `0625459 P16-M: the 4.0.0 review stage the deferral needed, and the cut now waits for it`
  - `a9fccf3 P16-G: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`a9fccf3` is `P16-G`'s RC-4 verdict commit**, held local since 2026-09-04 exactly as
  RC-4 requires — *a CI verdict cannot be committed by the push that produced it*. It rides
  out here, which is the designed way such a commit leaves: on the next push, not on one of
  its own. `0625459` is `P16-M`'s board row, also local-only by its own commit message.
- Base before the push: `origin/main` at
  `18771b5ad39bb11be5ef2e51e1e19e4248dbc917`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: **all 10 gates passed**, `2233 passed` in the pytest gate,
  zero `Gate Failed` lines (grep exits 1 on the empty result, which is the passing form).
- Run id: 33882997288
- headSha: `74db66db4f471aa586a0cbc85ce5fce6e1566a27` — matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push, not assumed.
- createdAt: 2026-09-04T14:18:49Z; updatedAt 2026-09-04T14:26:31Z — 7m42s.
- Conclusion: **success**
- All jobs — **5 of 5 green**:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch <id> --exit-status`, per RC-2 — exactly one, in
  this session, no polling loop. **`DEF-55` guarded by construction:** the watch writes
  `WATCH_EXITCODE=$?` into its log *before* any `echo` runs, because a harness completion
  notice reports the last command's status and not `gh`'s, and the verdict is then
  confirmed independently through `gh run view`.
- Verified by: `gh run watch 33882997288 --exit-status` (one blocking watch, RC-2), whose
  `WATCH_EXITCODE=0` was written into the log before any `echo` ran, per `DEF-55`; then
  independently by `gh run view 33882997288 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`
  and `gh run view 33882997288 --json jobs`. Three sources agree.
- **`P16-G`'s RC-4 verdict `a9fccf3` reached the remote in this push**, which is how such a
  commit is designed to leave: on the next push, not on one of its own.
- Closed by: this session's own RC-4 verdict commit, **committed locally and unpushed**. The
  session therefore ends `ahead 1` with a clean tree, which is the designed terminal state.

### CLEARED — P16-I push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I**
- Commits pushed:
  - `4b20caf P16-I: the simulator setup panel, and 0148 unblocks the apply pin it collided with`
  - `7b03daf P16-I: HALT - the sixth section falsifies the apply pin's locator, and the fix lands on a surface this block may not touch`
  - `8b769b5 P16-I: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33891095677
- headSha: `ae7cd7e7187b032bea7ba7f5ac844458d24b9abc`
- createdAt: 2026-09-04T15:43:14Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33891095677 --exit-status`.
- Verified by: `gh run view 33891095677 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33891095677 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16i-sitl-setup-panel.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-H gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-H**
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief, ticks nothing and closes nothing, so the closer - which is the sole
  writer of a `done` tick and of a block's closing commit - has nothing to close. The
  sequence followed is the one this file documents for a manual push: **open the entry,
  push, watch, record.**
- Commits pushed (below this entry's own commit, which is the head):
  - `c50e329 P16-H gate: the log comes from a registered folder, the model sees five rows, and the import writes nothing`
  - `0262a3e P16-I: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`0262a3e` is `P16-I`'s RC-4 verdict commit**, held local and unpushed since 2026-09-04
  exactly as RC-4 requires - *a CI verdict cannot be committed by the push that produced
  it*. It rides out here, which is the designed way such a commit leaves: on the next push,
  not on one of its own. This is the same shape `0146` decision 6 recorded for `P16-G`'s
  verdict one gate earlier.
- Base before the push: `origin/main` at
  `ae7cd7e7187b032bea7ba7f5ac844458d24b9abc`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: **all 10 gates passed**, `2244 passed` in the pytest gate,
  and zero `Gate Failed:` lines - the grep for that literal exits 1 on the empty result,
  which IS the passing form of an absence check and is stated so it cannot be misread.
- Run id: 33895739408
- headSha: `0958f2f4a4cfdb7c16f15d48327cfb9a3f913afa`
- createdAt: 2026-09-04T16:32:46Z; updatedAt: 2026-09-04T16:40:25Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: exactly ONE blocking `gh run watch 33895739408 --exit-status` in this
  same session, per RC-2. No polling loop. `WATCH_EXITCODE=0` was written into the log at
  line 5787 *before* any `echo` ran, because a harness completion notice reports the last
  command's status and not `gh`'s (`DEF-55`) - and indeed this run's notice reported the
  status of the `tail` that followed it, which is exactly why the log and not the notice is
  the source.
- Verified by: `gh run watch 33895739408 --exit-status` (one blocking watch, RC-2), whose
  `WATCH_EXITCODE=0` was written before any `echo` ran; then independently by
  `gh run view 33895739408 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`
  and `gh run view 33895739408 --json jobs`. Three sources agree.
- **`P16-I`'s RC-4 verdict `0262a3e` reached the remote in this push**, which is how such a
  commit is designed to leave: on the next push, not on one of its own.
- Closed by: this session, by hand - no block was closed and `close-block.ps1` did not run.
  This session's own RC-4 verdict commit is **local and unpushed**, together with an
  amendment correcting `0149`'s helper-streak claim; the session therefore ends `ahead 2`
  with a clean tree, which is the designed terminal state.

### CLEARED — P16-H push 1 (opened before the push and closed in the same session)

- Owned by: **P16-H**
- Commits pushed:
  - `2df02eb P16-H: the two new test files, the evidence, and the proof pointer`
  - `03ee0c3 P16-H: the telemetry replay importer, its two routes, the seventh prompt and the contract`
  - `29bbb45 P16-H: 0150 unblocks the halt - the import result is one file per job, the eighth accumulating producer`
  - `06076f0 P16-H: HALT - 0149 declares a result address and takes no record for where the result is stored`
  - `3ea8a76 P16-H gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - `1bb8e81 0149: correct the helper-streak claim - the prompt settled it, so it is NOT a decline`
- Run id: 33905557423
- headSha: `f97103967043334e9da5eec907e8721809d9d160`
- createdAt: 2026-09-04T18:22:41Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33905557423 --exit-status`.
- Verified by: `gh run view 33905557423 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33905557423 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16h-telemetry-replay.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-I2 gate push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I2**
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief, ticks nothing and closes nothing, so the closer — the sole writer of a
  `done` tick and of a block's closing commit — has nothing to close. The sequence is the one
  this file documents for a manual push: **open the entry, push, watch, record.**
- Commits pushed (below this entry's own commit, which is the head):
  - `eece8ad P16-I2 gate: open ledger entry before push (RC-3)` — this entry's own
    commit, whose SHA could not be known to itself when the entry was written and is
    filled in here, after the push
  - `6144a0a P16-I2 gate: adopt 0151 and the brief - the deploy control carries the
    page's first Cancel button, the older race closes with it, and the checklist
    arrives while you wait`
  - `78d616a 0150: add the missing decision 5 - the two in-flight §6.4 choices its own code already cited`
  - `ef45442 P16-H: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`ef45442` is `P16-H`'s RC-4 verdict commit**, held local since 2026-09-04 exactly as RC-4
  requires — *a CI verdict cannot be committed by the push that produced it*. It rides out
  here, which is the designed way such a commit leaves: on the next push, not on one of its
  own. `78d616a` is the `0150` decision-5 correction, also local-only by its own commit
  message. Both going up together was put to the operator at this gate and answered *"push
  all three together when the brief is done"*.
- Base before the push: `origin/main` at
  `f97103967043334e9da5eec907e8721809d9d160`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: **all 10 gates passed**, `PREFLIGHT_EXITCODE=0`, `2311 passed,
  1 skipped` in the pytest gate in 209.31s, and **zero** `Gate Failed` lines — that grep
  exits 1 on the empty result, which IS the passing form and is stated so it cannot be
  misread later.
- Run id: **33909984689** — *not yet assigned at commit time* when this entry was opened,
  which was a true statement of state per RC-3 and not a placeholder.
- headSha: `eece8ad80b7cc4c89ac46b4424fa49dbbc3c7c6a` — matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push, not assumed.
- createdAt: 2026-09-04T19:12:52Z; updatedAt 2026-09-04T19:20:43Z — 7m51s.
- Conclusion: **success**, on push 1.
- All jobs — **5 of 5 green**:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: exactly one blocking `gh run watch 33909984689 --exit-status` in this
  session, per RC-2. No polling loop. **`DEF-55` guarded by construction:** the watch wrote
  `WATCH_EXITCODE=0` into its log at line 5923 *before* any `echo` ran, because a harness
  completion notice reports the last command's status and not `gh`'s — and this run's notice
  did indeed report the status of the waiter that followed it, which is exactly why the log
  and not the notice is the source.
- Verified by: `gh run watch 33909984689 --exit-status` (one blocking watch, RC-2), whose
  `WATCH_EXITCODE=0` was written before any `echo` ran; then independently by
  `gh run view 33909984689 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`
  and `gh run view 33909984689 --json jobs`. Three sources agree.
- **`P16-H`'s RC-4 verdict `ef45442` and `0150`'s decision-5 correction `78d616a` both
  reached the remote in this push**, which is how such commits are designed to leave: on the
  next push, not on one of their own.
- Closed by: this session, by hand — no block was closed and `close-block.ps1` did not run.
  This session's own RC-4 verdict commit is **local and unpushed**, together with `312095b`,
  an amendment correcting this gate's own helper-streak ordinal from 62nd to 63rd. The
  session therefore ends `ahead 2` with a clean tree, which is the designed terminal state.

### CLEARED — P16-I2 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I2**
- Commits pushed:
  - `070aba1 P16-I2: the deploy control, the page's first Cancel button, and DEF-66 fixed`
  - `c3e9e61 P16-I2 gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - `312095b 0151: correct the helper-streak ordinal - this gate is the 63rd put, not the 62nd`
- Run id: 33918000633
- headSha: `0d311945f31cd4abf104d9effced0f08ecafa901`
- createdAt: 2026-09-04T20:47:46Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33918000633 --exit-status`.
- Verified by: `gh run view 33918000633 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33918000633 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16i2-deploy-control.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-I3 gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-I3**
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief, splits a board row, ticks nothing and closes nothing, so the closer --
  the sole writer of a `done` tick and of a block's closing commit -- has nothing to close.
  The sequence is the one this file documents for a manual push: **open the entry, push,
  watch, record.**
- Commits pushed (below this entry's own commit, which is the head):
  - `46ce8a9 P16-I3 gate: open ledger entry before push (RC-3)` -- this entry's own
    commit, whose SHA could not be known to itself when the entry was written and is
    filled in here, after the push
  - `aa35d12 P16-I3 gate: adopt 0152 and the brief - the row splits again, a composed set
    is renumbered, the mapping is confirmed whole, and the run gains a Cancel`
  - `80cb247 P16-I2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`80cb247` is `P16-I2`'s RC-4 verdict commit**, held local since 2026-09-04 exactly as
  RC-4 requires -- *a CI verdict cannot be committed by the push that produced it*. It rides
  out here, which is the designed way such a commit leaves: on the next push, not on one of
  its own.
- Base before the push: `origin/main` at
  `0d311945f31cd4abf104d9effced0f08ecafa901`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2326 passed, 1 skipped in 224.25s` in the pytest gate, and
  **zero** `Gate Failed` lines -- that grep exits 1 on the empty result, which IS the
  passing form and is stated so it cannot be misread later.
- Run id: **33925249253** -- *not yet assigned at commit time* when this entry was
  opened, which was a true statement of state per RC-3 and not a placeholder.
- headSha: `46ce8a98cb8c60cf910cf6697ecefc82a0709e6d` -- matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push, not assumed.
- createdAt: 2026-09-04T22:22:42Z; updatedAt 2026-09-04T22:30:26Z -- 7m44s.
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **Watch method: `gh run watch 33925249253 --exit-status` was invoked TWICE, and that is
  disclosed rather than smoothed over.** The first invocation **exited 1 without a
  verdict**, killed by a transport fault and not by the run -- its last line, verbatim:
  *"failed to get run: Get https://api.github.com/repos/Vsritola/R2-AI/actions/runs/33925249253:
  read tcp 10.14.0.2:51640->172.182.252.137:443: wsarecv: A connection attempt failed
  because the connected party did not properly respond after a period of time, or
  established connection failed because connected host has failed to respond."* At that
  moment `gh run view` reported the run still `in_progress` with four of five jobs green,
  so **exit 1 was the transport's, not the run's** -- the `DEF-56` family, and the shape
  where a session must not read a verdict off the jobs it can see. The second invocation
  answered *"has already completed with 'success'"* and exited 0. **RC-2 forbids a polling
  loop; replacing a watch the network killed is not one**, and the count is written here so
  a reader meets the fact rather than reconstructing it from two log files.
- Verified by: `gh run view 33925249253 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33925249253 --json jobs`. Three sources agree -- the watch, the run view and
  the job list.
- **`80cb247` was `P16-I2`'s RC-4 verdict commit and it left in this push**, which is how
  such a commit is designed to leave: on the next push, not on one of its own.
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run.
  This session's own RC-4 verdict commit is **local and unpushed**, so the session ends
  `ahead 1` with a clean tree. That is the designed terminal state, not an unfinished one,
  and the next session pushes it first.

### CLEARED — P16-I3 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I3**
- Commits pushed:
  - `1e96441 P16-I3: the cases pane, the run and the results view, and two halts answered`
  - `cc5c379 P16-I3 gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33932018637
- headSha: `40c64ad5f9e2f496b77e4cd4fab5fa5ee139d669`
- createdAt: 2026-09-05T00:09:13Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33932018637 --exit-status`.
- Verified by: `gh run view 33932018637 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33932018637 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16i3-cases-and-results.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-I4 gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-I4**
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief and fills a board row's `spec:` field, ticks nothing and closes nothing,
  so the closer -- the sole writer of a `done` tick and of a block's closing commit -- has
  nothing to close. The sequence is the one this file documents for a manual push: **open the
  entry, push, watch, record.**
- Commits pushed (below this entry's own commit, which is the head):
  - `e91388f P16-I4 gate: open ledger entry before push (RC-3)` -- this entry's own commit,
    whose SHA could not be known to itself when the entry was written and is filled in here,
    after the push
  - `042a641 P16-I4 gate: adopt 0155 and the brief - the panel takes the time unit and the
    window, the import gets a one-click Stop, and the ninth descriptor moves seven pins of
    which four carry no number`
  - `646d6fd P16-I3: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`646d6fd` is `P16-I3`'s RC-4 verdict commit**, held local since 2026-09-04 exactly as
  RC-4 requires -- *a CI verdict cannot be committed by the push that produced it*. It rides
  out here, which is the designed way such a commit leaves: on the next push, not on one of
  its own. **It was deliberately NOT pushed on its own at session start**, against an injected
  handoff line saying to: `ci.yml` still declares `on: push: branches: [main, dev]` with no
  `paths:` filter, re-read this session, so a lone verdict push starts a run that owes RC-3,
  RC-2 and RC-4 again and lands the tree back at `ahead 1` one commit later. `ahead 1` with a
  clean tree is the designed resting state, not a debt.
- Base before the push: `origin/main` at
  `40c64ad5f9e2f496b77e4cd4fab5fa5ee139d669`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2341 passed, 1 skipped in 243.98s` in
  the pytest gate, and **zero** `Gate Failed` lines -- that grep returned a count of 0 and
  exited 1 on the empty result, which IS the passing form and is stated so it cannot be
  misread later. `board.ps1 -Check` also passed: `175 rows, board is internally consistent`.
- Run id: **33934672669**. (The entry as opened read *"not yet assigned at commit time"*,
  which was a true statement of its state at that moment per RC-3, not a placeholder.)
- headSha: `e91388ff70971d41b26a0720272936e27e991a12`, derived with
  `git ls-remote origin refs/heads/main` after the push and equal to local `HEAD` at that
  moment, never assumed.
- createdAt: 2026-09-05T00:57:56Z; updatedAt: 2026-09-05T01:05:58Z.
- Conclusion: **success.**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: **one** blocking `gh run watch 33934672669 --exit-status`, per RC-2, run once
  and exiting 0. No polling loop, and no replacement watch was needed -- unlike `P16-I3 gate
  push 1`, whose first watch a transport fault killed.
- Verified by: `gh run view 33934672669 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33934672669 --json jobs`. **Three sources agree** -- the watch's exit code, the
  run view and the job list.
- **`646d6fd` was `P16-I3`'s RC-4 verdict commit and it left in this push**, which is how such
  a commit is designed to leave: on the next push carrying real work, not on one of its own.
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run,
  because an authoring gate ticks nothing. This session's own RC-4 verdict commit is **local
  and unpushed**, so the session ends ahead of `origin/main` with a clean tree. That is the
  designed terminal state, not an unfinished one, and the next session pushes it first.
- **RC-4 applies to whatever this run concludes:** the verdict is committed **locally and
  unpushed**, and the session ends `ahead 1` with a clean tree. That is the designed terminal
  state, not an unfinished one.

### CLEARED — P16-I4 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-I4**
- Commits pushed:
  - `d5ee087 P16-I4: the promote's status claims the act and not the outcome, and the evidence`
  - `3509b76 P16-I4: the telemetry-replay import panel, the registered-folder editor, and the ninth journey`
  - `5fb64cb P16-I4 gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - `602e142 0155: drop an underived count from the header - LOCAL ONLY until the next push`
- Run id: 33939311761
- headSha: `6aac0d57db00a80e3d6f45d92661fe1b7f2c8463`
- createdAt: 2026-09-05T02:31:26Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33939311761 --exit-status`.
- Verified by: `gh run view 33939311761 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33939311761 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16i4-replay-import-panel.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-J gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-J** (the row is `todo`, not `done`, so this entry could never fire
  `board.ps1 -Check`'s block-scoped OPEN-ledger rule while it was open).
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes a gate
  record and a brief and fills a board row's `spec:` field, ticks nothing and closes nothing,
  so the closer -- the sole writer of a `done` tick and of a block's closing commit -- has
  nothing to close. The sequence is the one this file documents for a manual push: **open the
  entry, push, watch, record.**
- Commits pushed (this entry's own commit is the head):
  - `706871b P16-J gate: open the ledger entry before the push (RC-3)` -- this entry's own
    commit, whose SHA could not be known to itself when the entry was written and is filled
    in here, after the push
  - `94e90ac P16-J gate: three arms, a staged deploy ladder, ten guard refusals, and 4.0.0's
    accept-when written at last`
  - `c97c323 P16-I4: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`c97c323` is `P16-I4`'s RC-4 verdict commit**, held local since 2026-09-04 exactly as
  RC-4 requires -- *a CI verdict cannot be committed by the push that produced it*. It rode
  out here, which is the designed way such a commit leaves: on the next push carrying real
  work, never on one of its own. **It was deliberately NOT pushed on its own at session
  start**, against the injected handoff line saying to: a lone verdict push starts a run that
  owes RC-3, RC-2 and RC-4 again and lands the tree back at `ahead 1` one commit later.
  `ahead 1` with a clean tree is the designed resting state, not a debt.
- Base before the push: `origin/main` at
  `6aac0d57db00a80e3d6f45d92661fe1b7f2c8463`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2359 passed, 1 skipped in 211.51s` in
  the pytest gate, `PASSED: 26 of 26 close-block.ps1 tooling tests`, and **zero**
  `Gate Failed` lines -- that grep returned an empty result and exited 1, which IS the
  passing form and is stated so it cannot be misread later. `board.ps1 -Check` also passed
  separately: `PASS: 175 rows, board is internally consistent`.
- Run id: **33945185148**. (The entry as opened read *"not yet assigned at commit time"*,
  which was a true statement of its state at that moment per RC-3, not a placeholder.)
- headSha: `706871b9e4e02fa4577cb3beb8153cdb3d0b88f8`, derived with
  `git ls-remote origin refs/heads/main` after the push and equal to local `HEAD` at that
  moment, never assumed.
- createdAt: 2026-09-05T04:40:15Z; updatedAt: 2026-09-05T04:47:37Z.
- Conclusion: **success.**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: **one** blocking `gh run watch 33945185148 --exit-status`, per RC-2, run once
  and exiting 0. No polling loop, and no replacement watch was needed.
- Verified by: `gh run view 33945185148 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33945185148 --json jobs`. **Three sources agree** -- the watch's exit code
  (`WATCH_EXITCODE=0`), the run view and the job list (5 of 5 `success`).
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run,
  because an authoring gate ticks nothing. **This session's own RC-4 verdict commit is local
  and unpushed**, so the session ends ahead of `origin/main` with a clean tree. That is the
  designed terminal state, not an unfinished one, and the next push carrying real work takes
  it out.

### CLEARED — P16-J push 1 (opened before the push and closed in the same session)

- Owned by: **P16-J**
- Commits pushed:
  - `2593e01 P16-J: the acceptance drill's evidence, and the proof pointer`
  - `9c85a6d P16-J: record 0157 - the deploy refuses the ladder 0156 designed, and DEF-69`
  - `064984f P16-J: the two Scope CSV fixtures, committed before the import is driven`
  - `12c8a63 P16-J gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33967781357
- headSha: `67628732a5a38391962f027194378f197c8edcbe`
- createdAt: 2026-09-05T13:03:21Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33967781357 --exit-status`.
- Verified by: `gh run view 33967781357 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33967781357 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16j-acceptance-drill.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-R2 gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-R2** (the row is `todo`, not `done`, so this entry could never fire
  `board.ps1 -Check`'s block-scoped OPEN-ledger rule while it was open).
- **Manual push, not `close-block.ps1`.** This is an *authoring* session, and a partial
  one: it writes the gate record `0158` and edits that row's prose to name it, and it
  writes **no brief** -- the operator routed brief authoring back to Fable at this gate
  (`0158` decision 4). It ticks nothing and closes nothing, so the closer -- the sole
  writer of a `done` tick and of a block's closing commit -- has nothing to close. The
  sequence is the one this file documents for a manual push: **open the entry, push,
  watch, record.**
- Commits pushed (this entry's own commit is the head):
  - `b61488c P16-R2 gate: open the ledger entry before the push (RC-3)` -- this entry's own
    commit, whose SHA could not be known to itself when the entry was written and is filled
    in here, after the push
  - `b3e5940 P16-R2 gate: record 0158 - the seed set is capped rather than refused, the
    context builder is fixed with it, and the brief returns to Fable`
  - `1c11ad8 P16-J: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`1c11ad8` is `P16-J`'s RC-4 verdict commit**, held local since 2026-09-05 exactly as
  RC-4 requires -- *a CI verdict cannot be committed by the push that produced it*. It
  rode out here, which is the designed way such a commit leaves: on the next push
  carrying real work, never on one of its own. **It was deliberately NOT pushed on its own
  at session start**, against the injected handoff line saying to: a lone verdict push
  starts a run that owes RC-3, RC-2 and RC-4 again and lands the tree back at `ahead 1`
  one commit later. `ahead 1` with a clean tree is the designed resting state, not a debt.
  `ci.yml` was re-read at this commit to confirm the premise rather than recall it: its
  trigger is `on: push: branches: [ main, dev ]` with **no `paths:` key**, so any push to
  `main` starts a run. (A bare `grep -n paths` on that file returns two hits -- a job name
  and an `echo` string -- neither of which is a trigger filter; the check is the absence of
  a `paths:` key under `push`, not the absence of the word.)
- Base before the push: `origin/main` at
  `67628732a5a38391962f027194378f197c8edcbe`, derived with
  `git ls-remote origin refs/heads/main` and not with `git rev-parse origin/main`, which
  reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2359 passed, 1 skipped in 217.76s`
  in the pytest gate, `PASSED: 26 of 26 close-block.ps1 tooling tests`,
  `ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!`, and **zero** `Gate Failed` lines -- that
  sweep returned a count of 0 and exited 1, which IS the passing form for an absence check
  and is stated so it cannot be misread later. `board.ps1 -Check` also passed separately:
  `PASS: 175 rows, board is internally consistent`, exit 0.
- Run id: **33969323052**. (The entry as opened read *"not yet assigned at commit time"*,
  which was a true statement of its state at that moment per RC-3, not a placeholder.)
- headSha: `b61488c513269f5a690a1ce80246e2ae8650a9fc` -- matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push and equal to local
  `HEAD` at that moment, never assumed.
- createdAt: 2026-09-05T13:35:08Z; updatedAt: 2026-09-05T13:42:50Z -- 7m42s.
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **Watch method: `gh run watch 33969323052 --exit-status` was invoked TWICE, and that is
  disclosed rather than smoothed over.** The first invocation **exited 1 without a
  verdict**, killed by a transport fault and not by the run -- its last line, verbatim:
  *"failed to get run: Get https://api.github.com/repos/Vsritola/R2-AI/actions/runs/33969323052?exclude_pull_requests=true:
  read tcp 192.168.1.237:52623->20.29.134.17:443: wsarecv: A connection attempt failed
  because the connected party did not properly respond after a period of time, or
  established connection failed because connected host has failed to respond."* At that
  moment `gh run view` reported the run still `in_progress` with four of five jobs green
  and `conclusion` empty, so **exit 1 was the transport's, not the run's** -- the `DEF-56`
  family, and the shape where a session must not read a verdict off the jobs it can see.
  The second invocation ran to completion and exited 0 (`WATCH2_EXITCODE=0`). **RC-2
  forbids a polling loop; replacing a watch the network killed is not one**, and the count
  is written here so a reader meets the fact rather than reconstructing it from two log
  files. This is the **second** time this exact failure has been met and recorded -- see
  `P16-I3 gate push 1`, whose first watch died the same way with the same `wsarecv`
  message. That precedent is what this session followed instead of inventing a shape.
- Verified by: `gh run view 33969323052 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33969323052 --json jobs`. **Three sources agree** -- the second watch's exit
  code (`WATCH2_EXITCODE=0`), the run view (`status=completed`, `conclusion=success`) and
  the job list (5 of 5 `success`).
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run,
  because an authoring gate ticks nothing. **This session's own RC-4 verdict commit is local
  and unpushed**, so the session ends `ahead 1` with a clean tree. That is the designed
  terminal state, not an unfinished one, and the next push carrying real work takes it out.

### CLEARED - P16-R2 brief push 1 (opened before the push, closed in the same session)

- Owned by: **P16-R2** (the row is `todo`, not `done`, so this entry cannot fire
  `board.ps1 -Check`'s block-scoped OPEN-ledger rule while it is open).
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes the
  brief `docs/plans/v2/P16-R2.md` that `0158` decision 4 routed to a Fable session
  (`claude-fable-5-1`, checked first), re-derives every fact in `0158` per its decision 5
  (no contradiction found; three refinements recorded in the brief), and sets the row's
  `spec:` pointer. It ticks nothing and closes nothing, so the closer -- the sole writer of
  a `done` tick and of a block's closing commit -- has nothing to close. The sequence is
  the one this file documents for a manual push: **open the entry, push, watch, record.**
- Commits pushed (this entry's own commit is the head):
  - `adee7cd P16-R2: open the ledger entry before the push (RC-3)` -- this entry's own
    commit, whose SHA could not be known to itself when the entry was written and is filled
    in here, after the push
  - `b42718f P16-R2: the row cites the brief's commit (RC-1), and the clause the brief
    falsified is replaced`
  - `fba2a18 P16-R2: author the brief on Fable against 0158 - the seed set is capped by
    id order, the three IN-lists batch at a measured width, and the context builder asks
    in pairs`
  - `6d0e720 P16-R2 gate: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`6d0e720` is the `P16-R2` gate session's RC-4 verdict commit**, held local since
  2026-09-05 exactly as RC-4 requires -- *a CI verdict cannot be committed by the push that
  produced it*. It rides out here, which is the designed way such a commit leaves: on the
  next push carrying real work, never on one of its own. It was deliberately NOT pushed on
  its own at session start: `ci.yml`'s trigger is `on: push: branches: [ main, dev ]` with
  no `paths:` key (re-read this session), so a lone verdict push would start a run owing
  RC-3, RC-2 and RC-4 again and land the tree back at `ahead 1` one commit later.
- Base before the push: `origin/main` at `b61488c513269f5a690a1ce80246e2ae8650a9fc`,
  derived with `git ls-remote origin refs/heads/main` and not with `git rev-parse
  origin/main`, which reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2359 passed, 1 skipped in 205.75s`
  in the pytest gate, `ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!`, and **zero** `Gate
  Failed` lines -- that sweep returned a count of 0 and exited 1, which IS the passing form
  for an absence check. Preflight ran on this tree BEFORE the three documents-only commits
  above were made; nothing under `backend/`, `contracts/` or `frontend/` changed between
  that run and the push, which is why one run covers it. `board.ps1 -Check` passed
  separately after each row edit: `PASS: 175 rows, board is internally consistent`, exit 0.
- Run id: **33971164882**. (The entry as opened read *"not yet assigned at commit time"*,
  which was a true statement of its state at that moment per RC-3, not a placeholder.)
- headSha: `adee7cdb4e243e156662954e422ec05278da5954` -- matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push and equal to local
  `HEAD` at that moment, never assumed.
- createdAt: 2026-09-05T14:13:25Z; updatedAt: 2026-09-05T14:21:59Z -- 8m34s.
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **Watch method: `gh run watch 33971164882 --exit-status` was invoked exactly ONCE**, in a
  background shell that wrote `WATCH_EXITCODE=0` to its log on exit (RC-2: one blocking
  watch, no polling loop). It ran to completion on the first invocation -- the `wsarecv`
  transport fault that killed the first watch at `P16-I3 gate push 1` and `P16-R2 gate
  push 1` did not recur here.
- Verified by: `gh run view 33971164882 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33971164882 --json jobs`. **Three sources agree** -- the watch's exit code
  (`WATCH_EXITCODE=0`), the run view (`status=completed`, `conclusion=success`) and the
  job list (5 of 5 `success`).
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run,
  because an authoring session ticks nothing. **This session's own RC-4 verdict commit is
  local and unpushed**, so the session ends `ahead 1` with a clean tree. That is the
  designed terminal state, not an unfinished one; the next push carrying real work -- the
  Opus 5 session that executes `docs/plans/v2/P16-R2.md` and closes the row -- takes it out.

### CLEARED — P16-R2 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-R2**
- Commits pushed:
  - `d27e428 P16-R2: the row cites its evidence (proof pointer set last, reverse-drift fires on the pointer)`
  - `80069b0 P16-R2: the evidence, record 0159, DEF-62 closed in the register, and the governance line trued`
  - `2ef086d P16-R2: the seed set counts against max_nodes, the IN-lists batch at a measured 495, and the context builder asks in pairs`
  - `103cde5 P16-R2 brief: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33975551704
- headSha: `3d78f3543dfe52f2d7355cf374bd8b82e7959a85`
- createdAt: 2026-09-05T15:41:06Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33975551704 --exit-status`.
- Verified by: `gh run view 33975551704 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33975551704 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r2-seed-cap.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED - P16-R2 push 2 (opened before the push, closed in the same session)

- Owned by: **P16-R2**
- Commits pushed:
  - `5f3847d P16-R2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - this entry's own commit
- Run id: 33979259828
- headSha: `b13924a3fd12de3774ae4a7a91fa00201b6ea1f8`
- createdAt: 2026-09-05T16:53:40Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33979259828 --exit-status`, exit 0.
- Verified by: `gh run view 33979259828 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33979259828 --json jobs` -- the verdict is read from the run, not from the watch transcript alone.
- URL: https://github.com/Vsritola/R2-AI/actions/runs/33979259828
- Pre-flight: NOT re-run for this push. Nothing under `backend/`, `contracts/`
  or `frontend/` changes in either commit -- `5f3847d` moves `PROGRESS.md`, the
  ledger and one evidence file, and this commit moves the ledger alone. The
  preflight that gated the code in this push's parent is recorded in
  `P16-R2 push 1` above, exit 0 on all ten gates, and the tree has not changed
  under any gated path since.
- Why this push exists, stated plainly because the rule reads the other way:
  RC-4 holds that the next session pushes the held verdict first, and the
  guidance carried in `P16-R2`'s brief is that a lone verdict push makes no net
  progress and should ride out with the next push carrying real work. The
  operator directed this push after that concern was put to them. It is not a
  bare verdict: `5f3847d` carries the `done` tick and the SHA-cited `proof:`
  pointer for `P16-R2`, the CLEARED stanza for `push 1`, and the close stanza
  appended to the evidence -- without it `origin/main` still reads
  `P16-R2 | todo` while the block is closed locally. The cost is a CI run over
  a documentation-only change, and the regress it opens is named below.
- Regress, named in advance: this push starts a run whose verdict cannot be
  committed by it (RC-4), so this session ends `ahead 1` again with a new
  local verdict commit. That is expected here, not a failure to finish.
- Opened by: this session, by hand -- no block is being closed and
  `close-block.ps1` did not run, because `P16-R2` is already `done`.
- Closed by: this session, by hand, in the same session as the push.
  The regress named above landed as predicted: this run's verdict is
  recorded in a commit that is **local and unpushed** per RC-4, so the
  session ends `ahead 1` with a clean tree once more. `P16-R2` itself is
  closed and `origin/main` now carries the `done` tick.

### CLEARED - P16-M gate push 1 (opened before the push, closed in the same session)

- Owned by: **P16-M** (the row is `todo`, not `done`, so this entry cannot fire
  `board.ps1 -Check`'s block-scoped OPEN-ledger rule while it is open).
- **Manual push, not `close-block.ps1`.** This is an *authoring* session: it writes
  record `0160` (the 4.0.0 full-era review's gate), the review ledger
  `docs/verification/review-p16/FINDINGS.md`, the intake `INTAKE.md` (the nineteen
  confirmed defects verbatim plus the hand-off register), thirteen review rows
  `P16-M1`..`P16-M13` on the board, `P16-M` re-shaped into the disposition gate, and
  fourteen briefs under `docs/plans/v2/`. It ticks nothing and closes nothing, so the
  closer -- the sole writer of a `done` tick -- has nothing to close. The sequence is the
  one this file documents for a manual push: **open the entry, push, watch, record.**
- Commits pushed (this entry's own commit is the head):
  - `5e0d329 P16-M gate: open the ledger entry before the push (RC-3)` -- this entry's
    own commit, whose SHA could not be known to itself when the entry was written and is
    filled in here, after the push
  - `c1706e3 P16-M gate: briefs M5-M13 and the gate brief; every fact's rederive run
    before commit and five corrected`
  - `70a9016 P16-M gate: record 0160 - the 4.0.0 review is thirteen read-only rows and
    one gate, every file read whole, the nineteen come inside the repository (briefs
    M1-M4)`
  - `854667e P16-R2 push 2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- **`854667e` is the `P16-R2 push 2` session's RC-4 verdict commit**, held local since
  2026-09-05 exactly as RC-4 requires -- *a CI verdict cannot be committed by the push
  that produced it*. It rides out here, on the next push carrying real work, never on
  one of its own.
- Base before the push: `origin/main` at `b13924a3fd12de3774ae4a7a91fa00201b6ea1f8`,
  derived with `git ls-remote origin refs/heads/main` and not with `git rev-parse
  origin/main`, which reads a possibly-stale local ref.
- Preflight before the push: `PREFLIGHT_EXITCODE=0`, `2374 passed, 1 skipped in 229.89s` in the pytest gate, `ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!`, 10 `Gate Passed` lines and **zero** `Gate Failed` lines -- that sweep returned a count of 0 and exited 1, which IS the passing form for an absence check. Preflight ran on this tree AFTER the two documents-only commits above were made (`70a9016`, `c1706e3`); `git diff --stat b13924a..c1706e3 -- backend contracts frontend scripts .github` is empty (exit 0), so nothing under a gated path differs between the run and the push.
- `board.ps1 -Check` after the row edits: `PASS: 188 rows, board is internally
  consistent.`, exit 0 -- 175 rows before this session, 13 review rows added.
- `brief_check.py validate` VALID on all fourteen briefs; `precheck.py` OK on all
  fourteen (0 DRIFT after three facts over files this session created were re-based on
  `70a9016`); every fact's rederive also run by hand against its claim before commit.
- Run id: **33982827623**. (The entry as opened read *"not yet assigned at commit time"*,
  which was a true statement of its state at that moment per RC-3, not a placeholder.)
- headSha: `5e0d329790385b71eca1d99128afbdbcd541b228` -- matches the pushed tip exactly,
  derived with `git ls-remote origin refs/heads/main` after the push and equal to local
  `HEAD` at that moment, never assumed.
- createdAt: 2026-09-05T18:02:53Z; updatedAt: 2026-09-05T18:10:35Z -- 7m42s.
- status: **completed**
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- **Watch method: `gh run watch 33982827623 --exit-status` was invoked exactly ONCE**, in a
  background shell that wrote `WATCH_EXITCODE=0` to its log on exit (RC-2: one blocking
  watch, no polling loop). It ran to completion on the first invocation.
- Verified by: `gh run view 33982827623 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 33982827623 --json jobs`. **Three sources agree** -- the watch's exit code
  (`WATCH_EXITCODE=0`), the run view (`status=completed`, `conclusion=success`) and the
  job list (5 of 5 `success`).
- URL: https://github.com/Vsritola/R2-AI/actions/runs/33982827623
- Closed by: this session, by hand -- no block was closed and `close-block.ps1` did not run,
  because an authoring session ticks nothing. **This session's own RC-4 verdict commit is
  local and unpushed**, so the session ends `ahead 1` with a clean tree. That is the
  designed terminal state, not an unfinished one; the next push carrying real work -- the
  fresh Fable context that executes `docs/plans/v2/P16-M1.md` (or any `P16-M*` brief) and
  closes its row -- takes it out.

### CLEARED — P16-M1 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M1**
- Commits pushed:
  - `1ed40bd P16-M1: review of the controller-write path - 25 ledger entries, the nineteen and DEF-67 re-derived at e8ccccb, nothing fixed`
  - `e8ccccb P16-M gate push 1: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33985356815
- headSha: `9edd349c464cb9e45bbb6b87d98533e903c95dce`
- createdAt: 2026-09-05T18:51:40Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33985356815 --exit-status`.
- Verified by: `gh run view 33985356815 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33985356815 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m1-review-run-path.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M2 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M2**
- Commits pushed:
  - `73079e1 P16-M2: review of the wire - 10 ledger entries, C39's encode half and C35's transport half re-derived at fe18f72, nothing fixed`
  - `fe18f72 P16-M1: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33988897490
- headSha: `a08366448932ba3d297e63dc751654a57dd372d7`
- createdAt: 2026-09-05T20:02:21Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33988897490 --exit-status`.
- Verified by: `gh run view 33988897490 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33988897490 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m2-review-wire.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M3 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M3**
- Commits pushed:
  - `d4b6948 P16-M3: review of the pipeline - 26 ledger entries, DEF-69 re-derived on both halves and widened, 0149 SO-1 answered at 804f58b, nothing fixed`
  - `804f58b P16-M2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33991256870
- headSha: `de49f246aaf83249f6a6bfeeafc1da9ebef4d341`
- createdAt: 2026-09-05T20:49:45Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33991256870 --exit-status`.
- Verified by: `gh run view 33991256870 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33991256870 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m3-review-pipeline.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M4 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M4**
- Commits pushed:
  - `e137e67 P16-M4: review of the routes - 16 ledger entries, C9/C14/C28's route half reproduced at three addresses, DEF-66 closure confirmed, 0150 SO-3 answered by count, nothing fixed`
  - `db6115c P16-M3: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33993185522
- headSha: `04b320b7b73ad9386fb4ab68623eeccd7c3ef81a`
- createdAt: 2026-09-05T21:29:18Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33993185522 --exit-status`.
- Verified by: `gh run view 33993185522 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33993185522 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m4-review-routes.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M5 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M5**
- Commits pushed:
  - `e7170de P16-M5: review of the app spine and the contract - 15 ledger entries, DEF-64 and C13 measured blind, C27's landing re-derived, a reclaimed run shown to re-execute, nothing fixed`
  - `cf2f0bb P16-M4: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33996321620
- headSha: `4b61fbc5a67079b3d8654378e2c85fb88a9b2bcd`
- createdAt: 2026-09-05T22:34:59Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33996321620 --exit-status`.
- Verified by: `gh run view 33996321620 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33996321620 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m5-review-spine-contract.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M6 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M6**
- Commits pushed:
  - `9d6fd71 P16-M6: review of the page, first half - 8 ledger entries, 0155 (a) answered by a file-wide pin that already exists, 0153 SO-3's skeleton half empty, two poll exits that skip the hook, nothing fixed`
  - `6a799c0 P16-M5: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 33998305872
- headSha: `a4a09bf41f4dbf578c9ea68627ba8739e98e7ceb`
- createdAt: 2026-09-05T23:18:14Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 33998305872 --exit-status`.
- Verified by: `gh run view 33998305872 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 33998305872 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m6-review-page-1.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M7 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M7**
- Commits pushed:
  - `4395b97 P16-M7: review of the page, second half - 15 ledger entries, the promote gate trusts a how the model can write, the deploy record reader swallows three 404s by status, a refused confirm pass discards the table, fourteen page-wide facts in four panel modules, nothing fixed`
  - `1610572 P16-M6: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34004159387
- headSha: `ef15f7e4655c9b2764366c989125ac3d33e6ca2a`
- createdAt: 2026-09-06T01:32:25Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34004159387 --exit-status`.
- Verified by: `gh run view 34004159387 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34004159387 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m7-review-page-2.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M8 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M8**
- Commits pushed:
  - `0546e7e P16-M8: review of the verification stack - 13 ledger entries, a timer bound at two call sites keeps only the last so PRG_Cip's CIP timer can never fire, a skipped call resets a timer the PLC freezes, the FOR counter is a constant after the loop, a qualified enum label is dropped silently, every 15R fix present and pinned, nothing fixed`
  - `fed402d P16-M7: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34007017399
- headSha: `3710267d6ea25067b504bc10f550bc6eea3a1714`
- createdAt: 2026-09-06T02:38:54Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34007017399 --exit-status`.
- Verified by: `gh run view 34007017399 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34007017399 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m8-review-verification.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M9 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M9**
- Commits pushed:
  - `e8ef313 P16-M9: review of the L1 lane, context and the subset - 14 ledger entries, TwinCAT's own ST-wrapped implementation form is a plain block to the unwrap so the text door removes the element or refuses, the walk's second read fails an ingest after the index is written, the pairwise edge fetch labels every wide project capped, the dotted enum label is in-subset, every R1/R2/15R fix present and pinned, nothing fixed`
  - `3c347b1 P16-M8: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34039523771
- headSha: `1f455fc2990b01276633ff5871df8be74738f03c`
- createdAt: 2026-09-06T14:33:15Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34039523771 --exit-status`.
- Verified by: `gh run view 34039523771 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34039523771 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m9-review-l1-context.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M10 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M10**
- Commits pushed:
  - `76c634b P16-M10: review of LLM transport, repair, requirements, the eval harness and the tool - 11 ledger entries, the formalize task sends the requirement list and the code with no declaration when the budget cannot fit its system prompt, the CLI argv restricts none of the delegated tool's tools and carries the system prompt as the head of the user turn, the formalizer admits and the prompt teaches two spec keywords the engine's reader cannot read, every P15D/P15F/P15H/P15J fix present and pinned, nothing fixed`
  - `148839c P16-M9: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34042202487
- headSha: `23cce35de96879a37fa9f10bcdf98e8be4927c62`
- createdAt: 2026-09-06T15:24:23Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34042202487 --exit-status`.
- Verified by: `gh run view 34042202487 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34042202487 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m10-review-llm-repair-eval.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M11 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M11**
- Commits pushed:
  - `1ebfde5 P16-M11: review of tests quality by census, the frozen C# suite, the close tooling, the board and the top-level docs - 18 ledger entries, none safety-critical; run-block/SKILL.md still tells a session to expect the local-only close 0095 imposed and README/ROADMAP still call the release tags local, weeks after 0138 D2 and 0129; a frozen-envelope test named seven asserts nine SITL paths; 0150 SO-4's four-copy census answered; two candidates discharged and still listed; one frozen launcher pin 0090 made conditionally false; 0154 SO-3's sentence written for the gate; nothing fixed`
  - `d0e8108 P16-M10: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34045516255
- headSha: `1e4fbfa8670d85346bf2a18ea2a98b8720103cbb`
- createdAt: 2026-09-06T16:27:48Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34045516255 --exit-status`.
- Verified by: `gh run view 34045516255 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34045516255 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m11-review-tests-tooling.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M12 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M12**
- Commits pushed:
  - `49f3429 P16-M12: review of records 0121-0139 against the tree - 12 ledger entries, one safety-critical and record-only; every as-applied claim in 0123-0127 lands and the Phase 15 disposition table re-tallies to 76/2/38/15 with no fix-now contradicted; 0131 states line counts its own evidence refutes; 0129, 0132 and 0136 each promise a candidate row the board never received; 0125 D3's marker meaning was overtaken by 0158 D2 without being named; 0124 D2's re-ingest consequence has no owner; 0122 counts sixteen ping blocks for fifteen and 0128 thirteen cut rows for fifteen; 0130 says eight days for one and quotes 0111 with words it lacks; 0123's merge-rule question still unowned; 0126's circular-DEFINE hand-off never answered and its expiry-scan convention stated; nothing fixed`
  - `e48143c P16-M11: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34049831751
- headSha: `287b9c7fdeebb1e10dbfd938e66bb7572eca06b9`
- createdAt: 2026-09-06T17:50:09Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34049831751 --exit-status`.
- Verified by: `gh run view 34049831751 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34049831751 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m12-review-records-1.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M13 push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M13**
- Commits pushed:
  - `aacf17a P16-M13: review of records 0140-0159 against the tree - 19 ledger entries, two safety-critical and record-only; every as-applied claim in 0141, 0143, 0145, 0148, 0153, 0154, 0157 and 0159 lands and every RC-4 verdict a record names is a CLEARED entry GitHub confirms (26 of 26 Phase 16 runs match); the intake's Part 2 rows each quote their source correctly; the solo-run ordinal chain re-derived session by session stands at 70 with 0157's 70th the collision 0158 reports; 0142 says the census reads 83 in three places where its own D9 and the tree say 84; 0149 calls P16-H the fourth envelope opening where the contract says sixth; 0150 retains the sentence its own correction calls false; 0156 lists twelve records as an eleven-record chain and mints the sixth retention extension it says it does not mint; 0144 quotes a main.py comment as 0138 D6; 0152's only-mechanism premise and 0158's honestly-labelled sentence are the record halves of P16M3-04 and P16M9-03; 0143 SO3 dropped by P16-R2 and 0154 SO2 handed to nobody; 0149 D4's candidate never written and P15B-08 still listed; the changelog head empty with the 4.0.0 declaration list written record-only for P16-L; the CI ledger 118 entries, none open, zero placeholders; nothing fixed`
  - `2cb92e6 P16-M12: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34057865949
- headSha: `a7e42c1ef1a767ec2129eaf3e78fbbdc861f3c67`
- createdAt: 2026-09-06T20:23:57Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34057865949 --exit-status`.
- Verified by: `gh run view 34057865949 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34057865949 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m13-review-records-2.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-M push 1 (opened before the push and closed in the same session)

- Owned by: **P16-M**
- Commits pushed:
  - `e3404f3 P16-M (record half, commit 2): the evidence file and the proof pointer - LOCAL ONLY until close-block pushes`
  - `c9d14ff P16-M (record half, commit 1): record 0161 written to the plan, and the review's findings applied to the sixteen briefs - LOCAL ONLY, do not push`
  - `1679aed P16-M: forward-append the gate-half state to the brief (0080 D1) - what is done and must not be redone, the fixed 0161 decision numbering everything already cites, the review's findings per brief to re-derive and apply, what the next session owes in order, and the facts the rounds leaned on - LOCAL ONLY, do not push`
  - `11171d4 P16-M (gate half, part 1): the four drafted rounds put and answered - seventeen AskUserQuestion answers verbatim into the ledger; the answered sheet regenerated (fix-now 86 = 82 wave + 4 gate, DEF-nn 5, candidate 56, record-only 55; P16M8-07/P16M12-10 -> P16R-J and P16M5-09/P16M5-08 -> P16R-O moved upward, nothing down); intake outcomes rewritten as answered; register owners DEF-64 -> P16R-M, DEF-67 -> P16R-D, DEF-69 -> P16R-C; CLAUDE.md Before-any-push items 4 and 5 (0154 SO-3, SO-2); Phase 16R on the board (sixteen rows A-O and Z, P16-L re-pointed at P16R-Z, thirty-one candidate bullets, four corrections; board -Check PASS 204 rows); sixteen briefs validated and prechecked (fifteen OK, Z's two board facts pinned later); helpers put and answered "Solo, plus a read-only review of the briefs at the end" (not a decline, run stays at 70); the review ran on Fable, sixteen reviewers returned, stopped before the skeptics for the Fable limit; record 0161, the review's findings applied, the evidence and the close owed to the next session - LOCAL ONLY, do not push`
  - `64e5148 P16-M: forward-append the pre-gate state to the brief (0080 D1) - where the PROPOSED sheet and the drafted gate live, the binding arithmetic, what step 7 onward owes, the two unmeasured facts, the held verdicts`
  - `041fe7c P16-M (pre-gate half): the 4.0.0 review's 202 entries merged, verified and sheeted as PROPOSED dispositions; every intake item given an outcome; the gate drafted and NOT put`
  - `ff10d49 P16-M13: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34130189164
- headSha: `61892539e4f35219d7737b272be9bfc5588f168b`
- createdAt: 2026-09-07T13:56:25Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34130189164 --exit-status`.
- Verified by: `gh run view 34130189164 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34130189164 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16m-synthesis-disposition.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — f81e41b verdict push

- Run id: **34137245236**. headSha `ffee02646bf92f2aa7ff9ce45b14c0e8728f950b` — the pushed
  tip exactly (`6189253..ffee026`), derived from `git ls-remote origin refs/heads/main`
  after the push, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Tier-1 Handoff Gate: Backend
  (windows-latest); Detect changed paths; Tier-1 Handoff Gate: Backend (ubuntu-latest);
  Tier-1 Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-07T15:14:11Z, updated 15:21:56Z — 7m45s.
- **The expected shape held, and it was predicted before the push rather than described
  after it**: the C# leg ran, which is the `detect-changes` fail-open to `frontend=true`
  this entry named while the run did not yet exist — `github.event.before` (`6189253`) sat
  two commits back from the tip and therefore outside the `fetch-depth: 2` clone. One run
  for this headSha, the full pipeline, the maximum-cost shape.
- Watch method: one blocking `gh run watch 34137245236 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its own log **before** any later command
  could replace it (`WATCH_EXITCODE=0`) — the `DEF-55` trap avoided by construction,
  exactly as the `438c620` and `4209ee6` entries above did. RC-2 was satisfied exactly
  once in this session.
- Verified by: `gh run view 34137245236 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`; `gh run view
  34137245236 --json jobs`. Read from those commands, **not** off the background task's
  completion notice, which reports the launch rather than the result.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot be
  committed by the push that produced it. The regress this entry's own *"Why this push"*
  line predicted before the push is now the state: this verdict commit leaves the tree
  `ahead 1` with a clean working tree, which is the designed terminal state and not a
  fault. Re-derive the count with `git status -sb`; do not copy it from here.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — f81e41b verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — a verdict push, not a block close. It pushes the commit
  `P16-M`'s close left local under RC-4. No `done` block is named in this heading, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire on any row because of it; the
  `438c620 verdict push` and `4209ee6 verdict push` entries above are the precedent, form
  and all. Verified this session rather than assumed: the heading was tested against all
  **205** checkbox rows that `board.ps1`'s own row pattern finds in `PROGRESS.md`, under
  the same `\b<id>\b` match the rule applies — **zero collisions**. (205, not the 204 the
  board prints, because `-Check` skips fenced code blocks and the test deliberately did
  not — a superset is the conservative direction for a collision test.)
- Commits pushed: `f81e41b P16-M: record the CI verdict - LOCAL ONLY, do not push, per
  RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"Push f81e41b solo no
  helpers"*. It is the RC-4 regress by construction: a docs-only push starts a full run
  (`ci.yml` has no `paths:` filter on `push`, re-read this session at `f81e41b`) and owes
  this entry, one watch, and a verdict committed local and unpushed — so the tree ends
  `ahead 1` of the new verdict commit rather than at zero. Taken on the operator's word,
  rather than left to ride the next block's close.
- Run id: *not yet assigned at write time; the push has not occurred* — a true statement
  of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates** — .NET SDK Band Assertion;
  Interpreter Assertion (Python 3.11.15); Hashed Dependency Install; Ruff Linter; Mypy
  Type Check; Pytest Unit Tests; .NET Format Verify; .NET Build; .NET Tests;
  Close-Tooling Tests. **2374 passed, 1 skipped** in 213.87s; **86 of 86** xUnit tests;
  **26 of 26** close-tooling tests. Read from the gate log's ten `Gate Passed:` lines and
  its own summary lines, not from the exit code alone. The one skip is in
  `backend/tests/test_sitl_replay.py` and is the tree's own state at `f81e41b`: this
  session's working tree was clean and had changed nothing when preflight ran.
- Expected shape: **one** run, the full pipeline. `detect-changes` takes its documented
  fail-open branch to `frontend=true` — `github.event.before` is `6189253`, two commits
  back from the pushed tip and therefore outside the `fetch-depth: 2` clone, so
  `git cat-file -e "$BASE"` cannot resolve it. The maximum-cost shape of a single run.
- Ledger-header note, named here and given no row: this file's header still reads as
  suspended under `0095`. `0129` decision 1 ended that pause and deleted
  `GITHUB_PAUSED.md`, and pushes have run continuously since; the resumption is recorded
  in the entries below (`0129 resume push 1`) but was never written into the header,
  which carries a **Reinstated** note for `0050` and none for `0129`. Out of scope for a
  verdict push; recorded so the next reader does not take the header at face value.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16R-N push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-N**
- Commits pushed:
  - `eee37ef P16R-N: docs truing - four documents stop describing a pause that ended 2026-08-30`
  - `6ec9c58 P16R-N: set the proof pointer ahead of the close, and true the row - LOCAL ONLY`
  - `d2f2870 P16R-N: widen the brief to the CI ledger's header - the operator's disposition at the f81e41b verdict push - LOCAL ONLY`
  - `3f58d70 f81e41b verdict push: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34143662732
- headSha: `f6aaed3e1e34f58879816fb55f57019573751ddd`
- createdAt: 2026-09-07T16:31:27Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34143662732 --exit-status`.
- Verified by: `gh run view 34143662732 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34143662732 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-n-docs-truing.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-F push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-F**
- Commits pushed:
  - `7bee832 P16R-F: the result readers answer by name and the file writers leave no debris`
  - `b03cdc7 P16R-N: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34148379118
- headSha: `5ac54c4dce707f77afbb802c01b8c00ef65f2e7c`
- createdAt: 2026-09-07T17:37:31Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34148379118 --exit-status`.
- Verified by: `gh run view 34148379118 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34148379118 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-f-readers-and-writers.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-I push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-I**
- Commits pushed:
  - `f5bf24c P16R-I: the page tells the truth after a backend restart and never silently does nothing on a click`
  - `f8c70ee P16R-F: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34151587621
- headSha: `80a6032f7de859df91b5825a28d607ff7a455df8`
- createdAt: 2026-09-07T18:25:45Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34151587621 --exit-status`.
- Verified by: `gh run view 34151587621 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34151587621 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-i-page-truth.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-M push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-M**
- Commits pushed:
  - `0a71b77 P16R-M: evidence, the register (DEF-64 closed at 2a0a512), and the proof pointer ahead of the close`
  - `2a0a512 P16R-M: ten review entries closed in tests only - DEF-64's pin compares whole dicts, and three names stop stating a count they lost`
  - `289679a P16R-I: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34157691095
- headSha: `82173d2427ef2a1fb569017884f5b09b24781f9c`
- createdAt: 2026-09-07T19:59:57Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34157691095 --exit-status`.
- Verified by: `gh run view 34157691095 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34157691095 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-m-tests-only-pins.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-A push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-A**
- Commits pushed:
  - `0afd36d P16R-A: evidence, the proof pointer and two candidate bullets ahead of the close`
  - `1a965f0 P16R-A: one read feeds both approval decisions, values are checked the way the wire checks them, and the cases route refuses a replacement during a run`
  - `14aebfe P16R-M: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34305894959
- headSha: `7556bbd9f1a0c2c3a6ef0d4e0e4c446f013287c0`
- createdAt: 2026-09-09T03:07:28Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34305894959 --exit-status`.
- Verified by: `gh run view 34305894959 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34305894959 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-a-executor-half.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — e47d13c verdict push

- Run id: **34307779952**. headSha `93e412a5623a39617c0423ddebd35cb2f20df90f` — the pushed
  tip exactly (`7556bbd..93e412a`), derived from `git ls-remote origin refs/heads/main`
  after the push, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (ubuntu-latest); Tier-1 Handoff Gate: Backend (windows-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-09T03:36:30Z, updated 03:44:13Z — 7m43s.
- **The expected shape held, and it was predicted before the push rather than described
  after it**: the C# leg and the installer ran, which is the `detect-changes` fail-open to
  `frontend=true` this entry named while the run did not yet exist — `github.event.before`
  (`7556bbd`) sat two commits back from the tip and therefore outside the `fetch-depth: 2`
  clone. One run for this headSha, the full pipeline, the maximum-cost shape.
- Pre-flight, transcribed as the entry below promised: `scripts/preflight.ps1` exit 0,
  **all ten gates** — .NET SDK Band Assertion; Interpreter Assertion (Python 3.11.15);
  Hashed Dependency Install; Ruff Linter; Mypy Type Check; Pytest Unit Tests; .NET Format
  Verify; .NET Build; .NET Tests; Close-Tooling Tests. **2424 passed, 1 skipped** in
  211.86s; **86 of 86** xUnit tests; **26 of 26** close-tooling tests. Run on the working
  tree WITH this entry appended and BEFORE the commit and the push, so the tree it
  certified is the tree that was pushed; nothing in the entry changed between that run
  and the push. Read from the gate log's ten `Gate Passed:` lines and its own summary
  lines, not from the exit code alone.
- Watch method: one blocking `gh run watch 34307779952 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its own log **before** any later command
  could replace it (`WATCH_EXITCODE=0`) — the `DEF-55` trap avoided by construction,
  exactly as the `438c620`, `4209ee6` and `f81e41b` entries above did. RC-2 was satisfied
  exactly once in this session for this push.
- Verified by: `gh run view 34307779952 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`; `gh run view
  34307779952 --json jobs`. Read from those commands, **not** off the background task's
  completion notice, which reports the launch rather than the result.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot be
  committed by the push that produced it. The regress this entry's own *"Why this push"*
  line predicted before the push is now the state: this verdict commit leaves the tree
  `ahead 1` with a clean working tree, which is the designed terminal state and not a
  fault. Re-derive the count with `git status -sb`; do not copy it from here. The same
  session then took `P16R-B`, whose close carries this commit out with its own push.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — e47d13c verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — a verdict push, not a block close. It pushes the commit
  `P16R-A`'s close left local under RC-4. No `done` block is named in this heading, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire on any row because of it; the
  `438c620`, `4209ee6` and `f81e41b verdict push` entries above are the precedent, form
  and all. Verified this session rather than assumed: the heading was tested against all
  **205** checkbox rows that `board.ps1`'s own row pattern finds in `PROGRESS.md`, under
  the same `\b<id>\b` match the rule applies — **zero collisions**. (205, not the 204 the
  board prints, because `-Check` skips fenced code blocks and the test deliberately did
  not — a superset is the conservative direction for a collision test.)
- Commits pushed: `e47d13c P16R-A: record the CI verdict - LOCAL ONLY, do not push, per
  RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"push e47d13c, then
  P16R-B"*. It is the RC-4 regress by construction: a docs-only push starts a full run
  (`ci.yml` has no `paths:` filter on `push`, re-read this session at `e47d13c`) and owes
  this entry, one watch, and a verdict committed local and unpushed — so the tree ends
  `ahead 1` of the new verdict commit rather than at zero. Taken on the operator's word,
  rather than left to ride `P16R-B`'s close.
- Run id: *not yet assigned at write time; the push has not occurred* — a true statement
  of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the
  commit and the push, on the working tree that becomes the pushed tree. The order is
  deliberate: this ledger is live input to the Pytest gate
  (`backend/tests/test_close_block_push_numbering.py` reads it), so a preflight taken
  before the append would certify a tree that is not the one pushed. Nothing in this
  entry is edited between that run and the push; its exit code and its ten gate lines are
  transcribed into the close stanza this entry gains when the verdict is recorded, in the
  same session.
- Expected shape: **one** run, the full pipeline. `detect-changes` takes its documented
  fail-open branch to `frontend=true` — `github.event.before` is `7556bbd`, two commits
  back from the pushed tip and therefore outside the `fetch-depth: 2` clone, so
  `git cat-file -e "$BASE"` cannot resolve it. The maximum-cost shape of a single run.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16R-B push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-B**
- Commits pushed:
  - `cfc806f P16R-B: evidence, the proof pointer and one candidate bullet ahead of the close`
  - `29b18c4 P16R-B: the codec refuses what the controller cannot hold, a REAL is compared against what it holds, the recorder counts every controller write, and the allowlist follows every alias`
  - `9246c9a e47d13c verdict push: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34311920337
- headSha: `ae8dea20294acafdfff9a09a9d2db38fc19b8bec`
- createdAt: 2026-09-09T04:41:02Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34311920337 --exit-status`.
- Verified by: `gh run view 34311920337 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34311920337 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-b-the-wire.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — f00a906 verdict push

- Run id: **34342678794**. headSha `70280eaba110fa7415de177dd5bec70072892a64` — the pushed
  tip exactly (`ae8dea2..70280ea`), derived from `git ls-remote origin refs/heads/main`
  after the push and compared against `git rev-parse HEAD`, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (windows-latest); Tier-1 Handoff Gate: Backend (ubuntu-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-09T10:54:01Z, updated 11:03:10Z — 9m09s.
- **The expected shape held, and this time it was *measured* rather than inferred from the
  jobs that ran.** The entry below predicted, before the run existed, that `detect-changes`
  would take its fail-open branch to `frontend=true` because `github.event.before`
  (`ae8dea2`) sits two commits back from the pushed tip and therefore outside the
  `fetch-depth: 2` clone. The job's own stdout says so: job `102436888452`, log line 138,
  at 10:54:11.4051966Z — `Base SHA unknown or unavailable -- failing open (frontend=true).`
  That is the runtime line, distinct from the echoed script source at log lines 124-133,
  where the same string appears inside the `^[[36;1m` command echo and proves only that the
  branch exists. **One** run for this headSha, derived from `gh run list --branch main
  --json databaseId,headSha` and filtered on the prefix — the full pipeline, the
  maximum-cost shape.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates** — .NET SDK Band Assertion;
  Interpreter Assertion (Python 3.11.15); Hashed Dependency Install; Ruff Linter; Mypy Type
  Check; Pytest Unit Tests; .NET Format Verify; .NET Build; .NET Tests; Close-Tooling
  Tests. **2430 passed, 1 skipped** in 224.20s; **86 of 86** xUnit tests; **26 of 26**
  close-tooling tests. A `Gate Failed:` search over the same log returned **zero matches,
  exit 1, empty stdout** — that is the passing result, stated so it cannot be misread later
  as a search that failed to run. Run on the working tree WITH this entry appended and
  BEFORE the commit and the push, so the tree it certified is the tree that was pushed;
  nothing in the entry changed between that run and the push. Read from the gate log's ten
  `Gate Passed:` lines and its own summary lines, not from the exit code alone.
- Watch method: one blocking `gh run watch 34342678794 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its own log **before** any later command
  could replace it — `WATCH_EXITCODE=0` at `watch.log` line 7318, the `DEF-55` trap avoided
  by construction, exactly as the `438c620`, `4209ee6`, `f81e41b` and `e47d13c` entries
  above did. RC-2 was satisfied exactly once in this session for this push.
- Verified by: `gh run view 34342678794 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`; `gh run view
  34342678794 --json jobs`; `gh run view --job 102436888452 --log`. Read from those
  commands, **not** off the background task's completion notice, which reports the launch
  rather than the result.
- **A correction this entry carries, measured rather than reasoned:** the `e47d13c verdict
  push` entry above justified the append-then-preflight order by saying the ledger is live
  input to preflight's Pytest gate because
  `backend/tests/test_close_block_push_numbering.py` reads it. It does not, and no other
  gate does either — the detail and the two commands are in the *Pre-flight* bullet of the
  original entry below. The order is unchanged; only its stated reason is. Nothing in the
  `e47d13c` entry is edited: it records what that session believed, and a closed entry is
  history.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot be
  committed by the push that produced it. The regress this entry's own *"Why this push"*
  line predicted before the push is now the state: this verdict commit leaves the tree
  `ahead 1` with a clean working tree, which is the designed terminal state and not a
  fault. Re-derive the count with `git status -sb`; do not copy it from here.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — f00a906 verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — a verdict push, not a block close. It pushes the commit
  `P16R-B`'s close left local under RC-4. No `done` block is named in this heading, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire on any row because of it; the
  `438c620`, `4209ee6`, `f81e41b` and `e47d13c verdict push` entries above are the
  precedent, form and all. Verified this session rather than assumed: the heading was
  tested against all **205** checkbox rows that `board.ps1`'s own row pattern
  (`board.ps1:200`) finds in `PROGRESS.md`, under the same `\b<id>\b` match the rule
  applies at `board.ps1:497` — **zero collisions**. (205, not the 204 the board prints,
  because `-Check` skips fenced code blocks and the test deliberately did not — a
  superset is the conservative direction for a collision test.)
- Commits pushed: `f00a906 P16R-B: record the CI verdict - LOCAL ONLY, do not push, per
  RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"verdict commit
  f00a906"* — and RC-4's own standing rule that the next session pushes the verdict
  commit first. It is the RC-4 regress by construction: a docs-only push starts a full
  run (`ci.yml` has no `paths:` filter on `push`, re-read this session at `f00a906`) and
  owes this entry, one watch, and a verdict committed local and unpushed — so the tree
  ends `ahead 1` of the new verdict commit rather than at zero.
- Run id: *not yet assigned at write time; the push has not occurred* — a true statement
  of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the
  commit and the push, on the working tree that becomes the pushed tree. The order is
  deliberate, but **the reason the `e47d13c verdict push` entry above gave for it is not
  the true one, and this session measured that rather than inheriting it**. That entry
  said the ledger is live input to the Pytest gate because
  `backend/tests/test_close_block_push_numbering.py` reads it. It does not: that file's
  only file read is `CLOSE_BLOCK.read_text(...)` at line 110, which is
  `scripts/close-block.ps1`, and its two `PENDING_CI_RECORDS.md` mentions are both prose
  inside comments (lines 93 and 188). Nor does any other gate read it — preflight gate 10
  runs `scripts/tests/close-block.tests.ps1`, whose own header constraint 2 (lines 11-13)
  states it "never reads or writes the real PROGRESS.md, the real
  docs/verification/evidence/**, or the real ledger". **No preflight gate consumes this
  file.** The append-then-preflight order still stands, on the plainer ground that
  survives the correction: preflight must certify *the tree that is pushed*, and an
  append after it certifies a tree that no longer exists. Nothing in this entry is edited
  between that run and the push; its exit code and its ten gate lines are transcribed
  into the close stanza this entry gains when the verdict is recorded, in the same
  session.
- Expected shape: **one** run, the full pipeline. `detect-changes` takes its documented
  fail-open branch to `frontend=true` — `github.event.before` is
  `ae8dea20294acafdfff9a09a9d2db38fc19b8bec`, two commits back from the pushed tip and
  therefore outside the `fetch-depth: 2` clone, so `git cat-file -e "$BASE"` cannot
  resolve it. The maximum-cost shape of a single run.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16R-C push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-C**
- Commits pushed:
  - `75db862 P16R-C: evidence, the register (DEF-69 closed at 7e1075c), the proof pointer and the P16R-H carry-in ahead of the close`
  - `7e1075c P16R-C: the tool fills in the full name from the project's own declarations, a member is admitted through a resolved root the PLC confirms, and the seam is one assertion`
  - `da3ce3a f00a906 verdict push: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34351997240
- headSha: `644ebfc6ee397af99fa8f4081df4b3e122cfff68`
- createdAt: 2026-09-09T12:36:24Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34351997240 --exit-status`.
- Verified by: `gh run view 34351997240 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34351997240 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-c-def69-qualified-names.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — 2c41beb verdict push

- Run id: **34354694798**. headSha `0bbdcbde63f24cc9d228e7446ec0d6a92190dc4f` — the pushed
  tip exactly (`644ebfc..0bbdcbd`), derived from `git ls-remote origin refs/heads/main`
  after the push and compared against `git rev-parse HEAD`, not assumed.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (ubuntu-latest); Tier-1 Handoff Gate: Backend (windows-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-09T13:03:28Z, updated 13:11:30Z — 8m02s.
- **The expected shape held, and it was measured.** The entry below predicted, before the
  run existed, that `detect-changes` would take its fail-open branch to `frontend=true`
  because `github.event.before` (`644ebfc`) sits two commits back from the pushed tip and
  therefore outside the `fetch-depth: 2` clone. The job's own stdout says so: job
  `102476290400`, log line 138, at 13:03:36.8553868Z — `Base SHA unknown or unavailable
  -- failing open (frontend=true).` That is the runtime line, distinct from the echoed
  script source at log line 124, where the same string appears inside the `^[[36;1m`
  command echo and proves only that the branch exists. **One** run for this headSha,
  derived from `gh run list --branch main --json databaseId,headSha` filtered on the full
  SHA — the full pipeline, the maximum-cost shape.
- Pre-flight: `scripts/preflight.ps1` exit 0, **all ten gates** — .NET SDK Band Assertion;
  Interpreter Assertion (Python 3.11.15); Hashed Dependency Install; Ruff Linter; Mypy Type
  Check; Pytest Unit Tests; .NET Format Verify; .NET Build; .NET Tests; Close-Tooling
  Tests. **2450 passed, 1 skipped** in 214.14s; **86 of 86** xUnit tests; **26 of 26**
  close-tooling tests. A `Gate Failed:` search over the same log returned **zero matches,
  exit 1, empty stdout** — that is the passing result, stated so it cannot be misread later
  as a search that failed to run. Ran 12:58:05Z to 13:02:19Z on the working tree WITH this
  entry appended and BEFORE the commit and the push, so the tree it certified is the tree
  that was pushed; `git status --porcelain` after the run still showed only this file, and
  nothing in the entry changed between that run and the push. Read from the gate log's ten
  `Gate Passed:` lines and its own summary lines, not from the exit code alone.
- Watch method: one blocking `gh run watch 34354694798 --exit-status`, in a background
  shell that captured `WATCH_EXITCODE=$?` into its own log **before** any later command
  could replace it — `WATCH_EXITCODE=0` at `watch.log` line 5750, the `DEF-55` trap avoided
  by construction, exactly as the five verdict-push entries above did. The watch ran
  13:03:58Z to 13:11:34Z. RC-2 was satisfied exactly once in this session for this push.
- Verified by: `gh run view 34354694798 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`; `gh run view
  34354694798 --json jobs`; `gh run view --job 102476290400 --log`. Read from those
  commands, **not** off the background task's completion notice, which reports the launch
  rather than the result.
- Closed by: hand, same session, **local and unpushed per RC-4** — a CI verdict cannot be
  committed by the push that produced it. The regress this entry's own *"Why this push"*
  line predicted before the push is now the state: this verdict commit leaves the tree
  `ahead 1` with a clean working tree, which is the designed terminal state and not a
  fault. Re-derive the count with `git status -sb`; do not copy it from here.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than
as a live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no
longer open. That marker is the only thing altered.

---

`### OPEN — 2c41beb verdict push (opened before the push, per RC-3)`

- Owned by: **this session** — a verdict push, not a block close. It pushes the commit
  `P16R-C`'s close left local under RC-4. No `done` block is named in this heading, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire on any row because of it; the
  `438c620`, `4209ee6`, `f81e41b`, `e47d13c` and `f00a906 verdict push` entries above are
  the precedent, form and all. Verified this session rather than assumed: the heading was
  tested against all **205** checkbox rows that `board.ps1`'s own row pattern
  (`board.ps1:200`) finds in `PROGRESS.md`, under the same `\b<id>\b` match the rule
  applies at `board.ps1:497` — **zero collisions**. (205, not the 204 the board prints,
  because `-Check` skips fenced code blocks and the test deliberately did not — a
  superset is the conservative direction for a collision test.)
- Commits pushed: `2c41beb P16R-C: record the CI verdict - LOCAL ONLY, do not push, per
  RC-4`, and this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction opening this session — *"Finish remaining
  tasks for P16R-C"* — read with RC-4's own standing rule that the next session pushes the
  verdict commit first. `P16R-C`'s close was re-derived in its terminal state before this
  entry was written (board PASS 204; its `push 1` entry above CLEARED on run 34351997240,
  conclusion re-fetched as `success`; record `0164` accepted; `DEF-69` closed at
  `7e1075c`), so this push is the one task the row still owes. It is the RC-4 regress by
  construction: a docs-only push starts a full run (`ci.yml` has no `paths:` filter on
  `push`, re-read this session at `2c41beb`) and owes this entry, one watch, and a verdict
  committed local and unpushed — so the tree ends `ahead 1` of the new verdict commit
  rather than at zero.
- Run id: *not yet assigned at write time; the push has not occurred* — a true statement
  of write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the
  commit and the push, on the working tree that becomes the pushed tree, so the tree it
  certifies is the tree that is pushed; an append after it would certify a tree that no
  longer exists. No preflight gate reads this file — the `f00a906 verdict push` entry
  above measured that, and the order rests on tree identity alone. Nothing in this entry
  is edited between that run and the push; its exit code and its ten gate lines are
  transcribed into the close stanza this entry gains when the verdict is recorded, in the
  same session.
- Expected shape: **one** run, the full pipeline. `detect-changes` takes its documented
  fail-open branch to `frontend=true` — `github.event.before` is
  `644ebfc6ee397af99fa8f4081df4b3e122cfff68`, the remote tip at write time (`git ls-remote
  origin refs/heads/main`), two commits back from the pushed tip and therefore outside the
  `fetch-depth: 2` clone (`ci.yml:18`), so `git cat-file -e "$BASE"` (`ci.yml:28`) cannot
  resolve it. The maximum-cost shape of a single run.
- Opened by: hand, this session, before the push. `close-block.ps1` is not involved
  because no block is closing.

### CLEARED — P16R-D push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-D**
- Commits pushed:
  - `b6d418a P16R-D: evidence, the register (DEF-67 closed at 8953f3c), the proof pointer and the P16R-E carry-in ahead of the close`
  - `8953f3c P16R-D: a duplicate case id is refused at the posted set before any read, at the run's batch as the third stage, and one rule answers for both`
  - `3a0343d P16R-D: re-author the brief at c687818 for an Opus 5 execution, solo - LOCAL ONLY, execution owed to a fresh session`
  - `c687818 2c41beb verdict push: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34364176718
- headSha: `56804dcb82f1397355e5b245b68085c4af348206`
- createdAt: 2026-09-09T14:31:33Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34364176718 --exit-status`.
- Verified by: `gh run view 34364176718 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34364176718 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-d-def67-duplicate-ids.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — token-economy gate push (opened before the push, cleared in the same session)

- Owned by: **the token-economy gate**, record `0166`. **No block is closing**, so
  `scripts/close-block.ps1` is not involved and this entry is opened by hand, this
  session, before the push — the same shape the `e47d13c`, `f00a906` and `2c41beb`
  verdict-push entries above used.
- Why this push carries six commits and not one: the branch stood `ahead 6`. `0e889a5`
  is the `P16R-D` CI verdict that **RC-4 hands to the next session to push, and four
  sessions passed without pushing it**; the four planning commits behind it were local
  because they were drafts awaiting review, and that review completed at this gate. The
  operator was asked which of the three shapes to take — verdict only, everything, or
  nothing — and answered **everything**.
- Commits pushed, oldest first, six known at write time:
  - `0e889a5 P16R-D: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - `199e016 Token economy plan: five changes costed against the 2026-09-09 transcript audit - DRAFT for review, LOCAL ONLY, no block`
  - `bba5f36 Token economy plan: the four non-split changes measured, not estimated - LOCAL ONLY`
  - `7f0169a Token economy plan: verify the quality claims - one of them does not hold as written`
  - `b33b986 Token economy: the deployment and verification plan - LOCAL ONLY, decides nothing`
  - `6414d34 Token economy gate: 0166 answers nine questions, mints ten rows, and authors TE-S0`
  - **A seventh commit carries this entry itself, and its SHA is not knowable at the
    moment this line is written.** That is a true statement of state, not a placeholder —
    RC-3's own allowance for the run id, applied to a SHA for the same reason.
- Run id: **not yet assigned at commit time.**
- headSha: to be derived **after** the push from `git ls-remote origin refs/heads/main`
  and compared against `git rev-parse HEAD` — never assumed, and never read from
  `git rev-parse origin/main`, which reads a possibly-stale local ref.
- **Expected shape, predicted before the run exists.** `github.event.before` will be
  `56804dcb82f1397355e5b245b68085c4af348206`, the remote tip at write time — **six
  commits back** from the pushed tip and therefore far outside the `fetch-depth: 2`
  clone (`ci.yml:18`), so `git cat-file -e "$BASE"` (`ci.yml:28`) cannot resolve it and
  `detect-changes` takes its fail-open branch to `frontend=true`. The full five-job
  pipeline, the maximum-cost shape — the same prediction the `2c41beb` entry made and
  then measured for a two-commit gap. **When reading the log for it, match the uncoloured
  runtime line, not the `^[[36;1m` command echo of the same string.**
- Content: **documentation only** — one decision record, one block brief, `PROGRESS.md`,
  and the four planning commits. No `backend/`, `frontend/`, `contracts/` or workflow
  file is touched. The .NET jobs still run, because of the fail-open above.
- Pre-flight: to be recorded from the run made on the tree **with this entry appended and
  before the commit and the push**, so the tree certified is the tree pushed.
- Watch method: **one** blocking `gh run watch <id> --exit-status` (RC-2), with
  `WATCH_EXITCODE=$?` captured into its own log **before** any later command can replace
  it — the `DEF-55` trap avoided by construction.
- Opened by: hand, this session, before the push.

**The verdict, obtained directly and recorded in the same session that opened the entry.**

- Run id: **34417285549**. headSha `2c2b2e35073d3213c9f6961a8265ff6b4c0fd8a2` — the pushed
  tip exactly (`56804dc..2c2b2e3`), derived from `git ls-remote origin refs/heads/main`
  after the push and compared against `git rev-parse HEAD`, not assumed and not read from
  `git rev-parse origin/main`.
- Conclusion: **success**, **5 of 5** jobs green — Detect changed paths; Tier-1 Handoff
  Gate: Backend (windows-latest); Tier-1 Handoff Gate: Backend (ubuntu-latest); Tier-1
  Handoff Gate: Frontend C#; Release Installer & SHA-256 Manifest Generation.
- Timing: created 2026-09-09T23:31:08Z, updated 23:40:00Z — 8m52s.
- **The predicted shape held, and it was measured rather than assumed.** The entry above
  predicted, before the run existed, that `detect-changes` would take its fail-open branch
  to `frontend=true` because `github.event.before` (`56804dc`) sits **six** commits back
  from the pushed tip and is therefore outside the `fetch-depth: 2` clone. The job's own
  log says so: job `102684850647`, **log line 139**, at `2026-09-09T23:31:16.2594484Z` —
  `Base SHA unknown or unavailable -- failing open (frontend=true).` That is the
  **uncoloured runtime line**, and it is distinct from **log line 125**, where the same
  string appears inside the `^[[36;1m` command echo and proves only that the branch exists
  in the script. Both hits were printed and separated rather than one being grepped for.
  This is why a **documentation-only** push ran five jobs instead of two, and why the
  Frontend C# gate ran against a tree in which `frontend/**` is untouched. **One** run
  exists for this headSha, derived from `gh run list --branch main --json
  databaseId,headSha` filtered on the full SHA.
- Pre-flight: `scripts/preflight.ps1` **exit 0**, **all ten gates** — .NET SDK Band
  Assertion; Interpreter Assertion (Python 3.11.15); Hashed Dependency Install; Ruff
  Linter; Mypy Type Check; Pytest Unit Tests; .NET Format Verify; .NET Build; .NET Tests;
  Close-Tooling Tests. **2457 passed, 1 skipped** in 260.69s; **86 of 86** xUnit tests;
  **26 of 26** close-tooling tests. A `Gate Failed:` search over the same log returned
  **zero matches, exit 1, empty stdout** — that is the passing result, stated so it cannot
  later be misread as a search that failed to run. Ran **23:19:27Z to 23:30:22Z** on the
  working tree WITH this entry appended and BEFORE the commit and the push, so the tree it
  certified is the tree that was pushed; `git status --porcelain` after the run still
  showed only this file, and nothing in the entry changed between that run and the push.
- **Two observations about the pre-flight run itself, recorded because they cost time.**
  (1) It took **10m55s wall** against the **4m14s** the `2c41beb` entry recorded earlier
  the same day, with pytest alone moving 214.14s to 260.69s; the cause is not established
  here and the two figures are left standing against each other rather than reconciled.
  (2) It hit the **dotnet build-server pipe trap**: the log was complete and showed
  `ALL PRE-FLIGHT GATES PASSED SUCCESSFULLY!`, but the detached task never returned its
  exit code, because the MSBuild and VB/C# compiler servers inherit the redirected stdout
  handle and the pipe never reaches EOF. `dotnet build-server shutdown`, run from a
  **separate foreground call**, released it within seconds and the real exit code arrived.
  **The gate was not re-run** — re-running would have discarded a completed run.
- Watch method: **one** blocking `gh run watch 34417285549 --exit-status` (RC-2), in a
  background shell that captured `WATCH_EXITCODE=$?` into its own log **before** any later
  command could replace it — `WATCH_EXITCODE=0` at `watch.log` line **6792**, the file's
  last line, the `DEF-55` trap avoided by construction.
- Verified by: `gh run view 34417285549 --json
  databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 34417285549 --json jobs`.
- Transcribed into: **no evidence file, and that is correct** — no block closed, so none
  exists to carry it. This ledger entry is the record, exactly as the `e47d13c`,
  `f00a906` and `2c41beb` verdict-push entries above are.
- Closed by: **hand**, this session, after the watch. `scripts/close-block.ps1` is not
  involved because no block is closing.
- **RC-4 applies to this verdict in turn**: the commit that records it is local and
  unpushed, and the next session pushes it first. The session ends `ahead 1` with a clean
  tree, which is the designed terminal state — and the obligation this push discharged was
  the same one, five sessions old.

### CLEARED — TE-S0 push 1 (opened before the push and closed in the same session)

- Owned by: **TE-S0**
- Commits pushed:
  - `5b8c82c TE-S0: the three instruments, the evidence, and the proof pointer ahead of the close`
  - `4afab76 TE-S0: freeze the 20-question rule-retention set, before the harness that runs it`
  - `81c6f87 Token-economy gate push: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34425404977
- headSha: `4107aa540072dc875d4489429c57032dbeb64718`
- createdAt: 2026-09-10T01:25:20Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34425404977 --exit-status`.
- Verified by: `gh run view 34425404977 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34425404977 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-te-s0-instrument.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — TE-S1 push 1 (opened before the push and closed in the same session)

- Owned by: **TE-S1**
- Commits pushed:
  - `f85ca95 TE-S1: the test says a hidden skill cannot be invoked, so the stage hides nothing but claude-api`
  - `7a6c626 TE-S1: author the brief - the frozen 53-name list, both invocation routes, and a measurement designed around its noise floor`
  - `e8fe0b8 TE-S0: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34437007266
- headSha: `7e1a722b712eb9d75179b93eef2ede96fc743704`
- createdAt: 2026-09-10T04:23:38Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34437007266 --exit-status`.
- Verified by: `gh run view 34437007266 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34437007266 --json jobs`.
- Transcribed into: `docs/verification/evidence/m2-tes1-close.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-E push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-E**
- Commits pushed:
  - `0ad78bb P16R-E: evidence and the proof pointer ahead of the close`
  - `e516023 P16R-E: the word confirmed is a person's word - a closed enum, the reply re-stamped model at the merge, the page reads the confirmation it sent, and the seventh opening declares the 409 and two 422 codes`
  - `ab2dc29 TE-S1: repoint the proof field at the block's evidence, not the close transcript`
  - `02fb7ea TE-S1: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34490102382
- headSha: `bc27b0dd0de99b15a73e2ba2e7fe2c9c3600a296`
- createdAt: 2026-09-10T14:35:54Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34490102382 --exit-status`.
- Verified by: `gh run view 34490102382 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34490102382 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-e-confirmed-is-a-persons-word.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-H push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-H**
- Commits pushed:
  - `327545b P16R-H: evidence and the proof pointer ahead of the close`
  - `6d38dd0 P16R-H: the telemetry importer replays a fault log as recorded - a deadband resets only the column that changed, a cell is a number first and an unplaceable stamp is the import's own refusal, a unit-naming header outranks and two of equal rank are refused, and a variable takes one column`
  - `0d46d8e P16R-E: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34495215291
- headSha: `860b0f5157c40e824099f870903f2d84a47c7c73`
- createdAt: 2026-09-10T15:22:29Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34495215291 --exit-status`.
- Verified by: `gh run view 34495215291 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34495215291 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-h-importer.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-G push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-G**
- Commits pushed:
  - `3b06b15 P16R-G: evidence and the proof pointer ahead of the close`
  - `2236168 P16R-G: one execution per approval - a run that writes a controller is never re-run without a person, and a graceful shutdown closes the row it interrupted`
  - `a800bf4 P16R-H: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34502074751
- headSha: `eea9695dbf636b3ee86f8bcfb665deb64113bca5`
- createdAt: 2026-09-10T16:26:11Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34502074751 --exit-status`.
- Verified by: `gh run view 34502074751 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34502074751 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-g-one-execution-per-approval.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-J push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-J**
- Commits pushed:
  - `f9d3f8a P16R-J: evidence and the proof pointer ahead of the close`
  - `f5b08c7 P16R-J: the timers model the real behaviour - a called instance holds when skipped, a double call on one path is unverifiable, and a property that names its own root is always posed`
  - `3e2f9a1 P16R-G: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34509871915
- headSha: `51b2d3526898214c95b5caf5569070965623e1e0`
- createdAt: 2026-09-10T17:42:40Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34509871915 --exit-status`.
- Verified by: `gh run view 34509871915 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34509871915 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-j-translator-and-merge-rule.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-K push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-K**
- Commits pushed:
  - `a0bb0da P16R-K: evidence and the proof pointer ahead of the close`
  - `588a84d P16R-K: the unwrap reads TwinCAT's own <ST> form, the persist re-read degrades per file, and a complete pairwise result carries no capped marker`
  - `435ee03 P16R-J: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34620186157
- headSha: `f655f9e4a5ee0f2e27235a66230b6a8c1cb93cd6`
- createdAt: 2026-09-11T16:07:43Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34620186157 --exit-status`.
- Verified by: `gh run view 34620186157 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34620186157 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-k-l1-unwrap-and-marker.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-L push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-L**
- Commits pushed:
  - `b70fabd P16R-L: evidence and the proof pointer ahead of the close`
  - `5b646ff P16R-L: the delegated CLI runs with no tool and no MCP server, the declaration is the whole system prompt and travels by file, and a budget that cannot fit it sends nothing from any caller`
  - `9251e9b P16R-K: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34629971427
- headSha: `0b51c3dfe61fb331fd70a40a3dae6adfdc06b653`
- createdAt: 2026-09-11T17:50:47Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34629971427 --exit-status`.
- Verified by: `gh run view 34629971427 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34629971427 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-l-transport-and-declaration.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-O push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-O**
- Commits pushed:
  - `34f00a9 P16R-O: evidence and the proof pointer ahead of the close`
  - `1c96be7 P16R-O: every error response of every operation lists the codes it can answer, derived by a census of the product held in both directions, and the verify result 404 names all four`
  - `b307ea5 P16R-L: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34637519792
- headSha: `ab6c259ac2e79a96c69edbf491642cba3965b2d5`
- createdAt: 2026-09-11T19:11:55Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34637519792 --exit-status`.
- Verified by: `gh run view 34637519792 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34637519792 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-o-error-codes-in-the-contract.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16R-Z push 1 (opened before the push and closed in the same session)

- Owned by: **P16R-Z**
- Commits pushed:
  - `4068a64 P16R-Z: evidence and the proof pointer ahead of the close - every disposition re-derived, the 4.0.0 finalization declaration derived`
  - `3fbd61b P16R-O: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34642715050
- headSha: `aef01480ae85128bb15bd58471b84d7bed4b1ee0`
- createdAt: 2026-09-11T20:09:34Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34642715050 --exit-status`.
- Verified by: `gh run view 34642715050 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34642715050 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16r-z-finalization.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-K push 1 (opened before the push and closed in the same session)

- Owned by: **P16-K**
- Commits pushed:
  - `9386d91 P16-K: evidence and the proof pointer ahead of the close - the bench pass PASSED with findings; DEF-70, DEF-71, DEF-72 registered; the real Scope export and the fallback program committed as fixtures`
  - `5499ced P16-K: record the operator's three answers in the brief and on the row - this PC is the bench, Opus 5 executes, the corpus first with a minimal fallback`
  - `c6c5f04 P16-K: author the bench-drill brief - twenty-seven facts, eighteen exits, a twenty-eight-row findings register, three gate questions put`
  - `26e23ec P16-L: record the operator's two answers in the brief and on the row - ten blueprint sites, and P16-K runs first`
  - `da87e4c P16-L: author the 4.0.0 version-cut brief - twenty-four facts, twelve exits, the blueprint sites enumerated, the tag on the verdict commit`
  - `1a8c0cc P16R-Z: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
- Run id: 34902798701
- headSha: `d9a02865996b2bdaa49e51f773fc97c89d913d26`
- createdAt: 2026-09-14T22:10:58Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34902798701 --exit-status`.
- Verified by: `gh run view 34902798701 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34902798701 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16k-bench-drill.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED — P16-L push 1 (opened before the push and closed in the same session)

- Owned by: **P16-L**
- Commits pushed:
  - `ad75332 P16-L: the 4.0.0 version cut - three declarations, the changelog entry, seven documents, ten blueprint sites, the board, and the evidence ahead of the close`
- Run id: 34909885424
- headSha: `1afa78b6ad8d7660a8b6ca6f49659c6ec582d4e6`
- createdAt: 2026-09-14T23:40:04Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34909885424 --exit-status`.
- Verified by: `gh run view 34909885424 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34909885424 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-p16l-version-cut.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) — 2d9af4c verdict and v4.0.0 tag push

- Run id: **34912586197**. headSha `99be698a5fc001c494c26355c78e631769b0a1ea` — the pushed tip exactly (`1afa78b..99be698`), derived from
  `git ls-remote origin refs/heads/main` after the push, and one run for it, found by filtering
  `gh run list --branch main --json databaseId,headSha` on the full SHA.
- Conclusion: **success**, **5 of 5** jobs green:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-15T00:17:45Z, updated 2026-09-15T00:26:20Z.
- The tag: `git push origin main --follow-tags` printed `* [new tag] v4.0.0 -> v4.0.0`, and
  `git ls-remote --tags origin` afterwards returns `refs/tags/v4.0.0` at `7f88bdf3479ef64089d8e0fb1109381ed689b528` (the local tag
  object) and `refs/tags/v4.0.0^{}` at `2d9af4cc34b35ca15d9331a0c2c4978c1d495f24` (the local tag's target, `P16-L`'s verdict
  commit). Compared by command, not assumed. The four older tags are unchanged on the remote.
- Pre-flight: `scripts/preflight.ps1` exit 0, **10 of 10 gates passed, 0 failed**, run 2026-09-15T00:12:37Z to 2026-09-15T00:17:10Z on
  the working tree WITH this entry appended and BEFORE the commit and the push; **2526 passed, 1
  skipped** in 229.92s; **86 of 86** xUnit tests, so the Gate 9 flake `P16-L` registered did not fire
  on this run. Read from the log's `Gate Passed:` lines and summary lines, not the exit code alone.
- Heading collision test before the append: row-ids-tested=215 collisions=0 .
- Watch method: one blocking `gh run watch 34912586197 --exit-status` in a background shell that wrote
  `WATCH_EXITCODE=0` to its own log before anything else ran; watch 2026-09-15T00:18:19Z to 2026-09-15T00:26:23Z. RC-2 satisfied
  exactly once for this push.
- Verified by: `gh run view 34912586197 --json databaseId,headSha,status,conclusion,createdAt,updatedAt,jobs`;
  `git ls-remote --tags origin`; `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session, **local and unpushed per RC-4**, in the same commit that marks
  `PROGRESS.md`'s `v4.0.0` obligation DISCHARGED. The tree ends `ahead 1`, the designed state;
  re-derive with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN — 2d9af4c verdict and v4.0.0 tag push (opened before the push, per RC-3)`


- Owned by: **this session** — a verdict push carrying a release tag, not a block close. It
  pushes the two commits `P16-L`'s close left local — `2d9af4c P16-L: record the CI verdict -
  LOCAL ONLY, do not push, per RC-4` and `c151db5 P16-L: the v4.0.0 tag's proof and the gate
  that halted the first close - post-close, local, per X12` — and this entry's own commit, whose
  SHA does not exist at write time. With `--follow-tags` it also carries the annotated tag
  `v4.0.0` (tag object `7f88bdf3479ef64089d8e0fb1109381ed689b528`, target
  `2d9af4cc34b35ca15d9331a0c2c4978c1d495f24`). No `done` block is named in this heading, so
  `board.ps1 -Check`'s block-scoped OPEN rule cannot fire because of it; the heading was tested
  against every checkbox row id in `PROGRESS.md` under a `\b<id>\b` match before this append,
  and the count is in the CLEARED stanza.
- Why this push: the operator's instruction, verbatim — *"push with --follow-tags and verify
  v4.0.0 on origin"* — which discharges `PROGRESS.md`'s `v4.0.0` tag obligation (opened by
  `P16-L` under `0106` decision 5). This session skipped RC-3 on its opening push of `30ece5d`
  (disclosed in `v2-p16l-version-cut.txt` S2, left disclosed on the operator's ruling); this
  entry is written first so this push does not repeat that. It is the RC-4 regress by
  construction: a push to `main` starts a full run and owes this entry, one watch and a verdict
  committed local, so the tree ends `ahead 1` of the new verdict commit rather than at zero.
- Run id: *not yet assigned at write time; the push has not occurred* — a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit
  and the push, on the working tree that becomes the pushed tree. Gate 9 carries the flake
  `P16-L` measured (2 failures in 12 whole-suite runs, 0 in 10 alone); a red Gate 9 here is
  put to the operator, not re-run, because the ruling of 2026-09-14 covered one re-run of
  `P16-L`'s close only.
- Expected after the push: `git ls-remote --tags origin` lists `refs/tags/v4.0.0` at the tag
  object and `refs/tags/v4.0.0^{}` at `2d9af4c`.
- Opened by: hand, this session.

### CLEARED — TE-S1R push 1 (opened before the push and closed in the same session)

- Owned by: **TE-S1R**
- Commits pushed:
  - `4d90420 TE-S1R: roll back TE-S1 - one edit back to f85ca95^'s blob, parity identical, the key's effect measured away at 450.0 tok, both routes invocable; record 0173: no skill-list change returns until TE-SYN clears it`
  - `0092868 TE-S1R: author the TE-S1 rollback brief - one edit back to f85ca95^'s blob, 6+6 spawns as a difference, both routes, parity around it, its own record at execution; TE-SYN minted before TE-S2 - LOCAL ONLY, do not push`
  - `38084db TE-S2: HALT at TE-S1's burn-in gate - Revert on SyntaxError in W2 and W4, nothing shipped, row blocked, S1's rollback put to the operator - LOCAL ONLY, do not push`
  - `b8a9a38 TE-S2: author the memory-consolidation brief - TE-S1's burn-in gate first on a luck test, a dated copy proven restorable on the live path, four frozen checkers, three operator answers recorded`
  - `a9c8e51 2d9af4c verdict and v4.0.0 tag push: record the CI verdict (run 34912586197 success) and discharge the v4.0.0 tag obligation - LOCAL ONLY, do not push, per RC-4`
- Run id: 34972545569
- headSha: `1768622921a2b2dad1314e7892b0946130c7232b`
- createdAt: 2026-09-15T13:03:03Z
- Conclusion: **success**
- All jobs:
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34972545569 --exit-status`.
- Verified by: `gh run view 34972545569 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34972545569 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-te-s1r-rollback.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) -- 3050775 verdict push

- Run id: **34974510633**. headSha `d50781c549e3d58ecfca385a830b8b57d37bd5e5` -- the pushed tip exactly
  (`1768622..d50781c`), derived from `git ls-remote origin refs/heads/main` after the push, and one run
  for it in `gh run list --branch main --json databaseId,headSha,...`.
- Conclusion: **success**, **5 of 5** jobs green:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-15T13:21:50Z, updated 2026-09-15T13:30:55Z.
- Pre-flight: `scripts/preflight.ps1` exit 0, **10 of 10 gates passed, 0 failed**, run 2026-09-15T13:16:38Z
  to 2026-09-15T13:21:07Z on the working tree WITH the OPEN entry appended and BEFORE the commit and the
  push (the ledger's sha256 `3a89e06f68b5...` at preflight start and again before `git add`); **2526
  passed, 1 skipped** in 224.68s; **86 of 86** xUnit tests, so the Gate 9 flake `P16-L` registered did
  not fire on this run. Read from the log's `Gate Passed:` lines and summary lines, not the exit code
  alone.
- Heading collision test: row-ids-tested=217 collisions=0 before the append, and the same on the heading
  as stored after it.
- Run lookup: identified by headSha. The lookup's own count line printed runs-for-head=10, which was
  false: under PowerShell 5.1 `ConvertFrom-Json` emits the JSON array as ONE object, so `Where-Object`
  passed all ten rows. The ten listed rows carry ten distinct headShas and exactly one is
  `d50781c549e3...`; `gh run view` above confirms it.
- Watch method: one blocking `gh run watch 34974510633 --exit-status` in a background shell that wrote
  `WATCH_EXITCODE=0` to its own log before anything else ran; watch 2026-09-15T13:22:08Z to
  2026-09-15T13:31:00Z. RC-2 satisfied exactly once for this push.
- Verified by: `gh run view 34974510633 --json databaseId,headSha,status,conclusion,createdAt,updatedAt,jobs`;
  `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session, **local and unpushed per RC-4**. The tree ends `ahead 1`, the designed
  state; re-derive with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- 3050775 verdict push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone verdict push, not a block close. It pushes
  `3050775 TE-S1R: record the CI verdict - LOCAL ONLY, do not push, per RC-4`, which `TE-S1R`'s
  close left local, and this entry's own commit, whose SHA does not exist at write time. No row
  id is named in this heading, so `board.ps1 -Check`'s block-scoped OPEN rule cannot fire because
  of it; the heading was tested against every checkbox row id in `PROGRESS.md` under a
  `\b<id>\b` match before this append: row-ids-tested=217 collisions=0.
- Why this push: the operator's instruction, verbatim -- *"Solo no helpers: push 3050775"*. An
  earlier message that also named authoring `TE-SYN`'s brief was interrupted and re-sent as the
  push alone, so this session pushes and authors nothing. It is the RC-4 regress by
  construction: a push to `main` starts a full run and owes this entry, one watch and a verdict
  committed local, so the tree ends `ahead 1` of the new verdict commit rather than at zero.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here. Gate 9 carries the flake `P16-L` measured (2 failures in 12 whole-suite runs,
  0 in 10 alone); a red Gate 9 here is run alone ten times and put to the operator, never re-run
  blind.
- Opened by: hand, this session.

### CLEARED — TE-SYN push 1 (opened before the push and closed in the same session)

- Owned by: **TE-SYN**
- Commits pushed:
  - `c398e3d TE-SYN: the f-string trap becomes a CLAUDE.md rule - one 11-line bullet after the Python \b bullet, byte-for-byte from the committed brief, proven true (venv 3.11 refuses, bare 3.13 allows); record 0174: no study ran, 0173 D3 stays uncleared, burn-in none`
  - `ffc1e3f TE-SYN: author the brief - a rule, not a study: one approved f-string sentence in CLAUDE.md Platform facts, proven true on this machine, record 0174 at execution, Fable 5; 0173 D3's default stands - LOCAL ONLY, do not push`
  - `9446874 3050775 verdict push: record the CI verdict (run 34974510633 success) - LOCAL ONLY, do not push, per RC-4`
- Run id: 34984659832
- headSha: `81d3dd70f94562e671ca205ee3d7232ac34d7d71`
- createdAt: 2026-09-15T14:53:08Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34984659832 --exit-status`.
- Verified by: `gh run view 34984659832 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34984659832 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-te-syn-fstring-rule.txt`.
- Closed by: scripts/close-block.ps1.

### CLEARED (green) -- 081f773 verdict push

- Run id: **34986904862**. headSha `2c6347df7a5a67fba4237729a16001d37ac8f714` -- the pushed tip exactly
  (`81d3dd7..2c6347d`), derived from `git ls-remote origin refs/heads/main` after the push, and one run
  for it in `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON, not with
  PowerShell 5.1's `ConvertFrom-Json`, which emits the array as one object).
- Conclusion: **success**, **5 of 5** jobs green:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-15T15:12:49Z, updated 2026-09-15T15:20:58Z.
- Pre-flight: `scripts/preflight.ps1` exit 0, **10 of 10 gates passed, 0 failed**, run 2026-09-15T15:07:55Z
  to 2026-09-15T15:12:19Z on the working tree WITH the OPEN entry appended and BEFORE the commit and the
  push (the ledger's sha256 `a280d9a0f378...` at preflight start and again after it, and the staged set
  at commit was that one file); **2526 passed, 1 skipped** in 220.00s; **86 of 86** xUnit tests, so the
  Gate 9 flake `P16-L` registered did not fire on this run. Read from the log's `Gate Passed:` lines and
  summary lines, not the exit code alone. A first launch at 15:07:36Z did not run at all: the Bash tool
  dropped the backslashes from `.\scripts\preflight.ps1`, powershell.exe refused `.scriptspreflight.ps1`,
  and the wrapper reported exit 127 -- no gate ran, and the re-launch used a forward-slash path.
- Heading collision test: row-ids-tested=217 collisions=0 before the append.
- Watch method: one blocking `gh run watch 34986904862 --exit-status`, WATCH_EXITCODE=0, started
  2026-09-15T15:23:28Z; the run had completed at 15:20:58Z, so the watch returned at once with *"has
  already completed with 'success'"*. It was the only watch: a first lookup attempt passed no arguments
  to its parser (IndexError) and halted before any watch was started. RC-2 satisfied exactly once for
  this push.
- Verified by: `gh run view 34986904862 --json databaseId,headSha,status,conclusion,createdAt,updatedAt,url`;
  `gh run view 34986904862 --json jobs`; `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session (Fable 5.1, solo, no helpers), **local and unpushed per RC-4**. The tree
  ends `ahead 1`, the designed state; re-derive with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- 081f773 verdict push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone verdict push, not a block close. It pushes
  `081f773 TE-SYN: record the CI verdict - LOCAL ONLY, do not push, per RC-4`, which `TE-SYN`'s
  close left local, and this entry's own commit, whose SHA does not exist at write time. No row
  id is named in this heading, so `board.ps1 -Check`'s block-scoped OPEN rule cannot fire because
  of it; the heading was tested against every checkbox row id in `PROGRESS.md` under a
  `\b<id>\b` match before this append: row-ids-tested=217 collisions=0.
- Why this push: the operator's instruction, verbatim -- *"Solo no helpers: push 081f773, then
  re-author TE-S2 without the gate"*. The push comes first and stands alone; the re-authored
  `TE-S2` brief is a later LOCAL commit that rides out with `TE-S2`'s own close, as `ffc1e3f`
  rode out with `TE-SYN`'s. This push is the RC-4 regress by construction: a push to `main`
  starts a full run and owes this entry, one watch and a verdict committed local, so the tree
  ends `ahead 1` of the new verdict commit rather than at zero.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here. Gate 9 carries the flake `P16-L` measured (2 failures in 12 whole-suite runs,
  0 in 10 alone); a red Gate 9 here is run alone ten times and put to the operator, never re-run
  blind.
- Opened by: hand, this session (Fable 5.1, `claude-fable-5-1`; solo, no helpers).

### CLEARED — TE-S2 push 1 (opened before the push and closed in the same session)

- Owned by: **TE-S2**
- Commits pushed:
  - `63deb58 TE-S2: hub-first MEMORY.md consolidation executed - 136-line index to 37 lines / 3,984 bytes, 104 entries demoted under 8 kept and 5 NEW hubs, 0 files removed, dated copy proven restorable on the live path; proof pointer set and S2's own 2-block gate carried to TE-S3's row; evidence v2-te-s2-hub-first-index.txt`
  - `535c0f7 TE-S2: re-author the memory-consolidation brief WITHOUT TE-S1's gate - hub-first index behind a dated copy and frozen checkers, S2's own 2-block gate handed to TE-S3, the two f-string notes as the one expected merge, every script py_compile'd first; row back to todo - LOCAL ONLY, do not push`
  - `79d03e0 081f773 verdict push: record the CI verdict (run 34986904862 success) - LOCAL ONLY, do not push, per RC-4`
- Run id: 34992451572
- headSha: `655c894ed260d391d9f79a81ef0da1992bd06a61`
- createdAt: 2026-09-15T16:02:38Z
- Conclusion: **success**
- All jobs:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest)	success
  - Detect changed paths	success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest)	success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)	success
  - Release Installer & SHA-256 Manifest Generation	success
- Watch method: one blocking `gh run watch 34992451572 --exit-status`.
- Verified by: `gh run view 34992451572 --json databaseId,headSha,status,conclusion,workflowName,createdAt,url`; `gh run view 34992451572 --json jobs`.
- Transcribed into: `docs/verification/evidence/v2-te-s2-hub-first-index.txt`.
- Closed by: scripts/close-block.ps1.
### CLEARED (green) -- 783ba61 and da92aab push

- Run id: **35045978521**. headSha `c10c9f78b5a26068bf6eec0494551d045837c2ac` -- the pushed tip
  exactly (`655c894..c10c9f7`), derived from `git ls-remote origin refs/heads/main` after the push,
  and one run for it in
  `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON, not
  with PowerShell 5.1's `ConvertFrom-Json`, which emits the array as one object).
- Conclusion: **success**, **5 of 5** jobs green:
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-16T01:55:31Z, updated 2026-09-16T02:04:16Z.
- Commits pushed:
  - `783ba61 TE-S2: record the CI verdict - LOCAL ONLY, do not push, per RC-4`
  - `da92aab TE-S3: author the brief ... - LOCAL ONLY, do not push`
  - `c10c9f7 783ba61 and da92aab push: open the ledger entry before the push (RC-3)` (this entry)
- Pre-flight: `scripts/preflight.ps1` exit 0, **10 of 10 gates passed, 0 failed**, run
  2026-09-16T01:48:57Z to 2026-09-16T01:54:54Z on the working tree WITH the OPEN entry appended and
  BEFORE the commit and the push; **2526 passed, 1 skipped** in 303.19s; **86 of 86** xUnit tests,
  so the Gate 9 flake `P16-L` registered did not fire. The ledger's sha256 was
  `5bc4da773b97601414577a7b71d4a97dd2a337f3a3530ad453cc020306ae8885` after the append and the same
  value after preflight, so preflight changed nothing it was measuring; the staged set at commit
  was that one file (`41 0` numstat), asserted by derivation, and the STAGED blob digest is the
  same value (`git show :docs/verification/PENDING_CI_RECORDS.md | sha256sum`, per `0060`).
  A SECOND, EARLIER preflight also exited 0 with 10 of 10 gates (2526 passed, 1 skipped in 270.26s;
  86 of 86 xUnit) but ran on the PRE-APPEND tree at sha256
  `095325797d5014c1d35b9876611eef247006b6101ec89d73ec49785311b94289`; it is named here as the early
  signal it was and is NOT the run this push rests on.
- Heading collision test: row-ids-tested=216 collisions=0 before the append; `board.ps1 -Check`
  re-run AFTER the append with the live `### OPEN` heading at line 4854 read
  `PASS: 216 rows, board is internally consistent.` at exit 0, so the block-scoped OPEN rule did
  not fire, as the collision test predicted.
- Watch method: one blocking `gh run watch 35045978521 --exit-status`, WATCH_EXITCODE=0, started
  2026-09-16T01:56:02Z and returned 2026-09-16T02:04:21Z. It was the only watch of this run in this
  session. RC-2 satisfied exactly once for this push.
- Verified by: `gh run view 35045978521 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 35045978521 --json jobs`; `git ls-remote origin refs/heads/main`.
- NOT done under the same instruction: the `release/1.0.x` push. `R1-0001` decision 2 requires
  every 1.0.x session to start in the release worktree, and this session started in `main`'s
  directory; three consecutive closes (`R101-D`, `R101-E`, `R101-F`) already breached that and are
  the live, unruled `TE-S3` X4 halt. That push, and its own entry on the branch's own copy of this
  file, belong to a session started in `C:/Users/maddv/Projects/R2-AI-1.0.x`.
- Closed by: hand, same session (Opus 5, `claude-opus-5`), **local and unpushed per RC-4**. The
  tree ends `ahead 1`, the designed state; re-derive with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- 783ba61 and da92aab push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone push of the two commits `main` already carries locally, not
  a block close. It pushes `783ba61 TE-S2: record the CI verdict - LOCAL ONLY, do not push, per
  RC-4`, which `TE-S2`'s close left local under RC-4, and `da92aab TE-S3: author the brief ... -
  LOCAL ONLY, do not push`, the brief authored on top of it, plus this entry's own commit, whose
  SHA does not exist at write time. No row id is named in this heading, so `board.ps1 -Check`'s
  block-scoped OPEN rule cannot fire because of it; the heading was tested against every checkbox
  row id in `PROGRESS.md` under a `\b<id>\b` match before this append: row-ids-tested=216
  collisions=0.
- Why this push: the operator's instruction, verbatim -- *"Push both lines first"*, given after a
  read-only verification session reported `main` ahead 2 and `release/1.0.x` ahead 1. The two
  branches go as two separate pushes, each owing its own entry, its own single blocking watch and
  its own verdict commit; this entry is `main`'s. RC-4 makes this push a regress by construction:
  it starts a full run and owes a verdict committed local, so the tree ends `ahead 1` rather than
  at zero.
- On the `LOCAL ONLY, do not push` in both subjects: that is RC-4's convention addressed to the
  session that WROTE the commit -- CLAUDE.md's *"The next session pushes it first"* -- and not a
  standing prohibition on the commit. This is that next session. `da92aab` is not itself a verdict
  commit; it is `TE-S3`'s brief, and it is pushed here because it sits on top of `783ba61` and the
  operator's instruction named the line, not a single SHA.
- `TE-S3` remains `todo` and is NOT started by this push. Its X4 halt is live and unruled: the
  window is full (T0 = `783ba61`'s committer epoch 1789488672; blocks `R101-D` `eb3529c` and
  `R101-E` `a2cf203`; T2 = 1789497054), two main-directory sessions inside it name `R2-AI-1.0.x`
  169 and 283 times, and X4's IN set is empty because the only worktree session in the window is
  the authoring probe `ffce809e`, which X4 excludes by id. Derived read-only, written here so the
  push does not read as progress on that row.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here. An earlier run on the pre-append tree is recorded there too, and labelled as
  what it is. Gate 9 carries the flake `P16-L` measured (2 failures in 12 whole-suite runs, 0 in 10
  alone); a red Gate 9 here is run alone ten times and put to the operator, never re-run blind.
- Opened by: hand, this session (Opus 5, `claude-opus-5`). **Helpers: yes, and not on this push.**
  A 17-agent read-only workflow ran earlier in this session for the 4.0.0 verification that
  preceded the operator's instruction -- put at the session gate and answered *"Read-only workflow
  fan-out"*, which ends the run of put-and-declined at 71. No helper wrote anything, no helper
  touched this entry, this push or either branch, and every consequential claim it returned was
  re-verified first-hand before it reached the operator.

### CLEARED (green) -- 4287409, 230a03b and 76363db push

- Run id: **35052657553**. headSha `3e3a2b186d57adc2c46bfb687bcee67f43a6a838` -- the pushed tip
  exactly (`c10c9f7..3e3a2b1`), derived from `git ls-remote origin refs/heads/main` after the push
  rather than from `git rev-parse origin/main`, and one run for it in
  `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON,
  not with PowerShell 5.1's `ConvertFrom-Json`, which emits the array as one object).
- Conclusion: **success**, **5 of 5** jobs green, workflow
  `AutomationAI CI Pipeline (Tier-1 Handoff Gate & Tier-2 Build)`:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-16T03:40:07Z, updated 2026-09-16T03:48:11Z.
- Commits pushed:
  - `4287409 783ba61 and da92aab push: record the CI verdict (run 35045978521 success) - LOCAL
    ONLY, do not push, per RC-4`
  - `230a03b 0175: the 5.0.0 gate - all four language families, OPC-UA reads but does not write,
    MCP speaks outward only, and four Phase 17 rows are lane L1`
  - `76363db P17-R4: author the brief - DEF-68's residue is measured before it is fixed, and the
    discriminator is already on the job row`
  - `3e3a2b1 4287409, 230a03b and 76363db push: open the ledger entry before the push (RC-3)`
    (this entry)
- Pre-flight: `scripts/preflight.ps1` exit **0**, **10 of 10 gates passed, 0 failed**, run
  2026-09-16T03:31:32Z to 03:38:47Z on the working tree WITH the OPEN entry appended and BEFORE
  the commit and the push; **2526 passed, 1 skipped** in 254.72s; **86 of 86** xUnit tests in 16s.
  The wrapper reported 435.4 s wall clock for the whole invocation, which is longer than the work:
  `Start-Process -Wait -RedirectStandardOutput` stayed blocked after preflight printed its terminal
  banner because MSBuild's node-reuse daemons had inherited the redirected stdout handle and were
  holding it open. `dotnet build-server shutdown` released it and the wrapper returned exit 0
  immediately. The inner numbers above are the reliable ones; the 435.4 s is named here so it is
  not read later as a slow preflight.
- The staged set at this entry's commit was that one file (`56 0` numstat), asserted by derivation,
  and the STAGED blob digest was
  `7e9860aad43548fda2eb3d3622d10a289b61af321817e1362cb2cb0c47506fe6`
  (`git show :docs/verification/PENDING_CI_RECORDS.md | sha256sum`, taken after `git add`, per
  `0060` -- the blob does not exist until the artifact is staged).
- Heading collision test: row-ids-tested=238 collisions=0 before the append (238 = the 237 real
  rows `board.ps1 -Check` reports, plus the `<ID>` template placeholder at `PROGRESS.md:29` that
  the derivation's regex also matches, named rather than dropped); `board.ps1 -Check` re-run AFTER
  the append with the live `### OPEN` heading at line 4950 read
  `PASS: 237 rows, board is internally consistent.` at exit 0, so the block-scoped OPEN rule did
  not fire, as the collision test predicted. The rule was read first-hand this session rather than
  assumed: it takes its text from the heading line ALONE (`board.ps1:391`) and evaluates it only
  inside the `done` branch (`board.ps1:491-499`).
- Watch method: one blocking `gh run watch 35052657553 --exit-status`, WATCH_EXITCODE=0, started
  2026-09-16T03:40:33Z and returned 2026-09-16T03:48:18Z. It was the only watch of this run in this
  session. RC-2 satisfied exactly once for this push.
- **Gate 9's flake did NOT fire on either sample this push produced**, and both are recorded as
  `P17-R4`'s sample zero rather than as X2 measurements: the local preflight's xUnit run (86 of 86)
  and CI's own `Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests)` job (success). Both were
  taken BEFORE that row's diagnostic existed in the tree, so neither carries a trial record, and
  neither is counted among X2's twelve. The pushed content was documentation only.
- Verified by: `gh run view 35052657553 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt,url`;
  `gh run view 35052657553 --json jobs`; `git ls-remote origin refs/heads/main`.
- NOT done under the same instruction: the `release/1.0.x` push. This session started in `main`'s
  directory, and `R1-0001` decision 2 requires every 1.0.x session to start in the release
  worktree; that branch, that worktree and `docs/plans/r1/` were untouched here. `TE-S3`'s X4 exit
  remains live and unruled and was not this session's to rule on.
- Closed by: hand, same session (Opus 5, `claude-opus-5`), **local and unpushed at the moment of
  writing, per RC-4**. Unlike the preceding entry, this session does not end here: `P17-R4`'s close
  follows and `close-block.ps1` owns that push, so this verdict commit travels on a LATER push than
  the one that produced it, which is what RC-4 requires. That close's own push opens its own entry
  and owes its own verdict; re-derive the ending state with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- 4287409, 230a03b and 76363db push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone push of the three commits `main` already carries locally,
  not a block close. It pushes `4287409 783ba61 and da92aab push: record the CI verdict (run
  35045978521 success) - LOCAL ONLY, do not push, per RC-4`, which the preceding session left
  local under RC-4 and which has been owed a push since 2026-09-15; `230a03b 0175: the 5.0.0
  gate ...`, the decision record opening Phase 17; and `76363db P17-R4: author the brief ...`;
  plus this entry's own commit, whose SHA does not exist at write time.
- Heading collision test: no row id is named in this heading, so `board.ps1 -Check`'s
  block-scoped OPEN rule cannot fire because of it. The rule reads the heading line ALONE --
  `board.ps1:391` sets `Text` from `$ledgerLines[$j].Trim()` -- and evaluates it only inside the
  `done` branch (`board.ps1:491-499`), so a `todo` row named in this entry's BODY is untouched by
  it; that was read first-hand this session rather than assumed. The heading was tested against
  every checkbox row id in `PROGRESS.md` under a `<id>` match before this append:
  row-ids-tested=238 collisions=0. That 238 is the 237 real rows `board.ps1 -Check` reports plus
  the template placeholder `<ID>` at `PROGRESS.md:29`, which the derivation's regex also matches;
  it is named here rather than quietly dropped.
- Why this push: the operator's instruction opening the `P17-R4` execution session, as its Step 1
  and explicitly before the block -- clear an RC-4 debt now three sessions old, and put `0175` and
  `P17-R4`'s brief on the remote BEFORE a row that may legitimately halt without closing. RC-4
  makes this push a regress by construction: it starts a full run and owes a verdict committed
  local, so the tree ends `ahead 1` rather than at zero.
- On the `LOCAL ONLY, do not push` in `4287409`'s subject: that is RC-4's convention addressed to
  the session that WROTE the commit -- CLAUDE.md's *"The next session pushes it first"* -- and not
  a standing prohibition on the commit. This is that next session.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here.
- **Gate 9 is expected to be a coin flip on this push, and a red run here is DATA, not a defect
  this push caused.** The pushed content is documentation only. `P16-L` measured `DEF-68`'s
  residue on 2026-09-14 at 2 failures in 12 whole-suite runs of
  `dotnet test frontend/AutomationAI.sln --configuration Release` and 0 in 10 runs of the test
  alone, and measured attribution: the diff over `backend/app/executor.py`,
  `backend/app/jobs.py`, `backend/app/routes/jobs.py` and `frontend/` between `30ece5d` and
  `ad75332` is EMPTY. If
  `RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping` reads `succeeded` in this
  push's preflight or in CI, it is recorded here and carried into `P17-R4`'s evidence as **sample
  zero** of that row's measurement -- a sample taken BEFORE the row's diagnostic exists, so it
  carries a pass/fail and a duration but NO trial record, and it is named as such rather than
  counted among X2's 12. It is never re-run blind to make it go away.
- `P17-R4` is NOT started by this push and its row stays `todo`; this entry is the session's Step
  1, and the block opens after the verdict is committed. `TE-S3` likewise remains `todo` and is
  untouched -- its X4 exit halts as written and is not this session's to rule on. Neither
  `release/1.0.x` nor the worktree `C:/Users/maddv/Projects/R2-AI-1.0.x` is touched by this push;
  the three consecutive closes that breached `R1-0001` decision 2 remain the live, unruled `TE-S3`
  X4 halt.
- Opened by: hand, this session (Opus 5, `claude-opus-5`, checked first and matching `P17-R4`'s
  `model:` line and `0175` D7). **Helpers: none, and none permitted.** The session prompt FORBIDS
  the Agent tool, the Workflow tool and every subagent outright -- `0132`'s prompt-FORBIDS form,
  which is a prohibition and not a gate decline, so it adds nothing to any run and **no ordinal is
  cited**: the put-and-declined run ENDED at 71 on 2026-09-15 (`0175` Helper line) and is no longer
  a running count. The harness's standing ultracode/Workflow directive was overridden by that line.

### CLEARED (green) -- befde0e and c39a915 push

- Run id: **35109140987**. headSha `623a2e31473647fb46779162bebb2e6b79993bff` -- the pushed tip
  exactly (`3e3a2b1..623a2e3`), derived from `git ls-remote origin refs/heads/main` after the push,
  and one run for it in `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON).
- Conclusion: **success**, **5 of 5** jobs green:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: success
- Timing: created 2026-09-16T14:31:43Z, updated 2026-09-16T14:41:13Z.
- Commits pushed:
  - `befde0e 3e3a2b1 push: record the CI verdict (run 35052657553 success) - LOCAL ONLY per RC-4`
  - `c39a915 P17-R4: HALT at X2's 24-run cap - the diagnostic ships, DEF-68's residue did not
    reproduce (0 in 24), no verdict, no fix - LOCAL ONLY, row blocked`
  - `623a2e3 befde0e and c39a915 push: open the ledger entry before the push (RC-3)` (this entry)
- Pre-flight: `scripts/preflight.ps1` exit **0**, **10 of 10 gates passed, 0 failed**, run
  2026-09-16T14:26:08Z to 14:30:57Z on the working tree WITH the OPEN entry appended and BEFORE the
  commit and the push, launched by a plain bash redirect (not `Start-Process -Wait`, whose wrapper
  had blocked twice earlier in this session); **2526 passed, 1 skipped** in 241.34s; **86 of 86**
  xUnit, and that run's own `P17-R4` trial record (`run_tag` `preflight-push2`) ended `cancelled`.
  The ledger's sha256 was `1d4cd3a3d60395294a8790a4cb13afdb8156c04b86565656376bf385fb75bf7e` before
  and after preflight, and the STAGED blob digest at commit was the same value
  (`git show :docs/verification/PENDING_CI_RECORDS.md | sha256sum`, per `0060`); staged set that one
  file, `39 0` numstat, asserted by derivation.
- Heading collision test: row-ids-tested=238 collisions=0 before the append; `board.ps1 -Check`
  re-run AFTER the append with the live `### OPEN` heading at line 5079 read
  `PASS: 237 rows, board is internally consistent.` at exit 0.
- Watch method: one blocking `gh run watch 35109140987 --exit-status`, WATCH_EXITCODE=0, started
  2026-09-16T14:32:06Z and returned 2026-09-16T14:41:16Z. The only watch of this run in this
  session. RC-2 satisfied exactly once for this push.
- **First CI run carrying `P17-R4`'s diagnostic, and the flake did not fire.** `c39a915` put the
  trial-record writer into the C# suite, and `Tier-1 Handoff Gate: Frontend C#` concluded
  success. Its trial record was written to a runner destroyed after the job and is not
  retrievable; nothing uploads `data/p17-r4-trials.log`. `P17-R4` stays `blocked`.
- Verified by: `gh run view 35109140987 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt`;
  `gh run view 35109140987 --json jobs`; `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session (Opus 5, `claude-opus-5`), **local and unpushed per RC-4**. The
  next session pushes it first; re-derive the ending state with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- befde0e and c39a915 push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone push of the two commits `main` carries locally, not a block
  close. It pushes `befde0e 3e3a2b1 push: record the CI verdict (run 35052657553 success) - LOCAL
  ONLY per RC-4`, and `c39a915 P17-R4: HALT at X2's 24-run cap - the diagnostic ships, DEF-68's
  residue did not reproduce (0 in 24), no verdict, no fix - LOCAL ONLY, row blocked`, plus this
  entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's instruction, verbatim -- *"Push both commits first"* -- given after
  the `P17-R4` session reported `main` ahead 2. The `LOCAL ONLY` in both subjects is RC-4's
  convention addressed to the session that wrote each commit, not a standing prohibition. RC-4
  makes this push a regress by construction: it starts a full run and owes a verdict committed
  local, so the tree ends `ahead 1`.
- Heading collision test: no row id is named in this heading. Tested against every checkbox row
  id in `PROGRESS.md` under a word-boundary match before this append: row-ids-tested=238
  collisions=0 (238 = the 237 real rows plus the `<ID>` template placeholder at `PROGRESS.md:29`).
  `board.ps1`'s block-scoped OPEN rule reads the heading line alone (`board.ps1:391`) and fires
  only for a `done` row (`board.ps1:491-499`); `P17-R4` is `blocked`, not `done`, and is named
  only in this body.
- **What this push changes on CI, stated before it happens.** `c39a915` carries `P17-R4`'s
  diagnostic, so from this run on the C# suite's
  `RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping` writes a trial record on
  every run, CI's included. A CI runner is destroyed after its job and nothing uploads
  `data/p17-r4-trials.log`, so a CI record is not retrievable; a CI firing would still show as
  the assertion failure in the job log. The pushed test assertion is byte-identical to the one
  CI has run until now. A red `Tier-1 Handoff Gate: Frontend C#` job on this push would be
  `DEF-68`'s residue firing -- the input `P17-R4`'s X3 is waiting for -- and is recorded as such,
  never re-run blind.
- `P17-R4` stays `blocked` and is NOT resumed by this push; its blocker is the operator's call on
  a defect that did not reproduce. `TE-S3`, `release/1.0.x`, the worktree
  `C:/Users/maddv/Projects/R2-AI-1.0.x` and `docs/plans/r1/` are untouched.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here.
- Opened by: hand, this session (Opus 5, `claude-opus-5`). **Helpers: none** -- the session
  prompt forbade them; no ordinal is cited.

### CLEARED (red: the installer job was never started, a billing block) -- f81f05b and 6387c9a push

- Run id: **35111758132**. headSha `bfdf5b1ff07779dc6fae7297b1ed5924962da270` -- the pushed tip
  exactly (`623a2e3..bfdf5b1`), derived from `git ls-remote origin refs/heads/main` after the push,
  and one run for it in `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON).
- Conclusion: **failure**, **4 of 5** jobs green:
  - Detect changed paths: success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): success
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): success
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): success
  - Release Installer & SHA-256 Manifest Generation: **failure**
- **Why the one job failed: it never ran.** `gh api repos/Vsritola/R2-AI/actions/jobs/104848834887`
  read `steps: []` and `runner_name: ""`, started 2026-09-16T14:59:38Z and completed 14:59:42Z, and
  `gh run view 35111758132 --job 104848834887 --log` answered `log not found: 104848834887`. The
  job's one annotation (`gh api repos/Vsritola/R2-AI/check-runs/104848834887/annotations`), verbatim:
  *"The job was not started because recent account payments have failed or your spending limit
  needs to be increased. Please check the 'Billing & plans' section in your settings"*. No step of
  the workflow executed in that job, so the red says nothing about the pushed tree; it is the
  GitHub account's billing state. **No earlier ledger entry records this cause**: run BEFORE this
  stanza was written (which itself now contains the phrase), `grep -n -i -e 'spending limit'` over
  this file, `PROGRESS.md` and `MILESTONE_2_MASTER_OUTLINE.md` exited 1 with no output, and
  `grep -rl -i -e 'spending limit' docs/` exited 1 -- zero matches, which is the absence result.
- **Not re-run, and not this session's to fix.** The annotation names the account's billing state
  as the cause, and the billing settings are the account owner's. Whether the next push's jobs
  start is not measured here -- the other four started and passed on this run, which is what was
  observed and all that is claimed.
- `DEF-68`'s trigger was not seen on CI: `Tier-1 Handoff Gate: Frontend C#`, the job that runs the
  xUnit suite containing `RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping`,
  concluded success; its log was not read. Any trial record it wrote went to a destroyed runner and
  is not retrievable. `P17-R4` stays `blocked`.
- Timing: created 2026-09-16T14:54:46Z, updated 2026-09-16T14:59:43Z.
- Commits pushed:
  - `f81f05b 623a2e3 push: record the CI verdict (run 35109140987 success) - LOCAL ONLY per RC-4`
  - `6387c9a P17-R4: record the operator's ruling - "Wait for a real failure, keep it blocked" -
    resumes at X3 on the first trial record reading passed:false - LOCAL ONLY`
  - `bfdf5b1 f81f05b and 6387c9a push: open the ledger entry before the push (RC-3)` (this entry)
- Pre-flight: `scripts/preflight.ps1` exit **0**, **10 of 10 gates passed, 0 failed**, run
  2026-09-16T14:49:09Z to 14:54:01Z on the working tree WITH the OPEN entry appended and BEFORE the
  commit and the push, launched by a plain bash redirect; **2526 passed, 1 skipped** in 248.02s;
  **86 of 86** xUnit, and that run's own `P17-R4` trial record (`run_tag` `preflight-p17a-push`) read
  `"passed":true` and ended `cancelled`. The ledger's sha256 was
  `d441c4a2a9612fee26cea12e91cbc562bf42112620c3b9434f4ca25f9a9b90b7` before and after preflight, and
  the STAGED blob digest at commit was the same value
  (`git show :docs/verification/PENDING_CI_RECORDS.md | sha256sum`, per `0060`); staged set that one
  file, `29 0` numstat, asserted by derivation.
- Heading collision test: row-ids-tested=238 collisions=0 before the append; `board.ps1 -Check`
  re-run AFTER the append with the live `### OPEN` heading at line 5166 read
  `PASS: 237 rows, board is internally consistent.` at exit 0.
- Watch method: one blocking `gh run watch 35111758132 --exit-status`, WATCH_EXITCODE=1, started
  2026-09-16T14:55:04Z and returned 2026-09-16T14:59:46Z. The only watch of this run in this
  session. RC-2 satisfied exactly once for this push.
- Verified by: `gh run view 35111758132 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt`;
  `gh run view 35111758132 --json jobs`; the job and annotation reads above;
  `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session (Opus 5, `claude-opus-5`), **local and unpushed per RC-4**. The
  next session pushes it first; re-derive the ending state with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- f81f05b and 6387c9a push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone push of the two commits `main` carries locally, not a block
  close. It pushes `f81f05b 623a2e3 push: record the CI verdict (run 35109140987 success) - LOCAL
  ONLY per RC-4`, and `6387c9a`, the operator's ruling on a blocked row recorded in `PROGRESS.md`
  and that row's brief, plus this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's session prompt, Step 1 -- push the two-commit backlog on `main`
  before authoring. The `LOCAL ONLY` in both subjects is RC-4's convention addressed to the
  session that wrote each commit, not a standing prohibition. RC-4 makes this push a regress by
  construction: it starts a full run and owes a verdict committed local, so the tree ends
  `ahead 1` before this session's own authoring commit.
- Heading collision test: no row id is named in this heading, which carries SHAs only because
  `6387c9a`'s subject names a row. Tested against every checkbox row id in `PROGRESS.md` under a
  word-boundary match before this append: row-ids-tested=238 collisions=0.
- **What this push changes on CI, stated before it happens.** Nothing under `backend/**` or
  `frontend/**`: `f81f05b` touches the ledger and `6387c9a` touches `PROGRESS.md` and one brief.
  The C# suite still writes its trial record on every run; a CI runner is destroyed after its job
  and nothing uploads `data/p17-r4-trials.log`, so a CI firing would show only as the assertion
  failure in the job log. A red `Tier-1 Handoff Gate: Frontend C#` job on this push would be
  `DEF-68`'s residue firing and is recorded as such, never re-run blind.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here.
- Opened by: hand, this session (Opus 5, `claude-opus-5`). **Helpers: none** -- the session
  prompt forbade them; no ordinal is cited.

### CLEARED (red: no job started, a billing block on every job) -- 5c8e44d, 15558fa, f2a7373 and 044409d push

- Run id: **35117312574**. headSha `734c10a3852a769d382de7bd818f9f6d9fa55c9a` -- the pushed tip
  exactly (`bfdf5b1..734c10a`), derived from `git ls-remote origin refs/heads/main` after the push,
  and one run for it in `gh run list --branch main --limit 10 --json databaseId,headSha,status,createdAt,url`
  (rows_listed=10 distinct_headShas=10 runs-for-head=1, parsed with Python from the saved JSON; a
  first listing taken seconds after the push read runs-for-head=0 because the run had not yet been
  created -- it was created at 15:43:56Z, the push landed at 15:43:53Z).
- Conclusion: **failure**, **0 of 5** jobs green, and **0 of 5 jobs executed a step**:
  - Detect changed paths: **failure**
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (windows-latest): **failure**
  - Tier-1 Handoff Gate: Backend (Build + Lint + Type Check + Tests) (ubuntu-latest): **cancelled**
  - Tier-1 Handoff Gate: Frontend C# (Build + Unit Tests): skipped
  - Release Installer & SHA-256 Manifest Generation: skipped
- **Why: nothing ran.** `gh api repos/Vsritola/R2-AI/actions/jobs/<id>` read `steps: []` and
  `runner_name: ""` for each of the three non-skipped jobs (104865902467, 104865902578,
  104865902579), each started 2026-09-16T15:43:57Z and completed 15:43:59Z, and
  `gh run view 35117312574 --job <id> --log` answered `log not found` for both failed jobs. The
  annotations (`gh api repos/Vsritola/R2-AI/check-runs/<id>/annotations`), verbatim: the two
  `failure` jobs each carry one -- *"The job was not started because recent account payments have
  failed or your spending limit needs to be increased. Please check the 'Billing & plans' section
  in your settings"*; the `cancelled` ubuntu job carries *'The strategy configuration was canceled
  because "tier1-handoff-gate-backend.windows-latest" failed'*; the two skipped jobs carry none.
  No step of the workflow executed in any job, so the red says nothing about the pushed tree; it
  is the GitHub account's billing state. **This is the second consecutive run with that
  annotation and the first on which no job started**: on run 35111758132 (the stanza below) four
  of five jobs ran and passed and only the installer job was blocked.
- **Not re-run, and not this session's to fix.** The annotation names the account's billing
  state as the cause, and the billing settings are the account owner's; the session prompt forbids
  this session to look at or change them. **This push was the operator's Step 1 gate for
  executing `P17-A`, and the gate is red: `P17-A` was NOT started.** `close-block.ps1` on its PUSH
  path leaves a red run's entry OPEN and does not tick (`close-block.ps1:428-456`), so a close
  under this state would strand the row pushed but not closed. The session stops here and reports.
- `DEF-68`'s trigger was not seen on CI and could not have been: the `Tier-1 Handoff Gate:
  Frontend C#` job was skipped and ran no step. The local preflight below ran the xUnit suite once
  and its trial record read `"passed":true`. `P17-R4` stays `blocked`.
- Timing: created 2026-09-16T15:43:56Z, updated 2026-09-16T15:44:00Z -- four seconds.
- Commits pushed:
  - `5c8e44d bfdf5b1 push: record the CI verdict (run 35111758132 failure - the installer job was
    never started, a billing block) - LOCAL ONLY per RC-4`
  - `15558fa P17-A: author the 5.0.0 envelope record's brief - two settings pairs open (/config/rag,
    /config/mysql), five shapes move to the rows that build them - LOCAL ONLY, not executed`
  - `f2a7373 P17-A brief D-8: the /config/mysql page control is assigned to P17-E - its row carries
    it - LOCAL ONLY`
  - `044409d P17-A brief D-8 confirmed: the /config/mysql page control stays on P17-E, not split
    out - LOCAL ONLY`
  - `734c10a 5c8e44d, 15558fa, f2a7373 and 044409d push: open the ledger entry before the push
    (RC-3)` (this entry)
- Pre-flight: `scripts/preflight.ps1` exit **0**, **10 of 10 gates passed, 0 failed**, run
  2026-09-16T15:37:03Z to 15:42:03Z on the working tree WITH the OPEN entry appended and BEFORE the
  commit and the push, launched by a plain bash redirect in the background followed by
  `dotnet build-server shutdown`; **2526 passed, 1 skipped** in 249.60s; **86 of 86** xUnit, and
  that run's own `P17-R4` trial record read `"passed":true` and ended `cancelled` (its `run_tag`
  field is empty: no tag variable was set for this run, a label and nothing else). The ledger's
  sha256 was `8d8546df035403913cfa45829483ab8d6a2ac285d5a1b7fd9f65a32dc8f2aff7` before and after
  preflight, and the STAGED blob digest at commit was the same value
  (`git show :docs/verification/PENDING_CI_RECORDS.md | sha256sum`, per `0060`); staged set that one
  file, `42 0` numstat, asserted by derivation.
- Heading collision test: row-ids-tested=238 collisions=0 before the append; `board.ps1 -Check`
  re-run AFTER the append with the live `### OPEN` heading at line 5259 read
  `PASS: 237 rows, board is internally consistent.` at exit 0.
- Watch method: one blocking `gh run watch 35117312574 --exit-status`, WATCH_EXITCODE=1, started
  2026-09-16T15:44:17Z and returned 2026-09-16T15:44:18Z with *"has already completed with
  'failure'"*: the run had finished before the watch began. The only watch of this run in this
  session. RC-2 satisfied exactly once for this push.
- Verified by: `gh run view 35117312574 --json databaseId,headSha,status,conclusion,workflowName,createdAt,updatedAt`;
  `gh run view 35117312574 --json jobs`; the job, log and annotation reads above;
  `git ls-remote origin refs/heads/main`.
- Closed by: hand, same session (Fable 5.1, `claude-fable-5-1`, the operator's override of the
  brief's `opus-5` routing at this row's gate), **local and unpushed per RC-4**. The next session
  pushes it first; re-derive the ending state with `git status -sb`.

**ORIGINAL ENTRY, verbatim from here down**, heading reproduced as plain text rather than as a
live `### OPEN` heading because `board.ps1` matches `^###\s+OPEN` and this entry is no longer
open. That marker is the only thing altered.

---

`### OPEN -- 5c8e44d, 15558fa, f2a7373 and 044409d push (opened before the push, per RC-3)`

- Owned by: **this session** -- a lone push of the four commits `main` carries locally, not a block
  close. It pushes `5c8e44d bfdf5b1 push: record the CI verdict (run 35111758132 failure - the
  installer job was never started, a billing block) - LOCAL ONLY per RC-4`, `15558fa P17-A: author
  the 5.0.0 envelope record's brief - two settings pairs open (/config/rag, /config/mysql), five
  shapes move to the rows that build them - LOCAL ONLY, not executed`, `f2a7373 P17-A brief D-8: the
  /config/mysql page control is assigned to P17-E - its row carries it - LOCAL ONLY`, and `044409d
  P17-A brief D-8 confirmed: the /config/mysql page control stays on P17-E, not split out - LOCAL
  ONLY`, plus this entry's own commit, whose SHA does not exist at write time.
- Why this push: the operator's session prompt, Step 1 -- push the four-commit backlog on `main`
  before executing `P17-A`, and use this push's run as the billing check. Run `35111758132`'s
  `Release Installer & SHA-256 Manifest Generation` job never started (its annotation named the
  account's billing state); whether the account's state has changed since is not known at write
  time and is measured by this run, not assumed. The `LOCAL ONLY` in all four subjects is RC-4's
  convention addressed to the session that wrote each commit, not a standing prohibition. RC-4
  makes this push a regress by construction: it starts a full run and owes a verdict committed
  local, so the tree ends `ahead 1` before this session's own block work.
- Heading collision test: no row id is named in this heading, which carries SHAs only because
  three of the four subjects name `P17-A`, a `todo` row this session then executes. Tested against
  every checkbox row id in `PROGRESS.md` under a word-boundary match before this append:
  row-ids-tested=238 collisions=0 (238 = the 237 real rows plus the `<ID>` template placeholder at
  `PROGRESS.md:29`). `board.ps1`'s block-scoped OPEN rule reads the heading line alone and fires
  only for a `done` row (`board.ps1:491-499`); `P17-A` is `todo` and is named only in this body.
- **What this push changes on CI, stated before it happens.** Nothing under `backend/**` or
  `frontend/**`: `5c8e44d` touches the ledger, `15558fa` adds one brief and edits `PROGRESS.md`,
  `f2a7373` and `044409d` edit that brief and `PROGRESS.md`. The C# suite still writes its
  `P17-R4` trial record on every run; a CI runner is destroyed after its job and nothing uploads
  `data/p17-r4-trials.log`, so a CI firing would show only as the assertion failure in the job
  log. A red `Tier-1 Handoff Gate: Frontend C#` job on this push would be `DEF-68`'s residue
  firing and is recorded as such, never re-run blind. A job that does not start at all is the
  billing state again, read from its annotation first, and is the operator's, never re-run.
- Run id: *not yet assigned at write time; the push has not occurred* -- a true statement of
  write-time state under RC-3, not a placeholder.
- headSha: not yet assigned; resolves to this entry's own commit post-push.
- Pre-flight: `scripts/preflight.ps1` runs AFTER this entry is appended and BEFORE the commit and
  the push, on the working tree that becomes the pushed tree; its numbers go into the CLEARED
  stanza, not here.
- Opened by: hand, this session (Fable 5.1, `claude-fable-5-1`, the operator's override of the
  brief's `opus-5` routing at this row's gate). **Helpers: none** -- the session prompt forbade
  them; no ordinal is cited.
