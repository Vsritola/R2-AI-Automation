"""The parser registry refuses a bad table loudly and ships exactly six readers.

Record `0179` (`P17-C`). Two pins here move with the reader rows, and each
row moves them deliberately, watched failing first:

- **the registry census pin** -- `test_the_registry_census_names_exactly_six_readers`
  -- moves once per reader row: `P17-D` moved it (record `0180`), `P17-D2`
  moved it (record `0181`), `P17-E` moved it (record `0184`), `P17-F` moved it
  (record `0188`), `P17-G` moved it (record `0190`), and `P17-Q` is the row
  still to move it;
- **the collected-set pin** --
  `test_ingest_collects_exactly_the_container_csv_script_sql_cpp_and_cs_endings`
  -- moves only when a row collects a new ending: `P17-D` added `.csv` (record
  `0180`), `P17-D2` added `.vbi` and `.vi` (record `0181`), `P17-E` added `.sql`
  (record `0184`), `P17-F` added the seven C++ endings (record `0188`), `P17-G`
  added `.cs` (record `0190`), and `P17-Q` (loose `.st`) is the row `0179` Q1
  names for `.st`.

The refusals are driven with fake readers written in `test_parser_contract.py`'s
`FakeParser` form, and the placeholder refusal with a local placeholder class,
`_Placeholder`, the last Wave 6 stub having become the C# reader at `P17-G`
(record `0188` decision 11's forward, discharged by `0190`).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from backend.app.graph.project_walk import SOURCE_SUFFIXES
from backend.app.parsers.base import DegradationStage, Parser, ParserResult
from backend.app.parsers.registry import (
    REGISTRATIONS,
    ParserRegistration,
    ParserRegistryError,
    build_registry,
    collected_suffixes,
)
from backend.app.parsers.st_parser import StructuredTextParser

#: Any 64-hex digest satisfies `ParserResult`; no fake here is persisted.
_HASH = "0" * 64


class FakeReader:
    """A structural `Parser`, in `test_parser_contract.py`'s `FakeParser` form."""

    def __init__(
        self,
        name: str = "fake-a",
        suffixes: tuple[str, ...] = (".aaa",),
        accepts: bool = True,
    ) -> None:
        self.name = name
        self.version = "0.1.0"
        self.suffixes = suffixes
        self._accepts = accepts

    def can_parse(self, path: Path) -> bool:
        return self._accepts and path.suffix.lower() in self.suffixes

    def parse(self, path: Path) -> ParserResult:
        return ParserResult(
            source_file=path.as_posix(),
            nodes=[],
            edges=[],
            warnings=[],
            stage=DegradationStage.STRUCTURED,
            content_hash=_HASH,
            parser_name=self.name,
            parser_version=self.version,
        )


class _Placeholder:
    """A reader whose every member raises, in the Wave 6 stubs' form.

    The stubs themselves are gone -- the last, `CSharpParser`, became the C#
    reader at `P17-G` -- so the placeholder refusal is driven with this local
    class, which is what the stubs looked like from the registry's side.
    """

    @property
    def name(self) -> str:
        raise NotImplementedError("placeholder")

    @property
    def version(self) -> str:
        raise NotImplementedError("placeholder")

    @property
    def suffixes(self) -> tuple[str, ...]:
        raise NotImplementedError("placeholder")

    def can_parse(self, path: Path) -> bool:
        raise NotImplementedError("placeholder")

    def parse(self, path: Path) -> ParserResult:
        raise NotImplementedError("placeholder")


def fake(
    name: str = "fake-a",
    own: tuple[str, ...] = (".aaa",),
    collected: tuple[str, ...] | None = None,
    accepts: bool = True,
) -> ParserRegistration:
    """A registration whose factory ignores the root and builds a `FakeReader`."""
    return ParserRegistration(
        lambda _root: FakeReader(name, own, accepts),
        own if collected is None else collected,
    )


# --------------------------------------------------------------------------
# The shipped table
# --------------------------------------------------------------------------


