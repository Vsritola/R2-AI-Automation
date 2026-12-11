# AutomationAI — deployment and test package

**This is the index of the media. Read it first; it takes two minutes.**

Everything here is for putting AutomationAI v1.0 onto one Windows machine and finding out
whether it works there. It is self-contained: there is no repository to clone, nothing to
build, and no internet access needed for anything except the one step that talks to a
language model.

---

## What is on the media

| Folder / file | What it is |
|---|---|
| `README.md` | This index |
| `OVERVIEW.md` | Two pages: what AutomationAI is, for the site's leadership; what was built and measured, for our board |
| `00-BEFORE-YOU-GO.md` | The pre-visit checklist. **Read this before you travel**, not on site |
| `01-INSTALL.md` | Install, first launch, and what the launcher should look like |
| `02-PROVIDER-SETUP.md` | Configuring the language model. **This is the step that decides whether the visit succeeds** |
| `03-TEST-PLAN.md` | Twenty numbered cases: what to do, what should happen |
| `04-TROUBLESHOOTING.md` | Symptom first. Look here before concluding anything is broken |
| `05-UNINSTALL-AND-DATA.md` | Where the product keeps its files, and how to get back to a clean machine |
| `TEST-RESULTS-FORM.md` | The form you fill in and bring back |
| `setup\AutomationAI-Setup.exe` | The installer |
| `setup\manifest.json` | SHA-256 of every file the installer places, for whitelisting by hash |
| `setup\SHA256SUMS.txt` | SHA-256 of everything on this media, for checking the media itself |
| `setup\PACKAGE-INFO.txt` | Which commit this package was built from, and when |
| `sample-project\PlantLine\` | A TwinCAT project to test against, so you do not have to risk a real one |
| `reference\` | The product's own documentation, copied verbatim — `README.md`, `getting-started.md`, `target-machine-setup.md` |
| `THIRD-PARTY-NOTICES` | Licences for everything bundled |

`reference\` is the authority wherever this package and it disagree. These field documents
exist to add a test plan and a checklist, **not** to re-explain the product — where you
need detail, they will point you at a section of `reference\` rather than paraphrase it.

## The five-minute version

1. Check the machine against `00-BEFORE-YOU-GO.md`.
2. Run `setup\AutomationAI-Setup.exe`. It installs for the current user and asks for no
   administrator rights. **Windows will warn you it is from an unknown publisher — that is
   expected**, and `01-INSTALL.md` explains why.
3. Set up the language model provider — `02-PROVIDER-SETUP.md`. Then **sign out and back
   in**, which is the step everybody skips.
4. Start **AutomationAI** from the Start menu. A small launcher window opens. Confirm the
   provider line says `openai_compatible`, press **Add project** and choose
   `sample-project\PlantLine` from this media, then press **Copy token** and
   **Open AutomationAI**.
5. Work down `03-TEST-PLAN.md`, filling in `TEST-RESULTS-FORM.md` as you go.

## The three things worth knowing before you start

**The launcher is not the tool.** The window that opens is a launcher: it starts the
backend, mints a session token and opens the real interface in your browser. Closing it
stops the backend. Leave it open.

**The tool works on its own copy of your project.** **Add project** copies what it needs
into a workspace under `%LOCALAPPDATA%\AutomationAI\workspace`. The folder you point it at
is only ever read. That is why **Export project** at the end is a real step and not a
formality — until you export, nothing has changed outside the workspace.

**One step leaves the machine.** Ingest, the graph, browsing, the diff and the apply are
entirely local; the backend listens on `127.0.0.1` and nothing else. Pressing **Generate**
sends the code you selected to a language model. You can see exactly what would be sent,
before sending it, with the **Show the exact text that will be sent** button — test case
T10 does this deliberately, and it is worth doing before T11 on any machine where the code
is sensitive.

## If something goes wrong

Work through `04-TROUBLESHOOTING.md` before concluding the product is broken. The most
common outcome by a wide margin is a provider that was not configured, or was configured
and never picked up because nobody signed out and back in. Both look exactly like a
product that installs, starts, appears healthy and then does not work.

If it is genuinely broken, the launcher names its log file at the bottom of its own
window. Copy that file, note the test case number, and write what you saw in
`TEST-RESULTS-FORM.md`. **A test that fails is a result, not a wasted trip** — the whole
point of the form is that the failure comes back with enough detail to act on.
