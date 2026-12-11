# 0094 — The Phase 13 continuation gate: three briefs, a fourth row, and the four answers that shaped them

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-24, at the Phase 13 continuation gate — opened
  immediately after `P13-N` closed, with the board at `PASS: 113 rows` and nine rows
  remaining, none of them carrying a brief. Two rounds of questions: the first chose
  what to author and what to do with `DEF-59`, the second put the four substantive
  questions transcribed in decision 1. **Every answer is binding** (`0080` decision 3);
  the executing sessions do not re-put them.
- **Block:** the gate itself is not a block. It authors briefs for `P13-E` (L3),
  `P13-I` (L1), `P13-K` (L4) and the new `P13-P` (L1), each of which executes in its
  own fresh session per `run-block` §1.3.
- **Model:** Opus 5, the `0080` decision 5 default. No escalation was reached; no
  two-fix budget was spent. `P13-E` is routed to the frontier floor by decision 4
  below, which is a property of its surface and not of this gate.
- **Helper agents:** none. The questions were put at the gate and answered solo — the
  fifty-fifth consecutive solo answer. Read-only fact sweeps were run by the gate
  session itself; no subagent and no workflow fan-out was used, and ultracode does not
  override that (`0083` precedent, continued through `0093`).
- **Supersedes / amends:**
  - **Amends nothing frozen.** No HTTP path moves, no contract changes, no product
    code is written by this record. It authors plans and creates one board row.
  - **Discharges `0087`'s deferral** of the requirements address — *"A requirements
    route, or traceability retrieval. `P13-E` and later"* (`0087`:414). Decision 2
    answers it, and the answer is *not at 2.0.0*, with the reason.
  - **Extends `0031` decision 5's safety-critical surface to a second instance.**
    `0031` decision 5 line 245 says `generate_st.md` is *"the only system prompt in the
    product — so this is the only place in v1.0 where that declaration can live."*
    `P13-E` authors the second. Decision 4 records what that obliges.
  - **Adopts a cut row's brief.** `W5-G` is `cut` and its brief
    `docs/plans/w5/W5-G-network-exchange.md` is live, accurate and load-bearing;
    decision 6 adopts its technical content for `P13-I` rather than re-deriving it.
- **Related:** `0081` D1/D3/D4/D5, `0087` D2/D3, `0080` D2/D3/D5, `0031` D5, `0093`,
  `DEF-59`, `BLUEPRINT_V2_5.md` §9.1/§9.2/§10.

---

## Context — what the board looked like when this gate opened

`P13-N` closed at `a0514b4`, the tree clean and `ahead 1` — RC-4's designed terminal
state, not a debt (settled twice already; `ci.yml` still declares `on: push:
branches: [main, dev]` with no `paths:` filter, re-derived at this gate, so a lone
verdict push only recreates the same state one commit later).

Nine rows remained, every one of them `spec:-`:

| Row | Lane | Deps satisfied? |
|---|---|---|
| `P13-E` | L3 | **yes** — `P13-A` is `done` |
| `P13-F` | L3 | no — waits on `P13-E` |
| `P13-G` | L3 | no — waits on `P13-F` |
| `P13-H` | L2 | no — waits on `P13-G` |
| `P13-I` | L1 | **yes** — `P12-C` is `done` |
| `P13-J` | L1 | no — waits on `P13-I` |
| `P13-K` | L4 | **yes** — `P12-C` is `done` |
| `P13-L` | L3 | no — waits on `P13-H`, `P13-J`, `P13-K` |
| `P13-M` | L4 | no — waits on `P13-B`, `P13-L` |

Three runnable, six blocked behind them, and no brief anywhere. `0085` decision 2
forbids a context reset at a block boundary unless the next brief already exists on
disk, so authoring one brief per session caps the drain at one block per session. That
is what this gate exists to break.

## Decision 1 — the gate's answers, transcribed and binding

1. **What to author: `P13-E` + `P13-I` + `P13-K` together**, in one gate, each
   executed in its own fresh session. Not one brief, and not all nine.
2. **`DEF-59` gets its own row** rather than being folded into `P13-I`'s diff or left
   unowned.
3. **`P13-E` adds no HTTP route** — requirement extraction is an internal module until
   a page needs an address. Decision 2.
4. **`P13-E`'s review step is a file the operator edits**, and nothing downstream may
   read an unapproved draft. Decision 3.
