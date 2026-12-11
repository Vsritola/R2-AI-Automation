"""Record/replay, and the guarantees that make a committed golden set possible.

Block `P13-C`, decision `0091` decisions 3, 4 and 6. This is the test that puts
the harness under the **existing** `pytest backend/tests` gate: no CI change, no
live call, and no credential read. It is the mechanism `0081` decision 5's
committed golden half will run at `P13-D`.

Three properties are pinned here, and each one is pinned because losing it
quietly is plausible:

1. **A recorded run replays to a byte-identical scorecard.** Without this the
   harness measures nothing reproducible.
2. **A replay whose key is absent RAISES.** It never falls back to a live call.
   A replay that silently pays turns a reproducibility tool into an unmetered
   spend, on the path CI runs.
3. **The harness writes nothing under `AUTOMATIONAI_DATA_DIR`.** `0038`
   decision 4 deferred that directory's retention rule with three producers
   named; this block must not become a fourth.
"""

import ast
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

from backend.app.context.sources import build_prompt_payload
from backend.app.rule_library import DEFAULT_RULE_SETS
from backend.app.rule_reader import generate_st_system_prompt
from backend.eval import __main__ as eval_main
from backend.eval.repair import RepairCard
from backend.eval.runner import (
    RunPaths,
    build_store,
    projects_root_env,
    replay_provider_factory,
    replay_stamp,
    run_suite,
    scrub,
)
from backend.eval.scorecard import Scorecard
from backend.eval.task import EvalTask, FailureStage, Stage, load_tasks
from backend.eval.transcript import (
    Transcript,
    TranscriptEntry,
    TranscriptMissError,
    read_transcript,
    transcript_key,
    write_transcript,
)
from backend.eval.verification import VerifyCard

REPO_ROOT = Path(__file__).resolve().parents[2]
EVAL_PKG = REPO_ROOT / "backend" / "eval"
CORPUS = Path("testdata/project")
PROJECTS_ROOT = Path("testdata")

#: A task the *mechanism* tests own, deliberately not one of the five committed
#: ones: this file must keep proving record/replay works even while the baseline
#: task set is being changed.
FIXTURE_TASK = EvalTask.model_validate(
    {
        "id": "fixture-totalizer",
        "project": "PlantLine_PLC",
        "prompt": "Clamp rTotal so it never exceeds 1000.0.",
        "strategy": "connected",
    }
)

#: A reply the real `P2-C` validator accepts, so the runner exercises the real
#: `generate_structured` loop rather than a stub of it.
VALID_REPLY = json.dumps(
    {
        "schema_version": 1,
        "summary": "Clamped the running total.",
        "edits": [
            {
                "member_path": "FB_Totalizer",
                "block_kind": "implementation",
                "code": (
                    "rScaledRate := F_Scale(rRaw := rFlowRate, rRawMin := 0.0,"
                    " rRawMax := 100.0, rEngMin := 0.0, rEngMax := 500.0);\n"
                    "rTotal := rTotal + rScaledRate;\n"
                    "IF rTotal > 1000.0 THEN\n\trTotal := 1000.0;\nEND_IF"
                ),
                "rationale": "The request asked for an upper clamp.",
            }
        ],
        "warnings": [],
    }
)


def assembled_key(task: EvalTask) -> str:
    """The replay key the runner will look up for `task`, computed the same way.

    Built by walking the same assembly path rather than by hardcoding a digest:
    a hardcoded one would go stale silently the first time the corpus or the
    template moved, and would then be pinning nothing.
    """

    async def build() -> str:
        with projects_root_env(PROJECTS_ROOT):
            import tempfile

            with tempfile.TemporaryDirectory(prefix="eval-key-") as scratch:
                store = await build_store(Path(scratch) / "g.db", CORPUS)
                try:
                    payload = build_prompt_payload(
                        store,
                        project=task.project,
                        node_ids=task.node_ids,
                        strategy=task.strategy,
                        budget=task.budget,
                        instructions=generate_st_system_prompt(
                            effective=DEFAULT_RULE_SETS
                        ),
                        prompt=task.prompt,
                    )
                finally:
                    store.close()
        return transcript_key(payload.system, payload.prompt)

    return asyncio.run(build())


@pytest.fixture(scope="module")
def fixture_key() -> str:
    return assembled_key(FIXTURE_TASK)


@pytest.fixture
def recorded(tmp_path: Path, fixture_key: str) -> Path:
    """A transcript directory holding one hand-authored, valid recording."""
    directory = tmp_path / "transcripts"
    write_transcript(
        directory,
        Transcript(
            task_id=FIXTURE_TASK.id,
            provider_kind="anthropic_cli",
            model="claude-opus-5",
            resolved_from={"provider": "constant", "model": "constant"},
            entries=(
                TranscriptEntry(
                    key=fixture_key,
                    system="(captured system prompt)",
                    prompt="(captured user prompt)",
                    reply=VALID_REPLY,
                ),
            ),
        ),
    )
    return directory


def replay(tmp_path: Path, transcripts: Path, task: EvalTask = FIXTURE_TASK):
    """Run one task in replay mode and return its scorecard."""
    paths = RunPaths(
        corpus=CORPUS,
        projects_root=PROJECTS_ROOT,
        scratch=tmp_path / "scratch",
        transcripts=transcripts,
    )
    kind, model, resolved_from = replay_stamp(transcripts, (task,))
    return asyncio.run(
        run_suite(
            (task,),
            paths=paths,
            mode="replay",
            provider_kind=kind,
            model=model,
            resolved_from=resolved_from,
            build_provider=replay_provider_factory(transcripts),
        )
    )


# --- 1. replay is exact ----------------------------------------------------


