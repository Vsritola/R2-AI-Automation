# Runbook — setting up AutomationAI on the target machine

**Audience:** the engineer performing the admin visit, working alongside the tester who
will use the product afterwards.
**Authority:** decision `0055` decision 5 (this runbook is the OpenAI/LiteLLM path — it is
setup, not code), block `P6-B`.
**Scope:** one installed Windows machine, Bit9-locked, driving a local LiteLLM gateway in
front of an OpenAI 4o deployment.

> **No API key value appears in this file, and none may ever be added to it.** Keys are
> typed into the encrypted store on the target machine at setup time and referred to here
> by credential *name* only.

**Looking for the short path?** [`docs/getting-started.md`](../getting-started.md) installs
the product, checks it works and walks the journey end to end. This file is the
target-machine *deployment* procedure and assumes you need all of it.

---

## Why this file exists

Every item below fails the same way: **"generation is broken."** A wrong endpoint suffix,
a key stored by the wrong Windows account, a context length sized for Claude, a projects
folder in the wrong place — none of them announce themselves. They present as a product
that starts, looks healthy, and then does not work. The point of this checklist is that
the return trip does not happen.

Work top to bottom. Do not skip section 6: **starting the product proves nothing about
generating with it.**

---

## 1. Before you travel — settle these off-site

| Question | Why it decides the trip |
|---|---|
| **Can the LiteLLM gateway reach its upstream from that machine?** | Bit9 whitelists *executables*; outbound network access is a separate policy. The product itself only ever talks to `127.0.0.1`, so this is the gateway's problem — but if the gateway cannot reach its upstream, the visit has nothing to test. This **invalidates** the plan rather than degrading it. |
| **Does the gateway require a key from its callers?** | It decides whether section 5 applies at all. A gateway that accepts unauthenticated calls from localhost needs **no credential step** — see 5.0, which is the cheapest outcome by a wide margin. |
| **What is the gateway's own name for the 4o deployment?** | Take it from the gateway's model list. A guess here fails as a 404 or an "unknown model" from the gateway, not as a configuration error from this product. |
| **Which Windows account will the tester use?** | Section 5 fails silently if the key is stored under any other account. This is the single most likely cause of a wasted return trip. |

## 2. Get the software approved

Bit9 whitelists executables. **Three** need approval, not one:

1. `AutomationAI.exe` — the launcher, and the only Start-menu shortcut
   (`installer/installer.iss:26`).
2. `AutomationAIBackend.exe` — the packaged backend, in the `backend\` subfolder of the
   install directory. The launcher starts it as a child process; if it is blocked, the
   launcher will show a startup failure and nothing else will work.
3. **`python.exe`** — **only if section 5 applies.** The key-storage command is a Python
   module and the installed payload ships no interpreter. If the gateway needs no key,
   skip this one.

Install with the installer (`AutomationAI-Setup.exe`). It installs per-user and needs no
elevation (`PrivilegesRequired=lowest`), landing in
`%LOCALAPPDATA%\AutomationAI\app-v<version>`. Note that path down — sections 3 and 7 both
need it. It is referred to below as **`<INSTALL>`**.

## 3. Set the environment variables

Set these at **user scope** for the tester's account (or machine scope). They are read by
the backend, which inherits them: `BackendSupervisor.cs:873-892` *adds* four variables to
the environment it hands the child and never clears it, so anything set at user or machine
scope arrives intact. **No product change is needed to point this at a gateway.**

The fourth of those four is `AUTOMATIONAI_PROJECTS_DIR`, and it is the one exception to
the sentence above: the launcher sets it **unconditionally and overrides any value already
in the environment**. Do not set it. Section 6 explains why, and it matters if you have
run an earlier release from this runbook.

| Variable | Value | Consequence of getting it wrong |
|---|---|---|
| `AUTOMATIONAI_LLM_PROVIDER` | `openai_compatible` | Left unset, the product uses `anthropic_cli` (`generate.py:147`) and tries to run the Claude CLI, which is not on this machine. The launcher window displays the value it resolved, so check it there. |
| `AUTOMATIONAI_LLM_ENDPOINT` | the gateway's **base** URL, e.g. `http://localhost:4000/v1` | **Do not include `/chat/completions`.** `OpenAICompatibleProvider.completions_url` appends it (`provider.py:214`). Including it yields a doubled suffix and a 404 that looks like the gateway is down. |
| `AUTOMATIONAI_LLM_MODEL` | the gateway's name for the 4o deployment | Default is `claude-opus-5` (`generate.py:153`), which the gateway will not know. |
| `AUTOMATIONAI_LLM_CONTEXT_LENGTH` | `128000` | Default is `1000000` (`generate.py:154`) — Claude-scale. Left at the default, the product will build a context bundle far larger than 4o can accept, and the gateway rejects the request. |
| `AUTOMATIONAI_LLM_CREDENTIAL` | the credential **name** from section 5, or **leave unset** | Unset means no `Authorization` header is sent at all (`provider.py:223-224`). That is correct and intended for a gateway that needs no key. Set it to a name that was never stored and generation fails as a configuration error. |

