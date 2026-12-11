# V1 SLICE MASTER PLAN — R2-AI on Claude Code Desktop

**Status:** authored 2026-08-11 in a Plan session. **Durable** (§7.11 class: Durable —
amended, never overwritten). Supersedes nothing; **amends** `MILESTONE_2_MASTER_OUTLINE.md`
§4 and §4.1 for the duration of the v1.0 slice. The outline's §1.3 defect register,
§2 roster, §5 acceptance matrix and §7 governance (incl. RC-1…RC-4 and §7.11) remain
authoritative and are **not** superseded.

This document answers the eleven questions asked on 2026-08-11 and converts them into
an executable block schedule (§14). Individual block briefs are written to
`docs/plans/v1-slice/<block>.md` and copied into `HANDOFF_TO_ACT.md` one at a time,
per §7.11. *(Corrected 2026-08-12, block `P0-K`: `HANDOFF_TO_ACT.md` is deleted. A
session reads the brief in place at `docs/plans/v1-slice/<block>.md`; nothing is
copied anywhere.)*

---

## 0. Ground truth at plan time

Verified in this session by command, not by reading a prior handoff.

| Fact | Value |
|---|---|
| `git status -sb` | `## main...origin/main [ahead 1]` — commit `3d8a379` (W5-F Tasks 1–2) is **local and unpushed** |
| `git status --porcelain` | `?? CLAUDE.md`, `?? docs/agents/` (both authored 2026-08-11, untracked) |
| Ledger | one `### OPEN — W5-D2 push 1` (run `31188140303`, `failure`, DEF-19 signature), owned by W6-B |
| W5-F | **halted** — `0016` under-determines two `builder.py` call sites (alias enumeration; phase-2 warning sink) |
| `where pwsh` | **not found.** Only `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` (5.1) |
| `.gitignore` | contains **no** `*.db`, `*-wal`, `*-shm`, `.ruff_cache/`, `.claude/settings.local.json` entries |
| `testdata/` | 5 ST fixtures + 2 malformed files. **No TwinCAT project.** No HMI, SQL, C++ or two-project fixture |
| `backend/app/graph/` | real: `store.py` 1316, `schema.py` 364, `identity.py` 343 (unpushed), `models.py` 295. **stubs:** `builder.py` 18, `incremental.py` 18, `network_exchange.py` 17, `pagerank.py` 15 |
| `backend/app/routes/graph.py` | returns a hardcoded `{"nodes": [], "edges": []}` |
| `backend/app/llm/` | **does not exist.** `mock_llm.py` is 21 lines; `backend/prompts/` holds only a README |
| `frontend/` | real: `BackendSupervisor.cs` 1042, `ConnectionStatusViewModel.cs` 198. **Every View is 12–24 lines, every ViewModel 7–9, `IpcClient.cs` 55.** The UI does not exist |
| Backend suite | 356 tests, 0 skipped |
| `.claude/` | `settings.local.json` only. No `agents/`, `skills/`, `hooks/`, no committed `settings.json` |

**The real problem is not the remaining M2 blocks.** It is two greenfield stacks (the
LLM layer at 0 lines, the UI at ~120 lines of real code) plus a half-built graph
engine, against a 20-day clock.

---

## 1. Decisions this plan takes, and the ones it hands back

| # | Decision | Disposition |
|---|---|---|
| **D-A** | Target is a **working vertical slice**, not blueprint conformance | **Taken** (user, 2026-08-11) |
| **D-B** | **Bit9 / Strict Static descoped for v1.0**, with a documented v2 re-add path | **Taken** (user, 2026-08-11). Ratified as decision `0017` in block P0-D |
| **D-C** | Governance keeps its **substance**, automates its **ritual** | **Taken** (user, 2026-08-11) |
| **D-D** | **UI substrate for v1.0: an HTML page served by the existing FastAPI backend, not WPF** | **TAKEN** (user, 2026-08-11). Ratified as decision `0018` in block P0-E. See §5.3 |
| **D-E** | GitHub Issues is **not** adopted; `§14` remains the single work list | **Taken** (this plan). See §8 |
| **D-F** | The halt rule is **relaxed for reversible, contract-free choices** | **Taken** (this plan). See §6.4 |

D-D is the only one that changes the product rather than the process, which is why it
is the only one handed back.

---

## 2. The cut line — what v1.0 is

### 2.1 One journey, stated once

> Point AutomationAI at a TwinCAT project folder → **ingest** it through the real job
> executor → **browse** the resulting code graph and click a POU to land on its true
> line in the original `.TcPOU` XML → type a change request in English → the backend
> assembles a **budgeted context** from the graph, calls the configured LLM, and returns
> **generated Structured Text** → review it in a **diff** → **Apply**, and the W4
> serializer rewraps it into the `.TcPOU` with GUIDs preserved and a one-hunk diff.

Every feature in v1.0 is on that sentence. Nothing else is.

### 2.2 IN

- **§6 graph engine — ST leg only.** Parsers (done), unwrap + line map (done), builder,
  identity ladder, incremental re-index, store (done).
- **§5 core objects + frozen HTTP envelopes** for `/ingest`, `/graph/query`,
  `/graph/subgraph`, `/context/preview`, `/generate`.
- **§7 Context Budget Manager core** — explicit per-category budgets, cache-friendly
  stable-prefix ordering, greedy fill truncating only at AST/chunk boundaries,
  `/context/preview` with honest `included`/`excluded`.
- **§8 LLM Integration Layer core** — provider abstraction, one model profile,
  structured-output validation with bounded retry, token counting, an honest
  "endpoint unreachable" state.
- **§9.1 the Code Generation agent only.**
- **§10 apply gate** — sandbox → reviewed diff → explicit user confirm → lossless
  TwinCAT rewrap (the serializer is already green; the *bridge to it* is not — §5.2).
- **§4** workspace picker, browse tree, node inspector, diff view, model-profile settings.

### 2.3 OUT — with the section each is suspended from

| Suspended | Blueprint | Re-add |
|---|---|---|
| Bit9 / Strict Static / Authenticode / ProcMon gate | §2, §4.4, §9.2, §15 M1+M5 accept | v2 — §3 below, decision `0017` |
| Verification agent, Repair agent, iteration cap, traceability matrix | §9.1 | v1.1 |
| Formal verification, ST→SMV, NuSMV | §9.2 | v1.1 |
| SITL, ADS/OPC-UA, Production Safety Interlock, Telemetry Replay | §9.3 | v1.1 |
| EBRM re-ranker | §9.4 | v1.2 |
| MCP server and client | §3, §8 | v1.1 |
| C++/C#/SQL/QuickScript/HMI domains; `network_exchange` | §6 | v1.1 |
| SkiaSharp graph canvas | §4, D4 | v1.1 (and see §3.2 — Cytoscape.js is now the better default) |
| **The WPF client itself** — every View, ViewModel, `IpcClient.cs`, the generated C# client | §3, §4, D1 | **v1.1**, against the identical frozen envelopes. Decision `0018` |
| Evaluation harness; CI perf gate | §11 | v1.1 |
| 5,000-file / 10-minute throughput NFR | §12 | measure on first real repo |
| Observation masking, compaction trigger, OOM shrink-and-retry | §7 | v1.1 — ship the error envelope instead |

**Stated plainly: v1.0 understands only Structured Text.** The blueprint's headline
"HMI tag → QuickScript → ST → SQL" cross-domain story is not in it. That is the price
of twenty days, and it is the single most important thing to say out loud before
anyone demos this.

---

## 3. The Bit9 descope (decision `0017`)

### 3.1 What dies with it

Purely Bit9-driven, and therefore struck from v1.0:

- §2 "Enterprise App Control Compliance" — the `--onefile` ban and onedir mandate.
- §2 Strict Static guarantees 1–3 (no runtime executable creation; all natives
  prebuilt; writable-state format restriction).
- §2 Authenticode signing, the IT publisher-approval workflow, the versioned-folder
  activation gate, the ProcMon verification gate.
- §4.4 the Strict Static toggle **as currently built** — today it is a lie:
  `SettingsView.xaml` renders it `IsChecked="True" IsEnabled="False"`,
  `SettingsViewModel.cs` hardcodes `true`, and `ViewModelTests.cs` asserts it.
