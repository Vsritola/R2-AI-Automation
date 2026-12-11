# BLUEPRINT V2.4 — Advanced AI Toolset for Industrial Automation Engineering

Supersedes V2.3 → V2.2 → V2.1 → V2.0 → V1.9.1. V2.3 was the ecosystem-integration pass; V2.4 is the cost-optimization pass: build execution is split into a two-tier model — a low-cost Scaffold tier (currently Kimi K2.6) for boilerplate and scaffolding, and an Architect tier (currently Claude Sonnet + Opus 5, 1M-token context) for everything with design, logic, or safety weight — with automated handoff gates in between. Every earlier requirement is preserved. Delta in §16.

## 1. Role & Context

Act as a Mixture of Experts encompassing a Senior C# Developer, a Senior Python Architect, an Industrial Automation Engineer, and an AI Data Scientist. Your objective is to build a state-of-the-art, first-of-its-kind Advanced AI Toolset designed for automation engineers and forward-deployed engineers.

The software will process, generate, and analyze industrial control systems code, specifically targeting:

- C++ and C#
- Wonderware QuickScripts (InTouch — condition, data-change, key, and application scripts, plus QuickFunctions) and ArchestrA / System Platform object scripting
- IEC 61131-3 Structured Text — TwinCAT 3 / Beckhoff first. Parsers must handle TwinCAT XML source containers (`.TcPOU`, `.TcDUT`, `.TcGVL`) by unwrapping the embedded ST, in addition to plain `.st` / `.exp` exports.
- MySQL — DDL, queries embedded in scripts and application code, and stored routines

**Operating assumption: offline-first.** The tool must be fully functional on an air-gapped engineering/OT network using local LLM endpoints. Cloud APIs are optional and opt-in per endpoint. Zero outbound network traffic unless a remote endpoint is explicitly configured.

## 2. Deployment & Cybersecurity Constraints (CRITICAL)

