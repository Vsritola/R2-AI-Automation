"""The test-case draft-and-approve gate: the one file, and the refusal under it.

`0142` decision 5. `backend/app/requirements/review.py` copied exactly, names
changed: the drafter writes a set here, a person opens the page and approves
it, and `load_approved_document()` -- the only way anything downstream is
meant to read these cases -- **refuses a set that is not approved**. That
refusal is a test, not a convention.

The three properties `review.py`'s docstring states hold here for the same
reasons, and two of them are worth restating in this package's own terms:

**One fixed-key, self-overwriting file.** `sitl-cases.json` is the **fifth**
fixed-key file under `AUTOMATIONAI_DATA_DIR`, beside `llm-config.json`,
`verification-config.json`, `requirements.json` and `sitl-config.json`. It is
rewritten in place and never accumulates, so it is **not a new accumulating
producer** and `0038` decision 4's deferred retention rule is not engaged --
`0087` decision 7's rule, which puts a non-accumulating file outside the
producer count. It follows that no part of the path is ever caller-supplied,
so there is no path-containment policy here to get wrong (`run-block`
section 5).

**No machine-written set is ever approved.** `write_draft` refuses a set that
claims approval, and it is the only writer the drafting task may call, so a
model reply can never arrive approved however the drafting was triggered.
`write_reviewed` beside it accepts either state and is reachable only from
`POST /sitl/cases` -- which is reachable only from a person acting on the
served page, behind the session token. `promote` in `cases.py` builds a
`DRAFT` unconditionally, so the property holds in both places rather than in
one.

`load_approved_document` is the **consuming** read, and its caller is the run
executor: `run.approved_or_refuse` (`P16-G`, `0144` decision 2) reads the
approved document ONCE and takes both the cases it compares the posted batch
against and the requirements digest it checks from that one read (`P16R-A`,
closing intake C17). `load_approved` is the same read narrowed to the cases.
The refusal shipped here ahead of its consumer because the refusal is what
makes the gate a gate, and a gate written later beside a consumer that already
read the file is one written too late.
"""

import json
import os
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from backend.app.jobs import resolve_data_dir
from backend.app.requirements.models import ApprovalState
from backend.app.sitl.cases import SitlCaseSet, SitlTestCase

#: The one file this store owns. Fixed, so the store overwrites itself.
SITL_CASES_FILENAME: Final = "sitl-cases.json"

#: The sibling the atomic write lands in before `os.replace` moves it into
#: place, following `config_store.TEMP_FILENAME`. Also fixed, so a process
#: killed between the write and the replace leaves at most this one stale
#: sibling rather than accumulating them.
TEMP_FILENAME: Final = SITL_CASES_FILENAME + ".tmp"


class SitlCasesError(Exception):
    """Base for every refusal this gate makes. Callers may catch just this."""


class SitlCasesNotFoundError(SitlCasesError):
    """No test-case set has been drafted yet."""


class SitlCasesDocumentError(SitlCasesError):
    """The document exists but could not be read as a test-case set."""


class SitlCasesNotApprovedError(SitlCasesError):
    """The document was read, and no human has approved it."""


def stored_form(case_set: SitlCaseSet) -> dict[str, object]:
    """The JSON this store writes: **absent is omitted, null is preserved.**

    `run-block` section 6.4, decided in flight and pinned by
    `test_case_store_round_trips_every_optional_shape`: reversible, and no
    public contract moves -- the wire is the route's `response_model`, and
    this is the on-disk form.

    A plain `model_dump(mode="json")` writes `"cycles": null` for a wait step
    that carries `ms`, and `_no_explicit_null` then **refuses that document on
    the way back in**: the parked `SitlTestCase.schema.json` types those
    optional fields `string`, `integer` and `number` with no null, so an
    absent optional is omitted and never sent as null. A store that cannot
    read the file it just wrote is the worst version of this, and it is what
    the first draft of this module did.

    `exclude_none=True` -- the form `test_envelope_freeze.py`'s populated
    round trip uses for `SitlRunRequest` -- is **not** the right answer here,
    and the difference is why this is written down. It drops a *legitimately*
    null value too: the file types `value` and `expected_value` as `{}`,
    which keeps accepting null, and both are **required**, so dropping one
    writes a document that neither the schema nor the model will read. That
    pin never meets the case, because `_populated_case()` carries no null and
    a request is never read back; a store is read back every time.

    `exclude_unset` is exact in both directions and **cannot drop a required
    field**, because a required field is by construction always in
    `model_fields_set` -- it had to be supplied for the model to validate at
    all. What it drops is exactly the optional-with-a-default fields nobody
    set, which is exactly what the schema says to omit.
    """
    return case_set.model_dump(mode="json", exclude_unset=True)