def test_the_shipped_table_builds() -> None:
    """None of the shipped table can ship broken: it builds, with and
    without a root, and claims exactly the endings the walk collects."""
    for root in (None, Path("testdata/st")):
        registry = build_registry(root)
        assert registry.suffixes == collected_suffixes()


def test_the_registry_census_names_exactly_six_readers() -> None:
    """THE REGISTRY CENSUS PIN (records `0179`, `0180`, `0181`, `0184`, `0188` and `0190`).

    Exactly six readers are registered: the C++ reader, `cpp`, added by
    `P17-F`; the C# reader, `csharp`, added by `P17-G`; the InTouch tag-list
    reader, `intouch_tags`, added by `P17-D`; the QuickScript reader,
    `quickscript`, added by `P17-D2`; the SQL reader, `sql`, added by `P17-E`;
    and the TwinCAT reader, `st`. The one reader row still to come -- `P17-Q`
    -- adds its own line to `REGISTRATIONS` and moves this pin, watched
    failing first. A lost line fails here too.
    """
    registry = build_registry(None)
    names = sorted(
        {registry.parser_for(Path("probe" + s)).name for s in registry.suffixes}
    )
    assert len(REGISTRATIONS) == 6
    assert names == ["cpp", "csharp", "intouch_tags", "quickscript", "sql", "st"]


def test_ingest_collects_exactly_the_container_csv_script_sql_cpp_and_cs_endings() -> None:
    """THE COLLECTED-SET PIN (record `0179` Q1, records `0180`, `0181`, `0184`, `0188` and `0190`).

    Ingest collects the three TwinCAT container endings, `.csv`, the InTouch
    tag list `P17-D` added, `.vbi` and `.vi`, the QuickScript files `P17-D2`
    added, `.sql`, the SQL files `P17-E` added, the seven C++ endings `P17-F`
    added -- `.cpp`, `.cc`, `.cxx`, `.hpp`, `.hh`, `.hxx` and `.h`, plain C
    headers included (`0188` Q2) -- and `.cs`, the C# source ending `P17-G`
    added (`0190` Q3), and nothing else, though the TwinCAT reader itself
    claims five. `.st` and `.exp` stay uncollected: `P17-Q` is the row that
    collects loose `.st`, under its own record, and moves this pin. `.txt`,
    the WindowMaker printout's likely ending, stays uncollected too (`0181`
    Q3); so do `.c`, `.inl`, `.ipp` and `.tpp` (`0188` Q2, *Not decided
    here*), and so do `.csx`, `.cshtml` and `.razor` (`0190` Q3: `.csx` is
    owed to a later row with its own probe and fixture). `SOURCE_SUFFIXES` is
    the container endings and keeps its value whatever this pin says, because
    SITL staging reads it as the PLC deploy set.
    """
    collected = collected_suffixes()
    containers = frozenset(s.casefold() for s in SOURCE_SUFFIXES)
    assert collected == containers | {
        ".csv",
        ".vbi",
        ".vi",
        ".sql",
        ".cpp",
        ".cc",
        ".cxx",
        ".hpp",
        ".hh",
        ".hxx",
        ".h",
        ".cs",
    }
    assert ".st" not in collected
    assert ".exp" not in collected
    assert ".txt" not in collected
    for uncollected in (".c", ".inl", ".ipp", ".tpp"):
        assert uncollected not in collected
    for uncollected in (".csx", ".cshtml", ".razor"):
        assert uncollected not in collected
    assert set(StructuredTextParser().suffixes) > containers


def test_every_factory_receives_the_walked_root() -> None:
    root = Path("projects/demo")
    seen: list[Path | None] = []

    def recording(given: Path | None) -> Parser:
        seen.append(given)
        return FakeReader("fake-b", (".bbb",))

    build_registry(root, (fake(), ParserRegistration(recording, (".bbb",))))
    build_registry(None, (ParserRegistration(recording, (".bbb",)),))
    assert seen == [root, None]


def test_the_shipped_reader_is_built_with_the_walked_root() -> None:
    """`DEF-57`, `0076` decision 5: the root reaches the TwinCAT reader."""
    root = Path("testdata/st")
    parser = build_registry(root).parser_for(Path("a.TcPOU"))
    assert isinstance(parser, StructuredTextParser)
    assert parser._project_root == root


