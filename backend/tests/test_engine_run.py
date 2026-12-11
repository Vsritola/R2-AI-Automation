"""The engine runs: the spawn, the parse, and the trace in ST symbol names.

Block `P14-F`, decision `0109`. This module holds the two halves that have no
route in them:

- **`0029` decision 3's process-spawning constraints, one test per constraint.**
  `0109` decision 1 makes this block's spawn site safety-critical and requires
  each constraint be asserted *separately* rather than "it follows `_run_cli`",
  so each test below is named for the single constraint it holds. Six of the
  seven are proved by a **real child process** that reports its own `argv`, its
  own environment and its own working directory back to the test -- observation
  rather than mocking -- and the seventh reads the call site's own syntax tree,
  because "no flag was passed" is a statement about the call and not about a run.
- **The parser, against real NuSMV output with no binary present.**
  `docs/spikes/p13k-smv/nusmv-transcript.txt` is the fixture: four
  specifications, two true and two false, **at exit code 0**. It is read from
  its committed location rather than copied here, so the fixture cannot drift
  from the transcript the record cites.

The tests that need a real engine resolve the **pinned** binary the way the
product does -- `vendor/nusmv/NuSMV.exe` copied into `resolve_data_dir()/bin`,
where `resolve_external_binary`'s digest check is the thing that admits it --
and skip where that binary cannot execute.
"""

from __future__ import annotations

import ast
import inspect
import json
import shutil
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from backend.app.graph.models import Span
from backend.app.parsers.twincat_unwrap import unwrap
from backend.app.requirements.models import Requirement, RequirementKind
from backend.app.verification import engine
from backend.app.verification.engine import (
    EngineOutcome,
    EngineOutputError,
    EngineUnavailable,
    models_for_claims,
    parse_output,
    run_property,
)
from backend.app.verification.models import ResolvedClaim
from backend.app.verification.smv import (
    SmvModel,
    SymbolMapping,
    TimerMode,
    translate_pou,
)
from backend.app.verification.subset import TypeEnvironment, build_environment

REPO_ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPT = REPO_ROOT / "docs" / "spikes" / "p13k-smv" / "nusmv-transcript.txt"
VENDORED_ENGINE = REPO_ROOT / "vendor" / "nusmv" / "NuSMV.exe"
CORPUS = REPO_ROOT / "testdata" / "project" / "PlantLine" / "PlantLine_PLC"
DEFECTS = REPO_ROOT / "eval" / "defects"
FB_PUMP = REPO_ROOT / "testdata" / "st" / "FB_Pump.TcPOU"

#: The defect `P13-K` spiked and `P14-D` translated: a trip delay in front of an
#: interlock, so an E-stop no longer takes the VFD down on the same scan.
CONVEYOR_DEFECT = "conveyor-trip-delay-slows-estop"

#: False against the defective conveyor and true against the corpus one --
#: measured both ways, which is what makes it a property and not a formality.
ESTOP_PROPERTY = "AG (GVL_Plant_bEStopActive -> !fbVfd_bEnable)"

#: `rSpeed : REAL;` is outside the verifiable subset, so the model does not
#: declare it and the engine says so by name.
REAL_PROPERTY = "AG (rSpeed = 0)"

#: What the transcript's four specifications were, as this test poses them.
#: Deliberately **not** the engine's echo: NuSMV re-renders a property, and
#: `0108` decision 4 determination 4 fixes `counterexample.property` as the text
#: that was posed.
POSED = ("P-CTL-FALSE", "P-CTL-TRUE-1", "P-CTL-TRUE-2", "P-LTL-FALSE")

windows_engine = pytest.mark.skipif(
    sys.platform != "win32" or not VENDORED_ENGINE.is_file(),
    reason="the pinned engine is a Windows executable and must be in the tree",
)


# --------------------------------------------------------------------------
# The fixture: real NuSMV output, from the transcript the record cites
# --------------------------------------------------------------------------


def engine_output() -> str:
    """The transcript's verbatim engine output, sliced from its own banners.

    Read from `docs/spikes/p13k-smv/nusmv-transcript.txt` rather than copied
    into this file. A copy could drift from the transcript `0109` decision 3 and
    `P14-F`'s fact **F3** both cite, and then every number below would be about
    a document nobody else can see.
    """
    text = TRANSCRIPT.read_text(encoding="utf-8")
    start = text.index("--- STDOUT + STDERR, VERBATIM ---")
    return text[start : text.index("--- EXIT CODE ---")]


def transcript_model() -> SmvModel:
    """A symbol map covering every name the transcript's traces print.

    The spike's model was hand-written and carries no `SymbolMapping`, so one is
    built here over exactly the names the traces use. `st_symbol` is prefixed so
    a test can tell a rendered symbol from an unrendered one at a glance.
    """
    names: set[str] = set()
    for line in engine_output().splitlines():
        stripped = line.strip()
        if " = " in stripped and not stripped.startswith("--"):
            names.add(stripped.split(" = ")[0])
    return SmvModel(
        pou="FB_Conveyor",
        text="",
        symbols=tuple(
            SymbolMapping(
                smv_name=name, st_symbol=f"FB_Conveyor.{name}", st_type="BOOL",
                origin="test fixture",
            )
            for name in sorted(names)
        ),
    )


def printed_state_sizes() -> list[int]:
    """How many assignments the transcript **printed** in each state, in order."""
    sizes: list[int] = []
    for line in engine_output().splitlines():
        if line.strip().startswith("-> State:"):
            sizes.append(0)
        elif sizes and line.startswith("    ") and " = " in line:
            sizes[-1] += 1
    return sizes


@pytest.fixture(scope="module")
def parsed() -> tuple[EngineOutcome, ...]:
    return parse_output(engine_output(), POSED, model=transcript_model())


# --------------------------------------------------------------------------
# E3 -- the verdict is parsed and the exit code is not trusted
# --------------------------------------------------------------------------


