# 0040 — P3-B: the source-window endpoint, the product's first surface that returns project source over HTTP

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P3-B` (`PROGRESS.md:108`), lane `L2`, `dep:P3-A` (`done` at `2e2d0e1`). Brief:
  `docs/plans/v1-slice/P3-B.md` @ `32e6b6a`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md:899` routes L2 UI work to Sonnet, reason
  *"Mechanical, against a frozen envelope"*. The brief's "Model routing" section recorded
  that **the reason does not hold for this block** — it is not mechanical and it does not
  work against a frozen envelope, it changes one — and required the answer be re-asked
  rather than inherited. The operator chose Opus at this execution session's gate.
- **Decided by:** the user. The five substantive questions (Q1–Q5 below) were put during the
  **authoring** session on 2026-08-15 and answered there, on the `P2-G`/`0038` pattern; the
  brief required the executing session to transcribe them here and **not** re-ask them, and
  it did not. The per-session gate questions — helper agents, model, and whether to reject
  the `OBSERVED:` designation — were put at this session's `run-block` §1.2 gate and are
  recorded under "The `OBSERVED:` designation" and "Model" above. Verbatim answers appear
  under each decision and in `docs/verification/evidence/m2-criterion-5-linemap.txt` §B1.
- **Scope:** `docs/decisions/` (this file only), `backend/app/routes/source.py` (new),
  `backend/app/main.py` (one `include_router` line), `contracts/openapi.json`,
  `contracts/schemas/SourceWindowRequest.schema.json` and
  `contracts/schemas/SourceWindow.schema.json` (both new), `backend/app/ui/index.html`,
  `backend/app/ui/app.js`, `backend/tests/test_source_route.py` (new),
  `backend/tests/test_ui_browse.py` (new), `backend/tests/test_envelope_freeze.py`
  (decision 5), `backend/tests/test_st_parser.py` or its successor for the criterion-5
  container test, `backend/tests/test_ui_workspace.py` (the fetch-target pin only), and
  `docs/verification/evidence/m2-criterion-5-linemap.txt`. Lane `L1`
  (`backend/app/graph/**`, `backend/app/routes/ingest.py`) **untouched** — this block adds
  no store method and needs none. `frontend/**` untouched (`0018`).
  `backend/app/context/sources.py` **untouched**: decision 4 reuses it and does not edit it.
- **Amends:** the `with_400` exact-set assertion in
  `backend/tests/test_envelope_freeze.py::test_declared_error_codes_are_each_deliverable`
  (decision 5). No decision record is amended. `0026`'s frozen envelope is **extended by one
  path**, which is what this record exists to authorise.
- **Related:** `0026` (the frozen HTTP envelope this extends), `0027` (project-path rules;
  decision 2, `/graph/query` returns no edges; decision 6, the precedent for amending a
  freeze pin in a record), `0028` (the unauthenticated surface, decision 1), `0030`
  (the read boundary and `resolve_readable_source`), `0033` (decision 6, containment is
  never re-implemented), `0035` (decision 4, the display decode), `0038`/`0039` (a record
  committed alone, ahead of its code), `0018` (the UI substrate; `:85-89` permits
  Cytoscape.js by name), `0019` (why nothing pushes), `run-block` §5 (path guards halt and
  take a record) and §6 (the `OBSERVED:` designation).

## Context

Acceptance criterion 5 is *"finding on a `.TcPOU`-derived node jumps to the correct original
XML line"* (`MILESTONE_2_MASTER_OUTLINE.md:360`). The block that owns it is this one.

Three facts, re-derived first-hand at B0 against `32e6b6a`, decide its shape between them.

**The jump target already exists and is already correct.** `GraphNode.span` is in true
container coordinates before any node is constructed:
`backend/app/parsers/st_parser.py:360` calls `line_map.resolve_span(...)` and builds the node
from the result, and `_block_span` (`:365-377`) uses `container_start_line` directly for
block-level nodes. `Span`'s own docstring (`graph/models.py:187-193`) states the rule. So the
click-through needs **no new computation and no change to any existing contract**. This was
checked because a documented-but-unimplemented promise is this repository's most expensive
recurring defect (`DEF-24`, `DEF-29`), and here the promise is kept.

