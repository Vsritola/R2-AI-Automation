# Test plan

Twenty cases, in order. Each one says what to do, what should happen, and what it means if
it does not. Record every result in `TEST-RESULTS-FORM.md` as you go — **not at the end**,
because the detail that makes a failure actionable is the detail you forget within ten
minutes.

---

## How to run this

**Work in order.** T1 to T10 need nothing but the machine. T11 to T16 need a working
language-model provider. T17 to T20 need neither and can be run even if you are blocked.

**Record a result for every case, including the ones you skip.** A case marked *blocked —
no provider* is a result. A case left blank is a gap somebody has to chase you about.

**Expected values are exact.** Where this page quotes a line the product prints, it is
quoting the product's own wording. If what you see differs in substance, that is a
finding; if it differs only in a number that is obviously machine-specific — a port, a job
id, a path — that is not.

**One rule about stopping.** If **T3** fails, stop and fix it before going on. Every case
from T11 depends on it and running them against a misconfigured provider produces
findings that are about your setup rather than about the product.

---

## Part A — install and start (no provider needed)

### T1 — The installer completes

**Do:** If this machine already has an older AutomationAI, uninstall it first
(`05-UNINSTALL-AND-DATA.md` §3.1) and note in the results form that you did. Then run
`setup\AutomationAI-Setup.exe`. Accept the SmartScreen warning via **More info** → **Run
anyway**.

