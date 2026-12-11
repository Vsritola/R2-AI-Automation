"""Block `P14-D`: the ST to SMV translator.

What is pinned here and what is not, stated once so a reader does not go
looking for the other half. **The engine never runs from this suite.**
`ci.yml` runs `pytest backend/tests` on `ubuntu-latest` as well as
`windows-latest` and `vendor/nusmv/NuSMV.exe` is a `PE32+ x86-64` Windows
console executable, so a test that shelled out to it would fail the ubuntu leg
outright, and gating it behind a platform skip would put a suppression in the
diff of a block whose own exit criterion forbids one. `P14-B`'s E6 established
the shape: execute the artifact outside the product, capture the transcript,
and let the tests assert over text the translator produced.

So the engine half of `P14-D`'s exit criteria -- all 44 models parsed, the
spike's four verdicts reproduced, the fairness discriminator, the four
branch-flattening pairs -- lives in
`docs/verification/evidence/v2-p14d-st-to-smv.txt`. Everything below is what
can be decided from the emitted text alone, which is a great deal: the
abstraction report is an equality against the classifier, the symbol map is
complete and unambiguous by construction, and the branch-structure pass agrees
unit for unit with `subset.statements` over both corpora.
"""

from __future__ import annotations

import dataclasses
import re
import typing
from pathlib import Path

import pytest

from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.requirements.models import RequirementKind
from backend.app.verification import smv
from backend.app.verification.smv import (
    Abstraction,
    SmvModel,
    SymbolMapping,
    smv_name_for,
    st_symbol_for,
    translate_pou,
)
from backend.app.verification.subset import (
    TypeEnvironment,
    build_environment,
    classify_pou,
    statements,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFECTS_DIR = REPO_ROOT / "eval" / "defects"
CORPUS_DIR = REPO_ROOT / "testdata" / "project" / "PlantLine" / "PlantLine_PLC"

CONTAINER_SUFFIXES = (".tcpou", ".tcdut", ".tcgvl")

#: The public surface, spelled out so that adding one more name fails here
#: first -- `P14-C`'s E1 shape, deliberately reused. `P14-D`'s D-5 froze the
#: first seven; `P14-E`'s E1 opens it by exactly three, in the open, and this
#: test is RENAMED in the same commit so its name states the new count rather
#: than being quietly widened. `TimerMode` and `timer_mode_for` are `0107`
#: decision 2's selection rule put in the machine; `DEFAULT_SCAN_TIME_MS` is the
#: clock's stated basis, and the SETTING that adjusts it is `P14-F`'s (D-1).
#:
#: `P14-G` opens it by **exactly one**, `smv_name_for` (`0113` decision 6), and
#: renames this test again for the same reason. `run-block` section 5's guard
#: shape is what makes the count worth pinning: the brief and the record each
#: name the one identifier, so a second one arriving here is a halt and not a
#: judgement call. The two origin constants the lookup selects on are
#: deliberately PRIVATE and so are absent from this set.
PUBLIC_SURFACE = {
    "SymbolMapping",
    "Abstraction",
    "SmvModel",
    "translate_pou",
    "st_symbol_for",
    "MAX_INLINE_DEPTH",
    "DEFAULT_ENGINE_TIMEOUT_SECONDS",
    "TimerMode",
    "timer_mode_for",
    "DEFAULT_SCAN_TIME_MS",
    "smv_name_for",
}

#: Everything else the module binds at module level is an import, enumerated
#: rather than filtered for the reason `test_verifiable_subset.py` records: a
#: `Literal[...]` alias reports `typing` as its `__module__`, so a rule keyed on
#: that silently drops the very names the test exists to pin.
MODULE_LEVEL_IMPORTS = {
    "annotations",
    "re",
    "Iterable",
    "Mapping",
    "Sequence",
    "dataclass",
    "field",
    "replace",
    "Literal",
    "assert_never",
    "mask_comments_and_strings",
    "RequirementKind",
    "ConstructVerdict",
    "SubsetReason",
    "TypeEnvironment",
    "classify_pou",
    "declared_types",
}

#: D-7: the module resolves and renders; it never touches a filesystem or a
#: process. An output path would be derived from a project or POU name, both
#: ingested content, and path guards are on `run-block` section 5's halt list.
FORBIDDEN_APIS = (
    "pathlib",
    "os.",
    "open(",
    "subprocess",
    "Path(",
    "write_text",
    "read_text",
)


# --------------------------------------------------------------------------
# The corpus
# --------------------------------------------------------------------------


def _container_units() -> list[tuple[str, str, str]]:
    """`(member_path, declaration, implementation)` for the whole corpus."""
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
def units() -> list[tuple[str, str, str]]:
    return _container_units()


@pytest.fixture(scope="module")
def environment(units: list[tuple[str, str, str]]) -> TypeEnvironment:
    return build_environment(units)


def _fixture_blocks(
    units: list[tuple[str, str, str]],
) -> dict[str, list[tuple[str, str, str, int]]]:
    members = {name.casefold().replace(".", "_"): name for name, _, _ in units}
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
                (members[stem.casefold()], kind, path.read_text(encoding="utf-8"), 1)
            )
        out[directory.name] = blocks
    return out


def _container_blocks() -> dict[str, list[tuple[str, str, str, int]]]:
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
    return dict(sorted(by_root.items()))


@pytest.fixture(scope="module")
def population(
    units: list[tuple[str, str, str]],
) -> list[tuple[str, str, list[tuple[str, str, str, int]]]]:
    """The 44: twelve `eval/defects` fixtures then 32 container POUs (F6)."""
    rows: list[tuple[str, str, list[tuple[str, str, str, int]]]] = []
    for name, blocks in _fixture_blocks(units).items():
        rows.append((name, blocks[0][0].split(".")[0], blocks))
    for root, blocks in _container_blocks().items():
        rows.append((root, root, blocks))
    return rows


