# Block

**`P8-D` — put one deliberately non-UTF-8 container in the corpus.** Adopted 2026-08-19 by
`0065`. Candidate [23].

| Field | Value |
|---|---|
| Row | `PROGRESS.md:200`, Phase 8 |
| Lane | `L4` |
| Dep | — |
| Proof | `ev:m2-p8d-lossy-container.txt` — row ships `proof:-`; set the pointer **by hand and last** |
| Record | **None expected.** The `.gitattributes` question the row raises is already answered by a rule in the file; see below |

Every line number here was derived at `439500e`. **Re-derive before relying on one.**

## The gap

`text_is_lossy` is pinned by tests and **has never been observed on a real file**. Every
existing assertion feeds `decode_for_display` a **byte literal constructed in the test**:

| test | input | line |
|---|---|---|
| `test_a_lossy_decode_reports_itself` | `b"Motorst\xe4rke := 5;\n"` | `test_diff_route.py:276-278` |
| `test_a_lossy_decode_cannot_manufacture_a_difference` | `b"<POU>Motorst\xe4rke</POU>\n"` | `test_diff_route.py:288-290` |
| `test_a_change_inside_an_undecodable_container_still_shows` | `b"<POU>Motorst\xe4rke := 5;</POU>\n"` | `test_diff_route.py:294-300` |

No file on disk decodes lossily, because all 45 indexed containers are clean UTF-8 —
`P3-C2` had to report its exit criterion 5 as *pinned by test but not observed*.

## The distinction this row will get wrong if it is not stated first

**There are two different lossy conditions in this product, with two different triggers,
two different consequences and two different observation points.** The row's own wording
("non-UTF-8") does not separate them, and a session that conflates them will build the
wrong fixture.

### Condition A — display-lossy (`text_is_lossy`). **This row's target.**

`decode_for_display` (`diff.py:47-58`) has **two rungs and no `cp1252`**:

```python
    try:
        return raw.decode("utf-8"), False
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), True
```

So **any** byte sequence that is not valid UTF-8 sets the flag.

- **Observed at:** `routes/source.py:189` (`text, text_is_lossy = decode_for_display(raw)`)
  → response field at `:224`; and `diff.py:134` → `ContainerDiff.text_is_lossy`.
- **Consequence:** display only. `0035` decision 4 — best-effort, *"refusing would leave the
  product unable to review a container class it can correctly rewrite"*.

### Condition B — parser-lossy (`WARN_ENCODING_REPLACED`). **Not this row.**

Both parser ladders have **three** rungs — `utf-8-sig` → `cp1252` → lossy `utf-8`:
`st_parser.py:513-525` (`_decode_text`) and `twincat_unwrap.py:115-145`.

- **Trigger is far narrower:** the bytes must fail `utf-8-sig` **and** `cp1252`. `cp1252`
  maps every byte except five — **`0x81`, `0x8D`, `0x8F`, `0x90`, `0x9D`** — so only those
  five reach the third rung.
- **Consequence is a parse degradation**, not a display one: the ladder notes
  `WARN_ENCODING_REPLACED` *and* falls back to regex chunking (`0012`), which changes what
  nodes the file yields.
- **Observed at:** `ingest_warnings`, written by `index_file` — `store.py:773`,
  `self._execute_warning_inserts(conn, result.warnings)`, after the per-file delete at
  `:768`.

### The trap in one sentence

**A `cp1252`-decodable high byte — `0xE4`, `ä`, the very byte the existing tests use —
parses perfectly and is still display-lossy.** That is Condition A alone, and it is exactly
what this row wants: the container indexes normally, yields its usual nodes, and *only the
view* degrades. That is `0035` decision 4's claim made real.

**A second trap, and it will produce a wrong assertion if unstated:**
`IngestSummary.warnings` counts **only the resolver's** warnings — `_persist` returns
`len(warnings)` from `resolve_references` (`project_walk.py:190-201`) and never sees the
parser's. A Condition B fixture would therefore show **`summary.warnings == 0`** while
`ingest_warnings` holds a row. Do not assert the summary count for a parser warning.

## Settled: one container, Condition A

**One file, encoded `cp1252`, containing a high byte in the `0xA0`–`0xFF` range** — a
comment or an identifier reading naturally for a German or Nordic TwinCAT project, which is
the realistic case this fixture represents. It must:

1. **Fail strict UTF-8**, so `decode_for_display` returns `lossy=True`.
2. **Decode under `cp1252`**, so the parser's rung 2 succeeds and the container indexes
   with its normal nodes and no `WARN_ENCODING_REPLACED`.

