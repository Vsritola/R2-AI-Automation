"""What the verifiable-subset classifier promises, and what it must never grow.

Block `P14-C`, under `0107` decision 1. Four of these tests exist because a
later session could undo the block's whole point without breaking anything
else:

1. **The public surface is enumerated, both ways.** D-5 froze seven names.
   Growing that set has to cost an edit here rather than nothing.
2. **There is no aggregate and no fraction, asserted structurally.** D-1 says
   the module reports facts and does not rule a POU in or out, and E2 says the
   check must run over names and field *types* -- never a search of the source
   for `percent` or `fraction`, because the module's own docstring explains at
   length why there is no percentage and would satisfy such a search on the day
   it was written. That is the shape of the token census a document's own prose
   corrupted at `P14-A`, and again inside `P14-B`'s source.
3. **The environment is load-bearing in both directions** (D-2). The same POU
   classified against nothing must report `unresolved`, and against the project
   must report the spike's own reasons. F3's two derivations -- each of which
   needs a *different file* -- are pinned by name.
4. **A method body is classified, not dropped** (D-7), and a cycle terminates
   (D-9).

What is deliberately **not** asserted here: any agreement count against
`survey.tsv`. D-3 says agreement is *reported, never asserted*, because
`SURVEY.md` section 2 says of its own rule "It is a reading, and a reader may
disagree with it" -- so a test demanding exact agreement would halt a block over
a judgement call. The row-by-row comparison and its numbers live in
`docs/verification/evidence/v2-p14c-subset-classifier.txt`. What *is* asserted
below is that the two populations are the same set of files (E5), because a
comparison over the wrong population would report agreement that means nothing
and nothing downstream would notice.
"""

from __future__ import annotations

import csv
import inspect
from dataclasses import fields
from pathlib import Path

import pytest

