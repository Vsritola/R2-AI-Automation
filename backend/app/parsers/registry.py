"""The parser registry: which reader ingest hands each file to (record `0179`).

`base.py`'s `Parser` docstring deferred *"a registry that dispatches across
parsers"* to once more than one parser existed. Record `0175` decision 1 made
it the release's first structural row, in lane L1 (`P17-C`), so that each
language reader row after it (`P17-D` to `P17-G`) switches its reader on with
**one line in `REGISTRATIONS`** and never writes `backend/app/graph/**`.
That is why the list lives here and not beside the walker: a list under
`graph/` would make every reader row a lane L1 writer. (`P17-Q`, loose `.st`,
also moves a line here, and is lane L1 for its own reason: resolving a block
present twice lives in `graph/builder.py`.)

**One table feeds both halves of an ingest.** `project_walk.walk_source_files`
collects `collected_suffixes(registrations)` and `project_walk.ingest_project`
dispatches through `build_registry(project_dir, registrations)`, built from
the same tuple, so a collected file with no reader is unreachable. The
registry is still strict about it: `ParserRegistry.parser_for` raises on an
ending nobody claims rather than returning `None`.

**A registration names the endings ingest COLLECTS, which may be fewer than
the reader claims.** `StructuredTextParser.suffixes` is five endings, and
before this row ingest collected only its three TwinCAT containers. Record
`0179` Q1 keeps it that way: loose `.st` is `P17-Q`'s to collect, under its
own record, because every reference to a block present in both a container
and a loose copy is ambiguous and emits no edge, and a loose file has no line
map to write a change back into.

**Validation is loud and happens at build.** Every refusal is a
`ParserRegistryError` naming the registration. A placeholder reader -- one
whose `name`, `version` or `suffixes` raises, as the Wave 6 stubs did until
`P17-G` -- is refused where its identity is read, with the original exception
chained. The identity is read directly and never through
`isinstance(..., Parser)`: on the project's Python 3.11 that check runs each
property, so a placeholder's `NotImplementedError` escapes the check itself
instead of becoming a refusal.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from backend.app.parsers.base import Parser
from backend.app.parsers.csharp_parser import CSharpParser
from backend.app.parsers.cpp_parser import CppParser
from backend.app.parsers.intouch_tags_parser import InTouchTagListParser
from backend.app.parsers.quickscript_parser import QuickScriptParser
from backend.app.parsers.sql_parser import SqlParser
from backend.app.parsers.st_parser import StructuredTextParser

#: Builds one reader for one ingest. Called once per ingest with the walked
#: project directory, the fallback the TwinCAT reader needs for a project name
#: when no project file sits above a file (`DEF-57`, `0076` decision 5). A
#: reader that needs no root registers a callable that ignores it.
ParserFactory = Callable[[Path | None], Parser]

#: A collected ending: lowercase, a leading dot, then letters and digits only.
_SUFFIX_PATTERN: Final = re.compile(r"^\.[a-z0-9]+$")


@dataclass(frozen=True)
class ParserRegistration:
    """One reader, and the endings ingest collects for it.

    `factory` is the reader class itself or a callable returning one.
    `suffixes` is non-empty; each ending matches `^\\.[a-z0-9]+$` and is
    among the reader's own `suffixes`. Checked by `build_registry`, not here:
    the reader's own `suffixes` and `can_parse` are part of the check, and
    only a built reader has them.
    """

    factory: ParserFactory
    suffixes: tuple[str, ...]


#: Every reader ingest uses. A reader row adds its own line here and moves the
#: registry census pin in `backend/tests/parsers/test_parser_registry.py`
#: (record `0179`). The TwinCAT reader is registered for its three containers
#: only, not `.st` or `.exp` (`0179` Q1); `P17-Q` is the row that moves that.
REGISTRATIONS: Final[tuple[ParserRegistration, ...]] = (
    ParserRegistration(StructuredTextParser, (".tcpou", ".tcdut", ".tcgvl")),
    ParserRegistration(InTouchTagListParser, (".csv",)),
    ParserRegistration(QuickScriptParser, (".vbi", ".vi")),
    ParserRegistration(SqlParser, (".sql",)),
    ParserRegistration(CppParser, (".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx", ".h")),
    ParserRegistration(CSharpParser, (".cs",)),
)


class ParserRegistryError(ValueError):
    """A registration table was refused, or a file had no reader claiming it."""


def collected_suffixes(
    registrations: tuple[ParserRegistration, ...] = REGISTRATIONS,
) -> frozenset[str]:
    """The endings ingest collects: the union over `registrations`.

    Computed from the table alone, without building a reader, so a walk with
    no ingest behind it -- `collect_source_files`, and through it
    `backend/tools/measure_project.py` -- builds none. `build_registry` is
    what validates the endings.
    """
    return frozenset(
        suffix for registration in registrations for suffix in registration.suffixes
    )


class ParserRegistry:
    """The readers built for ONE ingest, keyed by the ending each claims.

    Made by `build_registry`, which is what validates the table; the
    constructor takes the finished mapping and checks nothing itself.
    """

    def __init__(self, by_suffix: Mapping[str, Parser]) -> None:
        self._by_suffix = dict(by_suffix)

    @property
    def suffixes(self) -> frozenset[str]:
        """Every ending some reader in this registry claims."""
        return frozenset(self._by_suffix)

    def parser_for(self, path: Path) -> Parser:
        """The reader claiming `path`'s ending, compared case-folded.

        Raises:
            ParserRegistryError: if no reader claims the ending. Never
                `None`: a collected file with no reader is a registry fault,
                and a fault is loud.
        """
        suffix = path.suffix.casefold()
        try:
            return self._by_suffix[suffix]
        except KeyError:
            raise ParserRegistryError(
                f"no registered reader claims the ending {suffix!r} of "
                f"{path.as_posix()!r}"
            ) from None


def _describe(index: int, registration: ParserRegistration) -> str:
    factory_name = getattr(
        registration.factory, "__qualname__", repr(registration.factory)
    )
    return f"registration {index} ({factory_name})"


def build_registry(
    project_root: Path | None,
    registrations: tuple[ParserRegistration, ...] = REGISTRATIONS,
) -> ParserRegistry:
    """Build every registered reader for one ingest, refusing a bad table.

    Each factory is called once, with `project_root`.

    Raises:
        ParserRegistryError: naming the registration, when reading the
            reader's `name`, `version` or `suffixes` raises (a placeholder;
            the original exception is chained); when the registration names
            no ending; when an ending is malformed, is not among the reader's
            own `suffixes`, or is refused by the reader's `can_parse`; when
            an ending is already claimed; or when two readers share a name.
    """
    by_suffix: dict[str, Parser] = {}
    claimed_by: dict[str, str] = {}
    named_by: dict[str, str] = {}
    for index, registration in enumerate(registrations):
        label = _describe(index, registration)
        parser = registration.factory(project_root)
        try:
            name = parser.name
            version = parser.version
            own_suffixes = tuple(parser.suffixes)
        except Exception as exc:
            raise ParserRegistryError(
                f"{label}: reading the reader's name, version or suffixes "
                f"raised {type(exc).__name__}; a placeholder reader cannot "
                "be registered"
            ) from exc
        label = f"{label}, reader {name} {version}"

        if name in named_by:
            raise ParserRegistryError(
                f"{label}: the reader name {name!r} is already used by "
                f"{named_by[name]}"
            )
        named_by[name] = label

        if not registration.suffixes:
            raise ParserRegistryError(f"{label}: names no ending to collect")
        for suffix in registration.suffixes:
            if not _SUFFIX_PATTERN.fullmatch(suffix):
                raise ParserRegistryError(
                    f"{label}: the ending {suffix!r} is malformed; an ending "
                    "is lowercase, a leading dot, then letters and digits"
                )
            if suffix not in own_suffixes:
                raise ParserRegistryError(
                    f"{label}: the ending {suffix!r} is not among the "
                    f"reader's own suffixes {own_suffixes!r}"
                )
            if not parser.can_parse(Path("probe" + suffix)):
                raise ParserRegistryError(
                    f"{label}: the reader's can_parse refuses the ending "
                    f"{suffix!r}"
                )
            if suffix in claimed_by:
                raise ParserRegistryError(
                    f"{label}: the ending {suffix!r} is already claimed by "
                    f"{claimed_by[suffix]}"
                )
            claimed_by[suffix] = label
            by_suffix[suffix] = parser
    return ParserRegistry(by_suffix)


__all__ = [
    "REGISTRATIONS",
    "ParserFactory",
    "ParserRegistration",
    "ParserRegistry",
    "ParserRegistryError",
    "build_registry",
    "collected_suffixes",
]
