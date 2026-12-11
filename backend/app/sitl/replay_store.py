"""Where the telemetry-replay importer's two pieces of state live.

`0150` decision 1. **Two stores in one module, deliberately.** They are one
component's persistence -- the folders an engineer registered to import logs
from, and the results of the imports themselves -- and a reader auditing where a
replay import touches disk opens one file. `run_store.py` is separate from
`interlock.py` because those are two different components; these are not.

**1. The registered log folders: the SIXTH fixed-key file.** `replay-config.json`
under `AUTOMATIONAI_DATA_DIR`, beside `llm-config.json`,
`verification-config.json`, `requirements.json`, `sitl-config.json` and
`sitl-cases.json`. Fixed and replaced whole through `config_store`'s one atomic
write, so it accumulates nothing and leaves `0087` decision 7's bound intact.
The fail-closed reader is `SitlConfigFile`'s, for `0132` decision 3's reason:
**an absent or unreadable file IS the empty list, and empty means refuse every
import.** Both mean the same thing to the guard, so they are deliberately
indistinguishable here.

**It is NOT a field on `sitl-config.json`** (`0149` decision 1). That file holds
the controller-write allowlist, `POST /config/sitl` replaces it **whole**, and
the interlock is the first surface `run-block` section 5 names. A second,
unrelated allowlist behind the same replace-whole route would mean an engineer
editing log folders posts a body that also decides which PLCs may be written to.
The two are kept apart, and `backend/app/sitl/interlock.py` is `forbidden` to
this block.

**2. The import results: the EIGHTH accumulating producer** (`0150` decision 1,
following `0144` decision 5's form for the seventh). `sitl-replay/{job_id}.json`,
one file per import job, written once when the import finishes. The other seven
are `generated/` results, the `apply/` workspace, `backups/<job_id>/` originals,
`verification/{job_id}.json` reports, `repair/{job_id}.json` traces,
`sitl-staging/<job_id>/` deploy folders and `sitl-runs/{job_id}.json` run
results. `0038` decision 4 deferred a retention rule for them on the reasoning
that *"a cleanup rule is itself a deletion feature"*; `0150` decision 2 extends
that deferral a **fifth** time rather than inventing a mechanism nobody asked
for. `PROGRESS.md`'s standing obligation says **eight**.

**One file per job, not self-overwriting**, and that is the whole reason this is
a producer rather than a seventh fixed key: under a self-overwriting shape an
older job's `result_ref` would resolve to a *different* import's cases -- the
*"row that lies"* `0032` decision 1 exists to prevent. That alternative was put
to the operator at `0150`'s gate with the consequence stated and was declined,
for the fourth time in this repository.

**The result path is derived from the job id and is never caller-supplied**, so
there is no path-containment policy *here* to get wrong (`run-block` section 5).
A job id is minted by the job store, not by a request body. Worth stating in a
module that also holds a real allowlist: the guard in `replay.py` bounds the
**input** log the caller names; this **output** needs none.

This module writes; `backend/app/sitl/replay.py` decides what to write and never
touches the data directory itself.
"""

import json
import os
from pathlib import Path
from typing import Any, Final

from pydantic import BaseModel, ConfigDict, Field

from backend.app.config_store import read_stored, write_stored
from backend.app.jobs import resolve_data_dir

# --------------------------------------------------------------------------
# 1. The registered log folders (`0149` decision 1, `0150` decision 1)
# --------------------------------------------------------------------------

#: The sixth fixed-key, self-overwriting file `config_store.py` holds. Fixed and
#: replaced whole, so it accumulates nothing (`0087` decision 7): the list holds
#: what an engineer typed, folder by folder, and is bounded by that act.
REPLAY_CONFIG_FILENAME: Final = "replay-config.json"


# NOTE: every class docstring below is wire-visible -- it is copied into a
# schema regenerated from the model -- so each describes the contract and not
# the reasoning. The reasoning sits in `#` comments above the class.
#
# `roots` carries ABSOLUTE paths, which is the one place this surface differs
# from every other path the product accepts. `resolve_project_dir` refuses an
# absolute path outright because it bounds to `AUTOMATIONAI_PROJECTS_DIR`; a
# fault log lives in a ticket folder or on a share, not under the projects root
# (`0149` decision 1), so the option of making the engineer copy the log under
# that root was put and was NOT taken. The registration act IS the guard
# (`0132` decision 2's words, reused): an engineer who deliberately names a
# folder of fault logs has made the decision, and the product does not
# second-guess which folder and does not go looking on its own.
class _RootList(BaseModel):
    """The absolute paths of the folders telemetry logs may be imported from."""

    roots: tuple[str, ...] = Field(default=())


