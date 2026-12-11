"""Unit tests for the Context Budget Manager — `P2-B`, decision `0030`.

Every test here passes text in directly and uses a trivial counter. **No
`tmp_path`, no store, no HTTP anywhere in this file** — that is the exit
criterion the module's purity exists to satisfy, and it is asserted rather
than merely intended: if `budget.py` ever grows a file read, these tests stop
being able to cover it and the omission is visible.

The counter is `len` — one token per character — so every expected number
below is arithmetic a reader can check by eye, rather than an artefact of the
chars/3.5 heuristic.
"""

from __future__ import annotations

import math

import pytest

from backend.app.context.budget import (
    BUDGET_ENV,
    DEFAULT_TOTAL_BUDGET,
    DEFERRED_SECTIONS,
    ELASTIC_SHARES,
    EMISSION_ORDER,
    FILL_PRIORITY,
    FIXED_SECTIONS,
    RESERVED_OUTPUT_FRACTION,
    STABLE_PREFIX_SECTIONS,
    Chunk,
    ContextBundle,
    SectionName,
    assemble,
    fillable_tokens,
    reserved_output_tokens,
    resolve_total_budget,
)


def count_chars(text: str) -> int:
    """One token per character, so the arithmetic in each test is legible."""
    return len(text)


def code(*sizes: int) -> list[Chunk]:
    """Code chunks of exactly the given character counts, ids `n0`, `n1`, ..."""
    return [Chunk(id=f"n{i}", text="x" * size) for i, size in enumerate(sizes)]


def section_of(bundle: ContextBundle, name: SectionName):
    """The one emitted section with `name`."""
    return next(s for s in bundle.sections if s.name == name.value)


# --------------------------------------------------------------------------
# The six categories -- 0030 decision 5
# --------------------------------------------------------------------------


def test_all_six_blueprint_categories_are_emitted_in_cache_friendly_order() -> None:
    """0030 decision 5, and BLUEPRINT_V2_4.md:100-101.

    All six ship — that answer came back against this block's own
    recommendation and is recorded in the decision on its merits. The order is
    `:101`'s: the stable prefix first, the dynamic content (selected code,
    the current query) last.
    """
    bundle = assemble({}, count_tokens=count_chars, total_budget=1000)

    assert [s.name for s in bundle.sections] == [n.value for n in EMISSION_ORDER]
    assert len(bundle.sections) == 6
    assert bundle.sections[0].name == SectionName.AGENT_INSTRUCTIONS.value
    assert bundle.sections[-1].name == SectionName.USER_PROMPT.value


def test_both_orderings_cover_every_category_exactly_once() -> None:
    """The wire order and the spend order are different lists, not sorts.

    They are allowed to disagree — that is the point of having two — but
    neither may drop or duplicate a category, which is the failure a hand-
    maintained tuple actually has.
    """
    assert sorted(EMISSION_ORDER) == sorted(SectionName)
    assert sorted(FILL_PRIORITY) == sorted(SectionName)
    assert EMISSION_ORDER != FILL_PRIORITY


def test_deferred_sections_are_empty_and_allowed_nothing() -> None:
    """0030 decision 5: an empty section means "not built", never "no match".

    The `budget: 0` half is what stops the misreading. Were carry-forward
    allowed to reach them, a category with no producer anywhere in v1.0 would
    report an allowance it can never spend, which reads as "this could have
    had content".
    """
    bundle = assemble(
        {SectionName.GRAPH_SELECTED_CODE: code(10)},
        count_tokens=count_chars,
        total_budget=1000,
    )

    assert DEFERRED_SECTIONS == {
        SectionName.VERIFICATION_FEEDBACK,
        SectionName.HISTORY,
    }
    for name in DEFERRED_SECTIONS:
        section = section_of(bundle, name)
        assert section.token_count == 0
        assert section.included == []
        assert section.excluded == []
        assert section.budget == 0

    rag_only_bundle = assemble(
        {
            SectionName.RAG_CHUNKS: [Chunk(id="m0", text="r" * 200)],
            SectionName.GRAPH_SELECTED_CODE: code(200),
        },
        count_tokens=count_chars,
        total_budget=1000,
    )
    rag_sec = section_of(rag_only_bundle, SectionName.RAG_CHUNKS)
    assert rag_sec.included == ["m0"]
    assert rag_sec.token_count == 200


