"""The InTouch tag-list reader reads the layout its brief fixes, and never raises.

Record `0180` (`P17-D`). The committed test file is `testdata/intouch/TagExport.csv`,
hand-written and clean; every refusal, the not-a-tag-list case, the lossy decode
and the garbage input are built under `tmp_path` here instead.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.graph.models import (
    Domain,
    EdgeKind,
    NodeKind,
    derive_node_id,
)
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.degradation import WARN_ENCODING_REPLACED, LadderTracker
from backend.app.parsers.intouch_tags_parser import (
    WARN_INTOUCH_DUPLICATE_TAG,
    WARN_INTOUCH_INTERNAL_ERROR,
    WARN_INTOUCH_NOT_A_TAG_LIST,
    WARN_INTOUCH_ROW_MALFORMED,
    WARN_INTOUCH_ROW_OUTSIDE_SECTION,
    InTouchTagListParser,
    _decode_text,
)
from backend.app.parsers.st_parser import _decode_text as st_decode_text

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURE = Path("testdata/intouch/TagExport.csv")

#: The nine tags in the committed file, in file order, with each one's type.
FIXTURE_TAGS = [
    ("FillValveOpen", "IODisc"),
    ("PumpRunning", "IODisc"),
    ("HighLevelAlarm", "IODisc"),
    ("TankLevel", "IOReal"),
    ("LineFlow", "IOReal"),
    ("Tank1Temp", "IOReal"),
    ("BatchCount", "IOInt"),
    ("RecipeNumber", "IOInt"),
    ("FaultCode", "IOInt"),
]


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def write_csv(directory: Path, name: str, text: str) -> Path:
    """Write `text` byte for byte: no newline translation on any platform."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(text.encode("utf-8"))
    return path


def codes(result: ParserResult) -> list[str]:
    return [warning.code for warning in result.warnings]


def tags(result: ParserResult) -> list[str]:
    return [node.name for node in result.nodes if node.kind is NodeKind.HMI_TAG]


# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------


def test_the_reader_is_a_parser_and_can_parse_reads_nothing(tmp_path: Path) -> None:
    reader = InTouchTagListParser()
    assert isinstance(reader, Parser)
    assert (reader.name, reader.version, reader.suffixes) == (
        "intouch_tags",
        "1.0.0",
        (".csv",),
    )
    absent = tmp_path / "never-written"
    assert reader.can_parse(absent / "tags.csv")
    assert reader.can_parse(absent / "TAGS.CSV")
    assert not reader.can_parse(absent / "tags.txt")
    assert not reader.can_parse(absent / "POU.TcPOU")
    assert not absent.exists()


# --------------------------------------------------------------------------
# The committed tag list
# --------------------------------------------------------------------------


def test_the_tag_list_yields_a_file_node_and_one_hmi_tag_per_tag(
    at_repo_root: None,
) -> None:
    root = Path("testdata/intouch")
    result = InTouchTagListParser(root).parse(FIXTURE)
    file = FIXTURE.as_posix()

    assert result.warnings == []
    assert result.stage is DegradationStage.STRUCTURED
    assert result.line_map is None
    assert (result.parser_name, result.parser_version) == ("intouch_tags", "1.0.0")

    file_node, *tag_nodes = result.nodes
    assert file_node.kind is NodeKind.FILE
    assert file_node.domain is Domain.HMI
    assert file_node.name == "TagExport.csv"
    assert file_node.id == derive_node_id(
        kind=NodeKind.FILE,
        domain=Domain.HMI,
        project="intouch",
        file=file,
        qualified_name=file,
    )
    assert file_node.attrs == {"tag_count": 9}

    assert [(n.name, n.attrs["tag_type"]) for n in tag_nodes] == FIXTURE_TAGS
    for node in tag_nodes:
        assert node.kind is NodeKind.HMI_TAG
        assert node.domain is Domain.HMI
        assert node.project == "intouch"
        assert node.file == file
        assert node.id == derive_node_id(
            kind=NodeKind.HMI_TAG,
            domain=Domain.HMI,
            project="intouch",
            file=file,
            qualified_name=node.name,
        )
        assert not {"calls", "reads", "writes"} & set(node.attrs)

    assert tag_nodes[0].attrs["fields"] == {
        "Comment": "Fill valve, open command",
        "AccessName": "PLC1",
        "ItemName": "000017",
    }
    assert tag_nodes[3].attrs["fields"] == {
        "Comment": "Tank level",
        "AccessName": "PLC1",
        "ItemName": "300001",
        "EngUnits": "%",
    }

    assert [(e.src, e.dst, e.kind, e.confidence) for e in result.edges] == [
        (file_node.id, node.id, EdgeKind.DECLARES, 1.0) for node in tag_nodes
    ]
    for edge, node in zip(result.edges, tag_nodes, strict=True):
        assert [(ref.file, ref.span) for ref in edge.evidence] == [(file, node.span)]


