# START HERE

For the human. `CLAUDE.md` is for the model. Read this one; it takes six minutes.

---

## 1. What this is

An offline-first tool for industrial automation engineers. It reads TwinCAT Structured
Text, builds a graph of the code, and uses an LLM to write changes back into the
original `.TcPOU` files without damaging them. A Python backend does the work, and it
listens on `127.0.0.1` and nothing else.

**One correction to what this line used to say.** It read "nothing leaves the machine
unless you configure it to." That is wrong, and decision `0044` decision 6 is the record
of it: pressing **Generate** sends your selected code to a language model, and the
*shipped default* is a real call — it delegates to the Claude Code CLI already installed
here, with no `AUTOMATIONAI_LLM_*` variable set. Everything else — ingest, the graph,
browsing, the diff, the apply — is local. *(Corrected 2026-08-17, block `P4-C2`.)*

---

## 2. Where we are today

<!-- STATUS: derived, never transcribed. The hand-written snapshot that lived here went
stale within days of being written (decision 0036 decision 5 records its removal).
Nothing written in this file is more current than what the commands below derive. -->

- Live state (branch, tree, unpushed count, ledger):
  `powershell.exe -ExecutionPolicy Bypass -File .\scripts\board.ps1 -State`
- Board integrity: the same script with `-Check`.
- What is next: the first unticked row in `PROGRESS.md` whose `dep:` ids are all
  `done` or `cut`.

---

## 3. Do this today

```
1. Open Claude Code in C:\Users\maddv\Projects\R2-AI.
2. Open PROGRESS.md. Find the first row that is not [x] and whose deps are done.
3. Tell Claude: "Run <BLOCK-ID>."  It restates the goal and stops for your yes.
   (That loads the run-block skill. There is no mode to switch any more.)
4. Say "go". Do nothing until it finishes or asks you something.
5. If it says "HALT: undetermined" — go to section 4, row P3. Do NOT tell it to guess.
6. When the block finishes, read its closure report: working tree, unpushed count,
   what did not close, and deviations.
7. Close the session. One block, one session. Never leave step 4 half-finished.
```

**Pushes and CI are back.** Decision `0050` (2026-08-17) ended `0019`'s local-only
mode: the storage that filled the quota measures zero and you directed the resume. A
block now closes the original way — preflight, ledger entry, one push, one watched CI
run, verdict recorded — and a session ends about `ahead 1` by design (the CI verdict
commit stays local; the next session pushes it first). Sections 4's P1/P5 rows and
RC-1…RC-4 are live again, exactly as this paragraph promised they would be.
*(Reinstated 2026-08-17, block `P5-A`, decision `0050`.)*

**One block, one session.** A long session carries all its old text in every message.
That costs money and lowers quality.

---

## 4. When it breaks

| # | What you see | What you do |
|---|---|---|
| **P1** | CI is red | Classify **before** you re-run: `dotnet format` + "Unable to locate dotnet CLI" is the known DEF-19 flake — re-run **once**; still red, it is real. **Never delete the ledger entry** — it stays open until a green run closes it. *(Reinstated 2026-08-17, `P5-A`, decision `0050`.)* |
| **P2** | `preflight.ps1` fails | Read the `Gate Failed:` line. **If there is no such line and it still failed, it was Gate 0** — `dotnet` is not on the PATH. Gate 0 dies silently. Two fix attempts, then stop. Never comment out a gate |
| **P3** | "HALT: the decision record does not determine X" | Ask one question: **is X reversible, and does it add no public contract?** Yes → tell it to decide in flight, name the test that pins it, and record it. It touches a frozen envelope or the store's write surface → stop, amend the decision record in its own session, then continue |
| **P4** | It repeats itself or forgets | Do not fight it. Close the block, start a new session. If this happens twice in one block, **the block is too big** — split it in `PROGRESS.md` |
| **P5** | It pushed but recorded no CI result | Run `gh run list --limit 5 --json databaseId,headSha,conclusion`, match `headSha` to `git rev-parse HEAD`, and record it as **CLEARED (retroactive)** — disclose it, never hide it. *(Reinstated 2026-08-17, `P5-A`, decision `0050`.)* |
| **P6** | Strange files in `git status` | `*.db`, `-wal`, `-shm` mean a test wrote outside its temp folder. That is a **test defect** — fix the fixture. Unknown source files mean it went out of scope → `git checkout --` them |
| **P7** | It proposes work the brief did not name | Say: **"Out of scope. Add it to PROGRESS.md as a candidate row and continue."** There is no automatic check for this. **It is your job**, and scope creep is the biggest schedule risk you have |
| **P8** | Two things editing `builder.py`, `store.py` or `ingest.py` | Stop the second one. Lane L1 is **strictly serial**. One writer, ever |

---

## 5. Words you need

