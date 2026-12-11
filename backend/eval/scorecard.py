"""The scorecard: what was scored, what it scored, and what it will not claim.

`0091` decision 10. The header stamps the prompt `id` and `version` -- that
stamp is the whole of `0031` decision 6's unmet gate, which required the
version so a score could be attributed to a prompt version and then left the
scoring side to a harness that did not exist until now.

Two of `BLUEPRINT_V2_5.md` section 11's four metrics are **absent, not null**:
verifier precision/recall needs the verifier (`P13-F`) and seeded defects
(`P13-D`), and retrieval hit rate needs a retrieval ground truth nothing has
defined. `0077` decision 2 recorded declared-but-producerless surface as a real
failure mode, and an always-null metric field is the same shape wearing
different clothes.
"""

import json

from pydantic import BaseModel, ConfigDict

from backend.eval.task import FailureStage, Stage

#: Bumped when the scored *meaning* changes -- a new pass condition, a new
#: stage, a changed token estimate. A number is comparable to another number
#: only at the same harness version, which is why it is stamped rather than
#: assumed.
HARNESS_VERSION = 1

#: Written into every scorecard, because the single most likely misreading of
#: this block's output is that a high pass rate means the generated Structured
#: Text was *right*. It does not (`0091` decision 9).
MECHANICAL_ONLY_NOTE = (
    "MECHANICAL CORRECTNESS ONLY. A task passes when the answer validates as "
    "GeneratedCode, every edit resolves against the indexed container, and the "
    "round-trip proof succeeds. Nothing here knows whether the generated "
    "Structured Text does what was asked -- that is what P13-F's verifier "
    "exists to add. Do not read this pass rate as a quality score."
)

#: What a redacted rendering puts where a leak could have been.
REDACTED = "<redacted>"

#: Appended to the header note by `Scorecard.redacted()`, so a redacted card
#: says so in its own words wherever it is pasted. A report that has been
#: stripped of its paths and does not admit it invites a reader to conclude
#: the run had none.
REDACTION_NOTE = (
    "REDACTED RENDERING. Every field that could carry a real container name or "
    "filesystem path has been replaced by " + REDACTED + " -- the per-row "
    "failure detail, the corpus and the projects root. Everything remaining is "
    "counts, stages and timings. This is the form a run against a proprietary "
    "corpus may be pasted in; the unredacted card stays on the machine that "
    "produced it (0092 decision 9)."
)


class ScoreRow(BaseModel):
    """One task's result."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str
    passed: bool
    #: The furthest stage reached, or `None` if the model never answered.
    reached: Stage | None = None
    #: Where it stopped, or `None` if it did not.
    failure: FailureStage | None = None
    #: The failure's own words, with machine-local paths scrubbed by the
    #: runner so the row stays comparable between a live run and its replay.
    detail: str = ""
    #: `complete()` calls this task made: 1 to `STRUCTURED_MAX_ATTEMPTS`.
    attempts_used: int = 0
    #: The product's own estimate over `system + prompt`
    #: (`LLMProvider.count_tokens`, `ceil(len/3.5*1.15)`), not the provider's
    #: billing number. Section 11's "tokens per task", to the precision this
    #: repository actually has.
    prompt_tokens: int = 0
    #: Total UTF-8 bytes of every reply. A proxy for output size that needs no
    #: tokenizer.
    reply_bytes: int = 0
    #: Wall clock. **Excluded from `canonical_json`** -- see there.
    seconds: float = 0.0


class ScorecardHeader(BaseModel):
    """What was scored. Every field here is part of the number's meaning."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    harness_version: int = HARNESS_VERSION
    #: `live` or `replay`. **Excluded from `canonical_json`** -- see there.
    mode: str
    #: From `generate_st.md`'s front matter. The attribution `0031` decision 6
    #: required and could not enforce.
    prompt_id: str
    prompt_version: int
    #: The provider *kind* and the model it named. Never a credential name and
    #: never a key (`0090` decision 5), whatever the default becomes later.
    provider_kind: str
    model: str
    #: The corpus that was sent, and the projects root that made it readable.
    corpus: str
    projects_root: str
    #: How the provider kind and model were resolved, per value -- the
    #: `environment` / `saved file` / `constant` layers of `0090` decision 3.
    #: An unset environment is no longer proof that the constant won.
    resolved_from: dict[str, str] = {}
    #: The rule pages the prompt carried, `id@version` in `RULE_LANGUAGES`
    #: order, written by the runner from the shipped defaults (`0184` decision
    #: 1, `P17-E2`). The prompt can change under the same template version
    #: when a page lands, and this field is what says so; `canonical_json`
    #: compares it, so a replay must carry the pages the recording did. Empty
    #: on a card recorded before the field existed.
    rule_pages: tuple[str, ...] = ()
    note: str = MECHANICAL_ONLY_NOTE


