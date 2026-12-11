"""Run the formal-verification engine, and read what it answered.

Block `P14-F`, under decision `0109`. `engine_binary.py` resolves the engine's
address and promises, in its own docstring, that it *"never runs"*. **This
module is where that stops being true of the package**, and `0109` decision 1
is what that costs: this is the backend's **second** child-process site and the
first whose input is derived from ingested project content, so every constraint
in `0029` decision 3's list is re-satisfied here, at this site, and asserted
one test per constraint in `backend/tests/test_engine_run.py`.

**`_run_cli` was not generalised into a shared spawn helper.** `0109` decision 1
refuses that by name: generalising would put a safety-critical surface's
guarantees behind a parameter list, where a later caller satisfies the signature
and not the reasoning. The shared thing is the record, which is the form that
cannot be partially satisfied by accident.

**The model text is a FILE, never an argument.** That is the same rule as the
CLI provider's prompt-on-stdin, applied to the medium this engine accepts: NuSMV
takes a model *path*. The path is generated here, under the data root, from
nothing that reaches the product from outside (`D-4`), and the file is removed
by the call that wrote it.

**The verdict is parsed; the exit code is not trusted.** Measured in
`docs/spikes/p13k-smv/nusmv-transcript.txt`: NuSMV exits **0** on a run in which
two of four specifications are **false**. A runner reading the exit code would
report every refuted property as a pass -- `0109` decision 6c calls this the
single most inviting mistake in the block.

**Both streams are read, and that too is measured rather than assumed.** Verdict
lines and traces land on **stdout**; a property naming a symbol the model does
not declare is reported on **stderr** as
`TYPE ERROR ... undefined identifier '<name>'`, with nothing on stdout. A parser
reading stdout alone would see a bare count mismatch exactly where the engine had
said precisely what was wrong, so `parse_output` takes the two concatenated.

The public surface is `0109`-era `P14-F`'s `D-1` table plus **one** name,
`models_for_claims`, added visibly rather than by drift -- see its own docstring
for what it is and why it is here and not in the route.
"""

from __future__ import annotations

import asyncio
import os
import re
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

from backend.app.jobs import resolve_data_dir
from backend.app.parsers.line_map import LineMap
from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.requirements.models import Requirement
from backend.app.verification.engine_binary import resolve_engine_binary
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.smv import (
    DEFAULT_ENGINE_TIMEOUT_SECONDS,
    DEFAULT_SCAN_TIME_MS,
    Abstraction,
    SmvModel,
    smv_name_for,
    st_symbol_for,
    timer_mode_for,
    translate_pou,
)
from backend.app.verification.subset import build_environment

__all__ = [
    "EngineOutcome",
    "EngineUnavailable",
    "EngineOutputError",
    "run_property",
    "parse_output",
    "models_for_claims",
]


#: Beside `verification/`, `generated/`, `apply/` and `backups/` under the data
#: directory -- and, unlike all five of those, **not** an accumulating producer.
#: Every file written under here is removed in the `finally` of the call that
#: wrote it (`D-4`), including on timeout and on a parse failure, so the
#: directory is empty between runs and `0038` decision 4's deferred retention
#: policy is not extended by this block. A later block that wants to keep models
#: on disk for debugging has proposed a fifth accumulating producer and halts.
ENGINE_DIRNAME: Final = "engine"

#: The engine's own working directory: product-owned, empty, and never the
#: backend's own. `DEF-36` is why the CLI provider does this, and the reason
#: transfers unchanged -- a backend launched from a development checkout would
#: otherwise hand the child this repository.
_CWD_DIRNAME: Final = "cwd"

#: Where a model file lives for the length of one run.
_MODELS_DIRNAME: Final = "models"

#: The environment the child gets, built up rather than inherited. `0029`
#: decision 3: the child never receives `AUTOMATIONAI_IPC_TOKEN` and is never
#: handed the DPAPI-protected credential -- and it receives no `AUTOMATIONAI_*`
#: name at all, which is a stronger statement and the one the test asserts.
#:
#: **Measured, not guessed.** NuSMV 2.7.1 runs this repository's translated
#: models to completion under a *completely empty* environment; `SystemRoot` is
#: kept because Windows API initialisation is documented to want it and its
#: absence fails in ways that do not name themselves. Nothing else is kept: the
#: engine is invoked by absolute path, so it needs no `PATH`, and it writes no
#: temporary file, so it needs no `TEMP`.
#:
#: One spelling, not two: `os.environ` on Windows folds keys, so `SystemRoot`
#: matches however the variable is actually cased, and on a platform where it
#: does not exist the comprehension below simply omits it.
_KEEP_ENVIRONMENT: Final = ("SystemRoot",)

