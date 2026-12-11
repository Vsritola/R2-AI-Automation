"""The shapes: what the model may say, and what this package produces.

Pure. Nothing here opens a file, reads an environment variable or makes a
call, so every rule below is testable without a `tmp_path` and without a
provider -- the same split `backend/app/context/__init__.py` draws between
`budget` (pure) and `sources` (the adapter).

`Requirement` mirrors `contracts/schemas/Requirement.schema.json` field for
field. That file is consumed, never amended (`0094` decision 5): the tests
validate emitted objects against the **tracked** schema rather than against a
copy of it, so a divergence between this module and that file fails a test
instead of going unnoticed.
"""

import enum
from typing import Final

from pydantic import BaseModel, ConfigDict, Field

from backend.app.llm.structured import extract_json_object


class RequirementKind(enum.StrEnum):
    """The three values `Requirement.schema.json` allows for `kind`."""

    FUNCTIONAL = "functional"
    SAFETY = "safety"
    TIMING = "timing"


class ApprovalState(enum.StrEnum):
    """Whether a human has approved the drafted set."""

    DRAFT = "draft"
    APPROVED = "approved"


# NOTE: a string state, not an `approved: bool`, and the reason is Pydantic's
# bool coercion rather than taste. `"approved": "yes"` and `"approved": 1` both
# validate as `True`, so a hand-edited file could approve itself by accident in
# the one direction that matters. `ApprovalState` refuses anything that is not
# exactly `draft` or `approved`, and a refusal here reads as "not approved" at
# the gate below. The word `draft` also says what the document *is*, where
# `approved: false` reads as "not written yet".


#: `REQ-001`, `REQ-002`, ... Assigned by this package, never by the model --
#: see `DraftedRequirement`. Zero-padded so a review list sorts the way it
#: reads.
REQUIREMENT_ID_FORMAT: Final = "REQ-{index:03d}"


def requirement_id(index: int) -> str:
    """The id of the `index`-th requirement in a set, counting from 1."""
    if index < 1:
        raise ValueError(f"requirement index must be at least 1, got {index}")
    return REQUIREMENT_ID_FORMAT.format(index=index)


class Requirement(BaseModel):
    """One requirement, matching `contracts/schemas/Requirement.schema.json`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    kind: RequirementKind
    source: str = Field(min_length=1)
    formalizable: bool

    # `0094` decision 5: the extractor sets `formalizable` -- a judgement about
    # whether a formal statement is *possible* -- and leaves this null. Writing
    # the invariant/LTL/CTL string is 3.0.0's translation layer, which `P13-K`
    # only spikes; a value here at 2.0.0 would have nothing to consume it and
    # no engine to check it against. Nullable and absent from the schema's
    # `required` list, so leaving it null is not a contract movement.
    formal_property: str | None = None


class DraftedRequirement(BaseModel):
    """The three fields the model is allowed to decide."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str = Field(min_length=1)
    kind: RequirementKind
    formalizable: bool


# NOTE: `id`, `source` and `formal_property` are deliberately absent, and
# `extra="forbid"` makes a reply that carries them fail validation and be fed
# back through the retry loop. The model judges only what it can judge. The
# tool supplies what must be *true*: an id unique by construction, a `source`
# naming where the text actually came from rather than where a model said it
# came from, and a null `formal_property`. That is what makes those three
# properties assertions about the machine instead of hopes about the reply.


class ExtractionReply(BaseModel):
    """One whole reply from the requirement-extraction agent."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    requirements: tuple[DraftedRequirement, ...] = Field(min_length=1)

    # The channel the untrusted-content declaration in
    # `backend/prompts/requirements.md` tells the model to use when the
    # specification contains text addressed to it. Without somewhere for that
    # report to land, and somewhere the reviewing engineer will see it, the
    # declaration would tell the model to record something into nothing.
    warnings: tuple[str, ...] = ()


class RequirementSet(BaseModel):
    """The drafted set as it is stored for review."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    approval: ApprovalState = ApprovalState.DRAFT
    source: str = Field(min_length=1)
    requirements: tuple[Requirement, ...] = ()
    warnings: tuple[str, ...] = ()


def parse_extraction_reply(reply: str) -> ExtractionReply:
    """Extract and validate one reply.

    Raises:
        ValueError: the reply carried no JSON object.
        ValidationError: it carried one, of the wrong shape.

    Both are what `backend.app.llm.structured.generate_structured` catches for
    the generation agent, and the loop in `extract.py` catches the same pair
    for the same reason.
    """
    return ExtractionReply.model_validate(extract_json_object(reply))


def promote(
    drafted: ExtractionReply, *, source: str
) -> tuple[Requirement, ...]:
    """Turn what the model said into `Requirement` objects the tool vouches for.

    `id` is positional and unique by construction, `source` is the caller's,
    and `formal_property` is null on every one.
    """
    return tuple(
        Requirement(
            id=requirement_id(index),
            text=item.text,
            kind=item.kind,
            source=source,
            formalizable=item.formalizable,
            formal_property=None,
        )
        for index, item in enumerate(drafted.requirements, start=1)
    )