def test_a_recorded_reply_replays_to_a_pass(tmp_path: Path, recorded: Path) -> None:
    card = replay(tmp_path, recorded)
    row = card.rows[0]
    assert row.failure is None, row.detail
    assert row.reached is Stage.ROUND_TRIP
    assert row.passed is True
    assert row.attempts_used == 1
    assert row.prompt_tokens > 0
    assert row.reply_bytes == len(VALID_REPLY.encode("utf-8"))


def test_a_budget_that_cannot_fit_the_declaration_is_a_harness_error_and_looks_up_nothing(
    tmp_path: Path, recorded: Path
) -> None:
    """`P16M10-01`, `0171` decision 5: `0125` decision 1's rule at the harness's
    generation arm -- the instrument that measures the declaration. A task whose
    budget cannot fit `generate_st.md` scores as `harness_error` (`classify` has
    no case for it, deliberately: the fact is about the harness's configuration,
    not the model), reaches no stage, spends no attempt and counts no prompt
    token, because nothing was sent.

    The no-lookup proof is structural rather than counted: this is REPLAY mode,
    and a runner that reached the provider would look up a key the recorded
    transcript does not hold -- `TranscriptMissError`, which `run_task`
    deliberately does not score and which would escape `run_suite` and fail this
    test from the outside.
    """
    starved = FIXTURE_TASK.model_copy(update={"budget": 1})

    card = replay(tmp_path, recorded, starved)

    row = card.rows[0]
    assert row.passed is False
    assert row.reached is None
    assert row.failure is FailureStage.HARNESS_ERROR
    assert "FixedSectionExcludedError" in row.detail
    assert "agent_instructions" in row.detail
    assert row.attempts_used == 0
    assert row.prompt_tokens == 0


def test_two_replays_produce_byte_identical_canonical_scorecards(
    tmp_path: Path, recorded: Path
) -> None:
    """`E3`, and the reason `canonical_json` exists (`0091` decision 4)."""
    first = replay(tmp_path / "a", recorded)
    second = replay(tmp_path / "b", recorded)
    assert first.canonical_json() == second.canonical_json()


def test_the_replay_header_names_what_produced_the_replies(
    tmp_path: Path, recorded: Path
) -> None:
    """A replay may not stamp itself as its own provider.

    The number belongs to whatever produced the replies, and the header is
    inside the compared projection -- so a replay that stamped `provider_kind`
    as "replay" could never be byte-identical to the run it replays.
    """
    card = replay(tmp_path, recorded)
    assert card.header.provider_kind == "anthropic_cli"
    assert card.header.model == "claude-opus-5"
    assert card.header.mode == "replay"
    assert card.header.resolved_from == {"provider": "constant", "model": "constant"}


def test_mode_and_seconds_are_the_only_fields_left_out_of_the_comparison(
    tmp_path: Path, recorded: Path
) -> None:
    """Guards the carve-out from growing.

    `canonical_json` drops exactly two things, both because they cannot be
    deterministic. If a later change drops a third to make a red test green,
    this fails -- which is the point.
    """
    card = replay(tmp_path, recorded)
    full = json.loads(card.full_json())
    canonical = json.loads(card.canonical_json())

    assert set(full["header"]) - set(canonical["header"]) == {"mode"}
    assert set(full["rows"][0]) - set(canonical["rows"][0]) == {"seconds"}
    assert set(canonical["header"]) - set(full["header"]) == set()


def test_the_prompt_version_is_stamped(tmp_path: Path, recorded: Path) -> None:
    """`0031` decision 6's whole unmet gate: a number names its prompt version."""
    card = replay(tmp_path, recorded)
    assert card.header.prompt_id == "generate_st"
    assert card.header.prompt_version >= 1


# --- 2. a miss raises, and never pays --------------------------------------


def test_a_missing_key_raises_rather_than_scoring_a_failure(
    tmp_path: Path, fixture_key: str
) -> None:
    """`E3`'s second direction.

    A miss is a fact about the harness, never about the model, so it must not
    become a scored row that quietly lowers a pass rate.
    """
    directory = tmp_path / "transcripts"
    write_transcript(
        directory,
        Transcript(
            task_id=FIXTURE_TASK.id,
            provider_kind="anthropic_cli",
            model="claude-opus-5",
            entries=(
                TranscriptEntry(
                    key="0" * 64,
                    system="s",
                    prompt="p",
                    reply=VALID_REPLY,
                ),
            ),
        ),
    )
    with pytest.raises(TranscriptMissError) as caught:
        replay(tmp_path, directory)
    assert fixture_key in str(caught.value)


