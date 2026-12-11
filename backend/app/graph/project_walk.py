"""Walk a project directory into the graph store, through the parser registry.

Decision `0027`. This module is the driver `0016` Q1 always implied and
nothing ever wrote: the per-file pieces (a reader's `parse`, `build_file`,
`GraphStore.index_file`, `resolve_references`) all existed, but nothing
sequenced them across a project.

Since `P17-C` (record `0179`) this module names no reader. The list lives in
`backend/app/parsers/registry.py`: the walk collects the endings its
registrations name -- today exactly the three TwinCAT containers -- and each
collected file is handed to the reader registered for its ending.

The two-phase order is not a choice made here. It is `0016` Q1's, and
`backend/tests/graph/test_builder.py:162-180` already encoded it with the
note "this is the seam P1-F's ingest caller will wire": capture aliases
before phase 1 deletes them (`0016` Q5), `index_file` per file, then
`resolve_references` once over the whole set, because phase-2 edges have FK
targets only once every file is indexed.

Paths are handed to the reader **relative to the process working
directory**, never resolved to absolute. The TwinCAT reader's `parse` uses
one `Path` both to read the bytes and to record `source_file`
(`StructuredTextParser.parse`), and that string is folded into every node
id, so an absolute path makes every id machine-dependent (DEF-18, decision
`0013`) and is refused outright by `GraphStore.index_file`
(`store.py`'s `_check_repository_relative`). That coupling is why decision
`0027` decision 7 confines the configured projects root to the working
directory for this slice.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Awaitable, Callable, Sequence
from pathlib import Path

from pydantic import BaseModel, ConfigDict
from starlette.concurrency import run_in_threadpool

from backend.app.graph.builder import (
    BuildResult,
    build_file,
    resolve_references,
)
from backend.app.graph.network_exchange import FileScan, build_network_edges
from backend.app.graph.store import GraphStore
from backend.app.parsers.base import (
    DegradationStage,
    Parser,
    ParserResult,
    ParserWarning,
)
from backend.app.parsers.registry import (
    REGISTRATIONS,
    ParserRegistration,
    build_registry,
    collected_suffixes,
)

_LOG = logging.getLogger(__name__)

#: Names the one directory ingestable projects live under (decision `0027`
#: decision 5). Absent or empty, ingest is refused rather than defaulted:
#: a default here would silently pick a root the operator never chose.
PROJECTS_DIR_ENV = "AUTOMATIONAI_PROJECTS_DIR"

#: The TwinCAT container endings. Decided in flight under master plan §6.4
#: and pinned by a count assertion against the committed corpus (32 + 8 + 5 =
#: 45 files). Until `P17-C` this was also what the walker collected; since
#: record `0179` the walker collects what `backend/app/parsers/registry.py`
#: claims -- today exactly these three -- and never reads this. It keeps its
#: name, place and value because its consumers mean CONTAINERS:
#: `sitl/staging.py` filters the PLC deploy set by it and
#: `backend/tools/measure_project.py` counts by it. A reader row that collects
#: a new ending changes the registry, never this.
SOURCE_SUFFIXES = (".TcPOU", ".TcDUT", ".TcGVL")

#: Emitted when an entry under the project root cannot be traversed or
#: stat-ed, so it was skipped rather than aborting the ingest (`DEF-59`). A
#: Windows path beyond 260 characters is the observed trigger, but the net is
#: `OSError`: `PermissionError` and `NotADirectoryError` land here too and the
#: same argument applies to them. Declared in this module rather than in
#: `parsers/base.py` because the walker is the only producer of the
#: condition -- the reason `builder.py` gives for declaring
#: `WARN_ALIAS_TARGET_MISSING` beside its own producer.
WARN_WALK_PATH_UNREADABLE = "WARN_WALK_PATH_UNREADABLE"

#: Emitted when a registered reader's `parse` raises something other than
#: `OSError` on one file, so that file was skipped and the rest of the project
#: still ingested (record `0179` Q3). Every reader still owes `base.py`'s
#: contract -- a reader that raises is a defect in that reader (`0010` D7) --
#: and this is the loader refusing to let one such defect take a whole project
#: down. Declared here, beside `WARN_WALK_PATH_UNREADABLE`, for the same reason:
#: `ingest_project` is its only producer. Reaped per ingest by both
#: persistence paths, like the walk's own skips.
WARN_PARSER_RAISED = "WARN_PARSER_RAISED"

#: `JobContext.report_progress`'s shape, taken structurally so this module
#: does not import the executor.
ProgressCallback = Callable[[float, str], Awaitable[None]]


class ProjectPathRejectedError(Exception):
    """A caller-supplied project path was refused before any file was read.

    Every rejection this class carries is a *guard* outcome, not an I/O
    failure: the path was refused because of what it was, not because
    reading it failed. Raised before the walker opens anything.
    """


class IngestSummary(BaseModel):
    """What one project walk did. Not a wire type and not persisted."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    project: str
    project_dir: str
    files_collected: int
    files_indexed: int
    warnings: int


