"""The repair-loop eval mode: the selector, the card, and what it may not do.

Block `P13-G`, decision `0097`. Two kinds of test live here.

**The pins section 6.4 requires.** `--fixture` was decided in flight -- it is
reversible, it adds no public contract, and this file is the test that pins it.
It exists because `--limit` takes the first N fixtures in directory order, and
the four runs `0097` decision 4 bought are not the first four: the loop only has
something to repair on a fixture whose verification reported a failure, and
directory order puts three clean controls in the way. Without a selector, a
recorded run could not be replayed from a command line anyone could commit,
which is exit criterion `E11`.

**The guards on the harness itself.** `backend/eval/verification.py` states the
rule both halves follow -- *a measuring stick that files down the thing it
measures measures nothing* -- and the repair harness adds one of its own: it
must not become a **sixth** accumulating producer under
`AUTOMATIONAI_DATA_DIR`. `run_repair_loop` hands the trace back as an object and
this harness carries it on the card; the product writes the file.
"""

from __future__ import annotations

import ast
import asyncio
import json
from pathlib import Path

import pytest

from backend.app.repair import coordinator as repair_coordinator
from backend.eval import repair as repair_eval
from backend.eval.__main__ import main as eval_main
from backend.eval.__main__ import parse_args, select_fixtures
from backend.eval.defects import load_fixtures
from backend.app.repair.models import (
    RepairFailure,
    RepairIteration,
    RepairTrace,
    TerminationReason,
)
from backend.app.verification.spans import ContainerText

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFECTS = REPO_ROOT / "eval" / "defects"


# --------------------------------------------------------------------------
# 1. The selector (`--fixture`), and the refusal that keeps a run honest
# --------------------------------------------------------------------------


def test_no_selector_runs_everything_that_was_loaded() -> None:
    """The flag is additive: absent, the mode behaves as the others do."""
    loaded = load_fixtures(DEFECTS)
    assert select_fixtures(loaded, None) is loaded
    assert select_fixtures(loaded, []) is loaded


def test_the_selector_returns_the_named_fixtures_in_the_order_named() -> None:
    """Order matters: a recorded run and its replay must run the same sequence."""
    loaded = load_fixtures(DEFECTS)
    chosen = ["vfd-speed-error-wrong-source", "alarm-ack-level-not-edge"]

    selected = select_fixtures(loaded, chosen)

    assert [item.id for item in selected] == chosen


def test_an_unknown_fixture_name_refuses_the_whole_run() -> None:
    """Refused, never skipped.

    A typo that silently ran three fixtures of four is the silent cap this
    repository keeps finding, and in a `--record` run it would spend money to
    produce one. The message lists what is available, because the next thing
    whoever hit this wants is the spelling.
    """
    loaded = load_fixtures(DEFECTS)

    with pytest.raises(ValueError, match="no fixture is named"):
        select_fixtures(loaded, ["recipe-index-guard-off-by-1"])


def test_the_selector_is_reachable_from_the_command_line() -> None:
    """Repeatable, and defaulting to `None` rather than to an empty list."""
    args = parse_args(["repair", "--fixture", "a", "--fixture", "b"])
    assert args.mode == "repair"
    assert args.fixture == ["a", "b"]
    assert parse_args(["repair"]).fixture is None


def test_the_repair_mode_has_its_own_transcript_directory() -> None:
    """`E11`'s precondition, and the reason `P13-F`'s baseline survives.

    A repair run records both agents it drives. Writing the verification half
    into `eval/verify-transcripts/` would overwrite the transcripts `P13-F`'s
    paid baseline replays from and restamp their header from a different run;
    a third directory costs nothing and cannot do that.
    """
    args = parse_args(["repair"])
    assert args.repair_transcripts == Path("eval/repair-transcripts")
    assert args.verify_transcripts == Path("eval/verify-transcripts")
    assert args.repair_transcripts != args.verify_transcripts


# --------------------------------------------------------------------------
# 2. The card: what it says, and what it refuses to let a reader assume
# --------------------------------------------------------------------------


def _trace(*, failed: tuple[int, ...], termination: TerminationReason) -> RepairTrace:
    return RepairTrace(
        job_id="fixture",
        termination=termination,
        max_iterations=3,
        deadline_seconds=900.0,
        agent_calls=2 * len(failed) - 1,
        iterations=tuple(
            RepairIteration(
                index=index,
                answer_summary=f"attempt {index}",
                total=2,
                passed=2 - count,
                failed=count,
            )
            for index, count in enumerate(failed)
        ),
    )