**Block** — one unit of work with a defined finish test. Like a commissioning step. Example: `P1-C`.
**Phase** — a group of blocks. The next phase does not start until this one's exit proof holds.
**Lane** — work that touches files no other lane touches, so it can run at the same time. `L1` ingest (serial), `L2` the page, `L3` the LLM layer, `L4` infrastructure.
**DEF-nn** — a registered defect. Registered means it must be closed, not forgotten.
**RC-1…RC-4** — four record rules, **all four live**. Cite a commit SHA, not a document path. Watch every push's CI exactly once. Open the ledger entry **before** you push. Put the CI result in a second local commit, so you do not push in a loop. They were suspended (never repealed) while `0019` had pushing off, and returned intact when `0050` turned it back on. *(Reinstated 2026-08-17, `P5-A`; the terms never changed.)*
**The ledger** — `docs/verification/PENDING_CI_RECORDS.md`. A list of pushes whose CI result is not yet recorded. OPEN means you owe something. Live again since `0050`: an entry opens before every push. The long-parked `W5-D2 push 1` entry (decision `0036`) clears when a green post-resume run supersedes it — `0050` decision 6 names the condition.
**Evidence file** — `docs/verification/evidence/*.txt`. A machine-written transcript proving a gate really ran. The same role as a signed loop-check sheet. **Typing one by hand is the worst thing you can do here.**
**Decision record / ADR** — `docs/decisions/0001`…`0049`. A frozen answer, so nobody argues it twice. Path is `docs/decisions/`, **not** `docs/adr/`. Where two disagree, the **later** one governs.
**Preflight** — `scripts/preflight.ps1`. Nine local gates that must pass before a push. Your loop check before energizing.
**CI** — the same gates on GitHub's clean Windows **and** Linux machines. The Linux one is the only thing that catches Windows-only path bugs. **Back on since `0050`** (2026-08-17) after `0019`'s storage pause — every push runs it again, and the Linux leg resumes catching what preflight cannot.
**Frozen contract** — an interface other code already builds against. *Adding* a field is allowed; *changing* one needs a plan that names it. Like a terminal-strip numbering scheme already on the drawings.
**Hook** — a script Claude Code runs automatically at a set moment, which can **block** an action. An automated interlock, replacing a rule the model had to remember.
**Subagent** — a separate Claude with its own fresh context. It does one job and returns a summary. It keeps the main conversation short and cheap. **Reads can be split across many; writes to the ingest lane cannot.**
**Skill** — a written procedure Claude loads on demand, like a work instruction pulled off the shelf for one task. `run-block` is ours and lives in the repo, so it shows up in a diff. Others (`make-plan`, `do`, `pathfinder`) come from outside and are used **only under the limits decision `0020` sets on each** — the one that matters: `do` is never allowed to commit, push, or tick the board. A skill is **not** a subagent; a skill is instructions, a subagent is a worker.
**POU** — Program Organization Unit. One program block in TwinCAT. It lives in a `.TcPOU` XML file.

---

## 6. Which file is the authority

| Question | File |
|---|---|
| What do I do next? | **`PROGRESS.md`** — the only task-state file |
| What comes after v1.0? | `ROADMAP.md` — indexes the six lists that hold the backlog; never restates them (record `0077`) |
| Why are we doing it this way? | `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` |
| What was decided, and why? | `docs/decisions/` |
| How does Claude actually run a block? | `.claude/skills/run-block/SKILL.md`. The old Cline Plan/Act/Architect setup is retired — decision `0020` |
| What is broken and who owns it? | `MILESTONE_2_MASTER_OUTLINE.md` §1.3 |
| Which pushes owe a CI result? | `docs/verification/PENDING_CI_RECORDS.md` |
| What does the finished product do? | `BLUEPRINT_V2_5.md` — **read-only**. It supersedes `BLUEPRINT_V2_4.md`, which stays at the root as the unmodified original. V2.5 already folds in `0017` and `0018` rather than being overridden by them; any **later** record still governs where they disagree |
| Can it run while I sleep? | `docs/plans/v1-slice/AUTONOMY_AND_PHONE.md` — short answer, mostly no |

**Do not read `BLUEPRINT_V2_5.md`, `BLUEPRINT_V2_4.md` or `MILESTONE_2_MASTER_OUTLINE.md`
at the start of a session.** They are correct and they are large. `PROGRESS.md` plus the
block's brief is the whole input.

---

## 7. Three rules I never break

1. **Never end a session between a push and its CI result.** That is how DEF-20 and
   DEF-21 happened. The general form stays with it: a block ends with its evidence file
   written from real command output, or it does not end. *(The push clause returned
   word-for-word 2026-08-17, `P5-A`, decision `0050` — exactly as the `P4-C2`
   re-expression predicted it would.)*
2. **Never hand-type an evidence file.** A fabricated one looks exactly like a real one
   and nothing can detect it later.
3. **Never let the model invent an answer that a decision record should have given.**
   When it halts, that is the system working correctly.