def resolve_projects_root() -> Path:
    """The configured projects root, resolved and checked.

    `AUTOMATIONAI_PROJECTS_DIR` points at `<workspace>\\projects` (`0058`
    decision 1), so each child here is a **workspace project** -- the product's
    own copy of what the engineer imported, sense 2 of three. See `CONTEXT.md`,
    "project -- three different things wear this name".

    Raises:
        ProjectPathRejectedError: if `AUTOMATIONAI_PROJECTS_DIR` is unset or
            empty, does not name a directory, or resolves outside the
            process working directory (decision `0027` decision 7).
    """
    setting = os.environ.get(PROJECTS_DIR_ENV, "").strip()
    if not setting:
        raise ProjectPathRejectedError(
            f"{PROJECTS_DIR_ENV} is not set; ingest is refused until a "
            "projects root is configured"
        )

    cwd = Path.cwd().resolve()
    root = Path(setting)
    resolved = (root if root.is_absolute() else cwd / root).resolve()

    if not resolved.is_relative_to(cwd):
        raise ProjectPathRejectedError(
            f"{PROJECTS_DIR_ENV} must name a directory inside the backend's "
            "working directory for this release (decision 0027 decision 7)"
        )
    if not resolved.is_dir():
        raise ProjectPathRejectedError(
            f"{PROJECTS_DIR_ENV} does not name a directory"
        )
    return resolved


def resolve_project_dir(project_path: str) -> Path:
    """Resolve a caller-supplied project path against the configured root.

    Returns the directory **relative to the process working directory**, the
    form the parser and store require.

    Refuses, before any file is read: an empty path, a backslash in any
    position, a POSIX-absolute or drive-lettered path, anything that escapes
    the configured root (including via `..` or a symlink, since both sides
    are `resolve()`d before comparison), and a path that is not a directory.

    Raises:
        ProjectPathRejectedError: on any of the above.
    """
    root = resolve_projects_root()

    candidate = project_path.strip()
    if not candidate:
        raise ProjectPathRejectedError("project_path must not be empty")
    if "\\" in candidate:
        raise ProjectPathRejectedError(
            "project_path must use '/' separators and be relative to the "
            f"configured {PROJECTS_DIR_ENV}"
        )
    if candidate.startswith("/") or (
        len(candidate) >= 2 and candidate[1] == ":" and candidate[0].isalpha()
    ):
        raise ProjectPathRejectedError(
            "project_path must be relative to the configured "
            f"{PROJECTS_DIR_ENV}, not absolute"
        )

    target = (root / candidate).resolve()
    if not target.is_relative_to(root):
        raise ProjectPathRejectedError(
            f"project_path escapes the configured {PROJECTS_DIR_ENV}"
        )
    if not target.is_dir():
        raise ProjectPathRejectedError("project_path does not name a directory")

    return target.relative_to(Path.cwd().resolve())


def _unreadable_warning(path: Path | str, exc: OSError) -> ParserWarning:
    """One skipped path, as the durable warning the ingest persists.

    `stage` is a required field whose enum is closed by its own docstring --
    three rungs, "no fourth rung and no unknown" -- and a path that could not
    be *walked* reached none of them, so no value is literally true.
    `CHUNK_INDEX` is recorded as the ladder's **floor**, not as a claim that
    chunk-level indexing happened; the semantics live in `code`, which is the
    column `idx_ingest_warnings_file_code` indexes and the one a consumer
    filters on. `builder.py` stamps `STRUCTURED` on its two non-degradation
    warnings, but those name files that genuinely reached the structured
    rung, and borrowing it here would claim full fidelity for a file that
    yielded none. Recorded under `P13-P` exit criterion E3.
    """
    return ParserWarning(
        code=WARN_WALK_PATH_UNREADABLE,
        message=(
            "path could not be traversed and was skipped: "
            f"{type(exc).__name__}: {exc.strerror or exc}"
        ),
        # Repository-relative, forward slashes: `append_warnings` refuses a
        # backslash outright (`store.py:_check_repository_relative`), and
        # `os.walk` yields native separators on Windows.
        file=Path(path).as_posix(),
        span=None,
        stage=DegradationStage.CHUNK_INDEX,
    )