def _card(*rows: repair_eval.RepairRow) -> repair_eval.RepairCard:
    return repair_eval.build_card(
        rows,
        mode="replay",
        prompt_id="repair_st",
        prompt_version=1,
        provider_kind="fixture",
        model="fixture:hand_authored",
        corpus=Path("testdata/project"),
        projects_root=Path("testdata"),
        resolved_from={},
        max_iterations=3,
        deadline_seconds=900.0,
    )


def test_the_bound_and_the_rule_are_on_the_cards_own_face() -> None:
    """`VERIFY_BOUND_NOTE`'s precedent: a qualification that lives in a record
    is a qualification that will be dropped when the number is quoted."""
    row = repair_eval.RepairRow(
        fixture_id="cylinder-clamp-debounce-units",
        clean_control=False,
        trace=_trace(failed=(1, 0), termination=TerminationReason.ALL_PASS),
    )
    text = _card(row).summary_text()

    assert "Do not quote it as a repair rate" in text
    assert "WHAT `repaired` MEANS" in text
    assert "P13-L" in text
    assert "0081 decision 5" in text


def test_repaired_means_failing_at_the_start_and_passing_at_the_end() -> None:
    """The rule, computed rather than judged, and both halves load-bearing.

    A run that started with nothing failing says nothing about repair, and a
    card that reported only the final count would hide exactly that.
    """
    landed = repair_eval.RepairRow(
        fixture_id="a",
        clean_control=False,
        trace=_trace(failed=(1, 0), termination=TerminationReason.ALL_PASS),
    )
    never_failed = repair_eval.RepairRow(
        fixture_id="b",
        clean_control=True,
        trace=_trace(failed=(0,), termination=TerminationReason.ALL_PASS),
    )

    assert landed.repaired is True
    assert never_failed.repaired is False
    assert landed.failed_at_start == 1 and landed.failed_at_end == 0

    card = _card(landed, never_failed)
    assert card.repaired == 1
    assert card.terminations["all_pass"] == 2


def test_every_termination_reason_is_listed_even_at_zero() -> None:
    """*"No run timed out"* and *"timeout cannot happen"* are different claims."""
    card = _card(
        repair_eval.RepairRow(
            fixture_id="a",
            clean_control=False,
            trace=_trace(failed=(1, 1), termination=TerminationReason.CAP),
        )
    )

    assert card.terminations == {
        "all_pass": 0,
        "cap": 1,
        "timeout": 0,
        "aborted": 0,
    }
    assert "all_pass=0" in card.summary_text()


def test_the_whole_trace_travels_on_the_card() -> None:
    """`E9`'s harness half: a trace nobody can read is evidence of nothing."""
    row = repair_eval.RepairRow(
        fixture_id="a",
        clean_control=False,
        trace=_trace(failed=(2, 1, 0), termination=TerminationReason.ALL_PASS),
    )
    data = json.loads(_card(row).full_json())

    iterations = data["rows"][0]["trace"]["iterations"]
    assert [it["failed"] for it in iterations] == [2, 1, 0]
    assert data["rows"][0]["trace"]["termination"] == "all_pass"


def test_the_comparable_projection_drops_every_clock_it_holds() -> None:
    """`0091` decision 4's basis, reaching **inside** the nested trace.

    `VerifyCard` had one `seconds` per row to exclude. This card has three
    depths of them -- the row's, the trace's and each iteration's -- and a
    projection that dropped only the outermost would compare two runs by
    numbers that cannot agree.
    """
    row = repair_eval.RepairRow(
        fixture_id="a",
        clean_control=False,
        seconds=12.5,
        trace=_trace(failed=(1, 0), termination=TerminationReason.ALL_PASS),
    )
    canonical = json.loads(_card(row).canonical_json())

    assert "seconds" not in canonical["rows"][0]
    assert "seconds" not in canonical["rows"][0]["trace"]
    for iteration in canonical["rows"][0]["trace"]["iterations"]:
        assert "seconds" not in iteration
    assert "mode" not in canonical["header"]


def test_the_card_stamps_what_the_loop_was_configured_with() -> None:
    """A card read without them cannot tell a `cap` at 3 from a `cap` at 0."""
    text = _card(
        repair_eval.RepairRow(fixture_id="a", clean_control=False)
    ).summary_text()

    assert "iteration cap   : 3" in text
    assert "deadline        : 900s" in text
    assert "prompt          : repair_st version 1" in text


