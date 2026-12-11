# Block

**`P3-B` — Browse pane: file/POU tree, node inspector, and line-map click-through to the
true `.TcPOU` line, shown as real source.**

| Field | Value |
|---|---|
| Row | `PROGRESS.md` Phase 3 |
| Lane | `L2` (UI) |
| Dep | `P3-A` — `done` at `2e2d0e1` |
| Proof | `ev:m2-criterion-5-linemap.txt` |
| Acceptance criterion | **5** — "Finding on a `.TcPOU`-derived node jumps to the correct original XML line" (`MILESTONE_2_MASTER_OUTLINE.md:360`) |
| Brief authored | 2026-08-15, against `2e2d0e1`, row was `spec:-` |

**Execution is owed to a fresh session** per `run-block` §1.3. The operator was asked and
chose author-now/build-later — the seventeenth consecutive time that fork has been put and
answered the same way.

## This block halts by construction

It **adds a new HTTP path**. That is a change to the envelope `0026` froze, and
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude does not cover it. It also opens the
product's **first surface that returns project source text over HTTP**, which engages
`run-block` §5's path-guard clause.

Both are already decided in this brief by the operator's answers below. What the executing
session owes is **decision record `0040`**, written and committed **before** the code that
depends on it — the `0039` pattern, which landed alone at `519c289` ahead of `6b353fb`.

`P2-F` is the precedent for the whole shape: it added `/generate/{job_id}/diff`, halted by
construction for the same two reasons, and closed on a record.

# Local-only mode governs this block

`0019` is in force. `close-block.ps1` takes its `LOCAL-ONLY` path: preflight, evidence,
tick, one commit. **No push, no ledger entry, no CI watch.** RC-2/RC-3 are suspended;
RC-1 (cite a block id and SHA, never a document path) and RC-4 are not.

Run `close-block.ps1 -BlockId P3-B -WhatIf` first and read the mode line. **Halt if it
prints `PUSH` or `HALT`** when you expected `LOCAL-ONLY`.

# Model routing

`V1_SLICE_MASTER_PLAN.md:899` routes `L2` to **Sonnet**, reason *"Mechanical, against a
frozen envelope"*. **That reason does not hold for this block** — it is not mechanical and
it is not against a frozen envelope; it changes one. The brief's recommendation for the
executing session is **Opus**, on the same ground `P3-A` departed from the table.

This is a per-session operator answer and **must be re-asked at the gate**. Do not inherit
it from this document.

# Target files

**Write:**

- `backend/app/routes/source.py` — **new.** The source-window route.
- `backend/app/main.py` — one `include_router` line, in the `protected_dependency` group
  with every other API router (`main.py:95-104`).
- `contracts/openapi.json` — the new path. **Hand-maintained; nothing regenerates it from
  the app** (`test_ui_skeleton.py:283-288`).
- `contracts/schemas/SourceWindowRequest.schema.json`, `contracts/schemas/SourceWindow.schema.json` — **new.**
- `backend/app/ui/index.html`, `backend/app/ui/app.js` — the browse pane, in the **same
  document** (`0039` decision 4; `0039` Consequences says a second document is not
  pre-authorised and would owe its own record).
- `backend/tests/test_source_route.py` — **new.**
- `backend/tests/test_ui_browse.py` — **new.** A new module, not an append: `test_ui_skeleton.py`
  is `P1-G`'s record and `test_ui_workspace.py` is `P3-A`'s.
- `backend/tests/test_envelope_freeze.py` — **a deliberate tripwire update.** See fact 11.
- `docs/decisions/0040-<slug>.md` — **new**, committed alone and first.
- `PROGRESS.md` — the `spec:` field and the `P3-B2` row are already written by this
  authoring session. The executing session touches only what `close-block.ps1` writes.

**Write-forbidden:**

- `backend/app/graph/**` and `backend/app/routes/ingest.py` — **lane L1, strictly serial.**
  This block **reads** the store through HTTP only and needs no new store method. If you
  believe you need one, that is a halt (`run-block` §5, the W5-F guard).
