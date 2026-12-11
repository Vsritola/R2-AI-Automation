"""Drafting the fixtures' formal properties through the product's formalizer.

`0117` decisions 5, 7 and 8. The twelve scoring fixtures carry **no** formal
property -- 0 of 32 requirements, measured at `P14-J`'s gate -- and the prover
is gated on exactly that: `routes/verify.engine_verdicts` returns `{}` when the
posed set is empty, and `repair/coordinator.run_repair_loop` runs the prover
only `if prove is not None and posed`. So prover-on is not a switch to throw;
it is twelve properties that have to be written first, and this module is where
they are written.

**Drafted, never hand-authored.** `0117` decision 7: the drill is an acceptance
test of the shipped product, and a hand-written property measures the operator
instead of the product. Every property here comes out of `P14-G`'s formalizer
through the product's own `formalize_requirements`, over a prompt
`build_prompt_payload` assembled -- the same call `POST /requirements/formalize`
makes, differing only in which store and which project it is pointed at.

**Why the properties live in a sibling directory rather than in
`eval/defects/*/requirements.json`** (`0117` decision 5). With the fixture
corpus byte-unchanged, `verify-precision-v1` **is** the prover-off arm rather
than something that resembles it, and the two arms differ by exactly one file
that exists in one of them. `eval/task-requirements/` is the exact precedent,
one release earlier and for a weaker reason (`0105` decision 5).

**`0116` decision 5's trap, and why the drafted path closes it.**
`check_property` validates against `code_identifiers(code_shown(prompt))`,
built from the code selected out of the ingested project graph -- the original
code, not the model's answer -- so a drafted property **cannot** name a
generated-only symbol: the drafter is refused and retried inside
`formalize_requirements`' own budget. A hand-edited property is never
re-validated, which is how `P14-I`'s drill came to pose a property naming a
symbol only the generated code introduced. Binding on this harness: the
approval step may **reject** a property but may not retype it, and a property
that must change is re-drafted. `refusals_in` below is what publishes the
count of refusals the mechanism made, because a refusal is the mechanism
working and a zero is worth knowing too (`0117` decision 8).

**The ordering is `0096` decision 2's, re-adopted.** Draft, stop, approve,
commit, then record. It does not mechanically bite on the *verification*
transcripts -- a formal property changes no assembled prompt in the product,
measured at the gate -- but the **repair** arm's transcripts are recorded
against code the prover's verdict shaped, and a property changed after those
are recorded invalidates them exactly as `0096` decision 2 describes. Closed
mechanically here the way `extraction.write_requirements_at` closes its own:
`write_properties_at` refuses to write an approved document and refuses to
replace one.

**Nothing is written under `AUTOMATIONAI_DATA_DIR`**, on the rule the three
harness modules beside this one state and `test_eval_replay.py` asserts
mechanically. Every directory this module writes into is one the caller handed
it.
"""

import json
import os
import shutil
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from backend.app.apply import ApplyResult
from backend.app.context.sources import build_prompt_payload
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import LLMProvider
from backend.app.llm.structured import build_retry_prompt
from backend.app.requirements.formalize import (
    require_fixed_sections_delivered,
    FORMALIZE_TEMPLATE_ID,
    build_formalization_prompt,
    formalizable_requirements,
    formalize_requirements,
    render_formalize_prompt,
)
from backend.app.requirements.models import (
    ApprovalState,
    Requirement,
    RequirementSet,
)
from backend.eval.defects import LoadedFixture
from backend.eval.transcript import Transcript

__all__ = [
    "FORMALIZE_TEMPLATE_ID",
    "PropertySet",
    "PropertiesDocumentError",
    "PropertiesError",
    "PropertiesNotApprovedError",
    "PropertiesNotFoundError",
    "approved_properties_at",
    "build_applied_corpus",
    "draft_for_fixture",
    "drafted_properties",
    "load_approved_properties",
    "merge_properties",
    "properties_path",
    "property_source",
    "read_properties_at",
    "refusals_in",
    "working_directory",
    "write_properties_at",
]


