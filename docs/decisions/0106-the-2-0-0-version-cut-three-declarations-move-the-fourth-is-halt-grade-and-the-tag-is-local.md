# 0106 — The 2.0.0 version cut: three declarations move, the fourth is halt-grade, and the tag is minted local

- **Date:** 2026-08-26
- **Status:** accepted
- **Block:** `P13-M` (brief-authoring session). Authors `docs/plans/v2/P13-M.md`, adds
  `P13-H3` to the row's `dep:` and rewrites the row. Executes nothing.
- **Model:** Opus 5. `0080` decision 5's default; the operator answered Opus 5 at the gate.
  `run-block` §5's safety-critical list was examined and is **not** reached — this block
  edits version strings, prose and a changelog, and touches no interlock, auth, Job
  Object, path guard, apply gate, MCP surface or system prompt.
- **Helper agents:** none. Put at the gate and declined — the **fifty-fifth** consecutive
  solo answer. Ultracode was ON and does not override it.
- **Supersedes / amends:** nothing. It **suspends** `0079` decision 4's *"Pushed"* clause
  for the duration of `0095`, and **settles** the half of `0079` decision 4 that
  `PROGRESS.md` records as unresolved (decision 5). `0081` decision 4 and `0087`
  decision 4 are **re-derived and confirmed, not amended** (decision 2).
- **Related:** `0079` (the 1.0.0 cut this repeats, and the record whose reasoning is
  reused clause by clause), `0049` (where a release tag points, and the local-tag
  precedent), `0077` (v1.0 declared complete; `API_VERSION` made halt-grade at its
  decision 6), `0081` (the v2 roadmap; 2.0.0's scope at decision 3 and its accept-when at
  decision 5), `0087` (the envelope opened minimally, `API_VERSION` recorded against the
  code), `0095` (cloud pushes paused again — the record that makes this cut different
  from `P11-A`'s), `0098` (the `P10-B` rebuild that discharged `0079` decision 7's risk),
  `0104` (`P13-H3`, the row this one now waits for), `0105` (the acceptance drill whose
  numbers this cut declares against).

## Context

`P13-L` closed 2026-08-26 at `a404ebe`. Every row of Phase 13 is `done` except `P13-H3`,
and `0081` decision 3's last named item is *"the 2.0.0 version cut in `P11-A`'s shape."*
That is this row.

`P11-A` cut `1.0.0` five days ago and the shape is known: move the package version in
three files, retire the wording the version made false, mint an annotated tag on the
close commit. `ROADMAP.md:49` names this block for it in as many words — *"The next
release moves the three and leaves the fourth alone; `P13-M` is that row."*

**Three things are different this time, and each was derived rather than assumed.**

1. **Nothing can be pushed.** `0095` put the repository back into local-only mode on
   2026-08-24 — the GitHub account is out of Actions minutes — and
   `docs/verification/GITHUB_PAUSED.md` makes resuming operator-only. `P11-A`'s tag was
   pushed the day after it was minted. This one cannot be.