def _raised_warning(path: Path, parser: Parser, exc: Exception) -> ParserWarning:
    """One file a registered reader raised on, as the durable warning.

    `stage` is `CHUNK_INDEX` for `_unreadable_warning`'s reason: the ladder's
    floor, not a claim that chunk-level indexing happened. The message names
    the reader and the exception on ONE line -- the exception's text is
    whitespace-collapsed. The traceback never reaches the store: the caller
    logs it to the backend log.
    """
    detail = " ".join(str(exc).split())
    return ParserWarning(
        code=WARN_PARSER_RAISED,
        message=(
            f"reader {parser.name} {parser.version} raised and the file was "
            f"skipped: {type(exc).__name__}: {detail}"
        ),
        file=path.as_posix(),
        span=None,
        stage=DegradationStage.CHUNK_INDEX,
    )


def walk_source_files(
    project_dir: Path,
    *,
    registrations: tuple[ParserRegistration, ...] = REGISTRATIONS,
) -> tuple[list[Path], list[ParserWarning]]:
    """Files under `project_dir` whose ending a registration collects, plus a
    warning per unreadable path.

    Sorted so an ingest is reproducible and so a count assertion is stable.

    What is collected is `collected_suffixes(registrations)`, compared
    case-folded -- with the shipped table, exactly the three TwinCAT
    containers (record `0179`). `registrations` is keyword-only so
    `collect_source_files` keeps its one-argument signature (`P13-P` E4).

    Restores blueprint section 6's ladder, quoted in `ParserWarning`'s own
    docstring -- "ingest never aborts on a bad file and never discards
    codebase context" -- which `DEF-59` violated.

    **Why `os.walk` and not `Path.rglob`.** `rglob` returns a generator, and
    a generator that raises is *closed*: `next()` cannot resume it. So
    wrapping each entry in `try/except OSError`, which is the obvious
    reading of the fix, does not cost one path -- it silently TRUNCATES the
    walk at the fault and returns a short list that looks like success.
    Measured at this block against a four-container tree with one poisoned
    directory: the per-entry wrap returned 2 of the 3 readable containers
    and reported 1 skip, losing a container in a healthy sibling directory
    it never reached. `os.walk`'s `onerror` hook is handed the failing
    directory and the walk *continues*, which is what the ladder describes.
    """
    collected = collected_suffixes(registrations)
    files: list[Path] = []
    warnings: list[ParserWarning] = []

    def record(path: Path | str, exc: OSError) -> None:
        warning = _unreadable_warning(path, exc)
        warnings.append(warning)
        _LOG.warning("%s %s", warning.code, warning.message)

    def on_error(exc: OSError) -> None:
        # `os.walk` reports the directory it could not scan; the walk goes on.
        record(exc.filename or project_dir, exc)

    for dirpath, _dirnames, filenames in os.walk(project_dir, onerror=on_error):
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix.casefold() not in collected:
                continue
            try:
                if not path.is_file():
                    continue
            except OSError as exc:
                # The directory scanned, but this entry cannot be stat-ed.
                record(path, exc)
                continue
            files.append(path)

    return sorted(files), warnings


def collect_source_files(project_dir: Path) -> list[Path]:
    """Every file under `project_dir` the shipped registry collects -- today
    the three TwinCAT containers -- sorted, relative.

    Sorted so an ingest is reproducible and so a count assertion is stable.

    The signature is deliberately unchanged (`P13-P` exit criterion E4): the
    three callers with nowhere to put a warning -- two tests and
    `backend/tools/measure_project.py` -- keep working untouched. Skips are
    logged by `walk_source_files`; the ingest path calls that function
    directly and persists them.
    """
    files, _ = walk_source_files(project_dir)
    return files


def _persist_walk_only(
    store: GraphStore, project_dir: str, warnings: list[ParserWarning]
) -> int:
    """Reap, then persist, walk warnings when the walk yielded no file.

    Without the persist, a project whose own root cannot be scanned reports
    "no source files" and *no warning* -- the silent swallow the ladder
    forbids, and the same defect as `DEF-59` wearing a quieter face. No
    `index_file` runs here, so phase 1's per-file delete can never erase
    these rows -- which is why `reap_walk_warnings` runs first: it is the
    only thing that stops a re-ingest of the same troubled tree appending
    the same rows forever (`P15R-A`, finding P15A-08). `WARN_PARSER_RAISED`
    is reaped here too (record `0179`), so a tree whose raising file was
    removed sheds that row.
    """
    store.open()
    try:
        store.reap_walk_warnings(project_dir, WARN_WALK_PATH_UNREADABLE)
        store.reap_walk_warnings(project_dir, WARN_PARSER_RAISED)
        return store.append_warnings(warnings)
    finally:
        store.close()


