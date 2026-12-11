"""Driving the repair loop over the seeded-defect fixtures, and its card.

`0097`. This module drives the **product's own** loop --
`backend.app.repair.coordinator.run_repair_loop`, and through it the product's
apply gate, its verifier and its repair agent -- and changes none of it. Every
one of those lives in a module `P13-G`'s brief lists as `forbidden` or as
read-only, which is the guard `backend/eval/runner.py` and
`backend/eval/verification.py` both state for their halves: *a measuring stick
that files down the thing it measures measures nothing.*

**Nothing is written under `AUTOMATIONAI_DATA_DIR`.** The product's trace store
is the fifth accumulating producer under that directory (`0097` decision 5) and
this harness deliberately does not become a sixth: `run_repair_loop` hands the
trace back as an object, the coordinator writes nothing itself, and the whole
trace is carried on the card instead. Every directory this module writes into is
one the caller handed it.

**What this card is NOT.** It is not a measurement of whether the loop helps.
That is `P13-L`'s -- loop-on versus loop-off over the golden set, mandatory
under `0081` decision 5, with its own authorisation. `0097` decision 4 bought
**four runs**, which is enough to show a repair landing on more than one fixture
and the loop terminating by more than one of its reasons, and is not enough to
answer *how often*. The bound is printed on the card's own face so a reader who
wants the number without the qualification has to work at it.

**Every call goes through one provider**, which is what makes a repair run
recordable and replayable at all: `transcript_key(system, prompt)` keys the
verification agent's calls and the repair agent's calls apart by their system
prompts, so one `RecordingProvider` per fixture captures the whole loop and one
`ReplayProvider` reproduces it for nothing. A replay **miss** raises
`TranscriptMissError` and never falls back to a live call (`0091` decision 3).
"""

import dataclasses
import json
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from backend.app.graph.store import GraphStore
from backend.app.llm.structured import GeneratedCode, parse_generated_code
from backend.app.repair.coordinator import run_repair_loop
from backend.app.repair.models import RepairFailure, RepairTrace
from backend.app.repair.repair import REPAIR_TEMPLATE_ID
from backend.app.requirements.models import Requirement
from backend.app.requirements.review import load_approved_at
from backend.app.verification.spans import ContainerText
from backend.eval.defects import LoadedFixture
from backend.eval.runner import CountingProvider, classify, reply_bytes, scrub
from backend.eval.task import EvalTask
from backend.eval.transcript import Transcript, TranscriptMissError
from backend.eval.verification import (
    EngineProver,
    apply_answer,
    container_texts_of,
    requirements_path,
)

#: Bumped when the **repair** card's scored meaning changes. Separate from
#: `scorecard.HARNESS_VERSION` and from `VERIFY_HARNESS_VERSION` on purpose:
#: the three cards measure different things and must move independently.
REPAIR_HARNESS_VERSION = 1

#: Printed on the card's own face, for `VERIFY_BOUND_NOTE`'s reason: a figure
#: whose qualification lives in a decision record is a figure that will be
#: quoted without it.
REPAIR_BOUND_NOTE = (
    "WHAT THIS CARD IS. Four runs of the repair loop over HAND-AUTHORED "
    "fixtures carrying one planted defect each, authorised by 0097 decision 4 "
    "as a demonstration and explicitly NOT as a measurement of whether the "
    "loop helps. That question -- loop-on versus loop-off over the golden set "
    "-- is P13-L's, is mandatory under 0081 decision 5, and has its own "
    "authorisation. A hand-written bug may not resemble the mistakes a model "
    "actually makes (0092 decision 4), so nothing here bounds anything about "
    "real generated code. Do not quote it as a repair rate."
)

#: The task-side card's note. `0092` decision 4's sentence is the one thing
#: that MUST NOT be carried across: these rows verify code the MODEL wrote, so
#: the bound that qualifies a hand-authored fixture number does not apply and
#: repeating it would disclaim a measurement that does not need disclaiming.
#: What replaces it is the bound this arm really carries (`0092` decision 5).
REPAIR_TASK_BOUND_NOTE = (
    "WHAT THIS CARD IS. The repair loop over the NINE GOLDEN GENERATION TASKS "
    "-- answers the MODEL itself wrote, replayed byte-identical from the "
    "generation transcripts golden-generate-st-v1 scored. Authorised by 0105 "
    "decision 2 as one half of P13-L's mandatory loop-on-versus-loop-off "
    "measurement (0081 decision 5). Unlike the fixture cards this one does NOT "
    "carry 0092 decision 4's bound -- there is no hand-written bug here to "
    "resemble anything -- but it DOES carry 0092 decision 5's: the corpus is "
    "the DETERMINISTIC HALF ONLY, testdata/project, and nothing here bounds "
    "anything about a real customer project. Two tasks abort at iteration 0 "
    "for zero calls because their recorded answer does not resolve; they are "
    "reported as aborted and are NOT scored as failures."
)