class ReplayConfigRequest(_RootList):
    """The body of `POST /config/replay`: the registered log folders, replaced whole."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# `extra="ignore"` at the TOP level only -- `0090` decision 4's read-versus-write
# distinction, carried forward a fourth time: an unknown key found in the file is
# most likely a newer build's key seen by an older one, and refusing the whole
# file over it would deny every import to punish a stray key. There is no
# per-entry model to be strict about here, because an entry is a plain string;
# what stands in for `AdsTarget`'s `extra="forbid"` is the guard in `replay.py`,
# which resolves each root and skips one that does not name a directory.
class ReplayConfigFile(_RootList):
    """What `replay-config.json` holds: the registered log folders, or none."""

    model_config = ConfigDict(extra="ignore", frozen=True)


class ReplayConfigView(_RootList):
    """The registered log folders: the 200 of both `GET` and `POST /config/replay`."""

    model_config = ConfigDict(extra="forbid", frozen=True)


#: Read once and reused rather than rebuilt, since it holds nothing -- and
#: "nothing" is the whole default: an absent or unreadable file IS this value,
#: and it denies every import.
EMPTY_REPLAY_CONFIG: Final = ReplayConfigFile()


def read_replay_config() -> ReplayConfigFile:
    """The registered log folders, or the empty list.

    Empty is the ordinary state on a fresh install and the fail-closed answer on
    every bad read; the two are deliberately indistinguishable, because both
    mean the same thing to the guard: refuse every import. Nothing is deleted on
    a bad read -- the next `POST` overwrites it.

    Read on EVERY call, never cached and never at import, so a list change takes
    effect on the next import with no restart -- `require_simulation_target`'s
    rule, for its reason.
    """
    return read_stored(REPLAY_CONFIG_FILENAME, ReplayConfigFile, EMPTY_REPLAY_CONFIG)


def write_replay_config(config: ReplayConfigFile) -> ReplayConfigFile:
    """Replace the registered log folders, atomically.

    Writes `REPLAY_CONFIG_FILENAME` and touches no other file, which keeps the
    stores independent: saving the log folders cannot disturb a byte of
    `sitl-config.json`, and that is `0149` decision 1's whole point rather than
    an incidental property of the implementation.
    """
    return write_stored(REPLAY_CONFIG_FILENAME, config)


# --------------------------------------------------------------------------
# 2. The import results -- the eighth accumulating producer (`0150` decision 1)
# --------------------------------------------------------------------------

#: Under the data directory, beside `generated/`, `apply/`, `backups/`,
#: `verification/`, `repair/`, `sitl-staging/` and `sitl-runs/`.
REPLAYS_DIRNAME: Final = "sitl-replay"

#: The `result_ref` form, following the one shape this repository already uses
#: (`routes/generate.py`'s `ref://generated-code/{job_id}`, `staging`'s
#: `DEPLOY_REF_PREFIX`, and `run_store.RUN_REF_PREFIX` beside it).
REPLAY_REF_PREFIX: Final = "ref://sitl-replay/"


class ReplayUnreadable(Exception):
    """The result file exists and could not be read as a JSON object.

    Worth telling apart from an absent one -- one is an import that has not got
    there, the other is a file that is there and broken -- so the route draws
    its own `404` code for it (`ERR_REPLAY_RESULT_UNREADABLE`), exactly as the
    run's and the deploy record's addresses do. The writer replaces atomically,
    so this is the sliver a crash mid-write leaves rather than a state the
    product produces.
    """


def replays_dir() -> Path:
    """Where every stored import's results live.

    Resolved on every call rather than at import, for the reason
    `run_store.runs_dir` and `case_store.cases_path` both give:
    `backend/tests/conftest.py` sets `AUTOMATIONAI_DATA_DIR` at import time, so
    a path captured at module scope would be whatever the environment held when
    the process started.
    """
    return resolve_data_dir() / REPLAYS_DIRNAME


def replay_path(job_id: str) -> Path:
    """Where this import's results are stored."""
    return replays_dir() / f"{job_id}.json"


def result_ref(job_id: str) -> str:
    """The `result_ref` a finished import puts on its job row."""
    return f"{REPLAY_REF_PREFIX}{job_id}"


def write_replay(job_id: str, document: dict[str, Any]) -> str:
    """Store one import's document and return the `result_ref`. Blocking.

    **Written to a sibling and moved into place with `os.replace`**, which is
    atomic on Windows and POSIX alike, so a crash mid-write leaves either the
    previous bytes or no file -- never a torn one at the address `result_ref`
    names.

    Takes a plain dictionary rather than a model, for the reason
    `run_store.write_run` gives: the served half is a wire model declared beside
    the route, and importing it here would close an import cycle. The caller
    serialises its models; this module writes.

    **The sibling is removed in a `finally`** (`P16R-F`, closing `P16M3-12`
    and intake C29), for `write_run`'s reason one module over: a failed write
    or a failed replace stranded `<job_id>.json.tmp` under `sitl-replay/`,
    which no retention rule will ever sweep.
    """
    path = replay_path(job_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    try:
        temp_path.write_text(json.dumps(document, indent=2), encoding="utf-8")
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return result_ref(job_id)


def read_replay(job_id: str) -> dict[str, Any]:
    """The stored import document as a JSON object. Blocking.

    Raises:
        FileNotFoundError: the import has written no results yet, or failed
            before it did. The caller maps it to `ERR_REPLAY_RESULT_NOT_READY`.
        ReplayUnreadable: the file is torn, holds bytes that are not UTF-8,
            or holds something that is not a JSON object.

    **The read is INSIDE the `try`** (`P16R-F`, closing `P16M3-11` and intake
    C9), exactly as `read_run`'s is: a stored result that is not UTF-8 raised
    `UnicodeDecodeError` -- a `ValueError` -- past the route, which answered
    `500` rather than the `404` code this address declares.
    """
    try:
        text = replay_path(job_id).read_text(encoding="utf-8")
        parsed: object = json.loads(text)
    except ValueError as exc:
        raise ReplayUnreadable(
            f"the results for import {job_id} are not readable JSON: {exc}"
        ) from exc
    if not isinstance(parsed, dict):
        raise ReplayUnreadable(
            f"the results for import {job_id} hold a {type(parsed).__name__}, "
            "not a JSON object"
        )
    return parsed


__all__ = [
    "EMPTY_REPLAY_CONFIG",
    "REPLAYS_DIRNAME",
    "REPLAY_CONFIG_FILENAME",
    "REPLAY_REF_PREFIX",
    "ReplayConfigFile",
    "ReplayConfigRequest",
    "ReplayConfigView",
    "ReplayUnreadable",
    "read_replay",
    "read_replay_config",
    "replay_path",
    "replays_dir",
    "result_ref",
    "write_replay",
    "write_replay_config",
]
