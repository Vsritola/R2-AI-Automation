"""The staging folder a deploy writes: the copied containers, the variable
inventory scanned out of them, the numbered checklist and the record itself
(block `P16-F`, record `0138` decisions 5, 6 and 8).

**This is the SIXTH accumulating producer under `AUTOMATIONAI_DATA_DIR`**, and
this module says so out loud rather than letting the next reader work it out
(`0138` decision 8, exit criterion E9). The other five are `P2-D`'s
`generated/` results, the `apply/` workspace, `P2-G`'s `backups/<job_id>/`
originals, `P13-F`'s `verification/<job_id>.json` reports and `P13-G`'s
`repair/<job_id>.json` traces. `0038` decision 4 deferred a retention rule for
them on the reasoning that *"a cleanup rule is itself a deletion feature"*,
which risks deleting the very backups `0038` decision 2 exists to provide;
`0096` decision 5 extended that deferral to the fourth producer, `0097`
decision 5 to the fifth, and `0138` decision 8 extends it again to this one
with the same reasoning rather than inventing a retention mechanism nobody
asked for. `PROGRESS.md`'s standing obligation moves **five to six** in this
block's own diff and says so rather than netting it out.

**One folder per job**, `sitl-staging/<job_id>/`, so a second deploy never
overwrites the folder an engineer is halfway through following. The job id is
minted by the job store and never caller-supplied, so there is no
path-containment policy here to get wrong (`run-block` section 5).

**A stored path is never a path component.** A staged copy's file name is a
base name, or -- when two containers of the project share one -- the flat
digest form `apply.workspace_name` already derives. `0033` decision 6 forbids
a second containment check and `0033` decision 2.1 says why that is the right
shape: making traversal unrepresentable beats checking for it. The one path
decision this module needs is delegated whole to
`context.sources.resolve_readable_source`, which is where `0030` decision 1
puts it; the projects root is resolved by the caller and passed in.

**Pure file and text work.** No socket, no ADS import, no clock: everything
here is `hashlib`, `json`, `re`, `shutil`-free byte copying and
`xml.etree`. The watch, the probe and the deadline are `deploy.py`'s.

**The inventory is scanned from the staged copies, never read from the graph
store** (`0138` decision 5). The store records a POU's variables as names
only and stamps one kind for `PROGRAM` and `FUNCTION_BLOCK` alike, so it
cannot say what is addressable at program scope or with what type; the
declaration text can.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from typing import Final, Literal
from xml.etree import ElementTree

from backend.app.apply import workspace_name
from backend.app.context.sources import resolve_readable_source
from backend.app.executor import ExecutorError
from backend.app.graph.models import NodeKind
from backend.app.graph.project_walk import SOURCE_SUFFIXES, ProjectPathRejectedError
from backend.app.graph.store import MAX_QUERY_LIMIT, GraphQuery, GraphStore
from backend.app.jobs import resolve_data_dir
from backend.app.parsers.st_parser import mask_comments_and_strings

# `deploy` is imported as a MODULE and its names are read at call time, never
# at import time. The two modules need each other -- the wire models this one
# builds are declared there, beside the task that produces them -- and a
# `from ... import <name>` in either direction fails whenever the OTHER module
# is imported first, because the name is not defined yet. Binding the module
# object works in both orders, and `test_sitl_deploy.py`'s
# `test_hygiene_the_two_new_modules_import_in_either_order` is what holds it.
from backend.app.sitl import deploy

#: Under the data directory, beside `generated/`, `apply/`, `backups/`,
#: `verification/` and `repair/`.
STAGING_DIRNAME: Final = "sitl-staging"

#: The staged copies live one level down, so the checklist and the record sit
#: beside the folder the engineer adds to the PLC project rather than inside
#: it.
CONTAINERS_DIRNAME: Final = "containers"

MANIFEST_FILENAME: Final = "MANIFEST.json"
CHECKLIST_FILENAME: Final = "ACTIVATE.md"

#: The `result_ref` form, following the one shape this repository already uses
#: (`routes/generate.py`'s `ref://generated-code/{job_id}`).
DEPLOY_REF_PREFIX: Final = "ref://sitl-deploy/"

#: The staging half of a deploy could not be completed: a container could not
#: be read, or the staging folder could not be written. Defined here, where it
#: is raised.
ERR_SITL_STAGING_FAILED: Final = "ERR_SITL_STAGING_FAILED"

#: Fifteen minutes in the checklist's own words. Derived from the record's
#: `deadline_s` rather than from `deploy`'s constant, so a test that shrinks
#: the deadline renders a checklist that agrees with the job it describes.
_SECONDS_PER_MINUTE: Final = 60.0

_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")

#: Every pragma run, blanked length-preservingly after the masker has run.
#: `st_parser._PRAGMA_RE` is the precedent and is deliberately NOT imported:
#: the one-liner is this module's, so a change to the parser's own masking
#: cannot silently change what an inventory reports.
_PRAGMA = re.compile(r"\{[^{}]*\}")

#: `PROGRAM <ident>` at the head of a POU's declaration block. A FUNCTION or a
#: FUNCTION_BLOCK contributes nothing: neither is addressable at program scope.
_PROGRAM = re.compile(r"^\s*PROGRAM\s+(\w+)")

#: The variable sections whose members are addressable, longest name first so
#: the alternation cannot shorten a match. `VAR_TEMP`, `VAR_EXTERNAL`,
#: `VAR_STAT` and `VAR_INST` are absent on purpose: a temporary is not
#: addressable, an external is declared elsewhere, and the other two are not
#: program scope.
_SECTION = re.compile(
    r"\b(VAR_INPUT|VAR_OUTPUT|VAR_IN_OUT|VAR_GLOBAL|VAR)\b"
    r"((?:[ \t]+(?:RETAIN|PERSISTENT|CONSTANT))*)"
)
_SECTION_END = re.compile(r"\bEND_VAR\b")

#: A located variable: `AT %I*`, `AT %Q*`, `AT %IX0.0`, `AT %MW10`.
_AT = re.compile(r"\bAT\s+(%[A-Za-z*][A-Za-z0-9.*]*)")

_WHITESPACE = re.compile(r"\s+")

#: The six steps, in the order the engineer performs them. XAE's command names
#: are Beckhoff InfoSys's own (`0138` decision 6). Pure ASCII, asserted by a
#: test: this string is rendered into a file the product writes.
CHECKLIST_TEMPLATE: Final[tuple[str, ...]] = (
    "Open the simulation project for this target in TwinCAT XAE and select it as the "
    "target system (TwinCAT > Choose Target System): AMS Net ID {ams_net_id}.",
    "Add or replace these {file_count} staged files from {containers_dir} in the PLC "
    "project (Add Existing Item, or overwrite the project's own copies): {file_names}.",
    "Build the PLC project (Build > Build PLC project) and fix any error before continuing.",
    "Activate the configuration (TwinCAT > Activate Configuration) and confirm 'Restart "
    "TwinCAT system in Run mode' when asked.",
    "If 'Autostart boot project' is not set, log in (PLC > Login, confirming that the "
    "program is loaded) and start it (PLC > Start).",
    "Return to the tool: this job is watching the runtime at {host} port {port} and "
    "reports when it is running and which of the {variable_count} inventory variables it "
    "can see. It waits up to {deadline_minutes} minutes and can be cancelled.",
)


class StagingFailure(ExecutorError):
    """A container could not be read, or the staging folder not written."""

    code = ERR_SITL_STAGING_FAILED


class ManifestUnreadable(Exception):
    """The record on disk is torn or is not a JSON object.

    Not an `ExecutorError`: the reader is the result route, which maps it to
    its own `404` code. The writer replaces atomically, so this is the sliver
    a crash mid-write leaves rather than a state the product produces.
    """


def staging_dir(job_id: str) -> Path:
    """Where this job's staging folder is.

    Resolved on every call rather than at import, for the reason
    `verification.store.report_path` gives: `backend/tests/conftest.py` sets
    `AUTOMATIONAI_DATA_DIR` at import time, so a path captured at module scope
    would be whatever the environment held when the process started.
    """
    return resolve_data_dir() / STAGING_DIRNAME / job_id


def containers_dir(job_id: str) -> Path:
    """Where this job's staged container copies are."""
    return staging_dir(job_id) / CONTAINERS_DIRNAME