#: The rule that decides what `repaired` means on a row below. Written before
#: the runs, on `MATCH_RULE_NOTE`'s reasoning: a rule written after the figure
#: is a rule fitted to it.
REPAIR_RULE_NOTE = (
    "WHAT `repaired` MEANS. A row is `repaired` when the loop's FIRST "
    "verification reported failed > 0 and its LAST reported failed == 0. It "
    "says the loop turned a failing requirement set into a passing one on this "
    "fixture; it does NOT say the planted defect was fixed, because a "
    "requirement-scoped verifier can only judge requirements and P13-F "
    "measured that gap directly (recall 5/8). Whether a repair fixed the "
    "planted defect is a span-overlap question this card does not ask and "
    "0097 decision 4 did not buy."
)


class RepairRow(BaseModel):
    """One fixture's run of the loop, and the whole trace it produced.

    **Every scored number below is a property computed from `trace`, not a
    stored field**, and that is `0096` decision 1's rule applied one card
    further on: a stored `termination` beside a trace saying something else
    would validate, serialise and read as authoritative, and it would be
    silently false -- the family of failure `0077` decision 2 records. The only
    stored numbers are the ones the trace cannot know: what the *provider*
    counted, and what the *harness* failed at.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    fixture_id: str

    #: A clean control carries no planted defect. Its verification is expected
    #: to report no failures at all, which terminates the loop at iteration 0
    #: for one call -- a cheap and meaningful outcome rather than a wasted run.
    clean_control: bool

    #: How many approved requirements the loop verified against.
    requirements: int = 0

    #: `complete()` calls this fixture's run made. Summed over the card, this
    #: is the spend `E12` reports against `0097` decision 4's ceiling of 96.
    #: Named for the provider rather than for the model because pydantic
    #: reserves the `model_` prefix and warns on a field that takes it.
    provider_calls: int = 0
    reply_bytes: int = 0
    seconds: float = 0.0

    #: The loop's whole trace, carried on the card rather than written to a
    #: file of its own. See the module docstring: this harness does not become
    #: a sixth accumulating producer, and a trace nobody can read is not
    #: evidence of anything.
    trace: RepairTrace | None = None

    #: Set when the run could not be made at all -- a missing approved set, an
    #: unparseable fixture reply. Distinct from the loop's own `aborted`, which
    #: is a scored outcome and not a harness failure.
    failure: str = ""
    detail: str = ""

    @property
    def scored(self) -> bool:
        return not self.failure

    @property
    def termination(self) -> str:
        """`all_pass`, `cap`, `timeout` or `aborted`; empty if nothing ran."""
        return self.trace.termination.value if self.trace else ""

    @property
    def reason(self) -> str:
        return self.trace.reason if self.trace else ""

    @property
    def iterations(self) -> int:
        return len(self.trace.iterations) if self.trace else 0

    @property
    def agent_calls(self) -> int:
        """Adapter invocations -- verifications plus repairs.

        Not the same number as `provider_calls`, which counts `complete()` and
        so includes every retry inside an adapter.
        """
        return self.trace.agent_calls if self.trace else 0

    @property
    def failed_at_start(self) -> int:
        """Failures at the loop's **first** completed iteration.

        Load-bearing beside `failed_at_end`: a run that started at zero
        failures says nothing about repair, and a card reporting only the final
        count would hide exactly that.
        """
        return self.trace.iterations[0].failed if self.trace and self.trace.iterations else 0

    @property
    def failed_at_end(self) -> int:
        return self.trace.iterations[-1].failed if self.trace and self.trace.iterations else 0

    @property
    def unknown_at_end(self) -> int:
        return self.trace.iterations[-1].unknown if self.trace and self.trace.iterations else 0

    @property
    def repaired(self) -> bool:
        """`REPAIR_RULE_NOTE`'s definition, computed rather than judged."""
        return self.failed_at_start > 0 and self.failed_at_end == 0


