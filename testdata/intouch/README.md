# intouch -- the hand-written InTouch tag list

`TagExport.csv` is **hand-written**. It is not an export from InTouch, and no vendor demo
application, customer application or other third-party file was copied into it. It was
authored at block `P17-D` as the test file for the InTouch tag-list reader,
`backend/app/parsers/intouch_tags_parser.py`, because the repository held no InTouch
material of any kind. That was the operator's answer at `P17-D`'s authoring gate:
*"Hand-write it, plus a check-later note (Recommended)"*.

## What it was shaped from -- unverified

Its layout follows secondary web descriptions of the file InTouch's DBDump utility writes,
read on 2026-09-16. **None of them has been checked against a real export**, and they are
recorded here as unverified:

- Industrial Monitor Direct, *DB Dump* (fetched and read):
  <https://industrialmonitordirect.com/blogs/knowledgebase/wonderware-intouch-tag-database-export-to-csv-using-db-dump>
- Industrial Monitor Direct, *DBLoad* (fetched and read):
  <https://industrialmonitordirect.com/blogs/knowledgebase/wonderware-intouch-dbload-importing-tags-and-resolving-failures>
- WIN911 (<https://www.win911.com/helpdocs/4/21/5/InTouch_Import.htm>) and Awz Tech
  (<https://www.awztech.org/dbdump-and-dbload-wonderware-intouch.html>): seen only as
  search-result summaries, which carried the colon-section description.

What they describe, and what this file does:

- The first row is a directive whose first cell reads `:mode=...`. The rest of that row is
  ignored. The value `ask` here is illustrative.
- Each tag type opens a section with a row whose first cell starts with a colon
  (`:IODisc`, `:IOReal`, `:IOInt` here). The rest of that row names the columns.
- Each following row is one tag, its name first.
- `Comment`, `AccessName` and `ItemName` are columns the pages report, `ItemName` being the
  controller address a tag reads. `EngUnits` on the `:IOReal` section is illustrative. No
  page read names a `Group` column, so none is used.

The sources disagree in two places, and this file takes no side on either:

- one describes a single table with a `Type` column instead of per-type sections;
- one says tag names are case-insensitive in older builds and case-sensitive from 2014.

## What it holds

A `:mode=` row, then three sections and nine tags. The file is stored with CRLF line
endings (`testdata/** -text`), and one comment is quoted because it contains a comma. It is
**clean**: the malformed, duplicate, not-a-tag-list, lossy and garbage cases are built in
`tmp_path` by the tests, never committed here.

## Check later

The candidate *"Check the InTouch tag-list reader against a real InTouch export"*, at the
foot of `PROGRESS.md`, is where this file is checked against a real export from an
application the operator owns: column order, quoting, the opening `:mode=` row, and the two
disagreements above.
