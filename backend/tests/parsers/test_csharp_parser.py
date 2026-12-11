"""The C# reader reads type declarations and members with bodies from the pinned grammar's tree, keeps every string literal on its node, emits no call edge, and never raises.

Record `0190` (`P17-G`). The committed files are the six under `testdata/csharp`,
hand-written; the LF copy of `Conveyor.cs`, the using-only and comment-only
files, the lossy decode, the BOM, the internal-error arm, the far-point case, the
literal inside an `ERROR` region and the literal nested in an interpolation hole
are built under `tmp_path`.

The grammar's coverage these tests lean on was measured at `P17-G`'s authoring and
re-run at its execution, over each fixture's own bytes (brief F19, Method 1):
`tree-sitter-c-sharp` 0.23.5 parses `Conveyor.cs`, `Conveyor.Log.cs` and
`Program.cs` with no `ERROR` region and no `MISSING` token; `broken.cs` yields one
`ERROR` region (a bare `=`), two `MISSING` tokens (a `;` after `return 1`, a `>`
after `List<int`) and one zero-width `identifier` (a lambda with no body), each in
its own class with a clean member after it -- the same four shapes in one class
collapse the whole class into a single `ERROR` region, which is why the fixture is
laid out as it is.

The facet pins -- every test with `literal` in its name -- are `P17-H`'s contract
(`0190` Q2): `string_literals` on every node, each entry exactly `kind`, `text`,
`start_line`, `end_line`, the text being the source bytes as written.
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
from backend.app.parsers import csharp_parser
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.csharp_parser import (
    WARN_CSHARP_INTERNAL_ERROR,
    WARN_CSHARP_LOSSY_DECODE,
    WARN_CSHARP_MISSING_TOKEN,
    WARN_CSHARP_NOT_CSHARP,
    CSharpParser,
)
from backend.app.parsers.degradation import WARN_FALLBACK_REGEX

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path("testdata/csharp")
CONVEYOR = FIXTURES / "Conveyor.cs"
LOG = FIXTURES / "Conveyor.Log.cs"
PROGRAM = FIXTURES / "Program.cs"
BROKEN = FIXTURES / "broken.cs"

#: The attrs keys the unchanged builder harvests into edges (`builder.py`'s
#: `_HARVEST_EDGE_KINDS`); the reader must put none of them on any node (F25).
HARVEST_KEYS = ("calls", "reads", "writes")

FACET_KEYS = {"kind", "text", "start_line", "end_line"}

#: Every node `Conveyor.cs` yields after the file node, in document order: kind,
#: the dotted qualified name the id is derived from, the node's own name, first
#: and last line. `Two` is defined in both branches of `#if DEBUG` and is one node.
CONVEYOR_DEFINITIONS = [
    (NodeKind.CLASS, "Plant.Control.Conveyor", "Conveyor", 6, 65),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Conveyor", "Conveyor", 13, 16),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Start", "Start", 28, 31),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Clamp", "Clamp", 33, 36),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Dispose", "Dispose", 38, 40),
    (NodeKind.METHOD, "Plant.Control.Conveyor.~Conveyor", "~Conveyor", 52, 54),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Two", "Two", 58, 58),
    (NodeKind.CLASS, "Plant.Control.Conveyor.Nested", "Nested", 64, 64),
    (NodeKind.METHOD, "Plant.Control.Conveyor.Nested.M", "M", 64, 64),
    (NodeKind.CLASS, "Plant.Control.Point", "Point", 67, 71),
    (NodeKind.METHOD, "Plant.Control.Point.Get", "Get", 70, 70),
    (NodeKind.CLASS, "Plant.Control.Reading", "Reading", 73, 73),
    (NodeKind.CLASS, "Plant.Control.Pair", "Pair", 75, 78),
    (NodeKind.METHOD, "Plant.Control.Pair.Sum", "Sum", 77, 77),
    (NodeKind.CLASS, "Plant.Control.IRunnable", "IRunnable", 80, 84),
    (NodeKind.METHOD, "Plant.Control.IRunnable.Idle", "Idle", 83, 83),
]

#: The shapes in `Conveyor.cs` that are not nodes: the properties, the indexer,
#: the operator, the event, the fields, the bodiless interface member, the enum
#: and the delegate.
CONVEYOR_NON_NODES = (
    "Name",
    "Id",
    "this",
    "operator +",
    "+",
    "Started",
    "TableName",
    "_id",
    "X",
    "Run",
    "Mode",
    "Handler",
)

#: `Log`'s seven literals in document order: kind, first line, last line, and
#: the source text exactly as written -- prefix, quotes and line break included.
LOG_LITERALS = [
    ("plain", 9, 9, '"SELECT state FROM conveyor_state WHERE id = 1"'),
    ("verbatim", 10, 11, '@"SELECT *\nFROM conveyor_log"'),
    ("interpolated", 12, 12, '$"UPDATE conveyor_state SET state = {id}"'),
    ("interpolated", 13, 13, '$@"DELETE FROM {TableName} WHERE id = {id}"'),
    (
        "raw",
        14,
        16,
        '"""\n            INSERT INTO conveyor_log (msg) VALUES (\'started\')\n            """',
    ),
    ("interpolated", 17, 19, '$"""\n            SELECT {id} FROM conveyor_log\n            """'),
    ("interpolated", 21, 21, '$"row {i}"'),
]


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


