"""The draft-and-approve gate: the one file, and the refusal underneath it.

`0094` decision 3. The extractor writes a drafted set here; the operator opens
the file, edits it, and changes `approval` to `approved`; and
`load_approved()` -- the only way anything downstream is meant to read this --
**refuses a set that is not approved**. That refusal is a test, not a
convention.

Three properties, each deliberate:

**One fixed-key, self-overwriting file.** `0087` decision 7's rule, and the
reason it exists: a producer under `AUTOMATIONAI_DATA_DIR` that grows with use
is a fourth accumulating producer, `0038` decision 4's deferred retention rule
does not cover it, and a block proposing one halts and takes its own record.
This store is rewritten in place and never accumulates, exactly as
`config_store.py` is and for exactly the same reason. It follows that no part
of the path is ever caller-supplied, so there is no path-containment policy
here to get wrong (`run-block` section 5).

**No machine-written document is ever approved.** `write_draft` refuses a
document that claims approval, and it stays the only writer the *extractor*
may call, so a model reply can never arrive approved however the extraction
was triggered. `P13-H` adds `write_reviewed` beside it (`0101` decision 4),
which accepts either state and is reachable only from `POST /requirements` --
which is reachable only from a person acting on the served page.

`0094` decision 3 wrote this property as *"nothing in this module ever writes
the word `approved`: approval is a human edit to a file on disk, which is what
makes it mean anything"*, and `0101` decision 4 keeps it restated at the level
that mattered. The property was never *"a text editor was involved"*. It is
that approval means a human read **this** text -- which is why the page's
approve control is a separate action from its save, and why a save always
stores a draft.

**Every failure raises; none of them reads as empty.** This is the one place
this module deliberately diverges from `config_store.read_config`, which
forgives an absent or corrupt file and returns an empty configuration. That is
right there -- a missing provider config falls back to the environment. It is
wrong here: there is no safe fallback for "the engineer's approved
requirements could not be read", and the quiet answers -- no requirements, or
requirements nobody approved -- are the two failures the gate exists to
prevent.
"""

import json
import os
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from backend.app.jobs import resolve_data_dir
from backend.app.requirements.models import (
    ApprovalState,
    Requirement,
    RequirementSet,
)

#: The one file this store owns. Fixed, so the store overwrites itself.
REQUIREMENTS_FILENAME: Final = "requirements.json"

#: The sibling the atomic write lands in before `os.replace` moves it into
#: place, following `config_store.TEMP_FILENAME`. Also fixed, so a process
#: killed between the write and the replace leaves at most this one stale
#: sibling rather than accumulating them.
TEMP_FILENAME: Final = REQUIREMENTS_FILENAME + ".tmp"


class RequirementsError(Exception):
    """Base for every refusal this gate makes. Callers may catch just this."""


class RequirementsNotFoundError(RequirementsError):
    """No requirements document has been drafted yet."""


class RequirementsDocumentError(RequirementsError):
    """The document exists but could not be read as a requirement set."""


class RequirementsNotApprovedError(RequirementsError):
    """The document was read, and no human has approved it."""


def requirements_path() -> Path:
    """Where the drafted requirement set lives.

    Resolved on every call rather than at import, for the same reason
    `config_store.config_path` is: `backend/tests/conftest.py` sets
    `AUTOMATIONAI_DATA_DIR` at import time, so a path captured at module scope
    would be whatever the environment held when the process started.
    """
    return resolve_data_dir() / REQUIREMENTS_FILENAME


