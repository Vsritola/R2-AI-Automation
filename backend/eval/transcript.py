"""Record and replay, as two subclasses of the one abstract method.

`0091` decision 3. `P13-C` `F3` measured the seam: `LLMProvider.complete` is
declared once and overridden twice, and `generate_structured` reaches the model
on exactly one line. So record/replay needs **no change** to
`backend/app/llm/provider.py` or `backend/app/llm/structured.py`, and both stay
in this block's `forbidden` list -- which is what keeps the transport under
measurement rather than under modification.

**A replay miss raises. It never falls back to a live call.** Not behind a
`try/except`, not behind a "warn and continue", not behind an environment flag.
A replay that silently pays turns a reproducibility tool into an unmetered
spend, and it would do so on the path CI runs. `test_eval_replay.py` pins both
directions so the fallback cannot be added quietly.
"""

import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from backend.app.llm.provider import LLMProvider, ModelProfile

#: Bumped when the stored shape changes. A transcript that does not match is
#: refused rather than best-effort read: a partially understood transcript
#: replays a prompt nobody sent.
TRANSCRIPT_SCHEMA_VERSION = 1

#: The byte that separates the two strings in a replay key. Not decoration:
#: without an unambiguous separator a `(system, prompt)` pair could collide
#: with a different pair that concatenates to the same bytes. NUL cannot occur
#: in either string -- `CodeEdit.code` rejects it outright and the assembled
#: prompt is built from source text and template prose.
_KEY_SEPARATOR = b"\x00"


class TranscriptMissError(LookupError):
    """A replay was asked for a key the transcript does not hold.

    Deliberately not a `ProviderError`: it is not a transport failure and must
    not be scored as one. It means the recorded run and the replayed run
    assembled different prompts, which is a fact about the harness or about
    context selection -- never about the model.
    """


class TranscriptEntry(BaseModel):
    """One `complete()` call, captured before it left the machine.

    `system` and `prompt` are stored **in full** rather than by digest. That is
    what makes the transcript the capture `0044` decision 1's second term asks
    for, rather than a description of one: a reader can see exactly what was
    sent without re-running anything.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str
    system: str
    prompt: str
    reply: str


class Transcript(BaseModel):
    """Every model call one task made, in the order it made them."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = TRANSCRIPT_SCHEMA_VERSION
    task_id: str
    #: The provider *kind* that produced this, and the model it named. Never a
    #: credential name and never a key (`0090` decision 5).
    provider_kind: str
    model: str
    #: Which layer each resolved value came from -- `environment`, the saved
    #: file, or the documented constant (`0090` decision 3), captured per run.
    #:
    #: Stored here, rather than only on the scorecard, for one reason: a replay
    #: must rebuild the *same* header the live run stamped, or the two
    #: scorecards differ and `E3`'s byte-identical claim is untestable. The
    #: transcript is the only thing a replay has, so the transcript has to carry
    #: it. A run's transcripts must all agree; `replay_stamp` checks that they
    #: do rather than trusting the first one.
    resolved_from: dict[str, str] = {}
    entries: tuple[TranscriptEntry, ...] = ()

    def by_key(self) -> dict[str, str]:
        """Replies indexed by key. A repeated key keeps the **first** reply.

        First rather than last because attempts are appended in order, and a
        repeated key can only mean the same prompt was sent twice -- in which
        case the first reply is the one that shaped everything after it.
        """
        index: dict[str, str] = {}
        for entry in self.entries:
            index.setdefault(entry.key, entry.reply)
        return index


def transcript_key(system: str | None, prompt: str) -> str:
    """The replay key: hex SHA-256 over `system + NUL + prompt`, UTF-8.

    `system` may be `None` -- `LLMProvider.complete` allows it -- and `None`
    and `""` deliberately key the same, because the transport treats them the
    same (`AnthropicCliProvider` sends the bare prompt for both).

    The retry path is handled for free: `build_retry_prompt` appends the
    validation error verbatim, so attempt 2 is a *different* prompt and gets
    its own key rather than colliding with attempt 1.
    """
    digest = hashlib.sha256()
    digest.update((system or "").encode("utf-8"))
    digest.update(_KEY_SEPARATOR)
    digest.update(prompt.encode("utf-8"))
    return digest.hexdigest()