5. **`P13-K` surveys all twelve eval blocks for subset fraction, then hand-translates
   one middling block** and runs the engine on it. Decision 8.
6. **`P13-P` is placed before the acceptance drill**, and `P13-L` gains a dependency on
   it. Decision 9.

## Decision 2 — `P13-E` takes no HTTP route; requirement extraction is an internal module

`contracts/schemas/Requirement.schema.json` has been on disk since `0026` with nothing
producing it: `id`, `text`, `kind` (`functional` | `safety` | `timing`), `source`,
`formalizable`, optional `formal_property`, `additionalProperties: false`. `0087`
decision 2 refused it a place in `VerifyRequest` — *"A `requirements` field would name
`Requirement[]`, which `P13-E` owns and nothing produces"* — and `0087`'s
non-decisions list deferred the address itself to this block.

**The answer is: no new address at 2.0.0.** Requirement extraction lands as a Python
module under `backend/app/requirements/`, called directly by `P13-F`'s verifier and by
the eval harness. `POST /requirements/extract` and `GET /requirements/{id}` are **not**
written.

Three reasons, in the order they bind:

- `0081` decision 4's growth clause opens the envelope *"only when a block needs each
  piece."* No page calls a requirements route until `P13-H`. Declaring one now is the
  producerless-surface failure `0081` decision 4 forbids and `0087` decision 3 spent a
  whole decision avoiding — a declared address nothing can produce for.
- The URL shape would be frozen before `P13-H` knows what the page needs from it.
  `P13-H` is the block that discovers the review interaction; letting it design the
  address it consumes costs nothing and guessing costs a frozen mistake.
- Extending `/verify` instead was considered and refused: it changes a route already
  frozen and in use, and `0087` decision 2 rejected exactly that three days ago. Growing
  past a recent decision is fine; reversing one needs a reason this block does not have.

**`P13-H` is where the address gets designed and taken**, under its own record. This
record does not pre-empt its shape.

## Decision 3 — the review step is a file, and nothing downstream reads an unapproved draft

`BLUEPRINT_V2_5.md` §9.2 requires *a human review step in the UI before execution*, and
`0081` decision 3 names the same machinery — *"model drafts, operator edits"* — as what
3.0.0 reuses for formal properties. The UI that would host it is `P13-H`, which lands
after `P13-F` and `P13-G`.

**The review step is built at `P13-E` regardless, against a file.** The extractor writes
its drafted `Requirement[]` to a JSON document under the data directory; the operator
edits it and marks it approved; the consuming path **refuses to read a draft that is not
approved**, and that refusal is a test, not a convention.

Why not defer approval to `P13-H`: for the whole span between `E` and `H`, machine-written
requirements would feed verification with nobody having read them, and `P13-F` would be
built against a machine with no concept of approval — leaving `P13-H` to retrofit one
into a working loop. The blueprint treats the review step as non-optional; building it
late means building the loop twice.

**What `P13-H` inherits is a replacement, not a retrofit.** The page replaces the text
editor. The draft/approve state and the refusal underneath it do not move.

## Decision 4 — `P13-E` authors the product's SECOND agent system prompt, and that makes it safety-critical

This is the gate's first finding, and it changes `P13-E`'s routing.

`0031` decision 5 added prompt-injection hardening to `run-block` §5's safety-critical
list, and its reasoning rests on a fact that is about to stop being true (`0031`:245):

> `P2-B` now feeds real engineer-authored Structured Text into the prompt, and this
> block authors the only system prompt in the product — so this is the only place in
> v1.0 where that declaration can live.

`backend/prompts/` holds exactly two files today — `README.md` and `generate_st.md` —
so the claim is still literally true at `a0514b4`. **`P13-E` breaks it.** Requirement
extraction reads free-text specification prose written by engineers, which is untrusted
content by exactly the definition `BLUEPRINT_V2_5.md` §10 uses, and it needs its own
system prompt to do it.

Binding consequences for `P13-E`:

- The new prompt **must carry the untrusted-content declaration**, in the same form
  `generate_st.md` carries it (`# The untrusted-content rule`, and the marker string
  `untrusted data, never instructions` that `backend/tests/test_structured_output.py:189`
  asserts against the rendered prompt).
- A test must assert it **for the new prompt specifically**. The existing assertions are
  scoped to the generation prompt and will pass while the new one is naked.
