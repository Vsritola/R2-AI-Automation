# 0175 — The 5.0.0 gate: all four language families, OPC-UA reads but does not write, MCP speaks outward only, and four rows are lane L1

- **Status:** accepted
- **Date:** 2026-09-15
- **Block:** none — authoring session, the `0081`/`0107`/`0128` shape. Authors this
  record, adds **Phase 17** to `PROGRESS.md`, and retires `ROADMAP.md`'s *"Gate record
  owed"* on the 5.0.0 row. **Executes nothing, ticks nothing, closes nothing.** No
  evidence file: this session closes no block. It ends with one local commit on `main`.
- **Model:** Opus 5 (`claude-opus-5`), checked at session open and recorded before any
  work — `0080` decision 5's default, and this session is planning, not safety-critical
  code. Decision 7 routes Phase 17's *blocks*; the distinction `0128` drew is repeated
  deliberately — **a gate record is prose about work, not the work.**
- **Decided by:** the operator, at this gate, on 2026-09-15. **Seven questions in two
  rounds**, each in plain language with costed options and a named recommendation.
  **Six came back on the recommendation**; the seventh came back as prose, was re-put
  once with a factual correction, and resolved to the operator's own position.
  Answers: **all four language families**; **OPC-UA reads and browses, does not write**;
  **MCP server only, read/query, outward**; **search models are user-sourced, nothing
  ships in the box**; **all three bench defects take rows**; **the flaky gate is measured
  before it is fixed**; **the standing model-routing default, unmodified**.
- **Helper agents:** none, and **the question was not put** — this session's own
  instructions forbid the Agent and Workflow tools in terms. That is `0132`'s
  **prompt-FORBIDS** form, not a decline, so **it does not advance the run**. **Ultracode
  was ON and the harness carried a standing Workflow directive; neither overrides the
  prompt**, exactly as `0107`, `0128`, `0166`, `0173` and `0174` each recorded.
  **The put-and-declined run stands at 71**, derived not copied: `0174`'s Helper line
  reads 71, and **exactly one** evidence file has been committed since `0174` was added
  at `c398e3d` — `v2-te-s2-hub-first-index.txt`, whose own header records *"NOT PUT …
  the prompt-FORBIDS form (0132), not a decline … so the put-and-declined run stays at
  71"*. **And a fact that has had no repository home until this line:** session memory
  records that on **2026-09-15** a *non-block verification* session put the question and
  the operator answered **permitting** a read-only 17-agent fan-out — which **ends the
  run at 71** and means no later session may cite a *running count of declines*. A
  targeted search of `docs/**` and `PROGRESS.md` for that event returns **nothing**: the
  session produced neither a record nor an evidence file, so the claim rests on session
  memory alone and is written here so it survives. **71 is therefore a terminal value,
  not a counter.** The question is still **put every session** — that never changed, and
  only this prompt's explicit prohibition settles it here.
- **Supersedes / amends:** **`0081` decision 1's 5.0.0 row, in part** — OPC-UA's
  *controller-write* path moves to 6.0.0 (decision 2) and the MCP *client* moves to
  6.0.0 (decision 3); the language families, cross-domain routing, criterion 3, RAG and
  PageRank all stay. **Amends `0081` decision 8's RAG clause** — the release ships no
  embedding model and the rented-window measurement is **owed, not gating** (decision 5).
  **Discharges** `ROADMAP.md`'s *"Gate record owed"* on the 5.0.0 row, and fills
  `0081`'s *Not decided here* first entry — *"Contents of 3.0.0–6.0.0 beyond decision
  1's table"* — for 5.0.0. **Discharges `0128` decision 1's debt**: OPC-UA was *"owed by
  this release's gate"* and this gate answers it. **Extends** `0120` decision 5's
  owned-before-the-next-release principle — already extended once by `0128` decision 5 —
  to `DEF-70`, `DEF-71`, `DEF-72` and `DEF-68`'s residue (decision 6). **`0134`
  decision 5 has expired by its own terms** (*"throughout 4.0.0"*, and 4.0.0 is cut), so
  `0080` decision 5 is the standing state and **nothing is spent here** (decision 7).
  **`0034` is executed, not amended** — its decision 2 said *"after the v1.0 slice"* and
  deliberately named no version; decision 1 below names it.
- **Related:** `0081` (the roadmap; decision 1's 5.0.0 row is the entry this expands and
  narrows, decision 2's criterion-3 re-add, decision 6's PageRank staleness, decision 8's
  operational constraints), `0034` (the rule library — the footing this release's breadth
  stands on, and decision 4's self-editing flag), `0128` (the 4.0.0 gate — the shape this
  session repeats, including its `Block: none` form, and the record that moved OPC-UA
  here), `0107` (the 3.0.0 gate — the `Block: none` shape `0128` itself repeated),
  `0080` (the operating model — gate at brief approval, autonomy tiers, model routing,
  short-form rows), `0077` decision 2 (the eight-producerless-kinds census this release
  retires the remainder of), `0031` decision 5 and `CLAUDE.md` (untrusted content —
  binds the MCP server absolutely), `0070` (`resolve_external_binary`/`ensure_asset` —
  named only to record that decision 5 does **not** use it), `0060` decision 3 (the
  untracked-digest clause the bench fixtures sit under), `0056` (installer publication —
  untouched, and nothing here may be read as pre-answering it).