def test_verdict_is_parsed_from_the_specification_lines(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """Four specifications in, four outcomes out, in emission order."""
    assert len(parsed) == 4
    assert [outcome.verdict for outcome in parsed] == [
        "refuted",
        "proved",
        "proved",
        "refuted",
    ]


def test_verdict_is_parsed_and_not_read_from_a_zero_exit_code() -> None:
    """**The assertion that fails for any implementation reading the exit code.**

    The transcript ends `NUSMV-EXIT=0` on a run carrying two `is false`
    specifications (`P14-F` fact **F3**, `0109` decision 6c). The same text is
    fed here with that exit code stated beside it, and the two false
    specifications are still false -- a runner that trusted the code would have
    reported all four as proved.
    """
    assert "NUSMV-EXIT=0" in TRANSCRIPT.read_text(encoding="utf-8")
    outcomes = parse_output(engine_output(), POSED, model=transcript_model())
    assert sum(1 for outcome in outcomes if outcome.verdict == "refuted") == 2


def test_verdict_is_parsed_onto_the_property_as_posed_never_the_echo(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """`0108` decision 4 determination 4. NuSMV re-renders a property -- the
    transcript's `( G bEStopActive ->  F !fbVfd_bEnable)` is not what a model
    file would carry -- so matching on the echoed text would be a string-equality
    bet against a pretty-printer. Matching is by emission order (`P14-F` D-5)."""
    assert [outcome.property for outcome in parsed] == list(POSED)
    echoes = [
        line for line in engine_output().splitlines()
        if line.startswith("-- specification")
    ]
    assert len(echoes) == 4
    assert not any(posed in "\n".join(echoes) for posed in POSED)


def test_verdict_count_mismatch_refuses_rather_than_guessing() -> None:
    """A transcript the grammar cannot reconcile raises, and carries the output.

    Never degraded into `unknown` and never into `unverifiable`: `0096`
    decision 7 spent the first word on the agent and the second on the language,
    and neither is available for *"the tool said something I do not
    understand"*.
    """
    with pytest.raises(EngineOutputError) as raised:
        parse_output(engine_output(), ("only-one",), model=transcript_model())
    assert "4 specification" in str(raised.value)
    assert raised.value.output == engine_output()


# --------------------------------------------------------------------------
# E4 -- every stored state carries the whole valuation
# --------------------------------------------------------------------------


def test_whole_state_is_stored_where_the_engine_printed_a_delta(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """`0109` decision 3. The engine prints only what changed: state `1.1`
    carries eleven assignments and state `1.2` four. Both stored states carry
    eleven, so `P14-I`'s Repair agent and `P14-H`'s page are handed a state and
    not a reconstruction problem."""
    assert printed_state_sizes()[:2] == [11, 4]
    ctl = parsed[0]
    assert [len(state) for state in ctl.states] == [11, 11]


def test_whole_state_carries_the_previous_value_and_not_a_type_default(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """The carried value is the one the previous state held.

    `xPalletizerSensor` is printed **only** in state `1.1`, as `FALSE`, and
    `bJammed` likewise. A parser that filled a missing symbol with a default
    would agree with `FALSE` by accident, so the discriminating pair is in the
    LTL trace: `bRun` and `fbVfd_bEnable` are `TRUE` in state `2.1` and printed
    in neither `2.2` -- a default would make them `FALSE`.
    """
    ltl = dict(parsed[3].states[1])
    assert ltl["FB_Conveyor.bRun"] == "TRUE"
    assert ltl["FB_Conveyor.fbVfd_bEnable"] == "TRUE"
    assert ltl["FB_Conveyor.fbInterlock_bTripped"] == "TRUE"
    assert printed_state_sizes()[3] == 0


def test_whole_state_loop_start_is_present_for_ltl_and_absent_for_ctl(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """Both forms come from **one** engine run, which is what `0108` decision 4
    determination 5 rests on: `-- Loop starts here` precedes the state it refers
    to in the LTL trace, and the CTL trace in the same transcript carries no
    marker at all."""
    assert parsed[0].loop_start is None
    assert parsed[3].loop_start == 0
    assert "-- Loop starts here" in engine_output()


# --------------------------------------------------------------------------
# E5 -- the trace renders in original ST symbol names
# --------------------------------------------------------------------------


def test_symbol_rendering_resolves_every_assignment_through_the_map(
    parsed: tuple[EngineOutcome, ...],
) -> None:
    """Not one raw SMV name survives into a stored counterexample."""
    rendered = {
        symbol
        for outcome in parsed
        for state in outcome.states
        for symbol, _value in state
    }
    assert rendered
    assert all(symbol.startswith("FB_Conveyor.") for symbol in rendered)


def test_symbol_rendering_separates_a_timer_from_its_own_output_member() -> None:
    """**The substring hazard, asserted directly** -- and against a model this
    repository's own translator really emits.

    `FB_Conveyor` under the conveyor defect declares both `tonTripDelay` and
    `tonTripDelay.Q`, mapping to two different ST symbols. A renderer that
    substituted longest-name-first would rewrite the first inside the second;
    `st_symbol_for` is an exact-match lookup and cannot (`P14-D`'s
    `SymbolMapping` docstring).
    """
    model = defect_model(ESTOP_PROPERTY)
    names = {row.smv_name: row.st_symbol for row in model.symbols}
    assert "tonTripDelay" in names
    assert "tonTripDelay.Q" in names
    assert names["tonTripDelay"] != names["tonTripDelay.Q"]

    output = (
        "-- specification P  is false\n"
        "-- as demonstrated by the following execution sequence\n"
        "Trace Description: CTL Counterexample \n"
        "Trace Type: Counterexample \n"
        "  -> State: 1.1 <-\n"
        "    tonTripDelay = FALSE\n"
        "    tonTripDelay.Q = TRUE\n"
    )
    outcome = parse_output(output, ("P",), model=model)[0]
    assert dict(outcome.states[0]) == {
        names["tonTripDelay"]: "FALSE",
        names["tonTripDelay.Q"]: "TRUE",
    }


def test_symbol_rendering_resolves_an_encoder_internal_through_its_instance() -> None:
    """**Measured, and it changed the design.** NuSMV prints a submodule
    instance's internal variables, and `rtrigStart.previous` -- the one history
    bit `MODULE RTRIG_exact` declares -- appears in a real `FB_Pump` trace while
    the map carries `rtrigStart` and, rightly, not that: it is not an ST
    identifier at all.

    Three options, and only one is honest. Dropping it breaks `0109`
    decision 3's whole valuation. Passing it through raw puts an SMV name in a
    field the contract calls an ST symbol name. Resolving the **instance**
    through the map and keeping the encoder's member gives
    `FB_Pump.rtrigStart.previous`, which is where that bit really lives.

    The split is on a dot boundary and the exact hit is tried first, so this is
    a prefix resolution and never the substring rewrite the map exists to
    prevent -- the test above is what holds that line.
    """
    model = pump_model("AG (bStart -> bRunning)")
    names = {row.smv_name for row in model.symbols}
    assert "rtrigStart" in names
    assert "rtrigStart.previous" not in names

    output = (
        "-- specification P  is false\n"
        "  -> State: 1.1 <-\n"
        "    rtrigStart.previous = FALSE\n"
        "    rtrigStart.Q = TRUE\n"
    )
    outcome = parse_output(output, ("P",), model=model)[0]
    rendered = dict(outcome.states[0])
    assert rendered["FB_Pump.rtrigStart.previous"] == "FALSE"
    assert rendered["FB_Pump.rtrigStart.Q"] == "TRUE"


def test_symbol_rendering_resolves_an_array_element_through_its_variable() -> None:
    """**The corpus sweep found this and no unit test could have.**

    An `ARRAY[0..255] OF BYTE` is INSIDE section 9.2's verifiable subset --
    `array-bounded-int` is one of the classifier's sixteen reason codes -- and
    the translator maps the variable whole, as `aData`. NuSMV prints the trace
    ELEMENT-WISE, `aData[0]` through `aData[255]`, so a renderer that knew only
    about dotted members would have raised on every refutation of a POU carrying
    an in-subset array, and the merge would have quietly kept the agent's
    verdict: **a silent loss of the engine's answer**, not a visible failure.

    `F_Crc16` in the bundled corpus is exactly that POU, and its 256 element
    names are what section 10's sweep of every model in both corpora surfaced.
    A subscript is peeled like a member and re-attached, so the rendered name is
    the ST address an engineer would write.
    """
    model = SmvModel(
        pou="F_Crc16",
        text="",
        symbols=(
            SymbolMapping(
                smv_name="aData",
                st_symbol="F_Crc16.aData",
                st_type="ARRAY[0..255] OF BYTE",
                origin="VAR_INPUT of the POU under translation",
            ),
        ),
    )
    output = (
        "-- specification P  is false\n"
        "  -> State: 1.1 <-\n"
        "    aData[0] = 0ud8_0\n"
        "    aData[255] = 0ud8_7\n"
    )
    outcome = parse_output(output, ("P",), model=model)[0]
    assert dict(outcome.states[0]) == {
        "F_Crc16.aData[0]": "0ud8_0",
        "F_Crc16.aData[255]": "0ud8_7",
    }


def test_symbol_rendering_reports_a_symbol_the_map_does_not_carry() -> None:
    """Reported, never silently passed through.

    The map is complete over every identifier the model text declares, so a name
    outside it means this output did not come from this model -- and writing an
    SMV identifier into a field the contract calls an ST symbol name would be a
    quiet lie rather than a visible failure.
    """
    output = (
        "-- specification P  is false\n"
        "  -> State: 1.1 <-\n"
        "    not_in_the_map = FALSE\n"
    )
    with pytest.raises(EngineOutputError) as raised:
        parse_output(output, ("P",), model=transcript_model())
    assert "not_in_the_map" in str(raised.value)


# --------------------------------------------------------------------------
# E1 -- `0029` decision 3's constraints, one test per constraint
# --------------------------------------------------------------------------


#: A "model" that is really a Python script, so a real child process can report
#: its own `argv`, environment and working directory back to the test. The token
#: `probe_ok` is here so the property posed against it names something the file
#: contains; the child's answer is not NuSMV output, so `parse_output` refuses it
#: and the refusal carries the observation on `.output`.
PROBE_MODEL = (
    "import json, os, sys\n"
    "probe_ok = True\n"
    "print(json.dumps({\n"
    "    'argv': sys.argv,\n"
    "    'env': dict(os.environ),\n"
    "    'cwd': os.getcwd(),\n"
    "    'model_text': open(sys.argv[-1], encoding='utf-8').read(),\n"
    "}))\n"
)

#: A "model" that does not answer, for the timeout arm.
SLEEPING_MODEL = "import time\ntime.sleep(120)\n"

#: A variable the parent invents so that the child's failure to hold it is a
#: statement about inheritance and about nothing else.
MARKER = "AN_INHERITANCE_MARKER_P14F"
MARKER_VALUE = "the-child-must-not-receive-this"


def a_script_model(text: str) -> SmvModel:
    return SmvModel(pou="Probe", text=text, symbols=(), abstractions=())


@pytest.fixture
def data_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A private data directory, so the model and cwd directories are this test's."""
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    return tmp_path


@pytest.fixture
def probe(
    data_root: Path, monkeypatch: pytest.MonkeyPatch
) -> dict[str, object]:
    """One real child process, and what it observed about itself.

    `sys.executable` stands in for the engine so this runs on every platform CI
    covers. The spawn is the product's own -- `run_property` builds the argv,
    the environment and the cwd exactly as it does for NuSMV -- and every
    assertion below is about what the child actually received, not about what a
    mock recorded.
    """
    monkeypatch.setenv("AUTOMATIONAI_IPC_TOKEN", "a-token-the-child-must-not-see")
    monkeypatch.setenv("AUTOMATIONAI_LLM_CREDENTIAL", "a-credential-name")
    monkeypatch.setenv(MARKER, MARKER_VALUE)
    monkeypatch.setattr(engine, "resolve_engine_binary", lambda: sys.executable)
    import asyncio

    with pytest.raises(EngineOutputError) as raised:
        asyncio.run(
            run_property(a_script_model(PROBE_MODEL), "AG probe_ok", timeout_seconds=60)
        )
    observed = json.loads(raised.value.output.strip().splitlines()[0])
    assert isinstance(observed, dict)
    return observed


def spawn_call() -> ast.Call:
    """The one `create_subprocess_*` call in the module, from its syntax tree.

    Read structurally rather than by token search, and that is not fussiness:
    this module's prose names `CREATE_BREAKAWAY_FROM_JOB` in order to say it is
    never set, so a grep for the flag finds the promise and reads it as the
    breach -- the same shape `engine_binary.py` records for its own exit
    criterion.
    """
    calls: list[ast.Call] = []
    named: list[str] = []
    for node in ast.walk(ast.parse(inspect.getsource(engine))):
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        if isinstance(function, ast.Attribute) and function.attr.startswith(
            "create_subprocess"
        ):
            calls.append(node)
            named.append(function.attr)
    assert len(calls) == 1, named
    return calls[0]


def test_spawn_uses_the_argument_list_exec_form_and_never_a_shell(
    probe: dict[str, object],
) -> None:
    """`create_subprocess_exec`, never `_shell`: no string is handed to a shell,
    so nothing derived from ingested project content can become a command. The
    call site says so, and the child's own `argv` shows two entries where a
    shell would have shown one string."""
    call = spawn_call()
    assert isinstance(call.func, ast.Attribute)
    assert call.func.attr == "create_subprocess_exec"
    assert len(call.args) == 2
    assert {keyword.arg for keyword in call.keywords} == {
        "stdin",
        "stdout",
        "stderr",
        "env",
        "cwd",
    }
    argv = probe["argv"]
    assert isinstance(argv, list)
    assert len(argv) == 1


def test_spawn_puts_the_model_in_a_file_and_never_in_argv(
    probe: dict[str, object],
) -> None:
    """`0109` decision 1's central rule for this site. NuSMV takes a model
    *path*; the model TEXT is what came from ingested project content, and it
    reaches the child in the file and appears in no argument. This is the
    prompt-on-stdin rule applied to the medium this engine accepts."""
    argv = probe["argv"]
    assert isinstance(argv, list)
    assert probe["model_text"] == PROBE_MODEL
    assert not any("probe_ok" in argument for argument in argv)
    assert argv[0].endswith(".smv")


def test_spawn_hands_the_child_an_explicit_minimal_environment(
    probe: dict[str, object],
) -> None:
    """Built up, never inherited. The child never receives
    `AUTOMATIONAI_IPC_TOKEN` and is never handed the DPAPI credential name --
    and it receives no `AUTOMATIONAI_*` name at all, which is the stronger
    statement and holds for the next variable this product invents.

    The claim is about **what was passed**, and it is asserted that way rather
    than by comparing the child's whole environment with the parent's. Measured
    reason: this probe's interpreter injects `PYTHONHOME` and
    `UV_INTERNAL__PYTHONHOME` into its own environment at startup and the parent
    holds both as well, so a set comparison cannot tell "inherited" from "the
    child added it for itself" and would fail on a variable the product never
    passed. A marker the parent alone invents settles it with no such ambiguity.
    """
    env = probe["env"]
    assert isinstance(env, dict)
    assert MARKER not in env
    assert MARKER_VALUE not in env.values()
    assert not [name for name in env if name.upper().startswith("AUTOMATIONAI")]
    assert "a-token-the-child-must-not-see" not in env.values()
    assert "a-credential-name" not in env.values()

    call = spawn_call()
    passed = {keyword.arg: keyword.value for keyword in call.keywords}
    assert isinstance(passed["env"], ast.Call)
    assert isinstance(passed["env"].func, ast.Name)
    assert passed["env"].func.id == "_child_environment"
    if sys.platform == "win32":
        assert {name.upper() for name in env} & {"SYSTEMROOT"}


def test_spawn_gives_the_child_a_product_owned_working_directory(
    probe: dict[str, object], data_root: Path
) -> None:
    """`DEF-36` arriving at a second child: with no cwd override the child
    inherits the backend's own, and a backend launched from a development
    checkout would hand the engine this repository."""
    cwd = Path(str(probe["cwd"])).resolve()
    assert cwd == (data_root / engine.ENGINE_DIRNAME / "cwd").resolve()
    assert cwd != REPO_ROOT


def test_spawn_sets_no_creation_flags_so_the_child_cannot_break_away(
) -> None:
    """**No `CREATE_BREAKAWAY_FROM_JOB`, now or later.** The WPF supervisor puts
    the backend in a Job Object with `KILL_ON_JOB_CLOSE`, and on Windows a child
    of a job member joins that job unless a breakaway flag is set. Setting none
    is what makes the engine die with the backend -- not hypothetical here: the
    `P14-D`/`P14-E` sweeps orphaned a NuSMV process behind a wrapper that did
    not reap it."""
    keywords = {keyword.arg for keyword in spawn_call().keywords}
    assert "creationflags" not in keywords
    assert "shell" not in keywords
    assert "preexec_fn" not in keywords
    assert "start_new_session" not in keywords


@pytest.mark.anyio
async def test_spawn_kills_the_child_at_the_hard_timeout(
    data_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Section 4.7's bound, enforced here from `DEFAULT_ENGINE_TIMEOUT_SECONDS`
    until `P14-F2` makes it a setting. On expiry the child is killed and the
    **item is reported** rather than the job failing -- section 4.7's own
    *"partial results plus the reason are reported"*, which `0109` decision 6b
    makes `unverifiable`."""
    monkeypatch.setattr(engine, "resolve_engine_binary", lambda: sys.executable)
    outcome = await run_property(
        a_script_model(SLEEPING_MODEL), "AG time", timeout_seconds=1.0
    )
    assert outcome.verdict == "unverifiable"
    assert "1s" in outcome.reason
    assert outcome.states == ()


@pytest.mark.anyio
async def test_spawn_leaves_no_model_on_disk_in_any_arm(
    data_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`P14-F` D-4: the file is removed by the call that wrote it, on the
    timeout arm and the unreadable-answer arm alike. A model kept for debugging
    would be a **fifth** accumulating producer under the data root, which
    `0087` decision 7 does not cover and which halts."""
    monkeypatch.setattr(engine, "resolve_engine_binary", lambda: sys.executable)
    with pytest.raises(EngineOutputError):
        await run_property(
            a_script_model(PROBE_MODEL), "AG probe_ok", timeout_seconds=60
        )
    assert list(engine.models_directory().iterdir()) == []

    await run_property(a_script_model(SLEEPING_MODEL), "AG time", timeout_seconds=1.0)
    assert list(engine.models_directory().iterdir()) == []


@pytest.mark.anyio
async def test_an_absent_engine_raises_rather_than_reaching_a_verdict(
    data_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`0109` decision 8: absence is the dev-checkout default and is a statement
    about the tool, not about the code. It is `EngineUnavailable`, never
    `unverifiable` -- `0109` decision 6b keeps such an item agent-produced."""
    monkeypatch.setattr(engine, "resolve_engine_binary", lambda: None)
    with pytest.raises(EngineUnavailable):
        await run_property(a_script_model(PROBE_MODEL), "AG probe_ok")


# --------------------------------------------------------------------------
# P15R-G (P15F-02) -- a verdict beside an abnormal exit is not a verdict
# --------------------------------------------------------------------------


def _canned_engine(
    monkeypatch: pytest.MonkeyPatch, returncode: int, stdout: str
) -> None:
    """Stand `_run_engine` in with a scripted completion, no process spawned.

    The seam is the same one the spawn tests drive for real: `run_property`
    still resolves a binary, still writes and removes the model file, and
    still hands the completion to the parse boundary -- which is where the
    exit-code check under test lives.
    """
    monkeypatch.setattr(engine, "resolve_engine_binary", lambda: sys.executable)

    async def canned(
        executable: str, path: Path, timeout_seconds: float
    ) -> tuple[int, str, str]:
        return (returncode, stdout, "")

    monkeypatch.setattr(engine, "_run_engine", canned)


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("spec_line", "verdict"),
    [
        ("-- specification AG probe_ok  is true", "proved"),
        ("-- specification AG probe_ok  is false", "refuted"),
    ],
)
async def test_a_verdict_beside_an_abnormal_exit_is_not_trusted(
    data_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    spec_line: str,
    verdict: str,
) -> None:
    """**P15F-02, the untested other half of `0109` decision 6c.** The measured
    *"exit code is not the verdict"* case is exit ZERO beside false specs; a
    NON-zero exit beside a parsed verdict line is a run that printed an answer
    and then died -- probe C4's `is true` followed by `Fatal error` parsed to
    `proved` -- and reporting the fragment would put a crashed run in the
    false-"proved" class. It is `EngineOutputError`, carrying the transcript
    verbatim, so the absorb arm can record what the engine actually said."""
    transcript = f"{spec_line}\nFatal error: out of memory\n"
    _canned_engine(monkeypatch, 1, transcript)

    with pytest.raises(EngineOutputError) as caught:
        await run_property(a_script_model(PROBE_MODEL), "AG probe_ok")

    assert "exited 1" in str(caught.value)
    assert verdict in str(caught.value)
    assert caught.value.output == transcript


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("spec_line", "verdict"),
    [
        ("-- specification AG probe_ok  is true", "proved"),
        ("-- specification AG probe_ok  is false", "refuted"),
    ],
)
async def test_the_same_transcript_at_exit_zero_keeps_its_verdict(
    data_root: Path,
    monkeypatch: pytest.MonkeyPatch,
    spec_line: str,
    verdict: str,
) -> None:
    """The control half: the refusal above reads the exit code, never the
    fatal-looking text. The identical transcripts at exit 0 parse to their
    verdicts exactly as `0109` decision 6c's measured run did -- BOTH of
    them, so no rearrangement of the check can grow to refuse an ordinary
    exit-0 refutation without failing here, with no live binary involved."""
    _canned_engine(
        monkeypatch, 0, f"{spec_line}\nFatal error: out of memory\n"
    )

    outcome = await run_property(a_script_model(PROBE_MODEL), "AG probe_ok")

    assert outcome.verdict == verdict


@pytest.mark.anyio
async def test_an_engine_refusal_keeps_unverifiable_at_its_ordinary_nonzero_exit(
    data_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The exemption, pinned so the check cannot widen: `unverifiable` is the
    engine refusing the question, a non-zero exit is that refusal's ordinary
    companion, and the refusal is already the answer -- the live-binary route
    test reaches `undefined identifier` exactly this way and its item must
    stay `unverifiable`, never become an absorbed failure."""
    _canned_engine(
        monkeypatch,
        1,
        'file.smv:1: undefined identifier \'probe_ok\'\n',
    )

    outcome = await run_property(a_script_model(PROBE_MODEL), "AG probe_ok")

    assert outcome.verdict == "unverifiable"
    assert "probe_ok" in outcome.reason


# --------------------------------------------------------------------------
# The module's public surface (`P14-F` D-1)
# --------------------------------------------------------------------------


def test_the_public_surface_is_d1s_five_names_plus_the_one_named_addition() -> None:
    """`P14-F` D-1 fixes the surface *"so that adding to it is a visible decision
    rather than a drift"*. One name was added and this is where it is visible:
    `models_for_claims`, because D-2 places the span-to-member walk in this
    module and `verify_task` has to reach it.

    `models_directory` is exempt for the reason `store.py`'s `report_path` is:
    it is where this module keeps its files, not part of the runner's API.
    """
    assert engine.__all__ == [
        "EngineOutcome",
        "EngineUnavailable",
        "EngineOutputError",
        "run_property",
        "parse_output",
        "models_for_claims",
    ]
    defined = {
        name
        for name, value in vars(engine).items()
        if not name.startswith("_")
        and getattr(value, "__module__", None) == engine.__name__
    }
    assert defined == set(engine.__all__) | {"models_directory"}


# --------------------------------------------------------------------------
# D-2 -- a requirement reaches a POU through the claim it already carries
# --------------------------------------------------------------------------


def a_requirement(
    req_id: str, formal_property: str | None, kind: RequirementKind
) -> Requirement:
    return Requirement(
        id=req_id,
        text="a requirement",
        kind=kind,
        source="test",
        formalizable=True,
        formal_property=formal_property,
    )


def a_claim(req_id: str, file: str, start_line: int) -> ResolvedClaim:
    return ResolvedClaim(
        req_id=req_id,
        status="pass",
        notes="",
        file=file,
        span=Span(
            start_line=start_line, start_col=0, end_line=start_line, end_col=1
        ),
        snippet="x",
    )


def pump_model(formal_property: str) -> SmvModel:
    """`FB_Pump` translated from its committed container, property and all."""
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    lines = result.extracted_text.splitlines()
    blocks: list[tuple[str, str, str, int]] = []
    members: dict[str, dict[str, str]] = {}
    for block in result.line_map.blocks:
        start = block.extracted_start_line - 1
        text = "\n".join(lines[start : start + block.extracted_line_count])
        blocks.append(
            (
                block.member_path,
                block.block_kind.value,
                text,
                block.extracted_start_line,
            )
        )
        members.setdefault(
            block.member_path, {"declaration": "", "implementation": ""}
        )[block.block_kind.value] = text
    units = [
        (name, kinds["declaration"], kinds["implementation"])
        for name, kinds in members.items()
    ]
    return translate_pou(
        "FB_Pump",
        blocks,
        environment=build_environment(units),
        units=units,
        properties=(formal_property,),
    )


def pump_implementation_line() -> int:
    """A container line inside `FB_Pump`'s own implementation block."""
    result = unwrap(FB_PUMP)
    assert result.line_map is not None
    for block in result.line_map.blocks:
        if block.member_path == "FB_Pump" and block.block_kind.value == "implementation":
            return block.container_start_line + 1
    raise AssertionError("FB_Pump has no implementation block")


def test_models_for_claims_reaches_the_pou_through_the_claims_own_span() -> None:
    """`P14-F` D-2. Nothing on a `Requirement` says which POU it is about; the
    claim's `file` and `span` are computed by the tool (`0096`), and the line map
    turns a container line into the member that owns it. The POU is that member
    path's first segment."""
    stored = "testdata/st/FB_Pump.TcPOU"
    models = models_for_claims(
        (a_claim("REQ-001", stored, pump_implementation_line()),),
        (a_requirement("REQ-001", "AG bRunning", RequirementKind.SAFETY),),
        containers={stored: FB_PUMP},
    )
    assert set(models) == {"REQ-001"}
    assert models["REQ-001"].pou == "FB_Pump"
    assert "SPEC AG bRunning" in models["REQ-001"].text


def test_models_for_claims_skips_a_requirement_carrying_no_formal_property() -> None:
    """Nothing was asked, so nothing is modelled and nothing is reported --
    `0109` decision 6b's first bullet, before the engine is even involved."""
    stored = "testdata/st/FB_Pump.TcPOU"
    assert (
        models_for_claims(
            (a_claim("REQ-001", stored, pump_implementation_line()),),
            (a_requirement("REQ-001", None, RequirementKind.SAFETY),),
            containers={stored: FB_PUMP},
        )
        == {}
    )


def test_models_for_claims_takes_the_timer_mode_from_the_requirements_kind() -> None:
    """`0107` decision 2, through `timer_mode_for`: a `timing` requirement is
    proved against the bounded clock and everything else against the
    abstraction. Two requirements against one POU may therefore need two
    different models, which is the second reason `P14-F` D-3 refuses to batch."""
    stored = "testdata/st/FB_Pump.TcPOU"
    line = pump_implementation_line()
    modes: dict[RequirementKind, str] = {}
    for kind in (RequirementKind.SAFETY, RequirementKind.TIMING):
        models = models_for_claims(
            (a_claim("REQ-001", stored, line),),
            (a_requirement("REQ-001", "AG bRunning", kind),),
            containers={stored: FB_PUMP},
        )
        modes[kind] = models["REQ-001"].text
    assert modes[RequirementKind.SAFETY] != modes[RequirementKind.TIMING]
    assert "TON_abs" in modes[RequirementKind.SAFETY]
    assert "scan" in modes[RequirementKind.TIMING].lower()


# --------------------------------------------------------------------------
# `0123` decision 1 -- the property's own qualified path picks the model
# --------------------------------------------------------------------------


def corpus_containers() -> dict[str, Path]:
    """Every corpus container, keyed the way `verify_task` keys them."""
    return {
        path.relative_to(REPO_ROOT).as_posix(): path
        for path in sorted(CORPUS.rglob("*"))
        if path.suffix.lower() in (".tcpou", ".tcdut", ".tcgvl")
    }


def implementation_line(source: Path, member: str) -> int:
    """A container line inside `member`'s implementation block in `source`."""
    result = unwrap(source)
    assert result.line_map is not None
    for block in result.line_map.blocks:
        if (
            block.member_path == member
            and block.block_kind.value == "implementation"
        ):
            return block.container_start_line + 1
    raise AssertionError(f"{member} has no implementation block in {source}")


#: The `0119` decision 1 shape, semantics-free: a tautology over the exact
#: qualified path REQ-003 posed, so the verdict depends only on the path
#: resolving -- never on what `FB_Sequencer` happens to do.
LABELLER_TAUTOLOGY = (
    "AG (PRG_Labeller.fbEdgeLatch.bIn | !PRG_Labeller.fbEdgeLatch.bIn)"
)

EDGELATCH_STORED = (
    "testdata/project/PlantLine/PlantLine_PLC/POUs/Control/FB_EdgeLatch.TcPOU"
)


def test_a_qualified_path_roots_the_model_where_the_property_points() -> None:
    """`0119` decision 1's defect, `0123` decision 1's rule. The claim's quote
    landed in `FB_EdgeLatch` -- exactly the drill's REQ-003 -- and the model is
    still built of `PRG_Labeller`, because that is the POU the property's own
    qualified path names. The instance path then resolves inside it, so the
    SPEC line reaches the engine in the model's own names instead of arriving
    unresolved and coming back `unverifiable`."""
    containers = corpus_containers()
    line = implementation_line(containers[EDGELATCH_STORED], "FB_EdgeLatch")
    models = models_for_claims(
        (a_claim("REQ-003", EDGELATCH_STORED, line),),
        (a_requirement("REQ-003", LABELLER_TAUTOLOGY, RequirementKind.SAFETY),),
        containers=containers,
    )
    assert models["REQ-003"].pou == "PRG_Labeller"
    assert "SPEC AG (fbEdgeLatch_bIn | !fbEdgeLatch_bIn)" in models["REQ-003"].text


def test_the_selected_model_is_the_same_wherever_the_quote_landed() -> None:
    """The P15F-06 half: model selection is a function of the stored property,
    so two runs whose agent quoted evidence in two different POUs build
    byte-identical models for the same requirement."""
    containers = corpus_containers()
    texts = []
    for stored, member in (
        (EDGELATCH_STORED, "FB_EdgeLatch"),
        (
            "testdata/project/PlantLine/PlantLine_PLC/POUs/Stations/PRG_Labeller.TcPOU",
            "PRG_Labeller",
        ),
    ):
        models = models_for_claims(
            (a_claim("REQ-003", stored,
                     implementation_line(containers[stored], member)),),
            (a_requirement("REQ-003", LABELLER_TAUTOLOGY,
                           RequirementKind.SAFETY),),
            containers=containers,
        )
        texts.append(models["REQ-003"].text)
    assert texts[0] == texts[1]


def test_a_declaration_only_head_never_roots_the_model() -> None:
    """`0123` decision 1's measured bound: `GVL_Plant` sits in the block index
    exactly like a POU, and rooting the model at a variable list would break
    the prompt's own canonical example. The claim-POU fallback stands, and the
    canonical example then resolves in full against it -- the GVL reference
    through step 2 and the local instance reference through step 3, which is
    X2's "the prompt and the resolver agree" in one assertion."""
    containers = corpus_containers()
    stored = (
        "testdata/project/PlantLine/PlantLine_PLC/POUs/Devices/FB_Conveyor.TcPOU"
    )
    canonical = "AG (GVL_Plant.bEStopActive -> !fbVfd.bEnable)"
    models = models_for_claims(
        (a_claim("REQ-004", stored,
                 implementation_line(containers[stored], "FB_Conveyor")),),
        (a_requirement("REQ-004", canonical, RequirementKind.SAFETY),),
        containers=containers,
    )
    assert models["REQ-004"].pou == "FB_Conveyor"
    assert (
        "SPEC AG (GVL_Plant_bEStopActive -> !fbVfd_bEnable)"
        in models["REQ-004"].text
    )


def test_a_property_naming_two_roots_falls_back_to_the_claim_pou() -> None:
    """`0123` decision 1 step 4: a single-rooted translator cannot model two
    POUs, so a cross-POU property falls back to the claim's POU rather than
    guessing a winner -- and the unresolved half then reaches the engine and
    comes back `unverifiable` with the model named, visibly."""
    containers = corpus_containers()
    line = implementation_line(containers[EDGELATCH_STORED], "FB_EdgeLatch")
    crossing = (
        "AG (PRG_Labeller.fbEdgeLatch.bIn -> !FB_Vfd.bEnable)"
    )
    models = models_for_claims(
        (a_claim("REQ-005", EDGELATCH_STORED, line),),
        (a_requirement("REQ-005", crossing, RequirementKind.SAFETY),),
        containers=containers,
    )
    assert models["REQ-005"].pou == "FB_EdgeLatch"


# --------------------------------------------------------------------------
# `0169` decision 7 -- a property that names its own root is always posed
# --------------------------------------------------------------------------


def test_a_property_that_names_its_own_root_is_posed_with_no_claim() -> None:
    """`P16M8-07`, `0161` decision 13 (answer 12), `0169` decision 7. The
    walk was over the claims, so a requirement whose property nominated its
    own POU and for which the agent produced no claim was never posed --
    `0109` decision 6b's "nothing could be asked" applied to a property that
    determines its own model. Probe I's three shapes: no claim at all, and a
    claim for a different requirement only, both pose it now; a claim for it
    still does."""
    containers = corpus_containers()
    requirement = a_requirement("REQ-Z", LABELLER_TAUTOLOGY, RequirementKind.SAFETY)
    line = implementation_line(containers[EDGELATCH_STORED], "FB_EdgeLatch")
    other = a_claim("REQ-OTHER", EDGELATCH_STORED, line)
    for claims in ((), (other,), (a_claim("REQ-Z", EDGELATCH_STORED, line),)):
        models = models_for_claims(claims, (requirement,), containers=containers)
        assert sorted(models) == ["REQ-Z"], claims
        assert models["REQ-Z"].pou == "PRG_Labeller", claims
        assert "SPEC AG (fbEdgeLatch_bIn | !fbEdgeLatch_bIn)" in models["REQ-Z"].text


def test_a_property_with_no_root_and_no_claim_is_still_not_posed() -> None:
    """The one case `0109` decision 6b still covers: a property naming no
    root reaches a POU only through a claim, and with none there is nothing
    to build the model of."""
    containers = corpus_containers()
    requirement = a_requirement("REQ-Y", "AG (bIn | !bIn)", RequirementKind.SAFETY)
    assert models_for_claims((), (requirement,), containers=containers) == {}
    line = implementation_line(containers[EDGELATCH_STORED], "FB_EdgeLatch")
    other = a_claim("REQ-OTHER", EDGELATCH_STORED, line)
    assert models_for_claims((other,), (requirement,), containers=containers) == {}


# --------------------------------------------------------------------------
# The real engine: the pinned binary, resolved the way the product resolves it
# --------------------------------------------------------------------------


def corpus_units() -> list[tuple[str, str, str]]:
    """Every unit in the `PlantLine` corpus, as `build_environment` takes them."""
    units: list[tuple[str, str, str]] = []
    for path in sorted(CORPUS.rglob("*")):
        if path.suffix.lower() not in (".tcpou", ".tcdut", ".tcgvl"):
            continue
        result = unwrap(path)
        if result.line_map is None:
            continue
        lines = result.extracted_text.splitlines()
        members: dict[str, dict[str, str]] = {}
        for block in result.line_map.blocks:
            start = block.extracted_start_line - 1
            members.setdefault(
                block.member_path, {"declaration": "", "implementation": ""}
            )[block.block_kind.value] = "\n".join(
                lines[start : start + block.extracted_line_count]
            )
        units.extend(
            (name, kinds["declaration"], kinds["implementation"])
            for name, kinds in members.items()
        )
    return units


def defect_model(
    formal_property: str, *, timer_mode: TimerMode = "abstract"
) -> SmvModel:
    """`FB_Conveyor` as the conveyor defect writes it, in the corpus's context.

    The defective body is substituted for the corpus one, exactly as the apply
    gate substitutes a produced container for the project's own file, so the
    model is of the code under change with every callee still resolvable.
    """
    declaration = (DEFECTS / CONVEYOR_DEFECT / "fb_conveyor_decl.st").read_text(
        encoding="utf-8"
    )
    implementation = (DEFECTS / CONVEYOR_DEFECT / "fb_conveyor_impl.st").read_text(
        encoding="utf-8"
    )
    units = [unit for unit in corpus_units() if unit[0] != "FB_Conveyor"]
    units.append(("FB_Conveyor", declaration, implementation))
    environment: TypeEnvironment = build_environment(units)
    return translate_pou(
        "FB_Conveyor",
        [
            ("FB_Conveyor", "declaration", declaration, 1),
            ("FB_Conveyor", "implementation", implementation, 1),
        ],
        environment=environment,
        units=units,
        properties=(formal_property,),
        timer_mode=timer_mode,
    )


#: `DEF-60`'s bounded backoff: five attempts, 0.1 s doubling toward 1.6 s, so
#: the worst case waits ~1.5 s and then raises the real error. AV/indexer
#: contention on a freshly written executable clears in well under a second;
#: anything that survives five attempts is a genuine filesystem fault and must
#: stay loud -- a swallowed retry would convert it into a slow pass.
_ENGINE_WRITE_ATTEMPTS = 5
_ENGINE_WRITE_FIRST_BACKOFF_SECONDS = 0.1


def _retry_engine_write(
    write: Callable[[], object],
    *,
    sleep: Callable[[float], object] = time.sleep,
) -> None:
    """Run one write against an engine copy, retrying `PermissionError`.

    `DEF-60`: on Windows, a virus scanner or the search indexer reading a
    freshly written `.exe` holds it briefly, and a write that loses that race
    fails with `PermissionError: [Errno 13]` -- intermittently, and only here,
    where the suite rewrites a real executable in place. The retry is bounded
    and re-raises, never swallows: after the last attempt the real error
    propagates, and only `PermissionError` -- the `DEF-60` shape -- is retried
    at all. `sleep` is injectable so the pin below can assert the schedule
    without paying it in wall time.
    """
    delay = _ENGINE_WRITE_FIRST_BACKOFF_SECONDS
    for attempt in range(_ENGINE_WRITE_ATTEMPTS):
        try:
            write()
            return
        except PermissionError:
            if attempt == _ENGINE_WRITE_ATTEMPTS - 1:
                raise
            sleep(delay)
            delay *= 2


def _copy_engine_into(root: Path) -> None:
    """One engine copy under `root/bin`, through the `DEF-60` retry."""
    (root / "bin").mkdir()
    _retry_engine_write(
        lambda: shutil.copy2(VENDORED_ENGINE, root / "bin" / "NuSMV.exe")
    )


@pytest.fixture(scope="module")
def pinned_engine_root(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    """The pinned engine where `resolve_external_binary` looks for it.

    The data-root cache is the **one** step of the resolve seam that is digest
    checked (`0070` decision 2), so placing the binary here and letting the
    product find it exercises the pin rather than bypassing it: a file whose
    SHA-256 did not match `PINNED_ASSETS["NuSMV"]` would simply not resolve and
    every test below would report the engine absent.

    Module-scoped on purpose, and `DEF-60` is why that stays: the binary is
    ~7 MB and every fresh copy is a fresh scan target for the AV/indexer
    contention the register names. The tests that only *run* the engine share
    this one copy; the one test that *writes* the binary gets its own
    function-scoped copy (`tamper_engine`) so a lost race can never leave the
    shared copy tampered for the rest of the module.
    """
    root = tmp_path_factory.mktemp("engine-data")
    _copy_engine_into(root)
    yield root


@pytest.fixture
def pinned_engine(
    pinned_engine_root: Path, monkeypatch: pytest.MonkeyPatch
) -> Path:
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(pinned_engine_root))
    return pinned_engine_root


@pytest.fixture
def tamper_engine(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A function-scoped engine copy for the one test that rewrites it.

    `DEF-60`'s fix, exactly as the register's owner line names it: the tamper
    test mutates the binary it resolves, so it tampers a private copy rather
    than the module-scoped one every other engine test runs. The redirect goes
    through `monkeypatch.setenv`, so it is scoped to the test and resolution
    still travels the real `resolve_engine_binary` seam.
    """
    _copy_engine_into(tmp_path)
    monkeypatch.setenv("AUTOMATIONAI_DATA_DIR", str(tmp_path))
    return tmp_path


def test_the_engine_write_retry_is_bounded_and_reraises() -> None:
    """The `DEF-60` retry pinned at runtime, not by provoking a scanner.

    The live trigger is nondeterministic AV/indexer contention that no CI leg
    can produce on demand, so the pin injects the identical `PermissionError`
    instead (the `DEF-59` precedent: never a skip). Three claims: a fault that
    clears mid-budget is retried through to success on the recorded backoff
    schedule, a fault that outlives the budget re-raises after the whole
    schedule -- the retry must never convert a real filesystem fault into a
    slow pass -- and a fault that is not the `DEF-60` shape propagates on the
    first attempt with no retry at all. The schedule is asserted through the
    injected `sleep`, because the backoff is the load-bearing half of the fix:
    five zero-delay retries would lose every race the register describes.
    """
    attempts: list[int] = []
    cleared_sleeps: list[float] = []

    def clears_on_third() -> None:
        attempts.append(1)
        if len(attempts) < 3:
            raise PermissionError(13, "held by a scanner")

    _retry_engine_write(clears_on_third, sleep=cleared_sleeps.append)
    assert len(attempts) == 3
    assert cleared_sleeps == [0.1, 0.2]

    persistent: list[int] = []
    exhausted_sleeps: list[float] = []

    def never_clears() -> None:
        persistent.append(1)
        raise PermissionError(13, "a genuine fault, not contention")

    with pytest.raises(PermissionError):
        _retry_engine_write(never_clears, sleep=exhausted_sleeps.append)
    assert len(persistent) == _ENGINE_WRITE_ATTEMPTS
    assert exhausted_sleeps == [0.1, 0.2, 0.4, 0.8]

    other_faults: list[int] = []
    other_sleeps: list[float] = []

    def not_the_def60_shape() -> None:
        other_faults.append(1)
        raise OSError(22, "EINVAL, not contention; must not be retried")

    with pytest.raises(OSError):
        _retry_engine_write(not_the_def60_shape, sleep=other_sleeps.append)
    assert len(other_faults) == 1
    assert other_sleeps == []


@windows_engine
def test_the_engine_resolves_only_through_the_pinned_digest(
    tamper_engine: Path,
) -> None:
    """The seam admits the copy because its digest matches the pin, and refuses
    it the moment a byte changes -- `0070` decision 2's *"a swap after
    `ensure_asset` ran must not win"*, asserted at this block's own caller.

    Runs against its own function-scoped copy (`DEF-60`): the writes below are
    the only ones the suite makes to an executable, and both go through the
    bounded `PermissionError` retry.
    """
    from backend.app.verification.engine_binary import resolve_engine_binary

    resolved = resolve_engine_binary()
    assert resolved is not None
    assert Path(resolved).parent == tamper_engine / "bin"

    tampered = tamper_engine / "bin" / "NuSMV.exe"
    original = tampered.read_bytes()
    try:
        _retry_engine_write(lambda: tampered.write_bytes(original + b"\x00"))
        assert resolve_engine_binary() is None
    finally:
        _retry_engine_write(lambda: tampered.write_bytes(original))


@windows_engine
@pytest.mark.anyio
async def test_the_engine_refutes_a_real_property_and_names_the_symbols(
    pinned_engine: Path,
) -> None:
    """**The engine really ran.** `FB_Conveyor` under the conveyor defect puts a
    two-second trip delay in front of the interlock, so an E-stop no longer takes
    the VFD down on the same scan. The refuting run comes back in the engineer's
    own ST symbol names, and every state carries the whole valuation."""
    outcome = await run_property(defect_model(ESTOP_PROPERTY), ESTOP_PROPERTY)
    assert outcome.verdict == "refuted"
    assert outcome.engine.startswith("NuSMV")
    assert outcome.property == ESTOP_PROPERTY
    assert len(outcome.states) >= 2
    assert len({len(state) for state in outcome.states}) == 1
    symbols = {symbol for symbol, _ in outcome.states[0]}
    assert "GVL_Plant.bEStopActive" in symbols
    assert "FB_Conveyor.fbVfd.bEnable" in symbols
    assert "FB_Conveyor.tonTripDelay.Q" in symbols
    assert dict(outcome.states[0])["FB_Conveyor.fbVfd.bEnable"] == "FALSE"
    assert dict(outcome.states[-1])["GVL_Plant.bEStopActive"] == "TRUE"
    assert dict(outcome.states[-1])["FB_Conveyor.fbVfd.bEnable"] == "TRUE"


@windows_engine
@pytest.mark.anyio
async def test_the_engine_proves_the_same_property_against_the_corpus_code(
    pinned_engine: Path,
) -> None:
    """The same property, the same engine, the code without the defect: proved.
    Without this the refutation above would be evidence that the runner reports
    `refuted`, not that it reports what the engine found."""
    units = corpus_units()
    blocks: list[tuple[str, str, str, int]] = []
    for path in sorted(CORPUS.rglob("FB_Conveyor.TcPOU")):
        result = unwrap(path)
        assert result.line_map is not None
        lines = result.extracted_text.splitlines()
        for block in result.line_map.blocks:
            start = block.extracted_start_line - 1
            blocks.append(
                (
                    block.member_path,
                    block.block_kind.value,
                    "\n".join(lines[start : start + block.extracted_line_count]),
                    block.extracted_start_line,
                )
            )
    model = translate_pou(
        "FB_Conveyor",
        blocks,
        environment=build_environment(units),
        units=units,
        properties=(ESTOP_PROPERTY,),
    )
    outcome = await run_property(model, ESTOP_PROPERTY)
    assert outcome.verdict == "proved"
    assert outcome.states == ()


@windows_engine
@pytest.mark.anyio
async def test_a_property_the_model_cannot_represent_is_unverifiable(
    pinned_engine: Path,
) -> None:
    """**`unverifiable`, in section 9.2's own sense.** `rSpeed : REAL;` is
    outside the defined verifiable subset, so the model does not declare it and
    the engine answers `undefined identifier 'rSpeed'`. The reason names the
    construct and the **classifier's own** word for why it is out, rather than a
    rewording of it -- section 9.2's *reported, never silently skipped*."""
    outcome = await run_property(defect_model(REAL_PROPERTY), REAL_PROPERTY)
    assert outcome.verdict == "unverifiable"
    assert outcome.states == ()
    assert "rSpeed" in outcome.reason
    assert "rSpeed : REAL;" in outcome.reason
    assert "reason: real" in outcome.reason


@windows_engine
@pytest.mark.anyio
async def test_the_run_leaves_no_model_behind_after_a_real_engine_run(
    pinned_engine: Path,
) -> None:
    """D-4 again, on the arm that actually ships."""
    await run_property(defect_model(ESTOP_PROPERTY), ESTOP_PROPERTY)
    assert list(engine.models_directory().iterdir()) == []


@windows_engine
@pytest.mark.anyio
async def test_a_qualified_path_property_reaches_a_verdict_not_unverifiable(
    pinned_engine: Path,
) -> None:
    """P14R-A's X1, end to end against the real binary. The `0119` decision 1
    shape -- a property naming `PRG_Labeller.fbEdgeLatch.bIn` while the claim's
    quote landed in `FB_EdgeLatch` -- resolves against the model the property
    names and the engine returns a **verdict**: the tautology proves and its
    negation refutes, where the shipped 3.0.0 selection answered
    `unverifiable` for both and superseded a correct agent verdict."""
    containers = corpus_containers()
    line = implementation_line(containers[EDGELATCH_STORED], "FB_EdgeLatch")
    contradiction = (
        "AG (PRG_Labeller.fbEdgeLatch.bIn & !PRG_Labeller.fbEdgeLatch.bIn)"
    )
    models = models_for_claims(
        (
            a_claim("REQ-T", EDGELATCH_STORED, line),
            a_claim("REQ-C", EDGELATCH_STORED, line),
        ),
        (
            a_requirement("REQ-T", LABELLER_TAUTOLOGY, RequirementKind.SAFETY),
            a_requirement("REQ-C", contradiction, RequirementKind.SAFETY),
        ),
        containers=containers,
    )
    proved = await run_property(models["REQ-T"], LABELLER_TAUTOLOGY)
    assert proved.verdict == "proved"
    refuted = await run_property(models["REQ-C"], contradiction)
    assert refuted.verdict == "refuted"


# --------------------------------------------------------------------------
# P14-G / E7 -- the three-step ST-to-SMV resolution
#
# `0113` decision 6. A property is stored in the engineer's ST symbol names and
# consumed in the engine's. The rewrite lives HERE, in the module that already
# holds both the model and the map; `translate_pou`'s verbatim emission of
# `properties` does not move, and the last test below is what fails if it did.
# --------------------------------------------------------------------------


def test_resolution_step_1_keeps_an_identifier_that_is_already_an_smv_name() -> None:
    """`bStart` and `bRunning` are `smv_name`s in `FB_Pump`'s map, so they are
    kept exactly. This is the step that keeps every property written against
    the model's own names working unchanged -- including
    `PROPERTY_THE_CODE_REFUTES`, which is `P14-F`'s and is an exit criterion.
    """
    model = pump_model("AG TRUE")
    assert (
        engine._resolve_property(model, "AG (bStart -> bRunning)")
        == "AG (bStart -> bRunning)"
    )


def test_resolution_step_2_rewrites_an_identifier_that_is_an_st_symbol() -> None:
    """The engineer writes `FB_Pump.bStart`; the engine is given `bStart`.

    This is the step `0113` decision 3 buys: the property is stored in names a
    person can review, and translated at the moment it is checked.
    """
    model = pump_model("AG TRUE")
    assert (
        engine._resolve_property(model, "AG (FB_Pump.bStart -> FB_Pump.bRunning)")
        == "AG (bStart -> bRunning)"
    )


def test_resolution_step_3_leaves_an_identifier_the_map_does_not_carry() -> None:
    """**The load-bearing step.** A name in neither direction of the map is
    left exactly as written, so the engine refuses it as it does today and the
    item arrives as `unverifiable` through `P14-F`'s existing path.

    `PROPERTY_OUTSIDE_THE_SUBSET` is this case: `rSetpoint : REAL;` is outside
    the defined subset, the model never declares it, and NuSMV answers
    *undefined identifier*. Any resolution that refused here, or that demanded
    fully-qualified ST symbols, would change that verdict.
    """
    model = pump_model("AG TRUE")
    assert (
        engine._resolve_property(model, "AG (rSetpoint = 0)") == "AG (rSetpoint = 0)"
    )
    # The modalities are identifiers to the tokeniser and are deliberately not
    # special-cased: they are in neither direction of the map, so step 3 leaves
    # them alone. A keyword list here would be a second home for the grammar.
    assert engine._resolve_property(model, "AG AF EX bStart") == "AG AF EX bStart"


def conveyor_model() -> SmvModel:
    """`FB_Conveyor` translated from the corpus, no property posed."""
    containers = corpus_containers()
    blocks: list[tuple[str, str, str, int]] = []
    for stored, source in containers.items():
        result = unwrap(source)
        if result.line_map is None:
            continue
        lines = result.extracted_text.splitlines()
        for block in result.line_map.blocks:
            if block.member_path.split(".")[0] != "FB_Conveyor":
                continue
            start = block.extracted_start_line - 1
            blocks.append(
                (
                    block.member_path,
                    block.block_kind.value,
                    "\n".join(lines[start : start + block.extracted_line_count]),
                    block.extracted_start_line,
                )
            )
    units = corpus_units()
    return translate_pou(
        "FB_Conveyor", blocks, environment=build_environment(units), units=units
    )


def test_resolution_accepts_the_model_roots_own_local_spelling() -> None:
    """`0123` decision 2's step 3, and P15F-05's fix: the spelling
    `formalize.md` itself teaches (`fbVfd.bEnable`, the shown ST's local
    spelling) resolves when the model root is the POU that declares it. The
    map spells the row root-qualified (`FB_Conveyor.fbVfd.bEnable`), so the
    three spellings of the one location -- SMV, POU-qualified, local -- all
    resolve to the same name, which is what makes the property language ONE
    language. This is also P15E-08's call-argument row: `fbVfd` is an
    out-of-subset callee and `bEnable` its labelled bool actual."""
    model = conveyor_model()
    for spelling in (
        "AG (fbVfd_bEnable)",
        "AG (FB_Conveyor.fbVfd.bEnable)",
        "AG (fbVfd.bEnable)",
    ):
        assert engine._resolve_property(model, spelling) == "AG (fbVfd_bEnable)"


def test_the_local_spelling_arm_cannot_reach_an_out_of_subset_row() -> None:
    """Step 3 goes through `smv_name_for`, so its two never-returned row kinds
    -- mid-scan intermediates and over-approximations -- stay unreachable.
    `rSpeed : REAL;` is out of the subset: the local spelling passes through
    unchanged and the engine still refuses it by name, exactly as before."""
    model = conveyor_model()
    assert engine._resolve_property(model, REAL_PROPERTY) == REAL_PROPERTY


def test_resolution_tokenises_longest_dotted_path_first() -> None:
    """`FB_Pump.tonRun` and `FB_Pump.tonRun.Q` are **both** in the map, and the
    second is not the first plus a suffix: the timer is an SMV submodule, so
    `tonRun.Q` keeps a **real dot** while `tonRun` does not.

    A tokeniser that reached `FB_Pump.tonRun` first inside
    `FB_Pump.tonRun.Q` would emit `tonRun.Q` by accident here and something
    wrong everywhere the two names differ -- `SymbolMapping`'s own docstring
    makes this point about `tonTripDelay` and `tonTripDelay.Q`.
    """
    model = pump_model("AG TRUE")
    assert engine._resolve_property(model, "AG FB_Pump.tonRun.Q") == "AG tonRun.Q"
    assert engine._resolve_property(model, "AG FB_Pump.tonRun") == "AG tonRun"
    # `tonRun` is called in both arms of `FB_Pump`'s IF, so its `.IN` is the
    # disjunction of the two call sites (`0169` decision 2).
    assert (
        engine._resolve_property(
            model, "AG (FB_Pump.tonRun.Q -> FB_Pump.tonRun.IN)"
        )
        == "AG (tonRun.Q -> tonRun_trig_all)"
    )


def test_resolution_reaches_the_model_through_models_for_claims() -> None:
    """End to end through the double translation (D-6): once with no property
    to obtain the map, then again with the resolved text.

    The stored property names the POU-qualified symbol and the emitted model
    carries the engine's own name, which is the whole chain in one assertion.
    """
    stored = "testdata/st/FB_Pump.TcPOU"
    models = models_for_claims(
        (a_claim("REQ-001", stored, pump_implementation_line()),),
        (
            a_requirement(
                "REQ-001", "AG (FB_Pump.bStart -> FB_Pump.bRunning)",
                RequirementKind.SAFETY,
            ),
        ),
        containers={stored: FB_PUMP},
    )
    text = models["REQ-001"].text
    assert "SPEC AG (bStart -> bRunning)" in text
    assert "FB_Pump.bStart" not in text.split("SPEC", 1)[1]


def test_resolution_did_not_move_into_the_translator() -> None:
    """`translate_pou` still emits `properties` **verbatim** -- `P14-D`'s D-10
    contract, which `0113` decision 6 explicitly leaves in place.

    Asserted against `smv.py`'s own behaviour rather than by reading
    `engine.py`: an ST-named property handed straight to the translator comes
    out unrewritten, because the translator knows nothing about this. If a
    later session moved the rewrite inside `smv.py` to save the second
    translation, this is the test that fails.
    """
    model = pump_model("AG (FB_Pump.bStart -> FB_Pump.bRunning)")
    assert "SPEC AG (FB_Pump.bStart -> FB_Pump.bRunning)" in model.text