def manifest_path(job_id: str) -> Path:
    """Where this job's deploy record is."""
    return staging_dir(job_id) / MANIFEST_FILENAME


def checklist_path(job_id: str) -> Path:
    """Where this job's activation checklist is."""
    return staging_dir(job_id) / CHECKLIST_FILENAME


def staged_containers(store: GraphStore, project: str) -> tuple[str, ...]:
    """Every PLC container of `project`, as the store holds its path.

    The suffix set is the source walk's own, so the staged set is exactly what
    an ingest collected: no `.plcproj`, no `.tsproj`, no solution. The
    engineer's pre-built simulation project supplies those.

    Raises:
        StagingFailure: the query was truncated, so the answer would be a
            silent partial deploy.
    """
    result = store.query(
        GraphQuery(projects=(project,), kinds=(NodeKind.FILE,), limit=MAX_QUERY_LIMIT)
    )
    if result.truncated:
        raise StagingFailure(
            f"project {project!r} holds more than {MAX_QUERY_LIMIT} indexed files, so "
            "the staged set would be a partial one; nothing was staged"
        )
    return tuple(
        sorted(
            node.file
            for node in result.nodes
            if PurePosixPath(node.file).suffix.casefold()
            in {suffix.casefold() for suffix in SOURCE_SUFFIXES}
        )
    )


