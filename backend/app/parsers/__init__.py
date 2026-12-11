"""Language parser package (blueprint §6).

Holds the parser protocol, the shared degradation ladder and the TwinCAT
line-offset map. Contracts frozen at Milestone 2 Wave 1 Block C; see
`docs/decisions/0010-graph-and-parser-contract-freeze.md`.

This package exists as an explicit package (rather than an implicit namespace
package) so module resolution is unambiguous under the repository's current
mypy configuration (DEF-16).
"""
