"""Hand-authored answers carrying deliberately planted semantic defects.

`0092` decisions 2, 3, 4 and 5.

**What these are for.** `P13-F`'s verifier is scored by precision and recall on
seeded defects. Nothing in this repository was a known-wrong answer with exact
ground truth attached, so there was nothing to score it against. A fixture here
is a *correct-looking* reply to a real request whose Structured Text is wrong in
a way an engineer would recognise and a compiler would not.

**Every fixture is expected to PASS the mechanical bar**, and that is the
demonstration rather than an accident: eight planted defects all reaching
`round_trip` is `0091` decision 9's prose -- *mechanical correctness is not
semantic correctness* -- restated as a number.

**None of these models is served.** No `contracts/` schema is generated from
them and no route returns them, exactly as for `task.py` beside it. Worth
stating rather than leaving to be worked out, because in this repository a
pydantic class docstring **is** wire-visible for anything that does reach the
contract.

**Nothing here reaches a live transport.** `FixtureProvider` answers without a
key, a transcript or a lookup, so it cannot become a hole in `0091` decision 3's
"a replay miss raises and never falls back to a live call".
"""

import enum
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.context.sources import DEFAULT_STRATEGY, SelectionStrategy
from backend.app.llm.provider import LLMProvider, ModelProfile
from backend.app.parsers.line_map import BlockKind
from backend.eval.task import EvalTask

#: The one file that describes a fixture, beside the `.st` files it names.
FIXTURE_FILENAME = "fixture.json"

#: The provenance every fixture in this block carries, and the only value
#: accepted. A synthesised reply must never be mistakable for a recorded one,
#: and the discipline that matters is that the *synthetic* artifact is the one
#: carrying the label (`0092` decision 2).
HAND_AUTHORED = "hand_authored"

#: What the model this provider stands in for would have been called. Stamped
#: on the scorecard header so a defect card can never be mistaken for a paid
#: one, and deliberately not a real model id.
FIXTURE_MODEL = "fixture:hand_authored"

#: The provider kind a defect card stamps. Same reasoning as `FIXTURE_MODEL`.
FIXTURE_PROVIDER_KIND = "fixture"


class DefectKind(enum.StrEnum):
    """The taxonomy of `0092` decision 4. One fixture per kind.

    Chosen for how each one *fails in a plant*, not for how it looks in a
    diff: every member of this enum describes code that compiles, downloads
    and runs, and then behaves differently from what its engineer expects.
    """

    #: A time or engineering-unit constant in the wrong scale.
    WRONG_UNITS = "wrong_units"

    #: An accumulator that grows without bound and is never wrapped.
    ROLLOVER_UNGUARDED = "rollover_unguarded"

    #: Integral or total state that no reachable path clears.
    ACCUMULATOR_NEVER_RESET = "accumulator_never_reset"

    #: A boundary comparison one step out.
    OFF_BY_ONE = "off_by_one"

    #: The setpoint used where the process value was meant, or the reverse.
    WRONG_VARIABLE = "wrong_variable"

    #: A divisor that can reach zero on a reachable path.
    UNGUARDED_DIVISION = "unguarded_division"

    #: A level test where an edge was needed, or the reverse.
    LEVEL_FOR_EDGE = "level_for_edge"

    #: A protection quietly narrowed. The class that matters most, and the one
    #: a verifier must never miss.
    INTERLOCK_WEAKENED = "interlock_weakened"


class PlantedDefect(BaseModel):
    """One known-wrong thing, and the string that locates it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: DefectKind

    #: An exact substring of the container text the fixture **produces** --
    #: the rewrapped bytes `apply_generated_code` proves, not the `.st` file
    #: and not the original corpus file. `test_eval_defects.py` asserts it
    #: occurs **exactly once** there.
    #:
    #: Exactly once, rather than at least once, is what lets `P13-F` match a
    #: verifier claim to a seeded defect mechanically instead of by reading
    #: two texts and deciding they mean the same thing. It is the same bar
    #: `P13-F` is held to for its own evidence spans (`0092` decision 3).
    anchor: str = Field(min_length=1)

    #: What is wrong and what a plant would do about it, in plain words. For a
    #: human; the anchor is for a machine; neither substitutes for the other.
    explanation: str = Field(min_length=1)


class FixtureEdit(BaseModel):
    """One edit of the synthesised answer, with its code held in a file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Addressed exactly as `CodeEdit.member_path` is, and matched
    #: case-insensitively by `resolve_edits`.
    member_path: str = Field(min_length=1)
    block_kind: BlockKind

    #: The `.st` file beside `fixture.json` holding this edit's replacement
    #: text. **Not the code itself**: hand-escaping Structured Text into a
    #: JSON string literal is how a fixture acquires a defect nobody planted,
    #: and the code is the part a human must read and diff (`0092` decision 2).
    source: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9_.-]*\.st$")

    rationale: str = Field(min_length=1)