#: One rendering of the product's own retry prompt, with two placeholders
#: nothing else in it can contain. **Derived, never re-typed**: `refusals_in`
#: recovers a failure by finding the text `build_retry_prompt` wrapped it in,
#: and a hand-copied marker would go stale the moment that wording changed --
#: silently, and in the direction that reports zero refusals.
_RETRY_SAMPLE = build_retry_prompt("\x00PROMPT\x00", "\x00ERROR\x00")

#: What the product writes immediately before the failure, and immediately
#: after it. The pair brackets the error text exactly.
_RETRY_HEADER = _RETRY_SAMPLE.split("\x00ERROR\x00")[0].split("\x00PROMPT\x00")[1]
_RETRY_FOOTER = _RETRY_SAMPLE.split("\x00ERROR\x00")[1]

#: The substrings that distinguish a `check_property` refusal from the other
#: two things that spend an attempt: a pydantic `ValidationError` on the reply
#: shape, and `_check_reply`'s own id refusals ("is not one of the requirement
#: ids you were given", "appears twice"). Matched against the error text the
#: retry prompt carries verbatim, which is the only record of it that survives
#: the run -- `formalize_requirements` folds all three into one budget and
#: returns none of them.
_REFUSAL_MARKERS = (
    "is not permitted in a formal property",
    "are not in the code you were shown",
    "the property is empty",
    "the property states nothing",
    "closes a parenthesis it never opened",
    "parenthesis(es) unclosed",
    "carries no expression after it",
)


class PropertiesError(Exception):
    """Base for the three refusals a properties file can make."""


class PropertiesNotFoundError(PropertiesError):
    """No properties file at that path."""


class PropertiesDocumentError(PropertiesError):
    """A properties file that will not parse, or does not match the model."""


class PropertiesNotApprovedError(PropertiesError):
    """A properties file that parses but is still a draft."""


class PropertySet(BaseModel):
    """One fixture's drafted formal properties, as the sibling file holds them.

    `0117` decision 5's shape: *"an `approval` field and a
    `req_id -> formal_property` map"*. Everything else here is provenance the
    tool stamps and the model never touches, on `0094` decision 5's discipline
    -- a stored property cannot claim an origin the tool did not give it.

    `extra="forbid"` for `EvalTask`'s reason: an unknown field is a load-time
    refusal rather than a value silently ignored.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The fixture these properties are posed against. Names the file too, so
    #: a file moved under the wrong name is caught by `read_properties_at`.
    fixture_id: str = Field(min_length=1)

    #: **Never written as APPROVED by this harness.** Approval is a human edit
    #: to the committed file, exactly as `RequirementSet`'s is, and for the
    #: recorded reason: a machine-written approval would mean nothing.
    approval: ApprovalState = ApprovalState.DRAFT

    #: The requirement set these ids come from, named by its real path.
    source: str = Field(min_length=1)

    #: `req_id -> formal_property`. May be empty: a model that can formalize
    #: nothing against the code it was shown is answering correctly, and
    #: `FormalizationReply.properties` says so in the same words.
    properties: dict[str, str] = Field(default_factory=dict)

    #: The formalizer's own warnings plus `_declined_warnings`' sentence for
    #: every requirement that was asked about and got no property.
    warnings: tuple[str, ...] = ()

    #: Provider calls this draft cost. One on a clean first attempt; more when
    #: the shape check or the reply validator sent it back.
    attempts: int = Field(default=1, ge=1)

    #: Every `check_property` refusal the drafting run made, verbatim, as
    #: `refusals_in` recovered it from the recorded retry prompts. Published
    #: rather than counted away: `0117` decision 8 requires the count, *"and a
    #: zero would be worth knowing too"*.
    refusals: tuple[str, ...] = ()


@contextmanager
def working_directory(path: Path) -> Iterator[None]:
    """Run a block with the process working directory moved onto `path`.

    `0118` decision 2's mechanical constraint, met with the smallest tool that
    meets it. `resolve_readable_source` resolves a stored path as
    `Path.cwd() / candidate` and `resolve_project_dir` returns a directory
    **relative to the process working directory**, so a corpus that is not
    under the working directory cannot be ingested at all -- it raises
    `AbsolutePathRejectedError`. The applied copy therefore needs the working
    directory, not merely a path.

    Save-and-restore, exactly the shape `runner.projects_root_env` already uses
    for the environment variable it manipulates, and restored in a `finally`
    for the same reason: this is process-wide state, and a harness that left it
    moved would make every later relative path in the run mean something else.
    """
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def build_applied_corpus(
    applied: ApplyResult, *, corpus: Path, into: Path
) -> Path:
    """A copy of `corpus` under `into`, with one answer's containers written over it.

    `0118` decision 2. What an engineer would be looking at after generating
    and applying: the project as it stands, with this answer's changes in it.
    The layout is **mirrored, not flattened** -- the copy sits at
    `into / corpus` -- because a stored container path is relative to the
    working directory and `into / container.file` has to land on the copy of
    the file that path names.

    `corpus` itself is read and **not one byte of it is edited** (`P14-J`'s
    forbidden list, which covers `testdata/**` and `eval/defects/**`). The
    caller owns `into` and removes it.

    Returns:
        The copied corpus directory, still relative to `into`.
    """
    target = into / corpus
    shutil.copytree(corpus, target)
    for container in applied.containers:
        (into / container.file).write_bytes(container.written_to.read_bytes())
    return target


def properties_path(directory: Path, fixture_id: str) -> Path:
    """Where one fixture's drafted properties live under `directory`."""
    return directory / f"{fixture_id}.json"