- `frontend/**` — frozen (`0018`).
- `docs/decisions/0001`–`0039`, `docs/verification/evidence/**`, `CHANGELOG.md` history —
  frozen surfaces. A finding against one is **reported, never applied**.
- `backend/app/context/sources.py` — reuse `resolve_readable_source`, do not edit it and
  do not write a second containment check (fact 4).

# Facts this brief already resolved — do not re-derive

Each was verified first-hand at authoring against `2e2d0e1`. Re-derive only if you have
reason to think it moved.

1. **`GraphNode.span` is already in true `.TcPOU` container coordinates.** `st_parser.py:360`
   calls `line_map.resolve_span(member_path, block_kind, extracted_span)` and constructs the
   node from the result. `Span`'s docstring (`graph/models.py:190-193`) states the rule and
   the parser implements it. **This is the single most important fact in the block**: the
   click-through target needs no new computation and no contract change. It was checked
   because a documented-but-unimplemented promise is this repository's most expensive
   recurring defect (`DEF-24`, `DEF-29`).

2. **`/graph/query` returns zero edges, always** — `0027` decision 2, stated in
   `routes/graph.py:27-29` and visible in the committed fixture (6 nodes, 0 edges). **A
   parent/child tree therefore cannot be built from `/graph/query` alone.** It comes from
   `POST /graph/subgraph` with `edge_kinds:["declares"]`, `direction:"outbound"`,
   `depth:2`, seeded on the `file` node ids. Both are frozen endpoints; the tree needs **no
   contract change**.

3. **Nothing in the product serves project source.** The only `read_text` on a route path is
   `generate.py:306-308`, and it reads `<data-dir>/results/<job_id>.json` — the tool's own
   artifact, not the engineer's code. `/context/preview` returns chunk **ids**, never text.
   No source text is stored either: the `files` table has no content column. So showing a
   line of a `.TcPOU` **requires** reading it off disk at request time. This is what forces
   the new path.

4. **The containment guard already exists and is already hardened.**
   `resolve_readable_source(node_file, projects_root)` at `context/sources.py:91`, built at
   `P2-B`, with the symlink/junction-escape pin added at `P2R-B`
   (`test_context_read_boundary.py`). **`0033` decision 6 forbids a second containment
   check.** Call this one. Do not reimplement, wrap, or "strengthen" it.

