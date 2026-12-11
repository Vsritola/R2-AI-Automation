# 0017 — Bit9 / Strict Static descoped for v1.0, with a v2 corporate re-add path

- **Status:** Accepted
- **Date:** 2026-08-11
- **Decided by:** the user, 2026-08-11, in the v1-slice planning session
- **Block:** P0-P
- **Scope:** `BLUEPRINT_V2_4.md` §2, §4.4, §6, §9.2, §11, §14 (D3/D4/D5), §15 (M1 and
  M5 acceptance); `MILESTONE_2_MASTER_OUTLINE.md` §1.1, §4.1 (rows `M1-J`, `W6-B`)
- **Related:** `0003-python-packaging.md` (D3), `0009-toolchain-and-supply-chain-hardening.md`
  (D9, signing allowlist), `0018-ui-substrate.md`;
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §3

## Context

Blueprint §2 names the target environment "corporate endpoints under Bit9 / Carbon
Black App Control (default-deny application whitelisting)". Every packaging decision in
the project descends from that premise: the `--onefile` ban, the Strict Static
Execution Mode guarantees, Authenticode signing, the SHA-256 IT manifest, the
ProcMon verification gate, and the rule that verification-engine binaries must sit in a
statically whitelisted `bin\` and never be produced at runtime.

Those constraints are correct for the eventual product. They are also, today, the
largest remaining cost on a twenty-day schedule whose goal is a demonstrable vertical
slice. Specifically, block `M1-J` — the ProcMon drill on a policy-enforced machine — is
**the only remaining gate on Milestone 1 acceptance** and a hard dependency of `W9-A`.
It is scheduled by hardware availability rather than by wave order, and the hardware
may not be available at all.

## Decision

**Version 1.0 targets an open (non-corporate) environment. The Bit9 / App Control
constraints are suspended, not deleted, and every suspension is numbered so the v2
corporate build is a packaging change rather than an archaeology project.**

### Suspended for v1.0 — the `V1-DESCOPE-nn` register

| ID | Suspended clause | Blueprint | Re-added by |
|---|---|---|---|
| `V1-DESCOPE-01` | The PyInstaller `--onefile` ban and the onedir / embedded-CPython mandate | §2 | v2 packaging |
| `V1-DESCOPE-02` | Strict Static guarantee 1 — zero runtime creation or extraction of executable content | §2 | v2 packaging |
| `V1-DESCOPE-03` | Strict Static guarantee 2 — all native dependencies shipped prebuilt | §2 | v2 packaging |
| `V1-DESCOPE-04` | Strict Static guarantee 3 — writable state never contains executable formats | §2 | v2 packaging |
| `V1-DESCOPE-05` | Authenticode signing of all PE files; approval by publisher certificate | §2 | v2 release tooling |
| `V1-DESCOPE-06` | The documented IT whitelisting and update-approval workflow | §2, §15 M5 | v2 release tooling |
| `V1-DESCOPE-07` | The ProcMon verification gate on a policy-enforced test machine | §2, §15 M1 | v2 acceptance |
| `V1-DESCOPE-08` | Strict Static Execution Mode as an *implemented* toggle | §4.4 | v2 — see seam 5 |
| `V1-DESCOPE-09` | Verification-engine binaries confined to a whitelisted `app-<semver>\bin\`; "never download, extract, or generate an engine binary at runtime" | §9.2 | v2 — see seams 3 and 4 |
| `V1-DESCOPE-10` | The SHA-256 release manifest as a **gate** | §2, §11 | v2 — retained as an artifact, see seam 8 |

**Blocks struck from the schedule:** `M1-J` in full (outline §1.1 J1–J3 and §4.1).
**Milestone 1 therefore becomes acceptable immediately**, and `W9-A` loses its `M1-J`
dependency. This is the immediate unblock and the main reason for this decision.

### Explicitly NOT descoped

Stated because each looks Bit9-adjacent and is not:

1. **Blueprint §1, offline-first.** Local LLM endpoints, zero outbound traffic unless
   explicitly configured. Untouched. This — not App Control compliance — is what
   distinguishes the product from a cloud tool.
2. **Blueprint §10 in full.** The Production Safety Interlock, no silent codebase
   writes, the reviewed-diff apply gate, read-only SQL, path-traversal guards. That is
   **OT safety, not IT security.** Untouched.
3. **`DEF-17b`.** PyInstaller collects compiled `abi3` grammar extensions only when
   something imports them, and that is true under `--onefile` as well. It is packaging
   *correctness*. It is deferred with the rest of `W6-B(a)`, not cancelled.
4. **The nuXmv commercial-licensing restriction** (§9.2, D6). Unaffected.
5. **Deterministic builds, lockfiles, `--require-hashes`, `global.json`,
   `RestoreLockedMode`, the pinned toolchain.** `DEF-09` proved the local environment
   silently drifted to Anaconda 3.12 against a 3.11 pin. Retained on independent merit.
6. **Per-user install with no admin rights**, under
   `%LOCALAPPDATA%\AutomationAI\app-<semver>\`. Good practice, and what makes an
   unsigned build installable at all.

### Migration seams — binding on v1.0

These are the entire v2 retrofit budget. They are cheap now and expensive later.

1. **One data root, one function.** All writable state derives from
   `resolve_data_dir()` (`backend/app/jobs.py`). The frontend's two independent
   `LocalApplicationData` call sites (`BackendLog.cs`, `BackendSupervisor.cs`) collapse
   to one.
2. **The install root is read-only by contract.** Never cache, log or index into `{app}`.
3. **`resolve_external_binary(name)`** — one function, every subprocess'd tool. v1.0
   order: bundled `bin\` → data-root cache → PATH. v2: bundled only.
4. **`ensure_asset(name, sha256, url)`** for anything downloaded — writes only under the
   data root, verifies a pinned digest, has a `bundled` branch.
5. **Strict Static becomes a real config value.** Default `false`. The ON path returns
   `ERR_STRICT_STATIC_UNSUPPORTED` naming the gap list, so §4.4's "never silently
   degraded" is honoured **by refusal**. The current always-checked, always-disabled
   checkbox is a lie and is deleted.
6. **The `STRICT_STATIC_VIOLATIONS` register below is appended at the moment each
   violating feature lands** — not retrospectively.
7. Keep lockfiles and hash-pinned installs.
8. Keep the SHA-256 manifest job, demoted from gate to release artifact.
9. Keep `--onedir` and `PublishSingleFile=false` even though onefile is now legal.
10. Keep tree-sitter grammars as prebuilt wheels — runtime compilation needs a C
    toolchain on the target machine.
11. No hardcoded paths or ports, extended to the install root and `bin\`.
12. No admin-rights install dependency, ever — no services, no drivers, no Docker.
13. Keep DPAPI for secrets.
14. **Offline-first is not descoped.** Any runtime download is optional, opt-in, and
    skippable by pre-placing the asset.
15. Every descope carries a `V1-DESCOPE-nn` id, as above.

### One-way doors — refused

Available under this decision and deliberately declined, because each would make v2 a
rewrite rather than a repackage:

- Runtime `pip install` as the distribution mechanism.
- Docker or any admin-installed runtime dependency.
- Writing state into the install root.
- Runtime grammar or native compilation.
- Switching the default formal engine to nuXmv because downloading is now easy — the
  commercial restriction is unaffected by this decision.
- Reopening D1 (Avalonia / cross-platform). Not a Bit9 question.

### `STRICT_STATIC_VIOLATIONS` register

Every feature that lands in v1.0 and would violate a suspended clause is appended here
**in the same block that lands it**. Empty is a valid state; a stale entry is not.

| Feature | Landed in | Clause violated | Remediation for v2 |
|---|---|---|---|
| _(none yet)_ | — | — | — |

## Consequences

**Gained.** `M1-J` disappears and M1 becomes acceptable. Certificate procurement (2–6
weeks of OV/EV lead time) leaves the critical path. D4 may flip from a hand-written
SkiaSharp canvas to WebView2 Evergreen with Cytoscape.js — a two-way door, since
Evergreen → Fixed Version is a packaging swap on the same JavaScript.

**Lost, and stated plainly.** The ability to say "IT approved this". The ProcMon
evidence. And — the underrated one — **the forcing function**: the no-runtime-write rule
is *why* `resolve_data_dir()` exists, and removing the rule removes the pressure that
keeps state from scattering. Seams 1, 2, 5 and 6 are the replacement forcing function.

**A check that was not only Bit9's, and its replacement.** The ProcMon drill was the
only *empirical* proof that all writable state lands under `resolve_data_dir()` — a §10
property, not an IT one. **Replacement obligation:** a pytest that launches the backend
with `AUTOMATIONAI_DATA_DIR` and a temporary `LOCALAPPDATA` and asserts zero files are
created outside it. Cheaper than the drill and it runs every CI run instead of once.
Owed before v1.0 ships.

**Audience risk.** A v1.0 the intended user cannot install on their work laptop is a
demonstration, not a trial. The mitigating argument, recorded so it can be challenged
later: a workstation running Visual Studio and TwinCAT XAE compiles code for a living
and is rarely under strict default-deny for developer tooling. That workstation is also
the machine M4's SITL work will need. The v1.0 audience is the engineering workstation
and the test bench, not the plant-floor HMI.

**Scheduling note, independent of code.** If a corporate pilot is plausible within six
months, start the code-signing certificate clock now. It does not block v1.0 and it is
pure lead time.

## Not decided here

The `BLUEPRINT_V2_5.md` revision itself. This record is the decision; the blueprint
edit that carries it — including the new §17 "Corporate (Bit9) Migration Path — v2",
which holds the current §2 verbatim — is block **P4-C**. Until P4-C runs,
`BLUEPRINT_V2_4.md` remains as written and **this record overrides it** where the two
disagree.
