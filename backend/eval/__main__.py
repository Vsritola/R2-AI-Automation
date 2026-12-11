"""`python -m backend.eval` -- run the task set, replay it, or score fixtures.

    python -m backend.eval replay
    python -m backend.eval live --limit 5
    python -m backend.eval defects --out eval/scorecards/defects-mechanical-v1
    python -m backend.eval extract --record --limit 12
    python -m backend.eval verify --out eval/scorecards/verify-precision-v1

**`live` spends model budget.** `--limit` is a hard ceiling on the number of
tasks a single invocation will run, and it has no default: `0044` decision 1
treated the cost as the operator's to authorise, and `0091` decision 7 made
five a ceiling rather than a target for `P13-C`. Requiring the number to be
typed is what keeps an accidental re-run from spending past an answer.

**`defects` spends nothing** (`0092` decision 5). It scores the hand-authored
fixtures under `eval/defects/` through the same `run_task` the other two modes
use, with a provider that answers from a file. No key, no network, no process.

**`extract` and `verify` are `P13-F`'s two halves** (`0096`). Each replays from
its own transcript directory by default and spends nothing; each records live
only with an explicit `--record`, which then requires `--limit` on exactly the
same terms `live` requires it. Two modes rather than one because the halves are
separated by a **human step** that cannot be automated away: `extract` drafts
the twelve requirement sets, a person reads and approves them, the approved
sets are committed, and only then does `verify` record anything. Recorded in
the other order, the verification prompt would carry requirements that no
longer exist and every replay would miss (`0096` decision 2).

**`formalize` is `P14-J`'s ninth mode** (`0117` decisions 5 and 7). It drafts
one formal property per formalizable requirement, through the product's own
formalizer and over the project code `build_prompt_payload` selects, into
`eval/defect-properties/` -- a **sibling** of the fixture corpus, which stays
byte-unchanged. It is separated from `verify --prove` and `repair --prove` by
the same human step `extract` is separated from `verify` by: a person reads and
approves all twelve properties and commits them, and only then does a prover-on
run record anything (`0096` decision 2, re-adopted at `0117` decision 7).

`verify`'s exit code says whether every fixture was **scored**, not whether the
precision number was good. `0081` decision 5 says the direction of the result
is not a gate and the `P9-H` precedent governs: a drill allowed to fail,
answered by fixing or by recording, never by declaring around.

**`--redact` is the producer for `Scorecard.redacted()`** (`0092` decision 9).
It writes the card with every field that could name a customer's code replaced,
which is the form a run against a proprietary corpus may be pasted in. Without
a caller that method would be declared surface with no producer, which `0077`
decision 2 records as a real failure mode.

Exit codes: `0` every task passed, `1` at least one did not, `2` the run could
not be made (bad arguments, missing transcript, unreadable task set). A
non-passing baseline is a **measurement**, not a tool failure -- but `1` still
distinguishes it, so a later gate can choose.
"""

import argparse
import asyncio
import dataclasses
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path

from backend.app.apply import ApplyResult
from backend.app.graph.store import GraphStore
from backend.app.llm.structured import load_template
from backend.app.requirements.models import Requirement
from backend.app.requirements.review import RequirementsError
from backend.app.verification.engine import EngineOutcome
from backend.app.verification.engine_binary import resolve_engine_binary
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.smv import SmvModel
from backend.app.repair.coordinator import (
    resolve_deadline_seconds,
    resolve_max_iterations,
)
from backend.eval.defects import (
    FIXTURE_MODEL,
    FIXTURE_PROVIDER_KIND,
    FixtureProvider,
    LoadedFixture,
    load_fixtures,
)
from backend.eval.extraction import (
    approved_already,
    approved_already_at,
    draft_for_fixture,
    draft_for_task,
    write_fixture_requirements,
    write_requirements_at,
)
from backend.eval.formalize import (
    FORMALIZE_TEMPLATE_ID,
    PropertiesError,
    PropertySet,
    approved_properties_at,
    build_applied_corpus,
    drafted_properties,
    load_approved_properties,
    merge_properties,
    properties_path,
    property_source,
    refusals_in,
    working_directory,
    write_properties_at,
)
from backend.eval.formalize import draft_for_fixture as draft_properties_for_fixture
from backend.eval.runner import (
    CountingProvider,
    ProviderFactory,
    RunPaths,
    build_store,
    projects_root_env,
    replay_provider_factory,
    replay_stamp,
    run_suite,
)
from backend.eval.task import EvalTask, load_tasks, task_paths
from backend.eval.transcript import (
    RecordingProvider,
    ReplayProvider,
    TranscriptMissError,
    read_transcript,
    write_transcript,
)
from backend.eval.repair import (
    REPAIR_TASK_BOUND_NOTE,
    REPAIR_TEMPLATE_ID,
    RepairRow,
    load_task_requirements,
    recorded_answer,
    score_task,
    task_requirements_path,
)
from backend.eval.repair import build_card as build_repair_card
from backend.eval.repair import load_requirements
from backend.eval.repair import score_fixture as score_repair_fixture
from backend.eval.verification import (
    VERIFY_TEMPLATE_ID,
    EngineProver,
    ProveFixture,
    VerifyRow,
    apply_answer,
    build_card,
    load_inputs_with_application,
    requirements_path,
    score_fixture,
)
from backend.app.llm.structured import parse_generated_code
from backend.app.requirements.review import read_document_at

#: Repository-root-relative, because `resolve_projects_root()` requires the
#: corpus to sit inside the process working directory (`0027` decision 7).
DEFAULT_CORPUS = Path("testdata/project")
DEFAULT_PROJECTS_ROOT = Path("testdata")
DEFAULT_TASKS = Path("eval/tasks")
DEFAULT_TRANSCRIPTS = Path("eval/transcripts-v2.3")
DEFAULT_SCORECARDS = Path("eval/scorecards")
DEFAULT_DEFECTS = Path("eval/defects")

#: `P13-F`. Separate directories, never one: a verification transcript and an
#: extraction transcript key on different assembled prompts, and mixing them
#: would let `replay_stamp`-style agreement checks average two different runs.
DEFAULT_EXTRACT_TRANSCRIPTS = Path("eval/extract-transcripts")
DEFAULT_VERIFY_TRANSCRIPTS = Path("eval/verify-transcripts")

#: `P13-G`. A THIRD directory, and self-contained: a repair run records
#: BOTH agents it drives -- the in-loop verifications and the repairs --
#: into one transcript per fixture, keyed apart by `transcript_key`'s system
#: prompt. Writing the verification half into `eval/verify-transcripts/`
#: instead would have overwritten the transcripts `P13-F`'s paid baseline
#: replays from, restamping their header from a different run; a replay of
#: this loop reads only from here and `P13-F`'s directory is not touched.
DEFAULT_REPAIR_TRANSCRIPTS = Path("eval/repair-transcripts")

