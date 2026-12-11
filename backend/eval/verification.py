"""Scoring the verifier: the match rule, and the first precision/recall number.

`0096` decisions 1, 2 and 8. This module drives the **product's own**
verification path -- `apply_generated_code`, `load_approved_at`,
`verify_generated_code`, `resolve_quote` -- and changes none of it. Every one
of those lives in a module this block lists as `forbidden` or as read-only,
which is the guard `backend/eval/runner.py` states for the generation half: a
measuring stick that files down the thing it measures measures nothing.

**Nothing is written under `AUTOMATIONAI_DATA_DIR`.** Every directory this
module writes into is one the caller handed it. The report store
(`backend/app/verification/store.py`) is the fourth accumulating producer under
that directory and this harness deliberately does not become a fifth: it holds
reports in memory and scores them.

**The match rule is fixed by the record, not by this module** (`0096`
decision 8), and it is printed on the card's own face so a reader never has to
find it:

- a **true positive** is a `fail` item whose resolved span *overlaps* a planted
  defect's anchor span in the same container file;
- a **false positive** is a `fail` item overlapping no planted anchor --
  *including every* `fail` *item on a clean control*, which is the entire
  reason the four clean controls exist;
- a **false negative** is a planted defect no `fail` item overlaps;
- `unknown` counts as neither. A verifier answering `unknown` to everything
  scores zero recall and undefined precision, which is the honest reading;
- `precision = TP / (TP + FP)`, `recall = TP / (TP + FN)`, both reported with
  **numerator and denominator printed**, never as a bare percentage over
  twelve points.

**`HARNESS_VERSION` is not bumped.** The generation scorecard's scored meaning
is unchanged and a bump would falsely mark the existing baseline incomparable.
This card carries its own version constant below.
"""

from __future__ import annotations

import json
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

from pydantic import BaseModel, ConfigDict

from backend.app.apply import (
    ApplyResult,
    apply_generated_code,
    index_project_containers,
)
from backend.app.context.sources import resolve_readable_source
from backend.app.graph.models import Span
from backend.app.graph.project_walk import (
    ProjectPathRejectedError,
    resolve_projects_root,
)
from backend.app.graph.store import GraphStore
from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.verification.engine import (
    EngineOutcome,
    EngineOutputError,
    EngineUnavailable,
    models_for_claims,
    run_property,
)
from backend.app.verification.smv import SmvModel

if TYPE_CHECKING:  # pragma: no cover - typing only
    # Imported for annotations ONLY. `VerificationItem` lives in
    # `backend/app/routes/verify.py`, and importing that module at harness
    # import time would construct FastAPI routes for every mode including
    # `replay`, which is meant to read a transcript and nothing else. The
    # functions below duck-type the item -- `status`, `evidence`, `producer`,
    # `req_id` -- and `build_report` itself is imported at call time, in the
    # one place that needs it.
    from backend.app.parsers.line_map import LineMap
    from backend.app.routes.verify import VerificationItem
from backend.app.llm.structured import GeneratedCode, parse_generated_code
from backend.app.requirements.models import Requirement
from backend.app.requirements.review import load_approved_at
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.spans import (
    ContainerText,
    LocatedQuote,
    locate_quote,
    normalise_source,
    spans_overlap,
    text_at,
)
from backend.app.verification.verify import (
    VERIFY_TEMPLATE_ID,
    verify_generated_code,
)
from backend.eval.defects import LoadedFixture
from backend.eval.runner import CountingProvider, classify, reply_bytes, scrub
from backend.eval.transcript import TranscriptMissError

#: Bumped when the **verification** card's scored meaning changes. Separate
#: from `scorecard.HARNESS_VERSION` on purpose: the two cards measure different
#: things and must be able to move independently.
VERIFY_HARNESS_VERSION = 1

#: The approved requirement set for one fixture, committed beside its
#: `fixture.json` (`0096` decision 2).
REQUIREMENTS_FILENAME = "requirements.json"

#: Printed on the card's own face. `0092` decision 4 recorded the honest cost
#: of hand-authorship and `0096` decision 8 put it here rather than leaving it
#: in a record nobody opens: a reader who wants the number without the
#: qualification should have to work at it.
VERIFY_BOUND_NOTE = (
    "WHAT THIS NUMBER IS. Precision and recall of the verification agent over "
    "twelve HAND-AUTHORED fixtures -- eight carrying one planted defect each, "
    "four clean controls. A hand-written bug may not resemble the mistakes a "
    "model actually makes, so this figure bounds nothing about real generated "
    "code; it says how the verifier does on twelve cases a person invented "
    "(0092 decision 4). Twelve data points, one prompt version, one model. Do "
    "not quote it as a quality score for the product."
)

#: The rule that decides what a claim counts as, on the card that reports the
#: counts. Fixed by `0096` decision 8 before the number existed, which is the
#: point: a rule written after the figure is a rule fitted to it.
MATCH_RULE_NOTE = (
    "THE MATCH RULE (0096 decision 8). A true positive is a `fail` item whose "
    "resolved span OVERLAPS a planted defect's anchor span in the same "
    "container file. A false positive is a `fail` item overlapping no planted "
    "anchor -- including every `fail` item on a clean control. A false "
    "negative is a planted defect no `fail` item overlaps. `unknown` counts "
    "as neither. Overlap rather than equality, because a correct verifier "
    "will quote a wider or narrower region than the anchor and both are "
    "right; overlap rather than same-container, because a claim anywhere in "
    "an edited file would otherwise let a verifier score by flagging the "
    "container instead of the defect."
)

