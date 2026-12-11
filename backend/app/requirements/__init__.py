"""Requirement extraction: free text in, an approved `Requirement[]` out.

Block `P13-E`; the answers that shape it are `0094` decisions 2 to 5.

**At `P13-E` there was no HTTP route, and that was the decision, not an
omission** (`0094` decision 2). `contracts/schemas/Requirement.schema.json`
had sat on disk with no producer since `0026` decision 5 parked it; this
package is that producer and is *not* its server. `0087` decision 2 refused
`VerifyRequest` a `requirements` field because `Requirement[]` had no
producer, and giving it one did not reopen that: the producer and the
consumer meet in Python at `P13-F`, not on the wire. `P13-H` was the block
that would draw a page, discover what the page actually needs, and design the
address under its own record -- and it did (`0101`):
`backend/app/routes/requirements.py` now drafts, reads, replaces and
formalizes the set on the wire. Adding a route *here*, earlier, would have
frozen a URL shape before anything could tell us what it should be. The
opening sentence of this paragraph made the no-route claim in the present
tense until `P15R-L` (P15D-09).

**Four** modules, split along the line `0030` draws between an algorithm and a
read boundary, the same way `backend/app/context/` is. The count is stated
beside the list rather than left implicit, because a count restated beside a
set that grows is exactly the line `CLAUDE.md` warns gets carried forward false:

- `models` is pure. The shapes, the enum values, the id rule, and the
  promotion of what a model said into what the tool vouches for.
- `extract` is the provider adapter. One call, the shared bounded-retry
  budget, and the specification text framed as untrusted content.
- `review` is the filesystem adapter and the gate. One fixed-key file, and
  `load_approved()`, which **refuses a set no human has approved**.
- `formalize` is the second provider adapter, added at `P14-G` (`0113`). It
  writes `Requirement.formal_property`, which `0094` decision 5 left null with
  the note that 3.0.0 would fill it, and it is the first thing in the product
  to read `formalizable`. Its shape check is pure and lives beside the call,
  because a drafted property is checked for well-formedness and for naming only
  signals the drafter was shown -- and for nothing else: **no process is
  started here** (`0113` decision 5).

The whole point of the third one is the refusal. `BLUEPRINT_V2_5.md` section
9.2 requires a human review step before execution, and `0081` decision 3 names
this same draft-then-approve machinery as what 3.0.0 reuses for formal
properties. Building it here rather than at `P13-H` is what keeps `P13-F` from
being built against a machine with no concept of approval.
"""

from backend.app.requirements.extract import (
    REQUIREMENTS_TEMPLATE_ID,
    build_extraction_prompt,
    draft_requirements,
    extract_requirements,
    render_requirements_prompt,
)
from backend.app.requirements.formalize import (
    FORMALIZE_TEMPLATE_ID,
    DraftedProperty,
    FormalizationReply,
    PropertyShapeError,
    apply_properties,
    build_formalization_prompt,
    check_property,
    code_identifiers,
    code_shown,
    formalizable_requirements,
    formalize_requirements,
    parse_formalization_reply,
    render_formalize_prompt,
)
from backend.app.requirements.models import (
    ApprovalState,
    DraftedRequirement,
    ExtractionReply,
    Requirement,
    RequirementKind,
    RequirementSet,
    parse_extraction_reply,
    promote,
    requirement_id,
)
from backend.app.requirements.review import (
    REQUIREMENTS_FILENAME,
    RequirementsDocumentError,
    RequirementsError,
    RequirementsNotApprovedError,
    RequirementsNotFoundError,
    load_approved,
    read_document,
    requirements_path,
    write_draft,
)

__all__ = [
    "FORMALIZE_TEMPLATE_ID",
    "REQUIREMENTS_FILENAME",
    "REQUIREMENTS_TEMPLATE_ID",
    "ApprovalState",
    "DraftedProperty",
    "DraftedRequirement",
    "ExtractionReply",
    "FormalizationReply",
    "PropertyShapeError",
    "Requirement",
    "RequirementKind",
    "RequirementSet",
    "RequirementsDocumentError",
    "RequirementsError",
    "RequirementsNotApprovedError",
    "RequirementsNotFoundError",
    "apply_properties",
    "build_extraction_prompt",
    "build_formalization_prompt",
    "check_property",
    "code_identifiers",
    "code_shown",
    "draft_requirements",
    "extract_requirements",
    "formalizable_requirements",
    "formalize_requirements",
    "load_approved",
    "parse_extraction_reply",
    "parse_formalization_reply",
    "promote",
    "read_document",
    "render_formalize_prompt",
    "render_requirements_prompt",
    "requirement_id",
    "requirements_path",
    "write_draft",
]