def _decode_source_text(path: Path) -> str:
    """`utf-8-sig` -> `cp1252` -> lossy `utf-8`: the parser's own ladder.

    Six duplicated lines, paid deliberately (`0099` decision 6).
    `ParserResult` carries the file's nodes but not its text, and `LineMap`
    does not carry it either, so the `network_exchange` scanners -- which
    read source text rather than `attrs`, because masking destroys the
    literals they exist to find -- need the bytes read back.

    Mirroring rather than importing: `st_parser._decode_text` is private,
    takes a `LadderTracker` this module has no business constructing, and
    lives under `backend/app/parsers/**`, which this seam does not write
    into. `read_text(encoding="utf-8-sig", errors="replace")` was the
    tempting shortcut and is silently different from the parser on any
    `cp1252` file -- a wrong answer wearing a working feature's clothes.
    `test_criterion_7.py::test_decode_helper_matches_the_parser_ladder`
    feeds both the same `cp1252` byte and asserts one identical string,
    which is what turns a future divergence into a test failure.

    Parity is over the returned **string** only. The parser's lossy rung
    also notes `WARN_ENCODING_REPLACED` and abandons the structural parse;
    this helper cannot and need not, because the parser has already run
    over the same bytes and already warned.
    """
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            return raw.decode("cp1252")
        except UnicodeDecodeError:
            return raw.decode("utf-8", errors="replace")


def _network_scans(
    results: Sequence[ParserResult], build_results: Sequence[BuildResult]
) -> tuple[list[FileScan], list[ParserWarning]]:
    """One `FileScan` per parsed file, for the `network_exchange` pass, and
    one warning per file whose text could not be read back.

    `project` is the parser-derived `GraphNode.project` taken off the file's
    own nodes (`_derive_project`, sense 3) -- **never** `_persist`'s
    `project` argument, which is the source *directory*'s name and a
    different thing entirely (`ingest_project`'s "SENSE 1 of three"). The
    bookkeeping string would put every file in one project, and all three
    extractors skip a pair inside one project, so every cross-project edge
    would vanish without an error: DEF-23's silent-failure shape exactly.

    A file whose build yielded no node is skipped -- there is no project to
    take from it and no endpoint it could offer.

    `strict=True` because `_persist` builds `build_results` by comprehension
    over `results`: the lists are index-aligned by construction, and a
    future edit that breaks that alignment should raise here rather than
    quietly pair a file's text with another file's nodes.

    The read back is the third seam of blueprint section 6's ladder, one
    past `P15A-02`'s parse-time catch (record `0170` decision 3, finding
    `P16M9-02`): a file that stops being readable between its parse and
    this read -- a window the length of the whole parse phase for the
    first file walked -- used to raise out of `ingest_project` after every
    file was indexed and before any phase-2 or walk warning was appended.
    It now degrades to the same `WARN_WALK_PATH_UNREADABLE` row the walk
    and the parse record: the file keeps its index (its parse succeeded),
    only its own `network_exchange` edges go underived, and the ingest
    completes. The catch sits here and not inside `_decode_source_text`,
    which is the parser's ladder mirrored and has one job.
    """
    scans: list[FileScan] = []
    skipped: list[ParserWarning] = []
    for result, build in zip(results, build_results, strict=True):
        if not build.nodes:
            continue
        try:
            text = _decode_source_text(Path(result.source_file))
        except OSError as exc:
            warning = _unreadable_warning(result.source_file, exc)
            skipped.append(warning)
            _LOG.warning("%s %s", warning.code, warning.message)
            continue
        scans.append(
            FileScan(
                project=build.nodes[0].project,
                file=result.source_file,
                text=text,
                nodes=tuple(build.nodes),
            )
        )
    return scans, skipped