def test_spans_are_the_tag_rows_in_crlf_and_lf_files_alike(
    at_repo_root: None, tmp_path: Path
) -> None:
    raw = FIXTURE.read_bytes()
    assert raw.count(b"\r\n") == raw.count(b"\n") == 13, "the committed file is CRLF"
    lines = raw.decode("ascii").split("\r\n")

    crlf = tmp_path / "crlf" / "TagExport.csv"
    lf = tmp_path / "lf" / "TagExport.csv"
    for path, data in ((crlf, raw), (lf, raw.replace(b"\r\n", b"\n"))):
        path.parent.mkdir()
        path.write_bytes(data)

    spans = []
    for path in (crlf, lf):
        result = InTouchTagListParser().parse(path)
        spans.append([(n.name, n.span) for n in result.nodes])
    assert spans[0] == spans[1]

    by_name = {name: span for name, span in spans[0]}
    first = by_name["FillValveOpen"]
    assert (first.start_line, first.start_col, first.end_line) == (3, 0, 3)
    assert first.end_col == len(lines[2])
    last = by_name["FaultCode"]
    assert (last.start_line, last.end_line, last.end_col) == (13, 13, len(lines[12]))
    file_span = by_name["TagExport.csv"]
    assert (file_span.start_line, file_span.end_line) == (1, 14)


def test_a_quoted_cell_holding_a_line_break_widens_its_rows_span(
    tmp_path: Path,
) -> None:
    path = write_csv(
        tmp_path,
        "tags.csv",
        ':IODisc,Comment\r\nValve,"two\r\nlines"\r\nPump,one\r\n',
    )
    result = InTouchTagListParser().parse(path)
    spans = {n.name: n.span for n in result.nodes if n.kind is NodeKind.HMI_TAG}
    assert (spans["Valve"].start_line, spans["Valve"].end_line) == (2, 3)
    assert spans["Valve"].end_col == len('lines"')
    assert (spans["Pump"].start_line, spans["Pump"].end_line) == (4, 4)


# --------------------------------------------------------------------------
# Recognition (Q2)
# --------------------------------------------------------------------------


def test_a_csv_that_is_not_a_tag_list_yields_no_node_and_one_note(
    tmp_path: Path,
) -> None:
    path = write_csv(tmp_path, "trend.csv", "Time,Level\r\n08:00,41.5\r\n08:01,:42\r\n")
    result = InTouchTagListParser().parse(path)

    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_INTOUCH_NOT_A_TAG_LIST]
    (note,) = result.warnings
    assert note.file == path.as_posix()
    assert note.span is None
    assert note.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_recognition_reads_the_first_non_blank_row(tmp_path: Path) -> None:
    tag_list = write_csv(tmp_path, "a.csv", "\r\n,,\r\n  :IOInt,Comment\r\nCount,x\r\n")
    assert tags(InTouchTagListParser().parse(tag_list)) == ["Count"]

    not_one = write_csv(tmp_path, "b.csv", "\r\nName,Value\r\n:IOInt,Comment\r\n")
    assert codes(InTouchTagListParser().parse(not_one)) == [
        WARN_INTOUCH_NOT_A_TAG_LIST
    ]


def test_an_empty_file_is_not_a_tag_list(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "empty.csv", "")
    result = InTouchTagListParser().parse(path)
    assert result.nodes == []
    assert codes(result) == [WARN_INTOUCH_NOT_A_TAG_LIST]
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_a_tag_list_with_no_tags_yields_the_file_node_alone(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "none.csv", ":mode=ask\r\n:IODisc,Comment,ItemName\r\n")
    result = InTouchTagListParser().parse(path)
    assert [n.kind for n in result.nodes] == [NodeKind.FILE]
    assert result.nodes[0].attrs == {"tag_count": 0}
    assert result.edges == []
    assert result.warnings == []