#: `-- specification <text>  is false` / `is true`. Two spaces before `is` in
#: the engine's own output; `\s+` rather than a literal pair, because the
#: spacing is a pretty-printer's and not a promise.
_SPEC_RE: Final = re.compile(
    r"^-- specification\s+(?P<text>.*?)\s+is\s+(?P<verdict>true|false)\s*$"
)

#: `  -> State: 1.2 <-`. The `1.2` is the engine's trace-and-state numbering and
#: is deliberately not read: `states` is an ordered array and its index is the
#: only ordinal `0108` decision 4 declared.
_STATE_RE: Final = re.compile(r"^\s*->\s*State:\s*\S+\s*<-\s*$")

#: Printed **before** the state it refers to, so `loop_start` is the index of
#: the state that follows it. Present in an LTL trace, absent from a CTL one --
#: both forms appear in the one spike transcript.
_LOOP_RE: Final = re.compile(r"^\s*--\s*Loop starts here\s*$")

#: An indented `<symbol> = <value>` beneath a state. The symbol may carry dots
#: (`tonTripDelay.Q` is a module-instance member), which is exactly the
#: substring hazard `P14-D`'s symbol map exists to remove.
_ASSIGN_RE: Final = re.compile(r"^\s+(?P<symbol>[^\s=]+)\s*=\s*(?P<value>.*?)\s*$")

#: `*** This is NuSMV 2.7.1 (compiled on ...)`. The engine's own account of
#: itself, which is what `Counterexample.engine` is for: `0107` decision 4 makes
#: nuXmv a permitted user-supplied drop-in beside the digest-pinned NuSMV, so a
#: trace that did not say which binary produced it would be unreadable as
#: provenance.
#:
#: `re.MULTILINE` because this is the one pattern here matched against the whole
#: output rather than line by line, and without it `^` anchors to the start of
#: the run and the banner is never found -- which reads as "the engine did not
#: say what it is" rather than as a bug.
_BANNER_RE: Final = re.compile(
    r"^\*\*\* This is (?P<engine>.+?)\s*\(compiled", re.MULTILINE
)

#: `TYPE ERROR file <path>: line N : undefined identifier 'rSpeed'`, on stderr.
#: The engine saying that the model does not represent what the property asks
#: about -- which is `BLUEPRINT_V2_5.md` section 9.2's *unverifiable*, reported
#: and never silently skipped.
_UNDEFINED_RE: Final = re.compile(r"undefined identifier '(?P<symbol>[^']+)'")

#: One structural suffix on a trace symbol: a submodule member (`.previous`) or
#: an array subscript (`[7]`). Both are shapes NuSMV prints and the ST symbol map
#: rightly does not carry, because neither is an ST identifier: the first is the
#: encoder's own state and the second is one element of a variable the map holds
#: whole. Peeled off the right by `_st_name_for` until an owner maps, then
#: re-attached -- see that function for why this is not the substring rewrite the
#: map exists to prevent.
_SUFFIX_RE: Final = re.compile(r"(?:\.[A-Za-z_]\w*|\[[^\[\]]*\])$")

#: One state's whole valuation: `(symbol, value)` pairs, the symbol already
#: rendered into its original ST name. A private alias, so the public surface
#: stays the six names `__all__` lists.
_Valuation = tuple[tuple[str, str], ...]


class EngineUnavailable(Exception):
    """No engine resolved, so nothing could be asked.

    Distinct from a failed run, and the distinction is `0109` decision 6b's:
    an absent engine means *nothing could be asked*, and the item stays exactly
    what 2.0.0 produced. It is not `unverifiable`, which is a finding about the
    **code**.

    This is the dev-checkout default, not an edge case (`0109` decision 8):
    `resolve_engine_binary()` answers `None` in a working tree, because the
    bundled payload is absent, the data-root cache is empty and no NuSMV is on
    `PATH`.
    """


class EngineOutputError(Exception):
    """The engine answered in a form the parser cannot read.

    **Never degraded into a verdict.** `0096` decision 7 spent `unknown` on the
    agent -- *"I read it and could not tell"* -- and `unverifiable` is a
    statement about the language, so neither word is available for *"the tool
    said something I do not understand"*. The caller decides; this type only
    refuses to guess.

    Carries the engine's output verbatim on `.output`, because the block's own
    halt condition is to record that transcript rather than describe it.
    """

    def __init__(self, message: str, *, output: str = "") -> None:
        super().__init__(message)
        self.output = output