5. **Decoding is already decided.** `0035` decision 4 — the diff text is a **best-effort
   decode, for display only, and says when it is lossy**. It is forced by the same root
   cause here: `unwrap` decodes down a `utf-8-sig` → `cp1252` → lossy-`utf-8` ladder
   (`twincat_unwrap.py:113-152`) and `UnwrapResult` carries **no codec** (`:84-98`). The
   source-window response follows `0035` decision 4 exactly and **invents no second decode
   policy**. A `lossy` flag on the response is the honest surface. There is an open,
   unowned candidate for recovering the codec properly (`PROGRESS.md`, "Recovering the
   codec a container was decoded with") — **it is not this block's**.

6. **The empty-declaration finding — this is why the operator chose to show source.**
   Verified by reading `testdata/st/FB_Pump.TcPOU` (87 lines) against
   `test_st_parser.py:144-171`'s asserted line numbers:

   | Node | `span.start_line` | The line's actual text | Verdict |
   |---|---|---|---|
   | `FB_Pump` (pou) | 4 | `<Declaration><![CDATA[FUNCTION_BLOCK FB_Pump` | obviously right |
   | `Run` (method) | 63 | `<Declaration><![CDATA[METHOD Run : BOOL` | obviously right |
   | `Reset` (action) | 71 | `<Implementation><![CDATA[bDone := FALSE;` | right — an action has no declaration block |
   | `Speed.Get` | 76 | `<Declaration><![CDATA[]]></Declaration>` | **right, and looks wrong** |
   | `Speed.Set` | 81 | `<Declaration><![CDATA[]]></Declaration>` | **right, and looks wrong** |

   Every line falls inside the correct XML element — line 76 sits directly under
   `<Get Name="Get">` at line 75. But a page that prints only `FB_Pump.TcPOU:76` shows a
   correct answer that a reasonable engineer would read as a defect. **A window of
   surrounding lines is what makes the correctness visible**, and that is exactly what the
   operator's Q1 answer buys.

7. **`test_fb_pump_node_kinds_and_container_spans` asserts golden numbers and never
   cross-checks them against the container's own text.** It pins `== 4`, `== 63`, `== 71`,
   `== 76`, `== 81` as literals. Nothing anywhere asserts that line 63 of the real file
   contains `METHOD Run`. **Criterion 5's machine-provable half does not exist yet, and
   this block should write it** (see The method, step 5). This is not a criticism of that
   test — it is a golden-value regression pin doing its job.

8. **`/settings` is a stub that persists nothing.** `routes/settings.py` is 17 lines: `GET`
   returns `{"api_version": ..., "settings": {}}`, `POST` echoes its argument straight back.
   The path is declared in `contracts/openapi.json`. **"Changeable in the settings" in the
   operator's answers therefore means a settings control on the page**, persisted the way
   the token already is (`sessionStorage`, `app.js:50-53`). Making `/settings` real is a
   contract-and-persistence change, is not in this block, and is named as a candidate below.

9. **The offline-first pin covers only two files.**
   `test_ui_skeleton.py:211-236` fetches `/ui` and `/ui/app.js` and checks those two bodies
   for `http://`, `https://` and protocol-relative sources. It does **not** iterate
   `committed_ui_files()`. Nothing is wrong today, but `P3-B2` will vendor a third-party
   file into that directory, and minified libraries routinely carry `http://` in a licence
   banner. **Widening that pin is `P3-B2`'s obligation, named here so it is not lost** —
   and it must distinguish a fetchable origin from a string in a comment, or it will fail on
   a correct library.

10. **The credential story is settled and this block inherits it.** `0039` decision 1: the
    page asks the human for the token and sends it as an `Authorization: Bearer` header;
    `0039` Consequences states `P3-B` "needs no credential question of its own". The new
    route registers in the `protected_dependency` group (`main.py:95-104`) like every other
    API router, so **it does not widen the unauthenticated surface `0028` decision 1
    enumerated**. Say that explicitly in `0040`.

11. **Three envelope-freeze pins will fire on the new path, and all three are tripwires
    designed to fire — none may be weakened.** `test_envelope_freeze.py`:
    - `:577-578` — `assert with_400 == {("/ingest","post"), ("/context/preview","post")}`.
      An **exact set**. A third POST declaring `400` fails it. Both existing members were
      added deliberately, at `P1-F` and `P2-B`.
    - `:580` — `assert all("500" in op["responses"] ...)`. **Every** operation must declare
      `500`. The new path must.
    - `:570-575` — a declared `requestBody` implies a reachable `422`, and `422` only on
      `post`.

    `:559-560` records that a previous brief asserted adding a `400` here tripped no pin and
    **was wrong**. Update these deliberately and record it in `0040`, exactly as `0027`
    decision 6 and `0030` did. **Never** `xfail`, skip, or loosen the equality.

12. **`0018` permits Cytoscape.js, and the incoming handoff was wrong to call this an open
    tension.** `0018:85-89` names Cytoscape.js, describes it as *"(vendored, per constraint
    2)"* — vendoring is what constraint 2 *requires* of every asset, not a loophole around
    it — and says *"For the slice, `P3-B` may use Cytoscape.js, and a flat list is the
    acceptable fallback if time runs short."* The handoff's claim of "genuine tension with
    `0018`" does not survive reading the record. **Recorded because a false halt costs a
    session too.** What `0018` does not settle is whether it is *worth* it; that was put to
    the operator, and the answer split it into `P3-B2`.

13. **Criterion 3 is orphaned and is not this block's.** The outline pairs criteria 3 and 5
    on old block `W8-D` (`:320`). Criterion 3 needs the HMI/QuickScript/SQL path, whose
    parsers are `W6-A`/`W6-C` (**both `cut`**), and its drill `W9-A` is **`cut`** too. No
    decision record dispositions it by name. `P3-B`'s row proof is
    `m2-criterion-5-linemap.txt` **only**. **Do not produce `m2-criterion-3-crossdomain.txt`.**
    Named here so a later session does not go looking for work that v1.0 deliberately
    dropped.

