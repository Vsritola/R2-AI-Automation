"""The C++ reader reads definitions with bodies from the pinned grammar's tree, emits no call edge, and never raises.

Record `0188` (`P17-F`). The committed files are the five under `testdata/cpp`,
hand-written; the LF copy of the header, the pragma-only file, the lossy decode,
the BOM, the internal-error arm and the far-point case are built under `tmp_path`.

The grammar's coverage these tests lean on was measured at `P17-F`'s authoring
and re-run at its execution (brief F18): `tree-sitter-cpp` 0.23.4 parses the
header and the module with no `ERROR` region and no `MISSING` token; a macro
invocation line with no semicolon is one `MISSING` token; a calling-convention
macro inside a member declaration is one `ERROR` region; and the export-macro
class head and the macro class head parse as `function_definition` nodes with
`has_error` false, which is why the reader names and skips those two shapes
instead of reading them as functions.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.graph.models import (
    Domain,
    EdgeKind,
    GraphNode,
    NodeKind,
    derive_node_id,
)
from backend.app.parsers import cpp_parser
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.cpp_parser import (
    WARN_CPP_INTERNAL_ERROR,
    WARN_CPP_LOSSY_DECODE,
    WARN_CPP_MISSING_TOKEN,
    WARN_CPP_NOT_CPP,
    CppParser,
)
from backend.app.parsers.degradation import WARN_FALLBACK_REGEX

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path("testdata/cpp")
HEADER = FIXTURES / "plant.h"
MODULE = FIXTURES / "plant.cpp"
MACROS = FIXTURES / "macros.cpp"

SUFFIXES = (".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx", ".h")

#: The attrs keys the unchanged builder harvests into edges (`builder.py`'s
#: `_HARVEST_EDGE_KINDS`); the reader must put none of them on any node.
HARVEST_KEYS = ("calls", "reads", "writes")

#: Every definition with a body in `plant.cpp`, in file order: kind, the dotted
#: qualified name the node id is derived from, the node's own name, first line.
MODULE_DEFINITIONS = [
    (NodeKind.METHOD, "ns.Motor.Motor", "Motor", 6),
    (NodeKind.METHOD, "ns.Motor.~Motor", "~Motor", 10),
    (NodeKind.METHOD, "ns.Motor.operator int", "operator int", 14),
    (NodeKind.FUNCTION, "ns.operator<<", "operator<<", 18),
    (NodeKind.METHOD, "ns.Motor.clone", "clone", 22),
    (NodeKind.CLASS, "ns.Box", "Box", 29),
    (NodeKind.METHOD, "ns.Box.take", "take", 32),
    (NodeKind.METHOD, "ns.Box.put", "put", 38),
    (NodeKind.FUNCTION, "a.b.f", "f", 50),
    (NodeKind.FUNCTION, "hidden", "hidden", 56),
    (NodeKind.FUNCTION, "c_entry", "c_entry", 62),
    (NodeKind.FUNCTION, "speed", "speed", 68),
    (NodeKind.FUNCTION, "Run", "Run", 73),
    (NodeKind.FUNCTION, "run", "run", 79),
]

#: The members `plant.h` declares without a body, deletes, defaults or leaves
#: pure virtual, and its free declaration, typedef and alias: none is a node.
HEADER_NON_NODES = (
    "start",
    "clone",
    "operator int",
    "put",
    "count",
    "copy",
    "stop",
    "helper",
    "Speed",
    "Name",
)


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def codes(result: ParserResult) -> list[str]:
    return [warning.code for warning in result.warnings]


def of_kind(result: ParserResult, kind: NodeKind) -> list[GraphNode]:
    return [node for node in result.nodes if node.kind is kind]


def by_id(result: ParserResult) -> dict[str, GraphNode]:
    return {node.id: node for node in result.nodes}


def declared(result: ParserResult, src: GraphNode) -> list[str]:
    """The names `src` declares, in edge order."""
    nodes = by_id(result)
    return [
        nodes[edge.dst].name
        for edge in result.edges
        if edge.src == src.id and edge.kind is EdgeKind.DECLARES
    ]


def node_id(result: ParserResult, kind: NodeKind, qualified_name: str) -> str:
    """The id the reader derives for `qualified_name`, read without a root, so
    the project is the file's parent folder."""
    return derive_node_id(
        kind=kind,
        domain=Domain.APP,
        project=Path(result.source_file).parent.name,
        file=result.source_file,
        qualified_name=qualified_name,
    )