#: `P15R-J`, closing the `0119` decision 5 near-miss by machine rather than
#: by brief: a prover-on repair prompt carries the counterexample and hashes
#: to different `transcript_key`s, so recording the prover-on arm into
#: `eval/repair-transcripts/` would replace the prover-off baseline file by
#: file. `P14-J` avoided that only because its brief hand-typed a second
#: directory; this constant is that directory, applied by
#: `repair_transcripts_for` whenever `--prove` is given and the operator did
#: not choose a directory themselves.
DEFAULT_REPAIR_PROVER_TRANSCRIPTS = Path("eval/repair-prover-on-transcripts")

#: `P13-L`, `0105` decision 5. The golden-task arm's THREE directories,
#: each separate from its fixture-side counterpart for the reason above
#: restated one arm further on: a requirement set drafted from a task
#: prompt and one drafted from a fixture prompt are verified against
#: different code, and the assembled prompts they produce key differently.
#: Mixing either into `eval/extract-transcripts/` or
#: `eval/repair-transcripts/` would overwrite a paid baseline and restamp
#: its header from a different run.
DEFAULT_TASK_REQUIREMENTS = Path("eval/task-requirements")
DEFAULT_TASK_EXTRACT_TRANSCRIPTS = Path("eval/task-extract-transcripts")
DEFAULT_TASK_REPAIR_TRANSCRIPTS = Path("eval/task-repair-transcripts")

#: `P14-J`, `0117` decision 5. The formal properties the prover-on arms pose,
#: in a **sibling** of `eval/defects/` rather than inside it, so the fixture
#: corpus stays byte-unchanged and `verify-precision-v1` IS the prover-off arm
#: rather than something resembling it.
DEFAULT_PROPERTIES = Path("eval/defect-properties")

#: A FIFTH transcript directory, never mixed with the four above, on the same
#: reasoning restated one agent further on: a formalization prompt carries the
#: requirement list and the selected code and keys differently from every other
#: assembled prompt in this harness, and mixing it into one of the existing
#: directories would overwrite a paid baseline and restamp its header from a
#: different run (`0117` decision 7).
DEFAULT_FORMALIZE_TRANSCRIPTS = Path("eval/formalize-transcripts")

#: `P15R-J`, closing `P15H-02`. The modes whose card has a `redacted()` --
#: exactly the `Scorecard`-producing three. `--redact` on any other mode is
#: REFUSED rather than accepted-and-ignored: the run most likely to carry a
#: customer's failure text must not write an unredacted card while the
#: command line says otherwise. When `VerifyCard`/`RepairCard` grow
#: `redacted()`, their modes join this tuple and the refusal retires itself.
REDACT_MODES = ("live", "replay", "defects")


def repair_transcripts_for(prove: bool, repair_transcripts: Path) -> Path:
    """The transcript directory a repair run actually uses.

    The two repair arms key differently and may never share a directory, so
    the prover-on arm defaults into its own (`0119` decision 5's binding,
    enforced here rather than re-promised per brief). The comparison is
    against the prover-off **default**: a run that typed that exact path with
    `--prove` gets the separation too, because there is no run for which
    prover-on recordings inside the prover-off baseline are the intended
    outcome -- the keys differ, so such a write only destroys.
    """
    if prove and repair_transcripts == DEFAULT_REPAIR_TRANSCRIPTS:
        return DEFAULT_REPAIR_PROVER_TRANSCRIPTS
    return repair_transcripts


def engine_stamp() -> str:
    """Where the engine resolved from, repository-relative when it is inside.

    Relative rather than absolute because a card is compared between machines
    and an absolute path is machine-local (`0091` decision 4's basis, applied
    to one more field). Recorded at all because `F13` says a checkout can only
    resolve the engine from `PATH`, so a card that did not say where it came
    from could not be told from one that silently found nothing.
    """
    resolved = resolve_engine_binary()
    if resolved is None:
        return ""
    found = Path(resolved)
    try:
        return found.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        # Outside the checkout. Named as such rather than published as an
        # absolute path: the path is machine-local and would make two
        # otherwise-identical cards differ, and the fact a reader needs is
        # that it was NOT the vendored copy.
        return f"(outside the repository: {found.name})"


def fixture_provider_factory(
    root: Path,
) -> tuple[ProviderFactory, tuple[EvalTask, ...]]:
    """The fixture factory and the tasks it answers for, loaded together.

    Returned as a pair because the two cannot disagree: every task comes from a
    fixture and every fixture has exactly one reply, so building them
    separately would allow a task with no fixture behind it.
    """
    loaded = load_fixtures(root)
    replies = {item.id: item.reply for item in loaded}

    def build(task_id: str) -> CountingProvider:
        return FixtureProvider(replies[task_id])

    return build, tuple(item.fixture.task() for item in loaded)


def live_provider_factory() -> tuple[ProviderFactory, str, str, dict[str, str]]:
    """The recording factory over whatever the product itself resolves.

    Imported here rather than at module scope so a `replay` run constructs no
    live transport and reads no configuration at all.

    Returns the factory plus the header stamp: provider kind, model, and the
    per-value layer each was resolved from. `0090` decision 3 made a saved
    `llm-config.json` win where the environment is silent, so an unset
    environment is no longer proof that the built-in constant is what ran --
    the layer names go on the scorecard so a reader never has to infer it.
    """
    from backend.app.routes.generate import resolve_llm_settings, resolve_provider
    from backend.eval.transcript import RecordingProvider

    settings = resolve_llm_settings()

    resolved_from = dict(settings.sources)

    def build(task_id: str) -> CountingProvider:
        return RecordingProvider(
            resolve_provider(),
            task_id=task_id,
            provider_kind=settings.provider,
            resolved_from=resolved_from,
        )

    return build, settings.provider, settings.model, resolved_from


