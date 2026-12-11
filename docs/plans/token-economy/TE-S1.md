# TE-S1 — `skillOverrides`: the invocability test first, a list frozen against a corpus that counts both invocation routes, and a measurement designed around a noise floor 15x the signal

```yaml
block: TE-S1
lane: L4                  # .claude/settings.json plus one forward-append into docs/plans/v2/P16R-L.md. No product file, no control script, no CLAUDE.md. Lane L1 is not entered and frontend/** is untouched (0166 D13)
dep: [TE-S0]
autonomy: attended
model: opus-5             # 0080 D5's default, set by 0166 D13. Check the session model FIRST. A halt after two exhausted fix attempts carries "recommend elevation to Fable 5" (0134 D5 point 4). HELPERS: the question is the operator's at the gate and is never assumed; run-block SKILL.md 4's note applies -- documentation discovery is read-only and may fan out only on an answer, writes never. The put-and-declined run's ordinal is DERIVED from the latest record's Helper line before it is written (71 at 0166)
records: ["0166 C10", "0166 D2", "0166 D9", "0166 D10", "0166 D12", "0166 D13", "0166 D14", "0166 SO-1", "0166 SO-3", "0161 D14", "0161 D18", "0085 D2", "0085 D3", "0080 D1", "0080 D2", "0080 D5", "0060", "0020 D6", "0020 D7"]
read_set:
  docs/decisions/0166-the-token-economy-gate-nine-answers-ten-stages-ordered-by-risk-and-burn-in-spent-only-where-quality-can-degrade.md: [34, 56, 226, 271, 284, 331, 414, 431]   # C10's row in the context table; D9 the conditional scope; D10 claude-api and P16R-L; D12 why this brief is authored one stage ahead; D14 what the gate did NOT decide; SO-1 and SO-3
  docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md: [187, 235, 258]   # 5 the sequence table's S1 row, 5.1 the three gate outcomes, 5.2 the two honesty rules, 6 the rollback table's S1 row
  docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md: [433, 502, 605, 620, 659, 685]   # 6.1 the skill-use line and the claude-api carry, 6.2 the mechanism, 6.3 the spawned-session test, 8 Q5 and its three options, 11 the measurement appendix's M1 paragraph
  docs/plans/token-economy/audit/reports/preamble-probes.txt: all    # 11 lines. Probes A, B, C and the two derived rates. THE authority for 33.5 tok/skill
  .claude/settings.json: all                                        # the write target. Read it whole: the $comment array is 40 lines of DEF-24 history and the two hook blocks are what a bad edit takes down
  scripts/tools/verify-functions.ps1: [1, 48, 438, 470]             # the header's design constraint and the hooks step. READ-ONLY and forbidden below
  docs/plans/v2/P16R-L.md: [1, 50, 134, 140]                        # front-matter (write_set and forbidden, to be amended by SO-1) and the existing "Carried in from P16-M" section, which is the shape the append copies
  PROGRESS.md: [507, 521]                                           # the Phase TE header paragraph and the ten rows; TE-S1's own row is the scope this brief transcribes
write_set:
  - .claude/settings.json                   # the whole stage: the skillOverrides object plus the $comment lines. F2 -- the key does not exist yet, so this is an ADD
  - docs/plans/v2/P16R-L.md                 # SO-1's forward-append, legal because the target exists (0085 D3's condition, checked at authoring). PROGRESS.md needs no entry -- STANDING_ALLOWLIST covers it (F10)
forbidden:
  - CLAUDE.md                        # the row is settings-only; the claude-api rationale goes in settings.json's own $comment instead (see "The one thing this brief decides"). TE-S7 and TE-S8 cut this file
  - .claude/skills/run-block/SKILL.md
  - .claude/hooks/
  - scripts/                         # every control this row measures, the parity suite included; it may not also change one
  - docs/decisions/                  # 0166 covers this row; it takes no record (0166 D13)
  - docs/plans/token-economy/TOKEN_ECONOMY_PLAN.md    # both planning documents stay as authored (0166 consequence 6)
  - docs/plans/token-economy/DEPLOYMENT_AND_VERIFICATION.md
  - docs/plans/token-economy/TE-S0.md
  - MILESTONE_2_MASTER_OUTLINE.md
  - backend/
  - frontend/
  - contracts/
  - .github/
facts:
  - id: F1
    claim: "no OPEN ledger entry exists at the base, so board.ps1 -Check's block-scoped OPEN rule cannot fire against this row; the ledger's last entry is TE-S0 push 1, CLEARED. The tree is ahead 1 on RC-4's verdict commit e8fe0b8, which is the designed terminal state and which THIS session's close pushes first"
    at: e8fe0b8
    rederive: 'grep -n -e "^### OPEN" docs/verification/PENDING_CI_RECORDS.md; echo exit=$?; git status -sb'
  - id: F2
    claim: "NO settings file anywhere holds a skillOverrides key today -- not the project file, not user scope. This stage ADDS a key and never edits one, so the rollback really is the one-line deletion 0166 and DEPLOYMENT_AND_VERIFICATION.md 6 both promise. Zero matches with exit 1 is the passing shape"
    at: e8fe0b8
    rederive: 'grep -n -e skillOverrides .claude/settings.json ~/.claude/settings.json; echo exit=$?'
  - id: F3
    claim: "NO gate script reads .claude/settings.json -- not preflight, not board.ps1, not close-block.ps1, not stop-check.ps1, not brief_check.py. The file's only consumer is the harness itself, which is why a bad edit here is silent (DEF-24) and why the proof has to be a spawned session rather than a gate"
    at: e8fe0b8
    rederive: 'grep -rn -e "settings.json" scripts/preflight.ps1 scripts/board.ps1 scripts/close-block.ps1 scripts/stop-check.ps1 scripts/tools/brief_check.py; echo exit=$?'
  - id: F4
    claim: "the parity suite's hooks step spawns ONE fresh session and asserts that BOTH repo hook logs gained lines. So parity-suite-clean after this stage's settings edit IS the DEF-24 check, and this row needs no hook proof of its own beyond reading that step's three lines"
    at: e8fe0b8
    rederive: 'grep -n -e "STEP hooks" -e "smoke-log-gained" -e "stop-check-log-gained" scripts/tools/verify-functions.ps1'
  - id: F5
    claim: "a Skill-TOOL census alone reports a FALSE ZERO. workflow-authoring has ZERO Skill-tool calls and dozens of slash-command records in the same corpus; the two routes must be unioned before any skill is called zero-use. The counts drift upward every session -- the load-bearing claim is the asymmetry (0 against a positive count), never either number"
    at: e8fe0b8
    rederive: 'grep -o -e "\"skill\":\"workflow-authoring\"" ~/.claude/projects/C--Users-maddv-Projects-R2-AI/*.jsonl | wc -l; grep -o -e "command-name>workflow-authoring<" ~/.claude/projects/C--Users-maddv-Projects-R2-AI/*.jsonl | wc -l'
  - id: F6
    claim: "the Skill-tool route's whole census is nine names: run-block 199, anthropic-skills:karpathy-guidelines 14, claude-mem:make-plan 9, claude-api 3, mattpocock-skills:grilling 2, artifact-design 2, security-review 1, mattpocock-skills:handoff 1, claude-mem:what-the 1. Derived twice by independent methods (a JSON walk and this grep) which agreed exactly. Counts drift upward; the SET is what the frozen list is built on"
    at: e8fe0b8
    rederive: 'grep -oh -e "\"skill\":\"[^\"]*\"" ~/.claude/projects/C--Users-maddv-Projects-R2-AI/*.jsonl | sort | uniq -c | sort -rn'
  - id: F7
    claim: "the 1,341 tok / 33.5 tok-per-skill figure comes from probe C, whose 40-name list is reproduced in this brief because it survived ONLY in the gate session's scratchpad. That list is NOT this row's hide list: it hides claude-mem:what-the, which has 6 uses and is KEPT here, and it hides 5 BUILT-IN skills, which is what reconciles TOKEN_ECONOMY_PLAN.md 8 Q5(a)'s 'plugin skills' wording with 0166 D9/D10 -- the measured figure was never plugin-only"
    at: e8fe0b8
    rederive: 'grep -n -e "skillOverrides turning 40 skills off" -e "tok/skill/call" -e "33 tok/skill" docs/plans/token-economy/audit/reports/preamble-probes.txt'
  - id: F8
    claim: "the naive pre-merge proof is NOT MEASURABLE. call-1 context across the last 20 sessions spans 27,214 tokens (min 66,758, max 93,972) -- roughly 15x the ~1.8k signal this stage moves. Four identically-prompted SPAWNED sessions in one batch span 378 tokens. The measurement arm is therefore spawned sessions, one batch, arms alternated, and the within-arm spread is re-measured in that batch rather than taken from this brief"
    at: e8fe0b8
    rederive: 'python -c ''import json,os,glob;D=os.path.expanduser("~/.claude/projects/C--Users-maddv-Projects-R2-AI");g=lambda m:((m.get("usage") or {}).get("input_tokens") or 0)+((m.get("usage") or {}).get("cache_creation_input_tokens") or 0)+((m.get("usage") or {}).get("cache_read_input_tokens") or 0);f=lambda p:[g(m) for m in (json.loads(L).get("message") or {} for L in open(p,encoding="utf-8",errors="replace") if L.startswith("{")) if m.get("role")=="assistant"];V=[([x for x in f(p) if x][:1],sum(1 for _ in open(p,encoding="utf-8",errors="replace"))) for p in sorted(glob.glob(D+"/*.jsonl"),key=os.path.getmtime)];W=[v[0][0] for v in V if v[0]][-20:];S=[v[0][0] for v in V if v[0] and v[1]<=30][-4:];print("last20 spread",max(W)-min(W),"| last4 spawned",S,"spread",max(S)-min(S))'''
  - id: F9
    claim: "--settings <file-or-json> MERGES with project settings rather than replacing them: a spawn carrying a skillOverrides object on the command line still fired both repo hooks, each log gaining exactly one line. So the whole pre-merge proof can be taken BEFORE the tracked file is touched, and the measurement arm is a faithful real-repo session plus one key. Measured at authoring; RE-PROVE IT, because the proof is one spawn"
    at: e8fe0b8
    rederive: 'claude --help 2>&1 | grep -n -e "--settings" -e "--allowedTools" -e "strict-mcp-config"'
  - id: F10
    claim: "brief_check.py's STANDING_ALLOWLIST already covers PROGRESS.md, PENDING_CI_RECORDS.md and docs/verification/evidence/*, so the three PROGRESS.md appends X8 and X9 require no write_set entry; and forbidden is tested BEFORE write_set (brief_check.py:573-584), so no path may appear in both lists"
    at: e8fe0b8
    rederive: 'sed -n "51,56p" scripts/tools/brief_check.py'
exit:
  - id: X1
    claim: "0166 D9's TEST IS RUN FIRST, before any edit to any tracked file, and BOTH invocation routes are tested separately because this harness already separates them: the model's Skill tool, and the operator's slash command. Each arm names the exact command line, the transcript it produced, and whether the skill loaded. The branch taken is stated in one sentence"
    proof: "per-arm command line and outcome, with the spawned transcripts' session ids; plus the re-proof of F9 (both hook logs gained a line under --settings) recorded BEFORE any arm is believed"
  - id: X2
    claim: "EVERY ONE of the 53 frozen names RESOLVED. A skillOverrides key matching no skill is a silent no-op, so the listing is compared against a CONTROL SPAWN in the same batch with no override -- never against this brief's 8, because a spawned non-interactive session need not expose the same built-ins an interactive desktop session does, and that difference would otherwise read as a failed override. The difference between control and override listings must be exactly the 53, minus any name the control itself did not list; every such name is REPORTED and dropped from the shipped key, never left in to look complete"
    proof: "both listings verbatim, the set difference in both directions, the drop list (empty or not), and the control's own count. Asked twice per arm; a model reporting its own listing is a model-behaviour read and the limitation is labelled"
  - id: X3
    claim: "the context drop is measured in ONE BATCH of alternating spawns, k>=4 per arm, identical prompt, stdin redirected. EVERY value is printed -- not a mean alone -- and the within-arm spread is computed from this batch. The claim is the difference of arm means against that spread, and the predicted 53 x 33.5 ~= 1,776 tok is named as an average-based estimate, never as the acceptance bar"
    proof: "the full table of call-1 context values in run order, both arm means, the within-arm spread, and the difference; plus the statement that 1,776 is an extrapolation from probe C's average and that the measurement is the authority"
  - id: X4
    claim: "under the claude-api-only branch the drop may be BELOW the noise floor and the proof does NOT rest on it. claude-api's description is ~1,100-1,300 chars ~= 425-500 tok at this repo's 0.387 tok/char -- an ESTIMATE read off the listing text, not a measurement -- against a 378-tok measured spread, so signal and noise are the same order. If that branch is taken, k>=6 per arm and X2's listing check -- not X3's delta -- is the decisive proof, and the evidence says so"
    proof: "the branch taken, the k used, and an explicit sentence naming which of X2 and X3 carried the proof"
  - id: X5
    claim: "the tracked edit is ADDITIVE and nothing else in .claude/settings.json moved: the skillOverrides object with exactly the shipped names, plus the $comment lines recording why claude-api is off and where the list came from. Both hook blocks are byte-identical to the base, and the file is valid JSON and pure ASCII"
    proof: "git diff of .claude/settings.json; a JSON parse of the result; a non-ASCII byte census; and the two hook blocks diffed against git show <base>:.claude/settings.json"
  - id: X6
    claim: "the parity suite is run BEFORE and AFTER the edit and diffs to nothing outside the fields excluded by design. The AFTER run's hooks step shows both logs gained lines -- that is this row's DEF-24 check (F4), and a settings edit is exactly the shape DEF-24 came in"
    proof: "both reports' SHA-256, the diff command and its exit code, and the after run's three hooks-step lines quoted"
  - id: X7
    claim: "SO-1 is discharged: docs/plans/v2/P16R-L.md gains a 'Carried in from TE-S1' section stating the branch taken, that claude-api is off, the re-enable-at-start / disable-before-preflight mechanism, and that the expected staged set contains NO .claude/settings.json -- so brief_check's refusal IS the detector if the restore is missed. P16R-L's forbidden list does not name .claude/ (checked, not assumed), so no forbidden entry has to be removed"
    proof: "the appended section quoted, plus the grep of P16R-L's forbidden list showing .claude is absent"
  - id: X8
    claim: "the two facts this row creates for rows whose briefs DO NOT EXIST are written where they can be found, because 0085 D3 forbids a forward-append to a missing file and this row takes no record: (a) TE-S7 and TE-S8 must NAME mattpocock-skills:writing-for-agents explicitly, since TOKEN_ECONOMY_PLAN.md 6.2 hands them that tool and this row removes it from the listing; (b) S1's 2-block burn-in gate (0166 D2, DEPLOYMENT_AND_VERIFICATION.md 5.1) has NO OWNER in any record -- TE-S2's session runs it before shipping"
    proof: "both PROGRESS.md appends quoted, with the section each landed in named and board.ps1 -Check passing after"
  - id: X9
    claim: "the staged set is asserted by DERIVATION, not from memory, and contains nothing beyond .claude/settings.json, docs/plans/v2/P16R-L.md, PROGRESS.md and the evidence file"
    proof: "git status --porcelain and git diff --cached --name-only verbatim, plus brief_check.py staged-check, with the forbidden-beats-write_set ordering named"
  - id: X10
    claim: "0166 SO-1's closing sentence and the TE-S1 row text DISAGREE about whether the claude-api half survives the hide-nothing branch, and the evidence says so rather than resolving it silently. This brief proceeds on D10 plus the minted row text -- the append is owed in BOTH branches -- and flags the sentence as needing an operator ruling before execution"
    proof: "both texts quoted side by side, the reading taken, and the sentence recorded as surfaced to the operator at authoring"
evidence: v2-te-s1-skilloverrides.txt
```

