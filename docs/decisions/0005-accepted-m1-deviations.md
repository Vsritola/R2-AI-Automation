# Decision 0005: Accepted Milestone 1 Deviations

- **Status:** Approved
- **Date:** 2026-07-31

## Context

The Milestone 1 verification audit (`M1_VERIFICATION_REPORT_From_Fable.md`, F-22)
identified three implementation choices that deviate from the blueprint's literal
wording. None are defects; each is ratified here as a deliberate, documented
deviation rather than left as an ambiguity for a future session to trip over.

## Decisions

### 1. Install folder prefix: `app-v<semver>` (not `app-<semver>`)

`installer.iss` produces `%LOCALAPPDATA%\AutomationAI\app-v0.1.0`. The blueprint's
§2 wording is `app-<semver>` (no `v`). **Ratified as-is.** The `v` prefix is kept
for readability in file explorers and support tickets; it does not affect the
per-user, versioned-folder guarantee the blueprint requires. Any tooling or
documentation referencing the install path should use `app-v<semver>`.

### 2. `PORT` environment variable in place of a `--port 0` CLI flag

The blueprint's §3 wording describes dynamic port allocation via a `--port 0`
command-line flag; the actual implementation (`backend/app/main.py`,
`BackendSupervisor.cs`) passes `PORT=0` as an environment variable instead.
**Ratified as functionally equivalent.** Both approaches achieve the same
race-free ephemeral-port bind (`backend/app/bootstrap.py`); the environment
variable was chosen because it requires no argument-parsing library in the
backend entrypoint. Recorded here as an accepted deviation rather than switched,
since switching now would touch both the frontend launch code and the backend
entrypoint for no behavioral gain.

### 3. Unauthenticated `/health` and `/` endpoints

Blueprint §3 states session bearer token auth applies to requests generally,
in absolute terms. `backend/app/main.py` deliberately leaves `/health` and `/`
outside the protected-route dependency. **Ratified as a deliberate, narrow
exception.** These are readiness/liveness probes consumed by
`BackendSupervisor.VerifyBackendReadiness` before a bearer token is even known
to the polling caller; requiring auth on the readiness check would create a
circular dependency (the frontend cannot know the backend is healthy enough to
accept its own generated token until it has already polled health). Every other
route remains behind `verify_bearer_token`, including the fail-closed behavior
added in this remediation pass (see `backend/app/auth.py`).

## Non-decisions

This record does not address `repowise-main/` disposition (F-01) — that is
covered separately in `docs/decisions/0006-clean-room-protocol.md` — nor does it
renumber the repository's own defect ledger (F-22d), which is handled in
`docs/verification/m1-remediation-status.md` under the `DEF-nn` mapping.