def agent_provider_factory(
    task_ids: tuple[str, ...],
    *,
    record: bool,
    transcripts: Path,
) -> tuple[ProviderFactory, str, str, dict[str, str]]:
    """The provider for `extract` / `verify`, recording or replaying.

    One factory for both modes, because both call a single agent once per
    fixture through the same `LLMProvider` seam. A replay reads each
    fixture's stored transcript and **never** falls back to a live call
    (`0091` decision 3): a replay that silently paid would turn a
    reproducibility tool into an unmetered spend, on the path CI runs.
    """
    if record:
        build, kind, model, resolved_from = live_provider_factory()
        return build, kind, model, resolved_from

    def build_replay(task_id: str) -> CountingProvider:
        return ReplayProvider(read_transcript(transcripts, task_id))

    stamps = [read_transcript(transcripts, task_id) for task_id in task_ids]
    distinct = {
        (stamp.provider_kind, stamp.model, tuple(sorted(stamp.resolved_from.items())))
        for stamp in stamps
    }
    if len(distinct) != 1:
        listed = ", ".join(
            f"{stamp.task_id}={stamp.provider_kind}/{stamp.model}" for stamp in stamps
        )
        raise ValueError(
            "the transcripts do not agree on what produced them, so they are "
            "from different runs and must not be scored as one card: " + listed
        )
    first = stamps[0]
    return build_replay, first.provider_kind, first.model, dict(first.resolved_from)


async def run_extract(args: argparse.Namespace) -> int:
    """Draft one requirement set per fixture. `--record` spends; replay does not."""
    loaded = load_fixtures(args.defects)
    if args.limit is not None and args.limit < len(loaded):
        print(
            f"NOTE: {len(loaded)} fixture(s) found, --limit {args.limit} "
            f"applied; the remaining {len(loaded) - args.limit} are NOT "
            "extracted and no requirement set is written for them."
        )
        loaded = loaded[: args.limit]

    # Checked BEFORE any call is spent, over every target at once. The refusal
    # in `write_fixture_requirements` runs at the end of a fixture's
    # extraction, by which time the model has answered and been paid for -- so
    # it protects the operator's approval and not their money. This protects
    # both, and refuses the whole run rather than the first offender, because a
    # run that extracted three fixtures and then stopped would have spent three
    # calls to tell the operator something knowable for nothing.
    if args.record:
        blocked = [item.id for item in loaded if approved_already(item.directory)]
        if blocked:
            raise FileExistsError(
                f"{len(blocked)} fixture(s) already hold an APPROVED "
                f"requirement set: {blocked}. Re-extracting would replace them "
                "with drafts and destroy the approval, and every verification "
                "reply recorded against them would then replay as a miss. No "
                "call has been spent. Delete those files by hand if that is "
                "really what you want."
            )

    build, kind, model, resolved_from = agent_provider_factory(
        tuple(item.id for item in loaded),
        record=args.record,
        transcripts=args.extract_transcripts,
    )

    for item in loaded:
        provider = build(item.id)
        document = await draft_for_fixture(provider, item)
        if isinstance(provider, RecordingProvider):
            path = write_fixture_requirements(item.directory, document)
            written = write_transcript(
                args.extract_transcripts, provider.transcript()
            )
            print(f"wrote {path.as_posix()}")
            print(f"wrote {written.as_posix()}")
        print(
            f"{item.id:<32} {len(document.requirements):>3} requirement(s), "
            f"{len(document.warnings):>2} warning(s), "
            f"{provider.calls} call(s)"
        )
        for warning in document.warnings:
            print(f"  [{item.id}] warning: {warning}")

    print(f"provider {kind}/{model}; layers {sorted(resolved_from.items())}")
    return 0


async def run_formalize(args: argparse.Namespace) -> int:
    """Draft one formal-property set per fixture. `--record` spends; replay does not.

    `run_extract`'s twin one agent further on (`0117` decision 7), and every
    guard it carries is reached through the same shape rather than
    re-implemented: the pre-flight approval check that refuses the **whole**
    run before a call is spent, and the write-time refusal that will not
    replace an approved file.

    **Needs a graph store where `run_extract` does not.** The extractor is
    given a fixture's free text and nothing else; the formalizer is shown the
    project code, because `check_property` validates a drafted property against
    the identifiers of the code the payload really carried (`0113` decision 5).

    **And the store it is shown is the APPLIED corpus's, one per fixture**
    (`0118` decision 2). Against the base corpus this drafted **nothing** --
    zero properties over all twelve fixtures and all 22 formalizable
    requirements, with `check_property` refusing none of them, because
    `eval/defects/` is a *generation* corpus and every requirement describes a
    symbol the answer introduces. So each fixture's recorded answer is applied
    to a throwaway copy of the corpus, the copy is ingested, and the drafting
    happens against that -- the journey a real engineer takes: generate, apply,
    re-ingest, formalize. `testdata/` and `eval/defects/` are read and neither
    is edited; the copy is a temporary directory and goes away with the run.

    The drafted document is **never written back to `eval/defects/`**. It goes
    to the sibling directory as a `PropertySet`, which keeps the fixture corpus
    byte-unchanged and keeps the two detection arms differing by exactly one
    file (`0117` decision 5).
    """
    # Resolved BEFORE anything moves the working directory (`0118` decision 2).
    # `args.corpus` deliberately stays relative: it is used INSIDE the moved
    # directory, where it names the copy rather than the original.
    properties_dir = args.properties.resolve()
    formalize_transcripts = args.formalize_transcripts.resolve()

    loaded = load_fixtures(args.defects)
    if args.limit is not None and args.limit < len(loaded):
        print(
            f"NOTE: {len(loaded)} fixture(s) found, --limit {args.limit} "
            f"applied; the remaining {len(loaded) - args.limit} are NOT "
            "formalized and no property set is written for them."
        )
        loaded = loaded[: args.limit]

    # Before any call is spent, over every target at once, for the reason
    # `run_extract` states at length: the refusal inside `write_properties_at`
    # runs after the model has answered and been paid for, so it protects the
    # operator's approval and not their money.
    if args.record:
        blocked = [
            item.id
            for item in loaded
            if approved_properties_at(properties_path(properties_dir, item.id))
        ]
        if blocked:
            raise FileExistsError(
                f"{len(blocked)} fixture(s) already hold an APPROVED property "
                f"set: {blocked}. Re-drafting would replace them with drafts "
                "and destroy the approval, and every repair transcript "
                "recorded against them would then describe a run nothing can "
                "reproduce. No call has been spent. Delete those files by hand "
                "if that is really what you want."
            )

    build, kind, model, resolved_from = agent_provider_factory(
        tuple(item.id for item in loaded),
        record=args.record,
        transcripts=formalize_transcripts,
    )
    template = load_template(FORMALIZE_TEMPLATE_ID)

    with tempfile.TemporaryDirectory(prefix="automationai-formalize-") as scratch_dir:
        scratch = Path(scratch_dir).resolve()
        with projects_root_env(args.projects_root):
            # The BASE corpus's store, built once and reused: the apply step
            # resolves every edit against the ORIGINAL project, exactly as the
            # scoring harness does and as the product does.
            base = await build_store(scratch / "graph" / "base.db", args.corpus)
            try:
                for item in loaded:
                    document = read_document_at(requirements_path(item.directory))
                    applied = apply_answer(
                        parse_generated_code(item.reply),
                        project=item.fixture.project,
                        store=base,
                        workspace=scratch / "workspace" / item.id,
                    )
                    provider = build(item.id)
                    with tempfile.TemporaryDirectory(
                        prefix=f"automationai-applied-{item.id}-"
                    ) as corpus_dir:
                        into = Path(corpus_dir).resolve()
                        build_applied_corpus(
                            applied, corpus=args.corpus, into=into
                        )
                        # `args.corpus` and `args.projects_root` are relative,
                        # so inside the moved directory they name the COPY.
                        # Nothing about the product's own resolution changes.
                        with working_directory(into):
                            applied_store = await build_store(
                                scratch / "graph" / f"{item.id}.db", args.corpus
                            )
                            try:
                                drafted = await draft_properties_for_fixture(
                                    provider,
                                    item,
                                    document=document,
                                    store=applied_store,
                                )
                            finally:
                                # Explicit: a sqlite3 handle left open kills
                                # directory teardown on Windows, and `with
                                # conn` manages transactions, not closure.
                                applied_store.close()

                    resolved = drafted_properties(drafted)
                    refusals: tuple[str, ...] = ()
                    if isinstance(provider, RecordingProvider):
                        transcript = provider.transcript()
                        # Written as each fixture finishes, not at the end: a
                        # run interrupted at fixture nine must not throw away
                        # eight paid-for replies (`run_suite`'s rule).
                        written = write_transcript(
                            formalize_transcripts, transcript
                        )
                        refusals = refusals_in(transcript)
                        path = write_properties_at(
                            properties_path(properties_dir, item.id),
                            PropertySet(
                                fixture_id=item.id,
                                source=property_source(item),
                                properties=resolved,
                                warnings=drafted.warnings,
                                attempts=provider.calls,
                                refusals=refusals,
                            ),
                        )
                        print(f"wrote {path.as_posix()}")
                        print(f"wrote {written.as_posix()}")
                    print(
                        f"{item.id:<32} {len(resolved):>3} property(ies), "
                        f"{len(drafted.warnings):>2} warning(s), "
                        f"{len(refusals):>2} refusal(s), "
                        f"{provider.calls} call(s)"
                    )
                    for req_id in sorted(resolved):
                        print(f"  [{item.id}] {req_id}: {resolved[req_id]}")
                    for warning in drafted.warnings:
                        print(f"  [{item.id}] warning: {warning}")
                    for refusal in refusals:
                        print(f"  [{item.id}] check_property refused: {refusal}")
            finally:
                base.close()

    print(
        f"prompt {template.id} v{template.version}; provider {kind}/{model}; "
        f"layers {sorted(resolved_from.items())}"
    )
    return 0


