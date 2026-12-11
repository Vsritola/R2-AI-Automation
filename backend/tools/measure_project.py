"""Measure the code graph against a real TwinCAT project (block `P8-A`).

Why this script exists
----------------------
Every tuned number in the product descends from one 47-file synthetic
fixture: the diagram's 2000-node ceiling and its depth of 6
(`backend/app/ui/app.js`), the 8000-token request budget
(`backend/app/context/budget.py`), and `DEF-33`'s 94-token
`graph_selected_code` figure. No real project has ever been measured.

A real project cannot leave the machine it lives on, so this script runs
*there* and prints one aggregate block that a person can read in full before
pasting it back. That block is the only thing that crosses the boundary.

What it will not emit
---------------------
No file names, no POU/GVL/DUT names, no variable names, no comments, no
source text, and no path below the project root. The project folder's own
name appears only as a salted hash prefix; the salt is random per run and is
never printed, so a hash can neither be reversed nor linked across runs.

Why it is safe to run beside confidential code
----------------------------------------------
1. The graph path performs no network I/O and calls no LLM. Re-derive with
   `grep -rEn 'llm|anthropic|openai|http[sx]?[.]|requests[.]|urlopen'
   backend/app/graph/ backend/app/routes/ingest.py`, which exits 1 with
   empty output - that absence is the finding.
2. This script blocks egress at the socket layer *before* it imports any
   product code: every connection to an address that is not this machine's
   own loopback raises `EgressBlockedError` and aborts the run, so a silent
   send is not possible - the failure mode is a crash, not a leak. Loopback
   is allowed because `asyncio` on Windows builds its wake-up pipe out of a
   loopback socket pair, and loopback cannot leave the machine; the report
   states how many loopback connections were made so that claim is checkable
   rather than merely asserted.
3. Token counts come from `LLMProvider.count_tokens`, which is local
   arithmetic - `ceil(len(text) / 3.5 * 1.15)`. No provider is ever asked to
   complete anything and no credential is read.
4. The project folder is only ever opened for reading. The graph database is
   created in a temporary directory and deleted when the run ends.

Usage
-----
    python backend/tools/measure_project.py <path-to-project-folder>

Run it from the repository root using the repository's virtual environment.
The project folder may live anywhere on the machine; this script changes its
own working directory to the folder's parent, which is what the store's
repository-relative path rule requires (`store.py` `_check_repository_relative`,
`project_walk.resolve_projects_root`).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import ipaddress
import os
import platform
import secrets
import shutil
import socket
import sqlite3
import statistics
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path
from typing import Any

#: Resolved at import, before any working-directory change.
SELF_PATH = Path(__file__).resolve()

#: The repository root. Running this file as a script puts its own directory
#: on `sys.path`, not the root, so `import backend...` would fail; adding the
#: root here is what lets the operator run it from anywhere on the machine.
#: A frozen build carries its own import table and has no repository around
#: it, so the insertion is skipped there rather than adding a stray path.
REPO_ROOT = SELF_PATH.parents[2]
if not getattr(sys, "frozen", False) and str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

#: Field width for the aggregate block, so every value lines up.
LABEL_WIDTH = 30


class EgressBlockedError(RuntimeError):
    """Raised if anything tries to connect anywhere but this machine."""


#: How many loopback connections were permitted. Printed in the report so a
#: reader can see that the only local traffic was the event loop's own
#: wake-up pipe rather than having to take that on trust.
LOOPBACK_PERMITTED = [0]

_LOOPBACK_NAMES = frozenset({"localhost", ""})


def _is_local(address: object) -> bool:
    """True only for a destination that cannot leave this machine.

    A `str`/`bytes` address is an AF_UNIX path, which is a filesystem object
    and not a network peer. A tuple address is checked against the loopback
    range. A hostname that is not an IP literal is refused rather than
    resolved, because resolving it would itself be a network call.
    """
    if isinstance(address, (str, bytes)):
        return True
    if not isinstance(address, tuple) or not address:
        return False
    host = address[0]
    if isinstance(host, bytes):
        host = host.decode("ascii", errors="replace")
    if not isinstance(host, str):
        return False
    if host.lower() in _LOOPBACK_NAMES:
        return True
    try:
        return ipaddress.ip_address(host.split("%", 1)[0]).is_loopback
    except ValueError:
        return False


def block_egress() -> None:
    """Refuse every connection to anywhere but this machine's loopback.

    Installed before any product module is imported. This is belt and
    braces: the graph path has no network call to begin with (see the module
    docstring), and this turns that audited fact into an enforced one. A
    crash is the safe direction for a guard; a silent send is not.

    Loopback is permitted rather than blocked outright because `asyncio` on
    Windows builds its own wake-up pipe out of a loopback socket pair, so a
    blanket block stops the ingest coroutine from ever starting. Loopback
    traffic cannot leave the machine, which is the property that matters, and
    every permitted call is counted and reported.
    """
    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex
    real_sendto = socket.socket.sendto
    real_create_connection = socket.create_connection

    def refuse(where: object) -> EgressBlockedError:
        return EgressBlockedError(
            "this run may not connect to anything but its own machine; a "
            f"connection to a {type(where).__name__} destination was "
            "attempted and the run was aborted rather than allowed to send"
        )

    def connect(self: Any, address: Any, *args: Any, **kwargs: Any) -> Any:
        if not _is_local(address):
            raise refuse(address)
        LOOPBACK_PERMITTED[0] += 1
        return real_connect(self, address, *args, **kwargs)

    def connect_ex(self: Any, address: Any, *args: Any, **kwargs: Any) -> Any:
        if not _is_local(address):
            raise refuse(address)
        LOOPBACK_PERMITTED[0] += 1
        return real_connect_ex(self, address, *args, **kwargs)

    def sendto(self: Any, *args: Any, **kwargs: Any) -> Any:
        if not args or not _is_local(args[-1]):
            raise refuse(args[-1] if args else None)
        LOOPBACK_PERMITTED[0] += 1
        return real_sendto(self, *args, **kwargs)

    def create_connection(address: Any, *args: Any, **kwargs: Any) -> Any:
        if not _is_local(address):
            raise refuse(address)
        LOOPBACK_PERMITTED[0] += 1
        return real_create_connection(address, *args, **kwargs)

    setattr(socket.socket, "connect", connect)
    setattr(socket.socket, "connect_ex", connect_ex)
    setattr(socket.socket, "sendto", sendto)
    setattr(socket, "create_connection", create_connection)


def self_digest() -> str:
    """SHA-256 of this file with line endings normalised to LF.

    Normalising is what makes the printed number reproducible from the
    commit: git stores this file with LF, so the value equals
    `git show <ref>:backend/tools/measure_project.py | sha256sum` regardless
    of how the running copy was checked out (decision `0060`).
    """
    raw = SELF_PATH.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def salted(value: str, salt: bytes) -> str:
    """An 8-hex-character salted hash prefix of `value`.

    The salt is random per run and is never printed, so the prefix identifies
    a thing consistently *within* one report and is useless outside it.
    """
    return hashlib.sha256(salt + value.encode("utf-8")).hexdigest()[:8]


def distribution(values: list[int]) -> dict[str, int]:
    """min / median / mean / p90 / p99 / max over `values`, all integers."""
    if not values:
        return {
            "count": 0,
            "min": 0,
            "median": 0,
            "mean": 0,
            "p90": 0,
            "p99": 0,
            "max": 0,
        }
    ordered = sorted(values)
    last = len(ordered) - 1

    def pct(fraction: float) -> int:
        return ordered[min(last, int(round(fraction * last)))]

    return {
        "count": len(ordered),
        "min": ordered[0],
        "median": int(statistics.median(ordered)),
        "mean": int(round(statistics.fmean(ordered))),
        "p90": pct(0.90),
        "p99": pct(0.99),
        "max": ordered[-1],
    }


class Report:
    """The one aggregate block, accumulated line by line."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def rule(self, title: str = "") -> None:
        if title:
            self.lines.append("")
            self.lines.append(f"-- {title} " + "-" * max(0, 74 - len(title)))
        else:
            self.lines.append("=" * 78)

    def text(self, line: str = "") -> None:
        self.lines.append(line)

    def field(self, label: str, value: object) -> None:
        self.lines.append(f"{label:<{LABEL_WIDTH}}: {value}")

    def spread(self, label: str, values: dict[str, int]) -> None:
        self.field(
            label,
            "min {min} / median {median} / mean {mean} / "
            "p90 {p90} / p99 {p99} / max {max}".format(**values),
        )

    def render(self) -> str:
        return "\n".join(self.lines)


