"""Structured Text to SMV: a model an engine can read, and what it abstracted.

Block `P14-D`, under `0107` decisions 1, 2, 4 and 5. `P13-K` hand-wrote one
154-line SMV model of `FB_Conveyor`, ran NuSMV over it, and got the fixture's
seeded defect back as a two-state counterexample in the engineer's own symbol
names. That model is the evidential basis for three decision records and it is
a throwaway under `docs/spikes/` that nothing imports. This module is that hand
translation promoted into something the product can run.

`P14-C` fixed the division of labour and this module inherits it verbatim:
**`subset.py` says what is outside the verifiable subset and why; this module
decides what can be abstracted away; `P14-F` decides whether a verdict was
reached.** The middle sentence is the whole of this file.

**The translator follows the calls** (D-1). The bodies of the helper blocks a
POU invokes are inlined and only the genuinely untranslatable parts become free
inputs, which is what the spike did by hand. The alternative -- make every
callee a free input -- would still refute the safety property, but the
counterexample would never mention `GVL_Plant.bEStopActive`, because under that
reading the E-Stop is not in the model at all. Of the spike's eleven symbol-map
rows only two name a symbol `FB_Conveyor` declares itself.

**It returns text and writes no file** (D-7). `SmvModel.text` is a string;
nothing here opens a path or starts a process. That is not tidiness: an output
path would be derived from a project name or a POU name, both ingested content,
and path guards are on `run-block` section 5's halt list. Same shape as
`engine_binary.py`'s *"this module resolves; it never runs"*, and for the same
reason -- settle one address at a time.

**It emits properties it is handed and invents none** (D-10).
`Requirement.formal_property` is null on all 32 fixture requirements and its
producer is `P14-G`, which is safety-critical and is not a dependency of this
block.

## What `abstractions` means, and what it does not

`SmvModel.abstractions` is **the out-of-subset report** and nothing else: one
row for every construct `classify_pou` puts outside the subset, carrying the
classifier's own reason. Section 9.2's *"never silently skipped"* is that list.
Because D-1 makes the model span more than one POU, the list spans them too:
the POU's own out-of-subset constructs are reported in the caller's line
coordinates with an empty `instance_path`, and every unit inlined into it
reports its own in that unit's coordinates with the instance path that reached
it. That is how the spike's `bCriticalActive` -- an `FB_AlarmManager` construct
reached through two levels of call -- carries an `[OUT-OF-SUBSET]` marker in a
model of `FB_Conveyor`.

Three other things are *also* approximations, and each is a modelling choice
**inside** the subset rather than a construct the classifier put outside it:

* **the timer preset**, which the spike abstracted and labelled in its symbol
  map's origin column rather than as an out-of-subset marker;
* **an operator no encoder supports**, which `subset.py`'s own docstring hands
  to this module in as many words -- *"an expression whose operands are all
  in-subset is reported as inside even if no encoder supports the operator
  joining them ... whether such an expression can actually be encoded is
  `P14-D`'s question"*;
* **a loop whose trip count is not a literal**, and a call tree deeper than
  `MAX_INLINE_DEPTH` or one that closes a cycle.

All three are over-approximations -- every real behaviour is still in the model,
plus behaviours that are not -- so a property proved against the model is sound
and a counterexample may be spurious. Each is recorded in the symbol map's
`origin` field and marked in the model text, so nothing is silent; what they
are not is a claim that the classifier put the construct outside the subset,
which it did not.

`P14-E` changes exactly one thing about that list, and the sentence it changes
used to read *"none of them is an `Abstraction`"*. Under `timer_mode="clock"`
the model CLAIMS to represent presets, so a timer whose preset does not resolve
is a gap the reader must be told about at the same prominence as an
out-of-subset construct -- and it takes an `Abstraction` row carrying the
classifier's own **in-subset** reason code `timer-abs`. It is rendered under its
own `[UNCLOCKED-PRESET]` marker and never under `[OUT-OF-SUBSET]`, because it is
not one, and printing it there would be a false statement in the model's own
text. Under `abstract` no such row exists and the list above holds unchanged.

## The scan, and why some names are `DEFINE` and some are `VAR`

The model's state is the PLC's persistent state at a scan boundary. One SMV
step is one scan. Every statement is executed symbolically in source order, so
a value written and then read within a scan reads the new value -- which is
what a PLC does and what makes `AG (tonTripDelay.Q -> !fbVfd_bEnable)` hold in
the spike's model rather than lagging a step behind it.

A variable is emitted as a `VAR` with `init`/`next` when the scan can read its
previous value: it is read before it is written, or it is only conditionally
written and therefore retains. A variable the scan overwrites unconditionally
before any read is not state at all -- it is a function of the state and the
inputs -- and is emitted as a `DEFINE`. `bJammed` is the second kind and
`FB_EdgeLatch.bLatched` is the first.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Literal, assert_never

from backend.app.parsers.st_parser import mask_comments_and_strings
from backend.app.requirements.models import RequirementKind
from backend.app.verification.subset import (
    ConstructVerdict,
    SubsetReason,
    TypeEnvironment,
    classify_pou,
    declared_types,
)

__all__ = [
    "SymbolMapping",
    "Abstraction",
    "SmvModel",
    "translate_pou",
    "st_symbol_for",
    "MAX_INLINE_DEPTH",
    "DEFAULT_ENGINE_TIMEOUT_SECONDS",
    # Block `P14-E`: `0107` decision 2's rule, and the clock's stated basis.
    "TimerMode",
    "timer_mode_for",
    "DEFAULT_SCAN_TIME_MS",
    # Block `P14-G`, `0113` decision 6: the frozen ten above are opened by
    # **exactly one**, in the open. `P14-D` opened the surface from seven and
    # `P14-E` from nine; each edited and renamed the enumerating test in the
    # same commit, and so does this.
    # `test_public_surface_is_exactly_the_eleven_names_p14g_opened_it_to` is
    # that edit. `run-block` section 5's guard shape applies: the brief and the
    # record both name this identifier, and a second one would be a halt.
    "smv_name_for",
]


#: How deep the call-tree walk follows an instance before it stops (D-9). A
#: callee beyond this depth, or one already being inlined, is replaced by free
#: inputs for the members that are read, recorded in the symbol map rather than
#: recursed into. Eight is well clear of this repository's corpus, whose
#: deepest chain is `FB_Conveyor -> fbSensor -> fbDebounce -> tonDebounce` at
#: three; the bound exists because an inliner that recurses on a legal ST
#: construct is a hang in a product that has just acquired the right to run an
#: external engine, not because the corpus needs it.
MAX_INLINE_DEPTH = 8

#: The verification timeout `BLUEPRINT_V2_5.md` section 4.7 requires, in
#: seconds. **`P14-D` fixes this number and `P14-F` builds the setting** -- the
#: `/config` path, its stored file, its settings-page panel and its enforcement
#: -- because nothing reads the number until an engine runs, and a setting
#: shipped a block early is an adjustable value that adjusts nothing. The
#: hand-over shape is `verification_timeout_seconds`, integer `> 0`, at a second
#: `/config/*` path with `GET` and `POST`.
#:
#: The value is derived from measurement, not picked. Block `P14-D` ran the
#: shipped `vendor/nusmv/NuSMV.exe` over one emitted model for each of the 44
#: POUs in this repository's two corpora, under a 600-second bound, and recorded
#: every wall time. The distribution is bimodal and the gap is nearly four orders
#: of magnitude: 41 of the 44 finish in about a tenth of a second, and 3 do not
#: finish at all -- the ones in which an eight-byte CRC-16 is unrolled into a
#: sixteen-bit word expression, a construct wholly INSIDE section 9.2's subset.
#:
#: So the distribution does not fix a number by itself: any value between the
#: slowest completed run and the bound separates the two modes equally well.
#: What fixes it is that **600 is the only value in that interval this block
#: actually observed a model failing to finish under.** Every smaller default
#: would be an untested guess about where the second mode begins.
#:
#: One limit, stated because a reader will otherwise over-read the number: those
#: runs are parse, flatten and encode, NOT model checking, because the emitted
#: models carry no property -- `Requirement.formal_property` is null on all 32
#: fixture requirements and its producer is `P14-G`. This is therefore a floor
#: on what `P14-F` must allow, not a ceiling, and `P14-F` may find it low once
#: properties exist. The full arithmetic is in
#: `docs/verification/evidence/v2-p14d-st-to-smv.txt`.
DEFAULT_ENGINE_TIMEOUT_SECONDS = 600

#: How a model encodes its timers (`P14-E`).
#:
#: `abstract` is `P14-D`'s `TON_abs` family: `Q` may fire on any scan the input
#: is held, the preset is not represented at all, and each instance owes a
#: fairness constraint. Sound for a safety property, and a property whose truth
#: depends on the preset VALUE is not expressible against it -- which is the
#: defect `cylinder-clamp-debounce-units` is, and the reason `clock` exists.
#:
#: `clock` gives each timer whose preset resolves a real bounded counter, so a
#: `T#250S` debounce and a `T#30MS` one produce different models. It costs the
#: tick count in state, which is why it is selected per requirement rather than
#: taken everywhere.
TimerMode = Literal["abstract", "clock"]

#: The PLC scan period the bounded clock assumes, in milliseconds. **`P14-E`
#: fixes this number and `P14-F` builds the setting** -- the `/config` path, its
#: stored file and its settings-page panel, beside the verification timeout that
#: row already carries -- because nothing runs the engine until `P14-F`, and a
#: setting shipped a block early is an adjustable value that adjusts nothing.
#: The hand-over shape is `scan_time_ms`, integer `> 0`, the `gt=0` pattern
#: `LlmConfigRequest.context_length` already uses. `translate_pou` takes the
#: value as a keyword from the first line of this block, so what `P14-F` builds
#: has something to set rather than a constant to refactor.
#:
#: The value is ASSUMED, and that is the half a reader must not miss. Nothing
#: this product ingests carries a scan period: `PlantLine.tsproj` is nine lines
#: holding a `Name` and one `Compile` item -- no task element, no cycle time, no
#: priority -- and there is no `.xti` or task file anywhere in the corpus. A
#: value that cannot be derived must be *stated*, so every clocked model carries
#: it in its own header text and every clocked timer carries it in the symbol
#: map's `origin`.
#:
#: Why 10, so the number is not mistaken for taste: it is `P13-K`'s own costing
#: basis, repeated verbatim by `0107` decision 2, **and** it is the coarsest step
#: that keeps this corpus's shortest preset above one tick. `T#20MS` is 2 ticks
#: at 10 ms and 1 tick at 20 ms, at which point `T#20MS`, `T#30MS` and `T#50MS`
#: stop being distinguishable and the mode's whole purpose is lost on three of
#: the four debounce sites.
DEFAULT_SCAN_TIME_MS = 10


def timer_mode_for(kind: RequirementKind) -> TimerMode:
    """Which timer encoding a requirement of this kind is proved against.

    `0107` decision 2's sentence, in the machine rather than in prose: a real
    counter when the requirement under proof is `kind:timing`, the abstraction
    everywhere else. The cost is the reason it is not simply taken everywhere --
    a 30 000-tick counter is 30 000 states for one timer, and a functional or
    safety property does not need it.

    It takes the **kind** and not the whole `Requirement`, because the kind is
    the only field the rule reads and a function handed the whole requirement
    invites a later session to read more of it.

    Total over the enum, with no default arm: a fourth `RequirementKind` added
    later reaches `assert_never` -- a type error at check time and a raise at run
    time -- rather than falling silently into a mode.
    """
    if kind is RequirementKind.TIMING:
        return "clock"
    if kind is RequirementKind.FUNCTIONAL:
        return "abstract"
    if kind is RequirementKind.SAFETY:
        return "abstract"
    assert_never(kind)


#: How many iterations of a loop are unrolled before the loop-carried variables
#: are over-approximated. Private: `MAX_INLINE_DEPTH` is public because a caller
#: reasoning about an incomplete model needs it, and this is an encoder detail.
_MAX_LOOP_UNROLL = 8

#: SMV keywords and built-ins an ST identifier must not collide with. A
#: collision is renamed and the rename is recorded in the symbol map, so the
#: original name is still recoverable from a counterexample.
_RESERVED = frozenset(
    """
    MODULE VAR IVAR FROZENVAR DEFINE ASSIGN CONSTANTS TRANS INIT INVAR FAIRNESS
    JUSTICE COMPASSION SPEC CTLSPEC LTLSPEC INVARSPEC PSLSPEC COMPUTE ISA
    init next case esac boolean array of in union xor xnor mod TRUE FALSE
    integer real word signed unsigned extend resize bool toint count swconst
    uwconst sizeof min max abs A E G F X U V S T Y Z H O EBF ABF EBG ABG
    self process MIRROR PRED MIRROR
    """.split()
)


# --------------------------------------------------------------------------
# The public result types
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class SymbolMapping:
    """One identifier in the emitted model, and the ST symbol it stands for.

    `smv_name` is unique across a model: `st_symbol_for` is an exact-match
    lookup over these rows and never a substring rewrite. The spike's own
    renderer had to order its substitutions longest-name-first so that
    `tonTripDelay.Q` was not reached as `tonTripDelay`; a structured map removes
    that hazard instead of inheriting it.

    `origin` says where the name came from and, when the model approximates,
    what it approximated -- an abstracted timer preset, an operator no encoder
    supports, a loop unrolled to its bound, a call tree cut at its depth.
    """

    smv_name: str
    st_symbol: str
    st_type: str
    origin: str


#: The two `SymbolMapping.origin` prefixes `smv_name_for` selects on, named
#: once so the rows and the lookup cannot drift apart (`0113` decision 6).
#: **Both the recording sites and the lookup read these**, which is the whole
#: reason the lookup lives in this module: a reword edits one constant and both
#: ends move in the same commit. Private, so they add no public name -- the
#: block that introduced them was permitted exactly one, and it spent it on
#: `smv_name_for`.
_ORIGIN_OVER_APPROXIMATED = "over-approximated: "
_ORIGIN_INTERMEDIATE = " after write "


@dataclass(frozen=True)
class Abstraction:
    """One construct outside the verifiable subset, reported not skipped.

    Exactly the constructs `classify_pou` puts outside, with the classifier's
    own reason: `member_path` and `line` address the construct in the
    coordinates of the blocks it was classified from, which for the POU under
    translation are the caller's own and for an inlined unit are that unit's.

    `instance_path` is empty for the POU's own constructs and otherwise names
    the ST instance chain that reached the unit -- `fbInterlock.fbAlarmManager`.
    `smv_name` is the free input the construct became, or empty when it
    produced no name at all.
    """

    member_path: str
    line: int
    text: str
    reason: SubsetReason
    instance_path: str = ""
    smv_name: str = ""


@dataclass(frozen=True)
class SmvModel:
    """One POU's SMV model: the text, the symbol map, the abstraction report."""

    pou: str
    text: str
    symbols: tuple[SymbolMapping, ...] = ()
    abstractions: tuple[Abstraction, ...] = ()


def st_symbol_for(model: SmvModel, smv_name: str) -> str | None:
    """The ST symbol `smv_name` stands for in `model`, or `None`.

    Exact match on the whole name. A counterexample renderer that matched
    substrings would rewrite `tonTripDelay` inside `tonTripDelay.Q`; this
    cannot, which is the point of carrying a structured map at all.
    """
    for row in model.symbols:
        if row.smv_name == smv_name:
            return row.st_symbol
    return None


def smv_name_for(model: SmvModel, st_symbol: str) -> str | None:
    """The SMV name `st_symbol` is called in `model`, or `None`.

    Block `P14-G`, `0113` decision 6, and the **eleventh** public name in this
    module. The exact-match inverse of `st_symbol_for`, and the reason it has
    to exist is measured rather than argued: properties are stored in the
    engineer's own ST symbol names (`0113` decision 3) and consumed in the
    engine's, and **no spelling rule connects the two**. Across the 32
    `PlantLine_PLC` container POUs this map holds 966 rows, 344 of which name a
    real location, and **131 of those 344 are unreachable by any naming rule**
    -- a GVL global keeps its module prefix, an over-approximated location
    gains `_nd1`, a timer output keeps a **real dot** (`tonDebounce.Q` is a
    submodule field, so the SMV namespace is not even flat) and a timer input is
    renamed `_trig`. `_fresh` also disambiguates, so the map is not injective in
    the ST direction: `FB_Outer.fbA.b` becomes `fbA_b` while `FB_Outer.fbA_b`
    becomes `fbA_b_2`.

    **Two kinds of row are never returned**, which is what makes the answer
    usable in a property:

    - a **mid-scan intermediate**, the value of a location part-way through one
      scan. 622 of the 966 rows are these. A property resolved onto one would
      be a claim about a moment inside a scan rather than about the location.
    - an **over-approximation**, the free input a construct outside the subset
      became. Where a symbol has both, the state row wins; where it has only
      an over-approximated row, this answers `None`. On the tracked corpus the
      six symbols in that second case are not identifiers at all -- they are the
      *text* of a condition, `IF rDelta > rRate THEN` -- so nothing that could
      occur in a property is lost.

    **Why this lives inside the translator** (`0113` decision 6). The rule is
    written against `_ORIGIN_OVER_APPROXIMATED` and `_ORIGIN_INTERMEDIATE`,
    the same two constants the recording sites below build their rows from, so
    a reword moves producer and consumer together in one file and one commit.
    Reconstructed from outside, the only discriminator available is the English
    in `SymbolMapping.origin` -- and a later reword there would silently select
    a different signal, leaving a proof that had quietly become a proof about
    something else. This repository's platform-facts section is a list of
    clean-looking checks that were blind to the question; building another one
    deliberately, on a verification surface, is the trade this refuses.

    Returns the **first** qualifying row, which is scan order, so a symbol
    written twice in one scan resolves to the name of its first write.
    """
    for row in model.symbols:
        if row.st_symbol != st_symbol:
            continue
        if _ORIGIN_INTERMEDIATE in row.origin:
            continue
        if row.origin.startswith(_ORIGIN_OVER_APPROXIMATED):
            continue
        return row.smv_name
    return None


# --------------------------------------------------------------------------
# SMV types
# --------------------------------------------------------------------------


_TypeKind = Literal["bool", "word", "enum", "array", "struct", "fb", "opaque"]


@dataclass(frozen=True)
class _Type:
    """What one storage location is worth in SMV."""

    kind: _TypeKind
    width: int = 0
    signed: bool = False
    enum: str = ""
    literals: tuple[str, ...] = ()
    low: int = 0
    high: int = -1
    elem: _Type | None = None
    unit: str = ""

    def declaration(self) -> str:
        if self.kind == "bool":
            return "boolean"
        if self.kind == "word":
            sign = "signed" if self.signed else "unsigned"
            return f"{sign} word[{self.width}]"
        if self.kind == "enum":
            return "{" + ", ".join(self.literals) + "}"
        if self.kind == "array" and self.elem is not None:
            return f"array {self.low}..{self.high} of {self.elem.declaration()}"
        return ""


_BOOL = _Type(kind="bool")
_OPAQUE = _Type(kind="opaque")

#: IEC elementary integer types and the SMV word that represents each exactly.
#: A word is used rather than an SMV integer range for two reasons that are
#: both load-bearing: NuSMV rejects a range literal wider than a 32-bit signed
#: integer outright, so `UDINT` has no range form at all; and word arithmetic
#: wraps, which is the semantics `modbus-tx-counter-rollover` turns on.
_INT_WORDS: Mapping[str, tuple[int, bool]] = {
    "SINT": (8, True),
    "USINT": (8, False),
    "BYTE": (8, False),
    "INT": (16, True),
    "UINT": (16, False),
    "WORD": (16, False),
    "DINT": (32, True),
    "UDINT": (32, False),
    "DWORD": (32, False),
    "LINT": (64, True),
    "ULINT": (64, False),
    "LWORD": (64, False),
}

_TIMER_FBS = frozenset({"TON", "TOF", "TP"})
_EDGE_FBS = frozenset({"R_TRIG", "F_TRIG"})

#: Standard functions this encoder maps onto an SMV operator. Anything else
#: named like a call resolves to a user unit or, failing that, is
#: over-approximated.
_BITWISE_CALLS = frozenset({"SHR", "SHL", "AND", "OR", "XOR", "NOT"})