def fixture_prover(
    store: GraphStore, *, project: str, applied: ApplyResult
) -> ProveFixture:
    """The detection arm's prover step, built on the repair arm's.

    ONE engine implementation serves both arms (`0117` decision 9). The repair
    arm's `EngineProver` already owns the container map and the verdict loop --
    `models_for_claims` and `run_property` under the engineer's own bound, with
    both of the product's absorbing arms reproduced -- so this adapts its shape
    rather than writing a second one. What the detection arm needs on top is
    the models the engine actually built and the container map it read them
    from, because `0117` decision 6's second number is scored against
    `SmvModel.pou` and placing a planted anchor in a POU reads the same line
    maps.

    `applied` is handed in rather than remembered from a `produce` callback:
    the detection arm applies exactly once, in `load_inputs_with_application`,
    and there is no loop to re-apply inside.
    """
    prover = EngineProver(store=store, project=project)
    prover.remember(applied)

    async def prove(
        claims: Sequence[ResolvedClaim], requirements: Sequence[Requirement]
    ) -> tuple[
        Mapping[str, EngineOutcome], Mapping[str, SmvModel], Mapping[str, Path]
    ]:
        verdicts = await prover(
            None, project=project, claims=claims, requirements=requirements
        )
        return verdicts, prover.models, prover.sources(applied)

    return prove


async def run_verify(args: argparse.Namespace) -> int:
    """Score the verifier against the fixtures and write the card.

    **`--prove` poses each fixture's APPROVED formal properties** (`0117`
    decisions 1, 5 and 9). Absent it, nothing here reaches the engine and the
    card is byte-comparable with `verify-precision-v1` row for row -- which is
    `E2`'s fixed point and is proved by running it, never by asserting it.
    """
    if args.prove:
        # Before a fixture is loaded and before anything is scored: a
        # prover-on run whose engine does not resolve is a prover-OFF run
        # wearing a prover-on card, and `EngineUnavailable` is a REPORTED path
        # rather than a failure (`0109` decision 8) -- so nothing downstream
        # would say a word about it. `P14-J`'s Method step 2 names this as the
        # worst available outcome: two arms that look different and are not.
        if resolve_engine_binary() is None:
            raise FileNotFoundError(
                "--prove was given and no verification engine resolves. "
                "resolve_external_binary tries the frozen payload's bin/, then "
                "the data-root cache, then PATH; in a checkout only the third "
                "can succeed, so put vendor/nusmv on PATH. Refusing here "
                "rather than running: every prover-on run would degrade "
                "silently to prover-off and the card would not say so."
            )

    loaded = load_fixtures(args.defects)
    if args.limit is not None and args.limit < len(loaded):
        print(
            f"NOTE: {len(loaded)} fixture(s) found, --limit {args.limit} "
            f"applied; the remaining {len(loaded) - args.limit} are NOT "
            "scored and are ABSENT from the card rather than counted as "
            "misses. The precision and recall below describe only the "
            "fixtures that ran."
        )
        loaded = loaded[: args.limit]

    build, kind, model, resolved_from = agent_provider_factory(
        tuple(item.id for item in loaded),
        record=args.record,
        transcripts=args.verify_transcripts,
    )
    template = load_template(VERIFY_TEMPLATE_ID)

    rows: list[VerifyRow] = []
    with tempfile.TemporaryDirectory(prefix="automationai-verify-") as scratch_dir:
        scratch = Path(scratch_dir)
        with projects_root_env(args.projects_root):
            store = await build_store(scratch / "graph" / "graph.db", args.corpus)
            try:
                for item in loaded:
                    inputs, applied = load_inputs_with_application(
                        item, store, scratch / "workspace" / item.id
                    )
                    prove: ProveFixture | None = None
                    if args.prove:
                        # The switch, thrown in the one place the harness
                        # throws it (`0117` decision 1): the approved
                        # properties are merged onto the approved requirement
                        # set, and BOTH gates -- `engine_verdicts`' `posed` and
                        # the coordinator's count -- read exactly that.
                        inputs = dataclasses.replace(
                            inputs,
                            requirements=merge_properties(
                                inputs.requirements,
                                load_approved_properties(
                                    properties_path(args.properties, item.id)
                                ),
                            ),
                        )
                        prove = fixture_prover(
                            store, project=item.fixture.project, applied=applied
                        )
                    provider = build(item.id)
                    rows.append(
                        await score_fixture(
                            item,
                            inputs=inputs,
                            provider=provider,
                            scratch=scratch,
                            prove=prove,
                        )
                    )
                    # Written as each fixture finishes, not at the end: a run
                    # interrupted at fixture nine must not throw away eight
                    # paid-for replies (`run_suite`'s rule).
                    if isinstance(provider, RecordingProvider):
                        write_transcript(
                            args.verify_transcripts, provider.transcript()
                        )
            finally:
                # Explicit: a sqlite3 handle left open kills directory
                # teardown on Windows, and `with conn` manages transactions,
                # not closure.
                store.close()

    card = build_card(
        rows,
        mode="record" if args.record else "replay",
        prompt_id=template.id,
        prompt_version=template.version,
        provider_kind=kind,
        model=model,
        corpus=args.corpus,
        projects_root=args.projects_root,
        resolved_from=resolved_from,
        prover=args.prove,
        engine=engine_stamp() if args.prove else "",
    )
    print(card.summary_text())

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        json_path, txt_path = scorecard_paths(args.out)
        json_path.write_text(card.full_json(), encoding="utf-8")
        txt_path.write_text(card.summary_text(), encoding="utf-8")
        print(f"wrote {json_path.as_posix()}")
        print(f"wrote {txt_path.as_posix()}")

    # Whether every fixture was SCORED -- never whether the number was good.
    return 0 if all(row.scored for row in card.rows) else 1