def node_for(result: ParserResult, kind: NodeKind, qualified_name: str) -> GraphNode:
    (node,) = [n for n in result.nodes if n.id == node_id(result, kind, qualified_name)]
    return node


def definitions(result: ParserResult) -> list[GraphNode]:
    return [node for node in result.nodes if node.kind is not NodeKind.FILE]


# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------


def test_the_reader_is_a_parser_and_can_parse_reads_nothing(tmp_path: Path) -> None:
    reader = CppParser()
    assert isinstance(reader, Parser)
    assert reader.name == "cpp"
    assert reader.version == "1.0.0"
    assert reader.suffixes == SUFFIXES
    for name in ("never_written.H", "never_written.CPP", "never_written.hxx"):
        missing = tmp_path / name
        assert reader.can_parse(missing)
        assert not missing.exists()
    for name in ("plain.c", "inline.inl", "template.tpp", "schema.sql", "script.vbi"):
        assert not reader.can_parse(tmp_path / name)


# --------------------------------------------------------------------------
# The header: classes with bodies and the one inline member
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_the_header_yields_its_two_classes_and_the_inline_member_and_nothing_else() -> None:
    result = CppParser().parse(HEADER)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    assert result.parser_name == "cpp"
    assert result.parser_version == "1.0.0"
    assert result.source_file == "testdata/cpp/plant.h"

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.name == "plant.h"
    assert file_node.attrs == {
        "definition_count": 3,
        "error_region_count": 0,
        "missing_token_count": 0,
        "skipped_shape_count": 0,
    }
    assert {node.domain for node in result.nodes} == {Domain.APP}
    assert {node.project for node in result.nodes} == {"cpp"}
    assert {node.file for node in result.nodes} == {"testdata/cpp/plant.h"}

    classes = of_kind(result, NodeKind.CLASS)
    assert [
        (
            c.name,
            c.attrs["kind"],
            c.attrs["template"],
            c.attrs["member_count"],
            c.span.start_line,
            c.span.end_line,
        )
        for c in classes
    ] == [
        ("Reading", "struct", False, 0, 10, 13),
        ("Motor", "class", False, 1, 15, 30),
    ]
    reading, motor = classes
    assert reading.id == node_id(result, NodeKind.CLASS, "ns.Reading")
    assert motor.id == node_id(result, NodeKind.CLASS, "ns.Motor")

    (inline_member,) = of_kind(result, NodeKind.METHOD)
    assert inline_member.name == "id"
    assert inline_member.id == node_id(result, NodeKind.METHOD, "ns.Motor.id")
    assert inline_member.attrs == {"scope": "ns.Motor", "out_of_line": False}
    assert of_kind(result, NodeKind.FUNCTION) == []

    names = [node.name for node in result.nodes]
    assert names.count("Motor") == 1, "the forward declaration adds no node"
    for absent in HEADER_NON_NODES:
        assert absent not in names, absent

    assert declared(result, file_node) == ["Reading", "Motor"]
    assert declared(result, reading) == []
    assert declared(result, motor) == ["id"]
    assert len(result.edges) == 3
    assert {edge.kind for edge in result.edges} == {EdgeKind.DECLARES}