# --------------------------------------------------------------------------
# Expressions
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class _E:
    """One rendered SMV expression, its type, and what it reads.

    `deps` holds the *start-of-scan* symbols the expression reads, which is how
    a variable that retains its previous value is told apart from one the scan
    overwrites. `const` carries an integer value when the expression is a
    literal, which is what makes an array index and a loop bound usable.
    """

    text: str
    type: _Type
    deps: frozenset[str] = frozenset()
    const: int | None = None


def _bool_lit(value: bool) -> _E:
    return _E("TRUE" if value else "FALSE", _BOOL)


def _word_lit(value: int, type_: _Type) -> _E:
    width = type_.width
    if type_.signed:
        span = 1 << width
        wrapped = ((value + (span >> 1)) % span) - (span >> 1)
        text = f"{'-' if wrapped < 0 else ''}0sd{width}_{abs(wrapped)}"
    else:
        wrapped = value % (1 << width)
        text = f"0ud{width}_{wrapped}"
    return _E(text, type_, const=value)


def _fits(value: int, type_: _Type) -> bool:
    """Does the constant round-trip at this width, unwrapped?

    `_word_lit` wraps modulo 2^width, and a wrapped literal is a number in the
    model that no ST text says. A unify or coerce that would wrap refuses
    instead, and the expression over-approximates, recorded (P15E-04).
    """
    if type_.signed:
        half = 1 << (type_.width - 1)
        return -half <= value < half
    return 0 <= value < (1 << type_.width)


def _default_for(type_: _Type) -> _E | None:
    """The value ST gives a declaration with no initialiser."""
    if type_.kind == "bool":
        return _bool_lit(False)
    if type_.kind == "word":
        return _word_lit(0, type_)
    if type_.kind == "enum" and type_.literals:
        return _E(type_.literals[0], type_)
    return None


# --------------------------------------------------------------------------
# The ST expression grammar
# --------------------------------------------------------------------------


_TOKEN_RE = re.compile(
    r"""
    (?P<ws>\s+)
  | (?P<based>\d+\#[0-9A-Fa-f_]+)
  | (?P<typed>[A-Za-z_]\w*\#[0-9A-Za-z_.:+\-]+)
  | (?P<number>\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+\-]?\d+)?)
  | (?P<name>[A-Za-z_]\w*)
  | (?P<op>:=|=>|<=|>=|<>|\*\*|[-+*/<>=()\[\],.;])
  | (?P<other>.)
    """,
    re.VERBOSE,
)

_KEYWORD_OPS = {"AND", "OR", "XOR", "NOT", "MOD"}


@dataclass(frozen=True)
class _Tok:
    kind: str
    text: str


def _tokenise(masked: str) -> list[_Tok]:
    out: list[_Tok] = []
    for match in _TOKEN_RE.finditer(masked):
        kind = match.lastgroup or "other"
        if kind == "ws":
            continue
        text = match.group()
        if kind == "name" and text.upper() in _KEYWORD_OPS:
            kind = "kw"
            text = text.upper()
        out.append(_Tok(kind, text))
    return out


# The AST. Small on purpose: everything an implementation in this corpus can
# say, and nothing that would need a grammar decision the blueprint has not
# made.


@dataclass(frozen=True)
class _Ref:
    """A dotted path, each part optionally indexed: `GVL.a[i].b`."""

    parts: tuple[tuple[str, "_Ast | None"], ...]


@dataclass(frozen=True)
class _Lit:
    kind: str
    text: str


@dataclass(frozen=True)
class _Call:
    target: _Ref
    args: tuple[tuple[str, "_Ast"], ...]


@dataclass(frozen=True)
class _Un:
    op: str
    operand: "_Ast"


@dataclass(frozen=True)
class _Bin:
    op: str
    left: "_Ast"
    right: "_Ast"


_Ast = _Ref | _Lit | _Call | _Un | _Bin


class _ParseError(Exception):
    """The text is not an expression this grammar accepts."""


class _Parser:
    """Recursive descent over IEC 61131-3 expression precedence."""

    _LEVELS: tuple[tuple[str, ...], ...] = (
        ("OR",),
        ("XOR",),
        ("AND", "&"),
        ("=", "<>"),
        ("<", ">", "<=", ">="),
        ("+", "-"),
        ("*", "/", "MOD"),
    )

    def __init__(self, tokens: Sequence[_Tok]) -> None:
        self._tokens = list(tokens)
        self._at = 0

    def peek(self) -> _Tok | None:
        return self._tokens[self._at] if self._at < len(self._tokens) else None

    def take(self) -> _Tok:
        token = self.peek()
        if token is None:
            raise _ParseError("unexpected end of expression")
        self._at += 1
        return token

    def accept(self, text: str) -> bool:
        token = self.peek()
        if token is not None and token.text == text:
            self._at += 1
            return True
        return False

    def expect(self, text: str) -> None:
        if not self.accept(text):
            raise _ParseError(f"expected {text!r}")

    def at_end(self) -> bool:
        return self._at >= len(self._tokens)

    def expression(self, level: int = 0) -> _Ast:
        if level >= len(self._LEVELS):
            return self.unary()
        left = self.expression(level + 1)
        while True:
            token = self.peek()
            if token is None or token.text.upper() not in self._LEVELS[level]:
                return left
            self.take()
            right = self.expression(level + 1)
            left = _Bin(token.text.upper(), left, right)

    def unary(self) -> _Ast:
        token = self.peek()
        if token is not None and token.text.upper() in ("NOT", "-", "+"):
            self.take()
            return _Un(token.text.upper(), self.unary())
        return self.primary()

    def primary(self) -> _Ast:
        if self.accept("("):
            inner = self.expression()
            self.expect(")")
            return inner
        token = self.take()
        if token.kind in ("number", "based", "typed"):
            return _Lit(token.kind, token.text)
        if token.kind != "name":
            raise _ParseError(f"unexpected token {token.text!r}")
        parts: list[tuple[str, _Ast | None]] = []
        name = token.text
        while True:
            index: _Ast | None = None
            if self.accept("["):
                index = self.expression()
                self.expect("]")
            parts.append((name, index))
            if not self.accept("."):
                break
            following = self.take()
            if following.kind != "name":
                raise _ParseError("expected a member name after '.'")
            name = following.text
        reference = _Ref(tuple(parts))
        if self.accept("("):
            return _Call(reference, self.arguments())
        upper = parts[0][0].upper()
        if len(parts) == 1 and upper in ("TRUE", "FALSE"):
            return _Lit("bool", upper)
        return reference

    def arguments(self) -> tuple[tuple[str, _Ast], ...]:
        args: list[tuple[str, _Ast]] = []
        if self.accept(")"):
            return ()
        while True:
            label = ""
            mark = self._at
            token = self.peek()
            if token is not None and token.kind == "name":
                self.take()
                if self.accept(":=") or self.accept("=>"):
                    label = token.text
                else:
                    self._at = mark
            args.append((label, self.expression()))
            if self.accept(","):
                continue
            self.expect(")")
            return tuple(args)


def _parse_expression(text: str) -> _Ast:
    parser = _Parser(_tokenise(text))
    if parser.at_end():
        raise _ParseError("empty expression")
    tree = parser.expression()
    if not parser.at_end():
        raise _ParseError("trailing tokens")
    return tree


_ASSIGN_SPLIT_RE = re.compile(r":=(?!=)")


def _split_assignment(masked: str) -> tuple[str, str] | None:
    """`a.b := c + 1;` -> `('a.b', 'c + 1')`, at parenthesis depth zero."""
    depth = 0
    for index, char in enumerate(masked):
        if char in "([":
            depth += 1
        elif char in ")]":
            depth = max(0, depth - 1)
        elif char == ":" and depth == 0 and masked[index : index + 2] == ":=":
            return masked[:index], masked[index + 2 :].strip().rstrip(";").strip()
    return None


# --------------------------------------------------------------------------
# Declarations
# --------------------------------------------------------------------------


