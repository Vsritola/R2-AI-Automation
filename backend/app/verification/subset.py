"""Which Structured Text constructs fall inside the defined verifiable subset.

Block `P14-C`, under `0107` decision 1. `BLUEPRINT_V2_5.md` section 9.2 defines
the subset -- *"BOOL / bounded-integer state, enumerations, edge and timer
abstractions. Constructs outside the subset are reported as unverifiable --
never silently skipped."* -- and `P13-K` turned that one sentence into a
re-appliable rule in `docs/spikes/p13k-smv/SURVEY.md` sections 3.1 to 3.3, then
applied it by hand to 138 constructs. This module is that rule, promoted from a
throwaway spreadsheet into something the product can run.

**This module reports facts. It does not rule a POU in or out.** There is no
per-POU `verifiable` flag here and no coverage fraction of any kind, in any
name, field or return value. That is `0107` decision 1's rule, and the fact
behind it is not an opinion: the one POU `P13-K` actually proved --
`conveyor-trip-delay-slows-estop` -- has 9 of its 12 constructs inside the
subset and 3 outside, and NuSMV returned its seeded defect as a two-state
counterexample anyway, because the hand translation *abstracted the outside
parts away* rather than being blocked by them. An all-or-nothing rule would open
3.0.0 by declaring its own strongest result unverifiable, and a threshold
expressed as a fraction of constructs is forbidden outright by that same
decision. So the division of labour is:

* **this module** says what is outside, and why, per construct;
* **`P14-D`** decides what can be abstracted away when it emits the model;
* **`P14-F`** decides whether a verdict was reached, and is the first thing
  permitted to emit `unverifiable` on the wire (`0096` decision 7).

The counts on `POUClassification` are counts of that POU's own constructs and
nothing else. Nothing here aggregates across POUs, and `backend/tests/
test_verifiable_subset.py` asserts that structurally -- over the module's
public-name set and over each result type's field set -- rather than by
searching this text for a word, because these very paragraphs would falsify
such a search the moment they were written.

**What the module reasons about is types, not operators.** Every one of the
spike's fifteen reason codes names a type or an abstraction; none names an
operator, and section 3.3 rules `F_Crc16` inside the subset on the strength of
`XOR`/`AND`/`SHR` even though section 3.2's operation list mentions none of the
three. So an expression whose operands are all in-subset is reported as inside
even if no encoder supports the operator joining them. Whether such an
expression can actually be encoded is `P14-D`'s question, and is exactly the
kind of judgement D-1 keeps out of here.

**The environment is a required input, not a convenience** (`0107` decision 1's
bimodality finding depends on it). Two of the spike's own verdicts are derivable
only from a *different file*: `fbDebounce(...)` is inside the subset under the
timer abstraction only because `FB_Debounce` wraps a `TON`, and `F_Clamp` is
outside it only because `F_Clamp` is declared `: REAL`. Anything this module
cannot resolve against the environment it is given is reported **outside**, with
reason `unresolved` -- never quietly counted as fine.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Literal

from backend.app.parsers.st_parser import mask_comments_and_strings

__all__ = [
    "ConstructKind",
    "SubsetReason",
    "ConstructVerdict",
    "POUClassification",
    "TypeEnvironment",
    "build_environment",
    "classify_pou",
    # Block `P14-D`, D-4: the frozen seven above are opened by exactly three,
    # in the open. `P14-C` froze the surface so a later addition would have to
    # edit the test that enumerates it, and this is that edit --
    # `test_public_surface_is_exactly_the_ten_names_p14d_opened_it_to` is
    # renamed in the same commit so its name states the new count. The
    # translator needs type resolution (`UnitView`, `declared_types`) and unit
    # enumeration with line numbers (`statements`); it carries its own
    # branch-structure pass, because `statements` is flat by design.
    "UnitView",
    "declared_types",
    "statements",
]

#: The spike's D/S split (`SURVEY.md` section 3.1): a declared identifier, or an
#: executable construct.
ConstructKind = Literal["declaration", "statement"]

#: The spike's fifteen reason codes, plus one.
#:
#: The fifteen are `survey.tsv`'s own vocabulary, lower-cased: the file spells
#: them `BOOL`, `TIMER-ABS` and so on, and the comparison in
#: `test_verifiable_subset.py` case-folds across that difference rather than
#: either side changing.
#:
#: `unresolved` is the sixteenth and is this module's, because the module can be
#: handed an incomplete environment and a human reading a whole project could
#: not. It carries **two** senses, and the tests exercise both: a name or type
#: the environment does not describe at all, and a type the environment does
#: describe which none of the fifteen codes can name (`DT`, `DATE`, a pointer).
#: Both are outside the subset, so the verdict is the same either way; folding
#: them together is what keeps the vocabulary closed at sixteen.
SubsetReason = Literal[
    "bool",
    "bounded-int",
    "enum",
    "edge-abs",
    "timer-abs",
    "struct-member",
    "nested-fb-in",
    "user-fn-in",
    "array-bounded-int",
    "real",
    "string",
    "struct-whole",
    "nested-fb-out",
    "user-fn-out",
    "array-of-struct",
    "unresolved",
]


@dataclass(frozen=True)
class ConstructVerdict:
    """One construct, and what this module has to say about it.

    `line` is 1-based in whatever coordinate system the caller's block
    `start_line` was expressed in -- the file's own lines for a flat `.st`
    export, extracted-text lines for a block sliced out of a TwinCAT container.
    The module never resolves to container coordinates itself; `LineMap` owns
    that mapping and this module does not import it.
    """

    kind: ConstructKind
    member_path: str
    text: str
    line: int
    in_subset: bool
    reason: SubsetReason


@dataclass(frozen=True)
class POUClassification:
    """Every construct of one POU, methods and property accessors included.

    `in_count` and `out_count` count *this* POU's constructs. They are not a
    verdict on the POU and there is deliberately no way to turn them into one
    here: no ratio, no threshold, no boolean. See the module docstring.
    """

    pou: str
    constructs: tuple[ConstructVerdict, ...]

    @property
    def in_count(self) -> int:
        """How many of this POU's constructs are inside the subset."""
        return sum(1 for c in self.constructs if c.in_subset)

    @property
    def out_count(self) -> int:
        """How many of this POU's constructs are outside it."""
        return sum(1 for c in self.constructs if not c.in_subset)

    @property
    def out_of_subset(self) -> tuple[ConstructVerdict, ...]:
        """The constructs outside the subset, in source order.

        Section 9.2's *"never silently skipped"* is this property: what is
        outside is enumerated, not dropped.
        """
        return tuple(c for c in self.constructs if not c.in_subset)