@dataclass(frozen=True)
class EngineOutcome:
    """One property's result, as the engine answered it.

    `verdict` is the engine's own vocabulary and deliberately not the wire's:
    `VerdictStatus` in `backend/app/verification/models.py` stays three-valued
    and belongs to the **agent's reply** (`0109` decision 5), and the wire item's
    four-valued `status` is built at the merge. Keeping a third vocabulary here
    is what lets `unverifiable` be redeemed on the wire without widening the one
    the agent is validated against.
    """

    #: The property text **as posed**, never the engine's echo. NuSMV
    #: re-renders a property -- `LTLSPEC G a -> F b` comes back as
    #: `( G a ->  F b)` -- so `0108` decision 4 determination 4's *"what was
    #: proved"* is the text this module was handed.
    property: str

    verdict: Literal["proved", "refuted", "unverifiable"]

    #: What the engine said it is. Empty only if the output carried no banner
    #: and no fallback was supplied.
    engine: str = ""

    #: The refuting run, one whole valuation per state, in ST symbol names.
    #: Populated only when `verdict` is `"refuted"`.
    states: tuple[_Valuation, ...] = ()

    #: Zero-based index into `states`, or `None` for a finite trace.
    loop_start: int | None = None

    #: Why no verdict was reached. Populated only when `verdict` is
    #: `"unverifiable"`, and written to be read by an engineer: it names the
    #: construct and the classifier's own reason, or the bound the run hit.
    reason: str = ""


def parse_output(
    output: str,
    properties: Sequence[str],
    *,
    model: SmvModel,
    engine: str = "",
) -> tuple[EngineOutcome, ...]:
    """Read one engine run's output into one `EngineOutcome` per posed property.

    Pure: no process, no file, no clock. That is the point of it being public --
    the spike transcript at `docs/spikes/p13k-smv/nusmv-transcript.txt` is a
    **fixture**, so the parse, the whole-state carry-forward and the symbol
    rendering are all proved against real NuSMV output with no binary present,
    and the spawn tests are then about spawning and nothing else.

    Args:
        output: the run's stdout and stderr, concatenated in that order. Both
            are needed and the reason is measured -- see the module docstring.
        properties: the properties **as posed**, in the order they were posed.
        model: the model that produced `output`. Its symbol map is what renders
            the trace back into ST names, by exact match.
        engine: what to call the engine if the output carries no banner.

    Returns:
        One outcome per entry in `properties`, in that order.

    Raises:
        EngineOutputError: the output carries a different number of verdicts
            than there were properties, or a trace names a symbol the model's
            map does not carry.
    """
    found = _verdicts(output)
    banner = _BANNER_RE.search(output)
    named = banner.group("engine").strip() if banner else engine

    if not found:
        undefined = _UNDEFINED_RE.search(output)
        if undefined is not None:
            # The engine itself saying the model does not represent what it was
            # asked about. `0109` decision 6b's third bullet, and section 9.2's
            # *reported, never silently skipped*.
            reason = _unrepresented_reason(undefined.group("symbol"), model)
            return tuple(
                EngineOutcome(
                    property=posed,
                    verdict="unverifiable",
                    engine=named,
                    reason=reason,
                )
                for posed in properties
            )

    if len(found) != len(properties):
        raise EngineOutputError(
            f"the engine answered {len(found)} specification(s) for "
            f"{len(properties)} posed propert(y/ies) against {model.pou}; "
            "refusing to guess which answer belongs to which property",
            output=output,
        )

    outcomes: list[EngineOutcome] = []
    # Matching is by **emission order**, not by text: the engine re-renders a
    # property, so matching on the echoed text would be a string-equality bet
    # against a pretty-printer (`P14-F` D-5). Under D-3 each run poses exactly
    # one property, so the order is a sequence of one -- and the count check
    # above is what turns a silently mis-parsed transcript into a failure.
    for posed, (_echo, verdict, printed, loop_start) in zip(
        properties, found, strict=True
    ):
        if verdict == "true":
            outcomes.append(
                EngineOutcome(property=posed, verdict="proved", engine=named)
            )
            continue
        outcomes.append(
            EngineOutcome(
                property=posed,
                verdict="refuted",
                engine=named,
                states=_rendered(_carried(printed), model, output),
                loop_start=loop_start,
            )
        )
    return tuple(outcomes)


