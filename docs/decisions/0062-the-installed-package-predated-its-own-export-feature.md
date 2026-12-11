# 0062 — the installed package predated its own export feature, and `P7R-B` rebuilt it

- **Status:** Accepted
- **Date:** 2026-08-18
- **Decided by:** the operator, **mid-block** at `P7R-B`, when the guide's closing step was
  found missing from the very product the guide tells a reader to install. Four routes were
  put in plain language — **(a)** document the gap with a caveat and register a defect for a
  later rebuild; **(b)** rebuild the installer in-session so the installed product actually
  carries export, then document it with no caveat; **(c)** halt `P7R-B` and ship nothing;
  **(d)** cover export only for the from-source route and stay silent about the gap. The
  operator chose **(b)**. A second answer at the same point: `README.md`'s imprecise
  statement about which routes require the bearer token is **named, not touched** (decision
  6). Helpers = **solo**, the forty-first consecutive time delegation has been offered and
  declined, **with ultracode ON**, whose standing instruction to fan out was overridden by
  the answer — as at `P6-E`, `0059`, `0060` and `0061`.
- **Block:** `P7R-B`, base commit `f2322e6`.
- **Scope of this record:** `docs/decisions/0062`, the `DEF-48` entry in
  `MILESTONE_2_MASTER_OUTLINE.md` §1.3, and the rebuild described below — which **changes no
  tracked file**. No product source is edited by this session: not `frontend/**`, not
  `backend/**`, not `contracts/**`, and none of the five tracked files under `installer/`.
- **Related:** `0055` (the v1 installer is a launcher — the package this record rebuilds),
  `0056` (publication, not the installer itself, left the slice), `0059` (export, the
  feature that was missing), `0058` (the workspace it exports from), `DEF-43` / `0055`
  decision 6 (**a packaging check that does not execute the artifact proves nothing** — the
  reason decision 4 below exists), `0060` decision 7 (which kept `DEF-48` free).

## Context

`P7R-B` ships a guide whose fourth section walks the journey through to **export**: the
launcher copies a changed project out of the product's workspace to a folder the engineer
chooses. The block's brief requires that journey to be documented for both install routes,
and the repository's standing bar is that a published step is one that actually runs.

It did not run. Measured this session, before anything was changed:

| fact | value |
|---|---|
| `Export project` entered `frontend/AutomationAI/MainWindow.xaml` | commit `e853220` (`P7-A`), 2026-08-18 **13:25:47** -0700 |
| installed `AutomationAI.dll` / `.exe` built | 2026-08-18 **11:21:52** -0700 |
| `installer/Output/AutomationAI-Setup.exe` built | 2026-08-18 11:22:48 -0700 |

The package was **2h04m older than the feature**. Two independent proofs, neither of them
inference:

1. A UI Automation read of the running launcher listed `Button "Add project"` followed
   directly by the workspace text — **no `ProjectSelector` combo box and no
   `Export project` button anywhere in the tree.**
2. The installed launcher's own descriptive text read *"Add project copies a folder into
   this product's own workspace. Your original folder is never modified."* — while the
   current source reads *"…never modified. **Export project copies one back out to a folder
   you choose** - that is how a change reaches the copy you open in TwinCAT."* The shipped
   string is the pre-`P7-A` one.

So the guide could not have been written truthfully for the installed route. This is the
shape `P4-C2` set the bar against and the brief anticipated in as many words: *"If a
published step does not work, that is a finding, not a wording problem."*

## Decisions

**Decision 1 — the finding is real and is registered as `DEF-48`.** The v1 installer, and
the copy of the product installed from it, predate the export feature that `0059` and `P7-A`
shipped. The register entry carries the measurements above and this record as its pointer.
`DEF-48` was the next free number, kept free deliberately by `0060` decision 7.

**Decision 2 — `P7R-B` rebuilds the package, extending its own lane, and the extension is
recorded rather than assumed.** The brief scoped `P7R-B` to lane `L4` with *"no file under
`backend/`, `frontend/`, `contracts/` or `installer/` changes"*. Rebuilding respects that
constraint in the sense that matters, and it was checked rather than argued:

- tracked under `installer/`: exactly five source files — `build_backend.py`,
  `check_publish_tree.py`, `generate_manifest.py`, `installer.iss`, `verify_bundle.py`. **None
  is edited.**