#: The SECOND rule, printed beside the first on a prover-on card and never
#: instead of it (`0117` decision 6). Written before the number existed, on
#: `MATCH_RULE_NOTE`'s reasoning: a rule written after the figure is a rule
#: fitted to it.
POU_MATCH_RULE_NOTE = (
    "THE SECOND MATCH RULE (0117 decision 6). The problem it answers was "
    "MEASURED, not anticipated: `_merged_item` builds an item's span from the "
    "AGENT's claim even when the ENGINE decided the status, and a "
    "counterexample carries no coordinates of its own -- its properties are "
    "exactly engine, loop_start, property and states (0108 decision 4). So an "
    "engine refutation is located wherever the agent happened to quote, and "
    "the overlap rule above can score a real prover find as a miss. Under this "
    "second rule an ENGINE-produced `fail` counts as a true positive when the "
    "planted anchor lies inside the POU the engine actually modelled, which "
    "the drill knows because models_for_claims returns req_id -> SmvModel and "
    "SmvModel carries its pou; an AGENT-produced `fail` is judged by the "
    "overlap rule exactly as above. NEITHER number is presented as the answer. "
    "A disagreement between them is a finding about the SCORING, and the count "
    "of disagreeing rows is printed below."
)


class VerifyRow(BaseModel):
    """One fixture's verification result and its contribution to the counts."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    fixture_id: str

    #: A clean control carries no planted defect. Every `fail` item on one is
    #: a false positive, which is what the four of them exist to measure.
    clean_control: bool

    #: How many approved requirements this fixture was verified against.
    requirements: int

    #: Verdict counts, from the report the harness produced.
    passed: int = 0
    failed: int = 0
    unknown: int = 0

    #: The **fourth** status, which only a merged item can carry (`0096`
    #: decision 7, `0109` decision 5). `VerdictStatus` is three-valued, so an
    #: engine `unverifiable` has no home on a claim -- which is exactly why the
    #: harness scores the merged `VerificationItem`s and not the bare claims
    #: (`0117` decision 9). Zero on every prover-off run, and on every card
    #: recorded before `P14-J`.
    unverifiable: int = 0

    #: How many of this fixture's items the **engine** decided, rather than the
    #: agent. `producer == "engine"`, counted from the merged report. A
    #: prover-on row with zero here posed properties the engine could not
    #: answer, which is a different fact from posing none at all.
    engine_items: int = 0

    true_positives: int = 0
    false_positives: int = 0
    false_negatives: int = 0

    #: `0117` decision 6's **second** number, reported beside the first and
    #: never instead of it. `_merged_item` builds an item's span from the
    #: AGENT's claim even when the engine decided the status, and a
    #: counterexample carries no coordinates of its own (`0108` decision 4) --
    #: so an engine refutation is located wherever the agent happened to quote,
    #: and the overlap rule can score a real prover find as a miss. This column
    #: credits an engine-produced `fail` when the planted anchor lies inside
    #: the POU the engine actually modelled. Identical to the primary triple on
    #: any prover-off run, because there is no engine-produced item to differ
    #: about.
    pou_true_positives: int = 0
    pou_false_positives: int = 0
    pou_false_negatives: int = 0

    #: Evidence spans re-read from the produced bytes and compared to their
    #: quotation, byte for byte. One per item; exit criterion **E3** is the
    #: sum of this column over the run.
    spans_checked: int = 0

    #: `complete()` calls this fixture's verification made: 1 to
    #: `STRUCTURED_MAX_ATTEMPTS`. Summed, this is the spend `E12` reports.
    attempts_used: int = 0
    reply_bytes: int = 0
    seconds: float = 0.0

    #: One line per item the engine reported `unverifiable`, carrying the
    #: **engine's own stated reason** verbatim. `E6` requires the reason quoted
    #: and `0107` decision 2 requires an `unverifiable` reported as a correct
    #: result rather than a failure -- and a card that says `3` without saying
    #: why is exactly the figure-without-its-qualification this harness refuses
    #: everywhere else. Empty on every prover-off run and on every card
    #: recorded before `P14-J`.
    unverifiable_reasons: tuple[str, ...] = ()

    #: The reply's `warnings`, verbatim. Load-bearing rather than decoration:
    #: this is where the untrusted-content declaration told the model to
    #: report text in the code that was addressed to it.
    warnings: tuple[str, ...] = ()

    #: Set when this fixture could not be scored at all. A scored result, not
    #: a crash: a twelve-fixture run must not lose eleven measurements because
    #: the fourth raised something.
    failure: str = ""
    detail: str = ""

    @property
    def scored(self) -> bool:
        return not self.failure


class VerifyHeader(BaseModel):
    """What was scored. Every field here is part of the number's meaning."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    harness_version: int = VERIFY_HARNESS_VERSION

    #: `record` or `replay`. **Excluded from `canonical_json`**, for
    #: `Scorecard.canonical_json`'s reason: it is `record` in the recording
    #: and `replay` in the replay by construction.
    mode: str

    #: From `verify_st.md`'s front matter. The attribution `0031` decision 6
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
    #: than absolute because a card is compared between machines and an
    #: absolute path is machine-local; recorded at all because `F13` says a
    #: checkout can only resolve the engine from `PATH`, so a card that did not
    #: say where it came from could not be told from one that silently found
    #: nothing and reported every item agent-produced.
    engine: str = ""

    note: str = VERIFY_BOUND_NOTE
    match_rule: str = MATCH_RULE_NOTE

    #: Printed only on a prover-on card, for `MATCH_RULE_NOTE`'s reason: the
    #: rule that decides what a number counts as belongs on the face of the
    #: card that reports it, not in a record nobody opens.
    pou_match_rule: str = ""


