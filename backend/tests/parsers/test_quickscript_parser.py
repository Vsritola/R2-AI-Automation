"""The QuickScript reader reads the shape its brief fixes, and never raises.

Record `0181` (`P17-D2`). The committed scripts under `testdata/quickscripts/`
are hand-written and clean; every refusal, the not-a-script case, the
unbalanced, unterminated and bad-header cases, the lossy decode and the
garbage input are built under `tmp_path` here instead.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from backend.app.graph.models import Domain, EdgeKind, NodeKind, derive_node_id
from backend.app.parsers import quickscript_parser
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.degradation import WARN_ENCODING_REPLACED, LadderTracker
from backend.app.parsers.quickscript_parser import (
    UNKNOWN_SCRIPT_TYPE,
    WARN_QUICKSCRIPT_HEADER_IGNORED,
    WARN_QUICKSCRIPT_INTERNAL_ERROR,
    WARN_QUICKSCRIPT_NOT_A_SCRIPT,
    WARN_QUICKSCRIPT_UNBALANCED_BLOCK,
    WARN_QUICKSCRIPT_UNTERMINATED,
    QuickScriptParser,
    _decode_text,
)
from backend.app.parsers.st_parser import _decode_text as st_decode_text

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path("testdata/quickscripts")
FALLBACK_REGEX = "WARN_PARSE_FALLBACK_REGEX"


@pytest.fixture()
def at_repo_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(REPO_ROOT)


def write_script(directory: Path, name: str, text: str) -> Path:
    """Write `text` byte for byte: no newline translation on any platform."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(text.encode("utf-8"))
    return path


def read(path: Path, root: Path | None = None) -> ParserResult:
    return QuickScriptParser(root).parse(path)


def codes(result: ParserResult) -> list[str]:
    return [warning.code for warning in result.warnings]


def script(result: ParserResult) -> Any:
    (node,) = [n for n in result.nodes if n.kind is not NodeKind.FILE]
    return node


def texts(result: ParserResult, key: str) -> list[str]:
    return [entry["text"] for entry in script(result).attrs[key]]


def span(start_line: int, start_col: int, end_line: int, end_col: int) -> dict[str, int]:
    return {
        "start_line": start_line,
        "start_col": start_col,
        "end_line": end_line,
        "end_col": end_col,
    }


# --------------------------------------------------------------------------
# Identity
# --------------------------------------------------------------------------


def test_the_reader_is_a_parser_and_can_parse_reads_nothing(tmp_path: Path) -> None:
    reader = QuickScriptParser()
    assert isinstance(reader, Parser)
    assert (reader.name, reader.version, reader.suffixes) == (
        "quickscript",
        "1.0.0",
        (".vbi", ".vi"),
    )
    absent = tmp_path / "never-written"
    assert reader.can_parse(absent / "Overview.vbi")
    assert reader.can_parse(absent / "SCALE.VI")
    assert not reader.can_parse(absent / "printout.txt")
    assert not reader.can_parse(absent / "TagExport.csv")
    assert not reader.can_parse(absent / "POU.TcPOU")
    assert not absent.exists()


# --------------------------------------------------------------------------
# The committed scripts
# --------------------------------------------------------------------------