def _sql_counts(conn: sqlite3.Connection, sql: str) -> list[tuple[str, int]]:
    """Run a `SELECT <label>, COUNT(*)` and return it sorted by count."""
    rows = conn.execute(sql).fetchall()
    return sorted(((str(a), int(b)) for a, b in rows), key=lambda r: -r[1])


def _scalar(conn: sqlite3.Connection, sql: str) -> int:
    row = conn.execute(sql).fetchone()
    return int(row[0]) if row and row[0] is not None else 0


def _project_stamps(db_path: Path) -> list[str]:
    """Every distinct `GraphNode.project` value the parser stamped."""
    uri = f"file:{db_path.as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        rows = conn.execute(
            "SELECT DISTINCT project FROM nodes ORDER BY project"
        ).fetchall()
    return [str(row[0]) for row in rows]


def _decode_census(paths: list[Path]) -> tuple[int, int, int]:
    """Walk the decode ladder over every container without parsing it.

    Mirrors `st_parser._decode_text`'s ladder - `utf-8-sig`, then `cp1252`,
    then lossy `utf-8` - so the report can state how many containers are not
    UTF-8 independently of what ingest recorded. Both numbers are printed; if
    they disagree, that disagreement is itself a finding.

    Returns `(utf8_ok, cp1252_fallback, lossy)`.
    """
    utf8_ok = 0
    cp1252 = 0
    lossy = 0
    for path in paths:
        raw = path.read_bytes()
        try:
            raw.decode("utf-8-sig")
            utf8_ok += 1
            continue
        except UnicodeDecodeError:
            pass
        try:
            raw.decode("cp1252")
            cp1252 += 1
        except UnicodeDecodeError:
            lossy += 1
    return utf8_ok, cp1252, lossy