---

## Context — measured this session at `4287409`

Every number below was derived in this session by command, not carried from a handoff or
from an earlier record's prose.

**The board is clean.** `board.ps1 -Check` returns *"PASS: 216 rows, board is internally
consistent."* `main` is at `4287409`, **ahead 1**, working tree clean — the RC-4 terminal
state, the verdict commit for run `35045978521` awaiting the next session's push.

**4.0.0 is cut and reviewed.** `P16-L`, `ev:v2-p16l-version-cut.txt@1afa78b`, annotated
tag `v4.0.0` on `2d9af4c`, tag on origin; reviewed by `0160`/`P16-M`, fixed by the 16R
wave, declared at `P16R-Z` (`ev:v2-p16r-z-finalization.txt@aef0148`). `API_VERSION` reads
`1.0.0` while the three package declarations read `4.0.0` — the correct, deliberate
divergence `ROADMAP.md` records. Not re-derived here; cited.

**5.0.0 is almost entirely a producer-side release, and that is the single most useful
thing this gate measured.** The frozen contract already carries the whole cross-domain
data model:

| Thing | Measured state |
|---|---|
| `NodeKind` | `file`, `pou`, `function`, `class`, `method`, **`script`**, **`hmi_tag`**, **`db_table`**, **`db_column`**, **`db_routine`** — `backend/app/graph/models.py:40-51` |
| `Domain` | `plc`, `hmi`, `sql`, `app` — all four already frozen (`models.py:54-60`) |
| `EdgeKind` | `calls`, `declares`, `reads`, `writes`, **`sql_touches`**, **`tag_bind`**, `network_exchange` (`models.py:64-72`) |
| Identity ladder | `CONFIDENCE_EXACT` 1.0 / `CONFIDENCE_NORMALIZED` 0.8 / `CONFIDENCE_ALIAS` 0.6, declared once at `models.py:35-37`; `graph/identity.py` is **343 lines** and shipped |
| Case-folding policy | `CASE_FOLDING_DOMAINS` folds `plc`/`sql`/`hmi` and **deliberately excludes `app`**, with the reason written in the source — C#/C++ are case-sensitive and folding would merge distinct symbols |
| `NetworkProtocol` | `nv`, `ads`, `ecat_bridge`, **`opcua`** — OPC-UA's protocol value is **already a frozen enum member** |
| Contract | **37 paths, 47 schemas**, `info.version` `1.0.0` |

**The producer census, run this session.** Counting references to each kind outside
`models.py` across `backend/app/`:

| Kind | Producers |
|---|---|
| `hmi_tag`, `db_table`, `db_column`, `db_routine`, `script` | **0 each** |
| `sql_touches`, `tag_bind` | **0 each** |
| `class`, `method` | 1 and 2 (Structured Text methods on function blocks) |

**Seven kinds, zero producers.** That is `0077` decision 2's **eight**-kind census
exactly, minus `network_exchange`, which `P13-I` built and `P13-J` proved
(`network_exchange.py` is now **885 lines**, not the 17 `0081` measured). **5.0.0 retires
the remaining seven**, and retires them the way `0128` retired `SitlTestCase` and
`SitlResult` — **by building producers, not by deleting declarations.**

**The language surface.**

| Thing | Measured state |
|---|---|
| `cpp_parser.py`, `csharp_parser.py`, `quickscript_parser.py`, `sql_parser.py` | **42 lines each**, 6 defs each, every method `raise NotImplementedError("W6 / S2-6: …")` |
| `st_parser.py` | 986 lines, 36 defs — the one working parser |
| tree-sitter grammars | **already pinned runtime dependencies**: `tree-sitter==0.26.0`, `tree-sitter-cpp==0.23.4`, `tree-sitter-c-sharp==0.23.5`, `tree-sitter-sql==0.3.11`, in `pyproject.toml`, `requirements.txt` **and** `requirements-runtime.txt` |
| QuickScript | **no grammar anywhere** — hand-rolled regex/chunking is the blueprint's own plan (§6) |
| MySQL client | **none.** No `mysql`, `pymysql` or connector dependency exists (search exit 1, zero matches — the passing absence result, stated so it cannot be misread) |