## What this row is for

Stage 1 of `0166`'s ten, and the safest change in the plan: one settings key, worth
**~40 M per 28 days = 2.5% of the plan** (`0166` C10), rolled back by deleting a line.
Its whole difficulty is that **its scope is not known until it runs a test nobody has
ever run** (`0166` D9), and that **its obvious pre-merge proof cannot be measured** (F8).

## The frozen list — 53 names

`0166` D9 requires the list to be **derived from the audit corpus and frozen here, never
chosen in flight**. It is derived as: *(every skill in the session's available-skills
listing — 61)* minus *(every **available** skill invoked at least once by **either**
route — 9)*, plus `claude-api` back, by `0166` D10. 61 - 9 + 1 = **53**.

**Two different nines, and they are not the same set.** F6's nine is the **Skill-tool
route's** census, which contains `mattpocock-skills:handoff` and omits
`workflow-authoring`. The nine subtracted here is the **union** of both routes restricted
to skills that are still **available**, which contains `workflow-authoring` and omits
`handoff`. Read either for the other and the list is wrong by two names.

**It differs from probe C's 40 by exactly one removal and 14 additions** — verified as a
set difference, not by eye: `claude-mem:what-the` comes out (6 uses), and
`consolidate-memory`, `writing-for-agents`, `do`, `mem-search`, `smart-explore`,
`artifact-capabilities`, `artifact-diagramming`, `code-review`, `simplify`,
`fewer-permission-prompts`, `loop`, `schedule`, `run` and `update-config` go in. 39 + 14
= 53.

