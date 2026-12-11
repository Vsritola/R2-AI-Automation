# R2-AI — Offline-First Cross-Domain Graph-RAG & Bounded RLM Copilot for Industrial Automation

**R2-AI (AutomationAI)** is an air-gap-capable engineering intelligence engine and safety-interlocked copilot for industrial automation teams working across **IEC 61131-3 TwinCAT Structured Text (`.TcPOU`, `.TcGVL`, `.TcDUT`), Wonderware InTouch HMI tags & QuickScript, C#, SQL schemas, and multi-hundred-page vendor PDF manuals**.

Instead of stuffing raw source files or 500-page robot/drive PDFs blindly into a single flat context window, R2-AI parses every engineering artifact into a **single-file WAL SQLite knowledge graph** (`SQLite + sqlite-vec + FTS5 BM25 + Personalized PageRank`), links PLC logic <-> HMI alarms <-> C# hosts <-> SQL audit tables <-> vendor PDF sections, and executes **MIT-style Bounded Recursive Language Model (RLM) exploration** over external symbolic handles with **Windows DPAPI credential isolation** and a **hardware-safety-interlocked Loopback Beckhoff ADS PLC Digital Twin**.

---

## Architecture

```mermaid
flowchart TB
    subgraph OfflineData["Offline Single-File SQLite Knowledge Engine (WAL)"]
        AST["6-Language Tree-sitter / XML Parsers<br/>(PLC .TcPOU/.TcGVL, HMI Tags/QuickScript, C#, C++, SQL)"]
        MAN["Multimodal Manual Pipeline<br/>Tier 1: pymupdf4llm / Docling<br/>Tier 2: RapidOCR ONNX<br/>Tier 3: Vision LLM PNG Fallback"]
        XDOM["Cross-Domain Linker<br/>tag_bind · sql_touches · manual_mentions · network_exchange"]
        GRAPH["graph.db<br/>nodes / edges / manual_sections / manual_chunks<br/>sqlite-vec (vec0) · FTS5 BM25 · Personalized PageRank"]
        AST --> XDOM
        MAN --> XDOM
        XDOM --> GRAPH
    end

    subgraph RLMEngine["Bounded RLM + 5-Provider Hub"]
        HUB["5-Provider Hub (pure httpx + Windows DPAPI)<br/>Ollama · Gemini · Anthropic (HTTP/CLI) · OpenAI · DeepSeek"]
        ROOT["Root Controller (depth=0)<br/>list_manuals_toc · hybrid_search (RRF) · traverse_code_graph"]
        SUB["Isolated Sub-Readers (depth 1..2, max_subcalls=6)<br/>2k-4k token slices · Split RLM Routing · See Section X.Y"]
        GRAPH --> ROOT
        ROOT --> SUB
        SUB -->|"Verified page/line/section citations"| ROOT
        HUB -.-> ROOT
        HUB -.-> SUB
    end

    subgraph Delivery["Safety-Gated Code Gen, Web UI & Loopback PLC"]
        BUDGET["Token Budget Manager<br/>30% RAG_CHUNKS + 70% GRAPH_SELECTED_CODE (carry-forward)"]
        UI["Zero-CDN Web UI (/ui)<br/>Manual Ingest · RLM Research Studio · Recursive Call Tree · Code Diff/Apply"]
        SITL["Production Safety Interlock (/config/sitl)<br/>Loopback Beckhoff ADS Digital Twin (127.0.0.1:48898 -> 851)"]
        ROOT --> BUDGET
        BUDGET --> UI
        UI --> SITL
    end
```

---

## Core Innovations

1. **Bounded Recursive Language Model (`backend/app/rlm/`)**
   - Documents stay outside the prompt as inspectable symbolic handles (`list_manuals_toc`, `hybrid_search`, `read_manual_section`, `traverse_code_graph`).
   - Enforces hard recursion limits (`max_depth=2`, `max_subcalls=6`) and feeds isolated **2k–4k token slices** to sub-readers (`POST /rlm/query`), returning grounded answers, verified `(file/PDF, page, section, line)` citations, and the full **Recursive Execution Call Tree JSON**.
   - **Split RLM Routing (`GET`/`POST /config/rlm`)**: Run heavy synthesis on frontier models (Gemini/Claude/OpenAI) while delegating repetitive leaf slice reading to local Ollama (`qwen2.5-coder:7b`) or fast cloud models.

2. **Tri-Modal Hybrid RRF Retrieval (`backend/app/rag/` + `backend/app/graph/pagerank.py`)**
   - Fuses **Dense KNN (`sqlite-vec` `vec0`)** + **Lexical BM25 (`SQLite FTS5`)** + **Seeded Personalized `PageRank`** via Reciprocal Rank Fusion (`k = 60`).
   - Automatically fixes Windows `sqlite-vec` (`vec0.dll` MinGW `libgcc_s_seh-1.dll`) runtime loading (`backend/app/graph/vec_runtime.py`) and **degrades gracefully to FTS5 BM25 + Personalized PageRank when offline or unconfigured**.

