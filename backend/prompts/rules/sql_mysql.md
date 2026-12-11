---
id: sql_mysql
version: 1
language: sql
vendor: mysql
title: MySQL SQL, one file of statements, as the SQL reader reads it
---

# Identifier rules

- A name may be written bare, in backticks or in double quotes: `` `line` ``,
  `"Quoted Name"`. The reader strips one surrounding pair of backticks or
  double quotes and changes nothing else inside the name.
- Names are matched whatever their case: SQL identifiers are case-insensitive
  in practice for the dialects in scope, and the code graph folds the case of
  every `sql` symbol for that reason, so `Pump` and `PUMP` name one table.
- A table, view or routine name may be qualified by a schema:
  `` `plant`.`alarm_log` `` is the table `alarm_log` in schema `plant`, and
  the reader keeps the schema with the name.
- A column is named inside its table's `CREATE TABLE`, and its full name is
  the table's followed by its own: `batch.batch_id`, `plant.alarm_log.code`.
- In a routine statement the reader finds by pattern, a bare name is a
  letter, `_` or `$` followed by letters, digits, `_` and `$`. That is the
  reader's pattern, not the vendor's rule.

# Container formats

- There is no container: one text file of statements, ending `.sql` in any
  case. A file ending `.SQL` is read; a file ending `.ddl` is not.
- A file is read as SQL when it is not empty, holds no NUL byte, and holds at
  least one statement or one region the grammar could not parse. A file of
  comments alone is not SQL.
- The bytes are read as UTF-8 with an optional byte-order mark. A file that
  is not valid UTF-8 is still read, with undecodable bytes in its names
  replaced. A CRLF file and its LF copy read the same.
- A `DELIMITER //` ... `DELIMITER ;` block holds routine bodies that
  themselves contain `;`. The grammar has no rule for the `DELIMITER` lines,
  and the reader finds the routines inside such a block by pattern.
- A `mysqldump` file -- `--` comments, `/*!40101 ... */;` conditional
  comments, `DROP TABLE IF EXISTS`, `CREATE TABLE`, `LOCK TABLES ... WRITE`,
  `INSERT ... VALUES`, `UNLOCK TABLES` -- is read for its tables and columns.
  The conditional comments and the `LOCK`/`UNLOCK` lines fall in regions the
  grammar does not parse; the table between them is still read.

# Idiom and naming conventions

- A statement ends with `;`. A table is `CREATE TABLE name (...)`, with
  `IF NOT EXISTS` allowed. Inside the parentheses each column is `name TYPE`
  followed by its options -- `NOT NULL`, `AUTO_INCREMENT`, `DEFAULT ...`,
  `COMMENT '...'` -- and `PRIMARY KEY (...)` and `KEY name (...)` entries are
  constraints, not columns.
- A column's type is written as in the file -- `INT UNSIGNED`, `VARCHAR(64)`,
  `DECIMAL(10,2)`, `DATETIME`, `TEXT` -- and `NOT NULL` marks a column that
  cannot be null; a column without it is left undetermined.
- A routine is `CREATE PROCEDURE`, `CREATE FUNCTION`, `CREATE TRIGGER` or
  `CREATE EVENT`, optionally `CREATE OR REPLACE`, optionally with
  `DEFINER = user@host` before the kind, optionally `IF NOT EXISTS`, then its
  name, whatever the case. The reader finds these by pattern, and a
  `CREATE FUNCTION` the grammar parses whole is read from the tree.
- Outside a `DELIMITER` block, `CREATE FUNCTION name(args) RETURNS type`
  with a `RETURN expression;` body is a form the grammar parses; MySQL's
  `DETERMINISTIC` characteristic is not part of that rule, and the reader
  reads the function past it.
- A view is `CREATE VIEW name AS SELECT ...;`, and the reader reads its name.
- Tables, views and routines are read at the top level of the file: a
  `CREATE TABLE` inside a routine body is not read.

# Vendor quirks

- This page is MySQL: the forms the reader was measured on are MySQL's --
  backticked names, `AUTO_INCREMENT`, `ENGINE=InnoDB`,
  `DEFAULT CHARSET=utf8mb4`, `KEY`, `COMMENT`, `UNSIGNED`,
  `PRIMARY KEY (...)`, `IF NOT EXISTS`, `DEFINER`, `DELIMITER` blocks and the
  `mysqldump` layout. Another dialect takes its own page rather than an edit
  to this one.
- The syntax on this page follows the pinned grammar's parse of hand-written
  files. Nothing on this page has been checked against a running MySQL
  server.
- The grammar has no rule for `CREATE PROCEDURE`, `CREATE TRIGGER` or a
  `DELIMITER` line: the reader finds those routines by pattern and reads
  nothing else from such a region -- no table, no column, and no reference
  from a routine body to a table.