def code_names(path: Path) -> set[str]:
    """Every identifier and non-docstring literal a module actually *uses*.

    Parsed, not grepped. A text search over these files matches their own
    prose -- every one of them explains in a docstring which names it must not
    reach for, so `"resolve_data_dir" in source` is true of a module that never
    calls it. That is the same shape as grepping an evidence file for a string
    its own explanation contains, and it produced three false failures here
    before this helper existed.

    Comments are invisible to `ast` for free; docstrings are removed explicitly.
    String *literals* are kept, because `os.environ["AUTOMATIONAI_DATA_DIR"]`
    is a real reach for the name.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings = {
        doc
        for node in ast.walk(tree)
        if isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        )
        and (doc := ast.get_docstring(node, clean=False)) is not None
    }

    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, ast.alias):
            names.update(node.name.split("."))
            if node.asname:
                names.add(node.asname)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.update(node.module.split("."))
        elif isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            # Definitions count too: a module that *defines* `resolve_data_dir`
            # locally is reaching for the name just as surely as one that
            # imports it, and shadowing it would make the guard read clean.
            names.add(node.name)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value not in docstrings:
                names.add(node.value)
    return names


def test_the_helper_that_guards_the_others_can_tell_prose_from_code(
    tmp_path: Path,
) -> None:
    """`code_names` is load-bearing for three assertions below, so pin it.

    A helper that returned everything would make those three vacuous in the
    permissive direction; one that returned nothing would make them vacuous in
    the other. Both directions are checked.
    """
    module = tmp_path / "sample.py"
    module.write_text(
        '"""A docstring naming resolve_data_dir, which is prose."""\n'
        "# A comment naming httpx, which is also prose.\n"
        "import json\n"
        "def f(x):\n"
        '    """Mentions AUTOMATIONAI_DATA_DIR in prose only."""\n'
        '    return json.dumps(x["real_literal"])\n',
        encoding="utf-8",
    )
    found = code_names(module)
    assert {"json", "dumps", "real_literal", "f", "x"} <= found
    assert "resolve_data_dir" not in found
    assert "httpx" not in found
    assert "AUTOMATIONAI_DATA_DIR" not in found


def test_the_replay_modules_cannot_reach_a_live_transport() -> None:
    """The structural half of "it never falls back".

    A behavioural test can only prove the fallback is absent from the path it
    exercised. This proves the names are absent from the two modules a replay
    runs through, so a fallback cannot be added without also adding a reference
    that fails here.
    """
    used = (
        code_names(EVAL_PKG / "transcript.py")
        | code_names(EVAL_PKG / "runner.py")
        # `defects.py` joined the replay path at `P13-D`: `runner.py` imports
        # `FixtureProvider` from it, so a live-transport name reached for there
        # would be reached for on every replay too (`0091` decision 3, applied
        # by `0092` decision 5).
        | code_names(EVAL_PKG / "defects.py")
    )
    for name in (
        "AnthropicCliProvider",
        "OpenAICompatibleProvider",
        "resolve_provider",
        "resolve_llm_settings",
        "httpx",
        "subprocess",
        "credentials",
    ):
        assert name not in used, (
            f"{name!r} is reached for on the replay path; a replay must make "
            "no network call, spawn no process and read no configuration"
        )


# --- 3. the data directory is left alone -----------------------------------


def test_the_harness_never_touches_the_products_data_directory() -> None:
    """`E6`. `0038` decision 4's deferral covers three producers, not four."""
    for path in sorted(EVAL_PKG.glob("*.py")):
        used = code_names(path)
        for name in ("AUTOMATIONAI_DATA_DIR", "resolve_data_dir", "APPLY_DIRNAME"):
            assert name not in used, f"{path.name} reaches for {name}"