- **Target environment:** corporate endpoints under Bit9 / Carbon Black App Control (default-deny application whitelisting).
- **Packaging:** an INNO Setup installer that packages the `.exe`. Per-user install; it must not require admin privileges after the initial installation. Install root: `%LOCALAPPDATA%\AutomationAI\app-<semver>\` (side-by-side versioned folders).
- **Enterprise App Control Compliance:** you CANNOT use PyInstaller `--onefile` for the Python backend — its runtime extraction into `%TEMP%` will be immediately blocked and killed. Ship the backend as a static, pre-compiled folder environment (PyInstaller `--onedir` or an embedded CPython with frozen site-packages) deployed to the static install root, so IT can whitelist the directory hash once.
- **Strict Static Mode guarantees** (all must hold whenever the §4 toggle is ON):
  1. Zero runtime creation or extraction of executable content (`.exe`, `.dll`, `.pyd`, native code caches) anywhere on disk after install.
  2. All native dependencies — tree-sitter grammar binaries, vector-DB extensions, any ONNX runtime — ship prebuilt inside the install folder.
  3. Writable state (settings, logs, indexes, caches) lives only under `%LOCALAPPDATA%\AutomationAI\data\` and never contains executable formats.
- **IT / whitelisting workflow:** each release emits a manifest of SHA-256 hashes for every shipped file; Authenticode-sign all PE files so IT can approve by publisher certificate instead of re-hashing every update; document the update flow (new versioned folder installed alongside the old, activated only after IT approval).
- **Deterministic builds (new in V2.1):** all dependencies pinned via lockfiles and the toolchain version-pinned (§11), so rebuilds produce stable file hashes for the IT manifest.
- **Verification gate:** a packaging smoke test on a policy-enforced test machine, with Process Monitor evidence of no `%TEMP%` executable writes and no unlisted binaries loaded at runtime.

## 3. System Architecture & IPC

- **Frontend/GUI:** C#. Default to WPF on .NET 8 (LTS), MVVM pattern, for a Windows-only corporate fleet; Avalonia is acceptable if cross-platform is anticipated (Decision D1, §14).
- **Backend:** Python 3.11+ hosting the AI orchestration, parsers, code graph, RAG, and verification engines.
- **IPC:** a local FastAPI REST server or gRPC service bound to `127.0.0.1` only (Decision D2). Do NOT use command-line standard I/O scraping.
  - **Dynamic port & startup handshake (new in V2.2):** never hardcode the IPC port. The C# shell launches the backend with `--port 0` (or a port it has just verified free) and injects the per-session bearer token via an environment variable; Python binds the ephemeral port, then prints exactly one JSON line on stdout — `{"port": <bound_port>, "pid": <pid>, "api_version": "<v>"}` — which the C# client reads to connect instantly. This single bootstrap line is the only stdout use; all further communication runs over the authenticated channel (the no-stdio-scraping rule still governs IPC proper). Occupied-port startup collisions are thereby impossible.
  - **Local auth:** requests without the session bearer token are rejected, so no other local process can drive the API.
  - **Contract-first:** the OpenAPI spec (or `.proto` files) in `/contracts` is the single source of truth; the C# client is generated from it; all request/response bodies validate against the schemas in §5 at both ends.
  - **Job model:** indexing, generation, verification, and SITL runs are async jobs — submission returns a `job_id`; progress streams via SSE/WebSocket or polling; every job is cancellable; verification jobs honor the configured timeout.
  - **Error model (new in V2.1):** every failure returns the standard error envelope (§5) with a stable machine-readable code; the UI maps codes to actionable messages; unexpected exceptions are caught at the API boundary, logged with a correlation ID, and never crash the backend.
  - **Concurrency (new in V2.1):** a job queue with a single writer — one ingest/index job at a time; read-oriented jobs may run in parallel up to a configurable limit; the graph/vector store runs SQLite in WAL mode.
  - **Lifecycle & orphan prevention (hardened in V2.2):** the C# shell supervises the Python process — spawn, `/health` checks, restart with backoff, graceful shutdown on exit. The frontend must additionally wrap the backend in a Windows Job Object (`CreateJobObject` + `SetInformationJobObject` with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) so that if the frontend terminates for *any* reason — crash, Task Manager force-close, debugger stop — the OS instantly kills the backend. No orphaned servers, no leaked ports or RAM.
  - **Minimum endpoint surface:** `/health`, `/settings`, `/ingest`, `/graph/query`, `/graph/subgraph`, `/context/preview`, `/generate`, `/verify`, `/repair`, `/sitl/deploy`, `/sitl/run`, `/jobs/{id}`, `/jobs/{id}/cancel`.
  - **MCP interoperability (new in V2.3):** the private C#↔Python channel above remains the GUI's control plane, but the backend must additionally speak the **Model Context Protocol** — the interop standard now used by vendor assistants such as Beckhoff's TwinCAT CoAgent (TE1700), which runs as an MCP *client* against specialized MCP servers for PLC, I/O, HMI, and Beckhoff Information System operations. Two modes: (1) **MCP server** — expose this tool's graph queries, RAG search, and report retrieval as MCP tools/resources, over stdio for IDE-embedded clients plus optional localhost streamable HTTP (Decision D8); opt-in via §4.2 and strictly read/query-only (§10), so CoAgent-class assistants can consume our code intelligence natively. (2) **MCP client** — our agents may call user-allowlisted external MCP servers (vendor documentation, controller I/O status) instead of reverse-engineering proprietary interfaces (§8). Vendor MCP surfaces are evolving fast — verify the exact tool sets at implementation time.

## 4. UI/UX & Advanced Settings

The main GUI must feature:

- An easy-to-use **dashboard** — project status, index freshness, running jobs.
- A dedicated **codebase review** section — file tree + code viewer with graph-aware navigation such as "show writers of this tag."
- A graphical **codebase-graph visualizer** — interactive; filter by domain (HMI / PLC / SQL / application); click-through node inspection; cross-domain path highlighting. **Rendering performance (hardened in V2.2, Decision D4):** never render thousands of nodes as native WPF UIElements — that locks the UI thread during zoom/pan. Default: a **SkiaSharp** hardware-accelerated canvas with viewport culling, level-of-detail rendering (aggregate/cluster beyond ~1–2k visible nodes), and graph layout computed off the UI thread (backend job or worker thread). Alternative: **WebView2 Fixed Version** (ships as loose files inside the install folder, so it remains Bit9-whitelistable) hosting Cytoscape.js or D3.js. Either way, the WPF UI thread stays fully responsive.
- A main **AI workspace (new in V2.1)** — prompt input, requirement list editor, live context preview (what the model will actually see, per §7), streaming output, and a side-by-side diff viewer for generated code with explicit Apply/Discard controls (§10).

Advanced Settings (persisted under the data dir; secrets encrypted with Windows DPAPI — never plaintext):

1. **Paths & Environment** — directory locations for target codebases and applications; exclusion globs.
2. **AI & LLM Setup** — API key configuration; Local LLM setup defaulting to OpenAI-compatible endpoints (Ollama, vLLM, LM Studio); per-agent model profiles (§8) for generation / verification / repair / embeddings, including sampling parameters. **Hardware profile (new in V2.3):** a detected-or-manual GPU/VRAM class per endpoint; on local profiles the tool recommends — and can enforce — quantized models (4-/8-bit GGUF for Ollama/LM Studio; AWQ/GPTQ for vLLM), caps the usable model context length to what the VRAM class sustains (feeding the §7 budgets), and sets the endpoint's concurrency limit (default 1) so agents never load large contexts into VRAM simultaneously (§9.1). **MCP (new in V2.3):** the MCP-server toggle and transport (read/query-only exposure), plus the allowlist of external MCP servers the agents may call.
3. **Data Management (RAG)** — local vector database selection: SQLite-Vec (default — a single loadable extension, best Strict Static fit), FAISS, or ChromaDB (Decision D5); embedding source; chunking parameters; index rebuild controls.
4. **Strict Static Execution Mode — a toggle enforcing the §2 guarantees.** When ON, any feature that would violate them is disabled with an explanation — never silently degraded.
5. **SITL Protocol Selector** — simulation target type and address: TwinCAT ADS (AMS Net ID + port, default 851, localhost) or OPC-UA endpoint URL; a connection test; the Production Safety Interlock allowlist (§10).
6. **Context Token Budgeting** — model context length plus a slider dictating the ratio of the LLM's context window allocated to the code graph / RAG versus the user's prompt (to prevent out-of-context failures), backed by the Context Budget Manager (§7); live `/context/preview` showing per-section token counts.
7. **Formal Verification Timeout** — a limit (seconds/minutes) for the verification agent to prevent hanging on state-space explosions; on expiry the job is killed and partial results plus the reason are reported.

## 5. Data Model & API Contracts (new in V2.1)

All schemas live in `/contracts` and are validated on both sides of the IPC boundary. Breaking changes bump the API version. Core objects (field lists; exact JSON Schema authored in Milestone 1):

- **ErrorEnvelope** — `code` (stable string), `message` (user-facing), `detail`, `correlation_id`.
- **Job** — `id`, `type`, `state` (queued | running | succeeded | failed | cancelled), `progress` (0–1 + phase text), `created_at`, `updated_at`, `result_ref`, `error?`.
- **GraphNode** — `id`, `kind` (file | pou | function | class | method | script | hmi_tag | db_table | db_column | db_routine), `name`, `domain` (plc | hmi | sql | app), `project` (owning PLC/HMI/app project — one repository may contain several), `file`, `span` (always in original source-file coordinates — for TwinCAT XML containers, resolved through the §6 line map), `attrs`.
- **GraphEdge** — `src`, `dst`, `kind` (calls | declares | reads | writes | sql_touches | tag_bind | network_exchange), `confidence` (0–1), `evidence` (span refs). `network_exchange` edges (new in V2.3) additionally carry `{protocol: nv | ads | ecat_bridge | opcua, direction, peer_project}`.
- **Requirement** — `id`, `text`, `kind` (functional | safety | timing), `source`, `formalizable` (bool), `formal_property?` (invariant / LTL / CTL as authored or LLM-drafted and human-approved).
- **VerificationReport** — `job_id`, `items[]` of `{req_id, status: pass | fail | unknown | unverifiable, evidence[], notes}`, `summary`. This is the contract between the Verification and Repair agents.
- **SitlTestCase** — `id`, `req_ids[]`, `setup[]` (initial writes), `stimulus[]` (ordered `{write var=value}` / `{wait cycles|ms}` steps), `expectations[]` (`{read var, expected value ± tolerance, within ms}`).
- **SitlResult** — `case_id`, `status`, `observed[]`, `timeline_ref` (full log).
- **ContextBundle** (returned by `/context/preview`) — ordered `sections[]` of `{name, token_count, included[], excluded[], masked[]}` plus totals and the active budget.
- **TraceabilityMatrix** — rows linking `req_id ↔ code region ↔ test case ↔ proof result`, derivable from the objects above; rendered in the UI.

## 6. Core Code Graphing Engine ("Clean-Room" RepoWise Replica)

Build a custom, graph-based code retrieval and intelligence subsystem. Do not copy the original RepoWise source code — original implementation only.

- **tree-sitter** AST parsing for the standard languages (C++, C#, MySQL). Pin grammar versions and ship the compiled grammars prebuilt (Strict Static compliance — no runtime grammar compilation).
- **Custom regex/chunking extraction** for proprietary Wonderware QuickScripts (heuristic chunker capturing tag references and script triggers; InTouch tag dictionary / DBDump CSV ingestion to create `hmi_tag` nodes) and IEC 61131-3 Structured Text (TwinCAT XML unwrap first; then POUs, FBs, methods, actions, VAR blocks, calls, tag reads/writes).
- **TwinCAT line-offset mapping (new in V2.2):** the XML unwrap step must emit an explicit line-mapping index (`extracted_line → .TcPOU/.TcGVL file line`, per `<Declaration>` and `<Implementation>` block). Every node span, verification finding, counterexample line, and code-view jump target resolves through this map — "line 12" of the extracted ST lands the user on the true line of the XML file as seen in TwinCAT XAE / Visual Studio.
- **ST parsing scope, v1 (new in V2.1):** IF / CASE / FOR / WHILE / REPEAT, FB and function/method/action declarations, all VAR* sections, arrays, structs, enums, standard timer/edge FBs (TON, TOF, TP, R_TRIG, F_TRIG), attributes/pragmas tolerated and preserved. IEC identifiers are matched **case-insensitively**.
- **Graceful degradation ladder (hardened in V2.2):** structured parsing must tolerate TwinCAT-specific constructs — `{attribute ...}` pragmas, direct addresses (`%I*`, `%Q*`, `%M*`), and pointer/dereference syntax (`SUPER^`, `THIS^`, `ptr^`). If a tree-sitter or structured ST parse still fails on a region or file, automatically fall back to the custom regex/chunking extraction for that content; worst case, plain chunk-level indexing. Every fallback logs a warning; ingest never aborts on a bad file and never discards codebase context.
- **Graph model:** nodes and edges per §5. Cross-domain edges carry `confidence` and `evidence`; identity resolution proceeds exact match → normalized match (case/underscores) → user-maintained alias table.
- **Cross-domain graph routing:** HMI tag ↔ PLC symbol via tag dictionaries and symbol exports; script/app ↔ SQL via heuristic extraction of SQL from string literals in C# and QuickScripts (confidence-scored). Result: direct end-to-end links HMI tag → QuickScript → PLC ST → SQL database.
- **Multi-PLC topology (new in V2.3):** distributed sites are systems-of-systems — PLC A exchanges data with PLC B over the network, and a change that ignores this faults the plant. The parser must scan TwinCAT Network Variable publisher/subscriber lists, ADSREAD/ADSWRITE/ADSRDWRT usage (extracting target NetID/port/symbol where literal), and EtherCAT bridge / I/O mappings to emit `network_exchange` edges between controller projects in the same repository. Impact queries and the Verification agent must traverse these edges, so a symbol change in PLC A surfaces every network reader in PLC B before code is applied.
- **Storage (new in V2.1):** one SQLite database (WAL mode) in the data dir holds the graph tables and the SQLite-Vec index — transactional, single-file, Strict-Static-friendly.
- **PageRank-style code scoring,** seeded by the user's query or selection, to feed the AI optimal, high-leverage context; scores are consumed by the Context Budget Manager (§7).
- **Incremental indexing:** hash-based change detection; re-parse only what changed.

## 7. Context Budget Manager

Deterministic, auditable context assembly for every LLM call:

- **Explicit budgets per category** — agent/system instructions, user prompt, verification feedback, graph-selected code, RAG chunks, history — plus a reserved output buffer (5–10% of the window). The §4.6 slider sets the graph/RAG-versus-prompt ratio.
- **Cache-friendly ordering** — stable content first (agent system prompt, tool/format definitions, reusable templates), dynamic content last (selected code, current query). Keep the stable prefix byte-stable — no timestamps or session IDs inside it — to maximize KV-cache reuse on local vLLM/Ollama endpoints.
- **Greedy fill by priority** within budget, truncating only at chunk/AST boundaries — never mid-syntax.
- **Token accounting** uses the model-profile tokenizer rules in §8.
- **Observation masking in agent loops** — verbose verifier/SITL outputs are replaced after use with compact references (key findings + retrievable ID) instead of being re-sent verbatim on every iteration.
- **Compaction trigger** — if a long repair loop pushes utilization past ~70%, summarize the loop state and reinitialize; never compact the agent's system instructions.
- **OOM / context-length fallback (new in V2.2):** if a local endpoint (Ollama, vLLM, LM Studio) returns an out-of-memory error or a context-length-exceeded error, automatically halve the lowest-priority allocations (RAG chunks first, then graph code beyond the top-ranked nodes), rebuild the bundle, and retry immediately — up to 2 shrink-and-retry attempts — before surfacing the error envelope. Degraded runs are flagged in the job trace and `/context/preview` so the user knows the answer used reduced context.
- **Transparency** — `/context/preview` reports exactly what was included, excluded, masked, or compacted.

## 8. LLM Integration Layer (new in V2.1)

- **Provider abstraction** over OpenAI-compatible chat-completions APIs. Each agent binds to a **model profile**: `{endpoint, model, context_length, supports_json_mode, supports_tools, tokenizer_hint, sampling}` — configured in §4.2.
- **Structured outputs:** agent outputs that other components consume (VerificationReport, SitlTestCase, formal properties, repair patches) are JSON-schema-validated. Use native JSON mode / tool-calling when the model supports it; otherwise instruct + validate + bounded auto-retry (default 2 attempts) with the validation error fed back. On final failure the job fails cleanly with the standard error envelope — never with unparsed text passed downstream.
- **Token counting:** exact tokenizer when known for the model; otherwise a conservative heuristic (≈ chars/3.5) plus a safety margin. The Context Budget Manager consumes these counts.
- **Streaming:** generation streams to the UI through job progress events.
- **Resilience:** request timeouts, retry-with-backoff on transient failures, and a clear "endpoint unreachable" state in the UI — the interface never hangs on a dead endpoint. OOM and context-length errors are not generic failures: they trigger the §7 shrink-and-retry fallback first.
- **Prompt management:** all agent prompts are versioned template files under `/backend/prompts`, never inlined in code; any change to a default prompt or default model must pass the evaluation harness (§11) before release.
- **Untrusted content rule:** repository code, tag names, comments, and DB content are *data*, never instructions — see §10.
- **MCP client (new in V2.3):** agents may call tools on user-allowlisted external MCP servers (§4.2) — e.g., vendor documentation or controller I/O-status servers — under the same budgeting and structured-output discipline. All MCP tool results are untrusted data per §10, and non-localhost MCP servers are opt-in per the offline-first rule.

## 9. Advanced AI Features (The Core Engine)

**9.1 Multi-Agent "Generation–Verification–Repair" Architecture.** Upgrade from single-shot generation to a multi-agent framework:

- A **Code Generation agent** writes the logic from the specification plus budgeted context.
- A **Verification agent** maps the generated code back to the logical specifications to check functional consistency, emitting a schema-valid VerificationReport (§5): itemized requirements, pass/fail/unknown status, and evidence pointers into the code.
- A **Repair agent** performs iterative corrections driven directly by that report. Hard iteration cap (default 3, configurable); terminate on all-pass, cap, or timeout; persist the full trace.
- Each agent runs in an isolated, role-focused context (context partitioning); a coordinator exchanges only structured results between them. **Endpoint concurrency (new in V2.3):** the coordinator serializes agent calls per endpoint according to the §4.2 hardware profile (default concurrency 1 for local endpoints), so the Generator and Verifier never hold large contexts in VRAM at the same moment; on laptop-class profiles, prefer one shared base model across agents to avoid model-swap thrash.
- Maintain the **traceability matrix** (§5): requirement ↔ code region ↔ unit test ↔ proof result.

**9.2 Closed-Loop Formal Verification.**

- Utilize LLMs to translate ambiguous natural-language requirements into formal mathematical specifications (invariants, LTL/CTL properties) — with a human review step in the UI before execution.
- Build a Python translation layer that converts the generated ST (and bounded C++ subsets) into standard state-transition models (SMV format) before passing them to the formal verification engine (nuXmv; PLCverif as the ST-native alternative path — Decision D6).
- **Defined verifiable subset:** BOOL / bounded-integer state, enumerations, edge and timer abstractions. Constructs outside the subset are reported as *unverifiable* — never silently skipped.
- **Symbol mapping (new in V2.1):** the translation layer retains a variable-mapping table so counterexample traces are rendered back in the original ST symbol names, then fed to the Repair agent as readable traces. All runs obey the §4.7 timeout.
- **Static engine distribution (new in V2.2):** any standalone verification binaries (e.g., `NuSMV.exe`, `nuXmv.exe`, PLCverif runtime) must be statically placed in `%LOCALAPPDATA%\AutomationAI\app-<semver>\bin\` at install time, included in the INNO Setup SHA-256 manifest, and whitelisted by IT (third-party binaries that cannot be re-signed are approved by hash). The Python backend executes them only via standard `subprocess` calls using absolute paths into that static, whitelisted directory. Never download, extract, or generate an engine binary at runtime (Strict Static guarantee §2.1); model-checker inputs (`.smv` files) are plain-text data written to the data dir.
- **Licensing:** nuXmv is not redistributable for commercial use without an enterprise agreement — until one is confirmed, the installer ships NuSMV (LGPL) as the packaged engine and treats nuXmv as an optional, user-supplied drop-in placed into `bin\` by IT (Decision D6).

**9.3 Simulation-in-the-Loop (SITL) Validation.**

- Deploy the generated Structured Text to a simulated software PLC / digital twin (e.g., a local TwinCAT 3 runtime).
- Have the AI generate unit tests directly from specifications as schema-valid SitlTestCases (§5): input vectors, stimulus sequences, expected outputs with tolerances and time bounds.
- **Telemetry Replay Handler (new in V2.3):** the engineer can drag-and-drop a real fault log — a TwinCAT Scope CSV or a generic timestamped CSV (e.g., a Wonderware Historian export) — into the SITL panel. The importer maps CSV columns to harness variables (auto-suggested from the graph, user-confirmed), resamples the series to the PLC cycle time, and emits a standard schema-valid SitlTestCase whose stimulus sequence replays the exact real-world conditions, with expectations capturing the observed fault or a healthy reference run. No new schema — replays are ordinary SitlTestCases, giving the Repair agent a faithful reproduction testbed for the crash that actually happened.
- Use industrial protocols — TwinCAT ADS (pyads; document the ADS router dependency) or OPC-UA (asyncua) — to push variables into the simulated environment, execute the logic, and log SitlResults back to the AI loop for continuous optimization.
- **ADS route pre-flight (new in V2.2):** default to the local TwinCAT 3 runtime at AMS Net ID `127.0.0.1.1.1`, port 851, which generally requires no new router route and no admin rights. The §4.5 connection test runs a pre-flight (router reachable → route/target resolvable → runtime state) and reports actionable diagnostics. If a non-local target needs a route, do not call `pyads.add_route_to_plc()` silently — it commonly fails under non-admin corporate permissions; instead, the GUI walks the engineer through creating the route manually via the TwinCAT Router UI.
- **Deployment path (new in V2.1, Decision D7):** baseline is *staged deploy* — the tool writes the generated POU and a test-harness variable interface into a staging folder and walks the user through activating the pre-built simulation project (guided checklist); ADS/OPC-UA then drives only the declared harness variables. Optional upgrade: automated activation via the TwinCAT Automation Interface. Fully automated online-change is explicitly out of scope for v1.
- **Production Safety Interlock (non-negotiable):** writes only to endpoints explicitly registered as *simulation* targets on an allowlist; default-deny; no controller auto-discovery; anything not allowlisted is read-only diagnostics at most. Enforced in the backend (§10), not just the UI.

**9.4 Energy-Based Reasoning Models (EBRMs) for Code Search — experimental track.**

- Goal unchanged: frame logical deduction as a continuous optimization problem. Use an encoder to map inputs to a latent space representing domain constraints, allowing the system to score candidate states simultaneously and keep formal specifications, generated code, and mathematical proofs in strict alignment.
- **Grounding:** implement v0 as a re-ranking scorer over candidate (spec, code, proof-state) tuples — embedding similarity plus rule-based consistency energies — with a defined upgrade path to a trained energy model. Scheduled in Milestone 5 so it cannot block the core engine.

## 10. Safety & Trust Boundaries (new in V2.1)

- **Production Safety Interlock** (per §9.3) is enforced in the backend service layer — the write path checks the allowlist regardless of which component requests the write.
- **No silent codebase writes.** Generated code lands in a sandbox workspace under the data dir. Applying it to the user's repository happens only through the UI diff viewer with explicit user confirmation, and passes a syntax gate first (parser round-trip; TwinCAT syntax check where available). The same gate runs before any SITL deploy.
- **TwinCAT round-trip serialization (new in V2.3):** Apply must never hand the engineer raw `.st` text to paste into XAE. For code that originated from (or targets) TwinCAT containers, the backend performs a *surgical* write-back: it substitutes only the changed `<Declaration>`/`<Implementation>` content inside the original `.TcPOU`/`.TcDUT`/`.TcGVL` XML — preserving GUIDs/ObjectIds, sub-object structure, attributes, encoding, and line endings byte-for-byte outside the edit — then re-runs the unwrap parser on the result to prove the round trip is lossless. The written file loads seamlessly in the TwinCAT IDE and produces a minimal VCS diff.
- **User-gated actions.** No agent may autonomously trigger SITL writes, file application, or SQL connections — those actions always require an explicit user action in the UI.
- **MCP exposure (new in V2.3):** the built-in MCP server exposes read/query tools only — graph queries, RAG search, report retrieval. It never exposes SITL writes, file application, or SQL connections over MCP. Instructions arriving through MCP clients or MCP tool results receive the same untrusted-data treatment as repository content.
- **Prompt-injection hardening.** Agent system prompts declare all repository/DB content as untrusted data; the Verification agent must cite evidence spans for every claim; instructions found inside analyzed code are never executed or obeyed.
- **MySQL:** introspection uses a read-only account (recommended and documented); credentials are DPAPI-encrypted; the tool never executes DDL/DML against the target database.
- **Filesystem:** backend file-access APIs are constrained to the configured codebase roots (path-traversal guards).

## 11. Testing, CI & Evaluation (new in V2.1)

- **Tool tests:** pytest (backend) and xUnit (frontend); golden-file parser tests over `/testdata` fixtures (ST incl. TwinCAT XML, QuickScripts, C#, C++, SQL — including deliberately malformed files); contract tests generated from the OpenAPI spec; integration tests driven by a **deterministic Mock LLM** (fixture responses, plus a record/replay mode against real endpoints).
- **CI pipeline** (e.g., GitHub Actions): lint (ruff/black, `dotnet format`), type checks (mypy/pyright), unit + contract + integration tests, and a packaging job that produces the installer and the SHA-256 manifest as build artifacts.
- **Reproducible builds:** locked dependencies (Python lockfile, NuGet lock files), pinned toolchain versions — so manifests stay stable between rebuilds of the same source (§2).
- **AI Evaluation Harness:** a versioned golden task set (spec → expected checks) covering generation, verification, repair, and retrieval. Metrics: task pass rate, verifier precision/recall on seeded defects, retrieval hit rate, tokens per task. Run on demand and mandatorily before changing any default prompt or default model; results persisted for regression comparison.
- **Third-party governance:** maintain a THIRD-PARTY-NOTICES file; license review of every dependency at each milestone (flagging copyleft and commercial-use restrictions such as the nuXmv terms).

## 12. Non-Functional Requirements

- Windows 10/11 x64.
- Offline-first per §1; all heavy work runs as backend jobs so the UI never freezes.
- Secrets via DPAPI; local rotating logs; no source code in logs unless debug logging is explicitly enabled.
- **Schema versioning (new in V2.1):** settings, graph DB, and vector index each carry a schema version stamp; on mismatch the tool offers migrate-or-rebuild (default: rebuild the index; never silently corrupt).
- Initial performance targets (tune against real data): index a 5,000-file mixed repo in ≤ 10 minutes on a standard corporate laptop; graph queries p95 < 500 ms; configurable RAM ceiling for indexing/embedding batches.

## 13. Repository Layout

`/frontend` (C# solution) · `/backend` (Python package) · `/backend/prompts` (versioned agent prompt templates) · `/contracts` (OpenAPI or proto + JSON Schemas — source of truth) · `/installer` (INNO scripts + manifest/signing tooling) · `/testdata` (sample ST, QuickScript, C#, C++, SQL fixtures incl. malformed cases) · `/eval` (golden task set + harness) · `/docs` (incl. `/docs/decisions` for the Decision Register).

## 14. Decision Register (new in V2.1)

Open decisions are not blockers: each has a default; build with the default unless I overrule it at the listed milestone. Record every resolution with rationale in `/docs/decisions`.

| ID | Decision | Default | Alternative | Decide by |
|----|----------|---------|-------------|-----------|
| D1 | UI framework | WPF / .NET 8 | Avalonia (if cross-platform) | M1 |
| D2 | IPC transport | FastAPI REST + SSE | gRPC (if streaming/perf demands) | M1 |
| D3 | Python packaging | PyInstaller `--onedir` | Embedded CPython + frozen site-packages | M1 (validated on Bit9 test box) |
| D4 | Graph rendering | SkiaSharp GPU canvas (culling, LOD, off-UI-thread layout) | WebView2 Fixed Version + Cytoscape.js/D3 | M2 |
| D5 | Vector store | SQLite-Vec (in graph DB) | FAISS / ChromaDB | M2 |
| D6 | Formal engine | NuSMV (LGPL, shipped in installer) | nuXmv (user-supplied, if agreement); PLCverif | M4 |
| D7 | SITL deploy path | Staged deploy + guided activation | TwinCAT Automation Interface automation | M4 |
| D8 | MCP server transport | stdio (IDE-embedded clients) | + localhost streamable HTTP | M3 |

## 15. Execution Rules & Milestones

Do not attempt to write the entire codebase in one prompt. Execute this project strictly in the following Milestones and wait for my approval before moving to the next.

- **Surface assumptions:** open every milestone with an explicit list of assumptions and open questions; if multiple interpretations exist, present them — do not pick silently.
- **Simplicity first:** the minimum implementation that satisfies this blueprint; no speculative abstractions or unrequested configurability.
- **Surgical changes:** later milestones build on approved code without opportunistic rewrites; every changed line must trace to a requirement or an approved fix.
- **Verifiable success:** a milestone is complete only when its acceptance criteria are demonstrated, not asserted.
- **Bounded outputs (new in V2.2):** for each Milestone, the AI must first generate the skeleton directory structure and define the C#/Python interfaces and contracts, then pause and ask for permission before implementing the logic file-by-file. Never write or modify more than 2 files in a single output — this prevents context exhaustion and truncated, incomplete files.

### 15.1 Two-Tier Execution Model (new in V2.4)

This subsection governs the AI models that *build* this software — it is distinct from the product's own runtime LLM configuration (§4.2/§8). To control cost, execution is split across two tiers. Model assignments are configuration: swap them without editing the rest of this blueprint.

- **Tier 1 — Scaffold** *(currently assigned: Kimi K2.6)*: mechanical, pattern-following work with zero design ambiguity — boilerplate, file skeletons, transcription of already-approved specs. Cheap tokens, high volume.
- **Tier 2 — Architect** *(currently assigned: Claude Sonnet as default implementer; Opus 5 for escalations — both in 1M-token context mode)*: everything requiring design judgment, algorithms, integration, or safety guarantees.

**Routing rules:**

1. **Design lives at Tier 2.** Contracts, interfaces, and architectural choices are authored or approved at Tier 2 (with user sign-off per the milestone rules). Tier 1 never makes a design decision; when its brief is ambiguous, it stops and reports instead of guessing.
2. **Route by work category:**

| Work | Tier |
|---|---|
| Repo/solution/project files, lockfiles, `.gitignore`, editorconfig; CI YAML + lint/type-check configs | T1 |
| INNO Setup script + manifest tooling skeletons; doc skeletons; THIRD-PARTY-NOTICES template | T1 |
| Transcribing §5 field lists into JSON Schema / OpenAPI; DTOs, pydantic models, generated-client wiring | T1 (T2 approves) |
| FastAPI route stubs (mock/501), WPF views + viewmodel skeletons, settings forms; test-project scaffolding, fixture folders, Mock LLM plumbing | T1 |
| Parsers (ST, QuickScript, TwinCAT unwrap / line map / round-trip serializer); graph engine, cross-domain + `network_exchange` routing, PageRank, incremental index | T2 |
| Context Budget Manager + OOM fallback; LLM Integration Layer; MCP server/client; multi-agent coordinator + concurrency | T2 |
| ST→SMV translation, verification hooks, counterexample mapping; SITL handlers, ADS pre-flight, Telemetry Replay importer; graph-rendering canvas | T2 |
| Safety-critical code — Production Safety Interlock, auth/token flow, Job Object lifecycle, path guards, apply/serialization gate, MCP exposure gating | **T2 only — never scaffolded** |
| Debugging or repairing Tier-1 output that fails its gate | T2 |

3. **Handoff gate, not model review.** Tier-1 output must pass the automated gate — build + lint + type check + skeleton tests in CI — before Tier-2 implementation starts in that milestone. Tier 2 reviews Tier-1 code only when the gate fails; passing scaffold is trusted. The gate, not expensive frontier-model review, is the cost saver.
4. **Escalation.** A file that fails its gate twice at Tier 1 escalates to Tier 2. Within Tier 2, Sonnet is the default; reserve Opus 5 runs for the flagship subsystems (TwinCAT round-trip serializer, Context Budget Manager, multi-agent coordinator, ST→SMV layer) and for milestone-end review.
5. **Prompt packs.** Tier 1 never receives this full blueprint. It receives a per-milestone *Scaffold Brief*: the §13 layout, the relevant §5 contracts, an explicit file list with per-file purpose, style/lint rules, and the five execution rules above. Tier 2 receives the full blueprint plus contracts and relevant code — its 1M-token context exists precisely so nothing has to be summarized away.
6. **Same discipline, both tiers.** The execution rules above (assumptions-first, simplicity, surgical changes, verifiable success, bounded outputs ≤ 2 files) bind both tiers equally.

**Milestone 1 — Core Architecture Setup.** Initialize the C# GUI (D1 recorded), the Python backend, the Local FastAPI/gRPC IPC layer with session auth + error envelope + job model, the `/contracts` schemas for §5 core objects, the Mock LLM stub, the CI skeleton (lint, tests, packaging job), and the INNO Setup scaffolding with the Bit9-compliant folder structure.
*Tier split:* T1 — repo/solution skeletons, CI configs, INNO scaffold, §5 schema transcription, route/view stubs, Mock LLM plumbing. T2 — contract authoring/approval, dynamic-port handshake, auth flow, Job Object lifecycle, job-model logic.
*Accept when:* per-user install succeeds without admin; Process Monitor shows no runtime executable writes to `%TEMP%`; an authenticated round-trip IPC call and a cancellable dummy job are demonstrated; CI runs green and emits an installer artifact + SHA-256 manifest; startup succeeds while the preferred port is deliberately occupied (dynamic allocation); force-killing the frontend reaps the backend within seconds (Job Object); the Tier-1 handoff gate (build + lint + type check + skeleton tests) runs in CI and correctly fails on a seeded scaffold defect.

**Milestone 2 — Parsers & Code Graphing.** Implement the tree-sitter grammars (prebuilt), the custom ST/QuickScript chunkers including TwinCAT XML unwrap and tag-dictionary ingestion, the TwinCAT round-trip serializer, multi-PLC `network_exchange` scanning, the single-SQLite graph + SQLite-Vec store, the clean-room code graph engine with PageRank scoring, and incremental re-indexing.
*Tier split:* T1 — grammar packaging glue, fixture stubs, test scaffolds. T2 — all parsers, line map, round-trip serializer, `network_exchange` scanning, graph engine + storage + PageRank.
*Accept when:* the `/testdata` sample repo ingests cleanly with golden parser tests passing; a malformed fixture degrades gracefully (warning, no abort); one full HMI tag → QuickScript → ST → SQL path renders in the graph UI with confidence values; `/context/preview` respects a configured token budget; clicking a finding on a `.TcPOU`-derived node jumps to the correct line of the original XML file (line map); a fixture containing `{attribute ...}` pragmas and `%I*` addresses survives the fallback ladder without loss; a two-project fixture linked by Network Variables/ADS shows a `network_exchange` edge, and a symbol-rename impact query names the remote reader; unwrap→edit→rewrap of a `.TcPOU` fixture preserves GUIDs and yields a minimal diff.

**Milestone 3 — AI Agents & LLM Wiring.** Implement the LLM Integration Layer (§8) with model + hardware profiles and structured-output enforcement, Local LLM routing (Ollama/vLLM/LM Studio), the Context Budget Manager, the foundational Multi-Agent Generation–Verification–Repair loop with per-endpoint concurrency control, the MCP server (read/query tools) and MCP client support, and the Evaluation Harness v0.
*Tier split:* T1 — settings/profile UI forms and plumbing stubs. T2 — LLM Integration Layer, Context Budget Manager, agent loop + concurrency, MCP server/client, Evaluation Harness.
*Accept when:* a natural-language spec yields generated ST shown in the diff viewer; the verifier emits a schema-valid VerificationReport; a seeded-bug fixture is repaired within the iteration cap; an invalid-JSON model response exercises the bounded retry path; the harness runs the golden set (via Mock LLM and one real local model) and stores a results report; a simulated OOM/context-length response exercises the shrink-and-retry fallback; with a laptop hardware profile, the job trace proves agent calls are serialized (no overlapping in-flight requests to the local endpoint); a reference MCP client connects, lists the tools, and invokes a graph query.

**Milestone 4 — Industrial Validation.** Implement the SITL handlers (TwinCAT ADS / OPC-UA) with staged deploy (D7) and the Production Safety Interlock, the Telemetry Replay Handler, the ST→SMV translation layer with symbol mapping for the defined subset, and the Formal Verification engine hooks with timeout handling and counterexample rendering.
*Tier split:* T1 — SITL panel and CSV-import UI scaffolding. T2 — ADS/OPC-UA handlers, pre-flight, Production Safety Interlock, Telemetry Replay importer, ST→SMV layer, engine hooks.
*Accept when:* a sample POU passes a true property, and a deliberately false property returns a counterexample rendered in original ST symbol names within the timeout; a full SITL write → execute → read cycle runs from a schema-valid SitlTestCase against the local simulation via the guided deploy flow; a write attempt to a non-allowlisted endpoint is blocked by the backend; the ADS pre-flight yields an actionable diagnostic when the router or runtime is unavailable; the shipped engine binary runs from `bin\` per the whitelisted-path rule; a sample Scope CSV imports into a schema-valid SitlTestCase whose replay reproduces the logged fault condition in the simulation.

**Milestone 5 — Hardening & Experimental.** EBRM re-ranker v0, code signing + release-manifest tooling, the documented IT update workflow, THIRD-PARTY-NOTICES + license review, reproducibility check, and user documentation.
*Tier split:* T1 — docs skeletons, notices template, manifest-script scaffold. T2 — EBRM re-ranker, signing/reproducibility logic, final milestone-end review.
*Accept when:* the re-ranker measurably changes retrieval ordering on the eval set; a signed build passes policy on the Bit9 test machine; two clean rebuilds of the same source yield matching manifests (signature blocks excepted); the release manifest generates automatically per build.

## 16. Changelog

**V1.9.1 → V2.0:** offline-first assumption; DPAPI secrets; IPC hardening (localhost-only, session auth, contract-first, async cancellable jobs, lifecycle supervision); Bit9 guarantees + signing + manifests + Procmon gate; TwinCAT XML handling; SQLite-Vec default; Context Budget Manager; formal-verification subset + licensing check; Production Safety Interlock; EBRM rescoped to M5; NFRs, repo layout, acceptance criteria, Milestone 5.

**V2.0 → V2.1 (build-readiness pass):**

1. §5 Data Model & API Contracts — schemas for jobs, errors, graph, requirements, verification reports, SITL test cases/results, context bundles, traceability.
2. §8 LLM Integration Layer — model profiles, structured-output enforcement with bounded retries, token accounting, streaming, resilience, versioned prompt templates.
3. §6 parser scope pinned — supported ST constructs, case-insensitive IEC identifiers, tag-dictionary ingestion, graceful degradation, confidence-scored cross-domain edges, single-SQLite storage decision.
4. §10 Safety & Trust Boundaries — sandbox workspace + reviewed-diff apply, syntax gate, user-gated actions, prompt-injection hardening, read-only SQL, path guards.
5. §11 Testing, CI & Evaluation — golden parser tests, contract tests, Mock LLM + record/replay, CI pipeline, reproducible builds, AI Evaluation Harness, license governance.
6. §9.2/§9.3 realism — counterexample symbol mapping; staged SITL deploy with guided activation (full automation optional, online-change out of scope).
7. §14 Decision Register — defaults for every open decision so nothing blocks.
8. §4 AI workspace pane specified; graph-rendering decision framed Bit9-safely; §12 schema versioning + migrate-or-rebuild; milestone acceptance criteria extended accordingly.

**V2.1 → V2.2 (field-hardening pass):**

1. §3 dynamic port allocation with a one-line JSON stdout startup handshake — the port is never hardcoded; the session token is still injected frontend→backend at spawn (kept off stdout); stdout is bootstrap-only, never ongoing IPC.
2. §3 orphan prevention: the backend runs inside a Windows Job Object with `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, so frontend death of any kind reaps the backend instantly.
3. §6 TwinCAT XML line-offset map; §5 spans defined in original-file coordinates; all verification findings, counterexamples, and code-view jumps resolve through it.
4. §7 OOM / context-length shrink-and-retry fallback (halve lowest-priority context, ≤2 retries, degraded runs flagged); §8 routes those errors to it instead of failing.
5. §4 graph rendering hardened for scale: SkiaSharp GPU canvas default with culling, level-of-detail, and off-UI-thread layout; WebView2 Fixed Version + Cytoscape.js/D3 alternative; D4 updated.
6. §9.2 verification engines ship statically in `app-<semver>\bin\`, manifest-listed and hash-whitelisted, invoked via `subprocess` from that path only; NuSMV becomes the shipped default engine pending a nuXmv commercial agreement (nuXmv as user-supplied drop-in); D6 updated.
7. §9.3 ADS route pre-flight: local `127.0.0.1.1.1:851` default; no silent `add_route_to_plc()`; guided manual route creation for non-local targets.
8. §6 parser fallback ladder explicitly tolerant of TwinCAT pragmas, direct addresses, and pointer syntax — zero codebase-context loss.
9. §15 bounded AI execution: skeleton + interfaces first, approval pause, then file-by-file implementation, never more than 2 files per output.
10. Milestone acceptance criteria extended so every V2.2 fix is demonstrably testable (occupied-port start, frontend kill test, line-map jump, pragma fixture, OOM drill, ADS diagnostic, whitelisted-path engine run).

**V2.2 → V2.3 (ecosystem-integration pass):**

1. §3 Model Context Protocol interoperability: the backend runs an MCP server (read/query-only, opt-in; stdio + optional localhost streamable HTTP, D8) so CoAgent-class IDE assistants can consume our graph/RAG natively, and an MCP client so our agents can query allowlisted vendor MCP servers (e.g., Beckhoff's PLC / I/O / HMI / Information System endpoints) instead of reverse-engineering them. The private C#↔Python control plane is unchanged.
2. §5/§6 multi-PLC topology: `network_exchange` edge kind with protocol/direction/peer, `project` scope on nodes, and scanning of TwinCAT Network Variables, ADSREAD/ADSWRITE, and EtherCAT bridge mappings; impact queries and the Verifier traverse cross-controller edges.
3. §9.3 Telemetry Replay Handler: drag-and-drop Scope/Historian CSVs → column-to-variable mapping → cycle-time resampling → ordinary schema-valid SitlTestCases that replay real fault conditions for the Repair agent.
4. §10 TwinCAT round-trip serialization: surgical in-place XML write-back preserving GUIDs, structure, encoding, and line endings byte-for-byte outside the edit, with a lossless re-parse proof and minimal VCS diffs.
5. §4.2/§9.1 hardware governance: VRAM/hardware profiles per endpoint, quantized-model recommendation/enforcement (GGUF 4-/8-bit; AWQ/GPTQ), VRAM-derived context caps feeding §7, and per-endpoint concurrency (default 1) that serializes the agent loop; shared base model preferred on laptop profiles.
6. §8/§10 MCP trust rules: MCP tool results are untrusted data; the MCP server never exposes write/apply actions. D8 added; M2–M4 tasks and acceptance criteria extended (network-edge fixture, rewrap diff test, serialized-agents trace, MCP client invocation, CSV replay drill).

**V2.3 → V2.4 (cost-optimization pass):**

1. §15.1 Two-Tier Execution Model: Tier 1 "Scaffold" (currently Kimi K2.6) builds boilerplate and scaffolding; Tier 2 "Architect" (currently Claude Sonnet as default, Opus 5 for escalations, both in 1M-token context mode) builds everything with design, logic, or safety weight. Assignments are configuration — swappable without editing the blueprint.
2. Work-category routing table; safety-critical code (interlock, auth, Job Object, path guards, apply gate, MCP exposure) is Tier-2-only and never scaffolded.
3. Contracts and interfaces authored/approved at Tier 2; Tier 1 makes no design decisions and stops on ambiguity instead of guessing.
4. Automated Tier-1 handoff gate (build + lint + type check + skeleton tests) replaces frontier-model review of scaffold; two gate failures escalate the file to Tier 2; within Tier 2, Opus 5 is reserved for flagship subsystems and milestone-end review.
5. Prompt packs: Tier 1 receives only a trimmed per-milestone Scaffold Brief, never the full blueprint; Tier 2 receives the full blueprint + contracts + code via 1M context.
6. Every milestone annotated with its tier split; M1 acceptance extended with a handoff-gate drill. Build-time model tiers are explicitly distinct from the product's runtime LLM configuration (§4.2/§8).

