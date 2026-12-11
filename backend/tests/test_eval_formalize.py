"""The formalizer harness: the ordering refusals, the switch, and the count.

Block `P14-J`, decision `0117` decisions 5, 7 and 8. Five properties, each
closing a hole that would make the prover-on arm mean something other than what
it claims:

1. **The properties are a sibling, and the fixture corpus is untouched.** With
   `eval/defects/` byte-unchanged, `verify-precision-v1` *is* the prover-off
   arm rather than something resembling it, and the two detection arms differ
   by exactly one file that exists in one of them (`0117` decision 5).
2. **Nothing machine-written is ever approved**, and an approved file is never
   replaced. `write_properties_at` carries both refusals for the reasons
   `extraction.write_requirements_at` carries its own, and a rule that lives
   only in a docstring is a rule that gets got wrong.
3. **A draft cannot be posed.** `load_approved_properties` refuses a draft,
   because `0117` decision 7 makes the human approval the drill's gate and a
   draft is not that.
4. **The switch is `merge_properties`**, and a property naming an id the
   approved set does not carry is refused rather than skipped -- a stale file
   that silently posed nothing would look exactly like a prover that found
   nothing, which is `0116` decision 5's *"the arm goes quiet rather than
   failing"* arriving by a different road.
5. **The refusal count is recoverable from the recording.**
   `formalize_requirements` folds three different failures into one budget and
   returns none of them, so `refusals_in` reads them back out of the retry
   prompts `build_retry_prompt` wrote. `0117` decision 8 requires the count to
   be published, and a count that cannot be derived cannot be published.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from backend.app.context.budget import BUDGET_ENV
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import LLMProvider, ModelProfile
from backend.app.llm.structured import build_retry_prompt
from backend.app.parsers.line_map import BlockKind
from backend.app.requirements.formalize import FixedSectionExcludedError
from backend.app.requirements.models import (
    ApprovalState,
    Requirement,
    RequirementKind,
    RequirementSet,
)
from backend.eval import __main__ as eval_main
from backend.eval.defects import DefectFixture, FixtureEdit, LoadedFixture
from backend.eval.formalize import (
    PropertiesDocumentError,
    PropertiesNotApprovedError,
    PropertiesNotFoundError,
    PropertySet,
    approved_properties_at,
    draft_for_fixture,
    drafted_properties,
    load_approved_properties,
    merge_properties,
    properties_path,
    read_properties_at,
    refusals_in,
    write_properties_at,
)
from backend.eval.runner import build_store, projects_root_env
from backend.eval.transcript import Transcript, TranscriptEntry

REPO_ROOT = Path(__file__).resolve().parents[2]
CORPUS = Path("testdata/project")
PROJECTS_ROOT = Path("testdata")


def requirement(req_id: str, *, formal: str | None = None) -> Requirement:
    return Requirement(
        id=req_id,
        text=f"{req_id} must hold",
        kind=RequirementKind.SAFETY,
        source="eval/defects/x/fixture.json#prompt",
        formalizable=True,
        formal_property=formal,
    )


def draft(fixture_id: str = "x", **kwargs: object) -> PropertySet:
    fields: dict[str, object] = {
        "fixture_id": fixture_id,
        "source": f"eval/defects/{fixture_id}/requirements.json",
        "properties": {"REQ-001": "AG (bStop -> !bRun)"},
    }
    fields.update(kwargs)
    return PropertySet.model_validate(fields)


# --- 1. the sibling directory, and the corpus it does not touch -------------


def test_the_properties_file_is_a_sibling_of_the_fixture_corpus() -> None:
    """`0117` decision 5. Keyed by fixture id, outside `eval/defects/`."""
    assert eval_main.DEFAULT_PROPERTIES == Path("eval/defect-properties")
    assert eval_main.DEFAULT_FORMALIZE_TRANSCRIPTS == Path(
        "eval/formalize-transcripts"
    )
    where = properties_path(eval_main.DEFAULT_PROPERTIES, "conveyor-trip")
    assert where == Path("eval/defect-properties/conveyor-trip.json")
    assert eval_main.DEFAULT_DEFECTS not in where.parents


def test_the_five_transcript_directories_are_all_distinct() -> None:
    """A formalization prompt keys differently from every other one here.

    Mixing it into one of the four that existed would overwrite a paid
    baseline and restamp its header from a different run -- the reason
    `P13-F`, `P13-G` and `P13-L` each added a directory rather than sharing
    one, restated one agent further on.
    """
    directories = [
        eval_main.DEFAULT_TRANSCRIPTS,
        eval_main.DEFAULT_EXTRACT_TRANSCRIPTS,
        eval_main.DEFAULT_VERIFY_TRANSCRIPTS,
        eval_main.DEFAULT_REPAIR_TRANSCRIPTS,
        eval_main.DEFAULT_FORMALIZE_TRANSCRIPTS,
        eval_main.DEFAULT_TASK_EXTRACT_TRANSCRIPTS,
        eval_main.DEFAULT_TASK_REPAIR_TRANSCRIPTS,
    ]
    assert len(set(directories)) == len(directories)


# --- 2. nothing machine-written is ever approved ---------------------------


def test_the_harness_refuses_to_write_an_approved_property_set(
    tmp_path: Path,
) -> None:
    """`0117` decision 7. Approval is a human edit to the committed file."""
    with pytest.raises(ValueError, match="never writes an approved"):
        write_properties_at(
            tmp_path / "x.json", draft(approval=ApprovalState.APPROVED)
        )
    assert not (tmp_path / "x.json").exists()


def test_the_harness_refuses_to_replace_an_approved_property_set(
    tmp_path: Path,
) -> None:
    """The ordering constraint as a property of the machine, not a document.

    Re-drafting after approval would destroy the operator's work, and every
    repair transcript recorded against the approved properties would then
    describe a run nothing can reproduce (`0096` decision 2, re-adopted).
    """
    path = tmp_path / "x.json"
    path.write_text(
        json.dumps(
            draft(approval=ApprovalState.APPROVED).model_dump(mode="json")
        ),
        encoding="utf-8",
    )
    before = path.read_bytes()
    with pytest.raises(FileExistsError, match="already holds an APPROVED"):
        write_properties_at(path, draft(properties={"REQ-002": "AG TRUE"}))
    assert path.read_bytes() == before


def test_a_draft_is_replaced_without_complaint(tmp_path: Path) -> None:
    """Only an *approved* file is protected: a draft is the drafter's to redo."""
    path = properties_path(tmp_path, "x")
    write_properties_at(path, draft())
    write_properties_at(path, draft(properties={"REQ-002": "AG TRUE"}))
    assert read_properties_at(path).properties == {"REQ-002": "AG TRUE"}