def select_fixtures(
    loaded: tuple[LoadedFixture, ...], chosen: list[str] | None
) -> tuple[LoadedFixture, ...]:
    """The fixtures `--fixture` names, in the order they were named.

    Raises:
        ValueError: a name matches no fixture. Refused for the whole run rather
            than skipped, because a typo that silently ran three fixtures of
            four is the silent cap this repository keeps finding -- and here it
            would spend money to produce it.
    """
    if not chosen:
        return loaded
    by_id = {item.id: item for item in loaded}
    unknown = [name for name in chosen if name not in by_id]
    if unknown:
        raise ValueError(
            f"no fixture is named {unknown}; the {len(loaded)} available are "
            f"{sorted(by_id)}"
        )
    return tuple(by_id[name] for name in chosen)


async def run_task_extract(args: argparse.Namespace) -> int:
    """Draft one requirement set per GOLDEN TASK. `--record` spends.

    `run_extract`'s twin, on the other half of the golden set (`0105`
    decision 5). Every guard it carries is reached through the same functions
    rather than re-implemented: the pre-flight approval check that refuses the
    whole run before a call is spent, and the write-time refusal that will not
    replace an approved set with a draft.

    The ordering `0096` decision 2 fixes is mechanical, not procedural, and it
    binds here identically: the assembled VERIFICATION prompt contains the
    requirements, so these sets must be approved and committed before
    `task-repair --record` runs, or every replay of the golden-task arm misses
    forever.
    """
    tasks = load_tasks(args.tasks)
    # The file each task was loaded from, because the requirement's `source`
    # must name a path that exists and an id does not spell one.
    paths = task_paths(args.tasks)
    if args.limit is not None and args.limit < len(tasks):
        print(
            f"NOTE: {len(tasks)} task(s) found, --limit {args.limit} applied; "
            f"the remaining {len(tasks) - args.limit} are NOT extracted and "
            "no requirement set is written for them."
        )
        tasks = tasks[: args.limit]

    # Checked BEFORE any call is spent, over every target at once --
    # `run_extract`'s reasoning verbatim, because the hazard is the same one.
    if args.record:
        blocked = [
            task.id
            for task in tasks
            if approved_already_at(
                task_requirements_path(args.task_requirements, task)
            )
        ]
        if blocked:
            raise FileExistsError(
                f"{len(blocked)} task(s) already hold an APPROVED requirement "
                f"set: {blocked}. Re-extracting would replace each with a "
                "draft and destroy the approval, and every verification reply "
                "recorded against them would then replay as a miss. The whole "
                "run is refused before a call has been spent. Delete those "
                "files by hand if that is really what you want."
            )

    build, kind, model, resolved_from = agent_provider_factory(
        tuple(task.id for task in tasks),
        record=args.record,
        transcripts=args.task_extract_transcripts,
    )

    for task in tasks:
        provider = build(task.id)
        document = await draft_for_task(provider, task, path=paths[task.id])
        if isinstance(provider, RecordingProvider):
            path = write_requirements_at(
                task_requirements_path(args.task_requirements, task), document
            )
            written = write_transcript(
                args.task_extract_transcripts, provider.transcript()
            )
            print(f"wrote {path.as_posix()}")
            print(f"wrote {written.as_posix()}")
        print(
            f"{task.id:<32} {len(document.requirements):>3} requirement(s), "
            f"{len(document.warnings):>2} warning(s), "
            f"{provider.calls} call(s)"
        )
        for warning in document.warnings:
            print(f"  [{task.id}] warning: {warning}")

    print(f"provider {kind}/{model}; layers {sorted(resolved_from.items())}")
    return 0


