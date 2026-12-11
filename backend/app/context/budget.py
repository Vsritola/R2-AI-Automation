"""The Context Budget Manager — `BLUEPRINT_V2_4.md` §7, decision `0030`.

Pure by construction. Everything here operates on text a caller already
loaded and on an injected `count_tokens`; nothing in this module opens a
file, touches the store or reaches the network. `backend/app/context/sources.py`
is the adapter that does those things, and it is the only place that may.

Two orderings live here and they are deliberately different, because §7 asks
for two different things:

- `EMISSION_ORDER` is the order sections appear on the wire. It implements
  `BLUEPRINT_V2_4.md:101`'s cache-friendly rule — stable content first,
  dynamic content (selected code, the current query) last — so the prefix a
  local endpoint sees is byte-stable across calls and its KV cache survives.
- `FILL_PRIORITY` is the order the budget is spent in. It implements
  `:102`'s greedy fill: the agent's instructions and the user's own question
  are funded before code, because a bundle that drops the question to fit
  another function block has answered the wrong problem.

Neither order is derived from the other, and neither may be sorted.
"""

from __future__ import annotations

import enum
import math
import os
from collections.abc import Callable, Mapping, Sequence

from pydantic import BaseModel, ConfigDict, Field

#: Where a caller may set the default total budget when a request omits one
#: (`0030` decision 4). Not a secret — `0029` decision 1 forbids reading a
#: *credential* from the environment and does not reach a token count.
BUDGET_ENV = "AUTOMATIONAI_CONTEXT_BUDGET"

#: Used when the request omits a budget and `BUDGET_ENV` is unset or
#: unusable. 32000 is `0069` decision 1's, chosen at an operator gate against
#: a measured pool and sized for headroom against the 200-container seed cap,
#: not any project measured to date. Callers omitting a budget do see it move.
DEFAULT_TOTAL_BUDGET = 32000

#: Reserved for the model's *output*, taken off the top before any section is
#: filled. `BLUEPRINT_V2_4.md:100` requires a reserved output buffer of 5-10%
#: of the window; this sits at the top of that band, which is the
#: conservative end for a tool that would rather truncate context than have a
#: generation run out of room mid-answer.
RESERVED_OUTPUT_FRACTION = 0.10


class SectionName(enum.StrEnum):
    """The six categories `BLUEPRINT_V2_4.md:100` names.

    All six ship, and three of them are structurally empty in v1.0 — see
    `DEFERRED_SECTIONS`. That was decided against this block's own
    recommendation (`0030` decision 5) and the reason is recorded there.
    """

    AGENT_INSTRUCTIONS = "agent_instructions"
    VERIFICATION_FEEDBACK = "verification_feedback"
    RAG_CHUNKS = "rag_chunks"
    HISTORY = "history"
    GRAPH_SELECTED_CODE = "graph_selected_code"
    USER_PROMPT = "user_prompt"


#: Sections with **no producer anywhere in the v1.0 slice**. They are emitted
#: with a zero count and empty arrays, and that means "not built in this
#: version" — never "nothing matched". The verification agent, retrieval and
#: conversation history are all deferred past v1.0; no block owns building
#: them today (`0030` decision 5, Consequences).
DEFERRED_SECTIONS = frozenset(
    {
        SectionName.VERIFICATION_FEEDBACK,
        SectionName.HISTORY,
    }
)

#: Wire order. Stable first, dynamic last (`BLUEPRINT_V2_4.md:101`).
EMISSION_ORDER: tuple[SectionName, ...] = (
    SectionName.AGENT_INSTRUCTIONS,
    SectionName.VERIFICATION_FEEDBACK,
    SectionName.RAG_CHUNKS,
    SectionName.HISTORY,
    SectionName.GRAPH_SELECTED_CODE,
    SectionName.USER_PROMPT,
)

#: The prefix that must stay byte-identical across calls for a local
#: endpoint's KV cache to be reusable. Nothing in these sections may carry a
#: timestamp, a session id or a correlation id (`BLUEPRINT_V2_4.md:101`).
STABLE_PREFIX_SECTIONS: tuple[SectionName, ...] = (SectionName.AGENT_INSTRUCTIONS,)

#: Spend order (`BLUEPRINT_V2_4.md:102`). Unspent allowance carries forward to
#: the next section here, which is why code — the one category that can
#: absorb any amount — is funded last among the sections that have producers.
FILL_PRIORITY: tuple[SectionName, ...] = (
    SectionName.AGENT_INSTRUCTIONS,
    SectionName.USER_PROMPT,
    SectionName.RAG_CHUNKS,
    SectionName.GRAPH_SELECTED_CODE,
    SectionName.VERIFICATION_FEEDBACK,
    SectionName.HISTORY,
)