def literals(node: GraphNode) -> list[tuple[str, int, int, str]]:
    return [
        (entry["kind"], entry["start_line"], entry["end_line"], entry["text"])
        for entry in node.attrs["string_literals"]
    ]


# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------


def test_the_reader_is_a_parser_and_can_parse_reads_nothing(tmp_path: Path) -> None:
    reader = CSharpParser()
    assert isinstance(reader, Parser)
    assert reader.name == "csharp"
    assert reader.version == "1.0.0"
    assert reader.suffixes == (".cs",)
    for name in ("never_written.cs", "never_written.CS", "never_written.Cs"):
        missing = tmp_path / name
        assert reader.can_parse(missing)
        assert not missing.exists()
    for name in ("script.csx", "page.cshtml", "view.razor", "module.cpp", "schema.sql", "a.c"):
        assert not reader.can_parse(tmp_path / name)


# --------------------------------------------------------------------------
# Conveyor.cs: every type declaration, every member with a body, nothing else
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_conveyor_yields_one_node_per_type_and_per_member_with_a_body() -> None:
    result = CSharpParser().parse(CONVEYOR)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    assert result.parser_name == "csharp"
    assert result.parser_version == "1.0.0"
    assert result.source_file == "testdata/csharp/Conveyor.cs"

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.name == "Conveyor.cs"
    assert file_node.attrs == {
        "definition_count": 16,
        "error_region_count": 0,
        "missing_token_count": 0,
        "string_literal_count": 3,
        "string_literals": [],
    }
    assert {node.domain for node in result.nodes} == {Domain.APP}
    assert {node.project for node in result.nodes} == {"csharp"}
    assert {node.file for node in result.nodes} == {"testdata/csharp/Conveyor.cs"}

    found = definitions(result)
    assert [(n.kind, n.name, n.span.start_line, n.span.end_line) for n in found] == [
        (kind, name, first, last) for kind, _qualified, name, first, last in CONVEYOR_DEFINITIONS
    ]
    assert [n.id for n in found] == [
        node_id(result, kind, qualified)
        for kind, qualified, _name, _first, _last in CONVEYOR_DEFINITIONS
    ]
    assert len({n.id for n in result.nodes}) == len(result.nodes)

    names = [node.name for node in result.nodes]
    assert names.count("Two") == 1, "defined in both preprocessor branches, one node"
    assert names.count("Conveyor") == 2, "the class and the constructor; the file is Conveyor.cs"
    assert names.count("Conveyor.cs") == 1
    for absent in CONVEYOR_NON_NODES:
        assert absent not in names, absent