async def run_property(
    model: SmvModel,
    property_text: str,
    *,
    timeout_seconds: float = DEFAULT_ENGINE_TIMEOUT_SECONDS,
) -> EngineOutcome:
    """Run one property against one model and return what the engine answered.

    **One run per property, never one run per POU carrying several** (`P14-F`
    D-3). The timeout is per run and `unverifiable` is per item, so a batch
    would report every requirement sharing a POU `unverifiable` for a reason
    true of only one of them; `timer_mode_for` also reads the requirement's
    `kind`, so two requirements against one POU may not even share a model.

    Every one of `0029` decision 3's process-spawning constraints is satisfied
    here and each is asserted separately in `backend/tests/test_engine_run.py`:
    the exec form and never a shell, the model as a file and never in `argv`, an
    explicit minimal child environment, a product-owned cwd, a hard timeout with
    the child killed on expiry, and no `CREATE_BREAKAWAY_FROM_JOB`.

    Args:
        model: the model to check, already carrying `property_text` as its
            `SPEC`/`LTLSPEC` line.
        property_text: the property as posed. Carried onto the outcome verbatim.
        timeout_seconds: the bound `BLUEPRINT_V2_5.md` section 4.7 requires.
            `P14-F2` makes it a setting; until then it is
            `DEFAULT_ENGINE_TIMEOUT_SECONDS`, which `P14-D` measured.

    Returns:
        The outcome, including `unverifiable` when the run hit the bound.

    Raises:
        EngineUnavailable: no engine resolved.
        EngineOutputError: the engine answered unreadably, or it exited
            non-zero beside a parsed `proved`/`refuted` line -- a crashed run
            is not a verdict (P15F-02).
    """
    executable = resolve_engine_binary()
    if executable is None:
        raise EngineUnavailable(
            "no verification engine resolved: the install payload carries none, "
            "the data-root cache holds none matching its pinned digest, and "
            "none is on PATH"
        )

    directory = models_directory()
    directory.mkdir(parents=True, exist_ok=True)
    # The name is generated here and derives from nothing that reaches the
    # product from outside -- not a job id, not a project name, not a POU name
    # (`P14-F` D-4). The model TEXT is what came from ingested content, and it
    # goes in the file rather than in `argv`.
    path = directory / f"{uuid.uuid4().hex}.smv"
    # `newline=""` so the bytes on disk are the model text exactly; the default
    # translates every LF to CRLF on Windows, which would make the file and
    # `model.text` different documents.
    path.write_text(model.text, encoding="utf-8", newline="")
    try:
        completed = await _run_engine(executable, path, timeout_seconds)
    finally:
        path.unlink(missing_ok=True)

    if completed is None:
        return EngineOutcome(
            property=property_text,
            verdict="unverifiable",
            engine=Path(executable).name,
            reason=(
                f"the engine did not answer within {timeout_seconds:g}s and was "
                "terminated; the property is neither proved nor refuted"
            ),
        )

    returncode, stdout, stderr = completed
    outcome = parse_output(
        stdout + stderr,
        (property_text,),
        model=model,
        engine=Path(executable).name,
    )[0]
    # The exit code is not the verdict (`0109` decision 6c) -- but its absence
    # from the verdict is a statement about exit ZERO, measured on a run whose
    # transcript carried two false specifications. A NON-zero exit beside a
    # parsed `proved`/`refuted` line is the other half (P15F-02): evidence the
    # run did not complete normally -- a verdict line followed by a fatal
    # error, or a trace truncated mid-print -- and trusting the fragment would
    # report a crashed run as its verdict, "proved" included. `unverifiable`
    # is exempt because a non-zero exit is that arm's ordinary companion: the
    # engine refusing an undefined identifier exits non-zero by design, and
    # that refusal is already the answer.
    if returncode != 0 and outcome.verdict in ("proved", "refuted"):
        raise EngineOutputError(
            f"the engine exited {returncode} beside a parsed "
            f"'{outcome.verdict}' verdict against {model.pou}; an abnormal "
            "exit is evidence the run did not complete normally, so the "
            "verdict is not trusted",
            output=stdout + stderr,
        )
    return outcome


#: One identifier in a stored property, **longest dotted path first**. The
#: regex is greedy over `.`-joined segments precisely so that
#: `FB_Conveyor.fbSensor.fbDebounce.tonDebounce.Q` is matched whole rather than
#: reached as `FB_Conveyor` -- `SymbolMapping`'s own docstring makes the same
#: point about `tonTripDelay` and `tonTripDelay.Q`, where a shorter match
#: reached first rewrites the wrong thing (`0113` decision 6).
_PROPERTY_IDENTIFIER: Final = re.compile(
    r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*"
)


def _resolve_property(model: SmvModel, text: str) -> str:
    """Rewrite a stored property's ST symbol names into the model's own.

    **Four steps, in order, and the last is a pass-through** (`0113`
    decision 6's discipline; step 3 added by `0123` decision 2). For each
    identifier in `text`:

    1. already an `smv_name` in the map -- keep it;
    2. otherwise an `st_symbol` in the map -- rewrite it;
    3. otherwise `<model.pou>.<token>` is an `st_symbol` in the map -- rewrite
       to that row's `smv_name`. The map spells every root-owned location
       root-qualified (`FB_Conveyor.fbVfd.bEnable`), while `formalize.md`
       teaches the local spelling the shown ST uses (`fbVfd.bEnable`); this
       step is what lets the taught spelling resolve against the POU that
       declares it (P15F-05). It goes through `smv_name_for`, so mid-scan
       intermediates and over-approximated rows stay unreachable.
    4. otherwise leave it, and let the engine refuse it as it does today.

    The pass-through is the load-bearing step. It is what keeps `P14-F`'s two
    pinned properties at their present verdicts: `AG (bStart -> bRunning)`
    resolves entirely through step 1 and still refutes, and
    `AG (rSetpoint = 0)` passes untouched through it and still reaches
    *undefined identifier* against the real binary -- step 3 cannot catch it,
    because `FB_Pump.rSetpoint` has no state row for `smv_name_for` to return.
    Any implementation that demanded fully-qualified ST symbols would break
    both, which is why `test_verify_route.py`'s two properties are an exit
    criterion here and not an expectation.

    Modality keywords (`AG`, `AF`, ...) match the identifier pattern and are
    deliberately **not** special-cased: they are in neither direction of the
    map (`PRG_X.AG` is no row either), so the pass-through leaves them exactly
    as written. Adding a keyword list would be a second place for the grammar
    to live.

    `translate_pou`'s verbatim emission does not move -- this runs **here**,
    against a model already translated, and hands the result in.
    """

    def rewrite(match: re.Match[str]) -> str:
        token = match.group(0)
        if st_symbol_for(model, token) is not None:
            return token
        direct = smv_name_for(model, token)
        if direct is not None:
            return direct
        return smv_name_for(model, f"{model.pou}.{token}") or token

    return _PROPERTY_IDENTIFIER.sub(rewrite, text)


