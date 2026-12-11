---
id: st_twincat
version: 1
language: st
vendor: twincat
title: IEC 61131-3 Structured Text as TwinCAT 3 (Beckhoff) stores and writes it
---

# Identifier rules

- IEC identifiers are matched case-insensitively: `Motor_Run`, `MOTOR_RUN` and
  `motor_run` name the same symbol, and the code graph folds the case of every
  `plc` symbol for that reason.
- An identifier is a letter or underscore followed by letters, digits and
  underscores. A member path joins identifiers with `.`; a pointer or reference
  is dereferenced with a trailing `^` (`SUPER^`, `THIS^`, `ptr^`), and a member of
  a dereferenced pointer is written `ptr^.Member`.
- A unit is introduced by one of the keywords `PROGRAM`, `FUNCTION_BLOCK`,
  `FUNCTION` or `TYPE`, followed by its name. `TYPE` introduces a struct, an
  enum or an alias. A method, an action and a property accessor are members of
  a unit and are addressed by a dotted path from it; a property's accessors are
  its `.Get` and `.Set` members.
- A variable is declared inside a `VAR` section as `name : type;`, optionally
  with a direct address between the name and the type: `name AT %I* : type;`.
  All `VAR*` sections, arrays, structs and enums are in scope.
- Attribute pragmas are written in braces before a declaration --
  `{attribute 'pack_mode' := '1'}` -- and are tolerated and preserved, never
  treated as code.

# Container formats

- A TwinCAT 3 project stores each unit in an XML container: `.TcPOU` for a
  program, function block or function with its methods, actions and
  properties; `.TcDUT` for a data unit type; `.TcGVL` for a global variable
  list. Plain `.st` and `.exp` exports carry the same text without the wrapper.
- Inside a container the Structured Text sits in `<Declaration>` and
  `<Implementation>` sections. A declaration is a direct CDATA section,
  `<Declaration><![CDATA[...]]></Declaration>`, in every export. The
  implementation element TwinCAT itself writes wraps the CDATA in an `<ST>`
  element: `<Implementation><ST><![CDATA[...]]></ST></Implementation>`; a CDATA
  section placed directly in `<Implementation>`, and a plain-text section with
  no CDATA at all, are also admitted.
- Members appear as `<Method Name="...">`, `<Action Name="...">` and
  `<Property Name="...">` elements, a property holding `<Get>` and `<Set>`
  elements, each with its own declaration and implementation sections.
- A `.TcGVL`'s `<Declaration>` has no wrapping unit keyword: it is a bare list
  of variable declarations.
- A container is read as bytes and decoded by a ladder -- UTF-8 with an optional
  byte-order mark first, then Windows-1252, then a lossy UTF-8 decode as the
  last resort. The original file's encoding is not recoverable at the point text
  is written back into it.
- Text written back into a container must therefore be ASCII only, must contain
  no NUL character, and must never contain the sequence `]]>`, which terminates
  the CDATA section the code is stored in. Line endings are normalised to
  whatever the original file uses.

# Idiom and naming conventions

- Comments are `(* ... *)`, which nest, and `//` to the end of the line. String
  literals are written with `'...'` or `"..."`, and an ST string literal uses
  `$` escapes such as `$N`, `$R` and `$'`. Braces and `$` are therefore ordinary
  source text, never markup.
- Assignment is `:=` and a statement ends with `;`. A call is a name followed by
  a parenthesised argument list; a method called through a pointer is written
  `ptr^.Method(...)`.
- The control structures are `IF ... ELSIF ... ELSE ... END_IF`,
  `CASE ... END_CASE`, `FOR ... END_FOR`, `WHILE ... END_WHILE` and
  `REPEAT ... UNTIL ... END_REPEAT`; every opening keyword has its `END_`
  partner, and a region whose keywords do not balance is a parse degradation,
  not an error.
- The standard timer and edge function blocks are `TON`, `TOF`, `TP`, `R_TRIG`
  and `F_TRIG`: an instance is declared as `name : TON;` and invoked as a call
  on that instance.
- Change only what a request calls for. Keep the engineer's existing
  indentation and naming conventions where they can be seen; do not reformat,
  rename or reorder what was not asked about.

# Vendor quirks

- TwinCAT 3 (Beckhoff) is the first-class dialect: this page describes that
  dialect and no other. A second vendor's Structured Text takes its own page
  rather than an edit to this one.
- A direct address is `%I`, `%Q` or `%M` followed by an optional size letter and
  number, and may end in `*`: `AT %I*`, `AT %Q*`, `AT %M*`.
- `SUPER^` and `THIS^` are dereferenced with `^` like any pointer, and are
  tolerated and preserved wherever they appear.
- Cross-controller exchange is expressed by TwinCAT Network Variable
  publisher and subscriber lists, by `ADSREAD`, `ADSWRITE` and `ADSRDWRT`
  usage, and by EtherCAT bridge and I/O mappings; a symbol change in one
  controller's project can be read by another's through any of them.
- A real export may be Windows-1252 rather than UTF-8, and an export may carry
  its implementation CDATA inside `<ST>` or directly under `<Implementation>`;
  both forms are the same code and are unwrapped to the same text.