@pytest.mark.usefixtures("at_repo_root")
def test_conveyor_class_nodes_carry_their_kind_partial_flag_and_member_count() -> None:
    result = CSharpParser().parse(CONVEYOR)
    expected = {
        "Plant.Control.Conveyor": ("class", True, 6),
        "Plant.Control.Conveyor.Nested": ("class", False, 1),
        "Plant.Control.Point": ("struct", False, 1),
        "Plant.Control.Reading": ("record", False, 0),
        "Plant.Control.Pair": ("record struct", False, 1),
        "Plant.Control.IRunnable": ("interface", False, 1),
    }
    for qualified, (kind, partial, member_count) in expected.items():
        node = node_for(result, NodeKind.CLASS, qualified)
        assert set(node.attrs) == {"kind", "partial", "member_count", "string_literals"}, qualified
        assert (node.attrs["kind"], node.attrs["partial"], node.attrs["member_count"]) == (
            kind,
            partial,
            member_count,
        ), qualified
    for qualified in (
        "Plant.Control.Conveyor.Start",
        "Plant.Control.Conveyor.~Conveyor",
        "Plant.Control.Conveyor.Two",
    ):
        method = node_for(result, NodeKind.METHOD, qualified)
        assert set(method.attrs) == {"scope", "string_literals"}
        assert method.attrs["scope"] == "Plant.Control.Conveyor"
    assert node_for(result, NodeKind.METHOD, "Plant.Control.Conveyor.Nested.M").attrs["scope"] == (
        "Plant.Control.Conveyor.Nested"
    )
    assert node_for(result, NodeKind.METHOD, "Plant.Control.IRunnable.Idle").attrs["scope"] == (
        "Plant.Control.IRunnable"
    )


@pytest.mark.usefixtures("at_repo_root")
def test_conveyor_edges_are_declares_only_the_file_declaring_every_class_and_each_class_its_methods() -> None:
    result = CSharpParser().parse(CONVEYOR)
    (file_node,) = of_kind(result, NodeKind.FILE)
    conveyor = node_for(result, NodeKind.CLASS, "Plant.Control.Conveyor")
    nested = node_for(result, NodeKind.CLASS, "Plant.Control.Conveyor.Nested")

    assert declared(result, file_node) == [
        "Conveyor",
        "Nested",
        "Point",
        "Reading",
        "Pair",
        "IRunnable",
    ], "the nested class is declared by the file, not by its outer class"
    assert declared(result, conveyor) == [
        "Conveyor",
        "Start",
        "Clamp",
        "Dispose",
        "~Conveyor",
        "Two",
    ]
    assert declared(result, nested) == ["M"]
    assert declared(result, node_for(result, NodeKind.CLASS, "Plant.Control.Point")) == ["Get"]
    assert declared(result, node_for(result, NodeKind.CLASS, "Plant.Control.Reading")) == []
    assert declared(result, node_for(result, NodeKind.CLASS, "Plant.Control.Pair")) == ["Sum"]
    assert declared(result, node_for(result, NodeKind.CLASS, "Plant.Control.IRunnable")) == ["Idle"]
    assert len(result.edges) == 16
    assert {edge.kind for edge in result.edges} == {EdgeKind.DECLARES}
    assert all(edge.confidence == 1.0 for edge in result.edges)


# --------------------------------------------------------------------------
# Conveyor.Log.cs: the file-scoped namespace, overloads, the case pair, no call
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_log_yields_the_partial_class_under_the_file_scoped_namespace_and_its_members() -> None:
    result = CSharpParser().parse(LOG)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    found = definitions(result)
    assert [(n.kind, n.name, n.span.start_line, n.span.end_line) for n in found] == [
        (NodeKind.CLASS, "Conveyor", 5, 38),
        (NodeKind.METHOD, "Log", 7, 29),
        (NodeKind.METHOD, "Reset", 33, 33),
        (NodeKind.METHOD, "reset", 35, 35),
        (NodeKind.METHOD, "Conveyor", 37, 37),
    ]
    assert [n.id for n in found] == [
        node_id(result, NodeKind.CLASS, "Plant.Control.Conveyor"),
        node_id(result, NodeKind.METHOD, "Plant.Control.Conveyor.Log"),
        node_id(result, NodeKind.METHOD, "Plant.Control.Conveyor.Reset"),
        node_id(result, NodeKind.METHOD, "Plant.Control.Conveyor.reset"),
        node_id(result, NodeKind.METHOD, "Plant.Control.Conveyor.Conveyor"),
    ]
    names = [n.name for n in result.nodes]
    assert names.count("Log") == 1, "two overloads, one node, the first kept"
    for absent in ("Twice", "Local", "h", "k"):
        assert absent not in names, absent

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs == {
        "definition_count": 5,
        "error_region_count": 0,
        "missing_token_count": 0,
        "string_literal_count": 7,
        "string_literals": [],
    }
    conveyor = node_for(result, NodeKind.CLASS, "Plant.Control.Conveyor")
    assert conveyor.attrs["kind"] == "class"
    assert conveyor.attrs["partial"] is True
    assert conveyor.attrs["member_count"] == 4
    assert declared(result, file_node) == ["Conveyor"]
    assert declared(result, conveyor) == ["Log", "Reset", "reset", "Conveyor"]
    assert len(result.edges) == 5