def _property_root(
    text: str, blocks_by_pou: Mapping[str, list[tuple[str, str, str, int]]]
) -> str | None:
    """The one POU a property's own qualified paths root the model at, or `None`.

    `0123` decision 1's selection rule. The head segment of every identifier
    with two or more segments nominates a root when it names a unit that
    contributed an **implementation** block -- a declaration-only unit (a GVL,
    a DUT) never roots a model, because `AG (GVL_Plant.bEStopActive -> ...)`
    is a property *about* the POU that uses the global, not about the variable
    list. A single-segment identifier nominates nothing.

    Exactly one distinct nominated root selects it; zero or several return
    `None` and the caller's claim-POU fallback stands (`0123` decision 1 step
    4), so a property written in local spellings keeps today's selection and a
    cross-POU property falls back rather than guessing a winner.
    """
    roots: set[str] = set()
    for match in _PROPERTY_IDENTIFIER.finditer(text):
        head, dot, _ = match.group(0).partition(".")
        if not dot:
            continue
        blocks = blocks_by_pou.get(head)
        if blocks is None:
            continue
        if any(kind == "implementation" for _, kind, _, _ in blocks):
            roots.add(head)
    if len(roots) == 1:
        return roots.pop()
    return None


def models_for_claims(
    claims: Sequence[ResolvedClaim],
    requirements: Sequence[Requirement],
    *,
    containers: Mapping[str, Path],
    scan_time_ms: int = DEFAULT_SCAN_TIME_MS,
) -> dict[str, SmvModel]:
    """One model per requirement that carries a formal property. **Blocking.**

    The **sixth** public name in this module, where `P14-F`'s D-1 table names
    five. Added here rather than allowed to drift: D-2 places the span-to-member
    walk in this module -- *"no new public parser API"*, so nothing moves inside
    `backend/app/parsers/**` -- and `verify_task` has to be able to reach it.
    Nothing else about D-1 moves: `run_property` still takes an `SmvModel` and
    `parse_output` is still pure.

    **How a requirement reaches a POU** (`0123` decision 1, superseding D-2's
    claim-only walk). The property's **own qualified paths pick the model
    first**: when exactly one head segment of its dotted identifiers names a
    unit with an implementation block, the model roots there --
    deterministic, so a re-run builds the same model for the same requirement
    whatever the agent chose to quote (P15F-06), and
    `PRG_Labeller.fbEdgeLatch.bIn` is checked against `PRG_Labeller` rather
    than against whichever POU the quote landed in (`0119` decision 1).

    Where the property nominates no root -- local spellings only, or several
    distinct roots -- the **claim-POU fallback stands** (D-2's walk,
    verbatim): `ResolvedClaim` carries `file` and `span`, both computed by the
    tool and neither taken from the model (`0096`); the claim's `file` names a
    produced container, that container's `LineMap` says which block each
    container line belongs to, and the block whose
    `[container_start_line, container_start_line + extracted_line_count)`
    contains `span.start_line` names the member. The POU is that member path's
    first segment. `normalise_source` collapses line terminators and preserves
    the line count, so the claim's coordinates and the line map's container
    coordinates are the same numbers (fact **F8**). The fallback arm is still
    quote-driven, and `0123` decision 1 says so rather than implying the
    nondeterminism died everywhere.

    Args:
        claims: the agent's resolved claims, which is where the coordinates are.
        requirements: the approved set. A requirement with no `formal_property`
            is skipped -- nothing was asked, so nothing is reported.
        containers: stored path -> the file to read for it. The caller puts the
            **produced** workspace container in for every container the answer
            touched and the project's own file in for the rest, so the model is
            of the code the product would really have written, in the context of
            the project it belongs to.
        scan_time_ms: the tick a clocked timer counts. `P14-F2` makes it a
            setting; `P14-E` measured the default.

    Returns:
        `req_id -> SmvModel`, carrying only the requirements whose POU resolved.
        An absent entry means nothing could be asked, which `0109` decision 6b
        keeps agent-produced.
    """
    maps: dict[str, LineMap] = {}
    units: list[tuple[str, str, str]] = []
    blocks_by_pou: dict[str, list[tuple[str, str, str, int]]] = {}

    for stored, source in sorted(containers.items()):
        try:
            result = unwrap(source)
        except OSError:
            # A file that is not there any more, or cannot be read. `unwrap`
            # itself never raises on malformed XML -- it returns a warning and
            # no line map -- so the `None` check below is the other half.
            continue
        if result.line_map is None:
            # A container the parser could not structure holds no addressable
            # block, so it can never name a POU and can never contribute a
            # unit. Skipped rather than refused, exactly as
            # `index_project_containers` skips a file carrying no line map.
            continue
        lines = result.extracted_text.splitlines()
        maps[stored] = result.line_map
        per_member: dict[str, dict[str, str]] = {}
        for block in result.line_map.blocks:
            start = block.extracted_start_line - 1
            text = "\n".join(lines[start : start + block.extracted_line_count])
            kind = block.block_kind.value
            per_member.setdefault(
                block.member_path, {"declaration": "", "implementation": ""}
            )[kind] = text
            blocks_by_pou.setdefault(block.member_path.split(".")[0], []).append(
                (block.member_path, kind, text, block.extracted_start_line)
            )
        for name, kinds in per_member.items():
            units.append((name, kinds["declaration"], kinds["implementation"]))

    posed = {
        requirement.id: requirement
        for requirement in requirements
        if requirement.formal_property
    }
    if not posed:
        return {}

    environment = build_environment(units)
    models: dict[str, SmvModel] = {}
    # `0169` decision 7 (`0161` decision 13, answer 12): the walk is over the
    # POSED REQUIREMENTS, not the claims. A property that names its own root
    # determines its own model and is posed claim or no claim; one that names
    # none reaches a POU through the first claim that resolves, as before; one
    # with neither is not posed -- the one case `0109` decision 6b's "nothing
    # could be asked" still covers. A claim-driven requirement resolves exactly
    # as it did, so every earlier selection pin keeps its verdict.
    for req_id, requirement in posed.items():
        assert requirement.formal_property is not None
        pou = _property_root(requirement.formal_property, blocks_by_pou)
        if pou is None:
            for claim in claims:
                if claim.req_id != req_id:
                    continue
                line_map = maps.get(claim.file)
                if line_map is None:
                    continue
                pou = _pou_at(line_map, claim.span.start_line)
                if pou is not None:
                    break
        if pou is None or pou not in blocks_by_pou:
            continue
        # Translated TWICE, deliberately (`P14-G` D-6). The first pass carries
        # no property and exists only to obtain the symbol map, because the map
        # is what says which name in the stored property is which; the second
        # carries the resolved text. `translate_pou` is pure, so the two passes
        # produce the same model but for the property line, and its verbatim
        # contract does not move -- the rewriting happens here, in the module
        # that already holds both the model and the map.
        #
        # If measurement later shows the second translation expensive enough to
        # matter, that is a different determination and it is recorded. It is
        # NOT bought by putting a rewrite inside `smv.py`.
        timer_mode = timer_mode_for(requirement.kind)
        mapped = translate_pou(
            pou,
            blocks_by_pou[pou],
            environment=environment,
            units=units,
            timer_mode=timer_mode,
            scan_time_ms=scan_time_ms,
        )
        models[req_id] = translate_pou(
            pou,
            blocks_by_pou[pou],
            environment=environment,
            units=units,
            properties=(_resolve_property(mapped, requirement.formal_property),),
            timer_mode=timer_mode,
            scan_time_ms=scan_time_ms,
        )
    return models


