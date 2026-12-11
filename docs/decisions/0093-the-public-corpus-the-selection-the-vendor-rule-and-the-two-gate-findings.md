# 0093 — The public corpus: the selection on measured evidence, the vendor rule, the licence fence, and the two gate findings

- **Status:** Accepted
- **Date:** 2026-08-24
- **Decided by:** the operator, 2026-08-24, at `P13-N`'s authoring gate — run as a
  two-round grilling walkthrough, eleven questions, every candidate measured with
  `P8-A`'s own instrument against `P8-A`'s own numbers before anything was asked.
  **Every answer is binding** (`0080` decision 3); this record transcribes them *as
  applied* and the executing session does not re-put them. The selection was the
  operator's, made on the full measured table in decision 3, not on criteria alone —
  which is exactly what the row demanded (*"actual candidate projects with evidence,
  not criteria alone"*).
- **Block:** `P13-N`, lane `L4`, autonomy `attended`.
- **Model:** Fable 5 — the operator's explicit call at `P13-D`'s gate, recorded by
  `0092` decision 10 under `0080` decision 5's *"or the operator's call"* clause. The
  first block to carry that direction; the brief was authored on Fable 5 and this
  record is written by the executing session on Fable 5.
- **Helper agents:** none with write access, ever. The question was put at the
  authoring gate and answered solo — the brief records it as the fifty-fourth
  consecutive solo answer — with read-only fact sweeps used and approved. Ultracode
  does not override it (`0083` precedent, continued through `0092`).
- **Supersedes / amends:**
  - **Amends nothing frozen.** No HTTP path, no contract change, no product code.
    The corpus is data under `testdata/public/`, a *sibling* of the paid baseline's
    `testdata/project/**`, which no byte of this block touches.
  - **Implements the public half of `0081` decision 5** as `0092` decision 1
    resolved it: a corpus that is public, therefore committable, therefore
    CI-runnable by replay, therefore free to re-run forever — none of which the
    proprietary half can be. **The abstracted-twin candidate is not retired**; what
    remains of it is the cloud-RAG unlock, and the board already says so.
  - **Follows `0041`'s vendoring precedent** (entry in `THIRD-PARTY-NOTICES` in the
    same commit as the assets, upstream LICENSE byte-for-byte beside them) and
    **`0060`'s digest discipline** (stage first, digest the stored blob, publish the
    regenerating command).
- **Related:** `0081` D5/D8, `0092` D1/D10, `0041`, `0060`, `0080` D3/D5, `0027` D7
  (`testdata/**` byte-exactness), `DEF-59` (filed by this block, decision 7).

## Decision 1 — the gate's answers, transcribed and binding

1. **The four `P8-A` numbers are adjudicated on the full table, not applied as
   mechanical floors.** Two of the four are perverse as pass/fail tests: *median
   container bytes* falls when a project carries many small-but-real DUTs (more type
   definitions reads as "less complex"), and *resolver warnings* measure messiness,
   which punishes a clean project for being good. The two size numbers screened the
   shortlist; the operator adjudicated the rest. Decision 4 carries the adjudication.
2. **Licence posture: permissive preferred; copyleft admissible for the
   never-shipped corpus with the fence recorded.** Decision 6 carries the fence.
   **Unused today** — both selections are 0BSD/MIT. **Beckhoff-EULA sample material
   is excluded outright**: no redistribution right means not committable, a different
   defect than copyleft. Found live: the `TF8040` samples repository — 345 containers
   of near-real process control — has **no licence file at all**; all rights
   reserved, out.
3. **Machine logic beats sheer size.** The corpus exists so the tool is measured
   against code shaped like a plant; a framework acing its own plumbing says little
   about E-Stop paths. This eliminated the two biggest verified corpora:
   `TcOpenGroup/TcOpen` (1,162 containers, also brushing the resolver comfort zone
   under `MAX_QUERY_LIMIT = 5000`) and `Mobject-Dev-Team/mobject-core` (680).
4. **One primary, one supplement admitted only for a named gap** — a
   stitched-together set is code nobody designed. The supplement's named gap is in
   decision 2. *Round-1 rider, recorded:* future expansion into the runner-up
   corpora, and into **SQL/database access plus the other peripheral code the system
   is designed to work with** (possibly created through abstraction), is
   operator-stated intent — a candidates-section entry on the board, not this
   block's diff. Decision 9 carries the pins.
5. **Zero model calls in this block.** Ingest, measure, commit, test. Later blocks
   bring their own spend authorisations when they point tasks at this corpus.
6. **Parse tolerance: ingest completes; at least 95 percent of each corpus's
   containers reach the structured parse stage; every degraded container is a
   recorded finding.** Failures are the realism showing — but a corpus the parser
   mostly cannot read is a work-queue, not a corpus. Parser edits are forbidden in
   this block; a parse gap the corpus exposes is a finding, never a fix.