def test_the_written_file_is_a_draft_and_says_so(tmp_path: Path) -> None:
    path = write_properties_at(properties_path(tmp_path, "x"), draft())
    assert json.loads(path.read_text(encoding="utf-8"))["approval"] == "draft"


# --- 3. a draft cannot be posed -------------------------------------------


def test_load_approved_properties_refuses_a_draft(tmp_path: Path) -> None:
    """`0117` decision 7's gate, enforced rather than remembered."""
    path = write_properties_at(properties_path(tmp_path, "x"), draft())
    with pytest.raises(PropertiesNotApprovedError, match="holds a DRAFT"):
        load_approved_properties(path)


def test_load_approved_properties_returns_the_map_when_approved(
    tmp_path: Path,
) -> None:
    path = properties_path(tmp_path, "x")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            draft(approval=ApprovalState.APPROVED).model_dump(mode="json")
        ),
        encoding="utf-8",
    )
    assert load_approved_properties(path) == {"REQ-001": "AG (bStop -> !bRun)"}
    assert approved_properties_at(path) is True


def test_a_missing_or_unreadable_file_is_not_approved(tmp_path: Path) -> None:
    """Absent or unparseable is not approved, and is not a refusal either.

    `approved_already_at`'s reasoning, one document over: refusing to replace
    a file nothing can parse would leave no way forward.
    """
    missing = properties_path(tmp_path, "gone")
    assert approved_properties_at(missing) is False
    with pytest.raises(PropertiesNotFoundError):
        read_properties_at(missing)

    broken = properties_path(tmp_path, "broken")
    broken.write_text("{not json", encoding="utf-8")
    assert approved_properties_at(broken) is False
    with pytest.raises(PropertiesDocumentError):
        read_properties_at(broken)