def models_directory() -> Path:
    """Where a model file lives for the length of one run.

    Resolved on every call rather than at import, for the reason
    `verification/store.py`'s `report_path` gives: `backend/tests/conftest.py`
    sets `AUTOMATIONAI_DATA_DIR` at import time, so a path captured at module
    scope would be whatever the environment held when the process started.
    """
    return resolve_data_dir() / ENGINE_DIRNAME / _MODELS_DIRNAME


# --------------------------------------------------------------------------
# The spawn. `0029` decision 3's list, satisfied one line at a time.
# --------------------------------------------------------------------------


async def _run_engine(
    executable: str, model: Path, timeout_seconds: float
) -> tuple[int, str, str] | None:
    """Start the engine on `model`, or `None` if it hit the bound.

    `create_subprocess_exec`, never `_shell`: no string is handed to a shell, so
    nothing derived from ingested project content can become a command. The
    model is `argv[1]` as a **path**; its text is in the file.

    **No `creationflags`, and in particular no `CREATE_BREAKAWAY_FROM_JOB`.**
    The WPF supervisor puts the backend into a Job Object with
    `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`
    (`frontend/AutomationAI/Native/JobObject.cs:66`), and on Windows a process
    created by a process already in a job joins that job unless a breakaway flag
    is set. Setting none is what makes this child die with the backend --
    which is not hypothetical here: the `P14-D`/`P14-E` evidence sweeps orphaned
    a NuSMV process behind a wrapper that did not reap it.
    """
    process = await asyncio.create_subprocess_exec(
        executable,
        str(model),
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=_child_environment(),
        cwd=_working_directory(),
    )
    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(), timeout=timeout_seconds
        )
    except (TimeoutError, asyncio.TimeoutError):
        process.kill()
        await process.wait()
        return None

    return (
        process.returncode if process.returncode is not None else -1,
        stdout.decode("utf-8", errors="replace"),
        stderr.decode("utf-8", errors="replace"),
    )