def test_masked_is_empty_on_every_section() -> None:
    """V1_SLICE_MASTER_PLAN.md:105 suspends masking to v1.1; 0026 keeps the field required.

    The emptiness is honest, not a stub: nothing in the v1.0 slice masks
    anything, so a non-empty `masked` would be a claim with nothing behind it.
    """
    bundle = assemble(
        {
            SectionName.GRAPH_SELECTED_CODE: code(10, 20),
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="why?")],
        },
        count_tokens=count_chars,
        total_budget=1000,
    )
    assert all(section.masked == [] for section in bundle.sections)


# --------------------------------------------------------------------------
# The reserved output buffer -- 0030 decision 4, BLUEPRINT_V2_4.md:100
# --------------------------------------------------------------------------


def test_reserved_output_fraction_sits_inside_the_blueprint_band() -> None:
    """BLUEPRINT_V2_4.md:100 requires a reserved output buffer of 5-10%."""
    assert 0.05 <= RESERVED_OUTPUT_FRACTION <= 0.10


def test_the_reserved_buffer_is_excluded_from_what_sections_may_occupy() -> None:
    """The buffer is taken off the top, so no section can spend it."""
    total = 1000
    assert reserved_output_tokens(total) == math.ceil(total * RESERVED_OUTPUT_FRACTION)
    assert fillable_tokens(total) == total - reserved_output_tokens(total)
    assert fillable_tokens(total) < total

    # A single chunk larger than the fillable amount but smaller than the
    # whole budget must not fit -- that gap IS the reserve.
    fillable = fillable_tokens(total)
    bundle = assemble(
        {SectionName.GRAPH_SELECTED_CODE: code(fillable + 1)},
        count_tokens=count_chars,
        total_budget=total,
    )
    assert bundle.total_tokens == 0
    assert section_of(bundle, SectionName.GRAPH_SELECTED_CODE).excluded == ["n0"]


# --------------------------------------------------------------------------
# Where the budget comes from -- 0030 decision 4
# --------------------------------------------------------------------------


def test_request_budget_wins_over_everything(monkeypatch: pytest.MonkeyPatch) -> None:
    """0030 decision 4: the request's value is the active budget when given."""
    monkeypatch.setenv(BUDGET_ENV, "4321")
    assert resolve_total_budget(999) == 999


def test_environment_supplies_the_default_when_the_request_omits_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The manual configuration point the operator asked for at the Q4 gate."""
    monkeypatch.setenv(BUDGET_ENV, "4321")
    assert resolve_total_budget(None) == 4321


@pytest.mark.parametrize("raw", ["", "   ", "not-a-number", "0", "-5"])
def test_unusable_environment_values_fall_back_to_the_constant(
    raw: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A malformed setting must not make the route unanswerable.

    Ignoring it and documenting the fallback beats raising: the preview is
    meant to work offline with nothing configured, and a typo in an
    environment variable is not a reason to stop answering.
    """
    monkeypatch.setenv(BUDGET_ENV, raw)
    assert resolve_total_budget(None) == DEFAULT_TOTAL_BUDGET