def staged_names(files: tuple[str, ...]) -> dict[str, str]:
    """Stored path -> the name its staged copy takes.

    The base name when it is unique across the set, and `workspace_name`'s
    flat digest form for **every** member of a colliding group -- not just for
    the second one, so the name a given container takes does not depend on the
    order the group happened to arrive in.
    """
    counts: dict[str, int] = {}
    for file in files:
        base = PurePosixPath(file).name
        counts[base] = counts.get(base, 0) + 1
    names: dict[str, str] = {}
    for file in files:
        base = PurePosixPath(file).name
        names[file] = base if counts[base] == 1 else workspace_name(file)
    return names


def copy_containers(
    job_id: str, files: tuple[str, ...], projects_root: Path
) -> tuple[deploy.SitlDeployStagedFile, ...]:
    """Copy each container byte for byte into the job's staging folder.

    Written to a sibling `.tmp` and moved into place with `os.replace`,
    exactly as `verification/store.py` and `config_store` already write, so a
    crash mid-copy leaves either the whole file or no file.

    Raises:
        StagingFailure: a container could not be resolved or read, or the
            staging folder could not be written. The message names the
            **stored** path and never the resolved one (`0027:188-190`).
    """
    target_dir = containers_dir(job_id)
    names = staged_names(files)
    staged: list[deploy.SitlDeployStagedFile] = []
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise StagingFailure(
            f"the staging folder could not be created: "
            f"{exc.strerror or type(exc).__name__}"
        ) from exc

    for file in files:
        name = names[file]
        try:
            source = resolve_readable_source(file, projects_root)
            content = source.read_bytes()
        except ProjectPathRejectedError as exc:
            # That refusal names the STORED path by construction, so it is
            # safe to repeat whole.
            raise StagingFailure(
                f"the container {file} was refused, so nothing was deployed: {exc}"
            ) from exc
        except OSError as exc:
            # `strerror` and not `str(exc)`: an OSError renders the RESOLVED
            # absolute path, and a refusal that names it can be used to learn
            # where the projects root sits (0027:188-190). The stored path is
            # the caller's own and is named instead.
            raise StagingFailure(
                f"the container {file} could not be read, so nothing was "
                f"deployed: {exc.strerror or type(exc).__name__}"
            ) from exc
        destination = target_dir / name
        temp_path = destination.with_name(destination.name + ".tmp")
        try:
            temp_path.write_bytes(content)
            os.replace(temp_path, destination)
        except OSError as exc:
            raise StagingFailure(
                f"the container {file} could not be staged as {name}: "
                f"{exc.strerror or type(exc).__name__}"
            ) from exc
        finally:
            # `P16R-F`, closing `P16M3-12` and intake C29. The `except` above
            # re-raises and unlinked nothing, so a failed copy left `<name>.tmp`
            # INSIDE `containers/` -- the folder step 2 of the checklist tells
            # the engineer to add to the PLC project.
            temp_path.unlink(missing_ok=True)
        staged.append(
            deploy.SitlDeployStagedFile(
                name=name,
                file=file,
                sha256=hashlib.sha256(content).hexdigest(),
                size_bytes=len(content),
            )
        )
    return tuple(staged)