# --------------------------------------------------------------------------
# The module: one node per definition, its dotted qualified name, no call edge
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_the_module_yields_one_node_per_definition_with_its_qualified_name() -> None:
    result = CppParser().parse(MODULE)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    assert result.source_file == "testdata/cpp/plant.cpp"

    found = definitions(result)
    assert [(n.kind, n.name, n.span.start_line) for n in found] == [
        (kind, name, line) for kind, _qualified, name, line in MODULE_DEFINITIONS
    ]
    assert [n.id for n in found] == [
        node_id(result, kind, qualified) for kind, qualified, _name, _line in MODULE_DEFINITIONS
    ]
    assert len({n.id for n in result.nodes}) == len(result.nodes)

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs == {
        "definition_count": 14,
        "error_region_count": 0,
        "missing_token_count": 0,
        "skipped_shape_count": 0,
    }

    constructor = node_for(result, NodeKind.METHOD, "ns.Motor.Motor")
    assert constructor.attrs == {"scope": "ns.Motor", "out_of_line": True}
    assert constructor.span.end_line == 8
    assert node_for(result, NodeKind.METHOD, "ns.Motor.operator int").attrs == {
        "scope": "ns.Motor",
        "out_of_line": True,
    }
    assert node_for(result, NodeKind.METHOD, "ns.Box.take").attrs == {
        "scope": "ns.Box",
        "out_of_line": False,
    }
    assert node_for(result, NodeKind.METHOD, "ns.Box.put").attrs == {
        "scope": "ns.Box",
        "out_of_line": True,
    }
    assert node_for(result, NodeKind.CLASS, "ns.Box").attrs == {
        "kind": "class",
        "template": True,
        "member_count": 1,
    }
    assert node_for(result, NodeKind.FUNCTION, "ns.operator<<").attrs == {"namespace": "ns"}
    assert node_for(result, NodeKind.FUNCTION, "a.b.f").attrs == {"namespace": "a.b"}
    assert node_for(result, NodeKind.FUNCTION, "hidden").attrs == {"namespace": ""}
    assert node_for(result, NodeKind.FUNCTION, "c_entry").attrs == {"namespace": ""}

    box = node_for(result, NodeKind.CLASS, "ns.Box")
    assert declared(result, file_node) == [
        "Motor",
        "~Motor",
        "operator int",
        "operator<<",
        "clone",
        "Box",
        "put",
        "f",
        "hidden",
        "c_entry",
        "speed",
        "Run",
        "run",
    ]
    assert declared(result, box) == ["take"]
    assert len(result.edges) == 14


@pytest.mark.usefixtures("at_repo_root")
def test_the_specialisation_and_the_two_branch_function_each_collapse_to_one_node() -> None:
    """`Box<T>::put` and `Box<int>::put` share one qualified name once the
    template arguments drop; `speed` is defined in both branches of an
    `#ifdef`. Each is one node, the first definition kept."""
    result = CppParser().parse(MODULE)
    names = [node.name for node in result.nodes]
    assert names.count("put") == 1
    assert names.count("speed") == 1
    assert node_for(result, NodeKind.METHOD, "ns.Box.put").span.start_line == 38
    assert node_for(result, NodeKind.FUNCTION, "speed").span.start_line == 68


@pytest.mark.usefixtures("at_repo_root")
def test_two_definitions_differing_only_in_case_are_two_nodes() -> None:
    """`app` is not in `CASE_FOLDING_DOMAINS` (`graph/models.py`): C++
    identifiers are case-sensitive, so `Run` and `run` are two nodes."""
    result = CppParser().parse(MODULE)
    upper = node_for(result, NodeKind.FUNCTION, "Run")
    lower = node_for(result, NodeKind.FUNCTION, "run")
    assert upper.id != lower.id
    assert (upper.name, lower.name) == ("Run", "run")
    assert (upper.span.start_line, lower.span.start_line) == (73, 79)


@pytest.mark.usefixtures("at_repo_root")
def test_no_call_edge_and_no_harvest_key_though_the_module_is_full_of_calls() -> None:
    """Q3 of record `0188`: definitions only. The module calls in every form
    -- `obj->m()`, `this->m()`, `ns::f()`, `helper()`, `make<int>()`,
    `new T()`, `m.id()` -- and none becomes an edge or a `calls` entry the
    builder would harvest through a ladder that folds case in every domain."""
    raw = MODULE.read_bytes()
    for form in (b"obj->", b"this->", b"ns::helper(", b"helper(", b"make<int>()", b"new Motor()", b"m.id()"):
        assert form in raw, form
    for fixture in (HEADER, MODULE, MACROS):
        result = CppParser().parse(fixture)
        assert {edge.kind for edge in result.edges} == {EdgeKind.DECLARES}
        for node in result.nodes:
            assert not set(node.attrs) & set(HARVEST_KEYS), (fixture, node.name)


# --------------------------------------------------------------------------
# Spans, determinism, the pragma-only file
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_spans_are_the_definitions_lines_in_crlf_and_lf_files_alike(
    tmp_path: Path,
) -> None:
    crlf = HEADER.read_bytes()
    assert crlf.count(b"\r\n") == crlf.count(b"\n") > 0
    lf_path = tmp_path / "plant_lf.h"
    lf_path.write_bytes(crlf.replace(b"\r\n", b"\n"))
    assert b"\r" not in lf_path.read_bytes()

    def spans(result: ParserResult) -> list[tuple[str, int, int, int, int]]:
        return [
            (n.name, n.span.start_line, n.span.start_col, n.span.end_line, n.span.end_col)
            for n in definitions(result)
        ]

    from_crlf = spans(CppParser().parse(HEADER))
    from_lf = spans(CppParser().parse(lf_path))
    assert from_crlf == from_lf
    assert from_crlf == [
        ("Reading", 10, 0, 13, 1),
        ("Motor", 15, 0, 30, 1),
        ("id", 24, 4, 24, 41),
    ]