# --------------------------------------------------------------------------
# The type environment
# --------------------------------------------------------------------------

_UnitKind = Literal[
    "function_block", "function", "program", "struct", "enum", "gvl", "alias"
]


@dataclass(frozen=True)
class _Unit:
    """One named thing the environment knows about."""

    name: str
    kind: _UnitKind
    #: `(identifier, type text)` for an FB/PRG interface, a struct's members or
    #: a GVL's variables; a function's `VAR_INPUT` parameters.
    members: tuple[tuple[str, str], ...] = ()
    #: Enum member names, for an `E_*` DUT.
    literals: tuple[str, ...] = ()
    #: A function's or method's declared return type.
    return_type: str = ""
    #: A function's implementation text, needed by section 3.3's rule that a
    #: user function is inside the subset only if its *body* is too.
    body: str = ""
    #: Every identifier declared anywhere in the unit, interface and locals
    #: alike. `members` is the interface; this is what a body resolves against.
    scope: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class UnitView:
    """A read-only view of one unit the environment knows about (`P14-D` D-4).

    `_Unit` is private and carries two fields this view deliberately drops.
    `scope` is the unit's whole identifier table, which the classifier resolves
    against and no consumer outside this module needs. `body` is the unit's
    implementation text, and dropping it is the point: `build_environment` is
    fed `(name, declaration, implementation)` by its caller, so a caller that
    wants a callee's body already holds it, and exposing it here would add a
    second path to the same text.

    `literals` is why this type exists at all. A translator cannot emit an SMV
    enumeration type without the member names, and `E_StationState`'s six
    literals are reachable no other way once the environment has parsed them.
    """

    name: str
    kind: _UnitKind
    members: tuple[tuple[str, str], ...]
    literals: tuple[str, ...]
    return_type: str


@dataclass(frozen=True)
class TypeEnvironment:
    """What the other POUs, DUTs and GVLs say each type is.

    Keys are case-folded, because IEC 61131-3 identifiers are case-insensitive
    and the corpus mixes `FB_Pid` with `fb_pid` in file names. Constructed by
    `build_environment`; the no-argument form is the empty environment, which
    is what makes the *unresolved* half of D-2 testable.
    """

    units: Mapping[str, _Unit] = field(default_factory=dict)

    def describes(self, name: str) -> bool:
        """Whether the environment carries a unit called `name`."""
        return name.casefold() in self.units

    def unit(self, name: str) -> UnitView | None:
        """The environment's view of `name`, or `None` if it has none.

        Added by `P14-D` D-4. Case-folded like every other lookup here, so
        `GVL_Io` and `gvl_io` reach the same entry.
        """
        found = self.units.get(name.casefold())
        if found is None:
            return None
        return UnitView(
            name=found.name,
            kind=found.kind,
            members=found.members,
            literals=found.literals,
            return_type=found.return_type,
        )


def build_environment(
    units: Iterable[tuple[str, str, str]],
) -> TypeEnvironment:
    """Build a `TypeEnvironment` from `(name, declaration, implementation)`.

    `name` is a unit's own name (`FB_Pid`, `ST_Recipe`, `GVL_Io`) or a member
    path rooted at one (`FB_Pid.Reset`) -- exactly `LineMapBlock.member_path`,
    so a caller feeding this from `unwrap()` passes the value straight through.
    `implementation` may be empty; a DUT and a GVL have no body.
    """
    built: dict[str, _Unit] = {}
    for name, declaration, implementation in units:
        unit = _unit_from_text(name, declaration, implementation)
        if unit is not None:
            built[name.casefold()] = unit
    return TypeEnvironment(units=built)


# --------------------------------------------------------------------------
# The entry point
# --------------------------------------------------------------------------


def classify_pou(
    pou: str,
    blocks: Sequence[tuple[str, str, str, int]],
    *,
    environment: TypeEnvironment,
) -> POUClassification:
    """Classify every construct of one POU against the verifiable subset.

    `blocks` are `(member_path, block_kind, text, start_line)`, where
    `block_kind` is `"declaration"` or `"implementation"` -- the two values of
    `parsers.line_map.BlockKind`, passed as their string form so this module
    stays independent of the parser's model. `start_line` is the 1-based line
    the block's first line occupies in the caller's coordinate system.

    Every block whose `member_path` is rooted at `pou` is classified, methods,
    actions and property accessors included (D-7): dropping a method body would
    be exactly the silent skipping section 9.2 forbids, and a method's body is
    part of the behaviour `P14-D` has to translate. Blocks rooted elsewhere are
    ignored rather than rejected, so a caller may pass a whole container's
    block list.

    Constructs come back in `(member_path, line)` order -- source order within
    a member, and members in the order the caller listed them.
    """
    local = _local_scope(pou, blocks, environment)
    # One resolver for the whole POU, not one per block: D-9's memo table and
    # its in-progress set are what make a mutually-referencing pair of function
    # blocks terminate, and a resolver rebuilt per block would re-walk the same
    # types once for the declaration and again for every member.
    resolver = _Resolver(environment)
    verdicts: list[ConstructVerdict] = []
    for member_path, block_kind, text, start_line in blocks:
        if not _is_rooted_at(member_path, pou):
            continue
        if block_kind == "declaration":
            verdicts.extend(
                _classify_declaration_block(member_path, text, start_line, resolver)
            )
        elif block_kind == "implementation":
            verdicts.extend(
                _classify_implementation_block(
                    member_path, text, start_line, local, resolver
                )
            )
    return POUClassification(pou=pou, constructs=tuple(verdicts))


def declared_types(
    pou: str,
    blocks: Sequence[tuple[str, str, str, int]],
    *,
    environment: TypeEnvironment,
) -> dict[str, dict[str, str]]:
    """Per-member `identifier -> type text` for one POU (`P14-D` D-4).

    The public form of `_local_scope`, taking exactly `classify_pou`'s
    arguments so a caller that has classified a POU can ask what its names are
    declared as without assembling anything new. Block declarations win over
    the environment's copy of the same POU, which matters because
    `eval/defects/` carries seeded variants of files the container also holds.

    Keys are case-folded member paths; values are in declaration order.
    """
    return _local_scope(pou, blocks, environment)


