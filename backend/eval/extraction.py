"""Drafting the fixtures' requirement sets through the product's extractor.

`0096` decision 2. The twelve scoring fixtures are verified against
requirements that were **extracted live** from each fixture's own `prompt`,
read and approved by a person, and committed beside `fixture.json`. The
rejected alternative was hand-writing them, and the reason it was rejected is
worth keeping next to the code: the person who planted the defect would also
be writing the requirement that finds it, which contaminates the number in the
direction that flatters it.

This is also what puts `P13-E`'s draft-and-approve gate to its intended use for
the first time, and it exercises the first three stages of `0081` decision 5's
accept-when 1 -- free text, requirements, generation, report -- on real
artifacts rather than on a diagram.

**The ordering is hard and the guard below is why it cannot be got wrong.**
`ReplayProvider` keys on the assembled prompt, and the assembled *verification*
prompt contains the requirements -- so the sets must be approved and committed
**before** any verification reply is recorded, or every replay misses. Worse,
`write_draft` replaces whatever is there *including an approved set* with a
draft, so re-running an extraction after approval destroys the approval. That
is the safe direction for the product's own store (a new extraction can never
inherit approval given to different text) and it makes the sequence
non-optional. Here the same hazard is closed **mechanically**:
`write_fixture_requirements` refuses to overwrite an approved file at all.
"""

import json
from pathlib import Path

from backend.app.llm.provider import LLMProvider
from backend.app.requirements.models import ApprovalState, RequirementSet
from backend.app.requirements.review import (
    RequirementsDocumentError,
    RequirementsNotFoundError,
    read_document_at,
)
from backend.app.requirements.extract import (
    REQUIREMENTS_TEMPLATE_ID,
    extract_requirements,
)
from backend.eval.defects import LoadedFixture
from backend.eval.task import EvalTask
from backend.eval.verification import requirements_path

__all__ = [
    "REQUIREMENTS_TEMPLATE_ID",
    "approved_already",
    "approved_already_at",
    "draft_for_fixture",
    "draft_for_task",
    "requirement_source",
    "task_requirement_source",
    "write_fixture_requirements",
    "write_requirements_at",
]


def requirement_source(item: LoadedFixture) -> str:
    """What every requirement drafted for this fixture records as its origin.

    Stamped by the tool, never by the model (`0094` decision 5's discipline):
    a requirement cannot claim an origin the tool did not give it. Names the
    field it really came from rather than the directory, because the fixture
    file holds several strings and only one of them was read.
    """
    return f"eval/defects/{item.id}/fixture.json#prompt"


async def draft_for_fixture(
    provider: LLMProvider, item: LoadedFixture
) -> RequirementSet:
    """Extract one fixture's requirements from its own `prompt`. Unapproved.

    Touches no disk: `extract_requirements` is the half of the product's
    extraction path that makes the call and validates the reply, and
    `draft_requirements` -- the half that writes -- is deliberately **not**
    used, because it writes to the product's fixed-key store under
    `AUTOMATIONAI_DATA_DIR` and this harness writes only where the caller
    pointed it.
    """
    return await extract_requirements(
        provider, item.fixture.prompt, source=requirement_source(item)
    )


def task_requirement_source(path: Path) -> str:
    """`requirement_source` for a golden generation task, from its real file.

    `P13-L`, `0105` decision 5. Names the field it really came from for the
    same reason the fixture form does: a task file holds several strings and
    only `prompt` was read. The two sources are deliberately distinguishable
    at a glance, because a requirement set drafted from a task and one drafted
    from a fixture are verified against different code and must never be
    confused for one another.

    Takes the **path** rather than the task, and that is not incidental. A
    task's filename carries an ordering prefix its id does not
    (`01-pump-runtime-hours.json` holds `pump-runtime-hours`), so a source
    assembled from the id would name a file that does not exist -- a
    requirement claiming an origin the tool never gave it, which is exactly
    what `0094` decision 5 forbids. `task_paths` is what supplies the real
    one.
    """
    return f"{path.as_posix()}#prompt"