class VerifyCard(BaseModel):
    """One verification scoring run over the fixture set."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = 1
    header: VerifyHeader
    rows: tuple[VerifyRow, ...] = ()

    @property
    def true_positives(self) -> int:
        return sum(row.true_positives for row in self.rows)

    @property
    def false_positives(self) -> int:
        return sum(row.false_positives for row in self.rows)

    @property
    def false_negatives(self) -> int:
        return sum(row.false_negatives for row in self.rows)

    @property
    def pou_true_positives(self) -> int:
        return sum(row.pou_true_positives for row in self.rows)

    @property
    def pou_false_positives(self) -> int:
        return sum(row.pou_false_positives for row in self.rows)

    @property
    def pou_false_negatives(self) -> int:
        return sum(row.pou_false_negatives for row in self.rows)

    @property
    def engine_items(self) -> int:
        return sum(row.engine_items for row in self.rows)

    @property
    def unverifiable(self) -> int:
        return sum(row.unverifiable for row in self.rows)

    @property
    def rules_disagree(self) -> int:
        """Rows where the two scoring rules reached different triples.

        `0117` decision 6: *"a disagreement between them is a finding about the
        scoring"*. Counted rather than eyeballed, and printed on the card, so a
        reader is told how much of the headline rests on which rule.
        """
        return sum(
            1
            for row in self.rows
            if (row.true_positives, row.false_positives, row.false_negatives)
            != (
                row.pou_true_positives,
                row.pou_false_positives,
                row.pou_false_negatives,
            )
        )

    @property
    def spans_checked(self) -> int:
        return sum(row.spans_checked for row in self.rows)

    @property
    def calls(self) -> int:
        return sum(row.attempts_used for row in self.rows)

    @property
    def precision(self) -> float | None:
        """`TP / (TP + FP)`, or `None` when nothing was flagged at all.

        `None` rather than `0.0` or `1.0`: a verifier that raised no `fail`
        has an **undefined** precision, and reporting either number for it
        would be a claim the run did not make (`0096` decision 8).
        """
        denominator = self.true_positives + self.false_positives
        return self.true_positives / denominator if denominator else None

    @property
    def recall(self) -> float | None:
        """`TP / (TP + FN)`, or `None` when there were no planted defects."""
        denominator = self.true_positives + self.false_negatives
        return self.true_positives / denominator if denominator else None

    def full_json(self) -> str:
        return (
            json.dumps(self.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
        )

    def canonical_json(self) -> str:
        """The comparable projection: what a replay must reproduce.

        `0091` decision 4's basis, for the same reason: `.gitattributes` pins
        `-text` on `testdata/**` and `eval/defects/**/*.st` and nothing else,
        so this card's JSON is line-ending-translated under
        `core.autocrlf=true` and its bytes on disk differ between the two CI
        runners. `header.mode` and `rows[].seconds` are excluded because they
        cannot be deterministic, not because they are inconvenient.
        """
        data = self.model_dump(mode="json")
        header = dict(data["header"])
        header.pop("mode", None)
        rows = [
            {key: value for key, value in row.items() if key != "seconds"}
            for row in data["rows"]
        ]
        return (
            json.dumps(
                {**data, "header": header, "rows": rows}, sort_keys=True, indent=2
            )
            + "\n"
        )

    def summary_text(self) -> str:
        """The plain-text card, written for someone reading it cold.

        The bound comes first and the number last, deliberately. So does the
        match rule: a figure whose definition sits in a decision record is a
        figure that will be quoted without it.
        """
        head = self.header
        lines = [
            "AutomationAI verification scorecard",
            "=" * 72,
            head.note,
            "-" * 72,
            head.match_rule,
            "=" * 72,
            f"harness version : {head.harness_version}",
            f"mode            : {head.mode}",
            f"prompt          : {head.prompt_id} version {head.prompt_version}",
            f"provider kind   : {head.provider_kind}",
            f"model           : {head.model}",
            f"corpus          : {head.corpus}",
            f"projects root   : {head.projects_root}",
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
                    "-" * 72,
                    head.pou_match_rule,
                ]
            )
        lines.extend(
            [
                "-" * 72,
                f"{'fixture':<32} {'kind':<7} {'req':>3} {'P':>3} {'F':>3} "
                f"{'U':>3} {'X':>3} {'eng':>3} {'TP':>3} {'FP':>3} {'FN':>3} "
                f"{'pTP':>3} {'pFP':>3} {'pFN':>3} {'att':>3} "
                f"{'spans':>5} {'secs':>7}",
            ]
        )
        for row in self.rows:
            kind = "clean" if row.clean_control else "planted"
            lines.append(
                f"{row.fixture_id:<32} {kind:<7} {row.requirements:>3} "
                f"{row.passed:>3} {row.failed:>3} {row.unknown:>3} "
                f"{row.unverifiable:>3} {row.engine_items:>3} "
                f"{row.true_positives:>3} {row.false_positives:>3} "
                f"{row.false_negatives:>3} "
                f"{row.pou_true_positives:>3} {row.pou_false_positives:>3} "
                f"{row.pou_false_negatives:>3} {row.attempts_used:>3} "
                f"{row.spans_checked:>5} {row.seconds:>7.1f}"
            )

        true_positives = self.true_positives
        false_positives = self.false_positives
        false_negatives = self.false_negatives
        lines.extend(
            [
                "-" * 72,
                "PRIMARY NUMBER -- 0096 decision 8's overlap rule, unchanged:",
                f"true positives  : {true_positives}",
                f"false positives : {false_positives}",
                f"false negatives : {false_negatives}",
                f"precision       : {_fraction(true_positives, false_positives)}",
                f"recall          : {_fraction(true_positives, false_negatives)}",
                "-" * 72,
                "SECOND NUMBER -- 0117 decision 6's POU rule. NEITHER is the "
                "answer; a disagreement is a finding about the SCORING:",
                f"true positives  : {self.pou_true_positives}",
                f"false positives : {self.pou_false_positives}",
                f"false negatives : {self.pou_false_negatives}",
                f"precision       : "
                f"{_fraction(self.pou_true_positives, self.pou_false_positives)}",
                f"recall          : "
                f"{_fraction(self.pou_true_positives, self.pou_false_negatives)}",
                f"rows where the two rules disagree : {self.rules_disagree}",
                "-" * 72,
                f"items the ENGINE decided : {self.engine_items}",
                f"items reported unverifiable : {self.unverifiable}",
                "-" * 72,
                f"evidence spans re-read from the produced bytes and matched "
                f"byte for byte : {self.spans_checked}",
                f"model calls this run : {self.calls}",
                f"fixtures scored      : "
                f"{sum(1 for row in self.rows if row.scored)}/{len(self.rows)}",
            ]
        )
        for row in self.rows:
            if row.failure:
                lines.extend(["", f"[{row.fixture_id}] {row.failure}: {row.detail}"])
        for row in self.rows:
            for reason in row.unverifiable_reasons:
                # `0107` decision 2's honesty rule, on the card's own face: a
                # proof run that cannot express a construct SAYS SO, and an
                # `unverifiable` is a correct result rather than a failure of
                # the run.
                lines.append(f"[{row.fixture_id}] unverifiable -- {reason}")
        for row in self.rows:
            for warning in row.warnings:
                lines.append(f"[{row.fixture_id}] warning: {warning}")
        return "\n".join(lines) + "\n"


def _fraction(true_positives: int, other: int) -> str:
    """`TP/(TP+other)` with its numerator and denominator on the page.

    Never a bare percentage: `0096` decision 8 requires both parts, because a
    ratio over twelve data points read as a percentage invites exactly the
    over-reading `VERIFY_BOUND_NOTE` exists to prevent.
    """
    denominator = true_positives + other
    if denominator == 0:
        return "undefined (0/0 -- nothing was flagged, so there is nothing to divide)"
    return f"{true_positives}/{denominator} ({true_positives / denominator:.2f})"


class EngineProver:
    """The harness's `ProveProperties`: pose every property, run the engine.

    `0117` decision 9. `0115` decision 4's **default** is untouched -- both
    call sites below still pass `prove=None` unless `--prove` was typed -- and
    what this adds is the implementation that flag selects.

    **Why the harness implements the protocol instead of calling
    `routes/verify.engine_verdicts`.** That function resolves its container map
    through `engine_sources`, which reads `get_graph_store()`: the
    **process-wide** store, resolved under `AUTOMATIONAI_DATA_DIR`. This
    harness ingests the corpus into a scratch store it owns and hands around
    explicitly, and it may not reach for that variable at all --
    `test_eval_replay.py::test_the_harness_never_touches_the_products_data_directory`
    asserts the absence over every module in this package, and `0038`
    decision 4's deferral is what it protects. `routes/verify.py` is on this
    block's forbidden list, so widening `engine_verdicts` to take a store is
    not available either. So the map is built here, with the store injected,
    and **everything below it is the product's**: `models_for_claims` builds
    the models and walks the span to its POU, `run_property` decides whether an
    engine exists and spawns it under the engineer's own bound, and
    `build_report` -- called by `run_repair_loop` itself -- merges the verdicts.

    **What that leaves unmeasured, stated rather than discovered later.** This
    arm does not exercise `engine_verdicts`' own wrapper: its progress
    reporting, which a CLI has no use for, and its `get_graph_store()` lookup.
    The installed-product arm (`E12`) is what drives that wrapper, on the
    shipped artifact, through the shipped screens.

    **Both absorbing arms are the product's and are reproduced exactly**
    (`0109` decision 6b, `0109` decision 8): `EngineUnavailable` stops the loop
    over properties and keeps what it has, because a missing engine is a
    reported path and never a failed job; `EngineOutputError` skips that one
    property and leaves the item exactly what 2.0.0 produced, because an answer
    that could not be read is an answer that was never received.

    **`application` is ignored and that is not a shortcut.** An injected
    `produce` makes `run_repair_loop` pass `None` -- there is no result object
    on that path -- so the applied result is taken from `remember`, which the
    harness's own `produce` closure calls in the same iteration, immediately
    before the verification that produces the claims.
    """

    def __init__(self, *, store: GraphStore, project: str) -> None:
        self._store = store
        self._project = project
        self._applied: ApplyResult | None = None
        #: Every model the engine was actually built for, keyed by requirement
        #: id, from the LAST round of proving. `0117` decision 6's second
        #: scoring number needs `SmvModel.pou` -- which POU the engine really
        #: modelled -- and this is where the drill reads it.
        self.models: dict[str, SmvModel] = {}

    def remember(self, applied: ApplyResult) -> None:
        """Take the applied result of the iteration about to be verified."""
        self._applied = applied

    def sources(self, applied: ApplyResult) -> dict[str, Path]:
        """`routes/verify.engine_sources`, with this harness's store injected.

        The **produced** workspace container for everything the answer touched
        and the project's own file for everything else -- without the rest of
        the project the call tree has no callees to inline and every global
        resolves to nothing. A stored path the guard refuses is **skipped, not
        raised on**, exactly as the product skips it: the container contributes
        no unit and the run still completes.
        """
        root = resolve_projects_root()
        found: dict[str, Path] = {}
        for holders in index_project_containers(self._store, self._project).values():
            for file in holders:
                if file in found:
                    continue
                try:
                    found[file] = resolve_readable_source(file, root)
                except ProjectPathRejectedError:
                    continue
        for container in applied.containers:
            found[container.file] = container.written_to
        return found

    async def __call__(
        self,
        application: ApplyResult | None,
        /,
        *,
        project: str,
        claims: Sequence[ResolvedClaim],
        requirements: Sequence[Requirement],
    ) -> Mapping[str, EngineOutcome]:
        applied = application if application is not None else self._applied
        if applied is None:
            # Nothing was applied this iteration, so there is nothing to build
            # a model from. `{}` degrades to *no prover*, which is the same
            # safe direction `_prove_properties` takes on the identical case.
            return {}

        posed = {
            requirement.id: requirement.formal_property
            for requirement in requirements
            if requirement.formal_property
        }
        if not posed:
            return {}

        # Deferred for `coordinator._apply_answer`'s reason: `routes/verify.py`
        # imports `routes/generate.py`, which imports the coordinator, and
        # closing that at module scope would break whichever is imported first.
        # It also keeps a run that never proves from constructing a route
        # module at all.
        from backend.app.routes.verify import resolve_verification_settings

        settings = resolve_verification_settings()
        models = models_for_claims(
            claims,
            requirements,
            containers=self.sources(applied),
            scan_time_ms=settings.scan_time_ms,
        )
        self.models = dict(models)

        verdicts: dict[str, EngineOutcome] = {}
        for req_id in sorted(models):
            try:
                verdicts[req_id] = await run_property(
                    models[req_id],
                    posed[req_id],
                    timeout_seconds=settings.verification_timeout_seconds,
                )
            except EngineUnavailable:
                break
            except EngineOutputError:
                continue
        return verdicts


class ProveFixture(Protocol):
    """Pose one fixture's approved properties and report what the engine said.

    `0117` decision 9's detection-arm seam, and deliberately **not**
    `repair.ProveProperties`: that protocol is the product's, its shape is
    fixed by `run_repair_loop`'s call site, and it returns verdicts alone. The
    detection arm needs two more things the repair arm does not -- the models
    the engine actually built, because `0117` decision 6's second number is
    scored against `SmvModel.pou`, and the container map, because placing a
    planted anchor in a POU reads the same line maps the model builder read.

    Returns:
        `(verdicts, models, sources)` -- `req_id -> EngineOutcome` keyed
        exactly as `build_report` expects to receive them, `req_id -> SmvModel`
        for the properties a model could be built for, and stored path -> the
        file that was read for it.
    """

    async def __call__(
        self,
        claims: Sequence[ResolvedClaim],
        requirements: Sequence[Requirement],
    ) -> tuple[
        Mapping[str, EngineOutcome], Mapping[str, SmvModel], Mapping[str, Path]
    ]:
        ...


@dataclass(frozen=True)
class FixtureInputs:
    """Everything one fixture's verification needs, assembled from disk."""

    containers: tuple[ContainerText, ...]
    requirements: tuple[Requirement, ...]
    anchors: tuple[LocatedQuote, ...]


