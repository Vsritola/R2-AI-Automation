"""The generated-text to `EditKey` bridge (blueprint §10, the apply gate).

Responsibility: turn one validated `GeneratedCode` — which names a member and
new Structured Text, and **no file** — into verified container bytes on disk.

Decision `0033`. This module is the caller side of the apply/serialization
gate: it decides *which* container an edit belongs to, hands the substitution
to `serializer_twincat.rewrap`, and proves the result round-trips. It edits
nothing inside the gate itself.

`apply_generated_code` does not write into the engineer's project: its output
lands in a workspace under the tool's own data directory (`0033` decision 2).
The user-gated write into a real project — the atomic replace, the backup and
the rollback `serializer_twincat`'s docstring assigns to "the apply layer (a
separate §15.1 row)" — is `write_into_project`, added by `P2-G` under decision
`0038`. It writes only to destinations `resolve_readable_source` already
returned (`PreparedContainer.source`), so the path guard stays the one at
`context/sources.py:91-144` and no second containment check exists here. The
user *confirmation* is the route's (`0038` decision 1); this module never sees
it.

The four things worth knowing before changing anything:

* **Resolution matches on the serializer's own key.** `EditKey` is
  `LineMapBlock.key`, i.e. `(member_path.casefold(), block_kind)`, and
  `CodeEdit` already carries those two components in those two types
  (`0031` decision 1). There is no translation layer and none should be added;
  case-insensitivity is already inside `_fold_edits`.
* **The map handed to `rewrap` is the persisted one, never a fresh unwrap.**
  `0033` decision 8. Rewrapping against a map derived from the bytes just read
  makes `StaleLineMapError` unreachable, which would leave a container edited
  since ingest silently overwritten. The persisted map's `container_hash` is
  what pins the bytes, so the serializer's own refusal fires on the real path.
* **The source is unwrapped once, for the two checks `rewrap_file` would have
  made** — degraded stage, and no blocks (`0033` decision 9). Skipping them
  because `rewrap_file` is not the entry point is the silent defect this
  module was most likely to ship.
* **Refuse the whole answer, never part of it.** `0033` decision 4. Every
  resolution failure across the answer is collected and reported at once, and
  a partial application is not a thing this module can produce.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from backend.app.context.sources import resolve_readable_source
from backend.app.graph.models import NodeKind
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.store import MAX_QUERY_LIMIT, GraphQuery, GraphStore
from backend.app.jobs import resolve_data_dir
from backend.app.llm.structured import GeneratedCode
from backend.app.parsers.base import DegradationStage
from backend.app.parsers.line_map import BlockKind, LineMap, LineMapBlock
from backend.app.parsers.serializer_twincat import (
    BlockSubstitution,
    DegradedContainerError,
    EditKey,
    NoBlocksError,
    RewrapResult,
    UnknownBlockError,
    encode_block_text,
    rewrap,
)
from backend.app.parsers.twincat_unwrap import unwrap

# Sibling of `routes/generate.py`'s `generated/`, under the same data dir.
APPLY_DIRNAME = "apply"

# Sibling of `apply/`, also under the data dir (`0038` decision 2): the
# originals of everything `write_into_project` replaces, kept per job so
# backups for different jobs never collide. The engineer's own project stays
# clean -- nothing new appears in their version control or the IDE's tree.
BACKUP_DIRNAME = "backups"

# Enough of the stored path's digest to separate two containers sharing a
# basename, short enough to keep the workspace filename readable.
_WORKSPACE_DIGEST_CHARS = 12


class ApplyError(Exception):
    """Base class for every refusal this bridge raises itself.

    Deliberately **not** derived from ``SerializerError``: that class means
    "this write must not happen" about bytes already assembled, whereas these
    mean the answer never got as far as bytes. The serializer's own refusals
    propagate unchanged rather than being re-wrapped, so a caller that wants
    every refusal catches ``(ApplyError, SerializerError)`` and keeps the two
    vocabularies distinguishable.
    """


class ContainerEnumerationError(ApplyError):
    """The project's container list came back capped (`0033` decision 10).

    A truncated enumeration is indistinguishable from a project in which a
    container simply is not indexed, which would turn a genuine ambiguity into
    a false unique match. Refused rather than silently missing a file.
    """


class UnknownProjectError(ApplyError):
    """The named project carries no indexed container at all.

    Distinct from `EditResolutionError` below, which reports edits that did
    not resolve *inside* a project that exists. This one says the scope
    itself is empty, and in practice that is nearly always `CONTEXT.md`'s
    name collision: `IngestSummary.project` is the **directory** the ingest
    walked, `GraphNode.project` is the **PLC project** the parser stamped,
    and only the second is ever filtered on. Measured on the bundled corpus
    at `P9-G`: `'PlantLine'` against `'PlantLine_PLC'`, 0 file nodes against
    45. `0075` decision 1 settles the fix as a loud refusal naming the
    values that would work, over a rename and over accepting both.
    """


class EditResolutionError(ApplyError):
    """One or more edits do not resolve to exactly one container.

    Carries every failure in the answer, not the first: fixing five faults one
    session at a time is the behaviour `0033` decision 4 exists to prevent.
    """


class RoundTripError(ApplyError):
    """The produced container failed the blueprint's round-trip proof.

    `BLUEPRINT_V2_4.md:158` requires re-running the unwrap parser on the
    result to prove the round trip is lossless. A failure is a refusal, never
    a warning, and the unverified file is removed.
    """


class ProjectWriteError(ApplyError):
    """A container in the engineer's project could not be replaced.

    The expected cause is Windows file locking (`0038` decision 3): TwinCAT
    XAE holds a project's files open while the project is loaded, and
    `os.replace` onto a held-open file raises `PermissionError` -- the normal
    state of an engineer's machine, not an edge case. The message therefore
    names the file and says it may be open in the IDE, and states honestly
    whether the rollback restored everything or left files changed.
    """


@dataclass(frozen=True)
class ResolvedEdit:
    """One `CodeEdit` after its container has been established."""

    member_path: str
    block_kind: BlockKind
    file: str
    code: str

    @property
    def key(self) -> EditKey:
        """The serializer's edit key for this edit."""
        return (self.member_path.casefold(), self.block_kind)