def cases_path() -> Path:
    """Where the drafted test-case set lives.

    Resolved on every call rather than at import, for the same reason
    `requirements_path` is: `backend/tests/conftest.py` sets
    `AUTOMATIONAI_DATA_DIR` at import time, so a path captured at module scope
    would be whatever the environment held when the process started.
    """
    return resolve_data_dir() / SITL_CASES_FILENAME


def write_draft(case_set: SitlCaseSet) -> Path:
    """Replace the stored set with `case_set`, atomically. Returns the path.

    Raises:
        SitlCasesDocumentError: `case_set` claims to be approved.

    The write goes to a sibling temporary file and is moved into place with
    `os.replace`, which is atomic on Windows and POSIX alike; a torn file
    would otherwise be read at the gate, which is the worst moment for it.

    This replaces whatever was there, **including an approved set**, and the
    replacement is a draft. That is the safe direction: a new drafting run can
    never inherit the approval a human gave to different cases.
    """
    path = cases_path()
    if case_set.approval is ApprovalState.APPROVED:
        raise SitlCasesDocumentError(
            "this module never writes an approved test-case set: approval "
            f"is a human edit to {path}, and a machine-written approval would "
            "mean nothing"
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.parent / TEMP_FILENAME
    temp_path.write_text(
        json.dumps(stored_form(case_set), indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temp_path, path)
    return path


def write_reviewed(case_set: SitlCaseSet) -> Path:
    """Replace the stored set with one a person reviewed. Returns the path.

    The second writer, and the **only** thing in the product that may store an
    approved test-case set. Its one caller is `POST /sitl/cases`; nothing else
    in this package or any other calls it.

    **It makes no refusal of its own, and that is the point rather than an
    omission.** Accepting approval is what it exists for. What keeps the
    property intact is that `write_draft` above is untouched and is still the
    only writer the drafting task may call.

    That is still true after `P16R-D`, and it is worth saying which way:
    `POST /sitl/cases` refuses a set whose case ids are not all distinct
    (`ERR_SITL_CASES_DUPLICATE_ID` at `422`, `0165` decision 3, closing
    `DEF-67`) **in the route, before this function is called** -- not here.
    The refusal was put at the caller rather than in this writer for the reason
    the paragraph above gives: this function's whole contract is that it stores
    what a person reviewed without second-guessing it, and a rule added here
    would be the first exception to that. `DEF-67`'s register entry quoted this
    docstring's "makes no refusal of its own" as part of the defect; the entry
    closes with the sentence still true.

    The atomic write below is repeated rather than factored out of
    `write_draft` into a shared helper, deliberately and for the reason
    `review.py`'s twin gives: the whole property lives in that function's
    refusal, and editing it to share six lines would move the one body the
    property is written in. Six duplicated lines are the cheaper risk, and the
    route test that calls `write_draft` with an approved set rather than
    reading it fails if a later edit does move the refusal.
    """
    path = cases_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.parent / TEMP_FILENAME
    temp_path.write_text(
        json.dumps(stored_form(case_set), indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temp_path, path)
    return path


def read_document() -> SitlCaseSet:
    """The stored set, whatever its approval state.

    Raises:
        SitlCasesNotFoundError: nothing has been drafted.
        SitlCasesDocumentError: the file is unreadable, is not JSON, is not a
            JSON object, or does not validate -- an unknown key and a
            misspelled `approval` value included.
    """
    return read_document_at(cases_path())


def read_document_at(path: Path) -> SitlCaseSet:
    """`read_document` for a set stored somewhere other than the fixed key.

    The store keeps exactly one fixed-key file, and this is the same reader
    pointed at a path a caller already holds -- `read_document_at`'s shape one
    package over, kept so a later harness can score fixtures the way the
    requirements one already does.

    Raises:
        SitlCasesNotFoundError: `path` does not exist.
        SitlCasesDocumentError: it is unreadable, is not JSON, is not a JSON
            object, or does not validate.
    """
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise SitlCasesNotFoundError(
            f"no test cases have been drafted: {path} does not exist"
        ) from exc
    except OSError as exc:
        raise SitlCasesDocumentError(f"{path} could not be read: {exc}") from exc

    try:
        parsed: object = json.loads(raw)
    except ValueError as exc:
        raise SitlCasesDocumentError(f"{path} is not valid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise SitlCasesDocumentError(
            f"{path} holds a {type(parsed).__name__}, not a JSON object"
        )

    try:
        return SitlCaseSet.model_validate(parsed)
    except ValidationError as exc:
        raise SitlCasesDocumentError(
            f"{path} is not a test-case set: {exc}"
        ) from exc


def load_approved_document() -> SitlCaseSet:
    """The approved test-case document, or a refusal. **The consuming path.**

    Raises:
        SitlCasesNotFoundError: nothing has been drafted.
        SitlCasesDocumentError: the document could not be read.
        SitlCasesNotApprovedError: it was read, and nobody approved it.

    `BLUEPRINT_V2_5.md` section 9.2 requires a human review step before
    execution, and a test case is the thing that will drive writes into a
    controller -- so this is the strictest place that step could sit. The
    caller is the run executor, `run.approved_or_refuse` (`P16-G`).

    **The whole document, not the cases alone** (`P16R-A`, closing intake
    C17): the run compares the posted batch against `cases` and checks
    `requirements_digest` against the requirements as they read now, and both
    decisions are made over this ONE read. Reading the cases here and the
    digest from a second `read_document` left a window in which a draft
    landing between the two reads carried the current digest past a set that
    was approved against requirements that had moved.
    """
    return load_approved_document_at(cases_path())


def load_approved() -> tuple[SitlTestCase, ...]:
    """The approved test cases, or a refusal: `load_approved_document`
    narrowed to its `cases`.

    The name `0143` gave the gate, kept for a reader that needs the cases and
    not the digest. The product's one consumer, `run.approved_or_refuse`, reads
    the whole document since `P16R-A`, so this narrower form has no caller in
    the product today; it shares the refusal body rather than repeating it.

    Raises:
        SitlCasesNotFoundError: nothing has been drafted.
        SitlCasesDocumentError: the document could not be read.
        SitlCasesNotApprovedError: it was read, and nobody approved it.
    """
    return load_approved_at(cases_path())


def load_approved_at(path: Path) -> tuple[SitlTestCase, ...]:
    """`load_approved` for a set stored somewhere other than the fixed key.

    The refusal is `load_approved_document_at`'s and is not repeated here, so
    the gate is reused rather than duplicated -- which is the only version of
    this that is safe. A second approval check written beside the first is a
    second thing to get wrong, and the one that is wrong would be the one
    nothing calls until it matters.

    Raises:
        SitlCasesNotFoundError: `path` does not exist.
        SitlCasesDocumentError: the document could not be read.
        SitlCasesNotApprovedError: it was read, and nobody approved it.
    """
    return load_approved_document_at(path).cases


def load_approved_document_at(path: Path) -> SitlCaseSet:
    """`load_approved_document` for a set stored somewhere other than the
    fixed key. **The one body the approval refusal is written in.**

    Raises:
        SitlCasesNotFoundError: `path` does not exist.
        SitlCasesDocumentError: the document could not be read.
        SitlCasesNotApprovedError: it was read, and nobody approved it.
    """
    case_set = read_document_at(path)
    if case_set.approval is not ApprovalState.APPROVED:
        raise SitlCasesNotApprovedError(
            f"the test-case set in {path} is "
            f"{case_set.approval.value}, not approved: an engineer must read "
            "it and set \"approval\" to \"approved\" before it can be run"
        )
    return case_set