def test_a_file_whose_fixture_id_disagrees_with_its_name_is_refused(
    tmp_path: Path,
) -> None:
    """A copied file that kept its old id would pose one fixture's properties
    against another's code, where every identifier check has already passed and
    nothing downstream would notice."""
    path = properties_path(tmp_path, "elsewhere")
    path.write_text(
        json.dumps(draft("original").model_dump(mode="json")), encoding="utf-8"
    )
    with pytest.raises(PropertiesDocumentError, match="filename says"):
        read_properties_at(path)


# --- 4. the switch ---------------------------------------------------------


def test_merge_properties_is_the_switch(tmp_path: Path) -> None:
    """`0117` decision 1: the prover is gated on a `formal_property`, nothing else."""
    approved = (requirement("REQ-001"), requirement("REQ-002"))
    assert [item.formal_property for item in approved] == [None, None]

    posed = merge_properties(approved, {"REQ-001": "AG (bStop -> !bRun)"})
    assert [item.formal_property for item in posed] == [
        "AG (bStop -> !bRun)",
        None,
    ]
    # The count both gates read, before and after.
    assert sum(1 for item in approved if item.formal_property) == 0
    assert sum(1 for item in posed if item.formal_property) == 1


def test_merge_properties_refuses_an_id_the_set_does_not_carry() -> None:
    """Refused, not skipped: a stale file that posed nothing would look exactly
    like a prover that found nothing."""
    with pytest.raises(KeyError, match="REQ-404"):
        merge_properties((requirement("REQ-001"),), {"REQ-404": "AG TRUE"})


def test_merge_properties_changes_nothing_else() -> None:
    approved = (requirement("REQ-001"),)
    posed = merge_properties(approved, {"REQ-001": "AG TRUE"})
    assert posed[0].model_dump(exclude={"formal_property"}) == approved[
        0
    ].model_dump(exclude={"formal_property"})


def test_drafted_properties_omits_a_requirement_that_got_none() -> None:
    """Absent rather than null, on `FormalizationReply`'s own reasoning."""
    document = RequirementSet(
        source="s",
        requirements=(
            requirement("REQ-001", formal="AG TRUE"),
            requirement("REQ-002"),
        ),
    )
    assert drafted_properties(document) == {"REQ-001": "AG TRUE"}


# --- 5. the refusal count --------------------------------------------------


def transcript_with(*errors: str) -> Transcript:
    """One recorded drafting run: a first attempt plus one retry per error."""
    entries = [TranscriptEntry(key="k0", system="s", prompt="P", reply="r")]
    entries.extend(
        TranscriptEntry(
            key=f"k{index}",
            system="s",
            prompt=build_retry_prompt("P", error),
            reply="r",
        )
        for index, error in enumerate(errors, start=1)
    )
    return Transcript(
        task_id="x",
        provider_kind="anthropic_cli",
        model="m",
        entries=tuple(entries),
    )


def test_refusals_in_reads_check_property_refusals_back_out() -> None:
    """`0117` decision 8. The recording is the only record there is."""
    found = refusals_in(
        transcript_with(
            "REQ-001: these names are not in the code you were shown, so "
            "nothing can check a property that uses them: ['fbTripDelay']"
        )
    )
    assert len(found) == 1
    assert "fbTripDelay" in found[0]


def test_refusals_in_does_not_count_a_reply_shape_error() -> None:
    """An unrecognised failure is deliberately not counted as a refusal:
    reporting a pydantic error as a property refusal would inflate the number
    `0117` decision 8 asks for."""
    assert refusals_in(transcript_with("properties.0.req_id: Field required")) == ()


def test_a_clean_run_reports_zero_refusals() -> None:
    """A zero is published, because a zero is worth knowing too."""
    assert refusals_in(transcript_with()) == ()