@dataclass(frozen=True)
class PreparedContainer:
    """One container rewrapped, written to the workspace and proven."""

    file: str
    source: Path
    original: bytes
    result: RewrapResult
    written_to: Path

    @property
    def substitutions(self) -> tuple[BlockSubstitution, ...]:
        """Byte ranges the serializer claimed authority over."""
        return self.result.substitutions


@dataclass(frozen=True)
class ApplyResult:
    """Everything one answer produced. All containers, or none of them."""

    containers: tuple[PreparedContainer, ...]

    @property
    def written(self) -> tuple[Path, ...]:
        """Every workspace file this call produced."""
        return tuple(container.written_to for container in self.containers)


def workspace_name(file: str) -> str:
    """The workspace filename for a stored repository-relative path.

    Derived, never joined (`0033` decision 2.1). ``store``'s write-time check
    guarantees a stored path is *relative* and not that it is *contained* — it
    refuses a leading ``/``, a backslash and a drive letter, but not ``..`` —
    so using one as a path component under the workspace would need a second
    containment check, which `0033` decision 6 forbids. Collapsing it to a
    single flat name makes traversal unrepresentable rather than checked.

    The digest of the full stored path separates two containers that share a
    basename, and makes the name deterministic: re-running the same request
    overwrites its own previous output instead of accumulating.
    """
    digest = hashlib.sha256(file.encode("utf-8")).hexdigest()[:_WORKSPACE_DIGEST_CHARS]
    name = PurePosixPath(file).name
    stem, dot, suffix = name.rpartition(".")
    if not dot:
        return f"{name}.{digest}"
    return f"{stem}.{digest}.{suffix}"