def _blank_pragmas(text: str) -> str:
    """Blank every pragma run, preserving length and newlines.

    The corpus carries `{attribute 'TcLinkTo' := '...'}` on its own line
    inside a `VAR` section, immediately before an `AT` declaration. Left
    standing, that text would be read as part of the name that follows it.
    Strings are already blanked by the masker that runs first, so a brace
    inside one cannot mis-close a run.
    """

    def blank(match: re.Match[str]) -> str:
        return "".join("\n" if char == "\n" else " " for char in match.group(0))

    return _PRAGMA.sub(blank, text)


def _declaration_text(container: Path) -> tuple[str, str, str] | None:
    """`(kind, name, masked declaration)` for one staged container copy.

    `kind` is `"POU"` or `"GVL"`; anything else -- a `.TcDUT`, an element with
    no `Name`, an element with no `<Declaration>`, a file that is not
    well-formed XML -- yields `None` and contributes nothing.
    """
    try:
        tree = ElementTree.parse(container)
    except (ElementTree.ParseError, OSError):
        return None
    for kind in ("POU", "GVL"):
        element = tree.getroot().find(f".//{kind}")
        if element is None:
            continue
        name = element.get("Name")
        declaration = element.find("Declaration")
        if not name or declaration is None or declaration.text is None:
            continue
        return kind, name, _blank_pragmas(mask_comments_and_strings(declaration.text))
    return None


def _sections(masked: str) -> list[str]:
    """The body text of every addressable variable section, in order."""
    bodies: list[str] = []
    position = 0
    while True:
        header = _SECTION.search(masked, position)
        if header is None:
            return bodies
        end = _SECTION_END.search(masked, header.end())
        if end is None:
            return bodies
        bodies.append(masked[header.end() : end.start()])
        position = end.end()


def _split_at_type(declaration: str) -> tuple[str, str] | None:
    """`(names and address, type and initialiser)` around the declaring colon.

    The first `:` that is not the head of a `:=` separates the two. An
    initialiser may carry as many `:=` as it likes after that.
    """
    for index, char in enumerate(declaration):
        if char != ":":
            continue
        if declaration[index + 1 : index + 2] == "=":
            continue
        return declaration[:index], declaration[index + 1 :]
    return None


def _entries(
    body: str, prefix: str, scope: Literal["program", "global"], file: str
) -> list[deploy.SitlDeployVariable]:
    """Every declaration in one section body, as inventory entries.

    One declaration per `;`:
    `names ( , names )* [ AT %addr ] : type [ := init ] ;`. A chunk that does
    not parse -- no declaring colon, a name that is not an identifier -- is
    skipped rather than guessed at.
    """
    found: list[deploy.SitlDeployVariable] = []
    for chunk in body.split(";"):
        split = _split_at_type(chunk)
        if split is None:
            continue
        left, right = split
        address = _AT.search(left)
        if address is not None:
            left = left[: address.start()] + left[address.end() :]
        names = [name.strip() for name in left.split(",")]
        if not names or not all(_IDENTIFIER.match(name) for name in names):
            continue
        type_text = _WHITESPACE.sub(" ", right.split(":=")[0].strip())
        if not type_text:
            continue
        if address is not None:
            type_text = f"{type_text} (AT {address.group(1)})"
        for name in names:
            found.append(
                deploy.SitlDeployVariable(
                    name=f"{prefix}.{name}", type=type_text, scope=scope, file=file
                )
            )
    return found


