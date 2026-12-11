# Test Data Fixtures

Directory for sample codebases and test fixtures used by golden parser tests and integration tests.

Structure:
- st/: Sample Structured Text files (.st, .exp) and TwinCAT XML containers (.TcPOU, .TcDUT, .TcGVL).
- project/: A synthesized 32-POU TwinCAT project corpus (`PlantLine_PLC`), for graph and ingest tests.
- multiplc/: Two synthesized controller projects under one walked root, carrying the NetVar, ADS and EtherCAT-bridge declarations acceptance criterion 7 is drilled against (`P13-J`).
- intouch/: A hand-written InTouch tag list in the DBDump CSV layout, for the tag-list reader (`P17-D`).
- quickscripts/: Four hand-written Wonderware InTouch QuickScripts, one script per file, for the QuickScript reader (`P17-D2`).
- sql/: Five hand-written SQL files -- a schema, routines in DELIMITER blocks, a dump head, and two that are not SQL -- for the SQL reader (`P17-E`).
- csharp/: Six hand-written C# files -- two halves of a partial class, a top-level program, a broken file, and two that are not C# -- for the C# reader (`P17-G`).
- cpp/: Five hand-written C++ files -- a header, a module, a macro-shaped module, and two that are not C++ -- for the C++ reader (`P17-F`).
- mysql/: MySQL DDL and script fixtures.
- malformed/: Malformed fixtures for graceful degradation testing.

## Path discipline (DEF-18, decision 0013)

Fixtures under this directory are always addressed by repository-relative
path (for example `testdata/st/FB_Pump.TcPOU`) and handed to parsers in
that form, from the repository root. Node ids hash the path string, so an
absolute path makes every id — and every golden snapshot — depend on the
machine's checkout location. See
`docs/decisions/0013-golden-fixture-path-independence.md`.