**Sign out and back in after setting these.** A running Explorer session does not pick up
new user-scope variables, and the launcher inherits from whatever started it.

## 4. Set the data directory — or deliberately accept the default

The product stores its jobs database, results and encrypted credentials under a per-user
data directory:

- unset → `%LOCALAPPDATA%\AutomationAI\data` (`BackendSupervisor.cs:203-221`, matching
  `resolve_data_dir` in `backend/app/jobs.py:18-42`);
- set → whatever `AUTOMATIONAI_DATA_DIR` names.

Either is fine. **What matters is that section 5 uses the same value**, because the
credential store resolves underneath it (`credentials_dir()`,
`backend/app/llm/credentials.py:182-189`). A key stored against a different data directory
lands where the running product will not look, and reports as a missing credential.

The simplest safe choice: **leave `AUTOMATIONAI_DATA_DIR` unset everywhere**, so both the
product and the credential command resolve the same default.

## 5. The API key — only if the gateway requires one

### 5.0 First, check whether you can skip this entire section

If the LiteLLM gateway accepts unauthenticated requests from localhost, **leave
`AUTOMATIONAI_LLM_CREDENTIAL` unset and skip to section 6.** No key is stored, no Python
interpreter is needed on the machine, and Bit9 has one fewer executable to approve. This is
the intended shape for a local endpoint (`provider.py:181-186`).

### 5.1 If a key is required

**Know this before you plan the visit:** the installed payload contains **no way to store a
key**. The command is a Python module —

```
python -m backend.app.llm.credentials set <credential-name>
```

— and the packaged backend is a frozen executable with a single fixed entry point. Storing
a key therefore requires a Python 3.11 environment **and** the repository source present on
the target machine, with `python.exe` whitelisted by Bit9. Plan for that, or use 5.0.

The command prompts for the key on the console and never accepts it as an argument. It
prints the path it wrote, never the key.

**Two things must both be true or the key silently will not be readable:**

1. **Stored while logged in as the account the tester will run as.** The store uses DPAPI
   at **current-user scope by deliberate design** — `CRYPTPROTECT_LOCAL_MACHINE` is
   explicitly not set (`credentials.py:123-129`). Ciphertext written by an administrator
   account is useless to the tester's account, and the failure appears only at generation
   time as an unreadable credential. **Do not store the key from an elevated "run as
   administrator" console unless the tester *is* that account.**
2. **Stored with the same `AUTOMATIONAI_DATA_DIR`** the launcher will use — see section 4.

Verify what landed, as the tester's account, with the same data directory:

```
python -m backend.app.llm.credentials list
```

It prints the stored names. If it prints nothing but a "no credentials" line, one of the
two conditions above was not met.

Then set `AUTOMATIONAI_LLM_CREDENTIAL` to that **name** (section 3).

### 5.2 If you leave the default transport in place, a key is not what you need

Added at `P6-D`, the first block to drive an installed product through a real generation.
Sections 5.0 and 5.1 both concern the **gateway**. If you follow section 3 you will be on
the gateway and neither applies to you. If instead the provider variable is left unset, the
product uses `anthropic_cli` — and that transport holds no key at all. It needs two things,
**neither of which the installer provides and neither of which can be established from the
product's own UI**:

1. **A `claude` executable on `PATH`.** Resolved by name, never from configuration
   (`provider.py:339`, `resolve_cli_executable`). On the development machine it resolved to
   `C:\Users\<user>\.local\bin\claude.exe` — under the user profile, not under
   `Program Files`, and not inside the install folder. **A clean machine has no such file**,
   and generation then fails with `ProviderNotConfiguredError`.
2. **An already-signed-in CLI session.** The delegated child is handed only
   `PATH, SYSTEMROOT, USERPROFILE, HOME, APPDATA, LOCALAPPDATA` (`provider.py:414`)
   precisely so it can find the credentials it manages itself, in the user profile.

Both are per-user, both are outside `{app}`, and Bit9 would have to approve `claude.exe`
as well. This is `DEF-38`'s unbuilt seam 3. **On the target machine, prefer the gateway.**

## 6. Put a project where the product can read it

**Use the launcher's *Add project* button. There is nothing to configure and no variable
to set.** This section used to prescribe a manual layout inside the install folder and an
environment variable to point at it; record `0058` retired both, and block `P6-E` shipped
the replacement. If you have run an earlier release from this runbook, read the last
paragraph of this section — a value you set then is now ignored, deliberately.