- `installer/Output/` is gitignored (`.gitignore:53`) and `installer/manifest.json` is
  gitignored (`.gitignore:54`), both confirmed by `git check-ignore -v`.
- no `frontend/**/bin` or `obj` path is tracked.

The rebuild therefore **produces only untracked artifacts**. `frontend/**` stays frozen: this
session builds from it and edits nothing in it, which is not the exception `0061` decision 1
granted and spent, and does not reopen it.

**Decision 3 — the rebuild follows CI's own steps, in CI's own order, and invents nothing.**
The six steps are `.github/workflows/ci.yml`'s `installer-manifest-build` job:
`build_backend.py` → `verify_bundle.py` → `dotnet build` the solution (Release) →
`dotnet publish` the launcher (Release, win-x64) → `ISCC` on `installer.iss` →
`generate_manifest.py`. All six exited 0. This is the same path `P6-D` took, and for the same
reason: a locally-invented build proves something about a package nobody else will ever
produce.

**Decision 4 — the rebuilt package is verified by executing it, not by inspecting it.** This
is `DEF-43`'s lesson and it is why this record does not stop at "ISCC exited 0". The setup
was installed silently (`/VERYSILENT /SUPPRESSMSGBOXES /NORESTART`, exit 0), the installed
launcher was started, and its window was read back through UI Automation. It now carries
`ComboBox ProjectSelector` and `Button "Export project"`, and its descriptive text matches
current source exactly. `Export project` reads `enabled=False` with nothing selected and
`enabled=True` once the workspace project is chosen — so the guide's instruction to pick the
project *and then* press Export describes the control's real behaviour.

**Export itself was not clicked.** `P7-A` already drove a real export end to end
(`m2-p7a-export-round-trip.txt`: 45 files copied, originals preserved in a dated backup), and
clicking it here would write files and create a second dated backup folder for no additional
proof — environment churn this block's brief explicitly declines to adopt.

**Decision 5 — no version number changes.** `installer.iss` still declares `0.1.0`, the
package still installs to `app-v0.1.0`, `contracts/openapi.json`, `backend/app/version.py`
and the handshake still say `1.0.0`, and the tag is still `v1.0-slice`. The brief's
instruction to *change no version number anywhere* is unaffected by a rebuild at the same
version, and the drift itself gets the documented sentence `0059` and `0060` called for — in
`docs/getting-started.md` §2 and in `README.md` beside the handshake.

**Decision 6 — `README.md`'s statement about which routes need the bearer token is named
here and left alone.** It reads *"Every API route requires it as a bearer token; only the
page itself and its assets are served without one."* `GET /health` is also served without
one, deliberately: `backend/app/main.py:92` carries the comment *"Health endpoint
(unprotected for ping/readiness checks)"* and includes that router with no
`Depends(verify_bearer_token)`, while every other router carries it. Verified live this
session — `/health` answered `200` with no header; `POST /graph/query` answered `401`.

It is not corrected, for two reasons that agree: it is a fourth `README.md` correction the
brief did not authorise, and **auth is a `run-block` §5 safety-critical surface**, where the
rule is a decision record rather than an in-flight edit however small. `docs/getting-started.md`
sidesteps it entirely — the guide publishes no `/health` check and says only that the page is
served without a token while *"every route that does real work requires one"*, which is true
as written. **This is a candidate row, not this block's work**, and a later block correcting
the sentence should say precisely that the page, its assets and `/health` are the
unauthenticated surface.

**Decision 7 — the guide documents export plainly, with no caveat.** That is the whole point
of choosing route (b): after decisions 2–4 the installed product carries the feature, so a
caveat would now itself be false. Any *future* installer built before a later feature lands
reintroduces this defect shape; `DEF-48`'s entry says so, because the underlying gap — nothing
asserts that the shipped package is not older than the tree it was built from — is not closed
by this rebuild.

## What this record does not do

- It does not publish the installer. `0056` cut publication and that stands; `DEF-17b`
  remains open, and `README.md` now states *built, not published* precisely.
- It does not add a gate that would catch a stale package automatically. Decision 7 names the
  residual gap and leaves it registered rather than quietly scheduling work.
- It does not correct `README.md`'s auth sentence (decision 6), touch `DEF-47`, revisit
  `0059` decision 6, or alter any version number (decision 5).
- It does not reopen `frontend/**`. Nothing under it was edited — only built.