class Scorecard(BaseModel):
    """One run of the task set."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = 1
    header: ScorecardHeader
    rows: tuple[ScoreRow, ...] = ()

    @property
    def passed(self) -> int:
        return sum(1 for row in self.rows if row.passed)

    @property
    def pass_rate(self) -> float:
        """Passes over tasks, or 0.0 for an empty card."""
        return self.passed / len(self.rows) if self.rows else 0.0

    def full_json(self) -> str:
        """Everything, including timing. This is what is written to disk."""
        return (
            json.dumps(self.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
        )

    def canonical_json(self) -> str:
        """The comparable projection: everything that a replay must reproduce.

        `0091` decision 4 fixes the comparison basis as the harness's own
        canonical serialization rather than the bytes of the file on disk,
        because `.gitattributes` pins `-text` on `testdata/**` and the vendored
        assets and **nothing else**, so `/eval`'s JSON is line-ending-translated
        under `core.autocrlf=true` and would differ between the `windows-latest`
        and `ubuntu-latest` CI runners in exactly those bytes.

        **Two fields are excluded, and both are excluded because they cannot be
        deterministic, not because they are inconvenient:**

        - `header.mode` -- it is `live` in the recording and `replay` in the
          replay by construction. Comparing it would assert that a replay is a
          live run.
        - `rows[].seconds` -- wall clock. A replay returns a stored string in
          microseconds where the live call took minutes.

        Everything else is compared, `rows[].detail` included: the runner
        scrubs machine-local paths out of failure text precisely so it can be.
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

    def redacted(self) -> "Scorecard":
        """A copy with every field that could name a customer's code removed.

        `0092` decision 9. Built as one transformation returning a card rather
        than as a flag on each renderer, so `full_json()` and `summary_text()`
        cannot disagree about what was suppressed -- there is one redaction and
        not two.

        **Three fields, and the third and second are why this is not just
        `detail`.** `P13-D`'s brief reasoned that `detail` is "the only row
        field that can carry a real container name or path" and that
        "everything else is counts". The first half is right and the second is
        not: `corpus` and `projects_root` are paths, and on a run against a
        proprietary corpus they are the customer's paths -- the exact thing
        this method exists to keep out of a pasteable report. The correction is
        recorded in `0092` decision 9 rather than made silently.

        Timings, counts, stages and the prompt/provider/model stamp all
        survive, because a report with none of those says nothing.
        """
        return Scorecard(
            schema_version=self.schema_version,
            header=self.header.model_copy(
                update={
                    "corpus": REDACTED,
                    "projects_root": REDACTED,
                    "note": f"{self.header.note}\n\n{REDACTION_NOTE}",
                }
            ),
            rows=tuple(row.model_copy(update={"detail": REDACTED if row.detail else ""}) for row in self.rows),
        )

    def summary_text(self) -> str:
        """The plain-text summary that sits beside the JSON.

        Written for a person reading it cold six months from now, which is why
        the note comes first and the number second.

        The note is read off the **header**, not off `MECHANICAL_ONLY_NOTE`, so
        that a redacted card says it is redacted here too. For every card that
        is not redacted the two are the same string, and the rendering is
        unchanged.
        """
        head = self.header
        lines = [
            "AutomationAI evaluation scorecard",
            "=" * 72,
            head.note,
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
        lines.extend(
            [
                "-" * 72,
                f"{'task':<28} {'pass':<5} {'stage':<12} {'att':>3} "
                f"{'tokens':>7} {'bytes':>7} {'secs':>7}",
            ]
        )
        for row in self.rows:
            stage = row.failure.value if row.failure else (row.reached or "-")
            lines.append(
                f"{row.task_id:<28} {'yes' if row.passed else 'NO':<5} "
                f"{str(stage):<12} {row.attempts_used:>3} "
                f"{row.prompt_tokens:>7} {row.reply_bytes:>7} {row.seconds:>7.1f}"
            )
        total_tokens = sum(row.prompt_tokens for row in self.rows)
        lines.extend(
            [
                "-" * 72,
                f"pass rate       : {self.passed}/{len(self.rows)} "
                f"({self.pass_rate * 100:.0f}%)",
                f"tokens per task : {total_tokens // len(self.rows) if self.rows else 0}"
                f" (mean estimate over {len(self.rows)} task(s))",
                "",
                "Metrics NOT measured here, deliberately, and absent rather than",
                "reported as zero: verifier precision/recall (needs P13-F's",
                "verifier and P13-D's seeded defects) and retrieval hit rate",
                "(needs a retrieval ground truth nothing has defined yet).",
            ]
        )
        for row in self.rows:
            if row.detail:
                lines.extend(["", f"[{row.task_id}] {row.failure}: {row.detail}"])
        return "\n".join(lines) + "\n"