@pytest.fixture(scope="module")
def models(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> dict[str, SmvModel]:
    return {
        name: translate_pou(pou, blocks, environment=environment, units=units)
        for name, pou, blocks in population
    }


CONVEYOR = "conveyor-trip-delay-slows-estop"


@pytest.fixture(scope="module")
def conveyor(models: dict[str, SmvModel]) -> SmvModel:
    return models[CONVEYOR]


# --------------------------------------------------------------------------
# Reading the emitted text back
# --------------------------------------------------------------------------

_DECL_RE = re.compile(r"^\s{2}([A-Za-z_]\w*)\s*:\s")
_DEFINE_RE = re.compile(r"^\s{2}([A-Za-z_]\w*)\s*:=")
_HELPER_HEAD_RE = re.compile(r"^MODULE\s+(\w+)")


def _main_module(text: str) -> list[str]:
    """The lines of `MODULE main`, dropping the helper modules above it."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        head = _HELPER_HEAD_RE.match(line)
        if head is not None and head.group(1) == "main":
            return lines[index + 1 :]
    return []


def _declared_identifiers(model: SmvModel) -> list[str]:
    """Every name `MODULE main` declares: a `VAR`, a `FROZENVAR` or a `DEFINE`.

    Timer and edge instances contribute their `.Q` too, because that is the
    name a counterexample prints and therefore the name a renderer must be able
    to look up.
    """
    found: list[str] = []
    section = ""
    for line in _main_module(model.text):
        stripped = line.strip()
        if stripped in ("VAR", "FROZENVAR", "DEFINE", "ASSIGN"):
            section = stripped
            continue
        if stripped.startswith(("FAIRNESS", "SPEC", "LTLSPEC", "--")) or not stripped:
            continue
        if section in ("VAR", "FROZENVAR"):
            match = _DECL_RE.match(line)
            if match is not None:
                found.append(match.group(1))
                if re.search(
                    r":\s*(TON_abs|TOF_abs|TP_abs|TON_clk|TOF_clk|TP_clk"
                    r"|RTRIG_exact|FTRIG_exact)\(",
                    line,
                ):
                    found.append(f"{match.group(1)}.Q")
        elif section == "DEFINE":
            match = _DEFINE_RE.match(line)
            if match is not None:
                found.append(match.group(1))
    return found


def _fairness_lines(model: SmvModel) -> list[str]:
    return [
        line for line in model.text.splitlines() if line.startswith("FAIRNESS ")
    ]


def _timer_instances(model: SmvModel) -> list[str]:
    out: list[str] = []
    for line in _main_module(model.text):
        match = re.match(r"^\s{2}([A-Za-z_]\w*)\s*:\s*(TON|TOF|TP)_abs\(", line)
        if match is not None:
            out.append(match.group(1))
    return out


def _edge_instances(model: SmvModel) -> list[str]:
    out: list[str] = []
    for line in _main_module(model.text):
        match = re.match(r"^\s{2}([A-Za-z_]\w*)\s*:\s*(RTRIG|FTRIG)_exact\(", line)
        if match is not None:
            out.append(match.group(1))
    return out


# --------------------------------------------------------------------------
# E1 -- the frozen public surface
# --------------------------------------------------------------------------


def test_public_surface_is_exactly_the_eleven_names_p14g_opened_it_to() -> None:
    assert set(smv.__all__) == PUBLIC_SURFACE
    bound = {name for name in vars(smv) if not name.startswith("_")}
    assert bound == PUBLIC_SURFACE | MODULE_LEVEL_IMPORTS


def test_public_surface_exports_are_all_importable() -> None:
    for name in smv.__all__:
        assert hasattr(smv, name), name


def test_the_three_public_constants_are_positive_integers() -> None:
    assert isinstance(smv.MAX_INLINE_DEPTH, int)
    assert smv.MAX_INLINE_DEPTH > 0
    assert isinstance(smv.DEFAULT_ENGINE_TIMEOUT_SECONDS, int)
    assert smv.DEFAULT_ENGINE_TIMEOUT_SECONDS > 0
    assert isinstance(smv.DEFAULT_SCAN_TIME_MS, int)
    assert smv.DEFAULT_SCAN_TIME_MS > 0


# --------------------------------------------------------------------------
# D-7 -- text in, text out; no path and no process
# --------------------------------------------------------------------------


def test_the_translator_touches_no_path_and_no_process() -> None:
    source = Path(smv.__file__).read_text(encoding="utf-8")
    body = source.split('"""', 2)[2] if source.startswith('"""') else source
    for api in FORBIDDEN_APIS:
        assert api not in body, api


def test_translate_pou_returns_text(
    conveyor: SmvModel,
) -> None:
    assert isinstance(conveyor.text, str)
    assert conveyor.text.endswith("\n")
    assert conveyor.pou == "FB_Conveyor"


# --------------------------------------------------------------------------
# D-8 -- the branch-structure pass agrees with the classifier's flat walk
# --------------------------------------------------------------------------


def test_branch_tree_leaves_are_exactly_the_classifier_units(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
) -> None:
    """F4 is why this exists and why it is checked over the whole corpus.

    `subset.statements` is flat: it records no nesting, no branch and neither
    `ELSE` nor `END_IF`. The translator adds the nesting and must add nothing
    else, because `(member_path, line)` is how an abstraction is matched back
    to a classifier verdict -- so a tree that lost or invented a unit would
    quietly break the equality E6 asserts.
    """
    compared = 0
    for _name, _pou, blocks in population:
        for _member, kind, text, start in blocks:
            if kind != "implementation":
                continue
            expected = [(line, body) for line, body, _masked in statements(text, start)]
            tree = smv._parse_body(text, start)
            got = [(leaf.line, leaf.text) for leaf in smv._leaves(tree)]
            assert got == expected, (_member, got, expected)
            compared += 1
    assert compared >= 44


def test_the_branch_pass_recovers_the_tokens_section_3_1_drops() -> None:
    text = (
        "IF a THEN\n"
        "\tb := TRUE;\n"
        "ELSIF c THEN\n"
        "\tb := FALSE;\n"
        "ELSE\n"
        "\tb := d;\n"
        "END_IF\n"
    )
    tree = smv._parse_body(text, 1)
    assert len(tree) == 1
    node = tree[0]
    assert isinstance(node, smv._If)
    assert len(node.branches) == 3
    assert node.branches[0][0] is not None
    assert node.branches[1][0] is not None
    assert node.branches[2][0] is None
    assert [leaf.line for leaf in smv._leaves(tree)] == [1, 2, 3, 4, 6]


def test_a_case_arm_becomes_a_branch_not_a_statement() -> None:
    text = "CASE e OF\n\tIdle:\n\t\tx := 1;\n\tRunning:\n\t\tx := 2;\nEND_CASE\n"
    tree = smv._parse_body(text, 1)
    assert len(tree) == 1
    node = tree[0]
    assert isinstance(node, smv._CaseOf)
    labels = [arm[0] for arm in node.arms if arm[0] is not None]
    assert labels == [("Idle",), ("Running",)]


# --------------------------------------------------------------------------
# E6 -- never silently skipped is an equality
# --------------------------------------------------------------------------


def _classifier_out(
    pou: str,
    blocks: list[tuple[str, str, str, int]],
    environment: TypeEnvironment,
) -> set[tuple[str, int, str, str]]:
    classification = classify_pou(pou, blocks, environment=environment)
    return {
        (verdict.member_path, verdict.line, verdict.reason, verdict.kind)
        for verdict in classification.out_of_subset
    }


def _abstraction_key(row: Abstraction, kind: str) -> tuple[str, int, str, str]:
    return (row.member_path, row.line, row.reason, kind)


def test_abstractions_match_the_classifier_for_the_pou_itself(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    models: dict[str, SmvModel],
    environment: TypeEnvironment,
) -> None:
    """E6, in its literal reading: the POU's own out-of-subset constructs.

    The rows with an empty `instance_path` are the POU's own, in the caller's
    line coordinates, and they are *exactly* what `classify_pou` reports
    outside -- same `(member_path, line)`, same reason.
    """
    for name, pou, blocks in population:
        model = models[name]
        expected = {
            (member_path, line, reason)
            for member_path, line, reason, _kind in _classifier_out(
                pou, blocks, environment
            )
        }
        got = {
            (row.member_path, row.line, row.reason)
            for row in model.abstractions
            if not row.instance_path
        }
        assert got == expected, name


def test_abstractions_from_inlined_units_are_backed_by_the_classifier(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    models: dict[str, SmvModel],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> None:
    """The extension D-1 forces, and the reason it is not a weakening.

    Following the calls makes the model span more than one POU, so *"never
    silently skipped"* has to span them too: the spike's own `bCriticalActive`
    is an `FB_AlarmManager` construct reached through two levels of call and it
    carries an `[OUT-OF-SUBSET]` marker in a model of `FB_Conveyor`. Every such
    row is checked against `classify_pou` run on the unit that owns it, so the
    extra rows are as backed as the POU's own.
    """
    text_of = {name.casefold(): (decl, impl) for name, decl, impl in units}
    checked = 0
    for name, _pou, _blocks in population:
        for row in models[name].abstractions:
            if not row.instance_path:
                continue
            unit = row.member_path.split(".")[0]
            held = text_of[unit.casefold()]
            expected = _classifier_out(
                unit,
                [
                    (unit, "declaration", held[0], 1),
                    (unit, "implementation", held[1], 1),
                ],
                environment,
            )
            assert (row.member_path, row.line, row.reason) in {
                (member, line, reason) for member, line, reason, _kind in expected
            }, (name, row)
            checked += 1
    assert checked > 0


def test_every_abstraction_carries_a_reason_from_the_classifiers_vocabulary(
    models: dict[str, SmvModel],
) -> None:
    from backend.app.verification.subset import SubsetReason as _Reason

    vocabulary = set(typing.get_args(_Reason))
    assert len(vocabulary) == 16
    for name, model in models.items():
        for row in model.abstractions:
            assert row.reason in vocabulary, (name, row)


def test_the_model_text_reports_every_abstraction(
    models: dict[str, SmvModel],
) -> None:
    """Section 9.2's report lives in the model, so it cannot drift from it."""
    for name, model in models.items():
        if not model.abstractions:
            assert "OUT-OF-SUBSET CONSTRUCTS: none" in model.text, name
            continue
        markers = model.text.count("--   [OUT-OF-SUBSET]")
        assert markers == len(model.abstractions), name


def test_a_pou_with_nothing_outside_the_subset_carries_no_abstraction(
    models: dict[str, SmvModel],
) -> None:
    """Nine container POUs have no out-of-subset construct at all (F6)."""
    clean = [name for name, model in models.items() if not model.abstractions]
    assert "FB_EdgeLatch" in clean
    assert "FB_Sequencer" in clean
    assert "FB_Valve" in clean
    assert "F_Crc16" in clean


# --------------------------------------------------------------------------
# E7 -- the symbol map is complete and unambiguous
# --------------------------------------------------------------------------


def test_symbol_map_covers_every_identifier_the_model_declares(
    models: dict[str, SmvModel],
) -> None:
    for name, model in models.items():
        mapped = {row.smv_name for row in model.symbols}
        for identifier in _declared_identifiers(model):
            assert identifier in mapped, (name, identifier)


def test_symbol_map_names_are_unique(models: dict[str, SmvModel]) -> None:
    for name, model in models.items():
        seen = [row.smv_name for row in model.symbols]
        assert len(seen) == len(set(seen)), name


def test_symbol_lookup_is_exact_and_never_a_substring_rewrite(
    conveyor: SmvModel,
) -> None:
    """F12 is the hazard this removes rather than inherits.

    The spike's renderer had to order its substitutions longest-name-first so
    that `tonTripDelay.Q` was not reached inside `tonTripDelay`. A structured
    map plus an exact-match lookup cannot make that mistake: the two names are
    two rows and each answers for itself.
    """
    assert smv.st_symbol_for(conveyor, "tonTripDelay") == "FB_Conveyor.tonTripDelay"
    assert (
        smv.st_symbol_for(conveyor, "tonTripDelay.Q") == "FB_Conveyor.tonTripDelay.Q"
    )
    assert smv.st_symbol_for(conveyor, "tonTripDela") is None
    assert smv.st_symbol_for(conveyor, "onTripDelay") is None
    assert smv.st_symbol_for(conveyor, "no_such_name") is None


def test_every_symbol_row_carries_an_origin(models: dict[str, SmvModel]) -> None:
    for name, model in models.items():
        for row in model.symbols:
            assert isinstance(row, SymbolMapping)
            assert row.origin, (name, row.smv_name)
            assert row.st_symbol, (name, row.smv_name)


def test_an_over_approximation_says_so_in_the_symbol_map(
    models: dict[str, SmvModel],
) -> None:
    """The three approximations that are *not* out-of-subset reports.

    A timer preset, an operator no encoder supports, a loop past its unroll
    bound: each is inside the subset and each is recorded here rather than in
    `abstractions`, which E6 reserves for the classifier's verdicts.
    """
    origins = {
        row.origin for model in models.values() for row in model.symbols
    }
    assert any(origin.startswith("over-approximated:") for origin in origins)
    assert any("the preset is not represented" in origin for origin in origins)
    assert any("ABSTRACTED to a free input" in origin for origin in origins)


# --------------------------------------------------------------------------
# E5 -- fairness is per abstracted timer, in the guarded form
# --------------------------------------------------------------------------


def test_fairness_is_one_per_abstracted_timer_and_none_for_anything_else(
    models: dict[str, SmvModel],
) -> None:
    for name, model in models.items():
        assert len(_fairness_lines(model)) == len(_timer_instances(model)), name


def test_fairness_takes_the_guarded_form_the_measurement_chose(
    conveyor: SmvModel,
) -> None:
    """D-6. The naive `FAIRNESS Q` also repairs the false liveness result and
    *deletes every run in which the plant stays quiet*, which makes it unsound
    rather than merely different. Both forms were run against the tracked
    engine and both transcripts are in this block's evidence; this pins the
    shape the measurement chose.
    """
    lines = _fairness_lines(conveyor)
    assert lines
    for line in lines:
        assert re.match(r"^FAIRNESS \(!\w[\w.]* \| \w[\w.]*\.Q\)", line), line
        assert not re.match(r"^FAIRNESS \w+\.Q\b", line), line


def test_an_edge_detector_owes_no_fairness_constraint(
    models: dict[str, SmvModel],
) -> None:
    """`FB_EdgeLatch` holds an `R_TRIG` and an `F_TRIG` and no timer.

    Section 9.2 calls the edge detector an abstraction, but it needs none: one
    bit of history is the whole block, so the encoding is exact, introduces no
    nondeterminism, and has nothing to be fair to.
    """
    latch = models["FB_EdgeLatch"]
    # P15J-03: the `or len(...) == 2` weakener that stood here made the exact
    # half decorative -- and hid that it was wrong: `FB_EdgeLatch` is the POU
    # under translation, so its own detectors carry no instance prefix.
    assert _edge_instances(latch) == ["rtrigIn", "ftrigReset"]
    assert _timer_instances(latch) == []
    assert _fairness_lines(latch) == []


def test_a_pou_with_no_timer_carries_no_fairness(
    models: dict[str, SmvModel],
) -> None:
    assert _fairness_lines(models["FB_Sequencer"]) == []
    assert _fairness_lines(models["F_Crc16"]) == []


# --------------------------------------------------------------------------
# D-1 -- the translator follows the calls
# --------------------------------------------------------------------------


def test_the_conveyor_model_names_the_estop_that_is_two_calls_away(
    conveyor: SmvModel,
) -> None:
    """The one sentence this release has to show for itself.

    `GVL_Plant.bEStopActive` is read by `FB_Interlock`, which `FB_Conveyor`
    holds an instance of. A POU-local translator would still refute the safety
    property -- `bTripped` free is enough -- but the counterexample would never
    mention the E-Stop, because under that reading it is not in the model.
    """
    symbols = {row.st_symbol for row in conveyor.symbols}
    assert "GVL_Plant.bEStopActive" in symbols
    assert "FB_Conveyor.fbInterlock.bTripped" in symbols
    assert "FB_Conveyor.fbSensor.fbDebounce.tonDebounce" in symbols
    assert "GVL_Io.xPalletizerSensor" in symbols


def test_the_symbol_map_is_mostly_not_the_pous_own_names(
    conveyor: SmvModel,
) -> None:
    """F14, mechanically. The spike's eleven rows carry two of `FB_Conveyor`'s
    own symbols; a POU-local map would be those two beside opaque instances."""
    own = [
        row
        for row in conveyor.symbols
        if re.fullmatch(r"FB_Conveyor\.\w+", row.st_symbol)
    ]
    assert len(own) < len(conveyor.symbols) / 2
    assert len(conveyor.symbols) > 11


def test_an_out_of_subset_callee_still_gets_its_encodable_actuals(
    conveyor: SmvModel,
) -> None:
    """`fbVfd(rFreqSetpoint := rSpeed, bEnable := bRun AND NOT tonTripDelay.Q)`.

    The whole invocation is outside the subset on the `REAL` actual and is
    reported as such. The `bEnable` actual is the point of the model and is
    translated exactly, which is what the spike did by hand.
    """
    assert smv.st_symbol_for(conveyor, "fbVfd_bEnable") == "FB_Conveyor.fbVfd.bEnable"
    assert "fbVfd_bEnable := (bRun & !(tonTripDelay.Q));" in conveyor.text
    assert "fbVfd_stStatus_bFault" in conveyor.text


# --------------------------------------------------------------------------
# D-9 -- depth-bounded and cycle-safe, on a synthetic pair
# --------------------------------------------------------------------------


_PING = (
    "FB_Ping",
    "FUNCTION_BLOCK FB_Ping\nVAR_INPUT\n\tbIn : BOOL;\nEND_VAR\n"
    "VAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\nVAR\n\tfbOther : FB_Pong;\nEND_VAR\n",
    "fbOther(bIn := bIn);\nbOut := fbOther.bOut;\n",
)
_PONG = (
    "FB_Pong",
    "FUNCTION_BLOCK FB_Pong\nVAR_INPUT\n\tbIn : BOOL;\nEND_VAR\n"
    "VAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\nVAR\n\tfbOther : FB_Ping;\nEND_VAR\n",
    "fbOther(bIn := bIn);\nbOut := fbOther.bOut;\n",
)


def test_mutually_referencing_function_blocks_terminate() -> None:
    """D-9, pinned on a deliberately-constructed pair rather than on the corpus
    happening to lack one. An inliner that recurses on a legal ST construct is
    a hang in a product that has just acquired the right to run an engine."""
    units = [_PING, _PONG]
    environment = build_environment(units)
    blocks = [
        ("FB_Ping", "declaration", _PING[1], 1),
        ("FB_Ping", "implementation", _PING[2], 1),
    ]
    model = translate_pou(
        "FB_Ping", blocks, environment=environment, units=units
    )
    assert model.text
    assert "MODULE main" in model.text
    depth = max(row.st_symbol.count(".") for row in model.symbols)
    assert depth <= smv.MAX_INLINE_DEPTH + 1


def test_a_self_referencing_function_terminates() -> None:
    units = [
        (
            "F_Loop",
            "FUNCTION F_Loop : INT\nVAR_INPUT\n\tn : INT;\nEND_VAR\n",
            "F_Loop := F_Loop(n := n);\n",
        )
    ]
    environment = build_environment(units)
    blocks = [
        ("F_Loop", "declaration", units[0][1], 1),
        ("F_Loop", "implementation", units[0][2], 1),
    ]
    model = translate_pou("F_Loop", blocks, environment=environment, units=units)
    assert "MODULE main" in model.text


def test_the_inline_depth_bound_is_recorded_not_silent() -> None:
    """A chain longer than `MAX_INLINE_DEPTH` stops, and the model says so."""
    units: list[tuple[str, str, str]] = []
    depth = smv.MAX_INLINE_DEPTH + 3
    for level in range(depth):
        nested = f"FB_L{level + 1}"
        declaration = (
            f"FUNCTION_BLOCK FB_L{level}\nVAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n"
            + (f"VAR\n\tfbNext : {nested};\nEND_VAR\n" if level + 1 < depth else "")
        )
        implementation = (
            "fbNext();\nbOut := fbNext.bOut;\n" if level + 1 < depth else "bOut := TRUE;\n"
        )
        units.append((f"FB_L{level}", declaration, implementation))
    environment = build_environment(units)
    blocks = [
        ("FB_L0", "declaration", units[0][1], 1),
        ("FB_L0", "implementation", units[0][2], 1),
    ]
    model = translate_pou("FB_L0", blocks, environment=environment, units=units)
    assert "MAX_INLINE_DEPTH" in model.text
    assert "not inlined" in model.text


# --------------------------------------------------------------------------
# The paths neither corpus reaches, pinned synthetically
# --------------------------------------------------------------------------


def _synthetic(
    declaration: str,
    implementation: str,
    name: str = "FB_S",
    *,
    timer_mode: smv.TimerMode = "abstract",
) -> SmvModel:
    units = [(name, declaration, implementation)]
    environment = build_environment(units)
    blocks = [
        (name, "declaration", declaration, 1),
        (name, "implementation", implementation, 1),
    ]
    return translate_pou(
        name, blocks, environment=environment, units=units, timer_mode=timer_mode
    )


_TOF_DECL = """FUNCTION_BLOCK FB_S
VAR_INPUT
\tbIn : BOOL;
END_VAR
VAR_OUTPUT
\tbOut : BOOL;
END_VAR
VAR
\ttofHold : TOF;
END_VAR
"""

_TP_DECL = _TOF_DECL.replace("tofHold : TOF", "tpShot : TP")


def test_a_tof_gets_the_guarded_fairness_its_own_direction_needs() -> None:
    """`TOF` holds its output while the input is held and may drop after.

    The constraint that keeps it from holding forever is the mirror of `TON`'s:
    `(trig | !Q)`. Neither `TOF` nor `TP` is in either corpus -- the classifier
    names them beside `TON` for the same reason this module encodes them, so
    that meeting one is not the silent skipping section 9.2 forbids -- so the
    measurement that chose `TON`'s form does not cover them, and this test is
    the only check there is. Said plainly rather than left implied.
    """
    model = _synthetic(_TOF_DECL, "tofHold(IN := bIn, PT := T#1S);\nbOut := tofHold.Q;\n")
    lines = _fairness_lines(model)
    assert len(lines) == 1
    assert re.match(r"^FAIRNESS \(\w[\w.]* \| !\w[\w.]*\.Q\)", lines[0]), lines[0]
    assert "MODULE TOF_abs" in model.text


def test_a_tp_pulse_is_constrained_to_end() -> None:
    model = _synthetic(_TP_DECL, "tpShot(IN := bIn, PT := T#1S);\nbOut := tpShot.Q;\n")
    lines = _fairness_lines(model)
    assert len(lines) == 1
    assert lines[0].startswith("FAIRNESS (!tpShot.Q)")
    assert "MODULE TP_abs" in model.text


def _module_body(text: str, header: str) -> list[str]:
    """The emitted lines of one helper module: its header line to the first
    blank, comment lines above the header excluded."""
    before = text.split(header)[0].splitlines()
    lines = text.splitlines()
    out: list[str] = []
    for line in lines[len(before) :]:
        if not line.strip():
            break
        out.append(line)
    return out


def _abs_model(kind: str) -> SmvModel:
    declaration = _TOF_DECL.replace("tofHold : TOF", f"fbT : {kind}")
    return _synthetic(declaration, "fbT(IN := bIn, PT := T#1S);\nbOut := fbT.Q;\n")


#: The three abstract modules' semantics, pinned line for line (`P15R-F`,
#: `0126`). `P15E-05`: the old bodies' DETERMINISTIC arms deleted real PLC
#: behaviour -- `Q` was module state stepped from the PREVIOUS scan's trigger,
#: so scan-k statements read the k-1 call's output, and the forced arms could
#: not absorb the shift the way the nondeterministic ones do. `Q` is now a
#: DEFINE over the CURRENT scan's trigger, and a forced arm remains only where
#: the real semantics force the same value for EVERY preset, `T#0S` included.
#: A change here is a change to what every safety verdict against an abstract
#: timer means, and it should have to edit this list and `0126` both.
#: `P16R-J` (`0169`, amending `0126` decisions 2-4) added the `run` input and
#: the `held` bit: `Q` is `0126`'s form on a called scan and the output
#: register otherwise, and the internal arms let wall time pass across a
#: skip. This list was edited in the same commit as those bodies.
ABS_MODULE_BODIES = {
    "TON": [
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
    ],
    "TOF": [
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
    ],
    "TP": [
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
    ],
}


@pytest.mark.parametrize("kind", ["TON", "TOF", "TP"])
def test_an_abstract_modules_semantics_are_pinned_line_for_line(kind: str) -> None:
    """The `_clk` trio's discipline, extended to the trio it was missing from
    (`P15E-07` named the gap: presence-and-fairness pins only, no arm-level
    semantic pin)."""
    emitted = _module_body(_abs_model(kind).text, f"MODULE {kind}_abs(")
    assert emitted == ABS_MODULE_BODIES[kind]


def test_a_fallen_ton_reads_low_on_the_falling_scan() -> None:
    """`P15E-05` (a), restored by `0126` decision 2. The old latch arm forced
    `Q = TRUE` on the scan the input falls, deleting the real trace "(held,
    fired) then (fell, Q reads 0, downstream re-asserts same scan)" -- so
    "when the trip input drops, X may not re-assert that scan" was provable
    and false. The DEFINE mask makes the falling-scan read FALSE, which is
    forced in the real TON for every preset: `Q` is never TRUE with `IN` low.
    """
    body = _module_body(_abs_model("TON").text, "MODULE TON_abs(")
    assert "  Q := run ? (trig & fired) : held;" in body
    # Q is a DEFINE now, not state: no VAR row, no latch arm forcing it TRUE.
    assert "  Q : boolean;" not in body
    assert not any(re.match(r"^\s+Q\s+: TRUE;$", line) for line in body)


def test_a_cold_rising_tof_reads_its_input() -> None:
    """`P15E-05` (b), restored by `0126` decision 3. The old body forced
    `Q = FALSE` on a cold rising scan where the real TOF's `Q = IN` is already
    1. The DEFINE mask reads the current scan's trigger, so a rising scan reads
    TRUE -- forced in the real TOF for every preset: `Q` is `IN` OR the
    after-fall hold."""
    body = _module_body(_abs_model("TOF").text, "MODULE TOF_abs(")
    assert "  Q := run ? (trig | stretch) : held;" in body
    assert "    run & !trig & !stretch : FALSE;" in body


def test_a_tp_cannot_restart_while_the_input_is_held() -> None:
    """`P15E-05` (c), restored by `0126` decision 4. The old start arm
    `trig & !Q : TRUE` said MUST where its own comment said "MAY start": a
    pulse restarted whenever the input was merely held after the last one
    ended, deleting the real run "IN held, pulse over, Q low for N scans".
    The start arm is now nondeterministic AND gated on a rise, and the final
    arm forces no-start without one -- so the model proves, rather than merely
    permits, that a held input cannot restart a TP (a new pulse needs a new
    rising edge)."""
    body = _module_body(_abs_model("TP").text, "MODULE TP_abs(")
    assert "    rise & arm : {FALSE, TRUE};" in body
    assert "    TRUE       : FALSE;" in body
    assert "  Q := run ? ((rise & arm) | pulse) : held;" in body


def test_a_mid_pulse_fall_and_rise_does_not_retrigger_the_clock_tp() -> None:
    """`P15E-06`, closed by `0126` decision 5. The unguarded `rise : 1` arm
    was live during the pulse, so a fall-and-rise of `IN` while `et < PT`
    restarted the counter and extended `Q` beyond `PT` -- and clock mode is
    selected exactly for `kind:timing` requirements, so the deleted "Q drops
    at exactly PT" run sat on the mode's own use case. With the `et >= PT`
    guard the mid-pulse rise falls through to `et + 1`: input changes during
    the running pulse have no effect on `ET` or `Q` (IEC/Beckhoff TP)."""
    text = _synthetic_model("TP", "T#40MS").text
    body = _module_body(text, "MODULE TP_clk(")
    assert "    rise & et >= PT : 1;" in body
    assert "    rise    : 1;" not in body


def test_a_while_loop_is_unrolled_then_over_approximated() -> None:
    """`WHILE` and `REPEAT` are not in `SURVEY.md` section 3.1's list and not in
    either corpus, so no row of `survey.tsv` turns on one. The classifier
    enumerates them anyway and so does this encoder."""
    declaration = "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbGo : BOOL;\nEND_VAR\nVAR\n\tnCount : INT;\nEND_VAR\n"
    model = _synthetic(declaration, "WHILE bGo DO\n\tnCount := nCount + 1;\nEND_WHILE\n")
    origins = [row.origin for row in model.symbols]
    assert any("WHILE may run past MAX_LOOP_UNROLL" in origin for origin in origins)


def test_a_return_over_approximates_what_follows_it() -> None:
    """The docstring's claim is the code's behaviour and not a hope: everything
    after the jump becomes nondeterministic, which covers both the run in which
    the jump is taken and the run in which it is not."""
    declaration = "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbGo : BOOL;\nEND_VAR\nVAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n"
    model = _synthetic(declaration, "bOut := TRUE;\nRETURN;\nbOut := FALSE;\n")
    assert "RETURN at line 2" in model.text
    origins = [row.origin for row in model.symbols]
    assert any("RETURN may skip this assignment" in origin for origin in origins)


def test_an_exit_inside_a_loop_over_approximates_the_loop_body() -> None:
    declaration = "FUNCTION_BLOCK FB_S\nVAR\n\tnI : INT;\n\tnSum : INT;\nEND_VAR\n"
    model = _synthetic(
        declaration, "FOR nI := 1 TO 4 DO\n\tnSum := nSum + 1;\n\tEXIT;\nEND_FOR\n"
    )
    origins = [row.origin for row in model.symbols]
    assert any("how many iterations ran is not known" in origin for origin in origins)


def test_a_guard_clause_return_guards_what_follows_the_if() -> None:
    """`IF cond THEN RETURN; END_IF stmt` -- the guard-clause shape P15E-01
    demonstrated as the false-"proved" class at its most reachable. The
    statement after `END_IF` runs only on the paths where the jump was not
    reached, so its define keeps the old value when `bSkip` holds instead of
    performing a write the PLC skips -- and the note the header prints is true
    of the model's own content.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbSkip : BOOL;\n\tbCmd : BOOL;\nEND_VAR\n"
        "VAR_OUTPUT\n\tbMotor : BOOL;\nEND_VAR\n"
    )
    model = _synthetic(
        declaration, "IF bSkip THEN\n\tRETURN;\nEND_IF\nbMotor := bCmd;\n"
    )
    assert "RETURN at line 2" in model.text
    assert "bMotor__1 := (!bSkip ? bCmd : bMotor);" in model.text
    assert "bMotor__1 := bCmd;" not in model.text


def test_an_exit_nested_in_an_if_is_seen_by_the_loop() -> None:
    """PROBE 7's shape -- the only placement that makes `EXIT` meaningful.

    Before P15R-E the jump scan read only the loop body's top level, so the
    exact unroll modelled an early-exit loop as always running every iteration
    (P15E-02). Two halves, each load-bearing: the rounds are guarded by the
    branch that reaches the `EXIT`, and the loop still ends in the "how many
    iterations ran" over-approximation the top-level pin above exercises.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbStop : BOOL;\nEND_VAR\n"
        "VAR\n\tnI : INT;\n\tnCount : INT;\nEND_VAR\n"
    )
    model = _synthetic(
        declaration,
        "FOR nI := 1 TO 4 DO\n\tIF bStop THEN\n\t\tEXIT;\n\tEND_IF\n"
        "\tnCount := nCount + 1;\nEND_FOR\n",
    )
    assert "nCount__1 := (!bStop ? (nCount + 0sd16_1) : nCount);" in model.text
    origins = [row.origin for row in model.symbols]
    assert any("how many iterations ran is not known" in origin for origin in origins)