def requirements_path(directory: Path) -> Path:
    """Where one fixture's approved requirement set lives."""
    return directory / REQUIREMENTS_FILENAME


def apply_answer(
    answer: GeneratedCode,
    *,
    project: str,
    store: GraphStore,
    workspace: Path,
) -> ApplyResult:
    """Drive ONE answer through the product's apply gate and keep the result.

    **Split out of `produced_from_answer` at `P14-J`**, additively and with no
    behaviour moved -- the same shape `P13-G` used one block earlier and
    `P14-F` used again when it split `produced_application` from
    `container_texts`, and for the same reason restated one arm further on: the
    harness's prover step needs the `ApplyResult`, not only the text, because
    `models_for_claims` reads the produced *file* for every container the
    answer touched (`0117` decision 9).

    Nothing else may call `apply_generated_code` in this package. One call
    site is what keeps the text the model is shown and the text the resolver
    searches the **same string** -- fact `F10`'s reasoning, applied to the
    product half of this step.
    """
    return apply_generated_code(
        answer,
        store=store,
        project=project,
        projects_root=resolve_projects_root(),
        workspace=workspace,
    )


def container_texts_of(result: ApplyResult) -> tuple[ContainerText, ...]:
    """One application's produced text, per container, normalised exactly once.

    `normalise_source` collapses line terminators and preserves the line count,
    so a claim's coordinates and a line map's container coordinates are the
    same numbers (`P14-F` fact `F8`). Normalising twice, or in two places with
    two spellings, is how they stop being.
    """
    return tuple(
        ContainerText(
            file=container.file,
            text=normalise_source(container.result.content.decode("utf-8")),
        )
        for container in result.containers
    )