def _child_environment() -> dict[str, str]:
    """The minimal, explicit environment handed to the engine.

    Built up rather than inherited, so the child cannot receive something merely
    because the backend happened to hold it. `0029` decision 3: the child never
    gets `AUTOMATIONAI_IPC_TOKEN` and is never handed the DPAPI-protected
    credential. Neither is excluded by name -- no `AUTOMATIONAI_*` name is in
    the keep list at all, which is what makes the property hold for the next
    variable this product invents as well as for those two.
    """
    return {name: os.environ[name] for name in _KEEP_ENVIRONMENT if name in os.environ}


def _working_directory() -> str:
    """An empty, product-owned directory for the engine's cwd.

    `DEF-36`, arriving at a second child: started with no cwd override the child
    inherits the backend's working directory, and a backend launched from a
    development checkout would hand the engine this repository. The engine reads
    an absolute model path and writes nothing, so it needs no cwd of its own --
    which is exactly why giving it one costs nothing.
    """
    directory = (resolve_data_dir() / ENGINE_DIRNAME / _CWD_DIRNAME).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    return str(directory)


# --------------------------------------------------------------------------
# Reading the answer
# --------------------------------------------------------------------------


def _verdicts(
    output: str,
) -> list[tuple[str, str, list[list[tuple[str, str]]], int | None]]:
    """Every `-- specification …` answer in `output`, with its printed trace.

    The grammar is `P14-F` D-5's, taken from the only NuSMV output this
    repository has. Assignments are collected only while a state is open, so a
    line outside a trace can never be read as one.
    """
    answers: list[tuple[str, str, list[list[tuple[str, str]]], int | None]] = []
    text: str | None = None
    verdict = ""
    states: list[list[tuple[str, str]]] = []
    loop_start: int | None = None
    pending_loop = False

    def flush() -> None:
        if text is not None:
            answers.append((text, verdict, states, loop_start))

    for line in output.splitlines():
        spec = _SPEC_RE.match(line)
        if spec is not None:
            flush()
            text = spec.group("text")
            verdict = spec.group("verdict")
            states = []
            loop_start = None
            pending_loop = False
            continue
        if text is None:
            continue
        if _LOOP_RE.match(line):
            pending_loop = True
            continue
        if _STATE_RE.match(line):
            states.append([])
            if pending_loop:
                loop_start = len(states) - 1
                pending_loop = False
            continue
        if not states:
            continue
        assignment = _ASSIGN_RE.match(line)
        if assignment is not None:
            states[-1].append(
                (assignment.group("symbol"), assignment.group("value"))
            )

    flush()
    return answers


def _carried(printed: Sequence[Sequence[tuple[str, str]]]) -> list[list[tuple[str, str]]]:
    """Every state's **whole** valuation, carried forward (`0109` decision 3).

    NuSMV prints only what changed: in the spike transcript state `1.1` carries
    11 assignments and state `1.2` carries 4. A parser that stored what it read
    would store a delta, and `P14-I`'s Repair agent and `P14-H`'s page would each
    reconstruct the state, each able to get it wrong in its own way.

    The first state is complete as printed; each later state is the previous one
    overlaid with what the engine printed for it. Symbol order is first-seen
    order, so a state prints in the order the first state established.
    """
    whole: list[list[tuple[str, str]]] = []
    values: dict[str, str] = {}
    order: list[str] = []
    for state in printed:
        for symbol, value in state:
            if symbol not in values:
                order.append(symbol)
            values[symbol] = value
        whole.append([(symbol, values[symbol]) for symbol in order])
    return whole