2. **The install-path risk `0079` decision 7 called this block's one real risk is
   discharged.** `P10-B` executed the tag-built installer over an existing `app-v0.1.0`
   on 2026-08-25 and the files landed in `app-v1.0.0`, 566 of them with 96 under
   `backend\`, exactly the expected counts. `UsePreviousAppDir=no` is proven by a run,
   not by a directive.
3. **The sweep is more dangerous, not less.** `P11-A` swept for `0.1.0`, a string with
   one trap in it. This block sweeps for `1.0.0` — the string the **frozen IPC contract**
   is written in.

## The gate — questions and answers, 2026-08-26, against `a404ebe`

Four questions, all four answered, all four as recommended. Recorded verbatim in
substance because this row carried no brief when the session opened.

1. **Does the 2.0.0 cut wait for `P13-H3`?** — **Wait.** The board lists `P13-H3` first
   (line 367 against this row's 373) and it has no priority field, so file order is the
   order; its brief exists at `fffa4cb` with record `0104`; and it is small. The
   counter-case was put honestly and not taken — see decision 7, which records why it was
   a real question and not a formality.
2. **What happens to the tag, given nothing can be pushed?** — **Mint it locally and owe
   the push.** Resuming pushes for the cut was offered, priced and declined; holding the
   whole cut until the billing cycle refills was offered and declined.
3. **The `566`/`96` file counts, which this block cannot re-measure** — **label them as
   owed.** Rebuilding inside this block was declined; deleting the check was declined and
   named as the weaken-a-gate shape.
4. **Helper agents and model?** — **Solo, Opus 5.**

## Decision 1 — the package version becomes `2.0.0`, in exactly three files

`installer/installer.iss:2`, `backend/pyproject.toml:7` and `backend/app/__init__.py:3`
each declare `1.0.0`. All three move to `2.0.0`. This is `0079` decision 1's list,
unchanged, at the new number.

`installer.iss:10` derives
`DefaultDirName={localappdata}\{#MyAppName}\app-v{#MyAppVersion}` from that constant, so
the install root becomes `app-v2.0.0`.

**Unlike at `P11-A`, the mechanism is proven.** `0079` decision 7 called the install path
this block's one real risk, because Inno Setup's `UsePreviousAppDir` default is `yes` and
would have put the new files in the old folder without showing a destination page.
`P11-A` set `UsePreviousAppDir=no` under §6.4 and could not test it; `P10-B` tested it on
2026-08-25 — silent install over an existing `app-v0.1.0`, files landed in `app-v1.0.0`,
the orphan reported and not deleted (`0098` decision 5). **The directive is exercised and
the number is the only variable.** `0079` decision 7 is therefore **discharged, not
re-inherited**, and `P13-M` does not re-walk it.

What remains unproven, and must be said in the evidence rather than implied around: **no
installer is compiled and no install is performed by this block** (decision 6), so what
this block proves is that the source *declares* `app-v2.0.0`.

## Decision 2 — `API_VERSION` stays `1.0.0`, and the finding is re-derived against the contract

`0081` decision 4 and `0087` decision 4 both record that `API_VERSION` does not move.
`0077` decision 6 makes moving it halt-grade. This record does not take those on their
word — the question is halt-grade, and a halt-grade question answered by citation is
answered by nobody.

**Re-derived this session, `v1.0.0` (`ec19e478`) against `a404ebe`,** by comparing
`contracts/openapi.json` at both refs:

| Kind of change | Count | Breaking? |
|---|---|---|
| Paths added | 5 — `/config/llm`, `/generate/{job_id}/repair`, `/requirements`, `/requirements/extract`, `/verify/{job_id}/result` | no |
| Paths removed | **0** | — |
| Methods removed from a surviving path | **0** | — |
| Schemas added | 6 — `LlmConfigRequest`, `LlmConfigView`, `RepairTrace`, `RequirementSet`, `RequirementsExtractRequest`, `VerifyRequest` | no |
| Schemas removed | **0** | — |
| Properties removed from a surviving schema | **0** | — |
| Properties newly `required` on a surviving schema | **0** | — |

The v2 envelope opening is **purely additive**. No existing caller breaks. `API_VERSION`
therefore stays `1.0.0`, and `contracts/openapi.json`'s `info.version` stays `1.0.0` with
it, because the two are pinned to each other and to the bootstrap handshake.

**After this block the four declarations stop agreeing, and that is the correct outcome,
not a defect to be fixed.** `0081` decision 4 predicted it — *"when the package moves to
2.0.0 they will disagree again — that is correct"* — and `ROADMAP.md:45-52` is the
sentence `P11-A` left as the guard. This record adds the other half of that guard: the
divergence is now **visible**, which is strictly safer than the agreement `P11-A`
created. A reader who sees `2.0.0` in three places and `1.0.0` in `version.py` is far
less likely to "finish the job" than one who sees four matching strings and moves the
one that is load-bearing.

**`backend/tests/test_envelope_freeze.py:938` — `assert API_VERSION == "1.0.0"` — is the
machine holding this, and it is on the brief's forbidden list.** Editing it to make a
sweep pass is the never-weaken-a-gate prohibition, and it is named here because a sweep
is exactly what would do it.

## Decision 3 — the sweep is enumerated, not run blind, and three of twenty files are the whole of it

Twenty tracked files outside `docs/decisions/`, `docs/verification/evidence/`,
`docs/plans/` and `CHANGELOG.md` contain the literal string `1.0.0`. **Three move.** The
census was taken with the dots escaped — `git grep -e '1\.0\.0'` — because an unescaped
dot makes `1.0.0` match `1a0b0` and falsifies the count in the direction of "found more,
looked thorough."

**Moves — the declarations (decision 1):**

| File | Line | Reads |
|---|---|---|
| `installer/installer.iss` | 2 | `#define MyAppVersion "1.0.0"` |
| `backend/pyproject.toml` | 7 | `version = "1.0.0"` |
| `backend/app/__init__.py` | 3 | `__version__ = "1.0.0"` |

**Must NOT move — the frozen IPC contract and the tree that is frozen outright:**

- `backend/app/version.py` — `API_VERSION`. Decision 2. Halt-grade.
- `contracts/openapi.json:5` — `info.version`, pinned to it.
- `backend/tests/test_envelope_freeze.py:932`, `:938` — the test that enforces it.
- `frontend/AutomationAI.Tests/BackendSupervisorTests.cs:12`, `:17`, `:23` — the
  handshake `api_version` in fixture JSON. `frontend/**` is **frozen in v1.0** and no
  block writes to it; this file is doubly protected and is on the forbidden list for both
  reasons.

**Must NOT move — unrelated strings that a blind sweep destroys.** This is `0079`
decision 1's trap, which named `backend/tests/parsers/test_parser_contract.py`'s ten
`parser_version="0.1.0"` fixtures. **That file is not the trap this time** — it still
reads `0.1.0` and this sweep does not see it. The new instance is:

- `backend/tests/graph/test_incremental.py:48`, `:189`, `:211`, `:265`, `:274` — five
  occurrences, every one a **stub parser's** declared version (`_StubParser(version=
  "1.0.0")`, `state.parser_version == "1.0.0"`). An unrelated field wearing the same
  string. A sweep that treats `1.0.0` as one concept breaks these assertions for nothing.
- `testdata/public/atlanta-office-demos/IoTDemo/20_Tc3_Sample_Demo_Rack/`
  `Tc3_Sample_Demo_Rack/PLC/POUs/00_MainBlocks/MAIN.TcPOU` — two occurrences inside the
  **vendored public corpus** (`0093`). `.gitattributes` marks `testdata/**` and `*.TcPOU`
  as `-text` precisely so these bytes are never translated; editing one byte of a
  vendored file breaks its byte-exactness rule and every parse measurement taken on it.

**Documents that move, because they describe the product as it is now** — this is `0079`
decision 6's enumeration at the new number, and the executing block re-derives the line
numbers rather than trusting these:

- `README.md:9` (*"describes v1.0, tagged `v1.0.0`"*), `:102`, `:109`, `:111`.
- `ROADMAP.md:16-19` (the version-scheme paragraph), `:45`, `:49`.
- `docs/getting-started.md:29`, `:35-36`, `:69`.
- `docs/deployment/01-INSTALL.md:45`, `:61-62`; `03-TEST-PLAN.md:39`, `:45`, `:46`,
  `:59`; `05-UNINSTALL-AND-DATA.md:17`, `:62`; `OVERVIEW.md:43`.

**Two of those paragraphs become false rather than merely stale, and must be rewritten,
not renumbered.** `README.md:109-113` and `docs/getting-started.md:35-36` and
`01-INSTALL.md:61-62` each explain that the package version and `api_version` read the
same string by *coincidence, not coupling*. After decision 1 they read **different**
strings. The paragraphs get simpler and stronger — the two numbers now visibly disagree,
which is the argument those paragraphs were making the hard way — but a session that
only swaps `1.0.0` for `2.0.0` in them produces prose that says the two numbers agree
while the files show they do not. This is the direct analogue of `0079` decision 6's
*"Three different numbers, none of them wrong"* paragraph in `README.md`, and it is
called out here for the same reason: it is the sentence the sweep silently ruins.

**Documents that do NOT move, because they are history:** `PROGRESS.md` (19
occurrences), `MILESTONE_2_MASTER_OUTLINE.md` (3),
`docs/verification/PENDING_CI_RECORDS.md` (3), and — frozen outright —
`docs/decisions/**`, `docs/verification/evidence/**`, `docs/plans/**`, and every
`CHANGELOG.md` heading at or below `## [1.0.0]`.

## Decision 4 — an annotated `v2.0.0` tag, placed on the close commit, minted **local**, its push owed

- **Annotated**, not lightweight, matching `v1.0-slice` and `v1.0.0`. Its message names
  this record and the block, and is written **BOM-free**.
- **Placed on the commit `close-block.ps1` has ticked and committed** — `0049` decision 5
  and `0079` decision 4's placement clause, both satisfiable here without conflict; see
  decision 5.
- **NOT pushed.** `0079` decision 4's fourth bullet requires a push, on the reasoning that
  a tag existing only on one machine cannot anchor a redeploy after a disk failure. That
  reasoning is **still true and is not disputed**; what has changed is that `0095` forbids
  the push and reserves resuming to the operator alone. **The clause is suspended for the
  duration of `0095`, not superseded** — the difference matters, because a supersession
  would have to be re-argued when pushes resume and a suspension simply lapses.
- **This is `0049`'s situation exactly, and its precedent governs.** `0049` made
  `v1.0-slice` local because `0019` had suspended pushes; `0095` re-creates that state
  for the same machinery. The tag is minted now and pushed when the operator resumes.
- **The push is registered as a standing obligation in `PROGRESS.md`**, naming the tag,
  the commit it points at, and the single command that discharges it
  (`git push origin main --follow-tags`). Registering it is `P13-M`'s work; discharging
  it is not, and cannot be.
- **`scripts/local-backup.ps1` matters more than usual and the obligation says so.** A
  local-only tag is one disk failure from gone, and `GITHUB_PAUSED.md` already instructs
  a bundle after every close. The obligation restates it because this is the artifact
  where losing it costs the most.

**`v1.0-slice` and `v1.0.0` are not deleted, not moved and not renamed.** Both stand.
`v1.0.0` on `ec19e47` is what `0098`'s package was rebuilt from and what
`build_deployment_package.py --installer-ref v1.0.0` names.

## Decision 5 — the inherited `0079` decision 4 fork, settled both ways

`PROGRESS.md`'s standing obligations hand this block an unresolved question in as many
words: *"no record still says which of `0079` decision 4's two requirements yields in
PUSH mode, so the `2.0.0` cut meets the same fork and should settle it by record rather
than halting on it again."*

**For this block, the fork does not arise.** Derived from `scripts/close-block.ps1:186-262`
rather than recalled: the LOCAL-ONLY path writes the evidence file, ticks `PROGRESS.md`,
stages both and makes **one** commit. The tag placed on that commit therefore points at a
tree whose `PROGRESS.md` reads `done` **and** breaks no push rule, because there is no
push. Both of `0079` decision 4's requirements are satisfiable at once. This is the same
one-commit shape `v1.0-slice` sits on (`bdb4df7`, *"P4-C2: close LOCAL-ONLY"*).

**For PUSH mode, settled prospectively, because `PROGRESS.md` asked for a record and a
record costs nothing now and a halt later costs a session.** When pushes resume, a close
produces two commits — a pushed ledger/push commit whose tree still reads `todo`, and an
RC-4 verdict commit carrying the tick that stays local. **Placement wins; immediacy
yields.** The tag goes on the ticked verdict commit and travels to the remote with that
commit on the next session's push, via `git push origin main --follow-tags`.

The reasoning, stated so it is not re-argued:

- A tag on the pushed commit points at a tree that reads `todo`. Anyone checking out the
  release reads it as unfinished — the outcome `0049` decision 5 and `0079` decision 4
  both exist to prevent, and the harm is permanent and public.
- A tag on the ticked commit is merely *late*. The harm is bounded, temporary, and
  discharges itself on the next ordinary push.
- **RC-2 is not the obstacle and must not be cited as one.** `ci.yml` triggers on
  `push: branches:[main, dev]`; a tag push starts no run. The obstacle is reachability of
  the verdict commit, which is RC-4's business, not RC-2's.
- This is what the operator chose at `P11-A` when the fork was live and unrecorded. It is
  written down now so the next release cut inherits an answer instead of the question.

**The tempting wrong repair, named so it is refused on sight:** re-pointing a release tag
at the pushed commit "so it is on the remote sooner." That reintroduces the `todo` tree
both records forbid. `PROGRESS.md` already carries this warning for `v1.0.0`; it applies
verbatim to `v2.0.0`.

## Decision 6 — no build in this block; two artifacts go stale and both are labelled

Operator answer 3 was *"label them as owed."* Therefore:

- **`P13-M` builds nothing.** No `build_backend.py`, no `dotnet publish`, no ISCC, no
  `build_deployment_package.py`. Preflight still runs. This is `0079` decision 8 at the
  new number, and it is what makes the block cheap.
- **`dist/AutomationAI-v1.0-deployment/` goes stale the moment `P13-M` commits.** It was
  rebuilt from the `v1.0.0` tag by `P10-B` on 2026-08-25 and is *currently correct*; after
  this block its bundled installer declares `1.0.0` while the committed
  `docs/deployment/` sources say `2.0.0`. `dist/` is gitignored (`.gitignore:12`), so
  `git status --porcelain` will never show this and **a tracked note in `PROGRESS.md`'s
  standing obligations is the only reviewable record of it.** Same mechanism as `0079`
  decision 8; `git check-ignore -v` confirms the ignore rather than assuming it.
- **The `566`/`96` file counts stay, and are labelled.** `docs/deployment/03-TEST-PLAN.md`
  T1 asserts `app-v1.0.0` contains 566 files of which 96 are under `backend\`, and
  `05-UNINSTALL-AND-DATA.md:17` repeats 566. Those counts were measured at 1.0.0 by
  `P10-B`. The backend has since gained `backend/app/requirements/`,
  `backend/app/verification/`, `backend/app/repair/`, `backend/eval/` and the
  `network_exchange` scanner, so **the 2.0.0 counts will differ and this block cannot know
  by how much.** The folder name in those documents becomes `app-v2.0.0` — that follows
  from decision 1 and its mechanism is proven — and the counts are marked as measured at
  1.0.0, not yet re-measured at 2.0.0, with the re-measure registered as a standing
  obligation discharged by the next rebuild.
- **What may not happen is the third option**, restating `0079` decision 7's prohibition
  in the one place this block is most likely to break it: writing a new file count into
  `03-TEST-PLAN.md` because it seems about right. That is a fabricated pass under
  `CLAUDE.md`'s never-record-a-result-from-a-command-you-did-not-run rule, and it is
  worse than a labelled stale number because a labelled number tells the tester it is
  stale and an invented one does not.
- **Deleting the count was offered at the gate and declined.** It is a real check — it is
  how a tester notices a half-copied install — and removing a check to avoid re-measuring
  it is the weaken-a-gate shape.

## Decision 7 — `P13-H3` joins the row's `dep:`, and the counter-case is recorded

The row's `dep:` was `P13-B,P13-L`. It becomes **`P13-B,P13-L,P13-H3`**.

This was a real question, not a formality, and both readings are recorded so the next
release cut does not rediscover the argument:

- **The case for cutting without it:** `0081` decision 3 enumerates 2.0.0's contents and
  `P13-H3` is not on that list — it was created two days ago by `0103` decision 4 out of a
  gate answer that reassigned rather than accepted. All three of `0081` decision 5's
  accept-when criteria are discharged by `P13-L`: the loop ran end to end on the installed
  product, 20 evidence spans re-read from produced bytes with 0 mismatches, and the
  loop-on/loop-off measurement ran on both arms. `0103` decision 4 states plainly that
  `P13-L` was **deliberately not** re-pointed at `P13-H3`, because the drill does not need
  the tool to tell a deleted trace from one that was never written.
- **The case for waiting, which is the answer:** `0081` decision 3's list includes *"page
  work in the served page"* without enumerating the rows under it, so `P13-H3` falls
  inside 2.0.0's scope on a fair reading; the board has no priority field and lists NEXT
  in file order, where `P13-H3` (line 367) precedes this row (line 373); its brief already
  exists at `fffa4cb` with record `0104`; and it is small — a route edit, two `ERROR_HELP`
  sentences, a marker write and a test rewrite. Cutting a release with a row of its own
  phase open, when that row is next and ready, buys nothing and leaves the changelog owing
  an explanation.

**Adding the dependency is the mechanism that holds it.** Placement alone would not,
which is `0094` decision 9's finding at `P13-P` and `0101` decision 6's at `P13-H2` —
twice now, a Phase 13 row needed a `dep:` rather than a position, for exactly this reason.
A third instance is a pattern and this record says so.

## Decision 8 — the `CHANGELOG.md` entry: a pure insertion that declares against `0081` decision 5

`## [2.0.0]` is inserted **above** `## [1.0.0]` and below `## [Unreleased]`, which is
currently empty. Nothing at or below `## [1.0.0]` is edited — `0049` decision 3 made that
entry a pure insertion for this reason and `run-block` §4 makes changelog history a frozen
surface.

The entry must carry, and the brief's exit criteria pin each:

1. **The declaration against `0081` decision 5's three accept-when criteria**, each with
   `P13-L`'s measured numbers rather than an assertion that it passed. `0077`'s `[1.0.0]`
   entry is the model: it declared against a six-criterion set and named what was descoped.
2. **The loop-on/loop-off result, with its bound on the face of it.** Fixture arm: five of
   twelve rows failing with the loop off, four of those five repaired at cap 3 — failures
   5 → 1, passes 19 → 23 over 32 requirements, 32 model calls against 12. Golden-task arm:
   one of nine rows failing, repaired — failures 2 → 0, passes 24 → 27 over the 37
   requirements of the seven rows that ran, 10 calls against 8, with `vfd-current-trend`
   and `ramp-hold-resume` terminated `aborted` at iteration 0 for zero calls and **not**
   scored as failures. **The golden-task arm had exactly one repair opportunity, so it is
   a demonstration and not a rate**, and the entry says so — `0092` decision 5's sentence
   is owed and paid, not quietly dropped because the direction came out favourable.
3. **What 2.0.0 is not.** `API_VERSION` stays `1.0.0` (decision 2); no installer is
   published — `P5-B` stays `cut`, `0056` governs, and minting a tag is not publication;
   the `v2.0.0` tag is **local** until pushes resume (decision 4); `criterion 3` is still
   owed to 5.0.0 per `0081` decision 2; and the SMV spike shipped nothing by design.
4. **The three findings `P13-L` surfaced that nobody went looking for**, because a
   changelog that reports only what was aimed at is a worse record than the evidence it
   summarises: the verifier's *failure* verdicts reproduced 12/12 across two independent
   live calls per fixture while 2 of 10 *unknowns* moved; ingesting one project twice
   under different roots makes every block name in it ambiguous and nothing can be
   applied; and `DEF-59`'s long-path degrade is **still unexercised on real input** — the
   11-level public corpus ingests with zero warnings because its longest absolute path is
   200 characters against `MAX_PATH`'s 260, so the `P13-P` fact is answered in the
   negative and stays owed.
5. **The defect-register census**, by the counting method `0077` decision 4 used, scoped
   to `MILESTONE_2_MASTER_OUTLINE.md` §1.3's line range.

**The census is read, not regexed, and this record says why.** A mechanical pass over
§1.3 taken this session found 47 line-start entries (`DEF-12`…`DEF-59`, including
`DEF-17b`), 8 with no `Status:` field at all, and — reading only the value that follows
`Status:` — **zero** entries open. That last number is wrong. `DEF-20`'s field reads
*"Status: **remediated in W5-D by conduct**; the register entry stays open until one
subsequent wave closes with no unobserved push"* — the value says remediated and the
clause immediately after it says open. The register mixes two conventions and the
disposition can live in the prose after the field. **A regex census undercounts open
defects in the flattering direction**, which is the shape this repository's evidence rules
exist to catch. The executing block reads the entries.

## Decision 9 — one row, one brief, `attended`, no new row

`P13-M` stays a single row. The version numbers, the documents that quote them, the
changelog entry and the tag that anchors them are one change: shipping any one without the
others leaves the repository in a state no document describes. `0079` decision 9's
reasoning, unchanged.

`docs/plans/v2/P13-M.md` is authored by this session per `0080` decision 2's format, the
row's `spec:` field is repointed at it, and the block **executes in a fresh context**
(`0085` decision 2). `autonomy: attended` — no brief grants more unless it says so, and
this one does not.

No new row is created. The obligations this block registers — the tag push, the package
rebuild, the file-count re-measure — are standing obligations, not rows, because each is
discharged by an event (the operator resuming pushes; the next rebuild) rather than by
scheduled work.

## Consequences

- **`main` has been v2 since `v1.0.0` was minted; this block is what makes the repository
  say so.** No branch is created. `0079` decision 5 stands verbatim: a `release/v1.0`
  branch is cut from the tag only when v1.0 actually needs a change, and `dist/`,
  `installer/Output/` and `.venv/` are gitignored, so they do not change when you switch
  branches — any switch must be followed by a rebuild before anything is tested.
- **Three standing obligations open at this block's close**, all three discharged by
  events outside it: push the `v2.0.0` tag; rebuild the deployment package; re-measure the
  install file counts. The second and third discharge together.
- **`0079` decision 7 is discharged** by `P10-B`'s execution and is not re-inherited.
- **The four-declarations-agree state that `P11-A` created ends here**, and
  `ROADMAP.md:45-52` — the paragraph written to guard it — must be rewritten in the same
  block that makes it false. That is decision 3's list and it is not optional.
- **`DEF-20` stays open and unowned.** It closes on a wave that ends with no unobserved
  push, and under `0095` there are no pushes to observe, so it cannot close here.
- **`P13-H3` becomes the last row of Phase 13 that runs before the cut.** If it registers
  a defect the operator chooses to fix first — the `P9-H` shape, which fired twice in the
  v1.0 endgame — the cut waits again, and that is the system working rather than a
  slippage to be managed around.

## Not decided here

- **When cloud pushes resume.** Operator-only, unchanged by `0019`, `0095` and this
  record. Nothing in `P13-M` may resume them, and the tag obligation is written so it
  waits rather than tempting a session to.
- **When the deployment package is rebuilt.** On demand, by operator request. The
  obligation is registered, not scheduled — `0079` decision 8's disposition, repeated.
- **Anything about 3.0.0.** `0081` decision 1 names it *"Prove it"* and its gate record is
  owed, informed by `P13-K`'s SMV spike. This record adds nothing to it and opens no phase.
- **Installer publication.** `P5-B` stays `cut` and `0056` decision 2 stands verbatim.
  Minting a tag is not publication, and this record adds no tag trigger to `ci.yml` — the
  specific mechanism `0056` cut and `0078` declined to reintroduce.
- **Whether `## [Unreleased]` is retained after the insertion.** It is a Keep-a-Changelog
  convention and it is empty; leaving it or dropping it changes nothing frozen, so it is
  an in-flight §6.4 choice for the executing block provided it names what pins it.