class RepairHeader(BaseModel):
    """What was run. Every field here is part of the card's meaning."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    harness_version: int = REPAIR_HARNESS_VERSION

    #: `record` or `replay`. **Excluded from `canonical_json`**, for
    #: `Scorecard.canonical_json`'s reason: it is `record` in the recording and
    #: `replay` in the replay by construction.
    mode: str

    #: From `repair_st.md`'s front matter. The attribution `0031` decision 6
    #: required and could not enforce until a harness existed to stamp it.
    prompt_id: str
    prompt_version: int

    provider_kind: str
    model: str
    corpus: str
    projects_root: str
    resolved_from: dict[str, str] = {}

    #: `P14-J`, `0117` decision 9. Whether the **engine** was posed on this
    #: run. Defaulted false so every card recorded before this block reads back
    #: unchanged, and part of the compared projection on purpose: a prover-on
    #: card and a prover-off card describe different runs and must never
    #: compare equal.
    prover: bool = False

    #: Where the engine resolved from, **repository-relative** when it is
    #: inside the checkout, and empty when `prover` is false. Relative rather
    #: than absolute because `canonical_json` is compared between machines and
    #: an absolute path is machine-local; recorded at all because `F13` says a
    #: checkout can only resolve the engine from `PATH`, so a card that did not
    #: say where it came from could not be told from one that silently found
    #: nothing. **A replay of a prover-on card needs an engine**; the card's
    #: own face says so below.
    engine: str = ""

    #: What the loop was configured with. A card read without them cannot tell
    #: a `cap` at 3 from a `cap` at 0.
    max_iterations: int = 0
    deadline_seconds: float = 0.0

    note: str = REPAIR_BOUND_NOTE
    repair_rule: str = REPAIR_RULE_NOTE

    #: What the rows ARE, which decides how the `kind` column may be read.
    #: `fixture` prints `planted`/`clean` from `RepairRow.clean_control`, which
    #: is the seeded-defect set's vocabulary. `task` prints `golden`, because
    #: on a golden generation task `clean_control` is False and printing
    #: `planted` for it would put a false statement on the card's own face --
    #: there is no planted defect in an answer the model wrote unprompted.
    #:
    #: Defaulted to `fixture`, so every card written before `P13-L` renders
    #: byte-identically and an older card read back gets the right value.
    row_kind: str = "fixture"


class RepairCard(BaseModel):
    """One repair-loop run over a chosen set of fixtures."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = 1
    header: RepairHeader
    rows: tuple[RepairRow, ...] = ()

    @property
    def calls(self) -> int:
        return sum(row.provider_calls for row in self.rows)

    @property
    def repaired(self) -> int:
        return sum(1 for row in self.rows if row.repaired)

    @property
    def terminations(self) -> dict[str, int]:
        """How many rows stopped for each reason, in a fixed order.

        Fixed rather than insertion-ordered so the card is comparable between
        runs, and listing a reason with a count of zero rather than omitting
        it, because *"no run timed out"* and *"timeout is not a thing that can
        happen"* are different statements.
        """
        counts = {"all_pass": 0, "cap": 0, "timeout": 0, "aborted": 0}
        for row in self.rows:
            if row.termination in counts:
                counts[row.termination] += 1
        return counts

    def full_json(self) -> str:
        return (
            json.dumps(self.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
        )

    def canonical_json(self) -> str:
        """The comparable projection: what a replay must reproduce.

        `0091` decision 4's basis, for the same reason `VerifyCard` gives:
        `.gitattributes` pins `-text` on `testdata/**` and
        `eval/defects/**/*.st` and nothing else, so this card's JSON is
        line-ending-translated under `core.autocrlf=true` and its bytes on disk
        differ between the two CI runners. `header.mode` and every `seconds`
        -- the row's, the trace's and each iteration's -- are excluded because
        they cannot be deterministic, not because they are inconvenient.
        """
        data = self.model_dump(mode="json")
        header = dict(data["header"])
        header.pop("mode", None)
        rows = []
        for row in data["rows"]:
            trimmed = {key: value for key, value in row.items() if key != "seconds"}
            trace = trimmed.get("trace")
            if isinstance(trace, dict):
                trace = {k: v for k, v in trace.items() if k != "seconds"}
                trace["iterations"] = [
                    {k: v for k, v in it.items() if k != "seconds"}
                    for it in trace.get("iterations", [])
                ]
                trimmed["trace"] = trace
            rows.append(trimmed)
        return (
            json.dumps(
                {**data, "header": header, "rows": rows}, sort_keys=True, indent=2
            )
            + "\n"
        )

    def summary_text(self) -> str:
        """The plain-text card, written for someone reading it cold.

        The bound comes first and the outcome last, deliberately -- and so does
        the rule that says what `repaired` means, for `VerifyCard`'s reason.
        """
        head = self.header
        lines = [
            "AutomationAI repair-loop scorecard",
            "=" * 72,
            head.note,
            "-" * 72,
            head.repair_rule,
            "=" * 72,
            f"harness version : {head.harness_version}",
            f"mode            : {head.mode}",
            f"prompt          : {head.prompt_id} version {head.prompt_version}",
            f"provider kind   : {head.provider_kind}",
            f"model           : {head.model}",
            f"corpus          : {head.corpus}",
            f"projects root   : {head.projects_root}",
            f"iteration cap   : {head.max_iterations}",
            f"deadline        : {head.deadline_seconds:.0f}s",
        ]
        for value, source in sorted(head.resolved_from.items()):
            lines.append(f"  {value:<13} : resolved from the {source} layer")
        if head.prover:
            # Printed only on a prover-on card, so every card recorded before
            # `P14-J` renders byte-identically to the way it was recorded.
            lines.extend(
                [
                    "prover          : ON",
                    f"engine          : {head.engine}",
                    "REPLAYING THIS CARD NEEDS AN ENGINE. resolve_external_binary "
                    "tries the frozen payload's bin/, then the data-root cache, "
                    "then PATH; in a checkout only the third can succeed, so the "
                    "path above is where this run found it (F13, 0117 D9).",
                ]
            )
        lines.extend(
            [
                "-" * 72,
                f"{'fixture':<32} {'kind':<7} {'termination':<9} {'req':>3} "
                f"{'it':>3} {'F0':>3} {'Fn':>3} {'Un':>3} {'fix':>4} "
                f"{'agent':>5} {'call':>4} {'secs':>7}",
            ]
        )
        for row in self.rows:
            kind = (
                "golden"
                if head.row_kind == "task"
                else ("clean" if row.clean_control else "planted")
            )
            lines.append(
                f"{row.fixture_id:<32} {kind:<7} {row.termination:<9} "
                f"{row.requirements:>3} {row.iterations:>3} "
                f"{row.failed_at_start:>3} {row.failed_at_end:>3} "
                f"{row.unknown_at_end:>3} {'yes' if row.repaired else 'no':>4} "
                f"{row.agent_calls:>5} {row.provider_calls:>4} {row.seconds:>7.1f}"
            )

        counts = self.terminations
        lines.extend(
            [
                "-" * 72,
                f"rows repaired        : {self.repaired}/{len(self.rows)}",
                "terminations         : "
                + ", ".join(f"{name}={count}" for name, count in counts.items()),
                # NOT "model calls this run". `complete()` is called the same
                # number of times in a recording and in its replay -- the
                # ReplayProvider counts every lookup it serves -- so a bare
                # count on a replay card reads as spend that never happened.
                # The label says which it is, from the header that knows.
                f"provider calls       : {self.calls}"
                + (
                    "   (LIVE model calls; this run spent them)"
                    if head.mode == "record"
                    else "   (transcript lookups; a replay spends nothing)"
                ),
                f"runs scored          : "
                f"{sum(1 for row in self.rows if row.scored)}/{len(self.rows)}",
            ]
        )
        for row in self.rows:
            if row.failure:
                lines.extend(["", f"[{row.fixture_id}] {row.failure}: {row.detail}"])
            if row.reason:
                lines.append(f"[{row.fixture_id}] {row.termination}: {row.reason}")
        for row in self.rows:
            for iteration in (row.trace.iterations if row.trace else ()):
                for warning in iteration.warnings:
                    lines.append(
                        f"[{row.fixture_id}] iteration {iteration.index} "
                        f"warning: {warning}"
                    )
        return "\n".join(lines) + "\n"


def load_requirements(item: LoadedFixture) -> tuple[Requirement, ...]:
    """One fixture's approved requirement set, or a run-level refusal.

    Raises:
        RequirementsError: no approved set beside `fixture.json`. A **run**
            refusal and not a scored row, exactly as `load_inputs` treats it:
            a run that scored three fixtures of four without saying so is the
            silent cap this repository keeps finding.
    """
    return load_approved_at(requirements_path(item.directory))


def task_requirements_path(directory: Path, task: EvalTask) -> Path:
    """Where one golden task's approved requirement set lives.

    Flat and per-task rather than a directory each, because a task is one JSON
    file and has no directory of its own to sit beside. `0105` decision 5's
    directory (`eval/task-requirements/`) is deliberately not shared with the
    fixtures': a task set and a fixture set are verified against different
    code, and a path that could hold either is a path that will one day hold
    the wrong one.
    """
    return directory / f"{task.id}.json"


def load_task_requirements(
    directory: Path, task: EvalTask
) -> tuple[Requirement, ...]:
    """One golden task's approved requirement set, or a run-level refusal.

    Raises:
        RequirementsError: no approved set for this task. A **run** refusal and
            not a scored row, exactly as `load_requirements` treats it: a run
            that scored seven tasks of nine without saying so is the silent cap
            this repository keeps finding.
    """
    return load_approved_at(task_requirements_path(directory, task))


def recorded_answer(transcript: Transcript) -> str:
    """The generation reply a golden task's committed transcript holds.

    `F8`: all nine transcripts hold exactly one entry, so the recorded answer
    is unambiguous and is reached WITHOUT reassembling the generation prompt --
    which would need the graph store, the context budget and the token counter
    to agree with the run that recorded it, three more things to get wrong for
    no gain. A transcript with any other number of entries is refused rather
    than guessed at, because "the first of several" is a choice this function
    has no basis to make.

    Raises:
        ValueError: the transcript does not hold exactly one entry.
    """
    if len(transcript.entries) != 1:
        raise ValueError(
            f"{transcript.task_id}'s generation transcript holds "
            f"{len(transcript.entries)} entries, not the single entry F8 "
            "asserts. Which of them is the answer golden-generate-st-v1 "
            "scored is not something this function can know, and guessing "
            "would silently score a retry as the run."
        )
    return transcript.entries[0].reply


async def score_answer(
    *,
    row_id: str,
    reply: str,
    request: str,
    project: str,
    clean_control: bool,
    requirements: Sequence[Requirement],
    provider: CountingProvider,
    store: GraphStore,
    workspace: Path,
    scratch: Path,
    max_iterations: int | None = None,
    deadline_seconds: float | None = None,
    prove: bool = False,
) -> RepairRow:
    """Run the product's loop over ONE recorded answer and score what it did.

    Split out of `score_fixture` at `P13-L` so the golden-task arm drives the
    **same** code rather than a second copy of it (`0105` decision 2). The two
    callers below differ only in where the four values come from: a fixture
    carries its reply, prompt and project in `fixture.json`; a golden task
    carries the prompt and project in its task file and the reply in the
    generation transcript `golden-generate-st-v1` scored.

    Not shared for tidiness -- shared because a second copy of the loop-driving
    code would be a second thing to get wrong, and the arm whose copy was wrong
    is the one whose number this block is about to publish.
    """
    started = time.monotonic()
    try:
        answer = parse_generated_code(reply)
    except Exception as exc:  # noqa: BLE001 - a bad answer is data, not a crash
        failure, detail = classify(exc)
        return RepairRow(
            fixture_id=row_id,
            clean_control=clean_control,
            requirements=len(requirements),
            failure=failure.value,
            detail=scrub(str(detail), (scratch,)),
        )

    # `None` unless `--prove` was typed. `0115` decision 4's default is about
    # the DEFAULT and it stands: absent the flag this is `None` and the call
    # below is byte for byte the one every committed card was recorded through.
    prover = EngineProver(store=store, project=project) if prove else None

    def produce(
        answer_now: GeneratedCode, *, project: str
    ) -> tuple[ContainerText, ...]:
        """Re-apply from the ORIGINAL corpus on every iteration.

        `workspace` is reused rather than namespaced per iteration, which
        mirrors the product exactly: `apply_generated_code` writes into one
        flat `apply/` directory with no job namespacing and resolves every edit
        against the original project through `resolve_readable_source`
        (`0097` decision 8, fact `F4`). Namespacing it here would make the
        harness kinder to the loop than production is.

        Since `P14-J` the applied result is **kept** when a prover is running,
        because `run_repair_loop` passes `None` for it on the injected-produce
        path and `models_for_claims` reads the produced file. The apply gate is
        driven exactly once per iteration either way -- `produced_from_answer`
        is the same two steps composed.
        """
        applied = apply_answer(
            answer_now, project=project, store=store, workspace=workspace
        )
        if prover is not None:
            prover.remember(applied)
        return container_texts_of(applied)

    try:
        outcome = await run_repair_loop(
            provider,
            job_id=row_id,
            answer=answer,
            project=project,
            request=request,
            started=started,
            produce=produce,
            # NO PROVER IN THE HARNESS'S LOOP UNLESS ONE WAS ASKED FOR
            # (`0115` decision 4, extended by `0117` decision 9). A measuring
            # stick that files down the thing it measures measures nothing,
            # and a harness that spawned NuSMV by DEFAULT would no longer be
            # replaying anything. Stated here rather than relied on: an
            # injected `produce` already yields no `ApplyResult` and therefore
            # no prover, and this makes the arm a fact about the call instead
            # of a consequence of another one.
            prove=prover,
            requirements=requirements,
            max_iterations=max_iterations,
            deadline_seconds=deadline_seconds,
        )
    except TranscriptMissError:
        # NOT a scored result, for `run_task`'s reason: a miss means the
        # replayed run assembled a different prompt from the recorded one,
        # which is a fact about the harness and never about the model.
        #
        # It reaches here at all only because `run_repair_loop` catches
        # `Exception` for its safety property. That is the right behaviour in
        # the product -- a transcript is not a thing production has -- and the
        # wrong one here, so the harness reads the trace back for it rather
        # than letting a miss be scored as an ordinary `aborted`.
        raise

    trace = outcome.trace
    if TranscriptMissError.__name__ in trace.reason:
        raise TranscriptMissError(trace.reason)

    return RepairRow(
        fixture_id=row_id,
        clean_control=clean_control,
        requirements=len(requirements),
        provider_calls=provider.calls,
        reply_bytes=reply_bytes(provider),
        seconds=round(time.monotonic() - started, 3),
        trace=trace,
    )


async def score_fixture(
    item: LoadedFixture,
    *,
    requirements: Sequence[Requirement],
    provider: CountingProvider,
    store: GraphStore,
    workspace: Path,
    scratch: Path,
    max_iterations: int | None = None,
    deadline_seconds: float | None = None,
    prove: bool = False,
) -> RepairRow:
    """Run the product's loop over one planted-defect fixture."""
    return await score_answer(
        row_id=item.id,
        reply=item.reply,
        request=item.fixture.prompt,
        project=item.fixture.project,
        clean_control=item.fixture.is_clean_control,
        requirements=requirements,
        provider=provider,
        store=store,
        workspace=workspace,
        scratch=scratch,
        max_iterations=max_iterations,
        deadline_seconds=deadline_seconds,
        prove=prove,
    )


async def score_task(
    task: EvalTask,
    *,
    reply: str,
    requirements: Sequence[Requirement],
    provider: CountingProvider,
    store: GraphStore,
    workspace: Path,
    scratch: Path,
    max_iterations: int | None = None,
    deadline_seconds: float | None = None,
) -> RepairRow:
    """Run the product's loop over one golden task's RECORDED generation.

    `reply` is passed in rather than read here so the caller owns the one
    decision that matters: the answer under test must be the byte-identical
    one `golden-generate-st-v1` scored, and re-generating it would both spend
    money and measure a different answer from the one the baseline reports.

    `clean_control` is `False` for every task: the flag means *a fixture with
    no planted defect*, which is a property of the seeded-defect set and has no
    counterpart here. Passed explicitly rather than left to default, because
    the card prints it in a column headed `kind`.
    """
    return await score_answer(
        row_id=task.id,
        reply=reply,
        request=task.prompt,
        project=task.project,
        clean_control=False,
        requirements=requirements,
        provider=provider,
        store=store,
        workspace=workspace,
        scratch=scratch,
        max_iterations=max_iterations,
        deadline_seconds=deadline_seconds,
    )


# --------------------------------------------------------------------------
# Accept-when 2: re-reading every span the loop ever showed the repair agent
# --------------------------------------------------------------------------
#
# `0081` decision 5's second acceptance criterion, and `P13-L`'s `E6`.
# `check_spans` states the rule this applies one layer out: *a claim that a
# check ran is worth less than the count it ran over*. So the count is
# published, over every `RepairFailure` in every trace on every card, and the
# checker is proved able to FAIL by a deliberate negative control.
#
# What is re-read, and against what. A `RepairFailure` carries `file`,
# `start_line`, `end_line` and `snippet`, and `snippet` is *the produced text
# at the computed span, re-read from the produced bytes* -- never a line number
# the model supplied, because there is no field it could have supplied one in.
# So: re-produce the container text that iteration really verified, take the
# recorded line range out of it, and require the stored snippet to occur there
# byte for byte.
#
# Line range rather than a column-exact `text_at` slice, stated rather than
# left to be noticed: `Span` carries columns and `RepairFailure` does not, so a
# column-exact re-read is not reconstructible from the trace. Containment in
# the recorded lines is the strongest claim the stored fields CAN support, and
# it is still falsifiable -- a span pointing at the wrong lines fails it, which
# is the failure this exists to catch.


@dataclass(frozen=True)
class SpanCheck:
    """One re-read: which claim, and whether the produced bytes agreed."""

    row_id: str
    iteration: int
    req_id: str
    file: str
    start_line: int
    end_line: int
    ok: bool
    detail: str = ""


@dataclass
class SpanCheckResult:
    """Every re-read for one run, and the counts a reader is owed."""

    row_id: str
    checks: list[SpanCheck] = dataclasses.field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.checks)

    @property
    def failed(self) -> list[SpanCheck]:
        return [check for check in self.checks if not check.ok]


