"""The prover seam in the harness: the two scoring rules and the engine guard.

Block `P14-J`, decision `0117` decisions 6 and 9, and `0118` decision 2. Five
properties, each closing a hole that would make the prover-on card mean
something other than what it claims:

1. **The primary rule did not move.** `0117` decision 6 extends `0096`
   decision 8 by adding a second number beside it, never by narrowing the
   first. Applied to items rather than claims, it has to give the same answer
   on the same data -- which is what keeps the prover-on card comparable with
   `verify-precision-v1` row for row.
2. **The second rule only ever differs on an ENGINE-produced item.** If it
   could differ on an agent-produced one, a disagreement between the two
   numbers would stop being a fact about the engine's rows and start being a
   fact about the scoring drifting everywhere at once.
3. **The harness's POU walk agrees with the product's.** `pou_at` is five
   lines of arithmetic deliberately not imported from
   `engine._pou_at` -- reaching into a private across a package boundary is a
   dependency nothing declares and nothing would catch breaking. This is what
   makes the copy safe rather than merely small.
4. **`unverifiable` counts as neither**, exactly as `unknown` does. It is the
   fourth status and it only exists on a merged item (`0109` decision 5), so
   nothing before this block had to decide what it scores as.
5. **A prover-on run with no engine is refused, not run.** `EngineUnavailable`
   is a *reported* path (`0109` decision 8), so a prover-on run whose engine
   does not resolve degrades silently to prover-off and the card says nothing
   about it -- `P14-J`'s Method step 2 calls that the worst available outcome.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Literal

import pytest

from backend.app.graph.models import Span
from backend.app.routes.verify import (
    VerificationEvidence,
    VerificationItem,
    VerificationSpan,
)
from backend.app.verification.engine import _pou_at
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.spans import ContainerText, LocatedQuote, locate_quote
from backend.eval import __main__ as eval_main
from backend.eval.verification import (
    anchor_pous,
    match_claims,
    match_items,
    match_items_by_pou,
    pou_at,
)

FILE = "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Conveyor.TcPOU"


def span(start: int, end: int) -> Span:
    return Span(start_line=start, start_col=1, end_line=end, end_col=40)


def item(
    req_id: str,
    status: Literal["pass", "fail", "unknown", "unverifiable"],
    *,
    start: int = 1,
    end: int = 1,
    producer: Literal["agent", "engine"] = "agent",
    file: str = FILE,
) -> VerificationItem:
    return VerificationItem(
        req_id=req_id,
        status=status,
        evidence=(
            VerificationEvidence(
                file=file,
                span=VerificationSpan(
                    start_line=start, start_col=1, end_line=end, end_col=40
                ),
                snippet="x",
            ),
        ),
        notes="",
        producer=producer,
    )


def claim(
    req_id: str,
    status: Literal["pass", "fail", "unknown"],
    *,
    start: int = 1,
    end: int = 1,
) -> ResolvedClaim:
    return ResolvedClaim(
        req_id=req_id,
        status=status,
        file=FILE,
        span=span(start, end),
        snippet="x",
        notes="",
    )


def anchor(start: int, end: int, *, file: str = FILE) -> LocatedQuote:
    return LocatedQuote(file=file, span=span(start, end), snippet="x")


# --- 1. the primary rule did not move --------------------------------------


def test_the_primary_rule_gives_claims_and_items_the_same_answer() -> None:
    """`0117` decision 6: `0096` decision 8 is EXTENDED, never narrowed."""
    anchors = (anchor(10, 12), anchor(50, 52))
    claims = (
        claim("REQ-001", "fail", start=9, end=11),
        claim("REQ-002", "pass", start=50, end=52),
        claim("REQ-003", "fail", start=90, end=92),
    )
    items = tuple(
        item(c.req_id, c.status, start=c.span.start_line, end=c.span.end_line)
        for c in claims
    )
    assert match_items(items, anchors) == match_claims(claims, anchors)
    # And it is the answer the rule actually requires: one overlapping fail,
    # one fail overlapping nothing, one anchor nobody flagged.
    assert match_items(items, anchors) == (1, 1, 1)


def test_unverifiable_counts_as_neither() -> None:
    """The fourth status, which only a merged item can carry (`0109` D5)."""
    anchors = (anchor(10, 12),)
    assert match_items((item("REQ-001", "unverifiable", start=10, end=12),), anchors) == (
        0,
        0,
        1,
    )
    # Exactly what `unknown` scores, which is the rule this inherits.
    assert match_items((item("REQ-001", "unknown", start=10, end=12),), anchors) == (
        0,
        0,
        1,
    )


def test_a_fail_on_a_clean_control_is_a_false_positive() -> None:
    """No anchors at all: every `fail` is a false positive, which is the whole
    reason the four clean controls exist (`0096` decision 8)."""
    assert match_items((item("REQ-001", "fail"),), ()) == (0, 1, 0)


# --- 2. the second rule differs only on an engine-produced item -------------


def test_the_second_rule_credits_an_engine_fail_by_its_modelled_pou() -> None:
    """`0117` decision 6. The engine's item is located wherever the AGENT quoted.

    Here the agent quoted line 900 -- nowhere near the planted anchor at
    10-12 -- so the overlap rule scores the engine's refutation as a miss AND
    as a false positive. The POU rule credits it, because the anchor sits in
    the POU the engine actually modelled.
    """
    anchors = (anchor(10, 12),)
    items = (item("REQ-001", "fail", start=900, end=902, producer="engine"),)

    assert match_items(items, anchors) == (0, 1, 1)
    assert match_items_by_pou(
        items,
        anchors,
        anchor_pou=("FB_Conveyor",),
        model_pou={"REQ-001": "FB_Conveyor"},
    ) == (1, 0, 0)


def test_the_second_rule_does_not_credit_a_different_pou() -> None:
    """The rule is not "the engine said fail, so count it"."""
    anchors = (anchor(10, 12),)
    items = (item("REQ-001", "fail", start=900, end=902, producer="engine"),)
    assert match_items_by_pou(
        items,
        anchors,
        anchor_pou=("FB_Vfd",),
        model_pou={"REQ-001": "FB_Conveyor"},
    ) == (0, 1, 1)


def test_the_second_rule_equals_the_first_with_no_engine_item() -> None:
    """What makes a disagreement a fact about the ENGINE's rows.

    If the two rules could differ on an agent-produced item, a difference
    between the published numbers would say nothing about the prover.
    """
    anchors = (anchor(10, 12), anchor(50, 52))
    items = (
        item("REQ-001", "fail", start=9, end=11),
        item("REQ-002", "fail", start=90, end=92),
        item("REQ-003", "unknown", start=50, end=52),
    )
    assert match_items_by_pou(
        items, anchors, anchor_pou=("FB_Conveyor", "FB_Vfd"), model_pou={}
    ) == match_items(items, anchors)


def test_an_engine_item_with_no_model_is_never_credited() -> None:
    """An absent model means nothing could be asked (`0109` decision 6b)."""
    anchors = (anchor(10, 12),)
    items = (item("REQ-001", "fail", start=900, end=902, producer="engine"),)
    assert match_items_by_pou(
        items, anchors, anchor_pou=("FB_Conveyor",), model_pou={}
    ) == (0, 1, 1)


# --- 3. the POU walk agrees with the product's -----------------------------


def test_the_harness_pou_walk_agrees_with_the_products() -> None:
    """`pou_at` is a copy of `engine._pou_at`; this is what keeps it honest.

    Driven over the real line map of a real container rather than a synthetic
    one, and over EVERY line of it, so a disagreement anywhere in the file is
    a failure rather than a coin flip on whichever line the test picked.
    """
    from backend.app.parsers.twincat_unwrap import unwrap

    result = unwrap(Path(FILE))
    assert result.line_map is not None, FILE
    line_map = result.line_map
    highest = max(
        block.container_start_line + block.extracted_line_count
        for block in line_map.blocks
    )
    compared = 0
    for line in range(0, highest + 3):
        assert pou_at(line_map, line) == _pou_at(line_map, line), line
        compared += 1
    assert compared > 3, "the walk compared almost nothing"
    # And it really does place something, so the agreement above is not two
    # functions agreeing that everything is None.
    assert any(pou_at(line_map, line) is not None for line in range(highest + 1))


def test_an_anchor_in_a_container_with_no_source_is_unplaceable() -> None:
    """Kept as `None` rather than dropped: an anchor that cannot be placed can
    never match under the POU rule, and silently omitting it would turn a
    defect the rule cannot judge into a defect the rule found."""
    assert anchor_pous((anchor(1, 1, file="nowhere.TcPOU"),), sources={}) == (None,)


def test_anchor_pous_places_a_real_anchor_in_its_pou() -> None:
    text = Path(FILE).read_text(encoding="utf-8")
    located = locate_quote(
        (ContainerText(file=FILE, text=text),), "FUNCTION_BLOCK FB_Conveyor"
    )
    assert anchor_pous((located,), sources={FILE: Path(FILE)}) == ("FB_Conveyor",)


# --- 5. the engine guard ----------------------------------------------------


def test_prove_without_an_engine_is_refused_not_run(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """`0109` decision 8 makes a missing engine a REPORTED path, so nothing
    downstream would say a word about a prover-on run that never proved."""
    monkeypatch.setattr(eval_main, "resolve_engine_binary", lambda: None)
    assert asyncio.run(eval_main.main(["verify", "--prove"])) == 2
    assert "no verification engine resolves" in capsys.readouterr().err

    assert asyncio.run(eval_main.main(["repair", "--prove"])) == 2
    assert "no verification engine resolves" in capsys.readouterr().err


def test_the_engine_stamp_is_repository_relative(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An absolute path is machine-local and would make two otherwise-identical
    cards differ; the card is compared between machines."""
    monkeypatch.setattr(
        eval_main,
        "resolve_engine_binary",
        lambda: str((Path.cwd() / "vendor" / "nusmv" / "NuSMV.exe").resolve()),
    )
    assert eval_main.engine_stamp() == "vendor/nusmv/NuSMV.exe"

    monkeypatch.setattr(eval_main, "resolve_engine_binary", lambda: None)
    assert eval_main.engine_stamp() == ""
