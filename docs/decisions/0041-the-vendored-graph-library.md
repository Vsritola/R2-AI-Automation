# 0041 — P3-B2: the vendored graph library, the product's first third-party runtime asset

- **Status:** Accepted
- **Date:** 2026-08-15
- **Block:** `P3-B2` (`PROGRESS.md:109`), lane `L2`, `dep:P3-B` (`done` at `a415849`). Brief:
  `docs/plans/v1-slice/P3-B2.md` @ `6a29d74`.
- **Model:** Opus 5. `V1_SLICE_MASTER_PLAN.md:899` routes L2 UI work to Sonnet, reason
  *"Mechanical, against a frozen envelope"*. The brief's "Model routing" section recorded
  that reason as **half true** here — it genuinely is against a frozen envelope and changes
  none of it, but it is not mechanical, because the offline-first proof method had to be
  re-derived and the charset question decided by measurement. The operator chose Opus at
  the authoring gate and again at this execution session's `run-block` §1.2 gate.
- **Decided by:** the user. The four substantive questions (Q1–Q4 below) were put during the
  **authoring** session on 2026-08-15 and answered there, on the `P2-G`/`0038` pattern; the
  brief required this session to transcribe them here and **not** re-ask them, and it did
  not. The per-session gate questions — helper agents (answered *"Fully solo"*) and model
  (answered *"Stay on Opus"*) — were put at this session's gate. The `OBSERVED:` designation
  was conferred by the brief and ratified at authoring, so it was not re-put.
- **Scope:** `docs/decisions/` (this file only, committed alone),
  `backend/app/ui/vendor/cytoscape.min.js` (new, third-party),
  `backend/app/ui/vendor/cytoscape-LICENSE.txt` (new, third-party),
  `backend/app/ui/index.html`, `backend/app/ui/app.js`,
  `backend/tests/test_ui_skeleton.py` (the offline pin only),
  `backend/tests/test_ui_graphview.py` (new), `THIRD-PARTY-NOTICES`, `PROGRESS.md`
  (candidate rows only), and `docs/verification/evidence/m2-p3b2-graphview.txt`.
  **`contracts/openapi.json` and `contracts/schemas/**` untouched** — this block adds no
  HTTP path and changes no envelope; the brief made opening either one the halt signal, and
  neither was opened. Lane `L1` (`backend/app/graph/**`, `backend/app/routes/ingest.py`)
  **untouched**. `frontend/**` untouched (`0018`). `backend/app/main.py` **untouched** —
  decision 5 below is why, and the brief made touching it conditional on a measurement that
  came back negative.
- **Amends:** the **proof method** of `test_no_served_asset_reaches_a_network_origin`
  (`backend/tests/test_ui_skeleton.py`), which is how acceptance criterion 4 is
  demonstrated — decision 3. No decision record is amended. `0018:88`'s grant is **carried
  forward** by decision 6, not rewritten.
- **Related:** `0018` (the UI substrate; constraint 2 requires vendoring, constraint 3
  forbids a bundler and `npm` in the repository, `:85-89` names Cytoscape.js), `0009` (the
  supply-chain record, which says nothing about a vendored browser asset — this record is
  the gap-filler), `0019` (why nothing pushes), `0028` (the unauthenticated `/ui` surface),
  `0039` (decision 3, `served_ui_urls()` and the two credential pins), `0040` (decision 6
  ratified the split that created this row; its Consequences flagged this widening),
  `0038`/`0039`/`0040` (the precedent of a record committed alone, ahead of its code),
  `run-block` §6 (the `OBSERVED:` designation).

## Context

`P3-B2` draws an interactive node-and-edge diagram of the code graph on the local page,
behind a page setting, with `P3-B`'s expandable tree remaining the default. It adds **no**
HTTP path: every call the diagram makes (`POST /graph/subgraph`, `POST /graph/query`) is
already in the frozen envelope and already made by `app.js`.