def reread_lines(container_text: str, start_line: int, end_line: int) -> str:
    """The recorded line range, exactly as the produced text holds it.

    Raises:
        IndexError: the range does not address the text. A detected failure
            rather than a silent truncation -- Python would happily slice past
            the end and return something shorter, which is the shape of check
            that cannot fail.
    """
    lines = container_text.split("\n")
    if start_line < 1 or end_line > len(lines) or end_line < start_line:
        raise IndexError(
            f"lines {start_line}-{end_line} do not address the "
            f"{len(lines)} line(s) of the produced container text"
        )
    return "\n".join(lines[start_line - 1 : end_line])


def _span_miss(
    row_id: str, index: int, failure: RepairFailure, detail: str
) -> SpanCheck:
    return SpanCheck(
        row_id=row_id,
        iteration=index,
        req_id=failure.req_id,
        file=failure.file,
        start_line=failure.start_line,
        end_line=failure.end_line,
        ok=False,
        detail=detail,
    )


def _check_one_span(
    row_id: str, index: int, failure: RepairFailure, by_file: dict[str, str]
) -> SpanCheck:
    if failure.file not in by_file:
        return _span_miss(
            row_id,
            index,
            failure,
            f"the trace names {failure.file}, which this iteration did not "
            "produce",
        )
    try:
        window = reread_lines(
            by_file[failure.file], failure.start_line, failure.end_line
        )
    except IndexError as exc:
        return _span_miss(row_id, index, failure, str(exc))

    if failure.snippet not in window:
        return _span_miss(
            row_id,
            index,
            failure,
            f"the stored snippet {failure.snippet[:60]!r} does not occur in "
            f"lines {failure.start_line}-{failure.end_line}, which read "
            f"{window[:60]!r}",
        )
    return SpanCheck(
        row_id=row_id,
        iteration=index,
        req_id=failure.req_id,
        file=failure.file,
        start_line=failure.start_line,
        end_line=failure.end_line,
        ok=True,
    )


