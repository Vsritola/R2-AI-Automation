"""The shapes: what the model may say, and what this package vouches for.

Pure. Nothing here opens a file, reads an environment variable or makes a call
-- the same split `backend/app/requirements/models.py` draws.

`VerifiedClaim` is `DraftedRequirement`'s counterpart one agent later, and the
reasoning is identical: **the model judges only what it can judge, and the tool
supplies what must be true.** There, the model emitted `text`, `kind` and
`formalizable`, and the tool supplied the id, the source and the null
`formal_property` -- *"what makes those three properties assertions about the
machine instead of hopes about the reply"*. Here the model emits `req_id`,
`status`, `quote` and `notes`. The tool supplies `file`, `span`, `snippet`, and
every count in `summary`.

**The absences are the load-bearing part.** `file`, `span`, `snippet` and the
summary counts are deliberately missing from `VerifiedClaim`, and
`extra="forbid"` makes a reply that volunteers a line number **fail validation
and be retried** -- which is what stops the model sliding back into the option
`0096` decision 1 rejected. A model-claimed count that disagreed with its own
item list would validate against `VerificationReport.schema.json` and be
silently false; it is never asked for one.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.graph.models import Span
from backend.app.llm.structured import extract_json_object
from backend.app.requirements.models import Requirement
from backend.app.verification.spans import ContainerText, locate_quote

#: The three verdicts the agent may return at 2.0.0.
#:
#: `VerificationReport.schema.json` allows a fourth, `unverifiable`, and the
#: schema is **not** touched (`contracts/` is forbidden). It is reserved for
#: 3.0.0's engine: `BLUEPRINT_V2_5.md` section 9.2 gives it a precise meaning --
#: a construct outside the *defined verifiable subset* -- which is a statement a
#: formal engine makes about the language, where *"I read it and could not
#: tell"* is a statement a language model makes about itself and `unknown`
#: already carries it. Merging the two would make `summary.unverifiable` a
#: number nobody could interpret and would quietly claim a capability that does
#: not exist (`0096` decision 7).
VerdictStatus = Literal["pass", "fail", "unknown"]


class ClaimSetError(Exception):
    """The reply's items are not one-to-one with the approved requirements.

    Caught by the adapter's retry loop and fed back, because the model is what
    fixes it. Together the three subclasses are what make
    `summary.total == len(requirements)` an assertion about the machine rather
    than a hope about the reply (exit criterion **E5**).
    """


class UnknownRequirementError(ClaimSetError):
    """The reply judged a `req_id` that is not in the approved set."""


class MissingRequirementError(ClaimSetError):
    """An approved requirement got no verdict."""


class DuplicateClaimError(ClaimSetError):
    """One requirement got more than one verdict.

    Neither of the two refusals above catches this on its own -- a reply that
    judges `REQ-001` twice and omits nothing else passes both -- and it is the
    remaining way `summary.total` could disagree with the requirement count.
    """


class VerifiedClaim(BaseModel):
    """The four fields the model is allowed to decide."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Must be one of the approved requirements' ids. Checked in `promote`,
    #: not here: this model knows nothing about which set it is being read
    #: against, and a validator that did would need the set threaded into it.
    req_id: str = Field(min_length=1)

    status: VerdictStatus

    #: An **exact** substring of the produced code. Never a line number: there
    #: is no field for one, and `extra="forbid"` refuses a reply that invents
    #: one (`0096` decision 1).
    quote: str = Field(min_length=1)

    notes: str


class VerificationReply(BaseModel):
    """One whole reply from the verification agent."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    items: tuple[VerifiedClaim, ...] = Field(min_length=1)

    # The channel the untrusted-content declaration in
    # `backend/prompts/verify_st.md` tells the model to use when the code it is
    # reading contains text addressed to it. Same reasoning as
    # `ExtractionReply.warnings`: without somewhere for that report to land,
    # and somewhere the reviewing engineer will see it, the declaration would
    # tell the model to record something into nothing.
    warnings: tuple[str, ...] = ()


class ResolvedClaim(BaseModel):
    """One verdict after the tool has located the evidence behind it.

    Every field the model did not supply is supplied here, and each one is
    computed rather than copied: `file` and `span` come out of the search,
    `snippet` is re-read from the produced bytes *at* that span.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    req_id: str
    status: VerdictStatus
    notes: str

    #: The produced container the quotation was found in, by stored path.
    file: str

    #: Computed by `backend.app.verification.spans`, never by the model.
    span: Span

    #: The text at `span`, re-read from the produced container text.
    snippet: str