async def run_task_repair(args: argparse.Namespace) -> int:
    """Drive the product's repair loop over the GOLDEN TASKS' recorded answers.

    `0105` decision 2's second arm, and the one that answers `0092` decision
    4's objection to the first: these rows verify code the MODEL wrote. The
    answers are replayed byte-identical from the generation transcripts
    `golden-generate-st-v1` scored (`F8`), so the arm re-pays for no
    generation and the thing under test stays the thing the baseline reports.

    Two of the nine do not resolve (`F9`): `produced_from_answer` raises before
    any call, the loop terminates `aborted`, and they cost zero. They are
    reported as aborted and NOT scored as failures -- `run_task`'s standing
    rule that a run which could not be made is not a measurement of the model.
    """
    tasks = load_tasks(args.tasks)
    if args.limit is not None and args.limit < len(tasks):
        print(
            f"NOTE: {len(tasks)} task(s) found, --limit {args.limit} applied; "
            f"the remaining {len(tasks) - args.limit} are NOT run and are "
            "ABSENT from the card rather than counted as failures."
        )
        tasks = tasks[: args.limit]

    cap = (
        resolve_max_iterations()
        if args.max_iterations is None
        else args.max_iterations
    )

    # Read BEFORE the loop and before any provider is built: a missing or
    # multi-entry generation transcript is a fact about the committed baseline,
    # and finding it out after eight tasks have been paid for would be the
    # silent cap this repository keeps finding.
    answers = {
        task.id: recorded_answer(read_transcript(args.transcripts, task.id))
        for task in tasks
    }

    build, kind, model, resolved_from = agent_provider_factory(
        tuple(task.id for task in tasks),
        record=args.record,
        transcripts=args.task_repair_transcripts,
    )
    template = load_template(REPAIR_TEMPLATE_ID)

    rows: list[RepairRow] = []
    with tempfile.TemporaryDirectory(prefix="automationai-taskrepair-") as scratch_dir:
        scratch = Path(scratch_dir)
        with projects_root_env(args.projects_root):
            store = await build_store(scratch / "graph" / "graph.db", args.corpus)
            try:
                for task in tasks:
                    requirements = load_task_requirements(
                        args.task_requirements, task
                    )
                    provider = build(task.id)
                    rows.append(
                        await score_task(
                            task,
                            reply=answers[task.id],
                            requirements=requirements,
                            provider=provider,
                            store=store,
                            workspace=scratch / "workspace" / task.id,
                            scratch=scratch,
                            max_iterations=cap,
                        )
                    )
                    # Written as each task finishes, for `run_repair`'s reason:
                    # a run interrupted at task seven must not throw away six
                    # paid-for loops.
                    if isinstance(provider, RecordingProvider):
                        write_transcript(
                            args.task_repair_transcripts, provider.transcript()
                        )
            finally:
                # A sqlite3 handle left open kills directory teardown on
                # Windows; `with conn` manages transactions, not closure.
                store.close()

    card = build_repair_card(
        rows,
        mode="record" if args.record else "replay",
        prompt_id=template.id,
        prompt_version=template.version,
        provider_kind=kind,
        model=model,
        corpus=args.corpus,
        projects_root=args.projects_root,
        resolved_from=resolved_from,
        max_iterations=cap,
        deadline_seconds=resolve_deadline_seconds(),
        note=REPAIR_TASK_BOUND_NOTE,
        row_kind="task",
    )
    print(card.summary_text())

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        json_path, txt_path = scorecard_paths(args.out)
        json_path.write_text(card.full_json(), encoding="utf-8")
        txt_path.write_text(card.summary_text(), encoding="utf-8")
        print(f"wrote {json_path.as_posix()}")
        print(f"wrote {txt_path.as_posix()}")

    # Whether every run was SCORED -- never whether a repair landed. `0081`
    # decision 5 says the direction of the result is not a gate.
    return 0 if all(row.scored for row in card.rows) else 1


async def run_repair(args: argparse.Namespace) -> int:
    """Drive the product's repair loop over the chosen fixtures.

    `0097` decision 4 authorised **four runs** and a hard ceiling of 96 model
    calls, on `0044` decision 1's terms re-adopted verbatim. `--limit` is the
    ceiling on runs and `--fixture` chooses which: the four runs that
    demonstrate anything are not the first four in directory order, because the
    loop only has something to repair on a fixture whose verification failed.

    One `RecordingProvider` per fixture captures **both** agents the loop drives
    -- the in-loop verifications and the repairs -- because `transcript_key`
    keys on the system prompt and the two agents render different ones. That is
    what makes a whole loop replayable for nothing.
    """
    # Resolved ONCE and used twice: the cap the loop runs under and the cap
    # the card stamps must be the same number, or a replayed card reports a
    # configuration the run did not have (`0105` decision 4).
    if args.prove and resolve_engine_binary() is None:
        # `run_verify`'s guard, for the identical reason: `EngineUnavailable`
        # is a reported path (`0109` decision 8), so a prover-on run with no
        # engine degrades silently to prover-off and the card does not say so.
        raise FileNotFoundError(
            "--prove was given and no verification engine resolves. In a "
            "checkout only the PATH branch of resolve_external_binary can "
            "succeed, so put vendor/nusmv on PATH. Refusing here rather than "
            "recording a prover-on card that a prover never touched."
        )

    cap = (
        resolve_max_iterations()
        if args.max_iterations is None
        else args.max_iterations
    )
    loaded = select_fixtures(load_fixtures(args.defects), args.fixture)
    if args.limit is not None and args.limit < len(loaded):
        print(
            f"NOTE: {len(loaded)} fixture(s) selected, --limit {args.limit} "
            f"applied; the remaining {len(loaded) - args.limit} are NOT run "
            "and are ABSENT from the card rather than counted as failures."
        )
        loaded = loaded[: args.limit]

    # Resolved once and used for both the read and the write side: the
    # factory that replays and the recorder that stores must agree on the
    # directory, or a replay would read one arm while a record wrote the
    # other.
    repair_transcripts = repair_transcripts_for(
        args.prove, args.repair_transcripts
    )
    build, kind, model, resolved_from = agent_provider_factory(
        tuple(item.id for item in loaded),
        record=args.record,
        transcripts=repair_transcripts,
    )
    template = load_template(REPAIR_TEMPLATE_ID)

    rows: list[RepairRow] = []
    with tempfile.TemporaryDirectory(prefix="automationai-repair-") as scratch_dir:
        scratch = Path(scratch_dir)
        with projects_root_env(args.projects_root):
            store = await build_store(scratch / "graph" / "graph.db", args.corpus)
            try:
                for item in loaded:
                    requirements = load_requirements(item)
                    if args.prove:
                        # The same switch the detection arm throws, thrown the
                        # same way (`0117` decision 1): `run_repair_loop`
                        # counts `formal_property` on the approved set and runs
                        # the prover only `if prove is not None and posed`.
                        requirements = merge_properties(
                            requirements,
                            load_approved_properties(
                                properties_path(args.properties, item.id)
                            ),
                        )
                    provider = build(item.id)
                    rows.append(
                        await score_repair_fixture(
                            item,
                            requirements=requirements,
                            provider=provider,
                            store=store,
                            workspace=scratch / "workspace" / item.id,
                            scratch=scratch,
                            max_iterations=cap,
                            prove=args.prove,
                        )
                    )
                    # Written as each fixture finishes, not at the end: a run
                    # interrupted at fixture three must not throw away two
                    # paid-for loops (`run_suite`'s rule).
                    if isinstance(provider, RecordingProvider):
                        write_transcript(
                            repair_transcripts, provider.transcript()
                        )
            finally:
                # Explicit: a sqlite3 handle left open kills directory teardown
                # on Windows, and `with conn` manages transactions, not closure.
                store.close()

    card = build_repair_card(
        rows,
        mode="record" if args.record else "replay",
        prompt_id=template.id,
        prompt_version=template.version,
        provider_kind=kind,
        model=model,
        corpus=args.corpus,
        projects_root=args.projects_root,
        resolved_from=resolved_from,
        max_iterations=cap,
        deadline_seconds=resolve_deadline_seconds(),
        prover=args.prove,
        engine=engine_stamp() if args.prove else "",
    )
    print(card.summary_text())

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        json_path, txt_path = scorecard_paths(args.out)
        json_path.write_text(card.full_json(), encoding="utf-8")
        txt_path.write_text(card.summary_text(), encoding="utf-8")
        print(f"wrote {json_path.as_posix()}")
        print(f"wrote {txt_path.as_posix()}")

    # Whether every run was SCORED -- never whether a repair landed. `0081`
    # decision 5 says the direction of the result is not a gate and the `P9-H`
    # precedent governs: a drill allowed to fail, answered by fixing or by
    # recording, never by declaring around.
    return 0 if all(row.scored for row in card.rows) else 1


