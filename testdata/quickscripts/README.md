# quickscripts -- four hand-written InTouch QuickScripts

The four scripts here are **hand-written**. None of them was saved from InTouch, and no
vendor demo application, customer application, guide example or other third-party file was
copied into them. They were written at block `P17-D2` as the test files for the QuickScript
reader, `backend/app/parsers/quickscript_parser.py`, because the repository held no
QuickScript of any kind. That was the operator's answer at `P17-D2`'s authoring gate:
*"Hand-write it, plus a check-later note (Recommended)"*.

## What they were shaped from -- unverified

Every source below was read on 2026-09-17 by the session that authored `P17-D2`'s brief.
**None of them has been checked against a running InTouch**, and they are recorded here as
unverified:

- **The syntax:** the vendor's *InTouch HMI Scripting and Logic Guide*, Revision A (2007),
  read as a PDF mirrored by a distributor, not from the vendor's own site:
  <https://cdn.logic-control.com/media/ITScriptsAndLogic.pdf>. It gives the forms these
  files use: `{ }` comments, a `;` after every statement, `IF ... THEN ... ELSE ... ENDIF`
  with one `ENDIF` per `IF`, `FOR ... TO ... STEP ... NEXT` and `EXIT FOR`,
  `DIM name AS type`, `CALL` before a QuickFunction, `RETURN`, `Tag.Dotfield`,
  `AccessName:Item`, and a standard function written either with parentheses or with its
  one parameter after a space.
- **Why a text file at all:** the vendor's *Tech Note 145*, the InTouch application file
  list, read as a PDF mirrored by the same distributor:
  <https://cdn.logic-control.com/docs/aveva/Tech%20Notes/Tech%20Note%20145%20-%20Factorysuite%20and%20Archestra%20Intouch%20Application%20File%20List%20File%20Extensions.pdf>.
  Every script file inside an application is binary, so InTouch never writes a file like
  these; the engineer saves each script as text.
- **The endings and the header:** the community Visual Studio Code extension
  `intouch-language` 1.6.1 (<https://github.com/vitalyruhl/intouch-language>), which
  recognises `.vbi` and `.vi` files and documents an optional comment header opening `{>`
  and closing `{<}`, holding `@ScriptType`, `@Name`, `@Param` and other `@Field` lines.
  **This is one author's convention, not the vendor's.**
- The only vendor route to text, a WindowMaker printout to a text file, is described by two
  InSource tech notes and an AVEVA community thread, none of which describes the printout's
  layout or names its ending. The reader does not read a printout.

## What they hold

Each file is one script, stored with CRLF line endings (`testdata/** -text`). Every tag
name they use is a tag in `testdata/intouch/TagExport.csv`, except `ConnectionID` and the
system tag `$Second`, so the ingest test can prove the links to the tag list.

- `Overview_OnShow.vbi` -- a window script with a header (`@ScriptType Window`,
  `@Name Overview`): a local, nested `IF`s, writes to `RecipeNumber` and `FaultCode`, reads
  of `TankLevel`, `PumpRunning` and `$Second`, the dotfield `HighLevelAlarm.Alarm`, a `CALL`
  of `ScaleFlow` with `LineFlow`, and the standard function `Show` with a string.
- `ScaleFlow.vi` -- a QuickFunction with a header naming two `@Param`s and `@Returns`: a
  local and a `RETURN`.
- `BatchCount_DataChange.vbi` -- a data-change script with a header (`@Trigger
  BatchCount`): a `FOR`/`NEXT` with `EXIT FOR`, the remote reference `PLC1:Motor_Run`, and
  the standard function `SQLInsert` carrying two string literals and `ConnectionID`, which
  no tag list declares.
- `Startup.vi` -- no header, only an ordinary comment: two assignments. Its name is its
  file's stem and its type `unknown`.

They are **clean**: the not-a-script, NUL, unbalanced, unterminated, bad-header, lossy and
garbage cases are built in `tmp_path` by the tests, never committed here.

## Check later

The candidate *"Check the QuickScript reader against a real script and a real printout"*,
at the foot of `PROGRESS.md`, is where these files are checked against one script saved
from the Script Editor and one WindowMaker printout, each from an application the operator
owns: the community header, the `ELSE IF` with one `ENDIF` and the `WHILE` that later
versions reportedly accept and the 2007 guide does not, tag names using the vendor's wider
alphabet, and whether a printout is worth reading.
