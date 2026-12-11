# vendor/nusmv -- the pinned NuSMV verification engine

Block `P14-B`, authorised by decision `0107` decision 4. This directory holds the
formal-verification engine the product executes, the licence it is redistributed
under, and this provenance record. Nothing here is generated at build time and
nothing here is fetched at runtime.

## What is in this directory

| File | Bytes | SHA-256 |
|---|---|---|
| `NuSMV.exe` | 7270485 | `a0aef81aabf1d686fbb07e0c32f93b23cd452bd49ca357f583ec7b51484b8c14` |
| `LGPL-2.1.txt` | 26419 | `20e50fe7aae3e56378ebf0417d9de904f55a0e61e4df315333e632a4d3555d95` |

Every number above is the **stored blob's** digest, not a working copy's
(`0060`). Reproduce either from any clone at the commit that records it:

```
git show <ref>:vendor/nusmv/NuSMV.exe | sha256sum
git show <ref>:vendor/nusmv/LGPL-2.1.txt | sha256sum
```

`.gitattributes` carries `vendor/nusmv/** -text`, which is what makes those two
commands answer the same on every clone. `core.autocrlf` is true on the machine
this was vendored from; without the rule a Windows checkout would translate
`LGPL-2.1.txt` and change its digest, and the `-text` rule covers the whole
directory rather than the binary alone for exactly that reason.

`NuSMV.exe`'s digest is also the value pinned in `PINNED_ASSETS`
(`backend/app/external_assets.py`). The pin is not decoration: `resolve_external_binary`
recomputes the digest at resolve time before it will return a cached copy, so a
file that does not hash to this number is refused rather than executed.

## Where the binary came from

Extracted verbatim from `NuSMV-2.7.1-win64.zip`, SHA-256
`9f191fe0b2c24ca5ed2c111895a4e6c0d91dce951a1a72f538ebe4171e6f1461`, at the
archive path `NuSMV-2.7.1-win64/bin/NuSMV.exe`. The archive was obtained during
block `P13-K` (evidence `docs/verification/evidence/v2-p13k-smv-spike.txt`, lines
180-183) into that session's scratchpad; it is not committed here, and only the
one file it contributed is.

The engine identifies itself. Run it on any model and it prints, unprompted:

```
*** This is NuSMV 2.7.1 (compiled on Mon Sep 29 16:07:59 2025)
*** Enabled addons are: compass
*** For more information on NuSMV see <http://nusmv.fbk.eu>
*** or email to <nusmv-users@list.fbk.eu>.
*** Please report bugs to <Please report bugs to <nusmv-users@fbk.eu>>

*** Copyright (c) 2010-2025, Fondazione Bruno Kessler

*** This version of NuSMV is linked to the CUDD library version 2.4.1
*** Copyright (c) 1995-2004, Regents of the University of Colorado

*** This version of NuSMV is linked to the MiniSat SAT solver.
*** See http://minisat.se/MiniSat.html
*** Copyright (c) 2003-2006, Niklas Een, Niklas Sorensson
*** Copyright (c) 2007-2010, Niklas Sorensson
```

Upstream distribution: NuSMV, Fondazione Bruno Kessler, `http://nusmv.fbk.eu` --
taken from the binary's own banner above, not from a recollection.

**A limitation, labelled rather than papered over:** no session recorded the exact
download URL the archive came from, and this block did not re-fetch it to find
out. The archive's identity therefore rests on its SHA-256, not on a location. If
a future session ever re-obtains `NuSMV-2.7.1-win64.zip`, it must hash to
`9f191fe0...1461` before a byte of it is used; anything else is a different
artifact wearing the same filename.

## What was left out of the archive, and why

The archive holds **485 files, 23309735 uncompressed bytes**, in three top-level
directories. Exactly one file is vendored:

| Directory | Files | Bytes | Shipped? |
|---|---|---|---|
| `bin/` | 2 | 13957574 | `NuSMV.exe` only |
| `include/` | 469 | 3309381 | no -- C headers, for linking against NuSMV as a library |
| `lib/` | 14 | 6042780 | no -- static `.a` archives and `pkgconfig` metadata, same reason |

`bin/`'s second file is `ltl2smv.exe`, and it is **not** part of the runtime
payload. That was measured at `P14-B`'s authoring gate rather than assumed:
`NuSMV.exe` placed alone in an otherwise empty directory returned a correct LTL
counterexample (exit 0) and a BMC counterexample under `-bmc` (exit 0), because
`ltl2smv`'s translation is compiled into the executable. Shipping it would add a
second pin, a second digest and a second thing to keep true, for a file nothing
runs.

## Licence

NuSMV 2.7.1 is distributed under the **GNU Lesser General Public License,
version 2.1**. `LGPL-2.1.txt` is that licence text.