def check_project_is_indexed(store: GraphStore, project: str) -> None:
    """Refuse `project` unless some indexed container carries that name.

    The neighbour of `index_project_containers` below, asked one step
    earlier and far more cheaply: that function builds the whole `EditKey`
    index and is worth running only once the scope is known to exist. This
    one probes for a single node.

    The refusal **names the values that would work**, because a refusal that
    does not is only half of the operator's answer at `0075` decision 1. The
    names come from `query` with an empty `projects` filter, which already
    means "every project" -- no new `GraphStore` method is added, which
    `run-block` section 5 would require this block's brief to name, and it
    names none.

    Reporting the stamped names back through the *ingest* report is the
    answer's second limb and is **not** this function's: it belongs to
    `P9-G2` by `0075` decision 6, which owns the read-only address that can
    carry them.

    Raises:
        UnknownProjectError: no indexed container carries `project`.
    """
    probe = store.query(
        GraphQuery(projects=(project,), kinds=(NodeKind.FILE,), limit=1)
    )
    if probe.nodes:
        return

    known = store.query(
        GraphQuery(projects=(), kinds=(NodeKind.FILE,), limit=MAX_QUERY_LIMIT)
    )
    names = sorted({node.project for node in known.nodes})
    if not names:
        raise UnknownProjectError(
            f"no indexed container carries the project name {project!r}, and "
            "the index holds no project at all -- ingest a project first"
        )

    # An honest partial answer rather than a confident wrong one, the same
    # discipline `index_project_containers` applies to its own cap below.
    capped = (
        f" (that list is capped at {MAX_QUERY_LIMIT} containers, so it may "
        "be incomplete)"
        if known.truncated
        else ""
    )
    listed = ", ".join(repr(name) for name in names)
    raise UnknownProjectError(
        f"no indexed container carries the project name {project!r}; the "
        f"indexed project names are {listed}{capped}. The ingest reports the "
        "directory it walked, which is not the PLC project name the parser "
        "stamps and every query filters on"
    )


def index_project_containers(
    store: GraphStore, project: str
) -> dict[EditKey, list[str]]:
    """Map every block key in `project` to the containers holding it.

    Built from the **persisted** line maps rather than from node rows: for a
    member node `GraphNode.name` is the display name (the last dotted segment,
    or the accessor's own tail), and `qualified_name` is an input to
    `derive_node_id` that is stored in no column — so matching on a node name
    is lossy where matching on a line map is exact (`0033` decision 1).

    Files carrying no persisted map are skipped rather than refused: a file
    the parser could not structure holds no addressable block, so it can never
    be the unique owner of one.

    Raises:
        ContainerEnumerationError: the enumeration came back capped.
    """
    result = store.query(
        GraphQuery(
            projects=(project,),
            kinds=(NodeKind.FILE,),
            limit=MAX_QUERY_LIMIT,
        )
    )
    if result.truncated:
        raise ContainerEnumerationError(
            f"project {project!r} reports more than {MAX_QUERY_LIMIT} indexed "
            "containers, so the enumeration is incomplete; refusing to "
            "resolve an edit against a partial container list, because a "
            "missing container is indistinguishable from an unowned block"
        )

    index: dict[EditKey, list[str]] = {}
    seen: set[str] = set()
    for node in result.nodes:
        if node.file in seen:
            continue
        seen.add(node.file)
        line_map = store.line_map_for(node.file)
        if line_map is None:
            continue
        for block in line_map.blocks:
            holders = index.setdefault(block.key, [])
            if node.file not in holders:
                holders.append(node.file)
    return index


