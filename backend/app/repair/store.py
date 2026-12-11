"""Where a repair trace is stored, and where the loop records that it ran.

**This is the FIFTH accumulating producer under `AUTOMATIONAI_DATA_DIR`**, and
this module says so out loud rather than letting the next reader work it out
(`0097` decision 5, exit criterion E9). The other four are `P2-D`'s `generated/`
results, the `apply/` workspace, `P2-G`'s `backups/<job_id>/` originals and
`P13-F`'s `verification/<job_id>.json` reports. `0038` decision 4 deferred a
retention rule for them on the reasoning that *"a cleanup rule is itself a
deletion feature"*, which risks deleting the very backups `0038` decision 2
exists to provide; `0096` decision 5 extended that deferral to the fourth
producer and `0097` decision 5 extends it again to this one, with the same
reasoning rather than inventing a retention mechanism nobody asked for.
`PROGRESS.md`'s standing obligation moves **four to five** in this block's own
diff and says so rather than netting it out.

`0087` decision 7 makes a new accumulating producer **halt-grade**: a block that
proposes one halts and takes its own record. `0097` decision 5 is that record,
settled at the gate so this block did not have to halt mid-flight.

**One file per job**, `repair/{job_id}.json`, mirroring `generated/{job_id}` and
`verification/{job_id}.json` exactly. The `job_id` is the **generation** job's,
because `0097` decision 1 puts the loop inside that job -- there is no repair
job, and `POST /repair` remains the fake address that record leaves standing.

**The path is derived from the job id and never caller-supplied**, so there is
no path-containment policy here to get wrong (`run-block` section 5). A job id
is minted by the job store, not by a request body.

**Nothing serves this file at 2.0.0.** `0097` decision 1 names the gap rather
than leaving it to be discovered: `P13-H` adds the fetch address when it builds
repair-iteration visibility on the page, under its own record.

**The file is its own witness** (`P13-H3`, `0104` decision 2). `mark_loop_started`
writes a placeholder into the very path the trace will later occupy, before the
loop runs, and `write_trace` overwrites it. So the file's *shape* carries a
state nothing else on the machine records: **no file** means the loop never ran,
**a placeholder** means it ran and its trace was not completed, and **a valid
`RepairTrace`** means it ran and was stored. The job row is deliberately still
not the witness -- `write_trace` returns no ref and `0097` decision 1's reason
for that is untouched. **Still one file per job, so this module remains the
FIFTH producer and `0087` decision 7 is not reached.**

The store writes the placeholder and reads bytes back; **it does not decide what
a shape means**. That is the route's, which is why `read_trace` returns a `dict`
and why the placeholder must be a JSON *object* rather than, say, a bare string.
"""

import json
import os
from pathlib import Path
from typing import Final

from backend.app.jobs import resolve_data_dir

#: Beside `generated/`, `apply/`, `backups/` and `verification/` under the data
#: directory.
TRACE_DIRNAME: Final = "repair"

#: The key that tells a placeholder from a finished trace (`0104` decision 2).
#:
#: **The discriminator is free, and that is why this design is cheap.**
#: `RepairTrace` carries `model_config = ConfigDict(extra="forbid")`, so an
#: object holding a key `RepairTrace` does not declare is already rejected by
#: validation with **nothing written here to make it so**. Any name outside
#: `RepairTrace`'s nine fields would do; this one says what it means.
#:
#: It is deliberately NOT an error code -- the codes for the states this key
#: distinguishes live at their raise sites in `backend/app/routes/generate.py`,
#: and `test_repair.py::test_no_new_error_code_is_coined_by_this_block` holds
#: this package free of them.
LOOP_STARTED_KEY: Final = "loop_started"


def trace_path(job_id: str) -> Path:
    """Where this job's repair trace is stored.

    Resolved on every call rather than at import, for the reason
    `verification.store.report_path` and `config_store.config_path` give:
    `backend/tests/conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import time, so
    a path captured at module scope would be whatever the environment held when
    the process started.
    """
    return resolve_data_dir() / TRACE_DIRNAME / f"{job_id}.json"


def mark_loop_started(job_id: str) -> Path:
    """Record that the loop is about to run for this job. Blocking.

    Writes a placeholder into `trace_path(job_id)` -- **the same path
    `write_trace` will overwrite** -- so that a loop which ran and lost its
    trace leaves something behind. Without it, *the loop never ran* and *the
    trace was lost* are indistinguishable on this machine, which is what made
    `0102` decision 2's third refusal unreachable (`0103` decision 3).

    **Diagnostic, never load-bearing** (`0104` decision 7). The caller wraps
    this in `except OSError` and lets the generation continue, on `0097`
    decision 6's safety property: a generation that would have succeeded with
    the loop off must not fail because an optional witness could not be stored.

    **The accepted gap, recorded rather than left to be rediscovered as a
    defect** (`0104` decision 1): if the filesystem itself is what failed, this
    write fails too and that job still reads as *the loop never ran*. It is
    logged. It is one bounded circumstance, where the untruth it replaces was
    unbounded.

    **Written through a sibling and `os.replace`, and the sibling is removed
    in a `finally`** (`P16R-F`, closing `P16M4-03` and intake C29). Two of the
    data directory's producers still wrote in place at 4.0.0 and both were
    this module's; a crash mid-write left a torn `repair/<job_id>.json` that
    the trace address answers by name but that was avoidable. The placeholder
    is the file's own witness (`0104` decision 2), so a half-written one is
    exactly the state the witness exists to rule out.
    """
    path = trace_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(
            json.dumps({LOOP_STARTED_KEY: True}), encoding="utf-8"
        )
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return path


def write_trace(job_id: str, document: str) -> Path:
    """Store one trace and return where it went. Blocking.

    Takes serialised JSON rather than a model, on
    `verification.store.write_report`'s reasoning: the caller owns the model
    and this module owns the file.

    **No `result_ref` is returned**, and the difference from `write_report` is
    deliberate rather than an oversight. A `ref://` string is the thing a job
    row advertises, and this trace is not what the generation job produced --
    that row's `result_ref` names the `GeneratedCode` it has always named
    (`0097` decision 1). Returning a ref here would invite a caller to store it
    on a row, and the row would then advertise something no address resolves.

    **Written through a sibling and `os.replace`, and the sibling is removed
    in a `finally`** (`P16R-F`, closing `P16M4-03` and intake C29), exactly as
    `mark_loop_started` above: the replace is atomic on Windows and POSIX
    alike, so a crash mid-write leaves the placeholder or the previous trace
    and never a torn file at the address `/generate/{job_id}/repair` reads.
    """
    path = trace_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(document, encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return path


def read_trace(job_id: str) -> dict[str, object]:
    """The stored trace as a JSON object. Blocking.

    Raises:
        FileNotFoundError: no trace was written for this job -- which is the
            ordinary case, because the loop is off by default (`0097`
            decision 6a) and a generation that ran without it writes none.
        ValueError: the file is not a JSON object.
    """
    parsed: object = json.loads(trace_path(job_id).read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError(
            f"{trace_path(job_id)} holds a {type(parsed).__name__}, not a "
            "JSON object"
        )
    return parsed


__all__ = [
    "LOOP_STARTED_KEY",
    "TRACE_DIRNAME",
    "mark_loop_started",
    "read_trace",
    "trace_path",
    "write_trace",
]
