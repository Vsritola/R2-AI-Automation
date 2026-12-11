# cpp -- five hand-written C++ files

The five files here are **hand-written**. None of them was exported from a project, and no
vendor SDK, project template, sample, demo application, guide example or other third-party
file was copied into them. They were written at block `P17-F` as the test files for the C++
reader, `backend/app/parsers/cpp_parser.py`, following the operator's answer at `P17-D2`'s
authoring gate for the QuickScript files (`testdata/quickscripts/README.md`).

`macros.cpp` imitates **no product's macro table**: its macro names (`DEFINE_TABLE`,
`BEGIN_MAP`, `END_MAP`, `EXPORT_API`, `DECLARE_THING`, `CALLCONV`) are invented, and the file
proves nothing about what a real TwinCAT C++ module contains. It exists only to exercise the
shapes the pinned grammar was measured to produce for macro-shaped lines.

## What they hold

Their line endings are part of what the tests assert, and `testdata/** -text` stores them
as written.

- `plant.h` (CRLF) -- `#pragma once`; a namespace; a forward declaration; a `struct` with a
  body; a `class` with a base clause holding a constructor, a destructor, declared methods, a
  conversion operator declaration, a template member declaration, a static member, one
  **inline member body**, `= delete`, `= default` and a pure virtual; a free declaration; a
  `typedef` and a `using` alias. The pinned grammar parsed it with no `ERROR` region and no
  `MISSING` token when this block measured it, so the reader reports the file at
  `structured` with no warning: the file node, two `class` nodes and one `method`.
- `plant.cpp` (LF) -- in a namespace: a constructor with an initializer list, a destructor, a
  conversion operator, an `operator<<` free function, a method returning a pointer, a
  template class with an out-of-line template member and an explicit specialisation of it;
  then a nested namespace `a::b` with a function, an anonymous namespace with a function, an
  `extern "C"` block with a function, a function defined in both branches of an
  `#ifdef ... #else ... #endif`, two functions differing only in case, and bodies full of
  calls of every form. The reader emits one node per definition with a body and **no call
  edge**: the specialisation and the two-branch function each collapse to one node, the
  case pair stays two.
- `macros.cpp` (CRLF) -- three invented macro invocation lines with no semicolon (each one
  `MISSING` token to the grammar), a `class EXPORT_API Motor { ... };` and a
  `DECLARE_THING(Foo) { ... };` (the two macro shapes the reader names and skips), a class
  holding a calling-convention-macro member (one `ERROR` region), and an out-of-line method
  body after all of it. The reader reports the file at `regex_chunk`; the class with the
  macro member and the out-of-line method are still read.
- `not_cpp.cpp` -- bytes holding a NUL -- and `empty.h` -- zero bytes -- the not-C++ path:
  no node and one `WARN_CPP_NOT_CPP`.

The LF copy of the header, the pragma-only file, the lossy-decode, internal-error and
far-point cases are built in `tmp_path` by the tests, never committed here.
