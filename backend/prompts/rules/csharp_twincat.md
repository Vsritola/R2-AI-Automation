---
id: csharp_twincat
version: 1
language: csharp
vendor: twincat
title: C# sources as the C# reader reads them, TwinCAT 3 (Beckhoff) first
---

# Identifier rules

- Names are case-sensitive: `Reset` and `reset` are two different methods,
  and the code graph keeps the case of every `csharp` symbol for that
  reason, so they name two things.
- A name carries every enclosing namespace and type: a member is written
  under its type and a type under its namespace, whether the namespace is a
  block, `namespace Plant.Control { ... }`, or file-scoped,
  `namespace Plant.Control;`, which covers everything after it in the file.
  The reader reads the full name as the dotted path of the enclosing
  namespaces and types and the declaration's own name:
  `Plant.Control.Conveyor.Start`, `Plant.Control.Point.Get`.
- Type parameters are not part of a name: `Clamp<T>` is read as `Clamp`.
- Two members that differ only by their parameters, `Log(int id)` and
  `Log(string s)`, are read once, under one name, and the first is the one
  read.
- A constructor is read under its type's name, `Conveyor`; a destructor
  under `~Conveyor`.

# Container formats

- There is no container: one text file per source, ending `.cs`, in any
  case (`.CS` and `.Cs` are read); a `.csx`, `.cshtml` or `.razor` file is
  not read.
- A file is read as C# when it is not empty, holds no NUL byte, and holds
  at least one thing the grammar recognises; a file of whitespace alone is
  not C#. A file holding only `using` directives or only comments is C# and
  holds nothing to read.
- The bytes are read as UTF-8 with an optional byte-order mark; a file that
  is not valid UTF-8 is still read, with undecodable bytes in its names
  replaced. A CRLF file and its LF copy read the same.
- A `partial` type split across two files is read from each file on its
  own: `public partial class Conveyor` in `Conveyor.cs` and in
  `Conveyor.Log.cs` are read separately, each under the same full name
  `Plant.Control.Conveyor`, each with the members its own file defines.

# Idiom and naming conventions

- What the reader reads is a type declaration and a member with a body: a
  `class`, `struct`, `record`, `record struct` or `interface`, with or
  without a body (a positional record
  `public record Reading(int Id, double Value);` is a full declaration); a
  method, a constructor or a destructor defined inside a type with a block
  body `{ ... }` or an expression body `=> ...`. A member declared without
  a body -- an interface member `void Run();` -- a property
  `public string Name { get; set; }`, an indexer, an operator `operator +`,
  an event, a field, an `enum`, a `delegate` and a `using` directive are
  not definitions the reader reads.
- A `struct`, a `record`, a `record struct` and an `interface` are read as
  a `class` is, each under its own name: `Point`, `Reading`, `Pair`,
  `IRunnable`; a method with a body inside an interface, `void Idle() { }`,
  is read, and the bodiless `void Run();` beside it is not.
- A method with an expression body, `public int Sum() => A + B;`, is read
  as a method with a block body is.
- A method defined in both branches of `#if ... #else ... #endif` is read
  once, as one method; a `#region` around it changes nothing.
- A type declared inside a type's body,
  `private class Nested { public void M() { } }`, is read under its outer
  type's name, `Plant.Control.Conveyor.Nested`, and its members under that
  name.
- Top-level statements are read: in a file whose statements sit outside any
  type, a local function among them, `int Add(int a, int b) => a + b;`, is
  read as a function of the file, and a type declared after the statements,
  `class Helper`, is read as any type is.
- Nothing inside a member's body is read as a definition: a local function
  inside a method, `static int Twice(int q) => q * 2;` or
  `int Local(int q) { ... }`, a lambda `i => $"row {i}"` and an anonymous
  method `delegate { ... }` are not read as definitions.
- The reader reads definitions, not calls: what a body calls --
  `Console.WriteLine(a)`, `k()`, `this.Start()`, `Conveyor.Clamp<int>(3)`,
  `Started?.Invoke(this, EventArgs.Empty)`, `Add(1, twice(2))` -- is not
  read, and no link is made from a definition to what it calls.
- An attribute above a type or a member, `[Serializable]` or
  `[Description("Main line conveyor")]`, is part of that declaration and
  adds no definition of its own; the type below it is read as it would be
  without it.

# Vendor quirks

- TwinCAT 3 (Beckhoff) is the vendor this page is for, and the page says
  only what the reader does: the reader was measured on hand-written files
  that were exported from no project and copied from no vendor SDK, and
  nothing on this page has been checked against a TwinCAT project, the
  TwinCAT ADS .NET library or any Beckhoff sample. A second vendor's C#
  takes its own page rather than an edit to this one.
- The reader has no vendor-shaped behaviour: no attribute, base class,
  interface or naming pattern is treated specially, and `IDisposable` on
  `Conveyor` changes nothing about how it is read.
- When the grammar cannot parse a region -- `int x = ;` -- nothing inside
  that region is read, while the type around it, its other members and the
  types after it are still read; a missing `;` or `>` and a lambda with no
  body, `x =>;`, are noted and the reader reads on. Several such shapes in
  one type can leave the whole type unreadable, which is why the reader's
  test file keeps one per type.