def _declared_by(
    containers: Iterable[tuple[Path, str]],
) -> tuple[deploy.SitlDeployVariable, ...]:
    """The program-scope and global variables the given containers declare.

    `containers` pairs a readable path with the stored path the entry names.
    **The one grammar**, shared by `inventory_from_staged` (over a deploy's
    byte-for-byte copies) and `inventory_from_project` (over the project's own
    files), so the two cannot drift: for one project state they produce one
    inventory (`0164` decision 1, pinned by the seam test).
    """
    inventory: list[deploy.SitlDeployVariable] = []
    for path, file in containers:
        parsed = _declaration_text(path)
        if parsed is None:
            continue
        kind, name, masked = parsed
        scope: Literal["program", "global"]
        if kind == "POU":
            if _PROGRAM.match(masked) is None:
                continue
            scope = "program"
        else:
            scope = "global"
        for body in _sections(masked):
            inventory.extend(_entries(body, name, scope, file))
    return tuple(inventory)


def inventory_from_staged(
    job_id: str, staged: tuple[deploy.SitlDeployStagedFile, ...]
) -> tuple[deploy.SitlDeployVariable, ...]:
    """The program-scope and global variables the staged copies declare.

    A `PROGRAM`'s variables are named `<POU Name>.<var>` and a global list's
    `<GVL Name>.<var>`, which is how a symbol is addressed over ADS. A
    `FUNCTION_BLOCK`, a `FUNCTION` and a `.TcDUT` contribute nothing: an
    instance is addressable through the program that declares it, and a type
    declares nothing at all. `.TcDUT` copies are staged so the simulation
    project compiles, and never scanned.
    """
    target_dir = containers_dir(job_id)
    return _declared_by((target_dir / entry.name, entry.file) for entry in staged)


def inventory_from_project(
    store: GraphStore, project: str, projects_root: Path
) -> tuple[deploy.SitlDeployVariable, ...]:
    """The same inventory, read from the project's own containers.

    `0164` decision 1: the telemetry import and the test-case drafter qualify
    a short name against the project's declarations rather than against a
    deploy record, because neither request names a deploy and a draft is
    ordinarily made before there is anything to deploy. The containers are
    the ones `staged_containers` lists -- exactly the set a deploy would copy
    -- each resolved through `resolve_readable_source` (`0030` decision 1) and
    read by `_declared_by`, the grammar `inventory_from_staged` reads the
    copies with. For the project state that was deployed the two answers are
    the same inventory; what differs is only the moment of the read.

    Raises:
        StagingFailure: the store capped the container list, so the answer
            would be a partial inventory that could manufacture a false unique
            match; or a container was refused by the resolver, which is the
            containment failure a deploy refuses on too. An unreadable or
            ill-formed container contributes nothing, as it does at staging.
    """
    containers: list[tuple[Path, str]] = []
    for file in staged_containers(store, project):
        try:
            source = resolve_readable_source(file, projects_root)
        except ProjectPathRejectedError as exc:
            raise StagingFailure(
                f"the container {file} was refused, so no name was filled in: {exc}"
            ) from exc
        containers.append((source, file))
    return _declared_by(containers)


def checklist_steps(
    *,
    ams_net_id: str,
    port: int,
    host: str,
    staged_dir_text: str,
    file_names: tuple[str, ...],
    variable_count: int,
    deadline_s: float,
) -> tuple[deploy.SitlDeployStep, ...]:
    """The six steps with every placeholder substituted, numbered from one.

    Every substitution happens here, so the steps the record carries and the
    prose `ACTIVATE.md` shows cannot disagree: `render_checklist` renders
    these and formats nothing of its own.
    """
    substitutions = {
        "ams_net_id": ams_net_id,
        "port": str(port),
        "host": host,
        "containers_dir": f"{staged_dir_text}/{CONTAINERS_DIRNAME}",
        "file_count": str(len(file_names)),
        "file_names": ", ".join(file_names),
        "variable_count": str(variable_count),
        "deadline_minutes": f"{deadline_s / _SECONDS_PER_MINUTE:g}",
    }
    return tuple(
        deploy.SitlDeployStep(number=number, text=text.format(**substitutions))
        for number, text in enumerate(CHECKLIST_TEMPLATE, start=1)
    )


