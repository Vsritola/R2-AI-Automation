"""The `Parser` protocol and `ParserResult` are satisfiable and correct.

Proves the contract is usable before any real parser is written against it:
an in-test fake satisfies the protocol, a degraded result with a `WARN_*`
warning is representable, and the invariants that keep incremental indexing
honest (`content_hash`, parser version, line-map agreement) are enforced.
"""

from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.graph.models import Span
from backend.app.parsers.base import (
    DEGRADATION_ORDER,
    WARN_FALLBACK_CHUNK,
    WARN_FALLBACK_REGEX,
    DegradationStage,
    Parser,
    ParserResult,
    ParserWarning,
    content_hash_bytes,
    lowest_stage,
)
from backend.app.parsers.line_map import (
    BlockKind,
    LineEnding,
    LineMap,
    LineMapBlock,
)

SOURCE = "plc/PlcProjectA/POUs/FB_Pump.TcPOU"
SOURCE_BYTES = b"<POU Name=\"FB_Pump\"/>\r\n"
SOURCE_HASH = content_hash_bytes(SOURCE_BYTES)


class FakeParser:
    """Minimal structural implementation of the `Parser` protocol."""

    name = "fake-st"
    version = "0.1.0"
    suffixes = (".tcpou",)

    def can_parse(self, path: Path) -> bool:
        return path.suffix.lower() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        return ParserResult(
            source_file=path.as_posix(),
            nodes=[],
            edges=[],
            warnings=[],
            stage=DegradationStage.STRUCTURED,
            content_hash=SOURCE_HASH,
            parser_name=self.name,
            parser_version=self.version,
        )


def accepts_parser(parser: Parser) -> str:
    """Static (mypy) proof that `FakeParser` structurally satisfies Parser."""
    return parser.name


def sample_line_map() -> LineMap:
    return LineMap(
        container_file=SOURCE,
        container_hash=SOURCE_HASH,
        blocks=[
            LineMapBlock(
                member_path="FB_Pump",
                block_kind=BlockKind.IMPLEMENTATION,
                extracted_start_line=1,
                extracted_line_count=2,
                container_start_line=10,
                container_start_byte=100,
                container_end_byte=140,
                line_ending=LineEnding.CRLF,
                cdata_wrapped=True,
            )
        ],
    )


def test_fake_parser_is_recognised_as_a_parser() -> None:
    """The protocol is runtime-checkable and satisfiable without inheritance."""
    parser = FakeParser()
    assert isinstance(parser, Parser)
    assert accepts_parser(parser) == "fake-st"
    assert parser.can_parse(Path("a/B.TcPOU"))
    assert not parser.can_parse(Path("a/B.cs"))


def test_fake_parser_produces_a_valid_result() -> None:
    """`parse` returns a result carrying its own identity and hash."""
    result = FakeParser().parse(Path(SOURCE))
    assert result.source_file == SOURCE
    assert result.stage is DegradationStage.STRUCTURED
    assert result.content_hash == SOURCE_HASH
    assert (result.parser_name, result.parser_version) == ("fake-st", "0.1.0")
    assert result.line_map is None


def test_degradation_ladder_has_exactly_three_rungs() -> None:
    """Blueprint §6: structured -> regex/chunk -> chunk-level. No fourth."""
    assert DEGRADATION_ORDER == (
        DegradationStage.STRUCTURED,
        DegradationStage.REGEX_CHUNK,
        DegradationStage.CHUNK_INDEX,
    )
    assert [stage.rung for stage in DEGRADATION_ORDER] == [0, 1, 2]
    assert len(list(DegradationStage)) == 3


def test_lowest_stage_reports_the_worst_rung_reached() -> None:
    """A file's stage is the lowest rung any of its content required."""
    assert (
        lowest_stage(DegradationStage.STRUCTURED, DegradationStage.REGEX_CHUNK)
        is DegradationStage.REGEX_CHUNK
    )
    assert (
        lowest_stage(DegradationStage.CHUNK_INDEX, DegradationStage.REGEX_CHUNK)
        is DegradationStage.CHUNK_INDEX
    )
    assert (
        lowest_stage(DegradationStage.STRUCTURED, DegradationStage.STRUCTURED)
        is DegradationStage.STRUCTURED
    )