def scorecard_paths(out: Path) -> tuple[Path, Path]:
    """The `.json` and `.txt` files `--out` names, by appending to the basename.

    Never `with_suffix`: it treats the last dotted part of the name as the
    suffix to replace, so `--out .../baseline-generate-st-v2.1` named the
    **v2** card's files and overwrote them (`P17-E2`, `0185`). A version in
    a basename is part of the name, not a suffix.
    """
    return out.with_name(out.name + ".json"), out.with_name(out.name + ".txt")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m backend.eval")
    parser.add_argument(
        "mode",
        choices=(
            "live",
            "replay",
            "defects",
            "extract",
            "formalize",
            "verify",
            "repair",
            "task-extract",
            "task-repair",
        ),
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help=(
            "maximum tasks to run. REQUIRED for live: it is the authorised "
            "spend ceiling, and a re-run counts against it"
        ),
    )
    parser.add_argument(
        "--record",
        action="store_true",
        help=(
            "extract, formalize, verify, repair, task-extract and task-repair "
            "only: make REAL model calls and store the replies. Requires "
            "--limit, on the same terms live does (0044 decision 1, 0096 "
            "decision 3). Without it these modes replay and spend nothing"
        ),
    )
    parser.add_argument("--tasks", type=Path, default=DEFAULT_TASKS)
    parser.add_argument("--defects", type=Path, default=DEFAULT_DEFECTS)
    parser.add_argument("--transcripts", type=Path, default=DEFAULT_TRANSCRIPTS)
    parser.add_argument(
        "--extract-transcripts", type=Path, default=DEFAULT_EXTRACT_TRANSCRIPTS
    )
    parser.add_argument(
        "--verify-transcripts", type=Path, default=DEFAULT_VERIFY_TRANSCRIPTS
    )
    parser.add_argument(
        "--repair-transcripts",
        type=Path,
        default=DEFAULT_REPAIR_TRANSCRIPTS,
        help=(
            "the repair arm's transcript directory. Under --prove a run that "
            "did not choose one records into and replays from "
            "eval/repair-prover-on-transcripts instead: the two arms key "
            "differently and may never share a directory (0119 decision 5)"
        ),
    )
    parser.add_argument(
        "--formalize-transcripts",
        type=Path,
        default=DEFAULT_FORMALIZE_TRANSCRIPTS,
    )
    parser.add_argument(
        "--properties",
        type=Path,
        default=DEFAULT_PROPERTIES,
        help=(
            "the drafted formal properties, one file per fixture. formalize "
            "WRITES here; verify and repair READ here and only when --prove "
            "is given (0117 decision 5)"
        ),
    )
    parser.add_argument(
        "--prove",
        action="store_true",
        help=(
            "verify and repair only: pose each fixture's APPROVED formal "
            "properties and run the engine. Absent, both call sites pass "
            "prove=None exactly as they did before P14-J and 0115 decision 4's "
            "default is untouched. Needs the engine resolvable -- in a "
            "checkout that means vendor/nusmv on PATH, because "
            "resolve_external_binary's first two branches are the frozen "
            "payload and the data-root cache and neither exists here (0117 "
            "decision 9)"
        ),
    )
    parser.add_argument(
        "--task-requirements", type=Path, default=DEFAULT_TASK_REQUIREMENTS
    )
    parser.add_argument(
        "--task-extract-transcripts",
        type=Path,
        default=DEFAULT_TASK_EXTRACT_TRANSCRIPTS,
    )
    parser.add_argument(
        "--task-repair-transcripts",
        type=Path,
        default=DEFAULT_TASK_REPAIR_TRANSCRIPTS,
    )
    parser.add_argument(
        "--fixture",
        action="append",
        default=None,
        metavar="ID",
        help=(
            "repair only: run just the named fixture; repeatable. Decided in "
            "flight under master plan section 6.4 -- reversible, no public "
            "contract -- and pinned by test_eval_repair.py. --limit takes the "
            "first N in directory order, which cannot name the four runs 0097 "
            "decision 4 bought; without this the replay of a recorded run "
            "would not be reproducible from a committed command line"
        ),
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        metavar="N",
        help=(
            "repair and task-repair only: the iteration cap, OVERRIDING "
            "AUTOMATIONAI_REPAIR_MAX_ITERATIONS. Absent, the environment still "
            "decides. 0105 decision 4, on --fixture's verbatim reasoning: a "
            "recorded run must be reproducible from a committed command line, "
            "and the cap is the single most load-bearing parameter of P13-L's "
            "measurement -- 0 is the loop-off arm and 3 the loop-on one. Zero "
            "is accepted and meaningful (verify once, never repair); a "
            "negative value is refused rather than silently falling back"
        ),
    )
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--projects-root", type=Path, default=DEFAULT_PROJECTS_ROOT)
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="scorecard basename; .json and .txt are written beside it",
    )
    parser.add_argument(
        "--redact",
        action="store_true",
        help=(
            "live, replay and defects only: write and print the redacted card "
            "instead -- no failure detail, no corpus path, no projects root. "
            "The form a run against a proprietary corpus may be pasted in "
            "(0092 decision 9). Refused on the other modes, whose cards have "
            "no redacted rendering yet"
        ),
    )
    return parser.parse_args(argv)