def produced_from_answer(
    answer: GeneratedCode,
    *,
    project: str,
    store: GraphStore,
    workspace: Path,
) -> tuple[ContainerText, ...]:
    """The container text ONE answer produces, per container, normalised.

    Drives the **product's** apply path, so the text searched for a quotation
    is the text the product would really have written -- not the `.st` file
    and not the original corpus container. `0092` decision 3 turns on that
    distinction: a substring unique inside a four-line `.st` file can easily
    occur twice inside the full XML container.

    **Split out of `produced_containers` at `P13-G`**, additively and with no
    behaviour moved: the repair loop re-applies a *different* answer on every
    iteration, so it needs this step keyed by the answer rather than by the
    fixture. Writing a second copy into `backend/eval/repair.py` would have put
    the same ten lines in two places, and the text the model is shown and the
    text the resolver searches must be the **same string** -- the reasoning
    fact `F10` applies to the product half of exactly this step.

    Since `P14-J` this is the composition of the two steps above and is
    byte-for-byte what it was: every existing caller keeps its meaning, and the
    prover-on arm reaches the same apply gate through `apply_answer`.
    """
    return container_texts_of(
        apply_answer(answer, project=project, store=store, workspace=workspace)
    )


def produced_containers(
    item: LoadedFixture, store: GraphStore, workspace: Path
) -> tuple[ContainerText, ...]:
    """The container text this fixture's recorded answer produces."""
    return produced_from_answer(
        parse_generated_code(item.reply),
        project=item.fixture.project,
        store=store,
        workspace=workspace,
    )