def test_collected_suffixes_builds_no_reader() -> None:
    def refusing(_root: Path | None) -> Parser:
        raise AssertionError("collected_suffixes must not build a reader")

    table = (ParserRegistration(refusing, (".aaa",)), fake("fake-b", (".bbb",)))
    assert collected_suffixes(table) == frozenset({".aaa", ".bbb"})


# --------------------------------------------------------------------------
# Lookup
# --------------------------------------------------------------------------


def test_parser_for_folds_case() -> None:
    registry = build_registry(None, (fake("fake-a", (".aaa", ".bbb")),))
    lower = registry.parser_for(Path("dir/x.aaa"))
    assert registry.parser_for(Path("dir/X.AAA")) is lower
    assert registry.parser_for(Path("dir/y.BbB")) is lower


def test_parser_for_refuses_an_unclaimed_ending() -> None:
    """Raises rather than returning `None`: a collected file with no reader
    is a registry fault. The shipped table does not claim loose `.st`."""
    with pytest.raises(ParserRegistryError, match="'.st'"):
        build_registry(None).parser_for(Path("testdata/st/Sample.st"))
    with pytest.raises(ParserRegistryError, match="'.zzz'"):
        build_registry(None, (fake(),)).parser_for(Path("a.zzz"))


# --------------------------------------------------------------------------
# Refusals -- every one a ParserRegistryError naming the registration
# --------------------------------------------------------------------------


@pytest.mark.parametrize("ending", [".AAA", "aaa", ".a-a", ".", ".a a", ""])
def test_a_malformed_ending_is_refused(ending: str) -> None:
    with pytest.raises(ParserRegistryError, match="malformed") as caught:
        build_registry(None, (fake("fake-a", (".aaa", ending), (ending,)),))
    assert "registration 0" in str(caught.value)


def test_a_registration_naming_no_ending_is_refused() -> None:
    with pytest.raises(ParserRegistryError, match="names no ending"):
        build_registry(None, (fake(collected=()),))


def test_an_ending_the_reader_does_not_claim_is_refused() -> None:
    with pytest.raises(ParserRegistryError, match="not among the reader's own"):
        build_registry(None, (fake("fake-a", (".aaa",), (".bbb",)),))


def test_an_ending_the_readers_can_parse_refuses_is_refused() -> None:
    with pytest.raises(ParserRegistryError, match="can_parse refuses"):
        build_registry(None, (fake(accepts=False),))


def test_an_ending_claimed_by_two_registrations_is_refused() -> None:
    table = (fake("fake-a", (".aaa",)), fake("fake-b", (".aaa", ".bbb")))
    with pytest.raises(ParserRegistryError, match="already claimed") as caught:
        build_registry(None, table)
    assert "registration 1" in str(caught.value)
    assert "registration 0" in str(caught.value)


def test_two_readers_sharing_a_name_are_refused() -> None:
    table = (fake("fake-a", (".aaa",)), fake("fake-a", (".bbb",)))
    with pytest.raises(ParserRegistryError, match="already used"):
        build_registry(None, table)


_PLACEHOLDERS: list[Callable[[], Parser]] = [
    _Placeholder,
]


@pytest.mark.parametrize(
    "placeholder", _PLACEHOLDERS, ids=lambda p: getattr(p, "__name__", "?")
)
def test_a_placeholder_reader_is_refused(
    placeholder: Callable[[], Parser],
) -> None:
    """A placeholder whose identity raises `NotImplementedError` -- as every
    Wave 6 stub's did -- cannot be switched on quietly: the refusal names the
    registration and chains the original exception."""
    registration = ParserRegistration(lambda _root: placeholder(), (".aaa",))
    with pytest.raises(ParserRegistryError, match="placeholder") as caught:
        build_registry(None, (registration,))
    assert isinstance(caught.value.__cause__, NotImplementedError)
    assert "registration 0" in str(caught.value)


def test_a_refusal_is_a_value_error() -> None:
    assert issubclass(ParserRegistryError, ValueError)