def check_trace_spans(
    row_id: str,
    trace: RepairTrace,
    containers_by_iteration: Sequence[Sequence[ContainerText]],
) -> SpanCheckResult:
    """Re-read every failure span in `trace` against what each iteration produced."""
    result = SpanCheckResult(row_id=row_id)
    for iteration in trace.iterations:
        if iteration.index >= len(containers_by_iteration):
            for failure in iteration.failures:
                result.checks.append(
                    _span_miss(
                        row_id,
                        iteration.index,
                        failure,
                        "no produced text was captured for this iteration",
                    )
                )
            continue
        by_file = {
            container.file: container.text
            for container in containers_by_iteration[iteration.index]
        }
        for failure in iteration.failures:
            result.checks.append(
                _check_one_span(row_id, iteration.index, failure, by_file)
            )
    return result


async def drive_and_check_spans(
    *,
    row_id: str,
    reply: str,
    request: str,
    project: str,
    requirements: Sequence[Requirement],
    provider: CountingProvider,
    store: GraphStore,
    workspace: Path,
    max_iterations: int | None = None,
    prove: bool = False,
) -> SpanCheckResult:
    """Replay one run, capturing what each iteration produced, then re-read it.

    `run_repair_loop` is **called**, never reimplemented: the `produce` seam it
    already exposes for this harness is the same seam that makes each
    iteration's text available here. A checker that rebuilt the loop's answer
    sequence itself would be checking its own reconstruction rather than what
    the loop did.

    **`prove` matters here and is not decoration** (`0117` decision 9, `E10`).
    A prover-on run's trace carries failures the *engine* produced, and
    accept-when 2 is *"every `RepairFailure` span is re-read from the produced
    text"* over **every** trace on every card this block writes. Re-reading a
    prover-on run without the prover would replay a different set of failures
    and check spans the recorded run never had.
    """
    captured: list[tuple[ContainerText, ...]] = []
    prover = EngineProver(store=store, project=project) if prove else None

    def produce(
        answer_now: GeneratedCode, *, project: str
    ) -> tuple[ContainerText, ...]:
        applied = apply_answer(
            answer_now, project=project, store=store, workspace=workspace
        )
        if prover is not None:
            prover.remember(applied)
        produced = container_texts_of(applied)
        captured.append(produced)
        return produced

    outcome = await run_repair_loop(
        provider,
        job_id=row_id,
        answer=parse_generated_code(reply),
        project=project,
        request=request,
        started=0.0,
        produce=produce,
        # `None` unless asked for, for the reason the other call site gives.
        prove=prover,
        requirements=requirements,
        max_iterations=max_iterations,
        # The deadline is measured from `started`, pinned at 0.0 above with a
        # frozen clock so this replay cannot inherit a wall clock. A timeout
        # here would silently check fewer spans than the run really had.
        deadline_seconds=1.0e9,
        clock=lambda: 0.0,
    )
    return check_trace_spans(row_id, outcome.trace, captured)