async def draft_for_task(
    provider: LLMProvider, task: EvalTask, *, path: Path
) -> RequirementSet:
    """Extract one golden task's requirements from its own `prompt`. Unapproved.

    The same call `draft_for_fixture` makes, from the same half of the
    product's extraction path, differing only in which prompt is read and what
    origin is stamped. `0096` decision 2's ordering constraint applies here
    unchanged and for the identical mechanical reason: the assembled
    *verification* prompt contains the requirements, so these sets must be
    approved and committed **before** any verification reply is recorded, or
    every replay of the golden-task arm misses forever.
    """
    return await extract_requirements(
        provider, task.prompt, source=task_requirement_source(path)
    )


def approved_already_at(path: Path) -> bool:
    """Whether an **approved** requirement set already sits at `path`.

    Exists so the refusal below can be made **before any call is spent**, not
    after. `write_requirements_at` runs at the end of a target's extraction,
    by which time the model has already answered and been paid for; a guard
    that only fires there protects the operator's approval and not their
    money. `run_extract` checks every target with this first and refuses the
    whole run.

    Generalised from `approved_already` at `P13-L` so the golden-task arm
    reaches the **same** check rather than a second copy of it. A second
    approval guard written beside the first is a second thing to get wrong,
    and the one that is wrong would be the one nothing calls until it matters
    -- `load_approved_at`'s reasoning, one layer out.
    """
    try:
        return read_document_at(path).approval is ApprovalState.APPROVED
    except (RequirementsNotFoundError, RequirementsDocumentError):
        # Absent or unparseable is not approved. Unreadable is deliberately
        # not a refusal: refusing to replace a file nothing can parse would
        # leave no way forward.
        return False


def approved_already(directory: Path) -> bool:
    """`approved_already_at` for a set stored beside a fixture's `fixture.json`."""
    return approved_already_at(requirements_path(directory))


def write_fixture_requirements(directory: Path, document: RequirementSet) -> Path:
    """Write a **draft** set beside `fixture.json`, and return where it went."""
    return write_requirements_at(requirements_path(directory), document)


def write_requirements_at(path: Path, document: RequirementSet) -> Path:
    """Write a **draft** set to `path`, and return where it went.

    Raises:
        ValueError: `document` claims to be approved -- nothing machine-written
            is ever approved, exactly as `review.write_draft` refuses it, and
            for the same reason: approval is a human edit to a file on disk,
            and a machine-written approval would mean nothing.
        FileExistsError: an **approved** set is already there. This is the
            guard that makes the ordering constraint a property of the machine
            rather than a rule in a document. Re-running an extraction after
            approval would silently destroy the operator's work and invalidate
            every recorded verification reply keyed to it; refusing costs a
            deliberate `rm` and buys the whole sequence.
    """
    if document.approval is ApprovalState.APPROVED:
        raise ValueError(
            "this harness never writes an approved requirement set: approval "
            "is a human edit to the committed file, and a machine-written "
            "approval would mean nothing"
        )

    try:
        existing = read_document_at(path)
    except RequirementsNotFoundError:
        existing = None
    except RequirementsDocumentError:
        # Unreadable is not approved, and refusing to replace a file nothing
        # can parse would leave no way forward. It is replaced, and the
        # replacement is a draft.
        existing = None
    if existing is not None and existing.approval is ApprovalState.APPROVED:
        raise FileExistsError(
            f"{path.as_posix()} already holds an APPROVED requirement set. "
            "Re-extracting would replace it with a draft and destroy the "
            "approval, and every verification reply recorded against it would "
            "then replay as a miss. Delete the file by hand if that is really "
            "what you want."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(document.model_dump(mode="json"), indent=2) + "\n",
        encoding="utf-8",
    )
    return path
