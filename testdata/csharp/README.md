# csharp -- six hand-written C# files

The six files here are **hand-written**. None of them was exported from a project, and no
vendor SDK, project template, sample, demo application, guide example or other third-party
file was copied into them. They were written at block `P17-G` as the test files for the C#
reader, `backend/app/parsers/csharp_parser.py`, following the operator's answer at `P17-D2`'s
authoring gate for the QuickScript files (`testdata/quickscripts/README.md`) and the C++
files' precedent (`testdata/cpp/README.md`).

The SQL text inside the string literals is invented: it names tables and columns that exist
in no product, and the files prove nothing about what a real automation application's C#
code contains. It exists only to exercise the shapes the pinned grammar was measured to
produce, and to give `P17-H`'s `sql_touches` something to read from the `string_literals`
facet.

## What they hold

Their line endings are part of what the tests assert, and `testdata/** -text` stores them
as written. The grammar's node, `ERROR`, `MISSING` and literal counts below were read from
each file's own bytes by the grammar probe before any test was written.

- `Conveyor.cs` (CRLF) -- two `using` directives; a block `namespace Plant.Control`; a
  `[Serializable]` and an attribute with a string argument on `public partial class Conveyor
  : IDisposable`, which holds a `const string` field with a literal, an event field, a
  constructor with a body, an auto-property with a string initializer, a property with
  accessor bodies, a backing field, `Start()`, a generic `Clamp<T>` with a constraint,
  `Dispose()`, an indexer, an `operator +`, a destructor, a `#region`, a method `Two()`
  defined in both branches of `#if DEBUG ... #else ... #endif`, and a nested `private class
  Nested`; then `public struct Point` with a field and a method, a positional `public record
  Reading`, `public record struct Pair` with an expression-bodied method, `public interface
  IRunnable` with a bodiless `Run()` and a default `Idle()`, `public enum Mode` and `public
  delegate void Handler`. The grammar parsed it with no `ERROR` region and no `MISSING`
  token, so the reader reports the file at `structured` with no warning: the file node, six
  `class` nodes and ten `method` nodes; the class's `string_literals` holds the attribute
  argument, the const and the property initializer.
- `Conveyor.Log.cs` (LF) -- a file-scoped `namespace Plant.Control;`, a `using` after it,
  and the other half of `public partial class Conveyor`, holding `Log(int id)` whose body has
  one string literal of each form in this order -- plain, verbatim over two lines,
  interpolated `$"..."`, interpolated `$@"..."`, raw `"""..."""` over three lines, raw
  interpolated `$"""..."""`, and a lambda whose body is an interpolated literal -- plus a
  `char` literal, an anonymous method, two local functions and calls of every form; then an
  overload `Log(string s)`, `Reset()`, `reset()` and a static constructor. The reader emits
  a second `Conveyor` class node (this file's id), `Log` once, `Reset` and `reset` as two
  nodes, the static constructor, no node for the local functions or the lambda, **seven**
  entries on `Log`'s `string_literals` and no call edge.
- `Program.cs` (LF) -- top-level statements: a `using`, a `var` holding a connection-string
  literal, a `Console.WriteLine`, an expression-bodied local function `Add`, a lambda in a
  `var`, a call of `Add`; then `class Helper` with a static string field. The reader emits a
  `function` node for `Add` and a `class` node for `Helper`; the top-level literal lands on
  the file node and `Helper`'s on the class.
- `broken.cs` (CRLF) -- in a namespace, four classes, one damage shape each, and a clean
  member after every damage: `Region` holds a method with `int x = ;` (the one `ERROR`
  region, a bare `=`) and then `After()` whose body holds a plain literal; `Semi` holds a
  method with `return 1 }` (a `MISSING` `;`) and `After2()`; `Angle` holds a field `List<int
  x;` (a `MISSING` `>`) and `After3()`; `Lambda` holds a method with `x =>;` (a zero-width
  `identifier` with `has_error`, the grammar's third damage shape) and `After4()`. Measured on
  these bytes: one `ERROR`, two `MISSING` tokens, one zero-width leaf, four types, seven
  bodied members, one literal. The reader reports the file at `regex_chunk` with one
  `WARN_PARSE_FALLBACK_REGEX` and three `WARN_CSHARP_MISSING_TOKEN` notes, each naming its
  line; every class and every member is still read, `After`'s literal on `After`. The same
  four shapes in **one** class collapse the whole class into a single `ERROR` region, which
  is why they are split.
- `not_csharp.cs` -- bytes holding NULs -- and `Empty.cs` -- zero bytes -- the not-C# path:
  no node and one `WARN_CSHARP_NOT_CSHARP`.

The LF copy of `Conveyor.cs`, the using-only and comment-only files, the lossy-decode, BOM,
internal-error and far-point cases, the literal inside an `ERROR` region and the literal
nested in an interpolation hole are built in `tmp_path` by the tests, never committed here.