@pytest.mark.usefixtures("at_repo_root")
def test_two_members_differing_only_in_case_are_two_nodes() -> None:
    """`app` is not in `CASE_FOLDING_DOMAINS` (`graph/models.py`): C#
    identifiers are case-sensitive, so `Reset` and `reset` are two nodes."""
    result = CSharpParser().parse(LOG)
    upper = node_for(result, NodeKind.METHOD, "Plant.Control.Conveyor.Reset")
    lower = node_for(result, NodeKind.METHOD, "Plant.Control.Conveyor.reset")
    assert upper.id != lower.id
    assert (upper.name, lower.name) == ("Reset", "reset")
    assert (upper.span.start_line, lower.span.start_line) == (33, 35)


@pytest.mark.usefixtures("at_repo_root")
def test_no_call_edge_and_no_harvest_key_though_the_fixtures_are_full_of_calls() -> None:
    """`0188` D3, carried: definitions only. `Log`'s body calls in every form
    -- `Console.WriteLine(...)`, `h(1)`, `Local(id)`, `k()`, `this.Start()`,
    `Conveyor.Clamp<int>(3)` -- and none becomes an edge or a `calls`, `reads`
    or `writes` entry the builder would harvest through a ladder that folds
    case in every domain (F25)."""
    raw = LOG.read_bytes()
    for form in (b"Console.WriteLine(", b"h(1)", b"Local(id)", b"k();", b"this.Start();", b"Conveyor.Clamp<int>(3);"):
        assert form in raw, form
    for fixture in (CONVEYOR, LOG, PROGRAM, BROKEN):
        result = CSharpParser().parse(fixture)
        assert {edge.kind for edge in result.edges} == {EdgeKind.DECLARES}
        for node in result.nodes:
            assert not set(node.attrs) & set(HARVEST_KEYS), (fixture, node.name)


@pytest.mark.usefixtures("at_repo_root")
def test_the_two_halves_of_the_partial_class_are_two_nodes_with_one_qualified_name() -> None:
    """A node id is per file (`derive_node_id`), so the two halves of
    `partial class Conveyor` are two `class` nodes; no edge joins them
    (*Not decided here*: cross-file identity of a partial class)."""
    first = CSharpParser().parse(CONVEYOR)
    second = CSharpParser().parse(LOG)
    one = node_for(first, NodeKind.CLASS, "Plant.Control.Conveyor")
    two = node_for(second, NodeKind.CLASS, "Plant.Control.Conveyor")
    assert one.id != two.id
    assert (one.name, two.name) == ("Conveyor", "Conveyor")
    assert (one.attrs["partial"], two.attrs["partial"]) == (True, True)