**Expect:** It finishes without asking for administrator rights and without a reboot.
`%LOCALAPPDATA%\AutomationAI\app-v4.0.0` exists. It holds **566 files**, of which **96**
are under `backend\` — **both counts were measured on the 1.0.0 package and have not been
re-measured at 2.0.0, 3.0.0 or 4.0.0** (records `0106` decision 6, `0120`, and the 4.0.0
cut, block `P16-L`). 2.0.0, 3.0.0 and 4.0.0 added backend modules — 3.0.0 also bundles the
NuSMV engine under `backend\bin\` — so expect **more** than 566. **Record what you actually count.** A number above these is not a
failure; a number below them is a half-copied install and is.

To count them:

```powershell
(Get-ChildItem "$env:LOCALAPPDATA\AutomationAI\app-v4.0.0" -Recurse -File).Count
(Get-ChildItem "$env:LOCALAPPDATA\AutomationAI\app-v4.0.0\backend" -Recurse -File).Count
```

**Also record the folder name itself, and say whether this machine had an older version.**
The installer declares `UsePreviousAppDir=no` specifically so that the folder is named for
the version being installed even on a machine that already holds an older `app-v…` folder.
**That directive has been exercised**: `P10-B` ran the 1.0.0 installer over an existing
`app-v0.1.0` on 2026-08-25 and the new files landed in `app-v1.0.0` (record `0098`
decision 4). This step re-confirms it at the new number. List what is actually under the
parent folder:

```powershell
Get-ChildItem "$env:LOCALAPPDATA\AutomationAI" -Directory | Select-Object -ExpandProperty Name
```

Expect `app-v4.0.0` and no other `app-v…` folder. If an older one (`app-v3.0.0`,
`app-v2.0.0`, `app-v1.0.0` or `app-v0.1.0`) is still listed, say so on the results form — it is a leftover this release
cannot remove, not a failure of the install. If the **new** files landed in an older
`app-v…` folder, that is a real failure: report it.

**If it fails:** A blocked installer on a whitelisted machine is an approvals problem, not
a product problem — `00-BEFORE-YOU-GO.md` §2. Record which executable was blocked.

---

### T2 — The launcher starts and the backend connects

**Do:** Start **AutomationAI** from the Start menu.

**Expect:** One window. Within a few seconds the backend state line reads
`Backend connected on 127.0.0.1:<port>`, and the **Open AutomationAI** button becomes
enabled. The port differs on every launch — that is by design.

**If it fails:** A banner appears with a reason and a **Retry** action, and it names the
log file. Copy that log. The most common cause on a locked-down machine is
`AutomationAIBackend.exe` being blocked.

---

### T3 — The provider line reads `openai_compatible` ⚠ gate

**Do:** Read the **LLM provider** line in the launcher window.

**Expect:** `openai_compatible`.

**If it reads `anthropic_cli (default)`:** the environment variables did not reach the
process. **Stop here.** Sign out and back in, then relaunch. If it still says this, they
were set for the wrong account or the wrong scope — `02-PROVIDER-SETUP.md` §2.3.

Do not continue past this case with the wrong value showing. Everything from T11 will fail
in ways that describe your configuration rather than the product.

---

### T4 — Add project copies the sample

**Do:** Press **Add project** and choose `sample-project\PlantLine` from this media.

**Expect**, verbatim except for the name:

```
Added "PlantLine": 47 file(s) copied, 0 skipped. Type PlantLine into the page's project field.
```

**47 copied and 0 skipped.** The copy appears at
`%LOCALAPPDATA%\AutomationAI\workspace\projects\PlantLine`, and the folder on this media is
unchanged — it is only ever read.

**If the skipped count is not zero:** on this sample it should be. Record the exact line.
(On a *real* project a non-zero skipped count is normal and expected — only the source
containers and the two TwinCAT project files are copied.)

**If the copied count is zero:** that is a refusal, not a success, and the window says so.
Record the message.

---

### T5 — The page opens and the token is accepted

**Do:** Press **Copy token**, then **Open AutomationAI**. In the browser, paste the token
into **Session token** in section 1 of the page.

**Expect:** The page loads on `127.0.0.1` at the port from T2. Nothing visibly happens when
you paste the token — it is accepted silently and proven by T6 working.

**Also check:** the URL has **no trailing slash** after `/ui`. `/ui/` returns 404 by
design; `/ui` and `/ui/index.html` both work. Worth knowing before it happens.

---

### T6 — Ingest indexes the project

**Do:** In section 2, enter `PlantLine` in **Project path** and press **Ingest project**.

**Expect:** A progress bar runs to 100%, and the status line finishes as:

```
Job <id>: succeeded (100%) - indexed 45 files
```

**45 files indexed** from 47 copied — the two TwinCAT project files are copied so the tool
can read the PLC project name, and are not themselves source containers.

**If it is refused:** the path is relative to the workspace, uses forward slashes, and is
never absolute. `PlantLine`, not a full path. T17 tests that refusal deliberately.

---

### T7 — The ingest reports what it found ⚠ new in this build

**Do:** Look at the line immediately below the ingest status.

**Expect**, verbatim:

```
PLC project name: PlantLine_PLC. This is the name a generation and the graph filter will match. The ingest recorded no warnings.
```

**Why this case matters more than it looks.** This line is new. An earlier build indexed
the same project and stamped the *folder* names as PLC projects, so the page reported nine
PLC projects where there is one — and the warnings that would have told you were readable
only through the API, which no engineer meets. Both halves were fixed. **This case is the
proof the fix is in the build you are holding.**

**If the name is anything other than `PlantLine_PLC`,** or if it names several projects, or
if the line is absent entirely — that is a genuine finding and the most valuable one on
this page. Record it verbatim.

---

### T8 — The browse tree loads

**Do:** In section 3, press **Load graph**. Expand a file, then expand a unit inside it.

**Expect:** A tree of files; inside each, the program organisation units; inside those,
their methods, actions and properties. The **Not loaded.** summary is replaced by a real
one.

**Also check the diagram:** tick **Diagram view**. A node-and-edge picture should appear,
with a legend. Untick it to go back.

**If a "Partial answer" or "Partial picture" banner appears:** that is the product being
honest that the result was capped, not a failure. Record that you saw it.

---

### T9 — The source view shows the real container lines

**Do:** Click one program organisation unit in the tree.

**Expect:** The pane shows where it lives and the real lines around it. For a `.TcPOU`
those are the lines in the **XML container itself** — the same lines your editor would
show — not a reconstruction of the extracted code.

**How to check it properly, and this is worth doing once:** note the file and the line
numbers the page reports, then open the same file under
`%LOCALAPPDATA%\AutomationAI\workspace\projects\PlantLine` in a text editor and confirm the
content at those line numbers is what the page showed.

**If the lines do not match the file:** that is a serious finding. The whole product rests
on this being true.

---

### T10 — See exactly what would be sent, before anything is sent

**Do:** Select a unit in section 3, then in section 4 press **Show the exact text that will
be sent**.

**Expect:** The exact text a generation would send to the model, and an honest
included/excluded report. **Nothing leaves the machine when you press this.**

**Do this before T11 on any machine holding code that matters.** It converts "we think it
only sends the selection" into something the code's owner can read for themselves. If the
answer surprises you, stop and record it — that is a finding worth more than the rest of
the plan.

**This is the last case that needs no provider.** If you have none, mark T11 to T16 as
*blocked — no provider*, jump to T17, and say so in the form.

---

## Part B — the change (a working provider is required)

### T11 — Generate produces a change

**Do:** With a unit selected, describe a small change in plain language in section 4 —
something safe and obvious, for example *"add a comment above the main body explaining what
this block does"*. Press **Generate**.

**Expect:** A progress bar, then a structured answer: block-scoped edits, not free text.
Caveats may be attached — those are the model's, and are information, not failure.
**Nothing has been written to your files by this step.**

**If it fails:** read the error. A *configuration* error means the provider is not set up —
go back to `02-PROVIDER-SETUP.md`. An *unreachable endpoint* means the gateway. The
distinction is deliberate; use it rather than guessing.

---

### T12 — Compare shows the whole file before and after

**Do:** In section 5, press **Compare against my files**.

**Expect:** A diff of the whole container, before and after. It takes a moment —
comparing is not free, the tool redoes the change and saves a verified copy first.

**Look at the shape of the diff.** For a small change to one `.TcPOU` it should be **one
hunk**, a handful of lines. **Everything outside the edit should be untouched** — the
`Id="{…}"` GUID, attributes, indentation, the XML around it.

**If the diff is large, or touches the XML scaffolding, or the GUID changes:** that is the
most serious class of finding this product can have. Record it and stop.

---

### T13 — The confirmation names every file

**Do:** Press **Apply to my files**. **Do not confirm yet.**

**Expect:** A confirmation appears that did not exist a moment before, headed *"Overwrite
these files?"*, listing **every** file about to be replaced, and saying the change applies
**whole or not at all**. Two buttons: **Yes, overwrite these files** and **Cancel**.

**Check the list is complete and correct** against the diff you just read.

**Also test the refusal:** press **Cancel**. Expect `Cancelled. Nothing has been written to
your files.` and no change on disk. Then press **Apply to my files** again to continue.

---

### T14 — Apply writes the change, and a backup exists

**Do:** Press **Apply to my files**, then **Yes, overwrite these files**.

**Expect:** `Applied. Your files have been changed.` and a summary of what was written.

**Then check the backup**, which is the part nobody checks and everybody needs:

```powershell
Get-ChildItem "$env:LOCALAPPDATA\AutomationAI\data\backups" -Recurse -File | Select-Object -Last 10
```

**Expect:** a folder named for the job, holding every file exactly as it was immediately
before the apply.

**If the backup folder is empty or absent:** record it. The product's safety claim rests on
it.

---

### T15 — Export gets the change back out

**Do:** In the launcher, choose **PlantLine** in the selector next to **Add project** —
that is what enables **Export project** — then press **Export project** and pick an empty
folder you create for the purpose.

**Expect:** The files are written to the folder you chose.

**Why this is a real step and not a formality:** the tool has been working on its own copy
this whole time. Until you export, the folder on this media and any real project folder are
untouched. This is the step that closes the loop.

---

### T16 — The export backup exists

**Do:** Export a second time, to a folder that **already has** the files in it.

**Expect:** It writes the files it replaced into a dated backup first:

```powershell
Get-ChildItem "$env:LOCALAPPDATA\AutomationAI\data\export-backups" -Recurse -Directory
```

**Expect:** a folder named `PlantLine-<timestamp>` holding the replaced files.

**If you have TwinCAT available**, open the exported project. That is the real test of the
round trip and is worth doing even though nothing here requires it. Record whether it
opens cleanly.

---

## Part C — the refusals (no provider needed)

These matter as much as the successes. A tool that writes into industrial source needs to
refuse clearly, and each of these is a refusal it was built to make.

### T17 — An absolute project path is refused

**Do:** In section 2, replace the project path with `C:\Users\me\MyProject` and press
**Ingest project**.

**Expect:** A refusal with a sentence explaining it — the path is absolute, names a drive
letter, and contains backslashes, and any one of those is enough. **Not a crash, not a
silent failure, and not a stack trace.**

Put `PlantLine` back afterwards.

---

### T18 — A missing token is refused, and explains itself

**Do:** Close the browser tab and open the page again from the launcher's **Open
AutomationAI**. Without pasting the token, press **Ingest project**.

**Expect:** A refusal telling you to paste your session token first, naming
`AUTOMATIONAI_IPC_TOKEN`. The token **dies with the tab** by design — it survives a reload
but not a close.

Paste the token again afterwards.

---

### T19 — Add project declines a duplicate name

**Do:** In the launcher, press **Add project** and choose `sample-project\PlantLine`
again — the same project, already in the workspace.

**Expect:** A refusal, not a merge and not an overwrite.

**This refusal is deliberate and is worth understanding:** a second import that silently
merged would discard the change you applied in T14 without saying so. To re-import for
real, the workspace copy has to be deleted first.

---

### T20 — A relaunch mints a new token and keeps the workspace

**Do:** Close the launcher window. Confirm the backend has stopped. Start **AutomationAI**
again.

**Expect:** A **different** port and a **different** session token. The project list still
shows **PlantLine** — the workspace is outside the versioned install folder and survives
both a restart and an uninstall.

Paste the new token into a fresh page and re-run T6 to confirm the ingested state is
usable again.

---

## When you are finished

1. Every case in `TEST-RESULTS-FORM.md` has a result — pass, fail, or blocked with a
   reason.
2. Any failure has the exact text you saw and the launcher's log file alongside it.
3. If you are handing the machine back, `05-UNINSTALL-AND-DATA.md` says what to remove and
   what deliberately survives.

**A failure is a result.** The point of a drill that is allowed to fail is that it
sometimes does — the last two drills of this product each found a real defect, both were
fixed before release, and T7 exists on this page because of one of them.
