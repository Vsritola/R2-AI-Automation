"""Run the task set and score it, live or from a transcript.

`0091` decisions 5, 6 and 9. The runner walks the **product's own** generation
path -- `ingest_project`, `build_prompt_payload`, `generate_structured`,
`apply_generated_code` -- and changes none of it. Every one of those four lives
in a module this block lists as `forbidden`, which is the guard: a measuring
stick that files down the thing it measures measures nothing.

**Nothing is written under `AUTOMATIONAI_DATA_DIR`.** Every directory this
module writes into is one the caller handed it. That directory has three
growing producers and no retention policy; `0038` decision 4 deferred the rule
deliberately and `0087` decision 7 left the deferral standing, so this block
does not become a fourth. `test_eval_replay.py` asserts the absence
mechanically rather than trusting this paragraph.
"""

import asyncio
import os
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from backend.app.apply import (
    ApplyError,
    EditResolutionError,
    RoundTripError,
    apply_generated_code,
    resolve_edits,
)
from backend.app.context.sources import build_prompt_payload, default_token_counter
from backend.app.graph.project_walk import (
    PROJECTS_DIR_ENV,
    ingest_project,
    resolve_projects_root,
)
from backend.app.graph.store import GraphStore
from backend.app.llm.provider import ProviderError
from backend.app.llm.structured import (
    GENERATE_ST_TEMPLATE_ID,
    StructuredOutputError,
    generate_structured,
    load_template,
)
from backend.app.rule_library import DEFAULT_RULE_SETS
from backend.app.rule_reader import generate_st_system_prompt, rule_page_stamps
from backend.app.requirements.formalize import require_fixed_sections_delivered
from backend.eval.defects import FixtureProvider
from backend.eval.scorecard import Scorecard, ScorecardHeader, ScoreRow
from backend.eval.task import STAGE_ORDER, EvalTask, FailureStage, Stage
from backend.eval.transcript import (
    RecordingProvider,
    ReplayProvider,
    TranscriptMissError,
    read_transcript,
    write_transcript,
)

#: Any counting provider. All three expose `.calls`, and the runner reads
#: `attempts_used` off that rather than off the transport underneath.
#:
#: `FixtureProvider` joined the union at `P13-D` (`0092` decision 5) so a
#: hand-authored defect fixture is scored through `run_task` **whole** -- the
#: product's own resolve-and-apply path -- rather than through a second scoring
#: path written for fixtures, which would measure something the product does
#: not do. The two pre-existing branches below are untouched, which is what
#: keeps the paid baseline replaying byte-identically.
CountingProvider = RecordingProvider | ReplayProvider | FixtureProvider

#: Builds the provider for one task id. Keeping construction outside `run_suite`
#: is what lets the replay path run with no live transport constructed at all.
ProviderFactory = Callable[[str], CountingProvider]


@dataclass(frozen=True)
class RunPaths:
    """Directories a run owns. None of them is the product's data directory."""

    #: The corpus to ingest, e.g. `testdata/project`.
    corpus: Path
    #: Its parent, which becomes `AUTOMATIONAI_PROJECTS_DIR`. Must resolve
    #: inside the process working directory (`0027` decision 7).
    projects_root: Path
    #: Scratch this run may write into freely: the store and apply workspaces.
    scratch: Path
    #: Where transcripts are read from, and written to on a live run.
    transcripts: Path


@contextmanager
def projects_root_env(projects_root: Path) -> Iterator[None]:
    """Point the product at this corpus for the duration, then restore.

    `build_prompt_payload` calls `resolve_projects_root()` internally and takes
    no override, so the harness cannot route around the variable and does not
    try. **This is not an `AUTOMATIONAI_LLM_*` variable** -- `0044` decision 1's
    term is scoped to the five that select a provider, a model, an endpoint, a
    credential name or a context length. This one selects which files exist to
    be read, and without it the product reads no project at all (`0091`
    decision 5).
    """
    previous = os.environ.get(PROJECTS_DIR_ENV)
    os.environ[PROJECTS_DIR_ENV] = projects_root.as_posix()
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(PROJECTS_DIR_ENV, None)
        else:
            os.environ[PROJECTS_DIR_ENV] = previous