**The archive carries no licence text at all** -- zero of its 485 entries match
`licen`, `copying`, `notice`, `readme`, `author`, `news` or `changelog`, and the
binary itself contains no `Lesser General Public` string. Redistributing the
engine without its licence would be a compliance defect this repository created,
so the text is sourced separately and its provenance recorded here.

The copy in this directory was taken from
`C:\Program Files\Git\mingw64\share\licenses\xz\COPYING.LGPLv2.1` on the
vendoring machine. It is not trusted because of where it sat: **six
byte-identical copies**, shipped by four unrelated upstream projects (gettext-runtime's
`intl` and `libasprintf`, libiconv and its `libcharset`, libtasn1, and xz), all
hash to `20e50fe7...5d95` -- 26419 bytes, 501 lines, LF-only, pure ASCII, headed
`Version 2.1, February 1999` and ending `That's all there is to it!`. Independent
projects agreeing byte-for-byte is the corroboration; a single file's location is
not.

(A seventh local copy, `gcc-libs/COPYING.LIB`, is the same licence in the older
FSF rendering -- 26527 bytes, the pre-2005 Franklin Street postal address, and
different line wrapping. It was not used: the six-copy consensus is the current
form carrying the `https://fsf.org/` URL.)

LGPL v2.1 is **weak copyleft**. The engine is shipped as an unmodified external
binary and invoked at arm's length as a separate process; it is not statically
linked into any assembly this repository builds, and nothing in this repository
patches, recompiles or otherwise modifies it. `THIRD-PARTY-NOTICES` entry 14
carries the same declaration.

## nuXmv is NOT shipped, and nothing here fetches it

`nuXmv` is a successor engine that reads the same `.smv` input. `BLUEPRINT_V2_5.md`
line 152 makes it *"an optional, user-supplied drop-in placed into `bin\` by IT"*,
and `0107` decision 4 gives this block the job of **documenting that path** -- not
of shipping it, and not of selecting it.

**The path is the directory, and that is all it is.** A licensed user places
`nuXmv.exe` into the installed `bin\` directory by hand -- the same directory
`NuSMV.exe` lands in, `{app}\backend\bin`, inside the hash manifest. Stated
plainly so no later session assumes more than was built: **nothing in this
repository resolves, prefers or falls back to the name `nuXmv`.**
`resolve_engine_binary()` resolves the pinned name `NuSMV`, and a file dropped in
under a different name is not reached by it. Engine *selection* is unbuilt work,
not a property of this commit.

It is not vendored and it is not downloadable by this product:

- **It is not redistributable for commercial use without an enterprise agreement
  with Fondazione Bruno Kessler.** That is why it cannot sit in this directory
  beside NuSMV.
- **Nothing in this repository fetches it, or any engine, at runtime.** The pin
  for `NuSMV` carries `url=None`, which makes `ensure_asset` raise
  `AssetUnavailableError` rather than reach the network, and no `ensure_asset`
  caller exists in `backend/app/` at all. That is the machine-enforced half of
  `V1-DESCOPE-09`'s *"never download, extract, or generate an engine binary at
  runtime"* (`docs/decisions/0017-bit9-descope.md` line 47).

## Where the engine lands at install time

`installer/build_backend.py` stages this directory's `NuSMV.exe` and
`LGPL-2.1.txt` into `backend/dist/AutomationAIBackend/bin/` after PyInstaller
returns. `installer.iss` already installs that whole tree into `{app}\backend`
with `recursesubdirs`, so the installed path is:

```
{app}\backend\bin\NuSMV.exe
{app}\backend\bin\LGPL-2.1.txt
```

which is exactly what `_bundled_root()` looks at when frozen:
`Path(sys.executable).parent / "bin"`. `installer/generate_manifest.py` hashes
that tree under the `backend` label, so the engine appears in `manifest.json` as
`bin/NuSMV.exe` and is inside a hash-manifested directory -- the confinement half
of `V1-DESCOPE-09`.

Staging lives inside the build rather than in a step somebody runs, because
`clean_previous_build()` deletes `backend/dist` at the head of every build: a
hand-copied engine survives until the next rebuild and then silently does not.

**Note for a reader holding `V1-DESCOPE-09` or `BLUEPRINT_V2_5.md`:** both say
`app-<semver>\bin\`, which is `{app}\bin`. The code says `{app}\backend\bin`. The
rule and the code point at two different folders, and `P14-B`'s gate answered
that the **code does not move** -- `external_assets.py`'s resolution functions are
the seam deciding what the product may execute, and editing one is a halt however
small it looks. The clause's substance is met either way: confined to a
hash-manifested directory inside the install root, never fetched at runtime. The
two falsified lines are recorded and handed to `P14-K`, not edited here.