_SECTION_OPEN_RE = re.compile(
    r"^[ \t]*(VAR_INPUT|VAR_OUTPUT|VAR_IN_OUT|VAR_GLOBAL|VAR_TEMP|VAR_STAT|VAR)"
    r"\b(?P<rest>.*)$",
    re.IGNORECASE,
)
_SECTION_CLOSE_RE = re.compile(r"^[ \t]*END_VAR\b", re.IGNORECASE)
_STRUCT_OPEN_RE = re.compile(r"^[ \t]*STRUCT\b", re.IGNORECASE)
_STRUCT_CLOSE_RE = re.compile(r"^[ \t]*END_STRUCT\b", re.IGNORECASE)
_PRAGMA_RE = re.compile(r"\{[^}]*\}")
_DECL_RE = re.compile(
    r"^([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*"
    r"(?:AT\s+[^:]+?)?\s*:\s*(.+)$",
    re.DOTALL,
)
_HEADER_RE = re.compile(
    r"^[ \t]*(FUNCTION_BLOCK|FUNCTION|PROGRAM|METHOD|TYPE|PROPERTY|ACTION)"
    r"\b[ \t]*([A-Za-z_]\w*)?[ \t]*(?::[ \t]*([^;]+))?",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _Decl:
    """One declared identifier, with the section that declared it."""

    section: str
    name: str
    type_text: str
    init_text: str
    line: int


def _declarations(text: str) -> list[_Decl]:
    """Every declared identifier of one declaration block, in source order."""
    masked = mask_comments_and_strings(text)
    raw_lines = text.splitlines()
    masked_lines = masked.splitlines()
    out: list[_Decl] = []
    section = ""
    buffer: list[str] = []
    buffer_masked: list[str] = []
    buffer_line = 0
    for index, masked_line in enumerate(masked_lines):
        raw_line = raw_lines[index] if index < len(raw_lines) else ""
        if not section:
            opened = _SECTION_OPEN_RE.match(masked_line)
            if opened is not None:
                section = opened.group(1).upper()
            elif _STRUCT_OPEN_RE.match(masked_line):
                section = "STRUCT"
            continue
        if _SECTION_CLOSE_RE.match(masked_line) or _STRUCT_CLOSE_RE.match(masked_line):
            section = ""
            buffer, buffer_masked = [], []
            continue
        if not _PRAGMA_RE.sub("", masked_line).strip():
            continue
        if not buffer:
            buffer_line = index + 1
        buffer.append(raw_line)
        buffer_masked.append(masked_line)
        if ";" not in masked_line:
            continue
        raw = " ".join(part.strip() for part in buffer).strip()
        joined = _PRAGMA_RE.sub(
            "", " ".join(part.strip() for part in buffer_masked)
        ).strip()
        buffer, buffer_masked = [], []
        if not joined:
            continue
        match = _DECL_RE.match(joined.rstrip(";").strip())
        if match is None:
            continue
        body = match.group(2).strip()
        init_text = ""
        split = _ASSIGN_SPLIT_RE.split(body, maxsplit=1)
        type_text = split[0].strip()
        if len(split) == 2:
            raw_split = _ASSIGN_SPLIT_RE.split(raw.rstrip(";"), maxsplit=1)
            init_text = raw_split[1].strip() if len(raw_split) == 2 else split[1].strip()
        for name in (n.strip() for n in match.group(1).split(",")):
            if name:
                out.append(_Decl(section, name, type_text, init_text, buffer_line))
    return out


def _header(text: str) -> tuple[str, str, str]:
    """`(kind, name, return type)` of a declaration block's header line."""
    for line in mask_comments_and_strings(text).splitlines():
        match = _HEADER_RE.match(line)
        if match is not None:
            return (
                match.group(1).upper(),
                (match.group(2) or "").strip(),
                (match.group(3) or "").strip().rstrip(";").strip(),
            )
    return ("", "", "")


_ARRAY_RE = re.compile(
    r"^ARRAY\s*\[\s*(-?\d+)\s*\.\.\s*(-?\d+)\s*\]\s*OF\s+(.+)$",
    re.IGNORECASE | re.DOTALL,
)
_TYPE_HEAD_RE = re.compile(r"^([A-Za-z_]\w*)")


def _type_head(type_text: str) -> str:
    match = _TYPE_HEAD_RE.match(type_text.strip())
    return match.group(1) if match is not None else ""


# --------------------------------------------------------------------------
# `P14-E` -- the duration grammar and the tick arithmetic
# --------------------------------------------------------------------------

#: The declared types a timer preset can have. A location of one of these has no
#: SMV type -- `_flatten_decl` gives it no storage -- so the bounded clock reads
#: the declaration itself rather than an expression compiled from it.
_TIME_TYPES = frozenset({"TIME", "LTIME"})

#: `T#`'s four accepted prefixes.
_DURATION_PREFIXES = frozenset({"T", "TIME", "LT", "LTIME"})

#: Each unit suffix, the nanoseconds it is worth, and its rank in the descending
#: order IEC requires. `MS`, `US` and `NS` are matched before `M` and `S` in the
#: pattern below, so `T#30MS` is thirty milliseconds and never thirty minutes
#: followed by a stray `S`.
_DURATION_UNITS: Mapping[str, tuple[int, int]] = {
    "D": (86_400_000_000_000, 7),
    "H": (3_600_000_000_000, 6),
    "M": (60_000_000_000, 5),
    "S": (1_000_000_000, 4),
    "MS": (1_000_000, 3),
    "US": (1_000, 2),
    "NS": (1, 1),
}

_DURATION_PART_RE = re.compile(r"(\d+(?:\.\d+)?)(MS|US|NS|D|H|M|S)", re.IGNORECASE)


def _parse_duration_ns(text: str) -> int | None:
    """One IEC duration literal in nanoseconds, or `None` if it is not one.

    `T#250S`, `T#30MS`, `T#2S` and the compound `T#1M30S` -- the whole grammar
    this corpus reaches and a little more, since `TIME#`, `LT#`, `LTIME#`, a
    fractional component and the sub-millisecond units cost nothing to accept.

    Anything the grammar does not admit returns `None` rather than a number: a
    negative duration, a repeated or out-of-order unit (`T#1S1S`), a trailing
    character. That matters more than it looks. A preset the encoder cannot read
    keeps its abstraction and is reported; a preset it *mis*-reads would put a
    tick count in the model that no ST text says, which is the silent skip
    section 9.2 forbids, wearing a number.
    """
    if "#" not in text:
        return None
    prefix, rest = text.split("#", 1)
    if prefix.strip().upper() not in _DURATION_PREFIXES:
        return None
    rest = rest.strip().replace("_", "")
    if not rest:
        return None
    total = 0.0
    consumed = 0
    rank = len(_DURATION_UNITS) + 1
    for match in _DURATION_PART_RE.finditer(rest):
        if match.start() != consumed:
            return None
        scale, order = _DURATION_UNITS[match.group(2).upper()]
        if order >= rank:
            return None
        rank = order
        total += float(match.group(1)) * scale
        consumed = match.end()
    if consumed == 0 or consumed != len(rest):
        return None
    return int(total)


def _ast_text(tree: _Ast) -> str:
    """The ST source of a `PT` actual, for the report.

    A literal prints itself; a reference prints its dotted path. Anything else
    is an expression the preset grammar does not admit, and prints nothing --
    the caller records the abstraction rather than a text it could not read.
    """
    if isinstance(tree, _Lit):
        return tree.text
    if isinstance(tree, _Ref):
        return ".".join(name for name, _index in tree.parts)
    return ""


def _ticks_for(nanoseconds: int, scan_time_ms: int) -> int:
    """One preset in scans, rounded **up** (S-5).

    `T#25MS` at a 10 ms step is 3 ticks, not 2. Rounding up makes the modelled
    timer fire **no earlier** than the real one, so an interlock modelled this
    way is never modelled as faster than it is; rounding down would be an
    under-approximation in the one direction that matters. The `origin` carries
    the ST preset beside the tick count, so a reader sees the approximation
    rather than inferring it.

    The floor is one tick. A preset shorter than a scan cannot be resolved by
    the PLC either -- the timer still fires on the following cycle -- and a
    zero-tick counter has no range to declare.
    """
    step = scan_time_ms * 1_000_000
    return max(1, -(-nanoseconds // step))


# --------------------------------------------------------------------------
# The statement tree -- D-8's branch-structure pass
# --------------------------------------------------------------------------


_STMT_TOKEN_RE = re.compile(
    r"\b(IF|ELSIF|ELSE|CASE|OF|FOR|DO|WHILE|REPEAT|UNTIL|THEN|"
    r"END_IF|END_CASE|END_FOR|END_WHILE|END_REPEAT|"
    r"RETURN|EXIT|CONTINUE)\b|;",
    re.IGNORECASE,
)
_THEN_RE = re.compile(r"\bTHEN\b", re.IGNORECASE)
_DO_RE = re.compile(r"\bDO\b", re.IGNORECASE)
_OF_RE = re.compile(r"\bOF\b", re.IGNORECASE)
_END_REPEAT_RE = re.compile(r"\bEND_REPEAT\b", re.IGNORECASE)
_CASE_LABEL_RE = re.compile(
    r"^\s*(?:[A-Za-z_]\w*(?:[.#][A-Za-z_]\w*)?|[+-]?\d+(?:\s*\.\.\s*[+-]?\d+)?)"
    r"(?:\s*,\s*(?:[A-Za-z_]\w*(?:[.#][A-Za-z_]\w*)?|[+-]?\d+(?:\s*\.\.\s*[+-]?\d+)?))*"
    r"\s*:(?!=)"
)


@dataclass(frozen=True)
class _Leaf:
    """One unit: `(line, original text, masked text)`, exactly as the classifier
    enumerates them. `subset.statements` is the pin -- see `_leaves`."""

    line: int
    text: str
    masked: str


@dataclass
class _Simple:
    leaf: _Leaf


@dataclass
class _If:
    #: `(condition leaf or None for ELSE, body)`, in source order.
    branches: list[tuple[_Leaf | None, list["_Node"]]] = field(default_factory=list)


@dataclass
class _CaseOf:
    selector: _Leaf
    #: `(label texts or None for ELSE, body)`.
    arms: list[tuple[tuple[str, ...] | None, list["_Node"]]] = field(
        default_factory=list
    )


@dataclass
class _Loop:
    kind: str
    header: _Leaf
    body: list["_Node"] = field(default_factory=list)


@dataclass
class _Jump:
    word: str
    line: int


_Node = _Simple | _If | _CaseOf | _Loop | _Jump


def _parse_body(text: str, start_line: int) -> list[_Node]:
    """The statement tree of one implementation block.

    Mirrors `subset._statements`'s scan token for token so its leaves are the
    same units the classifier counted -- `(member_path, line)` is how an
    abstraction is matched back to a classifier verdict -- and adds the nesting
    that walk deliberately drops. `_leaves` and its test assert the agreement
    rather than assuming it.
    """
    masked = mask_comments_and_strings(text)
    stack: list[list[_Node]] = [[]]
    open_blocks: list[_Node] = []

    def top() -> list[_Node]:
        return stack[-1]

    def leaf_of(begin: int, end: int) -> tuple[tuple[str, ...] | None, _Leaf | None]:
        """Mirror of `_statements.emit`: returns any CASE label it stripped."""
        fragment = masked[begin:end]
        if not fragment.strip():
            return (None, None)
        labels: tuple[str, ...] | None = None
        label = _CASE_LABEL_RE.match(fragment)
        if label is not None:
            labels = tuple(
                part.strip()
                for part in fragment[: label.end()].strip().rstrip(":").split(",")
                if part.strip()
            )
            begin += label.end()
            fragment = masked[begin:end]
        if not fragment.strip(" \t\r\n;"):
            return (labels, None)
        lead = len(fragment) - len(fragment.lstrip())
        begin += lead
        end = begin + len(masked[begin:end].rstrip())
        if end <= begin:
            return (labels, None)
        line = start_line + masked.count("\n", 0, begin)
        return (
            labels,
            _Leaf(line, _flatten(text[begin:end]), masked[begin:end]),
        )

    def close_to(kinds: tuple[type, ...]) -> None:
        while open_blocks and not isinstance(open_blocks[-1], kinds):
            open_blocks.pop()
            stack.pop()
        if open_blocks:
            open_blocks.pop()
            stack.pop()

    def open_arm(node: _CaseOf, labels: tuple[str, ...] | None) -> None:
        stack.pop()
        body: list[_Node] = []
        node.arms.append((labels, body))
        stack.append(body)

    def open_branch(node: _If, condition: _Leaf | None) -> None:
        stack.pop()
        body: list[_Node] = []
        node.branches.append((condition, body))
        stack.append(body)

    def plain(begin: int, end: int) -> None:
        labels, leaf = leaf_of(begin, end)
        if labels is not None and open_blocks:
            held = open_blocks[-1]
            if isinstance(held, _CaseOf):
                open_arm(held, labels)
        if leaf is not None:
            top().append(_Simple(leaf))

    position = 0
    pending = 0
    while position < len(masked):
        token = _STMT_TOKEN_RE.search(masked, position)
        if token is None:
            plain(pending, len(masked))
            break
        word = token.group(0).upper()
        if word == ";":
            plain(pending, token.end())
            position = pending = token.end()
            continue
        plain(pending, token.start())
        end = token.end()
        if word in ("IF", "ELSIF"):
            closer = _THEN_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            _, leaf = leaf_of(token.start(), end)
            if word == "ELSIF":
                while open_blocks and not isinstance(open_blocks[-1], _If):
                    open_blocks.pop()
                    stack.pop()
                if open_blocks:
                    held = open_blocks[-1]
                    if isinstance(held, _If):
                        open_branch(held, leaf)
            else:
                conditional = _If()
                top().append(conditional)
                first: list[_Node] = []
                conditional.branches.append((leaf, first))
                open_blocks.append(conditional)
                stack.append(first)
        elif word == "CASE":
            closer = _OF_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            _, leaf = leaf_of(token.start(), end)
            selection = _CaseOf(
                selector=leaf or _Leaf(start_line, "CASE OF", "CASE OF"),
            )
            top().append(selection)
            opening: list[_Node] = []
            selection.arms.append((None, opening))
            open_blocks.append(selection)
            stack.append(opening)
        elif word in ("FOR", "WHILE"):
            closer = _DO_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            _, leaf = leaf_of(token.start(), end)
            loop = _Loop(kind=word, header=leaf or _Leaf(start_line, word, word))
            top().append(loop)
            open_blocks.append(loop)
            stack.append(loop.body)
        elif word == "REPEAT":
            repeat = _Loop(kind="REPEAT", header=_Leaf(start_line, "REPEAT", "REPEAT"))
            top().append(repeat)
            open_blocks.append(repeat)
            stack.append(repeat.body)
        elif word == "UNTIL":
            closer = _END_REPEAT_RE.search(masked, token.end())
            end = closer.start() if closer is not None else len(masked)
            _, leaf = leaf_of(token.start(), end)
            while open_blocks and not isinstance(open_blocks[-1], _Loop):
                open_blocks.pop()
                stack.pop()
            if open_blocks and leaf is not None:
                held = open_blocks[-1]
                if isinstance(held, _Loop):
                    held.header = leaf
            end = closer.start() if closer is not None else len(masked)
        elif word == "ELSE":
            while open_blocks and not isinstance(open_blocks[-1], (_If, _CaseOf)):
                open_blocks.pop()
                stack.pop()
            if open_blocks:
                held = open_blocks[-1]
                if isinstance(held, _If):
                    open_branch(held, None)
                elif isinstance(held, _CaseOf):
                    open_arm(held, None)
        elif word == "END_IF":
            close_to((_If,))
        elif word == "END_CASE":
            close_to((_CaseOf,))
        elif word in ("END_FOR", "END_WHILE", "END_REPEAT"):
            close_to((_Loop,))
        elif word in ("RETURN", "EXIT", "CONTINUE"):
            line = start_line + masked.count("\n", 0, token.start())
            top().append(_Jump(word, line))
        position = pending = max(end, token.end())
    return stack[0]


def _flatten(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _leaves(nodes: Sequence[_Node]) -> list[_Leaf]:
    """Every unit the tree carries, in source order.

    This is what must equal `subset.statements` for the same text, and a test
    asserts it over every implementation block in both corpora. The equality is
    the whole safety of D-8: the tree adds nesting and must add nothing else.
    """
    out: list[_Leaf] = []
    for node in nodes:
        if isinstance(node, _Simple):
            out.append(node.leaf)
        elif isinstance(node, _If):
            for condition, body in node.branches:
                if condition is not None:
                    out.append(condition)
                out.extend(_leaves(body))
        elif isinstance(node, _CaseOf):
            out.append(node.selector)
            for _labels, body in node.arms:
                out.extend(_leaves(body))
        elif isinstance(node, _Loop):
            if node.kind == "REPEAT":
                out.extend(_leaves(node.body))
                out.append(node.header)
            else:
                out.append(node.header)
                out.extend(_leaves(node.body))
    return out


def _jumps(nodes: Sequence[_Node]) -> list[_Jump]:
    """Every jump the tree carries, at any depth, in source order.

    The walk `_leaves` owns, kept beside it for the one node kind `_leaves`
    drops: a `_Jump` carries no `_Leaf`, so the flat walk cannot see it
    (P15E-02).
    """
    out: list[_Jump] = []
    for node in nodes:
        if isinstance(node, _Jump):
            out.append(node)
        elif isinstance(node, _If):
            for _condition, body in node.branches:
                out.extend(_jumps(body))
        elif isinstance(node, _CaseOf):
            for _labels, body in node.arms:
                out.extend(_jumps(body))
        elif isinstance(node, _Loop):
            out.extend(_jumps(node.body))
    return out


def _own_jumps(body: Sequence[_Node]) -> set[str]:
    """The jump words that bind to the loop owning `body`.

    `EXIT` and `CONTINUE` belong to their nearest enclosing loop, so ones
    nested under a further loop are that loop's business; `RETURN` escapes
    every level and is this loop's business at any depth.
    """
    words: set[str] = set()
    for node in body:
        if isinstance(node, _Jump):
            words.add(node.word)
        elif isinstance(node, _If):
            for _condition, inner in node.branches:
                words |= _own_jumps(inner)
        elif isinstance(node, _CaseOf):
            for _labels, inner in node.arms:
                words |= _own_jumps(inner)
        elif isinstance(node, _Loop):
            if any(jump.word == "RETURN" for jump in _jumps(node.body)):
                words.add("RETURN")
    return words


@dataclass
class _Term:
    """How control may leave a statement list early, relative to its entry.

    `conds` maps a jump word to the exact condition under which that jump is
    reached, `None` meaning always; a word in `poisoned` may be reached under
    a condition this encoder cannot state, so everything that would execute
    after the construct must be over-approximated rather than guarded. Both
    empty means control cannot leave early. Carried up the walk so a jump
    guards or poisons what executes after it at every enclosing level
    (P15E-01).
    """

    conds: dict[str, _E | None] = field(default_factory=dict)
    poisoned: set[str] = field(default_factory=set)

    def possible(self) -> bool:
        return bool(self.conds) or bool(self.poisoned)


# --------------------------------------------------------------------------
# Slots -- one storage location in the emitted model
# --------------------------------------------------------------------------


@dataclass
class _Slot:
    key: str
    smv: str
    st: str
    st_type: str
    type: _Type
    origin: str
    #: Whether the location survives a scan. A function's local does not.
    persistent: bool
    #: Whether the model never assigns it: the environment drives it.
    free: bool
    init: _E | None
    value: _E
    #: Whether something *outside* this model may write it -- a global another
    #: POU also has, or a member of a structure this model abstracts away. Such
    #: a location is a free input when the scan never writes it and ordinary
    #: state when it does; freezing it at its declared value instead would be
    #: an under-approximation, and it is the one that matters here: it would
    #: pin `GVL_Plant.bEStopActive` to FALSE for the life of the model and
    #: prove the interlock safe by deleting the E-Stop.
    external: bool = False
    assigned: int = 0
    read_symbol: bool = False


@dataclass
class _Instance:
    """One inlined or opaque instance in the flattened tree."""

    prefix_smv: str
    prefix_st: str
    unit: str
    kind: str  # "root" | "fb" | "opaque" | "timer" | "edge" | "gvl" | "function"
    depth: int
    #: `identifier (case-folded) -> slot key or nested instance key`.
    names: dict[str, str] = field(default_factory=dict)
    children: dict[str, str] = field(default_factory=dict)
    #: Declarations not yet given storage. A unit's names are materialised when
    #: something reads or writes one, so a model carries the plant signals the
    #: POU actually touches rather than every global in the project: `GVL_Io`
    #: declares fourteen and `FB_Conveyor` reads one.
    pending: dict[str, _Decl] = field(default_factory=dict)
    top: bool = False
    external: bool = False
    trigger: _E | None = None
    timer_kind: str = ""
    #: `P14-E`. `TIME`-typed names this unit declares, kept because they get no
    #: SMV storage and the ordinary binding path would therefore discard the
    #: very declaration a preset resolves through.
    time_decls: dict[str, _Decl] = field(default_factory=dict)
    #: `folded name -> (nanoseconds, the ST literal it came from)` for the
    #: `TIME` actuals a caller bound into this instance. Eleven of this
    #: corpus's fifteen presets arrive this way.
    time_values: dict[str, tuple[int, str]] = field(default_factory=dict)
    #: Set on a timer instance the bounded clock reached, with the counter
    #: bound it was given and the sentence that says where the bound came from.
    clocked: bool = False
    preset_ticks: int = 0
    preset_note: str = ""
    #: The literal the first resolving call site gave, so a second one that
    #: disagrees can name both in its report.
    preset_seen: str = ""
    #: The `PT` actual as the ST wrote it, kept for the report when it does not
    #: resolve to a duration, and the reason the clock did not reach this timer.
    #: `preset_why` is set only when the reason is not simply that `preset_st`
    #: is unreadable -- two call sites disagreeing is the case it exists for.
    preset_st: str = ""
    preset_why: str = ""
    #: Where the timer was declared, for an unresolved preset's report: the
    #: unit, the instance chain that reached it, and the declaration line.
    owner_unit: str = ""
    owner_path: str = ""
    decl_line: int = 0
    #: `0169` decision 2. One entry per call site the walk met, in scan order:
    #: the guard the call ran under (`None` when unguarded), the per-site input
    #: `DEFINE`, the branch path that reached it -- `(branch serial, arm index)`
    #: pairs, outermost first -- and the call's line.
    calls: list[tuple[_E | None, _E, tuple[tuple[int, int], ...], int]] = field(
        default_factory=list
    )
    #: The `run` argument the instance is declared over (`0169` decision 1):
    #: TRUE on a scan in which some call site executes. `None` is the literal
    #: `TRUE` -- an unguarded call site.
    run: _E | None = None
    #: Set on an instance the second walk leaves OUT of the model (`0169`
    #: decision 2): called twice on one path in one scan. Carries the reason.
    unmodelled: str = ""


def _paths_exclusive(
    left: tuple[tuple[int, int], ...], right: tuple[tuple[int, int], ...]
) -> bool:
    """Whether two branch paths diverge (`0169` decision 2).

    Exclusive iff at some depth both paths are inside the SAME node execution
    -- equal serial -- through DIFFERENT arms. Two calls in sequence at one
    depth, a call inside an arm and another after the `IF`, and one call site
    in two unrolled rounds of a loop all fail this and are a double call.
    """
    for (left_serial, left_arm), (right_serial, right_arm) in zip(left, right):
        if left_serial == right_serial and left_arm != right_arm:
            return True
    return False


# --------------------------------------------------------------------------
# The translator
# --------------------------------------------------------------------------


def translate_pou(
    pou: str,
    blocks: Sequence[tuple[str, str, str, int]],
    *,
    environment: TypeEnvironment,
    units: Iterable[tuple[str, str, str]] = (),
    properties: Sequence[str] = (),
    timer_mode: TimerMode = "abstract",
    scan_time_ms: int = DEFAULT_SCAN_TIME_MS,
) -> SmvModel:
    """Translate one POU into an SMV model, following the calls it makes.

    `pou` and `blocks` are exactly `classify_pou`'s arguments -- the same
    `(member_path, block_kind, text, start_line)` tuples -- so a caller that
    has classified a POU translates it without assembling anything new.
    `units` is the same `(name, declaration, implementation)` iterable
    `build_environment` was fed: the caller already holds every callee's text,
    so the bodies are inlined from there rather than through a second path.

    `properties` are emitted **verbatim**, one per line, as `SPEC` when the
    text uses a CTL path quantifier and `LTLSPEC` otherwise, or under whatever
    keyword the text already carries. Nothing here derives a property; that
    producer is `P14-G`.

    `timer_mode` selects the timer encoding (`P14-E`), and `timer_mode_for`
    is the rule that picks it from the requirement under proof. Under `clock`,
    **every** timer in the model whose preset resolves gets a real bounded
    counter -- not only the ones a property happens to name, so the model does
    not become a function of the question asked of it. A preset that does not
    resolve keeps its abstraction and is reported, so a model may be mixed.
    `scan_time_ms` is the tick the counter counts, and it is an assumption: see
    `DEFAULT_SCAN_TIME_MS`.

    Returns the model text, a symbol map complete over every identifier the
    text declares, and the out-of-subset report.
    """
    return _translate(
        pou,
        blocks,
        environment=environment,
        units=units,
        properties=properties,
        flatten=False,
        timer_mode=timer_mode,
        scan_time_ms=scan_time_ms,
    )


def _translate(
    pou: str,
    blocks: Sequence[tuple[str, str, str, int]],
    *,
    environment: TypeEnvironment,
    units: Iterable[tuple[str, str, str]] = (),
    properties: Sequence[str] = (),
    flatten: bool = False,
    timer_mode: TimerMode = "abstract",
    scan_time_ms: int = DEFAULT_SCAN_TIME_MS,
) -> SmvModel:
    """`translate_pou`, plus the branch-flattening switch E8 needs.

    `flatten=True` drops every guard and executes each branch body in source
    order -- exactly what a translator built on `subset.statements` alone would
    emit, since that walk records no nesting. The switch is private and
    `translate_pou` cannot reach it: its one caller is the evidence capture
    that shows a flattened model reaching a *different verdict* from the real
    one. E3's parse check cannot see a flattening bug, because a wrongly
    flattened model is still valid SMV.
    """
    # A scan period of zero is a division by zero and a negative one is a tick
    # count that runs backwards; neither is a model, and both would otherwise
    # surface as an unreadable SMV range rather than as the caller's mistake.
    # This is the `gt=0` constraint `P14-F` is handed, enforced at the one place
    # that exists today.
    if scan_time_ms <= 0:
        raise ValueError(
            f"scan_time_ms must be a positive whole number of milliseconds, "
            f"not {scan_time_ms!r}"
        )
    # Two passes over the same deterministic walk. The first learns how often
    # each location is written and which ones need SMV state; the second uses
    # that to name a single-assignment `DEFINE` after the ST variable itself
    # rather than `x__1`, so a counterexample reads in the engineer's names
    # instead of in this encoder's bookkeeping. Nothing else differs between
    # them, and the second pass is the one that is returned.
    survey = _Builder(
        pou=pou,
        blocks=blocks,
        environment=environment,
        units=units,
        flatten=flatten,
        timer_mode=timer_mode,
        scan_time_ms=scan_time_ms,
    )
    survey.run(properties)
    # `0169` decision 2. A timer or edge instance called twice on one path in
    # one scan is left OUT of the model, and a read of its `.Q` may have been
    # compiled before the walk met the second call -- so when, and only when,
    # the first walk finds one, the survey is re-run as a fresh builder over
    # the same inputs carrying the set to leave unmodelled. Both walks are
    # pure and neither corpus has a double call, so the corpus pays nothing;
    # rewriting emitted text after the fact is the substring hazard F12
    # removed and is not taken.
    unmodelled = dict(survey.double_called)
    if unmodelled:
        survey = _Builder(
            pou=pou,
            blocks=blocks,
            environment=environment,
            units=units,
            flatten=flatten,
            timer_mode=timer_mode,
            scan_time_ms=scan_time_ms,
            unmodelled=unmodelled,
        )
        survey.run(properties)
    builder = _Builder(
        pou=pou,
        blocks=blocks,
        environment=environment,
        units=units,
        flatten=flatten,
        plan=survey.plan(),
        timer_mode=timer_mode,
        scan_time_ms=scan_time_ms,
        unmodelled=unmodelled,
    )
    return builder.run(properties)


class _Builder:
    """Everything one translation needs, and the model it produces."""

    def __init__(
        self,
        *,
        pou: str,
        blocks: Sequence[tuple[str, str, str, int]],
        environment: TypeEnvironment,
        units: Iterable[tuple[str, str, str]],
        flatten: bool,
        plan: Mapping[str, int] | None = None,
        timer_mode: TimerMode = "abstract",
        scan_time_ms: int = DEFAULT_SCAN_TIME_MS,
        unmodelled: Mapping[str, str] | None = None,
    ) -> None:
        #: `smv name -> how many times the scan writes it`, for locations the
        #: model emits as a `DEFINE`. Empty on the first pass.
        self._plan: Mapping[str, int] = plan or {}
        #: `0169` decision 2: `instance key -> reason` for the timer and edge
        #: instances this walk leaves out of the model, handed in from the
        #: walk that found them. Empty on the first walk.
        self._unmodelled: Mapping[str, str] = dict(unmodelled or {})
        #: The double-called instances THIS walk found, for `_translate` to
        #: hand to the next one. Empty when every instance is modelled.
        self.double_called: dict[str, str] = {}
        #: The branch path of the statement being executed: one
        #: `(serial, arm index)` pair per enclosing `IF`/`CASE` body, outermost
        #: first. The serial is taken per EXECUTION of a node rather than from
        #: the node itself, so two unrolled rounds of a loop, or two inlinings
        #: of one callee, never share a pair (`0169` decision 2).
        self._path: list[tuple[int, int]] = []
        self._branch_serial = 0
        self.pou = pou
        self.blocks = list(blocks)
        self.env = environment
        self.flatten = flatten
        self.timer_mode: TimerMode = timer_mode
        self.scan_time_ms = scan_time_ms
        self.text_of: dict[str, tuple[str, str]] = {}
        for name, declaration, implementation in units:
            self.text_of[name.casefold()] = (declaration, implementation)

        self.slots: dict[str, _Slot] = {}
        self.slot_order: list[str] = []
        self.instances: dict[str, _Instance] = {}
        self.instance_order: list[str] = []
        self.defines: list[tuple[str, str]] = []
        self.symbols: list[SymbolMapping] = []
        self.abstractions: list[Abstraction] = []
        self.used_names: set[str] = set()
        self.notes: list[str] = []
        #: Every enum member the model text mentions. SMV knows a symbolic
        #: constant only from a declaration, and an enum-typed location that
        #: the scan overwrites unconditionally is a `DEFINE` -- so a model can
        #: name `Closed` with no variable whose type carries it, and NuSMV
        #: answers *"Closed" undefined* and refuses the whole file. Found by
        #: running the branch-flattened `FB_Valve` of E8 through the engine;
        #: none of the 44 emitted models happened to hit it, which is exactly
        #: why it is fixed rather than left to a project that would.
        self.enum_literals: set[str] = set()
        self._nd_count = 0
        self._classified: dict[str, dict[tuple[str, int, str], ConstructVerdict]] = {}
        self._opaque_slots: dict[str, str] = {}
        self._active_units: set[str] = set()

    # -- names ----------------------------------------------------------

    def _fresh(self, candidate: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9_]", "_", candidate) or "v"
        if cleaned[0].isdigit():
            cleaned = "v" + cleaned
        if cleaned in _RESERVED:
            cleaned = cleaned + "_v"
        name = cleaned
        suffix = 2
        while name in self.used_names:
            name = f"{cleaned}_{suffix}"
            suffix += 1
        self.used_names.add(name)
        return name

    def _record(self, smv: str, st: str, st_type: str, origin: str) -> None:
        self.symbols.append(SymbolMapping(smv, st, st_type, origin))

    def _nondet(self, hint: str, type_: _Type, st: str, why: str) -> _E:
        """A fresh unconstrained input: the over-approximation of last resort.

        Sound -- every real behaviour is still in the model -- and never
        silent: it takes a name, a symbol-map row saying what it replaced, and
        a note in the model text.
        """
        self._nd_count += 1
        name = self._fresh(f"{hint}_nd{self._nd_count}")
        self.slots[name] = _Slot(
            key=name,
            smv=name,
            st=st,
            st_type="",
            type=type_,
            origin=f"{_ORIGIN_OVER_APPROXIMATED}{why}",
            persistent=False,
            free=True,
            init=None,
            value=_E(name, type_, frozenset({name})),
        )
        self.slot_order.append(name)
        self._record(name, st, "", f"{_ORIGIN_OVER_APPROXIMATED}{why}")
        return _E(name, type_, frozenset({name}))

    # -- types ----------------------------------------------------------

    def type_of(self, type_text: str) -> _Type:
        text = type_text.strip().rstrip(";").strip()
        if not text:
            return _OPAQUE
        array = _ARRAY_RE.match(text)
        if array is not None:
            element = self.type_of(array.group(3))
            if element.kind not in ("bool", "word", "enum"):
                return _OPAQUE
            return _Type(
                kind="array",
                low=int(array.group(1)),
                high=int(array.group(2)),
                elem=element,
            )
        head = _type_head(text).upper()
        if head == "BOOL":
            return _BOOL
        if head in _INT_WORDS:
            width, signed = _INT_WORDS[head]
            return _Type(kind="word", width=width, signed=signed)
        if head in _TIMER_FBS or head in _EDGE_FBS:
            return _OPAQUE
        view = self.env.unit(_type_head(text))
        if view is None:
            return _OPAQUE
        if view.kind == "enum":
            return _Type(kind="enum", enum=view.name, literals=view.literals)
        if view.kind == "struct":
            return _Type(kind="struct", unit=view.name)
        if view.kind in ("function_block", "program"):
            return _Type(kind="fb", unit=view.name)
        if view.kind == "alias" and view.return_type:
            return self.type_of(view.return_type)
        return _OPAQUE

    # -- the run --------------------------------------------------------

    def run(self, properties: Sequence[str]) -> SmvModel:
        root_decls, root_impls = self._root_blocks()
        self._report_abstractions(self.pou, self.blocks, "", root=True)
        view = self.env.unit(self.pou)
        root = _Instance(
            prefix_smv="",
            prefix_st=self.pou,
            unit=self.pou,
            # A FUNCTION's locals do not survive the call, so they are not
            # state; `kind` is what `_flatten_decl` reads to decide that, and
            # `_root_blocks`/`_abstracted` key on `depth == 0` instead.
            kind="function" if view is not None and view.kind == "function" else "root",
            depth=0,
        )
        self.instances[""] = root
        self.instance_order.append("")
        self._flatten_unit(root, root_decls, top=True)

        for _member, text, start_line in root_impls:
            self._execute(_parse_body(text, start_line), root, None)

        # Ordered explicitly rather than left to argument evaluation: the pass
        # below rewrites `self.symbols` and appends to `self.abstractions`, and
        # both are read into the frozen result.
        self._bind_call_sites()
        self._finish_timers()
        text = self._render(properties)
        return SmvModel(
            pou=self.pou,
            text=text,
            symbols=tuple(self.symbols),
            abstractions=tuple(self.abstractions),
        )

    def _root_blocks(self) -> tuple[list[_Decl], list[tuple[str, str, int]]]:
        """The POU's own declarations and the implementation the scan runs.

        Only the block whose `member_path` is the POU itself is executed. A
        method, action or property accessor is a separate block that the scan
        does not reach unless something calls it, so translating its body as
        though it ran every cycle would put behaviour in the model that the PLC
        never executes. Its out-of-subset constructs are still reported --
        `_report_abstractions` reads every block -- so nothing is skipped
        silently; what is absent is a *claim that it runs*.
        """
        types = declared_types(self.pou, self.blocks, environment=self.env)
        table = types.get(self.pou.casefold(), {})
        declarations: list[_Decl] = []
        seen: set[str] = set()
        for member_path, kind, text, start in self.blocks:
            if kind != "declaration" or member_path.casefold() != self.pou.casefold():
                continue
            for decl in _declarations(text):
                if decl.name.casefold() in seen:
                    continue
                seen.add(decl.name.casefold())
                # The caller's coordinate system, not the block's: `line` is
                # how an abstraction is matched back to a classifier verdict.
                declarations.append(replace(decl, line=decl.line + start - 1))
        for name, type_text in table.items():
            if name.casefold() not in seen:
                seen.add(name.casefold())
                declarations.append(_Decl("VAR", name, type_text, "", 0))

        implementations: list[tuple[str, str, int]] = []
        for member_path, kind, text, start in self.blocks:
            if kind == "implementation" and member_path.casefold() == self.pou.casefold():
                implementations.append((member_path, text, start))
        if not implementations:
            held = self.text_of.get(self.pou.casefold())
            if held is not None and held[1].strip():
                implementations.append((self.pou, held[1], 1))
        return declarations, implementations

    # -- the abstraction report ----------------------------------------

    def _report_abstractions(
        self,
        unit: str,
        blocks: Sequence[tuple[str, str, str, int]],
        instance_path: str,
        *,
        root: bool = False,
    ) -> None:
        """Every out-of-subset construct of one unit, from the classifier."""
        key = f"{unit.casefold()}|{instance_path}"
        if key in self._classified:
            return
        self._classified[key] = {}
        classification = classify_pou(unit, blocks, environment=self.env)
        for verdict in classification.out_of_subset:
            self.abstractions.append(
                Abstraction(
                    member_path=verdict.member_path,
                    line=verdict.line,
                    text=verdict.text,
                    reason=verdict.reason,
                    instance_path="" if root else instance_path,
                )
            )
            self._classified[key][
                (verdict.member_path, verdict.line, verdict.kind)
            ] = verdict

    def _out_reason(
        self,
        unit: str,
        instance_path: str,
        member_path: str,
        line: int,
        kind: str,
    ) -> SubsetReason | None:
        key = f"{unit.casefold()}|{'' if not instance_path else instance_path}"
        held = self._classified.get(key)
        if held is None:
            return None
        verdict = held.get((member_path, line, kind))
        if verdict is None:
            return None
        return verdict.reason

    # -- flattening the instance tree ----------------------------------

    def _flatten_unit(
        self, instance: _Instance, declarations: Sequence[_Decl], *, top: bool
    ) -> None:
        """Record one unit's declarations; storage follows on first reference."""
        instance.top = top
        for decl in declarations:
            folded = decl.name.casefold()
            if folded not in instance.pending:
                instance.pending[folded] = decl

    def _lookup(
        self, instance: _Instance, name: str
    ) -> tuple[_Slot | None, _Instance | None]:
        """One identifier of one unit, materialising its storage if needed."""
        folded = name.casefold()
        if folded in instance.names:
            return (self.slots[instance.names[folded]], None)
        if folded in instance.children:
            return (None, self.instances[instance.children[folded]])
        decl = instance.pending.pop(folded, None)
        if decl is None:
            return (None, None)
        self._flatten_decl(instance, decl, top=instance.top)
        if folded in instance.names:
            return (self.slots[instance.names[folded]], None)
        if folded in instance.children:
            return (None, self.instances[instance.children[folded]])
        return (None, None)

    def _flatten_decl(self, instance: _Instance, decl: _Decl, *, top: bool) -> None:
        folded = decl.name.casefold()
        if folded in instance.names or folded in instance.children:
            return
        head = _type_head(decl.type_text).upper()
        smv = self._name_for(instance, decl.name)
        st = self._st_for(instance, decl.name)

        if head in _TIMER_FBS or head in _EDGE_FBS:
            child = _Instance(
                prefix_smv=smv,
                prefix_st=st,
                unit=head,
                kind="timer" if head in _TIMER_FBS else "edge",
                depth=instance.depth + 1,
                timer_kind=head,
                # `P14-E`: where an unresolved preset gets reported, in the
                # same coordinates `_report_abstractions` uses -- the declaring
                # unit, and the instance chain that reached it, which is empty
                # for the POU under translation.
                owner_unit=instance.unit,
                owner_path="" if instance.depth == 0 else instance.prefix_st,
                decl_line=decl.line,
            )
            self._add_instance(instance, decl.name, smv, child)
            self.used_names.add(smv)
            why = self._unmodelled.get(smv, "")
            if why:
                # `0169` decision 2: called twice on one path in one scan. The
                # instance is not declared, binds no trigger and owes no
                # fairness line; every read of its `.Q` is a recorded nondet
                # (`_compile_reference`), so nothing downstream is deleted
                # and a property naming it reaches the engine unresolved.
                child.unmodelled = why
                self.notes.append(f"{st} : {head} -- not modelled, {why}")
                return
            self._record(
                smv,
                st,
                head,
                "timer abstraction: the preset is not represented"
                if head in _TIMER_FBS
                else "edge detector, encoded exactly",
            )
            self._record(
                f"{smv}.Q",
                f"{st}.Q",
                "BOOL",
                f"{head} output",
            )
            return

        reason = self._declaration_reason(instance, decl)
        type_ = self.type_of(decl.type_text)
        if type_.kind == "fb":
            self._flatten_fb(instance, decl, smv, st, type_, reason)
            return
        if type_.kind == "struct":
            self._flatten_struct(instance, decl, smv, st, type_, reason)
            return
        if type_.kind == "opaque":
            # `REAL`, `STRING(16)`, `TIME`, `DT`: no SMV type holds one, so the
            # name resolves to nothing and every expression that mentions it is
            # over-approximated. The classifier has already reported the
            # declaration as out of subset where it is one; `TIME` is inside the
            # subset as a timer preset, and under `P14-E`'s bounded clock the
            # preset is read from the declaration itself -- so the declaration
            # is kept here rather than dropped with the storage it never gets.
            if head in _TIME_TYPES:
                instance.time_decls[folded] = decl
            self.used_names.discard(smv)
            return

        section = decl.section.upper()
        free = top and section in ("VAR_INPUT", "VAR_IN_OUT")
        persistent = instance.kind != "function"
        if type_.kind == "enum":
            self.enum_literals.update(type_.literals)
        init = self._init_for(decl, type_)
        self._new_slot(
            instance,
            decl.name,
            smv,
            st,
            decl.type_text,
            type_,
            free=free,
            persistent=persistent,
            init=init,
            origin=self._origin_for(instance, decl, top),
            external=instance.kind == "gvl" or instance.external,
        )

    def _origin_for(self, instance: _Instance, decl: _Decl, top: bool) -> str:
        section = decl.section.upper()
        if instance.kind == "gvl":
            return f"{instance.unit} global"
        if top and section == "VAR_INPUT":
            return "VAR_INPUT of the POU under translation: a free input"
        if top and section == "VAR_OUTPUT":
            return "VAR_OUTPUT of the POU under translation"
        if instance.depth:
            return f"{section} of {instance.unit}, inlined at {instance.prefix_st}"
        return section

    def _flatten_fb(
        self,
        instance: _Instance,
        decl: _Decl,
        smv: str,
        st: str,
        type_: _Type,
        reason: SubsetReason | None,
    ) -> None:
        """An FB instance: inline it, or make its read members free inputs."""
        held = self.text_of.get(type_.unit.casefold())
        cyclic = type_.unit.casefold() in self._active_units
        too_deep = instance.depth + 1 > MAX_INLINE_DEPTH
        if reason is not None or held is None or cyclic or too_deep:
            why = (
                f"out of subset ({reason})"
                if reason is not None
                else "call tree closes a cycle"
                if cyclic
                else f"call tree deeper than MAX_INLINE_DEPTH={MAX_INLINE_DEPTH}"
                if too_deep
                else "no text for the callee in the environment"
            )
            child = _Instance(
                prefix_smv=smv,
                prefix_st=st,
                unit=type_.unit,
                kind="opaque",
                depth=instance.depth + 1,
            )
            child.trigger = None
            self._add_instance(instance, decl.name, smv, child)
            self.notes.append(f"{st} : {type_.unit} -- not inlined, {why}")
            if reason is None:
                self._record(smv, st, decl.type_text, f"not inlined: {why}")
            return

        child = _Instance(
            prefix_smv=smv,
            prefix_st=st,
            unit=type_.unit,
            kind="fb",
            depth=instance.depth + 1,
        )
        self._add_instance(instance, decl.name, smv, child)
        self._active_units.add(type_.unit.casefold())
        self._report_abstractions(
            type_.unit,
            [
                (type_.unit, "declaration", held[0], 1),
                (type_.unit, "implementation", held[1], 1),
            ],
            st,
        )
        self._flatten_unit(child, _declarations(held[0]), top=False)
        self._active_units.discard(type_.unit.casefold())

    def _flatten_struct(
        self,
        instance: _Instance,
        decl: _Decl,
        smv: str,
        st: str,
        type_: _Type,
        reason: SubsetReason | None,
    ) -> None:
        """A struct: one SMV variable per member the subset can hold.

        `SURVEY.md` section 3.3 -- *"Struct member access is IN; a whole-struct
        use is OUT ... flattening one BOOL member out of a struct is
        mechanical"* -- is this method. The whole-struct declaration may well be
        outside the subset, and is reported as such; its `BOOL` and enum members
        are still flattened, because `stStatus.bRunning := FALSE;` is a
        construct the classifier puts *inside* it.
        """
        view = self.env.unit(type_.unit)
        child = _Instance(
            prefix_smv=smv,
            prefix_st=st,
            unit=type_.unit,
            kind="struct",
            depth=instance.depth + 1,
            # A whole-struct use outside the subset does not stop its BOOL and
            # enum members being flattened -- section 3.3 says flattening one
            # member out of a struct is mechanical -- but it does mean nothing
            # in this model computes them, so a member the scan never writes is
            # a free input rather than a frozen zero.
            external=reason is not None or instance.external,
        )
        self._add_instance(instance, decl.name, smv, child)
        if view is None:
            return
        self._flatten_unit(
            child,
            [
                _Decl(decl.section, member, member_type, "", decl.line)
                for member, member_type in view.members
            ],
            top=False,
        )

    def _declaration_reason(
        self, instance: _Instance, decl: _Decl
    ) -> SubsetReason | None:
        """The classifier's out-of-subset reason for this declaration, if any."""
        root = instance.depth == 0
        unit = self.pou if root else instance.unit
        return self._out_reason(
            unit, "" if root else instance.prefix_st, unit, decl.line, "declaration"
        )

    def _init_for(self, decl: _Decl, type_: _Type) -> _E | None:
        if decl.init_text:
            value = self._literal(decl.init_text.strip(), type_)
            if value is not None:
                return value
        return _default_for(type_)

    def _literal(self, text: str, type_: _Type) -> _E | None:
        stripped = text.strip().rstrip(";").strip()
        if not stripped:
            return None
        try:
            tree = _parse_expression(mask_comments_and_strings(stripped))
        except _ParseError:
            return None
        value = self._compile(tree, self.instances[""], None)
        if value is None:
            return None
        return self._coerce(value, type_)

    def _name_for(self, instance: _Instance, name: str) -> str:
        base = f"{instance.prefix_smv}_{name}" if instance.prefix_smv else name
        return self._fresh(base)

    def _st_for(self, instance: _Instance, name: str) -> str:
        return f"{instance.prefix_st}.{name}" if instance.prefix_st else name

    def _add_instance(
        self, parent: _Instance, name: str, key: str, child: _Instance
    ) -> None:
        parent.children[name.casefold()] = key
        self.instances[key] = child
        self.instance_order.append(key)

    def _new_slot(
        self,
        instance: _Instance,
        name: str,
        smv: str,
        st: str,
        st_type: str,
        type_: _Type,
        *,
        free: bool,
        persistent: bool,
        init: _E | None,
        origin: str,
        external: bool = False,
    ) -> _Slot:
        opening = _E(smv, type_, frozenset({smv}))
        if not persistent and not free:
            opening = init or _default_for(type_) or opening
        slot = _Slot(
            key=smv,
            smv=smv,
            st=st,
            st_type=st_type,
            type=type_,
            origin=origin,
            persistent=persistent,
            free=free,
            init=init,
            value=opening,
            external=external,
        )
        self.slots[smv] = slot
        self.slot_order.append(smv)
        instance.names[name.casefold()] = smv
        self._record(smv, st, st_type, origin)
        return slot

    # -- the global namespace -------------------------------------------

    def _global_instance(self, name: str) -> _Instance | None:
        """A GVL, flattened on first reference."""
        view = self.env.unit(name)
        if view is None or view.kind != "gvl":
            return None
        key = f"gvl::{view.name.casefold()}"
        held = self.instances.get(key)
        if held is not None:
            return held
        instance = _Instance(
            prefix_smv=self._fresh(view.name),
            prefix_st=view.name,
            unit=view.name,
            kind="gvl",
            depth=1,
        )
        self.instances[key] = instance
        self.instance_order.append(key)
        text = self.text_of.get(view.name.casefold())
        declarations = (
            _declarations(text[0])
            if text is not None
            else [_Decl("VAR_GLOBAL", ident, type_text, "", 0) for ident, type_text in view.members]
        )
        self._flatten_unit(instance, declarations, top=False)
        return instance

    # -- resolution ------------------------------------------------------

    def _resolve(
        self, reference: _Ref, scope: _Instance
    ) -> tuple[_Slot | None, _Instance | None, _E | None]:
        """Walk a dotted path to a slot, an instance, or nothing.

        Returns `(slot, instance, index)`. `slot` is set when the path lands on
        storage. `instance` is set when it lands on an instance -- a timer, an
        inlined block -- and *also* when the walk stops part-way inside an
        opaque one, which is what tells `_opaque_member` that
        `fbVfd.stStatus.bFault` names something a block that is not in the
        model owns. `index` carries a constant subscript on the last part.
        """
        parts = list(reference.parts)
        head, head_index = parts[0]
        slot, current = self._lookup(scope, head)
        if slot is None and current is None:
            root = self.instances[""]
            if scope is not root:
                slot, current = self._lookup(root, head)
            if slot is None and current is None:
                current = self._global_instance(head)
                if current is None:
                    return (None, None, None)
        index = head_index
        for name, next_index in parts[1:]:
            if slot is not None or current is None:
                return (None, None, None)
            found, nested = self._lookup(current, name)
            if found is None and nested is None:
                return (None, current, None)
            slot, current = found, nested
            index = next_index
        if index is None:
            return (slot, current, None)
        return (slot, current, self._compile(index, scope, None))

    # -- `P14-E`: resolving a timer preset -------------------------------

    def _time_decl(self, instance: _Instance, name: str) -> _Decl | None:
        """The `TIME`-typed declaration of `name` in `instance`, if there is one.

        Two places, because a declaration is materialised on first reference:
        `time_decls` holds the ones already walked past, `pending` the ones
        nothing has touched yet. Reading `pending` here does **not** pop it --
        resolving a preset must not decide whether a location gets storage.
        """
        folded = name.casefold()
        held = instance.time_decls.get(folded)
        if held is not None:
            return held
        waiting = instance.pending.get(folded)
        if waiting is not None and _type_head(waiting.type_text).upper() in _TIME_TYPES:
            return waiting
        return None

    def _resolve_duration(
        self, tree: _Ast, scope: _Instance, depth: int = 0
    ) -> tuple[int, str] | None:
        """`(nanoseconds, the ST literal it came from)` for a `PT` actual.

        `F3`'s three forms and nothing else. A `T#` literal at the timer's own
        call site is 2 of this corpus's 15 instances; a `VAR_GLOBAL CONSTANT` is
        1; an **inlined callee parameter** is 11, and it is the only form that
        reaches `cylinder-clamp-debounce-units` -- the single defect the bounded
        clock exists to catch. A resolver that handled only the literal would
        clock 2 of 15 and miss the defect entirely.

        The walk rides on the inliner `P14-D` already built and adds no second
        one: an actual bound into a callee is recorded on that callee's
        instance, so reading a preset inside the callee's body is a lookup, not
        a second traversal. `depth` bounds a constant defined in terms of
        another constant.
        """
        if depth > MAX_INLINE_DEPTH:
            return None
        if isinstance(tree, _Lit):
            nanoseconds = _parse_duration_ns(tree.text)
            return None if nanoseconds is None else (nanoseconds, tree.text)
        if not isinstance(tree, _Ref):
            return None
        found = self._time_owner(tree, scope)
        if found is None:
            return None
        owner, name = found
        bound = owner.time_values.get(name.casefold())
        if bound is not None:
            return bound
        decl = self._time_decl(owner, name)
        if decl is None:
            return None
        initial = decl.init_text.strip().rstrip(";").strip()
        if not initial:
            return None
        nanoseconds = _parse_duration_ns(initial)
        return None if nanoseconds is None else (nanoseconds, initial)

    def _time_owner(
        self, reference: _Ref, scope: _Instance
    ) -> tuple[_Instance, str] | None:
        """The instance a dotted `TIME` name belongs to, and the name itself.

        `_resolve`'s head walk, restricted to the shapes a preset can have: a
        bare local or POU-level name, or a path through instances ending in a
        `TIME` declaration -- `GVL_Cip.T_CIP_CAUSTIC_WASH`. A subscript is not
        one, and neither is a path whose last part has no `TIME` declaration.
        """
        parts = list(reference.parts)
        if any(index is not None for _name, index in parts):
            return None
        names = [name for name, _index in parts]
        root = self.instances[""]
        if len(names) == 1:
            for owner in (scope, root):
                if self._time_decl(owner, names[0]) is not None:
                    return (owner, names[0])
            return None
        _slot, current = self._lookup(scope, names[0])
        if current is None and scope is not root:
            _slot, current = self._lookup(root, names[0])
        if current is None:
            current = self._global_instance(names[0])
        if current is None:
            return None
        for name in names[1:-1]:
            _found, nested = self._lookup(current, name)
            if nested is None:
                return None
            current = nested
        if self._time_decl(current, names[-1]) is None:
            return None
        return (current, names[-1])

    def _bind_call_sites(self) -> None:
        """Declare each timer and edge over ALL of its call sites (`0169` decision 2).

        Runs once, after the walk and before `_finish_timers`. One site: the
        instance is driven by that site's input, over `run` = the site's
        guard. Several sites whose branch paths pairwise diverge: the
        disjunction of every site's guarded input, emitted as
        `<instance>_trig_all` (`_clk_all` for an edge) and recorded as the
        instance's `.IN` (`.CLK`) row AHEAD of the per-site rows, so
        `smv_name_for` answers it; `run` is the disjunction of the sites'
        guards. Two sites on one path in one scan: the instance is marked for
        the next walk to leave out of the model, because the order of the two
        calls is not modelled. Guard TEXTS are never compared -- proving
        exclusivity from expressions is the model checker's job -- so `IF a
        THEN x() END_IF; IF !a THEN x() END_IF` is deliberately a double call.
        """
        for key in self.instance_order:
            instance = self.instances[key]
            if instance.kind not in ("timer", "edge") or instance.unmodelled:
                continue
            calls = instance.calls
            if not calls:
                # Declared and read, never called: the real block's output
                # register never moves, which `run = FALSE` says exactly.
                instance.run = _bool_lit(False)
                continue
            for first in range(len(calls)):
                for second in range(first + 1, len(calls)):
                    if _paths_exclusive(calls[first][2], calls[second][2]):
                        continue
                    self.double_called[key] = (
                        "called twice on one path in one scan (lines "
                        f"{calls[first][3]} and {calls[second][3]}), so the "
                        "order of the two calls is not modelled"
                    )
                    break
                if key in self.double_called:
                    break
            if key in self.double_called:
                continue
            kind = "timer" if instance.kind == "timer" else "edge detector"
            if len(calls) > 1:
                port = "IN" if instance.kind == "timer" else "CLK"
                suffix = "_trig_all" if instance.kind == "timer" else "_clk_all"
                name = self._fresh(f"{instance.prefix_smv}{suffix}")
                sites = [site for _guard, site, _path, _line in calls]
                self.defines.append(
                    (name, "(" + " | ".join(site.text for site in sites) + ")")
                )
                deps: frozenset[str] = frozenset()
                for site in sites:
                    deps = deps | site.deps
                row = SymbolMapping(
                    name,
                    f"{instance.prefix_st}.{port}",
                    "BOOL",
                    f"{kind} input, the disjunction of {len(calls)} mutually "
                    "exclusive call sites (0169)",
                )
                position = next(
                    index
                    for index, held in enumerate(self.symbols)
                    if held.smv_name == sites[0].text
                )
                self.symbols.insert(position, row)
                for number, (_guard, site, _path, line) in enumerate(calls, 1):
                    self._retype_symbol(
                        site.text,
                        f"{kind} input at call site {number} of {len(calls)} "
                        f"(line {line}); the instance reads {name}",
                    )
                instance.trigger = _E(name, _BOOL, deps)
            guards = [guard for guard, _site, _path, _line in calls]
            if any(guard is None or guard.text == "TRUE" for guard in guards):
                instance.run = None
                continue
            run_deps: frozenset[str] = frozenset()
            texts: list[str] = []
            for guard in guards:
                assert guard is not None
                texts.append(guard.text)
                run_deps = run_deps | guard.deps
            run_text = texts[0] if len(texts) == 1 else "(" + " | ".join(texts) + ")"
            run_name = self._fresh(f"{instance.prefix_smv}_run")
            self.defines.append((run_name, run_text))
            self._record(
                run_name,
                f"{instance.prefix_st}.CALLED",
                "BOOL",
                f"{kind} call guard: TRUE on a scan in which the instance is "
                "called (0169), "
                + (
                    f"the disjunction of {len(guards)} call sites"
                    if len(guards) > 1
                    else "the guard of its one call site"
                ),
            )
            instance.run = _E(run_name, _BOOL, run_deps)

    def _finish_timers(self) -> None:
        """Record what the clock reached, and report what it did not.

        Runs once, after the walk and before the render. A clocked timer's
        symbol row is rewritten to name its preset, its tick count and the scan
        step it was taken at -- E6's rule, which is `P14-D`'s own rule for an
        abstraction: a model that approximates and does not say so is the shape
        section 9.2 forbids. A timer the clock could not reach keeps `TON_abs`
        **and** its fairness constraint, and gains a row in the abstraction
        report so the gap is stated rather than left for a reader to notice.
        """
        if self.timer_mode != "clock":
            return
        for key in self.instance_order:
            instance = self.instances[key]
            if instance.kind != "timer" or instance.unmodelled:
                continue
            if instance.clocked:
                self._retype_symbol(
                    instance.prefix_smv, f"bounded clock: {instance.preset_note}"
                )
                continue
            why = instance.preset_why or (
                f"PT := {instance.preset_st} does not resolve to a duration"
                if instance.preset_st
                else "the timer is declared but never called"
            )
            self._retype_symbol(
                instance.prefix_smv,
                f"timer abstraction: the preset is not represented -- {why}",
            )
            self.abstractions.append(
                Abstraction(
                    member_path=instance.owner_unit,
                    line=instance.decl_line,
                    text=f"{instance.prefix_st} : {instance.timer_kind} -- {why}",
                    reason="timer-abs",
                    instance_path=instance.owner_path,
                    smv_name=instance.prefix_smv,
                )
            )

    def _retype_symbol(self, smv_name: str, origin: str) -> None:
        for index, row in enumerate(self.symbols):
            if row.smv_name == smv_name:
                self.symbols[index] = replace(row, origin=origin)
                return

    # -- expression compilation -----------------------------------------

    def _compile(self, tree: _Ast, scope: _Instance, guard: _E | None) -> _E | None:
        if isinstance(tree, _Lit):
            return self._compile_literal(tree)
        if isinstance(tree, _Ref):
            return self._compile_reference(tree, scope)
        if isinstance(tree, _Un):
            return self._compile_unary(tree, scope, guard)
        if isinstance(tree, _Bin):
            return self._compile_binary(tree, scope, guard)
        if isinstance(tree, _Call):
            return self._compile_call(tree, scope, guard)
        return None

    def _compile_literal(self, tree: _Lit) -> _E | None:
        text = tree.text
        if tree.kind == "bool":
            return _bool_lit(text == "TRUE")
        if tree.kind == "based":
            base, digits = text.split("#", 1)
            try:
                return _E("", _OPAQUE, const=int(digits.replace("_", ""), int(base)))
            except ValueError:
                return None
        if tree.kind == "number":
            cleaned = text.replace("_", "")
            if "." in cleaned or "e" in cleaned.lower():
                return None
            return _E("", _OPAQUE, const=int(cleaned))
        if tree.kind == "typed":
            prefix, rest = text.split("#", 1)
            upper = prefix.upper()
            if upper in ("T", "TIME", "LT", "LTIME", "D", "DATE", "DT", "TOD"):
                return None
            if upper == "BOOL":
                return _bool_lit(rest.upper() in ("TRUE", "1"))
            if upper in _INT_WORDS:
                width, signed = _INT_WORDS[upper]
                try:
                    return _word_lit(int(rest), _Type("word", width=width, signed=signed))
                except ValueError:
                    return None
            if "#" in rest:
                return None
            if not rest.isdigit():
                # `E_State#Run`, the `#` spelling of a qualified enum literal
                # (`0169` decision 6), through the same seam as the dotted one.
                return self._qualified_enum_literal(prefix, rest)
            try:
                return _E("", _OPAQUE, const=int(rest, int(prefix)))
            except ValueError:
                return None
        return None

    def _compile_reference(self, tree: _Ref, scope: _Instance) -> _E | None:
        slot, instance, index = self._resolve(tree, scope)
        if slot is None:
            if instance is not None and instance.kind in ("timer", "edge"):
                # `tonTripDelay.Q`. The helper module's output, read in the
                # same state the scan computed it in.
                if tree.parts[-1][0].upper() == "Q":
                    if instance.unmodelled:
                        # `0169` decision 2. A fresh input PER READ, not per
                        # instance: two reads straddling the two calls may
                        # legitimately differ, and one shared input would
                        # delete that run.
                        return self._nondet(
                            instance.prefix_smv,
                            _BOOL,
                            f"{instance.prefix_st}.Q",
                            instance.unmodelled,
                        )
                    return _E(f"{instance.prefix_smv}.Q", _BOOL)
                return None
            if (
                instance is None
                and len(tree.parts) == 2
                and tree.parts[0][1] is None
                and tree.parts[1][1] is None
            ):
                # `E_State.Run` (`0169` decision 6): a two-part reference
                # whose head names an enum unit and whose tail is one of its
                # literals is that literal -- as an initialiser, a comparand
                # or an assigned value. Reached after the lookup, so a
                # declared name still wins over a type name.
                literal = self._qualified_enum_literal(
                    tree.parts[0][0], tree.parts[1][0]
                )
                if literal is not None:
                    return literal
            if len(tree.parts) == 1 and tree.parts[0][1] is None:
                # A bare enum member -- `Critical`, `Starting` -- is only
                # recognisable by searching the enums, and a declared name must
                # win over one, so this is reached after the lookup and not
                # before it.
                literal = self._enum_literal(tree.parts[0][0])
                if literal is not None:
                    return literal
            return self._opaque_member(tree, scope)
        if slot.type.kind == "array":
            if index is None:
                return slot.value
            if index.const is None or slot.type.elem is None:
                return None
            if not slot.type.low <= index.const <= slot.type.high:
                return None
            self._mark_read(slot)
            return _E(
                f"{slot.value.text}[{index.const}]",
                slot.type.elem,
                slot.value.deps,
            )
        if index is not None:
            return None
        self._mark_read(slot)
        return slot.value

    def _mark_read(self, slot: _Slot) -> None:
        if slot.smv in slot.value.deps:
            slot.read_symbol = True

    def _enum_literal(self, name: str) -> _E | None:
        folded = name.casefold()
        for candidate in self.env.units:
            view = self.env.unit(candidate)
            if view is None or view.kind != "enum":
                continue
            for literal in view.literals:
                if literal.casefold() == folded:
                    self.enum_literals.add(literal)
                    return _E(
                        literal,
                        _Type(kind="enum", enum=view.name, literals=view.literals),
                    )
        return None

    def _qualified_enum_literal(self, head: str, tail: str) -> _E | None:
        """`Type.Literal` / `Type#Literal`, the one seam for both (`0169`
        decision 6). `None` when `head` is not an enum unit OR `tail` is not
        one of its literals -- `E_State.Bogus` is refused here, so a label
        carrying it takes its whole arm to a recorded nondet (`P15E-03`), a
        comparand or assigned value carrying it is out of subset (the
        classifier's `unresolved`), and an initialiser carrying it falls to
        the type's default through `_init_for`, exactly as today -- silently,
        which is measured, not endorsed, and is a candidate, not this row's."""
        view = self.env.unit(head)
        if view is None or view.kind != "enum":
            return None
        folded = tail.casefold()
        for literal in view.literals:
            if literal.casefold() == folded:
                self.enum_literals.add(literal)
                return _E(
                    literal,
                    _Type(kind="enum", enum=view.name, literals=view.literals),
                )
        return None

    def _opaque_member(self, tree: _Ref, scope: _Instance) -> _E | None:
        """A read of something an opaque instance owns: a free input.

        `fbVfd.stStatus.bFault` in the spike. The instance's body is not in the
        model, so nothing computes the member; an unconstrained input is the
        sound stand-in and the symbol map says which ST path it replaced.

        One free input per ST path, however many times the path is read: two
        inputs for one symbol would let the model disagree with itself about a
        single plant signal within one scan.
        """
        _slot, instance, _index = self._resolve(tree, scope)
        if instance is None or instance.kind != "opaque":
            return None
        st = self._st_path(tree, scope)
        held = self._opaque_slots.get(st)
        if held is not None:
            return self.slots[held].value
        prefix = instance.prefix_st + "."
        if not st.startswith(prefix):
            return None
        remaining = st[len(prefix) :].split(".")
        type_ = self._walk_members(instance.unit, remaining)
        if type_.kind not in ("bool", "word", "enum"):
            return None
        smv = self._fresh(f"{instance.prefix_smv}_{'_'.join(remaining)}")
        slot = self._new_slot(
            instance,
            f"__opaque_{st.casefold()}",
            smv,
            st,
            "",
            type_,
            free=True,
            persistent=False,
            init=None,
            origin=f"ABSTRACTED to a free input: {instance.unit} is not inlined",
        )
        self._opaque_slots[st] = smv
        return slot.value

    def _walk_members(self, unit: str, names: Sequence[str]) -> _Type:
        """Follow a member path through declared types, one hop at a time."""
        current = unit
        result = _OPAQUE
        for name in names:
            view = self.env.unit(current)
            if view is None:
                return _OPAQUE
            declared = ""
            for member, member_type in view.members:
                if member.casefold() == name.casefold():
                    declared = member_type
                    break
            if not declared:
                return _OPAQUE
            result = self.type_of(declared)
            current = _type_head(declared)
        return result

    def _st_path(self, tree: _Ref, scope: _Instance) -> str:
        head = tree.parts[0][0]
        tail = ".".join(part for part, _ in tree.parts[1:])
        folded = head.casefold()
        base = ""
        if folded in scope.children:
            base = self.instances[scope.children[folded]].prefix_st
        elif folded in scope.names:
            base = self.slots[scope.names[folded]].st
        else:
            root = self.instances[""]
            if folded in root.children:
                base = self.instances[root.children[folded]].prefix_st
            elif folded in root.names:
                base = self.slots[root.names[folded]].st
            else:
                base = head
        return f"{base}.{tail}" if tail else base

    def _compile_unary(self, tree: _Un, scope: _Instance, guard: _E | None) -> _E | None:
        operand = self._compile(tree.operand, scope, guard)
        if operand is None:
            return None
        if tree.op == "+":
            return operand
        if tree.op == "-":
            if operand.const is not None and operand.type.kind == "opaque":
                return _E("", _OPAQUE, const=-operand.const)
            if operand.type.kind != "word":
                return None
            return _E(f"(-{operand.text})", operand.type, operand.deps)
        if tree.op == "NOT":
            if operand.type.kind == "bool":
                return _E(f"!({operand.text})", _BOOL, operand.deps)
            if operand.type.kind == "word":
                return _E(f"(!{operand.text})", operand.type, operand.deps)
        return None

    _COMPARISONS = {"=": "=", "<>": "!=", "<": "<", ">": ">", "<=": "<=", ">=": ">="}
    _ARITH = {"+": "+", "-": "-", "*": "*", "/": "/", "MOD": "mod"}
    _LOGIC = {"AND": "&", "&": "&", "OR": "|", "XOR": "xor"}

    def _compile_binary(
        self, tree: _Bin, scope: _Instance, guard: _E | None
    ) -> _E | None:
        left = self._compile(tree.left, scope, guard)
        right = self._compile(tree.right, scope, guard)
        if left is None or right is None:
            return None
        operator = tree.op
        if (
            left.const is not None
            and right.const is not None
            and left.type.kind == "opaque"
            and right.type.kind == "opaque"
            and operator in ("+", "-", "*")
        ):
            value = (
                left.const + right.const
                if operator == "+"
                else left.const - right.const
                if operator == "-"
                else left.const * right.const
            )
            return _E("", _OPAQUE, const=value)
        pair = self._unify(left, right)
        if pair is None:
            return None
        left, right = pair
        deps = left.deps | right.deps
        folded = self._fold(operator, left, right)
        if folded is not None:
            return folded
        if operator in self._LOGIC:
            if left.type.kind not in ("bool", "word"):
                return None
            return _E(
                f"({left.text} {self._LOGIC[operator]} {right.text})", left.type, deps
            )
        if operator in self._COMPARISONS:
            return _E(
                f"({left.text} {self._COMPARISONS[operator]} {right.text})", _BOOL, deps
            )
        if operator in self._ARITH:
            if left.type.kind != "word" or operator == "/":
                return None
            return _E(
                f"({left.text} {self._ARITH[operator]} {right.text})", left.type, deps
            )
        return None

    _FOLD_COMPARISON = {
        "=": lambda a, b: a == b,
        "<>": lambda a, b: a != b,
        "<": lambda a, b: a < b,
        ">": lambda a, b: a > b,
        "<=": lambda a, b: a <= b,
        ">=": lambda a, b: a >= b,
    }

    def _fold(self, operator: str, left: _E, right: _E) -> _E | None:
        """Evaluate an operation both of whose operands are literals.

        This is not a tidiness pass. `FB_ModbusClient` calls
        `F_Crc16(aData := aTxBuffer, nLen := 8)`, so the loop bound is a
        constant and every one of the sixty-four unrolled guards is
        `0 <= 7`. Emitting them leaves the engine to discover that for
        itself, sixty-four times, inside a sixteen-bit word expression.
        """
        if left.const is None or right.const is None:
            return None
        if left.type.kind != "word" or right.type.kind != "word":
            return None
        comparison = self._FOLD_COMPARISON.get(operator)
        if comparison is not None:
            return _bool_lit(bool(comparison(left.const, right.const)))
        if operator in ("+", "-", "*"):
            value = (
                left.const + right.const
                if operator == "+"
                else left.const - right.const
                if operator == "-"
                else left.const * right.const
            )
            return _word_lit(value, left.type)
        return None

    def _unify(self, left: _E, right: _E) -> tuple[_E, _E] | None:
        """Give an untyped integer literal the other side's type, and widen.

        A literal that does not round-trip at the target width is refused --
        wrapping it would put a number in the model that no ST text says, and
        TwinCAT promotes the comparison instead of wrapping it (P15E-04).
        """
        if left.type.kind == "opaque" and left.const is not None:
            if right.type.kind == "word":
                if not _fits(left.const, right.type):
                    return None
                left = _word_lit(left.const, right.type)
            elif right.type.kind == "bool":
                left = _bool_lit(bool(left.const))
            else:
                return None
        if right.type.kind == "opaque" and right.const is not None:
            if left.type.kind == "word":
                if not _fits(right.const, left.type):
                    return None
                right = _word_lit(right.const, left.type)
            elif left.type.kind == "bool":
                right = _bool_lit(bool(right.const))
            else:
                return None
        if left.type.kind == "word" and right.type.kind == "word":
            if left.type.signed != right.type.signed:
                return None
            if left.type.width < right.type.width:
                left = self._extend(left, right.type)
            elif right.type.width < left.type.width:
                right = self._extend(right, left.type)
            return (left, right)
        if left.type.kind == right.type.kind and left.type.kind in ("bool", "enum"):
            return (left, right)
        return None

    def _extend(self, value: _E, target: _Type) -> _E:
        return _E(
            f"extend({value.text}, {target.width - value.type.width})",
            target,
            value.deps,
            value.const,
        )

    def _coerce(self, value: _E, target: _Type) -> _E | None:
        if value.type.kind == "opaque" and value.const is not None:
            if target.kind == "word":
                if not _fits(value.const, target):
                    # Refused, never wrapped: the caller over-approximates
                    # with a recorded row (P15E-04).
                    return None
                return _word_lit(value.const, target)
            if target.kind == "bool":
                return _bool_lit(bool(value.const))
            return None
        if value.type.kind == "word" and target.kind == "word":
            if value.type.signed != target.signed:
                return None
            if value.type.width == target.width:
                return value
            if value.type.width < target.width:
                return self._extend(value, target)
            return _E(f"resize({value.text}, {target.width})", target, value.deps)
        if value.type.kind == target.kind:
            return value
        return None

    def _compile_call(self, tree: _Call, scope: _Instance, guard: _E | None) -> _E | None:
        head = tree.target.parts[0][0]
        upper = head.upper()
        if len(tree.target.parts) == 1 and upper in _BITWISE_CALLS:
            return self._compile_bitwise(upper, tree, scope, guard)
        view = self.env.unit(head)
        if (
            len(tree.target.parts) == 1
            and view is not None
            and view.kind == "function"
            and view.return_type
        ):
            return self._inline_function(view.name, tree, scope, guard)
        return None

    def _compile_bitwise(
        self, name: str, tree: _Call, scope: _Instance, guard: _E | None
    ) -> _E | None:
        values = [self._compile(argument, scope, guard) for _label, argument in tree.args]
        if any(value is None for value in values):
            return None
        operands = [value for value in values if value is not None]
        if name == "NOT" and len(operands) == 1:
            return self._compile_unary(_Un("NOT", tree.args[0][1]), scope, guard)
        if name in ("SHR", "SHL") and len(operands) == 2:
            target, amount = operands
            if target.type.kind != "word" or amount.const is None:
                return None
            symbol = ">>" if name == "SHR" else "<<"
            return _E(
                f"({target.text} {symbol} {amount.const})", target.type, target.deps
            )
        if name in ("AND", "OR", "XOR") and len(operands) >= 2:
            result = operands[0]
            for operand in operands[1:]:
                pair = self._unify(result, operand)
                if pair is None:
                    return None
                first, second = pair
                if first.type.kind not in ("bool", "word"):
                    return None
                result = _E(
                    f"({first.text} {self._LOGIC[name]} {second.text})",
                    first.type,
                    first.deps | second.deps,
                )
            return result
        return None

    # -- statement execution --------------------------------------------

    def _execute(
        self, nodes: Sequence[_Node], scope: _Instance, guard: _E | None
    ) -> _Term:
        """Execute one statement list; say how control may leave it early.

        `live` narrows as constructs that may jump go by: each later statement
        runs only on the paths where no earlier jump was reached, which is
        what makes `IF cond THEN RETURN; END_IF stmt` guard `stmt` with
        `!cond` (P15E-01). A construct whose jump condition cannot be stated
        poisons the remainder instead -- over-approximation, never a deleted
        run.
        """
        term = _Term()
        live: _E | None = None
        for index, node in enumerate(nodes):
            here = self._conjoin(guard, live)
            if isinstance(node, _Simple):
                self._execute_simple(node.leaf, scope, here)
                continue
            if isinstance(node, _Jump):
                self._execute_jump(node, nodes[index + 1 :], scope, here)
                self._merge_term(term, _Term({node.word: live}))
                return term
            if isinstance(node, _If):
                inner = self._execute_if(node, scope, here)
            elif isinstance(node, _CaseOf):
                inner = self._execute_case(node, scope, here)
            else:
                inner = self._execute_loop(node, scope, here)
            if not inner.possible():
                continue
            self._merge_term(term, self._shift_term(inner, live))
            if inner.poisoned:
                self._over_approximate_body(
                    nodes[index + 1 :],
                    scope,
                    here,
                    f"{' and '.join(sorted(inner.poisoned))} inside the "
                    "preceding statement may skip this assignment",
                )
                return term
            conds = list(inner.conds.values())
            skip = conds[0]
            for cond in conds[1:]:
                skip = self._disjoin(skip, cond)
            live = (
                _bool_lit(False)
                if skip is None
                else self._conjoin(live, self._negate(skip))
            )
        return term

    def _execute_if(self, node: _If, scope: _Instance, guard: _E | None) -> _Term:
        taken: list[_E] = []
        term = _Term()
        serial = self._next_branch_serial()
        for index, (condition, body) in enumerate(node.branches):
            if self.flatten:
                self._execute_arm(body, scope, guard, serial, index)
                continue
            if condition is None:
                branch = self._negate_all(taken)
            else:
                value = self._condition(condition, scope, guard, "IF")
                branch = self._conjoin(self._negate_all(taken), value)
                taken.append(value)
            inner = self._execute_arm(
                body, scope, self._conjoin(guard, branch), serial, index
            )
            if inner.possible():
                self._merge_term(term, self._shift_term(inner, branch))
        return term

    def _execute_case(self, node: _CaseOf, scope: _Instance, guard: _E | None) -> _Term:
        selector = self._case_selector(node.selector, scope, guard)
        taken: list[_E] = []
        term = _Term()
        serial = self._next_branch_serial()
        for index, (labels, body) in enumerate(node.arms):
            if self.flatten:
                self._execute_arm(body, scope, guard, serial, index)
                continue
            if labels is None:
                if not body:
                    continue
                branch = self._negate_all(taken)
            else:
                value = self._case_match(selector, labels, node.selector, scope)
                branch = self._conjoin(self._negate_all(taken), value)
                taken.append(value)
            inner = self._execute_arm(
                body, scope, self._conjoin(guard, branch), serial, index
            )
            if inner.possible():
                self._merge_term(term, self._shift_term(inner, branch))
        return term

    def _next_branch_serial(self) -> int:
        self._branch_serial += 1
        return self._branch_serial

    def _execute_arm(
        self,
        body: Sequence[_Node],
        scope: _Instance,
        guard: _E | None,
        serial: int,
        index: int,
    ) -> _Term:
        """One `IF`/`ELSIF`/`ELSE` body or `CASE` arm, on the branch path.

        `0169` decision 2: a call site records the path it was reached by, and
        two sites are mutually exclusive iff their paths diverge -- the same
        serial with different arm indices at some depth. Loop bodies push
        nothing; an inlined callee's arms extend the caller's path.
        """
        self._path.append((serial, index))
        try:
            return self._execute(body, scope, guard)
        finally:
            self._path.pop()

    def _case_selector(
        self, leaf: _Leaf, scope: _Instance, guard: _E | None
    ) -> _E | None:
        body = re.sub(r"^\s*CASE\b", "", leaf.masked, flags=re.IGNORECASE)
        body = re.sub(r"\bOF\s*$", "", body.strip(), flags=re.IGNORECASE).strip()
        if self._abstracted(leaf, scope) is not None:
            return None
        try:
            tree = _parse_expression(body)
        except _ParseError:
            return None
        return self._compile(tree, scope, guard)

    def _case_match(
        self,
        selector: _E | None,
        labels: Sequence[str],
        leaf: _Leaf,
        scope: _Instance,
    ) -> _E:
        if selector is None:
            return self._nondet(
                "case", _BOOL, leaf.text, "the CASE selector is not encodable"
            )
        parts: list[str] = []
        deps = selector.deps
        for label in labels:
            span = re.match(r"^([+-]?\d+)\s*\.\.\s*([+-]?\d+)$", label)
            if span is not None:
                low = self._coerce(_E("", _OPAQUE, const=int(span.group(1))), selector.type)
                high = self._coerce(
                    _E("", _OPAQUE, const=int(span.group(2))), selector.type
                )
                if low is None or high is None:
                    return self._nondet(
                        "case",
                        _BOOL,
                        leaf.text,
                        f"the CASE label {label!r} is not encodable, so the "
                        "whole arm's match is not known",
                    )
                parts.append(
                    f"({selector.text} >= {low.text} & {selector.text} <= {high.text})"
                )
                continue
            value = self._label_value(label, selector.type)
            if value is None:
                # One dropped label would run this arm for a strict subset of
                # its real selector values and hand the rest to later arms --
                # the module's rule for the unencodable is a recorded nondet,
                # and it covers the whole arm (P15E-03).
                return self._nondet(
                    "case",
                    _BOOL,
                    leaf.text,
                    f"the CASE label {label!r} is not encodable, so the whole "
                    "arm's match is not known",
                )
            deps = deps | value.deps
            parts.append(f"({selector.text} = {value.text})")
        if not parts:
            return self._nondet(
                "case", _BOOL, leaf.text, "no CASE label was encodable"
            )
        return _E("(" + " | ".join(parts) + ")", _BOOL, deps)

    def _label_value(self, label: str, target: _Type) -> _E | None:
        digits = label[1:] if label[:1] in ("+", "-") else label
        if digits.isdigit():
            return self._coerce(_E("", _OPAQUE, const=int(label)), target)
        qualified = re.match(r"^([A-Za-z_]\w*)\s*[.#]\s*([A-Za-z_]\w*)$", label)
        if qualified is not None:
            # `E_State.Init:` (`0169` decision 6). Before it neither grammar
            # admitted the qualified label, so the arm's first statement was
            # fused to it and died in `_ParseError` with no row (P16M8-04).
            literal = self._qualified_enum_literal(
                qualified.group(1), qualified.group(2)
            )
        else:
            literal = self._enum_literal(label)
        if literal is None:
            return None
        return self._coerce(literal, target)

    def _execute_loop(self, node: _Loop, scope: _Instance, guard: _E | None) -> _Term:
        if node.kind == "FOR":
            return self._execute_for(node, scope, guard)
        return self._execute_bounded(node, scope, guard)

    def _loop_term(self, body: Sequence[_Node]) -> _Term:
        """A loop absorbs its own `EXIT` and `CONTINUE`; `RETURN` escapes it.

        Which iteration returned is not encoded, so the escape condition
        cannot be stated: the caller must over-approximate what follows the
        loop rather than guard it.
        """
        if any(jump.word == "RETURN" for jump in _jumps(body)):
            return _Term(poisoned={"RETURN"})
        return _Term()

    _FOR_RE = re.compile(
        r"^\s*FOR\s+(?P<var>[A-Za-z_]\w*)\s*:=\s*(?P<from>.+?)\s+TO\s+(?P<to>.+?)"
        r"(?:\s+BY\s+(?P<by>.+?))?\s+DO\s*$",
        re.IGNORECASE | re.DOTALL,
    )

    def _execute_for(self, node: _Loop, scope: _Instance, guard: _E | None) -> _Term:
        escape, slot = self._unroll_for(node, scope, guard)
        if slot is not None:
            # `0169` decision 5. IEC 61131-3 leaves the control variable's
            # value after the loop to the implementation, and the last
            # unrolled value -- `4` after an early EXIT, the unroll bound
            # after a non-literal bound -- is a number no ST text says
            # (P16M8-03). So the counter is over-approximated after EVERY
            # loop, whether it completed, exited early or ran past
            # MAX_LOOP_UNROLL; inside the loop each unrolled round still sees
            # its literal value.
            self._assign_slot(
                slot,
                self._nondet(
                    slot.smv,
                    slot.type,
                    slot.st,
                    "the FOR counter's value after the loop is not modelled",
                ),
                guard,
            )
        return escape

    def _unroll_for(
        self, node: _Loop, scope: _Instance, guard: _E | None
    ) -> tuple[_Term, _Slot | None]:
        """Unroll one `FOR`; return how control leaves it and the counter slot."""
        escape = self._loop_term(node.body)
        match = self._FOR_RE.match(node.header.masked)
        if match is None:
            self._over_approximate_body(node.body, scope, guard, "FOR header not parsed")
            return (escape, None)
        slot, _instance, _index = self._resolve(_Ref(((match.group("var"), None),)), scope)
        start = self._expression_of(match.group("from"), scope, guard)
        limit = self._expression_of(match.group("to"), scope, guard)
        step_text = match.group("by")
        step = self._expression_of(step_text, scope, guard) if step_text else None
        step_value = 1 if step is None else step.const
        if (
            slot is None
            or start is None
            or limit is None
            or start.const is None
            or step_value in (None, 0)
        ):
            self._over_approximate_body(
                node.body, scope, guard, "loop bounds are not literal"
            )
            return (escape, slot)
        assert step_value is not None
        exact = limit.const is not None
        if exact:
            assert limit.const is not None
            span = limit.const - start.const
            count = span // step_value + 1 if span * step_value >= 0 else 0
        else:
            count = _MAX_LOOP_UNROLL + 1
        rounds = min(count, _MAX_LOOP_UNROLL)
        jumps = self._body_jumps(node.body)
        for round_index in range(rounds):
            value = start.const + round_index * step_value
            counter = self._coerce(_E("", _OPAQUE, const=value), slot.type)
            if counter is None:
                self._over_approximate_body(
                    node.body, scope, guard, "the loop counter has no SMV type"
                )
                return (escape, slot)
            slot.value = counter
            slot.assigned += 1
            branch = guard
            if not exact:
                bound = self._compare_bound(counter, limit, step_value)
                if bound is None:
                    self._over_approximate_body(
                        node.body, scope, guard, "the loop bound is not comparable"
                    )
                    return (escape, slot)
                branch = self._conjoin(guard, bound)
            self._execute(node.body, scope, branch)
        if jumps:
            self._over_approximate_body(
                node.body,
                scope,
                guard,
                f"the loop body carries {jumps}, so how many iterations ran is "
                "not known",
            )
        if count > rounds:
            remainder = None
            if not exact:
                counter = self._coerce(
                    _E("", _OPAQUE, const=start.const + rounds * step_value), slot.type
                )
                if counter is not None:
                    remainder = self._compare_bound(counter, limit, step_value)
            self._over_approximate_body(
                node.body,
                scope,
                self._conjoin(guard, remainder),
                f"the loop may run past MAX_LOOP_UNROLL={_MAX_LOOP_UNROLL}",
            )
        return (escape, slot)

    def _body_jumps(self, body: Sequence[_Node]) -> str:
        """`EXIT`/`CONTINUE`/`RETURN` anywhere in a loop body, named.

        Only the words that bind to this loop: a nested loop keeps its own
        `EXIT` and `CONTINUE` and hands `RETURN` upward (P15E-02).
        """
        return " and ".join(sorted(_own_jumps(body)))

    def _compare_bound(self, counter: _E, limit: _E, step: int) -> _E | None:
        pair = self._unify(counter, limit)
        if pair is None:
            return None
        left, right = pair
        symbol = "<=" if step > 0 else ">="
        return _E(f"({left.text} {symbol} {right.text})", _BOOL, left.deps | right.deps)

    def _execute_bounded(
        self, node: _Loop, scope: _Instance, guard: _E | None
    ) -> _Term:
        """`WHILE` and `REPEAT`: unroll to the bound, then over-approximate.

        Neither is in this corpus -- `SURVEY.md` section 3.1 says so and no row
        of `survey.tsv` turns on one -- so this path is pinned by a synthetic
        test rather than by the 44.
        """
        condition = None
        if node.kind == "WHILE":
            body = re.sub(r"^\s*WHILE\b", "", node.header.masked, flags=re.IGNORECASE)
            body = re.sub(r"\bDO\s*$", "", body.strip(), flags=re.IGNORECASE).strip()
            condition = self._expression_of(body, scope, guard)
        for _round in range(_MAX_LOOP_UNROLL):
            self._execute(node.body, scope, self._conjoin(guard, condition))
        self._over_approximate_body(
            node.body,
            scope,
            guard,
            f"{node.kind} may run past MAX_LOOP_UNROLL={_MAX_LOOP_UNROLL}",
        )
        return self._loop_term(node.body)

    def _execute_jump(
        self,
        node: _Jump,
        rest: Sequence[_Node],
        scope: _Instance,
        guard: _E | None,
    ) -> None:
        """`RETURN` / `EXIT` / `CONTINUE`: what follows may or may not run.

        The statements after the jump in its own list are not executed; every
        location they would have written becomes nondeterministic instead,
        which covers both the run in which the jump is taken and the run in
        which it is not. The enclosing levels hear about the jump through the
        `_Term` the walk returns: what follows the enclosing construct runs
        guarded by the negation of the jump's reach condition, or is
        over-approximated where that condition cannot be stated (P15E-01).
        Sound, recorded in the symbol map and in the model text, and not
        exercised by either corpus -- `SURVEY.md` section 3.1 says these three
        are not in it, and no row of `survey.tsv` turns on one.
        """
        self.notes.append(
            f"{node.word} at line {node.line} of {scope.unit}: what would run "
            "after it is guarded by the negation of the condition that "
            "reaches the jump, or over-approximated where this encoder "
            "cannot state that condition"
        )
        self._over_approximate_body(
            rest, scope, guard, f"{node.word} may skip this assignment"
        )

    def _over_approximate_body(
        self,
        body: Sequence[_Node],
        scope: _Instance,
        guard: _E | None,
        why: str,
    ) -> None:
        """Every variable the body assigns becomes nondeterministic."""
        for slot in self._targets_of(body, scope):
            replacement = self._nondet(slot.smv, slot.type, slot.st, why)
            self._assign_slot(slot, replacement, guard)

    def _targets_of(self, body: Sequence[_Node], scope: _Instance) -> list[_Slot]:
        found: list[_Slot] = []
        seen: set[str] = set()
        for leaf in _leaves(body):
            split = _split_assignment(leaf.masked)
            if split is None:
                continue
            try:
                target = _parse_expression(split[0])
            except _ParseError:
                continue
            if not isinstance(target, _Ref):
                continue
            slot, _instance, _index = self._resolve(target, scope)
            if slot is not None and slot.key not in seen:
                seen.add(slot.key)
                found.append(slot)
        return found

    def _execute_simple(self, leaf: _Leaf, scope: _Instance, guard: _E | None) -> None:
        reason = self._abstracted(leaf, scope)
        split = _split_assignment(leaf.masked)
        if split is not None:
            self._execute_assignment(leaf, split, scope, guard, reason)
            return
        self._execute_invocation(leaf, scope, guard, reason)

    def _abstracted(self, leaf: _Leaf, scope: _Instance) -> SubsetReason | None:
        root = scope.depth == 0
        unit = self.pou if root else scope.unit
        instance = "" if root else scope.prefix_st
        return self._out_reason(unit, instance, unit, leaf.line, "statement")

    def _execute_assignment(
        self,
        leaf: _Leaf,
        split: tuple[str, str],
        scope: _Instance,
        guard: _E | None,
        reason: SubsetReason | None,
    ) -> None:
        target_text, value_text = split
        try:
            target = _parse_expression(target_text)
        except _ParseError:
            return
        if not isinstance(target, _Ref):
            return
        slot, _instance, index = self._resolve(target, scope)
        if slot is None:
            slot = self._function_result(target, scope)
        if slot is None:
            return
        if reason is not None:
            self._note_abstraction(leaf, scope, reason, slot.smv)
            self._assign_slot(
                slot,
                self._nondet(
                    slot.smv, slot.type, slot.st, f"out of subset ({reason})"
                ),
                guard,
            )
            return
        value = self._expression_of(value_text, scope, guard)
        if value is not None and slot.type.kind == "array" and index is not None:
            value = None
        coerced = None if value is None else self._coerce(value, slot.type)
        if coerced is None:
            coerced = self._nondet(
                slot.smv,
                slot.type,
                slot.st,
                "the assigned expression has no SMV encoding",
            )
        self._assign_slot(slot, coerced, guard)

    def _function_result(self, target: _Ref, scope: _Instance) -> _Slot | None:
        """`F_Crc16 := wCrc;` -- a function assigning to its own name."""
        if len(target.parts) != 1:
            return None
        name = target.parts[0][0]
        if name.casefold() != scope.unit.casefold():
            return None
        folded = f"__result_{name.casefold()}"
        held = scope.names.get(folded)
        if held is not None:
            return self.slots[held]
        view = self.env.unit(scope.unit)
        type_ = self.type_of(view.return_type) if view is not None else _OPAQUE
        if type_.kind == "opaque":
            return None
        smv = self._fresh(
            f"{scope.prefix_smv}_{name}" if scope.prefix_smv else name
        )
        slot = self._new_slot(
            scope,
            folded,
            smv,
            scope.prefix_st if scope.prefix_st.endswith(name) else f"{scope.prefix_st}",
            view.return_type if view is not None else "",
            type_,
            free=False,
            persistent=False,
            init=_default_for(type_),
            origin=f"{scope.unit} return value",
        )
        return slot

    def _note_abstraction(
        self, leaf: _Leaf, scope: _Instance, reason: SubsetReason, smv: str
    ) -> None:
        member = self.pou if scope.depth == 0 else scope.unit
        for index, held in enumerate(self.abstractions):
            if (
                held.member_path == member
                and held.line == leaf.line
                and held.text == leaf.text
                and not held.smv_name
            ):
                self.abstractions[index] = replace(held, smv_name=smv)
                return

    def _assign_slot(self, slot: _Slot, value: _E, guard: _E | None) -> None:
        if guard is not None and guard.text == "FALSE":
            # A branch the constants have already decided against.
            return
        if guard is not None and guard.text == "TRUE":
            guard = None
        if guard is not None:
            merged = _E(
                f"({guard.text} ? {value.text} : {slot.value.text})",
                slot.type,
                guard.deps | value.deps | slot.value.deps,
            )
        else:
            merged = value
        slot.assigned += 1
        name = self._define_name(slot)
        self.defines.append((name, merged.text))
        if name != slot.smv:
            # An intermediate value of one location within one scan. It is a
            # name the engine prints in a counterexample, so it is a name the
            # map has to answer for; `E7`'s completeness is over every
            # identifier the text declares, not over the interesting ones.
            self._record(
                name,
                slot.st,
                slot.st_type,
                f"{slot.st}{_ORIGIN_INTERMEDIATE}{slot.assigned} of the scan",
            )
        # `merged.const` survives an unguarded assignment, and that matters:
        # `F_Crc16(aData := aTxBuffer, nLen := 8)` binds a literal trip count,
        # and losing it turns eight exact unrollings into eight guarded ones
        # plus an over-approximated remainder that is not there in the source.
        slot.value = _E(
            name, slot.type, merged.deps, merged.const if guard is None else None
        )

    def plan(self) -> dict[str, int]:
        """How often each `DEFINE` location is written, for the second pass."""
        return {
            slot.smv: slot.assigned
            for slot in self.slots.values()
            if slot.assigned and not self._is_var(slot)
        }

    def _define_name(self, slot: _Slot) -> str:
        if self._plan.get(slot.smv) == 1:
            return slot.smv
        return self._fresh(f"{slot.smv}__{slot.assigned}")

    def _expression_of(
        self, text: str, scope: _Instance, guard: _E | None
    ) -> _E | None:
        stripped = text.strip().rstrip(";").strip()
        if not stripped:
            return None
        try:
            tree = _parse_expression(stripped)
        except _ParseError:
            return None
        return self._compile(tree, scope, guard)

    # -- invocations -----------------------------------------------------

    _CALL_RE = re.compile(r"^\s*([A-Za-z_][\w.]*)\s*\((?P<args>.*)\)\s*;?\s*$", re.DOTALL)

    def _execute_invocation(
        self,
        leaf: _Leaf,
        scope: _Instance,
        guard: _E | None,
        reason: SubsetReason | None,
    ) -> None:
        match = self._CALL_RE.match(leaf.masked)
        if match is None:
            return
        try:
            tree = _parse_expression(match.group(0).strip().rstrip(";").strip())
        except _ParseError:
            return
        if not isinstance(tree, _Call):
            return
        slot, instance, _index = self._resolve(tree.target, scope)
        del slot
        if instance is None:
            if reason is not None:
                self._note_abstraction(leaf, scope, reason, "")
            return
        tail = tree.target.parts[-1][0]
        owner = instance.prefix_st.rsplit(".", 1)[-1]
        if tail.casefold() != owner.casefold():
            # `fbSequencer.ForceIdle()`. The walk stopped at the instance
            # because the last part names something INSIDE it -- a method, an
            # action -- and re-running the instance's own cyclic body here would
            # put behaviour in the model that the call does not perform. What
            # the member does to the instance's state is not known, so the
            # instance's state is over-approximated. Neither corpus calls a
            # member, so this is pinned synthetically.
            self._over_approximate_instance(instance, guard, tail)
            return
        if instance.kind == "timer":
            self._bind_timer(instance, tree, scope, guard, leaf.line)
            return
        if instance.kind == "edge":
            self._bind_edge(instance, tree, scope, guard, leaf.line)
            return
        if instance.kind == "opaque":
            if reason is not None:
                self._note_abstraction(leaf, scope, reason, "")
            self._bind_opaque(instance, tree, scope, guard)
            return
        if instance.kind == "fb":
            self._call_block(instance, tree, scope, guard)

    def _over_approximate_instance(
        self, instance: _Instance, guard: _E | None, member: str
    ) -> None:
        """A call to a member this encoder does not inline: forget its state."""
        self.notes.append(
            f"{instance.prefix_st}.{member}(): a member call, not inlined -- "
            f"{instance.prefix_st}'s own state is over-approximated"
        )
        # Storage is materialised on first reference, so an instance nothing has
        # read yet has no slots to forget. Materialise them first: the point is
        # that its state is now unknown, and a location that does not exist
        # cannot say so.
        for name in list(instance.pending):
            self._lookup(instance, name)
        for key in list(self.slot_order):
            slot = self.slots[key]
            if not slot.smv.startswith(instance.prefix_smv + "_"):
                continue
            if slot.free:
                continue
            self._assign_slot(
                slot,
                self._nondet(
                    slot.smv,
                    slot.type,
                    slot.st,
                    f"{member}() is a member call this encoder does not inline",
                ),
                guard,
            )

    def _named_arguments(
        self, tree: _Call, scope: _Instance, guard: _E | None
    ) -> list[tuple[str, _E | None]]:
        out: list[tuple[str, _E | None]] = []
        for label, argument in tree.args:
            out.append((label, self._compile(argument, scope, guard)))
        return out

    def _bind_timer(
        self,
        instance: _Instance,
        tree: _Call,
        scope: _Instance,
        guard: _E | None,
        line: int,
    ) -> None:
        if instance.unmodelled:
            return
        trigger: _E | None = None
        for index, (label, argument) in enumerate(tree.args):
            if label.upper() == "IN" or (not label and index == 0):
                trigger = self._compile(argument, scope, guard)
            elif label.upper() == "PT" or (not label and index == 1):
                # `P14-E`. Until this block the preset was read by nothing at
                # all: the loop above matched `IN` and every other actual fell
                # through, which is why one token changed in `FB_Cylinder`
                # produced a byte-identical model across four orders of
                # magnitude. It is resolved here even under `abstract`, and
                # `_clock_timer` is what decides whether it is used.
                self._clock_timer(
                    instance,
                    _ast_text(argument),
                    self._resolve_duration(argument, scope),
                )
        if trigger is None or trigger.type.kind != "bool":
            trigger = self._nondet(
                instance.prefix_smv,
                _BOOL,
                f"{instance.prefix_st}.IN",
                "the timer input is not encodable",
            )
        if guard is not None:
            trigger = _E(
                f"({guard.text} & {trigger.text})", _BOOL, guard.deps | trigger.deps
            )
        if instance.prefix_smv in trigger.deps:
            trigger = self._nondet(
                instance.prefix_smv,
                _BOOL,
                f"{instance.prefix_st}.IN",
                "the timer input reads the timer's own output",
            )
        name = self._fresh(f"{instance.prefix_smv}_trig")
        self.defines.append((name, trigger.text))
        self._record(
            name,
            f"{instance.prefix_st}.IN",
            "BOOL",
            "timer input, as the scan computed it",
        )
        # `0169` decision 2: every call site is kept, and `_bind_call_sites`
        # decides after the walk whether the instance is driven by this one
        # site, by the disjunction of mutually exclusive sites, or not at all.
        site = _E(name, _BOOL, trigger.deps)
        instance.calls.append((guard, site, tuple(self._path), line))
        instance.trigger = site

    def _clock_timer(
        self,
        instance: _Instance,
        expression: str,
        preset: tuple[int, str] | None,
    ) -> None:
        """Give one timer its counter bound, or leave it abstracted."""
        instance.preset_st = expression
        if self.timer_mode != "clock" or preset is None:
            return
        nanoseconds, literal = preset
        ticks = _ticks_for(nanoseconds, self.scan_time_ms)
        if instance.clocked and instance.preset_ticks != ticks:
            # The same instance called twice in one scan with two DIFFERENT
            # presets. There is no honest single tick count for it, so it goes
            # back to the abstraction and is reported, exactly as an unresolved
            # preset is -- taking the last call's value would put a number in
            # the model that only one of the two call sites says. `PRG_Cip`
            # calls `tonCipPhase` in both arms of an `IF` with the SAME preset,
            # which is why this fires on neither corpus and is pinned
            # synthetically.
            instance.clocked = False
            instance.preset_ticks = 0
            instance.preset_note = ""
            instance.preset_why = (
                f"two call sites give it different presets, {instance.preset_seen} "
                f"and {literal}, so there is no single tick count for it"
            )
            return
        step = self.scan_time_ms * 1_000_000
        # The expression and the literal are the same text for a preset written
        # at the timer's own call site, and different for the eleven that arrive
        # through `FB_Debounce.tDebounce` or the one that arrives through a GVL
        # constant. Both are shown when they differ, because the reader needs to
        # get from the model back to the ST that set it.
        shown = literal if expression in ("", literal) else f"{expression} = {literal}"
        note = f"PT = {shown} = {ticks} ticks at {self.scan_time_ms} ms/scan"
        if ticks * step != nanoseconds:
            note += f", rounded up from {nanoseconds / step:g}"
        instance.clocked = True
        instance.preset_ticks = ticks
        instance.preset_note = note
        instance.preset_seen = literal

    def _bind_edge(
        self,
        instance: _Instance,
        tree: _Call,
        scope: _Instance,
        guard: _E | None,
        line: int,
    ) -> None:
        if instance.unmodelled:
            return
        clock: _E | None = None
        for index, (label, argument) in enumerate(tree.args):
            if label.upper() == "CLK" or (not label and index == 0):
                clock = self._compile(argument, scope, guard)
        if clock is None or clock.type.kind != "bool":
            clock = self._nondet(
                instance.prefix_smv,
                _BOOL,
                f"{instance.prefix_st}.CLK",
                "the edge detector input is not encodable",
            )
        if guard is not None:
            # `0169` decision 2, `P16M8-02`'s second half: the edge's guard
            # is conjoined exactly as the timer's is. Before it a detector
            # under a guard was bound as if called every scan, so `previous`
            # tracked `CLK` on skipped scans and the edge a resumed call would
            # see was deleted.
            clock = _E(
                f"({guard.text} & {clock.text})", _BOOL, guard.deps | clock.deps
            )
        if instance.prefix_smv in clock.deps:
            clock = self._nondet(
                instance.prefix_smv,
                _BOOL,
                f"{instance.prefix_st}.CLK",
                "the edge input reads the detector's own output",
            )
        name = self._fresh(f"{instance.prefix_smv}_clk")
        self.defines.append((name, clock.text))
        self._record(
            name,
            f"{instance.prefix_st}.CLK",
            "BOOL",
            "edge detector input, as the scan computed it",
        )
        site = _E(name, _BOOL, clock.deps)
        instance.calls.append((guard, site, tuple(self._path), line))
        instance.trigger = site

    def _bind_opaque(
        self, instance: _Instance, tree: _Call, scope: _Instance, guard: _E | None
    ) -> None:
        """An invocation of a block that is not inlined.

        The callee's body is not in the model, but the *actual arguments* are
        this POU's own expressions and some of them are the whole point: the
        spike translated `bEnable := bRun AND NOT tonTripDelay.Q` exactly while
        abstracting the `REAL` actual beside it. Each encodable actual becomes a
        `DEFINE` named for the parameter it binds.
        """
        view = self.env.unit(instance.unit)
        interface = {name.casefold(): type_text for name, type_text in view.members} if view else {}
        for label, argument in tree.args:
            if not label:
                continue
            declared = interface.get(label.casefold())
            if declared is None:
                continue
            target = self.type_of(declared)
            if target.kind not in ("bool", "word", "enum"):
                continue
            value = self._compile(argument, scope, guard)
            coerced = None if value is None else self._coerce(value, target)
            if coerced is None:
                continue
            name = self._fresh(f"{instance.prefix_smv}_{label}")
            self.defines.append((name, coerced.text))
            self._record(
                name,
                f"{instance.prefix_st}.{label}",
                declared,
                f"actual argument translated exactly; {instance.unit} is not inlined",
            )

    def _call_block(
        self, instance: _Instance, tree: _Call, scope: _Instance, guard: _E | None
    ) -> None:
        """Bind an inlined block's inputs, then run its body in the same scan."""
        held = self.text_of.get(instance.unit.casefold())
        if held is None:
            return
        for index, (label, argument) in enumerate(tree.args):
            name = label
            if not name:
                view = self.env.unit(instance.unit)
                if view is None or index >= len(view.members):
                    continue
                name = view.members[index][0]
            # `P14-E`, and it must run BEFORE the lookup below: `TIME` has no
            # SMV type, so `_lookup` materialises nothing for `tDebounce` and
            # the ordinary binding path drops the actual on the floor. Eleven of
            # this corpus's fifteen presets arrive exactly here.
            self._bind_time_actual(instance, name, argument, scope)
            slot, _nested = self._lookup(instance, name)
            if slot is None:
                continue
            value = self._compile(argument, scope, guard)
            coerced = None if value is None else self._coerce(value, slot.type)
            if coerced is None:
                coerced = self._nondet(
                    slot.smv,
                    slot.type,
                    slot.st,
                    "the actual argument has no SMV encoding",
                )
            self._assign_slot(slot, coerced, guard)
        if instance.unit.casefold() in self._active_units:
            self.notes.append(
                f"{instance.prefix_st}: body not executed, the call tree closes a cycle"
            )
            return
        if instance.depth > MAX_INLINE_DEPTH:
            return
        self._active_units.add(instance.unit.casefold())
        self._execute(_parse_body(held[1], 1), instance, guard)
        self._active_units.discard(instance.unit.casefold())

    def _bind_time_actual(
        self, instance: _Instance, name: str, argument: _Ast, scope: _Instance
    ) -> None:
        """Carry a `TIME` actual into an inlined callee's instance.

        `fbDebounce(bIn := ..., tDebounce := T#30MS)`. `tDebounce` is a
        `VAR_INPUT` of type `TIME`; `TIME` has no SMV type, so the binding gets
        no storage and the value would be lost -- and it is the value the
        bounded clock exists to read. It is recorded on the callee's instance
        instead, where `tonDebounce(IN := bIn, PT := tDebounce)` finds it one
        level down.
        """
        if self.timer_mode != "clock":
            return
        if self._time_decl(instance, name) is None:
            return
        resolved = self._resolve_duration(argument, scope)
        if resolved is not None:
            instance.time_values[name.casefold()] = resolved

    def _inline_function(
        self, name: str, tree: _Call, scope: _Instance, guard: _E | None
    ) -> _E | None:
        """A user function call inside an expression: bind, run, take the result."""
        held = self.text_of.get(name.casefold())
        if held is None or name.casefold() in self._active_units:
            return None
        depth = scope.depth + 1
        if depth > MAX_INLINE_DEPTH:
            return None
        call_index = len([key for key in self.instances if key.startswith(f"fn::{name}")])
        key = f"fn::{name}::{call_index}"
        prefix = self._fresh(f"{name}_{call_index}" if call_index else name)
        report_path = f"{scope.prefix_st}.{name}" if scope.prefix_st else name
        if call_index:
            report_path = f"{report_path}#{call_index}"
        frame = _Instance(
            prefix_smv=prefix,
            prefix_st=report_path,
            unit=name,
            kind="function",
            depth=depth,
        )
        self.instances[key] = frame
        self.instance_order.append(key)
        self._report_abstractions(
            name,
            [(name, "declaration", held[0], 1), (name, "implementation", held[1], 1)],
            report_path,
        )
        self._flatten_unit(frame, _declarations(held[0]), top=False)
        for index, (label, argument) in enumerate(tree.args):
            parameter = label
            view = self.env.unit(name)
            if not parameter:
                if view is None or index >= len(view.members):
                    continue
                parameter = view.members[index][0]
            slot, _nested = self._lookup(frame, parameter)
            if slot is None:
                continue
            value = self._compile(argument, scope, guard)
            if value is not None and slot.type.kind == "array" and value.type.kind == "array":
                slot.value = value
                slot.assigned += 1
                continue
            coerced = None if value is None else self._coerce(value, slot.type)
            if coerced is None:
                coerced = self._nondet(
                    slot.smv, slot.type, slot.st, "the actual argument has no SMV encoding"
                )
            self._assign_slot(slot, coerced, None)
        self._active_units.add(name.casefold())
        self._execute(_parse_body(held[1], 1), frame, None)
        self._active_units.discard(name.casefold())
        result_key = frame.names.get(f"__result_{name.casefold()}")
        if result_key is None:
            return None
        return self.slots[result_key].value

    # -- guards ----------------------------------------------------------

    def _condition(
        self, leaf: _Leaf, scope: _Instance, guard: _E | None, word: str
    ) -> _E:
        body = re.sub(rf"^\s*{word}|^\s*ELSIF", "", leaf.masked, flags=re.IGNORECASE)
        body = re.sub(r"\bTHEN\s*$", "", body.strip(), flags=re.IGNORECASE).strip()
        if self._abstracted(leaf, scope) is None:
            value = self._expression_of(body, scope, guard)
            if value is not None and value.type.kind == "bool":
                return value
        reason = self._abstracted(leaf, scope)
        why = (
            f"out of subset ({reason})"
            if reason is not None
            else "the branch condition has no SMV encoding"
        )
        return self._nondet("cond", _BOOL, leaf.text, why)

    def _conjoin(self, left: _E | None, right: _E | None) -> _E | None:
        if left is None or left.text == "TRUE":
            return None if right is not None and right.text == "TRUE" else right
        if right is None or right.text == "TRUE":
            return left
        if left.text == "FALSE" or right.text == "FALSE":
            return _bool_lit(False)
        return _E(f"({left.text} & {right.text})", _BOOL, left.deps | right.deps)

    def _negate_all(self, taken: Sequence[_E]) -> _E | None:
        if not taken:
            return None
        deps: frozenset[str] = frozenset()
        parts: list[str] = []
        for value in taken:
            parts.append(f"!{value.text}")
            deps = deps | value.deps
        return _E("(" + " & ".join(parts) + ")", _BOOL, deps)

    def _negate(self, value: _E) -> _E:
        if value.text == "TRUE":
            return _bool_lit(False)
        if value.text == "FALSE":
            return _bool_lit(True)
        return _E(f"!{value.text}", _BOOL, value.deps)

    def _disjoin(self, left: _E | None, right: _E | None) -> _E | None:
        """`None` is TRUE here too -- the dual of `_conjoin`, for `_Term`s."""
        if left is None or right is None:
            return None
        if left.text == "TRUE" or right.text == "TRUE":
            return None
        if left.text == "FALSE":
            return right
        if right.text == "FALSE":
            return left
        return _E(f"({left.text} | {right.text})", _BOOL, left.deps | right.deps)

    def _shift_term(self, term: _Term, by: _E | None) -> _Term:
        """A `_Term` relative to a construct's own entry, restated relative to
        a point from which the construct runs exactly when `by` holds."""
        return _Term(
            {word: self._conjoin(by, cond) for word, cond in term.conds.items()},
            set(term.poisoned),
        )

    def _merge_term(self, into: _Term, more: _Term) -> None:
        for word, cond in more.conds.items():
            into.conds[word] = (
                self._disjoin(into.conds[word], cond) if word in into.conds else cond
            )
        into.poisoned |= more.poisoned

    # -- rendering -------------------------------------------------------

    def _render(self, properties: Sequence[str]) -> str:
        timers = [
            self.instances[key]
            for key in self.instance_order
            if self.instances[key].kind in ("timer", "edge")
            and not self.instances[key].unmodelled
        ]
        # `(unit, clocked)` rather than `unit`: one model may hold a clocked
        # timer and an abstracted one, and each needs its own helper. With
        # nothing clocked the pairs sort exactly as the bare names did, which is
        # what keeps `abstract` mode byte-identical to what `P14-D` emits.
        used_modules = sorted(
            {
                (instance.timer_kind or instance.unit, instance.clocked)
                for instance in timers
            }
        )
        lines: list[str] = []
        lines.extend(self._header_comment(timers))
        for module, clocked in used_modules:
            lines.extend(_CLOCK_MODULES[module] if clocked else _HELPER_MODULES[module])
            lines.append("")
        lines.append("MODULE main")
        lines.extend(self._constants_section())
        lines.extend(self._var_section(timers))
        lines.extend(self._assign_section())
        lines.extend(self._define_section())
        lines.extend(self._fairness_section(timers))
        lines.extend(self._property_section(properties))
        return "\n".join(lines).rstrip() + "\n"

    def _header_comment(self, timers: Sequence[_Instance] = ()) -> list[str]:
        rule = "-- " + "=" * 68
        lines = [
            rule,
            f"-- SMV model of {self.pou}, emitted by backend/app/verification/smv.py",
            "-- (block P14-D). One SMV step is one PLC scan.",
            "--",
            "-- Every construct outside BLUEPRINT_V2_5.md section 9.2's verifiable",
            "-- subset is listed below with the classifier's own reason. Section 9.2",
            "-- requires that they be reported and never silently skipped.",
            rule,
        ]
        # `timer-abs` is an IN-subset reason and `_report_abstractions` only
        # ever appends OUT ones, so the split is exact: the rows carrying it are
        # `P14-E`'s unresolved presets and nothing else. They are listed
        # separately because an unresolved preset is NOT an out-of-subset
        # construct, and printing it under that marker would be a false
        # statement in the model's own text.
        out_of_subset = [row for row in self.abstractions if row.reason != "timer-abs"]
        unclocked = [row for row in self.abstractions if row.reason == "timer-abs"]
        if out_of_subset:
            lines.append("-- OUT-OF-SUBSET CONSTRUCTS, from backend/app/verification/subset.py:")
            for row in out_of_subset:
                where = row.instance_path or self.pou
                # The construct's text is elided at a width that keeps the
                # comment readable, and the elision is MARKED: a report that
                # silently drops half a line is the shape section 9.2 forbids.
                # `SmvModel.abstractions` carries every one in full.
                text = row.text if len(row.text) <= 72 else row.text[:69] + "..."
                lines.append(
                    f"--   [OUT-OF-SUBSET] {row.reason:16} {where}:{row.member_path}"
                    f" line {row.line}: {text}"
                )
        else:
            lines.append("-- OUT-OF-SUBSET CONSTRUCTS: none. Every construct is inside the subset.")
        lines.extend(self._clock_comment([row for row in timers if row.clocked]))
        if unclocked:
            lines.append("--")
            lines.append(
                "-- UNCLOCKED TIMERS: the bounded clock could not resolve these presets,"
            )
            lines.append(
                "-- so each keeps its abstraction AND its fairness constraint. Reported"
            )
            lines.append(
                "-- rather than guessed: a tick count nothing in the ST says would be"
            )
            lines.append("-- the silent skip section 9.2 forbids, wearing a number.")
            for row in unclocked:
                where = row.instance_path or self.pou
                text = row.text if len(row.text) <= 72 else row.text[:69] + "..."
                lines.append(
                    f"--   [UNCLOCKED-PRESET] {where}:{row.member_path}"
                    f" line {row.line}: {text}"
                )
        if self.notes:
            lines.append("--")
            lines.append("-- MODELLING NOTES (inside the subset, approximated -- see the symbol map):")
            for note in self.notes:
                lines.append(f"--   {note}")
        lines.append(rule)
        lines.append("")
        return lines

    def _clock_comment(self, clocked: Sequence[_Instance]) -> list[str]:
        """State the scan step, in the model, where a reader will meet it (E6).

        A bounded counter is a number of steps, and a number of steps is not a
        duration until something says how long a step is. Nothing this product
        ingests carries a scan period -- `PlantLine.tsproj` is nine lines with no
        task element -- so the value is an assumption, and an assumption a model
        does not state is exactly what section 9.2 forbids. The same rule
        `P14-D` applied to its abstractions, applied to this one.
        """
        if not clocked:
            return []
        lines = [
            "--",
            f"-- BOUNDED CLOCK (P14-E): one SMV step is {self.scan_time_ms} ms of plant",
            "-- time. That period is ASSUMED, not derived -- nothing this product",
            "-- ingests carries a task cycle time -- so it is stated here and in every",
            "-- clocked timer's symbol-map origin. Each timer below names the ST preset",
            "-- it was built from and the tick count that preset became:",
        ]
        for instance in clocked:
            lines.append(f"--   {instance.prefix_smv} : {instance.preset_note}")
        return lines

    def _is_frozen(self, slot: _Slot) -> bool:
        """A location the scan never writes and the environment never drives.

        `init(v) := 0; next(v) := v;` says the same thing as `FROZENVAR`, and
        `FROZENVAR` says it without a transition relation. The difference is not
        cosmetic: `FB_ModbusClient` holds `aTxBuffer : ARRAY[0..255] OF BYTE`,
        which is 2048 state bits the scan never touches, and carrying them
        through `next` alongside the CRC unrolling is what the engine cannot
        finish. Both forms were measured against the tracked binary.
        """
        return (
            self._is_var(slot)
            and not self._is_free(slot)
            and slot.assigned == 0
            and (slot.init is not None or slot.type.kind == "array")
        )

    def _constants_section(self) -> list[str]:
        """Declare every enum member the text mentions, however it is used."""
        literals = sorted(self.enum_literals)
        if not literals:
            return []
        return ["CONSTANTS " + ", ".join(literals) + ";", ""]

    def _var_section(self, timers: Sequence[_Instance]) -> list[str]:
        declared: list[str] = []
        frozen: list[str] = []
        for key in self.slot_order:
            slot = self.slots[key]
            if not self._is_var(slot):
                continue
            declaration = slot.type.declaration()
            if not declaration:
                continue
            line = f"  {slot.smv} : {declaration};  -- {slot.st}"
            (frozen if self._is_frozen(slot) else declared).append(line)
        for instance in timers:
            module = instance.timer_kind or instance.unit
            trigger = instance.trigger.text if instance.trigger is not None else "FALSE"
            # `0169` decision 1: `run` is TRUE on a scan in which the instance
            # is called -- the literal where some call site is unguarded, the
            # `<instance>_run` DEFINE otherwise, FALSE for one nothing calls.
            run = instance.run.text if instance.run is not None else "TRUE"
            if instance.clocked:
                declared.append(
                    f"  {instance.prefix_smv} : {_CLOCK_NAME[module]}"
                    f"({trigger}, {run}, {instance.preset_ticks});"
                    f"  -- {instance.prefix_st}"
                )
                continue
            declared.append(
                f"  {instance.prefix_smv} : {_HELPER_NAME[module]}({trigger}, {run});"
                f"  -- {instance.prefix_st}"
            )
        out: list[str] = []
        if declared:
            out.extend(["VAR", *declared, ""])
        if frozen:
            out.extend(["FROZENVAR", *frozen, ""])
        return out

    def _is_free(self, slot: _Slot) -> bool:
        """Whether the environment drives it and this model never does."""
        return slot.free or (slot.external and slot.assigned == 0)

    def _is_var(self, slot: _Slot) -> bool:
        """Whether the location needs SMV state, or is a `DEFINE`.

        State is what a scan can read the previous value of: a location read
        before it is written, or one only conditionally written and therefore
        able to retain. A location the scan overwrites unconditionally before
        any read is a function of the state and the inputs, and is a `DEFINE`.
        A function's local is never state -- it does not survive the call.
        """
        if slot.type.declaration() == "":
            return False
        if self._is_free(slot):
            return True
        if not slot.persistent:
            return False
        if slot.assigned == 0:
            return True
        return slot.read_symbol or slot.smv in slot.value.deps

    def _assign_section(self) -> list[str]:
        lines: list[str] = []
        for key in self.slot_order:
            slot = self.slots[key]
            if not self._is_var(slot) or self._is_free(slot):
                continue
            lines.extend(self._assign_for(slot, frozen=self._is_frozen(slot)))
        if not lines:
            return []
        return ["ASSIGN", *lines, ""]

    def _assign_for(self, slot: _Slot, *, frozen: bool) -> list[str]:
        out: list[str] = []
        if slot.type.kind == "array" and slot.type.elem is not None:
            initial = slot.init or _default_for(slot.type.elem)
            for index in range(slot.type.low, slot.type.high + 1):
                if initial is not None:
                    out.append(f"  init({slot.smv}[{index}]) := {initial.text};")
                if frozen:
                    continue
                source = slot.value.text
                out.append(f"  next({slot.smv}[{index}]) := {source}[{index}];")
            return out
        if slot.init is not None:
            out.append(f"  init({slot.smv}) := {slot.init.text};")
        if not frozen:
            out.append(f"  next({slot.smv}) := {slot.value.text};")
        return out

    def _define_section(self) -> list[str]:
        lines = [f"  {name} := {text};" for name, text in self.defines]
        for key in self.slot_order:
            slot = self.slots[key]
            if self._is_var(slot) or slot.type.kind == "array":
                continue
            if slot.assigned == 0:
                default = _default_for(slot.type)
                if default is not None:
                    lines.append(f"  {slot.smv} := {default.text};  -- {slot.st}")
                continue
            if slot.value.text == slot.smv:
                continue
            lines.append(f"  {slot.smv} := {slot.value.text};  -- {slot.st}")
        if not lines:
            return []
        return ["DEFINE", *lines, ""]

    def _fairness_section(self, timers: Sequence[_Instance]) -> list[str]:
        """One constraint per abstracted timer instance, in the guarded form.

        D-6, and it is a measurement rather than a preference. `0107` decision 5
        requires a constraint per abstracted timer and does not say which. The
        obvious reading, `FAIRNESS Q`, repairs the false liveness result **and
        deletes every run in which the plant simply stays quiet** -- a real
        plant behaviour, and its deletion makes the naive form unsound rather
        than merely different. The guarded form repairs liveness and leaves that
        run standing. Both were run against the tracked engine and both
        transcripts are in this block's evidence.

        An edge detector gets none: it is encoded exactly and introduces no
        nondeterminism to be fair to. **Neither does a clocked timer** (`P14-E`,
        S-3): `0107` decision 5 says *per abstracted timer*, and a clocked timer
        is not abstracted. That is a measurement and not a reading -- `F5` ran
        all four forms against the tracked engine, and the clock returns the
        liveness verdict `true` AND leaves the quiet run standing, which is the
        pair the guarded constraint achieves and the opposite of what the naive
        one does. The clock reaches it by construction: a counter that must
        reach `PT` has no nondeterminism to be fair to either.
        """
        lines: list[str] = []
        for instance in timers:
            module = instance.timer_kind or instance.unit
            if module not in _TIMER_FBS or instance.clocked:
                continue
            trigger = instance.trigger.text if instance.trigger is not None else "FALSE"
            output = f"{instance.prefix_smv}.Q"
            if module == "TON":
                lines.append(f"FAIRNESS (!{trigger} | {output})  -- {instance.prefix_st}")
            elif module == "TOF":
                lines.append(f"FAIRNESS ({trigger} | !{output})  -- {instance.prefix_st}")
            else:
                lines.append(f"FAIRNESS (!{output})  -- {instance.prefix_st}")
        if not lines:
            return []
        return [*lines, ""]

    _CTL_RE = re.compile(r"\b(AG|EG|AF|EF|AX|EX)\b|A\s*\[|E\s*\[")
    _KEYWORD_RE = re.compile(
        r"^\s*(SPEC|CTLSPEC|LTLSPEC|INVARSPEC|PSLSPEC)\b", re.IGNORECASE
    )

    def _property_section(self, properties: Sequence[str]) -> list[str]:
        lines: list[str] = []
        for text in properties:
            stripped = text.strip().rstrip(";").strip()
            if not stripped:
                continue
            if self._KEYWORD_RE.match(stripped):
                lines.append(stripped)
                continue
            keyword = "SPEC" if self._CTL_RE.search(stripped) else "LTLSPEC"
            lines.append(f"{keyword} {stripped}")
        if not lines:
            return []
        return ["", *lines]


# --------------------------------------------------------------------------
# The helper modules
# --------------------------------------------------------------------------

_HELPER_NAME = {
    "TON": "TON_abs",
    "TOF": "TOF_abs",
    "TP": "TP_abs",
    "R_TRIG": "RTRIG_exact",
    "F_TRIG": "FTRIG_exact",
}

#: `P14-E`'s bounded forms. Only the three timers have one: an edge detector
#: is already encoded exactly and has no preset to bound.
_CLOCK_NAME = {
    "TON": "TON_clk",
    "TOF": "TOF_clk",
    "TP": "TP_clk",
}

_HELPER_MODULES: Mapping[str, tuple[str, ...]] = {
    "TON": (
        "-- TON, abstracted. Section 9.2 names timer abstractions as part of the",
        "-- verifiable subset. The preset PT is NOT represented: NuSMV has no",
        "-- clock, and encoding a 2-second preset at scan resolution costs on the",
        "-- order of 200 counter states for one timer. Q reads the CURRENT scan's",
        "-- trigger through a DEFINE mask (0126: state alone is one scan stale),",
        "-- so Q clears the scan the input falls; fired may rise on any scan --",
        "-- loose enough to hold every preset down to T#0S, where ET >= PT from",
        "-- the start. A SAFETY property proved against it is sound; a property",
        "-- whose truth depends on the preset VALUE is not expressible at all.",
        "-- P14-E is the bounded clock.",
        "-- run is TRUE on a scan in which the instance is called; on any other",
        "-- scan Q holds the last computed value (held) and a fired timer stays",
        "-- fired, because ET only grows and IN is not re-read (0169).",
        "MODULE TON_abs(trig, run)",
        "VAR",
        "  fired : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(fired) := {FALSE, TRUE};",
        "  next(fired) := case",
        "    fired & (trig | !run) : TRUE;",
        "    TRUE                  : {FALSE, TRUE};",
        "  esac;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (trig & fired) : held;",
    ),
    "TOF": (
        "-- TOF, abstracted, on TON_abs's reasoning. Q is IN or the after-fall",
        "-- hold; the hold may run for any number of scans -- or none, T#0S --",
        "-- and once expired it stays down until the input returns (0126).",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held) and the dropped-stays-dropped arm is not forced: across",
        "-- a skip the fall that starts the hold may not have happened (0169).",
        "MODULE TOF_abs(trig, run)",
        "VAR",
        "  stretch : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(stretch) := FALSE;",
        "  next(stretch) := case",
        "    run & !trig & !stretch : FALSE;",
        "    TRUE                   : {FALSE, TRUE};",
        "  esac;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (trig | stretch) : held;",
    ),
    "TP": (
        "-- TP, abstracted, on TON_abs's reasoning. A pulse MAY show at a rising",
        "-- input (arm is the preset's answer: T#0S shows none), runs however",
        "-- long it runs while IGNORING the input, and cannot restart on a held",
        "-- input: a new pulse needs a new rising edge, which is why previous is",
        "-- carried (0126).",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held) and previous -- the input as of the last call -- freezes,",
        "-- so a rise needs a call; a running pulse may still end (0169).",
        "MODULE TP_abs(trig, run)",
        "VAR",
        "  previous : boolean;",
        "  pulse : boolean;",
        "  arm : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(previous) := FALSE;",
        "  next(previous) := run ? trig : previous;",
        "  init(pulse) := FALSE;",
        "  next(pulse) := case",
        "    pulse      : {FALSE, TRUE};",
        "    rise & arm : {FALSE, TRUE};",
        "    TRUE       : FALSE;",
        "  esac;",
        "  init(arm) := {FALSE, TRUE};",
        "  next(arm) := {FALSE, TRUE};",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  rise := run & trig & !previous;",
        "  Q := run ? ((rise & arm) | pulse) : held;",
    ),
    "R_TRIG": (
        "-- R_TRIG, encoded EXACTLY. Section 9.2 calls the edge detector an",
        "-- abstraction, but it needs none: one bit of history is the whole block,",
        "-- so no nondeterminism is introduced and no fairness constraint is owed.",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held) and previous freezes, as the real block's do (0169).",
        "MODULE RTRIG_exact(clk, run)",
        "VAR",
        "  previous : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(previous) := FALSE;",
        "  next(previous) := run ? clk : previous;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (clk & !previous) : held;",
    ),
    "F_TRIG": (
        "-- F_TRIG, encoded EXACTLY, on RTRIG_exact's reasoning (run, held: 0169).",
        "MODULE FTRIG_exact(clk, run)",
        "VAR",
        "  previous : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(previous) := TRUE;",
        "  next(previous) := run ? clk : previous;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (!clk & previous) : held;",
    ),
}

#: The bounded-clock forms (`P14-E`). One SMV step is one PLC scan, so a preset
#: is a number of steps and the counter counts them; `PT` is a MODULE PARAMETER
#: rather than a per-preset module, which was tested against the tracked engine
#: rather than assumed -- NuSMV 2.7.1 accepts `et : 0..PT` with `PT` a
#: parameter and returns verdicts identical to a dedicated `TON_clk_200`. The
#: natural assumption is the opposite, and taking it would have produced an
#: emitter that duplicates a module per distinct preset.
#:
#: Each `Q` is guarded by the trigger rather than reading the counter alone.
#: That is not decoration: `next(et)` resets on `!trig`, so an unguarded `Q`
#: would stay asserted for the one scan after the input falls, and a `TON` whose
#: output lags its input by a scan is a worse model than the abstraction it
#: replaces. It also makes the modules total over `PT >= 1`, which
#: `_ticks_for`'s floor guarantees.
#:
#: A clocked timer emits NO fairness constraint. `0107` decision 5 requires one
#: per **abstracted** timer, and a counter that must reach `PT` introduces no
#: nondeterminism to be fair to.
_CLOCK_MODULES: Mapping[str, tuple[str, ...]] = {
    "TON": (
        "-- TON, BOUNDED CLOCK (P14-E). One SMV step is one PLC scan, so the",
        "-- preset is PT scans and et counts them. Unlike TON_abs this represents",
        "-- the preset VALUE, which is what makes a property about a timer's",
        "-- duration -- 250 ms against T#250S -- expressible at all. It costs PT",
        "-- states for this timer, which is why 0107 decision 2 selects the mode",
        "-- per requirement instead of taking it everywhere.",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held), a reset timer (et = 0) stays reset and a running one",
        "-- keeps counting in wall time; reset and start need a call (0169).",
        "MODULE TON_clk(trig, run, PT)",
        "VAR",
        "  et : 0..PT;",
        "  held : boolean;",
        "ASSIGN",
        "  init(et) := 0;",
        "  next(et) := case",
        "    run & !trig   : 0;",
        "    !run & et = 0 : 0;",
        "    et < PT       : et + 1;",
        "    TRUE          : PT;",
        "  esac;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (trig & et = PT) : held;",
    ),
    "TOF": (
        "-- TOF, BOUNDED CLOCK, on TON_clk's reasoning. Q is held while the input",
        "-- is held and for PT scans after it falls; et counts the scans since the",
        "-- fall and rests at PT, so Q is FALSE in the initial state.",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held), an unstarted hold (et = 0) stays unstarted and a",
        "-- running one keeps counting in wall time (0169).",
        "MODULE TOF_clk(trig, run, PT)",
        "VAR",
        "  et : 0..PT;",
        "  held : boolean;",
        "ASSIGN",
        "  init(et) := PT;",
        "  next(et) := case",
        "    run & trig    : 0;",
        "    !run & et = 0 : 0;",
        "    et < PT       : et + 1;",
        "    TRUE          : PT;",
        "  esac;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  Q := run ? (trig | et < PT) : held;",
    ),
    "TP": (
        "-- TP, BOUNDED CLOCK, on TON_clk's reasoning. A pulse of exactly PT scans",
        "-- starts on a rising input and is NOT retriggerable: input changes during",
        "-- the running pulse have no effect -- the rise arm is guarded by et >= PT",
        "-- (P15E-06, 0126) -- and once it ends, a new one needs a new rising edge,",
        "-- which is why the previous input is carried.",
        "-- run is TRUE on a scan in which the instance is called; otherwise Q",
        "-- holds (held) and previous freezes, so a rise needs a call; a running",
        "-- pulse counts across a skip (0169).",
        "MODULE TP_clk(trig, run, PT)",
        "VAR",
        "  et : 0..PT;",
        "  previous : boolean;",
        "  held : boolean;",
        "ASSIGN",
        "  init(previous) := FALSE;",
        "  next(previous) := run ? trig : previous;",
        "  init(et) := PT;",
        "  next(et) := case",
        "    rise & et >= PT : 1;",
        "    et < PT         : et + 1;",
        "    TRUE            : PT;",
        "  esac;",
        "  init(held) := FALSE;",
        "  next(held) := Q;",
        "DEFINE",
        "  rise := run & trig & !previous;",
        "  Q := run ? (rise | et < PT) : held;",
    ),
}