@pytest.mark.usefixtures("at_repo_root")
def test_each_script_yields_a_file_node_a_script_node_and_a_declares_edge() -> None:
    expected = {
        "BatchCount_DataChange.vbi": (NodeKind.SCRIPT, "BatchCounted", "data_change"),
        "Overview_OnShow.vbi": (NodeKind.SCRIPT, "Overview", "window"),
        "ScaleFlow.vi": (NodeKind.FUNCTION, "ScaleFlow", "quickfunction"),
        "Startup.vi": (NodeKind.SCRIPT, "Startup", UNKNOWN_SCRIPT_TYPE),
    }
    for file_name, (kind, name, script_type) in expected.items():
        path = FIXTURES / file_name
        result = read(path)
        file = path.as_posix()

        assert result.source_file == file
        assert (result.parser_name, result.parser_version) == ("quickscript", "1.0.0")
        assert result.line_map is None
        assert result.warnings == []
        assert result.stage is DegradationStage.STRUCTURED

        file_node, node = result.nodes
        assert file_node.kind is NodeKind.FILE
        assert file_node.name == file_name
        assert file_node.attrs == {"script_type": script_type}
        assert file_node.id == derive_node_id(
            kind=NodeKind.FILE,
            domain=Domain.HMI,
            project="quickscripts",
            file=file,
            qualified_name=file,
        )
        assert (node.kind, node.name, node.attrs["script_type"]) == (
            kind,
            name,
            script_type,
        )
        assert {file_node.domain, node.domain} == {Domain.HMI}
        assert {file_node.project, node.project} == {"quickscripts"}
        assert {file_node.file, node.file} == {file}
        assert node.id == derive_node_id(
            kind=kind,
            domain=Domain.HMI,
            project="quickscripts",
            file=file,
            qualified_name=name,
        )
        (edge,) = result.edges
        assert (edge.src, edge.dst, edge.kind) == (file_node.id, node.id, EdgeKind.DECLARES)
        assert edge.evidence[0].span == node.span


@pytest.mark.usefixtures("at_repo_root")
def test_the_header_names_the_script_and_its_type() -> None:
    """THE NAME-FROM-HEADER CASE: `@Name` and `@ScriptType`, every field kept
    as written and `@Param` as a list; no header takes the stem and `unknown`."""
    function = script(read(FIXTURES / "ScaleFlow.vi"))
    assert function.name == "ScaleFlow"
    assert function.attrs["header"] == {
        "ScriptType": "QuickFunction",
        "Name": "ScaleFlow",
        "Param": ["RawFlow Real", "Factor Integer"],
        "Returns": "REAL",
        "Description": "Scales a raw flow reading by a whole-number factor.",
    }
    assert function.attrs["params"] == ["RawFlow", "Factor"]

    window = script(read(FIXTURES / "Overview_OnShow.vbi"))
    assert window.name == "Overview"
    assert window.attrs["header"]["Event"] == "OnShow"
    assert window.attrs["params"] == []

    startup = script(read(FIXTURES / "Startup.vi"))
    assert (startup.name, startup.attrs["script_type"]) == ("Startup", "unknown")
    assert startup.attrs["header"] == {}


@pytest.mark.usefixtures("at_repo_root")
def test_the_window_scripts_references_land_in_their_keys() -> None:
    result = read(FIXTURES / "Overview_OnShow.vbi")
    node = script(result)
    assert node.span.model_dump() == span(7, 0, 22, 22)
    assert texts(result, "dims") == ["Level"]
    assert texts(result, "reads") == [
        "TankLevel",
        "PumpRunning",
        "HighLevelAlarm",
        "$Second",
        "LineFlow",
    ]
    assert texts(result, "writes") == [
        "RecipeNumber",
        "FaultCode",
        "FaultCode",
        "FaultCode",
    ]
    assert node.attrs["dotfields"] == [
        {"text": "HighLevelAlarm.Alarm", "span": span(13, 7, 13, 27)}
    ]
    assert node.attrs["reads"][2] == {"text": "HighLevelAlarm", "span": span(13, 7, 13, 21)}
    assert node.attrs["calls"] == [{"text": "ScaleFlow", "span": span(21, 5, 21, 14)}]
    assert texts(result, "builtin_calls") == ["Show"]
    assert node.attrs["string_literals"] == [
        {"text": "Overview Trend", "span": span(22, 5, 22, 21)}
    ]
    assert node.attrs["remote_references"] == []


@pytest.mark.usefixtures("at_repo_root")
def test_the_data_change_script_keeps_remote_references_and_literals_apart() -> None:
    result = read(FIXTURES / "BatchCount_DataChange.vbi")
    assert texts(result, "reads") == ["BatchCount", "ConnectionID"]
    assert texts(result, "writes") == []
    assert texts(result, "dims") == ["Pass"]
    assert texts(result, "calls") == []
    assert texts(result, "builtin_calls") == ["SQLInsert"]
    assert texts(result, "remote_references") == ["PLC1:Motor_Run"]
    assert texts(result, "string_literals") == ["BatchLog", "BatchBindList"]


