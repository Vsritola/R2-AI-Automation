"""Source-window route endpoint (`P3-B`, decision `0040`).

This is the product's **first surface that returns the engineer's own project
source over HTTP**. Everything unusual about this module follows from that.

Four things to know before changing anything here:

* **Containment is `resolve_readable_source` and nothing else.** `0030`
  decision 1 built it, `P2R-B` hardened it against symlink and junction
  escapes, and `0033` decision 6 forbids a second containment check anywhere.
  This module calls it, does not wrap it, and does not "strengthen" it. The
  reason the store's own write-time check is not enough is stated at
  `context/sources.py:92-105`: a stored path is guaranteed *relative* and not
  guaranteed *contained*.
* **The endpoint additionally serves only files the graph store already holds
  a node for** (`0040` decision 4). That is a different question from
  containment, asked for a different reason: without it, this route would turn
  the whole configured projects root into a readable filesystem over HTTP for
  any holder of the session token. It is enforced with one frozen public read
  and adds no store method.
* **The decode is `0035` decision 4's, imported and never re-implemented.**
  `unwrap` decodes down a `utf-8-sig`/`cp1252`/lossy ladder and `UnwrapResult`
  carries no codec (`twincat_unwrap.py:84-98`), so the original encoding is not
  recoverable here. Asking `unwrap` to report it is an edit inside the
  serialization gate and is a halt, not an in-flight change.
* **Line numbering is `\\n`-counted because the line map's own arithmetic is.**
  `twincat_unwrap.py:262` computes `container_start_line` as
  `text.count("\\n", 0, char_start) + 1`, so line *N* is element *N-1* of
  `text.split("\\n")` and **never** of `splitlines()`, which also breaks on
  `\\r`, `\\x0b`, `\\x0c` and `\\u2028`. On a container holding any of those the
  two would disagree silently, and the click-through would land on the wrong
  line while every test still passed.

Nothing here writes anything, anywhere.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from backend.app.context.sources import resolve_readable_source
from backend.app.diff import decode_for_display
from backend.app.errors import APIException
from backend.app.graph.project_walk import (
    ProjectPathRejectedError,
    resolve_projects_root,
)
from backend.app.graph.runtime import get_graph_store
from backend.app.graph.store import GraphQuery, GraphStore

router = APIRouter(tags=["source"])

# Named after this route rather than borrowed, on `routes/context.py:27-33`'s
# precedent: sending an ingest-named code would misdescribe the failure to any
# client switching on it. `ErrorEnvelope.schema.json` types `code` as an
# unconstrained string with no enum, so a new value breaks no frozen contract.
ERR_PATH_REJECTED = "ERR_SOURCE_PATH_REJECTED"
ERR_FILE_NOT_INDEXED = "ERR_SOURCE_FILE_NOT_INDEXED"
ERR_FILE_NOT_FOUND = "ERR_SOURCE_FILE_NOT_FOUND"
ERR_LINE_OUT_OF_RANGE = "ERR_SOURCE_LINE_OUT_OF_RANGE"

#: Lines either side of the target when the caller does not say. Cosmetic, and
#: decided in flight under master plan 6.4; the page may change it.
DEFAULT_WINDOW_SIDE = 25

#: The server-side hard cap the page setting cannot exceed (`0040` decision 3).
#: Declared on the request model, so it is part of the published contract and a
#: request above it is a `422` rather than a silent clamp -- a clamp would show
#: the engineer less than they asked for without saying so, which is the
#: dishonest-partial-answer failure `0027` decision 1 created `truncated` to
#: prevent. What this bounds is one response; it is **not** an anti-exfiltration
#: control against an authenticated caller, who can simply ask again.
MAX_WINDOW_SIDE = 200


# NOTE: this docstring is wire-visible -- it is copied verbatim into
# `contracts/schemas/SourceWindowRequest.schema.json`, so it describes the
# contract and not the reasoning behind it. The reasoning is `0040` decisions 2
# and 3. `extra="forbid"` follows `GraphQuery` (`store.py:120-135`): an unknown
# key is a `422`, not a window that quietly ignored half the request.
class SourceWindowRequest(BaseModel):
    """The body of `POST /source/window`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: The container's path as the store holds it: relative to the backend's
    #: working directory, forward slashes. The same string `GraphNode.file`
    #: carries, so the page passes it through unchanged.
    file: str

    #: The target line, in **true container coordinates**.
    #: `GraphNode.span.start_line` is already in those coordinates -- the parser
    #: resolves every span through the line map before constructing a node
    #: (`parsers/st_parser.py:360`) -- so no conversion happens anywhere.
    line: int = Field(ge=1)

    #: Lines of context above the target.
    before: int = Field(default=DEFAULT_WINDOW_SIDE, ge=0, le=MAX_WINDOW_SIDE)

    #: Lines of context below the target.
    after: int = Field(default=DEFAULT_WINDOW_SIDE, ge=0, le=MAX_WINDOW_SIDE)