**52 of them are conditional on D9's test. `claude-api` is not** — the row text's
*"ships its `claude-api` half alone"* makes that half unconditional.

```json
"skillOverrides": {
  "anthropic-skills:consolidate-memory": "off",
  "anthropic-skills:context-optimization": "off",
  "anthropic-skills:docx": "off",
  "anthropic-skills:explain-usage": "off",
  "anthropic-skills:import-memory": "off",
  "anthropic-skills:learn": "off",
  "anthropic-skills:pdf": "off",
  "anthropic-skills:pptx": "off",
  "anthropic-skills:schedule": "off",
  "anthropic-skills:setup-claude": "off",
  "anthropic-skills:skill-creator": "off",
  "anthropic-skills:xlsx": "off",
  "mattpocock-skills:code-review": "off",
  "mattpocock-skills:codebase-design": "off",
  "mattpocock-skills:diagnosing-bugs": "off",
  "mattpocock-skills:domain-modeling": "off",
  "mattpocock-skills:prototype": "off",
  "mattpocock-skills:research": "off",
  "mattpocock-skills:resolving-merge-conflicts": "off",
  "mattpocock-skills:tdd": "off",
  "mattpocock-skills:wizard": "off",
  "mattpocock-skills:writing-for-agents": "off",
  "claude-mem:babysit": "off",
  "claude-mem:cloud-sync": "off",
  "claude-mem:design-is": "off",
  "claude-mem:do": "off",
  "claude-mem:how-it-works": "off",
  "claude-mem:knowledge-agent": "off",
  "claude-mem:learn-codebase": "off",
  "claude-mem:mem-search": "off",
  "claude-mem:mode-creator": "off",
  "claude-mem:oh-my-issues": "off",
  "claude-mem:pathfinder": "off",
  "claude-mem:smart-explore": "off",
  "claude-mem:standup": "off",
  "claude-mem:timeline-report": "off",
  "claude-mem:version-bump": "off",
  "claude-mem:weekly-digests": "off",
  "claude-mem:wowerpoint": "off",
  "artifact-capabilities": "off",
  "artifact-diagramming": "off",
  "claude-api": "off",
  "code-review": "off",
  "dataviz": "off",
  "design": "off",
  "fewer-permission-prompts": "off",
  "init": "off",
  "keybindings-help": "off",
  "loop": "off",
  "run": "off",
  "schedule": "off",
  "simplify": "off",
  "update-config": "off"
}
```

