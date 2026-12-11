---
id: quickscript_wonderware
version: 1
language: quickscript
vendor: wonderware
title: Wonderware InTouch QuickScript, one script per text file, as the QuickScript reader reads it
---

# Identifier rules

- Keywords are matched whatever their case: `endif` is `ENDIF`. The keywords
  the QuickScript reader reads are `IF`, `THEN`, `ELSE`, `ENDIF`, `FOR`, `TO`,
  `STEP`, `NEXT`, `EXIT`, `DIM`, `AS`, `CALL`, `RETURN`, `AND`, `OR`, `NOT`,
  `MOD`, `SHL` and `SHR`.
- Tag names are matched whatever their case: HMI tag dictionaries are
  case-insensitive, and the code graph folds the case of every `hmi` symbol for
  that reason.
- The reader reads a name as a letter, `_` or `$`, followed by letters, digits,
  `_` and `$`. That is the reader's form, not the vendor's rule for tag names.
- `Tag.Dotfield` addresses a field of a tag, as in `HighLevelAlarm.Alarm`; the
  tag it references is the name before the first `.`.
- `AccessName:Item` is a remote reference, as in `PLC1:Motor_Run`.
- `DIM Name AS Type;` declares a local variable. The types the reader reads are
  `Discrete`, `Integer`, `Real` and `Message`.
- A QuickFunction's parameters, declared in its header, are names inside the
  function.

# Container formats

- There is no container: one script per text file, ending `.vbi` or `.vi` in
  any case.
- InTouch keeps the scripts of an application in binary files, by the vendor's
  own list of an application's files, so a text script is one an engineer saved
  as text. The endings, one script per file and the header below are a community
  editor extension's convention, not the vendor's.
- A file may open with a header: the file's first comment, when it opens `{>`,
  holding one `@Field value` line per field and closed by `{<}`. A `{>` comment
  that is not the file's first comment is an ordinary comment.
- `@ScriptType` is one of `Application`, `Window`, `Key`, `Condition`,
  `Data_Change`, `Action`, `ActiveX_Event` and `QuickFunction`, in any case;
  `KeyScript`, `DataChange` and `Application-Script` are accepted for `Key`,
  `Data_Change` and `Application`. `@Name` names the script. A QuickFunction
  carries one `@Param` line per parameter, as in `@Param RawFlow Real`. Other
  fields, such as `@Returns`, `@Event`, `@Trigger` and `@Description`, are kept
  as written. A field other than `@Param` given twice keeps its first value.
- A script with no header is named by its file's stem: `Startup.vi` holds the
  script `Startup`.
- A file is read as a script when its text holds no NUL character, holds at
  least one `;` outside comments and strings, and its first non-blank character
  outside comments and strings is a letter, `_` or `$`.
- The text is decoded as UTF-8 with an optional byte-order mark, then as
  Windows-1252, then as UTF-8 with undecodable bytes replaced. A CRLF file and
  its LF copy read the same.

# Idiom and naming conventions

- A comment is `{ ... }`. It may span lines and does not nest: the first `}`
  closes it. A string literal is `"..."`. Braces are comments, never blocks.
- A statement ends with `;`, and several statements may share a line.
- Assignment is `Name = expression;`, and an equality test is written `==`, as
  in `IF PumpRunning == 1 THEN`. The reader also reads `<>`, `<`, `>`, `<=`,
  `>=`, `+`, `-`, `*`, `/`, `**`, `~`, `&`, `|` and `^`, and the keywords `AND`,
  `OR`, `NOT`, `MOD`, `SHL` and `SHR`, as operators.
- Numbers are written in decimal (`60`), in hex with `0x` (`0x0F`), and as reals
  with a point or an exponent (`100.0`, `1E-3`).
- A branch is `IF condition THEN ... ELSE ... ENDIF;`, the `ELSE` part optional,
  and every `IF` is closed by its own `ENDIF`. Write a further condition as a new
  `IF` inside the `ELSE`, with its own `ENDIF`:
  `IF A THEN B = 1; ELSE IF C THEN D = 2; ENDIF; ENDIF;`. The reader reports an
  `IF` with no `ENDIF`, or an `ENDIF` with no `IF`, as unbalanced.
- Write a loop as `FOR Name = start TO end STEP change` on its own line with no
  `;`, the `STEP` part optional, then the body, then `NEXT;`. `EXIT FOR;` leaves
  the loop. The loop writes to its name.
- A QuickFunction is called with `CALL`, as `CALL Name(arguments)`, in a
  statement or in an expression: `CALL ScaleFlow(LineFlow, 60);`. A name
  followed by `(` without `CALL` is a standard function, as in
  `SQLInsert(ConnectionID, "BatchLog", "BatchBindList");`.
- A QuickFunction gives back its value with `RETURN value;`.

# Vendor quirks

- This page is Wonderware InTouch QuickScript: application, window, key,
  condition, data-change, action and ActiveX event scripts, and QuickFunctions.
  ArchestrA / System Platform object scripting is not described here.
- The syntax on this page follows the vendor's InTouch HMI Scripting and Logic
  Guide (2007, Revision A), as the QuickScript reader does. Nothing on this page
  has been checked against a running InTouch.
- System tags such as `$Second` and `$Minute` begin with `$` and are read like
  any other tag.
- A standard function taking one argument may take it after a space, without
  parentheses: `Show "Overview Trend";`.