def _persist(
    store: GraphStore,
    results: list[ParserResult],
    project: str,
    project_dir: str,
    walk_warnings: list[ParserWarning],
) -> int:
    """Phases 1 and 2, on one thread, with the writer open only here.

    The writer connection is `check_same_thread=True`, so it must be opened
    and used on the same thread; that is why open/index/resolve/close are
    one unit of work rather than spread across awaits. Closing in `finally`
    is what keeps `rebuild()` unblocked between jobs (decision `0027`
    decision 4).
    """
    store.open()
    try:
        # Ingest start: reap the previous ingest's walk-scoped warnings.
        # They name paths `index_file` never runs for, so phase 1's
        # per-file delete cannot regenerate them and only this can
        # (`0024` Q3; `P15R-A`, finding P15A-08). A file a reader raised on
        # is the same shape -- `index_file` never ran for it -- so its family
        # is reaped by a second call to the same method (record `0179`).
        store.reap_walk_warnings(project_dir, WARN_WALK_PATH_UNREADABLE)
        store.reap_walk_warnings(project_dir, WARN_PARSER_RAISED)
        # Before phase 1: `index_file` cascades a file's aliases away, and
        # phase 2 restores them by direct hand-off (`0016` Q5, `0024` Q1).
        captured = {
            result.source_file: store.aliases_for_file(result.source_file)
            for result in results
        }
        build_results = [build_file(result, project) for result in results]
        for result in results:
            store.index_file(result, project)
        warnings = resolve_references(
            store,
            build_results,
            [result.source_file for result in results],
            captured,
        )
        # Phase 2's other pass: blueprint section 6's multi-PLC clause
        # (`0099` decision 2). `P13-I` built the scanner and could not wire
        # it -- `builder.py` was in its forbidden list -- so until this line
        # `build_network_edges` had exactly one caller in the repository and
        # it was a test, and a real ingest of a perfect fixture wrote zero
        # `network_exchange` edges. Here rather than in `builder.py` because
        # this is where a file's TEXT can still be read back beside the
        # nodes the parser derived from it, inside the one unit of work with
        # the writer open. Strictly after `resolve_references` returns, and
        # through the EXISTING `upsert_edges`: `0016` Q1 froze that surface
        # and no store method is added.
        #
        # Bounded by measurement, not hope: `0094` decision 7's table --
        # zero ADSREAD, ADSWRITE, ADSRDWRT and NETVAR across both corpora --
        # means this adds zero edges to everything shipped today, and
        # `test_criterion_7.py` measures that rather than arguing it.
        #
        # Recorded limitation, not a defect to route around: phase 2's scope
        # is the ingest set and `ingest_project` walks ONE root, so a
        # cross-project edge is derived only when both projects are inside
        # the same walk. Re-ingesting one project alone will not re-derive
        # its edges into the other.
        scans, unread = _network_scans(results, build_results)
        store.upsert_edges(build_network_edges(scans))
        from backend.app.graph.cross_domain import link_cross_domain_edges

        link_cross_domain_edges(store)
        # A file the scan could not read back rides the same list as the
        # walk skips below (`0170` decision 3): one row per file, the same
        # code, reaped by the same reaper on the next ingest.
        warnings.extend(unread)
        # Walk-level skips -- and, since record `0179`, files a reader raised
        # on -- ride phase 2's list so there remains exactly ONE
        # `append_warnings` call per ingest (`0024` Q3). They name paths
        # `index_file` never ran for, so phase 1's per-file delete cannot
        # reap them on a later ingest -- `reap_walk_warnings` at the top of
        # this function is what does, closing the duplicate-accumulation
        # wart `P13-P` recorded (`P15R-A`, finding P15A-08).
        warnings.extend(walk_warnings)
        # The sink `resolve_references` documents and P1-F never wired
        # (`0024` Q3, DEF-51). Exactly once per ingest, and here rather than
        # anywhere earlier because `append_warnings` is not idempotent:
        # phase 1's per-file delete erases anything appended before it.
        store.append_warnings(warnings)
        return len(warnings)
    finally:
        store.close()


