"""Where a finished simulation run's results and timelines are stored.

**This is the SEVENTH accumulating producer under `AUTOMATIONAI_DATA_DIR`**, and
this module says so out loud rather than letting the next reader work it out
(`0144` decision 5, following `0096` decision 5's form for the fourth). The
other six are `generated/` results, the `apply/` workspace, `backups/<job_id>/`
originals, `verification/{job_id}.json` reports, `repair/` and
`sitl-staging/<job_id>/` deploy folders. `0038` decision 4 deferred a retention
rule for them on the reasoning that *"a cleanup rule is itself a deletion
feature"* which risks deleting the very backups `0038` decision 2 exists to
provide; `0144` decision 5 extends that deferral to cover this producer with
the same reasoning rather than inventing a retention mechanism nobody asked
for. `PROGRESS.md`'s standing obligation says **eight**: `P16-H` added the
eighth after this one (`0150` decision 1), and this line cites what the board
says today rather than the count at the moment this module was written.

**One file per run**, `sitl-runs/{job_id}.json`, mirroring
`verification/{job_id}.json` exactly. `0087` decision 7 prefers a
self-overwriting store, and under that shape an older job's `result_ref` would
resolve to a *different* run's results -- the *"row that lies"* `0032`
decision 1 exists to prevent.

**The document is wider than the served body, deliberately.** It holds
`{"result": <SitlRunResult>, "timelines": {<case id>: [<entry>, ...]}}`:
`GET /sitl/{job_id}/result` serves `result` alone, so the served body is
exactly the frozen schema and no wider, while the per-case timeline that
`SitlResult.timeline_ref` names lives beside it in the same file. **No read
address resolves a timeline and none is owed** (`0144` decision 5):
`SitlResult.observed` is what a page renders, and the timeline is the deeper
artifact an engineer opens when a result surprises them.

**The path is derived from the job id and never caller-supplied**, so there is
no path-containment policy here to get wrong (`run-block` section 5). A job id
is minted by the job store, not by a request body.

This module writes; `backend/app/sitl/run.py` decides what to write and never
touches the data directory itself.
"""

import json
import os
from pathlib import Path
from typing import Any, Final

from backend.app.jobs import resolve_data_dir

#: Under the data directory, beside `generated/`, `apply/`, `backups/`,
#: `verification/`, `repair/` and `sitl-staging/`.
RUNS_DIRNAME: Final = "sitl-runs"

#: The `result_ref` form, following the one shape this repository already uses
#: (`routes/generate.py`'s `ref://generated-code/{job_id}`, and
#: `staging.DEPLOY_REF_PREFIX` beside it).
RUN_REF_PREFIX: Final = "ref://sitl-run/"


class RunUnreadable(Exception):
    """The results file exists and could not be read as a JSON object.

    Worth telling apart from an absent one -- one is a job that has not got
    there, the other is a file that is there and broken -- so the route draws
    its own `404` code for it, exactly as the deploy record's address does.
    The writer replaces atomically, so this is the sliver a crash mid-write
    leaves rather than a state the product produces.
    """


def runs_dir() -> Path:
    """Where every stored run's results live.

    Resolved on every call rather than at import, for the reason
    `verification.store.report_path` and `staging.staging_dir` both give:
    `backend/tests/conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import time, so
    a path captured at module scope would be whatever the environment held when
    the process started.
    """
    return resolve_data_dir() / RUNS_DIRNAME


def run_path(job_id: str) -> Path:
    """Where this run's results are stored."""
    return runs_dir() / f"{job_id}.json"


def result_ref(job_id: str) -> str:
    """The `result_ref` a finished run puts on its job row."""
    return f"{RUN_REF_PREFIX}{job_id}"


def timeline_ref(job_id: str, case_id: str) -> str:
    """The reference naming one case's timeline inside this run's document.

    The run's own `result_ref` extended by the case id. Nothing resolves it
    today and the record says so; it names where the entry is, in the one file
    the run wrote.
    """
    return f"{RUN_REF_PREFIX}{job_id}/{case_id}"


def write_run(job_id: str, document: dict[str, Any]) -> str:
    """Store one run's document and return the `result_ref`. Blocking.

    **Written to a sibling and moved into place with `os.replace`** (P15R-G's
    shape, which `verification.store.write_report` and `staging.write_manifest`
    both already use): the replace is atomic on Windows and POSIX alike, so a
    crash mid-write leaves either the previous bytes or no file -- never a torn
    one at the address `result_ref` names.

    Takes a plain dictionary rather than a model, for the reason
    `write_report` one package over gives: the served half is a wire model
    declared beside the route, and importing it here would close an import
    cycle. The caller serialises its models; this module writes.

    **The sibling is removed in a `finally`** (`P16R-F`, closing `P16M1-18`
    and intake C29). The replace is what makes the write atomic; it is not
    what cleans up after a write that never got there. A failure in either the
    write or the replace stranded `<job_id>.json.tmp` beside the results, in
    an accumulating producer no retention rule will ever sweep (`0038`
    decision 4, extended to this directory by `0144` decision 5). After a
    successful replace the sibling is already gone and the unlink is a no-op.
    """
    path = run_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(json.dumps(document, indent=2), encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return result_ref(job_id)


def read_run(job_id: str) -> dict[str, Any]:
    """The stored run document as a JSON object. Blocking.

    Raises:
        FileNotFoundError: the run has written no results yet, or failed
            before it did. The caller maps it to its own `404` code.
        RunUnreadable: the file is torn, holds bytes that are not UTF-8, or
            holds something that is not a JSON object.

    **The read is INSIDE the `try`** (`P16R-F`, closing `P16M1-07` and intake
    C9). It sat above it, so a results file that is not UTF-8 raised
    `UnicodeDecodeError` -- a `ValueError` the `except` one line below would
    have caught -- straight past the route, which answered the blanket `500`
    instead of the `404` its own docstring declares. `FileNotFoundError` is an
    `OSError` and still escapes here; so does every other `OSError`, which is
    the permission-failure limitation `read_repair_trace` states in prose and
    no record has settled.
    """
    try:
        text = run_path(job_id).read_text(encoding="utf-8")
        parsed: object = json.loads(text)
    except ValueError as exc:
        raise RunUnreadable(
            f"the results for run {job_id} are not readable JSON: {exc}"
        ) from exc
    if not isinstance(parsed, dict):
        raise RunUnreadable(
            f"the results for run {job_id} hold a {type(parsed).__name__}, "
            "not a JSON object"
        )
    return parsed


__all__ = [
    "RUNS_DIRNAME",
    "RUN_REF_PREFIX",
    "RunUnreadable",
    "read_run",
    "result_ref",
    "run_path",
    "runs_dir",
    "timeline_ref",
    "write_run",
]