def load_inputs(
    item: LoadedFixture, store: GraphStore, workspace: Path
) -> FixtureInputs:
    """Assemble one fixture's containers, approved requirements and anchors.

    The ground-truth anchors are resolved through **the same** `locate_quote`
    the verifier's quotations go through (`0096` decision 1). If the resolver
    is wrong, both sides move together and the match rule still means
    something.

    Raises:
        RequirementsError: no approved requirement set beside `fixture.json`.
            A **run-level** refusal, not a scored row: scoring eleven fixtures
            of twelve without saying so is the silent cap this repository
            keeps finding, and a missing approval means the measurement never
            had the input it claims.
        QuoteResolutionError: a planted anchor does not occur exactly once in
            the produced text. `test_eval_defects.py` asserts it does; if that
            ever stops being true the number means nothing and the run stops.
    """
    return load_inputs_with_application(item, store, workspace)[0]


def load_inputs_with_application(
    item: LoadedFixture, store: GraphStore, workspace: Path
) -> tuple[FixtureInputs, ApplyResult]:
    """`load_inputs`, plus the `ApplyResult` it produced along the way.

    **Split at `P14-J`**, additively and with no behaviour moved, on the shape
    `P13-G` and `P14-F` both used: the prover-on detection arm needs the
    applied result to build a model from, and re-applying to get it would drive
    the apply gate twice per fixture and could produce a *different* workspace
    state on the second pass. One application, two consumers.

    Every refusal `load_inputs` documents is raised from here unchanged.
    """
    applied = apply_answer(
        parse_generated_code(item.reply),
        project=item.fixture.project,
        store=store,
        workspace=workspace,
    )
    containers = container_texts_of(applied)
    requirements = load_approved_at(requirements_path(item.directory))
    anchors = tuple(
        locate_quote(containers, defect.anchor) for defect in item.fixture.defects
    )
    return (
        FixtureInputs(
            containers=containers, requirements=requirements, anchors=anchors
        ),
        applied,
    )


def match_claims(
    claims: Sequence[ResolvedClaim], anchors: Sequence[LocatedQuote]
) -> tuple[int, int, int]:
    """The match rule, applied. Returns `(true, false, missed)` positives.

    `0096` decision 8, implemented exactly as written and nowhere else in this
    block, so there is one definition of what a number means.
    """
    flagged = [claim for claim in claims if claim.status == "fail"]

    true_positives = sum(
        1
        for claim in flagged
        if any(
            claim.file == anchor.file and spans_overlap(claim.span, anchor.span)
            for anchor in anchors
        )
    )
    false_positives = len(flagged) - true_positives
    false_negatives = sum(
        1
        for anchor in anchors
        if not any(
            claim.file == anchor.file and spans_overlap(claim.span, anchor.span)
            for claim in flagged
        )
    )
    return true_positives, false_positives, false_negatives


def pou_at(line_map: LineMap, container_line: int) -> str | None:
    """The POU owning `container_line`, or `None`.

    The arithmetic `engine._pou_at` does, over the same two `LineMapBlock`
    fields, and deliberately **not** imported from it: that name is private to
    a module `P14-J` lists as forbidden, and reaching into a private across a
    package boundary is a dependency nothing declares and nothing would catch
    breaking. Five lines of arithmetic over two frozen public fields is the
    cheaper of the two risks, and
    `test_eval_verification.py::test_the_harness_pou_walk_agrees_with_the_products`
    is what keeps the two answering the same.
    """
    for block in line_map.blocks:
        start = block.container_start_line
        if start <= container_line < start + block.extracted_line_count:
            return block.member_path.split(".")[0]
    return None


def anchor_pous(
    anchors: Sequence[LocatedQuote], *, sources: Mapping[str, Path]
) -> tuple[str | None, ...]:
    """Which POU each planted anchor sits in, in anchor order.

    `0117` decision 6's second number needs one thing the first does not: where
    the *defect* is, expressed the way the engine expresses where it *looked*.
    `models_for_claims` reports the POU it modelled; this reports the POU the
    anchor is in, read from the same produced containers through the same
    `unwrap` and the same line maps, so the two sides of the comparison are
    computed the same way.

    `None` for an anchor whose container carries no line map, or whose line no
    block owns. Kept rather than dropped: an anchor that cannot be placed can
    never match under this rule, and silently omitting it would turn a defect
    the rule cannot judge into a defect the rule found.
    """
    placed: list[str | None] = []
    maps: dict[str, LineMap | None] = {}
    for anchor in anchors:
        if anchor.file not in maps:
            source = sources.get(anchor.file)
            if source is None:
                maps[anchor.file] = None
            else:
                try:
                    maps[anchor.file] = unwrap(source).line_map
                except OSError:
                    maps[anchor.file] = None
        line_map = maps[anchor.file]
        placed.append(
            None if line_map is None else pou_at(line_map, anchor.span.start_line)
        )
    return tuple(placed)


