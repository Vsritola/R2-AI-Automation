"""What one repair loop did, iteration by iteration, as it is persisted.

`0097` decision 5 requires the trace to be written to disk; these are the
shapes it is written in.

**These models ARE served, and the line above this one used to say they were
not.** `0097` decision 1 left the trace with no fetch address at 2.0.0 and said
`P13-H` would add one; `P13-H2` did (`0102` decision 2), so
`GET /generate/{job_id}/repair` returns a `RepairTrace`,
`contracts/schemas/RepairTrace.schema.json` mirrors it field for field, and
`test_envelope_freeze.py` holds the two together. Which means the ordinary rule
of this repository applies here after all: a pydantic class docstring **is**
wire-visible, so the docstrings below are promises to a caller and the reasoning
that is not one goes in a `#` comment.

**Three fields exist because of what is deliberately NOT here.** `warnings`,
`unknown_req_ids` and -- since `P14-I` -- `unverifiable_req_ids` on
`RepairIteration` are the channels `0097` decision 2 and `0115` decision 4
persist and refuse to feed back: `warnings` is where `verify_st.md` tells the
model to report text in the code addressed to it, and handing that to the agent
that *writes code* would give the writer exactly what the checker was told to
quarantine. They are recorded here so an engineer can see them, and they reach
`build_repair_prompt` nowhere -- which is a property `backend/tests/test_repair.py`
asserts directly rather than leaving to inspection.

**And one field exists because of what has nowhere else to be.** The loop's
internal checks store no verification report, so `RepairFailure.counterexample`
is the only record on the machine of a refuting run that drove a repair
(`0115` decision 5).
"""

import enum

from pydantic import BaseModel, ConfigDict, Field

from backend.app.verification.models import Counterexample

#: Bumped when the trace's meaning changes, on `GeneratedCode`'s reasoning: a
#: file on disk outlives the release that wrote it, and a reader needs to know
#: which shape it is holding.
#:
#: **Deliberately NOT bumped at `P14-I`**, and the reason is stated here rather
#: than left to be re-argued. That block adds three fields -- a counterexample
#: on `RepairFailure`, a count and an id list on `RepairIteration` -- and every
#: one is **optional with a default**, so a trace written by 2.0.0 validates
#: unchanged against the 3.0.0 schema and a 2.0.0 reader still finds every
#: field it knows. Nothing about an existing field's *meaning* moved. `0115`
#: authorises one additive schema change and asks for no version move; a bump
#: would be a second contract movement that no record asks for.
REPAIR_TRACE_SCHEMA_VERSION = 1


class TerminationReason(enum.StrEnum):
    """Why the loop stopped.

    `BLUEPRINT_V2_5.md` section 9.1 names the first three. The fourth is
    `0097` decision 6's, and it exists because decision 1 put the loop
    **inside a job that has already succeeded**: every in-loop failure has to
    end the loop without failing the generation, so it needs somewhere to be
    recorded that is not the job row.
    """

    #: `summary.failed == 0`. Not literally "all pass": a report with unknowns
    #: and no failures terminates here, because `0097` decision 2 makes the
    #: loop chase failures only. The unknown count is on every iteration so
    #: the difference is visible rather than implied.
    ALL_PASS = "all_pass"

    #: The iteration cap was reached with failures outstanding.
    CAP = "cap"

    #: The wall-clock deadline had passed when the next agent call was about
    #: to start. Checked **before** the call, never after: `0097` decision 6b's
    #: arithmetic only holds if the deadline leaves room for the worst case of
    #: the call it permits.
    TIMEOUT = "timeout"

    #: The loop could not continue: no approved requirement set, no project,
    #: the provider gone, the apply gate refusing, or a reply that would not
    #: validate inside its retry budget. Carries a `reason`. **The job still
    #: succeeds** -- that is the whole point of this value existing.
    ABORTED = "aborted"


class RepairFailure(BaseModel):
    """One failed requirement exactly as it was handed to the repair agent.

    Recorded so the trace answers *what was the agent actually told*, which is
    the question a later reader of a bad repair asks first. Every field here
    reaches `build_repair_prompt`; no field that does not reach it is stored on
    this model, so the two cannot drift apart unnoticed.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    req_id: str
    requirement: str
    file: str
    start_line: int
    end_line: int

    #: The verifier's reasoning, verbatim.
    notes: str

    #: The produced text at the computed span, re-read from the produced
    #: bytes by `backend.app.verification`. Never a line number the model
    #: supplied -- there is no field it could have supplied one in.
    snippet: str

    #: The refuting run, when this failure is one the **engine** found
    #: (`0115` decision 5). Optional and **omitted rather than sent as null**
    #: when absent, mirroring `VerificationItem.counterexample` exactly
    #: (`0108` decision 6): present only where the prover refuted the
    #: property.
    #:
    #: It is here because the loop's internal checks store no verification
    #: report -- `run_repair_loop` calls `verify_generated_code` and never
    #: `write_report` -- so without this field the proof that drove a repair
    #: would exist **nowhere on the machine**. The choice `0115` decision 5
    #: records was between recording it and having no record of it at all,
    #: and `0107` decision 3's answer about where a counterexample *lives* is
    #: untouched: that is the verification report, and this is a second
    #: record of a different event.
    #:
    #: `assignments` inside it is an **ordered array** and is read and drawn
    #: as one -- never keyed by symbol, never de-duplicated (`0110`
    #: decision 5, binding on this model by name).
    counterexample: Counterexample | None = None


class RepairEdit(BaseModel):
    """One edit of an answer, addressed but without its code.

    `CodeEdit.code` is deliberately absent: the whole answer is already stored
    at `generated/{job_id}`, and copying every replacement block of every
    iteration into the trace would multiply the accumulating producer
    `0097` decision 5 already had to justify.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    member_path: str
    block_kind: str
    rationale: str