def resolve_edits(
    answer: GeneratedCode, *, store: GraphStore, project: str
) -> tuple[ResolvedEdit, ...]:
    """Establish the container for every edit, or refuse the whole answer.

    Exactly one container wins; zero and two-or-more are both refusals, and
    every failure in the answer is reported together (`0033` decision 4).

    Raises:
        ContainerEnumerationError: the container enumeration was capped.
        EditResolutionError: any edit did not resolve to exactly one file.
    """
    index = index_project_containers(store, project)

    resolved: list[ResolvedEdit] = []
    failures: list[str] = []
    for edit in answer.edits:
        name = f"{edit.member_path}/{edit.block_kind.value}"
        holders = index.get((edit.member_path.casefold(), edit.block_kind), [])
        if not holders:
            failures.append(
                f"{name}: no indexed container in project {project!r} holds "
                "that block"
            )
        elif len(holders) > 1:
            listed = ", ".join(sorted(holders))
            failures.append(
                f"{name}: {len(holders)} containers hold that block "
                f"({listed}), so the edit is ambiguous"
            )
        else:
            resolved.append(
                ResolvedEdit(
                    member_path=edit.member_path,
                    block_kind=edit.block_kind,
                    file=holders[0],
                    code=edit.code,
                )
            )

    if failures:
        detail = "\n  - ".join(failures)
        raise EditResolutionError(
            f"{len(failures)} of {len(answer.edits)} edits do not resolve to "
            "exactly one container; nothing has been produced, because "
            "dropping an edit is a lost user change:\n  - " + detail
        )
    return tuple(resolved)


def prepare_container(
    *, source: Path, line_map: LineMap, edits: Mapping[EditKey, str]
) -> tuple[bytes, RewrapResult]:
    """Rewrap one container from text edits, returning its original bytes too.

    `line_map` must be the **persisted** map for this container — the one
    whose `container_hash` pins the bytes as they were at ingest. Passing a
    map freshly derived from `source` would make `StaleLineMapError`
    unreachable and let a container edited since ingest be overwritten
    silently (`0033` decision 8).

    Args:
        source: the container to read. Already resolved and contained.
        line_map: the persisted map for `source`.
        edits: replacement Structured Text per block key, in either casing.

    Returns:
        The container's original bytes and the rewrap result.

    Raises:
        DegradedContainerError: `source` does not unwrap at
            `DegradationStage.STRUCTURED` (`rewrap_file`'s first check).
        NoBlocksError: `source` yields no blocks (`rewrap_file`'s second).
        UnknownBlockError: an edit names a block the persisted map lacks.
        StaleLineMapError: `source` has changed on disk since ingest.
        UnsafeReplacementError: the text would break the container.
        NonAsciiTextError: the text is not pure ASCII.
        OSError: propagated from reading `source`.
    """
    original = source.read_bytes()

    # The two checks `rewrap_file` performs and this module must not lose,
    # in its order and with its refusals (`0033` decision 9).
    unwrapped = unwrap(source)
    if unwrapped.tracker.stage is not DegradationStage.STRUCTURED:
        codes = ", ".join(warning.code for warning in unwrapped.tracker.warnings)
        raise DegradedContainerError(
            f"'{source.as_posix()}' unwrapped at stage "
            f"'{unwrapped.tracker.stage.value}', not 'structured' "
            f"({codes or 'no warnings recorded'}); refusing to rewrap a "
            "container whose extracted text is not byte-faithful"
        )
    if unwrapped.line_map is None:
        raise NoBlocksError(
            f"'{source.as_posix()}' contains no <Declaration>/"
            "<Implementation> blocks; there is nothing to substitute"
        )

    blocks: dict[EditKey, LineMapBlock] = {
        block.key: block for block in line_map.blocks
    }
    encoded: dict[EditKey, bytes] = {}
    for (member_path, block_kind), text in edits.items():
        key: EditKey = (member_path.casefold(), block_kind)
        block = blocks.get(key)
        if block is None:
            raise UnknownBlockError(
                f"no such block in the line map for "
                f"{line_map.container_file}: "
                f"{member_path}/{block_kind.value}"
            )
        encoded[key] = encode_block_text(text, block)

    return original, rewrap(original=original, line_map=line_map, edits=encoded)