async def build_store(db_path: Path, corpus: Path) -> GraphStore:
    """Ingest `corpus` into a fresh store and return it open for reads.

    Handed over **closed**: `ingest_project` opens and closes the writer on a
    threadpool thread because SQLite's writer is `check_same_thread=True`, so a
    caller that pre-opens gets `sqlite3.ProgrammingError` out of the *close* --
    an error naming the wrong operation entirely (`0091` decision 9).

    One store serves the whole run. No task writes to it, and reusing it makes
    a five-task run one ingest rather than five.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    store = GraphStore(db_path=db_path)
    store.open()
    store.apply_schema()
    store.close()
    await ingest_project(store, corpus)
    store.open()
    return store


def scrub(text: str, roots: tuple[Path, ...]) -> str:
    """Replace machine-local absolute paths with a stable token.

    Failure text is compared between a live run and its replay
    (`Scorecard.canonical_json`), and `RoundTripError` names the produced
    container by absolute path inside a scratch directory that differs on every
    run. Scrubbing here is what lets `detail` stay *inside* the compared
    projection instead of being quietly dropped from it.
    """
    scrubbed = text
    for root in roots:
        for form in (root.as_posix(), str(root)):
            scrubbed = scrubbed.replace(form, "<scratch>")
    return scrubbed


def classify(exc: BaseException) -> tuple[FailureStage, str]:
    """Map one exception to a scored stage and a human sentence.

    Classified by **type**, never by message text.

    One consequence is worth stating rather than leaving to be rediscovered:
    both shipped transports convert their own per-attempt deadline into
    `ProviderUnavailableError` (`provider.py:392-398` for the CLI, and the
    OpenAI-compatible path folds timeouts into its transient class), so a
    deadline hit scores as `provider_error` with the elapsed limit named in
    `detail`, **not** as `timeout`. Making the two distinguishable would mean
    editing `backend/app/llm/provider.py`, which this block lists as `forbidden`
    because it is a surface under measurement -- so the stage is kept, and this
    is the note saying when it can and cannot fire.
    """
    if isinstance(exc, (asyncio.TimeoutError, TimeoutError)):
        return FailureStage.TIMEOUT, str(exc) or "the attempt deadline elapsed"
    if isinstance(exc, StructuredOutputError):
        return FailureStage.INVALID_ANSWER, str(exc)
    if isinstance(exc, ProviderError):
        return FailureStage.PROVIDER_ERROR, str(exc)
    if isinstance(exc, EditResolutionError):
        return FailureStage.UNRESOLVED_EDIT, str(exc)
    if isinstance(exc, RoundTripError):
        return FailureStage.ROUND_TRIP_FAILED, str(exc)
    if isinstance(exc, ApplyError):
        return FailureStage.HARNESS_ERROR, f"{type(exc).__name__}: {exc}"
    return FailureStage.HARNESS_ERROR, f"{type(exc).__name__}: {exc}"


def reply_bytes(calls: CountingProvider) -> int:
    """UTF-8 bytes of every reply this task received."""
    if isinstance(calls, RecordingProvider):
        return sum(len(entry.reply.encode("utf-8")) for entry in calls.entries)
    if isinstance(calls, FixtureProvider):
        return sum(len(reply.encode("utf-8")) for reply in calls.replies)
    return sum(len(entry.reply.encode("utf-8")) for entry in calls.transcript.entries)


async def run_task(
    task: EvalTask,
    *,
    store: GraphStore,
    provider: CountingProvider,
    paths: RunPaths,
) -> ScoreRow:
    """One task, from prompt assembly to the round-trip proof."""
    counter = default_token_counter()
    workspace = paths.scratch / "workspace" / task.id
    started = time.monotonic()
    reached: Stage | None = None
    failure: FailureStage | None = None
    detail = ""
    prompt_tokens = 0

    # Broad by design: every failure below is a *scored result*, not a crash.
    # A five-task run must not lose four measurements because task two raised
    # something `classify` has no case for -- that is what `harness_error` is.
    try:
        payload = build_prompt_payload(
            store,
            project=task.project,
            node_ids=task.node_ids,
            strategy=task.strategy,
            budget=task.budget,
            instructions=generate_st_system_prompt(effective=DEFAULT_RULE_SETS),
            prompt=task.prompt,
        )
        # `0125` decision 1 at the instrument that measures the declaration
        # (`0171` decision 5, `P16M10-01`): a FIXED section the budget could
        # not fit means nothing is sent. `classify` has no case for
        # `FixedSectionExcludedError`, deliberately -- it folds into
        # `harness_error` with the type name in `detail`, because a task whose
        # budget cannot carry the declaration is a fact about the harness's
        # configuration and not about the model. Before the token count, so
        # the row reports what was sent: nothing.
        require_fixed_sections_delivered(payload.bundle)
        prompt_tokens = counter(payload.system) + counter(payload.prompt)

        answer = await generate_structured(
            provider, payload.prompt, system=payload.system
        )
        reached = Stage.ANSWERED

        # Resolution is run on its own before `apply_generated_code` runs it
        # again, so an unresolved edit and a failed round trip are two stages
        # rather than one. The second call is pure and cheap; the distinction
        # is what aims `P13-G`'s repair loop.
        resolve_edits(answer, store=store, project=task.project)
        reached = Stage.RESOLVED

        apply_generated_code(
            answer,
            store=store,
            project=task.project,
            # The product's own resolver, not `paths.projects_root`.
            # `resolve_readable_source` compares an already-`resolve()`d
            # absolute target against this argument, so a *relative* root makes
            # every stored path look like an escape -- and the refusal names
            # path containment, which reads like a security finding rather than
            # a caller mistake. Calling the resolver is also what guarantees
            # the harness and `build_prompt_payload` (which calls it
            # internally) agree on one root rather than two.
            projects_root=resolve_projects_root(),
            workspace=workspace,
        )
        reached = Stage.ROUND_TRIP
    except TranscriptMissError:
        # NOT a scored result, and deliberately not swallowed by the broad
        # clause below. A miss means the replayed run assembled a different
        # prompt from the recorded one -- a fact about the harness or about
        # context selection, never about the model. Scoring it would file the
        # harness's own defect under the model's failures and quietly lower a
        # pass rate for a reason that has nothing to do with generation.
        raise
    except Exception as exc:
        failure, detail = classify(exc)

    elapsed = time.monotonic() - started
    required = task.expect.reaches
    passed = reached is not None and STAGE_ORDER.index(reached) >= STAGE_ORDER.index(
        required
    )

    return ScoreRow(
        task_id=task.id,
        passed=passed,
        reached=reached,
        failure=failure,
        detail=scrub(detail, (paths.scratch,)),
        attempts_used=provider.calls,
        prompt_tokens=prompt_tokens,
        reply_bytes=reply_bytes(provider),
        seconds=round(elapsed, 3),
    )


async def run_suite(
    tasks: tuple[EvalTask, ...],
    *,
    paths: RunPaths,
    mode: str,
    provider_kind: str,
    model: str,
    resolved_from: dict[str, str],
    build_provider: ProviderFactory,
) -> Scorecard:
    """Run every task in order and return the scorecard.

    A live run writes each transcript as its task finishes, not at the end: a
    run interrupted at task four must not throw away three paid-for replies.
    """
    template = load_template(GENERATE_ST_TEMPLATE_ID)
    rows: list[ScoreRow] = []

    with projects_root_env(paths.projects_root):
        store = await build_store(paths.scratch / "graph" / "graph.db", paths.corpus)
        try:
            for task in tasks:
                provider = build_provider(task.id)
                rows.append(
                    await run_task(task, store=store, provider=provider, paths=paths)
                )
                if isinstance(provider, RecordingProvider):
                    write_transcript(paths.transcripts, provider.transcript())
        finally:
            # Explicit: a sqlite3 handle left open kills directory teardown on
            # Windows, and `with conn` manages transactions, not closure.
            store.close()

    return Scorecard(
        header=ScorecardHeader(
            mode=mode,
            prompt_id=template.id,
            prompt_version=template.version,
            provider_kind=provider_kind,
            model=model,
            corpus=paths.corpus.as_posix(),
            projects_root=paths.projects_root.as_posix(),
            resolved_from=resolved_from,
            rule_pages=rule_page_stamps(DEFAULT_RULE_SETS),
        ),
        rows=tuple(rows),
    )


def replay_provider_factory(transcripts: Path) -> ProviderFactory:
    """A `build_provider` that reads each task's stored transcript.

    Makes no network call, spawns no process and reads no credential. This is
    what CI runs.
    """

    def build(task_id: str) -> CountingProvider:
        return ReplayProvider(read_transcript(transcripts, task_id))

    return build


def replay_stamp(
    transcripts: Path, tasks: tuple[EvalTask, ...]
) -> tuple[str, str, dict[str, str]]:
    """The header a replay must reproduce: provider kind, model, and layers.

    A replay's scorecard has to be **byte-identical** to the recorded run's
    (`E3`), and the header is part of it -- so the replay cannot stamp itself
    as "replay". The number belongs to whatever produced the replies, and the
    transcripts are the only record of that a replay has.

    Every task's transcript must agree. Disagreement means the transcripts came
    from two different runs against two different configurations, and a
    scorecard combining them would average two things:

    Raises:
        ValueError: the transcripts disagree, or `tasks` is empty.
    """
    if not tasks:
        raise ValueError("cannot stamp a replay with no tasks")

    stamps = {
        task.id: read_transcript(transcripts, task.id) for task in tasks
    }
    distinct = {
        (t.provider_kind, t.model, tuple(sorted(t.resolved_from.items())))
        for t in stamps.values()
    }
    if len(distinct) != 1:
        listed = ", ".join(
            f"{task_id}={t.provider_kind}/{t.model}" for task_id, t in stamps.items()
        )
        raise ValueError(
            "the transcripts do not agree on what produced them, so they are "
            "from different runs and must not be scored as one card: " + listed
        )

    first = next(iter(stamps.values()))
    return first.provider_kind, first.model, dict(first.resolved_from)