def match_items(
    items: Sequence[VerificationItem], anchors: Sequence[LocatedQuote]
) -> tuple[int, int, int]:
    """`match_claims`' rule, applied to the MERGED items. `(true, false, missed)`.

    `0096` decision 8, **unchanged and not narrowed** (`0117` decision 6): this
    is the primary number, so the prover-on card stays comparable with
    `verify-precision-v1` row for row. What changed is only what it is applied
    to -- the merged `VerificationItem`s rather than the bare `ResolvedClaim`s
    -- because `VerdictStatus` is three-valued and an engine `unverifiable` has
    no home on a claim (`0109` decision 5, untouched).

    `_merged_item` builds exactly one evidence entry per item, from the claim
    the agent quoted, which is why `evidence[0]` is indexed rather than
    searched. An `unverifiable` item counts as neither, exactly as `unknown`
    does: nothing was flagged, so there is nothing to be right or wrong about.
    """
    flagged = [item for item in items if item.status == "fail" and item.evidence]
    true_positives = sum(
        1
        for item in flagged
        if any(
            item.evidence[0].file == anchor.file
            and spans_overlap(_span_of(item), anchor.span)
            for anchor in anchors
        )
    )
    false_positives = len(flagged) - true_positives
    false_negatives = sum(
        1
        for anchor in anchors
        if not any(
            item.evidence[0].file == anchor.file
            and spans_overlap(_span_of(item), anchor.span)
            for item in flagged
        )
    )
    return true_positives, false_positives, false_negatives


def match_items_by_pou(
    items: Sequence[VerificationItem],
    anchors: Sequence[LocatedQuote],
    *,
    anchor_pou: Sequence[str | None],
    model_pou: Mapping[str, str],
) -> tuple[int, int, int]:
    """`0117` decision 6's SECOND number. Never presented as the answer.

    The problem it answers was measured rather than anticipated.
    `_merged_item` builds an item's span from `claim.file` and `claim.span`
    **even when the engine decided the status**, and `Counterexample` carries
    no coordinates of its own -- its properties are exactly `engine`,
    `loop_start`, `property` and `states` (`0108` decision 4). So an engine
    refutation is located wherever the agent happened to quote, and the overlap
    rule can score a real prover find as a miss.

    The rule: an **engine-produced** `fail` counts as a hit when the planted
    anchor lies inside the POU the engine actually modelled, which the drill
    knows because `models_for_claims` returns `req_id -> SmvModel` and
    `SmvModel` carries its `pou`. An **agent-produced** `fail` is judged by the
    overlap rule exactly as before, so on a run with no engine-produced item
    this returns the primary triple unchanged -- which is what makes a
    disagreement between the two numbers a fact about the engine's rows and
    never about the scoring drifting everywhere at once.
    """
    flagged = [item for item in items if item.status == "fail" and item.evidence]
    placed = list(zip(anchors, anchor_pou, strict=True))

    def hits(item: VerificationItem, anchor: LocatedQuote, pou: str | None) -> bool:
        if item.producer == "engine":
            modelled = model_pou.get(item.req_id)
            return modelled is not None and pou == modelled
        return item.evidence[0].file == anchor.file and spans_overlap(
            _span_of(item), anchor.span
        )

    true_positives = sum(
        1 for item in flagged if any(hits(item, a, p) for a, p in placed)
    )
    false_positives = len(flagged) - true_positives
    false_negatives = sum(
        1
        for anchor, pou in placed
        if not any(hits(item, anchor, pou) for item in flagged)
    )
    return true_positives, false_positives, false_negatives


def _span_of(item: VerificationItem) -> Span:
    """One item's evidence span, as `spans_overlap` wants it."""
    stored = item.evidence[0].span
    return Span(
        start_line=stored.start_line,
        start_col=stored.start_col,
        end_line=stored.end_line,
        end_col=stored.end_col,
    )


def check_spans(
    claims: Sequence[ResolvedClaim], containers: Sequence[ContainerText]
) -> int:
    """Re-read every claim's span from the produced text. Returns the count.

    Exit criterion **E3**, asserted over the whole run rather than on one
    example. `locate_quote` already refuses a span that does not read back as
    its quotation; this is the second, independent pass that produces the
    number printed on the card -- a claim that a check ran is worth less than
    the count it ran over.

    Raises:
        AssertionError: a span did not read back byte for byte. Deliberately
            fatal: a report carrying evidence that points somewhere else is
            worse than no report.
    """
    by_file = {container.file: container.text for container in containers}
    for claim in claims:
        assert claim.file in by_file, claim.file
        reread = text_at(by_file[claim.file], claim.span)
        assert reread == claim.snippet, (
            f"{claim.req_id}: the span {claim.span} in {claim.file} reads back "
            f"as {reread!r}, not as the stored snippet {claim.snippet!r}"
        )
    return len(claims)