7. **Solo main line.** No writer fan-out anywhere, and none may touch lane L1 ever.
8. **Scratchpad cloning was authorised at the gate** for measurement; the executing
   session re-fetches at the pins in decision 2 and needs no new permission — the
   vendoring itself is what the operator selected.

## Decision 2 — the selection

**Primary: `Beckhoff-USA-Community/AtlantaOfficeDemos` @
`95c8cbf13449110114e2071b57460d21cd3806c8` (0BSD).** Real demo-cell code written
against real hardware — XTS mover/station cells embedding the `XTS_Base` object
model, XPlanar choreography, an IoT rig, a servo tuner. It beats the real project on
max container bytes, largest node, resolver warnings, nodes and edges, with the
closest POU/DUT/GVL mix of any candidate; it misses only the median, adjudicated in
decision 4 as a composition artifact. Its 450 ambiguity warnings come from duplicated
subtrees — the same mechanism behind the real project's 299.

**Supplement: `Beckhoff-USA-Community/PackML_PLC_Example` @
`5bec45bb19fffaf880606318bc3bf48136680eb2` (MIT).** The named gap: Atlanta contains
no PackML machine-state model, and the operator's plant is a packaging line (the
fixture's own stations are a filler and a CIP loop). This is a real
vertical-form-fill-seal machine on the industry-standard PackML pattern —
Aborting/Holding/Suspending state handlers across equipment modules — the exact shape
`P13-F`'s verifier and `P13-G`'s repair loop will face in the field.

Vendored destinations and licence identities, pinned for `E2`'s proof:
`testdata/public/atlanta-office-demos/` with upstream LICENSE SHA-256
`c8c693da104a0a1806e68e06e220fa3dfcfeb0e128e5136cf60cf3a5c1fc0031` (0BSD), and
`testdata/public/packml-plc-example/` with upstream LICENSE SHA-256
`5ae9575448f48d2466b4ed5934c09378c45a610bef9c3447bf05613ccee93c9d` (MIT). A LICENSE
hashing differently at fetch time is a halt, not a substitution.

## Decision 3 — the table the selection was made on

Vendor-view extraction, `measure_project.py` (tracked blob `fda13dfc0…`, `P8-A`'s
`SCRIPT_SHA256` byte for byte), all ingests exit 0:

| metric | real (P8-A) | fixture | **atlanta** | **packml** | xts-transport† | appdev† |
|---|---|---|---|---|---|---|
| containers | 121 | 45 | 114 | 21 | 143 | 287 |
| median bytes | 2,600 | 700 | 901 | 524 | 668 | 2,845 |
| max bytes | 64,126 | 1,677 | 76,757 | 47,024 | 108,688 | 71,330 |
| largest node (lines) | 1,716 | 31 | 1,804 | 847 | 2,333 | 1,561 |
| resolver warnings | 299 | 0 | 450 | 113 | 555 | 2,421 |
| nodes / edges | 554/735 | 95/112 | 642/771 | 169/261 | 605/673 | 2,634/4,565 |
| POU/DUT/GVL | 73/47/1 | 32/8/5 | 60/44/10 | 10/11/0 | 33/103/7 | 227/52/8 |

† Runner-ups, decision 9. Also measured and set aside: `XTS_Base` @ `a1a574ab`
(0BSD; its byte-max is a 252 KB *Ladder Diagram* file — decision 8) and
`XPlanarApplicationDemos` (too small).

## Decision 4 — the median and the warnings, adjudicated

Atlanta's median (901 against the real project's 2,600) is a **composition
artifact**: it carries 44 DUTs against the real project's 47 in a smaller total, and
a DUT is small *because it is a type definition*, not because the project is simple.
The operator adjudicated the miss as immaterial against wins on every complexity
metric that measures the thing the tool actually walks — max container bytes,
largest node span, node and edge counts. Resolver warnings were adjudicated as a
*texture* signal, not a floor: 450 arising from duplicated subtrees is the real
project's own mechanism (299) at slightly larger scale, which is what makes the
number representative rather than merely big.

## Decision 5 — the vendor rule, deterministic so the extraction is reproducible

From each upstream repository **at its pinned commit**, take exactly:

1. every file whose suffix case-folds to `.tcpou`, `.tcdut` or `.tcgvl`;
2. **excluding** any path containing a `_Libraries/` or `_Repository/` segment —
   those hold Beckhoff-proprietary library artifacts the upstream licence does not
   cover, and at the gate they held **zero** containers anyway, so the vendor view
   is the full container set;