def _rendered(
    states: Sequence[Sequence[tuple[str, str]]], model: SmvModel, output: str
) -> tuple[_Valuation, ...]:
    """The trace in the engineer's own ST symbol names.

    **Exact match first, and that ordering is the whole safety of it.**
    `st_symbol_for` is a lookup over the symbol map, never a substring rewrite:
    a trace naming both `tonTripDelay` and `tonTripDelay.Q` -- which this
    repository's own translated models really do produce -- would be rewritten
    wrongly by a longest-name-first substitution renderer, and the map exists to
    remove that hazard rather than inherit it. Because the exact hit is tried
    before anything else, `tonTripDelay.Q` can never be reached through
    `tonTripDelay`.

    **Then the longest mapped dotted prefix, for the encoder's own state.**
    Measured, not anticipated: NuSMV prints a submodule instance's internal
    variables, and `rtrigStart.previous` -- the single history bit
    `MODULE RTRIG_exact` declares -- appears in a real `FB_Pump` trace while the
    map carries `rtrigStart` and not that. It is not an ST identifier and the map
    is right not to carry it; dropping it would break `0109` decision 3's whole
    valuation, and passing it through raw would put an SMV name in a field the
    contract calls an ST symbol name. Resolving the **instance** through the map
    and keeping the encoder's member gives `FB_Pump.rtrigStart.previous`, which
    is where that bit really lives. The split is on a dot boundary, so this is a
    prefix resolution and never a substring one.

    A symbol with no mapped prefix at all is still **reported, never silently
    passed through**: it means this output did not come from this model.
    """
    whole: list[_Valuation] = []
    for state in states:
        rendered: list[tuple[str, str]] = []
        for symbol, value in state:
            st_symbol = _st_name_for(model, symbol)
            if st_symbol is None:
                raise EngineOutputError(
                    f"the trace names {symbol!r}, which the symbol map for "
                    f"{model.pou} does not carry and whose owning instance it "
                    "does not carry either; refusing to render an SMV "
                    "identifier as though it were an ST symbol",
                    output=output,
                )
            rendered.append((st_symbol, value))
        whole.append(tuple(rendered))
    return tuple(whole)


def _st_name_for(model: SmvModel, smv_name: str) -> str | None:
    """`smv_name` in ST terms: the exact mapping, or its owner plus the rest.

    The exact mapping is tried first and always wins, so a name the map carries
    in its own right can never be reached through a shorter one. Only when there
    is no exact row are **structural suffixes** peeled off the right -- a
    `.member` or a `[subscript]`, in either order and however many -- until an
    owner does map, and then the peeled tail is re-attached verbatim. Both forms
    are ST's own notation, so the result reads as an ST address rather than as
    an SMV identifier wearing one.
    """
    exact = st_symbol_for(model, smv_name)
    if exact is not None:
        return exact
    head, tail = smv_name, ""
    while True:
        boundary = _SUFFIX_RE.search(head)
        if boundary is None:
            return None
        tail = boundary.group(0) + tail
        head = head[: boundary.start()]
        owner = st_symbol_for(model, head)
        if owner is not None:
            return owner + tail


def _unrepresented_reason(symbol: str, model: SmvModel) -> str:
    """Why a property naming `symbol` could not be answered.

    Section 9.2's *"constructs outside the subset are reported as unverifiable --
    never silently skipped"*, written for an engineer: the identifier the engine
    could not find, and the out-of-subset construct that explains it with the
    **classifier's own reason** rather than a rewording of it.
    """
    explaining = [
        abstraction
        for abstraction in model.abstractions
        if abstraction.smv_name == symbol or _mentions(abstraction, symbol)
    ]
    head = (
        f"The model of {model.pou} does not represent {symbol!r}, so the "
        "property could not be checked against it."
    )
    if not explaining:
        return head
    return head + " " + " ".join(_construct_sentence(item) for item in explaining)


def _mentions(abstraction: Abstraction, symbol: str) -> bool:
    """Whether `abstraction`'s construct text names `symbol` as a whole word."""
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(symbol)}(?![A-Za-z0-9_])",
                     abstraction.text) is not None


def _construct_sentence(abstraction: Abstraction) -> str:
    """One out-of-subset construct, named where it is and why it is out."""
    where = abstraction.instance_path or abstraction.member_path
    return (
        f"{where} line {abstraction.line}: {abstraction.text} is outside the "
        f"verifiable subset (reason: {abstraction.reason})."
    )


def _pou_at(line_map: LineMap, container_line: int) -> str | None:
    """The POU owning `container_line`, or `None` (`P14-F` D-2).

    Arithmetic over two fields `LineMapBlock` already exposes --
    `container_start_line` and `extracted_line_count` -- so no public parser API
    is added and `backend/app/parsers/**` is untouched. A block with no extracted
    lines owns no line, which the half-open range gives for free.
    """
    for block in line_map.blocks:
        start = block.container_start_line
        if start <= container_line < start + block.extracted_line_count:
            return block.member_path.split(".")[0]
    return None
