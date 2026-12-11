# 0052 — the frontend CI job creates the repo `.venv` the integration tests pin

- **Status:** Accepted
- **Date:** 2026-08-17
- **Decided by:** the operator, 2026-08-17, at the `P5-A` follow-on gate, presented
  with the fork DEF-40's register entry names and choosing **"ci.yml creates the
  interpreter the tests name"** over a test-side CI-declared override (offered with
  `0021`'s narrow `frontend/**` test-only lift as its precedent; declined because it
  would soften what the gate proves — the tests would pass with whatever interpreter
  CI declares, not necessarily the one the repo pins).
- **Block:** `P5-A` (follow-on session).
- **Scope:** `.github/workflows/ci.yml` (`tier1-handoff-gate-frontend` job: the
  system-python dependency-install step is replaced by a venv-creation step),
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3 (DEF-40 status),
  `docs/verification/evidence/m2-p5a-cloud-resume.txt` (§11).
- **Related:** `0021` (the interpreter pin this record keeps absolute; also this
  fork's shape — `0021` §Decision names the two sides), DEF-27 (why the pin exists),
  DEF-40 (the defect), DEF-19 (the unrelated frontend flake, distinguished in the
  register), `0050` (the resume whose first CI run exposed this).

## Context

`0021` removed the bare-`python` fallback that produced DEF-27's false verdicts and
made the four real-backend xUnit tests name `<repositoryRoot>\.venv\Scripts\python.exe`
explicitly. `ci.yml`'s frontend job installed backend runtime dependencies into the
**runner's system Python** — a step that has been load-bearing for nothing since
`0021`, because the tests never consult system Python. Both facts were born inside the
`0019` interval and first met on run `32080439135`: `Failed: 4, Passed: 12`, every
failure the tests' own deliberate error path ("Repo .venv interpreter not found").
The collision is structural, not conduct; neither side was wrong on its own machine.

## Decision

1. **The "Install backend runtime dependencies for integration tests" step is
   replaced** by one that creates `.venv` at the repository root — the exact path the
   four tests compute — and installs `backend/requirements-runtime.lock` into it,
   mirroring preflight Gate 1's repo-local-venv principle on the runner.
2. **The tests are not touched.** `0021`'s guarantee stays absolute: the gate proves
   the tests pass with the pinned interpreter, on every machine including CI. No
   freeze lift is needed — `.github/workflows/ci.yml` is not `frontend/**`.
3. **The runtime lock, not the full `requirements.lock`,** goes into the runner's
   venv: this venv exists to launch the backend under test, the same purpose the
   replaced step served since before `0019`. The full dev lock (pytest, mypy, ruff)
   belongs to the backend job, which is untouched.
4. **`setup-python` stays in the job.** The venv is created from it, and the
   stub-launch site (`BackendSupervisorLifecycleTests` line 307) still resolves a
   stdlib-only `python` from `PATH` — ambient by `0021`'s own deliberate choice.
5. **The pin is the frontend CI job itself** — "Run xUnit Test Suite" at 16/16 on the
   watched run. There is no GitHub runner locally, so the local record is the yaml
   parse check and step shape in evidence §11; the watched green run is the block's
   own close evidence, per RC-2.

## Consequences

The frontend job spends a few extra seconds creating the venv; in exchange the
deterministic false-fail is gone and the job tests the same interpreter contract a
developer machine does. A genuinely broken venv creation still fails legibly — either
the step itself fails, or the tests raise their own by-name interpreter error.

## Not decided here

- Whether the gate should someday test the **frozen executable** instead of a dev
  interpreter — the packaging question DEF-17b / `W6-B` owns (`0021` already deferred
  it once).
- Extending CI path-gating to `installer-manifest-build`'s trigger — the standing
  candidate `0050` names.