**Nothing in the product serves project source.** The only `read_text` on any route path is
`routes/generate.py:308`, and it reads `<data-dir>/results/<job_id>.json` — the tool's own
artifact, not the engineer's code. `/context/preview` returns chunk **ids**; `Chunk.text`
never leaves `context/sources.py` (`:302-317` says so on its face). No source text is stored
either — the `files` table has no content column. Showing a line of a `.TcPOU` therefore
**requires reading it off disk at request time**, and there is no existing path that does.

**A correct answer, shown as a bare line number, reads as a defect.** Verified by reading
`testdata/st/FB_Pump.TcPOU` against `test_st_parser.py:144-171`:

| Node | `span.start_line` | The line's actual text | Verdict |
|---|---|---|---|
| `FB_Pump` (pou) | 4 | `<Declaration><![CDATA[FUNCTION_BLOCK FB_Pump` | obviously right |
| `Run` (method) | 63 | `<Declaration><![CDATA[METHOD Run : BOOL` | obviously right |
| `Reset` (action) | 71 | `<Implementation><![CDATA[bDone := FALSE;` | right — an action has no declaration block |
| `Speed.Get` | 76 | `<Declaration><![CDATA[]]></Declaration>` | **right, and looks wrong** |
| `Speed.Set` | 81 | `<Declaration><![CDATA[]]></Declaration>` | **right, and looks wrong** |

Every line falls inside the correct XML element; line 76 sits directly under
`<Get Name="Get">` at line 75. A page printing only `FB_Pump.TcPOU:76` would show a correct
answer a reasonable engineer would file a bug against.

Two of the brief's own facts were found wrong at B0 and are corrected here, because a record
that transcribes a wrong citation propagates it: `st_parser.py` lives at
`backend/app/parsers/st_parser.py`, **not** `backend/app/graph/st_parser.py` (the substance —
that line 360 resolves the span — held exactly); and `contracts/schemas/` holds **20** files,
not 21. Two new files make it 22. `contracts/openapi.json` declaring **18** paths was
confirmed; this record makes it 19.

## Decision 1 — a click shows the real source around the target line, which is what forces a new HTTP path (SAFETY-CRITICAL by consequence)

> **Q1 — what should clicking a node do? Verbatim answer: "Show the actual code around that
> line".**

The alternative — naming `file:line` and nothing else — was the brief's own recommendation on
scope grounds and **was not taken**. That is recorded rather than smoothed: the
recommendation streak is not a validation, and a departure from it is the system working.

**Decided: the page fetches and displays a window of the real file with the target line
highlighted.** This is the whole reason the block halts. It opens the product's first surface
that returns the engineer's own project source over HTTP, which engages `run-block` §5's
path-guard clause, and it adds a path to the envelope `0026` froze, which
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude explicitly does not cover. Neither may be
decided in flight however reversible it looks. `P2-F` is the precedent for the entire shape:
it added `/generate/{job_id}/diff`, halted by construction for the same two reasons, and
closed on `0035`.

The mitigation this buys is the one the context section names. A window of surrounding lines
is what makes the `Speed.Get` case legible: the empty `<Declaration><![CDATA[]]></Declaration>`
at line 76 stops looking like a defect the moment the reader can see `<Get Name="Get">` on the
line above it.

## Decision 2 — the wire shape of `POST /source/window`

The brief proposed a shape and left it to this record to ratify or change. Ratified with two
changes, both named below.

**Path and method: `POST /source/window`.** POST for a read is this product's house pattern —
`/graph/query`, `/graph/subgraph` and `/context/preview` are all POST reads. It keeps a file
path out of a URL query string, where it would land in server logs and browser history, and
it makes `422` available for a field out of range, which decision 3 depends on.

**Request — `SourceWindowRequest`**, `extra="forbid"`, `frozen=True`, following `GraphQuery`
(`store.py:120-135`): an unknown key is a `422`, not a window that quietly ignored half the
request.