@pytest.mark.usefixtures("at_repo_root")
def test_two_parses_of_one_file_are_byte_identical() -> None:
    for fixture in (HEADER, MODULE, MACROS):
        first = CppParser().parse(fixture).model_dump_json()
        second = CppParser().parse(fixture).model_dump_json()
        assert first == second


@pytest.mark.parametrize(
    "payload", [b"#pragma once\n", b"// only a comment\n/* and a block */\n"]
)
def test_a_pragma_once_or_comment_only_file_yields_the_file_node_alone(
    tmp_path: Path, payload: bytes
) -> None:
    path = tmp_path / "guard.h"
    path.write_bytes(payload)
    result = CppParser().parse(path)
    (file_node,) = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.attrs == {
        "definition_count": 0,
        "error_region_count": 0,
        "missing_token_count": 0,
        "skipped_shape_count": 0,
    }
    assert result.edges == []
    assert result.warnings == []
    assert result.stage is DegradationStage.STRUCTURED


# --------------------------------------------------------------------------
# The ladder: ERROR regions, MISSING tokens, the two macro shapes
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_the_macro_file_lowers_for_its_error_region_and_its_two_macro_shapes_and_notes_each_missing_token() -> None:
    result = CppParser().parse(MACROS)

    assert result.stage is DegradationStage.REGEX_CHUNK

    missing = [w for w in result.warnings if w.code == WARN_CPP_MISSING_TOKEN]
    assert [w.span.start_line for w in missing if w.span is not None] == [1, 2, 3]
    for warning, line in zip(missing, (1, 2, 3)):
        assert f"line {line}" in warning.message
        assert "';'" in warning.message

    fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
    assert sorted(w.span.start_line for w in fallbacks if w.span is not None) == [5, 9, 16]
    by_line = {w.span.start_line: w.message for w in fallbacks if w.span is not None}
    assert "class" in by_line[5] and "macro" in by_line[5]
    assert "no type" in by_line[9] and "macro" in by_line[9]
    assert "ERROR" in by_line[16]
    assert all(w.stage is DegradationStage.REGEX_CHUNK for w in fallbacks)
    assert codes(result).count(WARN_CPP_MISSING_TOKEN) == 3
    assert codes(result).count(WARN_FALLBACK_REGEX) == 3
    assert len(result.warnings) == 6

    names = [node.name for node in result.nodes]
    for absent in ("Motor", "EXPORT_API", "spin", "DECLARE_THING", "Foo", "m"):
        assert absent not in names, absent
    (belt,) = of_kind(result, NodeKind.CLASS)
    assert belt.name == "Belt"
    assert (belt.span.start_line, belt.span.end_line) == (14, 20)
    assert belt.attrs == {"kind": "class", "template": False, "member_count": 1}
    width = node_for(result, NodeKind.METHOD, "Belt.width")
    plain = node_for(result, NodeKind.METHOD, "Belt.Plain")
    assert width.attrs == {"scope": "Belt", "out_of_line": False}
    assert plain.attrs == {"scope": "Belt", "out_of_line": True}
    assert (width.span.start_line, plain.span.start_line) == (17, 22)
    assert of_kind(result, NodeKind.FUNCTION) == []

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs == {
        "definition_count": 3,
        "error_region_count": 1,
        "missing_token_count": 3,
        "skipped_shape_count": 2,
    }
    assert declared(result, file_node) == ["Belt", "Plain"]
    assert declared(result, belt) == ["width"]


# --------------------------------------------------------------------------
# Not C++, lossy decode, the internal-error arm, and never raising
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
@pytest.mark.parametrize("name", ["not_cpp.cpp", "empty.h"])
def test_not_cpp_and_empty_yield_no_node_and_one_note(name: str) -> None:
    result = CppParser().parse(FIXTURES / name)
    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_CPP_NOT_CPP]
    (warning,) = result.warnings
    assert warning.span is None
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.parser_name == "cpp"
    assert result.parser_version == "1.0.0"