# --------------------------------------------------------------------------
# Program.cs: a top-level program's local function and the class after it
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_program_yields_the_top_level_function_and_the_class_after_the_statements() -> None:
    result = CSharpParser().parse(PROGRAM)

    assert result.stage is DegradationStage.STRUCTURED
    assert result.warnings == []
    found = definitions(result)
    assert [(n.kind, n.name, n.span.start_line, n.span.end_line) for n in found] == [
        (NodeKind.FUNCTION, "Add", 5, 5),
        (NodeKind.CLASS, "Helper", 9, 12),
    ]
    add = node_for(result, NodeKind.FUNCTION, "Add")
    assert set(add.attrs) == {"namespace", "string_literals"}
    assert add.attrs["namespace"] == ""
    helper = node_for(result, NodeKind.CLASS, "Helper")
    assert (helper.attrs["kind"], helper.attrs["partial"], helper.attrs["member_count"]) == (
        "class",
        False,
        0,
    )
    names = [n.name for n in result.nodes]
    for absent in ("conn", "twice", "Sql", "Main"):
        assert absent not in names, absent

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert declared(result, file_node) == ["Add", "Helper"]
    assert len(result.edges) == 2
    assert file_node.attrs["definition_count"] == 2


# --------------------------------------------------------------------------
# Spans, determinism, the using-only file
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_spans_are_the_definitions_lines_in_crlf_and_lf_files_alike(
    tmp_path: Path,
) -> None:
    crlf = CONVEYOR.read_bytes()
    assert crlf.count(b"\r\n") == crlf.count(b"\n") > 0
    lf_path = tmp_path / "Conveyor_lf.cs"
    lf_path.write_bytes(crlf.replace(b"\r\n", b"\n"))
    assert b"\r" not in lf_path.read_bytes()

    def spans(result: ParserResult) -> list[tuple[str, int, int, int, int]]:
        return [
            (n.name, n.span.start_line, n.span.start_col, n.span.end_line, n.span.end_col)
            for n in definitions(result)
        ]

    from_crlf = spans(CSharpParser().parse(CONVEYOR))
    from_lf = spans(CSharpParser().parse(lf_path))
    assert from_crlf == from_lf
    assert from_crlf[0] == ("Conveyor", 6, 4, 65, 5), "the attribute list opens the class"
    assert from_crlf[1] == ("Conveyor", 13, 8, 16, 9)
    assert from_crlf[6] == ("Two", 58, 8, 58, 38)
    assert [(name, first, last) for name, first, _c, last, _e in from_crlf] == [
        (name, first, last) for _k, _q, name, first, last in CONVEYOR_DEFINITIONS
    ]


@pytest.mark.usefixtures("at_repo_root")
def test_two_parses_of_one_file_are_byte_identical() -> None:
    for fixture in (CONVEYOR, LOG, PROGRAM, BROKEN):
        first = CSharpParser().parse(fixture).model_dump_json()
        second = CSharpParser().parse(fixture).model_dump_json()
        assert first == second


@pytest.mark.parametrize(
    "payload", [b"using System;\n", b"// only a comment\n/* and a block */\n"]
)
def test_a_using_only_or_comment_only_file_yields_the_file_node_alone(
    tmp_path: Path, payload: bytes
) -> None:
    path = tmp_path / "Usings.cs"
    path.write_bytes(payload)
    result = CSharpParser().parse(path)
    (file_node,) = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.attrs == {
        "definition_count": 0,
        "error_region_count": 0,
        "missing_token_count": 0,
        "string_literal_count": 0,
        "string_literals": [],
    }
    assert result.edges == []
    assert result.warnings == []
    assert result.stage is DegradationStage.STRUCTURED