def prove_round_trip(
    written: Path, substitutions: tuple[BlockSubstitution, ...]
) -> None:
    """Re-parse a produced container and prove the round trip is lossless.

    `BLUEPRINT_V2_4.md:158`, and `0033` decision 5. Both clauses are checked:
    the container still unwraps at `DegradationStage.STRUCTURED`, and every
    block the serializer substituted still resolves at its key.

    Raises:
        RoundTripError: either clause fails.
    """
    proof = unwrap(written)
    if proof.tracker.stage is not DegradationStage.STRUCTURED:
        codes = ", ".join(warning.code for warning in proof.tracker.warnings)
        raise RoundTripError(
            f"the produced container '{written.as_posix()}' re-unwrapped at "
            f"stage '{proof.tracker.stage.value}', not 'structured' "
            f"({codes or 'no warnings recorded'}); the substitution did not "
            "round-trip and the result must not be used"
        )
    if proof.line_map is None:
        raise RoundTripError(
            f"the produced container '{written.as_posix()}' re-unwrapped with "
            "no blocks at all; the substitution did not round-trip"
        )

    keys = {block.key for block in proof.line_map.blocks}
    missing = [
        f"{sub.member_path}/{sub.block_kind.value}"
        for sub in substitutions
        if (sub.member_path.casefold(), sub.block_kind) not in keys
    ]
    if missing:
        raise RoundTripError(
            f"the produced container '{written.as_posix()}' re-unwrapped "
            "without the block(s) just substituted into it: "
            f"{', '.join(sorted(missing))}"
        )


def apply_generated_code(
    answer: GeneratedCode,
    *,
    store: GraphStore,
    project: str,
    projects_root: Path | None = None,
    workspace: Path | None = None,
) -> ApplyResult:
    """Drive one validated answer through to verified bytes on disk.

    All-or-nothing across the whole answer: every edit resolves before any
    container is read, every container is rewrapped before any file is
    written, and a failed round-trip proof removes every file this call wrote
    (`0033` decisions 2.3 and 4). The engineer's project is never written.

    Args:
        answer: the validated answer from the Code Generation agent.
        store: an open graph store holding the project's index.
        project: the project whose containers are searched. This filters
            `nodes.project`, which is stamped by the parser at parse time and
            is **not** the `project` argument `index_file` was called with.
        projects_root: overrides `resolve_projects_root()`, for tests.
        workspace: overrides the default workspace under the data directory.

    Returns:
        One `PreparedContainer` per container touched, in stored-path order.

    Raises:
        ContainerEnumerationError, EditResolutionError, RoundTripError: this
            module's own refusals.
        SerializerError: any refusal raised inside the serialization gate.
        ProjectPathRejectedError: a stored path escapes the projects root.
    """
    root = resolve_projects_root() if projects_root is None else projects_root
    target = resolve_data_dir() / APPLY_DIRNAME if workspace is None else workspace

    resolved = resolve_edits(answer, store=store, project=project)

    grouped: dict[str, list[ResolvedEdit]] = {}
    for edit in resolved:
        grouped.setdefault(edit.file, []).append(edit)

    # Every container is prepared before any file is written, so a refusal
    # anywhere leaves the workspace exactly as it was found.
    prepared: list[tuple[str, Path, bytes, RewrapResult]] = []
    for file in sorted(grouped):
        line_map = store.line_map_for(file)
        if line_map is None:
            raise EditResolutionError(
                f"the persisted line map for {file!r} disappeared between "
                "resolution and rewrap; refusing to substitute against a map "
                "that is no longer the one the edit resolved through"
            )
        source = resolve_readable_source(file, root)
        original, result = prepare_container(
            source=source,
            line_map=line_map,
            edits={edit.key: edit.code for edit in grouped[file]},
        )
        prepared.append((file, source, original, result))

    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    try:
        for file, _source, _original, result in prepared:
            destination = target / workspace_name(file)
            destination.write_bytes(result.content)
            written.append(destination)
        for destination, (_file, _source, _original, result) in zip(
            written, prepared, strict=True
        ):
            prove_round_trip(destination, result.substitutions)
    except BaseException:
        # The workspace must never hold a container this module did not
        # verify (`0033` decision 2.3).
        for destination in written:
            destination.unlink(missing_ok=True)
        raise

    return ApplyResult(
        containers=tuple(
            PreparedContainer(
                file=file,
                source=source,
                original=original,
                result=result,
                written_to=destination,
            )
            for destination, (file, source, original, result) in zip(
                written, prepared, strict=True
            )
        )
    )