def test_a_whitespace_only_file_is_not_cpp(tmp_path: Path) -> None:
    """The grammar's root has no named child: nothing was read."""
    path = tmp_path / "blank.cpp"
    path.write_bytes(b"  \n\n")
    result = CppParser().parse(path)
    assert result.nodes == []
    assert codes(result) == [WARN_CPP_NOT_CPP]
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_a_lossy_decode_notes_and_the_nodes_are_still_read(tmp_path: Path) -> None:
    path = tmp_path / "latin1.cpp"
    path.write_bytes(b"// caf\xe9\nint f() { return 1; }\n")
    result = CppParser().parse(path)
    assert codes(result) == [WARN_CPP_LOSSY_DECODE]
    (warning,) = result.warnings
    assert warning.span is None
    assert result.stage is DegradationStage.STRUCTURED
    assert [n.name for n in of_kind(result, NodeKind.FUNCTION)] == ["f"]


def test_a_utf8_bom_is_allowed_without_a_note(tmp_path: Path) -> None:
    path = tmp_path / "bom.cpp"
    path.write_bytes(b"\xef\xbb\xbfint f() { return 1; }\n")
    result = CppParser().parse(path)
    assert result.warnings == []
    (function,) = of_kind(result, NodeKind.FUNCTION)
    assert function.name == "f"
    assert (function.span.start_line, function.span.start_col) == (1, 3)


@pytest.mark.usefixtures("at_repo_root")
def test_a_walker_that_raises_takes_the_internal_error_arm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("walker exploded\non two lines")

    monkeypatch.setattr(cpp_parser, "_walk", boom)
    result = CppParser().parse(HEADER)

    (file_node,) = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.domain is Domain.APP
    assert file_node.attrs == {
        "definition_count": None,
        "error_region_count": None,
        "missing_token_count": None,
        "skipped_shape_count": None,
    }
    assert result.edges == []
    assert codes(result) == [WARN_CPP_INTERNAL_ERROR]
    (warning,) = result.warnings
    assert "RuntimeError" in warning.message
    assert "\n" not in warning.message
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.content_hash == CppParser().parse(HEADER).content_hash


def test_every_byte_value_never_raises(tmp_path: Path) -> None:
    path = tmp_path / "bytes.cpp"
    for payload in (bytes(range(1, 256)) * 4, bytes(range(256)), b"class " * 50):
        path.write_bytes(payload)
        result = CppParser().parse(path)
        assert result.content_hash


def test_points_past_the_cached_integers_are_read_safely(tmp_path: Path) -> None:
    """A line and a column past 256, read many times over. The pinned binding's
    `Point` getters for the row and the column return a reference they do not
    own (record `0184` decision 7); read through them, this test ends the
    process with an access violation. The reader indexes the point instead."""
    path = tmp_path / "far.cpp"
    path.write_bytes(
        b"\n" * 300
        + b" " * 300
        + b"int far() { return 1; }\n"
        + b" " * 300
        + b"CALLCONV ) ) ) )\n"
    )
    for _repeat in range(25):
        result = CppParser().parse(path)
        (function,) = of_kind(result, NodeKind.FUNCTION)
        assert function.name == "far"
        assert (function.span.start_line, function.span.start_col) == (301, 300)
        fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
        assert [(w.span.start_line, w.span.start_col, w.span.end_col) for w in fallbacks if w.span] == [
            (302, 300, 316)
        ]
        assert result.stage is DegradationStage.REGEX_CHUNK


def test_a_function_try_block_body_adds_no_node(tmp_path: Path) -> None:
    """A function-try-block is a `function_definition` whose `body` field is a
    `try_statement`, not a `compound_statement` (measured on the pinned grammar
    at record `0188`'s drill 4): no node, the file still `structured`. The
    in-class form puts the `try_statement` outside the `body` field, so it adds
    no node by the same rule that skips `= default`."""
    path = tmp_path / "tryblock.cpp"
    path.write_bytes(
        b"int f() try { return 1; } catch (...) { return 0; }\n"
        b"class K { K() try : a_(1) {} catch (...) {} int a_; };\n"
        b"int g() { return 2; }\n"
    )
    result = CppParser().parse(path)
    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    assert [(n.kind, n.name) for n in definitions(result)] == [
        (NodeKind.CLASS, "K"),
        (NodeKind.FUNCTION, "g"),
    ]
    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs["definition_count"] == 2


def test_an_unreadable_path_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        CppParser().parse(tmp_path / "missing.cpp")