async def ingest_project(
    store: GraphStore,
    project_dir: Path,
    on_progress: ProgressCallback | None = None,
    *,
    registrations: tuple[ParserRegistration, ...] = REGISTRATIONS,
) -> IngestSummary:
    """Walk `project_dir` into `store` and report progress as it goes.

    `project_dir` must already have passed `resolve_project_dir`; this
    function does no guarding of its own, so it is never the boundary a
    caller-supplied path crosses.

    `registrations` is the reader table for this ingest -- the shipped
    `REGISTRATIONS` unless a test passes its own. The walk collects its
    endings and the dispatch builds its readers from the same tuple
    (record `0179`).

    Raises:
        ParserRegistryError: if the table is refused, before anything is
            walked. A registry fault fails the job loudly; it is never
            turned into a warning.
    """
    # SENSE 1 of three: the **source directory**'s own name. It reaches the
    # caller as `IngestSummary.project` and keys the `files` row, and it is
    # NOT what any query filters on -- `GraphQuery.projects`,
    # `GenerateRequest.project` and `apply.py`'s container enumeration all
    # match `GraphNode.project`, which the parser derives separately
    # (`_derive_project`, sense 3). On the bundled corpus that is `PlantLine`
    # here against `PlantLine_PLC` on every node, so a caller who passes this
    # value back gets 0 nodes and no error. See `CONTEXT.md`, "project --
    # three different things wear this name"; the fields were deliberately
    # left unrenamed by `0067`.
    project = project_dir.name
    # The walked directory is handed to every reader's factory as the TwinCAT
    # reader's fallback for sense 3 (`DEF-57`, `0076` decision 5).
    # `build_registry`, called here once per ingest, is the ONLY place in
    # application code that constructs a parser, and therefore the only place
    # that knows a root at all. Without it the TwinCAT reader falls back to
    # each file's immediate parent folder, and a workspace copy with no
    # project file -- which is every copy the launcher produced before
    # `P9-H2` -- stamps one PLC project name per container-holding
    # subdirectory. Built before the walk, so a refused table fails the job
    # before anything is read.
    registry = build_registry(project_dir, registrations)
    files, walk_warnings = walk_source_files(project_dir, registrations=registrations)

    async def report(fraction: float, text: str) -> None:
        if on_progress is not None:
            await on_progress(fraction, text)

    if not files:
        # Nothing to index, but an unreadable root still has to be
        # reported -- and a previous ingest's stale skips reaped either
        # way, so the call is unconditional: a tree that was troubled last
        # ingest and is empty now drops its stale rows too.
        skipped = await run_in_threadpool(
            _persist_walk_only, store, project_dir.as_posix(), walk_warnings
        )
        await report(1.0, f"no source files under {project_dir.as_posix()}")
        return IngestSummary(
            project=project,
            project_dir=project_dir.as_posix(),
            files_collected=0,
            files_indexed=0,
            warnings=skipped,
        )

    # Parsing is the long half; indexing is one transaction per file behind
    # a single writer. Reserve the last tenth of the bar for persistence so
    # progress never sits at 1.0 while work is still running.
    results: list[ParserResult] = []
    for index, path in enumerate(files, start=1):
        # Outside the handlers below: a collected file no reader claims is a
        # registry fault, and it fails the job rather than becoming a warning.
        parser = registry.parser_for(path)
        try:
            results.append(await run_in_threadpool(parser.parse, path))
        except OSError as exc:
            # The file was walkable but stopped being readable between
            # walk and parse -- a sync client, AV scanner or the TwinCAT
            # IDE holding a handle, or a deletion in that window. Blueprint
            # section 6's ladder one seam over from `DEF-59`: degrade to a
            # per-file warning and continue, never abort the job (`P15R-A`,
            # finding P15A-02). The catch lands here and NOT inside
            # `st_parser.parse`, whose only-`OSError`-propagates contract
            # is pinned by `base.py` and stays.
            walk_warnings.append(_unreadable_warning(path, exc))
            await report(0.9 * index / len(files), f"skipped {path.name}")
            continue
        except Exception as exc:
            # Record `0179` Q3: a reader that raises anything else costs this
            # file, not the project. `0010` D7 keeps the duty the reader's --
            # a reader that raises is a defect in that reader -- and this is
            # the loader refusing to let one such defect fail every other
            # file with it. `Exception` and not `BaseException`, so
            # cancellation still cancels the job. As with the `OSError` arm,
            # the skipped file keeps whatever a previous ingest indexed for
            # it, and that ingest's per-file warnings.
            warning = _raised_warning(path, parser, exc)
            walk_warnings.append(warning)
            _LOG.warning("%s %s", warning.code, warning.message, exc_info=True)
            await report(0.9 * index / len(files), f"skipped {path.name}")
            continue
        await report(0.9 * index / len(files), f"parsed {path.name}")

    await report(0.9, f"indexing {len(results)} files")
    warning_count = await run_in_threadpool(
        _persist, store, results, project, project_dir.as_posix(), walk_warnings
    )
    await report(1.0, f"indexed {len(results)} files")

    return IngestSummary(
        project=project,
        project_dir=project_dir.as_posix(),
        files_collected=len(files),
        files_indexed=len(results),
        warnings=warning_count,
    )