#: Categories whose size the *caller* fixes and the tool cannot negotiate: the
#: agent's instructions and the user's own question. They are funded first,
#: out of the whole fillable amount, and are not subject to a share.
#:
#: This is the one place the naive reading of "explicit budgets per category"
#: had to be corrected. Giving the question a flat 10% share drops it whenever
#: it is longer than a tenth of the budget — on an 8000-token window a
#: 900-token question vanishes — and a bundle that discards the user's
#: question has answered the wrong problem, however tidy its accounting. The
#: crowding-out that `BLUEPRINT_V2_4.md:100` guards against runs the other
#: way: it is the *elastic* content that must not squeeze the fixed content,
#: and priority order is what enforces that.
FIXED_SECTIONS = frozenset(
    {SectionName.AGENT_INSTRUCTIONS, SectionName.USER_PROMPT}
)

#: The explicit per-category budgets `BLUEPRINT_V2_4.md:100` requires, over the
#: categories that can absorb any amount — as fractions of what is left once
#: the fixed sections are funded. This is exactly the split §4.6's
#: graph-versus-RAG slider would set, which is why it is a table and not a
#: constant: today one category can be filled, so it takes the whole pool, and
#: when retrieval or history lands the ratio between them is a number here
#: rather than a rewrite.
ELASTIC_SHARES: Mapping[SectionName, float] = {
    SectionName.GRAPH_SELECTED_CODE: 0.70,
    SectionName.VERIFICATION_FEEDBACK: 0.0,
    SectionName.RAG_CHUNKS: 0.30,
    SectionName.HISTORY: 0.0,
}


