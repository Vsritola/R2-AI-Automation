# R2-AI Staff Architecture & Interview Defense Guide

A crisp 1-page technical cheat-sheet defending architecture decisions, failure modes, and engineering tradeoffs for senior/staff backend and applied AI interviews.

---

## 1. Elevator Pitch (30 Seconds)

> "Industrial automation engineers debug faults that cross four disconnected worlds: PLC Structured Text (`PlantLine_PLC`), HMI tags (InTouch), host/MES SQL (`alarm_log`), and 500-page OEM PDF manuals (FANUC drives, conveyor specs). Naive RAG fails because OEM fault procedures split across `'See Section 3.2'` cross-references and raster wiring schematics, while cloud-only tools violate OT air-gap rules. I built R2-AI: a single-file WAL SQLite graph + `sqlite-vec` + `FTS5` + Personalized PageRank engine that binds code, tags, SQL tables, and hierarchical PDF manuals, driven by a bounded Recursive Language Model (`max_depth=2`, `max_subcalls=6`) with Split Routing and a loopback PLC hardware twin."

---

## 2. Key Architectural Tradeoffs & Defenses

| Design Choice | Alternative Rejected | Why This Choice Wins in Production |
| :--- | :--- | :--- |
| **Bounded MIT-style RLM** (`max_depth=2`, `max_subcalls=6`, 2k-4k sub-reader windows) | Unbounded recursive agent loops / dumping 200k-token raw PDFs | Unbounded loops blow latency and token budgets on cyclic `"See Section"` references; flat stuffing truncates late chapters (`79.2%` vs `95.8%` fact recall) and degrades attention across noise. |
| **Split RLM Routing** (`/config/rlm`: Frontier Root + Local Ollama/Fast Sub-Reader) | Sending every slice to an expensive frontier reasoning model | Leaf sub-readers only extract verified facts/registers from 2k-token isolated slices — ideal for cheap local Ollama or Flash models, while Root planning & final synthesis keep high reasoning accuracy. |
| **Tri-Modal Hybrid RRF** (`sqlite-vec` + `FTS5` BM25 + `Personalized PageRank`) | Dense embeddings only | Factory error codes (`SRVO-062`, `0x7300`, `FB_Conveyor`) have near-zero fuzzy semantic overlap in dense embeddings — `FTS5` nails exact fault codes (`unicode61 tokenchars '_-'`), while Personalized PageRank propagates relevance across `tag_bind`, `sql_touches`, and `manual_mentions`. |
| **Graceful Offline Degradation** (`vec0 + FTS5 + PPR` -> `FTS5 + PPR`) | Hard crash when embedding API unavailable | OT plant laptops frequently run air-gapped during commissioning. R2-AI automatically drops vector KNN cleanly and serves full BM25 + graph PageRank search with zero downtime. |
| **3-Tier PDF Cascade** (`pymupdf4llm` -> `RapidOCR` -> Vision PNG Fallback) | Pure text extraction or blind Vision OCR on every page | Running Vision LLM on 500 clean text pages costs dollars/minutes unnecessarily; fast layout extraction + ONNX OCR handles ~95% of pages locally in milliseconds, escalating ONLY low-yield raster/schematic pages (`len < 40` or garbled glyphs) to rendered PNG Vision. |
| **Separate `manual_node_links` Join Table + Existing `graph.db` WAL** | Polluting frozen `GraphNode`/`GraphEdge` contract schemas | Preserves 100% API wire compatibility and foreign-key `ON DELETE CASCADE` integrity across file/manual re-indexing while letting `compute_personalized_pagerank` traverse unified code+doc topology. |
| **Pure `httpx` + Windows DPAPI Credentials** | Heavy OpenAI/LangChain/LlamaIndex SDK graphs + `.env` plaintext keys | Eliminates transitive supply-chain churn inside desktop installers and enforces Windows DPAPI encryption-at-rest; `/config/*` routes accept only credential *names* (enforced by Pydantic `extra="forbid"` + AST security tests). |
| **Elastic Context Carry-Forward (`30%` RAG / `70%` Code in `FILL_PRIORITY`)** | Fixed 30% RAG cut even when no manuals exist | Filling `RAG_CHUNKS` before `GRAPH_SELECTED_CODE` carries unspent RAG allowance forward automatically (`budget.py`), so code-only tasks retain 100% capacity with zero wasted context. |

