# Getting started

You have AutomationAI. This page takes you from nothing to a changed TwinCAT file, in the
order you actually need it: install it, prove it works, use it.

It is deliberately short, and does not repeat the two documents that go deeper.
[`docs/runbooks/target-machine-setup.md`](runbooks/target-machine-setup.md) is the full
deployment procedure for a locked-down target machine — approvals, the complete
environment-variable table, the API key. [`README.md`](../README.md) says what the product
is and what it deliberately is not.

---

## 1. What you need

**Windows**, and everything runs on your own machine — the product is a Windows desktop
application whose interface is a local web page. Then one of:

- **The installer** — if you want to use the tool. Nothing else to install.
- **Python 3.11 and this repository** — if you are working on the tool itself, or want to
  run it from source.

## 2. Install

### The installed product

Run `AutomationAI-Setup.exe`, then start **AutomationAI** from the Start menu. It installs
per-user, needs no administrator rights, and lands in
`%LOCALAPPDATA%\AutomationAI\app-v4.0.0`.

The window that opens is a **launcher**, not the tool itself: it starts the backend, mints
a fresh session token, and opens the page in your browser. Leave it open — closing it stops
the backend.

> **Two different numbers, and that is correct.** The folder is named for the *package*
> version — `4.0.0`, declared in `installer/installer.iss`. The `1.0.0` the backend reports
> in its handshake is the *IPC contract* version — the shape of the local API the page
> talks to. In `backend/app/version.py`'s own words, `API_VERSION` "represents the IPC
> contract version, not a release/package version." Until the 2.0.0 cut both read `1.0.0`
> and this note had to explain that the agreement meant nothing; they have disagreed at
> every cut since — 2.0.0, 3.0.0 and now 4.0.0 — which says it better. Neither tracks the
> other, and moving one does not move the other.

**If a previous version is already installed, uninstall it first.** The installer sets
`UsePreviousAppDir=no`, so it always uses the folder named for the version being installed
rather than reusing an older one. That keeps the folder name honest, but it also means an
older `app-v…` folder is left on disk with nothing left to remove it — the uninstaller
registered in Windows now points at the new folder.

### From source

From the repository root, in Windows PowerShell:

```powershell
$env:AUTOMATIONAI_IPC_TOKEN = [guid]::NewGuid().ToString('N')
$env:AUTOMATIONAI_PROJECTS_DIR = 'testdata'
& .\.venv\Scripts\python.exe -m backend.app.main
```

`AUTOMATIONAI_PROJECTS_DIR` is the one directory ingest is allowed to read from, and it
must resolve **inside the backend's working directory**. `testdata` points at the TwinCAT
corpus committed to this repository; point it at your own project root to use your own
code. Run from source and you share one data directory with the installed product unless
you set `AUTOMATIONAI_DATA_DIR` — see section 5.

## 3. Check it works

**The backend prints one line, then serves:**

```
{"port": 65261, "pid": 38152, "api_version": "1.0.0"}
```

**The port is ephemeral by design.** The OS assigns it at startup, so read it from that
line every time rather than from this page; the launcher shows the same thing as
`Backend connected on 127.0.0.1:<port>`.

**Open the page** at the port you were given:

```
http://127.0.0.1:65261/ui
```

**No trailing slash.** `/ui` and `/ui/index.html` both serve the page; `/ui/` returns
**404**, because the static mount has no directory index. Worth knowing before it happens
rather than after.

**Paste the token.** The page asks for it in section 1. From the installed product, press
**Copy token** in the launcher; from source, it is the value of `AUTOMATIONAI_IPC_TOKEN`.
It is new every launch, survives a reload, and dies with the tab. The page itself is served
without a token so your browser can open it at all — every route that does real work
requires one.

**Ingest something and see the graph.** In section 2 of the page, enter `project` as the
project path and press **Ingest project**. Against the corpus committed to this repository
that reports `indexed 45 files`, and section 3 then draws the tree. The project path is
relative to `AUTOMATIONAI_PROJECTS_DIR`, uses forward slashes, and is never absolute.