# --------------------------------------------------------------------------
# The ladder: the ERROR region, the MISSING tokens, the zero-width leaf
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_broken_lowers_for_its_error_region_and_notes_each_missing_token_and_the_zero_width_leaf() -> None:
    result = CSharpParser().parse(BROKEN)

    assert result.stage is DegradationStage.REGEX_CHUNK

    fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
    assert [(w.span.start_line, w.span.end_line) for w in fallbacks if w.span is not None] == [(5, 5)]
    (fallback,) = fallbacks
    assert "line 5" in fallback.message
    assert "ERROR" in fallback.message
    assert "'='" in fallback.message
    assert fallback.stage is DegradationStage.REGEX_CHUNK

    missing = [w for w in result.warnings if w.code == WARN_CSHARP_MISSING_TOKEN]
    assert [w.span.start_line for w in missing if w.span is not None] == [11, 17, 23]
    for warning, line in zip(missing, (11, 17, 23)):
        assert f"line {line}" in warning.message
        assert warning.stage is DegradationStage.REGEX_CHUNK
    assert "';'" in missing[0].message and "missing" in missing[0].message
    assert "'>'" in missing[1].message and "missing" in missing[1].message
    assert "zero-width" in missing[2].message and "identifier" in missing[2].message
    assert missing[2].span is not None
    assert missing[2].span.start_col == missing[2].span.end_col
    assert codes(result).count(WARN_FALLBACK_REGEX) == 1
    assert codes(result).count(WARN_CSHARP_MISSING_TOKEN) == 3
    assert len(result.warnings) == 4

    found = definitions(result)
    assert [(n.kind, n.name, n.span.start_line) for n in found] == [
        (NodeKind.CLASS, "Region", 3),
        (NodeKind.METHOD, "M", 5),
        (NodeKind.METHOD, "After", 6),
        (NodeKind.CLASS, "Semi", 9),
        (NodeKind.METHOD, "N", 11),
        (NodeKind.METHOD, "After2", 12),
        (NodeKind.CLASS, "Angle", 15),
        (NodeKind.METHOD, "After3", 18),
        (NodeKind.CLASS, "Lambda", 21),
        (NodeKind.METHOD, "L", 23),
        (NodeKind.METHOD, "After4", 24),
    ]
    assert node_for(result, NodeKind.METHOD, "Broken.Region.After").id == found[2].id
    assert "f" not in [n.name for n in found], "the lambda's target is not a node"

    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs == {
        "definition_count": 11,
        "error_region_count": 1,
        "missing_token_count": 3,
        "string_literal_count": 1,
        "string_literals": [],
    }
    assert declared(result, file_node) == ["Region", "Semi", "Angle", "Lambda"]
    assert declared(result, node_for(result, NodeKind.CLASS, "Broken.Region")) == ["M", "After"]
    assert declared(result, node_for(result, NodeKind.CLASS, "Broken.Angle")) == ["After3"]
    assert len(result.edges) == 11


# --------------------------------------------------------------------------
# Not C#, lossy decode, the BOM, the internal-error arm, and never raising
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
@pytest.mark.parametrize("name", ["not_csharp.cs", "Empty.cs"])
def test_not_csharp_and_empty_yield_no_node_and_one_note(name: str) -> None:
    result = CSharpParser().parse(FIXTURES / name)
    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_CSHARP_NOT_CSHARP]
    (warning,) = result.warnings
    assert warning.span is None
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.parser_name == "csharp"
    assert result.parser_version == "1.0.0"


def test_a_whitespace_only_file_is_not_csharp(tmp_path: Path) -> None:
    """The grammar's root has no named child: nothing was read."""
    path = tmp_path / "Blank.cs"
    path.write_bytes(b"  \n\n")
    result = CSharpParser().parse(path)
    assert result.nodes == []
    assert codes(result) == [WARN_CSHARP_NOT_CSHARP]
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_a_lossy_decode_notes_and_the_nodes_and_literals_are_still_read(tmp_path: Path) -> None:
    path = tmp_path / "Latin1.cs"
    path.write_bytes(b'// caf\xe9\nclass L { void M() { var s = "caf\xe9"; } }\n')
    result = CSharpParser().parse(path)
    assert codes(result) == [WARN_CSHARP_LOSSY_DECODE]
    (warning,) = result.warnings
    assert warning.span is None
    assert result.stage is DegradationStage.STRUCTURED
    assert [n.name for n in definitions(result)] == ["L", "M"]
    (method,) = of_kind(result, NodeKind.METHOD)
    assert literals(method) == [("plain", 2, 2, '"caf' + chr(0xFFFD) + '"')]


def test_a_utf8_bom_is_allowed_without_a_note(tmp_path: Path) -> None:
    path = tmp_path / "Bom.cs"
    path.write_bytes(b"\xef\xbb\xbfclass B { void M() { } }\n")
    result = CSharpParser().parse(path)
    assert result.warnings == []
    (klass,) = of_kind(result, NodeKind.CLASS)
    assert klass.name == "B"
    assert (klass.span.start_line, klass.span.start_col) == (1, 3)