from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.verification import smv, subset
from backend.app.verification.subset import (
    ConstructVerdict,
    POUClassification,
    TypeEnvironment,
    build_environment,
    classify_pou,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFECTS_DIR = REPO_ROOT / "eval" / "defects"
CORPUS_DIR = REPO_ROOT / "testdata" / "project" / "PlantLine" / "PlantLine_PLC"
SURVEY_TSV = REPO_ROOT / "docs" / "spikes" / "p13k-smv" / "survey.tsv"

CONTAINER_SUFFIXES = (".tcpou", ".tcdut", ".tcgvl")

#: D-5's frozen public surface, spelled out so that adding a name fails here
#: first.
#:
#: **Opened from seven to ten by block `P14-D`, in the open.** `P14-C` froze it
#: at seven precisely so a later addition would have to edit this list rather
#: than slip in, and `P14-D` D-4 is that edit, made in the same commit as the
#: three additions and with this test renamed to state the new count. The three
#: are what the ST-to-SMV translator needs from the classifier and nothing
#: more: `declared_types` and `UnitView` for type resolution -- a translator
#: cannot emit an SMV enumeration without the member names -- and `statements`
#: for unit enumeration with the line numbers that match an abstraction back to
#: a classifier verdict. `UnitView` deliberately drops `_Unit`'s `body`: the
#: translator is handed the same `(name, declaration, implementation)` iterable
#: `build_environment` was, so it already holds every callee's text.
PUBLIC_SURFACE = {
    "ConstructKind",
    "SubsetReason",
    "ConstructVerdict",
    "POUClassification",
    "TypeEnvironment",
    "build_environment",
    "classify_pou",
    "UnitView",
    "declared_types",
    "statements",
}

#: `TypeEnvironment`'s public methods, enumerated because `__all__` alone is
#: blind to a method added to an already-public type: `unit()` arrived with
#: `P14-D` and would have passed the name check above without appearing in it.
TYPE_ENVIRONMENT_METHODS = {"describes", "unit"}

#: Everything else the module binds at module level is an import. Enumerated
#: rather than filtered, because every filter that tried to tell "defined here"
#: from "imported here" got one of the two `Literal` aliases wrong: a
#: `Literal[...]` reports `typing` as its `__module__`, so a rule keyed on that
#: silently drops `ConstructKind` and `SubsetReason` out of the very set this
#: test exists to pin.
MODULE_LEVEL_IMPORTS = {
    "annotations",
    "re",
    "Iterable",
    "Mapping",
    "Sequence",
    "dataclass",
    "field",
    "Literal",
    "mask_comments_and_strings",
}


def _container_units() -> list[tuple[str, str, str]]:
    """`(member_path, declaration, implementation)` for the whole corpus.

    Public API only (**F8**): `unwrap()` returns the extracted text and a
    `LineMap` whose blocks carry `member_path`, `extracted_start_line` and
    `extracted_line_count`, which is everything needed to slice per-member text
    back out. No private import and no parser change.
    """
    units: list[tuple[str, str, str]] = []
    for path in sorted(CORPUS_DIR.rglob("*")):
        if path.suffix.lower() not in CONTAINER_SUFFIXES:
            continue
        result = unwrap(path)
        assert result.line_map is not None, path
        lines = result.extracted_text.splitlines()
        by_member: dict[str, dict[str, str]] = {}
        for block in result.line_map.blocks:
            start = block.extracted_start_line - 1
            by_member.setdefault(block.member_path, {})[block.block_kind.value] = (
                "\n".join(lines[start : start + block.extracted_line_count])
            )
        for member_path, kinds in by_member.items():
            units.append(
                (
                    member_path,
                    kinds.get("declaration", ""),
                    kinds.get("implementation", ""),
                )
            )
    return units


@pytest.fixture(scope="module")
def project_environment() -> TypeEnvironment:
    return build_environment(_container_units())


@pytest.fixture(scope="module")
def fixture_blocks() -> dict[str, list[tuple[str, str, str, int]]]:
    """Each defect fixture's flat `.st` text, keyed by fixture directory name.

    The member path a file belongs to is derived, not tabulated: a stem with
    its `_decl`/`_impl` suffix removed, case-folded, matches exactly one corpus
    member path with its dots replaced by underscores. `fb_pid_reset_impl.st`
    resolves to `FB_Pid.Reset` that way, which is how the fixture's bare
    `Reset := TRUE;` finds the `METHOD Reset : BOOL` header it has no copy of.
    """
    members = {
        name.casefold().replace(".", "_"): name for name, _, _ in _container_units()
    }
    out: dict[str, list[tuple[str, str, str, int]]] = {}
    for directory in sorted(DEFECTS_DIR.iterdir()):
        if not directory.is_dir():
            continue
        blocks: list[tuple[str, str, str, int]] = []
        for path in sorted(directory.glob("*.st")):
            stem = path.stem
            kind = "declaration" if stem.endswith("_decl") else "implementation"
            for suffix in ("_decl", "_impl"):
                if stem.endswith(suffix):
                    stem = stem[: -len(suffix)]
            blocks.append(
                (
                    members[stem.casefold()],
                    kind,
                    path.read_text(encoding="utf-8"),
                    1,
                )
            )
        out[directory.name] = blocks
    return out


def _classify_fixture(
    name: str,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
    environment: TypeEnvironment,
) -> POUClassification:
    blocks = fixture_blocks[name]
    return classify_pou(blocks[0][0].split(".")[0], blocks, environment=environment)


# --------------------------------------------------------------------------
# E1 -- the frozen public surface
# --------------------------------------------------------------------------


def test_public_surface_is_exactly_the_ten_names_p14d_opened_it_to() -> None:
    assert set(subset.__all__) == PUBLIC_SURFACE
    assert len(subset.__all__) == len(PUBLIC_SURFACE), "__all__ has a duplicate"
    assert len(PUBLIC_SURFACE) == 10
    bound = {name for name in vars(subset) if not name.startswith("_")}
    assert bound == PUBLIC_SURFACE | MODULE_LEVEL_IMPORTS


def test_type_environments_public_methods_are_enumerated_too() -> None:
    """`__all__` cannot see a method added to a type that is already public."""
    methods = {
        name
        for name, value in vars(subset.TypeEnvironment).items()
        if not name.startswith("_") and callable(value)
    }
    assert methods == TYPE_ENVIRONMENT_METHODS


def test_public_surface_exports_are_all_importable() -> None:
    for name in PUBLIC_SURFACE:
        assert getattr(subset, name, None) is not None, name


# --------------------------------------------------------------------------
# E2 -- no per-POU verdict, no fraction, asserted structurally
# --------------------------------------------------------------------------


def test_no_project_aggregate_in_the_public_surface() -> None:
    """Four public callables, and not one of them returns a set of POUs.

    With the surface frozen at ten names and exactly four of them callable,
    "nothing here aggregates across POUs" is checkable by reading those four
    return annotations rather than by trusting prose. `P14-D`'s two additions
    are named here as well as counted: `declared_types` answers for **one** POU
    -- it takes a `pou` argument and keys its result by that POU's own member
    paths -- and `statements` answers for one block of text.
    """
    # `inspect.isfunction`, not `callable`: a `Literal[...]` alias is callable
    # too, so `callable` reports `ConstructKind` and `SubsetReason` as public
    # entry points and the assertion says nothing about what returns what.
    callables = {
        name for name in subset.__all__ if inspect.isfunction(getattr(subset, name))
    }
    assert callables == {
        "build_environment",
        "classify_pou",
        "declared_types",
        "statements",
    }
    assert classify_pou.__annotations__["return"] == "POUClassification"
    assert build_environment.__annotations__["return"] == "TypeEnvironment"
    assert subset.declared_types.__annotations__["return"] == "dict[str, dict[str, str]]"
    assert subset.statements.__annotations__["return"] == "list[tuple[int, str, str]]"
    assert "pou" in subset.declared_types.__annotations__


def test_no_project_aggregate_in_the_result_types() -> None:
    """The two result types carry exactly D-5's fields, and no verdict flag.

    A per-POU verdict would have to live in one of these two field sets, and a
    coverage fraction would have to be a float in one of them. Both are checked
    by name and by value, so neither can arrive without editing this test.
    """
    assert [f.name for f in fields(ConstructVerdict)] == [
        "kind",
        "member_path",
        "text",
        "line",
        "in_subset",
        "reason",
    ]
    assert [f.name for f in fields(POUClassification)] == ["pou", "constructs"]
    derived = {
        name
        for name, value in vars(POUClassification).items()
        if isinstance(value, property)
    }
    assert derived == {"in_count", "out_count", "out_of_subset"}


def test_no_float_reaches_a_result_value(
    project_environment: TypeEnvironment,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """A coverage fraction would have to be a float. None is ever produced.

    Run over a real classification rather than over the class, because a field
    annotated `int` that returned a ratio would pass a reading of the
    annotations and fail here.
    """
    for name in fixture_blocks:
        classification = _classify_fixture(name, fixture_blocks, project_environment)
        values = [
            classification.in_count,
            classification.out_count,
            len(classification.out_of_subset),
        ]
        for construct in classification.constructs:
            values.extend(getattr(construct, f.name) for f in fields(construct))
        assert not any(isinstance(value, float) for value in values)
        # The counts are of this POU's own constructs and account for all of
        # them -- there is nothing else for them to be a fraction of.
        assert classification.in_count + classification.out_count == len(
            classification.constructs
        )


def test_a_pou_carries_no_verdict_of_its_own(
    project_environment: TypeEnvironment,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """`conveyor-trip-delay-slows-estop` is the reason D-1 reads as it does.

    **F6**: the one POU the spike actually proved has 3 of its 12 constructs
    outside the subset, and NuSMV returned its seeded defect as a two-state
    counterexample regardless. If this module ever grows something that turns
    those two numbers into a single answer, this POU is the one it would answer
    wrongly.
    """
    classification = _classify_fixture(
        "conveyor-trip-delay-slows-estop", fixture_blocks, project_environment
    )
    assert classification.in_count == 9
    assert classification.out_count == 3
    assert not hasattr(classification, "verifiable")
    assert {c.reason for c in classification.out_of_subset} == {
        "real",
        "nested-fb-out",
    }


# --------------------------------------------------------------------------
# E3 -- the environment, in both directions (D-2)
# --------------------------------------------------------------------------


def test_environment_empty_makes_every_user_type_unresolved(
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """Nothing resolvable, nothing silently inside the subset.

    Elementary types and the standard timer and edge blocks still answer -- the
    module knows those itself -- so what is left reports `unresolved`, which is
    exactly the distinction D-2 asks for.
    """
    classification = _classify_fixture(
        "conveyor-trip-delay-slows-estop", fixture_blocks, TypeEnvironment()
    )
    by_text = {c.text: c for c in classification.constructs}
    for text in (
        "fbVfd : FB_Vfd;",
        "fbSensor : FB_Sensor_Discrete;",
        "fbInterlock : FB_Interlock;",
    ):
        assert by_text[text].reason == "unresolved"
        assert not by_text[text].in_subset
    # Not everything degrades: these three need no environment at all.
    assert by_text["bRun : BOOL;"].reason == "bool"
    assert by_text["rSpeed : REAL;"].reason == "real"
    assert by_text["tonTripDelay : TON;"].reason == "timer-abs"


def test_environment_project_recovers_the_spike_reasons(
    project_environment: TypeEnvironment,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """The same POU, the same text, the environment the only difference."""
    classification = _classify_fixture(
        "conveyor-trip-delay-slows-estop", fixture_blocks, project_environment
    )
    by_text = {c.text: c for c in classification.constructs}
    assert by_text["fbVfd : FB_Vfd;"].reason == "nested-fb-out"
    assert by_text["fbSensor : FB_Sensor_Discrete;"].reason == "nested-fb-in"
    assert by_text["fbInterlock : FB_Interlock;"].reason == "nested-fb-in"
    assert not any(c.reason == "unresolved" for c in classification.constructs)


def test_environment_timer_verdict_comes_from_another_file(
    project_environment: TypeEnvironment,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """**F3**, first half, and the reason D-2 had no alternative.

    `fbDebounce(bIn := ..., tDebounce := T#250S);` is inside the subset under
    the timer abstraction, and the fact that makes it a timer -- `tonDebounce :
    TON` -- is in `FB_Debounce.TcPOU`. Nothing in `eval/defects/` says it. This
    fixture carries no declaration file at all (**F4**), so its variables come
    from the project too.
    """
    classification = _classify_fixture(
        "cylinder-clamp-debounce-units", fixture_blocks, project_environment
    )
    by_text = {c.text: c for c in classification.constructs}
    call = by_text["fbDebounce(bIn := GVL_Io.xCapperSensor, tDebounce := T#250S);"]
    assert call.in_subset
    assert call.reason == "timer-abs"


def test_environment_return_type_verdict_comes_from_another_file(
    project_environment: TypeEnvironment,
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """**F3**, second half: `F_Clamp` is outside the subset on `REAL`.

    `FUNCTION F_Clamp : REAL` is in `F_Clamp.TcPOU`; the fixture is seven lines
    of body with no header. Without the project the body's own name does not
    even have a type.
    """
    classification = _classify_fixture(
        "clean-clamp-inverted-limits", fixture_blocks, project_environment
    )
    assert classification.out_count == len(classification.constructs)
    assert {c.reason for c in classification.constructs} == {"real"}


# --------------------------------------------------------------------------
# E5 -- the corpus cross-check, in both directions
# --------------------------------------------------------------------------


def test_cross_check_survey_and_disk_name_the_same_files() -> None:
    """`survey_stats.py`'s own discipline, applied to the comparison's input.

    A file the spike classified that has since been renamed, or a fixture file
    added since, would silently shrink or pad the population the evidence
    compares over. Neither direction is allowed to drift.
    """
    on_disk = {
        (directory.name, path.name)
        for directory in DEFECTS_DIR.iterdir()
        if directory.is_dir()
        for path in directory.glob("*.st")
    }
    with SURVEY_TSV.open(encoding="utf-8", newline="") as handle:
        in_survey = {
            (row["fixture"], row["file"]) for row in csv.DictReader(handle, delimiter="\t")
        }
    assert in_survey - on_disk == set()
    assert on_disk - in_survey == set()


def test_cross_check_every_fixture_file_resolves_to_a_corpus_member(
    fixture_blocks: dict[str, list[tuple[str, str, str, int]]],
) -> None:
    """The comparison's file-to-member mapping is total, not best-effort.

    A `KeyError` in the fixture above would already have failed the run; this
    states the property that failure would be about, and pins the one case that
    is not a plain POU name.
    """
    assert len(fixture_blocks) == 12
    resolved = {member for blocks in fixture_blocks.values() for member, _, _, _ in blocks}
    assert "FB_Pid.Reset" in resolved


# --------------------------------------------------------------------------
# D-7 -- a POU's methods, actions and property accessors are classified
# --------------------------------------------------------------------------


def test_method_and_property_bodies_are_classified_not_dropped(
    project_environment: TypeEnvironment,
) -> None:
    """`FB_Pid` from its container: a `METHOD` plus a `Get`/`Set` pair.

    Dropping a member body would be the silent skipping section 9.2 forbids in
    as many words, and a method's body is part of the behaviour `P14-D` has to
    translate. Per D-3 this container reading is kept out of the comparison
    against `survey.tsv`: `eval/defects/` is flat text with no members at all
    (**F9**), so the two populations are not the same constructs.
    """
    path = CORPUS_DIR / "POUs" / "Control" / "FB_Pid.TcPOU"
    result = unwrap(path)
    assert result.line_map is not None
    lines = result.extracted_text.splitlines()
    blocks = [
        (
            block.member_path,
            block.block_kind.value,
            "\n".join(
                lines[
                    block.extracted_start_line - 1 : block.extracted_start_line
                    - 1
                    + block.extracted_line_count
                ]
            ),
            block.extracted_start_line,
        )
        for block in result.line_map.blocks
    ]
    classification = classify_pou("FB_Pid", blocks, environment=project_environment)
    members = {c.member_path for c in classification.constructs}
    assert members == {
        "FB_Pid",
        "FB_Pid.Reset",
        "FB_Pid.Gain.Get",
        "FB_Pid.Gain.Set",
    }
    reset = [c for c in classification.constructs if c.member_path == "FB_Pid.Reset"]
    assert [c.text for c in reset] == ["rIntegral := 0.0;", "Reset := TRUE;"]
    # `Reset := TRUE;` is inside the subset because the METHOD header says the
    # return is BOOL -- the member's own declaration block, not the POU's.
    assert reset[1].in_subset and reset[1].reason == "bool"
    assert not reset[0].in_subset and reset[0].reason == "real"
    # Every construct's line is the extracted-text line it really sits on, so a
    # caller can hand it to `LineMap` unchanged.
    assert reset[1].line == 22
    assert lines[reset[1].line - 1].strip() == "Reset := TRUE;"


def test_blocks_rooted_at_another_pou_are_ignored(
    project_environment: TypeEnvironment,
) -> None:
    """A caller may pass a whole container's blocks; only this POU's count."""
    blocks = [
        ("FB_Pid", "implementation", "rError := rSetpoint - rFeedback;", 1),
        ("FB_Other", "implementation", "bSomething := TRUE;", 1),
        ("FB_PidSomethingElse", "implementation", "bSomething := TRUE;", 1),
    ]
    classification = classify_pou("FB_Pid", blocks, environment=project_environment)
    assert {c.member_path for c in classification.constructs} == {"FB_Pid"}


# --------------------------------------------------------------------------
# D-9 -- type resolution terminates on a cycle
# --------------------------------------------------------------------------


def test_mutually_referencing_function_blocks_terminate() -> None:
    """Two FBs holding each other in their interfaces is legal ST.

    Pinned on a synthetic pair rather than on the corpus happening to lack one:
    D-2's rules are recursive by construction, so the corpus not containing a
    cycle today is not a property anything maintains.
    """
    environment = build_environment(
        [
            (
                "FB_Alpha",
                "FUNCTION_BLOCK FB_Alpha\nVAR_IN_OUT\n\tpeer : FB_Beta;\nEND_VAR",
                "",
            ),
            (
                "FB_Beta",
                "FUNCTION_BLOCK FB_Beta\nVAR_IN_OUT\n\tpeer : FB_Alpha;\nEND_VAR",
                "",
            ),
        ]
    )
    classification = classify_pou(
        "FB_Caller",
        [
            (
                "FB_Caller",
                "declaration",
                "FUNCTION_BLOCK FB_Caller\nVAR\n\tfbPeer : FB_Alpha;\nEND_VAR",
                1,
            )
        ],
        environment=environment,
    )
    assert len(classification.constructs) == 1
    assert not classification.constructs[0].in_subset
    assert classification.constructs[0].reason == "nested-fb-out"


def test_a_self_referencing_function_terminates() -> None:
    """A recursive user function: section 3.3 checks the body, so it recurses."""
    environment = build_environment(
        [
            (
                "F_Loop",
                "FUNCTION F_Loop : INT\nVAR_INPUT\n\tn : INT;\nEND_VAR",
                "F_Loop := F_Loop(n := n - 1);",
            )
        ]
    )
    classification = classify_pou(
        "FB_Caller",
        [("FB_Caller", "implementation", "nOut := F_Loop(n := 3);", 1)],
        environment=environment,
    )
    assert len(classification.constructs) == 1


# --------------------------------------------------------------------------
# Section 3.1 -- the unit rule
# --------------------------------------------------------------------------


def test_unit_rule_counts_each_condition_and_skips_the_rest() -> None:
    """Section 3.1, restated as an assertion over one synthetic block.

    Units: an assignment, an invocation, **each** condition of an `IF`/`ELSIF`
    chain, a `CASE ... OF` selector, a `FOR` header. Not units: `ELSE`, a
    `CASE` label on its own, an empty statement `;`, `END_IF`/`END_CASE`/
    `END_FOR`, blanks and comments.
    """
    body = "\n".join(
        [
            "(* a comment, and a ; inside it *)",
            "bOut := TRUE;",
            "",
            "IF bA THEN",
            "\tbOut := FALSE;",
            "ELSIF bB THEN",
            "\tbOut := TRUE;",
            "ELSE",
            "\tbOut := FALSE;",
            "END_IF",
            "CASE nSel OF",
            "\t0:",
            "\t\tbOut := TRUE;",
            "\t1, 2:",
            "\t\t;",
            "END_CASE",
            "FOR nI := 1 TO 4 DO",
            "\tbOut := FALSE;",
            "END_FOR",
            "// a trailing line comment",
        ]
    )
    classification = classify_pou(
        "FB_Units",
        [("FB_Units", "implementation", body, 1)],
        environment=TypeEnvironment(),
    )
    assert [c.text for c in classification.constructs] == [
        "bOut := TRUE;",
        "IF bA THEN",
        "bOut := FALSE;",
        "ELSIF bB THEN",
        "bOut := TRUE;",
        "bOut := FALSE;",
        "CASE nSel OF",
        "bOut := TRUE;",
        "FOR nI := 1 TO 4 DO",
        "bOut := FALSE;",
    ]
    assert all(c.kind == "statement" for c in classification.constructs)
    # Line numbers address the original text, comments and blanks included.
    assert classification.constructs[1].line == 4
    assert body.splitlines()[3] == "IF bA THEN"


def test_a_negative_case_label_is_stripped_as_a_label() -> None:
    """The unit rule's label grammar is shared with `smv.py`'s branch pass,
    and P15R-E gave both the sign (P15E-03). `-1:` strips as a label and its
    statement is a unit of its own, instead of the whole fragment
    `-1: bOut := TRUE;` standing as one unparseable unit.
    """
    body = "\n".join(
        [
            "CASE nSel OF",
            "\t-1:",
            "\t\tbOut := TRUE;",
            "\t0:",
            "\t\tbOut := FALSE;",
            "END_CASE",
        ]
    )
    classification = classify_pou(
        "FB_Signed",
        [("FB_Signed", "implementation", body, 1)],
        environment=TypeEnvironment(),
    )
    assert [c.text for c in classification.constructs] == [
        "CASE nSel OF",
        "bOut := TRUE;",
        "bOut := FALSE;",
    ]


_E_STATE_UNITS = [
    (
        "E_State",
        "TYPE E_State :\n(\n\tInit := 0,\n\tIdle := 1,\n\tRun := 2\n);\nEND_TYPE\n",
        "",
    ),
    (
        "FB_Enum",
        "FUNCTION_BLOCK FB_Enum\nVAR_OUTPUT\n\tbMotor : BOOL;\nEND_VAR\n"
        "VAR\n\teState : E_State;\nEND_VAR\n",
        "",
    ),
]


def _classify_enum_body(body: str) -> POUClassification:
    declaration = _E_STATE_UNITS[1][1]
    return classify_pou(
        "FB_Enum",
        [
            ("FB_Enum", "declaration", declaration, 1),
            ("FB_Enum", "implementation", body, 1),
        ],
        environment=build_environment(_E_STATE_UNITS),
    )


@pytest.mark.parametrize("separator", [".", "#"])
def test_a_qualified_enum_label_is_stripped_as_a_label(separator: str) -> None:
    """`P16M9-04`, `0169` decision 6. `E_State.Init:` was not a label to this
    grammar, so the fused unit `E_State.Init: bMotor := FALSE;` stood as one
    statement -- and passed in-subset with reason `enum`, vouching for a write
    the translator then dropped (`P16M8-04`). Both spellings strip now."""
    q = f"E_State{separator}"
    classification = _classify_enum_body(
        "\n".join(
            [
                "CASE eState OF",
                f"\t{q}Init:",
                "\t\tbMotor := FALSE;",
                f"\t{q}Run:",
                "\t\tbMotor := TRUE;",
                "END_CASE",
            ]
        )
    )
    assert [c.text for c in classification.constructs if c.kind == "statement"] == [
        "CASE eState OF",
        "bMotor := FALSE;",
        "bMotor := TRUE;",
    ]
    assert classification.out_of_subset == ()


def test_a_qualified_enum_member_is_in_the_subset_only_if_the_enum_declares_it() -> None:
    """`P16M9-04`'s second half, `0169` decision 6. `_path_contribution`'s
    enum arm answered `enum` for ANY dotted path whose head is an enum,
    without reading the member. `E_State.Bogus` now reports `unresolved`,
    as an assigned value and as a comparand; `E_State.Idle` is in."""
    classification = _classify_enum_body(
        "\n".join(
            [
                "eState := E_State.Idle;",
                "eState := E_State.Bogus;",
                "IF eState = E_State.Bogus THEN",
                "\tbMotor := TRUE;",
                "END_IF",
            ]
        )
    )
    by_text = {
        c.text: (c.in_subset, str(c.reason))
        for c in classification.constructs
        if c.kind == "statement"
    }
    assert by_text["eState := E_State.Idle;"] == (True, "enum")
    assert by_text["eState := E_State.Bogus;"] == (False, "unresolved")
    assert by_text["IF eState = E_State.Bogus THEN"] == (False, "unresolved")
    assert [c.text for c in classification.out_of_subset] == [
        "eState := E_State.Bogus;",
        "IF eState = E_State.Bogus THEN",
    ]


def test_the_label_grammar_is_the_same_text_in_both_grammars() -> None:
    """The agreement pin `_leaves == statements` in `test_smv_translation.py`
    holds only while the two regexes are identical, and neither corpus carries
    a qualified label to exercise it -- so the identity is pinned directly
    (`0169` decision 6: both grammars in one commit)."""
    assert subset._CASE_LABEL_RE.pattern == smv._CASE_LABEL_RE.pattern


def test_unit_rule_counts_one_declaration_per_identifier() -> None:
    declaration = "\n".join(
        [
            "FUNCTION_BLOCK FB_Decls",
            "VAR_INPUT",
            "\tbA, bB : BOOL;",
            "END_VAR",
            "VAR",
            "\t{attribute 'hide'}",
            "\tnCount : INT := 3;",
            "\t(* commented out: rGone : REAL; *)",
            "END_VAR",
        ]
    )
    classification = classify_pou(
        "FB_Decls",
        [("FB_Decls", "declaration", declaration, 1)],
        environment=TypeEnvironment(),
    )
    assert [(c.line, c.reason) for c in classification.constructs] == [
        (3, "bool"),
        (3, "bool"),
        (7, "bounded-int"),
    ]
    assert all(c.kind == "declaration" for c in classification.constructs)


def test_loops_and_jumps_section_3_1_never_met_are_still_enumerated() -> None:
    """`WHILE`, `REPEAT ... UNTIL`, `RETURN`, `EXIT` and `CONTINUE`.

    Section 3.1's list names none of them and the corpus contains none, so no
    row of `survey.tsv` turns on this. They are enumerated on D-8's reasoning:
    a `WHILE` header tests a condition exactly as an `IF` does, and leaving
    them out would be the silent skipping section 9.2 forbids rather than a
    faithful reading of a rule that simply never met one.
    """
    body = "\n".join(
        [
            "WHILE bGo DO",
            "\tnI := nI + 1;",
            "\tIF nI > 3 THEN",
            "\t\tEXIT;",
            "\tEND_IF",
            "END_WHILE",
            "REPEAT",
            "\tnI := nI - 1;",
            "UNTIL nI = 0",
            "END_REPEAT",
            "RETURN;",
        ]
    )
    classification = classify_pou(
        "FB_Loops",
        [("FB_Loops", "implementation", body, 1)],
        environment=TypeEnvironment(),
    )
    assert [c.text for c in classification.constructs] == [
        "WHILE bGo DO",
        "nI := nI + 1;",
        "IF nI > 3 THEN",
        "EXIT",
        "nI := nI - 1;",
        "UNTIL nI = 0",
        "RETURN",
    ]


def test_an_unrecognised_statement_is_reported_not_skipped() -> None:
    """Section 9.2's *never silently skipped*, at the enumerator's own edge.

    A fragment the enumerator cannot place still becomes a construct, and
    classification then puts it outside the subset under `unresolved`. The
    alternative -- dropping it -- is the one outcome the blueprint clause
    forbids by name.
    """
    classification = classify_pou(
        "FB_Odd",
        [("FB_Odd", "implementation", "pSomething^ := 1;", 1)],
        environment=TypeEnvironment(),
    )
    assert len(classification.constructs) == 1
    assert not classification.constructs[0].in_subset
    assert classification.constructs[0].reason == "unresolved"


# --------------------------------------------------------------------------
# D-8 -- TP beside TON and TOF
# --------------------------------------------------------------------------


def test_tp_is_a_timer_abstraction_beside_ton_and_tof() -> None:
    """Section 9.2 says "timer abstractions"; section 3.2 named the two the
    corpus has. `_STD_FB_RE` in `st_parser` already groups all three, and an
    unexercised branch is worth recording so a later reader does not read it as
    an oversight.
    """
    declaration = "\n".join(
        [
            "FUNCTION_BLOCK FB_Timers",
            "VAR",
            "\ttonA : TON;",
            "\ttofB : TOF;",
            "\ttpC : TP;",
            "\trtrigD : R_TRIG;",
            "\tftrigE : F_TRIG;",
            "END_VAR",
        ]
    )
    classification = classify_pou(
        "FB_Timers",
        [("FB_Timers", "declaration", declaration, 1)],
        environment=TypeEnvironment(),
    )
    assert [c.reason for c in classification.constructs] == [
        "timer-abs",
        "timer-abs",
        "timer-abs",
        "edge-abs",
        "edge-abs",
    ]
    assert all(c.in_subset for c in classification.constructs)


def test_unresolved_covers_a_type_with_no_code_among_the_fifteen() -> None:
    """`unresolved`'s second sense, stated in `SubsetReason`'s own comment.

    A `DT` is not unknown -- the module knows exactly what it is -- and none of
    the spike's fifteen codes can name it. Folding that into `unresolved` is
    what keeps the vocabulary closed at sixteen instead of growing a
    seventeenth code per exotic type.
    """
    classification = classify_pou(
        "FB_Dates",
        [
            (
                "FB_Dates",
                "declaration",
                "FUNCTION_BLOCK FB_Dates\nVAR\n\tdtStamp : DT;\nEND_VAR",
                1,
            )
        ],
        environment=TypeEnvironment(),
    )
    assert [c.reason for c in classification.constructs] == ["unresolved"]
    assert not classification.constructs[0].in_subset


# --------------------------------------------------------------------------
# The report -- run by the evidence assembler, never by pytest
# --------------------------------------------------------------------------
#
# D-3's comparison and the per-POU tables live here, in the committed test
# module, rather than in a throwaway script: the block's write set has no room
# for a new tool, and an evidence artifact whose numbers cannot be regenerated
# from the commit that cites them is not evidence. `pytest` collects the test
# functions above and never reaches this block.


def _hand_verdicts() -> dict[tuple[str, str], list[dict[str, str]]]:
    rows: dict[tuple[str, str], list[dict[str, str]]] = {}
    with SURVEY_TSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            rows.setdefault((row["fixture"], row["file"]), []).append(row)
    return rows


def _fixture_files() -> dict[str, list[tuple[str, str, str, int, str]]]:
    members = {
        name.casefold().replace(".", "_"): name for name, _, _ in _container_units()
    }
    out: dict[str, list[tuple[str, str, str, int, str]]] = {}
    for directory in sorted(DEFECTS_DIR.iterdir()):
        if not directory.is_dir():
            continue
        blocks: list[tuple[str, str, str, int, str]] = []
        for path in sorted(directory.glob("*.st")):
            stem = path.stem
            kind = "declaration" if stem.endswith("_decl") else "implementation"
            for suffix in ("_decl", "_impl"):
                if stem.endswith(suffix):
                    stem = stem[: -len(suffix)]
            blocks.append(
                (
                    members[stem.casefold()],
                    kind,
                    path.read_text(encoding="utf-8"),
                    1,
                    path.name,
                )
            )
        out[directory.name] = blocks
    return out


def _compare(
    environment: TypeEnvironment,
) -> tuple[list[str], list[str], dict[str, int]]:
    """Module verdict beside hand verdict, row by row, over `eval/defects/`."""
    hand = _hand_verdicts()
    table: list[str] = []
    disagreements: list[str] = []
    tally = {"agree": 0, "disagree": 0, "text_identical": 0, "count_mismatch": 0}
    for name, blocks in _fixture_files().items():
        classification = classify_pou(
            blocks[0][0].split(".")[0],
            [(m, k, t, s) for m, k, t, s, _ in blocks],
            environment=environment,
        )
        for member, kind, _text, _start, filename in blocks:
            want_kind = "declaration" if kind == "declaration" else "statement"
            got = [
                c
                for c in classification.constructs
                if c.member_path == member and c.kind == want_kind
            ]
            hand_rows = hand.get((name, filename), [])
            if len(got) != len(hand_rows):
                tally["count_mismatch"] += 1
                disagreements.append(
                    f"COUNT {name}/{filename}: module={len(got)} hand={len(hand_rows)}"
                )
            for index in range(max(len(got), len(hand_rows))):
                mine = got[index] if index < len(got) else None
                theirs = hand_rows[index] if index < len(hand_rows) else None
                mine_v = (
                    f"{'IN' if mine.in_subset else 'OUT'}/{mine.reason.upper()}"
                    if mine
                    else "-"
                )
                theirs_v = f"{theirs['verdict']}/{theirs['reason']}" if theirs else "-"
                mine_k = mine.kind[0].upper() if mine else "-"
                theirs_k = theirs["kind"] if theirs else "-"
                same_text = bool(mine and theirs and mine.text == theirs["construct"])
                tally["text_identical"] += same_text
                agreed = mine_v == theirs_v and mine_k == theirs_k
                tally["agree" if agreed else "disagree"] += 1
                table.append(
                    f"{'   ' if agreed else 'XX '}{name:31} {filename:26} "
                    f"{index:>3} {mine_k} {mine_v:22} {theirs_v:22} "
                    f"{'=' if same_text else '~'} {mine.text if mine else '(none)'}"
                )
                if not agreed:
                    disagreements.append(
                        f"{name}/{filename}[{index}] module={mine_v} "
                        f"hand={theirs_v} text={mine.text if mine else '(none)'}"
                    )
    return table, disagreements, tally


def _row_reasons(environment: TypeEnvironment) -> list[str]:
    """Each compared row's reason, in the comparison table's own order."""
    reasons: list[str] = []
    for name, blocks in _fixture_files().items():
        classification = classify_pou(
            blocks[0][0].split(".")[0],
            [(m, k, t, s) for m, k, t, s, _ in blocks],
            environment=environment,
        )
        for member, kind, _text, _start, _filename in blocks:
            want_kind = "declaration" if kind == "declaration" else "statement"
            reasons.extend(
                c.reason
                for c in classification.constructs
                if c.member_path == member and c.kind == want_kind
            )
    return reasons


def _forced_precedence_pairs(
    environment: TypeEnvironment,
) -> tuple[list[tuple[str, str]], int]:
    """Which orderings in `_PRECEDENCE` these 138 rows actually decide.

    This is the honest bound on a comparison that agrees everywhere. The order
    was read off these very rows, so agreement on the *reason* is in part a
    fit; only the pairs a row genuinely had to choose between are a
    measurement, and the rest are stated rather than tested.

    Measured exactly, not by perturbation. Swapping two ranks would move both
    codes against *every* other code as well, so a changed row would not tell
    you which comparison did it -- that method reported 83 forced pairs where
    the real answer is far smaller. Instead each code in turn is promoted to
    rank 0 with every other code left in its original relative order: a row
    then reports that code exactly when the code was among its candidates. Run
    sixteen times, that recovers each row's candidate set precisely.

    The denominator returned beside the list is the number of *comparable*
    pairs. A pair drawn one from the in-subset codes and one from the
    out-of-subset codes can never be co-present in a winning pool -- the
    verdict is settled before the reason is chosen -- so counting those among
    the possibilities would understate the coverage rather than bound it.
    """
    original = dict(subset._PRECEDENCE)
    codes = sorted(original, key=lambda code: original[code])
    baseline = _row_reasons(environment)
    pools: list[set[str]] = [{reason} for reason in baseline]
    try:
        for code in codes:
            promoted = [code] + [other for other in codes if other != code]
            subset._PRECEDENCE = {
                name: rank for rank, name in enumerate(promoted)
            }
            for index, reason in enumerate(_row_reasons(environment)):
                if reason == code:
                    pools[index].add(code)
    finally:
        subset._PRECEDENCE = original
    forced = {
        (winner, other)
        for winner, pool in zip(baseline, pools, strict=True)
        for other in pool
        if other != winner
    }
    out_codes = [code for code in codes if code in subset._OUT_REASONS]
    in_codes = [code for code in codes if code not in subset._OUT_REASONS]
    comparable = sum(
        len(group) * (len(group) - 1) // 2 for group in (out_codes, in_codes)
    )
    return sorted(forced, key=lambda pair: original[pair[0]]), comparable


def _per_pou_fixture_table(environment: TypeEnvironment) -> list[str]:
    header = (
        f"{'fixture':32} {'POU':18} {'in':>3} {'out':>4} {'all':>4}  "
        "out-of-subset reasons"
    )
    lines = [header]
    for name, blocks in _fixture_files().items():
        classification = classify_pou(
            blocks[0][0].split(".")[0],
            [(m, k, t, s) for m, k, t, s, _ in blocks],
            environment=environment,
        )
        reasons = ",".join(sorted({c.reason for c in classification.out_of_subset}))
        lines.append(
            f"{name:32} {classification.pou:18} {classification.in_count:>3} "
            f"{classification.out_count:>4} {len(classification.constructs):>4}  "
            f"{reasons or '(none)'}"
        )
    lines.append(f"FIXTURE-POU-ROWS={len(lines) - 1}")
    return lines


def _per_pou_container_table(environment: TypeEnvironment) -> list[str]:
    by_root: dict[str, list[tuple[str, str, str, int]]] = {}
    for path in sorted(CORPUS_DIR.rglob("*")):
        if path.suffix.lower() != ".tcpou":
            continue
        result = unwrap(path)
        assert result.line_map is not None
        lines = result.extracted_text.splitlines()
        for block in result.line_map.blocks:
            start = block.extracted_start_line - 1
            by_root.setdefault(block.member_path.split(".")[0], []).append(
                (
                    block.member_path,
                    block.block_kind.value,
                    "\n".join(lines[start : start + block.extracted_line_count]),
                    block.extracted_start_line,
                )
            )
    header = (
        f"{'POU (container)':22} {'in':>3} {'out':>4} {'all':>4} {'members':>8}  "
        "out-of-subset reasons"
    )
    out = [header]
    clean = 0
    for root, blocks in sorted(by_root.items()):
        classification = classify_pou(root, blocks, environment=environment)
        members = len({c.member_path for c in classification.constructs})
        reasons = ",".join(sorted({c.reason for c in classification.out_of_subset}))
        clean += not classification.out_count
        out.append(
            f"{root:22} {classification.in_count:>3} {classification.out_count:>4} "
            f"{len(classification.constructs):>4} {members:>8}  {reasons or '(none)'}"
        )
    out.append(f"CONTAINER-POU-ROWS={len(out) - 1}")
    out.append(f"CONTAINER-POUS-WITH-NO-OUT-OF-SUBSET-CONSTRUCT={clean}")
    return out


def _report() -> None:
    environment = build_environment(_container_units())
    table, disagreements, tally = _compare(environment)

    print("--- D-3 COMPARISON: module verdict beside hand verdict, every row ---")
    header = (
        f"{'':3}{'fixture':31} {'file':26} {'#':>3} K "
        f"{'module':22} {'hand (survey.tsv)':22} T construct"
    )
    print(header)
    print("\n".join(table))
    print()
    print(f"COMPARED-ROWS={tally['agree'] + tally['disagree']}")
    print(f"AGREE={tally['agree']}")
    print(f"DISAGREE={tally['disagree']}")
    print(f"PER-FILE-COUNT-MISMATCH={tally['count_mismatch']}")
    print(f"TEXT-IDENTICAL={tally['text_identical']}")
    print()
    print("--- D-3 ADJUDICATION: every disagreement, with a ruling ---")
    if disagreements:
        print("\n".join(disagreements))
    else:
        print("(the disagreement list is empty: nothing to adjudicate)")
    print()

    print("--- PRECEDENCE: which orderings these rows actually decide ---")
    forced, comparable = _forced_precedence_pairs(environment)
    print(f"REASON-CODES={len(subset._PRECEDENCE)}")
    print(f"ORDERED-PAIRS-COMPARABLE={comparable}")
    print(f"ORDERED-PAIRS-FORCED-BY-THE-CORPUS={len(forced)}")
    print(f"ORDERED-PAIRS-UNEXERCISED={comparable - len(forced)}")
    for first, second in forced:
        print(f"  forced: {first:18} before {second}")
    print()

    print("--- PER-POU: the twelve eval/defects fixtures ---")
    print("\n".join(_per_pou_fixture_table(environment)))
    print()
    print("--- PER-POU: the PlantLine_PLC container corpus ---")
    print("\n".join(_per_pou_container_table(environment)))


if __name__ == "__main__":
    _report()