def statements(text: str, start_line: int) -> list[tuple[int, str, str]]:
    """`(line, original text, masked text)` units in source order (`P14-D` D-4).

    The public form of `_statements`, which is `SURVEY.md` section 3.1's S
    unit: a simple assignment, a function-block invocation, each condition
    tested in an `IF`/`ELSIF` chain, a `CASE ... OF` selector and a `FOR`
    header.

    **This walk is flat, and a consumer that needs control flow must supply its
    own.** It records no nesting, no branch and neither `ELSE` nor `END_IF`,
    because section 3.1 excludes those from being units on purpose. A
    translator that emitted one statement per unit in this order would put
    assignments *outside* the branches guarding them, and the result would
    still be well-formed output -- so nothing downstream of it could notice.
    `backend/app/verification/smv.py` carries its own branch-structure pass
    over the same masked text for exactly that reason, and pins its leaves
    against this function rather than replacing it: these unit counts are
    pinned against 138 hand judgements and are not free to move.
    """
    return _statements(text, start_line)


# --------------------------------------------------------------------------
# Reason precedence
# --------------------------------------------------------------------------

# Read off `survey.tsv` row by row rather than invented: where the spike gave
# one reason to a construct carrying several, this order is what reproduces its
# choice. Lower number wins. `nested-fb-in` above `bool` is what makes
# `fbEdgeLatch(bIn := ..., bReset := ...)` NESTED-FB-IN; `struct-member` above
# `enum` is what makes `IF stRecord.eSeverity = Critical ...` STRUCT-MEMBER;
# `user-fn-out` above `real` is what makes the `F_Clamp(...)` assignment
# USER-FN-OUT where the FB invocation `fbVfd(rFreqSetpoint := rSpeed, ...)` is
# REAL rather than NESTED-FB-OUT.
_PRECEDENCE: Mapping[str, int] = {
    # outside the subset
    "user-fn-out": 0,
    "array-of-struct": 1,
    "struct-whole": 2,
    "real": 3,
    "string": 4,
    "nested-fb-out": 5,
    "unresolved": 6,
    # inside it
    "user-fn-in": 10,
    "timer-abs": 11,
    "edge-abs": 12,
    "nested-fb-in": 13,
    "struct-member": 14,
    "array-bounded-int": 15,
    "enum": 16,
    "bounded-int": 17,
    "bool": 18,
}

_OUT_REASONS = frozenset(
    {
        "user-fn-out",
        "array-of-struct",
        "struct-whole",
        "real",
        "string",
        "nested-fb-out",
        "unresolved",
    }
)


@dataclass(frozen=True)
class _Contribution:
    #: `reason` is a `SubsetReason` rather than a bare `str` so that every
    #: construction site is checked against the closed sixteen-code vocabulary.
    #: Annotating it `str` also compiles -- and then costs a type-checker
    #: suppression at each of the two points where a contribution's reason
    #: becomes a verdict's reason, which puts a silencer exactly where the
    #: vocabulary should have been enforced. This block's E9 greps its own diff
    #: for that suppression and reads a non-match as the passing result, so the
    #: comment deliberately does not spell it; `backend/tests/
    #: test_verifiable_subset.py` makes the real assertion.
    in_subset: bool
    reason: SubsetReason


def _combine(contributions: Sequence[_Contribution]) -> tuple[bool, SubsetReason]:
    """One verdict and one reason for a construct made of several operands.

    Verdict first: any operand outside the subset puts the whole construct
    outside it. Then the reason is the highest-precedence reason *among the
    operands that agree with the verdict*, so an out-of-subset construct is
    never explained by an in-subset operand.
    """
    if not contributions:
        return True, "bool"
    out = [c for c in contributions if not c.in_subset]
    pool = out if out else list(contributions)
    best = min(pool, key=lambda c: _PRECEDENCE[c.reason])
    return not out, best.reason


# --------------------------------------------------------------------------
# Elementary types and standard function blocks
# --------------------------------------------------------------------------

#: `SURVEY.md` section 3.2's list, widened to the rest of IEC 61131-3's
#: bounded-integer types on D-8's precedent: the section named `INT`, `UINT`,
#: `BYTE`, `WORD` and `UDINT` because those are the ones the corpus contains,
#: not because `DINT` is a different kind of thing. `SINT`, `USINT`, `DINT`,
#: `LINT`, `ULINT`, `DWORD` and `LWORD` are unexercised branches here and are
#: named so a later reader does not mistake one for an oversight. Section 3.3's
#: closing note applies to all of them: inside the subset is not the same as
#: tractable.
_ELEMENTARY: Mapping[str, tuple[bool, SubsetReason]] = {
    "SINT": (True, "bounded-int"),
    "USINT": (True, "bounded-int"),
    "INT": (True, "bounded-int"),
    "UINT": (True, "bounded-int"),
    "DINT": (True, "bounded-int"),
    "UDINT": (True, "bounded-int"),
    "LINT": (True, "bounded-int"),
    "ULINT": (True, "bounded-int"),
    "BYTE": (True, "bounded-int"),
    "WORD": (True, "bounded-int"),
    "DWORD": (True, "bounded-int"),
    "LWORD": (True, "bounded-int"),
    "BOOL": (True, "bool"),
    "REAL": (False, "real"),
    "LREAL": (False, "real"),
    "STRING": (False, "string"),
    "WSTRING": (False, "string"),
    # Section 3.2 admits `TIME` only as a timer preset, which is the only way
    # the corpus uses it -- `FB_Debounce.tDebounce` feeds the `TON` the block
    # wraps, and that is precisely why the spike ruled `fbDebounce(...)` IN
    # with reason TIMER-ABS from a different file (F3).
    "TIME": (True, "timer-abs"),
    "LTIME": (True, "timer-abs"),
}

#: Dates and durations that are not timer presets have no code among the
#: fifteen, so they take `unresolved`'s second sense. `DT` reaches this module
#: through `ST_AlarmRecord`, which is a whole struct and therefore already
#: outside the subset by section 3.3 -- so this entry is what would answer if a
#: POU declared one directly.
_UNNAMEABLE_TYPES = frozenset(
    {"DT", "DATE_AND_TIME", "DATE", "TOD", "TIME_OF_DAY", "LDATE", "LTOD"}
)

_TIMER_FBS = frozenset({"TON", "TOF", "TP"})
_EDGE_FBS = frozenset({"R_TRIG", "F_TRIG"})