def _replace_file(destination: Path, content: bytes) -> None:
    """Atomically replace `destination`'s bytes.

    The temporary file is created in the destination's **own** directory,
    because `os.replace` is atomic on both POSIX and Windows only within a
    volume -- a cross-volume move degrades to copy-plus-delete. It is removed
    on any failure, so the engineer's project never gains litter.
    """
    handle, tmp_name = tempfile.mkstemp(
        prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent)
    )
    tmp = Path(tmp_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(content)
        os.replace(tmp, destination)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def write_into_project(result: ApplyResult, *, backup_dir: Path) -> tuple[Path, ...]:
    """Write every prepared container into the engineer's project (`0038`).

    The product's first write into a user's codebase. Every destination is
    `PreparedContainer.source` -- the path `resolve_readable_source` already
    proved contained -- so no path decision is made here and no second
    containment check exists (`0033` decision 6).

    The order is the one `0038` decisions 2 and 3 fix: every original is
    copied under `backup_dir` first, then each file is replaced atomically;
    any failure restores every file already replaced from the originals this
    call holds in memory. That rollback is best-effort, not a transaction --
    if it fails in turn, the error says exactly which files were left changed
    and where the backups are, rather than pretending.

    Args:
        result: a verified `apply_generated_code` result. Its containers are
            written in the order it produced them (stored-path order).
        backup_dir: where the originals are kept, normally
            `<data dir>/backups/<job id>`. Created if absent. Backup names
            reuse `workspace_name`'s flat digest-derived form, which makes
            traversal unrepresentable rather than checked.

    Returns:
        The absolute path of every file replaced, in stored-path order.

    Raises:
        ProjectWriteError: a file could not be replaced. Everything already
            replaced was restored -- or the message names what was not.
    """
    backup_dir.mkdir(parents=True, exist_ok=True)
    for container in result.containers:
        (backup_dir / workspace_name(container.file)).write_bytes(container.original)

    replaced: list[PreparedContainer] = []
    try:
        for container in result.containers:
            _replace_file(container.source, container.result.content)
            replaced.append(container)
    except BaseException as exc:
        not_restored: list[str] = []
        for container in replaced:
            try:
                _replace_file(container.source, container.original)
            except OSError as rollback_exc:
                not_restored.append(f"{container.file!r} ({rollback_exc})")
        if not isinstance(exc, OSError):
            # A non-filesystem failure (cancellation, a bug): the rollback
            # above still ran, but the refusal vocabulary below would be
            # wrong, so the original propagates unchanged.
            raise
        failed = result.containers[len(replaced)]
        if not_restored:
            raise ProjectWriteError(
                f"could not replace {failed.file!r}: {exc}; the file may be "
                "open in the IDE -- TwinCAT holds a project's files open "
                "while the project is loaded. The rollback then failed for "
                f"{', '.join(not_restored)}; those files hold the new "
                "content, and every original from this call is kept under "
                f"'{backup_dir}'"
            ) from exc
        raise ProjectWriteError(
            f"could not replace {failed.file!r}: {exc}; the file may be open "
            "in the IDE -- TwinCAT holds a project's files open while the "
            "project is loaded. Every file already replaced by this call was "
            "restored; the project is unchanged"
        ) from exc

    return tuple(container.source for container in result.containers)


__all__ = [
    "APPLY_DIRNAME",
    "BACKUP_DIRNAME",
    "ApplyError",
    "ApplyResult",
    "ContainerEnumerationError",
    "EditResolutionError",
    "PreparedContainer",
    "ProjectWriteError",
    "ResolvedEdit",
    "RoundTripError",
    "UnknownProjectError",
    "apply_generated_code",
    "check_project_is_indexed",
    "index_project_containers",
    "prepare_container",
    "prove_round_trip",
    "resolve_edits",
    "workspace_name",
    "write_into_project",
]