def test_degraded_result_with_warning_is_representable() -> None:
    """Criteria 2 and 6 are proven by naming and counting warnings."""
    warning = ParserWarning(
        code=WARN_FALLBACK_REGEX,
        message="structured ST parse failed on FB_Pump; used regex chunker",
        file=SOURCE,
        span=Span(start_line=12, start_col=0, end_line=18, end_col=0),
        stage=DegradationStage.REGEX_CHUNK,
    )
    result = ParserResult(
        source_file=SOURCE,
        nodes=[],
        edges=[],
        warnings=[warning],
        stage=DegradationStage.REGEX_CHUNK,
        content_hash=SOURCE_HASH,
        parser_name="fake-st",
        parser_version="0.1.0",
    )
    assert result.stage.rung > DegradationStage.STRUCTURED.rung
    assert [w.code for w in result.warnings] == [WARN_FALLBACK_REGEX]
    assert WARN_FALLBACK_CHUNK.startswith("WARN_")


def test_warning_code_must_be_a_stable_warn_identifier() -> None:
    """Codes are contract; free-text log lines are not acceptable here."""
    with pytest.raises(ValidationError):
        ParserWarning(
            code="fallback happened",
            message="m",
            file=SOURCE,
            stage=DegradationStage.CHUNK_INDEX,
        )


def test_result_carrying_a_line_map_validates() -> None:
    """TwinCAT-derived results carry the map that resolves their spans."""
    result = ParserResult(
        source_file=SOURCE,
        nodes=[],
        edges=[],
        warnings=[],
        line_map=sample_line_map(),
        stage=DegradationStage.STRUCTURED,
        content_hash=SOURCE_HASH,
        parser_name="fake-st",
        parser_version="0.1.0",
    )
    assert result.line_map is not None
    assert result.line_map.resolve("FB_Pump", BlockKind.IMPLEMENTATION, 2) == 11


def test_line_map_must_describe_the_parsed_file() -> None:
    """A map for another file, or another revision of it, is rejected."""
    other_file = sample_line_map().model_copy(
        update={"container_file": "plc/Other.TcPOU"}
    )
    with pytest.raises(ValidationError):
        ParserResult(
            source_file=SOURCE,
            nodes=[],
            edges=[],
            warnings=[],
            line_map=other_file,
            stage=DegradationStage.STRUCTURED,
            content_hash=SOURCE_HASH,
            parser_name="fake-st",
            parser_version="0.1.0",
        )
    stale = sample_line_map().model_copy(
        update={"container_hash": content_hash_bytes(b"older revision")}
    )
    with pytest.raises(ValidationError):
        ParserResult(
            source_file=SOURCE,
            nodes=[],
            edges=[],
            warnings=[],
            line_map=stale,
            stage=DegradationStage.STRUCTURED,
            content_hash=SOURCE_HASH,
            parser_name="fake-st",
            parser_version="0.1.0",
        )


def test_content_hash_is_required_and_must_be_a_sha256_digest() -> None:
    """Incremental re-index (§6) is meaningless without it.

    The omission case is built from a payload dict: a missing required
    keyword is a static error too, and what matters here is that the runtime
    contract refuses the result.
    """
    with pytest.raises(ValidationError):
        ParserResult.model_validate(
            {
                "source_file": SOURCE,
                "nodes": [],
                "edges": [],
                "warnings": [],
                "stage": DegradationStage.STRUCTURED.value,
                "parser_name": "fake-st",
                "parser_version": "0.1.0",
            }
        )
    with pytest.raises(ValidationError):
        ParserResult(
            source_file=SOURCE,
            nodes=[],
            edges=[],
            warnings=[],
            stage=DegradationStage.STRUCTURED,
            content_hash="NOTAHASH",
            parser_name="fake-st",
            parser_version="0.1.0",
        )


def test_content_hash_is_over_raw_bytes() -> None:
    """A line-ending-only change must change the hash (bytes, not text)."""
    crlf = content_hash_bytes(b"a\r\nb\r\n")
    lf = content_hash_bytes(b"a\nb\n")
    assert crlf != lf
    assert len(crlf) == 64 and crlf == crlf.lower()


def test_parser_identity_is_required() -> None:
    """Without a parser version, an improved parser never re-indexes."""
    with pytest.raises(ValidationError):
        ParserResult.model_validate(
            {
                "source_file": SOURCE,
                "nodes": [],
                "edges": [],
                "warnings": [],
                "stage": DegradationStage.STRUCTURED.value,
                "content_hash": SOURCE_HASH,
                "parser_name": "fake-st",
            }
        )
