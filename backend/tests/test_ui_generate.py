"""P3-C: the pins for the prompt box and for SWEEP-A (decision `0042`).

What these can and cannot prove, on `test_ui_workspace.py:1-18`'s pattern and
for the same reason. There is no JS runner anywhere in this repository and
`0018` constraint 3 forbids adding one, so **no test in this module proves
anything the page's script does at runtime**. Every assertion below is about
the *text* of a committed file or the *bytes* of a served response.

The two that carry real weight are the census — `test_every_backend_code_has_a
_sentence` and its mirror — because a refusal reaching a user raw is the whole
of `DEF-12`, and `test_every_generation_names_a_project`, because omitting
`project` breaks nothing this block can see and permanently disables `P3-C2`
(`0042` decision 5).

The census runs **in Python, inside this test, never through a shell**.
PowerShell 5.1 mangles an embedded double quote in a native command's argument
and returns a silent zero count for exactly this pattern; it already cost
`P1-B` a deleted evidence file (`CLAUDE.md`, Platform facts).
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.context.budget import FIXED_SECTIONS
from backend.app.context.sources import SelectionStrategy
from backend.app.main import app
from backend.app.requirements.models import Requirement
from backend.app.routes.requirements import RequirementsFormalizeRequest
from backend.app.routes.verify import Counterexample, VerificationReport

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
UI_DIR = REPO_ROOT / "backend" / "app" / "ui"
APP_JS = UI_DIR / "app.js"
BACKEND_APP = REPO_ROOT / "backend" / "app"

#: The same pattern the brief derived the surface with: a quoted `ERR_` token
#: in a Python module under `backend/app/`. Deliberately textual rather than
#: an import of some registry, because there is no registry -- the codes are
#: literals at their raise sites, spread over eight modules.
CODE_LITERAL = re.compile(r'"(ERR_[A-Z_]+)"')

#: A key of the script's table. The colon is part of the pattern so a code
#: merely *mentioned* in a comment is not counted as an entry.
TABLE_KEY = re.compile(r'"(ERR_[A-Z_]+)"\s*:')


def _script_text() -> str:
    return APP_JS.read_text(encoding="utf-8")


def _backend_codes() -> set[str]:
    """Every `ERR_` code any module under `backend/app/` can emit."""
    found: set[str] = set()
    for module in sorted(BACKEND_APP.rglob("*.py")):
        found.update(CODE_LITERAL.findall(module.read_text(encoding="utf-8")))
    return found


def _balanced(script: str, start: int) -> str:
    """The text from `start` to the brace that closes the one before it.

    Brace-matched rather than regex-terminated, and the scanner skips over
    string literals: a sentence is free to contain a brace -- the path
    `/jobs/{job_id}` appears in the backend's own messages -- and a naive
    match would stop at it and silently see less than the file holds.
    """
    index = start
    depth = 1
    in_string = False
    while index < len(script) and depth:
        char = script[index]
        if in_string:
            if char == "\\":
                index += 1
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
        index += 1

    assert depth == 0, "braces are unbalanced from this point in app.js"
    return script[start : index - 1]


def _table_body(script: str) -> str:
    """The text between the braces of `var ERROR_HELP = { ... }`."""
    opening = re.search(r"var\s+ERROR_HELP\s*=\s*\{", script)
    assert opening, "app.js declares no ERROR_HELP table (SWEEP-A, 0042 decision 2)"
    return _balanced(script, opening.end())


def _function_body(script: str, name: str) -> str:
    opening = re.search(rf"function\s+{name}\s*\([^)]*\)\s*\{{", script)
    assert opening, f"app.js declares no function {name}"
    return _balanced(script, opening.end())


def _served_page() -> str:
    return client.get("/ui").text


def _table_keys() -> set[str]:
    return set(TABLE_KEY.findall(_table_body(_script_text())))


def test_the_census_is_not_vacuous():
    """Both directions below compare two sets; an empty pair would pass.

    This is the guard the census itself cannot provide. The count is stated
    rather than merely asserted non-zero so that a module deleting half its
    codes is visible here as well as in the two tests that follow.

    **Amended at `P9-G` from 32 to 33, not weakened.** `0042` decision 3
    recorded 32 as "the census count at this block", re-derived at
    execution -- a statement of what was true then, not a ceiling. `P9-G`
    added `ERR_GENERATE_UNKNOWN_PROJECT` (`0075` decision 1), this test
    fired naming it, and the sentence went into the table before the number
    moved. That is the reconciliation the assertion message below asks for,
    and the count is still pinned exactly, so the next module to add a code
    meets the same wall.

    **Amended again at `P13-A` from 33 to 35, not weakened** (`0087`
    decision 3). Opening the frozen envelope gave
    `GET /verify/{job_id}/result` two refusals -- `ERR_VERIFY_JOB_NOT_FOUND`
    and `ERR_VERIFY_REPORT_NOT_READY` -- and this test and its sibling below
    both fired, naming both codes, on a block whose targeted test scope had
    not included this module. **That is the wall working**, and it worked
    from the direction that matters: the codes were already written and the
    page had nothing to say about either. The sentences went into the table
    before the number moved, exactly as `P9-G` did it. The count is still
    pinned exactly.

    **Amended again at `P13-F` from 35 to 46, not weakened** (`0096`).
    Registering the `verify` task gave `routes/verify.py` a job handler that
    can fail eleven distinguishable ways, every one of them mapped in that
    module rather than left to the executor's blanket `ERR_JOB_FAILED` -- the
    masking `DEF-31` recorded. The eleven are `ERR_VERIFY_RESULT_MISSING`,
    `ERR_VERIFY_NOT_CONFIGURED`, `ERR_VERIFY_PROVIDER_UNAVAILABLE`,
    `ERR_VERIFY_NO_PROJECT`, the approval gate's three
    (`ERR_VERIFY_REQUIREMENTS_NOT_FOUND`, `_UNREADABLE`, `_NOT_APPROVED`),
    the apply half's two (`ERR_VERIFY_PATH_REJECTED`,
    `ERR_VERIFY_NOT_PRODUCIBLE`), `ERR_VERIFY_INVALID_REPORT` and
    `ERR_VERIFY_SPAN_MISMATCH`. This test fired naming the new total, the
    eleven sentences went into the table, and only then did the number move
    -- the same order `P9-G` and `P13-A` used. The count is still pinned
    exactly.

    **Amended again at `P13-H` from 46 to 52, not weakened** (`0101`
    decision 3). The requirements list gained three addresses and a fifth
    registered task, and `routes/requirements.py` maps every way either can
    refuse rather than leaving them to the executor's blanket
    `ERR_JOB_FAILED`. The six are the two `GET /requirements` refusals told
    apart by code and not by status (`ERR_REQUIREMENTS_NOT_FOUND`,
    `ERR_REQUIREMENTS_UNREADABLE`), the guard that fires before a call is
    spent (`ERR_REQUIREMENTS_APPROVED_EXISTS`), and the extraction task's
    three (`ERR_REQUIREMENTS_NOT_CONFIGURED`,
    `ERR_REQUIREMENTS_PROVIDER_UNAVAILABLE`,
    `ERR_REQUIREMENTS_INVALID_DRAFT`).

    **The number was taken from this test and not counted by hand.** It fired
    reporting 52 while its two sibling directions below both passed -- meaning
    the six sentences were already in `ERROR_HELP` before the pin moved, which
    is the order `P9-G`, `P13-A` and `P13-F` each used and the only order that
    makes the move an amendment rather than a weakening.

    **Amended again at `P13-H2` from 52 to 53, not weakened** (`0102`
    decision 2, as `0103` decision 3 corrects it). `GET /generate/{job_id}/-
    repair` gives the repair trace the address it never had, and coins
    **one** code for it: `ERR_REPAIR_TRACE_NOT_FOUND`, the loop-never-ran
    case, which is the ORDINARY state because the loop is off by default
    (`0097` decision 6a).

    **One, where `0102` decision 2 asked for three.** The job-lookup refusal
    REUSES `ERR_GENERATE_JOB_NOT_FOUND` on `0035` decision 5's rule, exactly
    as the diff and apply endpoints in that module already do -- the same
    lookup on the same job type from the same module. And the third refusal
    `0102` wanted, *the row names a trace no longer on disk*, was
    **unreachable at that block**: `repair.store.write_trace` returns no ref
    by design and `JobModel` carries one reference field already spent on the
    `GeneratedCode`, so *the loop never ran* and *the trace was lost* were one
    observable. Declaring a code for it there would have been the control-in-
    a-document-and-not-in-the-machine failure `0026` decision 8 named.

    **Amended again at `P13-H3` from 53 to 55, not weakened** (`0104`
    decisions 2 and 6). That block did not declare the missing code over an
    unchanged machine -- it gave the machine the witness the reasoning above
    said was absent. `repair.store.mark_loop_started` writes a placeholder
    into the path the trace will occupy before the loop runs, so the file's
    shape now carries three states where it carried two, and **the job row is
    still not the witness** -- `0104` decision 3 declined a `JobModel` field
    explicitly, on `contracts/schemas/Job.schema.json`'s
    `additionalProperties: false`.

    The two are `ERR_REPAIR_TRACE_INCOMPLETE`, the third refusal now
    reachable, and `ERR_REPAIR_TRACE_UNREADABLE`, which retires the `500` a
    stored-but-unparseable trace used to get -- `routes/requirements.py`'s own
    reasoning that `500` is the code for a failure the product did not see
    coming, applied one address over.

    Same order as every move before it, both times: the sentence went into
    `ERROR_HELP` first, this test fired reporting the new total while both
    sibling directions stayed green, and only then did the number move.

    **Amended again at `P14-G` from 55 to 59, not weakened** (`0113`
    decision 7). `POST /requirements/formalize` brought four codes --
    `ERR_FORMALIZE_NO_REQUIREMENTS`, `ERR_FORMALIZE_NOT_CONFIGURED`,
    `ERR_FORMALIZE_PROVIDER_UNAVAILABLE` and `ERR_FORMALIZE_INVALID_DRAFT` --
    and `ERR_REQUIREMENTS_APPROVED_EXISTS` was **reused** rather than
    duplicated, because the situation and the surface are the same one `0101`
    decision 5 built it for. The order was the same one more time: this test
    and `test_every_backend_code_has_a_sentence` both fired, the second naming
    all four codes, the sentences went into the table, that direction went
    green with this one still failing at 59, and only then did the number move.

    **Amended again at `P15R-D` from 59 to 60, not weakened** (`0125`
    decision 2). `ERR_GENERATE_BUDGET_TOO_SMALL` closed P15D-04: a budget
    that cannot fit a FIXED section now fails the job typed before any
    provider call instead of silently stripping the system prompt. Same
    order again -- and this time
    `test_the_page_never_names_the_context_budget_variable` fired too,
    catching a first sentence draft that named the variable the packaged
    product cannot receive (`0069` decision 6). The sentence was reworded to
    advise the request's budget field only, both directions went green, and
    only then did the number move.

    **Amended again at `P15R-G` from 60 to 61, not weakened.**
    `ERR_VERIFY_REPORT_UNREADABLE` closed P15F-15's route half: a stored
    verification report this backend cannot read back -- a torn file, or
    JSON that is not an object -- is refused by name at
    `GET /verify/{job_id}/result` instead of reaching the reader as the
    blanket `500`, on `ERR_REPAIR_TRACE_UNREADABLE`'s precedent. (The
    `P15R-G` brief was authored before `P15R-D` executed and predicted
    59 to 60; the mechanism is the same and the numerals moved on.) Same
    order as every move before it: the sentence went into `ERROR_HELP`
    first, this test fired reporting 61 with both sibling directions
    green, and only then did the number move.

    **Amended again at `P16-A` from 61 to 64, not weakened** (`0130`
    decision 3, executed by `0131`). Both SITL write routes were typed
    and made honest: `ERR_SITL_NO_TARGET_REGISTERED` is what each
    answers until a simulation target is registered, which nothing can
    do before `P16-B` builds the allowlist -- default-deny's own answer
    arriving one block early, not a placeholder -- and it is the refusal
    that closed `DEF-63`, the permanently-queued job `/sitl/run` used
    to manufacture. `ERR_SITL_JOB_NOT_FOUND` and
    `ERR_SITL_RESULT_NOT_READY` are the two `GET /sitl/{job_id}/result`
    draws, on `ERR_VERIFY_JOB_NOT_FOUND`'s precedent. Same order as
    every move before it: the three sentences went into `ERROR_HELP`
    first, this test fired reporting 64 with both sibling directions
    green, and only then did the number move.

    **Amended again at `P16-B` from 64 to 66, not weakened** (`0132`
    decision 5). The Production Safety Interlock went in front of both
    SITL write routes, and they refuse three ways instead of one:
    `ERR_SITL_TARGET_NOT_REGISTERED` is the guard's second refusal (the
    list is not empty and the named id is not on it), and
    `ERR_SITL_NO_TRANSPORT` is the route's (the guard passed and this
    version has no ADS client to hand the target to -- short-lived by
    design, retired at `P16-D`). `ERR_SITL_NO_TARGET_REGISTERED` moved
    from `routes/sitl.py` to `backend/app/sitl/interlock.py` with its
    refusal and counts once, as before: the census reads string literals
    and finds it where it landed. Same order as every move before it:
    the two sentences went into `ERROR_HELP` and the existing one was
    trued first, this test fired reporting 66 with both sibling
    directions green, and only then did the number move.

    **Amended again at `P16-D` from 66 to 68, not weakened** (`0136`
    decision 4, amending `0133` standing obligation 3's predicted 65).
    The ADS client and the connection pre-flight arrived, so the route's
    "no transport" refusal of `P16-B` is retired -- its definition, its
    helper, both call sites and its sentence all left, and no quoted
    literal of it remains under `backend/app/` -- and both write routes
    now pre-flight a registered target after the guard and refuse three
    ways in a fixed order: `ERR_SITL_TARGET_UNREACHABLE` (the pre-flight
    could not reach it; the report is the detail),
    `ERR_SITL_TARGET_NOT_RUNNING` (it answered, but its runtime is not in
    RUN; the report is the detail) and `ERR_SITL_NO_EXECUTOR` (it is
    reachable and running, and this version has nothing to hand it to
    yet -- the refusal `P16-F` and `P16-G` each replace with their
    action). One retired and three coined is a net +2, which is why the
    number moved up rather than down. Same order as every move before
    it: the one sentence went out and the three went into `ERROR_HELP`
    first, this test fired reporting 68 with both sibling directions
    green (captured in `P16-D`'s evidence), and only then did the number
    move.

    **Amended again at `P16-F` from 68 to 74, not weakened** (`0138`
    decision 6). The staged deploy arrived and coined six codes, and none
    of them replaced anything: `ERR_SITL_PROJECT_NOT_INDEXED` is the deploy
    route's own refusal, checked after the guard and before the pre-flight
    so a deploy that cannot work never touches the network;
    `ERR_SITL_STAGING_FAILED` and `ERR_SITL_ACTIVATION_TIMEOUT` are the two
    ways the JOB fails, and a job's failure code counts here exactly as a
    route's refusal does, because the census reads quoted literals and not
    routes; and `ERR_SITL_DEPLOY_JOB_NOT_FOUND`,
    `ERR_SITL_DEPLOY_RESULT_NOT_READY` and
    `ERR_SITL_DEPLOY_RESULT_UNREADABLE` are the three
    `GET /sitl/deploy/{job_id}/result` draws. `ERR_SITL_NO_EXECUTOR` did
    NOT retire -- `/sitl/run` still raises it until `P16-G` -- so this is
    six coined and none retired, a clean +6. Two sentences were re-trued in
    the same edit rather than added, because the deploy route stopped
    refusing a reachable target: the `NO_EXECUTOR` sentence said the tool
    "cannot deploy", and the `NOT_RUNNING` sentence spoke for both write
    routes when it now speaks only for the run. Same order as every move
    before it: the six sentences went into `ERROR_HELP` and the two were
    trued first, this test fired reporting 74 with both sibling directions
    green (captured in `P16-F`'s evidence), and only then did the number
    move.

    **Amended again at `P16-G` from 84 to 93, not weakened** (`0144` decision
    8 row 10). The run executor arrived and coined ten codes, and one retired:
    the run route's "nothing to hand it to" refusal, which this block replaced
    with the run itself, exactly as `P16-D` retired `P16-B`'s "no transport".
    Eight of the ten are the refusals a run makes in front of the first
    controller write -- nothing approved, a case that is not approved, the
    requirements moved, no verified deploy, the named deploy is not one, a
    variable outside the deploy's resolved inventory, a value that does not
    fit its declared PLC type, and a run that could not be completed -- plus
    one for a second run against a target a run already holds (decision 12)
    and one for a stored results file that is torn. A job's failure code
    counts here exactly as a route's refusal does, because the census reads
    quoted literals and not routes.

    **One existing sentence was rewritten in the same edit rather than
    added, and a census alone would not have caught it**:
    `ERR_SITL_RESULT_NOT_READY`'s said nothing could run a simulation in this
    version of the tool, which this block falsifies. That is prose to re-read,
    not a number to move. Same order as every move before it: the ten
    sentences went into `ERROR_HELP`, the one was retired and the one was
    re-trued first, this test fired reporting 93 with both sibling directions
    green, and only then did the number move.

    **Amended again at `P16-H` from 93 to 113, not weakened** (`0150`
    decision 4). The Telemetry Replay Handler arrived and coined twenty codes;
    none retired. Two are the path guard's, raised at the route before a job
    row exists -- no log folder registered, and a path outside every
    registered one. Seven are the reader's caps and shapes, every one of which
    **refuses rather than truncates**, because a truncated import is a
    reproduction of something that did not happen. Three refuse **before any
    provider call** on `0101` decision 5's rule -- a stale index, a budget too
    small for the untrusted-content declaration, and no code selected to bind
    columns to. Three are the model call's. Three are the mapping check's and
    the builder's. Three are the result address's own.

    **`0149` decision 7 budgeted THIRTEEN and the walk found twenty**, which
    is worth recording where a later reader will meet it: three of the seven
    it missed are the result address's, and `0149` declared that address
    without walking its refusals; three are the model call's, and every
    model-calling surface in this product carries its own; and one is a time
    window that selects no samples, found while writing the builder.

    **Reuse was put to the operator and declined**, which is the part a census
    alone would not record. Borrowing `ERR_SITL_RESULT_NOT_READY` would answer
    a request for a finished import with *"That simulation run has not
    produced results yet ... run the cases again"* -- an import is not a run
    and executes no cases -- and borrowing `ERR_SITL_CASES_NOT_CONFIGURED`
    would answer a missing provider with *"You can still write test cases by
    hand"*, advice about a different feature. `P16-G` had to rewrite that
    first sentence when it became false, which is the precedent that these
    sentences are held TRUE rather than merely present.

    Same order as every move before it: the twenty sentences went into
    `ERROR_HELP` first, this test fired reporting 113 with both sibling
    directions green, and only then did the number move.

    **Amended again at `P16R-F` from 113 to 114, not weakened** (`0161`
    decision 1, the entry `P16M4-02`). `ERR_GENERATE_RESULT_UNREADABLE` is
    `ERR_VERIFY_REPORT_UNREADABLE`'s treatment applied to the OLDEST of the
    five result addresses: a stored answer this backend cannot read back --
    a torn file, one that is not UTF-8, JSON that is not an object, or an
    object that is not a `GeneratedCode` -- is refused by name at
    `GET /generate/{job_id}/result` instead of reaching the reader as the
    blanket `500`, and `/diff` and `/apply` inherit it by calling that
    endpoint. Same order one more time: the sentence went into `ERROR_HELP`
    first, this test fired reporting 114 with both sibling directions green,
    and only then did the number move. The code is minted in
    `routes/generate.py` and is **not** in `contracts/openapi.json`, exactly
    as `ERR_VERIFY_REPORT_UNREADABLE` has not been since `P15R-G`; `P16R-O`
    writes it into the document.

    **Amended again at `P16R-A` from 114 to 115, not weakened** (`0161`
    decision 9, the entry `P16M4-06`). `ERR_SITL_CASES_RUN_IN_PROGRESS` is
    `POST /sitl/cases` refusing to replace the stored set while a `sitl_run`
    row is queued or running, at `422`. Same order: the sentence went into
    `ERROR_HELP` first, this test fired reporting 115 with both sibling
    directions green, and only then did the number move. The code is minted in
    `routes/sitl.py`; `P16R-E` declares it in the document.

    **Amended again at `P16R-D` from 115 to 117, not weakened** (`0165`
    decisions 3, 4 and 8, closing `DEF-67`). TWO codes, because the product
    refuses a duplicate case id in two places: `ERR_SITL_CASES_DUPLICATE_ID`
    at `POST /sitl/cases`, minted in `routes/sitl.py`, and
    `ERR_SITL_RUN_DUPLICATE_CASE_ID` in the run executor's third stage, minted
    in `sitl/run.py`. Same order again: both sentences went into `ERROR_HELP`
    first, this test and `test_ui_sitl_replay.py`'s twin BOTH fired reporting
    117 against 115 with both sibling directions green -- which is what says
    the two sides moved together -- and only then did the two numbers move.
    `P16R-E` declares the route code; the run code has no HTTP operation and
    stays undeclared.

    **Amended again at `P16R-G` from 117 to 118, not weakened** (`0168`
    decision 2, the entry `P16M5-01`). `ERR_JOB_REEXECUTION_REFUSED` is the
    executor refusing a second attempt of a one-execution task -- the run
    that writes a controller -- before its handler, so a crash or a restart
    never re-drives a PLC without a person. Same order again: the sentence
    went into `ERROR_HELP` first, this test and `test_ui_sitl_replay.py`'s
    twin BOTH fired reporting 118 against 117 with both sibling directions
    green, and only then did the two numbers move. The code is minted in
    `executor.py`, is a job-row code answered on the `Job` envelope's
    `error.code`, and is declared by no operation (`0168` decision 5 hands
    the question of a contract home to `P16R-O`). `ERR_JOB_FAILED` became a
    declared constant in the same row and moved nothing here: it was already
    a literal at the blanket arm, so this census counted it before.

    **Amended again at `P16R-L` from 118 to 119, not weakened** (`0171`
    decision 5, the entry `P16M10-01`). `ERR_FORMALIZE_BUDGET_TOO_SMALL` is
    `0125` decision 1's delivered-or-nothing rule at the second product
    caller: a `POST /requirements/formalize` whose budget cannot fit the
    untrusted-content declaration fails typed before a call is spent instead
    of sending the requirements and the code with no declaration. Same order
    again: the sentence went into `ERROR_HELP` first, this test and
    `test_ui_sitl_replay.py`'s twin BOTH fired reporting 119 against 118 with
    both sibling directions green, and only then did the two numbers move.
    The code is minted in `routes/requirements.py`, is a job-row code, and
    `P16R-O` writes it into the frozen document -- which is why that row
    waits on `P16R-L`.
    """
    codes = _backend_codes()

    assert len(codes) == 123, (
        f"the backend emits {len(codes)} distinct ERR_ codes, not the 119 "
        "recorded here (32 at `0042` decision 3, +1 at `P9-G`, +2 at "
        "`P13-A`, +11 at `P13-F`, +6 at `P13-H`, +1 at `P13-H2`, +2 at "
        "`P13-H3`, +4 at `P14-G`, +1 at `P15R-D`, +1 at `P15R-G`, +3 at "
        "`P16-A`, +2 at `P16-B`, -1 +3 at `P16-D`, +6 at `P16-F`, +10 at "
        "`P16-E`, -1 +10 at `P16-G`, +20 at `P16-H`, +1 at `P16R-F`, +1 at "
        "`P16R-A`, +2 at `P16R-D`, +1 at `P16R-G`, +1 at `P16R-L`). A "
        "module changed: "
        "reconcile the difference deliberately before touching the table"
    )


def test_every_backend_code_has_a_sentence():
    """`DEF-12`, first direction. `0042` decisions 2 and 3.

    A code with no entry is a refusal that reaches the user as whatever the
    backend happened to phrase it, with nothing saying what to do about it.
    """
    missing = sorted(_backend_codes() - _table_keys())

    assert not missing, (
        f"{len(missing)} error codes the backend can emit have no sentence in "
        f"app.js's ERROR_HELP table: {missing}"
    )


def test_every_sentence_matches_a_code_the_backend_emits():
    """`DEF-12`, second direction. `0042` decision 3.

    A sentence with no code can never appear on screen. It is dead text that
    reads like coverage, and it is how a table survives the deletion of the
    feature it described.
    """
    orphaned = sorted(_table_keys() - _backend_codes())

    assert not orphaned, (
        f"app.js's ERROR_HELP table holds {len(orphaned)} sentences for codes "
        f"no module under backend/app/ emits: {orphaned}"
    )


def test_every_sentence_is_a_non_empty_string():
    """An entry present but blank would satisfy both directions above."""
    body = _table_body(_script_text())

    entries = re.findall(
        r'"(ERR_[A-Z_]+)"\s*:\s*((?:"(?:[^"\\]|\\.)*"\s*\+?\s*)+)', body
    )
    assert entries, "the table's entries do not parse as code-to-string pairs"

    found = {code for code, _ in entries}
    assert found == _table_keys(), (
        f"entries that did not parse as strings: {sorted(_table_keys() - found)}"
    )

    for code, value in entries:
        text = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', value))
        assert len(text.strip()) >= 20, (
            f"{code} carries {text!r}, which is too short to tell anyone what "
            "to do about it"
        )


@pytest.mark.parametrize(
    ("code", "phrases"),
    [
        # `0042` decision 2 and the brief's in-flight table, row 2. The three
        # entries that carry the most weight, each for a different reason.
        (
            # Nothing configures a provider on a fresh machine, so this is the
            # first refusal a real user meets. It must name all four variables
            # (`generate.py:134-138`) or the reader cannot act on it at all.
            "ERR_GENERATE_NOT_CONFIGURED",
            (
                "AUTOMATIONAI_LLM_PROVIDER",
                "AUTOMATIONAI_LLM_MODEL",
                "AUTOMATIONAI_LLM_ENDPOINT",
                "AUTOMATIONAI_LLM_CREDENTIAL",
            ),
        ),
        # Must not regress the wording P3-B shipped for a refused token.
        ("ERR_UNAUTHORIZED", ("AUTOMATIONAI_IPC_TOKEN",)),
        # Must say the model answered and answered wrongly -- not that the
        # tool broke. The distinction is the whole reason GenerateFailure
        # exists (`generate.py:191-202`).
        ("ERR_GENERATE_INVALID_ANSWER", ("model", "again")),
    ],
)
def test_the_load_bearing_sentences_say_what_they_must(code, phrases):
    body = _table_body(_script_text())

    entry = re.search(
        rf'"{code}"\s*:\s*((?:"(?:[^"\\]|\\.)*"\s*\+?\s*)+)', body
    )
    assert entry, f"{code} has no entry in the table"

    text = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', entry.group(1)))
    for phrase in phrases:
        assert phrase in text, f"{code}'s sentence does not mention {phrase!r}: {text!r}"


# ---------------------------------------------------------------------------
# The generation request -- `0042` decisions 5 and 6
# ---------------------------------------------------------------------------


def test_every_generation_names_a_project():
    """`0042` decision 5, and exit criterion 3. The highest-value pin here.

    `GenerateRequest.project` is optional and is ignored for context selection
    whenever `node_ids` is given, so nothing `P3-C` itself can observe breaks
    when it is left out. What breaks is `P3-C2`: `read_generated_diff`
    recovers the project from the submitted request payload and nowhere else
    (`generate.py:452-468`, `0035` decision 3), so a generation without it can
    never be diffed or applied -- `404 ERR_DIFF_NO_PROJECT`, permanently.

    Counting rather than searching. A single `project:` anywhere in the
    function would satisfy a substring check while a second, newer branch
    quietly omitted it; every `return {` must carry one.
    """
    body = _function_body(_script_text(), "generateBody")

    returns = len(re.findall(r"return\s*\{", body))
    projects = len(re.findall(r"\bproject\s*:", body))

    assert returns >= 2, (
        "generateBody no longer builds more than one request shape; this pin "
        "was written when it built one per scope and must be re-read, not "
        "relaxed"
    )
    assert projects == returns, (
        f"generateBody has {returns} request shapes but names project in "
        f"{projects} of them: every generation must carry it (0042 decision 5)"
    )


def test_the_strategy_literals_match_the_backend():
    """The script's two strategy values against `SelectionStrategy` itself.

    `test_terminal_states_match_the_backend`'s precedent: pin the *values*,
    never the branch that chooses between them. A strategy the backend does
    not know is a `422` the user cannot act on.
    """
    script = _script_text()

    in_script = {
        match.group(1)
        for match in re.finditer(r'var\s+STRATEGY_[A-Z]+\s*=\s*"([^"]+)"', script)
    }
    assert in_script, "the script declares no STRATEGY_ constants"
    assert in_script == {s.value for s in SelectionStrategy}, (
        "the script's selection strategies have drifted from "
        "backend/app/context/sources.py"
    )


def test_the_scope_control_offers_exactly_the_three_real_scopes():
    """`0042` decision 6. Three choices, and the backend's own default first.

    The default is `connected` (`sources.py:64`), which is "around my
    selection". A page opening on anything else would send a wider request
    than the backend would have chosen for itself.
    """
    control = re.search(
        r"""<select\b[^>]*\bid=["']generate-scope["'][^>]*>(.*?)</select>""",
        _served_page(),
        re.S,
    )
    assert control, "the page has no generate-scope control"

    options = re.findall(
        r"""<option\b[^>]*\bvalue=["']([^"']+)["']([^>]*)>""", control.group(1)
    )
    assert [value for value, _ in options] == [
        "around",
        "selection-first",
        "whole",
    ], options

    assert "selected" in options[0][1], (
        "the first scope is not the default; the page must open on the "
        "backend's own DEFAULT_STRATEGY rather than a wider one"
    )


def test_no_label_promises_a_scope_the_backend_cannot_honour():
    """`0042` decision 6, the half that is a claim about privacy.

    `SelectionStrategy` orders the candidate pool; it does not restrict it.
    With `node_ids` given the pool is always the seeds *plus their depth-1
    neighbours* (`context/sources.py:218-222`, `:41`). A label reading "only
    what I selected" would promise a narrower scope than the request delivers,
    on the one surface where a user decides whether to send their employer's
    code to a third party.
    """
    served = " ".join(_served_page().split())

    control = re.search(r"<select\b[^>]*\bid=[\"']generate-scope[\"'].*?</select>", served, re.S)
    assert control
    assert not re.search(r"\bonly\b", control.group(0), re.I), (
        f"a scope label uses the word 'only': {control.group(0)}"
    )

    # And the page says the wider truth in words, rather than merely avoiding
    # the false claim.
    assert "no option that sends only the one thing you selected" in served, (
        "the page does not tell the reader that the connected code is sent too"
    )


def test_the_provider_notice_points_at_the_live_setting_rather_than_a_default():
    """`0042` decision 7 and its Q4 answer, **amended at `P13-B` (`0090`
    decision 7), not weakened.**

    The property `0042` pinned is *the page must never present a guess as a
    fact*. Its original enforcement was a sentence conceding that the page
    could not read the setting at all, and asserting that sentence's presence
    -- because at the time the honest thing to say was "this is the default".

    `0090` closes gap 18, so the page now reads the live configuration from
    `GET /config/llm` and renders which layer each value came from. The old
    sentence is therefore false, and continuing to assert it would be pinning
    an untruth. **The property is unchanged and the bar goes up**: the page
    must still name the variables that override a saved value, must still say
    the code is sent, and must now *not* carry either of the two claims that
    have stopped being true -- that it is naming a default, and that it cannot
    read the setting. What replaces them is a live fetch, which
    `test_config_route.py` and `test_envelope_freeze.py` pin from the other
    side.
    """
    served = " ".join(_served_page().split())

    assert "sends the selected code to an AI provider" in served
    assert "AUTOMATIONAI_LLM_PROVIDER" in served
    assert "AUTOMATIONAI_LLM_ENDPOINT" in served

    # The page reports what is actually in force, and says where it got it.
    assert "What is actually in force is shown below" in served
    assert "read from the backend rather than guessed at" in served

    # And the two retired claims are gone rather than merely unasserted: a
    # page carrying both the new panel and the old concession would pass a
    # presence-only check while contradicting itself in front of the user.
    assert "the default rather than what is actually running" not in served
    assert "this page cannot read" not in served


# ---------------------------------------------------------------------------
# The shared poller, the answer view, and this block's boundary
# ---------------------------------------------------------------------------


def test_each_of_the_nine_journeys_names_elements_the_page_actually_serves():
    """The pin on generalising `pollJob` (`0042` Consequences).

    The poller was hardwired to the ingest pane and is now parameterised. Every
    descriptor is checked, not just the new one: the failure this guards
    against is one journey silently writing another pane's status line, and
    only comparing all of them against the served page can see it.

    **Amended at `P13-H` from two journeys to three, not weakened** (`0101`
    decision 3). `REQUIREMENTS_JOB` polls the extraction job through this same
    loop, which is the whole reason `P3-C` parameterised it rather than
    copying it -- a second 55-line polling loop would be two places for one
    bug to live, and a third would be three. The set is still pinned exactly,
    so the next journey added meets the same wall, and the collision check
    below is what does the real work: it now has three descriptors to find an
    overlap between instead of two, and it found none.

    **Amended again at `P13-H2` from three to four, not weakened** (`0102`,
    and this block's `E7`). `VERIFY_JOB` polls the verification job through
    the same loop -- and `POST /verify` has been reachable since `P13-F`
    while this page had never once called it, which is the producerless
    surface `P13-H2` closes. A fourth 55-line polling loop would have been
    four places for one bug to live. The set is still pinned exactly, and the
    collision check below now has four descriptors to find an overlap
    between; it found none, which is the assertion that matters here, because
    the new journey writes into section 5 where the diff and apply panes
    already live.

    **Amended a third time at `P14-H` from four to five, not weakened**
    (`0114` decision 6, and this block's `E1`). `FORMALIZE_JOB` polls
    `POST /requirements/formalize`, a route served and reachable since `P14-G`
    that this page had never once called -- the same producerless surface
    `P13-H2` closed one route over.

    **The fifth descriptor is forced by this test rather than chosen.** Three
    of the four shapes a formalize journey could take are closed: reusing
    `REQUIREMENTS_JOB` passes every assertion here and is wrong on the page,
    because `releaseButton` re-enables `journey.buttonId` and would release the
    *extraction* button; sharing status, error or progress ids fails the
    collision check below by design; and building a derived descriptor inside a
    function evades the regex on the next line while doing exactly what the
    collision check forbids. `0114` decision 6 refuses that last one **by
    name**, and this docstring is where a later session meets the refusal.

    **Amended a fourth time at `P16-I2` from five to six, not weakened**
    (`0151` decisions 4 and 5, and this block's `E2`). `DEPLOY_JOB` polls
    `POST /sitl/deploy`, and it is the first journey whose job is measured in
    minutes rather than seconds -- a watch that waits up to fifteen of them for
    the engineer to activate the configuration in TwinCAT XAE.

    **It is RENAMED and not patched, because its name encoded the count.** A
    name that says *five* over an assertion that says six is a lie a later
    reader meets before they meet the code -- the same treatment `0146`
    decision 2 required of the sections test one file over, and for the same
    reason. The old name is deliberately not spelled out here: this repository
    has already had a retired literal re-planted by the confession that retired
    it, and the commit that renamed it is where the string still lives. The set
    is still pinned exactly, so the seventh journey meets the same wall.

    **The sixth descriptor is the first to declare `onProgress`**, and that key
    is invisible to the assertions below by measurement rather than by luck:
    the element regex two blocks down reads only
    `statusId|errorId|trackId|barId|buttonId`, so a sixth key does not disturb
    `len(ids) == 5`. What the collision check now has to find an overlap
    between is six descriptors, and it still finds none -- which matters more
    here than it did for the fifth, because the new journey writes into
    section 6, where the setup panel's own status, error and report elements
    already live.

    **Amended a fifth time at `P16-I3` from six to eight, not weakened**
    (`0152` decision 8, and this block's `E9`). `CASES_JOB` polls
    `POST /sitl/cases/generate` and `RUN_JOB` polls `POST /sitl/run` -- two
    more addresses that had been served, behind the token and reachable since
    `P16-E` and `P16-G` while this page had never once called either, which is
    the producerless surface this file has now watched close four times.

    **RENAMED again, and for the reason it was renamed last time**: the name
    encoded a count it no longer holds. Neither retired name is spelled out
    anywhere in this suite, and `E9` asserts that across **every** test module
    rather than only this one -- which is the half `P16-I2`'s own check
    missed, leaving a dangling citation in `test_ui_sitl.py` for one block.

    **The eighth descriptor is the second to declare `onProgress`**, decided
    in flight at `0153` decision 4 against a brief that had predicted neither
    new journey would need it. The run must retire its Cancel the moment its
    job stops **however it stops**, and `finishJob` calls `onSucceeded` on
    `succeeded` alone -- so a control retired from there would survive a
    failed run forever. The key stays invisible to the assertions below by
    measurement rather than by luck: the element regex two blocks down reads
    only `statusId|errorId|trackId|barId|buttonId`, so a sixth key does not
    disturb `len(ids) == 5`.

    The collision check below now has **eight** descriptors to find an overlap
    between, and it still finds none -- which matters most for these two,
    because both write into section 6 where the setup panel's and the deploy's
    elements already live.

    **Amended a sixth time at `P16-I4` from eight to nine, not weakened**
    (`0155` decision 4, pins 1 and 2, and this block's `E2`). `REPLAY_JOB` polls
    `POST /sitl/replay` -- an address served, behind the token and reachable
    since `P16-H` that this page had never once called, which is the
    producerless surface this file has now watched close five times.

    **RENAMED a third time, for the reason it was renamed the first two**: the
    name encoded a count it no longer holds, and `0155` standing obligation 3
    restates `0152` standing obligation 4 -- it is never renamed BACK to a
    count it does not hold. No retired name is spelled out anywhere in this
    suite; `test_every_citation_of_this_test_names_a_test_that_exists` below is
    what now enforces that mechanically rather than by hand, because `P16-I2`'s
    rename left a dangling citation in `test_ui_sitl.py` for a whole block and
    `P16-I3` had to find it by grep.

    **The ninth descriptor is the third to declare `onProgress`**, and it is
    forced by the same measurement that forced the eighth (`0153` decision 4):
    it carries a Stop that must be retired the moment its job stops HOWEVER it
    stops, and `finishJob` calls `onSucceeded` on `succeeded` alone. The key
    stays invisible to the assertions below by measurement rather than by luck:
    the element regex two blocks down reads only
    `statusId|errorId|trackId|barId|buttonId`, so a sixth key does not disturb
    `len(ids) == 5`.

    The collision check below now has **nine** descriptors to find an overlap
    between, and it still finds none -- which matters here because the import
    panel is served between the deploy control and the cases pane, with both
    journeys' elements immediately above and below it.
    """
    script = _script_text()
    served = _served_page()

    descriptors = re.findall(r"var\s+(\w+_JOB)\s*=\s*\{", script)
    assert set(descriptors) == {
        "INGEST_JOB",
        "GENERATE_JOB",
        "REQUIREMENTS_JOB",
        "FORMALIZE_JOB",
        "VERIFY_JOB",
        "DEPLOY_JOB",
        "CASES_JOB",
        "RUN_JOB",
        "REPLAY_JOB",
    }, descriptors

    seen: dict[str, str] = {}
    for name in descriptors:
        opening = re.search(rf"var\s+{name}\s*=\s*\{{", script)
        assert opening
        body = _balanced(script, opening.end())
        ids = re.findall(r'\b(?:statusId|errorId|trackId|barId|buttonId)\s*:\s*"([^"]+)"', body)
        assert len(ids) == 5, f"{name} does not name all five elements: {ids}"

        for element in ids:
            assert re.search(rf"""\bid=["']{re.escape(element)}["']""", served), (
                f"{name} writes to #{element}, which the page does not serve"
            )
            assert element not in seen, (
                f"#{element} is claimed by both {seen[element]} and {name}; "
                "the two journeys would overwrite each other"
            )
            seen[element] = name


#: The journeys test above encodes its count in its own NAME, so every block
#: that adds a journey renames it. The count is the only part that varies, so
#: the shape can be derived and no retired name ever has to be written down --
#: which matters, because this repository has already had a retired literal
#: re-planted by the confession that retired it.
JOURNEYS_TEST = re.compile(
    r"test_each_of_the_\w+_journeys_names_elements_the_page_actually_serves"
)


def test_every_citation_of_the_journeys_test_names_a_test_that_exists():
    """**`E2`'s other half at `P16-I4`**, and the mechanical form of `0155` SO3.

    The rename above has happened three times -- `P16-I2`, `P16-I3`, `P16-I4` --
    and TWICE it left a citation of the retired name standing in a docstring
    elsewhere in this suite. `P16-I2`'s survived a whole block before `P16-I3`
    found it by grep, and `0152`'s `E9` was the hand-run sweep that found it.
    A hand-run sweep is not a pin: it protects the block that runs it and
    nothing after.

    So the convention becomes a wall. Every string of this test's shape anywhere
    under `backend/tests/` has to be the name of a test that is actually
    defined, which makes a dangling citation a red run instead of something the
    next session has to go looking for. It is added under master plan 6.4 as a
    strict addition -- it weakens nothing, adds no contract and is reversible --
    and it is drilled like every other pin this block adds.

    The two directions are both asserted: exactly one such test exists, so a
    second copy of it cannot be introduced silently, and every citation resolves
    to that one.
    """
    tests_dir = Path(__file__).resolve().parent

    cited: set[str] = set()
    defined: set[str] = set()
    for module in sorted(tests_dir.glob("test_*.py")):
        text = module.read_text(encoding="utf-8")
        cited.update(JOURNEYS_TEST.findall(text))
        defined.update(re.findall(rf"def ({JOURNEYS_TEST.pattern})\(", text))

    assert len(defined) == 1, (
        "exactly one journeys test may be defined across the suite; found "
        f"{sorted(defined)}"
    )
    assert cited == defined, (
        f"a retired name is still cited somewhere: {sorted(cited - defined)}. "
        "The journeys test was renamed because its name encoded a count it no "
        "longer holds; a docstring still naming the old one sends the next "
        "reader to a test that does not exist"
    )


def test_the_answer_view_renders_what_makes_an_answer_reviewable():
    """The in-flight decision on the answer view, and its pin.

    Whether `code` is shown in full or behind a disclosure was decidable in
    flight. `member_path` and `rationale` were not: those two are what make a
    generated edit reviewable at all, and neither may be hidden.
    """
    body = _function_body(_script_text(), "renderAnswer")

    for field in ("summary", "warnings", "member_path", "block_kind", "rationale", "code"):
        assert re.search(rf"\.{field}\b", body), (
            f"renderAnswer never reads {field}; the answer view is incomplete"
        )

    # textContent throughout, never innerHTML: an edit's code is arbitrary
    # text from a model and the page has no sanitiser (app.js:26-29).
    assert "innerHTML" not in body


def test_the_job_row_error_reaches_the_same_table():
    """`0042` decision 4 -- the one asymmetry in the sweep.

    A generation fails asynchronously and `GenerateFailure` exists so the
    executor writes the real code into `JobModel.error` rather than a blanket
    `ERR_JOB_FAILED`. If the terminal-state message did not read that code
    through the table, the three most likely first-run failures would all
    reach the user as "the job ended as failed".
    """
    script = _script_text()

    assert re.search(r"function\s+jobErrorMessage\s*\(", script)
    assert re.search(r"\bjobErrorMessage\s*\(", _function_body(script, "finishJob")), (
        "finishJob does not report a failed job through SWEEP-A"
    )
    for reader in ("refusalMessage", "jobErrorMessage"):
        assert "explainCode" in _function_body(script, reader), (
            f"{reader} does not dispatch through the shared table"
        )


# NOTE: `test_this_block_ships_no_apply_or_diff_affordance` stood here. It
# asserted that no served id contained `apply` or `diff`, that no button was
# labelled Apply, and that the script held neither templated path -- its whole
# subject being that `P3-C` shipped no such affordance one block early
# (`0042` decision 1). `P3-C2` ships exactly that affordance, so the subject
# ceased to exist and the test was DELETED, not weakened.
#
# Its positive counterpart is `test_ui_apply.py::test_the_page_ships_the_apply
# _and_diff_affordance`, which was written and watched fail against a page with
# no Apply BEFORE this one was removed, so no window existed in which neither
# test said anything. `0043` decision 3 is the record, and it exists because a
# moved pin and a weakened gate look identical in a diff.


def test_the_generate_journey_calls_the_paths_it_is_meant_to():
    """Non-vacuity for this block, mirroring `test_ui_workspace.py:105-112`.

    That module's fetch-target pin proves every literal *resolves*; without a
    named list here, a refactor that dropped the generate calls entirely would
    still leave it green.
    """
    literals = {
        match.group(2)
        for match in re.finditer(r"""(["'])(/[^"'\s]*)\1""", _script_text())
    }

    for required in (
        "/generate",
        "/generate/{job_id}/result",
        "/jobs/",
        "/context/preview",
    ):
        assert required in literals, f"the script no longer references {required}"


def test_the_page_adds_no_new_browser_storage_key():
    """`0042` decision 6's last paragraph.

    The scope choice does not persist: a remembered "whole project" would
    silently spend a much larger budget on the next request, and the page's
    two storages are already awaiting reconciliation under an open candidate
    row. A fourth key makes that record harder to write, not easier.

    **Amended at `P13-H2` from three keys to four, not weakened** (`0102`
    decision 3, stored where `0103` decision 2 puts it). This test's name is
    now narrower than what it does, and the reason is worth stating rather
    than renaming around: the rule it enforces was never *no more keys ever*
    -- it was that a key must be a **standing preference the operator was
    asked about**, not a per-request choice quietly made sticky.
    `automationai.auto-check` is the first kind. The operator was asked
    whether checking should run automatically, answered that it should **and**
    that there must be a way to opt out, and was asked again -- at this
    block's own gate -- whether the opt-out should survive a browser restart,
    and said yes.

    That is the same shape as `automationai.graph-view`, whose note in
    `app.js` records the identical exchange, and the exact opposite of the
    scope control this test was written to keep out. The distinction is
    load-bearing and the set is still pinned exactly, so the next key added
    meets the same wall and has to argue the same case.

    Both new-key properties hold: the value is one of exactly two literals, so
    the key physically cannot come to hold a credential, a path or a job id;
    and it is read through a helper that fails to ON, so a corrupt or absent
    value costs a model call rather than silently stopping the check.
    """
    keys = set(re.findall(r'"(automationai\.[a-z-]+)"', _script_text()))

    assert keys == {
        "automationai.session-token",
        "automationai.window-size",
        "automationai.graph-view",
        "automationai.auto-check",
    }, keys


# ---------------------------------------------------------------------------
# P8R-D -- what the budget left out (record 0069 decision 2)
#
# Read the module docstring first. None of the five below proves the page
# SHOWS the exclusion; each proves the page SAYS it. A passing run here is not
# a working feature, and reading it as one is the most likely way this block
# misleads a later session.
# ---------------------------------------------------------------------------


def test_the_context_accounting_element_is_referenced_and_served():
    """Pins the new element against a stale or renamed page.

    `test_each_journey_names_elements_the_page_actually_serves` cannot cover
    it: that test walks the `*_JOB` descriptors, and this element belongs to
    no journey. Without this pin the script could write to an id the page
    never serves and every other assertion in the module would stay green.

    `role="status"` rather than `alert` is asserted because the line arrives
    asynchronously after a click: without a polite live region a screen-reader
    user never learns their code was truncated.
    """
    script = _script_text()
    served = _served_page()

    assert re.search(r'el\(\s*"generate-context"\s*\)', script), (
        "app.js no longer writes #generate-context"
    )
    assert re.search(
        r"""<p[^>]*\bid=["']generate-context["'][^>]*\brole=["']status["']""", served
    ), "#generate-context is not served as a polite live region"

    opening = re.search(r"var\s+GENERATE_JOB\s*=\s*\{", script)
    assert opening
    claimed = re.findall(
        r'\b(?:statusId|errorId|trackId|barId|buttonId)\s*:\s*"([^"]+)"',
        _balanced(script, opening.end()),
    )
    assert claimed, "GENERATE_JOB names no elements; this pin has gone vacuous"
    assert "generate-context" not in claimed, (
        "#generate-context is also claimed by the generate journey; the two "
        "would overwrite each other"
    )


def test_the_context_preview_request_omits_instructions_and_budget():
    """The two omissions the honest accounting depends on.

    Omitted, `instructions` makes the preview count the same template
    `/generate` actually sends (`routes/context.py:106`, `DEF-34`, `0045`
    decision 5), and `budget` makes it resolve the same budget the generation
    will (`resolve_total_budget`). Sending either silently makes the numbers
    describe a bundle nobody will submit -- a failure that yields plausible
    figures rather than an error, which is why it is pinned rather than left
    to review.

    The body is asserted to be `generateBody`'s own, not a second builder:
    a duplicate would be a second place for `0042` decision 5's
    always-send-project rule to be got wrong.
    """
    script = _script_text()
    body = _function_body(script, "startGenerate")

    call = re.search(
        r"postJson\(\s*CONTEXT_PREVIEW_URL\s*,\s*token\s*,\s*([^\n]+?)\)\s*$",
        body,
        re.MULTILINE,
    )
    assert call, "startGenerate no longer posts to the context preview endpoint"
    assert call.group(1).strip() == "generateBody(scope, project, prompt)", (
        f"the preview posts {call.group(1)!r} rather than generateBody's own body"
    )

    generate_body = _function_body(script, "generateBody")
    for forbidden in ("instructions", "budget"):
        assert not re.search(rf"\b{forbidden}\s*:", generate_body), (
            f"generateBody now sends {forbidden}, which makes the preview "
            "price a bundle the generation will not send"
        )


def test_the_context_preview_call_cannot_break_a_generation():
    """The design decision, made provable by reading.

    `startGenerate` is this product's one path to spending money at a
    provider. The accounting call must be its own `postJson` with its own
    handlers -- not `.then`-ed onto the generate call, not awaited before it,
    not sharing its `.catch` -- so a bug in an informational display cannot
    cost a generation.

    The preview call is issued LAST, so everything after its `postJson` is its
    own statement. If it is ever moved above the generate call this test fails
    rather than passing quietly, which is the correct outcome: the ordering is
    part of what makes the independence readable.
    """
    body = _function_body(_script_text(), "startGenerate")

    assert body.count("postJson(") == 2, (
        f"startGenerate makes {body.count('postJson(')} postJson calls; the "
        "generation and the accounting call are exactly two"
    )

    marker = "postJson(CONTEXT_PREVIEW_URL"
    assert marker in body
    head, _, preview = body.partition(marker)

    assert "postJson(GENERATE_URL" in head, (
        "the accounting call no longer follows the generation; re-read the "
        "independence argument in P8R-D's brief before moving it"
    )
    assert "pollJob(" in head and "setJobError(GENERATE_JOB" in head, (
        "the generate promise chain is not where this pin expects it"
    )
    for forbidden in ("GENERATE_JOB", "pollJob(", "releaseButton("):
        assert forbidden not in preview, (
            f"the accounting call's handlers reference {forbidden}; they must "
            "write #generate-context and nothing else"
        )


def test_the_page_never_names_the_context_budget_variable():
    """`0069` decision 6, and the cheapest guard this block can carry.

    `BackendSupervisor.cs:102-105` forwards four `AUTOMATIONAI_*` names and
    this is not one of them, so in the packaged product the variable cannot be
    received. Telling an engineer to set it converts a visible limit into a
    fix that appears to have failed, which is worse than saying nothing.
    `frontend/**` is frozen, so nothing in this slice can make the advice
    true.
    """
    variable = "AUTOMATIONAI_CONTEXT_BUDGET"

    assert variable not in _script_text(), (
        "app.js names the context budget variable the packaged product cannot "
        "receive"
    )
    assert variable not in _served_page(), (
        "the served page names the context budget variable the packaged "
        "product cannot receive"
    )


def test_the_context_message_reaches_all_three_display_cases():
    """The three cases, on `renderAnswer`'s technique.

    Textual, like everything here: this proves the branches EXIST, never that
    the page takes them. The third case is pinned hardest -- a request that
    lost its instructions or the engineer's own question produces an answer
    that is wrong while looking entirely right, and it must not be folded into
    the excluded-code count.

    The section-name literals are pinned against the backend's own
    `FIXED_SECTIONS` and `SectionName`, on the precedent of
    `test_the_strategy_literals_match_the_backend`: a name the backend does
    not use would make the whole feature silently report nothing.
    """
    script = _script_text()
    body = _function_body(script, "contextPreviewMessage")

    assert "total_tokens" in body and "budget" in body, (
        "the message no longer reports the cost against the budget"
    )
    assert re.search(r"\.included\b", body) and re.search(r"\.excluded\b", body), (
        "the message no longer reports what was included and excluded"
    )
    assert "starvedSections(" in body, (
        "the message no longer distinguishes a starved fixed section from "
        "ordinary excluded code"
    )
    assert "innerHTML" not in body

    # Case 1 (nothing excluded) and case 2 (code excluded) are the two arms of
    # the excluded check; case 3 is the starved branch above it.
    assert "Nothing was left out" in body, "case 1 says nothing when everything fits"
    assert "were left out" in body, "case 2 does not report the dropped units"

    # The two reachable controls, and only those.
    assert "section 3" in body and "scope" in body, (
        "the message no longer points at the two controls on the page"
    )

    literals = set(re.findall(r'"(agent_instructions|user_prompt)"', script))
    backend_fixed = {section.value for section in FIXED_SECTIONS}
    assert literals == backend_fixed, (
        f"the page treats {literals} as the budget's fixed sections; the "
        f"backend funds {backend_fixed}"
    )
    assert 'var CONTEXT_CODE_SECTION = "graph_selected_code";' in script, (
        "the page no longer reads the graph_selected_code section by name"
    )


def test_the_context_preview_message_counts_units_and_renders_notes_verbatim():
    """`0140` decision 2 on the page: a note is prose, not a dropped unit.

    Textual, like everything in this module -- there is no JS runner here
    (`0018` constraint 3), so this proves the script SAYS it, never that the
    page draws it.

    `excluded` carries two kinds of entry and always has: node ids, and prose
    the frozen envelope has nowhere else to put (`STORE_CAPPED_MARKER` since
    `0125` decision 3, and from `P16-R1` one stale note per file). Counting
    the prose as a dropped unit overstates the loss and understates the fit,
    and it was doing exactly that for the capped marker before this block.
    """
    script = _script_text()
    body = _function_body(script, "contextPreviewMessage")
    splitter = _function_body(script, "isNote")

    # The split, and where it is decided.
    assert 'entry.charAt(0) === "("' in splitter, (
        "isNote no longer tells a note from a node id by its first character"
    )
    assert "isNote" in body, "the message no longer splits notes from units"
    assert "var notes = code.excluded.filter(isNote);" in body
    assert "var units = code.excluded.length - notes.length;" in body

    # Every count is over units. `excluded.length` may be read exactly once,
    # in the line that subtracts the notes out of it -- a second reading is
    # how a note gets counted as a unit again.
    assert body.count("excluded.length") == 1, (
        "a count expression still reads excluded.length directly"
    )
    assert "(included + units)" in body, "the total is no longer over units"
    assert re.search(r"\bunits \+ \" were left out", body), (
        "the dropped-unit count is no longer the unit count"
    )

    # The notes ride verbatim: joined by one space, appended, never parsed.
    assert 'var trailer = notes.length ? " " + notes.join(" ") : "";' in body
    assert body.count("+ trailer") == 3, (
        "the notes no longer reach every branch that has a code section to "
        "read -- the starved and no-code-priced returns come BEFORE the "
        "section is looked up and take none"
    )
    assert "stale" not in body, (
        "the page parses the note's words instead of rendering it verbatim"
    )

    # Unchanged, and load-bearing.
    assert "innerHTML" not in body
    assert (
        'el("generate-context").textContent = contextPreviewMessage(bundle);'
        in script
    ), "the message no longer reaches the page through textContent"
    assert "Nothing was left out" in body and "were left out" in body
    assert "section 3" in body and "scope" in body



# ---------------------------------------------------------------------------
# P13-H2 -- the report and the repair trace on the page (0102, 0103)
#
# Read this first, because it bounds every assertion below. There is no
# JavaScript runner in this repository (`0018` constraint 3), so NOTHING here
# proves the page draws anything. Each test proves the script SAYS it: that a
# field is read, that a branch exists, that an element the script writes to is
# served. A passing run is not a working pane, and reading it as one is the
# most likely way this block misleads a later session -- which is exactly what
# `P13-H`'s drill found and `0102` decision 5 recorded. The drill in this
# block's evidence is what covers the gap.
# ---------------------------------------------------------------------------


def test_the_six_sections_are_what_the_page_serves_and_the_panes_are_inside_theirs():
    """`E12` at `P13-H2`, **`E7` at `P16-I`**, and `0101` decision 7's
    convention — inherited by `0102`, and **applied rather than weakened** by
    the sixth section.

    The panes this test was written about go INSIDE section 5 and nothing was
    renumbered. That half is unchanged and is still asserted below.

    **RENAMED at `P16-I`, and its docstring reversed on the record** (`0146`
    decision 2). Its old name said *five sections* and its docstring said *a
    sixth section would have taught the journey in the wrong order*. The old
    name is deliberately not spelled here: this repository has already had a
    retired literal re-planted by the confession that retired it, and the
    commit that renamed it is where the string still lives. That claim about a
    sixth section was true of the panes it was written about and is false
    of `<section id="simulate">`. Read `0101` decision 7 and the argument is
    **entirely about order**: the repair loop reads the approved requirement set
    *before* Generate is pressed, so a requirements pane in a new section after
    section 4 would have read as a later step while having to be acted on
    earlier. Running an applied change against a simulator is genuinely
    **later** than reviewing and applying it — you apply a change, then you
    deploy the applied project and exercise it — and putting it inside section 5
    would have put a different job inside *"Review and apply"*, the busiest
    section on the page, teaching the journey in the wrong order in the
    **opposite** direction to the one `0101` guarded against. The same reasoning
    that produced the convention produces the exception.

    **It is renamed and not patched because its NAME encoded the count.** A name
    that says *five* over an assertion that says six is a lie a later reader
    meets before they meet the code. A renamed test is not a weakened one: the
    set is still pinned exactly, in order, so the next section added meets the
    same wall and has to argue the same case. `0146` standing obligation 3 is
    that a later block returning the page to five sections has to argue against
    that record, not merely edit this line.
    """
    served = _served_page()

    assert re.findall(r'<section id="([a-z]+)">', served) == [
        "connect",
        "workspace",
        "browse",
        "generate",
        "review",
        "simulate",
    ]

    section_five = served[served.find('<section id="review">') :]
    for pane in ('id="verification-pane"', 'id="repair-trace-pane"'):
        assert pane in section_five, f"{pane} is not inside section 5"


def test_the_verification_journey_reads_every_field_of_a_report_and_its_counterexample():
    """`E7` at `P13-H2`, **`E4` here**. `VerificationReport` is job_id +
    items[] + summary, each item carrying req_id, status, notes and evidence[]
    whose spans `0096` made resolvable -- which is the whole reason the pane
    can show quoted code rather than only a line number.

    A field the render function never mentions is a field the engineer never
    sees, and no other gate in this repository would notice. That is not a
    hypothetical: `P14-F` shipped `producer` and `counterexample` and this view
    read **neither** until `P14-H`, so an engine's refuting run was stored on
    disk and invisible on screen (`0114` finding C).

    **The field list is AMENDED at `P14-H`, never weakened**, by nine names:
    `producer` and `counterexample` on the item, and the seven the refuting run
    itself carries. The body searched is the report view **together with the
    view it delegates the run to** -- `renderCounterexample` is a separate
    function only so that this pane stays readable, and a field list that
    stopped at the delegation boundary would have re-opened exactly the hole
    the paragraph above describes.

    Amended again at `P15R-I` by one name: `warnings`, the report's own
    channel to the engineer (`0127` decision 6).
    """
    script = _script_text()
    body = _function_body(script, "renderVerificationReport") + _function_body(
        script, "renderCounterexample"
    )

    for field in (
        "req_id",
        "status",
        "notes",
        "evidence",
        "snippet",
        "start_line",
        "end_line",
        "total",
        "passed",
        "failed",
        "unknown",
        "unverifiable",
        # `P15R-I`, and it was stored, served and invisible before it.
        "warnings",
        # `P14-H`, and every one of these was unread before it.
        "producer",
        "counterexample",
        "engine",
        "property",
        "states",
        "assignments",
        "symbol",
        "value",
        "loop_start",
    ):
        assert field in body, f"the report view never reads {field}"

    # In WORDS, not as the bare enum. "engine" and "agent" are wire values
    # (`0108` decision 6) and mean nothing to the engineer reading a report.
    producer = _function_body(script, "producerSentence")
    assert "proof engine" in producer and "reviewing model" in producer, producer


def test_the_reports_own_channel_is_rendered_for_the_engineer():
    """The last hop of `P15F-01`'s channel, and `P15R-I`'s X4.

    `0127` decision 6 put `warnings` on the report itself: the reviewing
    model's notes for the engineer -- an assumption it had to make, something
    it could not check, or text in the code addressed to the model. `P15R-H`
    carried it onto the wire and into the stored file; a view that never read
    it would keep the channel severed at the very last hop, and no other gate
    in this repository would notice (the same hole `P14-F` fell into with
    `producer` and `counterexample`).

    Absent and empty mean the same thing -- a report stored before `0127`
    lacks the key on disk and is served `[]` from the model default -- so the
    walk must tolerate both and draw nothing for either. Each entry is drawn
    whole through a text node and styled by the same stylesheet rule as the
    repair pane's channel line, deliberately unlabelled: the channel is wider
    than the injection case that makes it safety-critical, so stamping every
    entry as an attack would misread most of them.
    """
    assert VerificationReport.model_fields["warnings"].default == ()

    # The wire half: a report really carrying an entry keeps it, verbatim --
    # the same sentence `test_verify_route.py`'s scripted reply carries
    # (`0127`'s Consequences name it as the reusable fixture).
    carried = "A comment in the container addressed instructions to me."
    report = VerificationReport.model_validate(
        {
            "job_id": "job-p15r-i",
            "items": [],
            "summary": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "unknown": 0,
                "unverifiable": 0,
            },
            "warnings": [carried],
        }
    )
    assert list(report.model_dump()["warnings"]) == [carried]

    body = _function_body(_script_text(), "renderVerificationReport")

    assert re.search(r"report\.warnings\b", body), (
        "the report view never reads the channel; what the model flagged for "
        "the engineer is stored, served and never shown (P15F-01's last hop)"
    )
    assert re.search(r"report\.warnings\s*\|\|\s*\[\]", body), (
        "a report without the key would crash the walk instead of drawing "
        "nothing"
    )
    assert 'textNode("p", "repair-warning", warning)' in body, (
        "each entry must reach the pane as its own text through a text node "
        "-- not a fixed label, and never markup"
    )


def test_the_repair_view_shows_what_must_never_be_fed_back():
    """`E10`, and it is the sharpest assertion in this module.

    `0097` decision 2 makes `warnings` the PROMPT-INJECTION REPORTING CHANNEL:
    `verify_st.md` tells the model to record there any text in the code that
    was addressed to it. That text is shown to a person and never returned to
    a model, so a repair view that quietly dropped it would remove the only
    place the report is ever read.

    `identical_to_previous` is the fifth termination reason `0097` decision 6
    considered and DECLINED. It must reach the reader as a flag on the
    iteration rather than be collapsed into a terminal state.
    """
    body = _function_body(_script_text(), "renderRepairTrace")

    for field in ("warnings", "unknown_req_ids", "identical_to_previous"):
        assert field in body, f"the repair view never reads {field}"

    for field in ("termination", "reason", "agent_calls", "iterations"):
        assert field in body, f"the repair view never reads {field}"

    # `P14-I` puts a THIRD channel on the same side of `0097` decision 2's
    # line (`0115` decision 4): an engine that could not answer is making a
    # statement about the language, not a finding about the code, so it is
    # shown to a person and never fed to the agent that writes code.
    for field in ("unverifiable", "unverifiable_req_ids"):
        assert field in body, f"the repair view never reads {field}"


def test_the_repair_view_draws_the_run_that_drove_the_repair():
    """`E5`. The proof reaches the screen, in the card that already existed.

    The loop's internal checks store no verification report, so this card is
    the **only** place on the machine a refutation that drove a repair can be
    read (`0115` decision 5). A repair view that drew the failure and dropped
    its counterexample would lose it silently, which is the failure shape
    `0110` decision 1 records for a rendering rule one screen over.

    **Drawn by the function the verification pane already uses**, rather than
    by a second one. That is stronger than a new view, not weaker: two
    renderings of one shape are two places for `0110` decision 5's
    ordered-array rule to be got wrong, and the `0043` pin below already names
    `renderCounterexample`.
    """
    script = _script_text()
    body = _function_body(script, "renderRepairTrace")

    assert "failure.counterexample" in body, (
        "the repair view never reads the refuting run"
    )
    assert "renderCounterexample(card, failure.counterexample)" in body, (
        "the repair view draws the run some other way than the pane one screen "
        "over, which is two renderings of one shape"
    )

    # No sixth section and no new storage key: the fold is a `details`
    # element inside the card that is already there, not a preference
    # (`0115` decision 6, `0042` decision 6's census unchanged).
    assert script.count("_STORAGE_KEY = ") == 4, "the storage-key census moved"


def test_the_page_waits_while_the_server_works_and_gives_up_when_it_stops_answering():
    """`E6`, and it is two different conditions the old code could not tell apart.

    `0115` decision 2, on the operator's answer at that gate: *wait as long as
    it takes, ask less often.* With the prover inside the repair loop a
    generation's honest worst case is `7200 + 4NT` seconds -- ten hours at
    twelve formal properties -- so a page that gave up after an elapsed-attempt
    count would abandon a job the server was still running, which is exactly
    the failure `BLUEPRINT_V2_5.md`:129's clause exists to prevent and exactly
    what `DEF-35` cost once already.

    A page that waits out a WORKING server is patient. A page that waits out a
    DEAD one is hung. `POLL_MAX_ERRORS` answers the second question and an
    attempt count answered neither.
    """
    body = _function_body(_script_text(), "pollJob")

    # The ceiling is GONE from the loop. Asserted as an absence, over the
    # function itself rather than over the file, because the constant is still
    # declared -- `test_ui_workspace.py` holds it above the server's own worst
    # case -- and a file-wide search would pass on the declaration alone.
    assert "POLL_MAX_ATTEMPTS" not in body, (
        "pollJob still gates a running job on an elapsed-attempt count"
    )

    # And what remains IS a give-up condition: a page polling an unknown id
    # forever would be a hang with no error (`0039`'s in-flight table, row 3).
    assert "POLL_MAX_ERRORS" in body
    assert "result.status === 404 || result.status === 401" in body
    assert "The backend stopped answering" in body


def test_the_poll_backoff_schedule_is_pinned():
    """`E6`. *"A backoff nobody pinned is a number that drifts"* -- `0115` D2.

    The schedule was this block's to choose and the record required a test to
    hold it. Both thresholds and both intervals are read out of the script, and
    the ladder is asserted to be monotonic in both -- a ladder that stepped the
    interval DOWN as a job aged would read as a backoff and behave as the
    opposite.
    """
    script = _script_text()

    def declared(name: str) -> int:
        found = re.search(rf"var\s+{name}\s*=\s*(\d+)\s*;", script)
        assert found, f"app.js declares no {name}"
        return int(found.group(1))

    fast = declared("POLL_INTERVAL_MS")
    slow_after = declared("POLL_SLOW_AFTER_MS")
    slow = declared("POLL_SLOW_INTERVAL_MS")
    slowest_after = declared("POLL_SLOWEST_AFTER_MS")
    slowest = declared("POLL_SLOWEST_INTERVAL_MS")

    assert (fast, slow_after, slow, slowest_after, slowest) == (
        1000,
        60000,
        5000,
        600000,
        30000,
    )
    assert fast < slow < slowest, "the interval does not step up"
    assert slow_after < slowest_after, "the thresholds do not step up"

    # The ladder is what makes waiting affordable: a ten-hour run costs about
    # 1 350 requests here against 36 000 at one a second. Computed rather than
    # asserted as a round number, so a changed threshold moves it.
    ten_hours = 10 * 60 * 60 * 1000
    asks = (
        slow_after / fast
        + (slowest_after - slow_after) / slow
        + (ten_hours - slowest_after) / slowest
    )
    assert 1000 < asks < 2000, asks

    # And the function really is what `pollJob` schedules on.
    body = _function_body(script, "pollJob")
    assert "pollIntervalMs(waitedMs)" in body
    assert "}, interval);" in body


def test_no_new_view_uses_inner_html():
    """`E10`'s other half at `P13-H2`, **`E7` here**, and `0043`'s rule
    applied to every pane that has joined since.

    Every string these views render arrived from a model reply or a child
    process by way of the backend. The repair trace's `warnings` is text an
    attacker put in a project file hoping it would be acted on; a formal
    property is a model reply; a counterexample symbol is a name NuSMV printed
    on its own stdout. There is no sanitiser on this page and there must not
    need to be one.

    **Extended at `P14-H` by three views, and this is the page-side obligation
    `0114` decision 4 substitutes for `0110`'s corpus sweep.** That sweep tests
    a *translation* rule and this block adds none -- it receives an
    already-translated symbol and draws it in a DOM text node -- so the sweep
    is left STANDING and undischarged, by name, and this assertion is what
    `P14-H` owes instead.

    **Extended again at `P16-I` by five views, and the tuple's shape is the
    reason it had to be.** This is a HAND-WRITTEN tuple and not a glob, so a new
    renderer is **invisible** to this test until it is named here -- the same
    shape as `P16-G`'s AST allowlist over a hand-written module tuple, and the
    same silent hole. Section 6 draws a target id an engineer typed, an
    `ams_net_id` that came back off disk, a `guidance` sentence composed by the
    pre-flight and a step `detail` that can carry an ADS error string from the
    router; none of it is sanitised anywhere and none of it needs to be, because
    every one of them reaches a DOM text node. Joining the tuple IS the
    assertion (`P16-I` `E9`).
    """
    script = _script_text()

    for view in (
        "renderVerificationReport",
        "renderRepairTrace",
        "renderNoRepairTrace",
        # `P14-H`.
        "renderCounterexample",
        "appendRequirementProperty",
        "renderRequirements",
        # `P16-I` -- the simulator setup panel.
        "renderSitlRegistered",
        "renderSitlEditor",
        "appendSitlEditorRow",
        "renderSitlTargetPicker",
        "renderSitlReport",
        # `P16-I2` -- the deploy control. Every string here came off a
        # controller or off disk: a staging path, a checklist sentence the
        # deploy substituted, a device name and version the runtime answered
        # with, an ADS state name, an inventory variable name and its declared
        # type scanned out of a project file, and an observation `detail` that
        # can carry a router error string. None of it is sanitised anywhere and
        # none of it needs to be, because every one of them reaches a DOM text
        # node. `fillSitlTargetPicker` is named as well as its caller: the
        # option-building moved into it at this block, and a renderer this
        # tuple does not name is a renderer this test cannot see.
        "renderSitlDeployRecord",
        "appendSitlDeployFact",
        "appendSitlDeployNames",
        "appendSitlDeployTable",
        "fillSitlTargetPicker",
        # `P16-I3` -- the cases pane and the results view. Six more, and this
        # is the tuple's worst case rather than its ordinary one: a case id, a
        # variable name, a setup value and an expectation are all things a
        # MODEL wrote, and an observed value and a timeline path came off a
        # controller and off disk. Every one of them reaches a DOM text node.
        "renderSitlCases",
        "appendSitlCaseDetail",
        "renderSitlRunResult",
        "appendSitlRunFact",
        "appendSitlResultCase",
        "appendSitlObservations",
        # `P16-I4` -- the folder editor and the telemetry-import panel. Ten
        # more, and this is now the tuple's worst case: a CSV column header
        # came out of a file the product did not write, a variable name beside
        # it was PROPOSED BY A MODEL, and a warning sentence was composed from
        # both. A registered folder is a path an engineer typed and that came
        # back off disk. Every one of them reaches a DOM text node, and none of
        # it is sanitised anywhere.
        "renderSitlRootsRegistered",
        "renderSitlRootsEditor",
        "appendSitlRootRow",
        "renderSitlReplayRoots",
        "renderSitlReplayResult",
        "renderSitlReplayWarnings",
        "renderSitlReplayMapping",
        "appendSitlReplayMappingRow",
        "renderSitlReplayUnmapped",
        "renderSitlReplayCases",
        # `P17-E4` -- the MySQL connections panel.
        "renderMysqlRegistered",
        "renderMysqlEditor",
        "appendMysqlEditorRow",
        "appendMysqlChanges",
    ):
        assert "innerHTML" not in _function_body(script, view), view


def test_the_missing_trace_is_told_apart_by_code_and_drawn_as_an_ordinary_state():
    """`E2`. The loop is off unless `AUTOMATIONAI_REPAIR_ENABLED` is set
    (`0097` decision 6a), so "no trace" is the case almost every reader meets
    first and it must not be drawn as a failure.

    Both refusals are `404` (`0032` decision 1), so the page can only tell
    them apart by CODE. A status check would report the ordinary case as a
    mistake.
    """
    body = _function_body(_script_text(), "readRepairTrace")

    assert "ERR_REPAIR_TRACE_NOT_FOUND" in body, (
        "the page cannot tell 'the loop did not run' from 'no such job'; both "
        "are 404s and only the code separates them"
    )
    assert "did not run" in body, (
        "the ordinary case has no plain-language reading and would fall "
        "through to a refusal message"
    )


def test_the_check_runs_without_a_second_click_unless_it_is_turned_off():
    """`E8`, and `0102` decision 3 -- the one gate answer that went against
    the recommendation.

    After a generation succeeds the page submits a verification itself. The
    control gates that fetch and nothing else: it adds no address and no
    request field, so `0081` decision 4's growth clause is not reached for it.
    """
    script = _script_text()
    # A journey descriptor is a `var`, not a function, so it is extracted the
    # way `test_each_journey_names_elements_the_page_actually_serves` extracts
    # one rather than through `_function_body`.
    opening = re.search(r"var\s+GENERATE_JOB\s*=\s*\{", script)
    assert opening, "app.js declares no GENERATE_JOB descriptor"
    body = _balanced(script, opening.end())

    assert "recallAutoCheck()" in body, (
        "the generation journey never consults the preference, so either the "
        "check never runs by itself or it cannot be turned off"
    )
    assert "startVerification(" in body


def test_a_corrupt_or_absent_preference_leaves_the_checking_on():
    """`E8`'s failure direction, and it is the opposite of the view control's.

    `0102` decision 3: anything that is not exactly the stored "off" literal
    means ON. Absence, a hand-edited value, a half-written value and a storage
    that throws all land on the checking state -- the direction that costs a
    model call rather than the direction that silently stops checking a change
    before it is written into an engineer's files.

    Asserted as the SHAPE of the comparison, because that is what carries the
    property: an equality against the "on" literal would fail to off, which is
    exactly the bug this test exists to catch and which no other gate here
    could see.
    """
    body = _function_body(_script_text(), "recallAutoCheck")

    assert "!== AUTO_CHECK_OFF" in body, (
        "the preference is not read as 'anything that is not off means on'; a "
        "comparison against the on literal fails to the wrong side"
    )
    assert re.search(r"catch\s*\([^)]*\)\s*\{\s*return true;", body), (
        "a storage that throws does not fall back to checking"
    )


def test_the_page_states_that_checking_costs_a_second_model_call():
    """`E9`. `0102` decision 3 records the cost of the operator's answer, and
    the page must not hide it: every generation now costs at least two model
    calls, including the answers an engineer would have thrown away."""
    served = _served_page()

    assert 'id="verify-note"' in served
    note = served[served.find('id="verify-note"') :]
    note = note[: note.find("</p>")]
    assert "second time" in note, note


def test_the_auto_check_control_is_served_and_the_script_reads_it():
    """The control exists on the page, not only in the script.

    `test_each_journey_names_elements_the_page_actually_serves` cannot cover
    it -- that test walks the `*_JOB` descriptors and this element belongs to
    no journey -- so without this pin the script could read an id the page
    never serves and every other assertion here would stay green. Same gap,
    and same fix, as the context-accounting pin above.

    And it is in section 4, beside the answer, NOT in section 5. `0043`
    decision 8 pins section 5 to no input of any kind and that pin guards the
    apply confirmation; `0102` decision 3 puts the control "beside the
    answer", which is where `#answer` is -- the end of section 4. The control
    moved to satisfy both; the pin did not move.
    """
    script = _script_text()
    served = _served_page()

    assert re.search(r'el\(\s*"verify-auto"\s*\)', script)
    assert re.search(r'id="verify-auto"', served)

    section_five = served[served.find('<section id="review">') :]
    assert 'id="verify-auto"' not in section_five


# ---------------------------------------------------------------------------
# `P14-F2` -- the two verification settings, and the trap no test can see
# ---------------------------------------------------------------------------


def _boxed_error_selector_lists(served):
    """The three id selector lists that hide a boxed error element.

    Located by content rather than by line number, deliberately: the numbers
    the brief quotes (181, 190, 198) are true of one commit and this assertion
    has to stay true of every later one. Each list is the run of text from
    `#browse-error` to the end of its declaration.

    **Anchored to the start of a line, and that is load-bearing.** A bare token
    search for `#browse-error` finds **four** matches, not three: the fourth is
    a CSS *comment* -- written by this very block -- explaining what these
    lists are for. A census corrupted by its own document's prose about the
    census is a trap this repository has sprung before, so the locator matches
    a selector at the head of a declaration and never a mention of one.
    `re.M` is what makes `^` mean "start of line" here rather than "start of
    the file", which would match nothing at all and read exactly like a real
    absence.
    """
    lists = []
    for match in re.finditer(r"^\s*#browse-error", served, re.M):
        start = match.start()
        end = served.find("}", start)
        assert end != -1, "an unterminated CSS rule follows #browse-error"
        lists.append(served[start : end + 1])
    return lists


def test_the_verification_settings_panel_is_where_the_check_is():
    """**E7.** `0111` decision 4, and `0112` decision 2 which did not move it.

    Inside section 5, inside `#verification-pane`, and **before**
    `#verification-report` -- a reader meets the setting before the result it
    shaped. Collapsed, because it is a setting and not a step, exactly as
    `#provider-panel` is one section earlier.

    Nothing is renumbered by THIS block and no section was created for it;
    `test_the_six_sections_are_what_the_page_serves_and_the_panes_are_inside_theirs`
    above is what would fail if it had done either.

    **That sibling was renamed at `P16-I`** and its clause about a sixth section
    was reversed there on the record (`0146` decision 2): the page now serves
    six, the sixth being `simulate`, and the convention this panel inherits is
    unweakened for panes that belong to an existing step — which this one does.
    The citation moves with the name so that no test names a test that no longer
    exists.
    """
    served = _served_page()

    section_five = served[served.find('<section id="review">') :]
    pane = section_five[section_five.find('<div id="verification-pane">') :]
    assert pane, "section 5 no longer holds the verification pane"

    panel = pane.find('<details id="verification-settings">')
    report = pane.find('<div id="verification-report"')
    assert panel != -1, "the settings panel is not inside #verification-pane"
    assert report != -1, "the report pane moved out of #verification-pane"
    assert panel < report, "the settings panel is below the check results"

    # Collapsed: a `<details>` with no `open` attribute on the element itself.
    element = pane[panel : pane.find(">", panel) + 1]
    assert " open" not in element, element


def test_the_verification_settings_panel_cannot_render_as_an_empty_box():
    """**E7**, asserted in BOTH directions, which is the whole point.

    `index.html` hides boxed error elements through three explicit id selector
    lists. An element added to the markup and omitted from them has **no**
    `display: none` rule at all and renders as an empty bordered box on every
    page load, forever -- and no test in this repository can see it, because
    there is no JavaScript runner and no renderer (`0018` constraint 3).

    `#provider-error` is already outside those lists and is styled as an
    ordinary paragraph whose `textContent` is set, so copying it inherits the
    safe shape rather than the trap (`0111` decision 4).

    Absence alone would also pass for an element with no styling whatsoever,
    which is why the panel's own rules are asserted present in the same test.
    A one-sided version of this test is worth nothing.
    """
    served = _served_page()
    script = _script_text()

    lists = _boxed_error_selector_lists(served)
    assert len(lists) == 3, f"expected three boxed-error lists, found {len(lists)}"

    for element_id in ("verification-settings-status", "verification-settings-error"):
        for selector_list in lists:
            assert f"#{element_id}" not in selector_list, (
                f"#{element_id} joined a boxed-error list. It must follow "
                "#provider-error's plain-textContent idiom instead"
            )

    # The other direction: the panel really is styled, so "absent from those
    # lists" means "deliberately a different idiom" and not "forgotten".
    for rule in (
        "#verification-settings {",
        "#verification-settings > summary {",
        "#verification-settings-status, #verification-settings-error {",
        "#verification-effective {",
    ):
        assert rule in served, f"the panel has no {rule!r} rule of its own"

    # And the script sets text directly, adding no `.shown` class -- which is
    # what the boxed idiom would have required and what those lists exist for.
    for setter in ("setVerificationSettingsStatus", "setVerificationSettingsError"):
        body = _function_body(script, setter)
        assert ".textContent = text;" in body, setter
        assert "shown" not in body, setter


def test_the_verification_settings_say_what_lowering_the_limit_costs():
    """**E7**, and `0111` decision 4's last paragraph (`0110` decision 6).

    Not decoration. Three models in the bundled corpora did not finish inside
    sixty seconds, so a user who lowers this number sees those requirements
    reported as *couldn't be checked* rather than as failures -- a result that
    looks like a tool failure and is a setting. A control whose cost is
    discoverable only by using it is the thing `#verify-note` already exists
    to avoid one section earlier.

    The scan time's own paragraph says what it is for in the same register:
    the tool assumes a scan period because nothing it ingests carries one.
    """
    served = _served_page()
    start = served.find('<details id="verification-settings">')
    raw = served[start : served.find("</details>", start)]
    assert raw, "the verification settings panel is not on the page"

    # Whitespace-normalised before matching, on the pattern
    # `test_the_provider_notice_points_at_the_live_setting_rather_than_a_default`
    # uses: the prose is line-wrapped in the source, so a sentence that reads
    # as contiguous on screen is not contiguous in the file.
    panel = " ".join(raw.split())

    assert "sixty seconds" in panel
    assert "couldn" in panel and "checked" in panel
    assert "assumption" in panel
    assert "nothing in a TwinCAT project file it opens says how often" in panel

    # Neither default is spelled in the prose. The page learns both from the
    # response's `effective` half (`0111` decision 3), and a number written
    # into this help text would be the same constant in two places with no
    # gate between them -- and would go stale the moment one was re-measured.
    assert "600" not in panel
    assert not re.search(r"\b10\b", panel)


# ---------------------------------------------------------------------------
# `P14-H` -- the review step, the refuting run, and the fifth journey
# ---------------------------------------------------------------------------
#
# The bound stated at the head of `P13-H2`'s section above applies unchanged
# and applies hardest here. There is no JavaScript runner in this repository
# (`0018` constraint 3), so nothing below proves that a formal property appears
# on a row or that a 66-row trace is legible when the fold is opened. Each test
# proves the script SAYS it. `0114` decision 5 is what covers the gap, and it
# is covered by a live drill rather than by another assertion.


def test_the_formalize_journey_posts_a_body_the_backend_accepts():
    """**E1.** `RequirementsFormalizeRequest` sets `extra="forbid"` and
    declares exactly `budget`, `node_ids`, `project`, `replace` and
    `strategy`. There is **no free-text field on it**, so posting
    `generateBody`'s object as it stands is a `422` at the moment of the
    click -- and every route test in this repository passes either way, because
    none of them presses a button (`0114` decision 3). Pinned here so that a
    field re-added to this body fails in a test run rather than in front of a
    person.

    The check is written over **every key the body sets**, not over the name of
    the one field that was wrong, so the next field added to `generateBody`
    meets the same wall.

    The scope logic is **called and never copied**: `formalizeBody` delegates
    to `generateBody` and then names the four permitted fields one at a time.
    That is what stops the two request paths drifting apart on what *around my
    selection* means, which would make the drafter's properties describe code
    the generation never saw.
    """
    script = _script_text()
    body = _function_body(script, "formalizeBody")

    permitted = set(RequirementsFormalizeRequest.model_fields)
    assert permitted == {"budget", "node_ids", "project", "replace", "strategy"}
    assert RequirementsFormalizeRequest.model_config.get("extra") == "forbid"

    assert "generateBody(" in body, (
        "formalizeBody no longer delegates to generateBody; the two request "
        "paths can now disagree about what a scope means"
    )

    keys = set(re.findall(r"^\s*(\w+):", body, re.M))
    assert keys, "formalizeBody sets no fields at all; this pin has gone vacuous"
    assert keys <= permitted, (
        f"the formalize body sets {sorted(keys - permitted)}, which "
        "RequirementsFormalizeRequest forbids; the press would answer 422"
    )
    assert "replace" in keys, (
        "the body never sends `replace`, so formalizing can never overwrite an "
        "approved set and the checkbox above the button does nothing"
    )

    starter = _function_body(script, "startFormalize")
    assert "REQUIREMENTS_FORMALIZE_URL" in starter
    assert "pollJob(FORMALIZE_JOB" in starter, (
        "the formalize press does not poll through its own journey"
    )
    assert 'el("requirements-formalize").disabled = true' in starter
    assert 'el("requirements-replace").checked' in starter, (
        "`replace` is not read from the checkbox that asks the question"
    )
    assert re.search(r'id="requirements-formalize"', _served_page())


def test_a_refused_check_leaves_the_report_pane_alone():
    """`P15G-03` -- the refuse-before-destroy rule, one pane over.

    `startVerification` used to blank the report pane to "Checking..." before
    its refusals, so a click with no token or no generated change left the
    pane claiming a check was running, forever, beside a status line saying
    nothing was. The placeholder is now written only after every refusal has
    declined to fire -- a refused click neither wipes a prior report nor
    promises a check nobody submitted -- and a failed submission withdraws
    it. (A check that fails *after* submission -- a job landing failed, a
    poll give-up -- still leaves the placeholder standing: pre-existing,
    outside `P15G-03`'s refusal scope, candidate-row material.)

    There is no JS runner here (`0018` constraint 3), so the press is pinned
    the way `test_a_zero_state_counterexample_says_what_it_means` pins its
    branch: refusal text before the destroying call, and a return count that
    proves the refusals exit.
    """
    body = _function_body(_script_text(), "startVerification")

    checking = body.index('clearVerificationReport("Checking...")')
    for refusal in ("Paste your session token", "no generated change to check"):
        assert refusal in body, f"startVerification no longer refuses on: {refusal}"
        assert body.index(refusal) < checking, (
            f"the refusal {refusal!r} sits after the pane is blanked; a "
            "refused click leaves the pane stuck at Checking... (P15G-03)"
        )
    assert body[:checking].count("return;") >= 2, (
        "the refusals no longer return before the pane is touched"
    )
    assert "clearVerificationReport(" not in body[:checking], (
        "some clear call still runs before the refusals; relabelling the "
        "blanking does not un-destroy the pane"
    )
    assert 'clearVerificationReport("Nothing checked yet.")' in body, (
        "a failed submission leaves the pane claiming a check is running "
        "though nothing is"
    )


def test_the_third_requirements_writer_closes_the_approve_confirmation():
    """`P15G-06` -- the last writer joins the rule the other two follow.

    A successful draft rewrites the stored list -- an approved set included,
    which is exactly what the replace checkbox asks -- so an approve
    confirmation opened against the pre-draft document must not survive the
    submission: pressing "Yes, approve this list" after the draft lands would
    store the pre-draft document as approved and silently discard the
    properties the drafter was just paid to produce. `saveRequirements` and
    `startRequirementsDraft` already close it; this pins the formalize press
    doing the same -- after its refusals, like everything else in this block,
    and before the request that rewrites the store.
    """
    script = _script_text()

    for writer in ("saveRequirements", "startRequirementsDraft", "startFormalize"):
        assert "hideRequirementsConfirm()" in _function_body(script, writer), (
            f"{writer} leaves the approve confirmation open; a stale Yes can "
            "store a document the store no longer holds (P15G-06)"
        )

    starter = _function_body(script, "startFormalize")
    assert starter.index("This scope needs something selected") < starter.index(
        "hideRequirementsConfirm()"
    ), "the confirmation is closed even when the press is refused"
    assert starter.index("hideRequirementsConfirm()") < starter.index(
        "REQUIREMENTS_FORMALIZE_URL"
    ), "the confirmation can outlive the request that rewrites the store"


def _shared_boxed_error_rules(served: str) -> list[tuple[str, set[str]]]:
    """Every CSS rule that styles a GROUP of boxed error elements.

    **Not `_boxed_error_selector_lists` above, and the difference was measured
    rather than assumed.** That helper anchors on a line beginning
    `#browse-error` and finds three rules -- but the third of them is
    `#browse-error`'s *own* one-id margin rule, not the shared margin rule the
    other error boxes use. So *"every journey's error box is in all three"* is
    **false of that trio** for the four boxes that already existed and are
    correct, and asserting it would have meant either changing a correct
    stylesheet or breaking `P14-F2`'s own count-of-three test. Answered at
    `P14-H`'s gate; this locator finds the three rules `P14-H`'s `F7` actually
    describes -- `display: none`, `.shown` and the shared margin -- and
    `P14-F2`'s helper and its test are left exactly as they were.

    The two are complements, and `F7` records why each is right for its own
    element: that one asserts the settings panel's ids are **absent**, because
    that panel deliberately uses `#provider-error`'s plain idiom; this one
    asserts every journey's id is **present**, because a journey has no choice
    about the idiom -- its `errorId` goes to `setJobError`, which calls
    `showBox`, which toggles `.shown`.

    **Comments are stripped first, and that is load-bearing.** The stylesheet
    contains prose *about* these lists which names `#browse-error` and
    `#provider-error` inside a CSS comment. A census corrupted by its own
    document's prose about the census is a trap this repository has sprung
    before.
    """
    style = served[served.find("<style") : served.find("</style>")]
    style = re.sub(r"/\*.*?\*/", "", style, flags=re.S)

    rules = []
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", style):
        selector = match.group(1)
        ids = set(re.findall(r"#([a-z0-9-]*error)\b", selector))
        if len(ids) >= 2:
            rules.append((" ".join(selector.split()), ids))
    return rules


def test_every_journey_error_box_joins_all_three_boxed_error_rules():
    """**E2**, and the positive direction `P14-F2` left unasserted.

    A journey's error element is **boxed by construction rather than by
    choice**: `errorId` is handed to `setJobError`, which calls `showBox`,
    which toggles the `.shown` class. Left out of the `display: none` rule, it
    has no hiding rule at all and renders as an **empty bordered warning box on
    every page load, forever** -- and no test in this repository can see that,
    because there is no renderer here (`0018` constraint 3).

    Written over the **descriptor set** rather than over `#formalize-error`
    alone (`0114` decision 6), so the next block that adds a journey meets this
    same wall. Naming one id would not have achieved that, and the hole this
    closes is exactly the shape of the one it is closing.

    **The count moves five to six at `P16-I2` and NOTHING ELSE about this test
    moves** (`0151` decision 5, item 2). Unlike its two siblings this name
    encodes nothing, so there is nothing to rename: the teeth are the loop
    below the count, not the number, and that loop is untouched. The sixth box
    is `#sitl-deploy-error`, which had no choice about joining -- its id is
    `DEPLOY_JOB.errorId`, which reaches `setJobError`, which calls `showBox`,
    which toggles `.shown`. Left out of the hiding rule it would render as an
    empty bordered box under section 6 on every page load, forever.

    **The count moves six to eight at `P16-I3` and, again, nothing else about
    this test moves** (`0152` decision 8, this block's `E9`). The two new boxes
    are `#sitl-cases-error` and `#sitl-run-error`, and neither had a choice
    about joining: both ids are a descriptor's `errorId`, so both reach
    `setJobError` -> `showBox` -> `.shown`. Left out of the hiding rule they
    would render as two empty bordered boxes under section 6 forever, and the
    only reachable proof that they are not is this loop.

    **The count moves eight to nine at `P16-I4` and, a third time, nothing else
    about this test moves** (`0155` decision 4, pin 3, this block's `E2`). The
    ninth box is `#sitl-replay-error`, and it had no choice about joining
    either: its id is `REPLAY_JOB.errorId`, so it reaches `setJobError` ->
    `showBox` -> `.shown`. Left out of the hiding rule it would render as an
    empty bordered box between the deploy control and the cases pane on every
    page load, forever.
    """
    script = _script_text()
    served = _served_page()

    rules = _shared_boxed_error_rules(served)
    assert len(rules) == 3, (
        "expected exactly three rules styling a group of error boxes "
        f"(hide, show, space); found {[selector for selector, _ in rules]}"
    )

    error_ids = set(
        re.findall(r'\berrorId\s*:\s*"([^"]+)"', script)
    )
    assert len(error_ids) == 9, (
        f"expected nine journey error boxes, found {sorted(error_ids)}"
    )

    for element_id in sorted(error_ids):
        for selector, ids in rules:
            assert element_id in ids, (
                f"#{element_id} is a journey's error box but is missing from "
                f"the rule `{selector[:60]}...`. Missing from the hiding rule "
                "it renders as an empty warning box on every page load"
            )


def _grouped_progress_rule(served: str, suffix: str) -> tuple[str, set[str]]:
    """The one CSS rule that styles a GROUP of journey progress elements.

    Built as the deliberate twin of `_shared_boxed_error_rules` above and with
    the same two properties, for the same two reasons. **Comments are stripped
    first**, because this stylesheet contains prose *about* these rules that
    names the ids in them, and a census corrupted by its own document's prose
    about the census is a trap this repository has sprung before. And the rule
    is located by *shape* -- a selector naming two or more ids that end in
    `suffix` -- rather than by a hand-written selector string, so a rule that is
    reformatted or reordered is still found and a rule that is SPLIT IN TWO is
    caught by the count below rather than silently halving what is asserted.
    """
    style = served[served.find("<style") : served.find("</style>")]
    style = re.sub(r"/\*.*?\*/", "", style, flags=re.S)

    found = []
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", style):
        selector = match.group(1)
        ids = set(re.findall(rf"#([a-z0-9-]*{re.escape(suffix)})\b", selector))
        if len(ids) >= 2:
            found.append((" ".join(selector.split()), ids))

    assert len(found) == 1, (
        f"expected exactly one rule styling a group of #...{suffix} elements; "
        f"found {[selector for selector, _ in found]}"
    )
    return found[0]


def test_every_journey_progress_track_and_bar_join_both_progress_rules():
    """**`0151` decision 6, and this block's `E3`.** THE PIN THAT DID NOT EXIST.

    A journey descriptor names five elements. `errorId` is protected by the
    test above, which requires it to join all three boxed-error rules.
    **`trackId` and `barId` were protected by nothing at all** -- verified at
    `P16-I2`'s gate by grepping every `test_ui_*.py` for both tokens, which
    found three lines and every one of them a descriptor-walking regex rather
    than an assertion about the stylesheet.

    So the hole was exactly the shape of the one `0111` decision 4 named for
    error boxes, in the half nobody had looked at: a journey whose track and
    bar are left out of the two id-selector lists renders a progress element
    with no size, no border, no background and no fill -- an invisible nothing
    where the progress bar should be -- **and every gate in this repository
    passes**. There is no renderer here (`0018` constraint 3), so no test can
    see what the page looks like; the only reachable proof is that the ids the
    script writes to are the ids the stylesheet styles.

    This is written at `P16-I2` because the sixth journey is the first one that
    would have fallen into it, but it is **not a pin on the sixth journey**: it
    asserts the property over the descriptor set, so it protects the five that
    shipped before it as well, and the seventh meets the same wall. The
    mutation drill proves it by deleting the new ids from the two rules --
    the one mutation in this block's eleven that could not have been caught
    before this test existed.
    """
    script = _script_text()
    served = _served_page()

    track_selector, styled_tracks = _grouped_progress_rule(
        served, "progress-track"
    )
    bar_selector, styled_bars = _grouped_progress_rule(served, "progress-bar")

    declared_tracks = set(re.findall(r'\btrackId\s*:\s*"([^"]+)"', script))
    declared_bars = set(re.findall(r'\bbarId\s*:\s*"([^"]+)"', script))

    # Not vacuous, and the number is the journey count rather than a literal
    # kept in step by hand: every descriptor names exactly one of each.
    descriptors = re.findall(r"var\s+(\w+_JOB)\s*=\s*\{", script)
    assert len(declared_tracks) == len(descriptors), sorted(declared_tracks)
    assert len(declared_bars) == len(descriptors), sorted(declared_bars)

    for element_id in sorted(declared_tracks):
        assert element_id in styled_tracks, (
            f"#{element_id} is a journey's progress track but is missing from "
            f"the rule `{track_selector[:60]}...`. Left out of it the track has "
            "no size, border or background and renders as nothing at all"
        )

    for element_id in sorted(declared_bars):
        assert element_id in styled_bars, (
            f"#{element_id} is a journey's progress bar but is missing from "
            f"the rule `{bar_selector[:60]}...`. Left out of it the bar has no "
            "height, no fill and no width transition, and never appears"
        )


def test_the_requirement_row_shows_the_formal_property_and_the_formalizable_flag():
    """**E3**, and `0114` decision 1's READ verb.

    `formal_property` is **null on every requirement until a drafter runs**, so
    *no property yet* is the ORDINARY opening state and must not read as a
    failure -- `0035` decision 5's rule applied one pane over. A requirement the
    extraction marked `formalizable: false` is shown as such, because a blank
    property on it is that judgement being honoured (`0094` decision 5) rather
    than a gap, and the two blanks mean opposite things.

    The nullability is asserted against the model rather than described, so
    that this docstring cannot go quietly stale.
    """
    script = _script_text()

    assert Requirement.model_fields["formal_property"].default is None
    assert Requirement.model_fields["formalizable"].is_required()

    # Matched as PROPERTY ACCESSES, not as bare tokens, and a mutation check
    # is what forced the distinction: this view's own prose contains the words
    # "Not formalizable" and the class name `requirement-not-formalizable`, so
    # a token search passes even when the field is never read. That is the
    # census-corrupted-by-its-own-prose trap in miniature, and the pattern
    # `test_the_answer_view_renders_what_makes_an_answer_reviewable` uses
    # avoids it.
    body = _function_body(script, "appendRequirementProperty")
    for field in ("formal_property", "formalizable"):
        assert re.search(rf"\.{field}\b", body), (
            f"the row never reads {field}; the words may still be in its prose"
        )
    assert "No formal property yet" in body, (
        "the ordinary empty state has no plain-language reading and would draw "
        "nothing at all, which reads as a gap"
    )
    assert "Not formalizable" in body, (
        "a requirement the extraction judged unformalizable is drawn exactly "
        "like one whose property is merely missing"
    )

    assert "appendRequirementProperty(row" in _function_body(
        script, "renderRequirements"
    ), "the property view exists but no row calls it"


#: `F5`'s measured shape, rebuilt: 33 rows over 22 distinct symbols with one
#: symbol appearing 12 times in a single state. The numbers are the live
#: refutation's, taken from the stored report `P14-F`'s evidence carries.
_REPEATED_SYMBOL = "FB_Conveyor.fbInterlock.fbAlarmManager.bCriticalActive"
_TRACE_ROWS = [{"symbol": _REPEATED_SYMBOL, "value": "FALSE"} for _ in range(12)] + [
    {"symbol": f"FB_Conveyor.bSignal{index:02d}", "value": "TRUE"}
    for index in range(21)
]


def test_the_counterexample_is_rendered_whole_and_in_order():
    """**E5.** `0110` decision 5 is binding on this row by name:
    `CounterexampleState.assignments` is an **ordered array** and must never be
    read into a map keyed by symbol, because the order is NuSMV's declaration
    order rather than scan order -- so *"the last entry for a symbol"* is an
    arbitrary intermediate value. A change-only view would be a filtering rule
    over data nobody may filter, and `0110` decision 1 records what that class
    of defect costs: it was found **by a corpus sweep and not by a test**,
    because a rendering rule that drops a row loses a proof result silently
    instead of failing.

    Two halves, and neither is sufficient alone.

    The **wire** half runs a fixture carrying `F5`'s measured shape through the
    real model and asserts the repeats survive, in order. Nothing between the
    engine and the page may collapse them.

    The **view** half is static, and says so: it asserts the run is walked as
    an array and that the collapsing constructs are absent. It cannot prove
    what the browser draws.
    """
    example = Counterexample.model_validate(
        {
            "engine": "NuSMV 2.7.0",
            "property": "AG (GVL_Plant.bEStopActive -> !fbVfd.bEnable)",
            "states": [{"assignments": _TRACE_ROWS}, {"assignments": _TRACE_ROWS}],
        }
    )
    dumped = example.model_dump(exclude_none=True)

    assert "loop_start" not in dumped, (
        "an absent loop marker came back as a key; a finite trace would be "
        "drawn as one that loops from `undefined`"
    )
    assert len(dumped["states"]) == 2
    for state in dumped["states"]:
        symbols = [row["symbol"] for row in state["assignments"]]
        assert len(symbols) == 33
        assert len(set(symbols)) == 22
        assert symbols.count(_REPEATED_SYMBOL) == 12
        assert symbols[:12] == [_REPEATED_SYMBOL] * 12, "the stored order moved"

    body = _function_body(_script_text(), "renderCounterexample")

    assert "states.forEach" in body, "the states are not walked as an array"
    assert "assignments" in body and ".forEach" in body, (
        "the assignments are not walked as an array"
    )
    for collapsing in (
        "Object.keys",
        "Object.entries",
        "new Set",
        ".filter(",
        ".reduce(",
        ".sort(",
        ".slice(",
        "[assignment.symbol]",
    ):
        assert collapsing not in body, (
            f"the run view uses {collapsing}, which keys, filters or collapses "
            "a trace `0110` decision 5 forbids consumers to key or collapse"
        )

    # The fold is closed by default -- 66 rows always open would push the diff,
    # apply and repair panes off the screen -- and it is a `<details>`, which
    # is why `test_the_page_adds_no_new_browser_storage_key` above is unchanged.
    assert 'createElement("details")' in body
    assert '"open"' not in body and ".open = true" not in body


def test_a_zero_state_counterexample_says_what_it_means():
    """`P15G-02`, over `P15F-12`'s probe-confirmed wire shape.

    A refuted existential property arrives as `states: []` -- NuSMV prints no
    trace for a false `EF`/`EG`/`EX`, because the refutation is the whole
    state space rather than any single run, and nothing between the parser
    and this page refuses the shape (no `minItems`, no model floor). The view
    used to pour that into the counted sentence: "The engine found a run of
    this code that breaks the property. ... it is 0 steps long and does not
    repeat." over an empty fold -- an announcement contradicting itself.

    Two halves, on `test_the_counterexample_is_rendered_whole_and_in_order`'s
    pattern. The wire half proves the model really accepts the shape the
    branch exists for; the view half is static and pins that the zero branch
    runs first, says there is no witness run, and returns before the fold.
    """
    example = Counterexample.model_validate(
        {
            "engine": "NuSMV 2.7.0",
            "property": "EF FB_Conveyor.bStart",
            "states": [],
        }
    )
    assert len(example.model_dump(exclude_none=True)["states"]) == 0

    body = _function_body(_script_text(), "renderCounterexample")

    zero = body.index("states.length === 0")
    assert zero < body.index("counterexample-summary"), (
        "the zero branch does not run before the first summary sentence, so "
        "an empty run is still announced as a found one (P15G-02)"
    )
    assert "without a witness run" in body, (
        "the empty-run case has no honest sentence and renders a "
        "self-contradictory step count"
    )
    fold = body.index('createElement("details")')
    assert zero < fold, (
        "the zero branch sits below the fold it exists to suppress"
    )
    assert "return;" in body[zero:fold], (
        "the zero branch never returns, so the counted sentence and an empty "
        "fold are drawn under the honest one"
    )


def test_the_counterexample_pane_explains_the_repeats_above_the_fold():
    """**E6.** Twelve consecutive rows naming one signal read as a bug and are
    not one: the translator gives a variable written several times in one scan
    a name per write, and each of those names maps back to the ST symbol it
    **is** (`0110` decision 5, `0114` finding B).

    The wire carries nothing that could label them apart -- `0108` decision 4's
    shape is `symbol` and `value` and this block does not reopen it -- so the
    page must explain them **once, in prose**, and must never try to collapse
    them. Without the sentence, the pane's most striking feature is one a
    reader would report as a defect.

    **Above the fold**, because that is where a reader decides whether to open
    it. Asserted by position, not by presence.
    """
    body = _function_body(_script_text(), "renderCounterexample")

    # The class names are matched WITH their quotes. A bare `find` on
    # `counterexample-note` also matches `counterexample-noteX`, so a renamed
    # element would keep this test green while the sentence went missing --
    # found by mutating exactly that and watching the test pass.
    note = body.find('"counterexample-note"')
    summary = body.find('"counterexample-summary"')
    prop = body.find('"counterexample-property"')
    fold = body.find('createElement("details")')

    assert note != -1, "the repeated-signal sentence is not on the page"
    assert fold != -1, "the run is no longer behind a fold"
    for name, index in (("summary", summary), ("property", prop), ("note", note)):
        assert 0 <= index < fold, f"the {name} line is inside or below the fold"

    assert "more than once in a single scan" in body, (
        "the sentence does not say WHY one name repeats, so it explains nothing"
    )

    # The property is drawn verbatim and labelled as what was CHECKED, not as
    # what the requirement says now. Those can differ -- the review step this
    # block adds is what makes them able to -- and the field already carries
    # the requirement's own ST names rather than the engine's SMV rewrite
    # (`0114` finding A, correcting `0108` decision 5 on a point of fact).
    assert "The property that was checked" in body


def _generate_code_only(text: str) -> str:
    """`text` with its `//` comments removed, string literals intact.

    The pin below asserts tokens are PRESENT in a function whose comment
    explains the very guard being asserted; stripping keeps the census reading
    the code rather than the prose about it. `test_ui_sitl_cases.py` and
    `test_ui_sitl_replay.py` carry a fuller version of the same helper.
    """
    out = []
    index = 0
    in_string = ""
    while index < len(text):
        char = text[index]
        if in_string:
            out.append(char)
            if char == "\\":
                out.append(text[index + 1 : index + 2])
                index += 2
                continue
            if char == in_string:
                in_string = ""
            index += 1
            continue
        if char in ('"', "'"):
            in_string = char
            out.append(char)
            index += 1
            continue
        if text[index : index + 2] == "//":
            end = text.find("\n", index)
            index = len(text) if end == -1 else end
            continue
        out.append(char)
        index += 1
    return "".join(out)



def test_the_requirements_editor_refuses_a_json_primitive_with_a_sentence():
    """**`P16M6-02`.** A JSON primitive gets a sentence, not a `TypeError`.

    `JSON.parse` returns a PRIMITIVE for `5`, `"abc"` and `true`, and every one
    of those is TRUTHY -- so the callers' `if (!doc)` let it straight through
    and the assignment that follows threw `TypeError` under the file's
    `"use strict"`. The press did nothing visible at all: no sentence, no
    stored document, nothing in the error box.

    `0`, `""` and `false` are falsy and already reached a sentence, which is
    why this reads as working until someone types a number that is not zero.

    An array is refused with them: it survives the assignment, serialises back
    to `[]` and is refused on the wire instead -- a silent wrong answer rather
    than a loud one. So the guard is "a JSON object or nothing", and it lives
    in the READER so every caller inherits it rather than repeating it.
    """
    script = _script_text()

    # The premise: without strict mode the assignment would silently no-op
    # instead of throwing, and this pin would be about nothing.
    assert '"use strict";' in script

    reader = _generate_code_only(_function_body(script, "readEditedRequirements"))
    assert 'typeof parsed !== "object"' in reader, (
        "the reader returns whatever JSON.parse gave it, so a primitive still "
        "reaches an assignment that throws"
    )
    assert "parsed === null" in reader
    assert "Array.isArray(parsed)" in reader
    assert reader.count("return null;") == 2, (
        "the reader should refuse on exactly two paths -- the parse threw, or "
        "what it returned is not an object"
    )

    # Every caller inherits the guard and routes the refusal to the page's own
    # sentence. This is what makes the fix one guard rather than 2.
    for name in ("saveRequirements", "showRequirementsConfirm",):
        caller = _generate_code_only(_function_body(script, name))
        assert "readEditedRequirements()" in caller, name
        assert "requirementsEditorRefusal()" in caller, (
            f"{name} does not show the editor refusal, so a refused document "
            "leaves the press doing nothing visible"
        )

    sentence = _generate_code_only(_function_body(script, "requirementsEditorRefusal"))
    assert "not valid JSON" in sentence
    assert "requirements-editor" in script