@dataclass(frozen=True)
class ClaimCounts:
    """`VerificationReport.summary`, counted from the items.

    The model is never asked for a total. This is the whole of `0096`
    decision 1's *"the tool supplies every field of summary"*, and the reason
    it matters is that a claimed count disagreeing with its own item list
    would validate against the schema and be silently false -- the family of
    failure `0077` decision 2 records.
    """

    total: int
    passed: int
    failed: int
    unknown: int

    #: Always zero at 2.0.0. The field exists because the schema requires it;
    #: the producer does not exist until 3.0.0's engine (`0096` decision 7).
    unverifiable: int = 0


# --------------------------------------------------------------------------
# The refuting run (`0115` decision 3)
#
# These three moved down from `backend/app/routes/verify.py`, where `0108`
# decision 4 declared them and `P14-F` gave them a producer. **The wire does
# not move**: the counterexample is inlined in
# `contracts/schemas/VerificationReport.schema.json` with no `$ref`, the token
# `Counterexample` appears zero times in `contracts/openapi.json`, and a
# pydantic schema is built from the class name and its fields -- neither of
# which changes when a class changes module. `test_envelope_freeze.py` is what
# proves that, not this comment.
#
# **Why they had to move at all.** `P14-I` puts a `Counterexample` on
# `RepairFailure`, and a pydantic field needs the real class at class-creation
# time, so `coordinator.py`'s call-time-import dodge is unavailable. The cycle
# is real and has three module-scope edges: `routes/verify.py` imports
# `routes/generate.py`, which imports `repair/coordinator.py` and
# `repair/models.py` -- so `repair/models.py` importing `routes/verify.py`
# would close the ring. This module is below both routes (its own imports are
# `graph.models`, `llm.structured`, `requirements.models` and
# `verification.spans`) and `repair/` already imports it, so no new edge is
# created in either direction.
#
# `VerdictStatus` above stays THREE-valued. `0109` decision 5 is untouched by
# this move, and it is the reason `P14-F` forbade this file: the fourth wire
# value is produced only by `_WIRE_STATUS` in `routes/verify.py`, at the merge,
# and widening the agent's vocabulary would be the opposite of redeeming it.
# --------------------------------------------------------------------------


class CounterexampleAssignment(BaseModel):
    """One symbol's value in one state of an engine trace."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    symbol: str

    #: The engine's own rendering -- `FALSE`, `TRUE`, `12` -- not a typed
    #: reconstruction. Deciding what an SMV enum is in JSON is a translator
    #: question and belongs to `P14-D`; a string is what the engine printed
    #: and is honest about being that.
    value: str


class CounterexampleState(BaseModel):
    """One state of an engine trace, as an assignment list.

    An **array of pairs**, never a map of symbol keys. The contract set
    carries 51 `additionalProperties: false` sites against exactly one
    free-form object -- `GraphNode.attrs`, which predates the freeze -- and a
    symbol-keyed map could not carry `additionalProperties: false` at all.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    assignments: tuple[CounterexampleAssignment, ...]