def test_constant_default_applies_with_no_request_and_no_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The last rung. 32000 is `0069` decision 1's value, not the stub's."""
    monkeypatch.delenv(BUDGET_ENV, raising=False)
    assert resolve_total_budget(None) == DEFAULT_TOTAL_BUDGET == 32000


# --------------------------------------------------------------------------
# Criterion 4 -- "respects a configured token budget"
# --------------------------------------------------------------------------


def test_a_small_and_a_large_budget_split_the_same_input_differently() -> None:
    """MILESTONE_2_MASTER_OUTLINE.md:359, criterion 4, taken literally.

    This is the acceptance criterion itself and not a proxy for it: the same
    chunks, two configured budgets, two different included/excluded splits.
    """
    chunks = {SectionName.GRAPH_SELECTED_CODE: code(30, 30, 30, 30)}

    large = assemble(chunks, count_tokens=count_chars, total_budget=1000)
    small = assemble(chunks, count_tokens=count_chars, total_budget=100)

    large_code = section_of(large, SectionName.GRAPH_SELECTED_CODE)
    small_code = section_of(small, SectionName.GRAPH_SELECTED_CODE)

    assert large_code.included == ["n0", "n1", "n2", "n3"]
    assert large_code.excluded == []
    assert small_code.included != large_code.included
    assert small_code.excluded != []
    assert set(small_code.included) | set(small_code.excluded) == {
        "n0",
        "n1",
        "n2",
        "n3",
    }


@pytest.mark.parametrize("total", [1, 10, 100, 137, 1000, 8000])
def test_total_tokens_never_exceeds_the_active_budget(total: int) -> None:
    """The other half of criterion 4, across a spread of budgets."""
    bundle = assemble(
        {
            SectionName.AGENT_INSTRUCTIONS: [Chunk(id="agent_instructions", text="i" * 40)],
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="q" * 40)],
            SectionName.GRAPH_SELECTED_CODE: code(50, 50, 50, 50, 50),
        },
        count_tokens=count_chars,
        total_budget=total,
    )
    assert bundle.budget == total
    assert bundle.total_tokens <= fillable_tokens(total) <= total
    assert bundle.total_tokens == sum(s.token_count for s in bundle.sections)


# --------------------------------------------------------------------------
# Greedy fill and AST boundaries -- BLUEPRINT_V2_4.md:102
# --------------------------------------------------------------------------


def test_fill_stops_at_the_first_chunk_that_does_not_fit() -> None:
    """Greedy fill *by priority*: no chunk leapfrogs an earlier, larger one.

    Skipping the big chunk to fit the small ones after it would produce an
    `included` list the user cannot explain from the order they gave. Stopping
    means "everything up to the cut fitted".
    """
    chunks = {SectionName.GRAPH_SELECTED_CODE: code(10, 500, 10)}
    bundle = assemble(chunks, count_tokens=count_chars, total_budget=200)
    code_section = section_of(bundle, SectionName.GRAPH_SELECTED_CODE)

    assert code_section.included == ["n0"]
    # `n2` would have fitted on its own. It is still excluded, because `n1`
    # ranked above it and did not.
    assert code_section.excluded == ["n1", "n2"]


def test_included_is_always_a_prefix_of_the_offered_order() -> None:
    """Truncation lands *between* chunks, never inside one.

    A chunk is one graph node's span, so a cut between chunks is a cut on a
    declaration or implementation boundary by construction — there is no code
    path that can slice one, which is how `BLUEPRINT_V2_4.md:102`'s "never
    mid-syntax" is honoured structurally rather than by a check.
    """
    offered = code(20, 20, 20, 20, 20, 20)
    for total in range(1, 400, 7):
        bundle = assemble(
            {SectionName.GRAPH_SELECTED_CODE: offered},
            count_tokens=count_chars,
            total_budget=total,
        )
        section = section_of(bundle, SectionName.GRAPH_SELECTED_CODE)
        ids = [chunk.id for chunk in offered]
        assert section.included == ids[: len(section.included)]
        assert section.excluded == ids[len(section.included) :]


def test_a_chunk_is_never_partially_counted() -> None:
    """Every section's count is a sum of whole chunk costs."""
    offered = code(13, 29, 47)
    bundle = assemble(
        {SectionName.GRAPH_SELECTED_CODE: offered},
        count_tokens=count_chars,
        total_budget=100,
    )
    section = section_of(bundle, SectionName.GRAPH_SELECTED_CODE)
    by_id = {chunk.id: len(chunk.text) for chunk in offered}
    assert section.token_count == sum(by_id[i] for i in section.included)