**The 8 kept, with their union counts:** `run-block` 199, `workflow-authoring` 64,
`anthropic-skills:karpathy-guidelines` 14, `claude-mem:make-plan` 9,
`claude-mem:what-the` 6, `artifact-design` 2, `mattpocock-skills:grilling` 2,
`security-review` 1. (`claude-api`'s 3 uses would have kept it; `0166` D10 overrides.)

**Four names were used but are NOT hideable** — `mattpocock-skills:handoff` (108),
`wait-what` (9), `setup-matt-pocock-skills` (1), `wayfinder` (1). All four carry
`disable-model-invocation: true` in their own `SKILL.md`, so they are already absent from
the model's listing, already cost nothing, and cannot be turned off again.

**That flag is also the prior art for D9's question, and it is why the test must cover
both routes separately.** `handoff` is invisible to the model's listing and was invoked
**107 times by slash command**. The harness therefore already has a hidden-but-invocable
state. It is **not** the same mechanism as `skillOverrides: off`, so it does not answer
D9 — but it is the reason to expect the answer, and the reason a single-route test would
be worthless.

### No carve-outs, and the three that were checked

Seven zero-use skills are named by a document this repository reads anyway:
`claude-mem:smart-explore` (`CLAUDE.md`, context economy), `claude-mem:do`,
`claude-mem:pathfinder`, `claude-mem:learn-codebase`, `code-review` (`run-block` §4),
and `mattpocock-skills:writing-for-agents` (`TOKEN_ECONOMY_PLAN.md` §6.2). **None is
carved out**, because under the branch where hiding happens at all, hiding is
functionally free: the skill is invocable by name (that branch's premise, proven by X1)
and the prose that names it is read at block start, so the prose does the triggering the
description used to do. Only `writing-for-agents` is named in a document a future
session may not read — hence X8(a), which is a note, not an exception.

## Method

**Order is load-bearing. Nothing is edited until step 4.**

1. **Re-derive every fact.** F2, F3, F5, F6, F8, F9 and F10 all have one-line commands.
   Halt on load-bearing drift: a name in the frozen list that has since been **used** is
   drift worth stating, and the honest response is to drop that one name and record it —
   never to re-derive the whole list in flight, which is the thing D9 forbids.
2. **Parity suite, run #1, before any edit.** To a file in the scratchpad; this is X6's
   "before". Detached, per `CLAUDE.md` — it runs preflight and a full .NET build.
3. **The probe batch, all via `--settings` (F9), nothing tracked touched.** Four arms:
   - **P1, the model route.** One skill hidden; the spawn is told to invoke it by name
     with the `Skill` tool. Needs `--allowedTools Skill` (F9 confirms the spelling; verify
     it against `claude --help` in-session, never from memory — `0161` D14).
   - **P2, the operator route.** The same skill as `/name`. **Use a namespaced skill, or
     `MSYS_NO_PATHCONV=1`, or a doubled slash** — see the traps below.
   - **P3, an unresolvable key.** A deliberate non-name, to learn whether a typo in a
     53-name list is detectable at all or silently ignored. This is what makes X2 a real
     check rather than a formality.
   - **P4, `name-only`.** Recorded as a **measurement only.** If `off` proves
     un-invocable while `name-only` does not, that is a third branch `0166` D9 does not
     authorise: it becomes a candidate bullet and this stage still hides nothing.
4. **The listing check (X2) and the context batch (X3/X4)**, then the branch decision,
   stated in one sentence before anything is written.
5. **The edit**, then **parity suite run #2** and the diff.
6. **SO-1's append (X7)**, the two PROGRESS.md notes (X8), the evidence, the close.

## The one thing this brief decides

`TOKEN_ECONOMY_PLAN.md` §6.2 has `CLAUDE.md` gain one sentence saying why `claude-api`
is off. The row text says **`.claude/settings.json` only**, and `CLAUDE.md` is both
forbidden here and the surface `TE-S7`/`TE-S8` cut. So the sentence goes into
**`.claude/settings.json`'s own `$comment` array**, which already carries 40 lines of
exactly this kind of provenance. In scope, same file, no duplication (`0020` D7). If a
pointer in `CLAUDE.md` is still wanted it belongs to `TE-S7`'s edit — X8's note is not
widened to carry it.

## Traps this row will meet

- **MSYS rewrites a colon-free slash argument and leaves a namespaced one alone.**
  Measured at authoring: `/claude-api` reaches a native `.exe` as
  `C:/Program Files/Git/claude-api`, while `/anthropic-skills:docx` arrives intact —
  the colon suppresses the conversion. So a slash-route probe run from Git-Bash silently
  tests the wrong string for **every built-in skill, `claude-api` included**, and the
  failure looks like "the skill did not load". `MSYS_NO_PATHCONV=1` fixes it and
  `//claude-api` fixes it; a doubled slash on an already-safe namespaced name is a no-op.
  Run the slash arm from PowerShell if in any doubt.
- **A census is corrupted by its own transcript.** The slash-route count rose 64 -> 65 -> 66
  during authoring, because the session's own records and the census's own printed output
  both land in the corpus the census reads. Run each census **before** echoing its result,
  exclude the executing session's transcript, and treat the drift as expected rather than
  as a finding. This is the same family as `grep` refusing to read the file it appends to.
- **Each spawn stalls 3 s waiting on stdin** and warns on stderr. Redirect stdin
  (`< /dev/null`); with 8–12 spawns that is a minute of nothing and a dirty stderr capture.
- **Python's stdout is cp1252 when redirected.** Any census script that prints a
  transcript excerpt dies on a BOM or an em-dash mid-run. `sys.stdout.reconfigure(...,
  errors="replace")` first — `quality_scan.py:856-861` exists for this reason.
- **`brief_check.py`'s E4 guard mangles a double-quoted `rederive` containing a
  backslash.** F8's command is wrapped in a **single-quoted** YAML scalar with doubled
  inner quotes for exactly that reason; do not "tidy" it into double quotes.
- **`pwsh` is not installed; PowerShell 5.1 has no `&&`, no ternary.** The parity suite
  is invoked with `powershell.exe`, detached, output redirected.

## Budget

**~190k estimated.** Under `0161` D18's 200k target. The largest items are the two parity
suite runs and the 8–12 spawned sessions, all of which return a handful of numbers rather
than a transcript — the cost is wall time, not context.

**Named split point, if it runs hot:** **P4 (`name-only`) is the only droppable item**,
and dropping it is recorded rather than silent. X3's batch may shrink to k=4 but never
below, and X2 may not be dropped at all — it is the only proof that a 53-name list is not
53 silent no-ops. Above the 300k ceiling, halt and split: `TE-S1b` takes the edit from
step 5 onward, with this brief's branch decision already recorded as its input.

## Halt conditions

- **D9's test is ambiguous** — the skill neither clearly loads nor clearly fails. Halt:
  the stage's scope is a function of that answer and a guess here picks the scope for
  nine later stages.
- **`--settings` stops merging** (F9 fails to re-prove). Halt and re-plan the measurement
  around temp-dir probes, as probes A–C were run; do not fall back to comparing
  interactive sessions, which F8 shows cannot see this signal.
- **The parity suite diffs after the edit**, in any field not excluded by design — and
  especially if either hook log failed to gain a line. Revert the key, re-run the suite to
  prove the revert restored the prior behaviour (`DEPLOYMENT_AND_VERIFICATION.md` §6), and
  record it. A reverted stage is the system working.
- **Two targeted fix attempts are spent.** Halt with *"recommend elevation to Fable 5"*.
