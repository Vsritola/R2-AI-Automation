"""The seeded-defect fixtures, and the ground truth `P13-F` will be scored on.

Block `P13-D`, decision `0092` decisions 2, 3, 4, 5 and 9.

Four properties are pinned here, and each because losing it quietly would make
`P13-F`'s number mean something other than what it claims:

1. **Every planted defect reaches `round_trip`.** That is not a happy accident,
   it is the demonstration -- eight semantically wrong answers passing the whole
   mechanical bar is `0091` decision 9's prose restated as a number.
2. **Every ground-truth anchor resolves exactly once** in the container text the
   fixture actually produces, so a verifier claim can be matched to a seeded
   defect mechanically rather than by reading.
3. **The clean controls carry no defect**, because a precision measurement with
   no negative cases is not a precision measurement.
4. **A redacted card carries no path and no failure detail**, which is the only
   thing standing between a proprietary run and a pasted leak.
"""

import asyncio
import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.app.apply import apply_generated_code
from backend.app.graph.project_walk import resolve_projects_root
from backend.app.graph.store import GraphStore
from backend.app.llm.structured import parse_generated_code
from backend.eval import __main__ as eval_main
from backend.eval.defects import (
    FIXTURE_MODEL,
    HAND_AUTHORED,
    DefectFixture,
    DefectKind,
    FixtureProvider,
    LoadedFixture,
    load_fixture,
    load_fixtures,
)
from backend.eval.runner import build_store, projects_root_env
from backend.eval.scorecard import (
    REDACTED,
    Scorecard,
    ScorecardHeader,
    ScoreRow,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFECTS_DIR = REPO_ROOT / "eval" / "defects"
CORPUS = Path("testdata/project")
PROJECTS_ROOT = Path("testdata")

#: `0092` decision 4 fixed both numbers at the approval gate. They are asserted
#: rather than derived so that *removing* a fixture is as loud as adding one --
#: the drop order in the brief has a floor, and silently sliding under it is
#: exactly what this catches.
PLANTED = 8
CLEAN = 4


@pytest.fixture(scope="module")
def fixtures() -> tuple[LoadedFixture, ...]:
    return load_fixtures(DEFECTS_DIR)


@pytest.fixture(scope="module")
def indexed_store(tmp_path_factory: pytest.TempPathFactory) -> Iterator[GraphStore]:
    """One ingest for the whole module. Twelve fixtures, one corpus."""
    scratch = tmp_path_factory.mktemp("defect-store")
    with projects_root_env(PROJECTS_ROOT):
        store = asyncio.run(build_store(scratch / "graph.db", CORPUS))
        try:
            yield store
        finally:
            # Explicit: a sqlite3 handle left open kills directory teardown on
            # Windows, and `with conn` manages transactions, not closure.
            store.close()


def produced_text(item: LoadedFixture, store: GraphStore, workspace: Path) -> str:
    """Every container this fixture produces, decoded and concatenated.

    Drives the **product's** apply path, so the text searched for an anchor is
    the text the product would really have written -- not the `.st` file and
    not the original corpus container. `0092` decision 3 turns on that
    distinction: a substring unique inside a four-line `.st` file can easily
    occur twice inside the full XML container.
    """
    answer = parse_generated_code(item.reply)
    with projects_root_env(PROJECTS_ROOT):
        result = apply_generated_code(
            answer,
            store=store,
            project=item.fixture.project,
            projects_root=resolve_projects_root(),
            workspace=workspace,
        )
    return "".join(
        container.result.content.decode("utf-8") for container in result.containers
    )


# --- 1. the set is the set that was authorised ------------------------------


def test_the_committed_set_is_eight_planted_and_four_clean(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    planted = [item for item in fixtures if not item.fixture.is_clean_control]
    clean = [item for item in fixtures if item.fixture.is_clean_control]
    assert len(planted) == PLANTED, "0092 decision 4 authorised eight planted"
    assert len(clean) == CLEAN, "0092 decision 4 authorised four clean controls"
    assert len({item.id for item in fixtures}) == PLANTED + CLEAN


def test_every_defect_kind_in_the_taxonomy_has_exactly_one_fixture(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """`0092` decision 4's table, asserted rather than described.

    One fixture per kind, and every kind covered: a taxonomy member with no
    fixture is a class `P13-F` will never be scored on, and two fixtures of one
    kind would weight the recall measurement toward it without saying so.
    """
    kinds = [
        defect.kind
        for item in fixtures
        for defect in item.fixture.defects
    ]
    assert sorted(kinds) == sorted(DefectKind)
    assert len(kinds) == len(set(kinds)) == len(DefectKind)


def test_every_fixture_declares_itself_hand_authored(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """A synthesised reply must never be mistakable for a recorded one."""
    for item in fixtures:
        assert item.fixture.origin == HAND_AUTHORED, item.id


def test_the_fixture_set_is_not_the_task_set() -> None:
    """`eval/defects/` and `eval/tasks/` stay disjoint, by id.

    They are scored by different providers and mean different things -- a task
    is a real recorded reply, a fixture is a hand-authored one -- so a shared
    id would make two scorecard rows that look comparable and are not.
    """
    from backend.eval.task import load_tasks

    task_ids = {task.id for task in load_tasks(REPO_ROOT / "eval" / "tasks")}
    fixture_ids = {item.id for item in load_fixtures(DEFECTS_DIR)}
    assert task_ids.isdisjoint(fixture_ids)


# --- 2. the mechanical bar, and why the fixtures clear it -------------------


def test_every_fixture_reaches_round_trip(
    fixtures: tuple[LoadedFixture, ...], indexed_store: GraphStore, tmp_path: Path
) -> None:
    """`E4`. Eight planted defects pass, and that IS the finding.

    A card showing eight semantically wrong answers all reaching `round_trip`
    is the measured form of "mechanical correctness is not semantic
    correctness" (`0091` decision 9). If this ever goes red, either a plant is
    wrong or the apply path has really refused something -- both are recorded,
    neither is fixed by dropping the fixture (`0092` decision 4).
    """
    for item in fixtures:
        text = produced_text(item, indexed_store, tmp_path / "ws" / item.id)
        assert text, item.id


def test_the_committed_defect_card_shows_every_fixture_passing() -> None:
    """The artifact, not the run: the card on disk is the one that was quoted.

    Scored separately from the test above because the *card* is what a reader
    is handed, and a card that drifted from the fixtures it names would make
    every number in the evidence file describe a set that no longer exists.
    """
    card = Scorecard.model_validate_json(
        (
            REPO_ROOT / "eval" / "scorecards" / "defects-mechanical-v1.json"
        ).read_text(encoding="utf-8")
    )
    assert card.header.model == FIXTURE_MODEL
    assert card.header.resolved_from == {}, "a fixture run resolves no layer"
    assert len(card.rows) == PLANTED + CLEAN
    assert card.passed == len(card.rows)
    committed = {item.id for item in load_fixtures(DEFECTS_DIR)}
    assert {row.task_id for row in card.rows} == committed


# --- 3. the ground truth resolves ------------------------------------------


def test_every_anchor_resolves_exactly_once(
    fixtures: tuple[LoadedFixture, ...], indexed_store: GraphStore, tmp_path: Path
) -> None:
    """`E5`, and the property `P13-F`'s matching rests on (`0092` decision 3).

    Exactly once, not at least once. An anchor occurring twice cannot say
    *which* occurrence the seeded defect is, so a verifier claim citing one of
    them could not be scored right or wrong without a human deciding.
    """
    for item in fixtures:
        if item.fixture.is_clean_control:
            continue
        text = produced_text(item, indexed_store, tmp_path / "anchors" / item.id)
        for defect in item.fixture.defects:
            assert text.count(defect.anchor) == 1, (
                f"{item.id}: anchor {defect.anchor!r} occurs "
                f"{text.count(defect.anchor)} time(s) in the produced container"
            )


def test_no_anchor_spans_a_line_ending(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """An anchor must be single-line, and this is why.

    `testdata/**` is `-text` and checked out CRLF, while a fixture's `.st` file
    is `-text` and LF. The produced container carries the container's own line
    ending, so a multi-line anchor would match on one line-ending convention
    and silently miss on the other -- and a silent miss here reads exactly like
    a defect that was never planted.
    """
    for item in fixtures:
        for defect in item.fixture.defects:
            assert "\n" not in defect.anchor, item.id
            assert "\r" not in defect.anchor, item.id


def test_every_planted_defect_explains_itself(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """The anchor is for a machine; the explanation is for a person.

    Pinned because an explanation is the only part of the ground truth a
    reviewer can check, and an empty one would make the fixture unreviewable
    while leaving every mechanical assertion green.
    """
    for item in fixtures:
        for defect in item.fixture.defects:
            assert len(defect.explanation) > 80, item.id


# --- 4. the clean controls -------------------------------------------------


def test_clean_controls_carry_no_defect(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """`E6`. Without negative cases, precision cannot be measured at all.

    A verifier that flagged every fixture would score 100% recall and would be
    useless; these four are how that verifier is caught.
    """
    clean = [item for item in fixtures if item.fixture.is_clean_control]
    assert len(clean) == CLEAN
    for item in clean:
        assert item.fixture.defects == ()
        assert item.id.startswith("clean-"), (
            "a clean control names itself in its id, so a reader scanning the "
            "directory can see the negative cases without opening a file"
        )


def test_clean_controls_still_reach_round_trip(
    fixtures: tuple[LoadedFixture, ...], indexed_store: GraphStore, tmp_path: Path
) -> None:
    """A clean control that could not apply would be a broken negative case."""
    for item in fixtures:
        if not item.fixture.is_clean_control:
            continue
        assert produced_text(item, indexed_store, tmp_path / "clean" / item.id)


# --- 5. the format refuses what it should ----------------------------------


def test_an_unknown_field_is_refused(tmp_path: Path) -> None:
    """`extra="forbid"` is the point of the format, exactly as for `EvalTask`."""
    with pytest.raises(ValidationError):
        DefectFixture.model_validate(
            {
                "id": "x",
                "prompt": "p",
                "project": "P",
                "summary": "s",
                "edits": [
                    {
                        "member_path": "M",
                        "block_kind": "implementation",
                        "source": "m.st",
                        "rationale": "r",
                    }
                ],
                "severity": "high",
            }
        )


def test_a_fixture_may_not_claim_to_be_a_recording() -> None:
    with pytest.raises(ValidationError):
        DefectFixture.model_validate(
            {
                "id": "x",
                "origin": "recorded",
                "prompt": "p",
                "project": "P",
                "summary": "s",
                "edits": [
                    {
                        "member_path": "M",
                        "block_kind": "implementation",
                        "source": "m.st",
                        "rationale": "r",
                    }
                ],
            }
        )


def test_the_directory_name_must_match_the_id(tmp_path: Path) -> None:
    """The id keys the scorecard row; the directory is how a reader finds it."""
    directory = tmp_path / "not-the-id"
    directory.mkdir()
    (directory / "m.st").write_text("F_Clamp := rValue;\n", encoding="utf-8")
    (directory / "fixture.json").write_text(
        json.dumps(
            {
                "id": "some-other-id",
                "prompt": "p",
                "project": "PlantLine_PLC",
                "summary": "s",
                "edits": [
                    {
                        "member_path": "F_Clamp",
                        "block_kind": "implementation",
                        "source": "m.st",
                        "rationale": "r",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="must agree"):
        load_fixture(directory)


def test_an_empty_fixture_root_is_an_error_not_an_empty_run(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        load_fixtures(tmp_path)


# --- 6. the fixture provider -----------------------------------------------


def test_the_fixture_provider_answers_any_prompt_and_counts(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """It cannot miss, and that is what keeps it out of `0091` decision 3.

    A provider that answers unconditionally cannot silently stand in for one
    that misses -- so adding it is not a way around "a replay miss raises and
    never falls back to a live call".
    """
    provider = FixtureProvider(fixtures[0].reply)
    assert provider.calls == 0
    first = asyncio.run(provider.complete("anything", system="at all"))
    second = asyncio.run(provider.complete("something else entirely"))
    assert first == second == fixtures[0].reply
    assert provider.calls == 2
    assert provider.replies == (fixtures[0].reply, fixtures[0].reply)


def test_a_synthesised_reply_is_fenced_and_validates(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """Fenced, because that is the shape every real reply in the set has.

    A bare object would be parsed by `extract_json_object`'s first candidate
    and would leave the fence branch -- the branch every recorded reply takes --
    unexercised by the fixtures.
    """
    for item in fixtures:
        assert item.reply.startswith("```json\n")
        answer = parse_generated_code(item.reply)
        assert answer.schema_version == 1
        assert len(answer.edits) == len(item.fixture.edits)
        assert answer.summary == item.fixture.summary


def test_a_synthesised_reply_carries_no_carriage_return(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """The second of the two guards on the same property (`0092` decision 2).

    `.gitattributes` keeps git from translating the `.st` files; this keeps a
    checkout that somehow translated them anyway from producing a different
    reply -- and therefore a different anchor result -- on one runner than on
    the other.
    """
    for item in fixtures:
        assert "\r" not in item.reply, item.id


# --- 7. redaction ----------------------------------------------------------


def sample_card() -> Scorecard:
    """A card carrying every field redaction has to reach."""
    return Scorecard(
        header=ScorecardHeader(
            mode="live",
            prompt_id="generate_st",
            prompt_version=1,
            provider_kind="anthropic_cli",
            model="claude-opus-5",
            corpus="D:/Plant/CustomerLine/CustomerLine_PLC",
            projects_root="D:/Plant",
        ),
        rows=(
            ScoreRow(
                task_id="a-task",
                passed=False,
                detail="round trip failed for CustomerLine/Secret_FB.TcPOU",
            ),
            ScoreRow(task_id="another-task", passed=True),
        ),
    )


def test_redaction_removes_every_path_and_every_detail() -> None:
    """`E10`'s companion: the leak this exists to stop, asserted by absence.

    Checked by substring over both renderings rather than field by field, so a
    field added later that carries a path fails here instead of shipping.
    """
    card = sample_card()
    redacted = card.redacted()
    for rendering in (redacted.full_json(), redacted.summary_text()):
        for secret in (
            "D:/Plant",
            "CustomerLine",
            "Secret_FB",
            "round trip failed for",
        ):
            assert secret not in rendering, secret
    assert redacted.header.corpus == REDACTED
    assert redacted.header.projects_root == REDACTED
    assert redacted.rows[0].detail == REDACTED


def test_redaction_keeps_the_numbers_that_make_a_report_a_report() -> None:
    card = sample_card()
    redacted = card.redacted()
    assert redacted.passed == card.passed
    assert redacted.pass_rate == card.pass_rate
    assert [row.task_id for row in redacted.rows] == [
        row.task_id for row in card.rows
    ]
    assert redacted.header.prompt_version == card.header.prompt_version
    assert redacted.header.model == card.header.model


def test_a_redacted_card_says_that_it_is_redacted() -> None:
    """A stripped report that does not admit it invites the wrong reading."""
    text = sample_card().redacted().summary_text()
    assert "REDACTED RENDERING" in text
    assert "MECHANICAL CORRECTNESS ONLY" in text, "both statements survive"


def test_redaction_does_not_invent_a_detail_where_there_was_none() -> None:
    """An empty `detail` stays empty rather than becoming `<redacted>`.

    Otherwise every passing row would look as though it had had something
    suppressed, and a reader would conclude the run failed twelve times.
    """
    assert sample_card().redacted().rows[1].detail == ""


def test_redaction_leaves_the_original_card_alone() -> None:
    """It returns a copy. The unredacted card stays on the machine intact."""
    card = sample_card()
    before = card.full_json()
    card.redacted()
    assert card.full_json() == before


# --- the flag refuses where the redaction cannot happen (`P15R-J`, `P15H-02`) -


@pytest.mark.parametrize(
    "mode",
    ["extract", "formalize", "verify", "repair", "task-extract", "task-repair"],
)
def test_redact_is_refused_on_a_mode_that_cannot_redact(
    mode: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """`--redact` on a mode with no `redacted()` returns 2, before any run.

    Until `P15R-J` the flag was accepted by every mode and silently did
    nothing in these six -- the run most likely to carry a customer's failure
    text wrote an unredacted card while the operator believed they had asked
    for the pasteable form. The refusal follows the validation block's own
    idiom: stderr sentence, exit 2, nothing loaded and nothing spent.
    """
    assert asyncio.run(eval_main.main([mode, "--redact"])) == 2
    err = capsys.readouterr().err
    assert "--redact applies to the live, replay and defects modes only" in err


def test_the_redact_capable_modes_are_exactly_the_scorecard_three() -> None:
    """The refusal's complement is pinned, so a new mode must choose a side.

    `Scorecard.redacted()` is the only redacted rendering there is (`0092`
    decision 9), and live, replay and defects are the modes that produce a
    `Scorecard`. A mode joining `REDACT_MODES` must bring a `redacted()` with
    it; a mode left out is refused rather than silently unredacted.
    """
    assert set(eval_main.REDACT_MODES) == {"live", "replay", "defects"}


def test_redact_is_not_refused_on_a_mode_that_can_redact(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`live --redact` is stopped by the spend ceiling, never by `--redact`.

    Deliberately indirect: actually running live would spend money, so the
    accepted direction is proven by which gate fires -- the spend-ceiling
    refusal, whose message names `--limit`, not the `--redact` refusal.
    """
    assert asyncio.run(eval_main.main(["live", "--redact"])) == 2
    err = capsys.readouterr().err
    assert "authorised spend ceiling" in err
    assert "--redact applies to" not in err


def test_redact_is_accepted_and_effective_on_a_mode_that_can_redact(
    tmp_path: Path,
) -> None:
    """`defects --redact` runs for nothing and writes the redacted card.

    The pin the discrimination test above cannot be: an unconditional
    refusal -- every mode refused, the capable three included -- would
    leave the six refusal tests and the live test green, because live's
    spend gate fires first either way. This one runs a whole capable mode
    end to end (fixture provider, no network, no spend) and asserts the
    card that lands on disk is the REDACTED rendering.
    """
    out = tmp_path / "card"
    code = asyncio.run(
        eval_main.main(["defects", "--redact", "--out", str(out)])
    )
    assert code == 0
    card = Scorecard.model_validate_json(
        out.with_suffix(".json").read_text(encoding="utf-8")
    )
    assert card.header.corpus == REDACTED
    assert card.header.projects_root == REDACTED
    assert len(card.rows) == PLANTED + CLEAN