class Chunk(BaseModel):
    """One indivisible unit of context.

    Indivisible is the point. `BLUEPRINT_V2_4.md:102` allows truncation only
    at chunk/AST boundaries, never mid-syntax, and the way this module honours
    that is structural rather than defensive: a chunk is either included whole
    or excluded whole, so there is no code path that can cut one in half.

    For `GRAPH_SELECTED_CODE` a chunk is exactly one graph node's span, and
    `id` is that node's id — the vocabulary `0026`'s own pin uses for
    `included` (`test_envelope_freeze.py:420-425`). For the two text sections
    the id is the section's own name, since there is no node to point at.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1)
    text: str


class ContextSection(BaseModel):
    """One section of the preview, mirroring `ContextBundle.schema.json`.

    `masked` is **always empty**, on every section, and that emptiness is
    honest rather than a stub. Observation masking is suspended to v1.1
    (`V1_SLICE_MASTER_PLAN.md:105` — "ship the error envelope instead") while
    the field stays `required` in the frozen item schema (`0026`). Do not
    "fix" this by inventing values: nothing in the v1.0 slice masks anything,
    and a non-empty `masked` here would be a claim with nothing behind it.

    `budget` is the optional per-section field `0026` decision 7 reserved for
    this block by name. It reports what the section was actually *allowed*,
    which includes any allowance carried forward from a higher-priority
    section that underspent — so the numbers explain the split rather than
    merely restating the shares.
    """

    model_config = ConfigDict(extra="forbid")

    name: str
    token_count: int = Field(ge=0)
    included: list[str]
    excluded: list[str]
    masked: list[str]
    budget: int = Field(ge=0)


class ContextBundle(BaseModel):
    """The frozen `/context/preview` success envelope (`0026` decision 8).

    `additionalProperties: false` at both levels of the schema, so this model
    may not grow a field — including the `truncated` flag `GraphResult`
    carries. A store-capped read is reported the only way the envelope
    allows, and the honest one: `sources.STORE_CAPPED_MARKER` rides in the
    code section's `excluded`. The capped ids themselves are unknowable by
    construction — the store returns the fact of the cut, never the rows it
    cut — so the marker carries the fact (`0125` decision 3, closing
    P15D-05; before it, this sentence claimed a mechanism that did not
    exist).

    `sources.stale_note` is the second kind of prose that rides in the same
    field, for the same reason: one sentence per file whose bytes no longer
    match the hash the index stored, whose units were therefore left out
    rather than sliced by a span that no longer describes them (`DEF-61`,
    `0140` decision 2). Both kinds open with an opening parenthesis, which
    no node id can, so a reader can always tell prose from an id.
    """

    model_config = ConfigDict(extra="forbid")

    sections: list[ContextSection]
    total_tokens: int = Field(ge=0)
    budget: int = Field(ge=0)


def resolve_total_budget(requested: int | None) -> int:
    """The active total budget (`0030` decision 4).

    Precedence: the request, then `BUDGET_ENV`, then
    `DEFAULT_TOTAL_BUDGET`. An unparseable or non-positive environment value
    is ignored rather than raised on — a malformed setting should not make
    the route unanswerable, and the fallback is documented and stable.
    """
    if requested is not None:
        return requested

    raw = os.environ.get(BUDGET_ENV, "").strip()
    if raw:
        try:
            configured = int(raw)
        except ValueError:
            return DEFAULT_TOTAL_BUDGET
        if configured > 0:
            return configured
    return DEFAULT_TOTAL_BUDGET


def reserved_output_tokens(total_budget: int) -> int:
    """The slice of `total_budget` held back for the model's own output.

    Rounded **up**, matching `LLMProvider.count_tokens`'s own erring-high
    convention: over-reserving costs a little context, under-reserving costs
    a truncated answer.
    """
    return math.ceil(total_budget * RESERVED_OUTPUT_FRACTION)


def fillable_tokens(total_budget: int) -> int:
    """What sections may actually occupy, after the reserved output buffer."""
    return max(0, total_budget - reserved_output_tokens(total_budget))


def _fill_one(
    chunks: Sequence[Chunk],
    allowance: int,
    count_tokens: Callable[[str], int],
) -> tuple[list[str], list[str], int]:
    """Greedy fill in the given order, stopping at the first chunk that does not fit.

    Stopping rather than skipping-and-continuing is a deliberate reading of
    `BLUEPRINT_V2_4.md:102`'s "greedy fill **by priority**". If a later,
    lower-priority chunk could leapfrog a higher-priority one that happened to
    be large, the priority order would no longer describe the result, and
    `included` would be a subset the user cannot explain. Stopping makes the
    answer readable: everything up to the cut fitted, everything after it did
    not. The cut always lands between chunks, which is what makes truncation
    at an AST boundary structural here rather than a check.

    Returns `(included_ids, excluded_ids, tokens_used)`.
    """
    included: list[str] = []
    excluded: list[str] = []
    used = 0

    stopped = False
    for chunk in chunks:
        if stopped:
            excluded.append(chunk.id)
            continue
        cost = count_tokens(chunk.text)
        if used + cost <= allowance:
            included.append(chunk.id)
            used += cost
        else:
            stopped = True
            excluded.append(chunk.id)

    return included, excluded, used


def assemble(
    chunks_by_section: Mapping[SectionName, Sequence[Chunk]],
    *,
    count_tokens: Callable[[str], int],
    total_budget: int,
) -> ContextBundle:
    """Decide what fits, and report it honestly.

    Deterministic: the same inputs produce a byte-identical bundle, which is
    what `BLUEPRINT_V2_4.md:101`'s stable-prefix requirement actually asks for
    and the property most easily lost. Nothing here reads a clock, a random
    source or a session id.

    Args:
        chunks_by_section: candidate chunks per category, already in the
            order the caller wants them considered. A missing or empty entry
            is a section with nothing to offer, which is not an error.
        count_tokens: how to price text. `LLMProvider.count_tokens` in
            production; a trivial function in tests, which is the whole reason
            it is a parameter.
        total_budget: the active budget, before the reserved output buffer.

    Returns:
        A bundle whose `total_tokens` never exceeds `total_budget`, and in
        fact never exceeds `fillable_tokens(total_budget)`.
    """
    fillable = fillable_tokens(total_budget)
    filled: dict[SectionName, ContextSection] = {}

    def fill(name: SectionName, allowance: int) -> int:
        """Fill one section and return what it used."""
        included, excluded, used = _fill_one(
            chunks_by_section.get(name, ()), allowance, count_tokens
        )
        filled[name] = ContextSection(
            name=name.value,
            token_count=used,
            included=included,
            excluded=excluded,
            masked=[],
            budget=allowance,
        )
        return used

    # Pass 1 -- the fixed sections, in priority order, each allowed everything
    # still unspent. The instructions and the question are what the caller
    # actually asked to send; the tool may report that they do not fit, but it
    # may not quietly drop them to make room for code.
    remaining = fillable
    for name in FILL_PRIORITY:
        if name in FIXED_SECTIONS:
            remaining -= fill(name, remaining)

    # Pass 2 -- the elastic sections share what survives, by explicit share.
    # A deferred section is allowed nothing and takes no carry: it would
    # otherwise report an allowance on a category with no producer at all,
    # which reads as "this could have had content" and is exactly the
    # misreading `0030` decision 5 undertook to prevent.
    pool = remaining
    allocations = {
        name: int(pool * share) for name, share in ELASTIC_SHARES.items()
    }
    # Whatever the shares lost to flooring is spent rather than stranded.
    carry = pool - sum(allocations.values())
    for name in FILL_PRIORITY:
        if name in FIXED_SECTIONS:
            continue
        if name in DEFERRED_SECTIONS:
            fill(name, 0)
            continue
        allowance = allocations[name] + carry
        carry = allowance - fill(name, allowance)

    sections = [filled[name] for name in EMISSION_ORDER]
    return ContextBundle(
        sections=sections,
        total_tokens=sum(section.token_count for section in sections),
        budget=total_budget,
    )