**Condition B is named and deferred, not folded in.** A fixture that also trips the third
rung would prove two things at once and prove neither cleanly — it degrades the parse to
regex chunking, so it cannot demonstrate "the container indexes normally and only the view
is degraded". The row says *one* container. A second container exercising the five
`cp1252`-undefined bytes is a **candidate**, and the executing session names it as one
rather than building it.

## Location — settled: a new sibling directory under `testdata/`

**Not inside `testdata/project/PlantLine`.** Two things break if it goes there, both
load-bearing for records already written:

| pin | where | why it breaks |
|---|---|---|
| `_corpus_count()` | `test_ingest_route.py:65`, asserted at `:254`, `:271`, `:396` | derives from `PlantLine` at run time, so it would silently absorb the new file and stop meaning what `P8-A` measured |
| `test_the_committed_corpus_still_produces_no_warnings` | `test_ingest_route.py:385-400` | pins **45 files, 0 warnings**, and its own docstring says *"`P8R-B` prices the token budget against that same corpus. Both numbers are load-bearing for records already written"* |

**Follow `testdata/ambiguous/`** — `P8R-A`'s two-container fixture, committed four commits
ago at `9fd82d5`, which exists for precisely this reason and whose comment
(`test_ingest_route.py:318-323`) says so: *"It lives beside the corpus rather than inside
it — `_corpus_count` derives from `PlantLine` at run time, and a fixture dropped in there
would move `P8-A`'s measured baseline silently."*

**Extension must be one of `.TcPOU` / `.TcDUT` / `.TcGVL`** — `SOURCE_SUFFIXES`
(`graph/project_walk.py:47`), matched case-folded at `:164`. A bare `.st` file is **never
collected**, which is why `testdata/st/Sample.st` does not appear in any walk.

**Confirm first-hand that no test walks `testdata/` as a whole** before committing it. The
`small_project_root` fixture configures `testdata` as the root, under which `st`,
`ambiguous` and this new directory all sit.

## The `.gitattributes` question — **already answered. Do not add a rule.**

The row says to settle this and not guess. Settled, by reading the file:

```
testdata/** -text        .gitattributes:6
*.TcPOU     -text        .gitattributes:7
*.TcDUT     -text        .gitattributes:8
*.TcGVL     -text        .gitattributes:9
```

A new `.TcPOU` under `testdata/` is covered **twice over**. The rule's own header states the
reason — the line-offset map anchors blocks by byte range and content hashes are taken over
raw bytes, and *"backend tests run on both ubuntu-latest and windows-latest, and a
translated fixture would produce different byte offsets on each runner."* That is this
fixture's requirement exactly.

**This is the `-text` question, and it is the right one for this row.** Do not import
`0060`'s answer: that record governs a **digest recorded in evidence** (digest the stored
blob, `git add` before digesting, no `-text` rule). Two different questions;
`P8R-A`'s brief met the other one and gave the opposite answer for the right reason.

**Verify rather than assume the rule applies:**

```bash
git add <the new fixture> && git check-attr -a <the new fixture>
```

Derived at authoring against an existing fixture — `E_ValveState.TcDUT` reports
`text: unset`, which is `-text` in force. **Expect the same string for the new file, and
record the command and its output.** `git diff` cannot answer this question; it normalises
line endings under `core.autocrlf=true` and is blind to exactly the translation being
guarded against.

## Authoring the bytes — the trap that will eat this fixture

**The Write tool cannot produce this file.** It writes UTF-8; a `cp1252` `0xE4` written
through it becomes the two-byte UTF-8 encoding of `ä` and the fixture is valid UTF-8 —
which is to say, not a fixture at all, and one that *looks* correct in every editor.

Author it at **byte level**, and **assert the bytes afterwards**:

- Write with `[System.IO.File]::WriteAllBytes`, or Python `open(path, "wb")`. **A Windows
  path in a normal Python string literal loses the character after a backslash** — `\b` is
  a valid escape and emits `U+0008` with **no** `SyntaxWarning`. Use a raw string or forward
  slashes.
- **Prove the bytes**: show the offending byte's offset and value (`od -An -tx1`, or a
  Python census of bytes > 127), and prove the file is **not** valid UTF-8 by attempting a
  strict decode and capturing the `UnicodeDecodeError`.
- **Prove it is `cp1252`-decodable** by decoding it that way successfully in the same
  transcript. Both halves, or the fixture's whole claim is unproven.