class RecordingProvider(LLMProvider):
    """Delegates to a real provider and captures what crossed the seam.

    Capture happens **after** the inner call returns, so a failed call records
    nothing -- there is no reply to record, and a transcript entry with an
    empty reply would replay as a validation failure that never happened.
    """

    def __init__(
        self,
        inner: LLMProvider,
        *,
        task_id: str,
        provider_kind: str,
        resolved_from: dict[str, str] | None = None,
    ) -> None:
        super().__init__(inner.profile)
        self.inner = inner
        self.task_id = task_id
        self.provider_kind = provider_kind
        self.resolved_from = dict(resolved_from or {})
        self.entries: list[TranscriptEntry] = []

    @property
    def calls(self) -> int:
        """Completed calls. Used as `attempts_used` on the scorecard row."""
        return len(self.entries)

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        reply = await self.inner.complete(prompt, system=system)
        self.entries.append(
            TranscriptEntry(
                key=transcript_key(system, prompt),
                system=system or "",
                prompt=prompt,
                reply=reply,
            )
        )
        return reply

    def transcript(self) -> Transcript:
        """What was captured, ready to be written."""
        return Transcript(
            task_id=self.task_id,
            provider_kind=self.provider_kind,
            model=self.profile.model,
            resolved_from=dict(self.resolved_from),
            entries=tuple(self.entries),
        )


class ReplayProvider(LLMProvider):
    """Returns the stored reply for a key, and raises when there is not one.

    Makes no network call, spawns no process and reads no credential. This is
    the provider CI runs.
    """

    def __init__(self, transcript: Transcript) -> None:
        super().__init__(
            ModelProfile(model=transcript.model, context_length=1)
        )
        self.transcript = transcript
        self._replies = transcript.by_key()
        self.calls = 0

    async def complete(self, prompt: str, *, system: str | None = None) -> str:
        key = transcript_key(system, prompt)
        try:
            reply = self._replies[key]
        except KeyError:
            raise TranscriptMissError(
                f"transcript for task {self.transcript.task_id!r} holds no "
                f"reply for key {key}; it has "
                f"{len(self._replies)} key(s). The replayed run assembled a "
                "different prompt from the recorded one. This is NOT a "
                "provider failure and must not be scored as one, and it is "
                "deliberately not recoverable: falling back to a live call "
                "here would spend money on the path CI runs."
            ) from None
        self.calls += 1
        return reply


def transcript_path(directory: Path, task_id: str) -> Path:
    """Where one task's transcript is stored."""
    return directory / f"{task_id}.json"


def write_transcript(
    directory: Path, transcript: Transcript, *, force: bool = False
) -> Path:
    """Store one transcript as canonical JSON, and return where it went.

    A transcript is the paid artifact -- the replies behind a committed card
    exist nowhere else -- so an existing file with **different** content is
    refused rather than replaced (`P15H-03`: realized twice before this guard
    existed, and `0119` decision 5 records the near-miss that motivated it).
    Writing **identical** content is allowed: it destroys nothing, and a
    re-run that reproduced the same bytes must not fail on its own success.

    Raises:
        FileExistsError: the file already holds a different transcript and
            `force` was not given. The write did not happen; the recording
            it would have destroyed is intact.
    """
    directory.mkdir(parents=True, exist_ok=True)
    path = transcript_path(directory, transcript.task_id)
    text = json.dumps(
        transcript.model_dump(mode="json"), sort_keys=True, indent=2
    )
    if not force and path.exists() and path.read_text(encoding="utf-8") != text + "\n":
        raise FileExistsError(
            f"{path.as_posix()} already holds a different transcript for "
            f"task {transcript.task_id!r}. Overwriting would destroy a paid "
            "recording, and every card built from it would silently stop "
            "replaying (0119 decision 5 is the recorded near-miss of exactly "
            "this class). This task's calls are already spent; the file is "
            "not touched. Delete it by hand if that is really what you want."
        )
    path.write_text(text + "\n", encoding="utf-8")
    return path


def read_transcript(directory: Path, task_id: str) -> Transcript:
    """Load one task's transcript.

    Raises:
        FileNotFoundError: there is no transcript for this task. Replaying a
            task that was never recorded is a missing input, not a miss.
        ValueError: the stored schema version is not one this build reads.
    """
    path = transcript_path(directory, task_id)
    transcript = Transcript.model_validate_json(path.read_text(encoding="utf-8"))
    if transcript.schema_version != TRANSCRIPT_SCHEMA_VERSION:
        raise ValueError(
            f"{path.as_posix()} is transcript schema version "
            f"{transcript.schema_version}; this build reads "
            f"{TRANSCRIPT_SCHEMA_VERSION}"
        )
    return transcript
