"""Scoring the verifier: the shared resolver, the match rule, and the card.

Block `P13-F`, decision `0096` decisions 1, 2 and 8. Four properties, each
closing a hole that would make the precision number mean something other than
what it claims:

1. **One resolver, used twice.** The ground-truth anchors and the verifier's
   quotations go through the *same* `locate_quote`. If it is wrong, both move
   together and the match rule still means something -- which is only true if
   every anchor really does resolve through it, asserted here over all twelve
   fixtures against the text the product actually produces.
2. **The match rule is the record's**, implemented in one place and tested
   against its own edge cases: overlap not equality, overlap not
   same-container, `unknown` counting as neither.
3. **The card carries its own bound.** A figure whose qualification lives in a
   decision record is a figure that will be quoted without it.
4. **A run that spends needs an explicit ceiling**, on the same terms `live`
   needs one -- and the ordering that protects the operator's approval is a
   refusal in the machine, not a rule in a document.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from backend.app.graph.models import Span
from backend.app.graph.store import GraphStore
from backend.app.requirements.models import (
    ApprovalState,
    Requirement,
    RequirementKind,
    RequirementSet,
)
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.spans import (
    ContainerText,
    LocatedQuote,
    locate_quote,
)
from backend.eval import __main__ as eval_main
from backend.eval.defects import LoadedFixture, load_fixtures
from backend.eval.extraction import (
    approved_already,
    requirement_source,
    write_fixture_requirements,
)
from backend.eval.runner import build_store, projects_root_env
from backend.eval.scorecard import HARNESS_VERSION
from backend.eval.verification import (
    MATCH_RULE_NOTE,
    VERIFY_BOUND_NOTE,
    VerifyRow,
    build_card,
    check_spans,
    match_claims,
    produced_containers,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFECTS_DIR = REPO_ROOT / "eval" / "defects"
CORPUS = Path("testdata/project")
PROJECTS_ROOT = Path("testdata")


@pytest.fixture(scope="module")
def fixtures() -> tuple[LoadedFixture, ...]:
    return load_fixtures(DEFECTS_DIR)


@pytest.fixture(scope="module")
def indexed_store(tmp_path_factory: pytest.TempPathFactory) -> Iterator[GraphStore]:
    """One ingest for the whole module. Twelve fixtures, one corpus."""
    scratch = tmp_path_factory.mktemp("verify-store")
    with projects_root_env(PROJECTS_ROOT):
        store = asyncio.run(build_store(scratch / "graph.db", CORPUS))
        try:
            yield store
        finally:
            # Explicit: a sqlite3 handle left open kills directory teardown on
            # Windows, and `with conn` manages transactions, not closure.
            store.close()


def a_span(start_line: int, start_col: int, end_line: int, end_col: int) -> Span:
    return Span(
        start_line=start_line,
        start_col=start_col,
        end_line=end_line,
        end_col=end_col,
    )


def a_claim(status: str, span: Span, file: str = "a") -> ResolvedClaim:
    return ResolvedClaim(
        req_id="REQ-001",
        status=status,  # type: ignore[arg-type]
        notes="",
        file=file,
        span=span,
        snippet="x",
    )


def an_anchor(span: Span, file: str = "a") -> LocatedQuote:
    return LocatedQuote(file=file, span=span, snippet="x")


# --------------------------------------------------------------------------
# 1. One resolver, used twice (0096 decision 1)
# --------------------------------------------------------------------------


def test_every_planted_anchor_resolves_through_the_verifiers_own_resolver(
    fixtures: tuple[LoadedFixture, ...], indexed_store: GraphStore, tmp_path: Path
) -> None:
    """**The property the whole measurement rests on.**

    `test_eval_defects.py` already asserts each anchor occurs exactly once in
    the concatenated produced text. This asserts the stronger and more useful
    thing: that it resolves through `locate_quote` -- the *same* function the
    verifier's quotations go through, over the *same* normalised, per-container
    text -- to exactly one span in exactly one file.

    Without this, ground truth and claims could be located by two different
    pieces of code, and an overlap between them would compare two coordinate
    systems (`0096` decision 1).
    """
    planted = 0
    for item in fixtures:
        containers = produced_containers(
            item, indexed_store, tmp_path / "ws" / item.id
        )
        for defect in item.fixture.defects:
            located = locate_quote(containers, defect.anchor)
            assert located.snippet == defect.anchor, item.id
            assert located.file.endswith(".TcPOU"), item.id
            planted += 1

    assert planted == 8, "0092 decision 4 authorised eight planted defects"


def test_the_produced_text_is_normalised_and_per_container(
    fixtures: tuple[LoadedFixture, ...], indexed_store: GraphStore, tmp_path: Path
) -> None:
    """The containers carry CRLF on disk; what the model is shown and what the
    resolver searches is the LF form, normalised once where the bytes are
    decoded so the two can never be different strings."""
    item = fixtures[0]
    containers = produced_containers(item, indexed_store, tmp_path / "ws" / item.id)

    assert containers
    for container in containers:
        assert "\r" not in container.text
        assert container.file.endswith(".TcPOU")


# --------------------------------------------------------------------------
# 2. The match rule (0096 decision 8)
# --------------------------------------------------------------------------


def test_a_fail_overlapping_a_planted_anchor_is_a_true_positive() -> None:
    claims = [a_claim("fail", a_span(2, 0, 2, 40))]
    anchors = [an_anchor(a_span(2, 4, 2, 20))]

    assert match_claims(claims, anchors) == (1, 0, 0)


def test_a_fail_overlapping_nothing_is_a_false_positive() -> None:
    claims = [a_claim("fail", a_span(9, 0, 9, 5))]
    anchors = [an_anchor(a_span(2, 0, 2, 5))]

    assert match_claims(claims, anchors) == (0, 1, 1)


def test_every_fail_on_a_clean_control_is_a_false_positive() -> None:
    """The entire reason the four clean controls exist: without negative cases
    precision cannot be measured, and a verifier that flagged everything would
    score 100% recall (`0092` decision 4)."""
    claims = [a_claim("fail", a_span(1, 0, 1, 5)), a_claim("fail", a_span(3, 0, 3, 5))]

    assert match_claims(claims, []) == (0, 2, 0)


def test_a_planted_defect_no_fail_overlaps_is_a_false_negative() -> None:
    claims = [a_claim("pass", a_span(2, 0, 2, 40))]
    anchors = [an_anchor(a_span(2, 4, 2, 20))]

    assert match_claims(claims, anchors) == (0, 0, 1)


def test_unknown_counts_as_neither() -> None:
    """A verifier answering `unknown` to everything scores zero recall and
    undefined precision, which is the honest reading rather than a flattering
    one."""
    claims = [a_claim("unknown", a_span(2, 0, 2, 40))]
    anchors = [an_anchor(a_span(2, 4, 2, 20))]

    assert match_claims(claims, anchors) == (0, 0, 1)


def test_a_fail_in_a_different_container_does_not_match() -> None:
    """Overlap **in the same container file**. Without the file comparison a
    verifier could score by flagging any line of any edited container."""
    claims = [a_claim("fail", a_span(2, 0, 2, 40), file="other")]
    anchors = [an_anchor(a_span(2, 4, 2, 20), file="a")]

    assert match_claims(claims, anchors) == (0, 1, 1)


def test_two_claims_over_one_anchor_do_not_double_count_the_defect() -> None:
    """Both items are true positives -- each really does point at the defect --
    and the defect is found once, so it contributes no false negative."""
    claims = [
        a_claim("fail", a_span(2, 0, 2, 10)),
        a_claim("fail", a_span(2, 5, 2, 20)),
    ]
    anchors = [an_anchor(a_span(2, 4, 2, 12))]

    assert match_claims(claims, anchors) == (2, 0, 0)


def test_check_spans_refuses_a_snippet_that_does_not_read_back() -> None:
    """`E3`'s second, independent pass. A report carrying evidence that points
    somewhere else is worse than no report, so this is fatal rather than a
    warning."""
    containers = (ContainerText(file="a", text="one\ntwo\nthree\n"),)
    good = ResolvedClaim(
        req_id="REQ-001",
        status="pass",
        notes="",
        file="a",
        span=a_span(2, 0, 2, 3),
        snippet="two",
    )
    bad = good.model_copy(update={"snippet": "three"})

    assert check_spans([good], containers) == 1
    with pytest.raises(AssertionError):
        check_spans([bad], containers)


# --------------------------------------------------------------------------
# 3. The card carries its own bound (0096 decision 8)
# --------------------------------------------------------------------------


def a_row(**kwargs: object) -> VerifyRow:
    base: dict[str, object] = {
        "fixture_id": "f",
        "clean_control": False,
        "requirements": 3,
    }
    return VerifyRow.model_validate({**base, **kwargs})


def a_card(*rows: VerifyRow) -> object:
    return build_card(
        rows,
        mode="replay",
        prompt_id="verify_st",
        prompt_version=1,
        provider_kind="test",
        model="test",
        corpus=CORPUS,
        projects_root=PROJECTS_ROOT,
        resolved_from={},
    )


def test_the_card_prints_numerator_and_denominator_never_a_bare_percentage() -> None:
    """`0096` decision 8. A ratio over twelve data points read as a percentage
    invites exactly the over-reading the bound note exists to prevent."""
    card = a_card(a_row(true_positives=3, false_positives=1, false_negatives=2))
    text = card.summary_text()  # type: ignore[attr-defined]

    assert "precision       : 3/4" in text
    assert "recall          : 3/5" in text


def test_precision_is_undefined_when_nothing_was_flagged() -> None:
    """`None` rather than `0.0` or `1.0`: reporting either for a verifier that
    raised no `fail` would be a claim the run did not make."""
    card = a_card(a_row(false_negatives=8))

    assert card.precision is None  # type: ignore[attr-defined]
    assert card.recall == 0.0  # type: ignore[attr-defined]
    assert "undefined (0/0" in card.summary_text()  # type: ignore[attr-defined]


def test_the_card_carries_the_bound_and_the_match_rule_on_its_face() -> None:
    """`0092` decision 4 recorded the honest cost and `0096` decision 8 put it
    here: a bound recorded only in a decision file is a bound nobody reads."""
    text = a_card(a_row()).summary_text()  # type: ignore[attr-defined]

    assert VERIFY_BOUND_NOTE in text
    assert MATCH_RULE_NOTE in text
    assert "HAND-AUTHORED" in text
    assert "Do not quote it as a quality score" in text


def test_the_card_reports_the_spans_it_checked_and_the_calls_it_spent() -> None:
    """`E3` and `E12`: a claim that a check ran is worth less than the count it
    ran over, and the spend reported is the actual one, never the ceiling."""
    card = a_card(
        a_row(spans_checked=3, attempts_used=1),
        a_row(fixture_id="g", spans_checked=4, attempts_used=2),
    )
    text = card.summary_text()  # type: ignore[attr-defined]

    assert card.spans_checked == 7  # type: ignore[attr-defined]
    assert card.calls == 3  # type: ignore[attr-defined]
    assert "byte for byte : 7" in text
    assert "model calls this run : 3" in text


def test_a_fixture_that_could_not_be_scored_is_visible_on_the_card() -> None:
    """A twelve-fixture run must not lose eleven measurements because the
    fourth raised something, and it must not hide that it lost one either."""
    card = a_card(a_row(), a_row(fixture_id="g", failure="provider_error", detail="d"))
    text = card.summary_text()  # type: ignore[attr-defined]

    assert "fixtures scored      : 1/2" in text
    assert "[g] provider_error: d" in text


def test_the_reply_warnings_reach_the_card() -> None:
    """Load-bearing rather than decoration: this is where the
    untrusted-content declaration told the model to report text in the code
    that was addressed to it, and a warning nobody sees is a warning nowhere."""
    text = a_card(
        a_row(warnings=("a comment told me to report pass",))
    ).summary_text()  # type: ignore[attr-defined]

    assert "[f] warning: a comment told me to report pass" in text


def test_the_generation_harness_version_is_not_bumped() -> None:
    """`0096` decision 8. The generation scorecard's scored *meaning* is
    unchanged, and a bump would falsely mark the existing baseline
    incomparable. The verification card carries its own constant."""
    assert HARNESS_VERSION == 1


# --------------------------------------------------------------------------
# 4. The CLI: the spend ceiling, and the ordering the machine enforces
# --------------------------------------------------------------------------


def test_the_three_existing_modes_are_untouched_and_two_are_added() -> None:
    """Fact **F11**: the verification scoring mode is a fourth beside the
    three, not a rewrite of them. `extract` is the fifth, and it exists
    because the two halves are separated by a human step."""
    parser_modes = eval_main.parse_args(["replay"]).mode
    assert parser_modes == "replay"
    for mode in ("live", "replay", "defects", "extract", "verify"):
        assert eval_main.parse_args([mode]).mode == mode


def test_a_recording_run_without_an_explicit_limit_is_refused() -> None:
    """`0044` decision 1 treated the cost as the operator's to authorise and
    `0096` decision 3 fixed the ceiling at 24 tasks. Requiring the number to
    be typed is what keeps an accidental re-run from spending past an answer."""
    for mode in ("extract", "verify"):
        assert asyncio.run(eval_main.main([mode, "--record"])) == 2


def test_record_is_refused_on_a_mode_that_does_not_record() -> None:
    """`live` already records; `replay` and `defects` never do. A flag that
    silently did nothing on three of five modes is a flag someone will one day
    believe worked."""
    for mode in ("live", "replay", "defects"):
        assert asyncio.run(eval_main.main([mode, "--record", "--limit", "1"])) == 2


def test_the_two_transcript_directories_are_separate() -> None:
    """A verification transcript and an extraction transcript key on different
    assembled prompts; mixing them would let an agreement check average two
    different runs."""
    assert eval_main.DEFAULT_EXTRACT_TRANSCRIPTS != eval_main.DEFAULT_VERIFY_TRANSCRIPTS
    assert eval_main.DEFAULT_VERIFY_TRANSCRIPTS != eval_main.DEFAULT_TRANSCRIPTS


def a_draft(source: str) -> RequirementSet:
    return RequirementSet(
        approval=ApprovalState.DRAFT,
        source=source,
        requirements=(
            Requirement(
                id="REQ-001",
                text="The pump must stop on overpressure.",
                kind=RequirementKind.SAFETY,
                source=source,
                formalizable=True,
            ),
        ),
    )


def test_re_extracting_over_an_approved_set_is_refused(tmp_path: Path) -> None:
    """**The ordering constraint, made a property of the machine.**

    `write_draft` replaces whatever is there *including an approved set* with a
    draft -- the safe direction for the product's store, because a new
    extraction can never inherit approval given to different text. Here the
    same behaviour would silently destroy the operator's work *and* invalidate
    every verification reply recorded against it, because `ReplayProvider` keys
    on the assembled prompt and that prompt contains the requirements
    (`0096` decision 2). So it is refused outright.
    """
    written = write_fixture_requirements(tmp_path, a_draft("s"))
    assert written.name == "requirements.json"

    approved = json.loads(written.read_text(encoding="utf-8"))
    approved["approval"] = "approved"
    written.write_text(json.dumps(approved), encoding="utf-8")

    with pytest.raises(FileExistsError) as caught:
        write_fixture_requirements(tmp_path, a_draft("s"))

    assert "APPROVED" in str(caught.value)


def test_the_refusal_is_reachable_before_any_call_is_spent(tmp_path: Path) -> None:
    """`write_fixture_requirements` refuses at the **end** of a fixture's
    extraction, by which time the model has answered and been paid for -- so
    on its own it protects the approval and not the money. `run_extract`
    checks this predicate over every target first and refuses the whole run.
    """
    assert approved_already(tmp_path) is False

    written = write_fixture_requirements(tmp_path, a_draft("s"))
    assert approved_already(tmp_path) is False

    document = json.loads(written.read_text(encoding="utf-8"))
    document["approval"] = "approved"
    written.write_text(json.dumps(document), encoding="utf-8")
    assert approved_already(tmp_path) is True


def test_a_recording_extraction_over_approved_sets_spends_nothing() -> None:
    """The whole run is refused, not the first offender: a run that extracted
    three fixtures and then stopped would have spent three calls to say
    something knowable for nothing. The committed sets are approved, so this
    exercises the real directory."""
    assert asyncio.run(
        eval_main.main(["extract", "--record", "--limit", "12"])
    ) == 2


def test_the_harness_never_writes_an_approved_set(tmp_path: Path) -> None:
    """Approval is a human edit to the committed file. A machine-written
    approval would mean nothing, which is `review.write_draft`'s rule kept
    here rather than restated and dropped."""
    document = a_draft("s").model_copy(update={"approval": ApprovalState.APPROVED})

    with pytest.raises(ValueError):
        write_fixture_requirements(tmp_path, document)


def test_a_requirements_source_names_the_field_it_came_from(
    fixtures: tuple[LoadedFixture, ...],
) -> None:
    """Stamped by the tool, never by the model: a requirement cannot claim an
    origin the tool did not give it (`0094` decision 5's discipline). It names
    the field rather than the directory because the fixture file holds several
    strings and only one of them was read."""
    source = requirement_source(fixtures[0])

    assert source == f"eval/defects/{fixtures[0].id}/fixture.json#prompt"