class Counterexample(BaseModel):
    """The refuting run an engine produced for one formal property."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Provenance, not decoration: `0107` decision 4 makes nuXmv a permitted
    #: user-supplied drop-in beside the digest-pinned NuSMV, so without this
    #: a trace from an unpinned binary is indistinguishable from one from the
    #: pinned one -- and `0070` decision 2's whole point is that the pin is
    #: legible downstream.
    engine: str

    #: The formal property text **as it was posed** -- the requirement's
    #: stored ST text, which is what `routes/verify.py` hands `run_property`.
    #: `P14-H` mandates the human review step that may **edit** a property
    #: before it runs, so a report naming only the requirement would silently
    #: misdescribe itself.
    #:
    #: `0108` decision 5 says *"as the engine received it"*, and `0114`
    #: finding A records that this has been false as written since `P14-G`:
    #: the `.smv` file the engine parses is built from `_resolve_property`'s
    #: rewrite into the model's own names, while this field carries the stored
    #: text. They are two different strings **on purpose** -- this one reads
    #: in the engineer's own symbol names, which is what makes it renderable
    #: to a person and feedable to the Repair agent. `0108` is frozen and is
    #: not edited; the correction lives here and in `0114`.
    property: str

    states: tuple[CounterexampleState, ...]

    #: Zero-based index into `states`: absent means a finite trace, present
    #: means the trace loops from there. Optional rather than
    #: nullable-and-required because `response_model_exclude_none` on the
    #: verification result route makes a null and an absence indistinguishable
    #: on that surface, so a `required` entry would be a lie.
    loop_start: int | None = None


def parse_verification_reply(reply: str) -> VerificationReply:
    """Extract and validate one reply.

    Raises:
        ValueError: the reply carried no JSON object.
        ValidationError: it carried one, of the wrong shape -- an unknown key,
            a missing field, or a `status` outside the three allowed.

    Both are the pair `generate_structured` catches for the generation agent
    and `extract_requirements` catches for the extraction agent, so the retry
    loop in `verify.py` is the same loop and not a second policy.
    """
    return VerificationReply.model_validate(extract_json_object(reply))


def count_claims(claims: Sequence[ResolvedClaim]) -> ClaimCounts:
    """The summary counts, derived from the items and from nothing else."""
    return ClaimCounts(
        total=len(claims),
        passed=sum(1 for claim in claims if claim.status == "pass"),
        failed=sum(1 for claim in claims if claim.status == "fail"),
        unknown=sum(1 for claim in claims if claim.status == "unknown"),
    )


def _check_claim_set(
    reply: VerificationReply, requirements: Sequence[Requirement]
) -> None:
    """The three refusals that make the item set exactly the approved set."""
    approved = [requirement.id for requirement in requirements]
    approved_ids = set(approved)
    claimed = [item.req_id for item in reply.items]

    unknown = sorted({item for item in claimed if item not in approved_ids})
    if unknown:
        raise UnknownRequirementError(
            f"the reply judged requirement id(s) that are not in the "
            f"approved set: {unknown}. The approved ids are {approved}. "
            "Return exactly one item for each of them and no others."
        )

    duplicated = sorted({item for item in claimed if claimed.count(item) > 1})
    if duplicated:
        raise DuplicateClaimError(
            f"the reply judged requirement id(s) more than once: "
            f"{duplicated}. Return exactly one item for each requirement."
        )

    missing = [item for item in approved if item not in set(claimed)]
    if missing:
        raise MissingRequirementError(
            f"the reply left requirement id(s) unjudged: {missing}. Every "
            "approved requirement needs a verdict, including the ones you "
            "cannot decide -- use \"unknown\" for those."
        )


def promote(
    reply: VerificationReply,
    *,
    requirements: Sequence[Requirement],
    containers: Sequence[ContainerText],
) -> tuple[ResolvedClaim, ...]:
    """Turn what the model said into claims the tool vouches for.

    Raises:
        ClaimSetError: the items are not one-to-one with `requirements`.
        QuoteResolutionError: a quotation resolved to nothing, or to more than
            one place. Both are fed back through the retry loop, and the model
            re-quotes -- which is what makes the guarantee *"claims get
            fixed"* rather than *"claims with bad quotes get dropped"*.
        SpanMismatchError: a computed span does not read back as the quotation
            it came from. A hard failure, deliberately outside the retry loop.

    **The order is the requirement set's, supplied by the tool.** A reply that
    returns the items in a different order is not refused -- order is not one
    of the properties `0096` decision 1 makes the machine responsible for --
    but the report it produces is in the order the engineer approved, because
    that is the order the report is read against.
    """
    _check_claim_set(reply, requirements)
    by_id = {item.req_id: item for item in reply.items}
    return tuple(
        _resolve_one(by_id[requirement.id], containers)
        for requirement in requirements
    )


def _resolve_one(
    claim: VerifiedClaim, containers: Sequence[ContainerText]
) -> ResolvedClaim:
    """One claim, with its evidence located."""
    located = locate_quote(containers, claim.quote)
    return ResolvedClaim(
        req_id=claim.req_id,
        status=claim.status,
        notes=claim.notes,
        file=located.file,
        span=located.span,
        snippet=located.snippet,
    )


__all__ = [
    "ClaimCounts",
    "ClaimSetError",
    "DuplicateClaimError",
    "MissingRequirementError",
    "ResolvedClaim",
    "UnknownRequirementError",
    "VerdictStatus",
    "VerifiedClaim",
    "VerificationReply",
    "count_claims",
    "parse_verification_reply",
    "promote",
]