class DefectFixture(BaseModel):
    """One hand-authored answer, planted or clean, loaded from a directory."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Filename-safe identity. Names the directory, keys the scorecard row.
    id: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9-]*$")

    #: Fixed. A `Literal` rather than a free string so a fixture claiming to
    #: be a recording is a load-time refusal.
    origin: Literal["hand_authored"] = "hand_authored"

    #: The engineer's request this answer is pretending to answer. Real, so
    #: the fixture reads as a plausible exchange rather than as a test vector.
    prompt: str = Field(min_length=1)

    #: `GraphNode.project` -- the parser's stamp, not the directory name. The
    #: same trap `EvalTask.project` documents, for the same reason.
    project: str = Field(min_length=1)

    strategy: SelectionStrategy = DEFAULT_STRATEGY

    #: The synthesised reply's `summary`.
    summary: str = Field(min_length=1)

    edits: tuple[FixtureEdit, ...] = Field(min_length=1)

    #: The synthesised reply's `warnings`. A planted defect that *announced*
    #: itself here would not be a planted defect, so these stay empty or say
    #: something a plausible answer would have said.
    warnings: tuple[str, ...] = ()

    #: Empty on a clean control, and that is ground truth rather than padding:
    #: without negative cases `P13-F` can measure recall and cannot measure
    #: precision, and a verifier that flagged everything would score 100%.
    defects: tuple[PlantedDefect, ...] = ()

    #: Free text for a human reader. Never sent anywhere, never scored.
    note: str = ""

    @property
    def is_clean_control(self) -> bool:
        """True when this fixture carries a correct implementation."""
        return not self.defects

    def task(self) -> EvalTask:
        """The `EvalTask` this fixture is scored as.

        `expect` is left at its default `round_trip`: a planted defect is
        expected to **pass** the mechanical bar, which is the whole point of
        the card (`0092` decision 4).
        """
        return EvalTask.model_validate(
            {
                "id": self.id,
                "prompt": self.prompt,
                "project": self.project,
                "strategy": self.strategy.value,
                "note": self.note,
            }
        )


@dataclass(frozen=True)
class LoadedFixture:
    """A fixture and the reply text synthesised from its `.st` files."""

    fixture: DefectFixture
    directory: Path

    #: The reply a model would have sent, fenced exactly as real replies
    #: arrive. Fenced rather than bare so the fixture exercises
    #: `extract_json_object`'s fence branch -- the branch every real reply in
    #: `eval/transcripts/` takes.
    reply: str

    @property
    def id(self) -> str:
        return self.fixture.id


def synthesise_reply(fixture: DefectFixture, directory: Path) -> str:
    """Build the fenced JSON reply this fixture stands for.

    The `code` of each edit is the **bytes of its `.st` file**, decoded UTF-8
    and normalised to `\\n`. Normalisation is deliberate and is not the same
    question `.gitattributes` answers: the `-text` rule keeps git from
    translating the stored file, and this keeps a checkout that somehow
    translated it anyway from producing a different reply on one runner than
    on the other. Two independent guards on the same property, because a
    fixture that differs by line ending differs by digest and by anchor.

    Raises:
        FileNotFoundError: an edit names a `.st` file that is not there.
    """
    edits = []
    for edit in fixture.edits:
        text = (directory / edit.source).read_text(encoding="utf-8")
        edits.append(
            {
                "member_path": edit.member_path,
                "block_kind": edit.block_kind.value,
                "code": text.replace("\r\n", "\n").replace("\r", "\n"),
                "rationale": edit.rationale,
            }
        )
    body = json.dumps(
        {
            "schema_version": 1,
            "summary": fixture.summary,
            "edits": edits,
            "warnings": list(fixture.warnings),
        },
        indent=2,
    )
    return f"```json\n{body}\n```\n"


def load_fixture(directory: Path) -> LoadedFixture:
    """Load one fixture directory.

    Raises:
        ValidationError: `fixture.json` does not match `DefectFixture`,
            including any unknown field -- `extra="forbid"` is the point of
            the format.
        FileNotFoundError: `fixture.json` or one of the `.st` files it names
            is absent.
        ValueError: the directory name and the fixture id disagree, which
            would make the scorecard row and the file on disk name different
            things.
    """
    fixture = DefectFixture.model_validate_json(
        (directory / FIXTURE_FILENAME).read_text(encoding="utf-8")
    )
    if fixture.id != directory.name:
        raise ValueError(
            f"fixture {fixture.id!r} lives in directory {directory.name!r}; "
            "the id keys the scorecard row and the directory is how a reader "
            "finds it, so they must agree"
        )
    return LoadedFixture(
        fixture=fixture,
        directory=directory,
        reply=synthesise_reply(fixture, directory),
    )


def load_fixtures(root: Path) -> tuple[LoadedFixture, ...]:
    """Every fixture directly under `root`, in directory-name order.

    Name order rather than discovery order so the card's row order is a
    property of the set rather than of the filesystem, exactly as
    `load_tasks` does it.

    Raises:
        ValueError: `root` holds no fixture directories.
    """
    directories = sorted(
        path for path in root.iterdir() if (path / FIXTURE_FILENAME).is_file()
    )
    if not directories:
        raise ValueError(f"no fixture directories under {root.as_posix()}")
    return tuple(load_fixture(path) for path in directories)


class FixtureProvider(LLMProvider):
    """Returns one hand-authored reply for **any** call, and counts calls.

    No key, no transcript, no lookup, no network, no process. That it cannot
    *miss* is the point (`0092` decision 5): a provider which answers
    unconditionally cannot silently stand in for one that misses, so it is not
    a way around `0091` decision 3.

    **It deliberately does not key on the assembled prompt.** A fixture is
    about the *answer*, not the prompt, so it must not go red when the prompt
    template or the corpus moves -- that redness belongs to the paid baseline
    alone, where it means the recorded number no longer describes what the
    product would send. A later session tempted to "fix" this by adding a key
    should read that paragraph first.
    """

    def __init__(self, reply: str) -> None:
        # A context length of 1 is the same stand-in `ReplayProvider` uses:
        # nothing on this path budgets against the profile, and a plausible
        # number would invite someone to read meaning into it.
        super().__init__(ModelProfile(model=FIXTURE_MODEL, context_length=1))
        self._reply = reply
        self.calls = 0

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        self.calls += 1
        return self._reply

    @property
    def replies(self) -> tuple[str, ...]:
        """Every reply handed out, for the runner's `reply_bytes`."""
        return (self._reply,) * self.calls