What it does open is a **supply-chain surface**. This is the first third-party runtime asset
to enter the product's own page, and `0009` — the supply-chain record — covers Python
dependencies and says nothing about a vendored browser file. Three things put this past
`V1_SLICE_MASTER_PLAN.md` §6.4's in-flight latitude (reversible *and* adding no public
contract): it changes *how* an acceptance criterion is proven, it opens a posture no record
states, and `0018:88`'s grant names a different block.

## The operator's questions, verbatim

Recorded here as the brief required. **Not re-put by this session.**

**Q1 — how the Cytoscape.js bytes get into the repository.** Answer: *"Fetch it from the
official source, hash-checked (Recommended)"*. The option as put described downloading the
official package from the public npm registry, checking it against the fingerprint the
registry publishes, keeping exactly two files, and deleting the rest. **This is an
authorisation for one named artifact from one named source. It does not generalise.**

**Q2 — how much of the graph the diagram draws.** Answer: *"Can we do option 1, but provide
a way of also 'zooming out' or looking at the big picture?"* — a free-text amendment to a
listed option, taken as the answer rather than rounded to the nearest label. Decided: both
modes, seeded view as the default, off the same frozen endpoint.

**Q3 — whether the page remembers the setting.** Answer: *"Remember it in the browser
(Recommended)"*. Decided: `localStorage`, one key, one of two literal values, nothing else
ever.

**Q4 — the `OBSERVED:` designation.** Answer: *"Yes, same terms as P3-B (Recommended)"*.
Conferred by the brief; screenshots deliberately not enumerated, because this harness cannot
export one.

## Decision 1 — the vendored artifact, by exact identity

**Cytoscape.js `3.34.1`, MIT, published 2026-08-11T15:47:58Z.** The registry metadata was
re-derived at this session's start, before fetching, and matched the brief's fact 4 in every
field — no newer version had published in the interval.