def write_draft(document: RequirementSet) -> Path:
    """Replace the stored set with `document`, atomically. Returns the path.

    Raises:
        RequirementsDocumentError: `document` claims to be approved.

    The write goes to a sibling temporary file and is moved into place with
    `os.replace`, which is atomic on Windows and POSIX alike; a torn file
    would otherwise be read at the gate, which is the worst moment for it.

    This replaces whatever was there, **including an approved set**, and the
    replacement is a draft. That is the safe direction: a new extraction can
    never inherit the approval a human gave to different text.
    """
    path = requirements_path()
    if document.approval is ApprovalState.APPROVED:
        raise RequirementsDocumentError(
            "this module never writes an approved requirement set: approval "
            f"is a human edit to {path}, and a machine-written approval would "
            "mean nothing"
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.parent / TEMP_FILENAME
    temp_path.write_text(
        json.dumps(document.model_dump(mode="json"), indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temp_path, path)
    return path


def write_reviewed(document: RequirementSet) -> Path:
    """Replace the stored set with one a person composed. Returns the path.

    The second writer `0101` decision 4 adds, and the **only** thing in the
    product that may store an approved document. Its one caller is
    `POST /requirements`; nothing else in this package or any other calls it.

    **It makes no refusal of its own, and that is the point rather than an
    omission.** Accepting approval is what it exists for. What keeps the
    property intact is that `write_draft` above is untouched and is still the
    only writer the extractor may call.

    The atomic write below is repeated rather than factored out of
    `write_draft` into a shared helper, deliberately: `0101` decision 4's
    whole property lives in that function's refusal, and editing it to share
    six lines would move the one body the property is written in. Six
    duplicated lines are the cheaper risk, and
    `test_requirements_route.py::test_write_draft_still_refuses_an_approved_document`
    calls `write_draft` rather than reading it, so a later edit that did move
    the refusal fails there.
    """
    path = requirements_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.parent / TEMP_FILENAME
    temp_path.write_text(
        json.dumps(document.model_dump(mode="json"), indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temp_path, path)
    return path


def read_document() -> RequirementSet:
    """The stored set, whatever its approval state.

    Raises:
        RequirementsNotFoundError: nothing has been drafted.
        RequirementsDocumentError: the file is unreadable, is not JSON, is not
            a JSON object, or does not validate -- an unknown key and a
            misspelled `approval` value included.
    """
    return read_document_at(requirements_path())


def read_document_at(path: Path) -> RequirementSet:
    """`read_document` for a set stored somewhere other than the fixed key.

    Additive at `P13-F` (`0096` decision 2), and the body is `read_document`'s
    unchanged: the store keeps exactly one fixed-key file, and this is the
    same reader pointed at a path a caller already holds. Its only caller
    outside this module is the evaluation harness, which scores twelve
    fixtures against twelve different approved sets committed beside their
    `fixture.json`.

    Raises:
        RequirementsNotFoundError: `path` does not exist.
        RequirementsDocumentError: it is unreadable, is not JSON, is not a
            JSON object, or does not validate.
    """
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise RequirementsNotFoundError(
            f"no requirements have been drafted: {path} does not exist"
        ) from exc
    except OSError as exc:
        raise RequirementsDocumentError(f"{path} could not be read: {exc}") from exc

    try:
        parsed: object = json.loads(raw)
    except ValueError as exc:
        raise RequirementsDocumentError(f"{path} is not valid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise RequirementsDocumentError(
            f"{path} holds a {type(parsed).__name__}, not a JSON object"
        )

    try:
        return RequirementSet.model_validate(parsed)
    except ValidationError as exc:
        raise RequirementsDocumentError(
            f"{path} is not a requirement set: {exc}"
        ) from exc


def load_approved() -> tuple[Requirement, ...]:
    """The approved requirements, or a refusal. **The consuming path.**

    Raises:
        RequirementsNotFoundError: nothing has been drafted.
        RequirementsDocumentError: the document could not be read.
        RequirementsNotApprovedError: it was read, and nobody approved it.

    `BLUEPRINT_V2_5.md` section 9.2 requires a human review step before
    execution. Between `P13-E` and `P13-H` this function is that step: a
    caller that wants requirements gets them only after a person has read
    them. `P13-H` replaces the text editor with a page; it does not move this
    refusal.
    """
    return load_approved_at(requirements_path())


def load_approved_at(path: Path) -> tuple[Requirement, ...]:
    """`load_approved` for a set stored somewhere other than the fixed key.

    Additive at `P13-F` (`0096` decision 2), and `load_approved()` above is
    now its fixed-key caller. The refusal it raises is the **same**
    `RequirementsNotApprovedError`, so the gate is reused rather than
    duplicated -- which is the only version of this that is safe. A second
    approval check written beside the first is a second thing to get wrong,
    and the one that is wrong would be the one nothing calls until it matters.

    Raises:
        RequirementsNotFoundError: `path` does not exist.
        RequirementsDocumentError: the document could not be read.
        RequirementsNotApprovedError: it was read, and nobody approved it.
    """
    document = read_document_at(path)
    if document.approval is not ApprovalState.APPROVED:
        raise RequirementsNotApprovedError(
            f"the requirement set in {path} is "
            f"{document.approval.value}, not approved: an engineer must read "
            "it and set \"approval\" to \"approved\" before it can be used"
        )
    return document.requirements