**If you are working on the repository**, one command runs every gate before you push —
ten of them: toolchain assertions, the hashed dependency install, formatting, lint, type
checking, the Python test suite, the .NET build and its tests, and the close-tooling
suite. It must exit 0.

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\scripts\preflight.ps1
```

## 4. Use it

The page is five numbered sections and the journey runs straight down them.

1. **Connect** — paste the session token.
2. **Ingest a project** — point at your project and let it index. This reads your files and
   builds the graph; it changes nothing.
3. **Browse the code** — expand a file to see the program organisation units inside it, and
   click one to see the real lines from the `.TcPOU`, not a reconstruction. There is an
   optional diagram view. **What you select here is what the model is shown.**
4. **Ask for a change** — describe it in plain language, and choose how much of the project
   the model sees; the default sends your selection plus the code it connects to. Nothing
   is written to your files by this step.
5. **Review and apply** — press **Compare against my files** to see the whole container
   before and after. Only then does it offer **Apply to my files**, which names the exact
   list of files it is about to overwrite and makes you confirm that list. A multi-file
   apply is all-or-nothing.

**Then get the change back out.** In the launcher, choose the project in the selector next
to **Add project** — that is what enables **Export project** — and press it, then pick the
folder you want the files written to, typically the one TwinCAT opens. This step closes the
loop and is not a formality: the tool works on its own copy, so until you export, the
folder you started from is untouched.

## 5. Where your files actually are

**The product works on its own copy.** **Add project** in the launcher copies your folder
into the product's workspace:

```
%LOCALAPPDATA%\AutomationAI\workspace\projects\<name>
```

Your original folder is only ever read. Everything the tool changes, it changes in that
workspace copy — which is exactly why exporting is a real step. Two kinds of dated backup
are written for you, both under `%LOCALAPPDATA%\AutomationAI\data`:

| When | Where | What it holds |
|---|---|---|
| You apply a change | `data\backups\<job-id>\` | every file as it was immediately before the apply |
| You export a project | `data\export-backups\<name>-<timestamp>\` | the files in the destination folder that the export replaced |

Neither is pruned to make room for the other. The launcher also writes a log under
`%LOCALAPPDATA%\AutomationAI\logs\` and names that path in its own window — the first place
to look if a launch fails.

If you run from source and want its state kept apart from the installed product's, set
`AUTOMATIONAI_DATA_DIR` before starting the backend. Left unset, both use the same
directory.

## 6. What leaves your machine

The backend listens on `127.0.0.1` and nothing else. Ingest, the graph, browsing, the diff
and the apply are **entirely local**.

**One step is not.** Pressing **Generate** sends the code you selected to a language model,
and in the shipped default configuration that is a *real* call: it delegates to the Claude
Code CLI installed on this machine. The launcher states which provider is active, as
`LLM provider: anthropic_cli (default)`. The product ships no API key of its own — that
installed tool owns its own sign-in — but it does need internet access to work.

You can see exactly what a generation would send before you send it, via
`POST /context/preview`. To point it at a local or self-hosted model instead, the
`AUTOMATIONAI_LLM_*` variables are documented in the runbook.

The backend **refuses to start** without a session token, before it binds a socket, so a
misconfigured launch never leaves an unauthenticated listener running. A local-development
opt-out flag exists, described under [*About the token*](../README.md#about-the-token) in
`README.md`; it is not how you run this product.

## 7. What it deliberately does not do

v1.0 is narrow, and what is left out was left out on purpose. That list is not
repeated here — see **What v1.0 does *not* do** in [`README.md`](../README.md), where every
row carries the decision record that settled it.

**Where to go next**

- Deploying to a locked-down or offline machine — [the runbook](runbooks/target-machine-setup.md)
- What the product is, and its full capability list — [`README.md`](../README.md)
- Why any of it is shaped the way it is — [`docs/decisions/`](decisions/)