# --------------------------------------------------------------------------
# 2b. The cap (`--max-iterations`), `P13-L`'s two arms expressed as a flag
# --------------------------------------------------------------------------


def test_the_cap_is_reachable_from_the_command_line_and_defaults_to_none() -> None:
    """`None`, never a number: absent, the ENVIRONMENT still decides.

    A default of 3 here would silently take the decision away from
    `resolve_max_iterations()` for every caller that never asked about the cap.
    """
    assert parse_args(["repair"]).max_iterations is None
    assert parse_args(["repair", "--max-iterations", "0"]).max_iterations == 0
    assert parse_args(["repair", "--max-iterations", "3"]).max_iterations == 3


def test_zero_is_a_value_and_not_an_absence() -> None:
    """`0105` decision 4's whole point, and the one `if not` would destroy.

    Cap 0 IS the loop-off arm -- verify once and never repair. Resolved with a
    falsy test rather than an `is None` test, `--max-iterations 0` would fall
    through to the environment and the loop-off card would be a loop-on card
    wearing a loop-off command line.
    """
    parsed = parse_args(["repair", "--max-iterations", "0"])
    assert parsed.max_iterations == 0
    assert parsed.max_iterations is not None
    resolved = (
        repair_coordinator.resolve_max_iterations()
        if parsed.max_iterations is None
        else parsed.max_iterations
    )
    assert resolved == 0


def test_the_flag_beats_the_environment_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The override, asserted in BOTH directions from one environment.

    With the environment saying 3, the flag saying 0 must win; with the flag
    absent, the environment must still be what decides. One test, because the
    claim is a relation between the two and not two independent facts.
    """
    monkeypatch.setenv("AUTOMATIONAI_REPAIR_MAX_ITERATIONS", "3")
    assert repair_coordinator.resolve_max_iterations() == 3

    def resolve(argv: list[str]) -> int:
        parsed = parse_args(argv)
        return (
            repair_coordinator.resolve_max_iterations()
            if parsed.max_iterations is None
            else parsed.max_iterations
        )

    assert resolve(["repair", "--max-iterations", "0"]) == 0
    assert resolve(["repair"]) == 3


@pytest.mark.parametrize("bad", ["-1", "-3", "notanumber", "3.5"])
def test_a_bad_cap_is_refused_and_never_silently_defaulted(bad: str) -> None:
    """Refused at the command line, not absorbed.

    `resolve_max_iterations()` falls back to the default on a negative or
    unparseable ENVIRONMENT value -- right for a variable nobody typed on
    purpose, wrong for a flag somebody did. A run whose cap silently became 3
    is not the run its command line says it is, and this whole block's
    measurement is a comparison BETWEEN two caps.
    """
    if bad.lstrip("-").isdigit():
        # argparse accepts the integer; `main` is what refuses it.
        assert parse_args(["repair", "--max-iterations", bad]).max_iterations < 0
        assert asyncio.run(eval_main(["repair", "--max-iterations", bad])) == 2
    else:
        with pytest.raises(SystemExit):
            parse_args(["repair", "--max-iterations", bad])


def test_the_cap_applies_to_the_repair_mode_only() -> None:
    """`--fixture`'s refusal, for the same reason: no other mode runs the loop."""
    assert asyncio.run(eval_main(["replay", "--max-iterations", "0"])) == 2
    assert asyncio.run(eval_main(["verify", "--max-iterations", "0"])) == 2


def test_the_card_stamps_the_cap_the_run_actually_used() -> None:
    """The cap is resolved ONCE in `run_repair` and used twice.

    Read from the source rather than by running a live loop: the two uses are
    the loop's argument and the card's header, and a card stamping
    `resolve_max_iterations()` while the loop ran under the flag would report a
    configuration the run did not have. `P13-L`'s four cards are told apart by
    exactly this line.
    """
    source = (REPO_ROOT / "backend" / "eval" / "__main__.py").read_text(
        encoding="utf-8"
    )
    body = source[source.index("async def run_repair(") :]
    body = body[: body.index("def parse_args(")]
    assert body.count("max_iterations=cap") == 2
    assert "max_iterations=resolve_max_iterations()" not in body


# --------------------------------------------------------------------------
# 2c. Accept-when 2: the span re-reader, and the proof it can FAIL
# --------------------------------------------------------------------------
#
# `0081` decision 5's second acceptance criterion, `P13-L`'s `E6`. The number
# this publishes is worthless if the check cannot fail, so the failing cases
# are pinned here beside the passing one -- three distinct ways to be wrong,
# each a real failure mode rather than a mutation chosen to be caught.