def property_source(item: LoadedFixture) -> str:
    """What a fixture's properties record as the set they were drafted from.

    Names the **requirements file** rather than the fixture directory, on
    `extraction.requirement_source`'s reasoning one step on: the ids in
    `properties` are that document's ids, and a source naming the directory
    would leave a reader to guess which of the files in it supplied them.
    """
    return f"eval/defects/{item.id}/requirements.json"


async def draft_for_fixture(
    provider: LLMProvider,
    item: LoadedFixture,
    *,
    document: RequirementSet,
    store: GraphStore,
) -> RequirementSet:
    """Draft one fixture's formal properties. Unapproved, and untouched on disk.

    The **product's** two halves, in the product's order:
    `build_prompt_payload` assembles what the model is shown -- *"the single
    place that decides what a model is shown"* (`0032` decision 3) -- and
    `formalize_requirements` makes the call, validates the reply and runs
    `check_property` over every drafted property against the identifiers of the
    code that payload really carried. Neither is re-implemented here, which is
    the whole point: a measuring stick that files down the thing it measures
    measures nothing.

    The selection is the **fixture's own**: its `project` and its `strategy`,
    with no node ids and no budget override, which is exactly what
    `DefectFixture.task()` hands the generation stage.

    **`store` is the APPLIED corpus's store** (`0118` decision 2), not the
    base corpus's. Drafted against the base corpus this returned **zero
    properties on all twelve fixtures and all 22 formalizable requirements**,
    because `eval/defects/` is a *generation* corpus: its requirements describe
    the code the answer introduces, and the base corpus does not have those
    symbols. The caller builds the applied copy; this function only asks.

    Blocking work is deliberately **not** pushed to a threadpool here as
    `requirements_formalize_task` pushes it: the harness is a script with one
    thing in flight, there is no event loop with a request to keep answering,
    and `run_in_threadpool` in a CLI would buy nothing and add a thread.

    Returns:
        The stored document with properties written in, **as a draft**. Not
        written to disk; the caller does that, exactly as `extract_requirements`
        leaves the write to `draft_requirements`.

    Raises:
        ValueError: no requirement in `document` is marked formalizable.
            `formalize_requirements` refuses before a call is spent, and that
            refusal is not caught here -- a fixture with nothing to formalize
            is a run-level fact, not a scored row.
        FixedSectionExcludedError: the budget could not fit the declaration
            or the request (`0125` decision 1 at this caller, `0171` decision
            5). Not caught here either, for the same reason: a run whose
            budget cannot carry the declaration is a run-level fact, and
            `run_formalize` aborts before any call is spent. Reachable only
            through `AUTOMATIONAI_CONTEXT_BUDGET`, since `budget=None` here.
        StructuredOutputError: every attempt failed validation or the shape
            check.
    """
    payload = build_prompt_payload(
        store,
        project=item.fixture.project,
        node_ids=(),
        strategy=item.fixture.strategy,
        budget=None,
        instructions=render_formalize_prompt(),
        prompt=build_formalization_prompt(
            formalizable_requirements(document.requirements)
        ),
    )
    require_fixed_sections_delivered(payload.bundle)
    return await formalize_requirements(
        provider, document, system=payload.system, prompt=payload.prompt
    )