#: Standard functions that carry no type of their own: their operands do. The
#: bitwise three are load-bearing -- section 3.3 rules `F_Crc16` inside the
#: subset "`XOR`/`AND`/`SHR` throughout", so treating `SHR` as an unknown name
#: would put a construct the spike ruled IN out under `unresolved`.
_TRANSPARENT_FUNCTIONS = frozenset(
    {"SHR", "SHL", "ROL", "ROR", "AND", "OR", "XOR", "NOT", "MOD",
     "MIN", "MAX", "LIMIT", "SEL", "MUX", "ABS"}
)

_RESERVED = frozenset(
    {
        "IF", "ELSIF", "ELSE", "THEN", "END_IF",
        "CASE", "OF", "END_CASE",
        "FOR", "TO", "BY", "DO", "END_FOR",
        "WHILE", "END_WHILE",
        "REPEAT", "UNTIL", "END_REPEAT",
        "RETURN", "EXIT", "CONTINUE",
        "AND", "OR", "NOT", "XOR", "MOD",
        "TRUE", "FALSE",
        "VAR", "VAR_INPUT", "VAR_OUTPUT", "VAR_IN_OUT", "VAR_GLOBAL",
        "VAR_TEMP", "VAR_STAT", "VAR_INST", "VAR_EXTERNAL", "END_VAR",
        "CONSTANT", "PERSISTENT", "RETAIN", "AT",
        "FUNCTION", "FUNCTION_BLOCK", "PROGRAM", "METHOD", "PROPERTY",
        "ACTION", "TYPE", "STRUCT", "END_STRUCT", "END_TYPE",
        "END_FUNCTION", "END_FUNCTION_BLOCK", "END_PROGRAM", "END_METHOD",
        "END_ACTION", "END_PROPERTY",
        "THIS", "SUPER", "ARRAY", "REFERENCE", "POINTER",
    }
)


# --------------------------------------------------------------------------
# Declaration parsing
# --------------------------------------------------------------------------

_VAR_OPEN_RE = re.compile(
    r"^[ \t]*VAR(?:_INPUT|_OUTPUT|_IN_OUT|_GLOBAL|_TEMP|_STAT|_INST|_EXTERNAL)?"
    r"\b[^\n]*$",
    re.IGNORECASE,
)
_VAR_CLOSE_RE = re.compile(r"^[ \t]*END_VAR\b", re.IGNORECASE)
_STRUCT_OPEN_RE = re.compile(r"^[ \t]*STRUCT\b", re.IGNORECASE)
_STRUCT_CLOSE_RE = re.compile(r"^[ \t]*END_STRUCT\b", re.IGNORECASE)
_PRAGMA_RE = re.compile(r"\{[^{}]*\}")
_DECL_RE = re.compile(
    r"^\s*([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*"
    r"(?:AT\s+%[\w.*]+\s*)?:\s*(.+?)\s*$",
    re.IGNORECASE | re.DOTALL,
)
_HEADER_RE = re.compile(
    r"^\s*(FUNCTION_BLOCK|PROGRAM|FUNCTION|METHOD|PROPERTY|ACTION|TYPE)\s+"
    r"([A-Za-z_]\w*)\s*(?::\s*(.*?))?\s*$",
    re.IGNORECASE,
)
_ENUM_BODY_RE = re.compile(r"\(([^()]*)\)", re.DOTALL)
_ARRAY_RE = re.compile(r"^ARRAY\s*\[.*?\]\s*OF\s+(.+)$", re.IGNORECASE | re.DOTALL)
_TYPE_HEAD_RE = re.compile(r"^([A-Za-z_]\w*)")


def _strip_initialiser(type_text: str) -> str:
    """`STRING(15) := '192.0.2.10'` -> `STRING(15)`."""
    cut = type_text.find(":=")
    if cut >= 0:
        type_text = type_text[:cut]
    return type_text.strip().rstrip(";").strip()


def _declaration_units(text: str) -> list[tuple[int, str, str, str]]:
    """Every declared identifier, as `(line, identifier, type text, raw)`.

    `SURVEY.md` section 3.1's D unit: one identifier declared with a type
    inside a `VAR...END_VAR` region. One unit per identifier, so a
    comma-separated list yields one per name. Region headers, `END_VAR`, the
    POU header and blank or comment lines are not units.
    """
    masked = mask_comments_and_strings(text)
    lines = text.splitlines()
    masked_lines = masked.splitlines()
    out: list[tuple[int, str, str, str]] = []
    depth = 0
    buffer: list[str] = []
    buffer_masked: list[str] = []
    buffer_line = 0
    for index, masked_line in enumerate(masked_lines):
        raw_line = lines[index] if index < len(lines) else ""
        if depth == 0:
            if _VAR_OPEN_RE.match(masked_line) or _STRUCT_OPEN_RE.match(masked_line):
                depth = 1
            continue
        if _VAR_CLOSE_RE.match(masked_line) or _STRUCT_CLOSE_RE.match(masked_line):
            depth = 0
            buffer, buffer_masked = [], []
            continue
        if not _PRAGMA_RE.sub("", masked_line).strip():
            # A line that is only a pragma or only whitespace carries no
            # declaration, and must not become the reported line of the one
            # below it: `{attribute 'hide'}` above `nCount : INT;` would
            # otherwise put the construct on the attribute's line.
            continue
        if not buffer:
            buffer_line = index + 1
        buffer.append(raw_line)
        buffer_masked.append(masked_line)
        if ";" not in masked_line:
            continue
        raw = " ".join(part.strip() for part in buffer).strip()
        joined = " ".join(part.strip() for part in buffer_masked).strip()
        buffer, buffer_masked = [], []
        joined = _PRAGMA_RE.sub("", joined).strip()
        if not joined:
            continue
        match = _DECL_RE.match(joined.rstrip(";").strip())
        if match is None:
            continue
        names = [n.strip() for n in match.group(1).split(",") if n.strip()]
        type_text = _strip_initialiser(match.group(2))
        for name in names:
            out.append((buffer_line, name, type_text, raw))
    return out