def build_card(
    rows: Sequence[RepairRow],
    *,
    mode: str,
    prompt_id: str,
    prompt_version: int,
    provider_kind: str,
    model: str,
    corpus: Path,
    projects_root: Path,
    resolved_from: dict[str, str],
    max_iterations: int,
    deadline_seconds: float,
    note: str = REPAIR_BOUND_NOTE,
    row_kind: str = "fixture",
    prover: bool = False,
    engine: str = "",
) -> RepairCard:
    """The card, assembled once so every rendering agrees about its contents.

    `note` defaults to the fixture bound, so the six cards committed before
    `P13-L` are byte-unchanged by this parameter existing. It is overridden
    only by the golden-task arm, whose rows carry a different bound -- and the
    bound belongs on the card's own face for `VERIFY_BOUND_NOTE`'s reason: a
    figure whose qualification lives in a decision record is a figure that will
    be quoted without it.
    """
    return RepairCard(
        header=RepairHeader(
            note=note,
            row_kind=row_kind,
            mode=mode,
            prompt_id=prompt_id,
            prompt_version=prompt_version,
            provider_kind=provider_kind,
            model=model,
            corpus=corpus.as_posix(),
            projects_root=projects_root.as_posix(),
            resolved_from=resolved_from,
            max_iterations=max_iterations,
            deadline_seconds=deadline_seconds,
            prover=prover,
            engine=engine,
        ),
        rows=tuple(rows),
    )


__all__ = [
    "REPAIR_BOUND_NOTE",
    "REPAIR_HARNESS_VERSION",
    "REPAIR_RULE_NOTE",
    "REPAIR_TASK_BOUND_NOTE",
    "REPAIR_TEMPLATE_ID",
    "RepairCard",
    "RepairHeader",
    "RepairRow",
    "SpanCheck",
    "SpanCheckResult",
    "build_card",
    "check_trace_spans",
    "drive_and_check_spans",
    "reread_lines",
    "load_requirements",
    "load_task_requirements",
    "recorded_answer",
    "score_answer",
    "score_fixture",
    "score_task",
    "task_requirements_path",
]