14. **The page already prints `node.file + ":" + node.span.start_line`** (`app.js:363-366`)
    — from a **fixture**, as a flat list, with no tree, no inspector and no click. The
    `P1-G` fixture section is what `0039`'s in-flight table said *"stays on the page until
    `P3-B`"*. **This block is that `P3-B`.** Replacing the fixture rendering with real,
    authenticated `/graph/*` calls is in scope; the fixture **files** stay committed and
    `test_ui_skeleton.py:244-292` must keep passing, because those pins are about the
    fixtures being real response bodies, not about the page rendering them.

15. **The observation recipe** (`0039`, unchanged): start the backend with
    `AUTOMATIONAI_IPC_TOKEN` and `AUTOMATIONAI_PROJECTS_DIR=testdata` set, open `/ui`, paste
    the token, ingest project path `project`. `testdata/project/` is committed and holds 49
    files. **Never rehearse under `AUTOMATIONAI_DEV_NO_AUTH=1`.**

16. **`contracts/` is `openapi.json` plus 21 files under `contracts/schemas/`.** Two new
    schema files land there.

# The questions — put to the operator at authoring, answered, do not re-ask

This follows the `P2-G` pattern (`0038`): the questions were put during authoring, one
interruption at a time, and the executing session **records them verbatim in `0040` and
does not re-ask them**. It still runs its own per-session gate (helper agents, model),
which nothing here carries.

### Q1 — what a click does (the block's core; SAFETY-CRITICAL by consequence)

Put with the fact-6 table in plain language, both options costed.

> **Verbatim answer: "Show the actual code around that line".**

The page fetches and displays a window of the real file with the target line highlighted.
This is what forces the new HTTP path, `0040`, and the fact-11 tripwire updates. The
alternative — naming `file:line` and nothing else — was recommended by the brief on scope
grounds and **was not taken**; that is recorded because the recommendation streak is not a
validation and a departure from it is the system working.

### Q2 — tree, or graph diagram

> **Verbatim answer: "Let's do plain expandable tree, with an option to also add real
> interactive node-and-edge diagram. Can be changed in the settings. We need to ensure that
> was it used will not cause a licensing issues. An acceptable alternative is writing
> something from scratch. Should be visually impressive as well as highly functional."**

Binding readings, stated so they are not re-litigated:

- The **expandable tree is `P3-B`'s** and is the default view.
- The **interactive diagram is `P3-B2`'s**, behind a **page setting** (fact 8 — not the
  `/settings` route).
- **"Visually impressive as well as highly functional" is a requirement**, not a
  nicety, and it applies to the tree and inspector this block ships, not only to the
  diagram.

### Q3 — how much source per request

> **Verbatim answer: "A window around the target line, with the amount of additional lines
> being a changeable value in the settings. Also, i'll leave this up to you, if it's part of
> a function or sub program if there's not already an indicator as to what it's a part of
> that would be a necessary addition."**

Three bindings:

- A **window**, not the whole file. Smallest exposure that does the job, for the product's
  first source-serving surface.
- The window size is a **page setting** with a default (this brief proposes ±25 lines) and a
  **server-side hard cap** that the setting cannot exceed. The cap is the security-relevant
  half and belongs in `0040`; the default is cosmetic.
- **A containment indicator is required.** "What is this line part of" — the second half of
  the answer, delegated to this brief. It is derivable with **no new contract**: the
  `declares` edges from `/graph/subgraph` (fact 2) give file → POU → member, so the
  inspector can show `FB_Pump.TcPOU › FB_Pump › Speed.Get` as a breadcrumb. This directly
  answers fact 6: an empty declaration line stops looking like a defect once the page says
  whose declaration it is.

### Q4 — block size

> **Verbatim answer: "Split: P3-B core now, diagram as its own row (Recommended)".**

`P3-B2` is created in `PROGRESS.md` by this authoring session. `0040` must **ratify the
split**, on the `0033` decision 3 precedent (which created the `P2-G` row into the board and
recorded why).

