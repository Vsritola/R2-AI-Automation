# 0051 — `credentials.py` fetches the win32 last-error inside a platform guard

- **Status:** Accepted
- **Date:** 2026-08-17
- **Decided by:** the operator, 2026-08-17, at the `P5-A` follow-on gate, presented
  with three shapes in plain language and choosing the **guarded helper** over scoped
  `# type: ignore[attr-defined]` comments (offered because the same file already uses
  that form at its two `ctypes.WinDLL` sites; declined as the weaker shape — an ignore
  checks nothing on either platform) and over halting for a hand edit.
- **Block:** `P5-A` (follow-on session; the row's own text names DEF-39 as this
  session's work).
- **Scope:** `backend/app/llm/credentials.py` (one new private helper; the two
  `raise` sites at what were lines 131 and 158), `MILESTONE_2_MASTER_OUTLINE.md` §1.3
  (DEF-39 status), `docs/verification/evidence/m2-p5a-cloud-resume.txt` (§11).
- **Related:** `0029` (the safety-critical terms binding this module — untouched
  here), `0050` (the resume whose first CI run exposed this), DEF-39 (the defect),
  `run-block/SKILL.md` §5 (why a two-line typing fix took a record: auth/token is on
  the safety-critical list and carries no in-flight latitude).

## Context

`ctypes.get_last_error` is Windows-only in typeshed, so mypy checking the file for
Linux rejects the two bare calls — `Module has no attribute "get_last_error"
[attr-defined]`, run `32080439135`, job "Tier-1 Handoff Gate: Backend
(ubuntu-latest)". The module is `P2-A`'s DPAPI work, born inside the `0019` local-only
interval; preflight's mypy runs on Windows, where the attribute exists, so no local
gate can ever see the failure. Reproduced first-hand this session before deciding:
`mypy backend/ --platform linux` on this machine produces the identical two errors
over the identical 99 source files (evidence §11).

## Decision

1. **One private helper, `_win32_last_error() -> int`, makes the call inside
   `if sys.platform == "win32":`**, and both `raise` sites use it. mypy narrows
   `sys.platform`, so each leg type-checks only the branch its platform can reach —
   the call is fully checked on Windows and skipped on Linux. **Nothing is silenced
   on either platform.**
2. **Runtime behavior on Windows is unchanged** — same error numbers, same message
   text. The helper's non-Windows branch raises `CredentialError` and is unreachable
   in practice: every caller already sits behind `_require_windows()`.
3. **No `# type: ignore` is added.** The two pre-existing scoped ignores at the
   `ctypes.WinDLL` sites (lines 100–105) are not this record's scope; converting them
   to the same guard shape is named a candidate, not done here.
4. **The pin is the mypy gate itself, on both platforms:** `mypy backend/ --platform
   linux` (red at exactly these two lines before, clean after — both captured in
   evidence §11) and the default-platform mypy preflight already runs. CI's
   ubuntu-latest leg is the standing enforcement; no new test file is warranted for a
   change with no runtime delta.

## Consequences

The Linux type-check leg passes over this file. DPAPI semantics, `0029`'s
no-plaintext / no-fallback terms, and the module's public surface are untouched. The
helper is private; no new contract.

## Not decided here

- Whether the two `ctypes.WinDLL` scoped ignores should become platform guards too —
  candidate for a later block; they pass both legs today.
- Anything about `0029`'s terms or the credential store's behavior.
