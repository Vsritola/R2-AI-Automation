"""Where a finished verification report is stored.

**This is the FOURTH accumulating producer under `AUTOMATIONAI_DATA_DIR`**, and
this module says so out loud rather than letting the next reader work it out
(`0096` decision 5, exit criterion E13). The other three are `generated/`
results, the `apply/` workspace and `backups/<job_id>/` originals. `0038`
decision 4 deferred a retention rule for them on the reasoning that *"a cleanup
rule is itself a deletion feature"* which risks deleting the very backups
`0038` decision 2 exists to provide; `0096` decision 5 extends that deferral to
cover this producer with the same reasoning rather than inventing a retention
mechanism nobody asked for. `PROGRESS.md`'s standing obligation says **four**.

**One file per job**, `verification/{job_id}.json`, mirroring
`generated/{job_id}` exactly. `0087` decision 7 prefers a self-overwriting
store and `backend/app/requirements/review.py` is one -- but under that shape an
older job's `result_ref` would resolve to a *different* job's report. The row
would advertise something no longer true, which is precisely the *"row that
lies"* `0032` decision 1 exists to prevent and the reason `generate` stores a
file rather than a process-local dict in the first place.

**The path is derived from the job id and never caller-supplied**, so there is
no path-containment policy here to get wrong (`run-block` section 5). A job id
is minted by the job store, not by a request body.
"""

import json
import os
from pathlib import Path
from typing import Final

from backend.app.jobs import resolve_data_dir

#: Beside `generated/`, `apply/` and `backups/` under the data directory.
REPORT_DIRNAME: Final = "verification"

#: The `result_ref` form, following the one shape this repository already uses
#: (`routes/generate.py`'s `ref://generated-code/{job_id}`, itself following
#: `routes/jobs.py`'s `ref://dummy-results/{job_id}`).
REPORT_REF_PREFIX: Final = "ref://verification-report/"


def report_path(job_id: str) -> Path:
    """Where this job's report is stored.

    Resolved on every call rather than at import, for the reason
    `config_store.config_path` and `requirements.review.requirements_path`
    give: `backend/tests/conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import
    time, so a path captured at module scope would be whatever the environment
    held when the process started.
    """
    return resolve_data_dir() / REPORT_DIRNAME / f"{job_id}.json"


def write_report(job_id: str, document: str) -> str:
    """Store one report and return the `result_ref` that names it. Blocking.

    Takes serialised JSON rather than a model: the report's four Pydantic
    classes are the wire models in `backend/app/routes/verify.py`, and
    importing them here would close an import cycle between the route and this
    package. The route serialises; this module writes.

    **Written to a sibling and moved into place with `os.replace`** (P15R-G,
    P15F-15), exactly as `requirements/review.py` and `config_store` already
    write: the replace is atomic on Windows and POSIX alike, so a crash
    mid-write leaves either the previous bytes or no file -- never a torn one
    at the address `result_ref` names. The window was already narrow (a crash
    mid-write leaves the row un-completed and a reclaim re-run rewrites the
    file, `0032` decision 4's accepted duplicate-call shape) -- this closes
    the sliver where a torn file survived to answer the result route.
    """
    path = report_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    temp_path.write_text(document, encoding="utf-8")
    os.replace(temp_path, path)
    return f"{REPORT_REF_PREFIX}{job_id}"


def read_report(job_id: str) -> dict[str, object]:
    """The stored report as a JSON object. Blocking.

    Raises:
        FileNotFoundError: the row names a report that is no longer on disk.
            The caller maps it to a named error code rather than a 500, which
            is the third refusal `GET /generate/{job_id}/result` already draws.
        ValueError: the file is not a JSON object.
    """
    parsed: object = json.loads(report_path(job_id).read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError(
            f"{report_path(job_id)} holds a {type(parsed).__name__}, not a "
            "JSON object"
        )
    return parsed


__all__ = [
    "REPORT_DIRNAME",
    "REPORT_REF_PREFIX",
    "read_report",
    "report_path",
    "write_report",
]