# --------------------------------------------------------------------------
# Per-category budgets and carry-forward -- BLUEPRINT_V2_4.md:100
# --------------------------------------------------------------------------


def test_category_shares_are_explicit_and_partition_the_categories() -> None:
    """"Explicit budgets per category" (BLUEPRINT_V2_4.md:100), stated as constants.

    Fixed and elastic between them cover all six exactly once. The shares
    apply to the elastic side only — the fixed side is funded to what the
    caller actually asked to send, which is the correction recorded in this
    block's evidence under the in-flight decisions.
    """
    assert FIXED_SECTIONS.isdisjoint(ELASTIC_SHARES)
    assert FIXED_SECTIONS | set(ELASTIC_SHARES) == set(SectionName)
    assert math.isclose(sum(ELASTIC_SHARES.values()), 1.0)
    assert all(ELASTIC_SHARES[name] == 0.0 for name in DEFERRED_SECTIONS)


def test_a_question_longer_than_a_flat_share_is_still_funded() -> None:
    """The regression the first implementation of this module actually had.

    A flat 10% per-category share silently dropped any question longer than a
    tenth of the budget: at 8000 tokens, a 900-token question vanished and the
    preview reported a bundle the user never asked for. Fixed sections are now
    funded first out of the whole fillable amount.
    """
    total = 8000
    question = "q" * 900
    bundle = assemble(
        {
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text=question)],
            SectionName.GRAPH_SELECTED_CODE: code(5000),
        },
        count_tokens=count_chars,
        total_budget=total,
    )
    prompt_section = section_of(bundle, SectionName.USER_PROMPT)
    assert prompt_section.included == ["user_prompt"]
    assert prompt_section.token_count == 900
    # 900 is over a tenth of 8000's fillable 7200, which is what made the old
    # flat share drop it. The code section still gets everything left over.
    assert 900 > fillable_tokens(total) * 0.10
    assert section_of(bundle, SectionName.GRAPH_SELECTED_CODE).included == ["n0"]


def test_unspent_allowance_carries_forward_to_the_next_funded_section() -> None:
    """A category that underspends funds the next one, rather than stranding it.

    With nothing in the two text sections, the code section is allowed the
    entire fillable amount — which is what makes a preview over a fresh
    project useful instead of capped at its 80% share.
    """
    total = 1000
    bundle = assemble(
        {SectionName.GRAPH_SELECTED_CODE: code(5)},
        count_tokens=count_chars,
        total_budget=total,
    )
    assert section_of(bundle, SectionName.GRAPH_SELECTED_CODE).budget == fillable_tokens(
        total
    )


def test_the_question_is_funded_before_the_code() -> None:
    """FILL_PRIORITY, not EMISSION_ORDER, decides who gets paid first.

    A bundle that drops the user's own question to fit another function block
    has answered the wrong problem, so the prompt is funded ahead of code even
    though it is emitted last.
    """
    assert FILL_PRIORITY.index(SectionName.USER_PROMPT) < FILL_PRIORITY.index(
        SectionName.GRAPH_SELECTED_CODE
    )
    assert EMISSION_ORDER.index(SectionName.USER_PROMPT) > EMISSION_ORDER.index(
        SectionName.GRAPH_SELECTED_CODE
    )

    bundle = assemble(
        {
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="q" * 40)],
            SectionName.GRAPH_SELECTED_CODE: code(1000, 1000),
        },
        count_tokens=count_chars,
        total_budget=200,
    )
    assert section_of(bundle, SectionName.USER_PROMPT).included == ["user_prompt"]
    assert section_of(bundle, SectionName.GRAPH_SELECTED_CODE).included == []