def test_an_unencodable_case_label_takes_the_whole_arm_to_nondet() -> None:
    """A named constant is not a value this encoder can give a CASE label, and
    silently dropping it ran the arm for a strict subset of its real selector
    values while later arms took the rest (P15E-03). One unencodable label now
    takes the whole arm to the module's own rule for the unencodable: a fresh
    nondet, recorded -- the sibling label must not survive alone.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR CONSTANT\n\tNSTEP_RUN : INT := 7;\nEND_VAR\n"
        "VAR_INPUT\n\tnStep : INT;\nEND_VAR\nVAR_OUTPUT\n\tbRun : BOOL;\nEND_VAR\n"
    )
    model = _synthetic(
        declaration, "CASE nStep OF\n\t2, NSTEP_RUN:\n\t\tbRun := TRUE;\nEND_CASE\n"
    )
    origins = [row.origin for row in model.symbols]
    assert any(
        "the CASE label 'NSTEP_RUN' is not encodable" in origin for origin in origins
    )
    assert "(nStep = 0sd16_2)" not in model.text


def test_a_negative_case_label_is_a_label() -> None:
    """Before P15R-E the label grammar admitted no sign, so `-1:` was swallowed
    by the previous arm as a fragment whose assignment died in `_ParseError`
    with no row (P15E-03). The signed grammar lands in `smv.py` and
    `subset.py` together, so a negative label is a label and its arm matches
    the negative value.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tnVal : INT;\nEND_VAR\n"
        "VAR_OUTPUT\n\tbNeg : BOOL;\nEND_VAR\n"
    )
    model = _synthetic(
        declaration, "CASE nVal OF\n\t-1:\n\t\tbNeg := TRUE;\nEND_CASE\n"
    )
    assert "(nVal = -0sd16_1)" in model.text