# NOTE: wire-visible, as above -- `contracts/schemas/SourceWindow.schema.json`.
class SourceWindow(BaseModel):
    """A window of a project file's own text, around a target line."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Echoed as given, so a client holding several windows can tell them apart.
    file: str

    #: First line returned, 1-based, after clamping to the file.
    start_line: int = Field(ge=1)

    #: Last line returned, 1-based, inclusive.
    end_line: int = Field(ge=1)

    #: The requested line, echoed. Always within the returned range.
    target_line: int = Field(ge=1)

    #: How many lines the file has, so a caller can say "line 76 of 87"
    #: honestly. A trailing newline terminates the last line rather than
    #: starting a new one.
    total_lines: int = Field(ge=0)

    #: The window's text, one entry per line, `start_line` first.
    lines: tuple[str, ...]

    #: True when characters had to be replaced to read the file as text. The
    #: window is a view only; nothing decoded is ever written anywhere.
    text_is_lossy: bool


def _resolve(file: str) -> Path:
    """The contained absolute path, or raise. Blocking -- `resolve()` hits disk.

    Existence is deliberately not asserted here, matching
    `resolve_readable_source`'s own contract: a contained path that does not
    exist is a stale row, which is a different answer from a refusal.
    """
    return resolve_readable_source(file, resolve_projects_root())


def _is_indexed(store: GraphStore, file: str) -> bool:
    """Whether this tool holds any node for `file`. Blocking -- SQLite read.

    One frozen public read (`0027`'s `/graph/query` shape), so no store method
    is added and `run-block` section 5's W5-F guard is not engaged.
    """
    return bool(store.query(GraphQuery(files=(file,), limit=1)).nodes)


def _split_lines(text: str) -> list[str]:
    """The container's lines under the line map's own numbering.

    Splits on `"\\n"` alone -- see the module docstring for why `splitlines()`
    would be wrong -- then drops a single trailing empty element, so a file
    ending with a newline reports the count every other tool reports rather
    than one more (`0040` decision 4).
    """
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _read_window(path: Path, request: SourceWindowRequest) -> SourceWindow:
    """Read, decode and slice. Blocking -- call it off the event loop."""
    try:
        raw = path.read_bytes()
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError) as exc:
        # Containment already said yes, so this is a stale row rather than an
        # attack. The message names the caller's own relative path and never the
        # resolved absolute one (`0027:188-190`).
        raise APIException(
            code=ERR_FILE_NOT_FOUND,
            message=(
                f"{request.file!r} is in this project's index but is not on "
                "disk. The index may be stale; re-ingest the project."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        ) from exc

    text, text_is_lossy = decode_for_display(raw)
    lines = _split_lines(text)
    total_lines = len(lines)

    if request.line > total_lines:
        raise APIException(
            code=ERR_LINE_OUT_OF_RANGE,
            message=(
                f"{request.file!r} has {total_lines} lines; line "
                f"{request.line} does not exist. The index may be stale; "
                "re-ingest the project."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    start_line = max(1, request.line - request.before)
    end_line = min(total_lines, request.line + request.after)

    # Display-only, and the reason it is needed rather than tidy: the committed
    # `.TcPOU` corpus is CRLF, so splitting on "\n" -- which the line map's
    # arithmetic requires -- leaves a carriage return on every line. Numbering is
    # by index and is unaffected, and the stripped byte is never written
    # anywhere, because nothing in this module writes.
    window = tuple(
        line[:-1] if line.endswith("\r") else line
        for line in lines[start_line - 1 : end_line]
    )

    return SourceWindow(
        file=request.file,
        start_line=start_line,
        end_line=end_line,
        target_line=request.line,
        total_lines=total_lines,
        lines=window,
        text_is_lossy=text_is_lossy,
    )


@router.post("/source/window", response_model=SourceWindow)
async def read_source_window(
    request: SourceWindowRequest, store: GraphStore = Depends(get_graph_store)
) -> SourceWindow:
    """A window of one indexed container's own text, around a target line.

    Answers acceptance criterion 5: `GraphNode.span.start_line` is already in
    true container coordinates, so a caller passes it straight through and gets
    back the lines that surround it in the original `.TcPOU`.

    Run off the event loop: the store read is a blocking SQLite call and the
    file read is blocking I/O, both of which would stall the loop.

    Refusals, in the order they are asked. The order is fixed rather than
    incidental: an out-of-root path must answer `400` from the containment
    guard and never `404` from the membership check, or the guard's signal is
    muddied by a second reason for refusal.

    * `400` -- the path escaped the configured projects root, or no root is
      configured. A refusal, never a clamp, and the message never reveals
      whether an out-of-root path exists.
    * `404` -- the path is contained but this tool has not indexed it, or it is
      indexed but absent from disk, or the file has fewer lines than the request
      asks for.
    * `422` -- the body failed validation, which includes a `before`/`after`
      above the server's hard cap.
    """
    try:
        path = await run_in_threadpool(_resolve, request.file)
    except ProjectPathRejectedError as exc:
        raise APIException(
            code=ERR_PATH_REJECTED,
            message=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc

    if not await run_in_threadpool(_is_indexed, store, request.file):
        raise APIException(
            code=ERR_FILE_NOT_INDEXED,
            message=(
                f"{request.file!r} is not in this project's index. This "
                "endpoint serves only files the tool has ingested; ingest the "
                "project that contains it, or pick a node from the graph."
            ),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return await run_in_threadpool(_read_window, path, request)