| Field | Value |
|---|---|
| Source URL | `https://registry.npmjs.org/cytoscape/-/cytoscape-3.34.1.tgz` |
| Published integrity | `sha512-Lr0RvH9H75y9ar8h9Toy6u4lxRSCcxUq+hHcQ26sVWo6BnaQp1gwEZOYqwuYTZhyW7npyKnNLP8oJ2p1/3OZ7g==` |
| Computed integrity | **identical** — verified before extraction |
| Tarball bytes | 1 383 671 |
| Files in package | 210 (matches the registry's `dist.fileCount`) |
| Unpacked size | 5 719 339 bytes |

**Committed bytes, and these three digests must agree wherever they appear** (this record,
the test, the evidence file, `THIRD-PARTY-NOTICES`):

| Committed path | Source in package | Bytes | SHA-256 |
|---|---|---|---|
| `backend/app/ui/vendor/cytoscape.min.js` | `package/dist/cytoscape.min.js` | 435 503 | `5141892EB19898946E5AF8300E14CEC15A63A22186A4CA56D76819A91E2A3FE6` |
| `backend/app/ui/vendor/cytoscape-LICENSE.txt` | `package/LICENSE` | 1 082 | `EB319C6E6F233607F71E8E2F450391751883CFC0EEB3CA7EF574C13D1D9C2203` |

**Those digests hold on every clone only because the bytes are exempted from
line-ending translation, and that exemption is part of this decision.** Found at
execution, not at authoring. `core.autocrlf` is `true` on the machine that vendored the
files and `cytoscape.min.js` contains 31 `LF` bytes; with no `.gitattributes` rule
covering the path, git reported *"LF will be replaced by CRLF the next time Git touches
it"* and a fresh clone on Windows would have checked the file out at **435 534** bytes
with a different SHA-256 — failing the pin everywhere except here.

`.gitattributes` therefore gains `backend/app/ui/vendor/** -text`, alongside the
`testdata/** -text` rule that already exists for the parser fixtures and for exactly the
same reason: content hashes are taken over raw bytes. Proven rather than assumed, by
checking the index out into a scratch tree with `git checkout-index -a --prefix=`:

| File | Covered | Repo bytes | Checked-out bytes | CRLF | Identical |
|---|---|---|---|---|---|
| `cytoscape.min.js` | yes, `-text` | 435 503 | 435 503 | 0 | **yes** |
| `cytoscape-LICENSE.txt` | yes, `-text` | 1 082 | 1 082 | 0 | **yes** |
| `app.js` | no — control | 38 000 | 39 200 | 1 200 | **no** |

The control is what makes it evidence: an uncovered file in the same directory tree gains
1 200 CRLF pairs on checkout, so the mechanism is real and the rule is what stops it
reaching the vendored bytes. `test_the_vendored_bytes_are_protected_from_line_ending_translation`
pins both the rule's presence and that it actually reaches the files, via `git check-attr`.

This is the `.gitignore` trap of decision 2 in a second guise — a defect invisible on the
machine that introduces it and fatal on a clean clone, which is what `P4-A` rehearses
twice. Decided in flight under `V1_SLICE_MASTER_PLAN.md` §6.4: reversible, adding no
public contract, with the pinning test named above. `.gitattributes` was not in the
brief's target-file list because the brief did not foresee this; adding the rule is what
makes the brief's own exit criterion 3 true off this machine.

The fetch, the integrity check and the extraction happened **entirely in the scratchpad**.
Exactly two files were copied into the repository. Nothing npm-shaped — no `package.json`,
no `node_modules`, no lockfile — exists inside the repository tree at any point, which is
what keeps `0018` constraint 3 whole. `curl.exe` and `tar.exe` were used rather than `npm`;
in PowerShell 5.1 `curl` is an alias for `Invoke-WebRequest`, so the real binary must be
named explicitly.

**Only the core library.** `0040` decision 6 bounds this to Cytoscape.js core and
first-party extensions; no extension was needed and none was taken. No second library, and
no layout requiring a peer dependency.

## Decision 2 — the vendor path is flat, and the natural paths are traps

The two files go **directly** in `backend/app/ui/vendor/`. They are not placed in
`vendor/dist/` or `vendor/lib/`, which is what extracting the package tree in place would
produce, because `.gitignore` **silently swallows both**. Measured this session:

```
$ git check-ignore -v backend/app/ui/vendor/cytoscape.min.js backend/app/ui/vendor/cytoscape-LICENSE.txt
(no output)  exit 1   <- NOT ignored; this is the passing result for an absence claim

$ git check-ignore -v backend/app/ui/vendor/dist/x.js backend/app/ui/vendor/lib/x.js
.gitignore:12:dist/   backend/app/ui/vendor/dist/x.js
.gitignore:16:lib/    backend/app/ui/vendor/lib/x.js
             exit 0   <- the control fires, so the absence above is not a broken command
```

The trap is double-ended and worth stating because nothing automated catches it:
`committed_ui_files()` (`test_ui_skeleton.py:44-50`) globs `UI_DIR.rglob("*")` — **the disk,
not the index**. A gitignored vendor file therefore passes every UI test on the authoring
machine while being absent from a fresh clone, where the page loads and the diagram silently
does not exist. `git status --porcelain` says nothing about a gitignored path either. Only
`git check-ignore -v` plus `git ls-files` catches it, and both are recorded in the evidence.

**A second, independent reason to copy exactly two files rather than extract the tree**,
found this session and not anticipated by the brief: the published package ships a
`.claude/` directory and an `AGENTS.md` at its top level. Those are third-party data, and
extracting the tree into this repository would place agent-directed instruction files inside
a repository whose agents read files of exactly that shape. They were not read as
instructions and are not vendored. This is recorded so a later session that reaches for
`tar -C backend/app/ui/vendor/` understands it would be importing more than a library.

## Decision 3 — how offline-first is proven for a third-party bundle

This is the governance change, and the reason this record exists rather than an in-flight
note. Acceptance criterion 4 (offline-first, `0018` constraint 2) is proven by
`test_no_served_asset_reaches_a_network_origin`. Until now that test scanned the served
bytes of `index.html` and `app.js` for `http://`, `https://`, `"//` and `'//`.

**That method cannot be pointed at a minified third-party bundle, and this is measured, not
predicted.** The committed bytes contain **four** `http://` occurrences, three distinct, and
every one is a documentation link inside a `/*! ... */` licence banner:

| Offset | URI | Banner |
|---|---|---|
| 63581 | `http://engelschall.com` | Promises/A+ 1.1.1 Thenable, (c) 2013-2014 Ralf S. Engelschall |
| 63639 | `http://opensource.org/licenses/MIT` | the same banner's licence link |
| 150272 | `http://en.wikipedia.org/wiki/MIT_License` | Bezier curve function generator, (c) Gaetan Renaudeau |
| 151583 | `http://en.wikipedia.org/wiki/MIT_License` | Runge-Kutta spring physics, adapted from Framer.js, (c) Koen Bok |

None is a fetch target; all four are inert comment text. **The brief's fact 7 predicted this
failure and attributed it to XML namespace URIs (`http://www.w3.org/...` for SVG and XHTML).
The prediction that a naive widening fails on a correct file is confirmed; the attributed
cause is not — this file contains zero `w3.org` namespace URIs. Recorded as measured rather
than as predicted**, so a later reader checking the reasoning against the bytes finds them
agreeing.

Widening the existing scan naively would therefore fail on a correct file, and weakening the
scan to accommodate it would destroy its value for the files this project writes.

**Decided — the classification is derived, never a name list:**

- **Hand-authored files** keep the existing strict textual scan, **unchanged**. It is correct
  for files this project writes, and a new hand-authored file must not be able to opt itself
  out by being forgotten.
- **A third-party file** is one **pinned by SHA-256** in `test_ui_graphview.py`. It is proven
  offline by two things instead: its **bytes** (any change fails loudly) and a
  **network-call-site census** — asking what the code is *capable* of rather than what
  strings it contains.

The census tokens and their measured counts against the committed bytes:

| Token | Count |
|---|---|
| `XMLHttpRequest` | 0 |
| `fetch(` | 0 |
| `WebSocket` | 0 |
| `EventSource` | 0 |
| `sendBeacon` | 0 |
| `importScripts` | 0 |
| `new Image` | **1** |
| `.src =` | 0 |
| `.src=` | **1** |

Supplementary tokens censused for diligence, all **0**: `Worker(`, `import(`,
`document.write`, `navigator.`, `location.href`.

**The two hits are the same function and they are explained, not excused.** Both are in
`getCachedImage`, cytoscape's image cache. `getCachedImage` has exactly **two** references in
the whole bundle — its own definition and one call site — and that call site is guarded:

```js
for (var m = t.pstyle("background-image").value, ...) {
  var k = m[E];
  if (b[E] = null != k && "none" !== k) { ... getCachedImage(k, T, ...) }
}
```

So the image loader executes **only** for a `background-image` style value that is neither
null nor the string `"none"`. The library's default for `background-image` is `"none"`.

**This is pinned rather than left as prose.** `test_ui_graphview.py` asserts the page's own
stylesheet never sets `background-image`, which converts *"the page never sets it"* from a
claim a reader must trust into an invariant a test enforces. If a future block wants a node
background image, that test fails and this record is what it must come back to.

**Every hit is recorded in the evidence with its surrounding context, including the zero
counts.** No file is excused from the widened pin.

## Decision 4 — the licence text lives beside the library, and the notices entry is made now

`backend/app/ui/vendor/cytoscape-LICENSE.txt` is the MIT text **as shipped in the package,
byte-for-byte** (`package/LICENSE`, 1 082 bytes, digest above). It is served, and it is
covered by the widened pin as a third-party file.

**The bundle embeds four third-party sub-components carrying their own copyright notices**,
found while censusing the `http://` occurrences above and not anticipated by the brief:
Promises/A+ 1.1.1 Thenable (Ralf S. Engelschall), a Bezier curve function generator (Gaetan
Renaudeau), and Runge-Kutta spring physics adapted from Framer.js (Koen Bok). **All three
are MIT**, so the copyleft flags at `THIRD-PARTY-NOTICES:95-100` are still untouched and the
permissive-only posture holds. The notices entry names them, because a notices file that
records only the top-level package name would understate what is actually shipped, and
`P4-B` would have to rediscover it from the bytes.

`THIRD-PARTY-NOTICES` gains its entry **in this block**, not at `P4-B`. The file's own
opening paragraph (`:3-7`) states the standing rule — the list *"is reviewed and updated at
each milestone per blueprint Section 11, not deferred to a single final pass"*. A block that
ships a third-party asset and leaves the notices file stale is the exact failure that
sentence exists to prevent. MIT is permissive and adds nothing to the copyleft flags at
`:95-100`; **that section is not edited**. This **does not discharge `P4-B`**, which still
owes the licence pass for everything the LLM layer and the page added; it means `P4-B`
verifies an entry that already exists rather than discovering an asset nobody wrote down.

## Decision 5 — the charset resolution: no change, and here is the measurement

The brief's fact 8 set four ordered steps and forbade guessing. Step 1 measured; step 3
resolved it; **step 4 was not reached.**

**Step 1 — measured.** `backend/app/ui/vendor/cytoscape.min.js` carries **21 non-ASCII
bytes** in **7 three-byte UTF-8 sequences**. No BOM (first bytes `47 42 42` = `/**`).

- **4 sequences are inert** — curly quotation marks inside the MIT licence banner comment
  (offsets 201, 212, 683, 691). Comments are not reachable at runtime.
- **3 sequences are runtime-reachable and functional**, all inside one function,
  `Zc.getLabelText`: `U+200B` (zero-width space, offset 278003, used to join characters for
  label wrapping) and `U+2026` (horizontal ellipsis, offsets 278622 and 278688, used for
  label truncation).

`cytoscape-LICENSE.txt` carries 12 non-ASCII bytes in 4 sequences, all curly quotation
marks.

This is **not** cosmetic. A `windows-1252` misdecode would render the truncation ellipsis as
mojibake and insert three visible characters between every letter of a wrapped label —
in precisely the feature this diagram relies on to draw node names.

**Step 3 — established against the running page in a real browser, not cited from a
document.** The app was started on `127.0.0.1`, `/ui` opened, and the library loaded as a
classic external script with no `charset` attribute — the same encoding-fallback rule the
shipping `<script src>` uses. Measured:

| Measurement | Value |
|---|---|
| `document.characterSet` | `UTF-8` |
| `index.html`'s declaration | `<meta charset="utf-8">` |
| `Content-Type` of `/ui/vendor/cytoscape.min.js` | `application/javascript` — **no charset parameter** |
| `Content-Type` of `/ui/vendor/cytoscape-LICENSE.txt` | `text/plain; charset=utf-8` |
| `cytoscape.version` after load | `3.34.1` |
| Non-ASCII code points in `cy.renderer().getLabelText.toString()` | `[U+200B, U+2026, U+2026]` |
| Mojibake canary (the `U+00E2 U+20AC` pair a windows-1252 misdecode produces) in that source | **no** |

Reading the decoded source text of the one function that contains the literals, via
`Function.prototype.toString()`, is a direct observation of what the browser's script parser
produced — stronger than inferring it from the specification.

**Decided:** the vendored file decodes correctly as served. Therefore —

1. `backend/app/main.py`'s static mount is **not touched**. No explicit charset is added.
2. `test_ui_browse.py:129` — `P3-B`'s deliberate pin that `/ui/app.js` is served with no
   charset parameter — is **unchanged**.
3. `test_the_script_is_pure_ascii` is **unchanged in what it asserts about `app.js`**, which
   stays pure ASCII with its glyphs in `index.html`'s stylesheet. The vendored file is **not**
   brought under that pin; the easy-world branch of fact 8 step 2 did not apply.
4. **The dependency is pinned, because the correct decode rests on it.** The library decodes
   correctly *because* the document declares UTF-8 and the script declares nothing. A future
   edit removing `<meta charset="utf-8">` from `index.html` would silently corrupt a
   third-party file's string literals. `test_ui_graphview.py` therefore asserts both halves:
   that `index.html` declares `utf-8`, and that the vendored bytes are valid UTF-8 containing
   exactly the sequences recorded above.

## Decision 6 — `0018:88`'s grant reads onto `P3-B2`

`0018:85-89` says *"For the slice, `P3-B` may use Cytoscape.js"*, vendored per constraint 2.
`0040` decision 6 ratified the operator's split that moved the diagram out of `P3-B` and into
`P3-B2`, but the grant's wording still names the other block. **The grant reads onto `P3-B2`,
which is the block the split assigned the work to.** `0018` is not rewritten; this paragraph
is the carry-forward, so a later reader finds an answer rather than a discrepancy to
litigate. Vendoring remains what constraint 2 **requires** of every asset, not a loophole
around it.

## Decision 7 — the record lands ahead of the bytes; the measurements come first

The brief required this record to be committed **alone and before anything else**, and also
required it to state the SHA-256 of the *committed* bytes and the charset resolution's
*measurement*. Neither exists until the artifact is in hand, so the two requirements cannot
both be met by writing this file first.

**Read as follows, and the reading is recorded rather than left implicit:** the scratchpad
fetch and the measurements are **not a repository change**. This record is committed alone
and **ahead of the vendored bytes in git history**, which is what the ordering exists to
guarantee — no code is built on an unwritten decision. No placeholder digest or `<TBD>` was
ever written, which the repository's record rules treat as a hard failure. The pin is the
commit order itself, provable from `git log`.

## Consequences

- **`W6-B` / `DEF-17b` is enlarged here and is explicitly not solved here.**
  `backend/app/ui/**` is packaged by nothing, and this block puts the **first third-party
  file** into it. `P3-B` deliberately added no file to that directory so as not to enlarge
  the debt; this block genuinely does. The PyInstaller work is `W6-B`'s, needs a proof
  executed against the frozen bundle rather than a venv (`0009:73`), and is out of scope
  under `CLAUDE.md`'s scope rule. Named in the closure report as required.
- The supply-chain posture for a vendored browser asset is now stated where `0009` was
  silent: exact version, source URL, published integrity checked **before extraction**,
  SHA-256 of the committed bytes pinned in a test, licence text committed beside it, and the
  notices entry made in the same block.
- **What happens when the library changes:** nothing silently. The SHA-256 pin fails, and
  whoever changes it must update this record, the test, the evidence and
  `THIRD-PARTY-NOTICES` together. There is no auto-update path and no lockfile, by design.
- The `background-image` pin (decision 3) constrains future page styling. A block wanting a
  node background image must return to this record, because the census explanation depends
  on that style never being set.
- Acceptance criterion 4 is now proven on **every** file under `backend/app/ui/` rather than
  on two named files, which is what `0040`'s Consequences asked for.
- `/settings` is untouched. "Behind a page setting" is a control on the page; the route
  remains a 17-line stub that persists nothing, and remains a named, unowned candidate.
- The stored preference is **browser-side only**. It writes nothing through the backend and
  therefore does not touch `PROGRESS.md`'s unowned *"backend writes nothing outside
  `AUTOMATIONAI_DATA_DIR`"* obligation. Stated here so a later reader need not work it out.
- The session token stays in `sessionStorage` and nothing about it changes (`0039` decision 2
  and the two credential pins). One non-sensitive display preference goes in `localStorage`.
  The two live side by side deliberately: the stored value is asserted to be one of two
  literals, so the preference key physically cannot come to hold a credential.
