"""The eval task format, and the vocabulary a run's outcome is reported in.

`0091` decision 2 (the format) and decision 9 (what "pass" means).

An `EvalTask` is a `GenerateRequest` plus an identity and an expectation. The
field set mirrors the request's deliberately: the harness measures the product's
own generation path, so a task that could not be expressed as a request would be
measuring something the product cannot do.

**None of these models is served.** No `contracts/` schema is generated from
them and no route returns them. That is worth stating rather than leaving to be
worked out, because in this repository a pydantic class docstring **is
wire-visible** for anything that does reach the contract, and a reader who knows
that rule will otherwise assume it applies here too.
"""

import enum
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from backend.app.context.sources import DEFAULT_STRATEGY, SelectionStrategy


class Stage(enum.StrEnum):
    """How far one task got through the pipeline.

    Ordered by `STAGE_ORDER`, not by declaration: `StrEnum` compares as text,
    and `"answered" < "resolved"` being true here is a coincidence of spelling
    that a later stage name would silently break.
    """

    #: The model returned something that validated as `GeneratedCode`, within
    #: `STRUCTURED_MAX_ATTEMPTS`.
    ANSWERED = "answered"

    #: Every edit in the answer resolved to exactly one indexed container.
    RESOLVED = "resolved"

    #: The rewrapped container re-unwrapped and every substituted block still
    #: resolved at its key -- `prove_round_trip`, the whole mechanical bar.
    ROUND_TRIP = "round_trip"


#: The pipeline order. `STAGE_ORDER.index` is the only ordering there is.
STAGE_ORDER: tuple[Stage, ...] = (Stage.ANSWERED, Stage.RESOLVED, Stage.ROUND_TRIP)


class FailureStage(enum.StrEnum):
    """Where a task stopped, when it stopped.

    Recorded per task rather than folded into the boolean, because a baseline
    whose failures are all one stage is a different finding from one spread
    across four -- and `P13-G`'s repair loop is aimed by exactly that
    distribution (`0091` decision 9).
    """

    #: `StructuredOutputError`: every attempt failed validation.
    INVALID_ANSWER = "invalid_answer"

    #: `EditResolutionError`: an edit named a block no indexed container holds,
    #: or one that two containers hold.
    UNRESOLVED_EDIT = "unresolved_edit"

    #: `RoundTripError`: the container this run produced did not re-unwrap.
    ROUND_TRIP_FAILED = "round_trip_failed"

    #: `ProviderError` or `ProviderNotConfiguredError` -- the transport, not
    #: the model. A run with these is not a measurement of the model.
    PROVIDER_ERROR = "provider_error"

    #: The per-attempt transport deadline elapsed.
    TIMEOUT = "timeout"

    #: Anything the five above do not name. Present so an unexpected failure
    #: is *reported* rather than crashing a five-task run at task two; the
    #: detail string carries the exception.
    HARNESS_ERROR = "harness_error"


class TaskExpect(BaseModel):
    """The mechanical expectation for one task. One field, at this block.

    The field exists now rather than when it is first needed because the model
    is frozen by `extra="forbid"`: `P13-D`'s seeded-defect tasks will need
    somewhere to say *"this one is expected to fail at edit resolution"*, and
    adding the field then would mean changing a frozen model rather than
    setting a value (`0091` decision 2).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The furthest stage this task must reach to count as a pass. Every task
    #: committed at `P13-C` names `round_trip` -- the three-part definition.
    reaches: Stage = Stage.ROUND_TRIP


class EvalTask(BaseModel):
    """One scored generation, loaded from a JSON file under `/eval/tasks/`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Filename-safe identity. Also names the transcript and keys the
    #: scorecard row, so two tasks may not share one.
    id: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9-]*$")

    #: The engineer's free-text instruction, verbatim, exactly as it would
    #: arrive on `GenerateRequest.prompt`.
    prompt: str = Field(min_length=1)

    #: The **node** project to scope the pool to. This is `GraphNode.project`,
    #: which the parser derives -- NOT the ingested directory's name. On the
    #: bundled corpus those are `PlantLine_PLC` and `project` respectively, and
    #: passing the wrong one returns 0 nodes and no error (`0091` decision 9).
    #:
    #: **Required, where `GenerateRequest.project` is optional.** The divergence
    #: is deliberate: the request may legitimately generate against the whole
    #: index, but scoring apply-ability cannot -- `resolve_edits` enumerates
    #: containers *within one project*, so a task with no project could never be
    #: scored past `answered`. Refusing it here refuses it before a live call is
    #: spent on a task whose result could not have been read.
    project: str = Field(min_length=1)

    #: The engineer's selection. Empty means "no selection yet", not "nothing".
    node_ids: tuple[str, ...] = ()

    #: How the candidate pool is ordered before the budget is spent.
    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The token budget, or `None` for whatever the product resolves.
    budget: int | None = Field(default=None, gt=0)

    #: What this task must achieve. Defaulted so a task file need not carry it.
    expect: TaskExpect = TaskExpect()

    #: Free text for a human reader. Never sent to the model, never scored.
    note: str = ""


def load_task(path: Path) -> EvalTask:
    """Load and validate one task file.

    Raises:
        ValidationError: the file does not match `EvalTask`, including any
            unknown field -- `extra="forbid"` is the point of the format.
        json.JSONDecodeError: the file is not JSON.
    """
    return EvalTask.model_validate_json(path.read_text(encoding="utf-8"))


def load_tasks(directory: Path) -> tuple[EvalTask, ...]:
    """Every `*.json` under `directory`, in filename order, ids checked unique.

    Filename order rather than discovery order so a run is reproducible across
    filesystems, and so the scorecard's row order is a property of the task set
    rather than of the machine.

    Raises:
        ValueError: `directory` holds no task files, or two tasks share an id.
    """
    paths = sorted(directory.glob("*.json"))
    if not paths:
        raise ValueError(f"no task files under {directory.as_posix()}")

    tasks = tuple(load_task(path) for path in paths)
    seen: dict[str, str] = {}
    for path, task in zip(paths, tasks, strict=True):
        if task.id in seen:
            raise ValueError(
                f"task id {task.id!r} appears in both {seen[task.id]} and "
                f"{path.name}; ids key the transcript and the scorecard row, "
                "so they must be unique"
            )
        seen[task.id] = path.name
    return tasks


def task_paths(directory: Path) -> dict[str, Path]:
    """Every task id under `directory`, mapped to the file it was loaded from.

    `P13-L`. A task's **id** is its identity -- it names the transcript and
    keys the scorecard row -- but its **filename** carries an ordering prefix
    the id does not (`01-pump-runtime-hours.json` holds `pump-runtime-hours`).
    Anything that must name the file on disk therefore cannot derive it from
    the id, and a requirement stamped `eval/tasks/<id>.json#prompt` would claim
    an origin no file has. `0094` decision 5's discipline is that a requirement
    cannot claim an origin the tool did not give it; this is what lets the tool
    give it a true one.

    Built the way `load_tasks` builds its tuple -- the same sorted glob, the
    same loader -- so the two cannot disagree about which file is which task.

    Raises:
        ValueError: `directory` holds no task files, or two tasks share an id.
    """
    paths = sorted(directory.glob("*.json"))
    tasks = load_tasks(directory)
    return {task.id: path for task, path in zip(tasks, paths, strict=True)}


def dump_task(task: EvalTask) -> str:
    """A task as it is stored: canonical JSON, sorted keys, trailing newline.

    Used by the round-trip test rather than by the runner. Sorted so a
    hand-edited file and a regenerated one differ only where their content
    differs.
    """
    return json.dumps(task.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
