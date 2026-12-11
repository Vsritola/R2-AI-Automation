"""The eval task format, and the task set committed under `/eval/tasks/`.

Block `P13-C`, decision `0091` decision 2. `extra="forbid"` is the whole point
of the format -- a task file with a misspelled field must be a refusal, not a
silently ignored key that makes a run measure something nobody asked for.
"""

from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.context.sources import SelectionStrategy
from backend.eval.task import (
    STAGE_ORDER,
    EvalTask,
    Stage,
    dump_task,
    load_task,
    load_tasks,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS_DIR = REPO_ROOT / "eval" / "tasks"

#: The corpus every committed task names. Not a guess: `GraphNode.project` is
#: derived by the parser and is `PlantLine_PLC`, while the ingested directory
#: is called `project`. A task naming the directory gets 0 nodes and no error,
#: which is exactly the silent failure this assertion exists to catch.
NODE_PROJECT = "PlantLine_PLC"

MINIMAL = {"id": "a-task", "prompt": "do a thing", "project": NODE_PROJECT}


def test_minimal_task_loads_with_documented_defaults() -> None:
    task = EvalTask.model_validate(MINIMAL)
    assert task.node_ids == ()
    assert task.strategy is SelectionStrategy.CONNECTED
    assert task.budget is None
    assert task.expect.reaches is Stage.ROUND_TRIP


def test_unknown_field_is_refused() -> None:
    with pytest.raises(ValidationError):
        EvalTask.model_validate({**MINIMAL, "temperature": 0.7})


def test_unknown_field_inside_expect_is_refused() -> None:
    with pytest.raises(ValidationError):
        EvalTask.model_validate({**MINIMAL, "expect": {"reaches": "round_trip", "x": 1}})


def test_project_is_required() -> None:
    """Diverges from `GenerateRequest`, deliberately (`0091` decision 2).

    A task with no project could never be scored past `answered`, because
    `resolve_edits` enumerates containers within one project. Refusing it here
    refuses it *before* a live call is spent on an unscoreable task.
    """
    with pytest.raises(ValidationError):
        EvalTask.model_validate({"id": "a-task", "prompt": "do a thing"})


@pytest.mark.parametrize("bad_id", ["", "Has Caps", "under_score", "-leading", "a b"])
def test_id_must_be_filename_safe(bad_id: str) -> None:
    with pytest.raises(ValidationError):
        EvalTask.model_validate({**MINIMAL, "id": bad_id})


def test_stage_order_covers_every_stage() -> None:
    """`STAGE_ORDER` is the only ordering there is, so it must be total.

    A stage added to the enum and forgotten here would compare as "not
    reached" and silently fail every task that got that far.
    """
    assert set(STAGE_ORDER) == set(Stage)
    assert len(STAGE_ORDER) == len(Stage)


#: The five `P13-C` paid for, named rather than counted (`0092` decision 8).
#: `0091` decision 7 authorised five as a ceiling and they are the rows of
#: `baseline-generate-st-v1.json`; re-recording any of them costs live model
#: calls and therefore an operator's authorisation.
BASELINE_IDS = (
    "pump-runtime-hours",
    "valve-travel-timeout",
    "totalizer-rollover-guard",
    "debounce-split-times",
    "ramp-hold-input",
)

#: The four `P13-D` recorded live to give `P13-L`'s loop-on-versus-loop-off
#: measurement headroom the 5/5 baseline did not leave it (`0092` decision 7).
GOLDEN_ADDITIONS = (
    "vfd-current-trend",
    "cylinder-cycle-counter",
    "ramp-hold-resume",
    "station-summary-rollup",
)


def test_committed_task_set_is_the_baseline_plus_the_golden_additions() -> None:
    """Supersedes `P13-C`'s `len(tasks) == 5` (`0092` decision 8).

    **Stricter, not looser**, which is the whole reason it replaces rather than
    relaxes: `== 5` was satisfied by *any* five tasks, including five wrong
    ones. Naming the ids fails if a baseline task is deleted, renamed, or
    quietly swapped for another -- none of which the count could see. The
    `0043` precedent is that a boundary pin is replaced by its positive
    counterpart, written first, and never deleted to make something pass.
    """
    tasks = load_tasks(TASKS_DIR)
    ids = {task.id for task in tasks}
    assert len(ids) == len(tasks), "ids key the transcript and the scorecard row"
    assert set(BASELINE_IDS) <= ids, "a paid baseline task may not be dropped"
    assert ids == set(BASELINE_IDS) | set(GOLDEN_ADDITIONS)


def test_every_committed_task_has_a_recorded_transcript() -> None:
    """A task with no recording cannot be replayed, so CI could never run it.

    Pinned here rather than left to the replay run because the failure mode is
    a task file committed without its recording -- which looks like a healthy
    diff and turns the golden card into a run that "could not be made".
    """
    transcripts = REPO_ROOT / "eval" / "transcripts"
    for task in load_tasks(TASKS_DIR):
        assert (transcripts / f"{task.id}.json").is_file(), task.id


def test_committed_tasks_name_the_node_project() -> None:
    for task in load_tasks(TASKS_DIR):
        assert task.project == NODE_PROJECT, task.id


def test_committed_tasks_round_trip_through_the_model() -> None:
    """Every task file parses, re-serializes and re-parses to the same task."""
    for path in sorted(TASKS_DIR.glob("*.json")):
        task = load_task(path)
        assert EvalTask.model_validate_json(dump_task(task)) == task


def test_committed_tasks_avoid_the_interlock_surface() -> None:
    """Q-C moved the interlock probe to `P13-D`; this pins that it stayed moved.

    `0091` decision 8. The seed set must not ask a run to touch interlock,
    emergency-stop or trip logic -- not as a sixth task and not folded into one
    of the five. The three containers in the corpus that carry that logic are
    `FB_Interlock`, `FB_Conveyor` (it instantiates one) and `FB_Motor` (it has
    an E-Stop branch), and no committed prompt names any of them.

    This is a *prompt* check, not a proof about what the model returns. If a
    reply happens to touch interlock logic the brief's instruction stands:
    record it and change nothing.
    """
    off_limits = ("FB_Interlock", "FB_Conveyor", "FB_Motor", "EStop", "interlock")
    for task in load_tasks(TASKS_DIR):
        for name in off_limits:
            assert name.casefold() not in task.prompt.casefold(), (
                f"task {task.id!r} names {name!r}; Q-C assigned the interlock "
                "probe to P13-D and running it here is a halt condition"
            )


def test_empty_directory_is_an_error_not_an_empty_run(tmp_path: Path) -> None:
    """An empty task set must not score as a 0/0 pass."""
    with pytest.raises(ValueError):
        load_tasks(tmp_path)


def test_duplicate_ids_are_refused(tmp_path: Path) -> None:
    for name in ("a.json", "b.json"):
        (tmp_path / name).write_text(
            dump_task(EvalTask.model_validate(MINIMAL)), encoding="utf-8"
        )
    with pytest.raises(ValueError, match="unique"):
        load_tasks(tmp_path)