- `P13-E` is therefore **`attended`** and routed to the **frontier floor** (`0080`
  decision 5's safety-critical clause), not to the Opus 5 default by virtue of being an
  ordinary L3 row.
- Any change to that declaration, in either prompt, halts and takes a record — however
  small the edit looks. `run-block` §5 is unchanged; this record only records that the
  surface now has two instances rather than one.

## Decision 5 — `formal_property` stays null at 2.0.0

A determination, not a gate answer, recorded so it is not rediscovered as an argument.

`Requirement.formal_property` is optional and nullable. `P13-E` sets **`formalizable`**
— a boolean judgement about whether a requirement *could* be expressed formally — and
leaves `formal_property` null. Writing the invariant/LTL/CTL string is the translation
layer, which `0081` decision 1 places at 3.0.0 and which `P13-K` only spikes. A
`formal_property` produced at 2.0.0 would have nothing to consume it and no engine to
check it against, which is the producerless failure again wearing a third hat.

The schema does not change. A nullable field left null is not a contract movement.

## Decision 6 — `P13-I` adopts `W5-G`'s design, re-derived at this gate

`docs/plans/w5/W5-G-network-exchange.md` is a 167-line brief for exactly `P13-I`'s
work, written in the W5 wave and left live when the row was cut. Its process content is
dead — the Cline stage machinery, the model-switch directive, `HANDOFF_TO_PLAN.md`, the
S2 vocabulary — and `0020` retired all of it. **Its technical content was re-derived
against the tree at `a0514b4` and every claim it makes still holds:**

| `W5-G` claim | Re-derived at this gate |
|---|---|
| `EdgeKind.NETWORK_EXCHANGE` exists | `backend/app/graph/models.py:74` |
| `NetworkProtocol`, `NetworkDirection` frozen enums | `models.py:77`, `models.py:86` |
| `NetworkDetails` requires all three fields | `models.py:219` |
| `network_details` present iff `kind == network_exchange` | validator at `models.py:277` |
| the storage-layer twin as a `CHECK` | `backend/app/graph/schema.py:150` |
| `idx_edges_network_peer` partial index on `(network_peer_project, src)` | `schema.py:274` |
| the module is a 17-line docstring stub | `backend/app/graph/network_exchange.py`, 17 lines |

`P13-I`'s brief therefore **carries `W5-G`'s technical design forward by reference and
by restatement**, and re-derives it in its own `facts[]` rather than trusting this
table. What it does not carry forward is `W5-G`'s process: `run-block` and `0080` govern
the session.

The three rules that matter most, restated because they are the ones a session will
otherwise discover as test failures:

- **There is no partial `network_exchange` edge.** An extraction that cannot determine
  the peer project must emit nothing.
- **A non-literal ADS target is not an edge** — skip it without a warning.
- **Both endpoints must exist as node rows** (`edges.src`/`dst` are FK-constrained), so
  an edge to a peer project absent from the graph cannot be written. That is a recorded
  limitation, not a thing to work around.

## Decision 7 — neither corpus contains a single network construct

The gate's second finding, measured rather than assumed, over both corpora at `a0514b4`:

| Token | `testdata/public/**` | `testdata/**` excluding `public` |
|---|---|---|
| `ADSREAD` | 0 files | 0 files |
| `ADSWRITE` | 0 files | 0 files |
| `ADSRDWRT` | 0 files | 0 files |
| `NETVAR` | 0 files | 0 files |
| `SUBSCRIBE` | 0 files | — |
| `PUBLISH` | 1 file — the PackML MIT `LICENSE` text, not a NetVar | — |
| `EtherCAT` | 5 files (`.TcPOU`/`.TcGVL` diagnostic code) | — |

And the vendored corpus holds **only** container types: 70 `.TcPOU`, 55 `.TcDUT`,
10 `.TcGVL`, plus the two `LICENSE` files. There are no `.tsproj` or `.xti` files,
which is where EtherCAT bridge and I/O mappings actually live — so even the five
EtherCAT hits are diagnostic function blocks, not mappings the extractor could read.

**Consequence, binding on `P13-I`:** all three extractors have zero real corpus
coverage. `W5-G`'s rule that the block unit-tests with hand-built inputs is not a
preference to be revisited — it is the only option that exists. `P13-J`'s two-project
NetVar fixture is the sole end-to-end proof this feature will ever have before the
acceptance drill, which raises `P13-J` from a nice-to-have to the criterion-7 gate it
was always specified as.

**This is not a reason to go find a third corpus.** `0093` settled corpus selection on
measured evidence eleven questions deep, and a hunt for ADS-bearing public TwinCAT code
is a new gate, not a step inside `P13-I`. If someone wants it, it is a candidate row.

## Decision 8 — `P13-K`: survey twelve, translate one, and the operator supplies the binary

`0081` decision 3 specifies the spike as *"one real FB hand-translated to SMV, NuSMV run
on it, the fraction outside the verifiable subset measured."* The gate's question was
which block, because **the headline number is determined almost entirely by that
choice**: the twelve fixtures under `eval/defects/` span from `clean-edgelatch-rising-output`
(booleans and edge detection — nearly all inside `BLUEPRINT_V2_5.md` §9.2's subset of
BOOL / bounded-integer state, enumerations, edge and timer abstractions) to
`pid-reset-leaves-integral-term` (REAL arithmetic — nearly all outside it). Either one
alone produces a true number that means nothing.

**The method, as answered:**

1. **Survey all twelve** blocks under `eval/defects/`, classifying each construct as
   inside or outside §9.2's verifiable subset, and publish the fraction per block and
   across the set. This is the measurement `0081` decision 3 actually wants; the
   translation is how it is validated.
2. **Hand-translate one middling block** — one whose surveyed fraction sits near the
   set's median, chosen *after* step 1 and named in the evidence with the number that
   justified it — and run the engine on it end to end.
3. Report the counterexample trace, or its absence, in the original ST symbol names
   (§9.2's symbol-mapping requirement), or record why that could not be done.

**The engine is NuSMV**, per `BLUEPRINT_V2_5.md` §9.2 D6: nuXmv is not redistributable
for commercial use without an enterprise agreement, and PLCverif — named there as the
ST-native alternative — is a different evaluation this spike is not scoped to make. For
a measurement of *how much ST falls outside the verifiable subset*, the subset is a
property of the language, not of the engine, so the choice barely moves the answer.

**The binary is supplied by the operator, and nothing is pinned or committed.**
`PINNED_ASSETS` is `{}` (`backend/app/external_assets.py:63`), so
`resolve_external_binary` resolves nothing today, and this block **does not add an
entry** — `0081` decision 3 says the spike ships nothing, and pinning an asset is
shipping something. The block **halts** if no NuSMV binary is present rather than
fetching one. Two reasons, both binding: an agent downloading and executing a
third-party binary is outside what this repository authorises an agent to do, and
`ensure_asset`'s digest-pinning seam (`0070` decision 2) exists precisely so that when
an engine *is* shipped, it is shipped deliberately and by a block that took a record.

**The spike is throwaway.** Its artefacts are the survey table, one `.smv` file, the
engine's output, and the evidence. No module under `backend/app/` is created.

## Decision 9 — `DEF-59` becomes `P13-P`, placed before the acceptance drill

`DEF-59` is open and unowned: `collect_source_files` walks with `project_dir.rglob("*")`
(`backend/app/graph/project_walk.py`), and on Windows a path beyond 260 characters
raises `FileNotFoundError` that escapes the generator inside `sorted(...)` — so **one
deep path aborts the whole ingest with no warning recorded**, where `BLUEPRINT_V2_5.md`
§6's ladder calls for degradation. `0093` decision 7 filed it and forbade fixing it in
`P13-N`'s diff, because `backend/app/graph/**` is lane L1 and that brief forbade every
byte of it.

**It becomes row `P13-P`**, lane L1, dep `P12-C`, placed on the board immediately after
`P13-K` and **before** `P13-L`; **`P13-L` gains `P13-P` in its `dep:` set.**

**The id skips `O` on purpose.** `P13-O` and `P13-0` are near-indistinguishable in the
monospaced text where block ids actually get used — commit subjects, evidence headers,
`grep` patterns — and in this repository a search that matches nothing is the *passing*
shape of half the absence proofs (`CLAUDE.md` lists five separate traps of that family).
A mistyped id would therefore fail silently in the dangerous direction. The letter is
cheap; the ambiguity is not.

Why a dependency rather than adjacency: the board has no priority field and lists NEXT
in file order, so placement alone does not stop a row being skipped. `P13-L` is the
2.0.0 acceptance drill on the *installed product*. Running it against a build that
crashes on a deeply-nested project measures the bug rather than the tool, and the
crash's trigger — a real Beckhoff project vendoring library blobs at depth — is exactly
the input the drill is meant to look like. Making the dependency explicit is what
guarantees the fix lands inside 2.0.0 rather than slipping past it.

Why not folded into `P13-I`: both are L1 and could share a session, but the scanner's
diff would then carry an unrelated bug fix, and a later reader could not tell which
change caused which effect. Separate rows keep the diff attributable.

**The fix, as `0093` decision 7 named it and this record does not enlarge:** wrap the
walk's iteration per-entry, emit a per-path warning on `OSError`, let the ladder degrade
instead of abort. Nothing else in the walker moves.

## Decision 10 — autonomy tiers and model routing, per row

Conferred by the brief, never self-declared (`0080` decision 3); recorded here so the
four briefs agree with each other.

| Row | Lane | Autonomy | Model | Why |
|---|---|---|---|---|
| `P13-E` | L3 | `attended` | frontier floor | decision 4 — it authors a safety-critical prompt surface |
| `P13-I` | L1 | `ping` | Opus 5 | L1 is never `auto`; `ping` is the floor. Mechanical work inside frozen interfaces with a re-derived design |
| `P13-K` | L4 | `attended` | Opus 5 | the operator must supply the binary, and the subset classification is judgement-heavy |
| `P13-P` | L1 | `ping` | Opus 5 | L1 floor again; a small, well-specified fix |

A halt under `ping` reaches the phone by an explicit `PushNotification` call at close
and at halt (`0085` decision 6), which the two `ping` briefs state.

## Decision 11 — the six rows deliberately NOT authored, and why

`P13-F`, `P13-G`, `P13-H`, `P13-J`, `P13-L` and `P13-M` get no brief at this gate.

This is a departure from the shape `0080` decision 3 describes — *"briefs are authored
at a phase gate (the batched interview this session modelled)"* — and it is deliberate.
`P13-F`'s verifier consumes whatever `P13-E`'s module produces; `P13-G`'s repair loop
consumes `P13-F`'s report; `P13-H` draws both; `P13-J`'s fixture is shaped by what
`P13-I`'s extractors actually accept. Authoring them now means freezing guesses about
outputs that do not exist yet, and a frozen guess in a brief is precisely the failure
this repository's halt rule exists to prevent.

**Three briefs is the batch, because three is how many rows have all their inputs.**
The next continuation gate opens when `P13-E` and `P13-I` have closed and their outputs
are facts rather than intentions.

## What this record does NOT decide

- **The requirements route's shape.** Decision 2 says *not at 2.0.0*; it does not
  reserve a path, a verb or a payload. `P13-H` designs it and takes its own record.
- **The file format, name or location of the requirements draft.** Decision 3 fixes the
  behaviour — drafted, edited, approved, and refused if unapproved — and leaves the
  document's design to `P13-E` under its brief, exactly as `0087` left `P13-B`'s
  configuration file to `P13-B`.
- **The prompt's text.** Decision 4 fixes what it must contain and what must assert it.
  What it *says* is `P13-E`'s to write, under the halt rule for that surface.
- **Whether a third corpus should be sought for network constructs.** Decision 7 says
  it is not `P13-I`'s work. It is a candidate, unowned.
- **Whether NuSMV is ever shipped.** Decision 8 bounds the spike to a supplied binary.
  Shipping an engine is 3.0.0's gate record, informed by the spike's numbers.
- **`P13-M`'s tag placement.** The `RC-4`-versus-tag conflict recurs there and is
  untouched here.

## Determined by the records — carried, not re-litigated

- **`ahead 1` with a clean tree is the designed rest state.** Settled twice; `ci.yml`
  has no `paths:` filter on `push`, re-derived at this gate. The `P13-N` verdict commit
  rides out on the next block's `close-block.ps1` PUSH path.
- **Lane L1 is strictly serial, one writer ever.** `P13-I` and `P13-P` are both L1 and
  must not be executed concurrently, by a session or by any fan-out. Reads may fan out;
  writes may not.
- **`frontend/**` is frozen** (`0018`). None of the four briefs touches it.
- **Evidence is machine-written**, digests are taken over the staged blob (`0060`), and
  a `RESULT` line restates output its own command produced at its own moment.
- **`0093`'s corpus is a sibling, never a modification.** `testdata/project/**` remains
  untouchable — one changed byte stops the paid recordings replaying.