### Q5 — how the diagram gets built (`P3-B2`, recorded here so it is not re-put)

> **Verbatim answer: "I've confirmed that cytoscpace.js is open source license (MIT) for the
> core Cytoscape.js library and all first-party extensions. Use only cytospace.js and 1st
> party extensions though."**

Binding on `P3-B2`: **Cytoscape.js core and first-party extensions only.** No third-party
extension, no other library. The operator has confirmed the MIT licence; `P3-B2` still
records the licence text it actually vendors, because `P4-B`'s licence pass needs the file
in hand, not a claim about it. The brief's own recommendation was to write the renderer from
scratch and **was not taken**.

# The `OBSERVED:` designation — conferred here

**This block is designated UI-observed under `run-block` §6.** The executing session may
emit `OBSERVED:` lines.

§6 gives the designation to the plan, and this brief is the plan. Conferred rather than put
to the operator for the reason `P3-A` gave and the operator accepted: declining forecloses
it **permanently**, while conferring costs nothing if unused. **Reject it at the gate if
that is wrong.**

**Closure rests on the automated pins, not on the observation.** If the page is driven and
is visibly wrong, the block **halts** rather than closing on a recorded defect. `P3-A`'s
observation caught a real defect no gate could find; that is the point of doing it.

**The enumerated artifacts**, each named by filename with its SHA-256 to be recorded beside
it in the evidence file:

- `docs/verification/evidence/p3b-backend.txt` — the backend's redirected stdout for the
  observation run.
- `docs/verification/evidence/p3b-readback.txt` — **machine readback**: a scratch script
  that authenticates, calls `/graph/query`, `/graph/subgraph` and the new source-window
  route for `FB_Pump`, `Run` and `Speed.Get`, and prints request and response verbatim. This
  is ordinary machine evidence, is **stronger than a screenshot**, and needs no designation
  at all — it is enumerated so the `OBSERVED:` lines have something to stand next to.

**Screenshots are not enumerated, deliberately.** This harness cannot export one:
`computer{action:"screenshot"}` returns the image into the transcript with no file-export
parameter, and failed outright at `P3-A` with *"the Browser pane is not displayed"*. `P1-G`
has a committed `.png`, so it was possible once — **do not assume it still is**, and do not
write an artifact line for a file you cannot produce. If a `.png` does get exported, add it
to the evidence with its SHA-256 and say how.

*The reading this brief states rather than assumes, following `P3-A` and `0028` decision 3:*
§6 requires enumeration "by filename and SHA-256", and an artifact that does not exist when
the brief is written cannot have its hash written into it. §6 is read as requiring the brief
to **name each artifact and require its SHA-256 be recorded with it**.

No other `OBSERVED:` line is permitted in this block, whatever else is seen.

# Decidable in flight (§6.4), with the pin named

Reversible, adding no public contract. Listed so the session does not burn an operator
round-trip. Anything **not** on this list that touches the new path's wire shape belongs in
`0040`.

| Decision | Pin that must exist before it counts as decided |
|---|---|
| Tree shape and expand/collapse behaviour | none available; script behaviour. State it in the evidence and in a code comment |
| Default window size (±25 lines) and the settings control's range | a test asserting the **server** rejects or clamps a request above the hard cap. The cap is `0040`'s; the default is not |
| Breadcrumb wording and separator | a test asserting the page names the containing POU for a member node — the fact-6 mitigation, so pin the *presence*, not the glyph |
| Which URLs the page calls | **extend `test_ui_workspace.py`'s fetch-target test** to the new literals. `0039`'s highest-value pin. **Trap re-proven at `P3-A`: it scans text, so it reads comments too** — check what it actually matched and keep quoted paths out of comments |
| Whether the new page tests live in a new module | **a new module, `test_ui_browse.py`.** `test_ui_skeleton.py` is `P1-G`'s record, `test_ui_workspace.py` is `P3-A`'s |
| How a rejected path or missing file is worded on screen | a test asserting the served bytes carry the guidance. **Normalise whitespace before matching** — an `P3-A` pin failed because the markup wrapped the phrase across a line |
| Syntax highlighting of the shown source | none available. Optional; `textContent` only |