def measure(project_path: Path, report: Report) -> None:
    """Ingest `project_path` into a throwaway store and fill in `report`."""
    # Imported here, not at module scope, so `block_egress()` is already in
    # force before any product module loads - and so ruff's E402 stays happy.
    from backend.app.context.budget import (
        DEFAULT_TOTAL_BUDGET,
        SectionName,
        fillable_tokens,
        reserved_output_tokens,
        resolve_total_budget,
    )
    from backend.app.context.sources import (
        DEFAULT_STRATEGY,
        build_code_chunks,
        build_preview,
        default_token_counter,
        select_pool,
    )
    from backend.app.graph.models import EdgeKind, NodeKind
    from backend.app.graph.project_walk import (
        SOURCE_SUFFIXES,
        collect_source_files,
        ingest_project,
        resolve_projects_root,
    )
    from backend.app.graph.store import (
        DEFAULT_QUERY_LIMIT,
        MAX_QUERY_LIMIT,
        MAX_SUBGRAPH_NODES,
        GraphQuery,
        GraphStore,
        SubgraphRequest,
        TraversalDirection,
    )
    from backend.app.rule_library import DEFAULT_RULE_SETS
    from backend.app.rule_reader import generate_st_system_prompt

    salt = secrets.token_bytes(16)

    # The store refuses an absolute stored path, and `resolve_projects_root`
    # refuses a root outside the process working directory. Both are
    # satisfied by working from the project's parent, which is exactly what
    # `resolve_project_dir` hands the walker in the running product.
    base = project_path.parent
    os.chdir(base)
    os.environ["AUTOMATIONAI_PROJECTS_DIR"] = "."
    project_dir = Path(project_path.name)

    # ---- corpus -------------------------------------------------------
    # The walk collects every ending the parser registry registers, which
    # since `P17-D` includes one that is not a container (record `0180`).
    # `containers` stays the container files, so every use of it below keeps
    # its meaning; any other collected ending is counted on its own line.
    collected = collect_source_files(project_dir)
    folded = {s.casefold(): s for s in SOURCE_SUFFIXES}
    containers = [p for p in collected if p.suffix.casefold() in folded]
    all_files = [p for p in project_dir.rglob("*") if p.is_file()]
    sizes = [p.stat().st_size for p in containers]
    by_suffix: dict[str, int] = {s: 0 for s in SOURCE_SUFFIXES}
    for path in containers:
        by_suffix[folded[path.suffix.casefold()]] += 1
    other_endings: dict[str, int] = {}
    for path in collected:
        ending = path.suffix.casefold()
        if ending not in folded:
            other_endings[ending] = other_endings.get(ending, 0) + 1

    report.rule("CORPUS")
    report.field("PROJECT_ID", salted(project_path.name, salt))
    report.field("FILES_UNDER_ROOT", len(all_files))
    report.field("CONTAINERS_FOUND", len(containers))
    for suffix in SOURCE_SUFFIXES:
        report.field(f"  {suffix}", by_suffix[suffix])
    for ending in sorted(other_endings):
        report.field(
            f"  {ending} (collected, not a container)", other_endings[ending]
        )
    report.field("FILES_NOT_CONTAINERS", len(all_files) - len(containers))
    report.field("CONTAINER_BYTES_TOTAL", sum(sizes))
    report.spread("CONTAINER_BYTES", distribution(sizes))

    utf8_ok, cp1252, lossy = _decode_census(containers)
    report.field("DECODE_UTF8_SIG_OK", utf8_ok)
    report.field("DECODE_FELL_BACK_CP1252", cp1252)
    report.field("DECODE_LOSSY", lossy)
    report.text(
        "  (ladder census taken by this script, mirroring "
        "st_parser._decode_text;"
    )
    report.text("   ingest's own count appears under WARNINGS below)")

    if not containers:
        report.text("")
        report.text(
            "FINDING: no .TcPOU / .TcDUT / .TcGVL container was found under "
            "this folder."
        )
        report.text(
            "Nothing further can be measured. Check that the path points at "
            "the PLC project."
        )
        return

    # ---- ingest -------------------------------------------------------
    tmp_dir = Path(tempfile.mkdtemp(prefix="aai-measure-"))
    db_path = tmp_dir / "graph.db"
    try:
        store = GraphStore(db_path)
        store.open()
        try:
            store.apply_schema()
        finally:
            store.close()

        started = time.perf_counter()
        summary = asyncio.run(ingest_project(store, project_dir))
        elapsed = time.perf_counter() - started

        report.rule("INGEST")
        report.field("FILES_COLLECTED", summary.files_collected)
        report.field("FILES_INDEXED", summary.files_indexed)
        report.field("RESOLVER_WARNINGS", summary.warnings)
        report.field("WALL_SECONDS", f"{elapsed:.2f}")
        if summary.files_indexed:
            per_file = elapsed / summary.files_indexed
            report.field("SECONDS_PER_CONTAINER", f"{per_file:.4f}")
        report.field("DB_BYTES", db_path.stat().st_size)

        _report_store(db_path, report)
        _report_ui_view(
            store,
            report,
            NodeKind=NodeKind,
            EdgeKind=EdgeKind,
            GraphQuery=GraphQuery,
            SubgraphRequest=SubgraphRequest,
            TraversalDirection=TraversalDirection,
            DEFAULT_QUERY_LIMIT=DEFAULT_QUERY_LIMIT,
            MAX_SUBGRAPH_NODES=MAX_SUBGRAPH_NODES,
        )

        # ---- which "project" is which ---------------------------------
        # `IngestSummary.project` is the folder the engineer pointed at;
        # `GraphNode.project` is the PLC project the parser stamped. Every
        # filtered read - `GraphQuery.projects`, `GenerateRequest.project`,
        # and through them diff and apply - matches the second. A caller that
        # passes back the first gets an answer with nothing in it and no
        # error. Measured here rather than assumed, because on a real project
        # the two names may or may not coincide.
        stamps = _project_stamps(db_path)
        report.rule("PROJECT IDENTITY")
        report.field("FOLDER_NAME_ID", salted(summary.project, salt))
        report.field("PARSER_STAMPS", len(stamps))
        for stamp in stamps:
            report.field("  stamp_id", salted(stamp, salt))
        report.field("FOLDER_NAME_IS_A_STAMP", summary.project in stamps)

        counter = default_token_counter()
        by_folder, by_folder_capped = select_pool(
            store,
            project=summary.project,
            node_ids=(),
            strategy=DEFAULT_STRATEGY,
        )
        report.field("POOL_NODES_BY_FOLDER_NAME", len(by_folder))
        report.field("POOL_CAPPED_BY_FOLDER_NAME", by_folder_capped)
        stamp_filter = stamps[0] if len(stamps) == 1 else None
        pool, pool_capped = select_pool(
            store,
            project=stamp_filter,
            node_ids=(),
            strategy=DEFAULT_STRATEGY,
        )
        report.field("POOL_NODES_BY_PARSER_STAMP", len(pool))
        report.field("POOL_CAPPED_BY_PARSER_STAMP", pool_capped)
        code = build_code_chunks(
            pool, resolve_projects_root(), indexed=store.file_index_state
        )
        chunks, unreadable = code.chunks, code.unreadable
        chunk_tokens = [counter(chunk.text) for chunk in chunks]

        report.rule("CONTEXT / graph_selected_code")
        report.field("TOTAL_BUDGET", resolve_total_budget(None))
        report.field("DEFAULT_TOTAL_BUDGET", DEFAULT_TOTAL_BUDGET)
        report.field(
            "RESERVED_FOR_OUTPUT", reserved_output_tokens(DEFAULT_TOTAL_BUDGET)
        )
        report.field("FILLABLE", fillable_tokens(DEFAULT_TOTAL_BUDGET))
        report.field("POOL_NODES", len(pool))
        # `0125` decision 3 raised the pool read to `MAX_QUERY_LIMIT`, so this is
        # the bound the pool can actually hit (`0169` decision 9, P16M10-08).
        report.field("POOL_CAPPED_AT_QUERY_LIMIT", len(pool) >= MAX_QUERY_LIMIT)
        report.field("CHUNKS_BUILT", len(chunks))
        report.field("CHUNKS_UNREADABLE", len(unreadable))
        report.field("CHUNKS_STALE", len(code.stale))
        report.field("STALE_FILES", len(code.notes))
        report.field("CHUNK_TOKENS_TOTAL", sum(chunk_tokens))
        report.spread("CHUNK_TOKENS", distribution(chunk_tokens))

        # Built with the parser stamp, not the folder name: with the folder
        # name every code section would be empty and the figure would measure
        # the defect above rather than the project.
        bundle = build_preview(
            store,
            project=stamp_filter,
            instructions=generate_st_system_prompt(effective=DEFAULT_RULE_SETS),
            prompt="Explain what this code does.",
        )
        report.field("BUNDLE_TOTAL_TOKENS", bundle.total_tokens)
        report.field("BUNDLE_BUDGET", bundle.budget)
        for section in bundle.sections:
            if section.name != SectionName.GRAPH_SELECTED_CODE.value:
                continue
            report.field("CODE_SECTION_ALLOWANCE", section.budget)
            report.field("CODE_SECTION_TOKENS", section.token_count)
            report.field("CODE_NODES_INCLUDED", len(section.included))
            report.field("CODE_NODES_EXCLUDED", len(section.excluded))
            if section.included:
                fitted = section.token_count / len(section.included)
                report.field("TOKENS_PER_INCLUDED_NODE", f"{fitted:.1f}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _report_store(db_path: Path, report: Report) -> None:
    """Aggregate the built graph straight out of SQLite, counts only."""
    uri = f"file:{db_path.as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        node_total = _scalar(conn, "SELECT COUNT(*) FROM nodes")
        edge_total = _scalar(conn, "SELECT COUNT(*) FROM edges")

        report.rule("GRAPH")
        report.field("INDEXED_CONTAINERS", _scalar(conn, "SELECT COUNT(*) FROM files"))
        report.field(
            "DISTINCT_FILES_IN_NODES",
            _scalar(conn, "SELECT COUNT(DISTINCT file) FROM nodes"),
        )
        report.field(
            "DISTINCT_PROJECT_STAMPS",
            _scalar(conn, "SELECT COUNT(DISTINCT project) FROM nodes"),
        )
        report.field("NODES_TOTAL", node_total)
        for kind, count in _sql_counts(
            conn, "SELECT kind, COUNT(*) FROM nodes GROUP BY kind"
        ):
            report.field(f"  node.{kind}", count)
        for domain, count in _sql_counts(
            conn, "SELECT domain, COUNT(*) FROM nodes GROUP BY domain"
        ):
            report.field(f"  domain.{domain}", count)
        report.field("EDGES_TOTAL", edge_total)
        for kind, count in _sql_counts(
            conn, "SELECT kind, COUNT(*) FROM edges GROUP BY kind"
        ):
            report.field(f"  edge.{kind}", count)

        spans = [
            int(row[0])
            for row in conn.execute(
                "SELECT span_end_line - span_start_line + 1 FROM nodes"
            ).fetchall()
        ]
        report.spread("NODE_SPAN_LINES", distribution(spans))

        touched = conn.execute(
            "SELECT node_id, COUNT(*) FROM ("
            "SELECT src AS node_id FROM edges "
            "UNION ALL SELECT dst AS node_id FROM edges"
            ") GROUP BY node_id"
        ).fetchall()
        degrees = [int(row[1]) for row in touched]
        degrees.extend([0] * max(0, node_total - len(degrees)))
        report.field("NODES_WITH_NO_EDGE", degrees.count(0))
        report.spread("NODE_DEGREE", distribution(degrees))

        report.rule("WARNINGS (ingest's own record)")
        warn_total = _scalar(conn, "SELECT COUNT(*) FROM ingest_warnings")
        report.field("WARNINGS_TOTAL", warn_total)
        report.field(
            "FILES_WITH_A_WARNING",
            _scalar(conn, "SELECT COUNT(DISTINCT file) FROM ingest_warnings"),
        )
        for code, count in _sql_counts(
            conn, "SELECT code, COUNT(*) FROM ingest_warnings GROUP BY code"
        ):
            report.field(f"  {code}", count)
        for stage, count in _sql_counts(
            conn, "SELECT stage, COUNT(*) FROM ingest_warnings GROUP BY stage"
        ):
            report.field(f"  stage.{stage}", count)
        if not warn_total:
            report.text("  (none)")


def _report_ui_view(store: Any, report: Report, **types: Any) -> None:
    """Replay exactly what `backend/app/ui/app.js` asks the backend for.

    The page sends no `limit` on either `/graph/query` call, so both the file
    tree and the whole-project diagram are seeded from at most
    `DEFAULT_QUERY_LIMIT` file nodes. That is the product's real behaviour and
    is reproduced here rather than corrected.
    """
    NodeKind = types["NodeKind"]
    EdgeKind = types["EdgeKind"]
    GraphQuery = types["GraphQuery"]
    SubgraphRequest = types["SubgraphRequest"]
    TraversalDirection = types["TraversalDirection"]

    seed_result = store.query(GraphQuery(kinds=(NodeKind.FILE,)))
    seeds = tuple(node.id for node in seed_result.nodes)

    report.rule("WHAT THE PAGE ACTUALLY SEES")
    report.field("QUERY_DEFAULT_LIMIT", types["DEFAULT_QUERY_LIMIT"])
    report.field("FILE_NODES_RETURNED", len(seeds))
    report.field("FILE_QUERY_TRUNCATED", seed_result.truncated)

    if not seeds:
        report.text("  (no file nodes; nothing to draw)")
        return

    tree = store.subgraph(
        SubgraphRequest(
            seed_ids=seeds,
            edge_kinds=(EdgeKind.DECLARES,),
            direction=TraversalDirection.OUTBOUND,
            depth=2,
        )
    )
    report.field("TREE_NODES", len(tree.nodes))
    report.field("TREE_EDGES", len(tree.edges))
    report.field("TREE_TRUNCATED", tree.truncated)

    whole = store.subgraph(
        SubgraphRequest(
            seed_ids=seeds,
            edge_kinds=(
                EdgeKind.CALLS,
                EdgeKind.DECLARES,
                EdgeKind.READS,
                EdgeKind.WRITES,
            ),
            direction=TraversalDirection.BOTH,
            depth=6,
            max_nodes=2000,
        )
    )
    report.field("DIAGRAM_MAX_NODES_ASKED", 2000)
    report.field("DIAGRAM_STORE_CEILING", types["MAX_SUBGRAPH_NODES"])
    report.field("DIAGRAM_NODES", len(whole.nodes))
    report.field("DIAGRAM_EDGES", len(whole.edges))
    report.field("DIAGRAM_TRUNCATED", whole.truncated)

    degree: dict[str, int] = {node.id: 0 for node in whole.nodes}
    for edge in whole.edges:
        if edge.src in degree:
            degree[edge.src] += 1
        if edge.dst in degree:
            degree[edge.dst] += 1
    report.spread("DIAGRAM_DEGREE", distribution(list(degree.values())))


def header(report: Report) -> None:
    """The preamble: what this block is, and what it is not."""
    report.rule()
    report.text("AutomationAI - real project measurement (block P8-A)")
    report.rule()
    report.text(
        "This block is the ONLY thing that leaves this machine. Read every"
    )
    report.text(
        "line before pasting it. It carries no file names, no symbol names,"
    )
    report.text("no source text and no paths.")
    report.text("")
    report.field("SCRIPT_SHA256", self_digest())
    report.text(
        "  reproduce with: git show <ref>:backend/tools/measure_project.py "
        "| sha256sum"
    )
    report.field("PYTHON", platform.python_version())
    report.field("OS", f"{platform.system()} {platform.release()}")
    report.field("RUN_MODE", "in-process ingest (no HTTP server, no install)")
    report.field(
        "NETWORK_POLICY", "any non-loopback connection aborts the run"
    )
    report.field("LLM", "never constructed, never called")
    report.field("PROJECT_FOLDER_WRITES", "none (read-only; db in a temp dir)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Measure the AutomationAI code graph against a real TwinCAT "
            "project and print one aggregate block."
        )
    )
    parser.add_argument(
        "project",
        help="path to the project folder holding the .TcPOU/.TcDUT/.TcGVL files",
    )
    args = parser.parse_args(argv)

    project_path = Path(args.project).expanduser()
    try:
        project_path = project_path.resolve(strict=True)
    except OSError:
        print("BLOCKED: that path does not exist.", file=sys.stderr)
        return 2
    if not project_path.is_dir():
        print("BLOCKED: that path is not a folder.", file=sys.stderr)
        return 2
    if project_path.parent == project_path:
        print(
            "BLOCKED: point at the project folder, not a drive root.",
            file=sys.stderr,
        )
        return 2

    report = Report()
    header(report)
    try:
        measure(project_path, report)
    except EgressBlockedError:
        print(
            "ABORTED: something tried to open a network connection. Nothing "
            "was sent. Please report this - it should be impossible.",
            file=sys.stderr,
        )
        return 3
    except Exception as exc:
        report.rule("FINDING: THE MEASUREMENT COULD NOT COMPLETE")
        report.field("EXCEPTION_TYPE", type(exc).__name__)
        report.field("EXCEPTION_MODULE", type(exc).__module__)
        report.text(
            "  The message is withheld here because it may name a file. It is"
        )
        report.text(
            "  on your screen below; paste it only if it names nothing"
        )
        report.text("  confidential.")
        print(report.render())
        print("", file=sys.stderr)
        raise

    report.rule("NETWORK")
    report.field("NON_LOOPBACK_CONNECTIONS", 0)
    report.field("LOOPBACK_CONNECTIONS", LOOPBACK_PERMITTED[0])
    report.text(
        "  A non-zero non-loopback count is impossible: the run aborts on the"
    )
    report.text(
        "  first such attempt and prints no report at all. The loopback count"
    )
    report.text("  is asyncio's own wake-up pipe.")

    report.text("")
    report.rule()
    report.text("END OF REPORT - nothing above this line names anything.")
    report.rule()
    print(report.render())
    return 0


if __name__ == "__main__":
    block_egress()
    raise SystemExit(main())