@pytest.mark.usefixtures("at_repo_root")
def test_a_quickfunction_reads_neither_its_parameters_nor_its_locals() -> None:
    result = read(FIXTURES / "ScaleFlow.vi")
    for key in ("reads", "writes", "calls", "dotfields"):
        assert texts(result, key) == [], key
    assert texts(result, "dims") == ["Scaled"]


def test_crlf_and_lf_files_give_the_same_spans(tmp_path: Path) -> None:
    for file_name in ("Overview_OnShow.vbi", "BatchCount_DataChange.vbi"):
        crlf = (REPO_ROOT / FIXTURES / file_name).read_bytes()
        assert crlf.count(b"\r\n") == crlf.count(b"\n") > 0
        (tmp_path / "crlf").mkdir(exist_ok=True)
        (tmp_path / "lf").mkdir(exist_ok=True)
        (tmp_path / "crlf" / file_name).write_bytes(crlf)
        (tmp_path / "lf" / file_name).write_bytes(crlf.replace(b"\r\n", b"\n"))

        a = script(read(tmp_path / "crlf" / file_name))
        b = script(read(tmp_path / "lf" / file_name))
        assert a.span == b.span
        assert a.attrs == b.attrs


# --------------------------------------------------------------------------
# Recognition (determination 3)
# --------------------------------------------------------------------------


def test_a_file_that_is_not_a_script_yields_no_node_and_one_note(tmp_path: Path) -> None:
    """THE NOT-A-SCRIPT CASE: no statement, a NUL, an empty file, a UTF-16
    file, a binary LabVIEW-like `.vi` and a first token that is not a name."""
    cases = {
        "prose.vbi": b"Just some notes about the pump\r\n",
        "nul.vbi": b"A = 1;\x00\r\n",
        "empty.vi": b"",
        "utf16.vbi": "A = 1;\r\n".encode("utf-16"),
        "labview.vi": b"RSRC\r\n\x00\x03LVINLBVW\x00\x00",
        "leading.vbi": b"; A = 1;\r\n",
        "number.vbi": b"42 = A;\r\n",
    }
    for name, payload in cases.items():
        path = tmp_path / name
        path.write_bytes(payload)
        result = read(path)
        assert result.nodes == [], name
        assert result.edges == [], name
        assert codes(result) == [WARN_QUICKSCRIPT_NOT_A_SCRIPT], name
        (note,) = result.warnings
        assert note.file == path.as_posix()
        assert note.span is None
        assert note.stage is DegradationStage.CHUNK_INDEX
        assert result.stage is DegradationStage.CHUNK_INDEX


def test_comments_and_strings_do_not_make_a_file_a_script(tmp_path: Path) -> None:
    path = write_script(tmp_path, "notes.vbi", '{ A = 1; }\r\n"B = 2;"\r\n')
    assert codes(read(path)) == [WARN_QUICKSCRIPT_NOT_A_SCRIPT]


# --------------------------------------------------------------------------
# References (determinations 5 and 6)
# --------------------------------------------------------------------------


def test_a_dotfield_keeps_its_tag_name_as_the_reference(tmp_path: Path) -> None:
    """THE DOTFIELD CASE: the builder's normalized rung also matches a dotted
    reference's trailing segment (F8), so `Tank.Alarm` is emitted as `Tank`."""
    path = write_script(tmp_path, "s.vbi", "Tank.Alarm = 1;\nLevel = Pump.Speed;\n")
    result = read(path)
    assert texts(result, "writes") == ["Tank", "Level"]
    assert texts(result, "reads") == ["Pump"]
    assert texts(result, "dotfields") == ["Tank.Alarm", "Pump.Speed"]
    assert script(result).attrs["writes"][0]["span"] == span(1, 0, 1, 4)
    assert script(result).attrs["dotfields"][0]["span"] == span(1, 0, 1, 10)