@pytest.mark.usefixtures("at_repo_root")
def test_a_walker_that_raises_takes_the_internal_error_arm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("walker exploded\non two lines")

    monkeypatch.setattr(csharp_parser, "_walk", boom)
    result = CSharpParser().parse(CONVEYOR)

    (file_node,) = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.domain is Domain.APP
    assert file_node.attrs == {
        "definition_count": None,
        "error_region_count": None,
        "missing_token_count": None,
        "string_literal_count": None,
        "string_literals": [],
    }
    assert result.edges == []
    assert codes(result) == [WARN_CSHARP_INTERNAL_ERROR]
    (warning,) = result.warnings
    assert "RuntimeError" in warning.message
    assert "\n" not in warning.message
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX
    assert result.content_hash == CSharpParser().parse(CONVEYOR).content_hash


def test_every_byte_value_never_raises(tmp_path: Path) -> None:
    path = tmp_path / "Bytes.cs"
    for payload in (bytes(range(1, 256)) * 4, bytes(range(256)), b"class " * 50, b"$\"" * 40):
        path.write_bytes(payload)
        result = CSharpParser().parse(path)
        assert result.content_hash


def test_points_past_the_cached_integers_are_read_safely(tmp_path: Path) -> None:
    """A line and a column past 256, read many times over. The pinned binding's
    `Point` getters for the row and the column return a reference they do not
    own (record `0184` decision 7); read through them, this test ends the
    process with an access violation. The reader indexes the point instead."""
    path = tmp_path / "Far.cs"
    path.write_bytes(
        b"\n" * 300 + b" " * 300 + b"class Far { void M() { int x = ; } }\n"
    )
    for _repeat in range(25):
        result = CSharpParser().parse(path)
        (klass,) = of_kind(result, NodeKind.CLASS)
        assert klass.name == "Far"
        assert (klass.span.start_line, klass.span.start_col) == (301, 300)
        (method,) = of_kind(result, NodeKind.METHOD)
        assert method.name == "M"
        fallbacks = [w for w in result.warnings if w.code == WARN_FALLBACK_REGEX]
        assert [(w.span.start_line, w.span.start_col) for w in fallbacks if w.span] == [(301, 329)]
        assert result.stage is DegradationStage.REGEX_CHUNK


def test_an_unreadable_path_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        CSharpParser().parse(tmp_path / "Missing.cs")


# --------------------------------------------------------------------------
# The facet: string_literals, P17-H's contract (Q2)
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_every_node_carries_a_string_literals_list_of_four_key_entries() -> None:
    for fixture in (CONVEYOR, LOG, PROGRAM, BROKEN):
        result = CSharpParser().parse(fixture)
        total = 0
        for node in result.nodes:
            assert isinstance(node.attrs["string_literals"], list), (fixture, node.name)
            for entry in node.attrs["string_literals"]:
                assert set(entry) == FACET_KEYS, (fixture, node.name, entry)
                assert entry["kind"] in ("plain", "verbatim", "interpolated", "raw")
                assert isinstance(entry["text"], str) and entry["text"]
                assert 1 <= entry["start_line"] <= entry["end_line"]
            total += len(node.attrs["string_literals"])
        (file_node,) = of_kind(result, NodeKind.FILE)
        assert file_node.attrs["string_literal_count"] == total, fixture


@pytest.mark.usefixtures("at_repo_root")
def test_log_carries_its_seven_string_literals_in_order_with_kinds_and_source_text() -> None:
    """The seven forms in `Log`'s body -- plain, verbatim over two lines, `$`,
    `$@`, raw over three lines, raw interpolated, and the lambda's -- each as
    the source bytes read, prefix and quotes included, no unescaping and no
    hole substitution; the `char` literal is not among them."""
    result = CSharpParser().parse(LOG)
    log = node_for(result, NodeKind.METHOD, "Plant.Control.Conveyor.Log")
    assert literals(log) == LOG_LITERALS
    raw = LOG.read_bytes().decode("utf-8")
    for _kind, _first, _last, text in LOG_LITERALS:
        assert text in raw, text
    assert "'x'" not in [text for _k, _f, _l, text in literals(log)]
    for qualified in (
        "Plant.Control.Conveyor",
        "Plant.Control.Conveyor.Reset",
        "Plant.Control.Conveyor.reset",
        "Plant.Control.Conveyor.Conveyor",
    ):
        kind = NodeKind.CLASS if qualified == "Plant.Control.Conveyor" else NodeKind.METHOD
        assert node_for(result, kind, qualified).attrs["string_literals"] == []