def render_checklist(record: deploy.SitlDeployResult) -> str:
    """The numbered activation checklist, as `ACTIVATE.md`.

    Pure ASCII and fully substituted, both asserted by a test: this is prose
    the product writes into a file an engineer reads while working. The steps
    come from the record, already substituted by `checklist_steps`.
    """
    lines = [
        f"# Activate the simulation target for deploy {record.job_id}",
        "",
        f"Project {record.project} was staged for simulation target "
        f"{record.target_id}. Follow these steps in TwinCAT XAE; the tool is "
        "watching and reports when the runtime is running.",
        "",
    ]
    lines.extend(f"{step.number}. {step.text}" for step in record.checklist)
    lines.append("")
    return "\n".join(lines)


def write_manifest(job_id: str, record: deploy.SitlDeployResult) -> str:
    """Store the deploy record and return the `result_ref` that names it.

    Written to a sibling and moved into place with `os.replace` (P15R-G's
    shape), so the address the result route reads never sees a torn file.

    **The sibling is removed in a `finally`** (`P16R-F`, closing `P16M3-12`
    and intake C29): a failed write or replace stranded `MANIFEST.json.tmp`
    beside the record, which no retention rule will ever sweep.
    """
    path = manifest_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    document = json.dumps(record.model_dump(mode="json"), indent=2)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(document, encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return f"{DEPLOY_REF_PREFIX}{job_id}"


def write_checklist(job_id: str, record: deploy.SitlDeployResult) -> Path:
    """Store the activation checklist beside the record.

    Through a sibling and `os.replace`, and the sibling is removed in a
    `finally` (`P16R-F`, closing `P16M3-12` and intake C29): a failed write
    stranded `ACTIVATE.md.tmp` beside the checklist an engineer is told to
    open.
    """
    path = checklist_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(render_checklist(record), encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return path


def read_manifest(job_id: str) -> dict[str, object]:
    """The stored deploy record as a JSON object. Blocking.

    Raises:
        FileNotFoundError: staging has not written it yet, or failed before
            it did. The caller maps it to its own `404` code.
        ManifestUnreadable: the file is torn, holds bytes that are not
            UTF-8, or holds something that is not a JSON object.

    **The read is INSIDE the `try`** (`P16R-F`, closing `P16M3-11` and intake
    C9), exactly as `read_run`'s is: a record that is not UTF-8 raised
    `UnicodeDecodeError` -- a `ValueError` -- past the route, which answered
    `500` rather than the `404` code this address declares.
    """
    try:
        text = manifest_path(job_id).read_text(encoding="utf-8")
        parsed: object = json.loads(text)
    except ValueError as exc:
        raise ManifestUnreadable(
            f"the deploy record for job {job_id} is not readable JSON: {exc}"
        ) from exc
    if not isinstance(parsed, dict):
        raise ManifestUnreadable(
            f"the deploy record for job {job_id} holds a "
            f"{type(parsed).__name__}, not a JSON object"
        )
    return parsed


__all__ = [
    "CHECKLIST_FILENAME",
    "CHECKLIST_TEMPLATE",
    "CONTAINERS_DIRNAME",
    "DEPLOY_REF_PREFIX",
    "ERR_SITL_STAGING_FAILED",
    "MANIFEST_FILENAME",
    "STAGING_DIRNAME",
    "ManifestUnreadable",
    "StagingFailure",
    "checklist_path",
    "checklist_steps",
    "containers_dir",
    "copy_containers",
    "inventory_from_project",
    "inventory_from_staged",
    "manifest_path",
    "read_manifest",
    "render_checklist",
    "staged_containers",
    "staged_names",
    "staging_dir",
    "write_checklist",
    "write_manifest",
]