def test_only_a_call_statement_or_expression_yields_calls(tmp_path: Path) -> None:
    """THE CALL-ONLY CASE: a standard function never enters `calls`, where it
    would resolve to nothing, silently, on every script (F7)."""
    path = write_script(
        tmp_path,
        "s.vbi",
        "CALL Fn(A);\nStringLen(B);\nC = Max(D, E);\nAck F;\nG = CALL Other(H);\n"
        "Call lower(I);\n",
    )
    result = read(path)
    assert texts(result, "calls") == ["Fn", "Other", "lower"]
    assert texts(result, "builtin_calls") == ["StringLen", "Max", "Ack"]
    assert texts(result, "reads") == ["A", "B", "D", "E", "F", "H", "I"]
    assert texts(result, "writes") == ["C", "G"]


def test_locals_are_excluded_from_every_reference_key_after_their_dim(
    tmp_path: Path,
) -> None:
    """THE DIM CASE: a local, case-insensitively, from its `DIM` onwards."""
    path = write_script(
        tmp_path,
        "s.vbi",
        "Early = Late;\nDIM Count AS Integer;\nDIM Late;\n"
        "Count = Total + COUNT;\nX = count.Field + Late;\n"
        "FOR Count = 1 TO Limit\nNEXT;\n",
    )
    result = read(path)
    assert texts(result, "dims") == ["Count", "Late"]
    assert texts(result, "reads") == ["Late", "Total", "Limit"]
    assert texts(result, "writes") == ["Early", "X"]
    assert texts(result, "dotfields") == []


def test_keywords_are_not_references_and_system_tags_are(tmp_path: Path) -> None:
    path = write_script(
        tmp_path,
        "s.vbi",
        "if A and not B or C mod 2 == 0 then\n  $Minute = $Second SHL 1;\nendif;\n"
        "FOR I = 0x0F TO 1E-3 STEP -1\n  EXIT FOR;\nNEXT;\n",
    )
    result = read(path)
    assert texts(result, "reads") == ["A", "B", "C", "$Second"]
    assert texts(result, "writes") == ["$Minute", "I"]
    assert result.warnings == []
    assert result.stage is DegradationStage.STRUCTURED


def test_statements_split_at_then_and_else_and_after_a_for_line(tmp_path: Path) -> None:
    path = write_script(
        tmp_path,
        "s.vbi",
        "IF A THEN B = 1; ELSE IF C THEN D = 2; ENDIF; ENDIF;\n"
        "FOR I = 1 TO N\nE = I;\nNEXT;\n",
    )
    result = read(path)
    assert texts(result, "writes") == ["B", "D", "I", "E"]
    assert texts(result, "reads") == ["A", "C", "N", "I"]
    assert result.warnings == []


# --------------------------------------------------------------------------
# Balance (determination 8)
# --------------------------------------------------------------------------


def test_an_unbalanced_block_warns_lowers_the_stage_and_still_reads(
    tmp_path: Path,
) -> None:
    """THE UNBALANCED CASE: a missing ENDIF, a missing NEXT, a closer with no
    opener, and the `ELSE IF` with one `ENDIF` that later versions reportedly
    accept."""
    cases = {
        "no_endif.vbi": ("IF A == 1 THEN\n  B = 2;\n", 1),
        "no_next.vbi": ("FOR I = 1 TO 3\n  B = I;\n", 1),
        "stray.vbi": ("B = 2;\nENDIF;\n", 2),
        "else_if.vbi": ("IF A THEN B = 1;\nELSE IF C THEN B = 2;\nENDIF;\n", 1),
    }
    for name, (text, line) in cases.items():
        result = read(write_script(tmp_path, name, text))
        assert codes(result) == [WARN_QUICKSCRIPT_UNBALANCED_BLOCK, FALLBACK_REGEX], name
        assert result.warnings[0].span is not None
        assert result.warnings[0].span.start_line == line, name
        assert f"line {line}" in result.warnings[0].message
        assert result.stage is DegradationStage.REGEX_CHUNK, name
        assert "B" in texts(result, "writes"), name
        assert len(result.nodes) == 2


# --------------------------------------------------------------------------
# Unterminated comments and strings (determination 10)
# --------------------------------------------------------------------------