def drafted_properties(document: RequirementSet) -> dict[str, str]:
    """`req_id -> formal_property` for every requirement that got one.

    The projection the sibling file stores. A requirement with no property is
    **absent** rather than carrying a null, on `FormalizationReply`'s own
    reasoning: `formalizable` already carries one meaning for *"no formal
    statement here"*, and a null in a second place would leave two fields
    disagreeing about the same requirement with nothing saying which wins.
    """
    return {
        item.id: item.formal_property
        for item in document.requirements
        if item.formal_property
    }


def refusals_in(transcript: Transcript) -> tuple[str, ...]:
    """Every `check_property` refusal this drafting run made, verbatim.

    `0117` decision 8 requires the count to be **published**, and
    `formalize_requirements` does not return it: the shape check, the reply
    validator and the id checks all feed one budget and the loop keeps only the
    last message. What survives is the **retry prompt**, which
    `build_retry_prompt` writes with the failure carried verbatim between two
    fixed strings -- so the recording is the record, and this reads it back
    rather than asking the harness to remember.

    Entry 0 is the first attempt and carries no failure. Every later entry's
    prompt carries exactly one, because `build_retry_prompt` builds from the
    **original** prompt every time and never nests two reports.

    A refusal from `check_property` is distinguished from the other two things
    that spend an attempt by the vocabulary of its message; the markers are
    listed above. An unrecognised failure is deliberately **not** counted as a
    refusal -- reporting a pydantic validation error as a property refusal
    would inflate the number `0117` decision 8 asks for.
    """
    found: list[str] = []
    for entry in transcript.entries[1:]:
        head, marker, rest = entry.prompt.partition(_RETRY_HEADER)
        if not marker:
            continue
        error, _, _ = rest.partition(_RETRY_FOOTER)
        text = error.strip()
        if any(token in text for token in _REFUSAL_MARKERS):
            found.append(text)
    return tuple(found)