def test_the_refusal_count_rides_on_the_written_file(tmp_path: Path) -> None:
    path = write_properties_at(
        properties_path(tmp_path, "x"),
        draft(attempts=2, refusals=("REQ-001: the property states nothing",)),
    )
    stored = read_properties_at(path)
    assert stored.attempts == 2
    assert len(stored.refusals) == 1


# --- the declaration is delivered or nothing is sent (0171 decision 5) -----


class RefusingProvider(LLMProvider):
    """Raises if reached at all, and counts. The proof is the count."""

    def __init__(self) -> None:
        super().__init__(ModelProfile(model="test", context_length=1))
        self.calls = 0

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        self.calls += 1
        raise AssertionError("the provider must not be reached")


@pytest.fixture(scope="module")
def indexed_store(tmp_path_factory: pytest.TempPathFactory) -> Iterator[GraphStore]:
    """One ingest of the real corpus, `test_eval_defects.py`'s fixture exactly."""
    scratch = tmp_path_factory.mktemp("formalize-store")
    with projects_root_env(PROJECTS_ROOT):
        store = asyncio.run(build_store(scratch / "graph.db", CORPUS))
        try:
            yield store
        finally:
            # Explicit: a sqlite3 handle left open kills directory teardown on
            # Windows, and `with conn` manages transactions, not closure.
            store.close()


def test_a_budget_that_cannot_fit_the_declaration_drafts_nothing(
    indexed_store: GraphStore, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """`P16M10-01`, `0171` decision 5: `0125` decision 1's rule at the harness's
    formalize arm. `draft_for_fixture` passes `budget=None`, so the only road to
    a budget that cannot fit `formalize.md` is `AUTOMATIONAI_CONTEXT_BUDGET`,
    and before `P16R-L` that road sent the requirements and the code with no
    declaration. Driven through the REAL assembly against the real corpus, with
    the variable set to 1; the refusal is typed, propagates (a run-level fact,
    not a scored row -- the nothing-formalizable `ValueError`'s own reasoning),
    and the provider counts zero calls.
    """
    monkeypatch.setenv(BUDGET_ENV, "1")
    item = LoadedFixture(
        fixture=DefectFixture(
            id="budget-probe",
            prompt="Clamp rTotal so it never exceeds 1000.0.",
            project="PlantLine_PLC",
            summary="A probe, never applied.",
            edits=(
                FixtureEdit(
                    member_path="FB_Totalizer",
                    block_kind=BlockKind.IMPLEMENTATION,
                    source="a.st",
                    rationale="never applied",
                ),
            ),
        ),
        directory=tmp_path,
        reply="",
    )
    document = RequirementSet(
        approval=ApprovalState.DRAFT,
        source="eval/defects/budget-probe/fixture.json#prompt",
        requirements=(requirement("REQ-001"),),
        warnings=(),
    )
    provider = RefusingProvider()

    with projects_root_env(PROJECTS_ROOT):
        with pytest.raises(FixedSectionExcludedError) as caught:
            asyncio.run(
                draft_for_fixture(
                    provider, item, document=document, store=indexed_store
                )
            )

    assert caught.value.section == "agent_instructions"
    assert caught.value.budget == 1
    assert "agent_instructions" in str(caught.value)
    assert provider.calls == 0, "a provider call was spent after the budget refusal"


# --- the CLI wiring --------------------------------------------------------


def test_formalize_is_a_mode_and_prove_is_not_one_of_its_flags() -> None:
    args = eval_main.parse_args(["formalize"])
    assert args.mode == "formalize"
    assert args.properties == Path("eval/defect-properties")
    assert args.prove is False


def test_formalize_that_records_needs_an_explicit_limit(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The authorised spend ceiling, on `extract`'s terms exactly."""
    import asyncio

    assert asyncio.run(eval_main.main(["formalize", "--record"])) == 2
    assert "authorised spend ceiling" in capsys.readouterr().err


def test_prove_is_refused_on_a_mode_that_has_no_approved_set(
    capsys: pytest.CaptureFixture[str],
) -> None:
    import asyncio

    assert asyncio.run(eval_main.main(["extract", "--prove"])) == 2
    assert "--prove applies to the verify and repair modes only" in (
        capsys.readouterr().err
    )