| Field | Type | Meaning |
|---|---|---|
| `file` | `str` | The container's path **as the store holds it** — relative, forward slashes. The same string `GraphNode.file` carries. |
| `line` | `int`, `ge=1` | The target line, in **true container coordinates**. `GraphNode.span.start_line` is already in those coordinates (Context above), so the page passes it through unchanged. |
| `before` | `int`, `ge=0`, `le=200`, default `25` | Lines of context above the target. |
| `after` | `int`, `ge=0`, `le=200`, default `25` | Lines of context below the target. |

**Response — `SourceWindow`**, `extra="forbid"`, `frozen=True`:

| Field | Type | Meaning |
|---|---|---|
| `file` | `str` | Echoed as given, so a client holding several windows can tell them apart. |
| `start_line` | `int` | First line returned, 1-based, after clamping to the file. |
| `end_line` | `int` | Last line returned, 1-based, inclusive. |
| `target_line` | `int` | The requested line, echoed. Always between `start_line` and `end_line`. |
| `total_lines` | `int` | How many lines the file has, so the page can say "line 76 of 87" honestly. |
| `lines` | `list[str]` | The window's text, one entry per line, `start_line` first. |
| `text_is_lossy` | `bool` | True when characters had to be replaced to read the file as text. |

**Change 1 to the brief's proposal: the flag is named `text_is_lossy`, not `lossy`.** That is
the name `ContainerDiff` already uses for exactly this concept (`diff.py:83`), and it is the
field `0035` decision 4 created. A second name for one idea is how a vocabulary rots.