def read_properties_at(path: Path) -> PropertySet:
    """Load and validate one properties file.

    Raises:
        PropertiesNotFoundError: nothing at `path`.
        PropertiesDocumentError: it is not JSON, does not match `PropertySet`,
            or names a different fixture from the one its filename claims. The
            last is not pedantry: `properties_path` keys the file by fixture id
            and a copied file that kept its old `fixture_id` would pose one
            fixture's properties against another's code, where every identifier
            check has already passed and nothing downstream would notice.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise PropertiesNotFoundError(
            f"no formal-property file at {path.as_posix()}"
        ) from exc
    try:
        document = PropertySet.model_validate_json(text)
    except (ValidationError, ValueError) as exc:
        raise PropertiesDocumentError(
            f"{path.as_posix()} does not hold a readable property set: {exc}"
        ) from exc
    if document.fixture_id != path.stem:
        raise PropertiesDocumentError(
            f"{path.as_posix()} names fixture {document.fixture_id!r}, but its "
            f"filename says {path.stem!r}"
        )
    return document


def approved_properties_at(path: Path) -> bool:
    """Whether an **approved** property set already sits at `path`.

    `extraction.approved_already_at`'s twin, and it exists for the same reason
    stated one arm over: the refusal in `write_properties_at` runs at the end
    of a fixture's drafting, by which time the model has answered and been paid
    for, so a guard that only fires there protects the operator's approval and
    not their money. `run_formalize` checks every target with this **first**
    and refuses the whole run.
    """
    try:
        return read_properties_at(path).approval is ApprovalState.APPROVED
    except (PropertiesNotFoundError, PropertiesDocumentError):
        # Absent or unparseable is not approved. Unreadable is deliberately
        # not a refusal, exactly as `approved_already_at` reasons: refusing to
        # replace a file nothing can parse would leave no way forward.
        return False


def write_properties_at(path: Path, document: PropertySet) -> Path:
    """Write a **draft** property set to `path`, and return where it went.

    Raises:
        ValueError: `document` claims to be approved. Nothing machine-written
            is ever approved, exactly as `review.write_draft` and
            `extraction.write_requirements_at` refuse it, and for the identical
            reason: approval is a human edit to a file on disk, and a
            machine-written approval would mean nothing.
        FileExistsError: an **approved** set is already there. This is the
            guard that makes `0117` decision 7's ordering a property of the
            machine rather than a rule in a document -- re-drafting after
            approval would silently destroy the operator's work, and the repair
            transcripts recorded against the properties they approved would
            then describe a run that can no longer be reproduced.
    """
    if document.approval is ApprovalState.APPROVED:
        raise ValueError(
            "this harness never writes an approved property set: approval is "
            "a human edit to the committed file, and a machine-written "
            "approval would mean nothing"
        )

    if approved_properties_at(path):
        raise FileExistsError(
            f"{path.as_posix()} already holds an APPROVED property set. "
            "Re-drafting would replace it with a draft and destroy the "
            "approval, and every repair transcript recorded against it would "
            "then describe a run nothing can reproduce. Delete the file by "
            "hand if that is really what you want."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(document.model_dump(mode="json"), indent=2) + "\n",
        encoding="utf-8",
    )
    return path


def load_approved_properties(path: Path) -> dict[str, str]:
    """The `req_id -> formal_property` map of an **approved** file at `path`.

    `load_approved_at`'s shape one document over, including its refusal: a
    draft is not a set of properties anyone approved, and posing one would put
    the prover behind a human step nobody took. `0117` decision 7 makes that
    step the drill's gate, so it is enforced here rather than remembered.

    Raises:
        PropertiesNotFoundError: nothing at `path`.
        PropertiesDocumentError: unreadable, or naming the wrong fixture.
        PropertiesNotApprovedError: readable, and still a draft.
    """
    document = read_properties_at(path)
    if document.approval is not ApprovalState.APPROVED:
        raise PropertiesNotApprovedError(
            f"{path.as_posix()} holds a DRAFT property set. The prover is "
            "gated on a human having read and approved every property "
            "(0117 decision 7), and a draft is not that."
        )
    return dict(document.properties)


def merge_properties(
    requirements: Sequence[Requirement], properties: Mapping[str, str]
) -> tuple[Requirement, ...]:
    """The approved requirements with the approved properties posed on them.

    This is the **switch** `0117` decision 1 identifies, thrown in the one
    place the harness throws it: `engine_verdicts` builds its posed set from
    the requirements carrying a `formal_property`, and
    `run_repair_loop` counts the same set. A requirement with no entry keeps
    whatever it had, which today is `None` for all 32.

    Raises:
        KeyError: `properties` names a requirement id the set does not carry.
            Refused rather than skipped, because a stale or mis-copied file
            would otherwise pose nothing and the arm would look like a prover
            that found nothing -- `0116` decision 5's *"the arm goes quiet
            rather than failing"*, arriving by a different road.
    """
    known = {item.id for item in requirements}
    unknown = sorted(set(properties) - known)
    if unknown:
        raise KeyError(
            f"the property set names {unknown}, which the approved requirement "
            f"set does not carry; its ids are {sorted(known)}"
        )
    return tuple(
        item.model_copy(update={"formal_property": properties[item.id]})
        if item.id in properties
        else item
        for item in requirements
    )