**`textContent`, never `innerHTML`.** `app.js:345-346` states the rule: node names, ids and
file paths come from parsed source and are not the page's to trust as markup. **The source
window makes this sharper, not softer** — the bytes being rendered are arbitrary file
content. There is no sanitiser in this page and there must not need to be one.

# The method

1. **B0 — verify the preconditions.** Facts 1, 2, 3, 4, 8 and 11 are the ones that would
   change the block if they moved. Re-derive them at HEAD. `run-block` §1.4: do not take a
   precondition from this brief's assertion that it held when written.

2. **Write `0040` and commit it alone, first.** Q1–Q5 verbatim, the new path's full wire
   shape, the hard cap, the fact-11 tripwire updates named in advance, the split
   ratification, the `0028`-surface statement from fact 10, and a Consequences section naming
   `P3-B2`, `P3-C` and `P4-B` by name plus an explicit "Not decided here". The `0039`
   pattern: the record lands ahead of the code that depends on it.

3. **The route.** `backend/app/routes/source.py`, registered in the protected group. The
   brief's proposal, for `0040` to ratify or change:

   - `POST /source/window` — **POST for a read is the house pattern** (`/graph/query`,
     `/graph/subgraph` and `/context/preview` are all POST reads), it keeps a file path out
     of a URL query string, and it makes `422` available.
   - Request `SourceWindowRequest`: `{file: str, line: int >= 1, before: int, after: int}`.
   - Response `SourceWindow`: `{file, start_line, end_line, target_line, total_lines,
     lines: [str], lossy: bool}`.
   - `400` with a named error code for a path the guard refuses — consistent with
     `ERR_INGEST_PATH_REJECTED` — which **fires fact 11's exact-set pin deliberately**.
     `404` for a file that resolves but does not exist. `500` declared, per fact 11.
   - `resolve_readable_source` is the only containment check (fact 4). Decode per fact 5.
   - Blocking file I/O goes through `run_in_threadpool`, as `routes/graph.py:13,35` does.

4. **The contract.** Hand-edit `contracts/openapi.json` and add the two schema files.
   `test_generate_route.py:676-693` is the pattern for pinning a new path.

5. **The criterion-5 machine test — write this before the page.** It is the block's
   strongest evidence and fact 7 says it does not exist yet. Parse
   `testdata/st/FB_Pump.TcPOU` through the real pipeline, take each node's
   `span.start_line`, read that line out of the container file, and assert:
   - `FB_Pump` → line 4 contains `FUNCTION_BLOCK FB_Pump`;
   - `Run` → line 63 contains `METHOD Run`;
   - `Reset` → line 71 lies inside the `<Action Name="Reset">` element;
   - `Speed.Get`/`Speed.Set` → the line lies inside the corresponding `<Get>`/`<Set>`
     element, **and the test states in its own docstring that the line is an empty
     declaration** so a later reader does not "fix" it.

   That converts criterion 5 from a golden-number pin into a claim about the actual file.
   **Then** assert the same through the new route end to end.

6. **The page.** Tree from `/graph/query` (`kinds:["file"]`) plus `/graph/subgraph`
   (`edge_kinds:["declares"]`, `direction:"outbound"`, `depth:2`), authenticated with the
   token `P3-A` already holds. Inspector showing kind, name, breadcrumb, file, span and the
   useful `attrs`. Click → source window with the target line highlighted. Settings control
   for window size. Replace the `P1-G` fixture rendering (fact 14); keep the fixture files
   and their pins.

7. **Preflight, review, close.** Nine gates, exit 0. `/code-review` or `/security-review`
   read-only between preflight and close, **subject to the helper-agent gate** — more
   defensible here than at `P3-A`, because this block opens a read surface.

# Execution steps

Ordered; each ends somewhere the session can stop.

1. B0 precondition re-derivation → note in the evidence draft.
2. `0040` authored, `board.ps1 -Check` still passing, committed **alone**.
3. Route + schemas + `openapi.json`, with `test_source_route.py` red first, then green.
4. `test_envelope_freeze.py` tripwires updated deliberately; state in the evidence which
   assertion changed and why it is a widening, not a weakening.