**Change 2: the response carries no containment breadcrumb.** The brief required a breadcrumb
(decision 6, Q3's second half) and observed it is derivable with no contract change. It is
therefore computed on the page from `/graph/subgraph`'s `declares` edges and is **not** a
field here. The smallest surface that does the job is the standing principle for this
endpoint, and a field that duplicates a frozen endpoint's answer is not the smallest.

**Status codes: `200`, `400`, `401`, `404`, `422`, `500`.** Every one is already a member of
the set `test_declared_status_codes_are_exactly_the_0027_set` pins
(`{200, 202, 400, 401, 404, 422, 500}`), so **that pin does not fire** — checked explicitly
rather than assumed, because the brief did not name it and an unnamed pin is how a session
discovers a tripwire by tripping it. What does fire is the `with_400` exact set; see
decision 5.

Error codes, each deliverable from the route and each named after this route rather than
borrowed. The precedent is `routes/context.py:27-33`, which declined to reuse
`ERR_INGEST_PATH_REJECTED` on the ground that sending an ingest-named code would misdescribe
the failure to a client switching on it. `ErrorEnvelope.schema.json` types `code` as an
unconstrained string with no enum, so a new value breaks no frozen contract.

| Code | HTTP | Raised when |
|---|---|---|
| `ERR_SOURCE_PATH_REJECTED` | `400` | `resolve_readable_source` refused the path, or no projects root is configured. |
| `ERR_SOURCE_FILE_NOT_INDEXED` | `404` | The path is contained but this tool has not indexed it (decision 4). |
| `ERR_SOURCE_FILE_NOT_FOUND` | `404` | The path is contained and indexed but is not on disk — a stale row. |
| `ERR_SOURCE_LINE_OUT_OF_RANGE` | `404` | The file has fewer lines than the request asks for. The message names the file's line count and says the index may be stale, because that is almost always the real cause. |

No message on any of these names a resolved absolute path — only the caller's own relative
input — so a refusal cannot be used to learn where the projects root sits or whether an
out-of-root path exists (`0027:188-190`).

**Blocking file I/O goes through `run_in_threadpool`**, as `routes/graph.py:13,35` does.

## Decision 3 — the window size is a page setting, and the server enforces a hard cap the page cannot exceed (SAFETY-CRITICAL)

> **Q3 — how much source should one request return? Verbatim answer: "A window around the
> target line, with the amount of additional lines being a changeable value in the settings.
> Also, i'll leave this up to you, if it's part of a function or sub program if there's not
> already an indicator as to what it's a part of that would be a necessary addition."**

Three bindings, the first two settled here and the third in decision 6.

**A window, not the whole file.** The smallest exposure that does the job, for the product's
first source-serving surface.

**The size is adjustable on the page, with a server-side hard cap the setting cannot
exceed.** The default is ±25 lines and is cosmetic — the brief classes it as decidable in
flight. The cap is the security-relevant half and is decided here: **`before` and `after` are
each capped at 200**, so one request returns at most 401 lines.

**The cap rejects rather than clamps**, as a `422` through the field's own declared range.
A clamp would show the engineer less than they asked for without saying so, which is the
dishonest-partial-answer failure `0027` decision 1 created `truncated` to prevent. Declaring
the bound on the model also puts it in `SourceWindowRequest.schema.json`, so the limit is
part of the published contract rather than a server-side surprise.

What the cap is and is not, stated so a later reader does not over-trust it: it bounds the
size of one response. It is **not** an anti-exfiltration control against an authenticated
caller, who can simply make more requests. The control that matters is containment
(decision 4); the cap is a bound on blast radius and a statement that this endpoint is a
viewer, not a file-download service.

**"Changeable in the settings" means a control on the page, not the `/settings` route.**
`routes/settings.py` is a 17-line stub whose `GET` returns `{"api_version": ..., "settings":
{}}` and whose `POST` echoes its argument straight back — it persists nothing, while the path
is declared in `contracts/openapi.json`. Making it real is a contract-and-persistence change
and is not this block's. The setting is held the way the token already is, in
`sessionStorage` (`app.js:50-53`, `0039` decision 2). This is a candidate row in
`PROGRESS.md`, named and unowned.

## Decision 4 — containment is `resolve_readable_source` and nothing else; the endpoint additionally serves only files this tool has indexed

**The containment answer comes from exactly one implementation.**
`resolve_readable_source(node_file, projects_root)` at `context/sources.py:91`, built at
`P2-B` under `0030` decision 1 and hardened at `P2R-B` with the symlink/junction-escape pin
(`test_context_read_boundary.py`). `0033` decision 6 forbids a second containment check
anywhere, and none is written here: this route calls that function, does not wrap it, does
not "strengthen" it, and does not edit `context/sources.py`.

**Separately, the endpoint serves only a file the graph store already holds a node for.**
This is stated as a distinct decision because it must not be mistaken for a second
containment check, and the distinction is precise: containment answers *"is this path inside
the configured root"* and still has exactly one implementation; this answers *"is this file
one the tool has indexed"*, which is a different question with a different failure mode.
It is enforced with one **frozen public read** — `store.query(GraphQuery(files=(file,),
limit=1))` — and adds no store method, so `run-block` §5's W5-F guard is not engaged.

Why it is worth an extra read: without it, `POST /source/window` turns the whole configured
projects root into a readable filesystem over HTTP for any holder of the session token. With
it, the endpoint serves what the tool has already indexed and already shows you — which is
all the browse pane ever asks for. Q3's own binding is "smallest exposure that does the job",
and this is that principle applied to the file set as well as to the line count.

**Order matters and is fixed here: containment first, membership second.** An out-of-root
path must answer `400` from the guard, never `404` from the membership check, or the guard's
signal is muddied by a second reason for refusal.

**The decode is `0035` decision 4's, reused and not re-invented.** `decode_for_display(raw)`
at `diff.py:47` returns `(text, lossy)` — strict UTF-8 where the container is valid UTF-8,
which is the overwhelmingly common case and is exact, and `errors="replace"` otherwise. It is
imported, not copied. `unwrap` decodes down a `utf-8-sig` → `cp1252` → lossy-`utf-8` ladder
(`twincat_unwrap.py:113-152`) and `UnwrapResult` carries **no codec** (`:84-98`), so the
original encoding is not recoverable here; asking `unwrap` to report it is an edit inside the
serialization gate and is a halt, not an in-flight change (`0035` decision 4). Recovering the
codec properly is an open, unowned candidate in `PROGRESS.md` and is **not** this block's.

**Line numbering is `\n`-counted, matching the line map exactly.** `twincat_unwrap.py:262`
computes `container_start_line = text.count("\n", 0, char_start) + 1`. Line *N* of the
container is therefore element *N−1* of `text.split("\n")` — **not** of `splitlines()`, which
also breaks on `\r`, `\x0b`, `\x0c` and `\u2028` and would silently disagree with the line map
on a container holding any of them. The route splits on `"\n"` and nothing else.

**`total_lines` counts a trailing newline as terminating the last line, not as starting a new
one.** `text.split("\n")` on a file ending in `\n` yields a final empty element —
`testdata/st/FB_Pump.TcPOU` ends with a newline and splits into 88 elements for a file every
other tool calls 87 lines. Reporting 88 would put "line 76 of 88" on screen for an 87-line
file: a defensible number that reads as a defect, which is the exact failure mode Context
says this block exists to prevent. So exactly one trailing empty element is dropped, and
`total_lines` is the human count.

The residual is stated rather than left to be discovered. That phantom final position is the
one line number the line map could in principle emit that this endpoint will answer `404`
for. It is unreachable for a real node: `container_start_line` is derived from the character
offset of a `<Declaration>` or `<Implementation>` block, and such a block is always followed
by its own closing markup, so its offset can never sit after the container's final newline.
No span in the committed corpus is within 12 lines of it.

A single trailing `\r` is stripped from each returned line **for display only** —
`FB_Pump.TcPOU` is CRLF, so without it every rendered line carries a visible artifact. The
numbering is unaffected because it is by index, and the stripped byte is never written
anywhere: like the decode, this is a view and only a view.

The choice of codec cannot shift the numbering, which is why the ladder's ambiguity is
harmless here: `0x0A` maps to `\n` under `cp1252` and never appears as a UTF-8 continuation
byte, so the count of newlines before a given point is the same on every rung.

**The route is registered in the `protected_dependency` group** (`main.py:95-104`) like every
other API router. It therefore **does not widen the unauthenticated surface `0028` decision 1
enumerated**, which remains `GET /health`, `GET /`, `GET /ui` and the `/ui/` static mount.
`0039` decision 1 already settled how the page obtains a credential — the human pastes it and
the script sends an `Authorization: Bearer` header — and `0039`'s Consequences states that
`P3-B` "needs no credential question of its own". It did not need one and none was asked.

## Decision 5 — three envelope-freeze pins are widened deliberately, one is checked and does not fire, and none is weakened

`test_envelope_freeze.py::test_declared_error_codes_are_each_deliverable` carries the pins
that guard the error half of the frozen envelope. The new path meets three of them.

- **`:577-578` — `assert with_400 == {("/ingest","post"), ("/context/preview","post")}`.** An
  **exact set**, and a third POST declaring `400` fails it. This is the tripwire doing its
  job. **Amended to add `("/source/window", "post")`, and still pinned exactly**, so the next
  block to declare a `400` meets the same wall. Both existing members were added the same
  way, at `P1-F` and at `P2-B` under `0030` decision 6; the test's own docstring
  (`:550-560`) records that history and records that a previous brief asserted adding a `400`
  here tripped no pin and **was wrong**.
- **`:580` — `assert all("500" in op["responses"] ...)`.** Every operation must declare `500`,
  because `unhandled_exception_handler` is registered app-wide. The new path declares it.
  Unchanged.
- **`:570-575` — a declared `requestBody` implies a reachable `422`, and `422` only on
  `post`.** The new path is a POST with a body and declares `422`, which decision 3 makes
  genuinely reachable through the `before`/`after` range. Unchanged.
- **`:481-502` — `test_declared_status_codes_are_exactly_the_0027_set`.** Not named by the
  brief. Checked: every code this path declares is already in the pinned set, so it **does not
  fire and is not touched.** Recorded because the difference between "did not fire" and "was
  not looked at" is the whole value of a tripwire.

**The `with_400` change is a widening, not a weakening**, and the distinction is the one
`0027` decision 6 and `0030` decision 6 both drew: the assertion is still an exact equality
over a named set, the new member is genuinely deliverable and is produced from the live route
by `test_source_route.py`, and the change is recorded here rather than made quietly. **No
`xfail`, no `skip`, no loosened comparison** — those are forbidden outright by `CLAUDE.md`
and nothing here comes close to needing one.

One pin is **added** in the same edit, in the same direction:
`test_request_schemas_still_match_the_models_they_were_generated_from` (`:505-534`) pins five
request schemas against the models they were generated from. **`SourceWindowRequest` becomes
the sixth.** A new request schema outside that list would be the exact drift the test exists
to catch.

## Decision 6 — the expandable tree is this block's, the interactive diagram is `P3-B2`'s, and the split is ratified

> **Q2 — a plain tree, or an interactive node-and-edge diagram? Verbatim answer: "Let's do
> plain expandable tree, with an option to also add real interactive node-and-edge diagram.
> Can be changed in the settings. We need to ensure that was it used will not cause a
> licensing issues. An acceptable alternative is writing something from scratch. Should be
> visually impressive as well as highly functional."**

> **Q4 — the combined scope no longer fits one session; split it or keep it? Verbatim answer:
> "Split: P3-B core now, diagram as its own row (Recommended)".**

> **Q5 — how should the diagram be built? Verbatim answer: "I've confirmed that cytoscpace.js
> is open source license (MIT) for the core Cytoscape.js library and all first-party
> extensions. Use only cytospace.js and 1st party extensions though."**

**Decided: the expandable tree ships here as the default view; the interactive diagram is
`P3-B2`, behind a page setting.** The `P3-B2` row was created into `PROGRESS.md` by the
authoring session, and **this record ratifies that split** on the `0033` decision 3
precedent, which created the `P2-G` row into the board and recorded why. A row that appears
on the board without a record naming it is how a plan drifts from its own history.

**"Visually impressive as well as highly functional" is a requirement, not a nicety**, and it
binds the tree and inspector this block ships — not only the diagram it defers.

**The tree needs no contract change.** `/graph/query` returns zero edges, always (`0027`
decision 2, stated at `routes/graph.py:25-34` and visible in the committed fixture: 6 nodes,
0 edges), so a parent/child tree cannot be built from it alone. It comes from
`POST /graph/subgraph` with `edge_kinds:["declares"]`, `direction:"outbound"`, `depth:2`,
seeded on the `file` node ids. Both endpoints are frozen and both are used as frozen.

**The containment breadcrumb is required, and it is Q3's second half.** Those same `declares`
edges give file → POU → member, so the inspector shows `FB_Pump.TcPOU › FB_Pump › Speed.Get`.
This is the direct answer to the empty-declaration finding in Context: a line stops looking
like a defect once the page says whose declaration it is.

**Binding on `P3-B2` and recorded here so it is not re-put: Cytoscape.js core and
first-party extensions only.** No third-party extension and no second library. `0018:85-89`
already names Cytoscape.js and calls it *"(vendored, per constraint 2)"* — vendoring being
what that constraint requires of every asset, not a loophole around it — and grants `P3-B`
its use. The incoming handoff called this a "genuine tension with `0018`" and instructed the
next session not to decide it; reading the record showed the tension does not exist.
**Recorded because a false halt costs a session too**, and a claimed halt deserves the same
check against the frozen record as a claimed permission. `P3-B2` still records the licence
text of the bytes it actually vendors, because `P4-B`'s licence pass needs the file in hand
rather than a claim about it.

## The `OBSERVED:` designation — conferred by the brief, ratified at the gate

`run-block` §6 gives the designation to the plan and never to the executing session.
`P3-B.md` confers it, enumerates the artifacts, and explicitly invites the operator to reject
it at the gate. **The operator kept it**, answering the gate question this session put.

The enumerated artifacts, each recorded with its SHA-256 in the evidence file:

- `docs/verification/evidence/p3b-backend.txt` — the backend's redirected stdout for the
  observation run.
- `docs/verification/evidence/p3b-readback.txt` — a machine readback: a scratch script that
  authenticates, calls `/graph/query`, `/graph/subgraph` and `POST /source/window` for
  `FB_Pump`, `Run` and `Speed.Get`, and prints request and response verbatim. Ordinary
  machine evidence, stronger than a screenshot, needing no designation at all.

**Screenshots are deliberately not enumerated.** This harness cannot export one, and a brief
that names an artifact the session cannot produce yields `OBSERVED:` lines with nothing
behind them.

**Closure rests on the automated pins, not on the observation.** If the page is driven and is
visibly wrong, the block **halts** rather than closing on a recorded defect.

## Decided in flight under §6.4, with the pin named

Reversible, adding no public contract. Listed so the boundary between this record and the
session's own latitude is legible later.

| Decided | Pin |
|---|---|
| Default window ±25 lines | none needed; the **cap** is decision 3's and is pinned by a test asserting the server refuses a request above it |
| Tree expand/collapse behaviour | none available — script behaviour. Stated in the evidence and in a code comment |
| Breadcrumb wording and separator | a test asserting the page names the containing POU for a member node — the *presence*, not the glyph |
| Which URLs the page calls | `test_ui_workspace.py`'s fetch-target test, extended to the new literals. It scans **text**, so it reads comments too: quoted root-relative paths stay out of comments |
| A new test module for the page | `test_ui_browse.py`. `test_ui_skeleton.py` is `P1-G`'s record and `test_ui_workspace.py` is `P3-A`'s |
| Wording of a refusal on screen | a test asserting the served bytes carry the guidance, matching against **whitespace-normalised** text |
| Syntax highlighting | none available. `textContent` only |

**`textContent`, never `innerHTML`.** `app.js:345-346` states the rule for node names, ids and
file paths. The source window makes it sharper, not softer: the bytes being rendered are
arbitrary file content from the engineer's project. There is no sanitiser on this page and
there must not need to be one.

## Consequences

- **`P3-B2`** inherits Q5's bound (Cytoscape.js core and first-party extensions only), the
  obligation to record the licence text of the bytes it vendors, and the obligation to widen
  `test_ui_skeleton.py:211-236` — which today checks only `index.html` and `app.js` for a
  network origin and so would not see one inside a vendored library. That widening must
  distinguish a fetchable origin from a string in a licence banner, or it will fail on a
  correct file.
- **`P3-C`** inherits the general `ErrorEnvelope` → readable-message mapping (SWEEP-A). This
  block words its own refusals for its own route and does not build that mapping.
- **`P4-B`** inherits the licence pass over whatever `P3-B2` vendors.
- **`W6-B` / `DEF-17b`** — `backend/app/ui/**` is packaged by nothing. This block adds no file
  to that directory, so it does not enlarge the obligation; `P3-B2` genuinely does, by adding
  the first third-party file to it. Named as owed, solved in neither.
- **The `/settings` stub** (decision 3) and **recovering the codec a container was decoded
  with** (decision 4) are candidate rows in `PROGRESS.md`, named and unowned.
- **`contracts/openapi.json` goes from 18 paths to 19**, and `contracts/schemas/` from 20
  files to 22.

## Not decided here

- **Whether `/settings` should persist anything.** A contract-and-persistence change,
  candidate row, unowned.
- **Whether `unwrap` should report the codec it decoded with.** An edit inside the
  serialization gate, and a halt by `0035` decision 4. Candidate row, unowned.
- **Acceptance criterion 3.** Orphaned: its parsers `W6-A`/`W6-C` and its drill `W9-A` are all
  `cut`, and no record dispositions it by name. `P3-B`'s proof is
  `m2-criterion-5-linemap.txt` only, and this block deliberately produces no
  `m2-criterion-3-crossdomain.txt`. Named so a later session does not go looking for work
  v1.0 dropped.
- **Whether the source window should ever serve a file the tool has not indexed.** Decision 4
  says no for this block. A future need — showing a `README` beside a POU, say — reopens it in
  a record, not in flight.
- **A second unauthenticated surface, or a second served document.** `0039` decision 4 holds:
  one page that grows sections.