# --------------------------------------------------------------------------
# The layout
# --------------------------------------------------------------------------


def test_the_directive_row_is_ignored_and_does_not_close_a_section(
    tmp_path: Path,
) -> None:
    path = write_csv(
        tmp_path,
        "tags.csv",
        ":MODE=Update,ignored,cells\r\n"
        ":IOInt,Comment\r\n"
        "First,one\r\n"
        ":mode=ask\r\n"
        "Second,two\r\n",
    )
    result = InTouchTagListParser().parse(path)
    assert result.warnings == []
    assert tags(result) == ["First", "Second"]
    assert {n.attrs["tag_type"] for n in result.nodes[1:]} == {"IOInt"}


def test_a_row_with_fewer_cells_maps_only_the_cells_present(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path, "tags.csv", ":IOReal,Comment,AccessName,ItemName\r\nLevel,Tank level\r\n"
    )
    result = InTouchTagListParser().parse(path)
    assert result.warnings == []
    assert result.nodes[1].attrs == {
        "tag_type": "IOReal",
        "fields": {"Comment": "Tank level"},
    }


def test_blank_rows_are_skipped_silently(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "tags.csv", ":IOInt,Comment\r\n\r\n , \r\nCount,x\r\n\r\n")
    result = InTouchTagListParser().parse(path)
    assert result.warnings == []
    assert tags(result) == ["Count"]
    assert result.nodes[1].span.start_line == 4


# --------------------------------------------------------------------------
# Refusals (determination 7)
# --------------------------------------------------------------------------


def test_a_repeated_tag_differing_only_in_case_keeps_the_first_and_warns(
    tmp_path: Path,
) -> None:
    path = write_csv(
        tmp_path,
        "tags.csv",
        ":IOInt,Comment\r\nTank1,first\r\nPump,other\r\n:IOReal,Comment\r\nTANK1,second\r\n",
    )
    result = InTouchTagListParser().parse(path)

    assert tags(result) == ["Tank1", "Pump"]
    kept = result.nodes[1]
    assert kept.attrs == {"tag_type": "IOInt", "fields": {"Comment": "first"}}
    assert result.nodes[0].attrs == {"tag_count": 2}
    assert len({node.id for node in result.nodes}) == len(result.nodes)

    assert codes(result) == [WARN_INTOUCH_DUPLICATE_TAG]
    (warning,) = result.warnings
    assert warning.file == path.as_posix()
    assert warning.span is not None and warning.span.start_line == 5
    assert "line 5" in warning.message
    assert "line 2" in warning.message
    assert warning.stage is DegradationStage.STRUCTURED
    assert result.stage is DegradationStage.STRUCTURED


def test_a_row_outside_any_section_is_skipped_with_its_code(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "tags.csv", ":mode=ask\r\nStray,x\r\n:IOInt,Comment\r\nCount,y\r\n")
    result = InTouchTagListParser().parse(path)
    assert tags(result) == ["Count"]
    assert codes(result) == [WARN_INTOUCH_ROW_OUTSIDE_SECTION]
    (warning,) = result.warnings
    assert warning.span is not None and warning.span.start_line == 2
    assert warning.file == path.as_posix()
    assert result.stage is DegradationStage.STRUCTURED


def test_the_single_table_layout_warns_on_every_row_and_yields_no_tag(
    tmp_path: Path,
) -> None:
    path = write_csv(
        tmp_path,
        "tags.csv",
        ":mode=ask\r\nTagname,Type,Comment\r\nLevel,IOReal,x\r\n",
    )
    result = InTouchTagListParser().parse(path)
    assert tags(result) == []
    assert codes(result) == [WARN_INTOUCH_ROW_OUTSIDE_SECTION] * 2