def test_no_shipped_module_imports_the_harness() -> None:
    """The property `0091` decision 1 rests on, asserted rather than assumed.

    PyInstaller's analysis is import-driven from `backend/app/main.py` with no
    `collect-all` (`P13-C` `F11`), so `backend/eval/` reaches no user machine
    **as long as nothing under `backend/app/` imports it**. That is a one-line
    change away from being false, and this is the line that catches it.
    """
    offenders: list[str] = []
    for path in sorted((REPO_ROOT / "backend" / "app").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            modules: list[str] = []
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules = [node.module]
            if any(module.startswith("backend.eval") for module in modules):
                offenders.append(path.relative_to(REPO_ROOT).as_posix())
    assert offenders == []


# --- 4. the committed baseline still replays -------------------------------


def baseline_tasks(committed: Scorecard) -> tuple[EvalTask, ...]:
    """Exactly the tasks the paid card names, in the order it names them.

    **Written at `P13-D` to supersede a `P13-C` assertion, not to relax one**
    (`0092` decision 8, on the `0043` precedent). The old form loaded *all* of
    `eval/tasks/` and compared the replay against the five-row paid card, so
    the four generation tasks `P13-D` records would have turned it red for a
    reason that says nothing about the baseline.

    Selecting by id is **stricter**, not weaker, in the direction that matters:
    a *deleted* baseline task raises here by name, where the old form would
    merely have compared four rows against five and reported a difference
    without saying which task went missing.

    Raises:
        KeyError: the task set no longer holds a task the paid card scored.
    """
    by_id = {task.id: task for task in load_tasks(REPO_ROOT / "eval" / "tasks")}
    missing = [row.task_id for row in committed.rows if row.task_id not in by_id]
    if missing:
        raise KeyError(
            f"the paid baseline card scores {missing}, which eval/tasks no "
            "longer holds. The card is the measurement; a task it names may "
            "not be deleted without re-recording, which costs live model calls."
        )
    selected = tuple(by_id[row.task_id] for row in committed.rows)
    assert len(selected) == len(committed.rows)
    return selected


def test_the_committed_baseline_replays_to_the_committed_scorecard(
    tmp_path: Path,
) -> None:
    """The golden gate: `E3` and `E7` on the real, paid-for recording.

    This is the assertion `0081` decision 5's committed-and-CI-run golden half
    is built on, and it is the strongest thing in this file -- it replays nine
    real `claude-opus-5` replies through the whole runner and asserts the
    scorecard is canonically identical to the one the live run wrote.

    **When this goes red after a change to the parser, to `testdata/project`,
    or to `backend/prompts/generate_st.md`, it is RIGHT and the harness is
    working.** A stored transcript replays only while the assembled prompt is
    byte-identical, so a red here means the recorded number no longer describes
    what the product would now send. The fix is to **re-record**, which costs
    live model calls and therefore an operator's authorisation -- it is not to
    delete this test, and it is not to loosen the comparison. See the standing
    obligation on `PROGRESS.md`.
    """
    committed = Scorecard.model_validate_json(
        (REPO_ROOT / "eval" / "scorecards" / "baseline-generate-st-v2.3.json").read_text(
            encoding="utf-8"
        )
    )
    tasks = baseline_tasks(committed)
    transcripts = REPO_ROOT / "eval" / "transcripts-v2.3"

    paths = RunPaths(
        corpus=CORPUS,
        projects_root=PROJECTS_ROOT,
        scratch=tmp_path / "scratch",
        transcripts=transcripts,
    )
    kind, model, resolved_from = replay_stamp(transcripts, tasks)
    replayed = asyncio.run(
        run_suite(
            tasks,
            paths=paths,
            mode="replay",
            provider_kind=kind,
            model=model,
            resolved_from=resolved_from,
            build_provider=replay_provider_factory(transcripts),
        )
    )

    assert replayed.canonical_json() == committed.canonical_json()
    assert committed.header.mode == "live", "the committed card is the paid one"
    assert replayed.header.mode == "replay"


def generate_card(name: str) -> Scorecard:
    return Scorecard.model_validate_json(
        (REPO_ROOT / "eval" / "scorecards" / f"{name}.json").read_text(encoding="utf-8")
    )


def golden_card() -> Scorecard:
    return generate_card("golden-generate-st-v2.3")


def test_the_golden_set_replays_to_the_committed_golden_card(tmp_path: Path) -> None:
    """`E9`. All nine tasks, every reply a real recorded one (`0092` decision 7).

    The card is stamped `mode: replay` and that is correct rather than a
    weakening: the five paid `P13-C` replies are not re-spent, and neither are
    the four `P13-D` recorded. Every row here replays bytes a real
    `claude-opus-5` produced.

    Same rule as the baseline test above -- when this goes red after a change
    to the parser, to `testdata/project`, or to `generate_st.md`, it is RIGHT.
    The fix is to re-record, which costs live model calls and therefore an
    operator's authorisation.
    """
    committed = golden_card()
    tasks = load_tasks(REPO_ROOT / "eval" / "tasks")
    transcripts = REPO_ROOT / "eval" / "transcripts-v2.3"

    paths = RunPaths(
        corpus=CORPUS,
        projects_root=PROJECTS_ROOT,
        scratch=tmp_path / "scratch",
        transcripts=transcripts,
    )
    kind, model, resolved_from = replay_stamp(transcripts, tasks)
    replayed = asyncio.run(
        run_suite(
            tasks,
            paths=paths,
            mode="replay",
            provider_kind=kind,
            model=model,
            resolved_from=resolved_from,
            build_provider=replay_provider_factory(transcripts),
        )
    )
    assert replayed.canonical_json() == committed.canonical_json()


def test_the_golden_set_is_not_saturated_and_leaves_headroom() -> None:
    """`0092` decision 7's finding, pinned as a number rather than as prose.

    The measurement Q-D bought: `P13-C`'s baseline was 5/5, so loop-off
    already scored 100% and `P13-L`'s loop-on-versus-loop-off comparison had
    nothing to move. The golden set is **not** saturated, so that comparison
    has room to show something on the mechanical bar.

    **The two failures are the finding, not a defect to be fixed**, and they
    are pinned here so a later block cannot quietly re-scope the tasks to make
    the number rounder. Both are `unresolved_edit` -- a stage the runner could
    always produce and that had never once fired before `P13-D`.

    **Renamed at `P17-S`** (`0183`). The name said *the baseline plus four*,
    which described `P13-C`'s five-row card: `baseline-generate-st-v1` held
    five rows and the golden set added four. `baseline-generate-st-v2` runs
    all nine, because that block's gate authorised nine, so the two v2 cards
    now score the same tasks and only the *headroom* half of the old name is
    still about this tree. The assertions below did not move and did not need
    to: the fresh draw at `generate_st` version 2 landed on the same 7/9 and
    the same two failing tasks. **That is a fresh draw agreeing, not a
    reproduction** (`0119` decision 4) -- the replies are new bytes, and
    nothing here should be read as v1 and v2 being comparable row for row.

    **Re-recorded again at `P17-E2`** (`0185`) as `golden-generate-st-v2.1`:
    the `sql_mysql` page joined the prompt under the same template version,
    every v2 key missed, and the nine tasks were drawn afresh. The numbers
    below are that draw's, re-derived from the v2.1 card and never assumed
    from v2's -- the same `0119` decision 4 sentence applies between v2 and
    v2.1 as between v1 and v2.

    **Re-recorded a third time at `P17-F2`** (`0189`) as
    `golden-generate-st-v2.2`: the `cpp_twincat` page joined the prompt under
    the same template version, every v2.1 key missed, and the nine tasks were
    drawn afresh. The numbers below are re-derived from the v2.2 card and
    never assumed from v2.1's.

    **Re-recorded a fourth time at `P17-G2`** (`0191`) as
    `golden-generate-st-v2.3`: the `csharp_twincat` page joined the prompt
    under the same template version, every v2.2 key missed, and the nine tasks
    were drawn afresh. The numbers below are re-derived from the v2.3 card and
    never assumed from v2.2's.
    """
    card = golden_card()
    assert card.header.mode == "replay"
    assert len(card.rows) == 9
    assert card.passed == 7, "7/9, and the two failures are the headroom"
    failed = {row.task_id: row.failure for row in card.rows if not row.passed}
    assert failed == {
        "vfd-current-trend": FailureStage.UNRESOLVED_EDIT,
        "ramp-hold-resume": FailureStage.UNRESOLVED_EDIT,
    }


def test_the_generate_cards_say_which_pages_they_scored() -> None:
    """`0184` decision 1, as `P17-E2` applied it: the header's `rule_pages`.

    The prompt changed under the same template version when the `sql_mysql`
    page landed, and the field is what says so. It defaults empty, so the
    four cards recorded before it existed still parse and say nothing; the
    two v2.1 cards carry the three stamps in `RULE_LANGUAGES` order, restated
    by hand, at `prompt_version` 2 -- the version did not move. At `P17-F2`
    (`0189`) the `cpp_twincat` page landed the same way: the two v2.2 cards
    carry four stamps, `cpp_twincat@1` last, still at `prompt_version` 2, and
    the v2.1 pair keeps its three. At `P17-G2` (`0191`) the `csharp_twincat`
    page landed the same way and filled the default map: the two v2.3 cards
    carry five stamps, `csharp_twincat@1` last, still at `prompt_version` 2,
    and the v2.2 pair keeps its four.
    """
    for name in (
        "baseline-generate-st-v1",
        "golden-generate-st-v1",
        "baseline-generate-st-v2",
        "golden-generate-st-v2",
    ):
        assert generate_card(name).header.rule_pages == (), name
    for name in ("baseline-generate-st-v2.1", "golden-generate-st-v2.1"):
        card = generate_card(name)
        assert card.header.rule_pages == (
            "st_twincat@1",
            "quickscript_wonderware@1",
            "sql_mysql@1",
        ), name
        assert card.header.prompt_version == 2, name
    for name in ("baseline-generate-st-v2.2", "golden-generate-st-v2.2"):
        card = generate_card(name)
        assert card.header.rule_pages == (
            "st_twincat@1",
            "quickscript_wonderware@1",
            "sql_mysql@1",
            "cpp_twincat@1",
        ), name
        assert card.header.prompt_version == 2, name
    for name in ("baseline-generate-st-v2.3", "golden-generate-st-v2.3"):
        card = generate_card(name)
        assert card.header.rule_pages == (
            "st_twincat@1",
            "quickscript_wonderware@1",
            "sql_mysql@1",
            "cpp_twincat@1",
            "csharp_twincat@1",
        ), name
        assert card.header.prompt_version == 2, name
    assert generate_card("baseline-generate-st-v2.1").header.mode == "live"
    assert generate_card("baseline-generate-st-v2.2").header.mode == "live"
    assert generate_card("baseline-generate-st-v2.3").header.mode == "live"


def test_out_keeps_a_dotted_basename_whole(tmp_path: Path) -> None:
    """`--out x-v2.1` writes `x-v2.1.json` and `x-v2.1.txt` -- never `x-v2.json`.

    Found at `P17-E2` (`0185`), by the live run itself: the four `--out` sites
    built the file names with `Path.with_suffix`, which treats the `.1` of a
    version name as the suffix to replace, so the v2.1 live card landed on the
    v2 card's files. The names are built by appending to the basename now.
    Driven through the real CLI, on the v2.3 recordings, so the pin holds the
    path a card actually takes; the exit code is the "not every task passed"
    code and is not asserted beyond "not a crash".
    """
    out = tmp_path / "card-v2.1"
    code = asyncio.run(
        eval_main.main(
            ["replay", "--transcripts", "eval/transcripts-v2.3", "--out", str(out)]
        )
    )
    assert code in (0, 1), f"replay exited {code}"
    assert (tmp_path / "card-v2.1.json").is_file()
    assert (tmp_path / "card-v2.1.txt").is_file()
    assert not (tmp_path / "card-v2.json").exists()
    assert not (tmp_path / "card-v2.txt").exists()
    card = Scorecard.model_validate_json(
        (tmp_path / "card-v2.1.json").read_text(encoding="utf-8")
    )
    assert len(card.rows) == 9
    assert card.header.mode == "replay"


def test_the_golden_additions_were_recorded_at_the_built_in_default() -> None:
    """`0044` decision 1's first term again, on four of the nine recordings.

    It read `P13-D`'s four additions in `eval/transcripts/` until `P17-S`
    (`0183`) re-recorded all nine at `generate_st` version 2 into
    `eval/transcripts-v2/`, `P17-E2` (`0185`) re-recorded them again, with
    three pages, into `eval/transcripts-v2.1/`, `P17-F2` (`0189`) a third
    time, with four pages, into `eval/transcripts-v2.2/`, and `P17-G2` (`0191`)
    a fourth time, with five pages, into `eval/transcripts-v2.3/`. The four
    task ids are
    unchanged and are now a sample of that one run: every row of it resolved
    from `default` or `unset`, never from the environment and never from a
    saved `llm-config.json` (`0090` decision 3).
    """
    transcripts = REPO_ROOT / "eval" / "transcripts-v2.3"
    for task_id in (
        "station-summary-rollup",
        "vfd-current-trend",
        "ramp-hold-resume",
        "cylinder-cycle-counter",
    ):
        recorded = read_transcript(transcripts, task_id)
        assert recorded.provider_kind == "anthropic_cli", task_id
        assert recorded.model == "claude-opus-5", task_id
        assert set(recorded.resolved_from.values()) <= {"default", "unset"}, task_id


def test_the_baseline_was_taken_at_the_built_in_default() -> None:
    """`0044` decision 1's first term, asserted from the artifact.

    Every value resolved from `default` or `unset` -- never from `environment`
    and never from the saved `llm-config.json` layer. That is what "no
    `AUTOMATIONAI_LLM_*` variable is set" looks like from the inside, and
    `0090` decision 3 is why the environment alone is no longer proof of it.
    """
    committed = generate_card("baseline-generate-st-v2.3")
    assert committed.header.provider_kind == "anthropic_cli"
    assert committed.header.model == "claude-opus-5"
    assert set(committed.header.resolved_from.values()) <= {"default", "unset"}, (
        committed.header.resolved_from
    )


def test_the_baseline_carries_no_credential_of_any_kind() -> None:
    """`0090` decision 5. The header outlives today's key-less default."""
    text = (
        REPO_ROOT / "eval" / "scorecards" / "baseline-generate-st-v2.3.json"
    ).read_text(encoding="utf-8")
    card = Scorecard.model_validate_json(text)
    assert "credential_name" in card.header.resolved_from
    assert card.header.resolved_from["credential_name"] == "unset"
    for secret_ish in ("sk-", "api_key", "apiKey", "Bearer "):
        assert secret_ish not in text


# --- supporting units ------------------------------------------------------


def test_the_key_separates_system_from_prompt() -> None:
    """A NUL separator is why `("ab", "c")` and `("a", "bc")` differ."""
    assert transcript_key("ab", "c") != transcript_key("a", "bc")
    assert transcript_key(None, "p") == transcript_key("", "p")


def test_a_retry_prompt_gets_its_own_key() -> None:
    """The retry path is handled by the key, not by special-casing it."""
    from backend.app.llm.structured import build_retry_prompt

    first = transcript_key("sys", "original")
    second = transcript_key("sys", build_retry_prompt("original", "bad shape"))
    assert first != second


def test_transcripts_from_different_runs_are_refused(tmp_path: Path) -> None:
    """Two configurations must not be averaged into one card."""
    directory = tmp_path / "transcripts"
    for task_id, model in (("one", "claude-opus-5"), ("two", "some-other-model")):
        write_transcript(
            directory,
            Transcript(
                task_id=task_id,
                provider_kind="anthropic_cli",
                model=model,
                entries=(),
            ),
        )
    tasks = tuple(
        EvalTask.model_validate({"id": i, "project": "P", "prompt": "x"})
        for i in ("one", "two")
    )
    with pytest.raises(ValueError, match="different runs"):
        replay_stamp(directory, tasks)


def test_a_stale_transcript_schema_is_refused(tmp_path: Path) -> None:
    directory = tmp_path / "transcripts"
    directory.mkdir(parents=True)
    (directory / "x.json").write_text(
        json.dumps(
            {
                "schema_version": 99,
                "task_id": "x",
                "provider_kind": "k",
                "model": "m",
                "resolved_from": {},
                "entries": [],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="schema version"):
        read_transcript(directory, "x")


def test_scrub_removes_both_path_separators(tmp_path: Path) -> None:
    """Windows failure text carries backslashes; POSIX carries forward slashes.

    `detail` stays inside the compared projection only because both forms are
    scrubbed, so a live run on Windows and a replay anywhere agree.
    """
    text = f"wrote {tmp_path.as_posix()}/a and {tmp_path}\\b"
    cleaned = scrub(text, (tmp_path,))
    assert str(tmp_path) not in cleaned
    assert tmp_path.as_posix() not in cleaned
    assert cleaned.count("<scratch>") == 2


def test_every_failure_stage_has_a_name() -> None:
    """A stage the runner can produce but the scorecard cannot render is a hole."""
    assert {stage.value for stage in FailureStage} == {
        "invalid_answer",
        "unresolved_edit",
        "round_trip_failed",
        "provider_error",
        "timeout",
        "harness_error",
    }


# --- 6. a paid transcript cannot be silently destroyed (`P15R-J`) -----------


def probe_transcript(reply: str = "the recorded reply") -> Transcript:
    """A minimal valid transcript; vary `reply` to vary the content."""
    return Transcript(
        task_id="overwrite-probe",
        provider_kind="anthropic_cli",
        model="claude-opus-5",
        resolved_from={"provider": "constant", "model": "constant"},
        entries=(
            TranscriptEntry(
                key="0" * 64,
                system="(captured system prompt)",
                prompt="(captured user prompt)",
                reply=reply,
            ),
        ),
    )


def test_a_differing_transcript_refuses_to_overwrite(tmp_path: Path) -> None:
    """`P15H-03`: the only paid artifact with no overwrite guard, until now.

    Requirement and property sets got a `FileExistsError` refusal from the
    day they existed; transcripts -- the artifact those guards exist to keep
    replayable, and the only one that costs money -- could be replaced file
    by file by any run pointed at their directory. Realized twice before
    this guard (`P15H-04`).
    """
    directory = tmp_path / "transcripts"
    original = probe_transcript()
    write_transcript(directory, original)
    with pytest.raises(
        FileExistsError, match="already holds a different transcript"
    ):
        write_transcript(directory, probe_transcript(reply="a different draw"))
    assert read_transcript(directory, "overwrite-probe") == original


def test_an_identical_rewrite_is_allowed(tmp_path: Path) -> None:
    """Same bytes destroy nothing: a reproducing re-run must not fail."""
    directory = tmp_path / "transcripts"
    original = probe_transcript()
    first = write_transcript(directory, original)
    second = write_transcript(directory, original)
    assert first == second
    assert read_transcript(directory, "overwrite-probe") == original

    # A checkout under autocrlf serves the same file with CRLF endings; the
    # guard's comparison reads through newline translation, so identical
    # content must stay allowed against that form too. (Normalise before
    # converting: on Windows the file on disk is already CRLF.)
    stored = first.read_bytes().replace(b"\r\n", b"\n")
    first.write_bytes(stored.replace(b"\n", b"\r\n"))
    write_transcript(directory, original)
    assert read_transcript(directory, "overwrite-probe") == original


def test_force_replaces_and_is_not_the_default(tmp_path: Path) -> None:
    """An authorised re-record passes `force=True`; nothing passes it for you.

    The refusal test above proves the default refuses; this one proves the
    escape hatch exists and is explicit, so a deliberate replacement is
    typed rather than implied.
    """
    directory = tmp_path / "transcripts"
    write_transcript(directory, probe_transcript())
    replacement = probe_transcript(reply="the authorised re-record")
    write_transcript(directory, replacement, force=True)
    assert read_transcript(directory, "overwrite-probe") == replacement


def test_the_prover_on_arm_defaults_into_its_own_directory() -> None:
    """`0119` decision 5, enforced by the machine rather than per brief.

    A prover-on repair prompt carries the counterexample and keys
    differently, so recording it into the prover-off baseline directory
    replaces paid files one by one. The near-miss was avoided at `P14-J`
    only by a hand-typed flag; now the default itself separates the arms.
    """
    assert (
        eval_main.repair_transcripts_for(
            False, eval_main.DEFAULT_REPAIR_TRANSCRIPTS
        )
        == eval_main.DEFAULT_REPAIR_TRANSCRIPTS
    )
    assert (
        eval_main.repair_transcripts_for(
            True, eval_main.DEFAULT_REPAIR_TRANSCRIPTS
        )
        == eval_main.DEFAULT_REPAIR_PROVER_TRANSCRIPTS
    )
    chosen = Path("eval/somewhere-deliberate")
    assert eval_main.repair_transcripts_for(True, chosen) == chosen

    # Both repair directories are NAMED defaults now, distinct from each
    # other and from every other default transcript directory -- the same
    # disjointness the task arm pins for its own three.
    distinct = {
        eval_main.DEFAULT_TRANSCRIPTS,
        eval_main.DEFAULT_EXTRACT_TRANSCRIPTS,
        eval_main.DEFAULT_VERIFY_TRANSCRIPTS,
        eval_main.DEFAULT_REPAIR_TRANSCRIPTS,
        eval_main.DEFAULT_REPAIR_PROVER_TRANSCRIPTS,
        eval_main.DEFAULT_TASK_EXTRACT_TRANSCRIPTS,
        eval_main.DEFAULT_TASK_REPAIR_TRANSCRIPTS,
        eval_main.DEFAULT_FORMALIZE_TRANSCRIPTS,
    }
    assert len(distinct) == 8


# --- 7. every replayable committed card replays, in CI (`P15R-J`) -----------
#
# `P15H-05`: the byte-identical-replay guarantee was CI-proven for the
# generation arm only, which is precisely how `P15H-04`'s silent loss went
# unnoticed from `P14-J` until the review. One pin per committed card that
# still replays from the tree, so the next drift fails CI instead.

SCORECARDS = REPO_ROOT / "eval" / "scorecards"

VENDORED_ENGINE = REPO_ROOT / "vendor" / "nusmv" / "NuSMV.exe"

#: `test_engine_run.py`'s gate, restated: the vendored engine is a Windows
#: binary, so the prover-on pin runs for real on the windows CI leg and on a
#: developer checkout, and skips where the binary cannot execute.
windows_engine = pytest.mark.skipif(
    sys.platform != "win32" or not VENDORED_ENGINE.is_file(),
    reason="prover-on replay executes the vendored NuSMV, a Windows binary",
)


def replay_to_card(tmp_path: Path, argv: list[str]) -> str:
    """Run one CLI replay writing `--out` into `tmp_path`; return the JSON."""
    out = tmp_path / "replayed"
    code = asyncio.run(eval_main.main([*argv, "--out", str(out)]))
    assert code == 0, f"replay exited {code}"
    return out.with_suffix(".json").read_text(encoding="utf-8")


def test_the_committed_verify_card_replays_from_committed_transcripts(
    tmp_path: Path,
) -> None:
    """`eval/verify-transcripts` still replays to `verify-prover-off-v1`.

    Same rule as the generation golden tests: when this goes red after a
    change to the parser, the corpus or `verify_st.md`, it is RIGHT -- the
    recorded number no longer describes what the product would now send, and
    the fix is to re-record under an operator's authorisation, never to
    delete the pin. The row projection is additionally held against
    `verify-precision-v1`, the record-mode twin whose header predates the
    prover fields.
    """
    replayed = VerifyCard.model_validate_json(
        replay_to_card(tmp_path, ["verify"])
    )
    committed = VerifyCard.model_validate_json(
        (SCORECARDS / "verify-prover-off-v1.json").read_text(encoding="utf-8")
    )
    assert replayed.canonical_json() == committed.canonical_json()

    precision = {
        row["fixture_id"]: row
        for row in json.loads(
            (SCORECARDS / "verify-precision-v1.json").read_text(
                encoding="utf-8"
            )
        )["rows"]
    }
    assert len(replayed.rows) == 12
    for row in replayed.rows:
        p = precision[row.fixture_id]
        assert (
            row.passed,
            row.failed,
            row.unknown,
            row.requirements,
            row.reply_bytes,
        ) == (
            p["passed"],
            p["failed"],
            p["unknown"],
            p["requirements"],
            p["reply_bytes"],
        ), row.fixture_id


def test_the_committed_repair_card_replays_from_committed_transcripts(
    tmp_path: Path,
) -> None:
    """`eval/repair-transcripts` still replays to `loop-on-fixtures-v2`.

    The exact drift class of `P15H-04`: this directory's recordings were
    replaced twice (`P13-L`, then `P14-J`) and CI stayed green both times
    because nothing replayed them. Now the loss fails here instead.
    """
    replayed = RepairCard.model_validate_json(
        replay_to_card(tmp_path, ["repair", "--max-iterations", "3"])
    )
    committed = RepairCard.model_validate_json(
        (SCORECARDS / "loop-on-fixtures-v2.json").read_text(encoding="utf-8")
    )
    assert replayed.canonical_json() == committed.canonical_json()


@windows_engine
def test_the_committed_prover_on_repair_card_replays_with_the_vendored_engine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The prover-on half replays too -- engine verdicts recomputed live.

    The card's own face says a replay needs an engine; in a checkout only
    the `PATH` branch of `resolve_external_binary` can succeed, so the
    vendored copy is put on `PATH` exactly as `0117` decision 9 describes.
    No `--repair-transcripts` is passed: the run must find
    `eval/repair-prover-on-transcripts` through `repair_transcripts_for`'s
    prover-on default, which end-to-end pins the `0119` decision 5 fix.
    """
    monkeypatch.setenv(
        "PATH",
        str(REPO_ROOT / "vendor" / "nusmv") + os.pathsep + os.environ["PATH"],
    )
    replayed = RepairCard.model_validate_json(
        replay_to_card(tmp_path, ["repair", "--prove", "--max-iterations", "3"])
    )
    committed = RepairCard.model_validate_json(
        (SCORECARDS / "loop-on-fixtures-v2-prover-on.json").read_text(
            encoding="utf-8"
        )
    )
    assert replayed.canonical_json() == committed.canonical_json()
    assert replayed.header.engine == "vendor/nusmv/NuSMV.exe"


@windows_engine
def test_the_committed_prover_on_verify_card_replays_with_the_vendored_engine(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`verify --prove` replays to `verify-prover-on-v1` from the SAME
    transcripts as the prover-off pin: the detection arm's prompt does not
    carry the counterexample, so both prover arms share
    `eval/verify-transcripts` and only the engine verdicts differ --
    recomputed live here, exactly as the card's replay basis requires.
    """
    monkeypatch.setenv(
        "PATH",
        str(REPO_ROOT / "vendor" / "nusmv") + os.pathsep + os.environ["PATH"],
    )
    replayed = VerifyCard.model_validate_json(
        replay_to_card(tmp_path, ["verify", "--prove"])
    )
    committed = VerifyCard.model_validate_json(
        (SCORECARDS / "verify-prover-on-v1.json").read_text(encoding="utf-8")
    )
    assert replayed.canonical_json() == committed.canonical_json()
    assert replayed.header.engine == "vendor/nusmv/NuSMV.exe"


def test_every_run_guarding_handler_catches_the_overwrite_refusal() -> None:
    """`FileExistsError` exits 2 everywhere, never a traceback.

    The overwrite guard raises from inside a run; main() has exactly two
    handlers that translate a could-not-be-made run into exit 2 (the
    agent-mode dispatch and the generation branch), recognisable by
    `TranscriptMissError` in their tuples. If either drops
    `FileExistsError`, a live re-record into a populated directory dies
    with a raw traceback and interpreter exit 1 -- the code this CLI
    reserves for "ran, rows failed".
    """
    tree = ast.parse((EVAL_PKG / "__main__.py").read_text(encoding="utf-8"))
    main_fn = next(
        node
        for node in tree.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "main"
    )
    guarding = []
    for node in ast.walk(main_fn):
        if not isinstance(node, ast.Try):
            continue
        caught: set[str] = set()
        for handler in node.handlers:
            kind = handler.type
            if kind is None:
                continue
            caught |= {
                n.id
                for n in (
                    kind.elts if isinstance(kind, ast.Tuple) else [kind]
                )
                if isinstance(n, ast.Name)
            }
        if "TranscriptMissError" in caught:
            guarding.append(caught)
    assert len(guarding) == 2, guarding
    for caught in guarding:
        assert "FileExistsError" in caught, caught


def test_the_task_arm_cap0_measurement_still_replays_row_for_row(
    tmp_path: Path,
) -> None:
    """`loop-off-tasks-v1`'s rows still derive from the tree, and are pinned.

    Measured at `P15R-J`: the card's canonical header can no longer match a
    current replay -- it predates fields the header has since grown, and it
    stamps `repair_st` at the version the run used -- but every row replays
    canonically deep-equal from `eval/task-repair-transcripts`. So the rows
    are pinned and the header is allowed to differ in `prompt_version`
    alone; an overwrite of the task-arm recordings (the `P15H-04` class)
    fails here. Its cap-3 sibling `loop-on-tasks-v1` is past pinning: its
    repair calls were recorded at `repair_st` v1 and replay as a miss.

    **`--transcripts` is passed explicitly from `P17-S`** (`0183`), and it
    names the v1 generation recordings rather than the default. The task arm
    reads its model answers from the generation transcripts, and `P17-S`
    moved that default to `eval/transcripts-v2` -- nine answers drawn at
    `generate_st` version 2. This card scores the **repair loop**, not the
    generation prompt: its rows are what the loop did to the answers it was
    actually recorded against, so reading those answers is what keeps the
    number reproducible. Pointed at the v2 answers instead, the run does not
    merely score differently -- it raises `TranscriptMissError`, because the
    repair calls recorded for the v1 answers key on code the v2 answers do
    not contain. Measured at execution: with this argument the replay exits
    0, the rows are canonically identical and the header drift is exactly
    `{"prompt_version"}`. Re-recording instead would have cost 7 to 9 live
    calls (the v1 recording spent 8) and needed a directory of its own, and
    the operator declined it at the execution gate in those terms.
    """
    replayed = RepairCard.model_validate_json(
        replay_to_card(
            tmp_path,
            [
                "task-repair",
                "--max-iterations",
                "0",
                "--transcripts",
                "eval/transcripts",
            ],
        )
    )
    committed = RepairCard.model_validate_json(
        (SCORECARDS / "loop-off-tasks-v1.json").read_text(encoding="utf-8")
    )
    replayed_doc = json.loads(replayed.canonical_json())
    committed_doc = json.loads(committed.canonical_json())
    assert replayed_doc["rows"] == committed_doc["rows"]
    header_drift = {
        key
        for key in set(replayed_doc["header"]) | set(committed_doc["header"])
        if replayed_doc["header"].get(key) != committed_doc["header"].get(key)
    }
    assert header_drift <= {"prompt_version"}