def test_a_budget_that_cannot_fit_a_fixed_section_reports_it_excluded() -> None:
    """The pass-1 contract's report half, pinned at the unit level (P15D-04).

    "The tool may report that they do not fit, but it may not quietly drop
    them to make room for code" — and the report is now load-bearing:
    `generate_task` reads `excluded` on the two fixed sections before any
    provider call and refuses the generation when either is non-empty
    (`0125` decision 1). Three shapes matter: a budget too small for
    anything excludes both; a budget that fits the instructions but not the
    question excludes exactly the question; and a section the caller never
    offered reports `excluded == []`, which is what lets the refusal
    distinguish "the budget dropped it" from "there was nothing to drop".
    """
    starved = assemble(
        {
            SectionName.AGENT_INSTRUCTIONS: [
                Chunk(id="agent_instructions", text="i" * 40)
            ],
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="q" * 40)],
        },
        count_tokens=count_chars,
        total_budget=1,
    )
    assert section_of(starved, SectionName.AGENT_INSTRUCTIONS).excluded == [
        "agent_instructions"
    ]
    assert section_of(starved, SectionName.USER_PROMPT).excluded == ["user_prompt"]

    question_starved = assemble(
        {
            SectionName.AGENT_INSTRUCTIONS: [
                Chunk(id="agent_instructions", text="i" * 40)
            ],
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="q" * 1000)],
        },
        count_tokens=count_chars,
        total_budget=100,
    )
    assert section_of(question_starved, SectionName.AGENT_INSTRUCTIONS).included == [
        "agent_instructions"
    ]
    assert section_of(question_starved, SectionName.USER_PROMPT).excluded == [
        "user_prompt"
    ]

    nothing_offered = assemble(
        {SectionName.GRAPH_SELECTED_CODE: code(5)},
        count_tokens=count_chars,
        total_budget=1,
    )
    assert section_of(nothing_offered, SectionName.AGENT_INSTRUCTIONS).excluded == []
    assert section_of(nothing_offered, SectionName.USER_PROMPT).excluded == []


# --------------------------------------------------------------------------
# The stable prefix -- BLUEPRINT_V2_4.md:101
# --------------------------------------------------------------------------


def test_the_bundle_is_byte_identical_across_two_identical_calls() -> None:
    """BLUEPRINT_V2_4.md:101's real requirement, and the one most easily lost.

    A timestamp, a session id or a correlation id anywhere in the assembled
    bundle would destroy KV-cache reuse on a local endpoint. Serialising twice
    and comparing bytes is what catches one being added later.
    """
    chunks = {
        SectionName.AGENT_INSTRUCTIONS: [Chunk(id="agent_instructions", text="rules")],
        SectionName.GRAPH_SELECTED_CODE: code(30, 40),
        SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="why?")],
    }
    first = assemble(chunks, count_tokens=count_chars, total_budget=1000)
    second = assemble(chunks, count_tokens=count_chars, total_budget=1000)

    assert first.model_dump_json() == second.model_dump_json()


def test_the_stable_prefix_survives_a_change_to_the_dynamic_content() -> None:
    """The prefix is byte-stable even when the code and the query change.

    This is the property that makes it a *prefix*: an edit to the tail must
    not perturb the head, or the cache is invalidated on every call.
    """
    instructions = [Chunk(id="agent_instructions", text="you are an ST engineer")]

    first = assemble(
        {
            SectionName.AGENT_INSTRUCTIONS: instructions,
            SectionName.GRAPH_SELECTED_CODE: code(30),
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="why?")],
        },
        count_tokens=count_chars,
        total_budget=1000,
    )
    second = assemble(
        {
            SectionName.AGENT_INSTRUCTIONS: instructions,
            SectionName.GRAPH_SELECTED_CODE: code(55, 60),
            SectionName.USER_PROMPT: [Chunk(id="user_prompt", text="what changed?")],
        },
        count_tokens=count_chars,
        total_budget=1000,
    )

    for name in STABLE_PREFIX_SECTIONS:
        assert section_of(first, name).model_dump_json() == section_of(
            second, name
        ).model_dump_json()
