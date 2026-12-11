# 0018 — v1.0 ships an HTML page served by the backend; WPF deferred to v1.1

- **Status:** Accepted
- **Date:** 2026-08-11
- **Decided by:** the user, 2026-08-11 ("I'm fine with a html front end instead of C#")
- **Block:** P0-P
- **Scope:** `BLUEPRINT_V2_4.md` §3 (frontend), §4 (UI/UX), §14 (D1, D4);
  `frontend/**` (frozen for the slice); a new `backend/app/ui/**`
- **Related:** `0001-ui-framework.md` (D1, WPF/.NET 8), `0017-bit9-descope.md`;
  `docs/plans/v1-slice/V1_SLICE_MASTER_PLAN.md` §5.3, §14 Phase 3

## Context

Blueprint §3 specifies a C# WPF frontend on .NET 8 and D1 records that choice. The
solution exists and partly works: `BackendSupervisor.cs` is 1042 real lines and
implements process supervision, the dynamic-port handshake and the Job Object
lifecycle. `ConnectionStatusViewModel.cs` is 198 lines.

The **user interface** does not exist. Verified on disk: every `View` is 12–24 lines,
every `ViewModel` is 7–9 lines, `IpcClient.cs` is 55 lines, and there is one 31-line
ViewModel test. Delivering the v1.0 journey in WPF means building, from placeholders:
DTOs, an IPC client, a workspace pane with job progress, a file/POU tree, a node
inspector, line-map click-through, a diff view, and `ErrorEnvelope` message mapping.
Realistically 10–12 sessions against a twenty-day budget of roughly thirty.

The backend is already an authenticated HTTP server bound to `127.0.0.1`.

## Decision

**Version 1.0 serves a single HTML page from the FastAPI backend. The WPF client is
deferred to v1.1 and `frontend/**` is frozen for the duration of the slice.**

Binding constraints on the page:

1. **Served from the existing backend, on the existing authenticated localhost
   origin.** No second web server, no second port, no second auth path. §3's
   dynamic-port handshake and session-bearer-token rules are unchanged and the page is
   subject to them.
2. **Every asset is vendored into the repository.** No CDN, no remote font, no remote
   script. Blueprint §1 offline-first is **not** descoped by `0017` and binds here.
3. **Plain HTML and JavaScript. No build step, no bundler, no `npm` in the
   repository.** This keeps the page inside the existing packaging story and adds no
   new toolchain to pin, lock, or licence-review.
4. **It consumes the same frozen envelopes** in `contracts/openapi.json` that the WPF
   client will consume. The contract is the deliverable; the page is one client of it.
5. **`frontend/**` is written by no block during the slice.** It continues to build and
   its tests continue to run.

## Consequences

**Schedule.** Phase 3 drops from ~7 sessions to 4. `SWEEP-B` (generated OpenAPI C#
client) and `W8-C` (XAML shells) are **cut outright** rather than reshaped — with no
WPF client there is no client to generate and no shell to write. `SWEEP-A`
(`ErrorEnvelope` → readable messages) survives, relocated into the page. Net effect
with `0017`: roughly four sessions of slack where the plan previously had none.

**Local loop.** `preflight.ps1` currently spends 17.6 s + 30–70 s + 30–60 s on `dotnet`
on every run. With `frontend/**` frozen, the planned `-Fast` switch can skip all three
C# gates during v1.0 development. The full script still runs before every push.

**A claim that was made and is false, corrected here.** It was argued that choosing
HTML "removes DEF-19 from the critical path". It does not. Verified in
`.github/workflows/ci.yml`: the workflow triggers on `push` with **no `paths` filter**,
so `tier1-handoff-gate-frontend` runs on every push regardless of what changed, and
`installer-manifest-build` declares `needs:` on it, so a frontend flake fails the
installer job too. A Python-only commit therefore still reds the whole run at the
measured rate — which is exactly what happened on runs `31138809802` and `31188140303`,
both of which touched zero C#. **DEF-19 must still be fixed on its own merits**, and it
is promoted into Phase 0 as block **P0-G**, which owns both the root-cause fix and the
path-gating, and which must prove itself across **≥2 consecutive green runs** because a
single green run cannot be distinguished from a lucky sample of a ~25–29% flake.

**Blueprint conflict, recorded not hidden.** This contradicts §3's "Frontend/GUI: C#"
and D1. It does **not** overturn D1: WPF remains the v1.1 and v2 client, and this
record is a v1.0 scope decision. The `BLUEPRINT_V2_5.md` edit that carries it is block
**P4-C**; until then this record overrides §3 and §4 where they disagree.

**What is genuinely given up.** A WPF shell that already handles supervision and the
port handshake is shelved for the slice, so the v1.0 demo does not exercise that code
path end to end. The mitigation is that the code is not deleted, still builds, still
passes its tests, and in v1.1 it is rebuilt against a contract a working client has
already proven — which is cheaper and lower-risk than proving the contract and the
client at the same time.

**Graph rendering.** With `0017` lifting the Bit9 whitelisting constraint and the page
being HTML, D4's SkiaSharp canvas is no longer the natural default; Cytoscape.js
(vendored, per constraint 2) ships culling, level-of-detail and layout workers. D4 is
**not ratified here** — it is ratified at W9-C. For the slice, `P3-B` may use
Cytoscape.js, and a flat list is the acceptable fallback if time runs short.

## Not decided here

Whether v1.1 rebuilds the WPF client or adopts a packaged web view. That question needs
the frozen envelopes and one working client first, and it is deliberately left open.