---

## 3. Hard Bugs Caught & Solved (Great Stories for Deep-Dive Probes)

1. **Windows `sqlite-vec` `vec0.dll` Load Failure (`libgcc_s_seh-1.dll`):**
   - *Symptom:* `sqlite_vec.load(conn)` raised `OperationalError: The specified module could not be found` on Windows even when `os.add_dll_directory()` was called.
   - *Root Cause:* SQLite loads extensions via Win32 `LoadLibrary`, bypassing Python's `AddDllDirectory` search paths when looking up `vec0.dll`'s MinGW runtime dependency (`libgcc_s_seh-1.dll`).
   - *Fix (`backend/app/graph/vec_runtime.py`):* Preloading `libgcc_s_seh-1.dll` into the process via `ctypes.WinDLL(...)` maps the shared module in-process before `sqlite3.load_extension()`, making `vec0` work on every connection without mutating global `PATH`.

2. **AnyIO / SQLite Writer Thread Affinity Under FastAPI `TestClient`:**
   - *Root Cause:* Opening a persistent SQLite writer connection on the setup thread triggered `sqlite3.ProgrammingError` inside Starlette/AnyIO worker threads.
   - *Fix:* Enforced `runtime.py`'s ephemeral writer lease in `ManualStore._writer_session()` (open -> apply schema -> commit -> close on the executing thread) while keeping read queries on independent short-lived WAL reader connections.

3. **Zero-Drift OpenAPI / UI Census Guardrails:**
   - All 56 HTTP endpoints, JSON Schemas, error codes (`123` `ERROR_HELP` entries), auth allowlists, and strict offline/ASCII UI constraints remain continuously pinned by automated CI tests.

---

## 4. Ready-to-Paste Resume Bullets

> Pick 3–4 tailored to the target role (Backend / Applied AI / Platform):

- **Architected a Bounded Recursive Language Model (RLM) & Tri-Modal Hybrid Graph-RAG Engine** in Python/FastAPI (`sqlite-vec` KNN + SQLite `FTS5` BM25 + Seeded Personalized `PageRank`), achieving **95.8% multi-hop fact recall** and **100.0% page/line citation accuracy** vs. 79.2% on flat context stuffing (`+16.6%` recall at bounded per-call token depth).
- **Built a 3-Tier Multimodal PDF & CAD/Schematic Ingestion Pipeline** combining layout-aware Markdown (`pymupdf4llm`), offline ONNX OCR (`RapidOCR`), optional `Docling` plug-in, and automatic **PNG Vision LLM escalation**, indexing hierarchical Section ToCs, cross-references (`"See Section X.Y"`), and cross-domain symbol links (`tag_bind`, `sql_touches`, `manual_mentions`).
- **Engineered a Zero-SDK 5-Provider LLM/Vision/Embedding Hub (`Ollama`, `Gemini`, `Claude`, `OpenAI`, `DeepSeek`)** over pure `httpx` with **Split RLM Model Routing** (Frontier Root planner + fast/local sub-reader slices) and **Windows DPAPI encryption-at-rest** enforced via fail-closed schema contracts and stateful FastAPI Digital Twin integration tests.
- **Constructed a Cross-Domain Industrial Code Knowledge Graph** across IEC 61131-3 TwinCAT PLC, Wonderware InTouch HMI, C#, and MySQL schemas with an offline-first Web UI (`/ui`), interactive Recursive Call Tree visualizer, context-budgeted code generator, and a **Loopback Beckhoff ADS PLC Digital Twin** (`127.0.0.1:48898`) behind hardware safety interlocks.