def test_an_unterminated_comment_or_string_warns_and_reads_nothing_after_it(
    tmp_path: Path,
) -> None:
    for name, text in (
        ("comment.vbi", "A = 1;\n{ never closed\nB = 2;\n"),
        ("string.vbi", 'A = 1;\nShow "never closed;\nB = 2;\n'),
    ):
        result = read(write_script(tmp_path, name, text))
        assert codes(result) == [WARN_QUICKSCRIPT_UNTERMINATED, FALLBACK_REGEX], name
        assert result.warnings[0].span is not None
        assert result.warnings[0].span.start_line == 2
        assert result.stage is DegradationStage.REGEX_CHUNK
        assert texts(result, "writes") == ["A"], name
        assert texts(result, "string_literals") == []


# --------------------------------------------------------------------------
# The header (determination 4)
# --------------------------------------------------------------------------


def test_a_header_naming_an_unknown_type_is_ignored_whole_with_a_warning(
    tmp_path: Path,
) -> None:
    """Operator's answer at execution, 2026-09-17: the whole header is
    ignored, so its `@Name` is not used either (record `0181`)."""
    path = write_script(
        tmp_path, "Stem.vbi", "{>\n@ScriptType Bogus\n@Name Named\n{<}\nA = 1;\n"
    )
    result = read(path)
    node = script(result)
    assert (node.name, node.attrs["script_type"], node.attrs["header"]) == (
        "Stem",
        UNKNOWN_SCRIPT_TYPE,
        {},
    )
    assert codes(result) == [WARN_QUICKSCRIPT_HEADER_IGNORED]
    assert result.warnings[0].span is not None
    assert result.warnings[0].span.start_line == 2
    assert result.stage is DegradationStage.STRUCTURED
    assert node.span.start_line == 1


def test_a_repeated_header_field_keeps_its_first_value_with_a_warning(
    tmp_path: Path,
) -> None:
    path = write_script(
        tmp_path,
        "s.vbi",
        "{> @ScriptType Window\n@Name One\n@name Two\n@Param P1\n@PARAM P2\n{<}\nA = 1;\n",
    )
    result = read(path)
    node = script(result)
    assert node.name == "One"
    assert node.attrs["header"] == {
        "ScriptType": "Window",
        "Name": "One",
        "Param": ["P1", "P2"],
    }
    assert node.attrs["params"] == []
    assert codes(result) == [WARN_QUICKSCRIPT_HEADER_IGNORED]
    assert result.warnings[0].span is not None
    assert result.warnings[0].span.start_line == 3
    assert node.span.start_line == 7


def test_the_community_spellings_fold_to_the_script_types(tmp_path: Path) -> None:
    for stated, folded in (
        ("KeyScript", "key"),
        ("DataChange", "data_change"),
        ("Application-Script", "application"),
        ("activex_event", "activex_event"),
        ("CONDITION", "condition"),
        ("Action", "action"),
    ):
        path = write_script(tmp_path, "s.vbi", f"{{>\n@ScriptType {stated}\n{{<}}\nA = 1;\n")
        result = read(path)
        assert script(result).attrs["script_type"] == folded, stated
        assert result.warnings == []


def test_a_header_that_is_not_the_first_comment_is_an_ordinary_comment(
    tmp_path: Path,
) -> None:
    path = write_script(
        tmp_path, "Plain.vbi", "{ first }\n{>\n@Name Later\n{<}\nA = 1;\n"
    )
    node = script(read(path))
    assert (node.name, node.attrs["script_type"], node.attrs["header"]) == (
        "Plain",
        UNKNOWN_SCRIPT_TYPE,
        {},
    )


def test_a_header_without_a_script_type_keeps_its_name(tmp_path: Path) -> None:
    path = write_script(tmp_path, "s.vi", "{>\n@Name Only\n{<}\nA = 1;\n")
    result = read(path)
    node = script(result)
    assert (node.kind, node.name, node.attrs["script_type"]) == (
        NodeKind.SCRIPT,
        "Only",
        UNKNOWN_SCRIPT_TYPE,
    )
    assert result.warnings == []