async def main(argv: list[str]) -> int:
    args = parse_args(argv)

    spends = args.mode == "live" or (
        args.record
        and args.mode
        in (
            "extract",
            "formalize",
            "verify",
            "repair",
            "task-extract",
            "task-repair",
        )
    )
    if spends and args.limit is None:
        print(
            "runs that spend need an explicit --limit: it is the authorised "
            "spend ceiling (0044 decision 1, 0091 decision 7, 0096 "
            "decision 3), and a re-run of a failed task is a new call that "
            "counts against it.",
            file=sys.stderr,
        )
        return 2

    if args.record and args.mode not in (
        "extract",
        "formalize",
        "verify",
        "repair",
        "task-extract",
        "task-repair",
    ):
        print(
            "--record applies to the extract, formalize, verify, repair, "
            "task-extract and task-repair modes only; live already records and "
            "replay and defects never do.",
            file=sys.stderr,
        )
        return 2

    if args.redact and args.mode not in REDACT_MODES:
        print(
            "--redact applies to the live, replay and defects modes only: "
            "Scorecard.redacted() is the one redacted rendering there is "
            "(0092 decision 9), and the verify, repair and task cards have "
            "no redacted() yet. Accepting the flag here would write an "
            "unredacted card while the command line says otherwise.",
            file=sys.stderr,
        )
        return 2

    if args.prove and args.mode not in ("verify", "repair"):
        print(
            "--prove applies to the verify and repair modes only; no other "
            "mode has an approved requirement set to pose a property on.",
            file=sys.stderr,
        )
        return 2

    if args.fixture and args.mode != "repair":
        print(
            "--fixture applies to the repair mode only; the others select "
            "with --limit and --tasks.",
            file=sys.stderr,
        )
        return 2

    if args.max_iterations is not None and args.mode not in (
        "repair",
        "task-repair",
    ):
        print(
            "--max-iterations applies to the repair and task-repair modes "
            "only; no other mode runs the loop.",
            file=sys.stderr,
        )
        return 2

    if args.max_iterations is not None and args.max_iterations < 0:
        print(
            "--max-iterations must be zero or more; "
            f"{args.max_iterations} was given. resolve_max_iterations() falls "
            "back to the default on a negative ENVIRONMENT value, which is "
            "right for a variable nobody typed on purpose and wrong for a "
            "flag somebody did: a run whose cap silently became 3 is not the "
            "run its command line says it is.",
            file=sys.stderr,
        )
        return 2

    if args.mode in (
        "extract",
        "formalize",
        "verify",
        "repair",
        "task-extract",
        "task-repair",
    ):
        try:
            if args.mode == "extract":
                return await run_extract(args)
            if args.mode == "formalize":
                return await run_formalize(args)
            if args.mode == "repair":
                return await run_repair(args)
            if args.mode == "task-extract":
                return await run_task_extract(args)
            if args.mode == "task-repair":
                return await run_task_repair(args)
            return await run_verify(args)
        except TranscriptMissError as exc:
            # A miss is a run that could not be made, never a scored failure:
            # it means the replayed run assembled a different prompt from the
            # recorded one, which is a fact about the harness or about the
            # committed requirement sets and never about the model.
            print(f"the run could not be made: {exc}", file=sys.stderr)
            return 2
        except (FileNotFoundError, FileExistsError, OSError, ValueError) as exc:
            print(f"the run could not be made: {exc}", file=sys.stderr)
            return 2
        except (RequirementsError, PropertiesError) as exc:
            # The approval gate refused -- either the requirement set's or, as
            # of `P14-J`, the formal-property set's. A run-level refusal rather
            # than a scored row: scoring eleven fixtures of twelve without
            # saying so is the silent cap this repository keeps finding.
            print(f"the run could not be made: {exc}", file=sys.stderr)
            return 2

    build_provider: ProviderFactory
    try:
        if args.mode == "defects":
            build_provider, tasks = fixture_provider_factory(args.defects)
        else:
            tasks = load_tasks(args.tasks)
    except (ValueError, OSError) as exc:
        print(f"could not load the task set: {exc}", file=sys.stderr)
        return 2

    if args.limit is not None:
        if args.limit < len(tasks):
            print(
                f"NOTE: {len(tasks)} task(s) found, --limit {args.limit} "
                f"applied; the remaining {len(tasks) - args.limit} are NOT run "
                "and are absent from the scorecard rather than scored as "
                "failures."
            )
        tasks = tasks[: args.limit]

    try:
        if args.mode == "live":
            build_provider, kind, model, resolved_from = live_provider_factory()
        elif args.mode == "defects":
            # No layer was consulted, so `resolved_from` is empty rather than
            # carrying a plausible-looking entry. A fixture run resolved
            # nothing, and saying otherwise on the card would be a small lie
            # in the one field a reader trusts to explain where a number came
            # from.
            kind, model, resolved_from = FIXTURE_PROVIDER_KIND, FIXTURE_MODEL, {}
        else:
            build_provider = replay_provider_factory(args.transcripts)
            kind, model, resolved_from = replay_stamp(args.transcripts, tasks)
    except (FileNotFoundError, ValueError) as exc:
        print(f"the run could not be made: {exc}", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory(prefix="automationai-eval-") as scratch:
        paths = RunPaths(
            corpus=args.corpus,
            projects_root=args.projects_root,
            scratch=Path(scratch),
            transcripts=args.transcripts,
        )
        try:
            card = await run_suite(
                tasks,
                paths=paths,
                mode=args.mode,
                provider_kind=kind,
                model=model,
                resolved_from=resolved_from,
                build_provider=build_provider,
            )
        except (
            FileExistsError,
            FileNotFoundError,
            ValueError,
            TranscriptMissError,
        ) as exc:
            # A transcript miss lands here rather than in a scorecard row: it
            # is a run that could not be made, not a task that failed.
            # FileExistsError is the overwrite guard refusing a live
            # re-record into a populated directory -- exit 2 like the other
            # six modes, never a traceback whose exit code 1 collides with
            # "ran, rows failed".
            print(f"the run could not be made: {exc}", file=sys.stderr)
            return 2

    # Redaction happens once, here, and everything downstream renders the same
    # object -- so the printed card, the JSON and the text cannot disagree
    # about what was suppressed.
    rendered = card.redacted() if args.redact else card

    print(rendered.summary_text())

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        json_path, txt_path = scorecard_paths(args.out)
        json_path.write_text(rendered.full_json(), encoding="utf-8")
        txt_path.write_text(rendered.summary_text(), encoding="utf-8")
        print(f"wrote {json_path.as_posix()}")
        print(f"wrote {txt_path.as_posix()}")

    return 0 if card.passed == len(card.rows) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
