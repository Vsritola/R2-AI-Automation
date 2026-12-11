# sql -- five hand-written SQL files

The five files here are **hand-written**. None of them was exported from a database, and no
vendor dump, demo application, guide example or other third-party file was copied into them.
They were written at block `P17-E` as the test files for the SQL reader,
`backend/app/parsers/sql_parser.py`, following the operator's answer at `P17-D2`'s authoring
gate for the QuickScript files (`testdata/quickscripts/README.md`).

## What they hold

Their line endings are part of what the tests assert, and `testdata/** -text` stores them
as written.

- `schema.sql` (CRLF) -- three `CREATE TABLE` statements and one `CREATE VIEW`, in MySQL's
  own forms: backticked names, `AUTO_INCREMENT`, `ENGINE=InnoDB`, `DEFAULT
  CHARSET=utf8mb4`, a `KEY`, a `COMMENT`, `UNSIGNED`, `PRIMARY KEY (...)` constraints,
  `IF NOT EXISTS`, and one table qualified by a schema. Every statement is one the pinned
  grammar parsed with no `ERROR` region when this block measured it, so the reader reports
  the file at `structured` with no warning.
- `routines.sql` (LF) -- `DELIMITER //` blocks holding two `CREATE PROCEDURE` (one with a
  `DEFINER`), one `CREATE FUNCTION ... DETERMINISTIC` with a `BEGIN` body, one
  `CREATE TRIGGER`, and a closing `DELIMITER ;`. The pinned grammar has no procedure rule
  and leaves these as `ERROR` regions, so the reader finds the four routines by regex and
  reports the file at `regex_chunk`.
- `dump_header.sql` (CRLF) -- the head of a dump in the layout `mysqldump` writes, typed by
  hand: `--` comments, two `/*!40101 ... */;` conditional comments, `DROP TABLE IF EXISTS`,
  one `CREATE TABLE`, `LOCK TABLES ... WRITE`, two `INSERT ... VALUES`, `UNLOCK TABLES`.
  The grammar leaves three `ERROR` regions -- from the semicolon after the first
  conditional comment through the second, `LOCK TABLES`, and `UNLOCK TABLES`; the table
  and its columns between them are still read, at `regex_chunk`.
- `not_sql.sql` -- bytes holding a NUL -- and `empty.sql` -- zero bytes -- the not-SQL path:
  no node and one `WARN_SQL_NOT_SQL`.

The lossy-decode, internal-error and case-folding cases are built in `tmp_path` by the
tests, never committed here.
