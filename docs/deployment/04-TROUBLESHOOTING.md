# Troubleshooting

**Symptom first.** Find what you are actually seeing, then read across. Most of what looks
like a broken product on a fresh machine is one of the first four rows.

The launcher names its **log file** at the bottom of its own window. For anything in the
"the product started but…" class, read that first — it is the only place the backend's own
account of the failure exists.

---

## Quick table

| What you see | Most likely cause | What to do |
|---|---|---|
| *"Windows protected your PC"*, unknown publisher | The installer is not code-signed. Expected | **More info** → **Run anyway**. Verify with `SHA256SUMS.txt` if you want assurance |
| Installer blocked outright, no dialog | Application whitelisting | Approvals, not a product fault. `00-BEFORE-YOU-GO.md` §2 |
| Launcher opens, backend never connects | `AutomationAIBackend.exe` blocked, or it died at start | Read the banner's reason and the log file. Check the backend executable is approved |
| Provider line says `anthropic_cli (default)` | The environment variables did not reach the process | **Sign out and back in.** Then check scope and account. `02-PROVIDER-SETUP.md` §2.3 |
| `/ui/` returns 404 | Trailing slash. The static mount has no directory index | Use `/ui`, no trailing slash |
| Every action on the page is refused | No session token pasted, or the tab was closed and reopened | **Copy token** in the launcher, paste into **Session token**. It dies with the tab |
| Ingest refused, message names the path | The path must be relative to the workspace, forward slashes, never absolute | Enter just the project name, e.g. `PlantLine` |
| **Add project** says 0 files copied | The chosen folder holds no source containers | Point at the folder that holds the POUs, not its parent or its solution folder |
| **Add project** refuses a name | That project is already in the workspace | Deliberate. Delete the workspace copy first — see `05-UNINSTALL-AND-DATA.md` |
| **Export project** is greyed out | No project chosen in the selector beside **Add project** | Choose the project; that is what enables it |
| Generate fails as a *configuration* error | Provider not set up, or a credential that cannot be read | `02-PROVIDER-SETUP.md`. Distinct from an unreachable endpoint, deliberately |
| Generate fails with a 404 from the gateway | `/chat/completions` appended to the endpoint by hand | Use the gateway's **base** URL. The product appends the suffix |
| Generate fails on request size | Context length left at the Claude-scale default | Set it to what the model accepts. `reference\target-machine-setup.md` §3 |
| Generate is unreliable rather than dead | Structured output is on the prompt-and-retry path | Known and recorded, no toggle. **Do not improvise one.** `02-PROVIDER-SETUP.md` §6 |
| *"Generate a change in section 4 first."* | Nothing to compare yet | Run T11 before T12 |
| Port and token changed since yesterday | Both are new every launch, by design | Re-copy the token; read the port from the launcher, never from a note |
| The ingest findings line (T7) is absent | You are running a build older than this package | Check `setup\PACKAGE-INFO.txt` and reinstall from this media |

---

## The four that account for most of it

### 1. The variables were set but not picked up

**Symptom:** everything is configured correctly and the launcher still says
`anthropic_cli (default)`.

A running Explorer session does not pick up new user-scope environment variables, and the
launcher inherits its environment from whatever started it. Setting the variables and then
starting the product from an already-open session gives you a process running with the old
environment — which is indistinguishable from having set nothing.

**Sign out and back in.** If it still reads the default afterwards, the variables were set
for a different Windows account, or at a scope the tester's account does not see.

### 2. The key was stored by the wrong account

**Symptom:** the credential is definitely stored, `Generate` reports it as missing or
unreadable.

The credential store uses Windows DPAPI at **current-user** scope, deliberately.
Ciphertext written by an administrator account cannot be read by the tester's account, and
there is no error at storage time — only at generation time.

Re-store it while logged in **as the account that runs the product**, with the same data
directory. `reference\target-machine-setup.md` §5.1 has the two conditions in full.

### 3. It started, so people assume it works

**Symptom:** the machine was signed off, and generation fails a week later.

**Starting the product proves nothing about generating with it.** Install, launch,
ingest, the graph and the source view are all local and will work on a machine with no
provider at all. The first thing that touches a model is `Generate`.

This is why the test plan does not stop at T10 where it comfortably could, and why T3 is
marked as a gate. If you are signing a machine off, T11 through T16 are the signature.

### 4. It works on the development machine

**Symptom:** "it worked when we tried it."

A development machine has the Claude CLI, a signed-in session, .NET and a build toolchain.
The target machine has none of them. A green result over there says the product works when
installed; it says nothing about this machine.

The record has an instance of exactly this: a full drill passed with the provider line
reading `anthropic_cli (default)` — the state `02-PROVIDER-SETUP.md` §2.3 tells you to
reject — and it passed *only* because that machine happened to carry the CLI.

---

## What not to do on site

Improvising a fix is worse than bringing back a clean failure. Specifically:

- **Do not disable authentication.** A development opt-out flag exists. It is not how this
  product is run, and a test performed with it proves nothing about the product anyone will
  use.
- **Do not put the token in the URL**, and do not look for a setting that fixes a fixed
  token. Four alternatives to pasting were considered and refused on record —
  `reference\target-machine-setup.md` §9.
- **Do not set `AUTOMATIONAI_PROJECTS_DIR`.** The launcher sets it unconditionally and
  overrides anything already there. If you have set it for an earlier release, it is now
  ignored, deliberately.
- **Do not hand-copy files into the workspace.** Use **Add project**. A hand-placed folder
  bypasses the copy report that tells you what was and was not taken.
- **Do not invent a JSON-mode toggle.** There isn't one; the gap is recorded.
- **Do not edit anything under the install folder.** It is hash-manifested; changing it
  makes `setup\manifest.json` stop matching, and after that nobody can tell a real
  tampering signal from your edit.

## What to bring back from a failure

1. The **case number** from `03-TEST-PLAN.md`.
2. The **exact text** you saw — a screenshot or a copy-paste, not a paraphrase.
3. The **launcher's log file**, whose path is at the bottom of the launcher window.
4. What the **provider line** said at the time. This single line resolves a surprising
   share of reports on its own.
5. Whether you had **signed out and back in** since setting the variables.
