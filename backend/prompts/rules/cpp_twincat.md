---
id: cpp_twincat
version: 1
language: cpp
vendor: twincat
title: C++ sources and headers as the C++ reader reads them, TwinCAT 3 (Beckhoff) first
---

# Identifier rules

- Names are case-sensitive: `Run` and `run` are two different functions, and
  the code graph keeps the case of every `cpp` symbol for that reason, so
  they name two things.
- A name carries every named namespace and class that encloses it. A
  member defined outside its class is written with the class as a
  qualifier, `Motor::clone`; a namespace encloses it by block,
  `namespace ns { ... }`, or by a nested name, `namespace a::b { ... }`. The
  reader reads the full name as the path of the enclosing namespaces and
  classes and the definition's own name: `ns::Motor::clone`, `a::b::f`.
- Template arguments are not part of a name: `Box<T>::put` and
  `Box<int>::put` name the same member of the same class `Box`, and the
  first definition is the one read.
- An anonymous namespace, `namespace { ... }`, and an `extern "C" { ... }`
  block add nothing to a name: `hidden` and `c_entry` are read under their
  own names.
- A constructor, a destructor, a conversion operator and an operator
  function keep their own names: `Motor`, `~Motor`, `operator int`,
  `operator<<`.

# Container formats

- There is no container: one text file per source or header, ending `.cpp`,
  `.cc`, `.cxx`, `.hpp`, `.hh`, `.hxx` or `.h`, in any case (`.CPP` and
  `.H` are read); a `.c`, `.inl`, `.ipp` or `.tpp` file is not read. A `.h`
  file is read as C++ even when it is a C header.
- A file is read as C++ when it is not empty, holds no NUL byte, and holds
  at least one thing the grammar recognises; a file of whitespace alone is
  not C++. A file holding only `#pragma once` or only comments is C++ and
  holds nothing to read.
- The bytes are read as UTF-8 with an optional byte-order mark; a file that
  is not valid UTF-8 is still read, with undecodable bytes in its names
  replaced. A CRLF file and its LF copy read the same.
- A header and its module are read each on its own: the class defined in
  `plant.h` and the member defined in `plant.cpp` as `Motor::clone` are read
  from each file separately, and the module's definition is read under its
  class's name whether or not the header is beside it.

# Idiom and naming conventions

- What the reader reads is a definition with a body: a `class` or `struct`
  with a body `{ ... };`, a function with a body `{ ... }`, a member defined
  inside its class body (`inline int id() const { return id_; }`), and a
  member defined outside it (`Motor* Motor::clone() const { ... }`). A
  forward declaration `class Motor;`, a declared-only member
  `void start(int speed);`, `= delete`, `= default`, a pure virtual `= 0`, a
  `typedef`, a `using` alias, an `enum` or a `union` is not a definition the
  reader reads.
- A constructor with an initializer list, a destructor, a conversion
  operator, an operator function, and a function returning a pointer or a
  reference are read like any other definition when they have a body:
  `Motor::Motor() : id_(0) { ... }`, `Motor::~Motor() { ... }`,
  `Motor::operator int() const { ... }`,
  `std::ostream& operator<<(std::ostream& out, const Motor& m) { ... }`,
  `Motor* Motor::clone() const { ... }`.
- A function defined in both branches of `#ifdef ... #else ... #endif` is
  read once, as one function.
- The reader reads definitions, not calls: what a body calls -- `helper(id_)`,
  `this->stop()`, `p->stop()`, `ns::helper(1)`, `new Motor()`, `make<int>()`
  -- is not read, and no link is made from a definition to what it calls.
- A `struct` with a body is read as a `class` with a body is.
- A template class, `template <class T> class Box { ... };`, is read once as
  `Box`; a member defined in its body, `T take() { return item_; }`, is read
  as a member of `Box`, and a member defined outside it,
  `template <class T> void Box<T>::put(T item) { ... }`, as `Box::put`.

# Vendor quirks

- TwinCAT 3 (Beckhoff) is the vendor this page is for, and the page says
  only what the reader does: the reader was measured on hand-written files
  that imitate no product's macro table, and nothing on this page has been
  checked against a TwinCAT C++ project, the TwinCAT SDK or a TcCOM module.
  A second vendor's C++ takes its own page rather than an edit to this one.
- A macro invocation on a line of its own with no semicolon --
  `DEFINE_TABLE()`, `BEGIN_MAP(Conveyor)`, `END_MAP()` -- is tolerated: the
  grammar supplies the missing `;`, the line is noted, and the reader reads
  on as if the `;` were there.
- A class head with a macro between `class` and its name,
  `class EXPORT_API Motor { ... };`, is a shape the reader skips whole:
  nothing inside it is read. So is a class head written as a macro,
  `DECLARE_THING(Foo) { ... };`. A class written plainly beside them,
  `class Belt { ... };`, is still read.
- A member declaration holding a calling-convention macro between its type
  and its name, `virtual int CALLCONV Plain(int width);`, is a region the
  grammar cannot parse: nothing inside that region is read, while the class
  around it, its other members and the out-of-line definition
  `int Belt::Plain(int width) { ... }` after it are still read.
- A plain C header guarded by `#ifdef __cplusplus` / `extern "C" {` /
  `#endif` is read as C++: the guard costs the grammar one supplied token
  and the header is still read.
