"""What the ingest made of a project: its warnings, and the stamped names.

Block `P9-G2`, decision `0075` decision 6. Two gaps meet here.

The first is that ingest warnings were **write-only**. `P8R-A` gave
`GraphStore.append_warnings` its first product caller, so every `WARN_*` an
ingest emits is persisted -- and until `P9-G2` nothing anywhere read one back.
`/ingest` returns a `JobModel`, `routes/ingest.py` returns only
`summary.project_dir`, `IngestSummary.warnings` is a bare count, and the page
renders only the *model's* own warnings, which are a different thing entirely.
`0024` Q3 named the sink; nothing ever named the tap. This is the tap.

The second is the second limb of the operator's answer on audit gap 22.
`P9-G` refuses a generation naming a project no container carries, and its
refusal names the values that would work -- but a caller should not have to
provoke a refusal to learn them. `0075` decision 6 assigns the reporting half
to this address rather than to `P9-G`, because `IngestSummary` is deliberately
*"not a wire type and not persisted"* and widening it would turn an internal
helper into a public contract, a bigger change than adding a route.

Lane `L5` (`0075` decision 7). Read-only: it opens no writer and changes
nothing. **Protected**, like every route but the page, liveness and the
generated docs -- it reports the contents of the engineer's own project, so it
is not allowlist material.
"""

from __future__ import annotations

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import ProjectFindings

router = APIRouter()


# NOTE: these two docstrings are wire-visible -- they are copied verbatim into
# `contracts/schemas/IngestFindings.schema.json` when it is generated from the
# model, so they are written for a caller reading the contract and the
# reasoning lives in comments like this one instead.
class IngestWarning(BaseModel):
    """One warning an ingest recorded against one file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The stable `WARN_*` code.
    code: str = Field(min_length=1)

    #: What happened, in the parser's own words.
    message: str = Field(min_length=1)

    #: The container this warning is about, as the index stores it:
    #: relative to the backend's working directory.
    file: str = Field(min_length=1)

    #: The degradation rung the parser had fallen back to when it emitted
    #: this warning: `structured`, `regex_chunk` or `chunk_index`.
    stage: str = Field(min_length=1)

    #: 1-based line the warning points at, when the parser located one.
    line: int | None = None


# NOTE: wire-visible docstring, as above. The `project` echo is deliberate:
# the field names the value the CALLER asked about, so a stored response can
# be read later without its request beside it.
class IngestFindings(BaseModel):
    """What the ingest found for one project.

    Returned by GET /ingest/{project}/findings. The project in the path is
    the name the ingest itself used -- the directory it walked, which is what
    IngestSummary.project reports. That is usually NOT the name to send to
    /generate or /graph/query: those match the PLC project the parser
    stamped, which is listed in stamped_projects.

    An unknown project is not an error. It comes back with both lists empty,
    because "nothing was ingested under that name" is an answer.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The project name the caller asked about, echoed back.
    project: str = Field(min_length=1)

    #: The PLC project names the parser stamped on this project's files.
    #: These are the values /generate and /graph/query will match. Usually
    #: one; more than one when a walked directory holds several PLC
    #: projects. Empty when nothing was ingested under this name.
    stamped_projects: tuple[str, ...] = ()

    #: Every warning the ingest recorded for this project's files, oldest
    #: first. Duplicates are real and are not collapsed: an ingest that ran
    #: twice recorded them twice.
    warnings: tuple[IngestWarning, ...] = ()


def _to_wire(project: str, findings: ProjectFindings) -> IngestFindings:
    """Project the store's result onto the wire type.

    Deliberately a translation and not a re-export: `ParserWarning` carries a
    full `Span`, and the wire needs a line a caller can act on rather than a
    four-integer span whose two ends are equal for every warning the ingest
    currently emits. A narrower wire type can widen later; a re-exported
    internal one cannot narrow.
    """
    return IngestFindings(
        project=project,
        stamped_projects=findings.stamped_projects,
        warnings=tuple(
            IngestWarning(
                code=warning.code,
                message=warning.message,
                file=warning.file,
                stage=warning.stage.value,
                line=warning.span.start_line if warning.span is not None else None,
            )
            for warning in findings.warnings
        ),
    )


@router.get(
    "/ingest/{project}/findings",
    response_model=IngestFindings,
    status_code=status.HTTP_200_OK,
)
async def read_ingest_findings(project: str) -> IngestFindings:
    """What the ingest recorded for this project, and the names that work."""
    # Blocking: the store's reads are blocking SQLite, the same reason
    # `routes/context.py` and `routes/generate.py` run theirs off the loop.
    findings = await run_in_threadpool(
        get_graph_store().warnings_for_project, project
    )
    return _to_wire(project, findings)