### What to do

1. **Start** AutomationAI from the Start menu and wait for the backend to report ready.
2. Click **Add project** and choose the folder that holds the TwinCAT project — the
   folder containing its POUs. The product **copies** what it needs into its own
   workspace at `%LOCALAPPDATA%\AutomationAI\workspace\projects\<name>`.
3. Read the line the window prints: it names how many files were copied **and how many
   were skipped**. A skipped count is normal — only `.TcPOU`, `.TcDUT` and `.TcGVL`
   containers are copied, because those are the only files the walker reads
   (`SOURCE_SUFFIXES`, `project_walk.py:47`). A *copied* count of zero is a refusal, not
   a success, and the window says so.
4. In the page, enter the project name shown next to the button — a folder added as
   `MyPlant` is entered as `MyPlant`. The path is relative to the workspace's projects
   root and forward-slashed.

### What this means for the tester's own folder

**The engineer's directory is only ever read.** The product works on its copy, and
`0058` decision 3 makes that a property of the code rather than a convention: *Add
project* has no write path to the chosen folder at all. Two consequences are worth stating
plainly before you hand the machine over:

- A change the product applies lands in the **workspace copy**, not in the tester's
  original project. Getting it back out is **`Export project`** in the launcher: choose the
  project in the selector beside *Add project* — that is what enables the button — press it,
  and pick the destination folder, typically the one TwinCAT opens. It writes the files it
  replaced into a dated backup under `data\export-backups\` first. **Say this to the tester
  explicitly**: until they export, the folder they started from is untouched, which is
  correct behaviour and looks exactly like nothing having happened.
  *(Corrected 2026-08-21, block `P10-A`, record `0078` decision 7. This bullet previously
  read "getting a changed file back out is a manual copy for this release — `0058`
  decision 5 names it and deliberately does not build it." That was true when written and
  stopped being true at `0059`, which `P7-A` shipped as the export feature at `e853220`;
  `README.md` and `docs/getting-started.md` §4 have described the built feature since.)*
- *Add project* **refuses** rather than merging if a project of that name is already in
  the workspace. To re-import, remove the workspace copy first. That refusal exists so a
  second import cannot silently discard an Apply the tester had already made.

It also declines to follow a directory symlink or NTFS junction out of the chosen folder,
and reports each one it passed over.

### Why the layout changed, and what it fixed

For this release the projects root must resolve **inside the backend's own working
directory** (`resolve_projects_root`, `backend/app/graph/project_walk.py:92-101`, decision
`0027` decision 7). That rule has not changed and is not weakened. What changed is where
the working directory *is*.

The supervisor used to fall back to the folder holding the frozen executable, which is
`<INSTALL>\backend` — the read-only, hash-manifested install payload. That left the
product with nowhere to keep a project, which is why the old instructions had to put one
inside `{app}` and warn you that the manifest would stop matching. It also meant the
installed product refused **every** ingest until someone set a variable by hand, which a
tester who cannot use a command line cannot do. That was `DEF-45`.

The launcher now starts the backend in `%LOCALAPPDATA%\AutomationAI\workspace` and sets
the projects root inside it (`BackendSupervisor.cs:298` and `:319`). `0027` decision 7 is
therefore **satisfied rather than reopened**, and two things follow that this runbook
previously had to apologise for:

- **`installer/manifest.json` keeps describing `{app}` for the life of the install.**
  Project source no longer enters the manifested payload, so a mismatch after first use is
  once again a real signal. The paragraph that used to tell you to expect a broken manifest
  and not treat it as tampering is **withdrawn** — if `{app}` stops matching now,
  investigate it.
- **Uninstalling no longer strands the tester's project inside a version-numbered folder.**
  The workspace is outside `{app}` and survives an uninstall or an upgrade.

The workspace is a deliberate **sibling** of the data directory from section 4, not a
child of it (`0058` decision 2): the shipped write-containment test asserts the backend
writes nothing outside the union of the two, and nesting one inside the other would
collapse that assertion without failing.

### If you set `AUTOMATIONAI_PROJECTS_DIR` for an earlier release, it is now ignored

**The launcher sets it unconditionally and overrides whatever is already in the
environment** (`0058` decision 9). Do not set it, and do not expect a value you set
previously to be honoured. Remove it at user scope if you like; leaving it does no harm.

This is not tidiness. The old instructions above called `AUTOMATIONAI_PROJECTS_DIR=projects`
and the full `<INSTALL>\backend\projects` path **equivalent**, and they were — while the
working directory was `<INSTALL>\backend`. After the move they diverge: the relative form
re-anchors to the new workspace and quietly keeps working, while the absolute form points
outside the backend's working directory and is refused at ingest with a `400`. The launcher
cannot tell which of the two an engineer used, so honouring either would turn a documented,
working setup into a failure for half its readers. Only the launcher sets it, and it sets
both halves of the pair together.

If ingest is ever refused with a message naming `AUTOMATIONAI_PROJECTS_DIR`, that is a
configuration message and not a crash — but on this release it should be unreachable
through the launcher. Treat it as a fault worth reporting rather than as something to work
around by setting the variable.
## 7. Launch, and verify end to end before you leave

1. **Start** AutomationAI from the Start menu. One window opens. It shows backend state,
   the resolved LLM provider, the session token, an **Add project** button with the list
   of projects already in the workspace, and an **Open AutomationAI** button.
2. **Confirm the provider line** reads `openai_compatible`. If it reads
   `anthropic_cli (default)`, the variables from section 3 did not reach the process — sign
   out and back in.
3. **Wait for the backend to report connected.** The button stays disabled until the
   backend has reported a real port; a failure shows a banner with the reason and a Retry
   action, and names the log file.
4. **Copy token**, then **Open AutomationAI**. The browser opens the page on `127.0.0.1`.
5. **Paste the token** into the page's "Session token" field. The token is new on every
   launch and is deliberately not carried in the URL (`0055` decision 3), so this paste
   step is expected, not a workaround.
6. **Ingest the copied project** from section 6.
7. **Run one real generation, end to end, and apply the result.** This is the step that
   matters. Startup proves nothing about generation: the whole reason `DEF-43` existed was
   a packaged product that passed every check and could not start, and the same shape of
   mistake is available one layer up.

Only after step 7 succeeds is the machine set up.

**This whole section was executed for the first time at `P6-D`, on the development
machine, against a real ISCC-compiled setup.** It works, and the sequence above needs no
correction. What held, so a later reader knows which parts are now tested rather than
reasoned: the shortcut launched the packaged backend (`frozen=True` in the launcher log);
the launcher window showed the connected port and a 64-character token; the page ingested
the copied project; selecting a POU landed on the true line of the original `.TcPOU`
container (reported "lines 4 to 15", and line 4 on disk is indeed that POU's
`<Declaration>`); a real generation ran through the default CLI transport and returned a
single implementation edit with four caveats attached; and `Apply` wrote **one hunk**,
`+1 / -2`, with the POU's `Id="{…}"` byte-identical before and after.

Two cautions on reading that result:

- **It proves the product works when installed. It does not prove this machine's twin
  will run it.** A development machine has the `claude` CLI, a signed-in session, .NET and
  a build toolchain; the target machine has none of them and has Bit9 as well.
- **Step 2's provider check is the one to take seriously.** The drill ran with the provider
  line reading `anthropic_cli (default)` — i.e. exactly the state step 2 tells you to
  reject. It generated successfully *only* because the development machine happens to carry
  the CLI. See 5.2.

## 8. If generation flakes

Suspect these in order:

1. **`supports_json_mode`.** It defaults to `False` (`provider.py:135`) and nothing sets
   it, so `response_format` is never sent even to a model that supports JSON mode.
   Structured output falls back to prompt-plus-validate-and-retry, which works —
   `structured.py` validates and retries either way — but it is the less reliable path.
   **This is a known, recorded gap with no environment toggle. Do not improvise one on the
   machine.** It is named as unowned in `0055` decision 5.
2. **Context length.** If requests fail on size, confirm
   `AUTOMATIONAI_LLM_CONTEXT_LENGTH=128000` actually reached the process — the launcher
   window's provider line proves the variables arrived, but only for the provider.
3. **The endpoint suffix.** A doubled `/chat/completions` gives a 404 from the gateway.
4. **The credential.** An unreadable or missing key reports as a configuration error, not
   as an unreachable endpoint — that distinction is deliberate (`provider.py:227-233`).
   Re-check both conditions in 5.1.
5. **The gateway itself.** The product only talks to `127.0.0.1`. If the gateway cannot
   reach its upstream, every failure above is a red herring — see section 1.

The launcher names the backend log file at the bottom of its window. Read it first.

## 9. What this release deliberately does not do

Stated so none of it is mistaken for a fault, and so no one improvises a fix on site:

- **There is no settings UI.** `POST /settings` exists, echoes back whatever it is sent,
  and stores nothing. Configuration is environment variables only, as above.
- **A project must be copied inside the working area** before it can be ingested — section
  6. Supporting a project anywhere on the filesystem is explicitly deferred (`0027`
  decision 7).
- **The shell is a launcher, not a client.** It starts the backend, shows the token and
  opens the page. All the work happens on the page (`0055` decision 1).
- **The token is pasted by hand**, every launch. Refused alternatives — token in the URL,
  token injected into the page, a fixed token, and disabling authentication — are refused
  by `0055` decision 3, each for a stated reason. None of them is a shortcut available on
  site.