3. plus the upstream `LICENSE` file at the corpus root;
4. preserving each file's remaining relative path, with **consecutive duplicate
   path segments collapsed** (upstream nests `X/X/…` in places); the longest
   resulting repo-relative path is asserted ≤ 160 characters and printed into the
   evidence (measured at the gate: 151 before collapsing, on a repository whose own
   checkout prefix leaves roughly 100 characters of headroom — decision 7 is why
   that margin is watched at all);
5. **`.plcproj` and every other suffix deliberately excluded.** The stats then
   reproduce the gate's numbers exactly, and the per-file
   `WARN_PROJECT_NOT_DERIVED` that results is a recorded artifact of the rule, not
   a defect.

**Extraction route, proven at the gate:** clone with `-c core.longpaths=true -c
core.autocrlf=false`, then extract **from the object store** — `git ls-tree -r
<pin>` for the list, `git cat-file blob <pin>:<path>` per file — never from the
working tree. `git show <pin>:<path>` stats the filesystem while disambiguating and
dies on long paths; `cat-file` does not. Verify **zero empty files** after
extraction: the gate caught 35 silently-empty extractions exactly this way.
`.gitattributes` already carries `testdata/** -text` plus the per-suffix rules, so
the stored blobs check out byte-identical on both CI runners with no new rule.

## Decision 6 — the licence fence

The corpus lives under `testdata/`, which no packaged artifact includes: the
installer builds from the CI locks and ships the backend bundle, not fixtures. That
fence is what would make copyleft admissible for a never-shipped corpus; it is
recorded here and **unused**, because both selections are 0BSD/MIT. Attribution
follows `0041`: one `THIRD-PARTY-NOTICES` entry per corpus — upstream URL, pinned
commit, licence name, LICENSE SHA-256, extraction rule stated — in the **same
commit** that adds the assets.

## Decision 7 — gate finding one: the ingest walker crashes on long paths (`DEF-59`)

`collect_source_files` walks with `pathlib.rglob`
(`backend/app/graph/project_walk.py:163`), and a path beyond the Windows 260-char
limit makes it **crash with `FileNotFoundError`** rather than degrade — measured at
the gate against the primary candidate's full upstream clone, which vendors Beckhoff
library blobs at depth. Two adjacent traps measured in the same sweep: `git clone`
needs `core.longpaths=true` to check the tree out at all, and `git show <pin>:<path>`
dies where `git cat-file blob` succeeds. **This block files the defect as `DEF-59`
and does not fix it** — `backend/app/graph/**` is lane L1 and forbidden here; the
vendor rule's shallow tree (decision 5, clause 4) is why the vendored corpus cannot
retrigger it. The fix is unowned.

## Decision 8 — gate finding two: a Ladder Diagram container poisons byte metrics

`XTS_Base`'s byte-max is a 252 KB `.TcPOU` whose implementation is **Ladder
Diagram**, not Structured Text. The parser scans it as text, so it lands in
`CONTAINER_BYTES` and node-span statistics while carrying no ST logic — a
metrics-poisoning shape: one such file makes a corpus look dramatically more complex
than the code the tool can actually reason about. Neither selected corpus carries
one at a size that moves its numbers, and the golden-stats test pins every figure,
so a Ladder file arriving in a future expansion **will** move a pinned number and
turn CI red rather than drift silently. Recorded so the next corpus evaluation
identifies LD/FBD implementations before trusting byte and span metrics.

## Decision 9 — the runner-ups, pinned as expansion candidates

Recorded on the board's candidates section at the gate, method-identical numbers:

- `haud-ba/XTS_TRANSPORT_LAYER` @ `e41d9694` (MIT) — 143 containers, max 108,688
  bytes, largest node 2,333 lines, 555 resolver warnings; the largest ST nodes
  found anywhere public, field-distilled motion code, DUT-heavy mix.
- `Beckhoff-USA-Community/ApplicationDevelopment_Sample` @ `7f61236f` (0BSD) — 287
  containers, median 2,845 bytes (the only candidate beating the real project's
  2,600), 2,421 resolver warnings, 2,634 nodes / 4,565 edges — the
  resolver-and-scale stress corpus, still under the 5,000-node ceiling.

Plus the Round-1 rider from decision 1.4: SQL/database access and peripheral code
(comms, motion, HMI glue — TF6420-style function blocks), possibly created through
abstraction. All of it candidate rows, unowned, unscheduled; **none of it this
block's diff**, and admitting any of it later is a gate, not a session choice.

## Decision 10 — what this block does not do

Zero model calls. No edit under `backend/app/` — the walker crash and any parse gap
the corpus exposes are findings with names, never fixes. No byte of
`testdata/project/**` or `eval/**` — the paid recordings replay against those bytes.
No third corpus, however attractive. No CI workflow change — the golden-stats test
rides the existing pytest gate. The record precedes the corpus: this file's commit
must be an ancestor of the commit that lands the assets (`E1`).