- §9.2 static engine distribution — the `bin\` whitelisting rule and
  "never download, extract, or generate an engine binary at runtime".
- §15 M1 accept clause "ProcMon shows no runtime executable writes to `%TEMP%`";
  §15 M5 accept clause "a signed build passes policy on the Bit9 test machine".
- D3's "validated on Bit9 test box"; `0009`'s D9 `PublishSingleFile=false` rationale.
- **Outline §1.1 J1–J3 and §4.1 block `M1-J` are struck.** M1-J was the *only*
  remaining gate on M1 acceptance and a hard dependency of W9-A. **M1 becomes
  acceptable immediately.** This is the single largest unblock in the descope.

### 3.2 What v1.0 gains

1. **WebView2 Evergreen + Cytoscape.js instead of a hand-written SkiaSharp canvas.**
   D4 chose SkiaSharp with viewport culling, LOD/clustering and off-UI-thread layout
   — W8-A (Opus plan) + W8-B (a large S2 implementation), the biggest remaining UI
   cost in M2. Cytoscape.js ships culling, LOD and layout workers for free. It is a
   **two-way door**: Evergreen → Fixed Version is a packaging swap on the same JS.
2. A model checker resolved at runtime instead of vendored + manifested + whitelisted.
3. Unsigned binaries — no certificate, no publisher story, no 2–6 week lead time.
4. `--onefile`, runtime `pip install`, Docker — **all now legal and all of which you
   should decline.** See §3.4.

### 3.3 Migration seams — honour these and v2 is a packaging change

Cost is stated as *now* vs *retrofit*. These are the entire retrofit budget.

1. **One data root, one function.** All writable state derives from
   `resolve_data_dir()` (`backend/app/jobs.py`). The frontend currently has two
   independent `LocalApplicationData` call sites (`BackendLog.cs`,
   `BackendSupervisor.cs`) — collapse to one. *Now: 1 file. Retrofit: audit every
   write site under IT pressure.*
2. **The install root is read-only by contract.** Never cache, log or index into
   `{app}`. *Now: free. Retrofit: an app that writes into its own payload can never
   satisfy §2.3.*
3. **`resolve_external_binary(name)` — one function, every subprocess'd tool.** v1.0
   order: bundled `bin\` → data-root cache → PATH. v2: bundled only. *Now: ~40 lines.*
4. **`ensure_asset(name, sha256, url)` for anything downloaded** — writes only under
   the data root, verifies a pinned digest, has a `bundled` branch. *Now: ~50 lines.
   Retrofit: high — the hash check is the part nobody adds later.*
5. **Strict Static becomes a real config value.** Default `false`; the ON path returns
   `ERR_STRICT_STATIC_UNSUPPORTED` naming the gap list. §4.4's "never silently
   degraded" is honoured **by refusal**. Delete the fake always-checked checkbox.
6. **`STRICT_STATIC_VIOLATIONS` register — one table, appended at the moment each
   violating feature lands**, naming feature, clause violated, remediation. *Now: one
   dict plus one line per feature. Retrofit: archaeology.* **Skip this one and the
   v2 migration stops being a packaging change.**
7. **Keep lockfiles, `--require-hashes`, `global.json`, `RestoreLockedMode`.**
   Descoping Bit9 licenses nothing here — DEF-09 proved the local env silently
   drifted to Anaconda 3.12 against a 3.11 pin.
8. **Keep the SHA-256 manifest job**, demoted from gate to release artifact.
9. **Keep `--onedir` and `PublishSingleFile=false`** even though onefile is now legal.
10. **Keep grammars as wheels** — runtime tree-sitter compilation needs a C toolchain
    on the target machine, which is never a safe assumption.
11. **No hardcoded paths or ports.** §3's dynamic-port handshake already holds;
    extend the discipline to install root and `bin\`.
12. **No admin-rights install dependency, ever** — no services, no drivers, no Docker.
13. **Keep DPAPI for secrets.** Windows-native, no admin, no cert; orthogonal to Bit9.
14. **Offline-first (§1) is NOT descoped.** Any runtime download must be optional,
    opt-in, and skippable by pre-placing the asset.
15. **Number every descope `V1-DESCOPE-nn`** in one section of decision `0017`, each
    naming the suspended clause and the block that re-adds it.

### 3.4 One-way doors — avoid all of these

- **Runtime `pip install` as the distribution mechanism.** This is the true rewrite;
  a frozen bundle keeps v2 a packaging change.
- **Docker or any admin-installed runtime dependency.** Permanently disqualifying in OT.
- **Writing state into the install root.** Poisons the manifest story irreversibly.
- **Runtime grammar or native compilation.**
- **Switching the default formal engine to nuXmv** because downloading is now easy —
  the commercial restriction (§9.2) is unaffected by the descope.
- **Reopening D1 (Avalonia / cross-platform).** Not a Bit9 question.
- *Not* a one-way door despite appearances: **WebView2 Evergreen. Take it.**

### 3.5 What is NOT descoped, contrary to first appearance

- **DEF-17b is packaging correctness, not Bit9.** PyInstaller collects compiled
  `abi3` grammar extensions only when something imports them — true under `--onefile`
  too. **W6-B does not shrink**: half (a) is DEF-17b, half (b) is DEF-19.
- **All of §10** — Production Safety Interlock, no silent codebase writes, read-only
  SQL, path guards. That is **OT safety, not IT security.** Untouched.
- **nuXmv's commercial licensing** (§9.2, D6). Untouched.
- **Deterministic builds and lockfiles** (§2, §11). Retained on independent merit.

### 3.6 The risk, said plainly

You are removing the product's founding premise. §2 named the target environment
"corporate endpoints under Bit9" and every packaging decision descends from it. **A
v1.0 your intended user cannot install on their work laptop is a video, not a trial.**

Three things make that survivable. First, **§1 is untouched** — offline-first, local
LLM endpoints, zero outbound traffic. That, not App Control compliance, is what
differentiates this from a cloud tool. Second, **§10 is untouched** — the safety
boundaries are what an automation engineer actually judges you on. Third, and
load-bearing: **a machine running Visual Studio and TwinCAT XAE compiles code for a
living** and is therefore almost never under strict default-deny for developer
tooling. That is also the machine M4's SITL work will need. Your demonstrable
audience is the engineering workstation and the test bench — not the plant-floor HMI.
That is a real audience.

What you genuinely lose: the ability to say "IT approved this"; the ProcMon evidence;
and — the underrated one — **the forcing function.** The no-runtime-write rule is
*why* `resolve_data_dir()` exists. Remove the rule and nothing stops the next twenty
features from scattering state. Seam rules 1, 2, 5 and 6 are the replacement forcing
function.

**Scheduling note, independent of code:** if a corporate pilot is plausible within six
months, start the code-signing certificate clock now. OV/EV issuance is 2–6 weeks of
pure lead time and it does not block v1.0.

### 3.7 Blueprint V2.5 delta (executed at block P4-C)

- **§2** → retitle "Deployment (v1.0, open environment)". Keep per-user install, no
  admin, `%LOCALAPPDATA%\AutomationAI\app-<semver>\`, data-dir confinement,
  deterministic builds. Move the rest verbatim into a new §17.
- **§4.4** → toggle survives as config; v1.0 implements OFF only; ON is a documented
  refusal.
- **§4 rendering / D4** → strike "so it remains Bit9-whitelistable"; **flip the
  default to WebView2 + Cytoscape.js**, SkiaSharp as the alternative.
- **§4.3 / D5** → strike "best Strict Static fit"; re-argue SQLite-Vec on
  single-file/transactional grounds.
- **§6** → keep the prohibitions, restate the rationale (no target C toolchain).
- **§9.2** → replace the static-distribution paragraph with `resolve_external_binary()`
  + `ensure_asset()`; move the original verbatim to §17. The nuXmv licensing
  paragraph is unchanged.
- **§14** → D3 restated ("`--onedir` retained by choice, not constraint"); D4 flipped;
  D5 rationale amended.
- **§15 M1 accept** → strike the ProcMon clause. **M1 becomes acceptable.**
  **§15 M5 accept** → strike the Bit9-machine clause; retain the two-rebuild manifest match.
- **New §17 "Corporate (Bit9) Migration Path — v2"** → the current §2 verbatim, the
  fifteen seam rules, the rendered `STRICT_STATIC_VIOLATIONS` table, cert lead time.
- **§16** → V2.4 → V2.5 changelog entry.
- **Records** → ~~addendum to `0003-python-packaging.md`~~ — **struck at `P9-F`,
  2026-08-20, and the reason recorded rather than the citation left dangling.** The
  addendum was to carry D3's restatement, *"`--onedir` retained by choice, not
  constraint"*. That restatement **exists**, in `BLUEPRINT_V2_5.md` at `:41`, `:204` and
  `:250`, and the pin to the shipped code (`installer/build_backend.py:63`,
  `frontend/AutomationAI/AutomationAI.csproj:13`) at `:41` and again at `:316`, the seam-9
  row — four line references, three of them the wording and two the pin, overlapping at
  `:41`. A separate record would be a fourth copy
  of a settled statement, and `0003:5` needs no edit because `0017` governs where the two
  disagree — this repository's own rule that a later record wins. Writing it was the
  alternative and was declined for that reason; leaving the citation dangling, which it had
  done since `P4-C`, was not a third option. `0009`'s signing-allowlist rule relocated to
  §17 — **that half has no target**: `0009` contains no signing or allowlist rule (`P4-C`,
  zero matches for sign / authenticode / certificate / publisher), and §17 carries the
  blueprint's own §2 signing sentence instead. New `docs/decisions/0017-bit9-descope.md` —
  written.

---

## 4. Lanes and the parallelism model

### 4.1 The lanes

*Five lane letters since `0075` decision 7, which laned `backend/app/apply.py`, `backend/app/context/**` and the remaining routes. The heading said "four" until then; `P4-C`'s and `P4-C2`'s briefs still say four and are left alone, being closed blocks' records of what was true when they ran.*

| Lane | Owns | Concurrency |
|---|---|---|
| **L1 — ingest** | `backend/app/graph/**`, `backend/app/routes/ingest.py` | **STRICTLY SERIAL. One writer, ever.** |
| **L1 — parsers** | `backend/app/parsers/**` | **STRICTLY SERIAL, same lane as ingest.** Added 2026-08-17 at `P4-C2`; the omission is recorded at `0046` decision 3. `DEF-33`'s fix landed entirely in `st_parser.py`, which this table laned **nowhere** — the parser builds every node's own span and feeds L1 directly, so a second writer here corrupts the graph exactly as one in `graph/**` would |
| **L1 — apply** | `backend/app/apply.py` | **STRICTLY SERIAL, same lane as ingest.** Added 2026-08-20 by `0075` decision 7; the omission is recorded at `P9-F`'s audit. It reads the graph store and drives the serializer, both `L1`, and it is the apply gate — a second writer here corrupts the same seam `parsers/**` was laned to protect |
| **L2 — UI** | `backend/app/ui/**` — the served HTML page and its assets, plus the `/ui` route (decision `0018`). **`frontend/**` is frozen for the slice; no lane writes to it** | parallel with L1/L3/L4 |
| **L3 — LLM** | `backend/app/llm/**`, `backend/prompts/**`, `routes/generate.py`, `routes/context.py`, `backend/app/context/**` (added 2026-08-20 by `0075` decision 7: `0030`'s read boundary couples the module to the route it serves, so splitting them across lanes would put one writer on each) | parallel with L1/L2/L4 |
| **L4 — infra** | `.claude/**`, `scripts/**`, `.github/workflows/**`, `docs/**` | parallel with all |
| **L5 — API edge** | `backend/app/routes/**` not claimed above, `backend/app/errors.py`, `backend/app/models/**` | parallel with all. Added 2026-08-20 by `0075` decision 7. A **new lane letter** rather than a second `L1`-style row because these modules carry no serialisation requirement — they are independent of each other and of the graph seam, exactly as `L2` and `L3` are. `L1` would impose seriality nothing needs; `L3` would say the LLM lane owns the settings route, which is false |

L1 is the whole schedule — roughly eleven of the ~28 sessions. L2 and L3 exist to
absorb wall-clock while L1 is serial, **not** to go faster on L1.

### 4.2 What fans out and what must not

**Fans out safely:** anything read-only (search, read, `gh run view`, doc reading);
anything whose write set is disjoint at the *directory* level; anything in a throwaway
worktree.

**Never fans out:** two writers to the same module; test authoring in parallel with
implementation of the same seam (the tests get written against the
implementation-in-progress and become tautological); anything touching
`store.py` / `builder.py` / `routes/ingest.py`.

Parallel writers to one module is a defect factory for a specific reason: **Edit's
exact-match verification protects the file, not the design.** Two agents each make a
locally-correct change to the same seam, both succeed, and the merge is a
coherent-looking module nobody designed. Preflight passes either way.

### 4.3 Four named patterns

1. **Probe fan-out.** Spawn 3–6 read-only probe subagents in one turn, one factual
   question each, *before* writing a determination. *Use when:* a decision record is
   about to be written and you have unknowns — this is exactly what P1-A needs.
   *Don't use when:* the question is "what should we do". Probes answer facts, not
   designs.
2. **Review panel.** After a block's code is written, run the review skill twice in
   parallel with different pins — one Standards, one Spec-vs-brief. Report side by
   side, no reranking. *Use when:* before every push. *Don't use when:* preflight is
   still red — you are reviewing code that does not compile.
3. **Serial writer + parallel verifiers.** One L1 writer holds the lane lock; probes
   answer questions and a reviewer reads the *previous* commit concurrently.
   *Use when:* L1 is active (most of Phase 1). *Don't use when:* the verifiers need to
   see uncommitted work.
4. **Worktree split.** Two writers with `isolation: worktree`, one on the UI lane, one
   on the LLM lane. *Use when:* Phase 2/3, after the envelope freeze, when both lanes
   have a frozen contract to code against. *Don't use when:* the contract is not
   frozen — you get two divergent readings of an in-flux envelope and the merge is a
   redesign. **Note: worktrees branch from the default branch, not HEAD.** With
   `main [ahead 1]`, push first or the worktree silently lacks `identity.py`.

### 4.4 How single-writer survives fan-out

It is enforced as a **path denial keyed on agent identity**, not a scheduling
convention. Any writer that is not the claimed L1 holder is denied writes to
`backend/app/graph/**` and `backend/app/routes/ingest.py`. **Default deny when no
lock is held** — including for the main conversation, which carries no agent id.
Without that default, "quick, fix the docstring in `store.py`" typed into the main
thread while a background L1 writer holds the lane produces exactly the silent revert
this rule exists to prevent.

---

## 5. The twenty-day plan

### 5.1 Budget, honestly

The migration is **not free** and must come out of the twenty days. The full tooling
inventory (7 scripts, the hook suite, `settings.json`, subagents, skills, the board
and its verifier, `START_HERE.md`, the ledger repair, `.gitignore`, the schedule
restage, and a full Blueprint V2.5 revision) is 9–12 sessions of unfamiliar PowerShell
debugged against a hook contract nobody here has exercised.

**It is therefore cut to a Minimum Viable Governance kit of three things** (§6.2),
budgeted at **6 sessions**. Everything else is deferred to "when it hurts."

At ~1.5 productive sessions per day, twenty days is ~30 sessions. **Seven** go to
Phase 0 tooling and unblocking. **Real development budget: ~23 sessions.**

D-D (§5.3) changed the arithmetic materially and in your favour: Phase 3 drops from
~7 sessions to 4, and `SWEEP-B` plus `W8-C` are cut outright. Phase 0 gained one
session back for P0-G (DEF-19), which is real work that the earlier framing wrongly
assumed the HTML decision would make disappear. **Net: roughly four sessions of slack
where there were none.** That is the difference between a plan with no margin and a
plan with one bad day of margin — spend it on the first thing that overruns, not on
adding scope back.

**One cadence caveat that must be said:** this repo has 127 commits across only
9 commit-days since 2026-07-28, and the last commit was 2026-08-07 — four calendar
days of zero output immediately before this plan. "1.5 sessions/day for 20 consecutive
days" has never once been demonstrated here. **Track the plan in sessions, not days,
and re-baseline on day 5 against measured throughput** — cut scope then, not on day 18.

### 5.2 Two journey steps nobody has budgeted

Tracing the §2.1 journey against the filesystem surfaces two gaps that every prior
plan treated as done:

- **The unified-diff producer.** No diff endpoint exists and no response schema
  carries one. "Show it in a diff viewer" has no backend.
- **The generated-text → `EditKey` bridge.** `rewrap()` / `rewrap_file()` are real and
  well tested (549 lines of tests), but they consume `Mapping[EditKey, bytes]` derived
  from a `LineMap`. **Nothing in the repo turns generated ST into `EditKey`s.**
  "Apply already works from W4" is this plan's most dangerous assumption if left
  unstated. Both are explicit blocks in §14 (P2-E, P2-F) and both live in L1's
  neighbourhood, so they are serial.

A third, smaller trap: `contracts/openapi.json` already exists (466 lines, all 15
paths) and its ten schemas carry 19 `"additionalProperties": false` declarations
pinned by `test_models_contract_parity.py`. **Any field the LLM layer or the UI needs
is a contract change, not an addition** — it will red the parity test mid-block.
Block P1-B is a deliberate schema-gap diff, executed *before* anything depends on it.

### 5.3 D-D — the UI substrate (RATIFIED 2026-08-11)

**Decided: v1.0 ships a static HTML page served by the existing FastAPI backend. WPF
is deferred to v1.1.** Recorded as decision `0018` at block P0-E.

Rationale:

- The backend is already an HTTP server on localhost with session auth. A page with a
  path field, a tree, an inspector, a prompt box and a `<pre>` diff is **~3 sessions**.
  The equivalent WPF work — DTOs, IPC, workspace + job progress, tree + inspector,
  line-map jump, diff view, error mapping, from seven 12-line placeholder files — is
  realistically **10–12 sessions**, not the 7 a naive plan allocates.
- It removes the C# gates from the **local** inner loop. `preflight.ps1` currently
  spends 17.6 s + 30–70 s + 30–60 s on `dotnet` on **every** run; the `-Fast` switch
  can now skip all three unconditionally during v1.0 development.
- WPF becomes v1.1, built against a contract already proven by a working client.

**What is NOT retained from the original argument — correction.** The claim that
choosing HTML "removes DEF-19 from the critical path" is **false as stated**, and
acting on it would have left the flake in place. Verified in `.github/workflows/ci.yml`:

- The workflow triggers on `push` to `main`/`dev` with **no `paths` filter**, so
  `tier1-handoff-gate-frontend` runs on every push regardless of what changed.
- `installer-manifest-build` declares
  `needs: [tier1-handoff-gate-backend, tier1-handoff-gate-frontend]`, so a frontend
  flake also fails the installer job.
- Therefore a markdown-only or Python-only commit still reds the whole run at the
  measured ~25–29% rate. That is exactly what happened on runs `31138809802` and
  `31188140303`, both of which touched zero C#.

**DEF-19 must therefore still be fixed on its own merits**, and it is promoted out of
W6-B into Phase 0 as block **P0-G**. Two changes, both needed:

1. **Fix the root cause.** Move the `Setup .NET` step **before** the Python setup and
   dependency-install steps so nothing can win the PATH race, and drop `--no-restore`
   from the `dotnet format` invocation (the restore it assumes is not guaranteed to
   have populated by that point). Derive the corresponding `preflight.ps1` line at
   execution time with `Select-String -Pattern 'dotnet format'` — **never transcribe a
   line number into a record**, per the standing DEF-19 note.
2. **Gate the job by path**, so a Python-only commit does not pay for the C# leg at
   all. Either a `changes` job feeding a job-level `if`, or a second workflow file
   scoped with `paths: ['frontend/**', 'global.json', 'installer/**']`. Prefer the
   second — it adds no third-party action and therefore no licence-review obligation
   under §7.7. `installer-manifest-build` must then treat a **skipped** frontend gate
   as satisfied, not as a failure: use `if: always() && !contains(needs.*.result, 'failure')`
   or equivalent, and **prove the skipped-path case explicitly** — a `needs` on a
   skipped job otherwise silently skips the dependent job too.

**A CI-gate change is a contract change** (§4.1's standing rule): P0-G owns its own
green-run proof across **≥2 consecutive runs**, because a single green run cannot
distinguish a fix from a lucky sample of a 29% flake. P0-G also closes the OPEN
`W5-D2 push 1` ledger entry, which W6-B previously owned.

**Superseded in part, 2026-08-12 — `docs/decisions/0019-local-only-verification.md`.**
GitHub Actions storage turned out to be structurally full for this project's entire
duration, not temporarily paused, so the operator decided cloud pushes stay off
indefinitely. The "≥2 consecutive green runs" requirement above is unchanged as a
description of how DEF-19 gets *empirically confirmed*, but it no longer gates P0-G's
closure: `0019` makes local proof (preflight + evidence) sufficient, and the live-CI
confirmation becomes a standing obligation revisited only if/when pushes resume.

**Pushes resumed 2026-08-17 — decision `docs/decisions/0050-cloud-resume.md`.** The
standing obligation above is live again: the first post-resume green run counts as
run 1 of the ≥2 consecutive greens, tallied on the `PROGRESS.md` standing obligation.

### 5.4 The five phases

| Phase | Days | Sessions | Entry condition | Exit proof |
|---|---|---|---|---|
| **P0 — Unblock and de-ritualize** | 1–4 | 7 | today | one block closed end-to-end by script, on a green run; test corpus in repo; DEF-19 fixed across ≥2 green runs |
| **P1 — Ingest is real** | 5–10 | 7 | P0 exit | `POST /ingest` on a real TwinCAT project completes as a job; `/graph/query` returns store-backed nodes for a 20+ POU project |
| **P2 — Context + LLM** | 11–15 | 6 | envelopes frozen | a scripted call produces schema-valid ST from a graph-selected context, and a one-hunk `.TcPOU` rewrap with GUIDs intact — proven by test, no UI |
| **P3 — The driveable surface** | 16–19 | 4 | P2 exit | a human clicks through the whole journey |
| **P4 — Demo and record** | 20 | 1 | P3 exit | journey runs twice on a clean clone; V2.5 + `0017` committed; `v1.0-slice` tagged |

### 5.5 Sacrifice order if a phase slips

Apply in this order, one at a time, and record each in the board as `cut` with a reason:

1. **Apply button** → demote to "copy ST to clipboard". The W4 round-trip proof
   already exists, so the *capability* is still demonstrable.
2. **Line-map click-through** → browse without the jump.
3. **`/context/preview` UI surface** → keep the backend budget cap, drop the panel.
4. **Real LLM endpoint** → mock provider only.

**Never sacrifice:** the test corpus, the `EditKey` bridge, P0's hook smoke test, or
the ingest → graph → generate spine. Without the spine there is no product.

### 5.6 Odds, stated

Revised after D-D (§5.3). The earlier figures assumed a WPF Phase 3.

- Full journey **including one-click Apply**: **~65%** (was ~55%).
- ingest → browse → generate → diff, **Apply demoted to clipboard**: **~85%** (was ~80%).
- If W5-G / W5-I / W6 / the canvas / `SWEEP-B` / M1-J are **not** cut, or if P0's
  automation is skipped: **under 20%** — the current governance cadence alone would
  consume the entire window.

The gain comes from removing the single largest unknown in the plan, not from working
faster. A greenfield WPF client built from seven 12-line placeholder files was the
least defensible estimate in the whole schedule.

Evidence for that last number: **W5-D, W5-D2 and W5-E′ were three consecutive blocks
that shipped zero product code.** All three were record correction. That is the
overhead this plan is buying down.

---

## 6. Governance — substance kept, ritual automated

### 6.1 The mapping, in one table

| Rule class | Where it goes now |
|---|---|
| Read state before acting (PM §2) | `SessionStart` hook injects `git status -sb`, porcelain, OPEN ledger stanzas, and the next block row |
| Re-derive commit claims from `git log origin/main` (PM §2) | script, called by `SessionStart` — **this alone kills DEF-20's root cause**, because an agent can no longer propagate a commit claim it invented |
| `git ls-remote`, never `git rev-parse origin/main` | `PreToolUse:Bash` deny regex |
| Preflight before any push | `PreToolUse:Bash` on `git push`/`git commit` — receipt check |
| RC-2 watch every push | push recorded on `PostToolUse`; `Stop` refuses to end while a push lacks a recorded conclusion |
| RC-3 ledger opened before push | `PreToolUse:Bash` on `git push` — require an OPEN stanza naming HEAD |
| RC-4 verdict in a local-only second commit | `Stop` asserts `ahead 1` + clean tree, and that the stanza is *committed* |
| Tests travel with code | `PreToolUse:Bash` on `git commit` — staged `backend/app/**.py` with no staged test is denied |
| No absolute paths in fixtures (DEF-18) | `PreToolUse:Write\|Edit` deny on `testdata/**`, `backend/tests/**` |
| No placeholders in records (DEF-21) | `PreToolUse:Write\|Edit` deny on `docs/verification/**`, `docs/decisions/**` |
| Never weaken a gate | warn on `PostToolUse:Edit`; the real gate is the reviewer |
| Write-forbidden files | `permissions.deny` **for both `Edit(...)` and `Write(...)`**, plus a redirect-target check in the Bash guard |
| Evidence is machine-written | one script is the only writer; authored prose lives in a sidecar the script merges |
| Push ceiling, no CI polling loops | `PreToolUse:Bash`, counter keyed to `<repo>/<UTC date>` |
| Plan emits no code | planner subagent with a write scope of `docs/plans/**` + `docs/decisions/**` |
| Reviewer never edits | reviewer subagent with **no Bash and no write tools at all** |
| Read discipline, cost estimation, degradation self-check | `CLAUDE.md` prose — not automatable |
| **Halt-not-improvise** | `CLAUDE.md` prose. **The single highest-value sentence in the file** |

### 6.2 Minimum Viable Governance — the only three things P0 builds

Everything else is deferred until a real failure demands it.

1. **`scripts/close-block.ps1`** — preflight → open the ledger stanza → commit →
   push once → exactly one blocking `gh run watch --exit-status` → close the stanza →
   write the evidence file → tick the board. One script, one entry point, no ritual to
   remember.
2. **The `SessionStart` injection** — state derived from git and the ledger, never from
   a handoff an agent wrote.
3. **The `Stop` obligation check** — refuse to end a session that owes a CI verdict or
   leaves a dirty tree.

### 6.3 Five things that will break if built naively

These come out of an adversarial pass over the design and each has cost a real defect
somewhere already:

1. **`pwsh` is not installed on this machine.** Every hook must invoke
   `powershell.exe -NoProfile -ExecutionPolicy Bypass -File`. A hook whose interpreter
   is missing fails *non-blockingly* — you would build seven guards, believe you were
   protected, and be protected by none of them. **Write one trivial hook that appends a
   line to a scratch file and confirm the line appears, before writing any real one.**
   Also: 5.1 has no `&&`, no ternary, no `??`, no `ConvertFrom-Json -AsHashtable`.
2. **A preflight receipt keyed to `git write-tree` over the whole tree deadlocks
   `close-block.ps1`** — RC-3 requires writing the ledger stanza before the push, which
   changes the tree, which staleness-fails the receipt. Hash **code paths only**
   (`backend/ frontend/ contracts/ scripts/ .github/`), explicitly excluding `docs/**`.
3. **`permissions.deny: Write(evidence/**)` is a signpost, not a wall** — Bash is the
   sanctioned writer, so `Set-Content docs/verification/evidence/x.txt "..."` sails
   through and is indistinguishable from script output. The Bash guard must deny any
   command mentioning the evidence path unless it is exactly the evidence script.
4. **A subagent that pushes breaks RC-2 at the session boundary.** Its hooks run only
   during its own execution; the parent's `Stop` never saw the push and ends clean.
   That is DEF-20 reproduced *with the hook suite installed.* Key obligation state to a
   **repo-scoped file**, register the check on `SubagentStop` **and** `Stop`, and make
   `Stop` re-derive truth from `git log origin/main` + `gh run list --json` rather than
   trusting any returned text.
5. **`.claude/settings.local.json` outranks the committed `settings.json` and is
   invisible to review.** Commit a `.gitignore` entry for it and treat any `hooks` key
   found in it as a hard failure.

And one more, about the human: **when a hook misfires, the user cannot tell "guard
working" from "guard broken."** Every blocking hook must print the rule id, the exact
command that satisfies it, and the escape hatch — and every hook checks
`$env:R2_HOOKS -eq 'off'` and exits 0 first. **A bad guard must cost ten seconds, not
a session,** or the suite gets disabled and the whole exercise is worse than nothing.

### 6.4 The halt rule, amended (D-F)

W5-F halted correctly and that is the system working. But **halting must not be more
expensive than guessing**, or it stops happening. Today, after a halt the tree is
dirty and `ahead 0`, the Stop check complains about both, and the tests-travel guard
blocks a WIP commit that has no test. The path of least resistance becomes: invent a
test, commit, proceed.

Two changes:

1. **Halt becomes one command** — commit to `wip/<block>`, set the board row to
   `blocked` with the reason string, write a terminal-state flag the `Stop` check
   accepts. A clean exit in one step.
2. **The bar moves.** An implementer **may decide and record in flight** any choice
   that is *reversible* and *adds no public contract*, naming the test that pins it.
   **Halt is reserved for** changes to a frozen envelope or to the store's *write*
   surface, and for a genuine plan/reality contradiction.

**Guard against the obvious failure of #2:** W5-F's undetermined question was
literally "may I add a read-only store method", which reads as reversible and
low-risk. Prose alone cannot hold that line under a 20-day clock. So it is
mechanised — any edit adding a new public method to `backend/app/graph/store.py` is
denied unless the current block's brief names that identifier. Judgment becomes a
named-symbol check.

---

## 7. The Claude Code architecture

**Every feature named here must be smoke-tested against the installed version before
being relied on.** The fact-check surfaced real errors in a first draft of this design
— skills use `allowed-tools`, not `tools`; `PostToolUse` **cannot block**, only
`PreToolUse` can; slash commands invoke **skills**, not subagents. Assume more of the
same and verify.

### 7.1 The tree

```
.claude/
  settings.json          # COMMITTED. hooks + permissions + model.
  settings.local.json    # gitignored. Personal allow entries only. NEVER hooks.
  agents/                # subagent definitions (frontmatter: name, description,
                         #   tools, model, permissionMode, isolation)
    planner.md           #   design/plan. Writes ONLY docs/plans/** + docs/decisions/**
    ingest-writer.md     #   L1. The ONLY writer for backend/app/graph/** + routes/ingest.py
    lane-writer.md       #   L2/L3. Denied L1 paths unconditionally
    reviewer.md          #   read-only. NO Bash, NO write tools
    prober.md            #   read-only + scratch-dir Bash. The fan-out workhorse (haiku)
  skills/                # slash-invocable procedures (frontmatter: description,
                         #   allowed-tools, disable-model-invocation, context)
    block/SKILL.md       #   /block <id>  — run a block start to finish
    close/SKILL.md       #   /close <id>  — drives scripts/close-block.ps1
    halt/SKILL.md        #   /halt        — the clean-exit path (§6.4)
    determination/SKILL.md #  probe-then-decide → docs/decisions/00NN-*.md
  hooks/                 # ALL invoked via powershell.exe, NOT pwsh (§6.3.1)
    session-start.ps1
    guard-bash.ps1       #   THE hook: push/commit/rev-parse/polling/ceiling gate
    guard-write.ps1      #   write-forbidden paths, placeholders, absolute paths
    lane-lock.ps1        #   single-writer enforcement, default-deny
    stop-obligations.ps1
scripts/                 # repo tooling — runnable and testable by hand, no model needed
  preflight.ps1          #   existing + a -Fast switch
  close-block.ps1        #   the MVG entry point
  board.ps1              #   -Next / -Check / -Done / -Progress
  write-evidence.ps1     #   the ONLY writer of docs/verification/evidence/*.txt
```

`scripts/` deliberately sits outside `.claude/` — those are repo tooling a human can
run and debug with zero Claude Code involvement, which is what makes them trustworthy.

### 7.2 Subagent roster

| Agent | Model | Tools | Job |
|---|---|---|---|
| `planner` | opus | Read, Grep, Glob, Bash, Write, Edit — write-scoped by hook to `docs/plans/**`, `docs/decisions/**` | Plan a block. **Cannot silently implement** — enforced, not instructed |
| `ingest-writer` | sonnet | Read, Grep, Glob, Edit, Write, Bash | L1. Holds the lane lock. Halts per §6.4 |
| `lane-writer` | sonnet | same | L2/L3. Hook-denied all L1 paths unconditionally |
| `reviewer` | opus | **Read, Grep, Glob only** | Two axes: Standards, and Spec-vs-brief. A reviewer that can run `git checkout` is a reviewer that can rewrite what it reviews |
| `prober` | haiku | Read, Grep, Glob, Bash (scratch cwd), WebFetch | One factual question, ≤10-line answer. ~3–8k tokens vs ~80–200k for a block |

### 7.3 What replaces the plan/act handoff round-trip

> **Executed — 2026-08-12, block `P0-K` (commit `41ac8b8`).** Both handoff files are now
> **deleted**. `HANDOFF_TO_PLAN.md` went per this section's own instruction below. The
> `HANDOFF_TO_ACT.md` scratch-slot clause was **not** implemented and never will be: it
> described the Cline handoff world that `0020` retired, and after `0020` a block's whole
> input is its `PROGRESS.md` row plus its `spec:` brief, so a generated copy had no
> remaining consumer — and an unread generated file is the drift this section is itself
> warning about. Operator decision at P0-K's B0 gate. The four derived sections now live
> in `scripts/board.ps1 -State`, read live at invocation.

The Cline round-trip did three separable jobs:

- **The durable audit trail stays a file, unchanged.** `docs/plans/<phase>/<block>.md`,
  `docs/decisions/`, the ledger, the evidence files. `HANDOFF_TO_ACT.md` is not
  replaced by a mode — it is **promoted from transient to durable**: one brief per
  block, git-tracked, citable by SHA per RC-1. `HANDOFF_TO_ACT.md` itself survives only
  as a generated scratch slot holding a copy of the current brief.
- **`HANDOFF_TO_PLAN.md` is deleted.** All four of its sections (Working Tree /
  Pushed / Unpushed / Pending CI) are 100% derivable from git and the ledger, and
  **this file is precisely where DEF-20 and DEF-21 both hid.** Deriving state instead
  of transcribing it is strictly better.
- **Mode separation** becomes the planner subagent's enforced write scope.
- **The session boundary** becomes a subagent invocation: plan → *you read and
  approve* → implement in a clean context → review panel → close. **The human approval
  step stays.** That is the gate you chose to keep, and it is the one thing here that
  should never be automated.

What is genuinely lost: the plan-file-as-forcing-function that made the planner think
hard because it could not watch execution. Mitigated by requiring each brief to
enumerate every call site the block will touch, each with a named method or a named
halt — the exact discipline `0016` lacked.

---

## 8. Matt Pocock skills — adoption set

> **Partly superseded — 2026-08-12, decision `0020`.** §7.3's migration is executed and
> the operator named a different core set. Three changes to what is written below:
>
> 1. **"Adapt: `implement` — write your own `/block` and `/close`"** is superseded.
>    `claude-mem`'s `/make-plan` and `/do` are adopted instead — but §8's *objection*
>    was correct and is preserved as their binding constraint: `/do`'s close-out silently
>    drops the ledger entry and the CI watch, so **`/do` may not push, may not commit a
>    status field, and may not close a block.** `close-block.ps1` still owns closure.
>    Whether slash-command wrappers over it are also written is left open by `0020`.
> 2. **`/code-review` is adopted as the built-in**, not only the Matt Pocock version.
>    Both review a *diff*; neither audits an evidence transcript, which is the review job
>    the Cline model actually had at wave boundaries — recorded as a standing obligation
>    in `PROGRESS.md`.
> 3. **`docs/agents/issue-tracker.md` is no longer a live misconfiguration.** The rewrite
>    §8 asks for landed at P0-A and was updated again at P0-H; it now points at
>    `PROGRESS.md` as the board and names `/oh-my-issues` and `/standup` as not adopted.
>
> Everything else below stands, including the instruction to pin `research` output to
> `docs/research/` and never into `docs/verification/evidence/`. Skill names in the list
> below predate the installed roster and may not all resolve — verify before relying on
> one, per this section's own opening rule.

Nine of the eighteen skills carry `disable-model-invocation: true`, so Claude will
never reach for them; you type `/name`. The dangerous ones (tracker writers) are all
opt-in. The cheap reference ones fire automatically.

**Adopt now:** `code-review` (the highest-value skill in the pack — read-only, spawns
two parallel review subagents, fits exactly between preflight and push), `tdd`
(reference only, and its "confirm the seams before writing tests" is real discipline),
`diagnosing-bugs` (the closest philosophical match to halt-not-improvise; its Phase 1
forbids hypothesising until you can name an already-run, red-capable, deterministic
command — ideal for the DEF-19 and DEF-23 classes), `codebase-design` (vocabulary),
`research` (**pin its output path to `docs/research/`**, never into
`docs/verification/evidence/`), `grill-with-docs` (the best tool available for
stress-testing the Bit9 descope before ratifying `0017`), `ask-matt`.

**Adapt:** `implement` — its close-out is "run the suite, review, commit", which
**silently drops the ledger entry and the CI watch.** It is nine lines of prose; write
your own `/block` and `/close` with the same shape plus the gates. `to-spec` — take the
template, retarget the publish step at `docs/plans/`. `domain-modeling` — use it only
to build `CONTEXT.md`, which does not exist today; keep ADR numbering manual under the
existing `0001`–`0017` process.

**Skip:** `to-tickets`, `wayfinder`, `triage`. All three assume GitHub Issues.
§14 already *is* that artifact **with exit gates the tickets lack**, and RC-1…RC-4
would have to be mirrored into issue comments. You would maintain two backlogs with
one writer.

**Later:** `improve-codebase-architecture` (nothing to deepen while the engine modules
are stubs), `prototype`, `wizard`, `resolving-merge-conflicts` (becomes relevant the
moment worktrees appear).

**One live misconfiguration to fix first.** `docs/agents/issue-tracker.md` currently
declares GitHub Issues in `Vsritola/R2-AI`, and there are zero issues there. Every
tracker-aware skill acts on that declaration — `/code-review` hunts for `#123` in
commit messages, `to-spec` runs `gh issue create`. **Rewrite it as an "Other" tracker**
whose prose says: work items are blocks in this plan's §14; specs are
`docs/plans/**`; CI records are `docs/verification/PENDING_CI_RECORDS.md`; defects are
the outline §1.3 DEF register. Every skill then reads the right artifact with no code
change. (`docs/agents/domain.md` already correctly points at `docs/decisions/` — leave it.)

---

## 9. Tracking — `PROGRESS.md`

One file at the repo root. The **only** place "what is done / what is next" lives.

**Line grammar** — one task per line, six pipe-separated fields, then free text.
Deliberately grep-able and hand-editable. **No tables** — tables corrupt when appended
to, which is exactly how `PENDING_CI_RECORDS.md` broke at lines 181–223.

```
- [ ] <BLOCK-ID> | <status> | <lane> | dep:<ids|-> | spec:<path|-> | proof:<ev:name.txt@<sha>|file:path|-> | <one-line scope>
```

`status` ∈ `todo · wip · blocked · done · cut`. `[x]` iff `done`.

**The proof field carries a SHA, not just a filename.** `m2-w5f-builder.txt` already
exists on disk for a block that was never pushed — a bare existence check would pass
on it today. `-Check` requires the named evidence file to contain that SHA, and for
`git merge-base --is-ancestor` to hold against `origin/main` **or** against local
`HEAD` (the `HEAD` fallback was added at `0019`, under which no new commit reaches
`origin/main`; it is strictly more permissive, so nothing that used to pass can newly
fail).

> **Amended 2026-08-12, block `P0-L`, decision `0023`.** This paragraph also used to
> require the evidence file *"to record a `success` conclusion"*. `-Check` never
> implemented it, and the requirement is now **deleted, not deferred**: a token search
> for "success" passes on 30 of the 38 files under `docs/verification/evidence/` — ruff's
> own stdout among them — and `success` is a GitHub Actions run *conclusion*, which under
> `0019` no longer exists to be found. `0023` carries the measurement and says plainly
> that this narrows a spec to match its code, which is a move this plan otherwise avoids.

**`cut` rows stay visible with a reason.** That is the anti-amnesia property the
master outline currently provides and a deleted row would destroy.

**Ticking is not an edit.** `scripts/close-block.ps1` is the only writer: preflight →
ledger open → commit → push → watch → evidence → tick. Failure anywhere leaves the box
unticked. There is no partial state.

**`scripts/board.ps1 -Check` runs on `Stop`** with three rules, not six: proof exists
and resolves to a real ancestor commit; all deps are `done` or `cut`; the block owns
no OPEN ledger entry. Plus the reverse-drift rule — evidence exists but the board says
`todo` — which is what makes the board and the filesystem lie-proof in *both*
directions. Seed it with an explicit `partial:` marker for `m2-w5f-builder.txt` or it
fires on the first session that installs it.

> **The third rule landed late — 2026-08-12, block `P0-L`, decision `0023`, `DEF-29`.**
> P0-C implemented the first two and the reverse-drift rule and stopped there. The
> OPEN-ledger rule was **absent from the script for its entire life**, demonstrably so:
> an `### OPEN` entry sat at `PENDING_CI_RECORDS.md` line 115 while `-Check` exited 0
> with `PASS`. It is now implemented **block-scoped**, which is what the wording above
> always specified — an OPEN entry naming a block that is not this row does not fire it,
> so `W5-D2 push 1` legitimately passes. The word "green" is struck from the first rule
> for the reason in the amendment note above.

**`scripts/board.ps1 -Next`** answers "what do I do now" in under ten seconds and is
the same routine the `SessionStart` hook runs (~250 tokens), replacing the entire prose
state-ingestion ritual.

**Disposition of what exists today:**

> **Partly executed — 2026-08-12, block `P0-K` (commit `41ac8b8`).** `HANDOFF_TO_PLAN.md`
> and `HANDOFF_TO_ACT.md` are both **deleted**; the scratch-slot row's `board.ps1 -Brief
> <id>` was never built and now never will be, since nothing consumes a copied brief
> (§7.3 annotation). `M1_VERIFICATION_REPORT_From_Fable.md` was **deleted rather than
> moved** to `docs/history/`, by operator decision — its content stays recoverable in git
> history, which is what the `HISTORICAL` banner existed to preserve. **The rest of that
> row still owes its disposition:** `MILESTONE_2_PLAN.md`, `CHECKLIST_M1*.md` and
> `docs/verification/m1-*.md` are untouched and unowned.
>
> **Fully executed — 2026-08-17, block `P4-C2`.** The remainder above is discharged.
> `docs/history/` was created and all five files `git mv`'d into it with a
> `HISTORICAL — superseded at <sha>` banner, the SHA derived per file rather than
> blanket: `MILESTONE_2_PLAN.md` at `d366929` (the commit that added this plan);
> `CHECKLIST_M1.md`, `CHECKLIST_M1_T2.md` and `m1-remediation-status.md` at `c15e9c7`
> (`P0-P`, decision `0017` cutting `M1-J`); `m1-tier2-checklist.md` at `315de46` (the
> commit that added the remediation-status document superseding it for defect status).
> `m1-tier2-checklist.md` is on §7 item 4's forbidden-files list, and its three bounded
> edits were authorised by `docs/decisions/0049-the-repository-record-and-the-tag.md`
> decision 1 — that lift is now spent, and §7 item 4 is repointed to the new path.
> The `MILESTONE_2_MASTER_OUTLINE.md` row of the table below is executed in the same
> block: §4 and §4.1 are now a three-line pointer, both wave tables moved whole to
> `docs/history/m2-wave-tables.md` rather than deleted, §4.2 untouched.

| File | Becomes |
|---|---|
| `MILESTONE_2_MASTER_OUTLINE.md` | **Split.** §4/§4.1 replaced by a 3-line pointer to `PROGRESS.md`. §1.3 defect register, §2 roster, §4.2 constraints, §5 acceptance matrix, §7 governance **stay and stay authoritative.** The file becomes registers + governance, never task state |
| `HANDOFF_TO_PLAN.md` | **Deleted** — 100% derivable, and where DEF-20/DEF-21 hid |
| `HANDOFF_TO_ACT.md` | Generated scratch slot; `board.ps1 -Brief <id>` copies the spec in. Never hand-authored, never a record |
| `MILESTONE_2_PLAN.md`, `CHECKLIST_M1*.md`, `M1_VERIFICATION_REPORT_From_Fable.md`, `docs/verification/m1-*.md` | `git mv docs/history/` with a `HISTORICAL — superseded at <sha>` banner. All ticked; nothing live is lost |
| `docs/plans/w5/*.md` | **Kept as-is.** The board's `spec:` field points at them |
| `PENDING_CI_RECORDS.md`, `evidence/*.txt`, `EVIDENCE_TEMPLATE.md` | **Kept, canonical.** The board never duplicates a run id |
| `CHANGELOG.md` | Kept, **demoted** to milestone/phase entries. Per-block narrative moves to the board line + evidence file |

---

## 10. Onboarding — for a limited-experience developer

### 10.1 `START_HERE.md` — a cockpit card, not a manual

Seven sections, hard length caps, ~6-minute read. §2 "Where we are today" is
**machine-generated** by the `SessionStart` hook between `<!-- STATUS:BEGIN -->` /
`<!-- STATUS:END -->` markers, so the file is never stale and you never wonder.
`CLAUDE.md` is for the model; `START_HERE.md` is for you. Cross-link, never duplicate.

Its last section is three rules and nothing else: **never end a session between a push
and its CI verdict; never hand-type an evidence file; never let the model invent an
answer a decision record should have given.**

### 10.2 The daily loop — three commands

```
1. Open Claude Code on the repo. Read the "Where we are today" box.        (30 s)
2. /block          → picks the next row, loads its brief, restates goal
                     and exit proof in 5 lines, then STOPS for your yes/no.
3. Say "go".       → work proceeds. You do nothing until it finishes or asks.
4. If it asks a QUESTION, answer it. If it says "HALT: undetermined",
   go to playbook P3 — do NOT tell it to guess.
5. /close          → preflight, review panel, evidence, ledger open, commit,
                     push ONCE, exactly one blocking `gh run watch`.
6. Read the one-line verdict. Green → done. Red → playbook P1.
7. Close the session. Never leave step 5 half-done.
```

### 10.3 Failure playbook — the eight things that actually go wrong

| # | Symptom | Response |
|---|---|---|
| P1 | CI red after `/close` | Classify **before** rerunning. `dotnet format` + "Unable to locate dotnet CLI" = the known DEF-19 flake (~29%) → one rerun. Still red = real. **Never delete the ledger entry** — it stays OPEN until a green run closes it |
| P2 | `preflight.ps1` fails | Read the `Gate Failed:` line. **If none appeared and it still exited non-zero, it was Gate 0** (`dotnet` not on PATH — Gate 0 has no try/catch and dies silently). Max 2 targeted fixes, then halt. Never comment out a gate |
| P3 | "HALT: the decision record doesn't determine X" | Ask one question: **is X reversible and does it add no public contract?** Yes → "decide in flight, name the test that pins it, record it in evidence." Touches a frozen envelope or the store's write surface → stop, amend the decision record as its own session, then resume |
| P4 | Context wall / model repeating itself | Don't fight it. `/close` or `/halt` to checkpoint what is real, clear, start again — `SessionStart` re-injects state. If it happens twice in one block, **the block is too big**; split it |
| P5 | Pushed but no verdict recorded | The `Stop` check should have blocked. If you got out: `gh run list --limit 5 --json databaseId,headSha,conclusion`, match `headSha` to HEAD, record it as **CLEARED (retroactive)** — disclosure, never concealment |
| P6 | Surprise files in `git status` | `*.db` / `-wal` / `-shm` mean a test wrote outside `tmp_path` — that is a **test defect**, fix the fixture. Unknown source files = scope exceeded → `git checkout --` and re-read the brief |
| P7 | Model proposes work the brief didn't name | "Out of scope. Add it to the board as a candidate row and continue." **There is no hook for this. It is your job**, and scope creep is the #1 schedule killer in a 20-day slice |
| P8 | Two things editing `builder.py` / `store.py` / `ingest.py` | Stop the second one. L1 is strictly serial |

### 10.4 Glossary — fourteen terms, for an automation engineer

**Block** — one unit of work with a defined finish test, like a commissioning step.
**Wave** — a group of blocks that must all pass before the next group starts; a phase gate.
**Lane** — a stream of work touching files no other lane touches, so it can run in parallel.
**S1/S2/S3** — three staffing tiers: plan/design, build, mechanical. Engineer / technician / apprentice.
**DEF-nn** — a registered defect. Registered means it must be closed, not forgotten.
**RC-1…RC-4** — four record rules. Cite a SHA not a doc path; watch every push once; open the ledger entry *before* pushing; record the verdict in a second local commit so you don't push-loop.
**The ledger** — `PENDING_CI_RECORDS.md`. An open-items list of "we pushed and don't yet know if CI passed." OPEN = a debt.
**Evidence file** — a machine-written transcript proving a gate actually ran. Same role as a signed loop-check sheet. **Hand-typing one is the cardinal sin.**
**ADR / decision record** — `docs/decisions/` — a frozen answer, so it isn't re-argued.
**Preflight** — `scripts/preflight.ps1`, ten local gates that must pass before pushing. Your loop check before energizing.
**CI** — the same gates on GitHub's clean Windows *and* Linux machines. The Linux leg is the only thing that catches Windows-only path bugs (the DEF-18 class).
**Frozen contract** — an interface others already build against. *Adding* a field is allowed; *changing* one requires a plan that names it. Like a terminal-strip numbering scheme already on the drawings.
**Hook** — a script Claude Code runs automatically at a moment (before a push, after an edit) that can **block** the action. An automated interlock, replacing a rule the model had to remember.
**Subagent** — a separate Claude with its own fresh context and its own model, doing one job and returning a summary. Keeps the main conversation short and cheap.

---

## 11. Cost and the 5-hour window

### 11.1 Shaping a window

- **0–20 min: orientation, no code, ≤8k tokens.** Read the `SessionStart` injection.
  `/block` restates the brief. **Do not open `MILESTONE_2_MASTER_OUTLINE.md` or
  `BLUEPRINT_V2_4.md`** — the board row and the block brief are the whole input.
- **What fits one window:** exactly **one push-bearing block plus one non-push block**,
  or two non-push blocks. Preflight ~3 min + CI watch 6–9 min + review panel ≈ 25
  minutes of pure ritual per push. Budget ~3.5 hours of actual work.
- **T-45 is the last permitted push.** RC-2 and RC-4 mean a push obligates you to watch
  the run *and* commit the verdict. Pushing at T-15 risks ending a window with an OPEN
  ledger entry and an unrecorded verdict — **that is exactly how DEF-20 and DEF-21
  happened.**
- **T-20: no new work.** `/close`, verify `ahead 1` and a clean tree.
- **Never** start a `builder.py`/`store.py` edit, a decision-record amendment, or a
  `dotnet` build chain in the last 30 minutes.
- **Fresh session at every block boundary, always.** Continue only inside a block.

### 11.2 Model per lane

| Job | Model | Why |
|---|---|---|
| L1 ingest | **Opus** | Frontier logic; the halt-prone lane |
| L2 UI (HTML page) | **Sonnet** | Mechanical, against a frozen envelope |
| L3 LLM layer | **Sonnet** (Opus for the budget-manager design only) | Greenfield but well-specified by §7/§8 |
| L4 infra | **Sonnet** | Bounded and testable |
| Reviewer | **Opus** | Must catch what the implementer missed, and must never edit |
| PLAN (block briefs, decision records) | **The model of the lane the block being planned belongs to** | A brief inherits its lane's difficulty; the halt-prone lane's briefs carry its safety-critical questions (decision `0036`) |
| Probes / locate / summarize | **Haiku** | Reading is the bulk of tokens and the cheapest thing to delegate |
| Evidence, status, ledger | **script, no model** | Zero tokens, zero fabrication risk |

**A probe is 3–5% the cost of a block** (~3–8k tokens vs ~80–200k) and prevents the
W5-F class of burned session entirely. **Always probe before a block whose brief
contains an unverified assumption.**

### 11.3 Ten token rules for this repo

1. Never read `MILESTONE_2_MASTER_OUTLINE.md` whole (463 lines) — grep the row.
2. Never read `BLUEPRINT_V2_4.md` whole (305 lines) — cite section numbers, read with offsets.
3. `store.py` is 1316 lines and `st_parser.py` is 861 — **grep for the symbol first**, then read around the hit.
4. Test output to disk, tail to context. Never let a full-suite run's stdout enter the transcript.
5. Narrow pytest scope during a block (`-q --tb=short -x` on one module). Full suite only in preflight.
6. Delegate every "where is X / does Y exist" to a Haiku probe — a 10-line answer instead of six file reads.
7. One block = one session = one clear.
8. `--no-restore` / `--no-build` on repeat `dotnet` calls inside a block.
9. Evidence sections §1–§4 and §9 are **script-generated from command output**, never composed by a model. Saves tokens *and* is the fabrication control.
10. Add `preflight.ps1 -Fast` (skip the hashed install unless a lockfile changed; skip the C# gates unless a `.cs`/`.csproj`/`.sln` changed). Target <20 s mid-block; full script at `/close`.

### 11.4 Safe to automate vs must stay human-gated

**Safe:** SessionStart state injection · preflight-before-push interlock (keyed on
**exit code**, never on stdout text — Gate 0 can die without printing) · RC-3 ledger
open on push · RC-2 watch enforcement on Stop · evidence skeleton generation ·
placeholder and gate-weakening scans · commit content guard (`.db`/`-wal`/`-shm`,
absolute paths, tests-travel-with-code) · board tick verification.

**Must stay human-gated:** auto-merge or auto-push on green (green CI proves the gates
passed, not that the block did what the brief asked) · auto-amending a decision record
when the model hits an undetermined question (**that is the model granting itself the
answer it was supposed to be given**) · auto-retrying red CI (a ~29% flake makes blind
retry *feel* right, and is exactly how a real regression gets rerun into green) · the
`OBSERVED:` hardware/UI exception (an agent that can grant itself the exception has
reopened the fabrication hole the exception was carved around) · anything under §10 ·
scope decisions.

**And one thing that is simply not automatable:** halt-not-improvise judgment. No
regex distinguishes "the codebase contradicts the plan" from "the model is confused."
W5-F halted correctly because a model reasoned about it.

### 11.5 Unattended work and phone monitoring

See the companion document **`docs/plans/v1-slice/AUTONOMY_AND_PHONE.md`**.

Summary, so this plan's arithmetic is not misread: **"24/7 coding" is not achievable
for this project**, because throughput is gated on pushes and every push requires a
human by RC-2/RC-3/RC-4. On a subscription, scheduled and cloud runs also draw from
**the same usage pool** as your attended window, so an unattended loop can consume the
very hours it was meant to serve.

What *is* achievable is a **one-shot nightly job that produces a reviewable branch and
never pushes** — reconnaissance, test scaffolding against frozen contracts, dependency
archaeology, plan drafts. It plausibly reclaims 30–60 attended minutes per day.

**Budget note:** it costs **one session**, and it is **not** a scheduled block in §14.
Fund it from the ~4 sessions of slack (§5.1), at the **start of Phase 1** — after
`close-block.ps1` and the hooks have run against a few real blocks, never before. If
the slack has already been spent on an overrun, skip it; the plan does not depend on it.

---

## 12. What the descope removes that was NOT only Bit9's

Called out so it is not lost:

- The **ProcMon drill was the only empirical proof** that all writable state lands
  under `resolve_data_dir()` — a §10 property, not an IT one. **Replacement:** a pytest
  that launches the backend with `AUTOMATIONAI_DATA_DIR` and a temp `LOCALAPPDATA` and
  asserts zero files created outside it. Cheap, and it runs every CI run instead of once.
- The **two-rebuild manifest match was the only determinism check.** Keep the manifest
  job required.

---

## 13. Documentation and GitHub, at the end (item 11)

Executed in **P4-C**, after the changes are established, never before:

1. `BLUEPRINT_V2_5.md` per §3.7, with §16 changelog and the new §17.
2. `docs/decisions/0017-bit9-descope.md` (the `V1-DESCOPE-nn` register + the
   `STRICT_STATIC_VIOLATIONS` table) and `0018-ui-substrate.md` (D-D).
3. `MILESTONE_2_MASTER_OUTLINE.md` — §4/§4.1 replaced by the pointer; §1.3 gains any
   new DEF rows; §2.4 gains the Claude Code roster mapping.
4. `CLAUDE.md` — the model-facing contract: halt-not-improvise, lane rules, read
   discipline, the pointer to `PROGRESS.md`, the pointer to `docs/agents/`.
5. `START_HERE.md` — the human-facing cockpit card.
6. `README.md` (currently 16 lines) — what v1.0 is, what it is not, how to run it.
7. `CHANGELOG.md` — one phase-level entry per phase, not per block.
8. `docs/history/` — the superseded checklists and plans, bannered.
9. `THIRD-PARTY-NOTICES` — license pass for anything the LLM layer and the UI added.
10. Tag `v1.0-slice`; final push watched per RC-2.

---

## 14. Block schedule — the authoritative work list for the slice

This table replaces `MILESTONE_2_MASTER_OUTLINE.md` §4.1 for the slice. It is mirrored
into `PROGRESS.md` once P0-C lands; until then, this table is authoritative.
`L` = lane. Size: S = 1 session, M = 2–3, L = 4+.

### Phase 0 — Unblock and de-ritualize (7 sessions)

| Block | L | Size | Scope | Exit proof |
|---|---|---|---|---|
| **P0-A** | L4 | S | Hook interpreter smoke test; fix `docs/agents/issue-tracker.md` to "Other"; `.gitignore` gaps (`*.db`, `*-wal`, `*-shm`, `.ruff_cache/`, `.claude/settings.local.json`); commit + push the untracked docs **and the ahead-1 commit `3d8a379`**; open/watch/close the ledger | Green run; `ahead 1` clean per RC-4; a hook demonstrably fired |
| **P0-B** | L4 | M | `scripts/close-block.ps1` + `write-evidence.ps1` + `board.ps1`. Repair the ledger corruption at lines 181–223 **before** any script appends to it | One block closed end-to-end by the script |
| **P0-C** | L4 | M | `.claude/settings.json` (SessionStart only → warn-only → blocking, **one guard at a time**); `PROGRESS.md` + `-Check` seeded with the `partial:` marker; `CLAUDE.md` | Each guard passes a legitimate command before the next is added |
| **P0-D** | PLAN | S | Decision `0017` — Bit9 descope, `V1-DESCOPE-nn` register, seam rules §3.3, `STRICT_STATIC_VIOLATIONS` skeleton | `0017` committed; M1-J struck |
| **P0-E** | PLAN | S | **Decision `0018` — UI substrate.** D-D is ratified (§5.3); this block records it: HTML page served by FastAPI for v1.0, WPF deferred to v1.1, the frozen `contracts/openapi.json` envelopes are the shared surface so v1.1 costs no rework | `0018` committed |
| **P0-F** | L4 | S | **Commit a real 20–50 POU TwinCAT project** as `testdata/project/` (synthesized or licence-cleared) | A real corpus exists to ingest |
| **P0-G** | L4 | S | **DEF-19 fix + CI path-gating** (§5.3). Root-cause fix *and* path scoping, with the skipped-frontend-job case proven. Closes on local proof (decision `0019`) — the ≥2-consecutive-green-run confirmation is a standing obligation, not a closure gate, while cloud pushes are off. Also would close the OPEN `W5-D2 push 1` ledger entry, once cloud pushes resume | `ci.yml` fix locally verified (YAML validity, preflight green); a Python-only commit's skipped-C#-leg logic traced through and documented |

**P0-F is not optional.** Step one of the journey is "point at a TwinCAT project" and
there is nothing to point at. A graph browser rendering five nodes does not
demonstrate a code-graph product, and this corpus is also your only honest signal on
ingest performance and graph usefulness.

**P0-G's proof mechanism was redefined 2026-08-12** — see
`docs/decisions/0019-local-only-verification.md`. GitHub Actions storage is
structurally full for the project's duration, so cloud pushes are off by decision, not
a short pause; §5.3 below and the row above still describe the original "≥2
consecutive green runs" design, which remains correct for whenever cloud pushes
resume, but no longer gates this block's own closure. *(Pushes resumed 2026-08-17,
decision `0050`; the ≥2-green confirmation is live again as a standing obligation.)*

### Phase 1 — Ingest is real (7 sessions)

| Block | L | Size | Scope | Exit proof |
|---|---|---|---|---|
| **P1-A** | PLAN | S | **Amend `0016`** — the two undetermined items. Recommended resolution: authorise a read-only `store.aliases_for_file()` (`idx_aliases_node` already indexes exactly this) **and** have the builder *return* warnings in a `BuildResult` that the ingest caller persists. Run a probe fan-out first | `0016` amended; W5-F unblocked |
| **P1-B** | L1 | S | **Schema-gap diff** — the ten `contracts/` schemas vs the journey's actual payloads. 19 `additionalProperties: false` are pinned by `test_models_contract_parity.py`; any needed field is a **contract change**. Produce one deliberate contract-change block, do not discover this inside `/generate` | Gap list written; contract-change block scheduled |
| **P1-C** | L1 | M | W5-F Tasks 3–4 — `builder.py`, two-phase resolution, the DEF-23 store-seam test with **real** parser output | Builder tests green; DEF-23 closed |
| **P1-D** | L1 | S | `incremental.py` — content-hash change detection | Re-index-then-recompute proven |
| **P1-E** | PLAN | M | **W7-PRE — HTTP envelope freeze.** The keystone. Smaller than planned (`openapi.json` already declares all 15 paths) but the parity test makes it exact | Envelopes frozen; parity test green |
| **P1-F** | L1 | M | W7-A — real `/ingest` through the executor; wire `/graph/*` to the store (currently hardcoded empty) | `POST /ingest` on `testdata/project/` completes; `/graph/query` returns store-backed nodes |
| **P1-G** | L2 | S | UI lane starts: a single page served by FastAPI at `/ui`, built **against the frozen contract and static JSON fixtures**, permanently — never waiting on real payloads | The page loads a fixture graph in a browser |

### Phase 2 — Context + LLM (6 sessions)

| Block | L | Size | Scope | Exit proof |
|---|---|---|---|---|
| **P2-A** | L3 | M | `backend/app/llm/provider.py` — OpenAI-compatible + Anthropic, one model profile. **Token counting behind `provider.count_tokens()`** so the `chars/3.5` estimator is one implementation, not a schema commitment | Provider tests green against the mock |
| **P2-B** | L1 | M | W7-B — Context Budget Manager core + `/context/preview`: per-category budgets, stable-prefix ordering, greedy fill on AST boundaries, honest `included`/`excluded` | Budget respected; preview honest |
| **P2-C** | L3 | S | `backend/prompts/generate_st.md` versioned template; structured-output validation + 2 bounded retries | Invalid-JSON path exercised |
| **P2-D** | L3 | M | `/generate` through the executor, **non-streaming first** — streaming is a Phase-3 luxury | Schema-valid ST from a graph-selected context |
| **P2-E** | L1 | M | **The generated-text → `EditKey` bridge** (§5.2). The most under-estimated block in this plan | Generated ST rewraps into a `.TcPOU` |
| **P2-F** | L1 | S | **Unified-diff endpoint** (§5.2) | Diff payload returned and schema-valid |

**P2-E exit proof is the phase gate:** a scripted call produces schema-valid ST and a
one-hunk `.TcPOU` rewrap with GUIDs intact, proven by test, with no UI involved.

### Phase 3 — The driveable surface (4 sessions)

| Block | L | Size | Scope | Exit proof |
|---|---|---|---|---|
| **P3-A** | L2 | S | Workspace pane: project-path field, ingest trigger, job-progress polling against `/jobs/{job_id}` | Ingest driven from the browser |
| **P3-B** | L2 | M | Browse pane: file/POU tree, node inspector, **line-map click-through showing the true `.TcPOU` line**. Graph view via **Cytoscape.js** if time allows; a flat list is the acceptable fallback | Click resolves to the correct original XML line |
| **P3-C** | L2 | S | Prompt box, `<pre>` diff view, Apply button, `ErrorEnvelope` → readable messages (SWEEP-A) | A human clicks the whole journey |

**Substrate constraints for Phase 3.** Serve the page from FastAPI on the existing
authenticated localhost origin — no separate web server, no separate port, no new
auth path. **Vendor every asset**; no CDN, because §1 offline-first is not descoped.
Plain HTML + JavaScript; no build step, no bundler, no `npm` in the repository. This
keeps the page inside the existing packaging story and keeps v1.1's WPF client
building against the identical frozen envelopes.

### Phase 4 — Demo and record (1 session)

| Block | L | Size | Scope | Exit proof |
|---|---|---|---|---|
| **P4-A** | L4 | S | Rehearsal on a **clean clone**, twice | Journey runs twice, `.TcPOU` diff is one hunk with GUIDs intact |
| **P4-B** | L4 | S | Licence pass; `THIRD-PARTY-NOTICES` | NOTICES current |
| **P4-C** | PLAN | M | §13 — Blueprint V2.5, `0017`/`0018`, outline split, `CLAUDE.md`, `START_HERE.md`, `README.md`, `CHANGELOG.md`, `docs/history/`, tag `v1.0-slice` | Everything committed, final run watched |

### Cut from v1.0 — recorded, not deleted

`W5-G` (network_exchange) · `W5-H.b` (pagerank — degree ordering suffices for v1
context selection) · `W5-I` (two-project fixture, criterion 7) · `W6-A` (tree-sitter
C++/C#/SQL) · `W6-C` (QuickScript + InTouch) · `W6-D` (malformed std-language
fixtures) · `W7-C` (CI perf smoke) · `W8-A`/`W8-B` (SkiaSharp canvas — **the single
largest saving**) · `SWEEP-B` (generated C# client — hand-write ~6 DTOs instead) ·
`W9-A` (full 8-criterion drill — one demo drill instead) · **`M1-J`** (dropped with the
Bit9 descope) · all of M4 · EBRM.

`SWEEP-B` and `W8-C` are **cut outright, not reshaped**, now that D-D is decided: with
no WPF client in v1.0 there is no generated C# client to produce and no XAML shell to
write. The C# solution stays in the repository, still builds, and is **frozen** for the
slice — no block writes to `frontend/**`. `SWEEP-A` (`ErrorEnvelope` → readable
messages) survives, relocated into the HTML page at P3-C.

`W6-B(a)` (DEF-17b PyInstaller bundle) is **deferred, not cut** — it is packaging
correctness, not Bit9, and it fires the moment a grammar is first imported.

---

## 15. Amendments this plan makes to existing governance

1. **§4.1 of the outline is superseded** by §14 above for the slice. §4.2's scheduling
   constraints still bind, in particular *only one ingest-touching session at a time*
   — now enforced mechanically (§4.4).
2. **§7.10 RC-1…RC-4 are unchanged in substance** and gain mechanical enforcement
   (§6.1). RC-4's `ahead 1` terminal state is asserted by the Stop check.
3. **§7.11 is unchanged.** `docs/plans/**` remains Staging; this file is Durable;
   `HANDOFF_TO_ACT.md` remains Transient and becomes generated.
4. **§2.1's stage shorthand is retained** as the `lane` field vocabulary, and mapped to
   Claude Code models in §11.2.
5. **The halt rule is amended** per §6.4 (D-F) — the only governance *relaxation* in
   this plan, and it is paired with a mechanical guard.
6. **`HANDOFF_TO_PLAN.md` is retired** at P0-C, its content derived instead.

> **Items 3 and 6 corrected — 2026-08-12, block `P0-K` (commit `41ac8b8`).** Item 6 named
> the wrong block: the retirement was scoped to its own block and executed at **P0-K**,
> not P0-C, which shipped the `-Check` hardening and the Stop guard. Item 3 no longer
> holds either — the Transient class is now **empty**, because `HANDOFF_TO_ACT.md` was
> deleted rather than generated (§7.3 annotation). The other two claims in item 3 are
> still true: `docs/plans/**` remains Staging and this file remains Durable.