- **CRLF/LF**: count CR and LF bytes and report **both numbers**. `grep -c $'\r$'` through
  the wrapper has called a 100% LF file 100% CRLF; `od -c | grep -o '\r'` overcounts,
  and the tell is `CR > LF`, impossible for a well-formed text file. The working recipe is
  `tr -dc '\r' < f | wc -c`.

## The tests

**Red first.** The point of the row is that this has never been observed, so the observation
must be *captured*, not asserted after the fact.

1. **`text_is_lossy` is `True` for the new container, read off a real file**, through
   `/source` (`routes/source.py:189`, `:224`) — not through a byte literal. This is the
   assertion the whole row exists for.
2. **The container still indexes normally** — it is collected, indexed, and yields nodes.
   Assert `files_indexed` includes it and that it produced **no** `WARN_ENCODING_REPLACED`
   row. That is the Condition A/Condition B boundary, asserted rather than assumed.
3. **The committed corpus is untouched** — `testdata/project/PlantLine` still reports
   `_corpus_count()` files and **0** warnings. The mirror of `P8R-A`'s exit criterion 4,
   and the direct proof the fixture did not leak into `P8-A`'s baseline or `P8R-B`'s
   pricing.
4. **The diff path**, if reachable without a model call: `diff_container` over the real
   file's bytes sets `text_is_lossy` and **does not manufacture a difference** — the
   property `test_a_lossy_decode_cannot_manufacture_a_difference` pins synthetically, now
   shown on a real container. If it is not reachable without a model call, say so and
   leave it; **do not make a model call in this block.**

**The UI already branches on this flag and that branch is currently unreachable in
practice.** `test_ui_apply.py:280` asserts `renderContainer` branches on
`container.text_is_lossy`, and `:297` asserts the fetchers do **not** read it — *"a display
limit may not decide an apply"*. Note in the evidence that this fixture makes an existing,
already-guarded path real for the first time. **Do not change that JS**; `backend/app/ui/**`
belongs to `P8-C` this phase, and a second writer in one phase is how a seam gets a design
nobody made.

## Exit criteria

1. One new container exists under a new `testdata/` sibling directory, and its bytes are
   proven **both** not-valid-UTF-8 **and** `cp1252`-decodable, in the evidence, from
   commands that actually ran.
2. `git check-attr -a` on the staged fixture reports `text: unset`, with the command and
   output recorded. **No new `.gitattributes` rule was added** — assert that by derivation
   (`git diff --cached --name-only` must not list `.gitattributes`).
3. `text_is_lossy` is observed `True` **from a file on disk**, captured red first.
4. The container indexes normally and produces **no** `WARN_ENCODING_REPLACED`.
5. `testdata/project/PlantLine` still yields `_corpus_count()` files and **0** warnings.
6. CR and LF byte counts are reported as **two numbers**, for the fixture and for
   `.gitattributes` if it were touched.
7. Preflight exits 0 **on this machine**; note in the evidence that the cross-platform half
   of the `-text` rule's purpose is proven by CI, not locally.
8. The row is ticked by `close-block.ps1`, never by hand. `proof:` is set **by hand and
   last**, and the turn is **not** ended between setting it and the tick.

## Halt conditions

- Any edit to `testdata/project/PlantLine` → halt. It is `P8-A`'s measured baseline and
  `P8R-B`'s pricing basis.
- Any new `.gitattributes` rule → the existing rules already cover this; a session that
  believes otherwise has found something this brief got wrong and should halt and say so
  rather than add one.
- Any change to `decode_for_display`, the parser ladders, or `0035` decision 4's
  best-effort behaviour → that is the serialization gate's neighbourhood and a
  `run-block` §5 surface. Halt.
- Any edit under `backend/app/ui/**` → `P8-C`'s lane this phase. Halt.
- Any edit under `backend/app/graph/**` → lane `L1`. Halt.
- A real model call → not authorised by this brief.
- **This brief does not confer `OBSERVED:`.**

## Out of scope — named and left

- **Condition B** — a container tripping the five `cp1252`-undefined bytes and the
  regex-chunk fallback. Named as a candidate above.
- Recovering *which* codec a container was decoded with — `0035`'s own "Not decided here",
  an edit inside the serialization gate, still unowned.
- Surfacing lossiness anywhere new in the UI.
- `DEF-50`, `DEF-52`, and the records wrap-up — `P8-C`, `P8R-B`, `P8-E`.