5. The criterion-5 container test (method step 5).
6. Page: tree, inspector, breadcrumb, source window, settings control.
7. `test_ui_browse.py` pins; extend `test_ui_workspace.py`'s fetch-target test.
8. Observation run per fact 15; capture `p3b-backend.txt` and `p3b-readback.txt`.
9. Preflight → review → evidence file → `close-block.ps1 -BlockId P3-B`.

**Hold the turn until the detached close reports.** Ending a turn between the evidence
commit and the tick trips `board.ps1`'s reverse-drift rule and spends the Stop guard's
once-per-session block.

# Failure protocol

- **Preflight red:** two targeted fix attempts, then halt. **Never** weaken a gate.
- **A fact in this brief is false:** stop, record the correction in the evidence, and
  re-plan the affected step. Two of `P3-A`'s brief facts were wrong; catching that is
  normal, not a crisis.
- **You believe you need a new method on `backend/app/graph/store.py`:** **halt.**
  `run-block` §5 and the W5-F guard. This block needs none (fact 2).
- **The window response cannot be produced for a container the product otherwise handles:**
  that is fact 5's territory. Flag `lossy` and say so; do not add a decode branch.
- **Anything else undetermined:** halt, set the row to `blocked` with the reason, commit
  nothing speculative, and do **not** offer a best guess in the same breath.

# Repo state at authoring time (2026-08-15, `2e2d0e1`)

Re-derive all of it; a transcribed count is stale the moment the next commit lands.

- Tree **clean**, `ahead 130`, `HEAD` `2e2d0e1567cbac402924a5eff9d80550e9d3fc4f`.
- `origin/main` `6481bf6fa1dca4b313ac4d1a8ff5b6683ccced8b` via `git ls-remote` — nothing
  pushes under `0019`.
- `board.ps1 -Check` **PASS, 48 rows, exit 0** (49 once `P3-B2` lands).
- Decisions `0001`–`0039`; **next free is `0040`**.
- `contracts/openapi.json` declares **18 paths**; this block makes it 19.
- Known-partial allowlist **empty**. `### OPEN — W5-D2 push 1` is the only OPEN ledger
  entry, deliberate (`0036`), naming a different block.

# Exit criteria

1. `POST /source/window` is declared in `contracts/openapi.json`, returns a correct window
   for a real `.TcPOU`, refuses an out-of-boundary path through `resolve_readable_source`,
   and declares `400`/`404`/`422`/`500` — with the fact-11 pins updated deliberately and
   green.
2. **Criterion 5, machine half:** for every member node of `FB_Pump.TcPOU`, `span.start_line`
   is proven against the container's own text — not against a golden number — including the
   two empty-declaration cases, honestly labelled.
3. **Criterion 5, route half:** the same claim proven end to end through the new route.
4. The page renders a tree from real authenticated `/graph/*` calls, a node inspector with a
   containment breadcrumb, and a source window with the target line highlighted.
5. The window size is adjustable on the page and the **server** enforces the hard cap.
6. No served asset reaches a network origin; no credential value appears in any committed UI
   file; the unauthenticated surface is unchanged from `0028` decision 1.
7. `0040` is committed **before** the code, and records Q1–Q5 verbatim.
8. Preflight nine gates exit 0; `close-block.ps1 -BlockId P3-B` closes `LOCAL-ONLY`;
   `board.ps1 -Check` passes at 49 rows.

**Not in this block, and not a failure to deliver:** the interactive node-and-edge diagram
(`P3-B2`), the general `ErrorEnvelope` → readable-message mapping (`P3-C`, SWEEP-A),
criterion 3 (fact 13), a real `/settings` route (fact 8, candidate), widening the
offline-first pin (fact 9, `P3-B2`), and the `backend/app/ui/**` packaging obligation
(`W6-B` / `DEF-17b`) — which **this block does enlarge**, because it adds no file to that
directory but `P3-B2` will add a vendored library to it. Name it as owed; do not solve it
here.
