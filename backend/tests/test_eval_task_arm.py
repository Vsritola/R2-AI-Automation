"""The golden-task arm of `P13-L`'s measurement: the adapter and its guards.

Block `P13-L`, decision `0105`. `0105` decision 2 buys a second arm for the
mandatory loop-on-versus-loop-off measurement, over the nine golden generation
tasks rather than the twelve planted-defect fixtures. The reason is on the
card's own face: a fixture arm alone ships a number carrying `0092` decision
4's sentence -- *"nothing here bounds anything about real generated code"* --
which is a measurement that disclaims itself.

Three kinds of test live here.

**The adapter's pins.** `score_task` and `score_fixture` must drive the *same*
loop, and the answer under test must be the byte-identical one
`golden-generate-st-v2.3` scored.

**The guards carried across.** `0096` decision 2's ordering constraint is
mechanical, not procedural: the assembled verification prompt contains the
requirements, so a reply recorded against a draft replays as a miss forever
once that draft is replaced. The refusal that closes it is *reused* here, never
re-implemented -- a second approval guard beside the first is a second thing to
get wrong, and the one that is wrong would be the one nothing calls until it
matters.

**`E2`'s identity, as a standing check rather than a transcript.** The cap-0
fixture card must reproduce `verify-precision-v1` row for row. That claim was
proved once when this block ran; committed here it is proved on every CI run,
which is the difference between a check that ran and a check that can fail.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from backend.app.requirements.models import (
    ApprovalState,
    Requirement,
    RequirementKind,
    RequirementSet,
)
from backend.eval import repair as repair_eval
from backend.eval.__main__ import (
    DEFAULT_EXTRACT_TRANSCRIPTS,
    DEFAULT_REPAIR_TRANSCRIPTS,
    DEFAULT_TASK_EXTRACT_TRANSCRIPTS,
    DEFAULT_TASK_REPAIR_TRANSCRIPTS,
    DEFAULT_TASK_REQUIREMENTS,
    DEFAULT_TRANSCRIPTS,
    DEFAULT_VERIFY_TRANSCRIPTS,
    parse_args,
)
from backend.eval.extraction import (
    approved_already_at,
    task_requirement_source,
    write_requirements_at,
)
from backend.eval.task import load_task, load_tasks, task_paths
from backend.eval.transcript import Transcript, TranscriptEntry, read_transcript

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS = REPO_ROOT / "eval" / "tasks"
SCORECARDS = REPO_ROOT / "eval" / "scorecards"
TRANSCRIPTS = REPO_ROOT / "eval" / "transcripts-v2.3"


def _transcript(*replies: str) -> Transcript:
    return Transcript(
        task_id="t",
        provider_kind="test",
        model="test",
        entries=tuple(
            TranscriptEntry(key=str(i), system="s", prompt="p", reply=reply)
            for i, reply in enumerate(replies)
        ),
    )


# --------------------------------------------------------------------------
# 1. The adapter: one loop, driven from two places
# --------------------------------------------------------------------------


def test_both_arms_drive_one_loop_and_not_two_copies_of_it() -> None:
    """`score_fixture` and `score_task` are wrappers over `score_answer`.

    Asserted over the source because the claim IS about the source: a second
    copy of the loop-driving code would be a second thing to get wrong, and the
    arm whose copy was wrong is the one whose number this block publishes.

    The assertion NAMES the functions allowed to call `run_repair_loop` rather
    than counting the calls. A bare count of 1 was the first form of this test
    and it was wrong the moment the span checker landed -- `drive_and_check_spans`
    calls the loop too, legitimately and for the same reason (it drives the
    product's loop rather than reconstructing what the loop did). Naming them
    still fails on a third caller and still fails if either wrapper grows its
    own copy, which is what this is for; counting them only failed on growth.
    """
    source = (REPO_ROOT / "backend" / "eval" / "repair.py").read_text(
        encoding="utf-8"
    )
    tree = ast.parse(source)

    defs = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef))
    }

    callers = {
        name
        for name, node in defs.items()
        if any(
            isinstance(inner, ast.Call)
            and isinstance(inner.func, ast.Name)
            and inner.func.id == "run_repair_loop"
            for inner in ast.walk(node)
        )
    }
    assert callers == {"score_answer", "drive_and_check_spans"}, callers

    for wrapper in ("score_fixture", "score_task"):
        body = ast.dump(defs[wrapper])
        assert "score_answer" in body
        assert "run_repair_loop" not in body


def test_the_answer_under_test_is_the_one_the_baseline_scored() -> None:
    """`recorded_answer` reads the single committed entry, and refuses others.

    `F8` asserts one entry per golden transcript. A transcript with any other
    number is refused rather than guessed at: "the first of several" would
    silently score a retry as the run, and this arm's whole claim is that the
    answers are byte-identical to `golden-generate-st-v2.3`'s.
    """
    assert repair_eval.recorded_answer(_transcript("the answer")) == "the answer"

    with pytest.raises(ValueError, match="holds 0 entries"):
        repair_eval.recorded_answer(_transcript())
    with pytest.raises(ValueError, match="holds 2 entries"):
        repair_eval.recorded_answer(_transcript("first", "second"))


def test_every_golden_transcript_really_holds_one_entry() -> None:
    """`F8`, against the committed baseline rather than against its own claim.

    The fact this arm rests on, re-derived at test time: if a transcript ever
    gains a second entry, this fails here instead of silently changing which
    answer the loop was measured against.
    """
    tasks = load_tasks(TASKS)
    assert len(tasks) == 9
    for task in tasks:
        transcript = read_transcript(TRANSCRIPTS, task.id)
        assert len(transcript.entries) == 1, task.id
        assert repair_eval.recorded_answer(transcript)


def test_a_task_requirement_set_cannot_land_in_a_fixture_s_place(
    tmp_path: Path,
) -> None:
    """Flat, per-task, and in a directory of its own.

    A path that could hold either a task set or a fixture set is a path that
    will one day hold the wrong one -- and the two are verified against
    different code, so the mistake would not announce itself.
    """
    task = load_task(TASKS / "01-pump-runtime-hours.json")
    path = repair_eval.task_requirements_path(tmp_path, task)

    assert path == tmp_path / f"{task.id}.json"
    assert path.name != "requirements.json"


def test_the_task_arm_s_directories_are_none_of_the_paid_ones() -> None:
    """The mixing guard, restated one arm on from `P13-G`'s.

    Writing a task-side extraction into `eval/extract-transcripts/` or a
    task-side repair into `eval/repair-transcripts/` would overwrite a paid
    baseline and restamp its header from a different run. Six distinct
    directories, asserted as six.
    """
    paid = {
        DEFAULT_TRANSCRIPTS,
        DEFAULT_EXTRACT_TRANSCRIPTS,
        DEFAULT_VERIFY_TRANSCRIPTS,
        DEFAULT_REPAIR_TRANSCRIPTS,
    }
    new = {
        DEFAULT_TASK_REQUIREMENTS,
        DEFAULT_TASK_EXTRACT_TRANSCRIPTS,
        DEFAULT_TASK_REPAIR_TRANSCRIPTS,
    }
    assert not (paid & new)
    assert len(paid | new) == 7

    args = parse_args(["task-repair"])
    assert args.task_repair_transcripts == Path("eval/task-repair-transcripts")
    assert args.task_requirements == Path("eval/task-requirements")
    assert args.transcripts == Path("eval/transcripts-v2.3")


# --------------------------------------------------------------------------
# 2. The guards, carried across unrelaxed
# --------------------------------------------------------------------------


def test_the_overwrite_refusal_is_the_same_guard_not_a_second_one(
    tmp_path: Path,
) -> None:
    """`0096` decision 2's ordering, made a property of the machine.

    Approved on disk, the writer refuses outright. A draft is replaced. The
    refusal costs a deliberate `rm` and buys the whole sequence -- without it,
    re-running an extraction after approval destroys the operator's work and
    every verification reply keyed to it replays as a miss forever.
    """
    path = tmp_path / "01-pump-runtime-hours.json"
    draft = RequirementSet(
        source="eval/tasks/01-pump-runtime-hours.json#prompt",
        requirements=(
            Requirement(
                id="REQ-001",
                text="the runtime accumulates only while the pump is running",
                kind=RequirementKind.FUNCTIONAL,
                source="eval/tasks/01-pump-runtime-hours.json#prompt",
                formalizable=False,
                formal_property=None,
            ),
        ),
    )

    assert not approved_already_at(path)
    assert write_requirements_at(path, draft) == path
    assert not approved_already_at(path)

    # A draft may be replaced.
    write_requirements_at(path, draft)

    # An approval may not. Approved by a HUMAN edit to the file on disk, which
    # is the only way approval is ever conferred.
    stored = json.loads(path.read_text(encoding="utf-8"))
    stored["approval"] = ApprovalState.APPROVED.value
    path.write_text(json.dumps(stored, indent=2) + "\n", encoding="utf-8")

    assert approved_already_at(path)
    with pytest.raises(FileExistsError, match="already holds an APPROVED"):
        write_requirements_at(path, draft)


def test_the_harness_never_writes_an_approved_set(tmp_path: Path) -> None:
    """Approval is a human edit; a machine-written approval would mean nothing."""
    approved = RequirementSet(
        approval=ApprovalState.APPROVED,
        source="eval/tasks/01-pump-runtime-hours.json#prompt",
    )
    with pytest.raises(ValueError, match="never writes an approved"):
        write_requirements_at(tmp_path / "x.json", approved)


def test_a_drafted_requirement_records_the_field_it_came_from() -> None:
    """Stamped by the tool, never by the model (`0094` decision 5).

    A task source and a fixture source are distinguishable at a glance,
    because a set drafted from a task and one drafted from a fixture are
    verified against different code.
    """
    paths = task_paths(TASKS)
    task = load_task(TASKS / "01-pump-runtime-hours.json")

    # The id has no ordering prefix; the FILE does. A source assembled from the
    # id would name a path that does not exist.
    assert task.id == "pump-runtime-hours"
    assert paths[task.id].name == "01-pump-runtime-hours.json"

    source = task_requirement_source(paths[task.id])
    assert source.endswith("/01-pump-runtime-hours.json#prompt")
    assert "eval/defects" not in source
    assert Path(source.removesuffix("#prompt")).is_file()

    # Every one of the nine, not just this one.
    for task_id, path in paths.items():
        assert path.is_file(), task_id
        assert task_requirement_source(path).endswith(f"{path.name}#prompt")


def test_the_task_arm_spends_only_with_an_explicit_ceiling() -> None:
    """`--record` needs `--limit`, on `0044` decision 1's terms."""
    import asyncio

    from backend.eval.__main__ import main as eval_main

    assert asyncio.run(eval_main(["task-extract", "--record"])) == 2
    assert asyncio.run(eval_main(["task-repair", "--record"])) == 2


# --------------------------------------------------------------------------
# 3. The card says which bound it carries
# --------------------------------------------------------------------------


def test_the_two_arms_do_not_borrow_each_other_s_qualification() -> None:
    """`0092` decision 4 bounds the fixture arm and NOT the task arm.

    The fixture note disclaims a hand-written bug's resemblance to a real one.
    Repeated on the task card it would disclaim a measurement that does not
    need disclaiming -- these rows verify code the model itself wrote. What
    both carry is `0092` decision 5's bound: the deterministic half only.
    """
    fixture_note = repair_eval.REPAIR_BOUND_NOTE
    task_note = repair_eval.REPAIR_TASK_BOUND_NOTE

    assert "HAND-AUTHORED" in fixture_note
    assert "0092 decision 4" in fixture_note

    assert "HAND-AUTHORED" not in task_note
    assert "does NOT" in task_note and "0092 decision 4" in task_note
    assert "DETERMINISTIC HALF ONLY" in task_note
    assert "aborted" in task_note


def test_the_note_is_a_parameter_and_the_paid_cards_default_to_theirs() -> None:
    """Additive: `build_card` without a note is byte-identical to before."""
    row = repair_eval.RepairRow(fixture_id="a", clean_control=False)
    common = dict(
        mode="replay",
        prompt_id="repair_st",
        prompt_version=1,
        provider_kind="k",
        model="m",
        corpus=Path("testdata/project"),
        projects_root=Path("testdata"),
        resolved_from={},
        max_iterations=3,
        deadline_seconds=900.0,
    )

    default = repair_eval.build_card([row], **common)  # type: ignore[arg-type]
    overridden = repair_eval.build_card(
        [row], **common, note=repair_eval.REPAIR_TASK_BOUND_NOTE  # type: ignore[arg-type]
    )

    assert default.header.note == repair_eval.REPAIR_BOUND_NOTE
    assert overridden.header.note == repair_eval.REPAIR_TASK_BOUND_NOTE
    assert repair_eval.REPAIR_TASK_BOUND_NOTE in overridden.summary_text()


# --------------------------------------------------------------------------
# 4. `E2`'s identity, standing rather than transcribed
# --------------------------------------------------------------------------


def test_the_cap_0_card_reproduces_the_verification_baseline_row_for_row() -> None:
    """`0105` decision 3, proved on every run rather than once.

    The repair loop's iteration-0 verification and `verify` mode's only call
    assemble the same prompt from the same three arguments (`F4`), and
    `transcript_key` is a hash of that prompt (`F5`). So `verify-precision-v1`
    already IS the fixture arm's loop-off number, and the cap-0 card must
    reproduce it exactly.

    A single disagreeing row means `F4` is not what it says, and every cost
    figure in `0105` decision 10 rests on it. That is why this is a test and
    not a paragraph: a claim whose check cannot fail is the shape this
    repository keeps getting burned by.
    """
    verify = {
        row["fixture_id"]: row
        for row in json.loads(
            (SCORECARDS / "verify-precision-v1.json").read_text(encoding="utf-8")
        )["rows"]
    }
    cap0 = {
        row["fixture_id"]: row
        for row in json.loads(
            (SCORECARDS / "loop-off-fixtures-v1.json").read_text(encoding="utf-8")
        )["rows"]
    }

    assert set(verify) == set(cap0)
    assert len(verify) == 12

    for fixture_id, v in verify.items():
        iterations = cap0[fixture_id]["trace"]["iterations"]
        # Cap 0 runs exactly one iteration, so iteration 0 IS the whole row.
        assert len(iterations) == 1, fixture_id
        it = iterations[0]
        assert (it["passed"], it["failed"], it["unknown"]) == (
            v["passed"],
            v["failed"],
            v["unknown"],
        ), fixture_id
        assert cap0[fixture_id]["requirements"] == v["requirements"], fixture_id
        # The identity is of the REPLY, not merely of the verdict counts.
        assert cap0[fixture_id]["reply_bytes"] == v["reply_bytes"], fixture_id

    assert sum(r["passed"] for r in verify.values()) == 17
    assert sum(r["failed"] for r in verify.values()) == 5
    assert sum(r["unknown"] for r in verify.values()) == 10
    assert sum(r["requirements"] for r in verify.values()) == 32


def test_the_cap_0_card_says_cap_0_and_the_cap_3_card_says_cap_3() -> None:
    """The two fixture cards are told apart by one header line.

    Without it a reader cannot tell a loop-off card from a loop-on one, and the
    whole measurement is a comparison between exactly those two.
    """
    off = json.loads(
        (SCORECARDS / "loop-off-fixtures-v1.json").read_text(encoding="utf-8")
    )
    on = json.loads(
        (SCORECARDS / "loop-on-fixtures-v1.json").read_text(encoding="utf-8")
    )

    assert off["header"]["max_iterations"] == 0
    assert on["header"]["max_iterations"] == 3
    assert {r["fixture_id"] for r in off["rows"]} == {
        r["fixture_id"] for r in on["rows"]
    }
