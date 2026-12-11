# PlantLine_PLC — TwinCAT test corpus

Synthesized, original TwinCAT 3 PLC project, authored directly in this repository as
a fixture for R2-AI's parser and code-graph tests. No Beckhoff sample project, vendor
tutorial project, customer project, or other third-party TwinCAT source was copied,
adapted, or transcribed into this corpus — see decision `0006`.

Domain: a bottling and packaging line with clean-in-place (CIP). This domain was
chosen because it naturally yields a layered call graph — line → station → device →
utility — rather than a flat one, while staying recognisable to the automation
engineer this product is built for.

## Census

- 32 `.TcPOU` (function blocks, programs, functions)
- 8 `.TcDUT` (enums and structs)
- 5 `.TcGVL` (global variable lists)

45 parseable files, plus 4 inert files that are never parsed by the Structured Text
parser: this `README.md`, `PlantLine.sln`, `PlantLine/PlantLine.tsproj`, and
`PlantLine/PlantLine_PLC/PlantLine_PLC.plcproj` — 49 files total.

The `.plcproj` file is the project-name anchor (decision `0012` §5): its directory
name, `PlantLine_PLC`, is the project name every node id in this corpus inherits.
The `.sln` and `.tsproj` files exist only for filesystem realism, matching a real
TwinCAT XAE checkout; they carry no graph content.