def test_a_malformed_row_is_skipped_with_its_code(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        "tags.csv",
        ":IOInt,Comment,ItemName\r\n"
        ",orphan comment,400001\r\n"
        "Wide,a,b,c\r\n"
        "Count,fits,400002\r\n",
    )
    result = InTouchTagListParser().parse(path)
    assert tags(result) == ["Count"]
    assert codes(result) == [WARN_INTOUCH_ROW_MALFORMED] * 2
    assert [w.span.start_line for w in result.warnings if w.span is not None] == [2, 3]
    assert {w.file for w in result.warnings} == {path.as_posix()}
    assert result.stage is DegradationStage.STRUCTURED


# --------------------------------------------------------------------------
# The project (Q4)
# --------------------------------------------------------------------------


def test_the_project_is_the_loaded_folder_when_a_root_is_supplied(
    tmp_path: Path,
) -> None:
    root = tmp_path / "LoadedFolder"
    path = write_csv(root / "hmi" / "exports", "tags.csv", ":IOInt,Comment\r\nCount,x\r\n")

    rooted = InTouchTagListParser(root).parse(path)
    assert {node.project for node in rooted.nodes} == {"LoadedFolder"}

    bare = InTouchTagListParser().parse(path)
    assert {node.project for node in bare.nodes} == {"exports"}
    assert codes(rooted) == codes(bare) == []


# --------------------------------------------------------------------------
# Decoding (determination 2)
# --------------------------------------------------------------------------


def test_a_lossy_decode_warns_lowers_the_stage_and_still_reads_tags(
    tmp_path: Path,
) -> None:
    path = tmp_path / "tags.csv"
    path.write_bytes(b":IOInt,Comment\r\nCount,bad \x81 byte\r\n")
    result = InTouchTagListParser().parse(path)

    assert tags(result) == ["Count"]
    assert WARN_ENCODING_REPLACED in codes(result)
    assert result.stage is DegradationStage.REGEX_CHUNK
    assert "�" in result.nodes[1].attrs["fields"]["Comment"]


def test_the_decode_ladder_matches_the_st_readers(tmp_path: Path) -> None:
    """`0x92` is a `cp1252` right single quote and not valid UTF-8, so the
    second rung answers; the lazy `errors="replace"` shortcut would not."""
    file = (tmp_path / "tags.csv").as_posix()
    raw = b":IOInt,Comment\r\nCount,don\x92t drop this\r\n"
    ours = _decode_text(raw, file, LadderTracker())
    assert ours == st_decode_text(raw, file, LadderTracker())
    assert "’" in ours
    assert "�" not in ours

    for probe in (
        b"plain ascii\n",
        ":with a bom\n".encode("utf-8-sig"),
        "é utf-8 accented\n".encode(),
        b"\xff\xfe\x00 undecodable by either\n",
    ):
        ours_tracker, st_tracker = LadderTracker(), LadderTracker()
        assert _decode_text(probe, file, ours_tracker) == st_decode_text(
            probe, file, st_tracker
        ), probe
        assert [w.code for w in ours_tracker.warnings] == [
            w.code for w in st_tracker.warnings
        ], probe
        assert ours_tracker.stage is st_tracker.stage, probe


# --------------------------------------------------------------------------
# Never raises (determination 8)
# --------------------------------------------------------------------------


def test_garbage_bytes_never_raise_and_take_the_internal_error_arm(
    tmp_path: Path,
) -> None:
    """A lone carriage return inside an unquoted cell makes the `csv` module
    raise; the reader turns that into one note and no node."""
    path = tmp_path / "garbage.csv"
    path.write_bytes(b":IODisc,Comment\r\n\x81\xff\x00Tag\rX,1\r\nMore,2\r\n")
    result = InTouchTagListParser().parse(path)

    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_INTOUCH_INTERNAL_ERROR]
    (warning,) = result.warnings
    assert "\n" not in warning.message and "\r" not in warning.message
    assert "Error" in warning.message
    assert warning.file == path.as_posix()
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_every_byte_value_never_raises(tmp_path: Path) -> None:
    path = tmp_path / "bytes.csv"
    for payload in (bytes(range(256)) * 4, b":" + bytes(range(256)), b"\x00" * 64):
        path.write_bytes(payload)
        result = InTouchTagListParser().parse(path)
        assert result.content_hash


def test_an_unreadable_path_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        InTouchTagListParser().parse(tmp_path / "missing.csv")