def test_a_quickfunction_parameter_name_is_the_first_word_not_a_type(
    tmp_path: Path,
) -> None:
    path = write_script(
        tmp_path,
        "f.vi",
        "{>\n@ScriptType QuickFunction\n@Name F\n@Param Real Speed\n@Param count\n{<}\n"
        "RETURN Speed * COUNT + Other;\n",
    )
    result = read(path)
    node = script(result)
    assert node.kind is NodeKind.FUNCTION
    assert node.attrs["params"] == ["Speed", "count"]
    assert texts(result, "reads") == ["Other"]


# --------------------------------------------------------------------------
# The project (determination 9, `0180` Q4)
# --------------------------------------------------------------------------


def test_the_project_is_the_loaded_folder_when_a_root_is_supplied(
    tmp_path: Path,
) -> None:
    """THE PROJECT CASE."""
    root = tmp_path / "LineOne"
    path = write_script(root / "hmi" / "scripts", "s.vbi", "A = 1;\n")
    with_root = read(path, root)
    assert {node.project for node in with_root.nodes} == {"LineOne"}
    without_root = read(path)
    assert {node.project for node in without_root.nodes} == {"scripts"}


# --------------------------------------------------------------------------
# Decoding (determination 2)
# --------------------------------------------------------------------------


def test_a_lossy_decode_warns_lowers_the_stage_and_still_reads(tmp_path: Path) -> None:
    path = tmp_path / "lossy.vbi"
    path.write_bytes(b"A = 1;\r\nB = \x81\xff;\r\n")
    result = read(path)
    assert codes(result) == [WARN_ENCODING_REPLACED, FALLBACK_REGEX]
    assert result.stage is DegradationStage.REGEX_CHUNK
    assert texts(result, "writes") == ["A", "B"]


def test_the_decode_ladder_matches_the_st_readers(tmp_path: Path) -> None:
    """`0x92` is a `cp1252` right single quote and not valid UTF-8, so the
    second rung answers; the lazy `errors="replace"` shortcut would not."""
    file = (tmp_path / "s.vbi").as_posix()
    raw = b'Show "don\x92t stop";\r\n'
    ours = _decode_text(raw, file, LadderTracker())
    assert ours == st_decode_text(raw, file, LadderTracker())
    assert "’" in ours
    assert "�" not in ours

    for probe in (
        b"plain ascii;\n",
        "A = 1;\n".encode("utf-8-sig"),
        "é = 1;\n".encode(),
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
# Never raises (determination 11)
# --------------------------------------------------------------------------


def test_every_byte_value_never_raises(tmp_path: Path) -> None:
    path = tmp_path / "bytes.vbi"
    for payload in (
        bytes(range(256)) * 4,
        b"A = 1;" + bytes(range(1, 256)),
        b"{" * 64 + b";",
        b'"' * 63 + b";",
        b"IF THEN ELSE ENDIF FOR TO STEP NEXT EXIT DIM AS CALL RETURN;" * 8,
        b"\xff" * 64,
    ):
        path.write_bytes(payload)
        result = read(path)
        assert result.content_hash
        assert WARN_QUICKSCRIPT_INTERNAL_ERROR not in codes(result)


def test_an_internal_error_on_garbage_takes_the_never_raise_arm(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """THE NEVER-RAISES CASE. No input found makes the reader's own code
    raise, so a fault is injected where the garbage is read; the arm turns it
    into one note and no node."""

    def broken_mask(text: str) -> Any:
        raise RuntimeError("injected\nfault")

    monkeypatch.setattr(quickscript_parser, "_mask", broken_mask)
    path = tmp_path / "garbage.vbi"
    path.write_bytes(b"A = 1;\x81\xff\r\nB\rC;")
    result = read(path)

    assert result.nodes == []
    assert result.edges == []
    assert codes(result) == [WARN_QUICKSCRIPT_INTERNAL_ERROR]
    (warning,) = result.warnings
    assert "\n" not in warning.message and "\r" not in warning.message
    assert "RuntimeError: injected fault" in warning.message
    assert warning.file == path.as_posix()
    assert warning.stage is DegradationStage.CHUNK_INDEX
    assert result.stage is DegradationStage.CHUNK_INDEX


def test_an_unreadable_path_raises_oserror(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        read(tmp_path / "missing.vbi")