_PRODUCED = "line one\nline two\nline three\nline four"

_INTACT = RepairFailure(
    req_id="REQ-001",
    requirement="r",
    file="F.TcPOU",
    start_line=2,
    end_line=3,
    notes="n",
    snippet="line two\nline three",
)


def _trace_of(*failures: RepairFailure) -> RepairTrace:
    return RepairTrace(
        job_id="neg",
        termination=TerminationReason.CAP,
        iterations=(
            RepairIteration(index=0, answer_summary="s", failures=tuple(failures)),
        ),
    )


_CONTAINERS = [(ContainerText(file="F.TcPOU", text=_PRODUCED),)]


def test_a_span_that_reads_back_is_counted() -> None:
    """The passing case, and the count is what is published."""
    result = repair_eval.check_trace_spans("row", _trace_of(_INTACT), _CONTAINERS)

    assert result.total == 1
    assert result.failed == []


@pytest.mark.parametrize(
    ("name", "update"),
    [
        ("one byte corrupted in the snippet", {"snippet": "line twp\nline three"}),
        ("snippet intact, span aimed elsewhere", {"start_line": 1, "end_line": 1}),
        ("span past the end of the produced text", {"start_line": 9, "end_line": 12}),
        ("a file this iteration never produced", {"file": "Other.TcPOU"}),
    ],
)
def test_the_span_check_fails_on_each_way_of_being_wrong(
    name: str, update: dict[str, object]
) -> None:
    """A check that cannot fail is not a check.

    Each case is a real failure mode of a trace: a snippet that does not match
    the bytes, a span pointing at the wrong lines, a span running off the end,
    and a claim about a file the iteration did not produce. `E6`'s negative
    control is this parametrisation, run on every CI run rather than once.
    """
    result = repair_eval.check_trace_spans(
        "row", _trace_of(_INTACT.model_copy(update=update)), _CONTAINERS
    )

    assert result.total == 1
    assert len(result.failed) == 1, name
    assert result.failed[0].detail


def test_the_line_reader_refuses_a_range_it_cannot_address() -> None:
    """Refused, never truncated.

    Python would happily slice past the end and return something shorter, and
    a short window is exactly what would make a wrong span look right.
    """
    assert repair_eval.reread_lines(_PRODUCED, 2, 3) == "line two\nline three"
    assert repair_eval.reread_lines(_PRODUCED, 1, 4) == _PRODUCED

    for start, end in ((0, 2), (2, 9), (3, 2)):
        with pytest.raises(IndexError):
            repair_eval.reread_lines(_PRODUCED, start, end)


def test_an_iteration_with_no_captured_text_is_a_miss_not_a_skip() -> None:
    """The silent cap, closed. A span nothing could check is not a span that passed."""
    result = repair_eval.check_trace_spans("row", _trace_of(_INTACT), [])

    assert result.total == 1
    assert len(result.failed) == 1
    assert "no produced text was captured" in result.failed[0].detail


# --------------------------------------------------------------------------
# 3. The guard the harness puts on itself
# --------------------------------------------------------------------------


def test_the_harness_writes_nothing_under_the_data_directory() -> None:
    """The product's trace store is the fifth producer; this is not a sixth.

    Asserted as an absence over the module's source, which is the only form
    this claim can take: `resolve_data_dir` is what every producer in the
    product reaches through, so a harness that never names it cannot write
    there by accident.
    """
    imports = _imports_of(REPO_ROOT / "backend" / "eval" / "repair.py")
    assert "backend.app.jobs" not in imports
    assert "backend.app.repair.store" not in imports


def test_the_harness_edits_nothing_it_measures() -> None:
    """It imports the product's loop; it does not reimplement any of it."""
    imports = _imports_of(REPO_ROOT / "backend" / "eval" / "repair.py")
    assert "backend.app.repair.coordinator" in imports
    # The apply-and-normalise step is the harness's one shared helper with the
    # verification card, split out additively at this block rather than copied:
    # the apply gate is reached through it, never imported here.
    assert "backend.eval.verification" in imports
    assert "backend.app.apply" not in imports


def _imports_of(path: Path) -> set[str]:
    """Every module this file imports, read from the AST.

    From the syntax tree rather than by searching the text, because every name
    this test is about also appears in the module's prose -- and a grep that
    matched a docstring would fail for a reason that has nothing to do with
    what the module does.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
        elif isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
    return found