3. **3-Tier Multimodal Manual Pipeline (`backend/app/manuals/`)**
   - **Tier 1:** Layout-preserving Markdown & table extraction via `pymupdf4llm` (plus optional pluggable `DoclingManualIngester`).
   - **Tier 2:** Offline raster OCR via `rapidocr-onnxruntime` for embedded diagrams and scanned pages.
   - **Tier 3:** Low-yield graphic/wiring diagram pages render to PNG (`page.get_pixmap`) and escalate automatically to the configured **Multimodal Vision LLM** (Gemini `inlineData`, Anthropic base64 image blocks, OpenAI/Ollama multimodal `image_url`).
   - Persists hierarchical `Manual -> Section ToC -> Chunks` trees, extracts `"See Section X.Y"` cross-references, and binds mentions to code graph symbols (`manual_mentions`).

4. **5-Provider Universal Hub + Windows DPAPI Isolation (`backend/app/llm/`)**
   - Zero third-party LLM SDK bloat — pure `httpx` transports with shared retry/error handling for **Ollama (local/air-gapped)**, **Google Gemini**, **Anthropic Messages HTTP & Claude Code CLI**, **OpenAI**, and **DeepSeek**, plus multi-provider **Embeddings (`EmbeddingClient`)**.
   - Credentials are encrypted at rest via Windows DPAPI (`backend/app/llm/credentials.py`) and never sent over `/config/*` APIs or leaked in logs.

5. **Context-Budgeted PLC Code Generation (`backend/app/context/`, `POST /generate`)**
   - Unlocks `<rag_chunks>` alongside `<graph_selected_code>` (`30%` RAG / `70%` Code elastic split with lossless carry-forward when no manuals are indexed) inside deterministic AST-boundary framing (`agent_instructions`, `rag_chunks`, `graph_selected_code`, `user_prompt`).

---

## Evaluation Scorecard (`eval/scorecards/rlm-rag-capstone-v1.txt`)

Evaluated across 6 multi-hop engineering fault-isolation tasks spanning `PlantLine_PLC`, HMI tags, C# host code, MySQL `alarm_log` / `active_batches`, and the 4 redistributable manuals in `testdata/manuals/` (`python -m backend.eval.rlm_benchmark`):

| Architecture | Mean Fact Recall | Mean Citation Recall | Peak Single-Call Tokens | Mean Latency (ms) |
| :--- | ---: | ---: | ---: | ---: |
| Flat Context Stuffing (window cap) | 79.2% | 58.3% | 1,435 | 1.7 |
| Single-Pass BM25 RAG | 83.3% | 83.3% | 479 | 14.5 |
| **True RLM + Tri-Modal Hybrid** | **95.8%** | **100.0%** | **1,809** | **92.5** |

*Key takeaway:* Single-pass RAG misses multi-hop answers hidden behind `"See Section 3.2"` references and cross-domain graph links (`tag_bind` / `sql_touches` / `manual_mentions`). Bounded RLM follows cross-references and code neighborhoods in isolated slices to hit **95.8% fact recall** and **100.0% grounded citation recall**.

---

## Quick Start (One-Command Loopback Demo)

Run the built-in **Loopback Beckhoff ADS PLC Digital Twin**, FastAPI Backend + `/ui`, SITL target registration (`127.0.0.1.1.1:851`), and automatic 4-manual + `PlantLine` workspace ingestion in one PowerShell command:

```powershell
.\scripts\run-demo.ps1
```

Or store a cloud API key securely in Windows DPAPI and configure Split RLM routing:

```powershell
.\.venv\Scripts\python.exe -m backend.app.llm.credentials set gemini-key
```

Open **`http://127.0.0.1:8000/ui`** (no trailing slash) and paste the printed session token into **Section 1**.

### Run Tests & Benchmark

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_providers_hub.py backend/tests/test_manuals_ingest.py backend/tests/test_cross_domain_and_hybrid_rag.py backend/tests/test_rlm_engine.py -v
.\.venv\Scripts\python.exe -m backend.eval.rlm_benchmark
```

---

## Project Layout

| Path | Purpose |
| :--- | :--- |
| `backend/app/llm/` | 5-provider text/vision transports, `EmbeddingClient`, Windows DPAPI credential store |
| `backend/app/manuals/` | Hierarchical ToC/chunking, `pymupdf4llm` + `RapidOCR` + Vision Tier-3 fallback, SQLite FTS5 & vec0 |
| `backend/app/graph/` | Multi-language code graph, Windows `sqlite-vec` DLL loader, `cross_domain.py`, Personalized `PageRank` |
| `backend/app/rag/` | Tri-Modal Hybrid RRF retriever (`sqlite-vec` + `FTS5` + `PageRank`) with offline fallback |
| `backend/app/rlm/` | Symbolic environment handles & bounded recursive engine (`max_depth=2`, `max_subcalls=6`) |
| `backend/app/ui/` | Offline-first pure ASCII ES5 Web UI (Manual Library, RLM Studio, Call Tree Viewer, SITL & Diff/Apply) |
| `backend/tools/ads_simulator/` | Loopback Beckhoff ADS PLC Digital Twin (`127.0.0.1:48898`) for zero-hardware testing |
| `testdata/manuals/` | 4 redistributable industrial reference manuals (FANUC Alarm PDF, Conveyor Spec PDF, Beckhoff ADS PDF, InTouch/SQL MD) |
| `backend/eval/rlm_benchmark.py` | Multi-hop comparison harness (`Flat` vs `Single-Pass RAG` vs `True RLM + Hybrid Graph-RAG`) |
| `docs/INTERVIEW_GUIDE.md` | 1-page architecture defense & Staff engineering tradeoff cheat-sheet + resume bullets |
