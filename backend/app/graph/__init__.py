"""Code graph engine package (blueprint §6).

Holds the graph data models, the SQLite schema/DDL and the GraphStore
interface. Design frozen at Milestone 2 Wave 1 Block C; see
`docs/decisions/0010-graph-and-parser-contract-freeze.md`.

This package exists as an explicit package (rather than an implicit
namespace package) so module resolution is unambiguous under the
repository's current mypy configuration (DEF-16).
"""

from backend.app.graph.vec_runtime import ensure_sqlite_vec_runtime

ensure_sqlite_vec_runtime()