def _unit_from_text(name: str, declaration: str, implementation: str) -> _Unit | None:
    """Read one environment entry out of a declaration/implementation pair."""
    masked = mask_comments_and_strings(declaration)
    header_kind = ""
    header_return = ""
    for line in masked.splitlines():
        head = _HEADER_RE.match(line)
        if head is not None:
            header_kind = head.group(1).upper()
            header_return = (head.group(3) or "").strip().rstrip(";").strip()
            break

    if header_kind == "TYPE":
        if re.search(r"\bSTRUCT\b", masked, re.IGNORECASE):
            members = tuple(
                (ident, type_text)
                for _, ident, type_text, _ in _declaration_units(declaration)
            )
            return _Unit(name=name, kind="struct", members=members, scope=members)
        body = _ENUM_BODY_RE.search(masked)
        if body is not None:
            literals = tuple(
                part.split(":=")[0].strip()
                for part in body.group(1).split(",")
                if part.split(":=")[0].strip()
            )
            return _Unit(name=name, kind="enum", literals=literals)
        return _Unit(name=name, kind="alias", return_type=header_return)

    declared = tuple(
        (ident, type_text)
        for _, ident, type_text, _ in _declaration_units(declaration)
    )
    if header_kind in ("FUNCTION", "METHOD"):
        return _Unit(
            name=name,
            kind="function",
            members=declared,
            return_type=header_return,
            body=implementation,
            scope=declared,
        )
    if header_kind == "FUNCTION_BLOCK":
        return _Unit(
            name=name,
            kind="function_block",
            members=_interface_only(declaration),
            body=implementation,
            scope=declared,
        )
    if header_kind == "PROGRAM":
        return _Unit(
            name=name,
            kind="program",
            members=_interface_only(declaration),
            body=implementation,
            scope=declared,
        )
    if header_kind in ("PROPERTY", "ACTION"):
        return _Unit(
            name=name,
            kind="function",
            members=declared,
            return_type=header_return,
            body=implementation,
            scope=declared,
        )
    if declared:
        # A `.TcGVL` declaration carries no unit keyword at all -- `VAR_GLOBAL`
        # opens straight away -- which is exactly why `st_parser` merges a
        # GVL's variables onto the FILE node rather than a synthetic one.
        return _Unit(name=name, kind="gvl", members=declared, scope=declared)
    return None


def _interface_only(declaration: str) -> tuple[tuple[str, str], ...]:
    """`VAR_INPUT` / `VAR_OUTPUT` / `VAR_IN_OUT` members, in order.

    Section 3.3's second sub-rule -- *"A nested FB instance is classified by its
    own interface"* -- is a statement about these three regions and not about
    the block's locals, which is why `FB_Sensor_Discrete` is inside the subset
    despite holding an `FB_Debounce` that carries a `TIME`.
    """
    masked = mask_comments_and_strings(declaration)
    lines = declaration.splitlines()
    masked_lines = masked.splitlines()
    kept: list[str] = []
    keeping = False
    for index, masked_line in enumerate(masked_lines):
        raw_line = lines[index] if index < len(lines) else ""
        if re.match(
            r"^[ \t]*VAR(_INPUT|_OUTPUT|_IN_OUT)\b", masked_line, re.IGNORECASE
        ):
            keeping = True
            kept.append(raw_line)
            continue
        if _VAR_CLOSE_RE.match(masked_line):
            if keeping:
                kept.append(raw_line)
            keeping = False
            continue
        if re.match(r"^[ \t]*VAR\b", masked_line, re.IGNORECASE):
            keeping = False
            continue
        if keeping:
            kept.append(raw_line)
    return tuple(
        (ident, type_text)
        for _, ident, type_text, _ in _declaration_units("\n".join(kept))
    )


# --------------------------------------------------------------------------
# Type resolution
# --------------------------------------------------------------------------


class _Resolver:
    """Rule A: what one *type* is worth, memoized and cycle-safe (D-9).

    A user FB is classified by its interface and a user function by its
    signature *and body*, both of which are recursive by construction, and two
    FBs holding instances of each other is legal ST. A type already being
    resolved resolves to `unresolved` rather than recursing.
    """

    def __init__(self, environment: TypeEnvironment) -> None:
        self._env = environment
        self._cache: dict[str, _Contribution] = {}
        self._active: set[str] = set()

    def unit(self, name: str) -> _Unit | None:
        return self._env.units.get(name.casefold())

    def is_enum_literal(self, name: str) -> bool:
        """Whether some enum in the environment declares `name` as a member.

        `Critical` and `Starting` are written bare, so an enum member is only
        recognisable by searching the enums -- there is nothing in the token
        itself to resolve.
        """
        folded = name.casefold()
        return any(
            unit.kind == "enum"
            and any(literal.casefold() == folded for literal in unit.literals)
            for unit in self._env.units.values()
        )

    def type_contribution(self, type_text: str) -> _Contribution:
        """What declaring something of type `type_text` costs."""
        text = _strip_initialiser(type_text)
        if not text:
            return _Contribution(False, "unresolved")

        array = _ARRAY_RE.match(text)
        if array is not None:
            element = self.type_contribution(array.group(1))
            if not element.in_subset:
                unit = self.unit(_head(array.group(1)))
                if unit is not None and unit.kind == "struct":
                    return _Contribution(False, "array-of-struct")
                return element
            return _Contribution(True, "array-bounded-int")

        head = _head(text).upper()
        if head in _ELEMENTARY:
            in_subset, reason = _ELEMENTARY[head]
            return _Contribution(in_subset, reason)
        if head in _UNNAMEABLE_TYPES:
            return _Contribution(False, "unresolved")
        if head in _TIMER_FBS:
            return _Contribution(True, "timer-abs")
        if head in _EDGE_FBS:
            return _Contribution(True, "edge-abs")
        return self._named(head)

    def _named(self, head: str) -> _Contribution:
        key = head.casefold()
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        if key in self._active:
            return _Contribution(False, "unresolved")
        unit = self.unit(head)
        if unit is None:
            return _Contribution(False, "unresolved")
        self._active.add(key)
        try:
            result = self._resolve_unit(unit)
        finally:
            self._active.discard(key)
        self._cache[key] = result
        return result

    def _resolve_unit(self, unit: _Unit) -> _Contribution:
        if unit.kind == "enum":
            return _Contribution(True, "enum")
        if unit.kind == "struct":
            # Section 3.3, first sub-rule, as stated: *"Struct member access is
            # IN; a whole-struct use is OUT."* Unconditional -- the sentence
            # explains itself by the members the corpus structs happen to
            # carry, but the rule it states does not test them, and every one
            # of the eight STRUCT-WHOLE rows in `survey.tsv` follows from the
            # rule rather than from the explanation.
            return _Contribution(False, "struct-whole")
        if unit.kind == "alias":
            return self.type_contribution(unit.return_type)
        if unit.kind == "function":
            return self._resolve_function(unit)
        if unit.kind in ("function_block", "program"):
            return self._resolve_block(unit)
        return _Contribution(False, "unresolved")

    def _resolve_block(self, unit: _Unit) -> _Contribution:
        parts = [self.type_contribution(t) for _, t in unit.members]
        if any(not p.in_subset for p in parts):
            return _Contribution(False, "nested-fb-out")
        candidates = [*parts, _Contribution(True, "nested-fb-in")]
        _, reason = _combine(candidates)
        return _Contribution(True, reason)

    def _resolve_function(self, unit: _Unit) -> _Contribution:
        parts = [self.type_contribution(unit.return_type)]
        parts += [self.type_contribution(t) for _, t in unit.members]
        if any(not p.in_subset for p in parts):
            return _Contribution(False, "user-fn-out")
        scope = _Scope(dict(unit.scope), unit.name, unit.return_type, self)
        for _, _, contributions in _statements(unit.body, 1):
            for contribution in _expression(contributions, scope):
                if not contribution.in_subset:
                    return _Contribution(False, "user-fn-out")
        return _Contribution(True, "user-fn-in")