**The parser registry does not exist, and where it must go is lane L1.** `parsers/base.py`
lines 172-173 defer it in terms: *"A registry that dispatches across parsers is Wave 6's
concern, once more than one parser exists."* Today there is no dispatch — `graph/
project_walk.py:47` imports `StructuredTextParser` **directly**. `backend/app/graph/**`
is **lane L1, strictly serial, one writer ever**. Decision 1 is built around this.

**The RAG surface.**

| Thing | Measured state |
|---|---|
| `sqlite-vec==0.1.1` | **already a pinned runtime dependency** |
| `vec0` DDL | written and parameterized — `schema.py:344-363`, `VECTOR_EMBEDDING_COLUMN = "embedding"`, dimension fixed at CREATE time |
| Vector table | **never created.** Zero references to the DDL outside `schema.py`/`store.py`; no embedding model exists, so no producer calls it |
| Blueprint §5 panel 3 | `[v1.0: deferred]`, and its own text says *"no vector table is ever created in v1.0 and RAG does not run"* |

**The MCP surface is genuinely empty.** The only `mcp` tokens under `backend/app/` are in
`llm/provider.py:570-594` — the delegated CLI's `--strict-mcp-config` with **no**
`--mcp-config`, which `0171` recorded as the argument pair that **offers no tools and
starts no MCP server**. That is MCP being *switched off*, not MCP being present. Neither
mode of blueprint §4's *MCP interoperability* exists.

**The settings machinery, which several of this release's surfaces must join.**
`/settings` is **still a 17-line stub** that persists nothing and echoes its argument —
mounted at `main.py:274` behind `protected_dependency`. The **persisted** machinery is
`routes/config.py`: **four panel pairs**, `/config/llm`, `/config/verification`,
`/config/sitl`, `/config/replay`, each a typed GET/POST. That is where a RAG panel, a
rule-library surface and an OPC-UA allowlist entry belong.

**The rule-library seam has scaled since `0034` measured it.** `0034` recorded *"There is
exactly one prompt template on disk"*. There are now **seven** — `generate_st.md`,
`verify_st.md`, `repair_st.md`, `requirements.md`, `formalize.md`, `sitl_cases.md`,
`telemetry_replay.md` — all loaded by id through `load_template()`
(`llm/structured.py:193`). The seam `0034` named as the thing to build on has been
exercised six more times and held.

**PageRank is still the stale-in-the-favourable-direction claim `0081` decision 6
recorded.** `BLUEPRINT_V2_5.md:104` says `[v1.0: shipped]` — `graph/pagerank.py`. The
file is **15 lines and zero definitions**, a docstring naming `write_scores` and
`top_scored_nodes` as the frozen symbols it must consume. Context selection is degree
ordering.

**The four carry-ins.** `DEF-70`, `DEF-71`, `DEF-72` were registered by `P16-K`'s bench
drill against real TwinCAT 3.1.4024.78 (`ev:v2-p16k-bench-drill.txt@d9a0286`), **none
fixed**, and sit as a single candidate bullet reading *"each want an owner"*. `DEF-68`'s
register entry reads RESOLVED, but `P16-L` measured its residue on 2026-09-14: the frozen
C# test `RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping` read
`succeeded` where it asserts `cancelled` in **2 of 12** whole-suite runs that day — one of
them `close-block.ps1`'s own preflight, which halted `P16-L`'s first close — and in **0 of
10** runs of the test alone. **The mechanism is not measured.** Preflight Gate 9 is a
weighted coin.

**The blueprint markers this release is pointed at.** Thirty-six `[v1.0: deferred]`
markers remain. The ones decisions 1-5 bear on: §1's C++/C# (line 26), QuickScript/
ArchestrA (27) and MySQL (28); §5 panel 3's RAG (73); §6's tree-sitter (95), QuickScript
extraction (96) and **cross-domain graph routing** (101); §8's MCP client (133); §4's MCP
interoperability (58); §10's MCP exposure (168) and MySQL read-only rule (170); and
§6's PageRank claim (104), which is `[v1.0: shipped]` and **wrong**.

---

## Decision 1 — **all four language families**, and the parser registry is **lane L1**

`0081` decision 1's 5.0.0 row reads *"QuickScript + InTouch CSV, SQL, C++/C#,
cross-domain routing — criterion 3 lands here"*. **This gate takes all of it.** The
narrower option was put as a first-class choice with its own honest downside and was
declined.

The reasoning the operator was given and accepted: **the C++, C# and SQL grammars are
already pinned runtime dependencies in three requirement files.** They add no new
download, no new install step and no new domain — `app` is already a frozen `Domain`
value with its case-folding policy already written and reasoned. What remains is wrapper
code against `base.py`'s frozen five-method `Parser` protocol. And the cross-domain
half makes the split actively harmful: `sql_touches` is specified as *"heuristic
extraction of SQL from string literals"* (§6), which is **exactly what C# application
code carries** — so deferring C# would leave the routing work half-built and hand 6.0.0 a
seam this release has already opened.

**Criterion 3 needs only three of the four.** The HMI tag → QuickScript → ST → SQL path
does not touch C++ or C#. That asymmetry is recorded rather than hidden: C++/C# are in
this release on the strength of the argument above, **not** because a criterion demands
them, and a later session reading criterion 3 alone must not conclude they were required.

**The registry is the release's first structural row, and it is lane L1.** No dispatch
exists; `project_walk.py:47` imports the one parser directly, and `base.py:172-173`
defers the registry to *"once more than one parser exists"* — which is now. That file is
`backend/app/graph/**`. **`P17-C` builds the registry, alone, as the single writer**, and
the four parser rows then land in `backend/app/parsers/**` — **not** L1 — against a
registry that already exists. **This is stated at the gate precisely because it is the
failure this repository's lane rule exists to prevent**: four parser rows are the most
naturally parallel work in the release, preflight passes whether or not two of them
edited the same dispatch seam, and the failure would be silent by construction.
`CLAUDE.md`'s rule binds without amendment — **no skill or subagent fan-out writes L1**;
reads may fan out, writes may not.

**Four of Phase 17's rows are L1 and they are strictly serial with one another:** the
registry (`P17-C`), cross-domain routing (`P17-H`, which writes through `identity.py` and
`store.py`), the vector index (`P17-K`, `store.py`), and PageRank (`P17-M`,
`graph/pagerank.py`). None is eligible for `auto` under `0080` decision 3, independently
of anything this record says.

**MySQL introspection carries §10's rule from the first commit**, not as advice: a
read-only account, DPAPI-encrypted credentials, and **no DDL or DML ever executed against
a target database**. `P17-E`'s brief carries it as an exit criterion.

---

## Decision 2 — OPC-UA **reads and browses**; the controller-write path is owed by 6.0.0's gate

`0128` decision 1 moved OPC-UA here and said it was *"not cancelled — owed by this
release's gate."* **This gate pays that debt, and scopes it: OPC-UA connects, browses the
address space, and reads for telemetry. It does not write.** Writing to a controller
stays ADS-only.

The reasoning accepted: `P16-B` built the interlock allowlist with a **transport
discriminator from its first commit**, for exactly this moment — `0128` decision 1's own
words, *"a second transport joins by adding a case, not by reshaping the store."*
**Read/browse exercises that design for real**, against a live second transport, which is
the only way to find out whether the discriminator was built right. What it declines is
opening a **second controller-write path in the same release that opens MCP**. Full ADS
parity was put as a first-class option with its cost stated — it doubles the
write-capable safety surface exactly as `0128` decision 1 warned when it moved OPC-UA
out, it needs a simulated OPC-UA server as a new test dependency, and every write row
takes its own decision record.

**The commitment is moved in daylight, for the second time, and this record says so
plainly.** OPC-UA's write path has now been deferred twice — once by `0128` from 4.0.0 to
5.0.0, and once here from 5.0.0 to 6.0.0. `0034`'s own warning applies and is quoted
rather than paraphrased: *"An item carried four times without a decision is not being
deferred. It is being avoided."* **This is the second carry, and it is a decision, not a
non-answer** — the transport lands, the client ships, the allowlist gains its second
case, and only the write verb waits. `ROADMAP.md`'s 6.0.0 row gains it in this session's
edit, so it has a visible home in the index and not only in this record's prose. **A
third deferral would be the pattern `0034` names**, and a future gate meeting this
sentence should treat it as such.

**`NetworkProtocol.OPCUA` is already frozen**, so the graph-side vocabulary needs no
contract change; the envelope opens only for the allowlist entry's OPC-UA shape on the
existing `/config/sitl` pair.

**`P17-N` is safety-critical.** It registers a transport on the interlock's allowlist.
It takes its own decision record however reversible the change looks, is **`attended`**,
and is not eligible for §6.4's in-flight latitude.

---

## Decision 3 — MCP speaks **outward only**: the server ships, the client is owed by 6.0.0

Blueprint §4 names two modes. **This release builds mode 1 and not mode 2.**

**The MCP server** exposes this tool's graph queries, RAG search and report retrieval as
MCP tools and resources, over stdio plus optional localhost streamable HTTP, **opt-in**,
and **strictly read/query-only**. §10's boundary is not invented here — it is already
written and is inherited verbatim: *"never SITL writes, file application or SQL
connections."* Everything arriving through MCP receives the same untrusted-data treatment
as repository content.

**The MCP client — agents calling user-allowlisted external MCP servers — moves to
6.0.0.** The reasoning accepted: the client opens a **new channel of untrusted input into
the agent loop**, on top of `0031` decision 5's repository-content channel, and the
blueprint itself says vendor MCP surfaces are *"evolving fast — verify the exact tool
sets at implementation time"* — which argues for building against them later, not now.
It is owed by 6.0.0's gate and `ROADMAP.md` gains it there.

**MCP exposure is safety-critical and nothing in this record softens that.** `CLAUDE.md`
lists it; `0031` decision 5 locked the untrusted-content declaration in the system prompt
as safety-critical; `0020` decision 6 re-expressed `0008` §2.2 rule 3; `0081` decision 1
already said so on the 5.0.0 row; `BLUEPRINT_V2_5.md:58` says it in its own parenthesis.
**`P17-O` halts and takes its own decision record**, is **`attended`**, and §6.4's
in-flight latitude does not reach it. **No Phase 17 row may be read as implying
otherwise**, and the row text says so on the board rather than only here.

**`P17-O` depends on `P17-L`** — the server has little worth exposing until RAG search
exists, and a tool surface designed before its best tool exists is designed twice.

---

## Decision 4 — the envelope opens **by addition only**, and `API_VERSION` does not move

`0107` decision 3's rule, repeated at `0128` decision 3, is repeated a third time and is
now the settled pattern for a release gate. **It was not put as a question** because two
records determine it.

**Added** (`P17-A` carries the actual schema diff):

- the **rule-library surface** — selection and listing, on the `/config/*` machinery;
- **`/config/rag`** — vector store selection, embedding endpoint, chunking parameters,
  index rebuild controls (blueprint §5 panel 3's field list);
- the **OPC-UA entry shape** on the existing `/config/sitl` allowlist pair — a case on a
  discriminated union, not a new pair;
- **MySQL introspection configuration**, read-only by construction (§10);
- the **MCP server's** opt-in surface;
- whatever retrieval route cross-domain rendering needs, **only when `P17-I` needs it** —
  `0081` decision 4's rule against declared-but-producerless surface, which is the exact
  failure this release exists to finish retiring.

**Removed: nothing.** No route in this release replaces an existing declared response.

**`API_VERSION` does not move.** It is the IPC contract version, halt-grade per `0077`
decision 6, and additive change does not touch it. It is **re-derived against the
contract** at the version cut — a derivation, not a citation — as `0106` decision 2,
`0120` decision 2 and `0128` decision 3 each did at their boundaries.

**The freeze test moves in the same change as the schemas**, `0081` decision 4's rule,
so every later Phase 17 row lands against a pinned envelope rather than an unwatched one.

---

## Decision 5 — search models are **user-sourced**; nothing ships in the box, and the scale measurement is **owed, not gating**

This is the one question that did not resolve on its first put, and the exchange is
recorded in full because the correction matters more than the answer.

**The operator's answer, verbatim:**

> *"1. Not sure if i see the need to include a small model, there seems to be a minimum
> of what models will work, and a DGX spark or more ideally a computer setup for just
> this task using 2× RTX PRO 4000 seems to be the ground floor. What we can do is
> possibly commission a 16gb graphics card for testing instead of renting the DGX
> spark/RTX pro 4000, this can be explored in a later session.*
>
> *Either way it makes sense that the AI models are sourced by the user, or combined into
> different packages."*

**The correction that was put back, because the reasoning rested on it:** RAG needs an
**embedding** model, not a generation model. They are a different class of thing —
embedding models run on CPU, and the DGX Spark / 2× RTX PRO 4000 ground floor is what
local **generation** needs. That is blueprint §5 **panel 2**, a different panel from
panel 3's RAG. The question was re-put with the correction stated and the shipped-model
option offered again on the corrected fact.

**The answer stood: user-sourced, panel-configured.** So:

- **Nothing ships in the base installer.** `0070`'s `resolve_external_binary` /
  `ensure_asset` machinery — which 3.0.0 proved with NuSMV — is **deliberately not used
  here**, and is named so a later session does not read its availability as an intention.
- **`/config/rag` takes the endpoint**: an OpenAI-compatible embedding endpoint or a
  cloud provider, on the same shape §5 panel 2 already uses for the LLM provider.
  SQLite-Vec stays the store, on its own recorded merits — one file, one transactional
  store, no server process.
- **The documentation states the minimum that actually works.** That is the operator's
  *"there seems to be a minimum of what models will work"* given a home rather than left
  as a worry.
- **Search is inert on a fresh install until configured**, and that is the accepted cost.
  It is written here so the acceptance drill does not read it as a defect.

**Two riders, each given its own home rather than folded into the option.**

1. **"or combined into different packages"** — recorded as a **named candidate**, not
   built. It is a distribution idea nobody has specified, and `0034`'s whole lesson is
   that an unspecified thing gets recorded rather than guessed at. The add-on-package
   option was on the table and was not the one taken.
2. **The hardware question is explicitly deferred by the operator** — *"this can be
   explored in a later session."* It is registered as a candidate carrying the words
   above **verbatim**, because it is a live challenge to `0081` decision 8's rented-window
   pattern: a commissioned 16 GB card instead of a rented DGX window. **This record does
   not resolve it and no Phase 17 row may.**

**Consequence, decided here rather than asked, because two records determine it.**
`0081` decision 8 says RAG is *"built and tested against a mock or small model, then
measured in one scripted, bounded rented window."* It does **not** say the measurement
gates the release — and binding the 5.0.0 cut to a hardware decision the operator has
just deferred would contradict the answer above. **So the scale measurement is a standing
obligation, carried to whichever release the hardware decision lands in; it does not gate
`P17-Z`.** RAG's acceptance at 5.0.0 is correctness against a real embedding endpoint the
operator can reach on the day: the index builds, retrieval returns, and the context
builder's budget is respected. `0081` decision 5's `P9-H` precedent governs the outcome —
**a drill allowed to fail, answered by fixing or by recording, never by declaring
around.** This adds no public contract and is reversible, which is why it was decided
under §6.4 rather than put as an eighth question; it is named here so the decision is
visible rather than silent.

---

## Decision 6 — the three bench defects **and** the flaky gate all take rows

`0120` decision 5 refused to open 4.0.0 with the qualified-path defect unowned; `0128`
decision 5 extended that to `DEF-61` and `DEF-62`. **The principle is extended a second
time rather than reinvented, and this time it reaches four items.**

**The three bench defects — `P17-R1`, `P17-R2`, `P17-R3`.** Each already carries a named
fix direction in its register entry and a real captured artefact to prove a fix against.
Two sit on seams this release reopens anyway, which is why the timing is right rather
than merely dutiful:

- **`DEF-70`** — all 32 corpus `.TcPOU` files write code directly under
  `<Implementation>`, a form TwinCAT XAE does not recognise, so **XAE cannot load the
  corpus as a project at all**. A fixture defect, not a product defect — the product
  writes real-form files back losslessly. But this release is **extending the corpus for
  four new language families**, so the corpus is open on the bench anyway. The fix
  direction is a genuine fork the register entry states and this gate does not pre-empt:
  rewrite the 32 POUs into `<ST>`-wrapped form and re-pin every suite that reads them,
  **or** add a second real-form project beside the corpus. **`P17-R1` decides it**, and
  its blast radius — every suite reading the corpus gets re-pinned — is why it gets its
  own row rather than riding inside the breadth work. That narrower option was put and
  declined.
- **`DEF-71`** — a runtime that has never had a configuration activated cannot receive a
  deploy: the route refuses it as unreachable while `deploy.classify` maps the identical
  report to the `loading` phase the watch was written to climb from, and the guidance
  points at ports and routes instead of the first activation. **The two halves of the
  product disagree with each other.** It is fail-closed and writes nothing — not a safety
  defect — but it is the first thing a real engineer meets on a new bench. It sits on the
  deploy/pre-flight seam **`P17-N` opens anyway** for OPC-UA. The pre-flight and the route
  are a `run-block` §5 surface, so **`P17-R2` is `attended` and takes its own record.**
- **`DEF-72`** — the telemetry reader refuses a genuine TwinCAT Scope export at row 2;
  the real format is TAB-delimited with a 24-line preamble, one time column per channel,
  a decimal comma and a trailing `EOF`, and nothing like the two hand-authored fixtures.
  The real export is **already committed** as `testdata/scope/twincat-scope-bench.csv`,
  so the fix has its proof waiting.

**`DEF-68`'s residue — `P17-R4`, and it is measured before it is fixed.** Preflight Gate 9
gates **every push in this repository**, and at `P16-L`'s measured rate — 2 failures in 12
whole-suite runs — roughly **one close in six** across a phase this size halts for no real
reason. That is not the worst of it: the standing temptation is to re-run until green,
which is exactly how a real failure would eventually be waved through. **`P17-R4` tells
the two candidate mechanisms apart first** — a test-timing assumption that a loaded
parallel suite breaks, or a genuinely lost cancel in the executor after the last
checkpoint. If it is the test, the same row fixes it. **If it is the executor, the fix
takes its own row and its own record**, because that is a product defect on the job
lifecycle. The third option — relax the assertion and move on — was put so the record
shows it was weighed, and is **refused**: `CLAUDE.md` forbids weakening a gate to make it
pass, and if the cause is a lost cancel that option hides a real defect behind a
deliberately blinded gate.

**`P17-R4` should run first.** It is not dep-locked to anything beyond `P16-L`, and the
scheduling note is recorded rather than encoded as a dependency: **every other row in the
phase pays for the coin flip at its close until this one lands.**

**A note on where the fix may land.** `DEF-68`'s residue lives in a **C# test** under
`frontend/AutomationAI.Tests/`. `0081` decision 7's functional-versus-cosmetic test —
*"if this change landed and the list of things the product can do did not get longer, it
is cosmetic"* — was written about `frontend/**` **product** code and does not cleanly
decide a test file. **This gate does not stretch it.** `P17-R4` may touch the test; if the
measurement implicates `backend/app/**` instead, the fix goes there and `0081` decision 7
never arises. If a session finds itself wanting to change `frontend/**` product code, that
is a different question and it **halts**.

---

## Decision 7 — model routing: `0080` decision 5 applies **unmodified**, and nothing is granted

`0128` decision 4 spent `0080` decision 5's standing 4.0.0 pre-endorsement. **Nothing
stands in reserve for 5.0.0**, and `0134` decision 5 — *"Fable authors, Opus 5 executes,
Fable reviews"* — **has expired by its own terms**: its words were *"carrying forward
throughout 4.0.0"*, and 4.0.0 is cut. Carrying it into Phase 17 would therefore be a
**fresh grant**, not a continuation. It was put as exactly that, as a first-class option
with its record of having worked, and was declined.

**Resolution: the standing default, unamended.**

- **Opus 5 is the default** for every Phase 17 row.
- **Fable 5 is the recorded escalation** — a halt after two exhausted fix attempts, or a
  `DEF-nn` surviving closure attempts in two sessions, carries the sentence *"recommend
  elevation to Fable 5"*. Unlike Phase 16 under `0128` decision 4, **that sentence works
  again**, because a tier sits above the default.
- **A frontier model is the floor on safety-critical rows** — `P17-N` (OPC-UA on the
  interlock allowlist), `P17-O` (the MCP server), `P17-R2` (the deploy admission line),
  and any row that reaches the rule library's self-editing half. Opus 5 meets that floor.
- **Nothing is spent and nothing is held in reserve.** `0080` decision 5 is left standing
  verbatim, and this decision exists mainly to say so — the same reason `0107` decision 6
  existed.
- **The operator may override per row at its own gate**, exactly as `0134` decision 5
  invited and as `P16-D` and `P16-K` each used.

**Autonomy.** No Phase 17 row is granted `auto`. `ping` is the maximum any brief may
confer. **`P17-N`, `P17-O` and `P17-R2` are `attended`.** The four **L1** rows — `P17-C`,
`P17-H`, `P17-K`, `P17-M` — are never `auto` under `0080` decision 3, independently of
this clause.

---

## Decision 8 — Phase 17, **twenty-one rows**

| Row | Lane | Dep | Scope |
|---|---|---|---|
| `P17-A` | PLAN | `P16-L` | The 5.0.0 envelope record: the rule-library surface, `/config/rag`, the MCP server's opt-in surface, OPC-UA's entry shape on `/config/sitl`, MySQL introspection config. Addition only; freeze test moves with it; `API_VERSION` re-derived, not cited |
| `P17-B` | L2 | `P17-A` | The rule-library footing (`0034`): storage format, selection and listing, versioning of language knowledge, on `load_template()`'s seven-template loader seam. **The self-editing half is not built** — `0034` decision 4 |
| `P17-C` | **L1** | `P17-A` | **The parser registry** — dispatch across parsers in `graph/project_walk.py`, replacing the direct `StructuredTextParser` import. `base.py:172-173`'s deferred concern. **Serial lane, one writer** |
| `P17-D` | L2 | `P17-B`, `P17-C` | QuickScript parser (hand-rolled, no grammar exists) + the InTouch CSV tag dictionary reader. First producer of `script` and `hmi_tag` |
| `P17-E` | L2 | `P17-B`, `P17-C` | SQL parser on `tree-sitter-sql` + MySQL introspection, **read-only account, no DDL/DML ever** (§10). First producer of `db_table`, `db_column`, `db_routine` |
| `P17-F` | L2 | `P17-B`, `P17-C` | C++ parser on `tree-sitter-cpp`. Domain `app`, which does **not** case-fold |
| `P17-G` | L2 | `P17-B`, `P17-C` | C# parser on `tree-sitter-c-sharp`. Domain `app` |
| `P17-H` | **L1** | `P17-D`, `P17-E`, `P17-G` | **Cross-domain routing**: `tag_bind` (HMI tag ↔ PLC symbol via tag dictionaries and symbol exports) and `sql_touches` (script/app ↔ SQL by heuristic extraction from string literals), each carrying `confidence` and `evidence` through the existing identity ladder. **Serial lane, one writer** |
| `P17-I` | L2 | `P17-H` | The page: cross-domain path rendering with confidence values |
| `P17-J` | L4 | `P17-I` | **Criterion 3**: the four-domain fixture and the drill — HMI tag → QuickScript → ST → SQL rendering in the graph UI with confidence values. `0081` decision 2's re-add, discharged |
| `P17-K` | **L1** | `P17-A` | RAG: the vector index — chunking, the `vec0` table's **first producer**, dimension stamped at creation. **Serial lane, one writer** |
| `P17-L` | L3 | `P17-K` | RAG retrieval into the context builder, and `/config/rag`. Ships no model (decision 5) |
| `P17-M` | **L1** | `P17-A` | **PageRank**, seeded by query or selection, feeding the context budget manager; measured against today's degree ordering on the golden set. Retires `BLUEPRINT_V2_5.md:104`'s false `[v1.0: shipped]`. **Serial lane, one writer** |
| `P17-N` | L2 | `P17-A` | **OPC-UA**: client, connection pre-flight, browse and read; the allowlist's second transport case. **No write path** (decision 2). **Safety-critical — own record, `attended`** |
| `P17-O` | L2 | `P17-A`, `P17-L` | **The MCP server** — graph queries, RAG search and report retrieval as tools/resources, stdio + optional localhost HTTP, opt-in, **read/query only** (§10). **Safety-critical — own record, `attended`** |
| `P17-R1` | L4 | `P16-L` | `DEF-70`: the corpus XAE cannot load. Rewrite the 32 POUs into `<ST>` form and re-pin every suite that reads them, **or** add a real-form project beside it — the fork is this row's to decide |
| `P17-R2` | L2 | `P16-L` | `DEF-71`: the deploy admission line. Either admit a report whose failing step is `device_info` with AMS `0x6`, or make the guidance name the first activation — and never tell the loopback case to add a static route. **`run-block` §5 surface — `attended`** |
| `P17-R3` | L2 | `P16-L` | `DEF-72`: a Scope-export arm in `read_log`, recognised by its `Name\tYT Scope Project` first line, pinned by the committed real export |
| `P17-R4` | L4 | `P16-L` | `DEF-68`'s residue: **measure the mechanism first** — test-timing assumption or lost cancel — then fix the test in this row, or open a row and a record if the executor is implicated. **Run this first** |
| `P17-Y` | L4 | `P17-J`, `P17-L`, `P17-M`, `P17-N`, `P17-O`, `P17-R1`, `P17-R2`, `P17-R3` | The 5.0.0 acceptance drill on the **installed product**, `P13-L`/`P14-J`/`P16-J`'s shape |
| `P17-Z` | L4 | `P17-Y`, `P17-R4` | The 5.0.0 version cut: changelog, the three package declarations, an annotated `v5.0.0` tag, `API_VERSION` re-derived against the contract, and the `[v1.0: deferred]` markers this release discharges trued as `0120` did for 3.0.0 |

**Twenty-one rows, and the count is derived rather than estimated.** Five parser-side
rows follow from decision 1, four L1 rows from where the code lives, two safety-critical
transport/exposure rows from decisions 2 and 3, three RAG/scoring rows from decisions 5
and `0081` decision 1, four defect rows from decision 6, and the envelope/drill/cut
bookends every release carries. **A fix wave — the Phase 17R shape `0122` and `0161`
each opened at a disposition gate — is not counted here and is not pre-authorised.** If
this release earns one, it is opened by its own review's disposition gate, as both
previous waves were.

**Briefs are authored per block, immediately before execution — not here.** `0107`'s
measured precedent, restated at `0128`: twelve Phase 14 briefs landed in twelve separate
commits while the gate record landed alone. `0081` decision 9 stated the reason —
*"thirteen briefs do not fit one honest session"*, and twenty-one fit less. `0080`
decision 3's author-then-execute split is unchanged, and `0085` decision 2's
one-block-one-context rule binds **with its precondition intact: do not reset context at
a `spec:-` boundary**, because after a reset the brief is the only surviving state.
`0161` decision 18's **200k target / 300k ceiling** per row binds every brief authored
into this phase; a row that will not fit is split at authoring, not discovered oversized
in flight.

---

## Consequences

- `ROADMAP.md`'s 5.0.0 row retires *"Gate record owed"* and cites this record. Its
  **6.0.0 row gains two things** — OPC-UA's controller-write path and the MCP client —
  so decision 2's and decision 3's moved commitments have a visible home in the index
  and not only in this record's prose.
- `0081` decision 1's 5.0.0 entry is **narrowed in daylight**. A reader finding that
  table alone would see OPC-UA and MCP promised whole at 5.0.0; the table now points here.
- **The eight producerless kinds `0077` decision 2 catalogued are fully retired by the
  end of this release** — `network_exchange` at `P13-I`/`P13-J`, and the remaining seven
  here. Retired by being **built**, never by being deleted. That failure shape, which
  `0077` named and two gates have chipped at, closes.
- **Four rows are lane L1 and they are serial with one another.** This is the release's
  hardest scheduling constraint and the one most likely to be violated by a
  well-meaning fan-out. It is on the board rows, not only here.
- **Criterion 3 is discharged**, the last of `0077` decision 2's two descoped criteria —
  criterion 7 having landed at `P13-J`. `MILESTONE_2_MASTER_OUTLINE.md` §5's row 3 still
  reads *"none — unreachable in the slice"*; `P17-J` updates it from its own evidence,
  exactly as `P13-J` did for row 7.
- **Blueprint markers become this release's to true at the cut**: §1's C++/C#,
  QuickScript/ArchestrA and MySQL; §5 panel 3's RAG; §6's tree-sitter, QuickScript
  extraction and cross-domain routing; §4 and §10's MCP, **partially** — the server half
  only, with the client half's marker left standing and its reason recorded.
  `BLUEPRINT_V2_5.md` is **read-only**; markers are trued at the version cut, as `0120`
  did for 3.0.0's eight corrections and `P16-L` did for 4.0.0's ten.
- **§6's PageRank claim is the one marker that is wrong in the favourable direction** —
  `[v1.0: shipped]` against a 15-line file with no definitions. `P17-M` makes it true
  rather than correcting it to `deferred`, which is the better of the two repairs and the
  one `0081` decision 6 anticipated.
- **Two candidates join `PROGRESS.md`**, both from decision 5 and both carrying the
  operator's words verbatim: model distribution as separately-installable packages, and
  the commissioned-card-versus-rented-window hardware question.
- **The `DEF-70`/`71`/`72` candidate bullet is discharged** by three rows and leaves the
  candidates list; `DEF-68`'s residue bullet is discharged by `P17-R4`. Both retirements
  cite block ids, per the section's own rule.
- **`DEF-68`'s register entry still reads RESOLVED and is not edited by this record.**
  `P17-R4` amends it from its own measurement, which is the only honest moment to do so.
- **Search is inert on a fresh install** until an embedding endpoint is configured. Named
  as an accepted cost so `P17-Y` does not record it as a defect.
- **The scale measurement for RAG is a standing obligation, not a gate on `P17-Z`.**
- Under the live push regime (`0129` decision 1, confirmed by `0138` decision 2) Phase 17
  pushes normally; RC-1…RC-4 bind every session in it.

## Not decided here

- **Which embedding endpoints are supported, and the documented minimum model.**
  `P17-L`'s brief names the candidates; the minimum is measured, not asserted.
- **Whether a commissioned 16 GB card replaces the rented DGX window.** The operator
  deferred it in terms — *"this can be explored in a later session"* — and no Phase 17
  row may resolve it. `0081` decision 8 stands until a record says otherwise.
- **What a model "package" is.** Decision 5's second rider; a candidate, not a design.
- **Whether the rule library may be edited by the model.** `0034` decision 4 flagged it
  safety-critical and did not pre-approve it. `P17-B` builds the library and **not** that
  half; a block that ever builds it halts for its own record.
- **The `DEF-70` fork** — rewrite the corpus, or pair it with a real-form project.
  `P17-R1` decides it, because deciding it needs a census this session did not run.
- **The `DEF-68` mechanism.** `P17-R4` measures it. This gate deliberately declines to
  guess between a test-timing assumption and a lost cancel, because the guess would
  choose the fix.
- **The MCP client**, and **OPC-UA's controller-write path.** Both owed by 6.0.0's gate,
  both now on `ROADMAP.md`'s 6.0.0 row.
- **6.0.0's contents** beyond `0081` decision 1's table plus the two items decisions 2
  and 3 add. It takes its own gate record, and it inherits `0018`'s open substrate
  question and the certificate clock, neither pre-answered here.
- **Installer publication.** `P5-B` stays `cut`; `0056` stands verbatim, and nothing here
  may be read as pre-answering it — including for a `v5.0.0` tag.
- **Retention rules** for the vector index, the RAG configuration and the MCP server's
  logs. They join the other unanswered retention questions in their home lists rather
  than being invented here.
- **Whether Phase 17 earns a fix wave.** `0122` and `0161` each opened one at a
  disposition gate after a review; that is where this release's would be opened too.