class RepairIteration(BaseModel):
    """One pass of the loop: an answer, the code it produced, and the verdict."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: 0 is the answer generation produced. 1 and up are repairs.
    index: int = Field(ge=0)

    answer_summary: str
    edits: tuple[RepairEdit, ...] = ()

    #: Counted from the **merged** report's items, never asked of the model --
    #: `0096` decision 1, reused rather than re-implemented. Counted from the
    #: agent's claims alone until `P14-I`: with the prover posed inside the
    #: loop the two sets no longer carry the same statuses, and an item the
    #: engine flipped would otherwise be counted under its superseded one
    #: (`0115` decision 4, applying `0109` decision 6a's finding one consumer
    #: further on).
    total: int = 0
    passed: int = 0
    failed: int = 0
    unknown: int = 0

    #: The fourth verdict, which only the **engine** produces: a statement the
    #: engine makes about the *language*, not a finding about the code
    #: (`0096` decision 7). Zero on every trace written before `P14-I` and on
    #: every run with no formal property posed.
    #:
    #: It is counted separately rather than folded into `unknown` because
    #: `0096` decision 7 refuses that merge by name -- *"merging the two would
    #: make `summary.unverifiable` a number nobody could interpret"* -- and it
    #: is counted at all because without it `total` would stop equalling
    #: `passed + failed + unknown` and the difference would be a silent loss.
    unverifiable: int = 0

    #: The failed requirements this iteration's verification found, in the
    #: form the repair agent is aimed with. On every iteration but the last
    #: these were fed to the agent verbatim; on the last they were found and
    #: **not** fed, and the trace's `termination` says why -- `all_pass` (there
    #: are none), `cap`, `timeout` or `aborted`. Recorded either way, because
    #: what a loop stopped with outstanding is exactly what a reader of a
    #: capped run wants to see.
    failures: tuple[RepairFailure, ...] = ()

    #: Persisted, never fed back (`0097` decision 2). See the module docstring.
    unknown_req_ids: tuple[str, ...] = ()

    #: Persisted, never fed back, on exactly `unknown_req_ids`' footing.
    #: `0115` decision 4: *"`unverifiable` is not a failure and is not fed
    #: back. It joins `unknown` on `0097` decision 2's side of the line:
    #: recorded for a person, never handed to the agent that writes code."*
    #: Joining `unknown` means being recorded the way `unknown` is recorded,
    #: which is a count and a list of ids -- there is nothing in *the engine
    #: could not answer this* for a fixer to act on, and handing it to one
    #: would invite a repair aimed at a statement about the language.
    unverifiable_req_ids: tuple[str, ...] = ()

    #: Persisted, never fed back (`0097` decision 2). The prompt-injection
    #: reporting channel: `verify_st.md` tells the model to record text found
    #: in the code that was addressed to it here.
    warnings: tuple[str, ...] = ()

    #: Wall-clock for this iteration's apply and verification.
    seconds: float = 0.0

    #: `0097` decision 6's recorded finding. A fifth termination reason for
    #: *the repair returned the answer that just failed* was considered and
    #: **not** added -- it is a terminal state `P13-H` would have to display
    #: and `0081` decision 5's acceptance would have to account for. It is
    #: recorded here instead and left for an owner. `False` on iteration 0,
    #: which had no previous answer to be identical to.
    identical_to_previous: bool = False


class RepairTrace(BaseModel):
    """The whole loop, as `repair/{job_id}.json` holds it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = REPAIR_TRACE_SCHEMA_VERSION

    #: The **generation** job's id. `0097` decision 1 puts the loop inside
    #: that job, so there is no repair job and no other id this could be.
    job_id: str

    termination: TerminationReason

    #: Non-empty only for `aborted` and `timeout`; the sentence a reader needs
    #: to know why a loop that was switched on did less than they expected.
    reason: str = ""

    #: What the loop was configured with, stored beside what it did. Reading
    #: a trace without them leaves `cap` and `timeout` unreadable.
    max_iterations: int = 0
    deadline_seconds: float = 0.0

    #: `LLMProvider.complete` calls this loop made, verification and repair
    #: together, retries included. The generation call that produced iteration
    #: 0's answer is **not** counted here: it is not the loop's.
    agent_calls: int = 0

    #: Wall-clock from the start of the **job** to the loop's termination, so
    #: it is directly comparable with `deadline_seconds` above. Not from the
    #: start of the loop: the deadline is measured from the job because the
    #: page's patience is (`0097` decision 6b), and two clocks with different
    #: origins on one record is how a `timeout` becomes unreadable.
    seconds: float = 0.0

    #: Empty when the loop aborted or timed out before its first verification.
    iterations: tuple[RepairIteration, ...] = ()

    @property
    def best_index(self) -> int | None:
        """Which iteration's answer was stored, or `None` if none completed.

        The **last** iteration whose verification completed, which is the rule
        `P13-G`'s brief fixes: *"`best_answer` is the last answer whose
        verification the loop completed -- `answer_0` if the loop aborted or
        timed out before producing anything better."* Deliberately not "the
        iteration with the fewest failures": a rule that picked a winner would
        need a definition of better that no record supplies, and inventing one
        here would put it in a frozen artefact three later blocks read.
        """
        return self.iterations[-1].index if self.iterations else None


__all__ = [
    "REPAIR_TRACE_SCHEMA_VERSION",
    "RepairEdit",
    "RepairFailure",
    "RepairIteration",
    "RepairTrace",
    "TerminationReason",
]