def test_an_out_of_range_literal_refuses_the_coerce_and_over_approximates() -> None:
    """`IF nByte = 300 THEN` with `nByte : BYTE` -- TwinCAT promotes the
    comparison to a wider integer and it is never true; wrapping the literal
    to `0ud8_44` put a number in the model that no ST text says and made the
    branch satisfiable (P15E-04). The unify now refuses, and the condition
    becomes a recorded nondet instead.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tnByte : BYTE;\nEND_VAR\n"
        "VAR_OUTPUT\n\tbHit : BOOL;\nEND_VAR\n"
    )
    model = _synthetic(declaration, "IF nByte = 300 THEN\n\tbHit := TRUE;\nEND_IF\n")
    assert "0ud8_44" not in model.text
    origins = [row.origin for row in model.symbols]
    assert any(
        "the branch condition has no SMV encoding" in origin for origin in origins
    )


def test_a_member_call_does_not_re_run_the_instances_cyclic_body() -> None:
    """`fbSeq.ForceIdle()` is a call to a METHOD, not to the block.

    The resolution walk stops at the instance because the last part names
    something inside it, and re-running the instance's own cyclic body there
    would put behaviour in the model that the call does not perform. What the
    member does to the instance's state is not known, so the state is
    over-approximated instead. Neither corpus calls a member -- re-emitting all
    44 models across this change produced byte-identical output -- so this is
    the only check there is.
    """
    inner = (
        "FUNCTION_BLOCK FB_Inner\nVAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n",
        "bOut := TRUE;\n",
    )
    outer = (
        "FUNCTION_BLOCK FB_Outer\nVAR\n\tfbInner : FB_Inner;\nEND_VAR\n",
        "fbInner.Reset();\n",
    )
    units = [("FB_Inner", inner[0], inner[1]), ("FB_Outer", outer[0], outer[1])]
    environment = build_environment(units)
    blocks = [
        ("FB_Outer", "declaration", outer[0], 1),
        ("FB_Outer", "implementation", outer[1], 1),
    ]
    model = translate_pou("FB_Outer", blocks, environment=environment, units=units)
    assert "a member call, not inlined" in model.text
    assert "bOut := TRUE" not in model.text
    origins = [row.origin for row in model.symbols]
    assert any("Reset() is a member call" in origin for origin in origins)


def test_an_unencodable_operator_is_over_approximated_not_reported_outside() -> None:
    """`subset.py`'s docstring hands this module the question in as many words:
    an expression whose operands are all in-subset is reported as inside even if
    no encoder supports the operator joining them. Dividing two `INT`s is
    exactly that -- inside the subset, and with no SMV integer division to
    encode it. The answer is an over-approximation recorded in the symbol map,
    and emphatically NOT an `Abstraction` row, which E6 reserves for the
    classifier's own verdicts.
    """
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tnA : INT;\n\tnB : INT;\nEND_VAR\n"
        "VAR_OUTPUT\n\tnOut : INT;\nEND_VAR\n"
    )
    model = _synthetic(declaration, "nOut := nA / nB;\n")
    assert model.abstractions == ()
    origins = [row.origin for row in model.symbols]
    assert any(
        "over-approximated: the assigned expression has no SMV encoding" in origin
        for origin in origins
    )


# --------------------------------------------------------------------------
# D-10 -- properties verbatim, never invented
# --------------------------------------------------------------------------


def test_no_property_is_emitted_when_none_is_supplied(
    models: dict[str, SmvModel],
) -> None:
    """F8: `formal_property` is null on all 32 fixture requirements and its
    producer is `P14-G`, which is safety-critical and not a dep of this row."""
    for name, model in models.items():
        assert "\nSPEC " not in model.text, name
        assert "\nLTLSPEC " not in model.text, name


def test_a_ctl_property_becomes_spec_and_an_ltl_property_ltlspec(
    conveyor: SmvModel,
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> None:
    blocks = next(blocks for name, _pou, blocks in population if name == CONVEYOR)
    model = translate_pou(
        "FB_Conveyor",
        blocks,
        environment=environment,
        units=units,
        properties=[
            "AG (fbInterlock_bTripped -> !fbVfd_bEnable)",
            "(G GVL_Plant_bEStopActive) -> (F !fbVfd_bEnable)",
            "LTLSPEC G (bRun -> bRun)",
        ],
    )
    assert "SPEC AG (fbInterlock_bTripped -> !fbVfd_bEnable)" in model.text
    assert "LTLSPEC (G GVL_Plant_bEStopActive) -> (F !fbVfd_bEnable)" in model.text
    assert "LTLSPEC G (bRun -> bRun)" in model.text
    assert model.text.count("LTLSPEC") == 2


def test_a_property_is_copied_character_for_character(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> None:
    blocks = next(blocks for name, _pou, blocks in population if name == CONVEYOR)
    odd = "AG ( a  ->   !b )"
    model = translate_pou(
        "FB_Conveyor",
        blocks,
        environment=environment,
        units=units,
        properties=[odd],
    )
    assert f"SPEC {odd}" in model.text


# --------------------------------------------------------------------------
# The encoding
# --------------------------------------------------------------------------


def test_bounded_integers_are_smv_words_so_the_arithmetic_wraps(
    models: dict[str, SmvModel],
) -> None:
    """NuSMV rejects a range literal wider than a 32-bit signed integer, so
    `UDINT` has no range form at all; and word arithmetic wraps, which is the
    semantics `modbus-tx-counter-rollover` turns on."""
    text = models["FB_ModbusClient"].text
    assert "unsigned word[16]" in text
    assert "0ud16_" in text
    conveyor = models["FB_Conveyor"].text
    assert "0..65535" not in conveyor


def test_an_enum_is_emitted_with_its_own_literals(
    models: dict[str, SmvModel],
) -> None:
    text = models["FB_Sequencer"].text
    assert "{Idle, Starting, Running, Holding, Stopping, Faulted}" in text
    assert "Starting" in text


def test_a_struct_member_is_flattened_and_the_whole_struct_is_reported(
    models: dict[str, SmvModel],
) -> None:
    """`SURVEY.md` section 3.3: struct member access is IN, a whole-struct use
    is OUT, and flattening one BOOL member out of a struct is mechanical."""
    model = models["FB_Motor"]
    symbols = {row.st_symbol for row in model.symbols}
    assert "FB_Motor.stStatus.bRunning" in symbols
    assert any(row.reason == "struct-whole" for row in model.abstractions)


def test_a_variable_only_conditionally_written_becomes_state(
    models: dict[str, SmvModel],
) -> None:
    """`FB_EdgeLatch.bLatched` is written inside two `IF`s and retains
    otherwise, so it is a `VAR` with `init`/`next`. `FB_Conveyor.bJammed` is
    overwritten every scan before any read, so it is a `DEFINE`.

    **Tightened at `P16R-M` (`P16M11-08`), not weakened.** The assertion was
    a disjunction whose FIRST arm could never be true: `P15J-03`'s fix
    established that the POU under translation carries no instance prefix, so
    `next(fbEdgeLatch_bLatched)` names a symbol this translation does not
    emit and `next(bLatched)` was the whole pin. A dead arm is worse than
    redundant here -- a regression that started prefixing the state name
    would have satisfied it and passed. The arm is gone and the surviving
    assertion is the one that was doing the work.
    """
    latch = models["FB_EdgeLatch"].text
    assert "next(bLatched)" in latch
    conveyor = models["FB_Conveyor"].text
    assert "next(bJammed)" not in conveyor
    assert "bJammed := " in conveyor


def test_a_read_only_global_is_a_free_input_not_a_frozen_zero(
    conveyor: SmvModel,
) -> None:
    """The under-approximation this avoids is the one that matters: freezing
    `GVL_Plant.bEStopActive` at its declared `FALSE` would prove the interlock
    safe by deleting the E-Stop from the model."""
    lines = _main_module(conveyor.text)
    declared = [line for line in lines if "GVL_Plant_bEStopActive :" in line]
    assert declared, conveyor.text
    assert "init(GVL_Plant_bEStopActive)" not in conveyor.text
    assert "next(GVL_Plant_bEStopActive)" not in conveyor.text


def test_a_global_the_model_writes_is_state(
    models: dict[str, SmvModel],
) -> None:
    """`FB_Valve` writes `GVL_Io.xFillValve`, so it is this model's own."""
    text = models["FB_Valve"].text
    assert "GVL_Io_xFillValve" in text


def test_every_model_declares_a_main_module(models: dict[str, SmvModel]) -> None:
    for name, model in models.items():
        assert "MODULE main" in model.text, name
        assert model.text.count("MODULE main") == 1, name


def test_helper_modules_are_emitted_only_when_used(
    models: dict[str, SmvModel],
) -> None:
    for name, model in models.items():
        for module, marker in (
            ("MODULE TON_abs", "TON_abs("),
            ("MODULE RTRIG_exact", "RTRIG_exact("),
        ):
            if module in model.text:
                assert model.text.count(marker) > 1, (name, module)


# --------------------------------------------------------------------------
# E8's text half -- flattening the branches changes the model
# --------------------------------------------------------------------------


CONTROL_FLOW_POUS = ("FB_EdgeLatch", "FB_Sequencer", "FB_Valve", "F_Crc16")