def _head(type_text: str) -> str:
    match = _TYPE_HEAD_RE.match(type_text.strip())
    return match.group(1) if match is not None else ""


def _is_rooted_at(member_path: str, pou: str) -> bool:
    folded = member_path.casefold()
    root = pou.casefold()
    return folded == root or folded.startswith(root + ".")


# --------------------------------------------------------------------------
# Name resolution inside one POU
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class _Scope:
    """The identifiers one block's statements may mention."""

    variables: Mapping[str, str]
    owner: str
    return_type: str
    resolver: _Resolver

    def type_of(self, name: str) -> str | None:
        folded = name.casefold()
        for ident, type_text in self.variables.items():
            if ident.casefold() == folded:
                return type_text
        return None


def _local_scope(
    pou: str,
    blocks: Sequence[tuple[str, str, str, int]],
    environment: TypeEnvironment,
) -> dict[str, dict[str, str]]:
    """Per-member variable tables, block declarations first, environment after.

    A fixture's own `_decl.st` wins over the container's copy of the same POU
    where they differ, which they do: `eval/defects/` carries seeded variants.
    Where a fixture has no declaration file at all -- three of the twelve do --
    the environment is the only source there is, which is D-2 in one line.
    """
    per_member: dict[str, dict[str, str]] = {}
    for member_path, block_kind, text, _ in blocks:
        if block_kind != "declaration" or not _is_rooted_at(member_path, pou):
            continue
        table = per_member.setdefault(member_path.casefold(), {})
        for _, ident, type_text, _raw in _declaration_units(text):
            table.setdefault(ident, type_text)
    root = per_member.setdefault(pou.casefold(), {})
    env_unit = environment.units.get(pou.casefold())
    if env_unit is not None:
        for ident, type_text in env_unit.scope:
            root.setdefault(ident, type_text)
    for key, table in per_member.items():
        if key == pou.casefold():
            continue
        env_member = environment.units.get(key)
        if env_member is not None:
            for ident, type_text in env_member.scope:
                table.setdefault(ident, type_text)
        for ident, type_text in root.items():
            table.setdefault(ident, type_text)
    return per_member


def _scope_for(
    member_path: str,
    pou: str,
    local: Mapping[str, Mapping[str, str]],
    resolver: _Resolver,
) -> _Scope:
    table = dict(local.get(member_path.casefold(), {}))
    if member_path.casefold() != pou.casefold():
        table = {**dict(local.get(pou.casefold(), {})), **table}
    env_unit = resolver.unit(member_path)
    return_type = env_unit.return_type if env_unit is not None else ""
    if not return_type:
        own = resolver.unit(pou)
        if own is not None and member_path.casefold() == pou.casefold():
            return_type = own.return_type
    return _Scope(
        variables=table,
        owner=member_path.rsplit(".", 1)[-1],
        return_type=return_type,
        resolver=resolver,
    )


# --------------------------------------------------------------------------
# Statement enumeration -- SURVEY.md section 3.1's S unit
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


def _statements(text: str, start_line: int) -> list[tuple[int, str, str]]:
    """Split an implementation into `(line, original text, masked text)`.

    Section 3.1's S unit: a simple assignment, a function-block invocation,
    each condition tested in an `IF`/`ELSIF` chain, a `CASE ... OF` selector
    and a `FOR` header. Not units: `ELSE`, a `CASE` label on its own, an empty
    statement `;`, `END_IF`/`END_CASE`/`END_FOR`, blanks and comments.

    `WHILE`, `REPEAT ... UNTIL`, `RETURN`, `EXIT` and `CONTINUE` are not in
    section 3.1's list and are not in the corpus either, so no row of
    `survey.tsv` turns on them. They are enumerated here on the same reasoning
    that put `TP` beside `TON` and `TOF` (D-8): a `WHILE` header tests a
    condition exactly as an `IF` does, and leaving them out would be the silent
    skipping section 9.2 forbids rather than a faithful reading of a rule that
    simply never met one. Pinned by its own test.

    Anything else with content becomes a unit too, so that an unrecognised
    statement is *reported* -- classification then puts it outside the subset
    under `unresolved` -- rather than vanishing.
    """
    masked = mask_comments_and_strings(text)
    units: list[tuple[int, str, str]] = []

    def emit(begin: int, end: int) -> None:
        fragment = masked[begin:end]
        stripped = fragment.strip()
        if not stripped:
            return
        label = _CASE_LABEL_RE.match(fragment)
        if label is not None:
            begin += label.end()
            fragment = masked[begin:end]
        if not fragment.strip(" \t\r\n;"):
            # Section 3.1: an empty statement `;` is not a unit, and neither is
            # a `CASE` label standing on its own. `Holding, Faulted:` followed
            # by a bare `;` is both at once, and is the corpus's only instance.
            return
        lead = len(fragment) - len(fragment.lstrip())
        begin += lead
        end = begin + len(masked[begin:end].rstrip())
        if end <= begin:
            return
        line = start_line + masked.count("\n", 0, begin)
        units.append((line, _flatten(text[begin:end]), masked[begin:end]))

    position = 0
    pending = 0
    while position < len(masked):
        token = _STMT_TOKEN_RE.search(masked, position)
        if token is None:
            emit(pending, len(masked))
            break
        word = token.group(0).upper()
        if word == ";":
            emit(pending, token.end())
            position = pending = token.end()
            continue
        emit(pending, token.start())
        if word in ("IF", "ELSIF"):
            closer = _THEN_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            emit(token.start(), end)
        elif word == "CASE":
            closer = _OF_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            emit(token.start(), end)
        elif word in ("FOR", "WHILE"):
            closer = _DO_RE.search(masked, token.end())
            end = closer.end() if closer is not None else len(masked)
            emit(token.start(), end)
        elif word == "UNTIL":
            closer = _END_REPEAT_RE.search(masked, token.end())
            end = closer.start() if closer is not None else len(masked)
            emit(token.start(), end)
        elif word in ("RETURN", "EXIT", "CONTINUE"):
            emit(token.start(), token.end())
            end = token.end()
        else:
            end = token.end()
        position = pending = max(end, token.end())
    return units