@pytest.mark.usefixtures("at_repo_root")
def test_class_level_literals_land_on_the_class_node() -> None:
    """The attribute argument, the const field's value and the property
    initializer sit in the class body outside any member body, so each lands
    on the class, in document order; no method in `Conveyor.cs` holds one."""
    result = CSharpParser().parse(CONVEYOR)
    conveyor = node_for(result, NodeKind.CLASS, "Plant.Control.Conveyor")
    assert literals(conveyor) == [
        ("plain", 7, 7, '"Main line conveyor"'),
        ("plain", 10, 10, '"conveyor_state"'),
        ("plain", 18, 18, '"belt-1"'),
    ]
    for node in result.nodes:
        if node.id != conveyor.id:
            assert node.attrs["string_literals"] == [], node.name


@pytest.mark.usefixtures("at_repo_root")
def test_a_top_level_literal_lands_on_the_file_node_and_the_count_covers_the_file() -> None:
    result = CSharpParser().parse(PROGRAM)
    (file_node,) = of_kind(result, NodeKind.FILE)
    assert literals(file_node) == [("plain", 3, 3, '"Server=plant-db;Database=control;"')]
    assert file_node.attrs["string_literal_count"] == 2
    helper = node_for(result, NodeKind.CLASS, "Helper")
    assert literals(helper) == [("plain", 11, 11, '"SELECT 1 FROM dual"')]
    assert node_for(result, NodeKind.FUNCTION, "Add").attrs["string_literals"] == []


@pytest.mark.usefixtures("at_repo_root")
def test_the_literal_after_the_damage_in_broken_lands_on_its_own_method() -> None:
    result = CSharpParser().parse(BROKEN)
    after = node_for(result, NodeKind.METHOD, "Broken.Region.After")
    assert literals(after) == [("plain", 6, 6, '"SELECT 1 FROM t"')]
    for node in result.nodes:
        if node.id != after.id:
            assert node.attrs["string_literals"] == [], node.name


def test_a_literal_inside_an_error_region_lands_on_its_method(tmp_path: Path) -> None:
    """Measured on the pinned grammar: two adjacent literals put the first
    inside an `ERROR` region within the method's body. The literal pass
    descends `ERROR` regions, so the entry is still there and still on the
    method, while the walk reads nothing under the region."""
    path = tmp_path / "Damaged.cs"
    path.write_bytes(b'class R { void M() { var s = "SELECT 1" "two"; } void N() { } }\n')
    result = CSharpParser().parse(path)
    assert result.stage is DegradationStage.REGEX_CHUNK
    assert codes(result) == [WARN_FALLBACK_REGEX]
    assert [n.name for n in definitions(result)] == ["R", "M", "N"]
    (method,) = [n for n in of_kind(result, NodeKind.METHOD) if n.name == "M"]
    assert literals(method) == [("plain", 1, 1, '"SELECT 1"'), ("plain", 1, 1, '"two"')]
    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs["string_literal_count"] == 2
    assert file_node.attrs["error_region_count"] == 1


def test_a_literal_nested_in_an_interpolation_hole_is_its_own_entry(tmp_path: Path) -> None:
    path = tmp_path / "Hole.cs"
    path.write_bytes(b'class R { void M() { var s = $"a{"b"}c"; } }\n')
    result = CSharpParser().parse(path)
    assert result.warnings == []
    (method,) = of_kind(result, NodeKind.METHOD)
    assert literals(method) == [
        ("interpolated", 1, 1, '$"a{"b"}c"'),
        ("plain", 1, 1, '"b"'),
    ]
    (file_node,) = of_kind(result, NodeKind.FILE)
    assert file_node.attrs["string_literal_count"] == 2