def test_flattening_the_branches_changes_the_emitted_model(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    models: dict[str, SmvModel],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> None:
    """F5's four control-flow POUs, and why E8 needs an engine to finish it.

    A model that dropped its guards is still *valid SMV*, so no parse check and
    no string comparison against the real model can tell you it is wrong -- only
    that it is different. The evidence carries the other half: for each of these
    four, one property whose verdict differs between the two.
    """
    for name in CONTROL_FLOW_POUS:
        blocks = next(rows for row, _pou, rows in population if row == name)
        flattened = smv._translate(
            name, blocks, environment=environment, units=units, flatten=True
        )
        assert flattened.text != models[name].text, name
        assert "MODULE main" in flattened.text, name


def test_a_pou_with_no_branch_is_unchanged_by_flattening(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    models: dict[str, SmvModel],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> None:
    """F5: `FB_Conveyor` carries no `IF`, no `CASE` and no `FOR`, which is why
    checking the spike's one POU alone would have exercised no control flow at
    all. Its own inlined `FB_AlarmManager` has a `FOR`, so the fixture is
    compared on the container copy, which does not reach one."""
    blocks = next(rows for row, _pou, rows in population if row == "FB_Sensor_Discrete")
    flattened = smv._translate(
        "FB_Sensor_Discrete",
        blocks,
        environment=environment,
        units=units,
        flatten=True,
    )
    assert flattened.text == models["FB_Sensor_Discrete"].text


# --------------------------------------------------------------------------
# The whole population
# --------------------------------------------------------------------------


def test_all_forty_four_pous_translate(models: dict[str, SmvModel]) -> None:
    assert len(models) == 44
    for name, model in models.items():
        assert model.text.strip(), name


def test_the_result_types_are_frozen_dataclasses() -> None:
    rows: tuple[object, ...] = (
        SymbolMapping("a", "b", "c", "d"),
        Abstraction("a", 1, "b", "real"),
        SmvModel("a", "b"),
    )
    for row in rows:
        assert dataclasses.is_dataclass(row), row
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(row, "pou" if isinstance(row, SmvModel) else "smv_name", "x")


def _report() -> None:
    """A machine-written table for the evidence file."""
    units = _container_units()
    environment = build_environment(units)
    rows: list[tuple[str, str, list[tuple[str, str, str, int]]]] = []
    for name, blocks in _fixture_blocks(units).items():
        rows.append((name, blocks[0][0].split(".")[0], blocks))
    for root, blocks in _container_blocks().items():
        rows.append((root, root, blocks))
    print(
        f"{'POU':34}{'lines':>6}{'symbols':>9}{'abstr':>7}{'fair':>6}{'timers':>8}"
        f"{'edges':>7}  reasons"
    )
    total_abstractions = 0
    for name, pou, blocks in rows:
        model = translate_pou(pou, blocks, environment=environment, units=units)
        total_abstractions += len(model.abstractions)
        reasons = ",".join(sorted({row.reason for row in model.abstractions}))
        print(
            f"{name:34}{len(model.text.splitlines()):>6}{len(model.symbols):>9}"
            f"{len(model.abstractions):>7}{len(_fairness_lines(model)):>6}"
            f"{len(_timer_instances(model)):>8}{len(_edge_instances(model)):>7}  "
            f"{reasons or '(none)'}"
        )
    print(f"POPULATION={len(rows)}")
    print(f"TOTAL-ABSTRACTIONS={total_abstractions}")


if __name__ == "__main__":
    _report()


# --------------------------------------------------------------------------
# `P14-E` -- the bounded discrete clock
#
# `0107` decision 2's rule, and the arithmetic it left to be measured. The
# engine still never runs from this suite (F13, and the module docstring above);
# the engine half of E2, E4, E5 and E9 lives in
# `docs/verification/evidence/v2-p14e-bounded-clock.txt`. What is decidable from
# the emitted text alone is decided here, and that is most of it: the preset now
# reaches the model, so it can be read back out of it.
# --------------------------------------------------------------------------

#: F1's three presets, four orders of magnitude apart, and the tick count each
#: becomes at `DEFAULT_SCAN_TIME_MS`. The pair of tests below is the block's
#: centrepiece: identical under `abstract`, three-way different under `clock`.
CYLINDER_PRESETS = {"T#30MS": 3, "T#250S": 25000, "T#2S": 200}

#: Every timer instance in the two corpora, the ST preset that reaches it, and
#: the ticks it becomes at a 10 ms scan. `F3`'s three resolution forms are all
#: here: a `T#` literal at the timer's own call site (`FB_Motor`), a
#: `VAR_GLOBAL CONSTANT` (`PRG_Cip.tonCipPhase`), and an inlined callee
#: parameter (every other row -- `FB_Debounce.tDebounce`, which is 11 of the 15
#: and the only form that reaches `cylinder-clamp-debounce-units`).
#: `FB_Debounce` translated on its own is the fifteenth: its `tDebounce` is an
#: unbound input, there is no honest tick count for it, and S-4 keeps the
#: abstraction rather than guessing one.
CLOCKED_CORPUS = {
    ("FB_Conveyor", "FB_Conveyor.fbSensor.fbDebounce.tonDebounce"): 2,
    ("FB_Cylinder", "FB_Cylinder.fbDebounce.tonDebounce"): 3,
    ("FB_Motor", "FB_Motor.tonRunDelay"): 20,
    ("FB_Sensor_Discrete", "FB_Sensor_Discrete.fbDebounce.tonDebounce"): 2,
    ("FB_Valve", "FB_Valve.fbDebounce.tonDebounce"): 5,
    ("PRG_Capper", "PRG_Capper.fbCylinder.fbDebounce.tonDebounce"): 3,
    ("PRG_Cip", "PRG_Cip.tonCipPhase"): 30000,
    ("PRG_Cip", "PRG_Cip.fbValve.fbDebounce.tonDebounce"): 5,
    ("PRG_Filler", "PRG_Filler.fbValve.fbDebounce.tonDebounce"): 5,
    ("PRG_Infeed", "PRG_Infeed.fbSensor.fbDebounce.tonDebounce"): 2,
    ("PRG_Palletizer", "PRG_Palletizer.fbCylinder.fbDebounce.tonDebounce"): 3,
    (
        "conveyor-trip-delay-slows-estop",
        "FB_Conveyor.fbSensor.fbDebounce.tonDebounce",
    ): 2,
    ("conveyor-trip-delay-slows-estop", "FB_Conveyor.tonTripDelay"): 200,
    (
        "cylinder-clamp-debounce-units",
        "FB_Cylinder.fbDebounce.tonDebounce",
    ): 25000,
}

#: The one instance in either corpus whose preset does not resolve, named so
#: that a resolver which started guessing would have to delete this row.
UNCLOCKED_CORPUS = {("FB_Debounce", "FB_Debounce.tonDebounce")}

#: `(instance, trigger, run, ticks)`: `0169` decision 1 put `run` between the
#: trigger and the preset.
_CLOCK_DECL_RE = re.compile(
    r"^\s{2}([A-Za-z_]\w*)\s*:\s*(?:TON|TOF|TP)_clk\(\s*([A-Za-z_]\w*)\s*,"
    r"\s*([A-Za-z_]\w*)\s*,\s*(\d+)\s*\)"
)


@pytest.fixture(scope="module")
def clocked(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
) -> dict[str, SmvModel]:
    """The same 44 POUs, emitted with `timer_mode="clock"` (D-3: every timer)."""
    return {
        name: translate_pou(
            pou, blocks, environment=environment, units=units, timer_mode="clock"
        )
        for name, pou, blocks in population
    }


def _clocked_instances(model: SmvModel) -> dict[str, int]:
    """`smv name -> tick count` for every clocked timer the text declares."""
    out: dict[str, int] = {}
    for line in _main_module(model.text):
        match = _CLOCK_DECL_RE.match(line)
        if match is not None:
            out[match.group(1)] = int(match.group(4))
    return out


def _clocked_symbols(model: SmvModel) -> dict[str, int]:
    """`ST symbol -> tick count`, read back out of the clocked instances."""
    ticks = _clocked_instances(model)
    return {
        row.st_symbol: ticks[row.smv_name]
        for row in model.symbols
        if row.smv_name in ticks
    }


def _cylinder_variants(
    environment: TypeEnvironment,
    units: list[tuple[str, str, str]],
    mode: smv.TimerMode,
) -> dict[str, SmvModel]:
    """`FB_Cylinder`, one model per substituted debounce preset.

    Exactly `F1`'s command, moved into the suite: the substitution reaches
    `fbDebounce(bIn := ..., tDebounce := T#30MS)`, so what changes is an
    argument to an inlined callee and not the timer's own call site.
    """
    blocks = _container_blocks()["FB_Cylinder"]
    return {
        preset: translate_pou(
            "FB_Cylinder",
            [
                (member, kind, text.replace("T#30MS", preset), line)
                for member, kind, text, line in blocks
            ],
            environment=environment,
            units=units,
            timer_mode=mode,
        )
        for preset in CYLINDER_PRESETS
    }


# --------------------------------------------------------------------------
# E7 -- the selection rule, total over `RequirementKind`
# --------------------------------------------------------------------------


def test_timer_mode_for_is_0107_decision_2s_sentence() -> None:
    """A real counter when the requirement is `kind:timing`, the abstraction
    everywhere else. D-4: the rule ships in the block that decided it."""
    assert smv.timer_mode_for(RequirementKind.TIMING) == "clock"
    assert smv.timer_mode_for(RequirementKind.FUNCTIONAL) == "abstract"
    assert smv.timer_mode_for(RequirementKind.SAFETY) == "abstract"


def test_timer_mode_for_is_total_over_the_enum_with_no_default_arm() -> None:
    """A fourth `RequirementKind` must fail here rather than fall into a mode.

    Two halves, because either alone is weak: every member the enum declares
    today maps to a mode, and a value the function does not handle raises
    instead of returning one.
    """
    assert {kind: smv.timer_mode_for(kind) for kind in RequirementKind} == {
        RequirementKind.TIMING: "clock",
        RequirementKind.FUNCTIONAL: "abstract",
        RequirementKind.SAFETY: "abstract",
    }
    with pytest.raises(AssertionError):
        smv.timer_mode_for(typing.cast(RequirementKind, "seismic"))


def test_timer_mode_for_takes_the_kind_and_not_the_whole_requirement() -> None:
    """D-4: the kind is the only field the rule reads, and a function handed the
    whole `Requirement` invites a later session to read more of it."""
    signature = typing.get_type_hints(smv.timer_mode_for)
    assert set(signature) == {"kind", "return"}
    assert signature["kind"] is RequirementKind


# --------------------------------------------------------------------------
# E2 -- the preset survives the call tree, and F1 is falsified
# --------------------------------------------------------------------------


def test_the_preset_is_invisible_in_abstract_mode(
    environment: TypeEnvironment, units: list[tuple[str, str, str]]
) -> None:
    """`F1`, pinned. `T#30MS`, `T#250S` and `T#2S` are four orders of magnitude
    apart and the emitted model cannot tell them apart -- same text, same symbol
    map, same abstraction report. This is the defect `P14-E` exists to remove,
    and it stays pinned so that removing it cannot be mistaken for never having
    been there."""
    variants = _cylinder_variants(environment, units, "abstract")
    texts = {model.text for model in variants.values()}
    assert len(texts) == 1
    assert len({model.symbols for model in variants.values()}) == 1
    assert len({model.abstractions for model in variants.values()}) == 1


def test_the_preset_reaches_the_model_in_clock_mode(
    environment: TypeEnvironment, units: list[tuple[str, str, str]]
) -> None:
    """E2, and the direct falsification of the test above it. The same one-token
    substitution now produces three different models, and the difference is the
    counter bound -- derived through `FB_Debounce`'s `tDebounce` parameter,
    which is `F3`'s inlined-callee form and 11 of the 15 corpus instances."""
    variants = _cylinder_variants(environment, units, "clock")
    texts = {model.text for model in variants.values()}
    assert len(texts) == 3
    for preset, expected in CYLINDER_PRESETS.items():
        ticks = _clocked_symbols(variants[preset])
        assert ticks == {"FB_Cylinder.fbDebounce.tonDebounce": expected}


def test_the_defect_the_mode_exists_to_catch_is_now_expressible(
    environment: TypeEnvironment, units: list[tuple[str, str, str]]
) -> None:
    """`cylinder-clamp-debounce-units` seeds `T#250S` where `REQ-001` says the
    clamp debounces for 250 **milliseconds** -- four orders of magnitude, on a
    clamp. Restoring the specified value changes NOTHING about the abstract
    model and changes exactly the counter bound in the clocked one. That pair is
    what "the defect is expressible" means, and it is the whole warrant for the
    mode.

    The comparison is the fixture against itself with one token substituted, not
    against the container `FB_Cylinder`: the fixture is a trimmed standalone
    copy and the two differ in more than the preset, so comparing them would
    prove something else.
    """
    blocks = _fixture_blocks(units)["cylinder-clamp-debounce-units"]
    pou = blocks[0][0].split(".")[0]

    def emit(preset: str, mode: smv.TimerMode) -> SmvModel:
        return translate_pou(
            pou,
            [
                (member, kind, text.replace("T#250S", preset), line)
                for member, kind, text, line in blocks
            ],
            environment=environment,
            units=units,
            timer_mode=mode,
        )

    assert emit("T#250S", "abstract").text == emit("T#250MS", "abstract").text
    assert emit("T#250S", "clock").text != emit("T#250MS", "clock").text
    symbol = "FB_Cylinder.fbDebounce.tonDebounce"
    assert _clocked_symbols(emit("T#250S", "clock")) == {symbol: 25000}
    assert _clocked_symbols(emit("T#250MS", "clock")) == {symbol: 25}


def test_every_corpus_preset_resolves_to_the_tick_count_it_should(
    clocked: dict[str, SmvModel],
) -> None:
    """S-2's three forms, over both corpora at once. The table is spelled out
    rather than computed, so a resolver that started rounding differently, or
    reading a different `PT`, fails on the row it broke."""
    found = {
        (name, symbol): ticks
        for name, model in clocked.items()
        for symbol, ticks in _clocked_symbols(model).items()
    }
    assert found == CLOCKED_CORPUS


def test_a_gvl_constant_preset_is_resolved(clocked: dict[str, SmvModel]) -> None:
    """`GVL_Cip.T_CIP_CAUSTIC_WASH := T#300S`, read by `PRG_Cip` in both
    branches of its `IF`. The initialiser is in the GVL's declaration text, not
    at the call site."""
    model = clocked["PRG_Cip"]
    assert _clocked_symbols(model)["PRG_Cip.tonCipPhase"] == 30000
    origin = next(
        row.origin for row in model.symbols if row.st_symbol == "PRG_Cip.tonCipPhase"
    )
    assert "GVL_Cip.T_CIP_CAUSTIC_WASH" in origin
    assert "T#300S" in origin


def test_a_literal_preset_at_the_timers_own_call_site_is_resolved(
    clocked: dict[str, SmvModel],
) -> None:
    """`tonRunDelay(IN := stCmd.bRun, PT := T#200MS)` -- 2 of the 15, and the
    only form a literal-only resolver would have handled."""
    model = clocked["FB_Motor"]
    assert _clocked_symbols(model)["FB_Motor.tonRunDelay"] == 20
    origin = next(
        row.origin for row in model.symbols if row.st_symbol == "FB_Motor.tonRunDelay"
    )
    assert "T#200MS" in origin


def test_the_scan_time_is_an_input_and_not_baked_into_the_emitter(
    environment: TypeEnvironment, units: list[tuple[str, str, str]]
) -> None:
    """D-1: the value is a parameter from the first line, so the setting
    `P14-F` builds has something to set rather than a constant to refactor."""
    blocks = _container_blocks()["FB_Cylinder"]
    at_default = translate_pou(
        "FB_Cylinder", blocks, environment=environment, units=units, timer_mode="clock"
    )
    at_one = translate_pou(
        "FB_Cylinder",
        blocks,
        environment=environment,
        units=units,
        timer_mode="clock",
        scan_time_ms=1,
    )
    assert smv.DEFAULT_SCAN_TIME_MS == 10
    assert _clocked_symbols(at_default) == {"FB_Cylinder.fbDebounce.tonDebounce": 3}
    assert _clocked_symbols(at_one) == {"FB_Cylinder.fbDebounce.tonDebounce": 30}


def test_a_scan_time_that_is_not_a_positive_integer_is_refused(
    environment: TypeEnvironment, units: list[tuple[str, str, str]]
) -> None:
    """The `gt=0` constraint `P14-F` is handed, enforced at the one place that
    exists today. A zero step is a division by zero and a negative one is a
    tick count that runs backwards; neither is a model."""
    blocks = _container_blocks()["FB_Cylinder"]
    for bad in (0, -1):
        with pytest.raises(ValueError):
            translate_pou(
                "FB_Cylinder",
                blocks,
                environment=environment,
                units=units,
                timer_mode="clock",
                scan_time_ms=bad,
            )


# --------------------------------------------------------------------------
# E3 -- an unresolvable preset keeps the abstraction and is reported
# --------------------------------------------------------------------------


def test_an_unresolvable_preset_is_not_clocked(clocked: dict[str, SmvModel]) -> None:
    """S-4. `FB_Debounce` translated on its own has an unbound `tDebounce`.
    There is no honest tick count for it, so the timer stays `TON_abs` --
    guessing one would be the silent skip section 9.2 forbids, wearing a
    number."""
    model = clocked["FB_Debounce"]
    assert _clocked_instances(model) == {}
    assert _timer_instances(model) == ["tonDebounce"]


def test_an_unresolvable_preset_keeps_its_fairness_constraint(
    clocked: dict[str, SmvModel],
) -> None:
    """`0107` decision 5 is *per abstracted timer*, and this one is still
    abstracted."""
    assert len(_fairness_lines(clocked["FB_Debounce"])) == 1


def test_an_unresolvable_preset_is_reported_in_the_abstraction_list(
    clocked: dict[str, SmvModel], models: dict[str, SmvModel]
) -> None:
    """Reported, never silent -- and reported under its own marker, because an
    unresolved preset is not an out-of-subset construct and labelling it one
    would be a false statement in the model's own text."""
    model = clocked["FB_Debounce"]
    rows = [row for row in model.abstractions if row.reason == "timer-abs"]
    assert len(rows) == 1
    assert rows[0].smv_name == "tonDebounce"
    assert "tDebounce" in rows[0].text
    assert "[UNCLOCKED-PRESET]" in model.text
    assert "[OUT-OF-SUBSET] timer-abs" not in model.text
    # and the abstract-mode model says nothing of the kind
    assert not [
        row for row in models["FB_Debounce"].abstractions if row.reason == "timer-abs"
    ]


def test_the_unresolved_set_is_exactly_the_one_instance(
    clocked: dict[str, SmvModel],
) -> None:
    """Stated as a set so that a regression which stopped resolving the callee
    parameter -- 11 of 15, and the defect's own path -- fails here loudly rather
    than quietly emitting eleven more abstractions."""
    found = {
        (name, symbol)
        for name, model in clocked.items()
        for row in model.abstractions
        if row.reason == "timer-abs"
        for symbol in [smv.st_symbol_for(model, row.smv_name)]
    }
    assert found == UNCLOCKED_CORPUS


def test_a_model_may_be_mixed() -> None:
    """S-4: one clocked timer and one abstracted one in the same model. Neither
    corpus contains the shape, so it is built rather than looked for."""
    units = [
        (
            "FB_Mixed",
            "FUNCTION_BLOCK FB_Mixed\n"
            "VAR_INPUT\n\tbIn : BOOL;\n\ttUnbound : TIME;\nEND_VAR\n"
            "VAR\n\ttonKnown : TON;\n\ttonUnknown : TON;\nEND_VAR\n"
            "VAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n",
            "tonKnown(IN := bIn, PT := T#40MS);\n"
            "tonUnknown(IN := bIn, PT := tUnbound);\n"
            "bOut := tonKnown.Q AND tonUnknown.Q;\n",
        )
    ]
    environment = build_environment(units)
    blocks = [
        ("FB_Mixed", "declaration", units[0][1], 1),
        ("FB_Mixed", "implementation", units[0][2], 1),
    ]
    model = translate_pou(
        "FB_Mixed", blocks, environment=environment, units=units, timer_mode="clock"
    )
    assert _clocked_symbols(model) == {"FB_Mixed.tonKnown": 4}
    assert _timer_instances(model) == ["tonUnknown"]
    assert len(_fairness_lines(model)) == 1
    assert len([row for row in model.abstractions if row.reason == "timer-abs"]) == 1


# --------------------------------------------------------------------------
# E5 -- a clocked timer owes no fairness constraint; an abstracted one still does
# --------------------------------------------------------------------------


def test_a_clocked_timer_emits_no_fairness_constraint(
    clocked: dict[str, SmvModel],
) -> None:
    """S-3. `0107` decision 5 says *per abstracted timer*, and a clocked timer
    is not abstracted. `F5` measures that this is sound rather than merely
    textual: the clocked model returns the liveness verdict `true` AND leaves
    the quiet run standing, which is the pair the guarded constraint achieves
    and the opposite of what the naive one does."""
    for name, model in clocked.items():
        assert len(_fairness_lines(model)) == len(_timer_instances(model)), name
        for line in _fairness_lines(model):
            for instance in _clocked_instances(model):
                assert f"FAIRNESS (!{instance}" not in line
                assert f"{instance}.Q" not in line


def test_abstract_mode_still_emits_one_fairness_per_timer(
    models: dict[str, SmvModel],
) -> None:
    """`P14-D`'s D-6, restated here because `P14-E` is the block that could have
    broken it without any test noticing."""
    for name, model in models.items():
        assert len(_fairness_lines(model)) == len(_timer_instances(model)), name


def test_the_corpus_fairness_count_moves_from_fifteen_to_one(
    models: dict[str, SmvModel], clocked: dict[str, SmvModel]
) -> None:
    """The whole of S-3 in two numbers: fifteen abstracted timers owe fifteen
    constraints, and the one that stays abstracted owes the one that is left."""
    assert sum(len(_fairness_lines(model)) for model in models.values()) == 15
    assert sum(len(_fairness_lines(model)) for model in clocked.values()) == 1


# --------------------------------------------------------------------------
# E6 -- the assumption is stated where a reader will meet it
# --------------------------------------------------------------------------


def test_a_clocked_model_declares_the_scan_time_it_assumes(
    clocked: dict[str, SmvModel],
) -> None:
    """Section 9.2's own rule, applied to the modelling choice this block adds:
    a model that assumes a scan rate and does not say so is exactly the shape it
    forbids. `F7` is why the value is stated rather than derived -- nothing this
    product ingests carries a scan period."""
    for name, model in clocked.items():
        if not _clocked_instances(model):
            continue
        assert "BOUNDED CLOCK" in model.text, name
        assert f"one SMV step is {smv.DEFAULT_SCAN_TIME_MS} ms" in model.text, name


def test_an_abstract_model_claims_no_scan_time(models: dict[str, SmvModel]) -> None:
    for name, model in models.items():
        assert "BOUNDED CLOCK" not in model.text, name


def test_every_clocked_timer_names_its_preset_and_its_ticks_in_the_text(
    clocked: dict[str, SmvModel],
) -> None:
    """The tick count is a bare integer in the instance declaration; on its own
    that is a number with no units and no provenance. The header names the ST
    preset beside it for every clocked instance in the model."""
    for name, model in clocked.items():
        for instance, ticks in _clocked_instances(model).items():
            assert f"--   {instance} : PT = " in model.text, (name, instance)
            assert f"= {ticks} ticks" in model.text, (name, instance)


def test_every_clocked_timer_names_its_preset_and_its_ticks_in_the_symbol_map(
    clocked: dict[str, SmvModel],
) -> None:
    """E6's other half, and the one a counterexample renderer reads. The origin
    carries the ST preset, the tick count and the scan step it was taken at."""
    for name, model in clocked.items():
        ticks = _clocked_instances(model)
        for row in model.symbols:
            if row.smv_name not in ticks:
                continue
            assert row.origin.startswith("bounded clock: PT = "), (name, row)
            assert f"= {ticks[row.smv_name]} ticks" in row.origin
            assert f"at {smv.DEFAULT_SCAN_TIME_MS} ms/scan" in row.origin


def test_the_symbol_map_of_a_clocked_model_is_still_complete(
    clocked: dict[str, SmvModel],
) -> None:
    """`P14-D`'s completeness invariant, re-asserted in the new mode rather than
    assumed to survive it."""
    for name, model in clocked.items():
        mapped = {row.smv_name for row in model.symbols}
        for identifier in _declared_identifiers(model):
            assert identifier in mapped, (name, identifier)


# --------------------------------------------------------------------------
# E4's text half, and S-7 -- the abstract path did not move
# --------------------------------------------------------------------------


def test_the_mode_reaches_only_models_that_carry_a_timer(
    models: dict[str, SmvModel], clocked: dict[str, SmvModel]
) -> None:
    """S-7. The 31 timer-free models are byte-identical across the two modes,
    which is what proves the switch reaches timers and nothing else. A
    regression in the default path would otherwise be invisible behind a block
    whose attention is entirely on the new one."""
    timerless = [name for name, model in models.items() if not _timer_instances(model)]
    assert len(timerless) == 31
    for name in timerless:
        assert clocked[name].text == models[name].text, name
        assert clocked[name].symbols == models[name].symbols, name
        assert clocked[name].abstractions == models[name].abstractions, name


def test_both_modes_emit_all_forty_four(
    models: dict[str, SmvModel], clocked: dict[str, SmvModel]
) -> None:
    assert len(models) == 44
    assert len(clocked) == 44
    for name, model in clocked.items():
        assert "MODULE main" in model.text, name
        assert model.text.endswith("\n"), name


def test_thirteen_models_carry_a_timer_and_none_carries_more_than_two(
    models: dict[str, SmvModel],
) -> None:
    """`F2`, pinned: the multiplication `0107` decision 2 warns about is bounded
    at two in this corpus, and `F4` priced exactly that shape."""
    counts = {
        name: len(_timer_instances(model))
        for name, model in models.items()
        if _timer_instances(model)
    }
    assert len(counts) == 13
    assert sum(counts.values()) == 15
    assert max(counts.values()) == 2


# --------------------------------------------------------------------------
# S-1 -- one parameterised module, not one per tick count
# --------------------------------------------------------------------------


def test_one_parameterised_clock_module_serves_every_preset(
    clocked: dict[str, SmvModel],
) -> None:
    """`F10` tested the assumption instead of taking it: NuSMV accepts a
    variable whose range bound is a module parameter, so `PRG_Cip`'s `T#300S`
    and `T#50MS` share one `MODULE TON_clk` rather than forcing an emitter that
    duplicates a module per distinct preset."""
    model = clocked["PRG_Cip"]
    assert sorted(_clocked_instances(model).values()) == [5, 30000]
    assert model.text.count("MODULE TON_clk") == 1
    assert "MODULE TON_abs" not in model.text


def test_a_clocked_model_declares_no_module_it_does_not_use(
    clocked: dict[str, SmvModel],
) -> None:
    for name, model in clocked.items():
        for module in ("TON_clk", "TOF_clk", "TP_clk", "TON_abs", "TOF_abs", "TP_abs"):
            declared = f"MODULE {module}(" in model.text
            used = re.search(rf"^\s{{2}}\w+\s*:\s*{module}\(", model.text, re.M)
            assert declared == bool(used), (name, module)


# --------------------------------------------------------------------------
# S-5, S-6 -- the paths this corpus does not reach, pinned synthetically
# --------------------------------------------------------------------------


def _one_timer_unit(kind: str, preset: str) -> list[tuple[str, str, str]]:
    return [
        (
            "FB_Synth",
            "FUNCTION_BLOCK FB_Synth\n"
            "VAR_INPUT\n\tbIn : BOOL;\nEND_VAR\n"
            f"VAR\n\tfbT : {kind};\nEND_VAR\n"
            "VAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n",
            f"fbT(IN := bIn, PT := {preset});\nbOut := fbT.Q;\n",
        )
    ]


def _synthetic_model(
    kind: str, preset: str, scan_time_ms: int = smv.DEFAULT_SCAN_TIME_MS
) -> SmvModel:
    units = _one_timer_unit(kind, preset)
    environment = build_environment(units)
    blocks = [
        ("FB_Synth", "declaration", units[0][1], 1),
        ("FB_Synth", "implementation", units[0][2], 1),
    ]
    return translate_pou(
        "FB_Synth",
        blocks,
        environment=environment,
        units=units,
        timer_mode="clock",
        scan_time_ms=scan_time_ms,
    )


@pytest.mark.parametrize(
    ("preset", "ticks"),
    [
        ("T#25MS", 3),
        ("T#10MS", 1),
        ("T#1MS", 1),
        ("T#2S", 200),
        ("T#1M30S", 9000),
        ("T#1H", 360000),
        ("TIME#40MS", 4),
        ("t#40ms", 4),
    ],
)
def test_a_preset_that_is_not_a_whole_number_of_scans_rounds_up(
    preset: str, ticks: int
) -> None:
    """S-5. `T#25MS` at a 10 ms step is 3 ticks, not 2: rounding up makes the
    modelled timer fire NO EARLIER than the real one, so an interlock modelled
    this way is never modelled as faster than it is. No corpus preset needs it
    -- every one is a whole multiple of 10 ms -- so the pin is synthetic, on
    `P14-D`'s own precedent that a branch no test enters is a branch nobody has
    read. `T#1MS` is the floor: a preset shorter than one scan is one scan,
    because a PLC cannot resolve finer than its own cycle."""
    model = _synthetic_model("TON", preset)
    assert _clocked_symbols(model) == {"FB_Synth.fbT": ticks}


def test_a_rounded_preset_says_that_it_was_rounded() -> None:
    """The reader can see the approximation rather than infer it."""
    model = _synthetic_model("TON", "T#25MS")
    origin = next(
        row.origin for row in model.symbols if row.st_symbol == "FB_Synth.fbT"
    )
    assert "rounded up" in origin
    assert "T#25MS" in origin
    exact = next(
        row.origin
        for row in _synthetic_model("TON", "T#20MS").symbols
        if row.st_symbol == "FB_Synth.fbT"
    )
    assert "rounded up" not in exact


@pytest.mark.parametrize("kind", ["TON", "TOF", "TP"])
def test_all_three_timer_types_have_a_clock_form(kind: str) -> None:
    """S-6. Neither corpus contains a single `TOF` or `TP` instance, so shipping
    clock support for `TON` alone would leave two of three timer types to be
    discovered as absent by whoever first meets one. `P14-D` shipped abstract
    forms for all three on the same reasoning and pinned the unreachable ones
    synthetically; this follows it."""
    model = _synthetic_model(kind, "T#40MS")
    assert _clocked_symbols(model) == {"FB_Synth.fbT": 4}
    assert f"MODULE {kind}_clk(" in model.text
    assert _fairness_lines(model) == []


#: The three clock modules' semantics, pinned line for line. `P14-E` shipped
#: them with `Q` GUARDED BY THE TRIGGER, where the brief's hand probe and `F4`,
#: `F5` and `F10`'s measurements used the bare `Q := et = PT`. The difference is
#: one scan and it is in the unsafe direction: `next(et)` resets on `!trig`, so
#: an unguarded `Q` stays asserted for the scan after the input falls, and a
#: `TON` whose output lags its input by a cycle is a worse model than the
#: abstraction it replaces. It also makes all three total over `PT >= 1`, which
#: `_ticks_for`'s floor guarantees. Reversible, no public contract, and this is
#: the test that pins it. `P15R-F` (`0126`) guarded the TP rise arm with
#: `et >= PT` so a mid-pulse fall-and-rise no longer restarts the counter
#: (`P15E-06`); this list was edited in the same commit as that body.
#: `P16R-J` (`0169`, amending `0126` decision 5 for `TP_clk`; `TON_clk` and
#: `TOF_clk` had no record) added `run` and `held`: `Q` holds on a skipped
#: scan, reset and start need a call, and a running counter counts across a
#: skip in wall time. Edited in the same commit as those bodies.
CLOCK_MODULE_BODIES = {
    "TON": [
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
    ],
    "TOF": [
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
    ],
    "TP": [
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
    ],
}


#: `fbT` is called twice with two DIFFERENT presets and `fbSame` twice with
#: the same one, in one POU, so the guard below is shown to fire on
#: disagreement rather than on repetition.
TWICE_DECLARATION = "FUNCTION_BLOCK FB_Twice\nVAR_INPUT\n\tbIn : BOOL;\n\tbPick : BOOL;\nEND_VAR\nVAR\n\tfbT : TON;\n\tfbSame : TON;\nEND_VAR\nVAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n"

TWICE_IMPLEMENTATION = "IF bPick THEN\n\tfbT(IN := bIn, PT := T#40MS);\n\tfbSame(IN := bIn, PT := T#70MS);\nELSE\n\tfbT(IN := bIn, PT := T#900MS);\n\tfbSame(IN := bIn, PT := T#70MS);\nEND_IF\nbOut := fbT.Q AND fbSame.Q;\n"


def test_one_instance_called_twice_with_two_presets_keeps_the_abstraction() -> None:
    """There is no honest single tick count for it, so it does not get one.

    Taking the last call's value would put a number in the model that only ONE
    of the two call sites says -- the same failure as guessing an unresolved
    preset, arrived at from the other direction. `PRG_Cip` calls `tonCipPhase`
    in both arms of an `IF` with the SAME preset and is clocked normally, which
    is the case that shows this is a guard on DISAGREEMENT and not on repetition.
    Neither corpus disagrees with itself, so the pin is synthetic.
    """
    units = [("FB_Twice", TWICE_DECLARATION, TWICE_IMPLEMENTATION)]
    environment = build_environment(units)
    blocks = [
        ("FB_Twice", "declaration", units[0][1], 1),
        ("FB_Twice", "implementation", units[0][2], 1),
    ]
    model = translate_pou(
        "FB_Twice", blocks, environment=environment, units=units, timer_mode="clock"
    )
    assert _clocked_symbols(model) == {"FB_Twice.fbSame": 7}
    assert _timer_instances(model) == ["fbT"]
    assert len(_fairness_lines(model)) == 1
    rows = [row for row in model.abstractions if row.reason == "timer-abs"]
    assert [row.smv_name for row in rows] == ["fbT"]
    # The report names BOTH presets, because a reader whose model lost a timer
    # needs to know which two call sites disagreed and by how much.
    assert "two call sites give it different presets" in rows[0].text
    assert "T#40MS" in rows[0].text
    assert "T#900MS" in rows[0].text


@pytest.mark.parametrize("kind", ["TON", "TOF", "TP"])
def test_a_clock_modules_semantics_are_pinned_line_for_line(kind: str) -> None:
    """The counter is the whole of what the mode adds, so its transition
    relation is pinned rather than described. A change here is a change to what
    every timing verdict means, and it should have to edit this list."""
    text = _synthetic_model(kind, "T#40MS").text
    body = text.split(f"MODULE {kind}_clk(")[0].splitlines()
    start = len(body)
    lines = text.splitlines()
    emitted: list[str] = []
    for line in lines[start:]:
        if not line.strip():
            break
        emitted.append(line)
    assert emitted == CLOCK_MODULE_BODIES[kind]


@pytest.mark.parametrize("kind", ["TON", "TOF", "TP"])
def test_every_clock_module_bounds_its_counter_by_the_parameter(kind: str) -> None:
    """The state cost is the tick count and nothing else: one counter per timer,
    bounded by `PT`, with no second variable carrying the same information."""
    model = _synthetic_model(kind, "T#40MS")
    body = model.text.split(f"MODULE {kind}_clk(")[1].split("MODULE ")[0]
    assert "et : 0..PT;" in body
    assert "Q :=" in body


@pytest.mark.parametrize(
    "preset", ["tUnknown", "T#-5S", "T#", "T#XYZ", "REAL#1.5", "17", "T#1S1S"]
)
def test_a_preset_that_is_not_a_duration_does_not_clock(preset: str) -> None:
    """A resolver that accepted any of these would put a number in the model
    that no ST text says. `T#1S1S` is the one that would slip past a lazier
    grammar: the units must be in descending order and each may appear once."""
    units = [
        (
            "FB_Synth",
            "FUNCTION_BLOCK FB_Synth\n"
            "VAR_INPUT\n\tbIn : BOOL;\n\ttUnknown : TIME;\nEND_VAR\n"
            "VAR\n\tfbT : TON;\nEND_VAR\n"
            "VAR_OUTPUT\n\tbOut : BOOL;\nEND_VAR\n",
            f"fbT(IN := bIn, PT := {preset});\nbOut := fbT.Q;\n",
        )
    ]
    environment = build_environment(units)
    blocks = [
        ("FB_Synth", "declaration", units[0][1], 1),
        ("FB_Synth", "implementation", units[0][2], 1),
    ]
    model = translate_pou(
        "FB_Synth", blocks, environment=environment, units=units, timer_mode="clock"
    )
    assert _clocked_instances(model) == {}
    assert _timer_instances(model) == ["fbT"]


def test_a_positional_preset_is_read() -> None:
    """`fbT(bIn, T#40MS)` -- IEC allows the actuals unlabelled, and the corpus
    never does it. `PT` is the second formal of all three timer types."""
    units = _one_timer_unit("TON", "T#40MS")
    units = [
        (
            name,
            declaration,
            implementation.replace("fbT(IN := bIn, PT := T#40MS)", "fbT(bIn, T#40MS)"),
        )
        for name, declaration, implementation in units
    ]
    environment = build_environment(units)
    blocks = [
        ("FB_Synth", "declaration", units[0][1], 1),
        ("FB_Synth", "implementation", units[0][2], 1),
    ]
    positional = translate_pou(
        "FB_Synth", blocks, environment=environment, units=units, timer_mode="clock"
    )
    assert _clocked_symbols(positional) == {"FB_Synth.fbT": 4}


# --------------------------------------------------------------------------
# P14-G / E6 -- symbol_lookup: the exact-match inverse of `st_symbol_for`
#
# `0113` decision 6. Properties are stored in the engineer's ST symbol names
# and consumed in the engine's, and no spelling rule connects the two. Each
# test below is one of the four measured families, the synthetic collision, or
# the ambiguity that made an exact-match lookup the only mechanism.
# --------------------------------------------------------------------------


def test_symbol_lookup_answers_the_four_families_a_spelling_rule_gets_wrong(
    conveyor: SmvModel,
) -> None:
    """The measurement behind `0113` decision 6, restated as an assertion.

    Every right-hand value below differs from what "take the last segment and
    replace dots with underscores" would produce, and each is a different
    reason:

    - a **GVL global** keeps its module prefix rather than losing it;
    - a **timer output** keeps a real dot, because the timer is an SMV
      submodule and `Q` is its field -- so the SMV namespace is not even flat
      and the naive rule is wrong in both directions at once;
    - a **timer input** is renamed `_trig`, a name that appears nowhere in the
      ST at all;
    - an **over-approximated location** exists beside the state row and must
      not be the answer.
    """
    assert (
        smv_name_for(conveyor, "GVL_Io.xPalletizerSensor")
        == "GVL_Io_xPalletizerSensor"
    )
    assert (
        smv_name_for(conveyor, "GVL_Plant.bEStopActive") == "GVL_Plant_bEStopActive"
    )
    assert (
        smv_name_for(conveyor, "FB_Conveyor.fbSensor.fbDebounce.tonDebounce.Q")
        == "fbSensor_fbDebounce_tonDebounce.Q"
    )
    assert (
        smv_name_for(conveyor, "FB_Conveyor.fbSensor.fbDebounce.tonDebounce.IN")
        == "fbSensor_fbDebounce_tonDebounce_trig"
    )


def test_symbol_lookup_returns_the_state_row_not_the_over_approximation(
    conveyor: SmvModel,
) -> None:
    """`FB_Conveyor.fbInterlock.fbAlarmManager.bCriticalActive` carries **two**
    non-intermediate rows: the inlined `VAR_OUTPUT` that is real state, and a
    free input standing for the same location because the loop above it may run
    past `MAX_LOOP_UNROLL`. The state row is the answer.

    This is one of the 24 measured symbols the third gate option -- refuse every
    ambiguous name -- would have discarded, and it is in this release's flagship
    trace, which is why that option was refused.
    """
    symbol = "FB_Conveyor.fbInterlock.fbAlarmManager.bCriticalActive"
    rows = [
        row
        for row in conveyor.symbols
        if row.st_symbol == symbol and " after write " not in row.origin
    ]
    assert len(rows) == 2, [row.origin for row in rows]
    assert any(row.origin.startswith("over-approximated: ") for row in rows)

    resolved = smv_name_for(conveyor, symbol)
    assert resolved == "fbInterlock_fbAlarmManager_bCriticalActive"
    assert not resolved.endswith("_nd1")


def test_symbol_lookup_never_answers_with_a_mid_scan_intermediate(
    conveyor: SmvModel,
) -> None:
    """622 of the corpus's 966 rows are intermediates -- the value of one
    location part-way through one scan. A property resolved onto one would be a
    claim about a moment inside a scan rather than about the location, so none
    of them is ever the answer.
    """
    intermediates = [
        row for row in conveyor.symbols if " after write " in row.origin
    ]
    assert intermediates, "the fixture no longer exercises the case"
    for row in intermediates:
        assert smv_name_for(conveyor, row.st_symbol) != row.smv_name


def test_symbol_lookup_round_trips_against_st_symbol_for_over_the_corpus(
    population: list[tuple[str, str, list[tuple[str, str, str, int]]]],
    units: list[tuple[str, str, str]],
) -> None:
    """The two directions agree on every state symbol the 32 container POUs
    produce. Stated over the whole corpus rather than a sample, because the
    measurement that justified adding this function at all was a corpus-wide
    one: 131 of 344 non-intermediate rows are unreachable by any naming rule.
    """
    environment = build_environment(units)
    blocks = _container_blocks()
    tested = 0
    for pou, block_list in blocks.items():
        model = translate_pou(
            pou, block_list, environment=environment, units=units
        )
        seen: set[str] = set()
        for row in model.symbols:
            if " after write " in row.origin or row.st_symbol in seen:
                continue
            if row.origin.startswith("over-approximated: "):
                continue
            seen.add(row.st_symbol)
            tested += 1
            name = smv_name_for(model, row.st_symbol)
            assert name is not None, (pou, row.st_symbol)
            assert st_symbol_for(model, name) == row.st_symbol, (pou, name)

    assert tested >= 300, f"only {tested} state symbols reached the round trip"


def test_symbol_lookup_returns_none_rather_than_guessing() -> None:
    """A symbol the map does not carry has no answer, and the answer is
    `None` -- never a name assembled from the parts of the request. A guess
    here would reach the engine as an identifier that resolves to some other
    signal, and the proof would quietly become a proof about something else.
    """
    model = _synthetic(
        "FUNCTION_BLOCK FB_S\nVAR\n\tbFlag : BOOL;\nEND_VAR",
        "bFlag := NOT bFlag;",
    )
    assert smv_name_for(model, "FB_S.bNothingLikeThis") is None
    assert smv_name_for(model, "bFlag") is None
    assert smv_name_for(model, "") is None


def test_symbol_lookup_separates_two_symbols_whose_naive_forms_collide() -> None:
    """`_fresh` disambiguates, so the map is **not injective in the ST
    direction**: `FB_Outer.fbA.b` becomes `fbA_b` and `FB_Outer.fbA_b` becomes
    `fbA_b_2`.

    Demonstrated on a synthetic pair rather than found by luck, because the
    tracked corpus does not happen to contain one -- which is the point. A rule
    that survives this corpus is not a rule that survives a customer's project,
    and a lookup that collapsed these two would resolve a property about one
    signal onto the other with nothing to show for it.
    """
    inner_decl = "FUNCTION_BLOCK FB_Inner\nVAR_OUTPUT\n\tb : BOOL;\nEND_VAR"
    outer_decl = (
        "FUNCTION_BLOCK FB_Outer\nVAR\n\tfbA_b : BOOL;\n\tfbA : FB_Inner;\nEND_VAR"
    )
    outer_impl = "fbA();\nfbA_b := fbA.b;"
    units = [
        ("FB_Inner", inner_decl, "b := TRUE;"),
        ("FB_Outer", outer_decl, outer_impl),
    ]
    model = translate_pou(
        "FB_Outer",
        [
            ("FB_Outer", "declaration", outer_decl, 1),
            ("FB_Outer", "implementation", outer_impl, 1),
        ],
        environment=build_environment(units),
        units=units,
    )

    first = smv_name_for(model, "FB_Outer.fbA.b")
    second = smv_name_for(model, "FB_Outer.fbA_b")
    assert first == "fbA_b"
    assert second == "fbA_b_2"
    assert first != second


# --------------------------------------------------------------------------
# `0169` (`P16R-J`) -- the timers model the real behaviour
# --------------------------------------------------------------------------

_GUARDED_DECL = (
    "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbEnable : BOOL;\n\tbIn : BOOL;\nEND_VAR\n"
    "VAR_OUTPUT\n\tbOut : BOOL;\n\tbEdge : BOOL;\nEND_VAR\n"
    "VAR\n\ttonX : TON;\n\trtrigX : R_TRIG;\nEND_VAR\n"
)

_GUARDED_IMPL = (
    "IF bEnable THEN\n\ttonX(IN := bIn, PT := T#1S);\n\trtrigX(CLK := bIn);\nEND_IF\n"
    "bOut := tonX.Q;\nbEdge := rtrigX.Q;\n"
)


def test_a_timer_bound_in_both_arms_is_driven_by_the_disjunction_of_both(
    models: dict[str, SmvModel],
) -> None:
    """`P16M8-01`, `0169` decision 2. `PRG_Cip.tonCipPhase` is called in both
    arms of one `IF`; before this the last site won, the instance was
    `TON_abs(tonCipPhase_trig_2)` with `tonCipPhase_trig_2` identically
    FALSE, and `AG !PRG_Cip.tonCipPhase.Q` proved against a PLC on which the
    timer fires after 300 s of `Running`. Now the instance is declared over
    the disjunction of every site's guarded input and over `run` = the
    disjunction of the sites' guards, and its `.IN` answers the disjunction.
    """
    model = models["PRG_Cip"]
    text = model.text
    assert (
        "  tonCipPhase : TON_abs(tonCipPhase_trig_all, tonCipPhase_run);"
        "  -- PRG_Cip.tonCipPhase"
    ) in text
    assert "  tonCipPhase_trig_all := (tonCipPhase_trig | tonCipPhase_trig_2);" in text
    assert (
        "  tonCipPhase_run := ((eStationState = Running) "
        "| (!(eStationState = Running)));"
    ) in text
    assert "FAIRNESS (!tonCipPhase_trig_all | tonCipPhase.Q)" in text
    assert "TON_abs(tonCipPhase_trig_2)" not in text
    assert smv_name_for(model, "PRG_Cip.tonCipPhase.IN") == "tonCipPhase_trig_all"
    assert smv_name_for(model, "PRG_Cip.tonCipPhase.CALLED") == "tonCipPhase_run"
    origins = {row.smv_name: row.origin for row in model.symbols}
    assert "call site 1 of 2" in origins["tonCipPhase_trig"]
    assert "call site 2 of 2" in origins["tonCipPhase_trig_2"]


#: Probe K of the `P16-M8` review: the nine instances in four PROGRAMs that
#: carry a second binding on the container corpus.
SECOND_BINDINGS = {
    ("PRG_Capper", "fbCylinder_fbDebounce_tonDebounce", "trig"),
    ("PRG_Capper", "fbCylinder_fbEdgeLatch_ftrigReset", "clk"),
    ("PRG_Capper", "fbCylinder_fbEdgeLatch_rtrigIn", "clk"),
    ("PRG_Cip", "fbValve_fbDebounce_tonDebounce", "trig"),
    ("PRG_Cip", "tonCipPhase", "trig"),
    ("PRG_Filler", "fbValve_fbDebounce_tonDebounce", "trig"),
    ("PRG_Palletizer", "fbCylinder_fbDebounce_tonDebounce", "trig"),
    ("PRG_Palletizer", "fbCylinder_fbEdgeLatch_ftrigReset", "clk"),
    ("PRG_Palletizer", "fbCylinder_fbEdgeLatch_rtrigIn", "clk"),
}


def test_the_nine_corpus_instances_with_a_second_binding_each_carry_both(
    models: dict[str, SmvModel],
) -> None:
    """Every container-corpus instance bound at two sites is declared over
    its `_all` disjunction and its `_run`, and there are exactly nine."""
    roots = set(_container_blocks())
    found: set[tuple[str, str, str]] = set()
    for name, model in models.items():
        if name not in roots:
            continue
        for line in _main_module(model.text):
            match = re.match(r"^\s{2}(\w+)_(trig|clk)_all :=", line)
            if match is None:
                continue
            instance, port = match.group(1), match.group(2)
            found.add((name, instance, port))
            assert re.search(
                rf"^\s{{2}}{instance} : \w+\({instance}_{port}_all, {instance}_run(?:, \d+)?\);",
                model.text,
                re.MULTILINE,
            ), (name, instance)
    assert found == SECOND_BINDINGS


def test_a_call_skipped_by_a_guard_holds_the_instance() -> None:
    """`P16M8-02`, `0169` decisions 1 and 2 (probe D). The guard is conjoined
    into the trigger, as it was, AND into the edge's clock, which it was not;
    and the instance is declared over `run` = the guard, so on a skipped
    scan `Q` holds the output register instead of reading `IN = FALSE`.
    `AG (!bEnable -> !tonX.Q)` no longer proves."""
    model = _synthetic(_GUARDED_DECL, _GUARDED_IMPL)
    text = model.text
    assert "  tonX : TON_abs(tonX_trig, tonX_run);  -- FB_S.tonX" in text
    assert "  rtrigX : RTRIG_exact(rtrigX_clk, rtrigX_run);  -- FB_S.rtrigX" in text
    assert "  tonX_trig := (bEnable & bIn);" in text
    assert "  rtrigX_clk := (bEnable & bIn);" in text
    assert "  tonX_run := bEnable;" in text
    assert "  rtrigX_run := bEnable;" in text
    assert smv_name_for(model, "FB_S.tonX.CALLED") == "tonX_run"
    assert smv_name_for(model, "FB_S.rtrigX.CALLED") == "rtrigX_run"
    assert "  Q := run ? (trig & fired) : held;" in text
    assert "  Q := run ? (clk & !previous) : held;" in text
    clocked = _synthetic(_GUARDED_DECL, _GUARDED_IMPL, timer_mode="clock")
    assert "  tonX : TON_clk(tonX_trig, tonX_run, 100);  -- FB_S.tonX" in clocked.text


def test_an_unguarded_call_site_passes_the_literal_true_as_run() -> None:
    """A single-site instance's emission is byte-identical to before plus the
    `run` argument, `TRUE` when the site is unguarded -- so `smv_name_for`
    still answers `_trig` for its `.IN` and nothing for `.CALLED`."""
    model = _abs_model("TON")
    assert "  fbT : TON_abs(fbT_trig, TRUE);  -- FB_S.fbT" in model.text
    assert "fbT_run" not in model.text
    assert smv_name_for(model, "FB_S.fbT.IN") == "fbT_trig"
    assert smv_name_for(model, "FB_S.fbT.CALLED") is None


@pytest.mark.parametrize(
    ("shape", "implementation", "lines"),
    [
        (
            "two calls in sequence",
            "tonX(IN := bIn, PT := T#1S);\nbOut := tonX.Q;\n"
            "tonX(IN := bEnable, PT := T#1S);\nbEdge := tonX.Q;\n",
            (1, 3),
        ),
        (
            "inside an arm and after the IF",
            "IF bEnable THEN\n\ttonX(IN := bIn, PT := T#1S);\nEND_IF\n"
            "tonX(IN := bIn, PT := T#1S);\nbOut := tonX.Q;\n",
            (2, 4),
        ),
        (
            "two IFs with complementary guards",
            "IF bEnable THEN\n\ttonX(IN := bIn, PT := T#1S);\nEND_IF\n"
            "IF NOT bEnable THEN\n\ttonX(IN := bIn, PT := T#1S);\nEND_IF\n"
            "bOut := tonX.Q;\n",
            (2, 5),
        ),
    ],
    ids=["sequence", "arm_then_after", "complementary_ifs"],
)
def test_two_calls_on_one_path_leave_the_instance_unmodelled(
    shape: str, implementation: str, lines: tuple[int, int]
) -> None:
    """`0169` decision 2's third part (answer 15: `unverifiable`, not
    modelled). Exclusivity is decided by the branch path, never by reading
    the guards, so two `IF`s with complementary conditions are a double call
    too. The instance is not declared, binds no trigger and owes no fairness
    line; every read of its `.Q` is a fresh recorded nondet, so `smv_name_for`
    answers `None` and a property naming it reaches the engine unresolved.
    Not the brief's `smv.py:3321` shape (`0169` decision 3): that would have
    kept the instance and returned a verdict."""
    model = _synthetic(_GUARDED_DECL, implementation)
    text = model.text
    assert not any(re.match(r"^\s{2}tonX : ", line) for line in text.splitlines()), shape
    assert "tonX_trig" not in text, shape
    assert _fairness_lines(model) == [], shape
    reason = (
        f"called twice on one path in one scan (lines {lines[0]} and {lines[1]}), "
        "so the order of the two calls is not modelled"
    )
    assert f"--   FB_S.tonX : TON -- not modelled, {reason}" in text, shape
    rows = [row for row in model.symbols if row.st_symbol == "FB_S.tonX.Q"]
    assert rows, shape
    assert all(row.origin == f"over-approximated: {reason}" for row in rows), shape
    assert smv_name_for(model, "FB_S.tonX.Q") is None, shape
    assert "  bOut := tonX_nd1;" in text, shape
    if shape == "two calls in sequence":
        # One fresh input PER READ: the two reads straddle the two calls and
        # may differ, so one shared input would delete a real run.
        assert "  bEdge := tonX_nd2;" in text
        assert [row.smv_name for row in rows] == ["tonX_nd1", "tonX_nd2"]


def test_case_arms_are_mutually_exclusive_call_sites_too() -> None:
    """The branch path is pushed around every `CASE` arm as it is around every
    `IF` body, so a timer called from two arms of one `CASE` gets the
    disjunction rather than the double-call verdict."""
    model = _synthetic(
        _GUARDED_DECL,
        "CASE bEnable OF\n\tTRUE:\n\t\ttonX(IN := bIn, PT := T#1S);\n"
        "\tFALSE:\n\t\ttonX(IN := NOT bIn, PT := T#1S);\nEND_CASE\nbOut := tonX.Q;\n",
    )
    assert "  tonX : TON_abs(tonX_trig_all, tonX_run);  -- FB_S.tonX" in model.text
    assert "  tonX_trig_all := (tonX_trig | tonX_trig_2);" in model.text


def test_the_for_counter_is_over_approximated_after_the_loop() -> None:
    """`P16M8-03`, `0169` decision 5 (probe A). The counter was the last
    unrolled value after the loop -- `0sd16_4` after an early `EXIT`,
    `0sd16_8` (the unroll bound, a number no ST text says) after a
    non-literal bound -- so `AG (nFirst <> 2)` proved for the search-loop
    idiom `nFirst := nI`. IEC 61131-3 leaves the value to the implementation;
    the counter is a recorded nondet after every loop, and each unrolled
    round still sees its literal inside."""
    declaration = (
        "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\taFlags : ARRAY[1..4] OF BOOL;\n"
        "\tnLimit : INT;\nEND_VAR\nVAR\n\tnI : INT;\n\tnFirst : INT;\n"
        "\tnLast : INT;\nEND_VAR\n"
    )
    reason = "over-approximated: the FOR counter's value after the loop is not modelled"
    early_exit = _synthetic(
        declaration,
        "nFirst := 0;\nFOR nI := 1 TO 4 DO\n\tIF aFlags[nI] THEN\n\t\tEXIT;\n"
        "\tEND_IF\nEND_FOR\nnFirst := nI;\n",
    )
    rows = [row for row in early_exit.symbols if row.st_symbol == "FB_S.nI"]
    assert [row.origin for row in rows if row.origin.startswith("over-")] == [reason]
    assert "nI := 0sd16_4" not in early_exit.text
    assert re.search(r"^\s{2}nI__\d+ := nI_nd\d+;$", early_exit.text, re.MULTILINE)
    open_bound = _synthetic(
        declaration, "FOR nI := 1 TO nLimit DO\n\tnLast := nI;\nEND_FOR\nnFirst := nI;\n"
    )
    rows = [row for row in open_bound.symbols if row.st_symbol == "FB_S.nI"]
    assert [row.origin for row in rows if row.origin.startswith("over-")] == [reason]
    assert "nI := 0sd16_8" not in open_bound.text
    # Inside the loop each unrolled round still sees its literal: the eighth
    # round writes `nLast` with `0sd16_8`, the value that is no longer the
    # counter's after the loop.
    assert re.search(r"^\s{2}nLast__8 := .*0sd16_8", open_bound.text, re.MULTILINE)


_E_STATE = (
    "E_State",
    "TYPE E_State :\n(\n\tInit := 0,\n\tIdle := 1,\n\tRun := 2\n);\nEND_TYPE\n",
    "",
)

_ENUM_DECL = (
    "FUNCTION_BLOCK FB_S\nVAR_INPUT\n\tbGo : BOOL;\nEND_VAR\n"
    "VAR_OUTPUT\n\tbMotor : BOOL;\n\tbSeen : BOOL;\nEND_VAR\n"
    "VAR\n\teState : E_State := E_State.Run;\nEND_VAR\n"
)


def _enum_model(implementation: str, declaration: str = _ENUM_DECL) -> SmvModel:
    units = [("FB_S", declaration, implementation), _E_STATE]
    return translate_pou(
        "FB_S",
        [("FB_S", "declaration", declaration, 1), ("FB_S", "implementation", implementation, 1)],
        environment=build_environment(units),
        units=units,
    )


@pytest.mark.parametrize("separator", [".", "#"])
def test_a_qualified_enum_label_is_a_label_and_the_initialiser_reads_it(
    separator: str,
) -> None:
    """`P16M8-04`, `0169` decision 6 (probe B). `E_State.Init:` was not a
    label to `_CASE_LABEL_RE`, so it was fused into the arm's first statement
    and that statement died in `_ParseError` with no row: `bMotor` had no row
    in the model of a state machine that sets it, and `init(eState)` was the
    first literal for a declared `:= E_State.Run`. Both spellings go through
    the one seam."""
    q = f"E_State{separator}"
    model = _enum_model(
        f"CASE eState OF\n\t{q}Init:\n\t\tbMotor := FALSE;\n\t{q}Run:\n"
        f"\t\tbMotor := TRUE;\nEND_CASE\nIF eState = {q}Run THEN\n\tbSeen := TRUE;\n"
        f"END_IF\nIF bGo THEN\n\teState := {q}Idle;\nEND_IF\n"
    )
    text = model.text
    assert "  init(eState) := Run;" in text
    assert "  bMotor__1 := (((eState = Init)) ? FALSE : bMotor);" in text
    assert "  bMotor__2 := (((!((eState = Init))) & ((eState = Run))) ? TRUE : bMotor__1);" in text
    assert "  bSeen__1 := ((eState = Run) ? TRUE : bSeen);" in text
    assert any(row.st_symbol == "FB_S.bMotor" for row in model.symbols)
    assert not any(row.origin.startswith("over-approximated") for row in model.symbols)
    assert model.abstractions == ()


def test_a_qualified_label_the_enum_lacks_takes_the_whole_arm_to_nondet() -> None:
    """`E_State.Bogus` stays what it was: refused at the seam, so the label
    takes its whole arm to a recorded nondet (`P15E-03`'s rule) and the
    sibling arm still matches."""
    model = _enum_model(
        "CASE eState OF\n\tE_State.Init:\n\t\tbMotor := FALSE;\n\tE_State.Bogus:\n"
        "\t\tbMotor := TRUE;\nEND_CASE\n"
    )
    origins = [row.origin for row in model.symbols]
    assert any(
        "the CASE label 'E_State.Bogus' is not encodable" in origin for origin in origins
    )
    assert "(eState = Init)" in model.text