def _flatten(text: str) -> str:
    """One line, so a construct reads the way `survey.tsv` writes it."""
    return re.sub(r"\s+", " ", text).strip()


# --------------------------------------------------------------------------
# Expression classification -- Rule B
# --------------------------------------------------------------------------

_BASE_NUMBER_RE = re.compile(r"\d+#[0-9A-Fa-f_]+")
_TYPED_LITERAL_RE = re.compile(r"([A-Za-z_]\w*)#[0-9A-Za-z_.:\-]+")
_NUMBER_RE = re.compile(r"\d[\w.]*")
_NAME_RE = re.compile(r"[A-Za-z_]\w*")
_TIME_PREFIXES = frozenset({"T", "TIME", "LT", "LTIME"})


def _expression(masked: str, scope: _Scope) -> list[_Contribution]:
    """Every operand's contribution, in order.

    Named-argument labels (`bIn :=`, `PT :=`, `Out =>`) are the *callee's*
    formal parameters and are skipped: resolving them in the caller's namespace
    would report `unresolved` for every well-formed call in the corpus. Only
    *inside* a parenthesis, though -- at depth zero the same shape is an
    assignment's target, and skipping that loses the one operand that decides
    `F_EngUnits := 'degC';`.

    String literals were blanked by the mask before this function saw them, so a
    string reaches a verdict through the declared type of what it is assigned
    to -- `STRING(16)` -- and never through the literal itself. Every `STRING`
    row in `survey.tsv` is reached that way.
    """
    contributions: list[_Contribution] = []
    position = 0
    depth = 0
    length = len(masked)
    while position < length:
        char = masked[position]
        if char.isspace():
            position += 1
            continue
        if char == "(":
            depth += 1
            position += 1
            continue
        if char == ")":
            depth = max(0, depth - 1)
            position += 1
            continue
        base = _BASE_NUMBER_RE.match(masked, position)
        if base is not None:
            contributions.append(_Contribution(True, "bounded-int"))
            position = base.end()
            continue
        typed = _TYPED_LITERAL_RE.match(masked, position)
        if typed is not None:
            contributions.append(_literal_of_type(typed.group(1), scope))
            position = typed.end()
            continue
        number = _NUMBER_RE.match(masked, position)
        if number is not None:
            token = number.group(0)
            if "." in token or "e" in token.lower():
                contributions.append(_Contribution(False, "real"))
            else:
                contributions.append(_Contribution(True, "bounded-int"))
            position = number.end()
            continue
        name = _NAME_RE.match(masked, position)
        if name is None:
            position += 1
            continue
        path, after = _read_path(masked, position)
        label = re.match(r"\s*(?::=|=>)", masked[after:])
        if depth > 0 and label is not None and len(path) == 1 and not path[0][1]:
            position = after + label.end()
            continue
        for index_text in _index_expressions(path):
            contributions.extend(_expression(index_text, scope))
        contribution = _path_contribution(path, masked, after, scope)
        if contribution is not None:
            contributions.append(contribution)
        position = after
    return contributions


def _literal_of_type(prefix: str, scope: _Scope) -> _Contribution:
    upper = prefix.upper()
    if upper in _TIME_PREFIXES:
        return _Contribution(True, "timer-abs")
    if upper in _ELEMENTARY:
        in_subset, reason = _ELEMENTARY[upper]
        return _Contribution(in_subset, reason)
    if upper in _UNNAMEABLE_TYPES or upper in ("D", "DT", "TOD"):
        return _Contribution(False, "unresolved")
    return scope.resolver.type_contribution(prefix)


def _read_path(masked: str, start: int) -> tuple[list[tuple[str, str]], int]:
    """Read `a.b[c].d` as `[("a", ""), ("b", "c"), ("d", "")]`."""
    path: list[tuple[str, str]] = []
    position = start
    while True:
        name = _NAME_RE.match(masked, position)
        if name is None:
            break
        position = name.end()
        index = ""
        while position < len(masked) and masked[position] in " \t":
            position += 1
        if position < len(masked) and masked[position] == "[":
            depth = 0
            begin = position + 1
            while position < len(masked):
                if masked[position] == "[":
                    depth += 1
                elif masked[position] == "]":
                    depth -= 1
                    if depth == 0:
                        break
                position += 1
            index = masked[begin:position]
            position += 1
        path.append((name.group(0), index))
        look = position
        while look < len(masked) and masked[look] in " \t":
            look += 1
        if look < len(masked) and masked[look] == "." and not masked[
            look + 1 : look + 2
        ].isdigit():
            position = look + 1
            continue
        break
    return path, position


def _index_expressions(path: Sequence[tuple[str, str]]) -> list[str]:
    return [index for _, index in path if index.strip()]


def _path_contribution(
    path: Sequence[tuple[str, str]],
    masked: str,
    after: int,
    scope: _Scope,
) -> _Contribution | None:
    """What one qualified name is worth in this scope."""
    head, head_index = path[0]
    upper = head.upper()
    if len(path) == 1 and upper in _RESERVED:
        return _Contribution(True, "bool") if upper in ("TRUE", "FALSE") else None
    if len(path) == 1 and upper in _TRANSPARENT_FUNCTIONS:
        return None

    # The declared name is looked up *before* the `(` is read, because
    # `rtrigAck(CLK := ...)` and `F_Crc16(aData := ...)` are the same shape on
    # the page and different things underneath: the first invokes an instance
    # this POU declares, the second calls a function it does not. Reading the
    # parenthesis first makes every FB invocation in the corpus an unknown
    # function.
    type_text = scope.type_of(head)
    if type_text is None and head.casefold() == scope.owner.casefold():
        type_text = scope.return_type
    if type_text is None:
        unit = scope.resolver.unit(head)
        if unit is not None and unit.kind == "gvl":
            return _member_chain(unit, path[1:], scope, gvl=True)
        if unit is not None and unit.kind == "enum":
            if len(path) == 1:
                return _Contribution(True, "enum")
            # `E_State.Run` is in the subset; `E_State.Bogus` is not (`0169`
            # decision 6, P16M9-04's second half). Before it this arm answered
            # `enum` for ANY dotted path whose head is an enum without reading
            # the member, and the translator then dropped the write with the
            # classifier vouching for it.
            member, member_index = path[1]
            literals = {literal.casefold() for literal in unit.literals}
            if (
                len(path) == 2
                and not member_index.strip()
                and member.casefold() in literals
            ):
                return _Contribution(True, "enum")
            return _Contribution(False, "unresolved")
        if scope.resolver.is_enum_literal(head):
            return _Contribution(True, "enum")
        if _is_call(masked, after):
            return _call_contribution(head, scope)
        return _Contribution(False, "unresolved")

    if head_index:
        element = _element_of(type_text)
        if element is None:
            return _Contribution(False, "unresolved")
        type_text = element
    if len(path) == 1:
        if _is_call(masked, after):
            return _instance_contribution(type_text, scope)
        return scope.resolver.type_contribution(type_text)
    return _qualified(type_text, path[1:], scope)