async def score_fixture(
    item: LoadedFixture,
    *,
    inputs: FixtureInputs,
    provider: CountingProvider,
    scratch: Path,
    prove: ProveFixture | None = None,
) -> VerifyRow:
    """One fixture, from the verification call to its contribution to the counts.

    **Scores the MERGED `VerificationItem`s, not the bare claims** (`0117`
    decision 9). `VerdictStatus` is three-valued and `0109` decision 5 is not
    reopened, so an engine `unverifiable` has no home on a `ResolvedClaim`;
    `build_report` already produces items that carry all four statuses and keep
    the agent's span, so the harness scores what the product would have stored.
    On a prover-off run `engine_verdicts` is `{}` and every item is the claim
    it came from with `producer="agent"` -- which is why this change leaves
    `verify-precision-v1`'s numbers exactly where they were, proved row by row
    at `E2` rather than asserted here.

    `prove` is `None` unless `--prove` was typed, and absent it nothing in this
    function reaches the engine.
    """
    started = time.monotonic()
    try:
        outcome = await verify_generated_code(
            provider,
            request=item.fixture.prompt,
            requirements=inputs.requirements,
            containers=inputs.containers,
        )
    except TranscriptMissError:
        # NOT a scored result, for `run_task`'s reason: a miss means the
        # replayed run assembled a different prompt from the recorded one,
        # which is a fact about the harness and never about the model.
        raise
    except Exception as exc:  # noqa: BLE001 - a failure here is data, not a crash
        failure, detail = classify(exc)
        return VerifyRow(
            fixture_id=item.id,
            clean_control=item.fixture.is_clean_control,
            requirements=len(inputs.requirements),
            attempts_used=provider.calls,
            reply_bytes=reply_bytes(provider),
            seconds=round(time.monotonic() - started, 3),
            failure=failure.value,
            detail=scrub(str(detail), (scratch,)),
        )

    verdicts: Mapping[str, EngineOutcome] = {}
    model_pou: dict[str, str] = {}
    anchor_pou: tuple[str | None, ...] = tuple(None for _ in inputs.anchors)
    if prove is not None:
        verdicts, models, sources = await prove(outcome.claims, inputs.requirements)
        model_pou = {req_id: model.pou for req_id, model in models.items()}
        anchor_pou = anchor_pous(inputs.anchors, sources=sources)

    # `build_report` is the ONE merge rule and it is called, never rebuilt
    # (`0115` decision 4's sentence, one arm over). Imported at call time for
    # the reason the coordinator imports it that way: `routes/verify.py`
    # constructs FastAPI routes, and a `replay` run has no business doing that.
    from backend.app.routes.verify import build_report

    report = build_report(item.id, outcome.claims, verdicts)
    items = report.items

    elapsed = time.monotonic() - started
    true_positives, false_positives, false_negatives = match_items(
        items, inputs.anchors
    )
    pou_true, pou_false, pou_missed = match_items_by_pou(
        items,
        inputs.anchors,
        anchor_pou=anchor_pou,
        model_pou=model_pou,
    )
    return VerifyRow(
        fixture_id=item.id,
        clean_control=item.fixture.is_clean_control,
        requirements=len(inputs.requirements),
        # From the MERGED summary, which `build_report` counts from `items`
        # and never from the claims (`0109` decision 6a). An item the engine
        # moved to `unverifiable` or flipped to `fail` is counted under the
        # status that won, not the one it superseded.
        passed=report.summary.passed,
        failed=report.summary.failed,
        unknown=report.summary.unknown,
        unverifiable=report.summary.unverifiable,
        engine_items=sum(1 for entry in items if entry.producer == "engine"),
        # Read from the ENGINE's outcome, not from the merged note: the note
        # is a sentence `_merged_notes` composed for a human and the reason is
        # the engine's own words inside it, so quoting the outcome is quoting
        # the source rather than a rendering of it.
        unverifiable_reasons=tuple(
            f"{req_id}: {verdicts[req_id].reason}"
            for req_id in sorted(verdicts)
            if verdicts[req_id].verdict == "unverifiable"
        ),
        true_positives=true_positives,
        false_positives=false_positives,
        false_negatives=false_negatives,
        pou_true_positives=pou_true,
        pou_false_positives=pou_false,
        pou_false_negatives=pou_missed,
        # Over the AGENT's claims, deliberately: the span check asks whether a
        # quotation reads back from the produced bytes, and every item's
        # evidence is the claim's -- so this is the same set either way, and
        # counting it here keeps `spans_checked` meaning exactly what
        # `verify-precision-v1` recorded it meaning.
        spans_checked=check_spans(outcome.claims, inputs.containers),
        attempts_used=provider.calls,
        reply_bytes=reply_bytes(provider),
        seconds=round(elapsed, 3),
        warnings=outcome.warnings,
    )


def build_card(
    rows: Sequence[VerifyRow],
    *,
    mode: str,
    prompt_id: str,
    prompt_version: int,
    provider_kind: str,
    model: str,
    corpus: Path,
    projects_root: Path,
    resolved_from: dict[str, str],
    prover: bool = False,
    engine: str = "",
) -> VerifyCard:
    """The card, assembled once so every rendering agrees about its contents.

    `prover` and `engine` default to the prover-off values, so the cards
    committed before `P14-J` are unchanged by these parameters existing --
    `build_card`'s existing four callers pass neither and get exactly the card
    they got before.
    """
    return VerifyCard(
        header=VerifyHeader(
            mode=mode,
            prompt_id=prompt_id,
            prompt_version=prompt_version,
            provider_kind=provider_kind,
            model=model,
            corpus=corpus.as_posix(),
            projects_root=projects_root.as_posix(),
            resolved_from=resolved_from,
            prover=prover,
            engine=engine,
            pou_match_rule=POU_MATCH_RULE_NOTE if prover else "",
        ),
        rows=tuple(rows),
    )


__all__ = [
    "MATCH_RULE_NOTE",
    "POU_MATCH_RULE_NOTE",
    "REQUIREMENTS_FILENAME",
    "VERIFY_BOUND_NOTE",
    "VERIFY_HARNESS_VERSION",
    "VERIFY_TEMPLATE_ID",
    "EngineProver",
    "FixtureInputs",
    "ProveFixture",
    "VerifyCard",
    "VerifyHeader",
    "VerifyRow",
    "anchor_pous",
    "apply_answer",
    "build_card",
    "check_spans",
    "container_texts_of",
    "load_inputs",
    "load_inputs_with_application",
    "match_claims",
    "match_items",
    "match_items_by_pou",
    "pou_at",
    "produced_containers",
    "produced_from_answer",
    "requirements_path",
    "score_fixture",
]
