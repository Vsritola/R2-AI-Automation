"""The evaluation harness (`0091`).

Lives under `backend/` rather than under `/eval` for one reason, and it is a
gate reason rather than a taste one: `ruff check backend/`, `mypy backend/`
and `pytest backend/tests` are the six lines that gate this repository, and
**none of them names `eval`** (`P13-C` `F2`). Code placed in `/eval` would be
unlinted, untyped and untested. `0091` decision 1 splits the two halves --
code here, and the task set, transcripts and scorecards under `/eval`, which
is the half `BLUEPRINT_V2_5.md` section 13's words actually describe.

**Nothing under `backend/app/` imports this package, and nothing here may be
imported from there.** `installer/build_backend.py` drives PyInstaller from
`backend/app/main.py` with an explicit hidden-import list and no `collect-all`
or `collect-submodules` (`P13-C` `F11`), so the bundle is import-driven and
this package does not reach a user machine. That property is load-bearing for
`0091` decision 1, not incidental: a later block that adds a collect-all to
the spec generator ships the harness to customers.

The harness **measures** the generation path. It does not modify it: nothing
under `backend/app/llm/`, `backend/app/apply.py` or `backend/prompts/` is
touched, and record/replay is two subclasses of the one abstract method the
seam already exposes.
"""