def _is_call(masked: str, after: int) -> bool:
    rest = masked[after:]
    stripped = rest.lstrip()
    return stripped.startswith("(")


def _call_contribution(name: str, scope: _Scope) -> _Contribution:
    """A bare `Name(...)` that is not an instance this POU declares.

    A **user function** is section 3.3's third sub-rule: inside the subset only
    if its own signature *and body* are, which is why `F_Crc16` is inside and
    `F_Clamp` is not.

    A **PROGRAM** invoked by name -- `PRG_Capper();` in `MAIN` -- is covered by
    neither of section 3.3's callee rules. It is not "a nested FB instance", so
    the interface rule does not reach it, and the corpus's programs declare no
    interface at all, so applying that rule anyway would return *inside the
    subset* for every one of them without having read a line of their bodies.
    It is not "a user function call" either. The spike's rule set is silent
    because the twelve fixtures contain no such call, so this reports
    `unresolved` -- D-2's *never silently in* -- rather than inventing a
    sixteenth rule to go with the sixteenth code. Nothing is lost by it: every
    program is classified in its own right, so its out-of-subset constructs are
    enumerated where they live, and whether the call can be inlined or
    abstracted is `P14-D`'s decision by D-1.
    """
    unit = scope.resolver.unit(name)
    if unit is None:
        return _Contribution(False, "unresolved")
    if unit.kind == "program":
        return _Contribution(False, "unresolved")
    resolved = scope.resolver.type_contribution(name)
    if unit.kind == "function":
        return _Contribution(
            resolved.in_subset, "user-fn-in" if resolved.in_subset else "user-fn-out"
        )
    return resolved


def _instance_contribution(type_text: str, scope: _Scope) -> _Contribution:
    """An instance being *invoked*: `tonTripDelay(...)`, `fbSensor(...)`."""
    return scope.resolver.type_contribution(type_text)


def _element_of(type_text: str) -> str | None:
    array = _ARRAY_RE.match(_strip_initialiser(type_text))
    return array.group(1) if array is not None else None


def _qualified(
    type_text: str, rest: Sequence[tuple[str, str]], scope: _Scope
) -> _Contribution:
    """`stCmd.bRun`, `fbVfd.stStatus.bFault`, `rtrigIn.Q`.

    Section 3.3, first sub-rule: reading one member out of a struct is inside
    the subset because flattening it is mechanical, which is why a BOOL member
    of an out-of-subset struct still reports `struct-member` and only a member
    whose *own* type is outside reports that type's reason. A member of a
    standard timer or edge instance reports the abstraction that supplies it --
    `rtrigIn.Q` exists only because `R_TRIG` is abstracted -- while a member of
    a user FB reports the member's own type, because it is a real declared
    output and the instance's own verdict was already recorded where it was
    declared.
    """
    head = _head(_strip_initialiser(type_text)).upper()
    if head in _TIMER_FBS:
        return _Contribution(True, "timer-abs")
    if head in _EDGE_FBS:
        return _Contribution(True, "edge-abs")
    unit = scope.resolver.unit(head)
    if unit is None:
        return _Contribution(False, "unresolved")
    return _member_chain(unit, rest, scope, gvl=unit.kind == "gvl")


def _member_chain(
    unit: _Unit,
    rest: Sequence[tuple[str, str]],
    scope: _Scope,
    *,
    gvl: bool,
) -> _Contribution:
    if not rest:
        return scope.resolver.type_contribution(unit.name)
    name, index = rest[0]
    member_type: str | None = None
    for ident, type_text in unit.members:
        if ident.casefold() == name.casefold():
            member_type = type_text
            break
    if member_type is None:
        return _Contribution(False, "unresolved")
    if index:
        element = _element_of(member_type)
        if element is None:
            return _Contribution(False, "unresolved")
        array = scope.resolver.type_contribution(member_type)
        if not array.in_subset:
            return array
        member_type = element
    if len(rest) > 1:
        return _qualified(member_type, rest[1:], scope)
    resolved = scope.resolver.type_contribution(member_type)
    if gvl:
        return resolved
    if unit.kind == "struct" and resolved.in_subset:
        return _Contribution(True, "struct-member")
    return resolved


# --------------------------------------------------------------------------
# Block classification
# --------------------------------------------------------------------------


def _classify_declaration_block(
    member_path: str,
    text: str,
    start_line: int,
    resolver: _Resolver,
) -> list[ConstructVerdict]:
    verdicts: list[ConstructVerdict] = []
    for line, _ident, type_text, raw in _declaration_units(text):
        contribution = resolver.type_contribution(type_text)
        verdicts.append(
            ConstructVerdict(
                kind="declaration",
                member_path=member_path,
                text=_flatten(raw),
                line=start_line + line - 1,
                in_subset=contribution.in_subset,
                reason=contribution.reason,
            )
        )
    return verdicts


def _classify_implementation_block(
    member_path: str,
    text: str,
    start_line: int,
    local: Mapping[str, Mapping[str, str]],
    resolver: _Resolver,
) -> list[ConstructVerdict]:
    root = member_path.split(".")[0]
    scope = _scope_for(member_path, root, local, resolver)
    verdicts: list[ConstructVerdict] = []
    for line, original, masked in _statements(text, start_line):
        contributions = _expression(masked, scope)
        in_subset, reason = _combine(contributions)
        verdicts.append(
            ConstructVerdict(
                kind="statement",
                member_path=member_path,
                text=original,
                line=line,
                in_subset=in_subset,
                reason=reason,
            )
        )
    return verdicts
